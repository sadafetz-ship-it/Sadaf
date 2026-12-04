"""Original background track for the reel (no samples, all synthesised): 100 BPM, A minor, Am–F–C–G.
Layers: warm detuned pad, sub bass, soft pluck arpeggio, kick/clap/hat groove. Intro pad-only bar, groove from bar 2,
filter opens over the first 4 bars, short breakdown at 'The importance of sound designing' (15.34 s), last bar rings out."""
import numpy as np, soundfile as sf, scipy.signal as sg
SR = 48000; BPM = 100; BEAT = 60 / BPM; DUR = 30.6; N = int(DUR * SR) + SR
t = np.arange(N) / SR
mix = np.zeros((N, 2))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
CH = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]            # Am F C G
ROOT = [45, 41, 36, 43]
bar = 4 * BEAT; nbars = int(np.ceil(DUR / bar)) + 1
def env(n, a, r):
    e = np.ones(n); ai = int(a * SR); ri = int(r * SR)
    e[:ai] = np.linspace(0, 1, ai); e[-ri:] *= np.linspace(1, 0, ri); return e
def put(sig, start, pan=0.0, g=1.0):
    i = int(start * SR); sig = sig[:max(0, N - i)]
    mix[i:i + len(sig), 0] += sig * g * (1 - pan) ** .5; mix[i:i + len(sig), 1] += sig * g * (1 + pan) ** .5
def lp(x, fc):
    b, a = sg.butter(2, min(fc, 20000) / (SR / 2)); return sg.lfilter(b, a, x)
rng = np.random.default_rng(7)
BREAK = (15.34, 16.48)
for b in range(nbars):
    s0 = b * bar; ch = CH[b % 4]; n = int(bar * SR) + int(.4 * SR); tt = np.arange(n) / SR
    # pad: 3 detuned saws per note, low-passed, opening filter over the intro
    pad = np.zeros(n)
    for m in ch + [ch[0] + 12]:
        for d in (-0.08, 0, 0.08):
            f = hz(m) * 2 ** (d / 12); pad += sg.sawtooth(2 * np.pi * f * tt + rng.uniform(0, 6))
    fc = 900 + 1800 * min(1, b / 4)
    pad = lp(pad, fc) * env(n, .10, .40) / 14
    put(pad, s0, -0.25, .9); put(pad * .8, s0 + .012, .25, .9)
    if s0 >= DUR - .2: continue
    # sub bass on beats 1 and 3 (+ pickup)
    for k, off in enumerate((0, 2, 3.5)):
        ln = BEAT * (1.6 if off < 3 else .45); nn = int(ln * SR); tb = np.arange(nn) / SR
        bs = np.sin(2 * np.pi * hz(ROOT[b % 4]) * tb) + .25 * np.sin(4 * np.pi * hz(ROOT[b % 4]) * tb)
        put(bs * env(nn, .01, .12) * .32, s0 + off * BEAT)
    # pluck arpeggio 8ths
    if b >= 1:
        for k in range(8):
            m = (ch + [ch[0] + 12, ch[1] + 12])[[0, 1, 2, 3, 2, 1, 4, 2][k]] + 12
            nn = int(.5 * SR); tp = np.arange(nn) / SR
            pl = (sg.square(2 * np.pi * hz(m) * tp, .3) * .5 + np.sin(2 * np.pi * hz(m) * tp)) * np.exp(-tp * 9)
            put(lp(pl, 3500) * .09, s0 + k * BEAT / 2, .35 if k % 2 else -.35)
    # drums from bar 2
    if b >= 1:
        for k in range(4):
            st = s0 + k * BEAT
            if BREAK[0] - .05 < st < BREAK[1]: continue
            if k in (0, 2):                                            # kick
                nn = int(.35 * SR); tk = np.arange(nn) / SR
                f = 50 + 90 * np.exp(-tk * 30); kick = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tk * 9)
                put(kick * .55, st)
            if k in (1, 3):                                            # soft clap
                nn = int(.25 * SR); tc = np.arange(nn) / SR
                cl = sg.lfilter(*sg.butter(2, [900 / (SR / 2), 4000 / (SR / 2)], 'band'), rng.standard_normal(nn)) * np.exp(-tc * 22)
                put(cl * .22, st, .1)
            for h in (0, .5):                                          # hats
                nn = int(.08 * SR); th = np.arange(nn) / SR
                hh = sg.lfilter(*sg.butter(2, 7000 / (SR / 2), 'high'), rng.standard_normal(nn)) * np.exp(-th * 60)
                put(hh * (.06 if h else .045), st + h * BEAT, -.2 if h else .2)
mix = mix[:int(DUR * SR)]
# gentle master: fade in 0.4 s, fade out last 1.2 s, normalise
fi, fo = int(.4 * SR), int(1.2 * SR)
mix[:fi] *= np.linspace(0, 1, fi)[:, None]; mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix = mix / np.abs(mix).max() * .8
sf.write(__import__('sys').argv[1], mix, SR); print('ok', mix.shape[0] / SR)
