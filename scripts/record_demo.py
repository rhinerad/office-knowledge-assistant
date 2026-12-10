"""Record the 90-second demo of the real app: python scripts/record_demo.py

Starts the chat app with an empty log folder, drives it in Microsoft Edge (Playwright, channel "msedge"), and
writes docs/demo.mp4 and docs/demo.gif (needs ffmpeg). The answers are live answers from the local model.
Scenes: a normal question with its source opened, a question the documents don't cover, a permission refusal,
and the admin view of unanswered questions.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORT = 8741
SPEED = 1.3          # played back 1.3x faster to fit about 90 seconds; the answer times on screen are real
BASE = f"http://127.0.0.1:{PORT}"


def wait_up():
    for _ in range(120):
        try:
            urllib.request.urlopen(BASE + "/api/status", timeout=2)
            return
        except OSError:
            time.sleep(1)
    sys.exit("app did not start")


class Screencast:
    """Collects browser frames (Chrome DevTools screencast) with their times, then encodes them with ffmpeg."""

    def __init__(self, cdp, out_dir):
        import base64
        self.cdp, self.dir, self.frames = cdp, Path(out_dir), []
        self.dir.mkdir(parents=True, exist_ok=True)

        def on_frame(ev):
            path = self.dir / f"f{len(self.frames):05d}.jpg"
            path.write_bytes(base64.b64decode(ev["data"]))
            self.frames.append((ev["metadata"]["timestamp"], path))
            cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})
        cdp.on("Page.screencastFrame", on_frame)
        cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 85, "maxWidth": 1280, "maxHeight": 760})
        self.t_end = None

    def stop(self):
        self.t_end = time.time()
        self.cdp.send("Page.stopScreencast")

    def to_video(self):
        lines = []
        for i, (t, path) in enumerate(self.frames):
            nxt = self.frames[i + 1][0] if i + 1 < len(self.frames) else max(self.t_end, t + 1)
            lines += [f"file '{path.name}'", f"duration {max(nxt - t, 0.04):.3f}"]
        lines.append(f"file '{self.frames[-1][1].name}'")
        (self.dir / "frames.txt").write_text("\n".join(lines), encoding="utf-8")
        out = self.dir / "raw.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "frames.txt",
                        "-vf", "fps=25,format=yuv420p", "-c:v", "libx264", str(out.name)], cwd=self.dir, check=True)
        return str(out)


def ask(page, text, pause=4.0):
    page.click("#q")
    page.type("#q", text, delay=35)
    page.keyboard.press("Enter")
    page.wait_for_selector("#wait", state="detached", timeout=180_000)
    page.wait_for_timeout(int(pause * 1000))


def main():
    from playwright.sync_api import sync_playwright
    logs = Path(tempfile.mkdtemp(prefix="kb-demo-logs-"))
    env = dict(os.environ, KB_LOGS=str(logs))
    app = subprocess.Popen([sys.executable, "demo.py", "--no-browser", "--port", str(PORT)], cwd=ROOT, env=env)
    vid_dir = ROOT / "docs" / "recording"
    shutil.rmtree(vid_dir, ignore_errors=True)
    try:
        wait_up()
        # Warm the model so the recording shows normal answer times.
        urllib.request.urlopen(urllib.request.Request(
            BASE + "/api/ask", data=b'{"user":"Monica Ruelas","question":"How long is lunch?"}',
            headers={"Content-Type": "application/json"}), timeout=600).read()
        urllib.request.urlopen(urllib.request.Request(
            BASE + "/api/ask", data=b'{"user":"Monica Ruelas","question":"What does Ironbridge need to quote a painter?"}',
            headers={"Content-Type": "application/json"}), timeout=600).read()
        for f in logs.glob("*.jsonl"):
            f.unlink()
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="msedge", headless=True)
            ctx = browser.new_context(viewport={"width": 1280, "height": 760})
            page = ctx.new_page()
            frames = Screencast(ctx.new_cdp_session(page), vid_dir)
            page.goto(BASE + "/?user=Lena%20Hutchins")
            page.wait_for_timeout(2500)
            # 1. A normal question, then open its source.
            ask(page, "A client called at 3:30 needing a certificate today. When will it go out?", 3)
            page.locator(".src").first.click()
            page.wait_for_timeout(6000)
            page.click("#viewer .bar button")
            # 2. Not in the documents.
            ask(page, "What's the guest Wi-Fi password?", 5)
            # 3. Someone without access asks about pay.
            page.select_option("#user", "Kayla Ingram")
            page.wait_for_timeout(1500)
            ask(page, "What's the pay range for an account manager?", 5)
            # 4. Office manager opens the admin view.
            page.select_option("#user", "Teresa Okafor")
            page.wait_for_timeout(1200)
            ask(page, "Tallow Creek Builders does remodeling. Bluewick or Stonecrop?", 5)
            page.on("dialog", lambda d: d.accept("Stonecrop's 2026 guide says refer to underwriter. The appetite "
                                                 "matrix spreadsheet is out of date."))
            page.locator(".wrong").last.click()
            page.wait_for_timeout(2500)
            page.click("#adminlink")
            page.wait_for_timeout(7000)
            page.mouse.wheel(0, 400)
            page.wait_for_timeout(4000)
            frames.stop()
            video = frames.to_video()
            ctx.close()
            browser.close()
        out_mp4 = ROOT / "docs" / "demo.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-vf", f"setpts=PTS/{SPEED},scale=1280:-2", "-c:v", "libx264",
                        "-pix_fmt", "yuv420p", "-crf", "28", "-movflags", "+faststart", str(out_mp4)], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-vf",
                        f"setpts=PTS/{SPEED},fps=6,scale=900:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse",
                        str(ROOT / "docs" / "demo.gif")], check=True)
        print("wrote docs/demo.mp4 and docs/demo.gif")
    finally:
        app.terminate()
        shutil.rmtree(vid_dir, ignore_errors=True)
        shutil.rmtree(logs, ignore_errors=True)


if __name__ == "__main__":
    main()
