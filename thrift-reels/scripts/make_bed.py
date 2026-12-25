#!/usr/bin/env python3
"""Soft original music bed for silent (no-voice) reels: warm pad + music-box plucks. usage: make_bed.py OUT.wav SECONDS [seed] [ambient|ethereal]
"ethereal" = closest to the angel reel mood: wordless airy voices, synth pads, sub-bass pulses, sparse chimes, no drums (original music).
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
if "ethereal" in sys.argv:
    mix[:] = 0
    B = 60 / 68; L = B * 4; rngE = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 1)
    def put(x, at):
        i = int(at * SR); e = min(len(mix), i + len(x))
        if e > i: mix[i:e] += x[:e - i]
    def voice(m, sec, amp):  # breathy "ooh": harmonics shaped by vowel formants, slow vibrato
        t = np.arange(int(SR * sec)) / SR; f0 = f(m); y = np.zeros_like(t)
        vib = 0.35 * np.sin(2 * np.pi * 5.0 * t) * np.minimum(1, t / 1.2)
        for d in (-0.07, 0.06):
            ph = 2 * np.pi * f0 * 2 ** (d / 12) * t + vib
            for h in range(1, 13):
                fh = f0 * h
                if fh > 4200: break
                g = np.exp(-((fh - 420) / 230) ** 2) + 0.45 * np.exp(-((fh - 900) / 260) ** 2) + 0.07 * np.exp(-((fh - 2600) / 500) ** 2)
                y += (g + 0.02) * np.sin(h * ph + h * d * 40) / h ** 0.35
        env = np.minimum(1, t / 0.9) ** 1.5 * np.minimum(1, np.maximum(0, sec - t) / 1.1) ** 1.5
        return y * env * amp
    chords = [[45, 60, 64, 71], [41, 60, 64, 69], [48, 60, 64, 67], [43, 59, 62, 69]]
    leads = [[76, 74], [72, 76], [79, 76], [74, 71]]
    off = int(rngE.integers(0, 4)); tr = int(rngE.integers(-1, 3)); t0 = 0.0; c = off
    while t0 < dur:
        ch = [m + tr for m in chords[c % 4]]; ld = [m + tr for m in leads[c % 4]]
        t = np.arange(int(SR * (L + 1.4))) / SR
        env = np.minimum(1, t / 0.7) * np.minimum(1, np.maximum(0, L + 1.4 - t) / 1.4)
        pad = sum(np.sin(2 * np.pi * f(m + d) * t) + 0.18 * np.sin(4 * np.pi * f(m + d) * t) for m in ch[1:] for d in (-0.09, 0, 0.09))
        put(pad * env * 0.020 * (0.85 + 0.15 * np.sin(2 * np.pi * 0.23 * t)), t0)
        for b in (0, 1.5, 2):  # deep pulse
            tt = np.arange(int(SR * 1.3)) / SR
            put((np.sin(2 * np.pi * f(ch[0]) * tt) + 0.35 * np.sin(2 * np.pi * f(ch[0]) * 2 * tt)) * np.minimum(1, tt / 0.02) * np.exp(-tt * 2.6) * (0.17 if b == 0 else 0.09), t0 + b * B)
        put(voice(ld[0], B * 2.4, 0.12), t0 + 0.1); put(voice(ld[1], B * 2.4, 0.11), t0 + 2 * B)
        put(voice(ch[2], L + 0.6, 0.03), t0)
        for b, m in ((1, ch[3] + 12), (3.5, ch[2] + 24)):
            tt = np.arange(int(SR * 2.2)) / SR
            put((np.sin(2 * np.pi * f(m) * tt) + 0.4 * np.sin(2 * np.pi * f(m) * 2.76 * tt) * np.exp(-tt * 6)) * np.exp(-tt * 2.4) * np.minimum(1, tt / 0.003) * 0.06, t0 + b * B)
        t0 += L; c += 1
    def hall():
        k = int(SR * 3.0); x = rngE.normal(size=k) * np.exp(-np.arange(k) / SR * 2.0) * np.minimum(1, np.arange(k) / (SR * 0.02))
        x = np.convolve(x, np.ones(4) / 4, "same"); x /= np.sqrt((x ** 2).sum()); N = len(mix) + k
        return np.fft.irfft(np.fft.rfft(mix, N) * np.fft.rfft(x, N), N)[:len(mix)]
    st = np.stack([0.6 * mix + 0.6 * hall(), 0.6 * mix + 0.6 * hall()], 1)[:n]
    st[-int(SR * .4):] *= np.linspace(1, 0, int(SR * .4))[:, None]
    st = np.tanh(st / np.abs(st).max() * 0.9)
    w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 30000).astype("<i2").tobytes()); w.close(); sys.exit()
mix = mix[:n]
mix[-int(SR * .4):] *= np.linspace(1, 0, int(SR * .4))
mix = np.tanh(mix / np.abs(mix).max() * 0.9)
w = wave.open(out, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 30000).astype("<i2").tobytes()); w.close()
