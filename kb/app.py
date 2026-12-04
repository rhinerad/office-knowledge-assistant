"""The staff chat app: ask a question, get an answer with its sources, open the page the answer came from.

Every endpoint checks the signed-in user's folders. Restricted documents can't be searched, cited or opened by
someone without access. Questions, answers and "this was wrong" flags are logged to logs/ for the admin view.
"""
import datetime as dt
import html
import json
import threading
import time
import uuid

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from pydantic import BaseModel

from . import answer, config, ingest, retrieve

app = FastAPI(title="Marlow & Finch office assistant")
STATE = {"index": None, "lock": threading.Lock(), "last_check": None, "model": config.APP_MODEL, "threshold": 0.45}
STATIC = config.ROOT / "kb" / "static"


def _threshold(model):
    p = config.RESULTS / "thresholds.json"
    if p.exists():
        th = json.loads(p.read_text(encoding="utf-8"))
        key = "large" if model == config.LARGE else ("small" if model == config.SMALL else None)
        if key in th:
            return th[key]["threshold"]
    return 0.45


def start(model=None, reindex_every=30):
    STATE["model"] = model or config.APP_MODEL
    STATE["threshold"] = _threshold(STATE["model"])
    summary = ingest.build(verbose=False)
    STATE["index"] = retrieve.Index()
    STATE["last_check"] = dt.datetime.now().isoformat(timespec="seconds")
    print(f"Index ready: {summary['docs']} documents, {summary['pages']} pages. Model: {STATE['model']}, "
          f"refusal threshold {STATE['threshold']}")

    def watch():
        while True:
            time.sleep(reindex_every)
            try:
                s = ingest.build(verbose=False)
                STATE["last_check"] = dt.datetime.now().isoformat(timespec="seconds")
                if s["added"] or s["changed"] or s["removed"]:
                    with STATE["lock"]:
                        STATE["index"] = retrieve.Index()
                    print(f"Re-indexed: {s['added']} added, {s['changed']} changed, {s['removed']} removed")
            except Exception as e:  # keep serving with the old index
                print("re-index failed:", e)
    threading.Thread(target=watch, daemon=True).start()


def _user(name):
    if name not in config.STAFF:
        raise HTTPException(403, "Unknown user")
    return name, config.STAFF[name][1]


def _log(name, rec):
    config.LOGS.mkdir(exist_ok=True)
    with open(config.LOGS / name, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def _read_log(name):
    p = config.LOGS / name
    return [json.loads(x) for x in open(p, encoding="utf-8")] if p.exists() else []


# ----------------------------------------------------------------------------- API
class Ask(BaseModel):
    user: str
    question: str


class Flag(BaseModel):
    user: str
    log_id: str
    note: str = ""


@app.get("/", response_class=HTMLResponse)
def home():
    return (STATIC / "index.html").read_text(encoding="utf-8")


@app.get("/api/users")
def users():
    return [{"name": n, "role": r, "folders": [config.FOLDERS[f] for f in fs], "admin": n in config.ADMINS}
            for n, (r, fs) in config.STAFF.items()]


@app.get("/api/status")
def status():
    idx = STATE["index"]
    return {"model": STATE["model"], "threshold": STATE["threshold"], "documents": len(idx.docs),
            "pages": sum(d["n_pages"] for d in idx.docs.values()), "last_check": STATE["last_check"]}


@app.post("/api/ask")
def ask(req: Ask):
    name, _ = _user(req.user)
    q = req.question.strip()[:500]
    if not q:
        raise HTTPException(400, "Empty question")
    with STATE["lock"]:
        idx = STATE["index"]
    res = answer.ask(idx, q, name, model=STATE["model"], threshold=STATE["threshold"])
    log_id = uuid.uuid4().hex[:10]
    rec = {"log_id": log_id, "time": dt.datetime.now().isoformat(timespec="seconds"), "user": name,
           "question": q, "status": res["status"], "answer": res["answer"], "citations": res["citations"],
           "seconds": res["seconds"], "model": res["model"]}
    _log("questions.jsonl", rec)
    return {k: rec[k] for k in ("log_id", "status", "answer", "citations", "seconds", "model")} | \
        {"suggest": res.get("suggest")}


@app.post("/api/flag")
def flag(req: Flag):
    name, _ = _user(req.user)
    asked = {r["log_id"]: r for r in _read_log("questions.jsonl")}
    if req.log_id not in asked:
        raise HTTPException(404, "Unknown answer")
    _log("flags.jsonl", {"log_id": req.log_id, "time": dt.datetime.now().isoformat(timespec="seconds"),
                         "user": name, "note": req.note[:500]})
    return {"ok": True}


@app.get("/api/docs")
def docs(user: str):
    _, folders = _user(user)
    idx = STATE["index"]
    rows = [{"id": d["id"], "title": d["title"], "folder": config.FOLDERS[d["folder"]], "revised": d["revised"],
             "indexed": d["indexed"], "pages": d["n_pages"], "unit": d["unit"],
             "superseded_by": idx.docs[d["superseded_by"]]["title"] if d.get("superseded_by") else None}
            for d in idx.docs.values() if d["folder"] in folders]
    return sorted(rows, key=lambda r: (r["folder"], r["title"]))


@app.get("/api/admin")
def admin(user: str):
    if user not in config.ADMINS:
        raise HTTPException(403, "Admins only")
    asked = _read_log("questions.jsonl")
    flags = _read_log("flags.jsonl")
    by_id = {r["log_id"]: r for r in asked}
    unanswered = [r for r in asked if r["status"] != "answered"]
    return {"asked": len(asked), "answered": sum(r["status"] == "answered" for r in asked),
            "unanswered": [{k: r[k] for k in ("time", "user", "question", "status")} for r in reversed(unanswered)],
            "flagged": [{"time": f["time"], "user": f["user"], "note": f["note"],
                         "question": by_id.get(f["log_id"], {}).get("question"),
                         "answer": by_id.get(f["log_id"], {}).get("answer"),
                         "citations": by_id.get(f["log_id"], {}).get("citations", [])} for f in reversed(flags)],
            "recent": [{k: r[k] for k in ("time", "user", "question", "status", "seconds")} for r in asked[-25:][::-1]]}


def _doc_for(user, doc_id):
    _, folders = _user(user)
    d = STATE["index"].docs.get(doc_id)
    if not d:
        raise HTTPException(404, "No such document")
    if d["folder"] not in folders:
        raise HTTPException(403, "You don't have access to this document")
    return d


@app.get("/files/{doc_id}")
def original(doc_id: str, user: str):
    d = _doc_for(user, doc_id)
    return FileResponse(config.DOCS / d["rel"], filename=d["file"])


@app.get("/doc/{doc_id}", response_class=HTMLResponse)
def view(doc_id: str, user: str, page: int = 1, chunk: str = ""):
    d = _doc_for(user, doc_id)
    idx = STATE["index"]
    page = max(1, min(page, d["n_pages"]))
    text = d["pages"][page - 1]
    c = next((c for c in idx.chunks if c["id"] == chunk and c["doc_id"] == doc_id and c["page"] == page), None)
    if c:
        body = (html.escape(text[:c["start"]]) + '<mark id="hit">' + html.escape(text[c["start"]:c["end"]]) +
                "</mark>" + html.escape(text[c["end"]:]))
    else:
        body = html.escape(text)
    old = ""
    if d.get("superseded_by"):
        nd = idx.docs[d["superseded_by"]]
        old = (f'<div class="warn">This is an older version. The current one is '
               f'<a href="/doc/{nd["id"]}?user={html.escape(user)}">{html.escape(nd["title"])}</a> '
               f'(dated {nd["revised"]}).</div>')
    nav = " ".join(
        f'<a class="{"on" if p == page else ""}" href="/doc/{doc_id}?user={html.escape(user)}&page={p}">{p}</a>'
        for p in range(1, d["n_pages"] + 1))
    pdf = f"#page={page}" if d["file"].lower().endswith(".pdf") else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(d['title'])}</title>
<style>body{{font:15px/1.55 system-ui,Segoe UI,sans-serif;margin:0;background:#f6f5f2;color:#1d1d1b}}
header{{background:#fff;border-bottom:1px solid #ddd;padding:14px 22px}} h1{{font-size:18px;margin:0 0 4px}}
.meta{{color:#666;font-size:13px}} main{{max-width:860px;margin:18px auto;padding:0 18px}}
.page{{background:#fff;border:1px solid #ddd;border-radius:8px;padding:22px 26px;white-space:pre-wrap;
font-family:Georgia,serif;font-size:15px}} mark{{background:#ffe58a;padding:2px 0;border-radius:3px}}
.nav a{{display:inline-block;min-width:22px;text-align:center;margin:2px;padding:2px 5px;border-radius:4px;
color:#1f4e79;text-decoration:none;font-size:13px}} .nav a.on{{background:#1f4e79;color:#fff}}
.warn{{background:#fdecea;border:1px solid #f5c2bd;padding:8px 12px;border-radius:6px;margin-bottom:12px}}
a{{color:#1f4e79}}</style></head><body>
<header><h1>{html.escape(d['title'])}</h1><div class="meta">{html.escape(config.FOLDERS[d['folder']])} &middot;
document dated {d['revised']} &middot; last indexed {d['indexed'].replace('T', ' ')} &middot; {d['unit']} {page} of
{d['n_pages']} &middot; <a href="/files/{doc_id}?user={html.escape(user)}{pdf}" target="_blank">open the original
file</a></div></header>
<main>{old}<div class="nav">{d['unit'].title()}s: {nav}</div><div class="page">{body}</div></main>
<script>const m=document.getElementById('hit'); if(m) m.scrollIntoView({{block:'center'}});</script>
</body></html>"""


@app.get("/admin", response_class=HTMLResponse)
def admin_page():
    return (STATIC / "admin.html").read_text(encoding="utf-8")


@app.exception_handler(HTTPException)
def http_error(request, exc):
    return JSONResponse({"error": exc.detail}, status_code=exc.status_code)
