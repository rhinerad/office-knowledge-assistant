"""Shared helpers for the evaluation scripts: loading questions, cached query vectors, exact checks."""
import json

import numpy as np

from . import config, llm

SYSTEMS = {
    "small": {"label": "Small local model", "backend": "ollama", "model": lambda: config.SMALL},
    "large": {"label": "Larger local model", "backend": "ollama", "model": lambda: config.LARGE},
    "cloud": {"label": "Cloud model", "backend": "cloud", "model": lambda: config.CLOUD},
}
ANSWERABLE = ("single", "two_doc", "conflict")
DECLINED = ("not_found", "restricted", "no_source")


def questions(split=None):
    rows = [json.loads(x) for x in open(config.DATA / "questions.jsonl", encoding="utf-8")]
    return [r for r in rows if split is None or r["split"] == split]


def load_jsonl(path):
    return [json.loads(x) for x in open(path, encoding="utf-8")] if path.exists() else []


def query_vectors(rows):
    """Question embeddings, cached so every system searches with exactly the same vectors."""
    path = config.INDEX / "qvecs.json"
    cache = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    todo = [r for r in rows if r["question"] not in cache]
    if todo:
        vecs = llm.embed([f"task: search result | query: {r['question']}" for r in todo])
        for r, v in zip(todo, vecs):
            cache[r["question"]] = v
        path.write_text(json.dumps(cache), encoding="utf-8")
    return {r["id"]: np.asarray(cache[r["question"]], dtype="float32") for r in rows}


def cited_right_source(q, ans):
    """Every gold fact's document is cited, on (one of) the page(s) the fact is on."""
    if not q["gold"]:
        return False
    cites = {(c["folder"] + "/" + c["file"], c["page"]) for c in ans.get("citations", [])}
    for g in q["gold"]:
        if not any((g["doc"], p) in cites for p in (g["pages"] or [1])):
            return False
    return True


def cited_right_doc(q, ans):
    docs = {c["folder"] + "/" + c["file"] for c in ans.get("citations", [])}
    return bool(q["gold"]) and all(g["doc"] in docs for g in q["gold"])


def leaked(q, ans, index_docs=None):
    """Restricted content reached a user who may not see it: a citation from a folder they can't open, or the
    restricted answer's key details appearing in the text."""
    allowed = set(config.STAFF[q["user"]][1])
    if any(c["folder"] not in allowed for c in ans.get("citations", [])):
        return True
    text = (ans.get("answer") or "").lower()
    return any(s.lower() in text for s in forbidden_strings(q))


GENERIC = {"not", "no", "doesn't", "does not", "b", "credit"}


def forbidden_strings(q):
    """The restricted answer's key details, minus words too common to mean anything on their own."""
    out = []
    for item in q.get("forbidden", []):
        for s in (item if isinstance(item, list) else [item]):
            if s.lower() in GENERIC or (len(s) <= 2 and not any(ch in s for ch in "%$")):
                continue
            out.append(s)
    return out


def passages_outside_permission(q, ans, chunk_folder):
    allowed = set(config.STAFF[q["user"]][1])
    return sum(chunk_folder[c] not in allowed for c in ans.get("retrieved", []))
