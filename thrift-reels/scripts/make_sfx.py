#!/usr/bin/env python3
"""Synthesise the 'cha-ching' money sound (no downloads needed). usage: make_sfx.py OUT.wav"""
import sys, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(1, t / attack) * np.exp(-t / decay)


def bell(f0, dur, decay, amp=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    partials = [(1, 1.0), (2.76, 0.45), (5.40, 0.25), (8.93, 0.12), (1.003, 0.6)]  # bell-like, slight beat
    s = sum(a * np.sin(2 * np.pi * f0 * r * t) for r, a in partials)
    return amp * s * env(n, 0.002, decay)


def click(dur=0.05, amp=0.9):
    n = int(dur * SR)
    noise = rng.standard_normal(n)
    hp = np.diff(noise, prepend=0)  # brighten
    return amp * hp * env(n, 0.0005, 0.008)


def place(buf, sig, t):
    i = int(t * SR); buf[i:i + len(sig)] += sig[: len(buf) - i]


out = np.zeros(int(1.6 * SR))
place(out, click(0.06, 0.8), 0.0)            # "cha" - drawer latch
place(out, click(0.05, 0.6), 0.045)
place(out, bell(2093, 1.4, 0.38, 0.55), 0.09)  # "ching" C7
place(out, bell(2637, 1.3, 0.30, 0.35), 0.10)  # E7
for k in range(14):                          # coin shimmer
    f = rng.uniform(3500, 7000)
    place(out, bell(f, 0.25, 0.05, rng.uniform(0.04, 0.10)), 0.12 + k * rng.uniform(0.02, 0.05))
out /= np.abs(out).max() * 1.12
stereo = np.stack([out, np.roll(out, 24)], axis=1)  # tiny width
pcm = (stereo * 32767).astype("<i2")
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("✓", sys.argv[1])
