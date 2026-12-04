"""A tiny PDF writer for the invented documents: plain text pages in Helvetica, no dependencies.

Real text (not images), so the pages can be searched and the text pulled back out with pypdf.
"""
import textwrap

FONTS = {"body": ("F1", 10), "bold": ("F2", 10), "h1": ("F2", 15), "h2": ("F2", 12), "small": ("F1", 8),
         "mono": ("F3", 9), "italic": ("F4", 10)}
WRAP = {"body": 92, "bold": 86, "h1": 58, "h2": 74, "small": 115, "mono": 88, "italic": 92}
LEADING = {"body": 13, "bold": 13, "h1": 22, "h2": 17, "small": 11, "mono": 12, "italic": 13}
TOP, BOTTOM, LEFT = 740, 70, 60


def _esc(s):
    s = s.encode("latin-1", "replace").decode("latin-1")
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def layout(blocks):
    """blocks: list of (style, text) or ("pagebreak", ""). Returns pages, each a list of (style, line)."""
    pages, cur, y = [], [], TOP
    for style, text in blocks:
        if style == "pagebreak":
            if cur:
                pages.append(cur)
            cur, y = [], TOP
            continue
        if style == "space":
            y -= 8
            cur.append(("space", ""))
            continue
        indent = ""
        if text.startswith("- "):
            indent = "   "
        lines = textwrap.wrap(text, WRAP[style], subsequent_indent=indent) or [""]
        if style in ("h1", "h2") and y - LEADING[style] * (len(lines) + 3) < BOTTOM:
            pages.append(cur)
            cur, y = [], TOP
        for ln in lines:
            if y - LEADING[style] < BOTTOM:
                pages.append(cur)
                cur, y = [], TOP
            cur.append((style, ln))
            y -= LEADING[style]
        if style in ("h1", "h2"):
            y -= 4
            cur.append(("gap", ""))
    if cur:
        pages.append(cur)
    return pages


def write(path, blocks, header, footer):
    pages = layout(blocks)
    objs = []

    def add(b):
        objs.append(b)
        return len(objs)

    cat = add(None)
    pages_obj = add(None)
    fonts = {"F1": add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"),
             "F2": add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>"),
             "F3": add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>"),
             "F4": add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique /Encoding /WinAnsiEncoding >>")}
    res = "<< /Font << " + " ".join(f"/{k} {v} 0 R" for k, v in fonts.items()) + " >> >>"
    kids = []
    n = len(pages)
    for i, lines in enumerate(pages, 1):
        ops = [f"BT /F1 8 Tf {LEFT} 770 Td ({_esc(header)}) Tj ET",
               f"0.6 G {LEFT} 762 m 552 762 l S 0 G",
               f"BT /F1 8 Tf {LEFT} 40 Td ({_esc(footer)}   |   Page {i} of {n}) Tj ET"]
        y = TOP
        for style, ln in lines:
            if style == "space":
                y -= 8
                continue
            if style == "gap":
                y -= 4
                continue
            f, size = FONTS[style]
            ops.append(f"BT /{f} {size} Tf {LEFT} {y} Td ({_esc(ln)}) Tj ET")
            y -= LEADING[style]
        stream = "\n".join(ops).encode("latin-1", "replace")
        content = add(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream")
        kids.append(add(f"<< /Type /Page /Parent {pages_obj} 0 R /MediaBox [0 0 612 792] /Resources {res} "
                        f"/Contents {content} 0 R >>".encode()))
    objs[cat - 1] = f"<< /Type /Catalog /Pages {pages_obj} 0 R >>".encode()
    objs[pages_obj - 1] = (f"<< /Type /Pages /Kids [{' '.join(f'{k} 0 R' for k in kids)}] /Count {n} >>").encode()
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, body in enumerate(objs, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs) + 1} /Root {cat} 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(bytes(out))
    return n
