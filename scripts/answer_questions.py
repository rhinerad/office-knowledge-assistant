"""Step 4: one system answers one split of the questions, exactly as the chat app would.

    python scripts/answer_questions.py large val     # threshold off: raw answers for setting the threshold
    python scripts/answer_questions.py large test    # uses the threshold chosen on val

Output: results/answers-<system>-<split>.jsonl and results/run-<system>-<split>.json (timing, power, tokens).
The cloud system runs only with ALLOW_CLOUD=1 and ANTHROPIC_API_KEY set, and stops at CLOUD_SPEND_CAP_USD.
"""
import argparse
import datetime as dt
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from kb import answer, config, evalset, llm, retrieve  # noqa: E402
from kb.prices import cloud_cost  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("system", choices=list(evalset.SYSTEMS))
    ap.add_argument("split", choices=["train", "val", "test"])
    a = ap.parse_args()
    sysdef = evalset.SYSTEMS[a.system]
    model, backend = sysdef["model"](), sysdef["backend"]
    if backend == "cloud" and not llm.cloud_allowed():
        sys.exit("Cloud run skipped: set ALLOW_CLOUD=1 (needs the owner's OK; see README and .env.example).")
    threshold = 0.0
    if a.split == "test":
        th = json.loads((config.RESULTS / "thresholds.json").read_text(encoding="utf-8"))
        threshold = th[a.system]["threshold"] if a.system in th else th["large"]["threshold"]
    rows = evalset.questions(a.split)
    index = retrieve.Index()
    qv = evalset.query_vectors(rows)
    config.RESULTS.mkdir(exist_ok=True)
    out_path = config.RESULTS / f"answers-{a.system}-{a.split}.jsonl"
    spend = 0.0
    lock = llm.gpu_lock(f"answer {a.system} {a.split}") if backend == "ollama" else _null()
    with lock, llm.PowerMeter() as pm:
        if backend == "ollama":
            llm.chat(model, [{"role": "user", "content": "hi"}], num_predict=1)       # load before timing
        with open(out_path, "w", encoding="utf-8", newline="\n") as out:
            for i, r in enumerate(rows, 1):
                index.search = _with_vec(index, qv[r["id"]])
                res = answer.ask(index, r["question"], r["user"], model=model, threshold=threshold, backend=backend)
                res = {"id": r["id"], "kind": r["kind"], "heldout": r["heldout"], **res}
                out.write(json.dumps(res, ensure_ascii=False) + "\n")
                if backend == "cloud":
                    spend += res.get("cost_usd") or cloud_cost(model, res["in_tokens"], res["out_tokens"])
                print(f"{i:3d}/{len(rows)} {a.system:5s} {r['kind']:10s} {res['status']:10s} "
                      f"{res['seconds']:5.1f}s  {r['question'][:60]}", flush=True)
                if spend >= config.CLOUD_SPEND_CAP_USD:
                    print(f"Stopped: cloud spend reached ${spend:.2f}.")
                    break
    ans = evalset.load_jsonl(out_path)
    meta = {"system": a.system, "model": model, "backend": backend, "split": a.split, "threshold": threshold,
            "questions": len(ans), "date": dt.date.today().isoformat(),
            "median_seconds": round(statistics.median(x["seconds"] for x in ans), 2),
            "mean_seconds": round(statistics.mean(x["seconds"] for x in ans), 2),
            "in_tokens": sum(x["in_tokens"] for x in ans), "out_tokens": sum(x["out_tokens"] for x in ans),
            "gpu_watts_mean": pm.mean_watts, "cloud_spend_usd": round(spend, 4),
            "cloud_via": config.CLOUD_VIA if backend == "cloud" else None}
    (config.RESULTS / f"run-{a.system}-{a.split}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=2))


class _null:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _with_vec(index, vec):
    base = retrieve.Index.search

    def search(question, folders, k=None, qvec=None):
        return base(index, question, folders, k=k, qvec=vec)
    return search


if __name__ == "__main__":
    main()
