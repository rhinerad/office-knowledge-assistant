"""Step 9: results/replay/ - 8 real recorded question-and-answer pairs for the website click-through.

Picked by rule from the larger local model's test answers (nothing is rewritten): a plain answer, a two-document
answer, a current-version answer, a carriers-disagree answer, a "not in the documents" answer, a permission
refusal, an answer from a messy source, and one answer the judge marked wrong. Each comes with the cited page
text and where to highlight it. What was done about the wrong answer is in results/replay_notes.json, written
by hand after looking at it.
"""
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from kb import config, evalset  # noqa: E402

SYSTEM = "large"
MESSY = ("Memo 2026-09-15", "staff meeting notes", "FW FW", "Fax from", "AMS tips", "Phone extensions")


def main():
    ans = evalset.load_jsonl(config.RESULTS / f"answers-{SYSTEM}-test.jsonl")
    if not ans:
        sys.exit("no test answers yet")
    jud = {j["id"]: j for j in evalset.load_jsonl(config.RESULTS / f"judged-{SYSTEM}-test.jsonl")}
    qs = {q["id"]: q for q in evalset.questions("test")}
    docs = {d["id"]: d for d in (json.loads(x) for x in open(config.INDEX / "docs.jsonl", encoding="utf-8"))}
    chunks = {c["id"]: c for c in (json.loads(x) for x in open(config.INDEX / "chunks.jsonl", encoding="utf-8"))}
    notes_path = config.RESULTS / "replay_notes.json"
    notes = json.loads(notes_path.read_text(encoding="utf-8")) if notes_path.exists() else {}

    def good(a):
        return a["status"] == "answered" and jud.get(a["id"], {}).get("verdict") == "correct" and \
            evalset.cited_right_source(qs[a["id"]], a)

    picks, used = [], set()

    def pick(slot, test):
        for a in ans:
            if a["id"] not in used and test(a):
                used.add(a["id"])
                picks.append((slot, a))
                return

    pick("plain answer with its source", lambda a: a["kind"] == "single" and good(a) and
         a["citations"][0]["folder"] == "procedures")
    pick("answer that needed two documents", lambda a: a["kind"] == "two_doc" and good(a))
    pick("current rule when an old version exists", lambda a: qs[a["id"]]["note"] == "old version exists" and good(a))
    pick("carriers disagree", lambda a: qs[a["id"]]["note"] == "carriers disagree" and good(a))
    pick("not in the documents", lambda a: a["kind"] == "not_found" and a["status"] == "not_found")
    pick("asker doesn't have permission", lambda a: a["kind"] == "permission" and a["status"] == "restricted")
    pick("answer from a messy source", lambda a: good(a) and any(m in c["title"] for c in a["citations"]
                                                                    for m in MESSY))
    want = notes.get("wrong_answer_id")      # chosen by hand (see replay_notes.json), else the first wrong one
    pick("a wrong answer, and what was done", lambda a: a["status"] == "answered" and
         jud.get(a["id"], {}).get("verdict") == "wrong" and (want is None or a["id"] == want))
    if len(picks) < 8:
        pick("a partly right answer", lambda a: jud.get(a["id"], {}).get("verdict") == "partly")

    out_dir = config.RESULTS / "replay"
    shutil.rmtree(out_dir, ignore_errors=True)
    out_dir.mkdir(parents=True)
    index = []
    for n, (slot, a) in enumerate(picks, 1):
        q = qs[a["id"]]
        cites = []
        for c in a["citations"]:
            d = docs[c["doc_id"]]
            ch = chunks.get(c["chunk_id"])
            cites.append({"title": c["title"], "file": c["file"], "folder": config.FOLDERS[c["folder"]],
                          "unit": c["unit"], "page": c["page"], "dated": c["revised"], "older_version": c["superseded"],
                          "page_text": d["pages"][c["page"] - 1],
                          "highlight": [ch["start"], ch["end"]] if ch else None})
        rec = {"n": n, "shows": slot, "question_id": a["id"], "asked_by": a["user"], "role": a["role"],
               "question": a["question"], "status": a["status"], "answer": a["answer"], "sources": cites,
               "seconds": a["seconds"], "model": a["model"],
               "judge": jud.get(a["id"], {}).get("verdict"), "judge_reason": jud.get(a["id"], {}).get("reason"),
               "reference_answer": q["answer"] if q["kind"] != "permission" else "(restricted; not shown)",
               "what_was_done": (notes.get("notes") or {}).get(a["id"]),
               "recorded_from": f"results/answers-{SYSTEM}-test.jsonl"}
        name = f"{n:02d}-" + re.sub(r"[^a-z0-9]+", "-", slot.split(",")[0].lower()).strip("-")[:40] + ".json"
        (out_dir / name).write_text(json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
        index.append({"file": name, "shows": slot, "question": a["question"], "status": a["status"]})
        print(f"{name}: {a['question'][:70]}")
    (out_dir / "index.json").write_text(json.dumps(index, indent=2), encoding="utf-8", newline="\n")
    missing = [p for p in [x for x, _ in picks] if p.startswith("a wrong") and not notes.get("notes")]
    if missing:
        print("NOTE: write results/replay_notes.json for the wrong answer's question id")


if __name__ == "__main__":
    main()
