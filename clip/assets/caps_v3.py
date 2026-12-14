"""v3 captions: SAME fonts / sizes / colours / positions as captions_40c.ass, new reference-style animation.
Each setup word is its own line so it can blur-rise in on its onset; the hero keeps its gradient and gets
a per-phrase animation (blur-rise, odometer roll, colour-deepen, sliver-grow, dashed strike, neon flicker)."""
import re
from PIL import ImageFont
FPS = 30
src = [l for l in open("captions_40c.ass")]
head = [l for l in src if not l.startswith("Dialogue")]
D = [l for l in src if l.startswith("Dialogue")]
LIGHT = ImageFont.truetype("/tmp/claude-0/s/379116401015/scratchpad/fonts/sat/Satoshi-Light.otf", 57.6)
BOLDP = "/tmp/claude-0/s/379116401015/scratchpad/fonts/sat/Satoshi-Bold.otf"
def t2s(t): h, m, s = t.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)
def ts(x):
    x = max(x, 0); cs = int(round(x * 100)); return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"
f = 1 / FPS
def ms(x): return int(round(x * 1000))

# group setup+hero by start/end
ph = {}
for l in D:
    p = l.split(",", 9); key = (p[1], p[2]); d = ph.setdefault(key, {"t0": t2s(p[1]), "t1": t2s(p[2])})
    tx = p[9].rstrip("\n")
    if p[3] == "Setup":
        d["setup"] = [(m.group(2), int(m.group(1)) / 1000) for m in re.finditer(r"\\t\((\d+),\d+,\\1a&H00&\)\}([^{]+)", tx)]
    else:
        d["fs"] = int(re.search(r"\\fs(\d+)", tx).group(1))
        d["on"] = int(re.search(r"\\t\((\d+),", tx).group(1)) / 1000
        d["chars"] = re.findall(r"\{\\1c(&H[0-9A-F]{6}&)\}(.)", tx)
P = sorted(ph.values(), key=lambda d: d["t0"])
X, SY, HY = 96, 1440, 1575
out = []
def dlg(layer, t0, t1, style, txt): out.append(f"Dialogue: {layer},{ts(t0)},{ts(t1)},{style},,0,0,0,,{txt}\n")

def lighten(c, k):  # &HBBGGRR& toward white by k
    b, g, r = int(c[2:4], 16), int(c[4:6], 16), int(c[6:8], 16)
    L = lambda v: int(v + (255 - v) * k)
    return f"&H{L(b):02X}{L(g):02X}{L(r):02X}&"

for d in P:
    t0, t1 = d["t0"], d["t1"]; dur = t1 - t0
    hero = "".join(c for _, c in d["chars"]).strip()
    E0, E1 = ms(dur - 4 * f), ms(dur)  # exit window (relative)
    # ---- setup words: blur-rise per word (5 f), whole phrase blurs out over 4 f
    x = X
    for w, on in d.get("setup", []):
        a = max(ms(on - 2 * f), 0); b = a + ms(5 * f)
        dlg(1, t0, t1, "Setup", f"{{\\an1\\move({x:.0f},{SY + 16},{x:.0f},{SY},{a},{b})\\fs72\\alpha&HFF&\\blur14\\fscx106\\fscy106"
                                 f"\\t({a},{b},0.5,\\alpha&H00&\\blur5\\fscx100\\fscy100)\\t({E0},{E1},\\alpha&HFF&\\blur14)}}{w.strip()}")
        x += LIGHT.getlength(w.strip() + " ")
    # ---- hero
    a = max(ms(d["on"] - 3 * f), 0)
    fs = d["fs"]; body_final = "".join(f"{{\\1c{c}}}{ch}" for c, ch in d["chars"])
    exitt = f"\\t({E0},{E1},\\alpha&HFF&\\blur18)"
    kind = {"america": "roll", "four,": "roll", "clawing": "deepen", "chaos": "deepen", "crime.": "deepen",
            "two choices,": "grow", "a gang.": "strike", "massive.": "neon"}.get(hero, "rise")
    if kind == "rise":  # reference word reveal: blur 22->7, rise 22 px, scale 106->100, 6 f
        b = a + ms(6 * f)
        dlg(2, t0, t1, "Hero", f"{{\\an1\\move({X},{HY + 22},{X},{HY},{a},{b})\\fs{fs}\\alpha&HFF&\\blur22\\fscx106\\fscy106"
                               f"\\t({a},{b},0.5,\\alpha&H00&\\blur7\\fscx100\\fscy100){exitt}}}{body_final}")
    elif kind == "roll":  # odometer: each letter rises 120 px with blur, 2 f stagger, 8 f each
        BF = ImageFont.truetype(BOLDP, fs * 0.8); xx = X
        for i, (c, ch) in enumerate(d["chars"]):
            if ch == ",": continue
            la = a + ms(2 * i * f); lb = la + ms(8 * f)
            dlg(2, t0, t1, "Hero", f"{{\\an1\\move({xx:.0f},{HY + 120},{xx:.0f},{HY},{la},{lb})\\fs{fs}\\1c{c}\\alpha&HFF&\\blur16"
                                   f"\\t({la},{la + ms(3 * f)},\\alpha&H00&)\\t({la},{lb},0.45,\\blur7){exitt}}}{ch}")
            xx += BF.getlength(ch) - 3
    elif kind == "deepen":  # heavy-word move: opacity 0->1 in 4 f, colour starts washed and deepens over 8 f
        b = a + ms(4 * f); c2 = b + ms(8 * f)
        body = "".join(f"{{\\1c{lighten(c, .55)}\\t({b},{c2},\\1c{c})}}{ch}" for c, ch in d["chars"])
        dlg(2, t0, t1, "Hero", f"{{\\an1\\pos({X},{HY})\\fs{fs}\\alpha&HFF&\\blur10\\t({a},{b},\\alpha&H00&\\blur7){exitt}}}{body}")
    elif kind == "grow":  # sticker-card move on the text: grows from a sliver (12 % width) with overshoot, 8 f
        b1 = a + ms(6 * f); b2 = b1 + ms(3 * f)
        dlg(2, t0, t1, "Hero", f"{{\\an1\\pos({X},{HY})\\fs{fs}\\alpha&HFF&\\fscx12\\fscy70\\blur12"
                               f"\\t({a},{a + ms(2 * f)},\\alpha&H00&)\\t({a},{b1},0.6,\\fscx108\\fscy103\\blur7)\\t({b1},{b2},\\fscx100\\fscy100){exitt}}}{body_final}")
    elif kind == "strike":  # rise in, then a red dashed zig-zag with arrow draws across it (12 f)
        b = a + ms(6 * f)
        dlg(2, t0, t1, "Hero", f"{{\\an1\\move({X},{HY + 22},{X},{HY},{a},{b})\\fs{fs}\\alpha&HFF&\\blur22\\fscx106\\fscy106"
                               f"\\t({a},{b},0.5,\\alpha&H00&\\blur7\\fscx100\\fscy100){exitt}}}{body_final}")
        BF = ImageFont.truetype(BOLDP, fs * 0.8); wdt = BF.getlength(hero) - 3 * len(hero)
        x0, x1 = X - 24, X + wdt + 36; yb = HY - fs * 0.50
        pts = [(x0, yb + 20), (X + wdt * .25, yb - 30), (X + wdt * .45, yb + 6), (X + wdt * .66, yb - 48), (X + wdt * .84, yb - 22), (x1, yb - 92)]
        # dashed polyline as ASS drawing (thin quads), dash 30 / gap 18
        import math
        dash, gap, th = 30, 18, 5.5; segs = []; walked = 0
        for i in range(len(pts) - 1):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]; L = math.dist(pts[i], pts[i + 1]); ux, uy = (bx - ax) / L, (by - ay) / L
            nx, ny = -uy * th, ux * th; s = 0
            while s < L:
                ph_ = (walked + s) % (dash + gap)
                if ph_ < dash:
                    e = min(L, s + (dash - ph_))
                    p0 = (ax + ux * s, ay + uy * s); p1 = (ax + ux * e, ay + uy * e)
                    segs.append(f"m {p0[0]+nx:.1f} {p0[1]+ny:.1f} l {p1[0]+nx:.1f} {p1[1]+ny:.1f} {p1[0]-nx:.1f} {p1[1]-ny:.1f} {p0[0]-nx:.1f} {p0[1]-ny:.1f}")
                    s = e
                else: s += (dash + gap) - ph_
            walked += L
        ang = math.atan2(pts[-1][1] - pts[-2][1], pts[-1][0] - pts[-2][0]); tx_, ty_ = pts[-1]
        for da in (2.6, -2.6):
            hx, hy = tx_ + 46 * math.cos(ang + da), ty_ + 46 * math.sin(ang + da); ux, uy = (hx - tx_) / 46, (hy - ty_) / 46; nx, ny = -uy * th, ux * th
            segs.append(f"m {tx_+nx:.1f} {ty_+ny:.1f} l {hx+nx:.1f} {hy+ny:.1f} {hx-nx:.1f} {hy-ny:.1f} {tx_-nx:.1f} {ty_-ny:.1f}")
        sa = b + ms(2 * f); sb = sa + ms(12 * f)
        ymin = min(p[1] for p in pts) - 80; ymax = max(p[1] for p in pts) + 40
        dlg(3, t0, t1, "Hero", f"{{\\an7\\pos(0,0)\\bord0\\shad0\\blur0.8\\1c&H3C34D6&\\clip({x0 - 20:.0f},{ymin:.0f},{x0 - 19:.0f},{ymax:.0f})"
                               f"\\t({sa},{sb},0.6,\\clip({x0 - 20:.0f},{ymin:.0f},{x1 + 60:.0f},{ymax:.0f})){exitt}\\p1}}" + " ".join(segs))
    elif kind == "neon":  # letters flicker on in shuffled order (2-step), ice glow layers underneath
        import random
        BF = ImageFont.truetype(BOLDP, fs * 0.8); rnd = random.Random(3)
        idx = [i for i, (_, ch) in enumerate(d["chars"]) if ch.strip(".")]; order = idx[:]; rnd.shuffle(order)
        xx = X
        for i, (c, ch) in enumerate(d["chars"]):
            if i in idx:
                la = a + ms(2 * order.index(i) * f)
                fl = f"\\alpha&HFF&\\t({la},{la + 1},\\alpha&H00&)\\t({la + ms(f)},{la + ms(f) + 1},\\alpha&HA0&)\\t({la + ms(2 * f)},{la + ms(2 * f) + 1},\\alpha&H00&)"
                for lay, extra in ((2, f"\\1c&HFFF4EC&\\blur7"), (1, f"\\1c&HFFB060&\\3c&HFFB060&\\bord14\\blur28\\fscx100"), (0, f"\\1c&HFF7030&\\3c&HFF7030&\\bord30\\blur60")):
                    gl = extra if lay == 2 else extra
                    dlg(lay + 2, t0, t1, "Hero", f"{{\\an1\\move({xx:.0f},{HY},{xx:.0f},{HY - 14},{a},{ms(dur)})\\fs{fs}{gl}{fl}{exitt}}}{ch}")
            xx += BF.getlength(ch) - 3
open("captions_v3.ass", "w").writelines(head + out)
print(len(out), "lines")
