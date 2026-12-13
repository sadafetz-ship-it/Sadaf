"""Storyboard of the finished 42 s cut: final look every 0.5 s + shot-by-shot breakdown."""
import os, json, io, base64, html
os.environ["CAPS"] = "captions_40.ass"
import cv2
from PIL import Image, ImageDraw
import mocks2 as M

FPS = 30; N = 1266
R = [(0, 449), (594, 1101), (1264, 1390), (1707, 1891)]
def to42(f):
    o = 0
    for a, b in R:
        if a <= f < b: return f - a + o
        o += b - a

# ---- what the finished video shows at time t (42 s cut) ----
WIN = [  # (t0, t1, id, mock type, n, word, label)
    (1.63, 2.87, "B1", "BROLL", 2, "growing", "B-roll: child arriving"),
    (3.63, 5.00, "B2", "BROLL", 3, "low", "B-roll: working-class street"),
    (12.07, 14.97, "B3", "BROLL", 7, "summer", "B-roll: school hallway + chip 10TH GRADE"),
    (17.93, 18.37, "B4", "BROLL", 10, "poverty", "B-roll: bills on a table"),
    (18.40, 19.67, "B5", "BROLL", 11, "since", "Photo: family arrival"),
    (22.27, 25.80, "G5", "DATA", 13, "education", "Diagram: EDUCATION panel draws on"),
    (25.80, 27.00, "G5", "DATA", 14, "gangs", "Diagram: GANGS panel in red"),
    (27.00, 28.20, "G6", "DATA", 15, "two", "Fork + chip 2 CHOICES"),
    (28.20, 30.63, "G6", "DATA", 16, "double", "Fork: education path lights"),
    (30.63, 31.80, "G6", "DATA", 17, "joining", "Fork: gang path lights red"),
    (34.67, 36.03, "B6", "BROLL", 21, "education", "B-roll: late-night study"),
    (36.83, 39.30, "G7", "TYPE-CARD", 27, "stable", "Type card: stable life / chaos"),
]
def win_at(t):
    for w in WIN:
        if w[0] <= t < w[1]: return w

cap = cv2.VideoCapture("/home/user/Sadaf/clip/clip_40s_captions.mp4")
FR = {}
want_real = set(range(0, N, 15)) | {N - 1}
SH = []
rows = json.load(open("rows_rec.json"))
for r in rows:
    a = to42(r["f0"])
    if a is None: continue
    b = to42(r["f1"]); SH.append(dict(r=r, a=a, b=b))
for s in SH:
    s["keys"] = sorted({min(max(to42(min(max(be["frame"], s["r"]["f0"]), s["r"]["f1"])), s["a"]), s["b"]) for be in s["r"]["beats"]})
    want_real |= {s["a"] + 1, s["b"] - 1, *s["keys"]}
i = 0
while True:
    ok, fr = cap.read()
    if not ok: break
    if i in want_real: FR[i] = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
    i += 1

def final(k):
    t = (k + 0.5) / FPS; w = win_at(t); base = FR[k]
    if w:
        im = M.mock({"n": w[4], "text": ""}, {"type": w[3], "word": w[5], "rec": ""}, base, t)
        if w[2] == "B3" and t >= 12.10:
            d = ImageDraw.Draw(im); f = M.B(22)
            d.rounded_rectangle((330, 640, 500, 684), 22, fill=M.INK); d.text((415, 670), "10TH GRADE", font=f, fill=M.ICE, anchor="ms")
        return im.resize((270, 480), Image.LANCZOS), w
    im = base.copy()
    if 9.70 <= t < 9.80: im = Image.blend(im, Image.new("RGB", im.size, "white"), 0.8)
    if t >= 42.0: im = Image.new("RGB", im.size, "black")
    if k <= 41:
        big = im.resize((1080, 1920))
        def paint(dd, mask=False):
            dd.text((96, 330), "Education", font=M.B(130), fill=255 if mask else (255, 255, 255), anchor="ls")
            if mask: dd.text((96, 470), "or a gang?", font=M.B(130), fill=255, anchor="ls")
        M.glow(big, paint, 16, 130); paint(ImageDraw.Draw(big)); M.draw_grad(ImageDraw.Draw(big), 96, 470, "or a gang?", M.B(130))
        im = big
    return im.resize((270, 480), Image.LANCZOS), None

def uri(im):
    b = io.BytesIO(); im.save(b, "JPEG", quality=78); return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
def tc(k): return f"{int(k/FPS//60)}:{k/FPS%60:05.2f}"

strip = []
for k in sorted(set(range(0, N, 15)) | {N - 1}):
    im, w = final(k); strip.append(dict(src=uri(im), f=k, tc=tc(k), lab=(w[2] + " · " + w[6]) if w else "On camera"))

SOUND = [(0, 32.3, "S1 tense music bed"), (32.3, 42.2, "S2 brighter bed")]
CUES = {9.70: "S3 whoosh into the white flash", 12.10: "S4 pop (chip)", 27.00: "S4 pop (chip)", 22.27: "S5 draw-on ticks",
        30.63: "S6 low hit on “gang”", 38.50: "S7 electrical flicker on “chaos”", 41.63: "S8 riser → silence on the blackout"}
GFX = {0.0: "G1 hook title", 5.43: "G2 zoom punch on “clawing”", 9.70: "G3 3-frame white flash", 42.0: "G8 6-frame blackout"}
shots = []
for n, s in enumerate(SH, 1):
    r = s["r"]; a, b = s["a"], s["b"]; t0, t1 = a / FPS, (b + 1) / FPS
    panels = []
    for k, lab in [(a + 1, "IN")] + [(k, "key") for k in s["keys"]] + [(b - 1, "OUT")]:
        im, w = final(k)
        panels.append(dict(src=uri(im), f=k, tc=tc(k), lab=lab + (" · " + w[2] + " " + w[6] if w else ""), kind="plan" if w else "cam"))
    seen = set(); panels = [p for p in panels if not (p["f"] in seen or seen.add(p["f"]))]
    notes = [f"{w[2]} {w[0]:.2f}–{w[1]:.2f} s · {w[6]}" for w in WIN if w[0] < t1 and w[1] > t0]
    notes += [f"{v} at {t:.2f} s" for t, v in {**GFX, **CUES}.items() if t0 <= t < t1]
    notes += [f"{v} (from {a_:.1f} s)" for a_, b_, v in SOUND if t0 <= a_ < t1]
    shots.append(dict(n=n, f0=a, f1=b, t0=round(t0, 2), t1=round(t1, 2), sp=r["speaker"], cam=r["cam"], text=r["text"], panels=panels, notes=notes))
json.dump(dict(strip=strip, shots=shots), open("sb42.json", "w"))
print(len(strip), "strip frames;", len(shots), "shots;", sum(len(s["panels"]) for s in shots), "panels")
