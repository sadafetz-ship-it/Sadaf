"""Synthesise the sound design for the mentor edit and mix it under the voice.
SFX: whoosh / whip / rise / spin, boom, sub drop, pop, paper slap, flash whoomp, glitch, riser, thud, slam.
Music: dark ambient pad (D minor), sidechain-ducked under the voice, ends on a sting at the end card."""
import numpy as np, scipy.io.wavfile as wav
from scipy.signal import butter, sosfilt, lfilter

SR = 48000
rng = np.random.default_rng(7)
_, v = wav.read('work/voice.wav'); v = v.astype(np.float64) / 32768
N = len(v); T = N / SR
sfx = np.zeros(N); mus = np.zeros((N, 2))

def t_(d): return np.arange(int(d * SR)) / SR
def env(n, a, r):                          # attack/decay envelope (seconds)
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)); return e * np.exp(-np.maximum(0, t - a) / r)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, c, o=2): return sosfilt(butter(o, c, 'low', fs=SR, output='sos'), x)
def hp(x, c, o=2): return sosfilt(butter(o, c, 'high', fs=SR, output='sos'), x)
def sweep_noise(d, f0, f1, q=1.2):         # noise through a sweeping band-pass (block-wise)
    n = int(d * SR); x = rng.standard_normal(n); y = np.zeros(n); B = 512
    for i in range(0, n, B):
        fc = f0 * (f1 / f0) ** (i / n); lo, hi = fc / (1 + 1 / q), fc * (1 + 1 / q)
        y[i:i + B] = bp(x[max(0, i - 2048):i + B], max(30, lo), min(SR / 2 - 100, hi))[-len(x[i:i + B]):]
    return y
def norm(x, db): return x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20)
def add(x, at, db, pre=0.0):               # place so that the sound's peak lands at `at` (pre = seconds before peak)
    x = norm(x, db); i = int((at - pre) * SR)
    if i < 0: x = x[-i:]; i = 0
    j = min(N, i + len(x)); sfx[i:j] += x[:j - i]

def whoosh(d=0.45, up=True, f0=300, f1=3500):
    y = sweep_noise(d, f0, f1) if up else sweep_noise(d, f1, f0)
    n = len(y); t = np.linspace(0, 1, n); e = np.sin(np.pi * t ** 0.7) ** 2 if up else np.sin(np.pi * t ** 1.4) ** 2
    return y * e
def whip(d=0.22): y = sweep_noise(d, 600, 6000, 2); t = np.linspace(0, 1, len(y)); return y * (t ** 2) * np.exp(-((t - .85) ** 2) / .01) + y * t ** 6
def boom(d=1.4, f0=70, f1=32):
    t = t_(d); ph = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR
    body = np.sin(ph) * env(len(t), 0.004, 0.45)
    click = hp(rng.standard_normal(len(t)), 1500) * env(len(t), 0.001, 0.012)
    return np.tanh(2.2 * body) + 0.35 * click
def subdrop(d=1.6): t = t_(d); ph = 2 * np.pi * np.cumsum(90 * (28 / 90) ** (t / d)) / SR; return np.tanh(1.8 * np.sin(ph)) * env(len(t), 0.01, 0.7)
def pop(): t = t_(0.09); ph = 2 * np.pi * np.cumsum(900 * (260 / 900) ** (t / .09)) / SR; return np.sin(ph) * env(len(t), 0.001, 0.03) + 0.2 * hp(rng.standard_normal(len(t)), 3000) * env(len(t), 0.0005, 0.004)
def slap(heavy=False):                     # paper note slapped on a desk
    d = 0.25; n = int(d * SR); x = rng.standard_normal(n)
    crack = bp(x, 900, 7000) * env(n, 0.0008, 0.018)
    papery = bp(rng.standard_normal(n), 2500, 9000) * env(n, 0.002, 0.06) * 0.35
    t = t_(d); thump = np.sin(2 * np.pi * (140 if not heavy else 95) * t) * env(n, 0.002, 0.05 if not heavy else 0.12)
    return crack + papery + (0.8 if not heavy else 1.6) * thump
def flash():                               # reverse swell into a bright transient
    d = 0.32; y = sweep_noise(d, 800, 9000, 1.5); n = len(y); t = np.linspace(0, 1, n)
    return y * t ** 3 + np.concatenate([np.zeros(n - 2000), hp(rng.standard_normal(2000), 4000) * np.exp(-np.arange(2000) / 300)]) * 0.8
def glitch():
    d = 0.16; n = int(d * SR); t = t_(d)
    sq = np.sign(np.sin(2 * np.pi * 220 * t)) * (np.floor(t * 60) % 2) + 0.6 * np.sign(np.sin(2 * np.pi * 1330 * t)) * (np.floor(t * 37) % 2 == 0)
    nz = np.round(rng.standard_normal(n) * 3) / 3
    return (0.6 * sq + 0.4 * nz) * env(n, 0.001, 0.08)
def riser(d=0.9): y = sweep_noise(d, 200, 5000, 2); t = np.linspace(0, 1, len(y)); return y * t ** 2.2
def thud(): t = t_(0.35); return np.sin(2 * np.pi * 75 * t) * env(len(t), 0.002, 0.08) + 0.3 * bp(rng.standard_normal(len(t)), 300, 2000) * env(len(t), 0.001, 0.02)
def spin(d=0.4):
    y = sweep_noise(d, 400, 4000, 2); t = np.linspace(0, 1, len(y)); return y * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * t * t)) * np.sin(np.pi * t ** .6) ** 2
def ding(): t = t_(0.9); return sum(np.sin(2 * np.pi * f * t) * a for f, a in [(1568, 1), (2349, .4), (3136, .2)]) * env(len(t), 0.002, 0.25)

# ------------- placement (edit seconds; peaks land on the visual hit) -------------
add(whoosh(0.4), 1.70, -14, pre=0.30)         # path rises in
add(slap(), 1.77, -12)                          # "you" note
add(slap(), 3.13, -11)                          # MENTOR note
add(whoosh(0.35, up=False), 3.40, -20, pre=0.05)
add(whip(), 7.20, -12, pre=0.18)                # whip into chess
add(pop(), 8.18, -14)                           # THE ONE bubble
add(whoosh(0.45, f0=150, f1=2500), 9.45, -13, pre=0.32)   # computer rises
add(boom(1.0, 60, 35), 9.50, -12)
add(pop(), 9.62, -16)                           # mentor.exe window
for i in range(12): add(hp(rng.standard_normal(600), 3000) * env(600, 0.0003, 0.003), 9.82 + i * 0.04, -28)  # soft key ticks while the name types
add(flash(), 10.87, -12, pre=0.30)              # white flash into gift
add(boom(), 10.88, -9)
add(pop(), 12.17, -18)
add(whoosh(0.35, up=False), 12.90, -19, pre=0.05)
add(spin(), 14.10, -12, pre=0.25)               # spin into castle
add(thud(), 14.36, -14)
add(whip(), 15.80, -15, pre=0.18)
for t, h in [(15.80, 0), (16.12, 0), (16.44, 1), (16.64, 0)]: add(slap(bool(h)), t + 0.02, -10 if h else -12)
add(subdrop(1.4), 16.95, -10)                   # CRY
add(glitch(), 19.85, -13)                       # negative flash
add(boom(0.9, 90, 45), 19.92, -11)              # NEVER BEFORE stamp
add(whip(), 23.00, -14, pre=0.18)               # card slides in
add(thud(), 23.70, -13)                         # FAMILY
add(whoosh(0.45, f0=150, f1=2500), 28.60, -15, pre=0.32)
for t in [28.93, 29.65, 30.85]: add(slap(), t + 0.02, -12)
add(whoosh(0.35, up=False, f0=200, f1=3000), 34.80, -15, pre=0.12)   # polaroid drop
add(thud(), 34.97, -12)
add(boom(1.2, 55, 30), 39.70, -10)              # red card
add(pop(), 40.15, -18)
add(riser(0.9), 44.30, -16, pre=0.85)
add(flash(), 44.30, -13, pre=0.30)              # white flash into hands
add(ding(), 45.04, -24)
add(subdrop(1.8), 46.85, -8)                    # blackout → end card
for t, db in [(46.94, -11), (47.40, -11), (47.56, -8)]: add(boom(0.7, 80, 40), t, db)

# ------------- music bed: dark D-minor pad (Dm – Bb – Gm – A) -------------
chords = [[38, 50, 53, 57], [34, 46, 50, 53], [31, 43, 46, 50], [33, 45, 49, 52]]
bar = 4.0; t = np.arange(N) / SR; pad = np.zeros((N, 2))
for ci in range(int(np.ceil(T / bar)) + 1):
    s0 = int(ci * bar * SR); s1 = min(N, int((ci + 1) * bar * SR + 0.8 * SR))
    if s0 >= N: break
    tt = np.arange(s1 - s0) / SR; e = np.minimum(1, tt / 0.8) * np.minimum(1, np.maximum(0, (s1 - s0) / SR - tt) / 0.8)
    for m in chords[ci % 4]:
        f = 440 * 2 ** ((m - 69) / 12)
        for ch, det in [(0, -0.12), (1, 0.12)]:
            ff = f * 2 ** (det / 12); ph = 2 * np.pi * ff * tt
            saw = 2 * ((ff * tt + rng.random()) % 1) - 1
            pad[s0:s1, ch] += (0.5 * np.sin(ph) + 0.25 * saw) * e
for ch in range(2): pad[:, ch] = lp(pad[:, ch], 900, 4)
sub = np.sin(2 * np.pi * 36.7 * t) * 0.3; pulse = (0.6 + 0.4 * np.sin(2 * np.pi * t * 0.5)); pad += (sub * pulse)[:, None]
air = lp(hp(rng.standard_normal(N), 2000), 6000) * 0.03; pad += air[:, None]
# sidechain duck from the voice envelope
vm = np.abs(v.mean(1)); ve = lfilter([1 - np.exp(-1 / (0.08 * SR))], [1, -np.exp(-1 / (0.08 * SR))], vm)
duck = 1 - 0.55 * np.clip(ve / (np.percentile(ve, 90) + 1e-9), 0, 1)
pad *= duck[:, None]
# fades: in 0.6 s, dip to silence in the blackout, then sting
fade = np.ones(N); fade[:int(.6 * SR)] = np.linspace(0, 1, int(.6 * SR))
b0 = int((46.85 - 0.15) * SR); fade[b0:] = 0
pad *= fade[:, None]
pad = pad / np.abs(pad).max() * 10 ** (-24 / 20)
sting = np.zeros(N); st = t_(T - 46.85); sting_sig = sum(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * st) for m in [38, 45, 50, 53, 57]) * env(len(st), 0.01, 0.9)
sting[N - len(st):] = lp(sting_sig, 2500); sting = norm(sting, -20)

# ------------- mix -------------
voice = v * 10 ** (1.5 / 20)
mix = voice + sfx[:, None] + pad + sting[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)                       # gentle limiter
mix = mix / np.abs(mix).max() * 10 ** (-1 / 20)
wav.write('work/mix_v3.wav', SR, (mix * 32767).astype(np.int16))
wav.write('work/sfx_only.wav', SR, (np.clip(sfx, -1, 1) * 32767).astype(np.int16))
print('ok', T, 20 * np.log10(np.sqrt((mix ** 2).mean())))
