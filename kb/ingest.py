"""Ingest: read every file in data/docs/, split it into pages and passages, and index it for search.

Folders under data/docs/ are permission groups. Re-running only re-reads files whose contents changed.
Formats: PDF, Markdown, plain text, Excel (.xlsx), CSV, and scanned images (PNG/JPG, read with OCR).
"""
import datetime as dt
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from . import config

EXTS = {".pdf", ".md", ".txt", ".xlsx", ".csv", ".png", ".jpg", ".jpeg"}
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DATE_RES = [
    re.compile(r"(?:Revised|Effective|Updated|Date|Sent)\s*:?\s*(\d{4}-\d{2}-\d{2})"),
    re.compile(rf"(?:Revised|Effective|Updated|Date|Sent)\s*:?\s*(?:\w+day,\s*)?((?:{MONTHS})\s+\d{{1,2}},\s*\d{{4}})"),
    re.compile(r"(?:FAX|Date|mtg)\s+(\d{1,2}/\d{1,2}/\d{2,4})"),
    re.compile(r"^(\d{4}-\d{2}-\d{2})\b"),
]


# ----------------------------------------------------------------------------- parsing
def _pdf_pages(path):
    from pypdf import PdfReader
    pages = [(p.extract_text() or "") for p in PdfReader(str(path)).pages]
    # Drop running headers and footers: lines that repeat on most pages, and "Page N of M" lines.
    lines = [[ln.strip() for ln in t.splitlines()] for t in pages]
    common = Counter(ln for ls in lines for ln in set(ls) if ln)
    cut = max(2, int(0.6 * len(pages))) if len(pages) > 2 else 99
    out = []
    for ls in lines:
        keep = [ln for ln in ls if ln and common[ln] < cut and not re.search(r"\|\s+Page \d+ of \d+$", ln)]
        out.append("\n".join(keep))
    return out, "page"


def _md_pages(path):
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"\n(?=## )", text)
    return [p.strip() for p in parts if p.strip()], "section"


def _txt_pages(path):
    text = path.read_text(encoding="utf-8")
    words = text.split()
    if len(words) <= 450:
        return [text.strip()], "page"
    pages, cur, n = [], [], 0
    for para in re.split(r"\n\s*\n", text):
        cur.append(para)
        n += len(para.split())
        if n >= 350:
            pages.append("\n\n".join(cur))
            cur, n = [], 0
    if cur:
        pages.append("\n\n".join(cur))
    return pages, "page"


def _rows_to_text(rows):
    rows = [[("" if c is None else str(c)).strip() for c in r] for r in rows if any(c not in (None, "") for c in r)]
    titles = []
    while len(rows) > 1 and sum(1 for c in rows[0] if c) == 1:
        titles.append(next(c for c in rows[0] if c))
        rows = rows[1:]
    head = rows[0]
    lines = titles + [" | ".join(head)]
    for r in rows[1:]:
        lines.append("; ".join(f"{h}: {v}" for h, v in zip(head, r) if v))
    return "\n".join(lines)


def _xlsx_pages(path):
    from openpyxl import load_workbook
    wb = load_workbook(str(path), read_only=True, data_only=True)
    pages = []
    for ws in wb.worksheets:
        pages.append(f"Sheet: {ws.title}\n" + _rows_to_text(list(ws.iter_rows(values_only=True))))
    return pages, "sheet"


def _csv_pages(path):
    import csv
    with open(path, encoding="utf-8", newline="") as f:
        return [_rows_to_text(list(csv.reader(f)))], "sheet"


_OCR = None


def _ocr_pages(path):
    global _OCR
    if _OCR is None:
        from rapidocr_onnxruntime import RapidOCR
        _OCR = RapidOCR()
    result, _ = _OCR(str(path))
    lines = [r[1] for r in (result or [])]
    return ["\n".join(lines)], "page"


PARSERS = {".pdf": _pdf_pages, ".md": _md_pages, ".txt": _txt_pages, ".xlsx": _xlsx_pages, ".csv": _csv_pages,
           ".png": _ocr_pages, ".jpg": _ocr_pages, ".jpeg": _ocr_pages}


def parse(path):
    """Returns (pages, unit) where unit is 'page', 'section' or 'sheet'."""
    return PARSERS[path.suffix.lower()](path)


def _date(text):
    for rx in DATE_RES:
        m = rx.search(text)
        if not m:
            continue
        s = m.group(1)
        for fmt in ("%Y-%m-%d", "%B %d, %Y", "%m/%d/%Y", "%m/%d/%y"):
            try:
                return dt.datetime.strptime(s.replace(",  ", ", "), fmt).date().isoformat()
            except ValueError:
                continue
    return None


def _name_date(name):
    m = re.search(r"(?<!\d)(\d{4}-\d{2}-\d{2})(?!\d)", name)
    return m.group(1) if m else None


def series_key(name):
    """Documents that are versions of each other share a key: the file name without a standalone year."""
    stem = Path(name).stem.lower()
    stem = re.sub(r"(?<![\d-])(?:19|20)\d\d(?![\d-])", " ", stem)
    stem = re.sub(r"\b(edition|version|v\d+|rev\w*)\b", " ", stem)
    return re.sub(r"[^a-z0-9]+", " ", stem).strip()


# ----------------------------------------------------------------------------- chunking
def chunk_page(text, target=110, cap=170):
    """Split one page into passages of roughly `target` words without crossing the page. Returns
    [(start, end)] character offsets into the page text."""
    spans, start, words = [], None, 0
    for m in re.finditer(r"[^\n]+", text):
        line = m.group(0)
        if start is None:
            start = m.start()
        words += len(line.split())
        end = m.end()
        nxt = text[end:end + 200].lstrip("\n").split("\n", 1)[0]
        heading_next = bool(re.match(r"^(#+ |Class: |\d+\. [A-Z][a-z]+ |[A-Z][A-Za-z ,&/()-]{2,60}$)", nxt))
        if words >= cap or (words >= target and (line.rstrip().endswith((".", ":", "|")) or heading_next)) or \
                (words >= 40 and heading_next):
            spans.append((start, end))
            start, words = None, 0
    if start is not None:
        if spans and words < 25:
            spans[-1] = (spans[-1][0], len(text.rstrip()))
        else:
            spans.append((start, len(text.rstrip())))
    return spans


# ----------------------------------------------------------------------------- the index
def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def doc_id(rel):
    return hashlib.sha1(rel.encode()).hexdigest()[:10]


def scan_files():
    files = []
    for folder in config.FOLDERS:
        base = config.DOCS / folder
        if base.exists():
            files += [p for p in sorted(base.rglob("*")) if p.is_file() and p.suffix.lower() in EXTS]
    return files


def build(embed=True, verbose=True):
    """Bring the index up to date. Returns a summary dict of what changed."""
    from . import llm
    config.INDEX.mkdir(parents=True, exist_ok=True)
    man_path = config.INDEX / "manifest.json"
    manifest = json.loads(man_path.read_text(encoding="utf-8")) if man_path.exists() else {"files": {}}
    old_docs = {d["rel"]: d for d in _load_jsonl(config.INDEX / "docs.jsonl")}
    old_chunks = _load_jsonl(config.INDEX / "chunks.jsonl")
    old_emb = _load_emb()
    by_doc = {}
    for i, c in enumerate(old_chunks):
        by_doc.setdefault(c["doc_id"], []).append(i)

    docs, chunks, vecs, changed, added, removed = [], [], [], [], [], []
    now = dt.datetime.now().isoformat(timespec="seconds")
    seen = set()
    for path in scan_files():
        rel = path.relative_to(config.DOCS).as_posix()
        seen.add(rel)
        sha = _sha(path)
        did = doc_id(rel)
        prev = manifest["files"].get(rel)
        if prev and prev["sha"] == sha and rel in old_docs and did in by_doc and \
                (not embed or old_emb is not None):
            docs.append(old_docs[rel])
            for i in by_doc[did]:
                chunks.append(old_chunks[i])
                if embed:
                    vecs.append(old_emb[i])
            continue
        (changed if prev else added).append(rel)
        pages, unit = parse(path)
        folder = rel.split("/", 1)[0]
        revised = _date(pages[0][:1500] if pages else "") or _name_date(path.name) or \
            dt.date.fromtimestamp(path.stat().st_mtime).isoformat()
        d = {"id": did, "rel": rel, "file": path.name, "title": path.stem, "folder": folder, "unit": unit,
             "pages": pages, "n_pages": len(pages), "revised": revised, "indexed": now, "sha": sha,
             "series": series_key(path.name)}
        docs.append(d)
        new = []
        for pno, text in enumerate(pages, 1):
            for k, (a, b) in enumerate(chunk_page(text)):
                new.append({"id": f"{did}-{pno}-{k}", "doc_id": did, "page": pno, "start": a, "end": b,
                            "text": text[a:b], "folder": folder})
        if embed and new:
            vecs += llm.embed([f"title: {d['title']} | text: {c['text']}" for c in new])
        chunks += new
        manifest["files"][rel] = {"sha": sha, "indexed": now}
        if verbose:
            print(f"  indexed {rel}: {len(pages)} {unit}s, {len(new)} passages", flush=True)
    for rel in list(manifest["files"]):
        if rel not in seen:
            removed.append(rel)
            del manifest["files"][rel]

    # Versions: within a series, every document older than the newest is marked superseded.
    series = {}
    for d in docs:
        series.setdefault(d["series"], []).append(d)
    for group in series.values():
        group.sort(key=lambda d: d["revised"])
        for d in group:
            d["superseded_by"] = None
        if len(group) > 1:
            for d in group[:-1]:
                d["superseded_by"] = group[-1]["id"]

    _write_jsonl(config.INDEX / "docs.jsonl", docs)
    _write_jsonl(config.INDEX / "chunks.jsonl", chunks)
    if embed:
        import numpy as np
        np.save(config.INDEX / "emb.npy", np.asarray(vecs, dtype="float32"))
    man_path.write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    return {"added": added, "changed": changed, "removed": removed, "docs": len(docs), "chunks": len(chunks),
            "pages": sum(d["n_pages"] for d in docs)}


def _load_jsonl(p):
    return [json.loads(x) for x in open(p, encoding="utf-8")] if Path(p).exists() else []


def _write_jsonl(p, rows):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def _load_emb():
    p = config.INDEX / "emb.npy"
    if not p.exists():
        return None
    import numpy as np
    return np.load(p)
