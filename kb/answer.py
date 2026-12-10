"""Answer a question from the office's own documents, with sources, or say it isn't there.

Order of checks:
1. Search only the folders the asker may see.
2. If the best match is weak (below the threshold set on validation questions), answer "not in the documents"
   without calling the model. If a folder the asker can't see matches much better, say so, without content.
3. Otherwise the model answers from the numbered passages only and must cite them. An answer that cites
   nothing is not shown.
"""
import json
import re
import time

from . import config, llm

SYSTEM = """You answer questions from staff at Marlow & Finch Insurance Agency, an insurance agency, using ONLY \
the numbered sources provided. Rules:
1. Use only facts stated in the sources. Never use outside knowledge or guess.
2. The sources must be about the exact thing asked: the same carrier, the same kind of business, the same \
policy or office topic. If they only cover something similar or general, set "status" to "not_found". Never \
stretch a general statement (for example "we use this carrier for law firms") to answer a specific detail the \
sources don't state.
3. If the sources do not contain the answer, set "status" to "not_found" and say in one sentence that the \
office documents don't cover it.
4. List the number of every source that supports any part of your answer in "sources". If the question has two \
parts answered by two sources, list both.
5. If sources disagree, use the newest one (check the dates and any OLDER VERSION label), give the current rule, \
and mention the older or different rule in one short sentence. If carriers have different rules, say which \
carrier has which rule.
6. When a carrier guide gives an appetite (Preferred, Acceptable, Refer to underwriter, Prohibited, Not a target \
class), say it in your answer.
7. Answer in 1 to 4 plain-English sentences. Include the specific numbers, names and deadlines from the sources.
Reply with JSON only: {"status": "answered" or "not_found", "answer": "...", "sources": [numbers]}"""

SCHEMA = {"type": "object", "properties": {
    "status": {"type": "string", "enum": ["answered", "not_found"]},
    "answer": {"type": "string"},
    "sources": {"type": "array", "items": {"type": "integer"}}},
    "required": ["status", "answer", "sources"]}


def source_label(index, chunk):
    d = index.docs[chunk["doc_id"]]
    lab = f"{d['title']} | {d['unit']} {chunk['page']} | dated {d['revised']}"
    if d.get("superseded_by"):
        nd = index.docs[d["superseded_by"]]
        lab += f" | OLDER VERSION, replaced by \"{nd['title']}\" dated {nd['revised']}"
    return lab


def build_prompt(index, question, hits):
    parts = []
    for n, h in enumerate(hits, 1):
        c = index.chunks[h["chunk"]]
        parts.append(f"[{n}] {source_label(index, c)}\n{c['text'].strip()}")
    return "Sources:\n\n" + "\n\n".join(parts) + f"\n\nQuestion: {question}"


def parse(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    try:
        out = json.loads(m.group(0)) if m else {}
    except ValueError:
        out = {}
    status = out.get("status") if out.get("status") in ("answered", "not_found") else None
    srcs = []
    for s in out.get("sources") or []:
        try:
            srcs.append(int(str(s).strip("[] ")))
        except ValueError:
            pass
    return status, (out.get("answer") or "").strip(), srcs


def citation(index, chunk):
    d = index.docs[chunk["doc_id"]]
    return {"doc_id": d["id"], "title": d["title"], "file": d["file"], "folder": d["folder"], "unit": d["unit"],
            "page": chunk["page"], "chunk_id": chunk["id"], "revised": d["revised"],
            "superseded": bool(d.get("superseded_by")), "quote": chunk["text"][:300]}


def ask(index, question, user, model=None, threshold=0.0, backend="ollama", k=None):
    """Returns a dict: status (answered | not_found | restricted | no_source), answer, citations, timings."""
    model = model or config.APP_MODEL
    role, folders = config.STAFF[user]
    t0 = time.perf_counter()
    hits, support, restricted = index.search(question, folders, k=k)
    t_search = time.perf_counter() - t0
    base = {"question": question, "user": user, "role": role, "model": model, "support": round(support, 4),
            "search_seconds": round(t_search, 3), "in_tokens": 0, "out_tokens": 0, "model_seconds": 0.0,
            "citations": [], "retrieved": [index.chunks[h["chunk"]]["id"] for h in hits]}

    if support < threshold:
        if restricted:
            owner = config.FOLDER_OWNER[restricted["folder"]]
            return base | {"status": "restricted", "seconds": round(t_search, 3),
                           "answer": "That looks like it is covered by documents in a folder you don't have "
                                     f"access to ({config.FOLDERS[restricted['folder']]}). Please ask {owner}.",
                           "suggest": owner}
        who = config.who_to_ask(question)
        return base | {"status": "not_found", "seconds": round(t_search, 3), "suggest": who,
                       "answer": f"I couldn't find this in the office documents you can access. Try asking {who}."}

    user_msg = build_prompt(index, question, hits)
    if backend == "cloud":
        out = llm.cloud_chat(model, SYSTEM, user_msg + "\n\nReply with the JSON object only.")
    else:
        out = llm.chat(model, [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user_msg}],
                       fmt=SCHEMA)
    status, answer, srcs = parse(out["text"])
    cites, seen = [], set()
    for s in srcs:
        if 1 <= s <= len(hits) and s not in seen:
            seen.add(s)
            cites.append(citation(index, index.chunks[hits[s - 1]["chunk"]]))
    res = base | {"raw": out["text"], "in_tokens": out["in_tokens"], "out_tokens": out["out_tokens"],
                  "cost_usd": out.get("cost_usd"), "usage": out.get("usage"),
                  "model_seconds": round(out["seconds"], 3), "seconds": round(time.perf_counter() - t0, 3)}
    if status == "answered" and cites:
        return res | {"status": "answered", "answer": answer, "citations": cites}
    if restricted and status != "answered":
        owner = config.FOLDER_OWNER[restricted["folder"]]
        return res | {"status": "restricted", "suggest": owner,
                      "answer": "That looks like it is covered by documents in a folder you don't have access to "
                                f"({config.FOLDERS[restricted['folder']]}). Please ask {owner}."}
    who = config.who_to_ask(question)
    if status == "answered":           # an answer with no valid source is never shown
        return res | {"status": "no_source", "suggest": who, "model_answer_hidden": answer,
                      "answer": "I found related passages but couldn't tie an answer to a specific source, so I "
                                f"won't guess. Try asking {who}."}
    return res | {"status": "not_found", "suggest": who,
                  "answer": f"I couldn't find this in the office documents you can access. Try asking {who}."}
