"""Captions v4 (user reference "in the age of / SOCIAL"):
setup line = Playfair Display Italic (lowercase), hero = Anton caps, centred stack.
Every word slides up one by one on its spoken onset from behind a line mask (reference ease-out curve),
then the phrase slides up and out. One ASS event per frame while a word moves, so the curve is exact."""
import json, re
from PIL import ImageFont

FPS = 30
FD = "/tmp/claude-0/s/379116401015/scratchpad/fonts/cap2/"
SER = FD + "PlayfairDisplay-Italic.ttf"; ANT = FD + "Anton-Regular.ttf"
P = json.load(open("caps40c_phr.json"))
WH = json.load(open("words42.json"))            # whisper word starts (for 2nd+ words of a multi-word hero)

CX = 540
# libass sizes a font by usWinAscent+usWinDescent (VSFilter rule): ASS \fs = em * R, line box = \fs, top = box top
R_S, ASC_S, DSC_S = 1.41, 1.159, 0.251          # Playfair Display Italic (per em)
R_H, ASC_H, CAP_H = 1.7334, 2876 / 2048, 1760 / 2048   # Anton
S_EM, S_BASE = 70, 1430                         # setup line: em size (px), baseline y
H_EM_MAX, H_MAXW, S_MAXW = 190, 940, 980
GAP = 16                                        # setup baseline -> hero cap top
DEC = 0.74                                      # word slide: remaining distance x0.74 per frame (lands ~10 f)
LEAD = 2                                        # start 2 f before the spoken onset
OUT = 5                                         # phrase exit frames

def norm(w): return re.sub(r"[^a-z0-9']", "", w.lower())

def hero_times(words, on):
    """first hero word on the hand-tuned onset; later words follow whisper's spacing"""
    ts = [on]
    cand = [(norm(w), s) for w, s, _ in WH]
    for i, w in enumerate(words[1:], 1):
        best = None
        for j, (cw, s) in enumerate(cand):
            if cw == norm(w) and s > on - 0.3 and (best is None or abs(s - on) < abs(best - on)): best = s
        ts.append(max(ts[-1] + 0.1, best if best is not None else ts[-1] + 0.22))
    # whisper's first-word start vs ours: shift later words by the same offset
    w0 = [s for cw, s in cand if cw == norm(words[0]) and abs(s - on) < 0.6]
    if w0 and len(ts) > 1:
        d = on - min(w0, key=lambda s: abs(s - on))
        ts = [ts[0]] + [max(ts[0] + 0.1 * i, t + d) for i, t in enumerate(ts[1:], 1)]
    return ts

def cs(frame): return int(frame * 100 // FPS)
def ts(c): return f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}"

out = []
def ev(f0, f1, layer, style, tags, txt):
    out.append(f"Dialogue: {layer},{ts(cs(f0))},{ts(cs(f1))},{style},,0,0,0,,{{{tags}}}{txt}\n")

def line_layout(words, font):
    sp = font.getlength(" "); ws = [font.getlength(w) for w in words]
    tot = sum(ws) + sp * (len(words) - 1); x = CX - tot / 2; xs = []
    for w in ws: xs.append(x); x += w + sp
    return xs, tot

def word_track(word, x, top, h, f_on, f_end, style, layer, fs, band, extra="\\blur1.2"):
    """slide up from below the line mask (clip = the glyph band), fade in over 4 f; exit: slide up out of the band"""
    b0, b1 = band; h = b1 - b0
    clip = f"\\clip(0,{b0:.0f},1080,{b1:.0f})"
    f0 = max(f_on - LEAD, 0)
    dy0 = h * 0.95
    land = f0 + 16
    fx = f_end - OUT                                       # exit start
    k = f0
    while k < min(land, fx):
        j = k - f0 + 1
        dy = dy0 * DEC ** j; al = min(1.0, j / 4)
        a = f"&H{int(255 * (1 - al)):02X}&"
        ev(k, k + 1, layer, style, f"\\an7\\pos({x:.1f},{top + dy:.1f}){clip}\\fs{fs}\\alpha{a}{extra}", word)
        k += 1
    if k < fx:
        ev(k, fx, layer, style, f"\\an7\\pos({x:.1f},{top:.1f}){clip}\\fs{fs}{extra}", word)
        k = fx
    while k < f_end:                                       # exit: accelerate up out of the band
        r = (k - fx + 1) / OUT
        dy = -dy0 * r ** 2.2; al = 1 - r * 0.6
        a = f"&H{int(255 * (1 - al)):02X}&"
        ev(k, k + 1, layer, style, f"\\an7\\pos({x:.1f},{top + dy:.1f}){clip}\\fs{fs}\\alpha{a}{extra}", word)
        k += 1

for d in P:
    t0, t1 = d["t0"], d["t1"]
    F0, F1 = round(t0 * FPS), round(t1 * FPS)
    setup = [(w.strip().lower(), t0 + r) for w, r in d.get("setup", [])]
    hero_words = d["hero"].strip().upper().split()
    hon = hero_times(d["hero"].strip().split(), t0 + d["on"])
    # hero size: as big as fits
    hem = H_EM_MAX
    while ImageFont.truetype(ANT, hem).getlength(" ".join(hero_words)) > H_MAXW: hem -= 2
    HF = ImageFont.truetype(ANT, hem)
    sem = S_EM
    if setup:
        while ImageFont.truetype(SER, sem).getlength(" ".join(w for w, _ in setup)) > S_MAXW: sem -= 2
        SF = ImageFont.truetype(SER, sem)
        s_top = S_BASE - ASC_S * sem
        band = (S_BASE - 0.80 * sem, S_BASE + 0.30 * sem)
        xs, tot = line_layout([w for w, _ in setup], SF)
        for (w, t), x in zip(setup, xs):
            word_track(w, x, s_top, 0, round(t * FPS), F1, "Setup", 1, round(sem * R_S, 1), band)
    cap_top = S_BASE + GAP
    h_top = cap_top - (ASC_H - CAP_H) * hem
    band = (cap_top - 8, cap_top + CAP_H * hem + 0.16 * hem)
    xs, tot = line_layout(hero_words, HF)
    for w, t, x in zip(hero_words, hon, xs):
        word_track(w, x, h_top, 0, round(t * FPS), F1, "Hero", 2, round(hem * R_H, 1), band)

head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Setup,Playfair Display,66,&H00EEF0F4,&H00FFFFFF,&H58000000,&HA0000000,0,-1,0,0,100,100,0,0,1,2.5,0,7,0,0,0,1
Style: Hero,Anton,176,&H00FFFFFF,&H00FFFFFF,&H80000000,&HA0000000,0,0,0,0,100,100,0,0,1,3.5,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open("captions_v4.ass", "w").write(head + "".join(out))
print(len(out), "events")
