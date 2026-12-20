#!/usr/bin/env python3
"""Render big Noto emoji PNGs (Apache-2.0) from the @svgmoji/noto sprite for meme stickers.
usage: make_emoji.py SPRITE_all.svg OUTDIR [SIZE] HEX [HEX ...]   (HEX like 1F480 or 1F62E-200D-1F4A8)"""
import os, re, subprocess, sys


def main():
    sprite, out, *rest = sys.argv[1:]
    size = 512
    if rest and rest[0].isdigit():
        size, rest = int(rest[0]), rest[1:]
    s = open(sprite, encoding="utf-8").read()
    os.makedirs(out, exist_ok=True)
    for code in rest:
        m = re.search(r'<svg[^>]*\bid="' + re.escape(code) + r'"[^>]*>', s)
        if not m:
            print("missing", code); continue
        i = m.start(); depth = 0; j = i
        for t in re.finditer(r"<svg\b|</svg>", s[i:]):  # find matching close of this nested svg
            depth += 1 if t.group().startswith("<svg") else -1
            if depth == 0:
                j = i + t.end(); break
        svg = s[i:j]
        if "xmlns:xlink" not in svg[:300]:
            svg = svg.replace("<svg ", '<svg xmlns:xlink="http://www.w3.org/1999/xlink" ', 1)
        tmp = os.path.join(out, code + ".svg")
        open(tmp, "w").write(svg)
        subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), tmp, "-o", os.path.join(out, code + ".png")], check=True)
        os.remove(tmp)
        print("✓", code)


if __name__ == "__main__":
    main()
