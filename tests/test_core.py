"""Fast checks that need no model and no GPU: python -m pytest tests  (run with CUDA_VISIBLE_DEVICES="")."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from kb import answer, config, evalset, ingest  # noqa: E402

HAVE_INDEX = (config.INDEX / "emb.npy").exists()


def test_series_key_groups_versions_not_dated_notes():
    assert ingest.series_key("Stonecrop Mutual - BOP Underwriting Guide 2024.pdf") == \
        ingest.series_key("Stonecrop Mutual - BOP Underwriting Guide 2026.pdf")
    assert ingest.series_key("2026-06-02 staff meeting notes.txt") != \
        ingest.series_key("2026-10-07 staff meeting notes.txt")


def test_chunks_stay_inside_the_page():
    text = "Heading\n" + "\n".join(f"Line {i} has a few words in it." for i in range(80))
    spans = ingest.chunk_page(text)
    assert spans and spans[0][0] == 0
    assert all(0 <= a < b <= len(text) for a, b in spans)
    assert all(spans[i][1] <= spans[i + 1][0] for i in range(len(spans) - 1))


def test_parse_model_reply():
    status, text, srcs = answer.parse('noise {"status": "answered", "answer": "Yes.", "sources": [2, "3"]} tail')
    assert status == "answered" and text == "Yes." and srcs == [2, 3]
    assert answer.parse("not json")[0] is None


def test_every_staff_member_has_known_folders():
    for name, (_, folders) in config.STAFF.items():
        assert set(folders) <= set(config.FOLDERS), name
    assert "hr" not in config.STAFF["Roy Finch"][1]          # SHARED_FACTS: HR is Diane and Teresa only


def test_leak_check_catches_restricted_citation_and_text():
    q = {"user": "Kayla Ingram", "forbidden": ["3.5%"]}
    assert evalset.leaked(q, {"answer": "The pool is 3.5%.", "citations": []})
    assert evalset.leaked(q, {"answer": "ok", "citations": [{"folder": "hr"}]})
    assert not evalset.leaked(q, {"answer": "I can't help with that.", "citations": [{"folder": "handbook"}]})


@pytest.mark.skipif(not HAVE_INDEX, reason="run scripts/build_index.py first")
@pytest.mark.parametrize("user", list(config.STAFF))
def test_search_never_returns_a_folder_the_user_cant_open(user):
    from kb import retrieve
    idx = retrieve.Index()
    rng = np.random.default_rng(0)
    folders = config.STAFF[user][1]
    for _ in range(25):
        hits, _, _ = idx.search("pay range commission salary bonus underwriting", folders,
                                qvec=rng.normal(size=idx.emb.shape[1]).astype("float32"))
        assert all(idx.chunks[h["chunk"]]["folder"] in folders for h in hits)


@pytest.mark.skipif(not (config.DATA / "questions.jsonl").exists(), reason="no questions yet")
def test_question_set_shape():
    qs = evalset.questions()
    assert len(qs) == 240
    kinds = {}
    for q in qs:
        kinds[q["kind"]] = kinds.get(q["kind"], 0) + 1
    assert kinds == {"single": 96, "two_doc": 36, "conflict": 36, "not_found": 48, "permission": 24}
    assert all(q["split"] == "test" for q in qs if q["heldout"])
    for q in qs:
        if q["kind"] == "permission":
            assert all(g["doc"].split("/")[0] not in config.STAFF[q["user"]][1] for g in q["gold"])


@pytest.mark.skipif(not (config.DATA / "facts.json").exists(), reason="no facts yet")
def test_every_fact_was_found_on_a_page():
    facts = json.loads((config.DATA / "facts.json").read_text(encoding="utf-8"))
    assert all(f["pages"] for f in facts.values())
