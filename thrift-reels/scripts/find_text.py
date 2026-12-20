#!/usr/bin/env python3
"""Find burned-in caption text (static white/bright text) in a clip.

  find_text.py CLIP.mp4 [--json OUT.json]
Prints/returns [{"t0","t1","box":[x,y,w,h]}] in 1080x1920 output pixels (after the
composer's scale/crop), so a "plate" text box can cover it exactly.
Method: bright, low-saturation pixels that stay put for >=0.75s while the picture moves,
grouped into one box per stable run.
"""
import json, subprocess, sys
import cv2
import numpy as np

FPS = 6
W0 = 360


def frames(path):
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height:stream_side_data=rotation", "-of", "json", path],
                                  capture_output=True, text=True).stdout)["streams"][0]
    w, h = p["width"], p["height"]
    rot = 0
    for sd in p.get("side_data_list", []) or []:
        rot = int(sd.get("rotation", 0))
    if abs(rot) in (90, 270):
        w, h = h, w
    H0 = int(round(W0 * h / w / 2) * 2)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={FPS},scale={W0}:{H0}", "-f", "rawvideo",
                          "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    n = len(raw) // (W0 * H0 * 3)
    return np.frombuffer(raw[: n * W0 * H0 * 3], np.uint8).reshape(n, H0, W0, 3), (w, h)


def to_out(box, src_wh, small_wh):
    # composer: scale to cover 1080x1920 then centre-crop
    sw, sh = small_wh
    sc = max(1080 / sw, 1920 / sh)
    ox, oy = (sw * sc - 1080) / 2, (sh * sc - 1920) / 2
    x, y, w, h = box
    return [int(x * sc - ox), int(y * sc - oy), int(w * sc), int(h * sc)]


def detect(path, static_ok=False):
    fr, src = frames(path)
    n, H0, W0_ = fr.shape[:3]
    gray = np.stack([cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in fr]).astype(np.float32)
    hsv = np.stack([cv2.cvtColor(f, cv2.COLOR_BGR2HSV) for f in fr])
    white = (hsv[..., 2] > 210) & (hsv[..., 1] < 50)
    win = int(FPS * 1.0)
    out, cur = [], None
    for i in range(0, n - win + 1, 2):
        g = gray[i:i + win]
        std = g.std(axis=0)
        bg_motion = float(np.median(std))
        stable_white = white[i:i + win].all(axis=0) & (std < (6 if static_ok else 4))
        # sharp edges: text strokes sit next to a darker outline/shadow
        grad = cv2.morphologyEx(g[0].astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 60
        m = (stable_white & cv2.dilate(grad.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)).astype(np.uint8)
        t = i / FPS
        box = None
        if (static_ok or bg_motion > 5) and m.sum() > 60:
            # glyph clusters: join letters into lines, lines into a block
            lines = cv2.dilate(m, np.ones((5, 15), np.uint8))
            cnts, _ = cv2.findContours(lines, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            bs = [cv2.boundingRect(c) for c in cnts]
            def glyphy(b):  # letters: many on/off switches along rows; edges/sills: few
                r = m[b[1]:b[1] + b[3], b[0]:b[0] + b[2]].astype(np.int8)
                sw = np.abs(np.diff(r, axis=1)).sum(axis=1)
                return np.percentile(sw, 75) >= max(6, b[2] / 18)
            bs = [b for b in bs if 6 <= b[3] <= 34 and b[2] >= 2.2 * b[3] and
                  m[b[1]:b[1] + b[3], b[0]:b[0] + b[2]].mean() > 0.06 and glyphy(b)]
            if bs:
                bs.sort(key=lambda b: -b[2])
                main = bs[0]
                block = [b for b in bs if abs((b[1] + b[3] / 2) - (main[1] + main[3] / 2)) < 70]
                x0 = min(b[0] for b in block); y0 = min(b[1] for b in block)
                x1 = max(b[0] + b[2] for b in block); y1 = max(b[1] + b[3] for b in block)
                box = [x0, y0, x1 - x0, y1 - y0]
        if box:
            if cur and abs(cur["box"][1] - box[1]) < 15 and abs((cur["box"][1] + cur["box"][3]) - (box[1] + box[3])) < 20:
                cur["t1"] = t + win / FPS
                b = cur["box"]
                x0, y0 = min(b[0], box[0]), min(b[1], box[1])
                x1, y1 = max(b[0] + b[2], box[0] + box[2]), max(b[1] + b[3], box[1] + box[3])
                cur["box"] = [x0, y0, x1 - x0, y1 - y0]
            else:
                cur = {"t0": t, "t1": t + win / FPS, "box": box}
                out.append(cur)
        else:
            cur = None
    merged = []
    for o in out:  # join overlapping runs of the same caption
        if merged and o["t0"] <= merged[-1]["t1"] + 0.2 and abs(o["box"][1] - merged[-1]["box"][1]) < 15:
            m = merged[-1]; b, c = m["box"], o["box"]
            x0, y0 = min(b[0], c[0]), min(b[1], c[1])
            m["box"] = [x0, y0, max(b[0] + b[2], c[0] + c[2]) - x0, max(b[1] + b[3], c[1] + c[3]) - y0]
            m["t1"] = max(m["t1"], o["t1"])
        else:
            merged.append(dict(o))
    out = merged
    res = []
    for o in out:
        if o["t1"] - o["t0"] < 1.2:
            continue
        x, y, w, h = to_out(o["box"], src, (W0_, H0))
        pad = 26
        res.append({"t0": round(max(0, o["t0"] - 0.15), 2), "t1": round(o["t1"] + 0.15, 2),
                    "box": [max(0, x - pad), max(0, y - pad), min(1080, w + 2 * pad), h + 2 * pad]})
    return res


if __name__ == "__main__":
    r = detect(sys.argv[1])
    if "--json" in sys.argv:
        json.dump(r, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)
    print(json.dumps(r))
