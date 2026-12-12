#!/usr/bin/env python3
"""Render flat, full-screen Scan For Worth app screens from a result.json.

  screens.py RESULT.json OUTDIR scan result [studio] [listing] [listed] [--tag NAME]

Outputs (NAME defaults to the json's basename):
  scan_NAME.mp4      1.2s of the live scan ("Identifying item" -> steps), opaque, 1080x1920
  res_NAME.png       price report, before it scrolls (value range, quick/fair/top, demand)
  studio_NAME.png    before/after studio photo split (needs "studio_photo" in the json)
  listing_NAME.png   listing studio with title + suggested price (platform = listing.platform)
  listed_NAME.png    "listed" status screen

Timings were checked frame by frame; keep them unless a screen looks wrong on the contact check.
Needs CHROME_PATH (setup.sh exports it) and node deps in <skill>/kit.
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.environ.get("SFW_KIT") or os.path.join(os.path.dirname(HERE), "kit")
PRESETS = {
    "scan": ("scan.html", ["--start", "2.4", "--duration", "1.6", "--workers", "1"], "mp4"),
    "result": ("result.html", ["--png", "--t", "2.0"], "png"),
    "studio": ("studio.html", ["--png", "--t", "2.3"], "png"),
    "listing": ("listing.html", ["--png", "--t", "1.95"], "png"),
    "listed": ("listed.html", ["--png", "--t", "1.6"], "png"),
}
PREFIX = {"scan": "scan", "result": "res", "studio": "studio", "listing": "listing", "listed": "listed"}


def main():
    args = sys.argv[1:]
    tag = None
    if "--tag" in args:
        i = args.index("--tag")
        tag = args[i + 1]
        del args[i:i + 2]
    data, out, *which = args
    data = os.path.abspath(data)
    out = os.path.abspath(out)
    tag = tag or os.path.splitext(os.path.basename(data))[0]
    os.makedirs(out, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("CHROME_PATH", "/usr/bin/google-chrome")
    for w in which:
        tpl, extra, ext = PRESETS[w]
        dest = os.path.join(out, f"{PREFIX[w]}_{tag}.{ext}")
        cmd = ["node", "render.mjs", "--template", tpl, "--data", data, "--frame", "full", "--no-taps",
               *extra, "--out", dest]
        r = subprocess.run(cmd, cwd=KIT, env=env, capture_output=True, text=True)
        if r.returncode or not os.path.exists(dest):
            sys.stderr.write(r.stdout[-1500:] + r.stderr[-1500:])
            sys.exit(f"render failed: {w}")
        print("✓", dest)


if __name__ == "__main__":
    main()
