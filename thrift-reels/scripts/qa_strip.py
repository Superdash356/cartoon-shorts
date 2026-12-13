#!/usr/bin/env python3
"""QA contact strip of a rendered reel: one still per time, labelled.

  qa_strip.py REEL.mp4 OUT.jpg [t1 t2 ...]      (no times = every 1.5s)
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw


def main():
    reel, out, *ts = sys.argv[1:]
    if not ts:
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", reel],
                                 capture_output=True, text=True).stdout)
        ts = [f"{x * 1.5 + 0.4:.1f}" for x in range(int(d / 1.5))]
    tmp = tempfile.mkdtemp()
    ims = []
    for i, t in enumerate(ts):
        p = os.path.join(tmp, f"{i}.jpg")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", t, "-i", reel, "-frames:v", "1", "-vf", "scale=200:-1", p])
        if not os.path.exists(p):  # past the end: grab the last frame instead
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.1", "-i", reel, "-frames:v", "1",
                            "-vf", "scale=200:-1", p])
        ims.append(Image.open(p))
    cols = min(len(ims), 6)
    rows = (len(ims) + cols - 1) // cols
    w, h = ims[0].size
    s = Image.new("RGB", (cols * (w + 4), rows * (h + 22)), "white")
    d = ImageDraw.Draw(s)
    for i, (im, t) in enumerate(zip(ims, ts)):
        x, y = (i % cols) * (w + 4), (i // cols) * (h + 22)
        s.paste(im, (x, y + 20))
        d.text((x + 4, y + 4), f"{t}s", fill="black")
    s.save(out, quality=85)
    print(out)


if __name__ == "__main__":
    main()
