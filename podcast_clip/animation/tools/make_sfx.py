"""Synthesise a clean SFX set (48 kHz stereo WAV) for the edit.
Each file's hit point (peak) is documented in PEAKS so cues can be aligned: start = cue - peak.
"""
import json, os, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
OUT = sys.argv[1] if len(sys.argv) > 1 else 'public/sfx'
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)
t_ = lambda d: np.arange(int(d * SR)) / SR

def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype='band', fs=SR, output='sos'), x)
def lp(x, hi, order=2):
    return sosfilt(butter(order, hi, btype='low', fs=SR, output='sos'), x)
def hp(x, lo, order=2):
    return sosfilt(butter(order, lo, btype='high', fs=SR, output='sos'), x)
def sweep_filter(noise, f0, f1, env, steps=60):
    """band-pass noise whose centre moves f0->f1 (log), block-processed."""
    out = np.zeros_like(noise); n = len(noise); b = n // steps
    for i in range(steps):
        c = f0 * (f1 / f0) ** (i / (steps - 1))
        seg = slice(max(0, i * b - 2000), min(n, (i + 1) * b))
        y = bp(noise[seg], c * 0.55, min(c * 1.8, SR / 2 - 100))
        s0 = i * b - seg.start
        out[i * b:(i + 1) * b] = y[s0:s0 + b][: len(out[i * b:(i + 1) * b])]
    return out * env

def save(name, x, peak, stereo_w=0.0):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    # gentle fade edges
    f = min(len(x) // 20, 480); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    if stereo_w:
        d = int(0.0006 * SR); l = x; r = np.concatenate([np.zeros(d), x[:-d]]) * (1 - stereo_w * 0.2)
        st = np.stack([l, r], 1)
    else:
        st = np.stack([x, x], 1)
    wavfile.write(os.path.join(OUT, name + '.wav'), SR, (st * 32767).astype(np.int16))
    PEAKS[name] = round(peak, 3)

PEAKS = {}

# whoosh: noise swell, band sweeps up then down, peak at 0.32 s
d = 0.7; t = t_(d); n = rng.normal(0, 1, len(t))
env = np.exp(-((t - 0.32) / 0.13) ** 2)
x = sweep_filter(n, 400, 3200, env)
save('whoosh', x, 0.32, 0.6)

# soft whoosh (shorter, lighter) for word/asset slides
d = 0.45; t = t_(d); n = rng.normal(0, 1, len(t))
env = np.exp(-((t - 0.2) / 0.08) ** 2)
save('whoosh_soft', sweep_filter(n, 900, 4500, env) * 0.7, 0.2, 0.6)

# riser: noise + rising tone, ends at 1.2 s (peak = end)
d = 1.2; t = t_(d); n = rng.normal(0, 1, len(t))
env = (t / d) ** 2.2
noise = sweep_filter(n, 300, 6000, env)
ph = 2 * np.pi * np.cumsum(180 * (6) ** (t / d)) / SR
tone = (np.sin(ph) + 0.5 * np.sin(2 * ph)) * env * 0.35
save('riser', noise + tone, 1.18, 0.5)

# impact: sub boom + body thump + noise crack, hit at 0.0 (attack 5 ms)
d = 1.3; t = t_(d)
f = 38 + 70 * np.exp(-t * 18)
sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
body = lp(rng.normal(0, 1, len(t)), 900) * np.exp(-t * 14) * 0.9
crack = hp(rng.normal(0, 1, len(t)), 2500) * np.exp(-t * 45) * 0.35
att = np.minimum(1, t / 0.005)
save('impact', (sub * 1.4 + body + crack) * att, 0.0)

# big final boom with tonal ring (ref end hit: boom + ~700 Hz bell tail)
d = 2.6; t = t_(d)
f = 34 + 60 * np.exp(-t * 14)
sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
ring = sum(a * np.sin(2 * np.pi * fr * t) for fr, a in [(700, 0.3), (1403, 0.12), (2110, 0.06)]) * np.exp(-t * 1.4)
body = lp(rng.normal(0, 1, len(t)), 700) * np.exp(-t * 10)
save('boom_ring', (sub * 1.5 + ring + body * 0.8) * np.minimum(1, t / 0.006), 0.0)

# pop: short pitched blip, hit at 0.0
d = 0.16; t = t_(d)
f = 900 * np.exp(-t * 22) + 380
x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 34) + hp(rng.normal(0, 1, len(t)), 3000) * np.exp(-t * 200) * 0.2
save('pop', x, 0.0)

# paper: crinkly band-limited crackle, centre 0.18 s
d = 0.45; t = t_(d)
cr = rng.normal(0, 1, len(t)) * (rng.random(len(t)) < 0.06)
x = bp(cr + 0.15 * rng.normal(0, 1, len(t)), 1500, 9000) * np.exp(-((t - 0.18) / 0.11) ** 2)
save('paper', x, 0.18, 0.4)

# tape: quick sticky rip, hit at 0.03
d = 0.25; t = t_(d)
x = bp(rng.normal(0, 1, len(t)), 2000, 8000) * np.exp(-((t - 0.06) / 0.04) ** 2) + lp(rng.normal(0, 1, len(t)), 400) * np.exp(-t * 60) * 0.6
save('tape', x, 0.03)

# tick (counter digit / clock), hit at 0
d = 0.06; t = t_(d)
save('tick', np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 160) + hp(rng.normal(0, 1, len(t)), 4000) * np.exp(-t * 400) * 0.4, 0.0)

# sparkle: shimmering high chime, hit at 0.01
d = 0.9; t = t_(d)
x = sum(np.sin(2 * np.pi * fr * t) * np.exp(-t * dec) * a for fr, dec, a in [(2637, 5, 0.5), (3520, 6, 0.4), (4186, 8, 0.3), (5274, 10, 0.25)])
x *= 1 + 0.4 * np.sin(2 * np.pi * 18 * t)
save('sparkle', x * np.minimum(1, t / 0.01), 0.01, 0.8)

# click (mouse), hit at 0
d = 0.08; t = t_(d)
save('click', hp(rng.normal(0, 1, len(t)), 1500) * np.exp(-t * 300) + np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 250) * 0.5, 0.0)

# typing: 1.6 s of soft key taps (~11/s)
d = 1.6; t = t_(d); x = np.zeros(len(t))
k = 0.0
while k < d - 0.08:
    i = int(k * SR); seg = t_(0.05)
    tap = (hp(rng.normal(0, 1, len(seg)), 1800) * np.exp(-seg * 220) + np.sin(2 * np.pi * (900 + rng.random() * 300) * seg) * np.exp(-seg * 200) * 0.3)
    x[i:i + len(seg)] += tap * (0.6 + 0.4 * rng.random())
    k += 0.07 + rng.random() * 0.05
save('typing', x, 0.0)

# glitch (invert flash): bit-crushed buzz, hit at 0
d = 0.18; t = t_(d)
sq = np.sign(np.sin(2 * np.pi * 160 * t)) * 0.5 + rng.normal(0, 1, len(t)) * 0.5
sq = np.round(sq * 4) / 4
save('glitch', bp(sq, 300, 7000) * np.exp(-t * 18), 0.0)

json.dump(PEAKS, open(os.path.join(OUT, 'peaks.json'), 'w'), indent=1)
print(PEAKS)
