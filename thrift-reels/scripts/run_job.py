#!/usr/bin/env python3
"""Render one reel job end to end (used by the GitHub workflow and locally).

A job is a folder (in the repo: thrift-jobs/<job>/) holding:
  job.json   {"clips": {"c1": "<url or path>", ...},          # downloaded to clips/<name>.mp4
              "screens": [{"data": "jade.json", "which": ["scan", "result"]}, ...],
              "spec": "spec.json", "out": "<name>.mp4", "caption": "caption.txt"}
  spec.json  compose.py spec; clip srcs point at clips/<name>.mp4, screens at screens/...
  *.json     item results (+ their photos / studio photos)
  vo/*.wav   Mia's voice
Clip URLs may be Google Drive share links ("anyone with the link"); they are converted to
direct downloads. Footage is never committed to the repo.

usage: run_job.py JOB_DIR
"""
import json, os, re, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))


def drive_direct(url):
    m = re.search(r"/d/([\w-]{20,})", url) or re.search(r"[?&]id=([\w-]{20,})", url)
    if "drive.google.com" in url and m:
        return f"https://drive.usercontent.google.com/download?id={m.group(1)}&export=download&confirm=t"
    return url


def fetch(src, dest, job):
    if os.path.exists(dest) and os.path.getsize(dest) > 1000:
        return
    if not re.match(r"https?://", src):
        p = src if os.path.isabs(src) else os.path.join(job, src)
        subprocess.run(["cp", p, dest], check=True)
        return
    url = drive_direct(src)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=600) as r, open(dest, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)
    head = open(dest, "rb").read(64)
    if b"<html" in head.lower() or b"<!doctype" in head.lower():
        sys.exit(f"{src} returned a web page, not a video. Share the file as 'Anyone with the link'.")


def main():
    job = os.path.abspath(sys.argv[1])
    cfg = json.load(open(os.path.join(job, "job.json")))
    os.makedirs(os.path.join(job, "clips"), exist_ok=True)
    for name, src in cfg.get("clips", {}).items():
        dest = os.path.join(job, "clips", name if name.endswith(".mp4") else name + ".mp4")
        fetch(src, dest, job)
        print("✓ clip", name)
    vj, wav = os.path.join(job, "voice.json"), os.path.join(job, "vo", "full.wav")
    if os.path.exists(vj) and not os.path.exists(wav):
        tool = "gemini_tts.py" if os.environ.get("GEMINI_KEY") else ("tts.py" if os.environ.get("GOOGLE_TTS_KEY") else None)
        if tool:
            subprocess.run([sys.executable, os.path.join(HERE, tool), vj, os.path.join(job, "vo")], check=True)
    for s in cfg.get("screens", []):
        subprocess.run([sys.executable, os.path.join(HERE, "screens.py"), os.path.join(job, s["data"]),
                        os.path.join(job, "screens"), *s["which"]], check=True)
    out = os.path.join(job, cfg.get("out", "reel.mp4"))
    subprocess.run([sys.executable, os.path.join(HERE, "compose.py"), os.path.join(job, cfg.get("spec", "spec.json")),
                    out], check=True)
    print("REEL", out)


if __name__ == "__main__":
    main()
