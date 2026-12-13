#!/usr/bin/env python3
"""Prepare raw thrift clips so Claude can watch them properly.

For every video it writes, under OUT/<clip_id>/:
  sheet_NN.jpg   contact sheets: one frame every STEP seconds, timestamp on each tile
  frames/        full-res stills at every whole second (for close inspection / photos)
  stats.json     duration, size, fps, rotation, audio loudness, and per-0.25s
                 sharpness, brightness, motion, plus hard-cut times and
                 "steady windows" (sharp, not whip-panning) worth using
and OUT/analysis.json listing all clips.

usage: analyze_clips.py OUT clip1.mp4 [clip2.mov ...]   (or a folder)
       STEP=0.5 COLS=6 env vars tune the contact sheets.
"""
import json, os, subprocess, sys, hashlib

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

VIDEO_EXT = (".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi", ".3gp")
STEP = float(os.environ.get("STEP", 0.5))
COLS = int(os.environ.get("COLS", 6))
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(os.path.dirname(HERE), "kit", "templates", "fonts", "Inter_700Bold.ttf")


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", path],
                       capture_output=True, text=True)
    j = json.loads(r.stdout or "{}")
    v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in j.get("streams", []) if s.get("codec_type") == "audio"), None)
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    rot = int(v.get("tags", {}).get("rotate", rot) or rot)
    fr = v.get("avg_frame_rate", "30/1").split("/")
    fps = float(fr[0]) / float(fr[1] or 1) if fr[0] != "0" else 30.0
    w, h = int(v.get("width", 0)), int(v.get("height", 0))
    if abs(rot) in (90, 270):
        w, h = h, w
    return {"duration": float(j.get("format", {}).get("duration", 0)), "width": w, "height": h,
            "fps": round(fps, 2), "rotation": rot, "has_audio": a is not None,
            "codec": v.get("codec_name")}


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "volumedetect", "-vn", "-f", "null", "-"],
                       capture_output=True, text=True)
    out = {}
    for line in r.stderr.splitlines():
        if "mean_volume" in line:
            out["mean_db"] = float(line.split(":")[1].split()[0])
        if "max_volume" in line:
            out["max_db"] = float(line.split(":")[1].split()[0])
    return out


def small_frames(path, fps=4, width=270):
    """Decode at low fps/res through ffmpeg (handles rotation) -> list of (t, BGR uint8)."""
    meta = probe(path)
    w = width
    h = int(round(width * meta["height"] / max(meta["width"], 1) / 2) * 2) or 480
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo",
           "-pix_fmt", "bgr24", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    n = len(raw) // (w * h * 3)
    arr = np.frombuffer(raw[: n * w * h * 3], np.uint8).reshape(n, h, w, 3)
    return [(i / fps, arr[i]) for i in range(n)], (w, h)


def windows(times, good, min_len=0.75):
    out, start = [], None
    for t, g in zip(times, good):
        if g and start is None:
            start = t
        if not g and start is not None:
            if t - start >= min_len:
                out.append([round(start, 2), round(t, 2)])
            start = None
    if start is not None and times and times[-1] + 0.25 - start >= min_len:
        out.append([round(start, 2), round(times[-1] + 0.25, 2)])
    return out


def contact_sheets(path, outdir, meta):
    os.makedirs(outdir, exist_ok=True)
    tw = 240
    th = int(tw * meta["height"] / max(meta["width"], 1))
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={1/STEP},scale={tw}:{th}", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    n = len(raw) // (tw * th * 3)
    frames = np.frombuffer(raw[: n * tw * th * 3], np.uint8).reshape(n, th, tw, 3)
    font = ImageFont.truetype(FONT, 22) if os.path.exists(FONT) else ImageFont.load_default()
    per = COLS * 4
    sheets = []
    for s in range(0, n, per):
        chunk = frames[s:s + per]
        rows = (len(chunk) + COLS - 1) // COLS
        sheet = Image.new("RGB", (COLS * (tw + 6) + 6, rows * (th + 6) + 6), (20, 20, 20))
        d = ImageDraw.Draw(sheet)
        for i, fr in enumerate(chunk):
            x, y = 6 + (i % COLS) * (tw + 6), 6 + (i // COLS) * (th + 6)
            sheet.paste(Image.fromarray(fr), (x, y))
            label = f"{(s + i) * STEP:.1f}s"
            d.rectangle([x, y, x + 8 + 13 * len(label), y + 30], fill=(0, 0, 0))
            d.text((x + 4, y + 3), label, font=font, fill=(255, 230, 0))
        p = os.path.join(outdir, f"sheet_{len(sheets):02d}.jpg")
        sheet.save(p, quality=82)
        sheets.append(p)
    return sheets


def full_stills(path, outdir, meta):
    os.makedirs(outdir, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", "fps=1", "-q:v", "3",
                    os.path.join(outdir, "t%03d.jpg")])
    # ffmpeg numbers from 1 at t=0.5-ish; rename to whole seconds
    files = sorted(f for f in os.listdir(outdir) if f.startswith("t"))
    for i, f in enumerate(files):
        os.replace(os.path.join(outdir, f), os.path.join(outdir, f"s{i:03d}.jpg"))


def analyze(path, out_root):
    base = os.path.splitext(os.path.basename(path))[0]
    h = hashlib.sha1(open(path, "rb").read(1 << 20)).hexdigest()[:6]
    cid = "".join(c if c.isalnum() else "_" for c in base)[:40] + "_" + h
    od = os.path.join(out_root, cid)
    os.makedirs(od, exist_ok=True)
    meta = probe(path)
    frames, _ = small_frames(path)
    times, sharp, bright, motion = [], [], [], []
    prev = None
    for t, f in frames:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        times.append(round(t, 2))
        sharp.append(float(cv2.Laplacian(g, cv2.CV_64F).var()))
        bright.append(float(g.mean()))
        motion.append(0.0 if prev is None else float(cv2.absdiff(g, prev).mean()))
        prev = g
    sh = np.array(sharp) if sharp else np.zeros(1)
    mo = np.array(motion) if motion else np.zeros(1)
    med_m = float(np.median(mo)) if len(mo) else 0
    cuts = [times[i] for i in range(1, len(mo)) if mo[i] > max(28, 4 * (med_m + 1))]
    good = [(s >= 0.55 * float(np.median(sh))) and (m < max(18, 3 * (med_m + 1))) and 25 < b < 235
            for s, m, b in zip(sharp, motion, bright)]
    stats = {
        "clip_id": cid, "file": os.path.abspath(path), **meta, "audio": loudness(path) if meta["has_audio"] else None,
        "vertical": meta["height"] > meta["width"],
        "hard_cuts": cuts,
        "steady_windows": windows(times, good),
        "per_quarter_second": {"t": times, "sharpness": [round(x, 1) for x in sharp],
                                "brightness": [round(x, 1) for x in bright], "motion": [round(x, 2) for x in motion]},
    }
    try:
        sys.path.insert(0, HERE)
        from find_text import detect
        stats["burned_text"] = detect(path)  # [{t0,t1,box}] in 1080x1920 output px; cover with "plate"
    except Exception as e:  # never block analysis on this
        stats["burned_text"] = {"error": str(e)}
    stats["sheets"] = contact_sheets(path, od, meta)
    full_stills(path, os.path.join(od, "frames"), meta)
    json.dump(stats, open(os.path.join(od, "stats.json"), "w"), indent=1)
    return stats


def main():
    out = sys.argv[1]
    paths = []
    for a in sys.argv[2:]:
        if os.path.isdir(a):
            paths += [os.path.join(a, f) for f in sorted(os.listdir(a)) if f.lower().endswith(VIDEO_EXT)]
        else:
            paths.append(a)
    os.makedirs(out, exist_ok=True)
    res = []
    for p in paths:
        s = analyze(p, out)
        flag = "" if s["vertical"] else "  (NOT vertical)"
        print(f"✓ {s['clip_id']}: {s['duration']:.1f}s {s['width']}x{s['height']} "
              f"steady={s['steady_windows']} cuts={s['hard_cuts']}{flag}")
        if s.get("burned_text"):
            print(f"   burned-in text: {s['burned_text']}")
        res.append({k: s[k] for k in ("clip_id", "file", "duration", "width", "height", "steady_windows", "hard_cuts",
                                       "burned_text", "sheets")})
    json.dump(res, open(os.path.join(out, "analysis.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
