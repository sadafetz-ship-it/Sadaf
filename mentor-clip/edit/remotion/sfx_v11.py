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

# ------------- placement: the user's reference sounds (sfx_ref), peak/hit aligned -------------
import csv
from scipy.signal import resample_poly
REF = 'sfxref/podcast_clip/animation/sfx_ref/'
HIT = {r['file'][:-4]: float(r['hit_at_s_in_file']) for r in csv.DictReader(open(REF + 'sfx_list.csv'))}
_cache = {}
def S(name):
    if name not in _cache:
        sr, x = wav.read(REF + name + '.wav'); x = x.astype(np.float64)
        if x.ndim > 1: x = x.mean(1)
        if sr != SR: x = resample_poly(x, SR // 100 * 1, sr // 100 * 1) if sr % 100 == 0 else resample_poly(x, 160, 147)
        _cache[name] = x
    return _cache[name]
TAKEN = []
def put(name, at, db):                    # hit of the sample lands on `at`
    add(S(name), at, db, pre=HIT[name]); TAKEN.append(at)

put('whoosh', 1.70, -13)                # path rises in
put('paper', 1.77, -12)                 # "you" note
put('paper', 3.13, -11)                 # MENTOR note
put('whoosh_soft', 3.40, -19)
put('whip', 7.20, -11)                  # whip into chess
put('pop', 8.18, -13)                   # THE ONE bubble
put('pop_long', 7.20 + 7/30, -12)        # king lands
put('scribble', 7.20 + 11/30, -20)       # dotted arrow draws
put('whoosh', 9.45, -12)                # computer rises
put('impact', 9.45 + 5/30, -12)              # computer lands
put('pop', 9.62, -15)                   # mentor.exe window
put('typing', 9.80, -22)                # name types
put('riser', 10.87, -14)                # into white flash
put('impact_big', 10.87 + 6/30, -9)     # gift lands on the hill
put('click', 12.17, -18)
put('whoosh_soft', 12.90, -18)
put('whoosh', 14.10, -11)               # spin into castle
put('pop_long', 14.36, -13)
put('whip', 15.80, -14)
for t, h in [(15.80, 0), (16.12, 0), (16.44, 1), (16.64, 0)]:
    put('newspaper' if h else 'paper', t + 0.02, -10 if h else -12)
    if h: put('tape', t + 0.02, -12)
put('impact_big', 16.95, -10)            # CRY
put('whip', 19.85, -14)                 # negative flash
put('impact_big', 19.92, -10)           # NEVER BEFORE stamp
put('whip', 23.00, -13)                 # card slides in
put('impact', 23.70, -12)               # FAMILY
put('whoosh', 24.53 + 0.1, -13)          # speaker cut-out rises from the bottom
put('impact', 24.53 + 9/30, -13)         # ... and lands
put('whoosh', 28.60, -14)
for t in [28.93, 29.65, 30.85]: put('paper', t + 0.02, -12)
put('whoosh_soft', 34.85, -14)          # polaroid drop
put('tape', 34.97, -11)
put('impact_big', 39.70, -10)            # red card
put('pop', 40.15, -17)
put('riser', 44.30, -13)                # into white flash / hands
put('click', 45.04, -20)
put('tape', 44.30 + 6/30, -12)           # hand + man land
put('impact_big', 46.85, -9)             # blackout -> end card
for t, db in [(46.94, -11), (47.40, -11), (47.56, -8)]: put('impact_big', t, db)


# ------------- text sounds from the ADHD edit: per-word "bloop" on caption words, pop_ui on the hero word -------------
import json as _json
_d = open('edit/src/mentor/data.ts').read(); DATA = _json.loads(_d[_d.index('{'):_d.rindex('}') + 1])
def blip(f0=1000, f1=180, d=0.09, seed=0):
    n = int(SR * d); tt = np.arange(n) / SR; sw = 0.06
    fq = f1 + (f0 - f1) * np.exp(-tt / (sw / 3.2)); ph = 2 * np.pi * np.cumsum(fq) / SR
    e = np.minimum(1, tt / 0.0015) * np.exp(-tt / 0.026)
    body = (np.sin(ph) + 0.22 * np.sin(2 * ph)) * e
    nz = np.random.default_rng(seed).normal(0, 1, n); nz = nz - np.convolve(nz, np.ones(6) / 6, 'same'); nz = np.convolve(nz, np.ones(2) / 2, 'same')
    x = body + nz * np.exp(-tt / 0.0018) * 0.35; x[-int(.01 * SR):] *= np.linspace(1, 0, int(.01 * SR)); return x
BL = [blip(1000 * (0.97 + 0.015 * k), 180 * (0.97 + 0.015 * k), seed=k) for k in range(5)]
_sr, _pu = wav.read('sfxref/pop_ui.wav'); POP = _pu.astype(np.float64).mean(1) if _pu.ndim > 1 else _pu.astype(np.float64)
def free(t): return all(abs(t - x) > 0.15 for x in TAKEN)
k = 0
for c in DATA['cues']:
    first_hero = True
    for w in c['words']:
        t = w['in_f'] / 30
        if w['hero']:
            if first_hero and free(t - 0.1): add(POP, t - 0.28, -10); TAKEN.append(t - 0.1)
            first_hero = False
        elif free(t):
            add(BL[k % 5], t, -21); TAKEN.append(t); k += 1
print('text sounds placed', k)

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
mix = voice + sfx[:, None]                                   # no music (user request)
mix = np.tanh(mix * 1.1) / np.tanh(1.1)                       # gentle limiter
mix = mix / np.abs(mix).max() * 10 ** (-1 / 20)
wav.write('work/mix_v11.wav', SR, (mix * 32767).astype(np.int16))
wav.write('work/sfx_only_v10.wav', SR, (np.clip(sfx, -1, 1) * 32767).astype(np.int16))
print('ok', T, 20 * np.log10(np.sqrt((mix ** 2).mean())))
