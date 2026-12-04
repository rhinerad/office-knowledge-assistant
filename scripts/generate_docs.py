"""Step 1: write the invented document set to data/docs/ and the fact list to data/facts.json.

Every document is made up. After writing, each file is read back with the same parser the assistant uses, and
every fact is located on its page, so a test question knows exactly which page should be cited.
"""
import json
import random
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from docgen import base, carriers, extras, handbook, messy, procedures  # noqa: E402
from kb import config, ingest, pdfwriter  # noqa: E402


def write_md(path, d):
    if getattr(d, "text", None):
        path.write_text(d.text, encoding="utf-8", newline="\n")
        return
    out = []
    for style, t in d.blocks:
        out.append({"h1": f"# {t}\n", "h2": f"\n## {t}\n", "space": ""}.get(style, t))
    path.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")


def write_xlsx(path, d):
    from openpyxl import Workbook
    wb = Workbook()
    wb.remove(wb.active)
    for name, rows in d.sheets.items():
        ws = wb.create_sheet(name[:31])
        for r in rows:
            ws.append(r)
    wb.properties.creator = "Marlow & Finch"
    wb.save(path)


def write_scan(path, d, seed):
    """Render text as a slightly crooked, noisy 'scanned' page."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    rnd = random.Random(seed)
    w, h = 1275, 1650
    img = Image.new("L", (w, h), 245)
    draw = ImageDraw.Draw(img)
    font = None
    for name in ("cour.ttf", "DejaVuSansMono.ttf", "arial.ttf"):
        try:
            font = ImageFont.truetype(name, 30)
            break
        except OSError:
            continue
    font = font or ImageFont.load_default()
    y = 120
    for ln in d.scan_lines:
        draw.text((110 + rnd.randint(-2, 2), y), ln, fill=rnd.randint(20, 60), font=font)
        y += 46
    img = img.rotate(rnd.uniform(-1.2, 1.2), fillcolor=240, resample=Image.BICUBIC)
    px = img.load()
    for _ in range(9000):
        x, yy = rnd.randrange(w), rnd.randrange(h)
        px[x, yy] = rnd.choice((90, 140, 200))
    img = img.filter(ImageFilter.GaussianBlur(0.7))
    img.save(path, optimize=True)


def main():
    random.seed(config.SEED)
    carriers.build()
    procedures.build()
    handbook.build()
    messy.build()
    extras.build()
    if config.DOCS.exists():
        shutil.rmtree(config.DOCS)
    for i, d in enumerate(base.DOCS):
        path = config.DOCS / d.folder / d.file
        path.parent.mkdir(parents=True, exist_ok=True)
        if d.kind == "pdf":
            pdfwriter.write(path, d.blocks, d.header, f"{base.AGENCY} - internal - revised {d.revised}")
        elif d.kind in ("md", "txt"):
            write_md(path, d)
        elif d.kind == "xlsx":
            write_xlsx(path, d)
        elif d.kind == "scan":
            write_scan(path, d, config.SEED + i)

    # Find each fact's page by reading the files back the way the assistant will.
    pages_cache, missing = {}, []
    meta = {d.path: d for d in base.DOCS}
    for f in base.FACTS.values():
        rel = f["doc"]
        if rel not in pages_cache:
            pages_cache[rel] = ingest.parse(config.DOCS / rel)
        pages, unit = pages_cache[rel]
        anchor = " ".join(f["anchor"].split()).lower()
        hits = [i for i, t in enumerate(pages, 1) if anchor in " ".join(t.split()).lower()]
        if not hits:
            missing.append((f["id"], rel, f["anchor"]))
            hits = [1] if len(pages) == 1 else []
        f["pages"] = hits
        f["unit"] = unit
        f["revised"] = meta[rel].revised
        f["topic"] = f.get("topic") or getattr(meta[rel], "topic", None)
    if missing:
        print(f"WARNING: {len(missing)} facts not found on any page:")
        for m in missing[:30]:
            print("   ", m)
    out = config.DATA / "facts.json"
    out.write_text(json.dumps(base.FACTS, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    n_pages = sum(len(p[0]) for p in (pages_cache.get(d.path) or ingest.parse(config.DOCS / d.path)
                                       for d in base.DOCS))
    by_folder = {}
    for d in base.DOCS:
        by_folder[d.folder] = by_folder.get(d.folder, 0) + 1
    print(f"Wrote {len(base.DOCS)} documents ({n_pages} pages/sections/sheets) and {len(base.FACTS)} facts.")
    print("  by folder:", by_folder)


if __name__ == "__main__":
    main()
