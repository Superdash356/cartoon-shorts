#!/usr/bin/env python3
"""Soft original music bed for silent (no-voice) reels: warm pad + music-box plucks. usage: make_bed.py OUT.wav SECONDS [seed]"""
import sys, wave
import numpy as np
SR = 48000
out, dur = sys.argv[1], float(sys.argv[2])
rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
n = int(SR * dur)
mix = np.zeros(n + SR * 3)
f = lambda m: 440 * 2 ** ((m - 69) / 12)
chords = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 55, 60, 64], [55, 59, 62, 67]]  # Am7 F C G
beat = 60 / 96
t0, c = 0.0, 0
while t0 < dur:
    ch, L = chords[c % 4], beat * 4
    t = np.arange(int(SR * L * 1.1)) / SR
    env = np.minimum(1, t / 0.25) * np.minimum(1, np.maximum(0, (L * 1.1 - t) / 0.4))
    pad = sum(np.sin(2 * np.pi * f(m - 12) * t) + 0.3 * np.sin(4 * np.pi * f(m - 12) * t) for m in ch) * env * 0.05
    i = int(t0 * SR); e = min(len(mix), i + len(pad)); mix[i:e] += pad[:e - i]
    for k in range(8):
        m = ch[[0, 2, 1, 3, 2, 3, 1, 2][k]] + 12 + (12 if rng.random() < 0.2 else 0)
        tt = np.arange(int(SR * 1.2)) / SR
        p = (np.sin(2 * np.pi * f(m) * tt) + 0.35 * np.sin(2 * np.pi * f(m) * 3 * tt) * np.exp(-tt * 9)) * np.exp(-tt * 4.5) * 0.16
        j = int((t0 + k * beat / 2) * SR); e = min(len(mix), j + len(p)); mix[j:e] += p[:e - j]
    t0 += L; c += 1
mix = mix[:n]
mix[-int(SR * .4):] *= np.linspace(1, 0, int(SR * .4))
mix = np.tanh(mix / np.abs(mix).max() * 0.9)
w = wave.open(out, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 30000).astype("<i2").tobytes()); w.close()
