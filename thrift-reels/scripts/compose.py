#!/usr/bin/env python3
"""Assemble a faceless reel from a JSON spec.

Video: background clips (AI footage, upscaled to 1080x1920 with phone-style grain),
app-screen overlays rendered by render.mjs (transparent .webm) on a blurred clip,
FoodGauge-style white hook boxes and word-chunk captions.
Audio: each clip's own ambience (quiet) + voiceover lines placed at their times.

usage: python3 compose.py spec.json out.mp4
"""
import json, os, subprocess, sys, tempfile, wave

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
FONTS = os.path.join(SKILL, "kit", "templates", "fonts")
BOLD = os.path.join(FONTS, "Inter_700Bold.ttf")

EMOJI_DIR = os.path.join(SKILL, "kit", "templates", "emoji")


def is_emoji(ch):
    o = ord(ch)
    return o >= 0x2190 and (o >= 0x1F000 or 0x2600 <= o <= 0x27BF or 0x2190 <= o <= 0x2BFF)


def runs(text):
    """Split text into (is_emoji, str) runs; variation selectors stick to their emoji."""
    out = []
    for ch in text:
        if ord(ch) in (0xFE0F, 0x200D) and out and out[-1][0]:
            out[-1] = (True, out[-1][1] + ch)
            continue
        e = is_emoji(ch)
        if out and out[-1][0] == e and not e:
            out[-1] = (e, out[-1][1] + ch)
        else:
            out.append((e, ch))
    return out


def emoji_img(seq, size):
    cps = [f"{ord(c):x}" for c in seq]
    for name in ("-".join(cps), "-".join(c for c in cps if c != "fe0f"), cps[0]):
        f = os.path.join(EMOJI_DIR, name + ".png")
        if os.path.exists(f):
            return Image.open(f).convert("RGBA").resize((size, size), Image.LANCZOS)
    return None


def measure(draw, text, font):
    size = font.size
    w = 0
    for e, r in runs(text):
        w += int(size * 1.08) if e else draw.textlength(r, font=font)
    return w


def draw_rich(img, draw, xy, text, font, **kw):
    x, y = xy
    size = font.size
    for e, r in runs(text):
        if e:
            em = emoji_img(r, size)
            if em is not None:
                img.alpha_composite(em, (int(x + size * 0.04), int(y + size * 0.12)))
            x += int(size * 1.08)
        else:
            draw.text((x, y), r, font=font, **kw)
            x += draw.textlength(r, font=font)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit(f"command failed: {' '.join(cmd[:6])} ...")
    return r


def wav_len(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def wrap(draw, text, font, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if measure(draw, trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_png(path, text, style, y_frac):
    """Full-frame transparent PNG with one text element."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if style in ("box", "red"):  # Instagram-native rounded box (white/black, or red/white CTA)
        font = ImageFont.truetype(BOLD, 62)
        lines = wrap(d, text, font, W - 260)
        lh, pad_x, pad_y = 78, 34, 22
        widths = [measure(d, l, font) for l in lines]
        y = int(H * y_frac)
        for i, (l, lw) in enumerate(zip(lines, widths)):
            x0 = (W - lw) / 2 - pad_x
            y0 = y + i * lh - pad_y // 2
            d.rounded_rectangle([x0, y0, x0 + lw + 2 * pad_x, y0 + lh + 4], radius=18,
                                fill=(255, 255, 255, 255) if style == "box" else (232, 33, 39, 255))
        for i, (l, lw) in enumerate(zip(lines, widths)):
            draw_rich(img, d, ((W - lw) / 2, y + i * lh), l, font,
                      fill=(0, 0, 0, 255) if style == "box" else (255, 255, 255, 255))
    else:  # caption: white bold with black outline
        font = ImageFont.truetype(BOLD, 74)
        lines = wrap(d, text, font, W - 200)
        lh = 92
        y = int(H * y_frac)
        for i, l in enumerate(lines):
            lw = measure(d, l, font)
            draw_rich(img, d, ((W - lw) / 2, y + i * lh), l, font, fill=(255, 255, 255, 255),
                      stroke_width=7, stroke_fill=(0, 0, 0, 255))
    img.save(path, compress_level=1)


def caption_chunks(text, t0, dur, words_per=3):
    words = text.split()
    chunks = [" ".join(words[i:i + words_per]) for i in range(0, len(words), words_per)]
    total = sum(len(c) + 1 for c in chunks)
    out, t = [], t0
    for c in chunks:
        d = dur * (len(c) + 1) / total
        out.append((c, t, t + d))
        t += d
    return out


# result.png areas at 1080x1920: the big value number, and the quick/fair/top price row
COVER_BOXES = [{"box": [80, 928, 720, 118], "text": "$???"},
               {"box": [80, 1288, 920, 62], "text": "?            ?            ?", "size": 0.75}]


def cover_png(spec):
    """Transparent full frame hiding prices. spec: true (default boxes) or a list of {box:[x,y,w,h], text}."""
    boxes = COVER_BOXES if spec is True else spec
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for b in boxes:
        x, y, w, h = b["box"]
        d.rounded_rectangle([x, y, x + w, y + h], radius=22, fill=(24, 27, 24, 255))
        font = ImageFont.truetype(os.path.join(FONTS, "JetBrainsMono_700Bold.ttf"), int(h * b.get("size", 0.66)))
        d.text((x + 20, y + h / 2), b.get("text", "$???"), font=font, fill=(212, 255, 58, 255), anchor="lm")
    p = tempfile.mktemp(suffix=".png")
    img.save(p, compress_level=1)
    return p


GRADE = ("scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,"
         "unsharp=5:5:0.5,noise=alls=4:allf=t,setsar=1,fps=30,format=yuv420p")


def fit_text(draw, text, max_w, max_h, start=78, min_size=30):
    """Largest Inter Bold size whose wrapped lines fit inside max_w x max_h."""
    size = start
    while size >= min_size:
        f = ImageFont.truetype(BOLD, size)
        lines = wrap(draw, text, f, max_w)
        lh = int(size * 1.22)
        if len(lines) * lh <= max_h and all(measure(draw, l, f) <= max_w for l in lines):
            return f, lines, lh
        size -= 2
    f = ImageFont.truetype(BOLD, min_size)
    return f, wrap(draw, text, f, max_w), int(min_size * 1.22)


def plate_png(plate):
    """Our own caption that fully covers a burned-in caption: white IG-style plate exactly over box."""
    x, y, w, h = plate["box"]
    pad = plate.get("pad", 10)
    x, y, w, h = x - pad, y - pad, w + 2 * pad, h + 2 * pad
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if plate.get("style") == "meme":  # TikTok-native meme caption: no box, white with dark outline, centred on box
        cx, cy = x + w / 2, y + h / 2
        f, lines, lh = fit_text(d, plate["text"], 940, 260, start=plate.get("max_size", 64))
        ty = cy - len(lines) * lh / 2 + lh * 0.08
        for i, l in enumerate(lines):
            lw = measure(d, l, f)
            draw_rich(img, d, (cx - lw / 2 if lw < 980 else (W - lw) / 2, ty + i * lh), l, f, fill=(255, 255, 255, 255),
                      stroke_width=5, stroke_fill=(0, 0, 0, 230))
        p = tempfile.mktemp(suffix=".png")
        img.save(p, compress_level=1)
        return p
    dark = plate.get("style") == "bar"  # meme caption: black bar, white text (covers a meme's own caption)
    if dark:  # bar spans the meme's full width so it reads as a classic meme strip, not a sticker
        x, w = 0, W
    d.rounded_rectangle([x, y, x + w, y + h], radius=0 if dark else min(28, h // 4),
                        fill=(0, 0, 0, 255) if dark else (255, 255, 255, 255))
    f, lines, lh = fit_text(d, plate["text"], w - 80, h - 24, start=plate.get("max_size", 84 if dark else 76))
    ty = y + (h - len(lines) * lh) / 2 + lh * 0.08
    for i, l in enumerate(lines):
        lw = measure(d, l, f)
        draw_rich(img, d, (x + (w - lw) / 2, ty + i * lh), l, f, fill=(255, 255, 255, 255) if dark else (0, 0, 0, 255))
    p = tempfile.mktemp(suffix=".png")
    img.save(p, compress_level=1)
    return p


REG = os.path.join(FONTS, "Inter_400Regular.ttf")
SEMI = os.path.join(FONTS, "Inter_600SemiBold.ttf")


def lens_scan_png(label="Looking up…", box=None, pill_top=False):
    """Native-looking visual look-up: thin white corner brackets + frosted pill. No brand colours.
    box=[x0,y0,x1,y1] moves the brackets onto the item; pill_top puts the pill above them (keeps the caption spot free)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box or (190, 560, 890, 1360)
    a, wd = 90, 9
    for (x, y, dx, dy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.line([(x, y), (x + dx * a, y)], fill=(255, 255, 255, 235), width=wd)
        d.line([(x, y), (x, y + dy * a)], fill=(255, 255, 255, 235), width=wd)
    f = ImageFont.truetype(SEMI, 40)
    tw = measure(d, label, f)
    px, py = (W - tw) / 2 - 36, (y0 - 120 if pill_top else y1 + 60)
    d.rounded_rectangle([px, py, px + tw + 72, py + 84], radius=42, fill=(30, 30, 32, 190))
    d.text((px + 36, py + 42), label, font=f, fill=(255, 255, 255, 255), anchor="lm")
    p = tempfile.mktemp(suffix=".png")
    img.save(p, compress_level=1)
    return p


def lens_scanline_png(x0=205, x1=875):
    """Soft glowing white scan line spanning the bracket box (animated by the overlay's y)."""
    img = Image.new("RGBA", (W, 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for k, a in [(30, 18), (18, 40), (9, 90), (3, 255)]:  # glow layers, outer to core
        d.rounded_rectangle([x0, 45 - k, x1, 45 + k], radius=k, fill=(255, 255, 255, a))
    # thin "sweep" band above the line, fading upward
    for i in range(40):
        d.line([(x0, 44 - i), (x1, 44 - i)], fill=(255, 255, 255, int(28 * (1 - i / 40))))
    p = tempfile.mktemp(suffix=".png")
    img.save(p, compress_level=1)
    return p


def lens_sheet_png(card, hidden):
    """iOS-style white bottom sheet with the estimate (plain system look, no app theme).
    With card_box=[x,y,w,h] it is instead a compact result card in that spot (e.g. exactly over the caption plate)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if card.get("card_box"):
        x, y, w, h = card["card_box"]
        x, y, w, h = x - 8, y - 8, w + 16, h + 16
        d.rounded_rectangle([x, y, x + w, y + h], radius=40, fill=(255, 255, 255, 250))
        cx = x + 44
        d.text((cx, y + 40), card.get("label", "Estimated resale value"), font=ImageFont.truetype(SEMI, 30),
               fill=(110, 110, 118, 255), anchor="lm")
        val = "$???" if hidden else card["value"]
        d.text((cx - 3, y + h * 0.50), val, font=ImageFont.truetype(BOLD, 100), fill=(17, 17, 17, 255), anchor="lm")
        name = card["name"] + (f" · {card['sub']}" if card.get("sub") and len(card["name"] + card["sub"]) < 40 else "")
        d.text((cx, y + h - 42), name, font=ImageFont.truetype(SEMI, 32), fill=(70, 70, 78, 255), anchor="lm")
        p = tempfile.mktemp(suffix=".png")
        img.save(p, compress_level=1)
        return p
    sh = card.get("height", 470)
    top = H - sh
    d.rounded_rectangle([0, top, W, H + 60], radius=56, fill=(255, 255, 255, 248))
    d.rounded_rectangle([W / 2 - 50, top + 22, W / 2 + 50, top + 34], radius=6, fill=(205, 205, 210, 255))
    x = 64
    d.text((x, top + 82), card.get("label", "Estimated resale value"), font=ImageFont.truetype(SEMI, 36),
           fill=(110, 110, 118, 255), anchor="lm")
    val = "$???" if hidden else card["value"]
    d.text((x - 4, top + 180), val, font=ImageFont.truetype(BOLD, 128), fill=(17, 17, 17, 255), anchor="lm")
    d.text((x, top + 292), card["name"], font=ImageFont.truetype(SEMI, 44), fill=(17, 17, 17, 255), anchor="lm")
    if card.get("sub"):
        d.text((x, top + 352), card["sub"], font=ImageFont.truetype(REG, 36), fill=(110, 110, 118, 255), anchor="lm")
    p = tempfile.mktemp(suffix=".png")
    img.save(p, compress_level=1)
    return p


def zoomed_box(box, seg):
    """Zoom/punch push a burned-in caption up and out of its spot: grow the plate to cover where it lands too."""
    z = seg.get("zoom", 1.0) * (1 + seg.get("punch", 0))
    if z <= 1.001:
        return box
    fx, fy = [v * d for v, d in zip(seg.get("focus", [0.5, 0.5]), (W, H))]
    x, y, w, h = box
    X0, Y0, X1, Y1 = fx + (x - fx) * z, fy + (y - fy) * z, fx + (x + w - fx) * z, fy + (y + h - fy) * z
    X0, Y0, X1, Y1 = min(X0, x) - 14, min(Y0, y) - 14, max(X1, x + w) + 14, max(Y1, y + h) + 14
    X0, Y0, X1, Y1 = max(20, X0), max(20, Y0), min(W - 20, X1), min(H - 20, Y1)
    return [int(X0), int(Y0), int(X1 - X0), int(Y1 - Y0)]


def snap_params(ln):
    """Photo-snap lens (default): the phone 'takes a photo' at snap_at, the frame freezes into a photo
    card (scale photo_scale) and the scanner runs on that still. "snap": false = old live-video scan."""
    if not ln or ln.get("snap") is False:
        return None
    st = ln.get("sheet_at", 0.9)
    return {"at": ln.get("snap_at", round(min(0.25, st / 3), 3)), "s": ln.get("photo_scale", 0.88)}


def shrink_box(b, s):
    """[x0,y0,x1,y1] mapped onto the centred photo card of scale s."""
    return [int(W / 2 + (b[0] - W / 2) * s), int(H / 2 + (b[1] - H / 2) * s),
            int(W / 2 + (b[2] - W / 2) * s), int(H / 2 + (b[3] - H / 2) * s)]


def photo_pngs(s):
    """(alpha mask for the rounded photo, white rounded border ring) for a centred photo card of scale s."""
    pw, ph = int(W * s) // 2 * 2, int(H * s) // 2 * 2
    m = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=40, fill=255)
    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px, py, bw = (W - pw) // 2, (H - ph) // 2, 10
    ImageDraw.Draw(ring).rounded_rectangle([px - bw, py - bw, px + pw + bw, py + ph + bw], radius=48,
                                           outline=(255, 255, 255, 255), width=bw)
    pm, pr = tempfile.mktemp(suffix=".png"), tempfile.mktemp(suffix=".png")
    m.save(pm)
    ring.save(pr, compress_level=1)
    return pm, pr, pw, ph, px, py


def snap_union(box, s):
    """[x,y,w,h] grown to cover the spot both on the live frame and on the shrunk photo card."""
    x, y, w, h = box
    a = shrink_box([x, y, x + w, y + h], s)
    X0, Y0, X1, Y1 = min(x, a[0]), min(y, a[1]), max(x + w, a[2]), max(y + h, a[3])
    return [X0, Y0, X1 - X0, Y1 - Y0]


def clip_overlays(seg, dur):
    """[(png, filter-suffix-for-overlay)] for plates and lens on a clip segment."""
    ov = []
    sp = snap_params(seg.get("lens"))
    plates = seg.get("plate") or []
    if isinstance(plates, dict):
        plates = [plates]
    for pl in plates:
        t0, t1 = pl.get("t0", 0), pl.get("t1", dur + 1)
        if pl.get("style") not in ("meme",) and pl.get("follow_zoom", True):
            pl = dict(pl, box=zoomed_box(pl["box"], seg))
            if sp and t1 > sp["at"]:  # burned caption also shrinks onto the photo card: cover both spots
                pl = dict(pl, box=snap_union(pl["box"], sp["s"]))
        ov.append((plate_png(pl), f"overlay=0:0:enable='between(t,{t0},{t1})'"))
    for st in seg.get("stickers", []):  # meme emoji: pops in at t0 with a tiny scale bounce
        t0, t1 = st.get("t0", 0), st.get("t1", dur + 1)
        ov.append((sticker_png(st), f"overlay=0:0:enable='between(t,{t0},{t1})'"))
    if seg.get("banner_at") is not None:  # App Store GET banner on a plain clip (end card)
        bn = os.environ.get("SFW_BANNER", os.path.join(SKILL, "brand", "appstore_banner.png"))
        ba = seg["banner_at"]
        ov.append((bn, f"overlay=(W-w)/2:'min({seg.get("banner_y", 64)},-220+(t-{ba})/0.25*({seg.get("banner_y", 64)}+220))':enable='gte(t,{ba})'"))
    ln = seg.get("lens")
    if ln:
        st = ln.get("sheet_at", 0.9)
        if sp and ln.get("card_box"):  # result card keeps covering the (grown) caption plate
            ln = dict(ln, card_box=snap_union(ln["card_box"], sp["s"]))
        sb = ln.get("scan_box") or [190, 560, 890, 1360]
        on = f"lt(t,{st})"
        if sp:  # scanner only on the captured photo: brackets follow the item onto the card
            sb = shrink_box(sb, sp["s"])
            on = f"between(t,{sp['at'] + 0.18},{st})"
        ov.append((lens_scan_png(ln.get("scan_label", "Looking up…"), sb, ln.get("pill_top", False)), f"overlay=0:0:enable='{on}'"))
        per = ln.get("scan_period", 0.7)  # line sweeps the bracket box top -> bottom, repeating
        ov.append((lens_scanline_png(sb[0] + 15, sb[2] - 15), f"overlay=0:'{sb[1]}-45+mod(t,{per})/{per}*{sb[3] - sb[1]}':enable='{on}'"))
        if ln.get("banner"):  # funnel: App Store GET banner only on the payoff lens, sliding in at banner_at
            bn = os.environ.get("SFW_BANNER", os.path.join(SKILL, "brand", "appstore_banner.png"))
            ba = ln.get("banner_at", ln.get("reveal_at", st))
            ov.append((bn, f"overlay=(W-w)/2:'min({seg.get("banner_y", 64)},-220+(t-{ba})/0.25*({seg.get("banner_y", 64)}+220))':enable='gte(t,{ba})'"))
        slide = (f"overlay=0:0:enable='gte(t,{st})'" if ln.get("card_box")  # compact card pops in place
                 else f"overlay=0:'if(lt(t,{st}),H,max(0,H*(1-(t-{st})/0.22)))'")
        ra = ln.get("reveal_at")
        if ln.get("hidden") or ra is not None:
            ra = ra if ra is not None else dur + 1
            if ln.get("card_box"):
                ov.append((lens_sheet_png(ln, True), f"overlay=0:0:enable='between(t,{st},{ra})'"))
            else:
                ov.append((lens_sheet_png(ln, True), slide + f":enable='lt(t,{ra})'"))
            if ra < dur:
                ov.append((lens_sheet_png(ln, False), f"overlay=0:0:enable='gte(t,{ra})'"))
        else:
            ov.append((lens_sheet_png(ln, False), slide))
    return ov


def clip_vf(seg):
    """Grade + camera moves for a clip: zoom (+focus point), punch-in, shake, deep-fried meme look."""
    zoom = seg.get("zoom", 1.0)
    punch = seg.get("punch", 0)          # extra zoom that snaps back to `zoom` in 0.18s (snap zoom)
    shake = seg.get("shake", 0)          # px amplitude of a meme shake
    fx, fy = seg.get("focus", [0.5, 0.5])  # where to zoom toward (fractions of the frame)
    if shake and zoom < 1.06:
        zoom = 1.06
    base = "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920"
    if zoom != 1.0 or punch:
        z = f"({zoom}+{punch}*max(0,1-t/0.18))" if punch else f"{zoom}"
        ev = ":eval=frame" if punch else ""
        sx = f"(iw-1080)*{fx}" + (f"+sin(t*53)*{shake}" if shake else "")
        sy = f"(ih-1920)*{fy}" + (f"+cos(t*41)*{shake}" if shake else "")
        base += (f",scale=w='trunc(iw*{z}/2)*2':h='trunc(ih*{z}/2)*2'{ev}:flags=bicubic,"
                 f"crop=1080:1920:x='max(0,min(iw-1080,{sx}))':y='max(0,min(ih-1920,{sy}))'")
    post = ",unsharp=5:5:0.5,noise=alls=4:allf=t"
    if seg.get("deepfry"):  # black & white, crushed, sharpened, grainy reaction-meme look
        post = ",hue=s=0,eq=contrast=1.75:brightness=0.04,unsharp=7:7:2.2,noise=alls=22:allf=t"
    return base + post + ",setsar=1,fps=30,format=yuv420p"


def emoji_png(code):
    p = os.path.join(SKILL, "brand", "emoji_big", code + ".png")
    if not os.path.exists(p):
        raise SystemExit(f"emoji {code} missing: run scripts/make_emoji.py for it")
    return p


def sticker_png(st):
    """Big emoji sticker {emoji: '1F480', x, y (centre px), size, rot}."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    e = Image.open(emoji_png(st["emoji"])).convert("RGBA")
    sz = st.get("size", 360)
    e = e.resize((sz, sz), Image.LANCZOS).rotate(st.get("rot", 0), expand=True, resample=Image.BICUBIC)
    img.alpha_composite(e, (int(st.get("x", W / 2) - e.width / 2), int(st.get("y", H / 2) - e.height / 2)))
    p = tempfile.mktemp(suffix=".png")
    img.save(p, compress_level=1)
    return p


MEME_DIR = os.environ.get("SFW_MEMES", os.path.join(SKILL, "brand", "memes"))


def expand_meme(seg):
    """{type: meme, meme: id, dur, start?, caption?, audio_db?} -> clip segment on the library file.
    Keeps the meme's own sound (boosted over the quiet ambience), covers its burned caption with ours."""
    lib = {m["id"]: m for m in json.load(open(os.path.join(MEME_DIR, "memes.json")))}
    m = lib.get(seg["meme"]) or SystemExit(f"meme {seg['meme']} not in library")
    if isinstance(m, SystemExit):
        raise m
    st = seg.get("start", 0)
    c = dict(seg, type="clip", src=os.path.join(MEME_DIR, m["file"]), start=st,
             src_dur=max(0.1, m["duration"] - st), audio_db=seg.get("audio_db", 11))
    cap = seg.get("caption")
    if cap:  # library memes are pre-cleaned (their caption inpainted out): ours goes where theirs was
        boxes = m.get("caption_boxes") or [{"box": [60, 895, 960, 135]}]
        c["plate"] = [{"box": boxes[0]["box"], "text": cap, "style": seg.get("caption_style", "meme")}] + list(seg.get("plate") or [])
    c.pop("caption", None)
    return c


def segment(seg, base, out, i):
    if seg["type"] == "meme":
        seg = expand_meme(seg)
    dur = seg["dur"]
    src = os.path.join(base, seg["src"])
    vf = clip_vf(seg)
    speed = seg.get("speed", 1.0)
    if speed != 1.0:
        vf = f"setpts=PTS/{speed}," + vf
    silent = ["-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo"]
    enc = ["-t", str(dur), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-ar", "48000", out]
    if seg["type"] == "screen":  # flat full-frame app screen: held PNG or opaque render, optional banner
        sv = "scale=1080:1920,setsar=1,fps=30,format=rgba"
        if src.endswith(".png"):
            vin = ["-loop", "1", "-t", str(dur), "-i", src]
            if seg.get("push"):  # tiny slow push-in so held stills don't feel frozen
                sv = (f"scale=1080:1920,zoompan=z='1+{seg['push']}*on/({dur}*30)':x='iw/2-iw/zoom/2':"
                      f"y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30,setsar=1,format=rgba")
        else:
            vin = ["-ss", str(seg.get("start", 0)), "-t", str(dur), "-i", src]
        fc = f"[0:v]{sv}[s]"
        extra = []
        if seg.get("banner"):
            extra = ["-i", os.environ.get("SFW_BANNER", os.path.join(SKILL, "brand", "appstore_banner.png"))]
            fc += f";[s][2:v]overlay=(W-w)/2:{seg.get('banner_y', 64)}[s2]"
            last = "s2"
        else:
            last = "s"
        if seg.get("cover"):  # hide the value ("$???") until reveal_at seconds into the segment
            cov = cover_png(seg["cover"])
            extra += ["-loop", "1", "-t", str(dur), "-i", cov]
            n = 2 + (1 if seg.get("banner") else 0)
            ra = seg.get("reveal_at", dur + 1)
            fc += f";[{last}][{n}:v]overlay=0:0:enable='lt(t,{ra})'[s3]"
            last = "s3"
        fc += f";[{last}]format=yuv420p[v]"
        run(["ffmpeg", "-y", "-loglevel", "error", *vin, *silent, *extra, "-filter_complex", fc,
             "-map", "[v]", "-map", "1:a", *enc])
        return
    if seg["type"] == "clip":
        vf += ",tpad=stop_mode=clone:stop_duration=10"  # a source shorter than asked never shortens the reel
        vchain = f"[0:v]{vf}[v]"
        if seg.get("mask"):  # blur burned-in text: list of [x,y,w,h] in 1080x1920 output pixels
            parts, cur = [], "b0"
            vchain = f"[0:v]{vf}[b0]"
            for k, (mx, my, mw, mh) in enumerate(seg["mask"]):
                vchain += (f";[{cur}]split[k{k}][c{k}];[c{k}]crop={mw}:{mh}:{mx}:{my},boxblur=28:5,"
                           f"eq=brightness=-0.03[m{k}];[k{k}][m{k}]overlay={mx}:{my}[b{k+1}]")
                cur = f"b{k+1}"
            vchain += f";[{cur}]null[v]"
        ov_in = []
        sp = snap_params(seg.get("lens"))
        if sp:  # shutter flash -> frame freezes -> shrinks to a rounded photo card on a blurred, dimmed copy
            a = sp["at"]
            pm, pr, pw, ph, px, py = photo_pngs(sp["s"])
            ov_in += ["-loop", "1", "-t", str(dur), "-i", pm, "-loop", "1", "-t", str(dur), "-i", pr,
                      "-f", "lavfi", "-t", str(dur), "-i", "color=white:s=1080x1920:r=30"]
            vchain = vchain[: vchain.rfind("[v]")] + "[pin]"
            vchain += (f";[pin]trim=end={max(a, 0.034)},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={dur + 1},"
                       f"split=3[pl][pb][pf];[pb]boxblur=34:3,eq=brightness=-0.28:saturation=0.8[pbg];"
                       f"[pf]scale={pw}:{ph},format=rgba[pf2];[2:v]format=gray,scale={pw}:{ph}[pm];[pf2][pm]alphamerge[pfr];"
                       f"[pbg][pfr]overlay={px}:{py}[pc];[pc][3:v]overlay=0:0[pc2];"
                       f"[pl][pc2]overlay=0:0:enable='gte(t,{a})'[pq];"
                       f"[4:v]format=rgba,fade=t=out:st={a}:d=0.3:alpha=1[fl];"
                       f"[pq][fl]overlay=0:0:enable='between(t,{a},{a + 0.3})'[v]")
        ovs = clip_overlays(seg, dur)
        if ovs:
            first = 2 + len(ov_in) // 6  # each extra input above is 6 argv items
            vchain = vchain[: vchain.rfind("[v]")] + "[o0]"
            for k, (png, f) in enumerate(ovs):
                ov_in += ["-loop", "1", "-t", str(dur), "-i", png]
                vchain += f";[o{k}][{k + first}:v]{f}[o{k + 1}]"
            vchain += f";[o{len(ovs)}]null[v]"
        has_a = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                                "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip()
        if not has_a:
            run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(seg.get("start", 0)), "-t", str(min(dur * speed, seg.get("src_dur", 1e9))), "-i", src,
                 *silent, *ov_in, "-filter_complex", vchain, "-map", "[v]", "-map", "1:a", *enc])
            return
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(seg.get("start", 0)), "-t", str(min(dur * speed, seg.get("src_dur", 1e9))), "-i", src,
             "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo", *ov_in,
             "-filter_complex", vchain + f";[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={seg.get('audio_db', 0)}dB,apad[a0];[1:a][a0]amix=2:duration=first:normalize=0[a]",
             "-map", "[v]", "-map", "[a]", "-t", str(dur), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
             "-c:a", "aac", "-ar", "48000", out])
    elif seg["type"] == "app":  # blurred, darkened clip behind a transparent app overlay
        ov = os.path.join(base, seg["overlay"])
        bg = (f"[0:v]{GRADE},boxblur=18:2,eq=brightness=-0.12[bg];"
              f"[1:v]format=rgba,scale={seg.get('ov_scale', 1080)}:-2[ov];"
              f"[bg][ov]overlay=(W-w)/2:(H-h)/2+{seg.get('ov_y', 0)}:shortest=0[v]")
        run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-ss", str(seg.get("start", 0)), "-t", str(dur), "-i", src,
             "-c:v", "libvpx-vp9", "-ss", str(seg.get("ov_start", 0)), "-t", str(dur), "-i", ov,
             "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo",
             "-filter_complex", bg + ";[0:a]aresample=48000,aformat=channel_layouts=stereo,apad[a0];[2:a][a0]amix=2:duration=first:normalize=0[a]",
             "-map", "[v]", "-map", "[a]", "-t", str(dur), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
             "-c:a", "aac", "-ar", "48000", out])
    else:
        raise SystemExit(f"unknown segment type {seg['type']}")


def main(spec_path, out_path):
    spec = json.load(open(spec_path))
    base = os.path.dirname(os.path.abspath(spec_path))
    tmp = tempfile.mkdtemp(prefix="reel_")

    # 1. segments -> concat
    parts = []
    for i, seg in enumerate(spec["segments"]):
        p = os.path.join(tmp, f"seg{i:02d}.mp4")
        segment(seg, base, p, i)
        parts.append(p)
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    track = os.path.join(tmp, "track.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", track])
    total = sum(s["dur"] for s in spec["segments"])

    # 2. text overlays: hook boxes + captions from voice lines
    overlays = []
    for j, t in enumerate(spec.get("texts", [])):
        p = os.path.join(tmp, f"txt{j:02d}.png")
        text_png(p, t["text"], t.get("style", "box"), t.get("y", 0.16))
        overlays.append((p, t["t0"], t["t1"]))
    voice = []
    for k, v in enumerate(spec.get("voice", [])):
        f = os.path.join(base, v["file"])
        d = wav_len(f)
        voice.append((f, v["t"], d))
        if v.get("caption", True):
            for c, a, b in caption_chunks(v["text"], v["t"], d):
                p = os.path.join(tmp, f"cap{k:02d}_{len(overlays):03d}.png")
                text_png(p, c, "caption", spec.get("caption_y", 0.70))
                overlays.append((p, a, b))

    for k, (c, a, b) in enumerate(spec.get("captions", [])):
        p = os.path.join(tmp, f"capm{k:03d}.png")
        text_png(p, c, "caption", spec.get("caption_y", 0.70))
        overlays.append((p, a, b))

    sfx = list(spec.get("sfx", []))  # [{"file", "t", "db"}]
    if spec.get("auto_sfx", True):
        ching = os.path.join(SKILL, "brand", "cha_ching.wav")
        t0 = 0.0
        for sg in spec["segments"]:
            ln = sg.get("lens")
            sp = snap_params(ln)
            shutter = os.path.join(SKILL, "brand", "sfx", "shutter.wav")
            if sp and os.path.exists(shutter):  # camera click on the photo snap
                sfx.append({"file": shutter, "t": t0 + sp["at"], "db": ln.get("shutter_db", -6)})
            if ln and not ln.get("no_ching") and os.path.exists(ching):  # no_ching: a disappointing first scan
                hid = ln.get("hidden") or ln.get("reveal_at") is not None
                ra = ln.get("reveal_at")
                if not hid:
                    sfx.append({"file": ching, "t": t0 + ln.get("sheet_at", 0.9) + 0.05, "db": ln.get("sfx_db", -9)})
                elif ra is not None and ra < sg["dur"]:
                    sfx.append({"file": ching, "t": t0 + ra - 0.05, "db": ln.get("sfx_db", -4)})  # the big reveal
            t0 += sg["dur"]
    inputs = ["-i", track]
    for p, _, _ in overlays:
        inputs += ["-i", p]
    for f, _, _ in voice:
        inputs += ["-i", f]
    for x in sfx:
        inputs += ["-i", x["file"] if os.path.isabs(x["file"]) else os.path.join(base, x["file"])]

    fc, last = ["[0:v]null[v0]"], "v0"
    for n, (_, a, b) in enumerate(overlays, start=1):
        fc.append(f"[{last}][{n}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{n}]")
        last = f"v{n}"
    amb = spec.get("ambience_db", -14)
    fc.append(f"[0:a]volume={amb}dB[amb]")
    mix = ["[amb]"]
    off = 1 + len(overlays)
    for m, (_, t, _) in enumerate(voice):
        ms = int(t * 1000)
        trim = "silenceremove=start_periods=1:start_threshold=-45dB," if spec["voice"][m].get("trim_lead", True) else ""
        fc.append(f"[{off + m}:a]aresample=48000,aformat=channel_layouts=stereo,{trim}adelay={ms}|{ms},volume={spec.get('voice_db', 2)}dB[vo{m}]")
        mix.append(f"[vo{m}]")
    for q, x in enumerate(sfx):
        ms = int(x["t"] * 1000)
        fc.append(f"[{off + len(voice) + q}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},"
                  f"volume={x.get('db', -6)}dB[fx{q}]")
        mix.append(f"[fx{q}]")
    fc.append(f"{''.join(mix)}amix={len(mix)}:duration=first:normalize=0,alimiter=limit=0.95[aout]")

    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc),
         "-map", f"[{last}]", "-map", "[aout]", "-t", f"{total:.3f}",
         "-map_metadata", "-1", "-map_chapters", "-1", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out_path])
    print(f"✓ {out_path} ({total:.1f}s, {len(overlays)} text overlays, {len(voice)} voice lines, {len(sfx)} sfx)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
