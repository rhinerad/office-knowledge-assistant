"""Pick a fixed random sample of judged test answers for a person to grade by hand.

Writes results/handcheck-sample.jsonl without the judge's verdicts, so the hand grade isn't influenced by them.
The hand grades go in results/handcheck.jsonl as {"id", "system", "verdict", "note"}; scripts/scoreboard.py
reports how often the judge agreed.
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from kb import config, evalset  # noqa: E402

N_PER_SYSTEM = 20


def main():
    rnd = random.Random(config.SEED)
    qs = {q["id"]: q for q in evalset.questions("test")}
    out = []
    for system in ("small", "large", "cloud"):
        ans = [a for a in evalset.load_jsonl(config.RESULTS / f"answers-{system}-test.jsonl") if a["status"] == "answered"]
        for a in rnd.sample(ans, min(N_PER_SYSTEM, len(ans))):
            q = qs[a["id"]]
            out.append({"id": a["id"], "system": system, "kind": q["kind"], "question": q["question"],
                        "reference": q["answer"], "answer": a["answer"],
                        "cited": [f"{c['title']} {c['unit']} {c['page']}" for c in a["citations"]]})
    with open(config.RESULTS / "handcheck-sample.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(out)} answers to grade in results/handcheck-sample.jsonl")


if __name__ == "__main__":
    main()
