"""Talking to models: Ollama (local) for chat and embeddings, Anthropic (cloud) only when allowed, and a GPU lock."""
import contextlib
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request

from . import config


def _post(path, body, timeout=900):
    req = urllib.request.Request(config.OLLAMA_URL + path, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def chat(model, messages, temperature=0.0, num_predict=600, fmt=None, num_ctx=8192):
    """One local chat call. Returns dict(text, seconds, in_tokens, out_tokens)."""
    body = {"model": model, "messages": messages, "stream": False, "think": False, "keep_alive": "20m",
            "options": {"temperature": temperature, "num_predict": num_predict, "seed": config.SEED,
                        "num_ctx": num_ctx}}
    if fmt:
        body["format"] = fmt
    t0 = time.perf_counter()
    out = _post("/api/chat", body)
    return {"text": out["message"]["content"], "seconds": time.perf_counter() - t0,
            "in_tokens": out.get("prompt_eval_count", 0), "out_tokens": out.get("eval_count", 0)}


def embed(texts, batch=32):
    """Embeddings on the CPU (num_gpu 0), so search works on an office PC with no graphics card."""
    vecs = []
    for i in range(0, len(texts), batch):
        out = _post("/api/embed", {"model": config.EMBED, "input": texts[i:i + batch], "keep_alive": "20m",
                                   "options": {"num_gpu": 0}})
        vecs += out["embeddings"]
    return vecs


# ----------------------------------------------------------------------------- cloud (opt-in only)
def cloud_allowed():
    return os.environ.get("ALLOW_CLOUD") == "1" and bool(os.environ.get("ANTHROPIC_API_KEY"))


def cloud_chat(model, system, user, max_tokens=600):
    if not cloud_allowed():
        raise RuntimeError("Cloud calls are off. Set ALLOW_CLOUD=1 and ANTHROPIC_API_KEY to enable them.")
    import anthropic
    client = anthropic.Anthropic()
    t0 = time.perf_counter()
    msg = client.messages.create(model=model, max_tokens=max_tokens, temperature=0, system=system,
                                 messages=[{"role": "user", "content": user}])
    text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    return {"text": text, "seconds": time.perf_counter() - t0, "in_tokens": msg.usage.input_tokens,
            "out_tokens": msg.usage.output_tokens}


# ----------------------------------------------------------------------------- the shared graphics card
@contextlib.contextmanager
def gpu_lock(job):
    """Hold the shared GPU lock file (GPU_LOCK_FILE) for the length of a GPU job.

    If another job holds it, wait. Without GPU_LOCK_FILE set, only checks that the card is not busy.
    """
    if os.environ.get("KB_LOCK_HELD") == "1":        # a parent process (run_all.py) already holds the lock
        yield
        return
    lock = os.environ.get("GPU_LOCK_FILE")
    if lock:
        waited = False
        info = json.dumps({"plan": 4, "project": "office-knowledge-assistant", "job": job, "pid": os.getpid(),
                           "started": dt.datetime.now().isoformat(timespec="seconds")})
        while True:
            try:                                   # create the lock atomically: fails if someone else has it
                fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(fd, info.encode())
                os.close(fd)
                break
            except FileExistsError:
                if not waited:
                    print(f"GPU lock {lock} is held by another job; waiting...", flush=True)
                    waited = True
                time.sleep(5)
    elif shutil.which("nvidia-smi"):
        out = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True).stdout.strip().splitlines()
        if out and int(out[0] or 0) > 20:
            sys.exit(f"GPU is busy ({out[0]}% used by another job). Try again when it is free.")
    try:
        yield
    finally:
        if lock and os.path.exists(lock):
            try:
                if json.load(open(lock, encoding="utf-8")).get("pid") == os.getpid():
                    os.remove(lock)
            except (OSError, ValueError):
                pass


class PowerMeter:
    """Samples the graphics card's power draw while a job runs (for the local cost estimate)."""

    def __init__(self, every=1.0):
        self.every, self.samples, self._stop = every, [], False

    def __enter__(self):
        import threading
        if shutil.which("nvidia-smi"):
            self._t = threading.Thread(target=self._run, daemon=True)
            self._t.start()
        return self

    def _run(self):
        while not self._stop:
            out = subprocess.run(["nvidia-smi", "--query-gpu=power.draw", "--format=csv,noheader,nounits"],
                                 capture_output=True, text=True).stdout.strip().splitlines()
            try:
                self.samples.append(float(out[0]))
            except (IndexError, ValueError):
                pass
            time.sleep(self.every)

    def __exit__(self, *a):
        self._stop = True

    @property
    def mean_watts(self):
        return round(sum(self.samples) / len(self.samples), 1) if self.samples else None
