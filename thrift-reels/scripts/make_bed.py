#!/usr/bin/env python3
"""Soft original music bed for silent (no-voice) reels: warm pad + music-box plucks. usage: make_bed.py OUT.wav SECONDS [seed] [ambient]
"ambient" = slow, dreamy version: long piano notes, airy choir-like pad, sub-bass, soft half-time beat."""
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
if "ambient" in sys.argv:
    mix[:] = 0
    B = 60 / 72; t0 = 0.0; c = 0
    def add(x, at):
        i = int(at * SR); e = min(len(mix), i + len(x))
        if e > i: mix[i:e] += x[:e - i]
    while t0 < dur:
        ch, L = [[57, 64, 67, 71], [53, 60, 64, 69], [48, 55, 64, 67], [55, 62, 66, 71]][c % 4], B * 4
        t = np.arange(int(SR * (L + 1.2))) / SR
        env = np.minimum(1, t / 0.9) * np.minimum(1, np.maximum(0, (L + 1.2 - t) / 1.2))
        pad = np.zeros_like(t)
        for m in ch:
            for d in (-0.08, 0.0, 0.08):  # slow vibrato + detune = airy "ooh" pad
                ph = 2 * np.pi * f(m + d) * t + 0.12 * np.sin(2 * np.pi * 4.6 * t + d * 20)
                pad += np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
        add(pad * env * 0.022, t0)
        add(np.sin(2 * np.pi * f(ch[0] - 24) * t) * env * 0.16, t0)
        for k, (b, m) in enumerate([(0, ch[2] + 12), (1.5, ch[3] + 12), (2.5, ch[1] + 12), (3.25, ch[2] + 12)]):
            tt = np.arange(int(SR * 2.6)) / SR
            note = sum(np.sin(2 * np.pi * f(m) * h * tt) * np.exp(-tt * (1.5 + h)) / h ** 1.6 for h in (1, 2, 3, 4))
            for e_, g in ((0, .15), (.33, .05), (.66, .025)):  # little echo
                add(note * g * np.minimum(1, tt / 0.006), t0 + b * B + e_)
        for b in (0, 2.5):
            tt = np.arange(int(SR * .35)) / SR
            add(np.sin(2 * np.pi * (48 * tt + 9 * (1 - np.exp(-tt * 28)))) * np.exp(-tt * 11) * 0.3, t0 + b * B)
        tt = np.arange(int(SR * .2)) / SR
        add(np.convolve(rng.normal(size=len(tt)), np.ones(5) / 5, "same") * np.exp(-tt * 26) * 0.16, t0 + 2 * B)
        t0 += L; c += 1
mix = mix[:n]
mix[-int(SR * .4):] *= np.linspace(1, 0, int(SR * .4))
mix = np.tanh(mix / np.abs(mix).max() * 0.9)
w = wave.open(out, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 30000).astype("<i2").tobytes()); w.close()
