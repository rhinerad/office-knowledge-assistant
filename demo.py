"""Start the staff chat app with one command: python demo.py

Opens http://127.0.0.1:8740 in your browser. Pick who you are signed in as at the top right; each person only
sees the folders their role allows. Needs Ollama running with the models in README.md.
"""
import argparse
import sys
import threading
import webbrowser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import uvicorn  # noqa: E402

from kb import app as webapp  # noqa: E402
from kb import config  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8740)
    ap.add_argument("--model", default=config.APP_MODEL, help="Ollama model that writes the answers")
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args()
    webapp.start(model=a.model)
    url = f"http://127.0.0.1:{a.port}"
    if not a.no_browser:
        threading.Timer(1.5, lambda: webbrowser.open(url)).start()
    print(f"Office assistant running at {url}  (Ctrl+C to stop)")
    uvicorn.run(webapp.app, host="127.0.0.1", port=a.port, log_level="warning")


if __name__ == "__main__":
    main()
