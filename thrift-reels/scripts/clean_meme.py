#!/usr/bin/env python3
"""Remove a meme's burned-in caption by inpainting it away (so ours can go on top in the same spot, meme-style).
usage: clean_meme.py IN.mp4 OUT.mp4 x y w h   (box in 1080x1920 px, as memes.json stores it)"""
import subprocess, sys
import cv2
import numpy as np


def main():
    src, dst = sys.argv[1], sys.argv[2]
    bx, by, bw, bh = [int(v) for v in sys.argv[3:7]]
    cap = cv2.VideoCapture(src)
    W, H = int(cap.get(3)), int(cap.get(4))
    fps = cap.get(5) or 30
    s = W / 1080
    x0, y0 = 0, max(0, int((by - 20) * s))  # full width: emoji often sit outside the detected text box
    x1, y1 = W, min(H, int((by + bh + 20) * s))
    tmp = dst + ".noaudio.mp4"
    out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps),
                            "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    k = np.ones((5, 5), np.uint8)
    while True:
        ok, f = cap.read()
        if not ok:
            break
        roi = f[y0:y1, x0:x1]
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        white = (roi.min(axis=2) > 165) & (hsv[..., 1] < 70)
        hh_, ss_, vv_ = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        emoji = ((ss_ > 150) & (vv_ > 170) & (hh_ >= 15) & (hh_ <= 35)) \
            | ((ss_ > 100) & (vv_ > 90) & (hh_ > 35) & (hh_ < 90)) \
            | ((ss_ > 120) & (vv_ > 110) & (hh_ >= 90) & (hh_ < 130)) \
            | ((ss_ > 170) & (vv_ > 150) & ((hh_ < 6) | (hh_ > 165))) \
            | ((roi.max(axis=2) < 60) & False)
        m = ((white | emoji) * 255).astype(np.uint8)
        # keep only text-like blobs: thin strokes, not big white areas (shirts, walls)
        n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
        keep = np.zeros_like(m)
        for i in range(1, n):
            ww, hh, area = st[i, 2], st[i, 3], st[i, 4]
            if hh <= 90 * s and ww <= 160 * s and area < 5000 * s * s:
                keep[lab == i] = 255
        keep = cv2.dilate(keep, k, iterations=3)
        f[y0:y1, x0:x1] = cv2.inpaint(roi, keep, 6, cv2.INPAINT_TELEA)
        out.stdin.write(f.tobytes())
    out.stdin.close(); out.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", src, "-map", "0:v", "-map", "1:a?", "-c", "copy", "-shortest", dst], check=True)
    import os; os.remove(tmp)


if __name__ == "__main__":
    main()
