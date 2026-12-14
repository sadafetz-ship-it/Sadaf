"""Synthesised paper turn-over sounds for shot 14 (torn scrap flip). Timings match s14 in inserts.py (frame 846 = 28.20 s)."""
import numpy as np, subprocess, sys
from scipy.signal import butter, sosfilt
SR = 48000; DUR = 42.3
F0 = 846 / 30
rng = np.random.default_rng(7)

def bp(x, lo, hi, order=4): return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(2, f, "high", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)

def flip(dur, size=1.0):
    """paper turning over: airy swoosh (band noise rising then falling in pitch) + crinkly fibre ticks"""
    n = int(dur * SR); t = np.linspace(0, 1, n)
    env = np.sin(np.pi * np.clip(t, 0, 1)) ** 1.6
    noise = rng.normal(0, 1, n)
    swoosh = np.zeros(n)
    # sweep the band centre: 1.2k -> 3.5k -> 1.8k in 6 chunks
    k = 6
    for i in range(k):
        a, b = i * n // k, (i + 1) * n // k
        c = 1200 + 2300 * np.sin(np.pi * (i + 0.5) / k)
        seg = bp(noise, c * 0.55, min(c * 1.9, 20000))[a:b]
        w = np.hanning(b - a) if 0 else np.ones(b - a)
        swoosh[a:b] = seg * w
    swoosh = lp(swoosh, 9000)
    # crinkle: sparse random clicks, high-passed, louder in the middle of the turn
    clicks = (rng.random(n) < 0.004 * size) * rng.normal(0, 1, n)
    clicks = hp(bp(clicks, 2500, 12000, 2), 2000) * 6
    crin = clicks * (0.4 + env)
    out = (0.55 * swoosh * env + 0.35 * crin) * size
    return out

def slap(size=1.0):
    """paper landing on wood: soft broadband pat + a low knock"""
    n = int(0.12 * SR); t = np.arange(n) / SR
    pat = bp(rng.normal(0, 1, n), 400, 6000, 2) * np.exp(-t / 0.018)
    knock = np.sin(2 * np.pi * 140 * t) * np.exp(-t / 0.03) * 0.6
    return (pat * 0.9 + knock) * size

track = np.zeros(int(DUR * SR))
def place(sig, at, gain):
    i = int(at * SR); track[i:i + len(sig)] += sig[:len(track) - i] * gain

place(slap(0.5), F0 + 2 / 30, 0.30)              # sheet drops onto the table
place(flip(0.46, 1.0), F0 + 2 / 30, 0.55)         # corner curl turns it over, top-left -> bottom-right (frames 2-15)
place(slap(0.7), F0 + 15 / 30, 0.35)             # settles
for kk in (4, 7, 10):                            # small scraps curl over and tap
    place(flip(0.24, 0.6), F0 + kk / 30, 0.28)
    place(slap(0.4), F0 + (kk + 7) / 30, 0.22)
place(flip(0.2, 0.8), F0 + 43 / 30, 0.45)        # curls back over at the end
track = track / max(1e-6, np.abs(track).max()) * 0.5     # peak about -6 dBFS before the mix gain
st = np.stack([track, np.roll(track, 24)], 1).astype(np.float32)   # tiny stereo width
open(sys.argv[1], "wb").write(st.tobytes())
