"""One command for the whole evaluation: python run_all.py

Steps that already have output are skipped, so you can stop and re-run. Pass --fresh to redo everything.
The cloud column runs only when ALLOW_CLOUD=1 and ANTHROPIC_API_KEY are set; otherwise it is skipped.
"""
import argparse
import os
import subprocess
from contextlib import nullcontext
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable
CLOUD = os.environ.get("ALLOW_CLOUD") == "1" and bool(os.environ.get("ANTHROPIC_API_KEY"))

STEPS = [
    ("write the invented documents", [PY, "scripts/generate_docs.py"], "data/facts.json"),
    ("write the staff questions", [PY, "scripts/generate_questions.py"], "data/questions.jsonl"),
    ("index the documents", [PY, "scripts/build_index.py"], "data/index/emb.npy"),
    ("validation: small model", [PY, "scripts/answer_questions.py", "small", "val"], "results/answers-small-val.jsonl"),
    ("validation: larger model", [PY, "scripts/answer_questions.py", "large", "val"], "results/answers-large-val.jsonl"),
    ("judge validation: small", [PY, "scripts/judge_answers.py", "small", "val"], "results/judged-small-val.jsonl"),
    ("judge validation: larger", [PY, "scripts/judge_answers.py", "large", "val"], "results/judged-large-val.jsonl"),
    ("set refusal thresholds (validation only)", [PY, "scripts/set_threshold.py"], "results/thresholds.json"),
    ("test: small model", [PY, "scripts/answer_questions.py", "small", "test"], "results/answers-small-test.jsonl"),
    ("test: larger model", [PY, "scripts/answer_questions.py", "large", "test"], "results/answers-large-test.jsonl"),
    ("judge test: small", [PY, "scripts/judge_answers.py", "small", "test"], "results/judged-small-test.jsonl"),
    ("judge test: larger", [PY, "scripts/judge_answers.py", "large", "test"], "results/judged-large-test.jsonl"),
]
if CLOUD:
    STEPS += [("test: cloud model", [PY, "scripts/answer_questions.py", "cloud", "test"], "results/answers-cloud-test.jsonl"),
              ("judge test: cloud", [PY, "scripts/judge_answers.py", "cloud", "test"], "results/judged-cloud-test.jsonl")]
STEPS += [("scoreboard and chart", [PY, "scripts/scoreboard.py"], None),
          ("site click-through replay", [PY, "scripts/make_replay.py"], None)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fresh", action="store_true")
    a = ap.parse_args()
    if not CLOUD:
        print("== cloud column skipped (set ALLOW_CLOUD=1 and ANTHROPIC_API_KEY to include it)")
    todo = [t for t in STEPS if a.fresh or not t[2] or not (ROOT / t[2]).exists()]
    for name, cmd, done in STEPS:
        if (name, cmd, done) not in todo:
            print(f"== skip: {name} ({done} exists)")
    # Model steps hold the shared GPU lock once, for the whole run, so other jobs can't take the card in between.
    sys.path.insert(0, str(ROOT))
    from kb import llm
    needs_gpu = any("answer_questions.py" in c[1] or "judge_answers.py" in c[1] for _, c, _ in todo)
    env = dict(os.environ)
    with (llm.gpu_lock("run_all") if needs_gpu else nullcontext()):
        if needs_gpu:
            env["KB_LOCK_HELD"] = "1"
        for name, cmd, done in todo:
            print(f"== {name}", flush=True)
            subprocess.run(cmd, cwd=ROOT, check=True, env=env)


if __name__ == "__main__":
    main()
