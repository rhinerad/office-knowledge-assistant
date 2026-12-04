"""Search the index. Permissions are applied first: passages from folders the asker can't open are never scored,
returned or shown to the model."""
import json
import math
import re
from collections import Counter

import numpy as np

from . import config, llm

STOP = set("""a an and are as at be but by can do does for from has have how i if in is it its me my of on or our
should so that the their them then there these they this to us was we what when where which who why will with
you your yes no not any about into than also just get got need needs""".split())


# Light stemming so "plumber"/"plumbing", "electrician"/"electrical" and "roofer"/"roofing" match.
SUFFIXES = ("ations", "ation", "icians", "ician", "ians", "ian", "ings", "ing", "ers", "er", "ies", "es", "ed", "al",
            "s")


def tokens(text):
    out = []
    for w in re.findall(r"[a-z0-9$%][a-z0-9$%,.\-]*[a-z0-9%]|[a-z0-9]", text.lower()):
        w = w.replace(",", "")
        if w in STOP:
            continue
        for suf in SUFFIXES:
            if len(w) - len(suf) >= 4 and w.endswith(suf):
                w = w[: -len(suf)] + ("ic" if suf.startswith("ician") else "")
                break
        out.append(w)
    return out


class Index:
    def __init__(self):
        self.load()

    def load(self):
        self.docs = {d["id"]: d for d in (json.loads(x) for x in open(config.INDEX / "docs.jsonl", encoding="utf-8"))}
        self.chunks = [json.loads(x) for x in open(config.INDEX / "chunks.jsonl", encoding="utf-8")]
        emb = np.load(config.INDEX / "emb.npy")
        self.emb = emb / np.linalg.norm(emb, axis=1, keepdims=True).clip(1e-9)
        self.folder = np.array([c["folder"] for c in self.chunks])
        # BM25 statistics over title + passage text.
        self.toks = [tokens(self.docs[c["doc_id"]]["title"] + " " + c["text"]) for c in self.chunks]
        self.tf = [Counter(t) for t in self.toks]
        self.len = np.array([len(t) for t in self.toks], dtype=float)
        self.avg = float(self.len.mean())
        df = Counter(w for t in self.toks for w in set(t))
        n = len(self.chunks)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()}

    def bm25(self, q_toks, idx):
        k1, b = 1.2, 0.75
        out = np.zeros(len(idx))
        for j, i in enumerate(idx):
            tf, s = self.tf[i], 0.0
            for w in q_toks:
                if w in tf:
                    s += self.idf.get(w, 0) * tf[w] * (k1 + 1) / (tf[w] + k1 * (1 - b + b * self.len[i] / self.avg))
            out[j] = s
        return out

    def search(self, question, folders, k=None, qvec=None):
        """Hybrid search over the folders the asker may see. Returns (hits, support, restricted)."""
        k = k or config.TOP_K
        if qvec is None:
            qvec = np.asarray(llm.embed([f"task: search result | query: {question}"])[0], dtype="float32")
        qvec = qvec / max(np.linalg.norm(qvec), 1e-9)
        allowed = np.where(np.isin(self.folder, list(folders)))[0]
        blocked = np.where(~np.isin(self.folder, list(folders)))[0]
        dense_all = self.emb @ qvec
        qt = tokens(question)

        def rank(idx):
            if len(idx) == 0:
                return [], 0.0
            dense = dense_all[idx]
            lex = self.bm25(qt, idx)
            rd = np.argsort(-dense)
            rl = np.argsort(-lex)
            score = np.zeros(len(idx))
            for r, j in enumerate(rd[:50]):
                score[j] += 1 / (60 + r)
            for r, j in enumerate(rl[:50]):
                if lex[j] > 0:
                    score[j] += 1 / (60 + r)
            order = np.argsort(-score)
            return [(int(idx[j]), float(score[j]), float(dense[j])) for j in order[:max(k * 3, 20)]], \
                float(dense.max())

        ranked, support = rank(allowed)
        hits, per_doc = [], Counter()
        for i, s, dsim in ranked:
            c = self.chunks[i]
            if per_doc[c["doc_id"]] >= 3:
                continue
            per_doc[c["doc_id"]] += 1
            hits.append({"chunk": i, "score": s, "dense": dsim})
            if len(hits) >= k:
                break
        hits = self._add_newer_versions(hits, dense_all, folders)
        restricted = None
        if len(blocked):
            rb, rsupport = rank(blocked)
            if rb and rsupport > support + 0.03:
                restricted = {"folder": self.chunks[rb[0][0]]["folder"], "dense": rsupport}
        return hits, support, restricted

    def _add_newer_versions(self, hits, dense_all, folders):
        """If an old version of a document was found, make sure the best passage of the newest version is there too."""
        have = {self.chunks[h["chunk"]]["doc_id"] for h in hits}
        extra = []
        for h in hits:
            d = self.docs[self.chunks[h["chunk"]]["doc_id"]]
            new = d.get("superseded_by")
            if new and new not in have and self.docs[new]["folder"] in folders:
                # The passage of the newer version that matches the old passage best (usually the same section).
                idx = [i for i, c in enumerate(self.chunks) if c["doc_id"] == new]
                old_vec = self.emb[h["chunk"]]
                best = max(idx, key=lambda i: float(self.emb[i] @ old_vec) + 0.5 * float(dense_all[i]))
                extra.append({"chunk": best, "score": h["score"], "dense": float(dense_all[best])})
                have.add(new)
        return hits + extra
