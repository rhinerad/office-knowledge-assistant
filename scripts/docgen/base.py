"""Building blocks for the invented office documents.

A Doc collects blocks of text. Any sentence that a test question depends on is added with Doc.fact(), which
records it in FACTS so the question script can find the document (and, after writing, the page) it lives on.
"""
AGENCY = "Marlow & Finch Insurance Agency"
FACTS = {}
DOCS = []


class Doc:
    def __init__(self, folder, file, title, revised, kind="pdf", owner=None, header=None):
        self.folder, self.file, self.title, self.revised, self.kind = folder, file, title, revised, kind
        self.owner = owner
        self.header = header or f"{AGENCY} - {title}"
        self.blocks = []
        self.sheets = None        # xlsx: {sheet name: [rows]}
        self.scan_lines = None    # scanned image: list of text lines
        DOCS.append(self)

    # --- blocks
    def h1(self, t):
        self.blocks.append(("h1", t))
        return self

    def h2(self, t):
        self.blocks.append(("h2", t))
        return self

    def p(self, t):
        self.blocks.append(("body", t))
        return self

    def b(self, t):
        self.blocks.append(("bold", t))
        return self

    def li(self, *items):
        for t in items:
            self.blocks.append(("body", "- " + t))
        return self

    def small(self, t):
        self.blocks.append(("small", t))
        return self

    def mono(self, t):
        self.blocks.append(("mono", t))
        return self

    def sp(self):
        self.blocks.append(("space", ""))
        return self

    def pb(self):
        self.blocks.append(("pagebreak", ""))
        return self

    def fact(self, fid, text, answer, keys, q=(), style="body", bullet=False, **meta):
        """Add a sentence a question depends on. keys: strings a right answer must contain (any one of each
        inner tuple). anchor: a short distinctive part of the text used to find its page after writing."""
        if fid in FACTS:
            raise ValueError(f"duplicate fact id {fid}")
        FACTS[fid] = {"id": fid, "doc": self.path, "folder": self.folder, "title": self.title, "text": text,
                      "answer": answer, "keys": [list(k) if isinstance(k, (list, tuple)) else [k] for k in keys],
                      "questions": list(q), "anchor": meta.pop("anchor", text[:60]), **meta}
        self.blocks.append((style, ("- " if bullet else "") + text))
        return self

    @property
    def path(self):
        return f"{self.folder}/{self.file}"


def title_block(d, code=None, owner=None, extra=()):
    d.h1(d.title)
    meta = [f"Revised: {d.revised}"]
    if code:
        meta.insert(0, f"Document: {code}")
    if owner:
        meta.append(f"Owner: {owner}")
    d.small("   |   ".join(meta))
    for e in extra:
        d.small(e)
    d.sp()
