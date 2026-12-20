#!/usr/bin/env python3
"""Synthesise the meme SFX pack (no downloads, no licences): writes OUTDIR/<name>.wav
  vine_boom, record_scratch, whoosh, gross_buzz, impact, ding, phonk_loop (8 bars, 140 bpm)
usage: make_sfx_pack.py OUTDIR"""
import os, sys, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(3)


def save(path, x, stereo_width=0):
    x = x / (np.abs(x).max() + 1e-9) * 0.95
    st = np.stack([x, np.roll(x, stereo_width)], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())


def t_(d): return np.arange(int(d * SR)) / SR


def lp(x, a):  # one-pole low-pass, a in (0,1)
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc += a * (v - acc); y[i] = acc
    return y


def vine_boom():
    t = t_(1.3)
    f = 95 * np.exp(-t * 2.2) + 38  # falling bass
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)
    env = np.minimum(1, t / 0.004) * np.exp(-t * 2.6)
    x = np.tanh(2.8 * body * env)  # saturated, "bass boosted"
    click = rng.standard_normal(len(t)) * np.exp(-t * 90) * 0.5
    return x + click


def record_scratch():
    t = t_(0.55)
    n = rng.standard_normal(len(t))
    sweep = np.sin(2 * np.pi * (900 * t - 700 * t ** 2 * 2.5))  # zig pitch
    wob = 0.5 + 0.5 * np.sin(2 * np.pi * 9 * t)
    x = (n * 0.6 + sweep) * wob * np.exp(-t * 3.5)
    x = np.diff(x, prepend=0) * 3  # brighten
    return x


def whoosh():
    t = t_(0.45)
    n = rng.standard_normal(len(t))
    env = np.sin(np.pi * np.clip(t / 0.45, 0, 1)) ** 2
    out = np.zeros_like(n); acc = 0.0
    for i in range(len(n)):  # sweeping low-pass = air moving past
        a = 0.02 + 0.35 * (i / len(n))
        acc += a * (n[i] - acc); out[i] = acc
    return out * env


def gross_buzz():
    t = t_(0.7)
    f = 105 + 6 * np.sin(2 * np.pi * 7 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = 2 * ((ph / (2 * np.pi)) % 1) - 1
    return np.tanh(3 * saw) * np.minimum(1, t / 0.01) * np.exp(-t * 1.6)


def impact():
    t = t_(0.8)
    thump = np.sin(2 * np.pi * (60 * np.exp(-t * 4) + 30) * t) * np.exp(-t * 6)
    crack = rng.standard_normal(len(t)) * np.exp(-t * 25)
    return np.tanh(2 * thump + 0.8 * crack)


def ding():
    t = t_(1.0)
    return sum(a * np.sin(2 * np.pi * 1760 * r * t) for r, a in [(1, 1), (2.01, .4), (3.0, .2)]) * np.exp(-t * 4)


def phonk_loop(bars=8, bpm=140):
    beat = 60 / bpm
    total = bars * 4 * beat
    out = np.zeros(int(total * SR) + SR)

    def put(sig, at, g=1.0):
        i = int(at * SR); out[i:i + len(sig)] += g * sig[: len(out) - i]

    t = t_(0.6)
    kick = np.tanh(3 * np.sin(2 * np.pi * (55 * np.exp(-t * 9) + 45) * t) * np.exp(-t * 4.5))
    t2 = t_(0.25)
    cow = (np.sign(np.sin(2 * np.pi * 562 * t2)) + np.sign(np.sin(2 * np.pi * 845 * t2))) * np.exp(-t2 * 14) * 0.35
    hat = rng.standard_normal(int(0.05 * SR)) * np.exp(-t_(0.05) * 80) * 0.25
    clap = rng.standard_normal(int(0.2 * SR)) * np.exp(-t_(0.2) * 22) * 0.6
    melody = [0, 0, 3, 0, 5, 3, 0, -2]  # semitones, classic phonk cowbell riff feel
    for b in range(bars):
        for s in range(16):
            at = (b * 16 + s) * beat / 4
            if s in (0, 6, 10) or (b % 2 and s == 14):
                put(kick, at, 1.0)
            if s in (4, 12):
                put(clap, at, 0.8)
            if s % 2 == 0:
                put(hat, at, 0.6)
            if s in (0, 3, 6, 8, 11, 14):
                semi = melody[(b * 6 + s) % len(melody)]
                k = 2 ** (semi / 12)
                tt = t_(0.22)
                c = (np.sign(np.sin(2 * np.pi * 562 * k * tt)) + np.sign(np.sin(2 * np.pi * 845 * k * tt))) * np.exp(-tt * 12)
                put(c * 0.3, at)
    return out[: int(total * SR)]


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, fn, w in [("vine_boom", vine_boom, 0), ("record_scratch", record_scratch, 30), ("whoosh", whoosh, 60),
                        ("gross_buzz", gross_buzz, 20), ("impact", impact, 0), ("ding", ding, 20),
                        ("phonk_loop", phonk_loop, 12)]:
        save(os.path.join(out, name + ".wav"), fn(), w)
        print("✓", name)


if __name__ == "__main__":
    main()
