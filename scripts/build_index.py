"""Step 3: read every document, split it into passages and index it (embeddings run on the CPU).

Only files that changed since the last run are read again. The chat app runs the same step in the background.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from kb import ingest  # noqa: E402

if __name__ == "__main__":
    t0 = time.perf_counter()
    s = ingest.build()
    print(f"Index: {s['docs']} documents, {s['pages']} pages, {s['chunks']} passages "
          f"({len(s['added'])} added, {len(s['changed'])} changed, {len(s['removed'])} removed) "
          f"in {time.perf_counter() - t0:.0f} s")
