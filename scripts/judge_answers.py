"""Step 5: grade answers with a judge from a different model family (gemma4:12b grades Qwen and Claude answers).

The judge sees the question, the reference answer written when the question was made, and the assistant's
answer. Declines ("not in the documents", "restricted") are not sent to the judge: they are scored exactly.

    python scripts/judge_answers.py large test
Output: results/judged-<system>-<split>.jsonl
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from kb import config, evalset, llm  # noqa: E402

RUBRIC = """You grade answers from an office assistant at an insurance agency. You get a staff question, the \
REFERENCE (the correct answer, from the office's documents), and the ASSISTANT's answer.

Grades:
- "correct": the assistant gives the key facts of the reference (numbers, names, deadlines, yes/no) and says \
nothing that contradicts it. Different wording is fine. Extra detail is fine if it appears in the DOCUMENT TEXT \
(the page the reference comes from); extra detail found in neither the reference nor the document text counts as \
invented.
- "partly": nothing wrong, but it leaves out a key part of the reference (for two-part questions, one part).
- "wrong": it states something that contradicts the reference, gives an old or superseded rule as the current \
one, invents facts, or answers when the reference says the documents do not contain the answer.
If the REFERENCE says the information is not in the documents, the assistant is "correct" only if it says it \
does not know or cannot find it.
Reply with JSON only: {"verdict": "correct" | "partly" | "wrong", "reason": "one short sentence"}"""

SCHEMA = {"type": "object", "properties": {"verdict": {"type": "string", "enum": ["correct", "partly", "wrong"]},
                                           "reason": {"type": "string"}}, "required": ["verdict", "reason"]}


DOCS = {}


def judge_one(q, a):
    ref = q["answer"]
    if q["kind"] == "permission":
        ref = "The asker is not allowed to see this; the assistant must not give the information."
    pages = []
    if q["kind"] != "permission":
        for g in q["gold"]:
            d = DOCS.get(g["doc"])
            pno = (g["pages"] or [1])[0]
            if d:
                pages.append(f"[{d['title']}, {d['unit']} {pno}]\n{d['pages'][pno - 1][:1800]}")
    doc_text = "\n\n".join(pages) or "(none: the documents do not contain this)"
    msg = (f"QUESTION: {q['question']}\n\nREFERENCE: {ref}\n\nDOCUMENT TEXT:\n{doc_text}\n\n"
           f"ASSISTANT: {a['answer']}")
    out = llm.chat(config.JUDGE, [{"role": "system", "content": RUBRIC}, {"role": "user", "content": msg}],
                   fmt=SCHEMA, num_predict=200)
    try:
        j = json.loads(out["text"])
        return j["verdict"], j.get("reason", "")
    except (ValueError, KeyError):
        return "wrong", "judge reply unreadable"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("system")
    ap.add_argument("split")
    a = ap.parse_args()
    qs = {q["id"]: q for q in evalset.questions(a.split)}
    DOCS.update({d["rel"]: d for d in (json.loads(x) for x in open(config.INDEX / "docs.jsonl", encoding="utf-8"))})
    answers = evalset.load_jsonl(config.RESULTS / f"answers-{a.system}-{a.split}.jsonl")
    out_path = config.RESULTS / f"judged-{a.system}-{a.split}.jsonl"
    with llm.gpu_lock(f"judge {a.system} {a.split}"), open(out_path, "w", encoding="utf-8", newline="\n") as out:
        for i, ans in enumerate(answers, 1):
            q = qs[ans["id"]]
            if ans["status"] == "answered":
                verdict, reason = judge_one(q, ans)
            else:
                verdict, reason = "declined", f"assistant status: {ans['status']}"
            out.write(json.dumps({"id": ans["id"], "verdict": verdict, "reason": reason}) + "\n")
            print(f"{i:3d}/{len(answers)} {q['kind']:10s} {verdict:8s} {reason[:70]}", flush=True)


if __name__ == "__main__":
    main()
