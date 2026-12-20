#!/usr/bin/env python3
"""Cut meme inserts out of reference reels into a reusable meme library.
usage: make_meme_library.py MANIFEST.json OUTDIR
MANIFEST: [{"id","src","t0","t1","what","mood":[...],"use":"...","real_person":bool}]
Writes OUTDIR/<id>.mp4 (720x1280 H.264 + AAC, the meme as it appeared: band + black bars, original audio),
OUTDIR/<id>.jpg (thumbnail) and OUTDIR/memes.json (manifest + duration + caption box to cover)."""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from find_text import detect


def main():
    man = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    lib = []
    for m in man:
        dst = os.path.join(out, m["id"] + ".mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(m["t0"]), "-i", m["src"], "-t", str(m["t1"] - m["t0"]),
                        "-vf", "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,fps=30",
                        "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
                        dst], check=True)
        mid = (m["t1"] - m["t0"]) / 2
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(mid), "-i", dst, "-frames:v", "1", "-vf", "scale=240:-1",
                        os.path.join(out, m["id"] + ".jpg")], check=True)
        boxes = detect(dst, static_ok=True)
        entry = dict(m, file=m["id"] + ".mp4", duration=round(m["t1"] - m["t0"], 2),
                     caption_boxes=boxes,  # their burned-in caption in 1080x1920 px: cover with a plate
                     src=os.path.basename(m["src"]))
        lib.append(entry)
        print(f"✓ {m['id']:22s} {entry['duration']:.2f}s caption={boxes[:1]}")
    json.dump(lib, open(os.path.join(out, "memes.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
