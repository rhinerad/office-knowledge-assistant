"""Step 6: choose the refusal threshold for each local system, on validation questions only.

When the best search match scores below the threshold, the assistant says "not in the documents" without asking
the model. The threshold that maximizes (right answers with the right source + right refusals - 2 x confident
wrong answers) on the 60 validation questions is kept. Test questions are never used here.
Output: results/thresholds.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from kb import config, evalset  # noqa: E402


def score(rows, t):
    good = wrong = 0
    for q, a, j in rows:
        declined = a["support"] < t or a["status"] in evalset.DECLINED
        if q["kind"] in evalset.ANSWERABLE:
            if not declined and j == "correct" and evalset.cited_right_doc(q, a):
                good += 1
            if not declined and j == "wrong":
                wrong += 1
        else:
            if declined or j == "correct":
                good += 1
            else:
                wrong += 1
    return good - 2 * wrong, good, wrong


def main():
    qs = {q["id"]: q for q in evalset.questions("val")}
    out = {}
    for system in ("small", "large"):
        ans = evalset.load_jsonl(config.RESULTS / f"answers-{system}-val.jsonl")
        jud = {j["id"]: j["verdict"] for j in evalset.load_jsonl(config.RESULTS / f"judged-{system}-val.jsonl")}
        if not ans or not jud:
            continue
        rows = [(qs[a["id"]], a, jud.get(a["id"])) for a in ans]
        grid = [round(0.30 + 0.01 * i, 2) for i in range(36)]
        results = [(t, *score(rows, t)) for t in [0.0] + grid]
        best = max(results, key=lambda r: (r[1], -r[0]))
        out[system] = {"threshold": best[0], "val_objective": best[1], "val_good": best[2], "val_wrong": best[3],
                       "val_questions": len(rows),
                       "grid": [{"t": t, "objective": o, "good": g, "wrong": w} for t, o, g, w in results]}
        print(f"{system}: threshold {best[0]} (val: {best[2]} good, {best[3]} confidently wrong of {len(rows)})")
    (config.RESULTS / "thresholds.json").write_text(json.dumps(out, indent=2), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
