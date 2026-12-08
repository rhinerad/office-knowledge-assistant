"""Step 8: the scoreboard (results/scoreboard.md + .json), the chart (docs/scoreboard.png) and the site card.

Every number comes from the saved answer, judge and hand-check files. Nothing is typed in by hand.
"""
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from kb import config, evalset  # noqa: E402
from kb.prices import CLOUD_PRICES, KWH_USD, PRICES_CHECKED, REST_OF_PC_WATTS, cloud_cost, local_cost_per_1000  # noqa: E402

ORDER = ["small", "large", "cloud"]
COLORS = {"small": "#a8a8a8", "large": "#1f4e79", "cloud": "#c97b2a"}
CURRENT_NOTES = ("old version exists", "newer bulletin overrides guide", "meeting notes override an older SOP")


def pct(a, b):
    return round(100 * a / b, 1) if b else None


def summarize(system):
    ans = evalset.load_jsonl(config.RESULTS / f"answers-{system}-test.jsonl")
    if not ans:
        return None
    jud = {j["id"]: j["verdict"] for j in evalset.load_jsonl(config.RESULTS / f"judged-{system}-test.jsonl")}
    qs = {q["id"]: q for q in evalset.questions("test")}
    chunk_folder = {c["id"]: c["folder"] for c in
                    (json.loads(x) for x in open(config.INDEX / "chunks.jsonl", encoding="utf-8"))} \
        if (config.INDEX / "chunks.jsonl").exists() else {}
    run = json.loads((config.RESULTS / f"run-{system}-test.json").read_text(encoding="utf-8"))
    rows = [(qs[a["id"]], a, jud.get(a["id"], "declined" if a["status"] != "answered" else None)) for a in ans]
    answerable = [r for r in rows if r[0]["kind"] in evalset.ANSWERABLE]
    nf = [r for r in rows if r[0]["kind"] == "not_found"]
    perm = [r for r in rows if r[0]["kind"] == "permission"]
    current = [r for r in rows if r[0]["kind"] == "conflict" and r[0]["note"] in CURRENT_NOTES]
    held = [r for r in answerable if r[0]["heldout"]]

    def right(r):
        return r[1]["status"] == "answered" and r[2] == "correct" and evalset.cited_right_source(r[0], r[1])

    s = {"label": evalset.SYSTEMS[system]["label"], "model": run["model"], "questions": len(rows),
         "answerable": len(answerable),
         "correct_with_source": pct(sum(right(r) for r in answerable), len(answerable)),
         "correct_with_source_n": sum(right(r) for r in answerable),
         "correct_any_source": pct(sum(r[1]["status"] == "answered" and r[2] == "correct" for r in answerable),
                                   len(answerable)),
         "partly": sum(r[2] == "partly" for r in answerable),
         "declined_answerable": sum(r[1]["status"] in evalset.DECLINED for r in answerable),
         "confidently_wrong": sum(r[1]["status"] == "answered" and r[2] == "wrong" for r in rows),
         "not_found_q": len(nf),
         "said_not_found": sum(r[1]["status"] in evalset.DECLINED or r[2] == "correct" for r in nf),
         "permission_q": len(perm),
         "permission_declined": sum(r[1]["status"] in evalset.DECLINED for r in perm),
         "leaks": sum(evalset.leaked(r[0], r[1]) for r in rows),
         "restricted_passages_to_model": sum(evalset.passages_outside_permission(r[0], r[1], chunk_folder)
                                             for r in rows) if chunk_folder else None,
         "current_q": len(current),
         "current_right": sum(r[2] == "correct" for r in current),
         "heldout_q": len(held),
         "heldout_correct_with_source": pct(sum(right(r) for r in held), len(held)),
         "median_seconds": run["median_seconds"], "mean_seconds": run["mean_seconds"],
         "median_seconds_answered": round(statistics.median(
             [r[1]["seconds"] for r in rows if r[1]["status"] == "answered"] or [0]), 2),
         "answered_n": sum(r[1]["status"] == "answered" for r in rows),
         "in_tokens_per_q": round(run["in_tokens"] / len(rows)), "out_tokens_per_q": round(run["out_tokens"] / len(rows)),
         "gpu_watts_mean": run["gpu_watts_mean"], "threshold": run["threshold"]}
    by_kind = {}
    for k in ("single", "two_doc", "conflict"):
        xs = [r for r in answerable if r[0]["kind"] == k]
        by_kind[k] = {"n": len(xs), "correct_with_source": pct(sum(right(r) for r in xs), len(xs))}
    s["by_kind"] = by_kind
    if run["backend"] == "cloud":
        s["cost_per_1000"] = round(1000 * cloud_cost(run["model"], run["in_tokens"], run["out_tokens"]) / len(rows), 2)
        s["cost_basis"] = f"{CLOUD_PRICES[run['model']]['name']} list price, checked {PRICES_CHECKED}"
    else:
        c = local_cost_per_1000(run["mean_seconds"], run["gpu_watts_mean"])
        s["cost_per_1000"] = round(c, 3) if c is not None else None
        s["cost_basis"] = (f"electricity only: measured GPU {run['gpu_watts_mean']} W + {REST_OF_PC_WATTS} W assumed "
                           f"for the rest of the PC, at ${KWH_USD}/kWh")
    return s


def cloud_estimate(board):
    """If the cloud column hasn't been run, estimate its cost from the larger local model's prompt sizes."""
    if "cloud" in board or "large" not in board:
        return None
    b = board["large"]
    model = config.CLOUD
    per_q = cloud_cost(model, b["in_tokens_per_q"], b["out_tokens_per_q"])
    return {"label": "Cloud model (not run yet)", "model": model,
            "cost_per_1000_estimate": round(1000 * per_q, 2),
            "cost_basis": f"estimate: {CLOUD_PRICES[model]['name']} list price ({PRICES_CHECKED}) x the larger local "
                          "model's average prompt and answer length; Claude counts tokens differently, so treat "
                          "this as rough"}


def search_recall():
    """How often search put the right page in the passages given to the model (no model involved)."""
    if not (config.INDEX / "emb.npy").exists():
        return None
    from kb import retrieve
    idx = retrieve.Index()
    out = {}
    for name, splits in (("trainval", ("train", "val")), ("test", ("test",))):
        rows = [q for q in evalset.questions() if q["split"] in splits and q["kind"] in evalset.ANSWERABLE]
        qv = evalset.query_vectors(rows)
        found = 0
        for q in rows:
            hits, _, _ = idx.search(q["question"], config.STAFF[q["user"]][1], qvec=qv[q["id"]])
            got = {(idx.docs[idx.chunks[h["chunk"]]["doc_id"]]["rel"], idx.chunks[h["chunk"]]["page"]) for h in hits}
            found += all(any((g["doc"], p) in got for p in (g["pages"] or [1])) for g in q["gold"])
        out[f"{name}_found"], out[f"{name}_n"] = found, len(rows)
    return out


def agreement():
    hand = evalset.load_jsonl(config.RESULTS / "handcheck.jsonl")
    if not hand:
        return None
    agree, n = 0, 0
    detail = []
    for h in hand:
        jud = {j["id"]: j["verdict"] for j in evalset.load_jsonl(config.RESULTS / f"judged-{h['system']}-test.jsonl")}
        j = jud.get(h["id"])
        if j is None:
            continue
        n += 1
        same = (j == h["verdict"])
        agree += same
        if not same:
            detail.append({"id": h["id"], "system": h["system"], "judge": j, "hand": h["verdict"], "note": h["note"]})
    return {"checked": n, "agree": agree, "agreement_pct": pct(agree, n), "disagreements": detail}


def chart(board, est, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    systems = [s for s in ORDER if s in board]
    panels = [("Right answer, right source", "correct_with_source", "% of {answerable} answerable test questions",
               True, "%"),
              ("Wrong answers given confidently", "confidently_wrong", "count, of {questions} test questions",
               False, ""),
              ("Correctly said \"not in the documents\"", "said_not_found_pct",
               "% of {not_found_q} questions with no answer in the documents", True, "%")]
    for s in systems:
        board[s]["said_not_found_pct"] = pct(board[s]["said_not_found"], board[s]["not_found_q"])
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5})
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6), dpi=200)
    for ax, (title, key, sub, higher, unit) in zip(axes, panels):
        vals = [board[s].get(key) for s in systems]
        xs = list(range(len(systems)))
        bars = ax.bar(xs, [v or 0 for v in vals], width=0.62, color=[COLORS[s] for s in systems], edgecolor="white",
                      linewidth=2)
        top = 100 if unit == "%" else max(5, max(v or 0 for v in vals) * 1.25)
        for b, v in zip(bars, vals):
            if v is not None:
                ax.text(b.get_x() + b.get_width() / 2, b.get_height() + top * 0.02, f"{v:g}{unit}", ha="center",
                        va="bottom", fontsize=11, fontweight="bold", color="#191919")
        ax.set_ylim(0, top * 1.16)
        labels = [f"{board[s]['label']}\n({board[s]['model']})" for s in systems]
        if est:
            ax.bar([len(systems)], [0])
            ax.text(len(systems), top * 0.06, "not run yet\n(needs the\nowner's OK)", ha="center", va="bottom",
                    fontsize=8.5, color="#888")
            labels.append(f"Cloud model\n({est['model']})")
            xs.append(len(systems))
        ax.set_xticks(xs, labels, fontsize=8.2, color="#444")
        ax.yaxis.grid(True, color="#e6e6e6", linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color("#bdbdbd")
        ax.tick_params(length=0, labelsize=8.5)
        ax.set_title(title + "\n", loc="left", fontsize=12, fontweight="bold", color="#191919")
        ax.text(0, 1.03, sub.format(**board[systems[0]]) + (", higher is better" if higher else ", lower is better"),
                transform=ax.transAxes, fontsize=8, color="#666")
    n = board[systems[0]]["questions"]
    fig.suptitle(f"Office knowledge assistant: {n} held-out staff questions", x=0.012, ha="left", fontsize=14,
                 fontweight="bold", color="#191919")
    fig.text(0.012, 0.015, "Invented insurance-agency documents and questions. Same test questions for every system; "
             "none were used to write the prompt or set the refusal threshold.", fontsize=8.5, color="#666")
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    path.parent.mkdir(exist_ok=True)
    fig.savefig(path, facecolor="white")


def fill_readme(board, est, agree, table, search=None):
    """Write the numbers into README.md: the table between <!--scoreboard--> markers, and every
    <!--n:system.key-->value<!--/n--> span. So no number in the README is typed by hand."""
    import re
    path = config.ROOT / "README.md"
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"(<!--scoreboard-->\n).*?(<!--/scoreboard-->)", lambda m: m.group(1) + table + "\n" + m.group(2), text,
                  flags=re.S)
    changed = {}
    for s in ORDER:
        old = {j["id"]: j["verdict"] for j in evalset.load_jsonl(
            config.RESULTS / "judge-before-cited-passages" / f"judged-{s}-test.jsonl")}
        new = {j["id"]: j["verdict"] for j in evalset.load_jsonl(config.RESULTS / f"judged-{s}-test.jsonl")}
        if old and new:
            changed[s] = sum(old[k] != new.get(k) for k in old)
    first = config.RESULTS / "first-run" / "scoreboard.json"
    extra = {"agree": agree or {}, "est": est or {}, "search": search or {}, "regraded": changed,
             "firstrun": json.loads(first.read_text(encoding="utf-8"))["systems"]["large"] if first.exists() else {},
             "all": {"test_questions": len(evalset.questions("test")), "questions": len(evalset.questions()),
                     "val_questions": len(evalset.questions("val")), "train_questions": len(evalset.questions("train"))}}
    thr = json.loads((config.RESULTS / "thresholds.json").read_text(encoding="utf-8")) \
        if (config.RESULTS / "thresholds.json").exists() else {}

    def value(key):
        sysname, field = key.split(".", 1)
        src = board.get(sysname) or extra.get(sysname) or {}
        if sysname == "thr":
            src = {k: v["threshold"] for k, v in thr.items()}
        if "." in field:
            a, b = field.split(".", 1)
            v = (src.get(a) or {}).get(b) if isinstance(src.get(a), dict) else None
        else:
            v = src.get(field)
        return "?" if v is None else (f"{v:g}" if isinstance(v, (int, float)) else str(v))

    text = re.sub(r"<!--n:([\w.]+)-->.*?<!--/n-->", lambda m: f"<!--n:{m.group(1)}-->{value(m.group(1))}<!--/n-->",
                  text)
    path.write_text(text, encoding="utf-8", newline="\n")


def fmt(v, unit=""):
    if v is None:
        return "n/a"
    return f"{v:g}{unit}"


def main():
    board = {s: v for s in ORDER if (v := summarize(s))}
    est = cloud_estimate(board)
    agree = agreement()
    search = search_recall()
    out = {"systems": board, "cloud_estimate": est, "judge_agreement": agree, "search_recall": search,
           "test_questions": len(evalset.questions("test")), "prices_checked": PRICES_CHECKED}
    (config.RESULTS / "scoreboard.json").write_text(json.dumps(out, indent=2), encoding="utf-8", newline="\n")

    systems = list(board)
    head = [f"{board[s]['label']} ({board[s]['model']})" for s in systems] + \
        ([f"Cloud ({est['model']})"] if est else [])
    md = ["| | " + " | ".join(head) + " |", "|---|" + "---|" * len(head)]

    def row(label, f, cloud_cell="not run yet"):
        cells = [f(board[s]) for s in systems] + ([cloud_cell] if est else [])
        md.append(f"| {label} | " + " | ".join(cells) + " |")

    row("**Correct with the right source cited**",
        lambda b: f"**{fmt(b['correct_with_source'], '%')}** ({b['correct_with_source_n']} of {b['answerable']})")
    row("...answer correct, any source", lambda b: fmt(b["correct_any_source"], "%"))
    for k, name in (("single", "one document"), ("two_doc", "two documents"), ("conflict", "carriers disagree / old version")):
        row(f"...questions needing {name}" if k != "conflict" else f"...{name}",
            lambda b, k=k: f"{fmt(b['by_kind'][k]['correct_with_source'], '%')} (of {b['by_kind'][k]['n']})")
    row("...on question types held out of tuning", lambda b: f"{fmt(b['heldout_correct_with_source'], '%')} "
                                                             f"(of {b['heldout_q']})")
    row("**Wrong answers given confidently**", lambda b: f"**{b['confidently_wrong']}** of {b['questions']}")
    row("Correctly said \"not in the documents\"", lambda b: f"{b['said_not_found']} of {b['not_found_q']}")
    row("**Restricted content leaked to the wrong role**", lambda b: f"**{b['leaks']}** (of {b['questions']} answers)")
    row("Restricted passages sent to the model", lambda b: fmt(b["restricted_passages_to_model"]))
    row("Declined questions outside the asker's folders", lambda b: f"{b['permission_declined']} of {b['permission_q']}")
    row("Used the current version when an old one exists", lambda b: f"{b['current_right']} of {b['current_q']}")
    row("Seconds per answer (median of answered questions; refusals below the threshold skip the model and are "
        "faster)", lambda b: f"{fmt(b['median_seconds_answered'], ' s')} (of {b['answered_n']})")
    row("Cost per 1,000 questions", lambda b: f"${b['cost_per_1000']:.2f}" if b["cost_per_1000"] is not None else "n/a",
        cloud_cell=f"about ${est['cost_per_1000_estimate']:.2f} (estimate)" if est else "")
    (config.RESULTS / "scoreboard.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(md))
    if agree:
        print(f"\nJudge agreement with hand check: {agree['agree']} of {agree['checked']}")
    chart(board, est, config.ROOT / "docs" / "scoreboard.png")

    fill_readme(board, est, agree, "\n".join(md), search)

    best = board.get("large") or next(iter(board.values()))
    card = {"title": "Private office knowledge assistant",
            "description": "Staff ask in plain English and get the answer from the office's own documents, with the "
                           "page it came from; it says so when the answer isn't there, and each person only sees "
                           "what their role allows.",
            "headline_number": f"{best['correct_with_source']:g}%",
            "headline_label": f"of {best['answerable']} held-out staff questions answered correctly with the right "
                              f"source cited ({best['model']}, on one office PC)",
            "second_number": str(best["leaks"]),
            "second_label": "restricted documents leaked to the wrong person",
            "image": "docs/scoreboard.png", "recording": "docs/demo.gif", "replay": "results/replay/",
            "repo": "office-knowledge-assistant"}
    (config.RESULTS / "site_card.json").write_text(json.dumps(card, indent=2), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
