"""v3: reference-style text + elements over the 42 s cut.
Word blur-reveal captions (mixed weight/size), odometer roll, heavy caps, sticker card, red dashed strike,
neon glow word, invert flash, text behind the head (u2net matte), defocus-in on inserts."""
import json, math, os, sys, subprocess, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import inserts as I

W, H, FPS = 1080, 1920, 30
FD = "/tmp/claude-0/s/379116401015/scratchpad/fonts/satoshi/Satoshi_Complete/Fonts/OTF/"
_fc = {}
def F(w, s):
    k = (w, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(FD + f"Satoshi-{w}.otf", s)
    return _fc[k]
ICE = (158, 198, 255); RED = (214, 52, 60); WHITE = (255, 255, 255); GREY = (200, 204, 212)
STOP = set("a an the and or but so to of in on at for with from by as is are was were be been i you it my your that this what who has had have those kind there during yeah i'm gonna".split())
SEM = {"gangs.", "gang.", "crime.", "chaos", "poverty", "clawing"}
def eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def eob(x):  # ease out back (small overshoot)
    x = min(max(x, 0), 1); c = 1.6; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def cl(x): return min(max(x, 0), 1)

P = json.load(open("phr42.json"))
NOCAP = [(356 / 30, 449 / 30), (552 / 30, 591 / 30), (1006 / 30, 1082 / 30)]

# ---------- sprite helpers ----------
_sc = {}
def word_sprite(txt, font, fill, grad=None, glow=None):
    k = (txt, font.path, font.size, fill, grad, glow)
    if k in _sc: return _sc[k]
    pad = 40
    w = int(font.getlength(txt)) + 2 * pad; asc, desc = font.getmetrics(); h = asc + desc + 2 * pad
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((pad, pad), txt, font=font, fill=255)
    if grad:  # vertical gradient top->bottom
        c0, c1 = np.array(grad[0], float), np.array(grad[1], float)
        t = np.linspace(0, 1, h)[:, None, None]; t = np.clip((t * h - pad) / (asc + desc), 0, 1)
        col = (c0 * (1 - t) + c1 * t) * np.ones((1, w, 1))
    else:
        col = np.ones((h, w, 3)) * np.array(fill, float)
    rgba = np.dstack([col, np.asarray(m, float)]).astype(np.uint8)
    im = Image.fromarray(rgba, "RGBA")
    _sc[k] = (im, pad, asc)
    return _sc[k]

def blur_rgba(im, r):
    if r < 0.4: return im
    a = np.asarray(im).astype(np.float32); al = a[..., 3:4] / 255
    pm = np.dstack([a[..., :3] * al, a[..., 3:4]])
    k = int(r * 3) | 1
    pm = cv2.GaussianBlur(pm, (k, k), r)
    al2 = pm[..., 3:4] / 255
    rgb = np.where(al2 > 1e-3, pm[..., :3] / np.maximum(al2, 1e-3), 0)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), pm[..., 3:4]]).astype(np.uint8), "RGBA")

def vblur_rgba(im, L):
    if L < 2: return im
    a = np.asarray(im).astype(np.float32); al = a[..., 3:4] / 255
    pm = np.dstack([a[..., :3] * al, a[..., 3:4]])
    k = np.zeros((int(L) | 1, 1), np.float32); k[:] = 1 / k.shape[0]
    pm = cv2.filter2D(pm, -1, k)
    al2 = pm[..., 3:4] / 255
    rgb = np.where(al2 > 1e-3, pm[..., :3] / np.maximum(al2, 1e-3), 0)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), pm[..., 3:4]]).astype(np.uint8), "RGBA")

def put(layer, spr, x, y, alpha=1.0, blur=0.0, scale=1.0, vb=0):
    im, pad, asc = spr
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
        pad = pad * scale; asc = asc * scale
    if blur > 0.4: im = blur_rgba(im, blur)
    if vb: im = vblur_rgba(im, vb)
    if alpha < 1:
        a = np.asarray(im).copy(); a[..., 3] = (a[..., 3] * cl(alpha)).astype(np.uint8); im = Image.fromarray(a, "RGBA")
    layer.alpha_composite(im, (int(round(x - pad)), int(round(y - pad - asc))))  # (x, baseline y)

# ---------- caption lockup (reference word reveal) ----------
def style_for(w, hero):
    s = w.lower()
    if hero:
        if s in SEM: return F("Black", 104), RED, None
        return F("Black", 104), None, (WHITE, ICE)
    if s.strip(",.?") in STOP: return F("Regular", 58), GREY, None
    return F("Bold", 70), WHITE, None

def layout(words, maxw=900, y0=1430, gap=0.28):
    lines = [[]]; cur = 0
    for wd in words:
        f = wd["font"]; ww = f.getlength(wd["w"]); sp = f.size * gap
        if lines[-1] and cur + sp + ww > maxw: lines.append([]); cur = 0
        if lines[-1]: cur += sp
        wd["dx"] = cur; wd["ww"] = ww; cur += ww; lines[-1].append(wd)
    y = y0; prevmax = None
    for ln in lines:
        mx = max(wd["font"].size for wd in ln)
        if prevmax is not None: y += 0.30 * prevmax + 0.80 * mx
        prevmax = mx
        lw = ln[-1]["dx"] + ln[-1]["ww"]; x0 = (W - lw) / 2
        for wd in ln: wd["x"] = x0 + wd["dx"]; wd["y"] = y
    return words

def phrase_words(d, hero_split=True):
    out = []
    for w, t in d["setup"]:
        f, c, g = style_for(w, False); out.append(dict(w=w, t=t, font=f, fill=c, grad=g))
    hw = d["hero"][0].split(); ht = d["hero"][1]
    for i, w in enumerate(hw):
        f, c, g = style_for(w, True); out.append(dict(w=w, t=ht + 0.22 * i, font=f, fill=c, grad=g))
    return out

def draw_caption(layer, words, t, t_end, y0=1430, drift=True, out_frames=4):
    if not words: return
    tin = words[0]["t"] - 2 / FPS
    if t < tin or t > t_end: return
    lay = layout(words, y0=y0 - (12 * cl((t - tin) / 2.0) if drift else 0))
    ex = cl((t - (t_end - out_frames / FPS)) / (out_frames / FPS))  # exit 0..1
    # soft shadow plate for legibility
    for wd in lay:
        p = cl((t - (wd["t"] - 2 / FPS)) / (5 / FPS))
        if p <= 0: continue
        e = eo(p)
        spr = word_sprite(wd["w"], wd["font"], wd["fill"], wd["grad"])
        sh = word_sprite(wd["w"], wd["font"], (0, 0, 0))
        put(layer, sh, wd["x"], wd["y"] + 6 + 14 * (1 - e), alpha=0.45 * e * (1 - ex), blur=14)
        put(layer, spr, wd["x"], wd["y"] + 14 * (1 - e), alpha=e * (1 - ex), blur=12 * (1 - e) + 10 * ex,
            scale=1.0 + 0.06 * (1 - e))

# ---------- special elements ----------
def odometer(layer, txt, font, x, yb, t, t0, grad, stagger=3, dur=8, rise=140, alpha=1.0, blurout=0.0):
    cx = x
    for i, ch in enumerate(txt):
        spr = word_sprite(ch, font, None, grad)
        p = cl((t - t0 - i * stagger / FPS) / (dur / FPS))
        if p > 0:
            e = eo(p); v = rise * (eo(cl(p + 0.12)) - e)
            put(layer, spr, cx, yb + rise * (1 - e), alpha=min(1, p * 2.2) * alpha, vb=int(v * 1.6), blur=blurout)
        cx += font.getlength(ch) - font.size * 0.02

def heavy(layer, txt, font, x, yb, t, t0, col, deepen=True, alpha=1.0, center=False):
    p = cl((t - t0) / (4 / FPS))
    if p <= 0: return
    if center: x = (W - font.getlength(txt)) / 2
    k = cl((t - t0 - 4 / FPS) / (8 / FPS)) if deepen else 1
    c = tuple(int(v * (0.86 + 0.14 * k)) for v in col) if deepen else col
    c = tuple(int(255 - (255 - v) * (0.55 + 0.45 * k)) if deepen else v for v in c)
    put(layer, word_sprite(txt, font, c), x, yb, alpha=p * alpha)

def sticker(layer, t, t0, t1, lines, cx=540, cy=980, ang=-2.0):
    """lines: [(text, font, color, onset)] ; ice card grows from a sliver (8 f, back-ease) + dashed inner border."""
    p = cl((t - t0) / (8 / FPS))
    if p <= 0 or t > t1: return
    ex = cl((t - (t1 - 4 / FPS)) / (4 / FPS))
    wmax = max(f.getlength(s) for s, f, c, o in lines) + 90
    hh = sum(f.size * 1.12 for s, f, c, o in lines) + 60
    sx = 0.12 + 0.88 * eob(p); sy = 0.55 + 0.45 * eo(p)
    cw, ch = int(wmax), int(hh)
    card = Image.new("RGBA", (cw + 80, ch + 80), (0, 0, 0, 0)); dr = ImageDraw.Draw(card)
    dr.rounded_rectangle((40, 40, 40 + cw, 40 + ch), 22, fill=ICE + (255,))
    # dashed inner border
    x0, y0, x1, y1 = 52, 52, 28 + cw, 28 + ch
    for (a, b) in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
        L = math.dist(a, b); n = int(L / 14)
        for i in range(0, n, 2):
            u0, u1 = i / n, min((i + 1) / n, 1)
            dr.line((a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0, a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1), fill=(40, 70, 120, 150), width=2)
    # text
    yy = 40 + 30
    for s, f, c, o in lines:
        asc = f.getmetrics()[0]; xs = 40 + 45; cur = xs
        for j, wd in enumerate(s.split()):
            q = cl((t - (o + 0.12 * j) + 1 / FPS) / (5 / FPS))
            if q > 0:
                spr = word_sprite(wd, f, c)
                tmp = Image.new("RGBA", card.size, (0, 0, 0, 0))
                put(tmp, spr, cur, yy + asc + 8 * (1 - eo(q)), alpha=eo(q), blur=8 * (1 - eo(q)))
                card.alpha_composite(tmp)
            cur += f.getlength(wd + " ")
        yy += f.size * 1.12
    card = card.resize((max(1, int(card.width * sx)), max(1, int(card.height * sy))), Image.LANCZOS).rotate(ang, Image.BICUBIC, expand=True)
    # drop shadow
    sh = np.asarray(card)[..., 3].astype(np.float32); sh = cv2.GaussianBlur(sh, (0, 0), 16) * 0.5
    sh_im = Image.fromarray(np.dstack([np.zeros(sh.shape + (3,), np.uint8), sh.astype(np.uint8)]), "RGBA")
    if ex > 0:
        a = np.asarray(card).copy(); a[..., 3] = (a[..., 3] * (1 - ex)).astype(np.uint8); card = Image.fromarray(a, "RGBA")
        sh_im = Image.fromarray((np.asarray(sh_im) * np.array([1, 1, 1, 1 - ex])).astype(np.uint8), "RGBA")
    layer.alpha_composite(sh_im, (int(cx - card.width / 2), int(cy - card.height / 2 + 14)))
    layer.alpha_composite(card, (int(cx - card.width / 2), int(cy - card.height / 2)))

def dashed_strike(layer, t, t0, pts, dur=12, col=RED, width=9, dash=34, gapl=20, arrow=True):
    p = eo(cl((t - t0) / (dur / FPS)))
    if p <= 0: return
    S = 4; im = Image.new("RGBA", (W * S // 2, H * S // 2), (0, 0, 0, 0))  # half-res canvas at 2x scale = full detail
    sc = S / 2
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; tot = sum(seg); lim = tot * p
    dr = ImageDraw.Draw(im); acc = 0; on = True; run = 0; last = pts[0]; ang = 0
    # walk along polyline in small steps
    step = 3; walked = 0
    for i, L in enumerate(seg):
        a, b = pts[i], pts[i + 1]; n = max(1, int(L / step))
        for k in range(n):
            if walked > lim: break
            u0, u1 = k / n, (k + 1) / n
            p0 = (a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0); p1 = (a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1)
            if (walked % (dash + gapl)) < dash:
                dr.line((p0[0] * sc, p0[1] * sc, p1[0] * sc, p1[1] * sc), fill=col + (255,), width=int(width * sc))
            walked += L / n; last = p1; ang = math.atan2(b[1] - a[1], b[0] - a[0])
    if arrow and p > 0.95:
        L = 34;
        for da in (2.5, -2.5):
            dr.line((last[0] * sc, last[1] * sc, (last[0] + L * math.cos(ang + da)) * sc, (last[1] + L * math.sin(ang + da)) * sc), fill=col + (255,), width=int(width * sc))
    im = im.resize((W, H), Image.LANCZOS)
    # slight glow
    layer.alpha_composite(blur_rgba(im, 6) if False else im)

def neon(base, layer, txt, font, cx, yb, t, t0, col=ICE, seed=3):
    """letters flicker on in random order with glow; whole word rises 10 px over 1.5 s"""
    rnd = random.Random(seed); order = list(range(len(txt))); rnd.shuffle(order)
    x = (W - font.getlength(txt)) / 2 if cx is None else cx
    y = yb - 14 * cl((t - t0) / 1.5)
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); tx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cur = x
    for i, ch in enumerate(txt):
        on_t = t0 + order.index(i) * 2 / FPS
        q = t - on_t
        if q > 0:
            a = 1.0 if q > 4 / FPS else (0.35 if int(q * FPS) % 2 == 0 else 1.0)  # 2-step flicker
            put(tx, word_sprite(ch, font, (238, 246, 255)), cur, y, alpha=a)
            put(gl, word_sprite(ch, font, col), cur, y, alpha=a)
        cur += font.getlength(ch)
    g1 = np.asarray(blur_rgba(gl, 10)).astype(np.float32); g2 = np.asarray(blur_rgba(gl, 38)).astype(np.float32)
    # additive glow onto base
    for g, gain, c in ((g1, 1.6, (90, 150, 255)), (g2, 1.8, (50, 110, 255))):
        a = g[..., 3:4] / 255 * gain
        base[:] = np.clip(base + a * np.array(c, np.float32), 0, 255)
    layer.alpha_composite(tx)

# ---------- plan ----------
def inwin(t0, t1):
    return any(not (t1 <= a or t0 >= b) for a, b in NOCAP)
def clip_end(d):
    t1 = d["t1"]
    for a, b in NOCAP:
        if d["t0"] < a < t1: t1 = a
    return t1

SPECIAL = {}  # phrase index -> handler name
for i, d in enumerate(P):
    h = d["hero"][0]
    if h == "america": SPECIAL[i] = "america"
    elif h == "four,": SPECIAL[i] = "four"
    elif h == "clawing": SPECIAL[i] = "clawing"
    elif h == "two choices,": SPECIAL[i] = "sticker"
    elif h == "a gang.": SPECIAL[i] = "gang"
    elif h == "chaos": SPECIAL[i] = "chaos"
    elif h == "crime.": SPECIAL[i] = "crime"
    elif h == "massive.": SPECIAL[i] = "massive"
PI = {SPECIAL[i]: i for i in SPECIAL}

CHAOS_T = P[PI["chaos"]]["hero"][1]
INV_F = int(round(CHAOS_T * FPS))  # invert flash frames
INS = [(a, b) for nm, a, b, _ in I.SCENES]

def text_layer(k, base, behind):
    """returns overlay RGBA (front) and draws 'behind-head' elements into `behind`"""
    t = k / FPS
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i, d in enumerate(P):
        if inwin(d["t0"], d["t1"]) and clip_end(d) - d["t0"] < 0.3: continue
        t_end = clip_end(d)
        if not (d["t0"] - 0.1 <= t <= t_end + 0.05): continue
        sp = SPECIAL.get(i)
        words = phrase_words(d)
        if sp is None:
            draw_caption(L, words, t, t_end); continue
        if sp == "america":
            # small setup + giant AMERICA behind the head (odometer letters)
            draw_caption(L, words[:-1], t, t_end + 0.95)
            fade = 1 - cl((t - (42 / FPS - 4 / FPS)) / (4 / FPS))
            if t < 42 / FPS:
                odometer(behind, "AMERICA", F("Black", 196), (W - F("Black", 196).getlength("AMERICA")) / 2 + 10, 600, t, d["hero"][1] - 4 / FPS, ((255, 255, 255), (150, 160, 178)), stagger=2, dur=8, alpha=fade)
        elif sp == "four":
            draw_caption(L, words[:-1], t, t_end)
            fw = words[0]; f = F("Black", 210)
            lay = layout(words[:-1]); xr = max(w["x"] + w["ww"] for w in lay)
            odometer(L, "4", f, (W - f.getlength("4")) / 2, 1430 + 230, t, d["hero"][1] - 4 / FPS, (WHITE, ICE), dur=8, alpha=1 - cl((t - (t_end - 4 / FPS)) / (4 / FPS)))
        elif sp == "clawing":
            fa = 1 - cl((t - (t_end - 3 / FPS)) / (3 / FPS))
            for j, (w, tw) in enumerate(d["setup"]):
                heavy(L, w.upper(), F("Black", 92), 0, 1400 + 0, t, tw - 2 / FPS, RED, alpha=fa, center=False) if False else None
            f1 = F("Black", 92); s1 = "FIGHTING AND"
            x1 = (W - f1.getlength(s1)) / 2; cur = x1
            for j, (w, tw) in enumerate(d["setup"]):
                heavy(L, w.upper(), f1, cur, 1400, t, tw - 2 / FPS, RED, alpha=fa); cur += f1.getlength(w.upper() + " ")
            heavy(L, "CLAWING", F("Black", 196), 0, 1590, t, d["hero"][1] - 3 / FPS, RED, alpha=fa, center=True)
        elif sp == "sticker":
            o = d["setup"][0][1]
            sticker(L, t, o - 4 / FPS, t_end, [("those are kind of my", F("Medium", 52), (28, 46, 80), o),
                                                ("two choices", F("Black", 112), (14, 26, 52), d["hero"][1] - 2 / FPS)], cy=1000)
        elif sp == "gang":
            draw_caption(L, words[:-2], t, t_end, y0=1330)
            f = F("Black", 250); s = "GANG"; x = (W - f.getlength(s)) / 2; yb = 1620
            fa = 1 - cl((t - (t_end - 3 / FPS)) / (3 / FPS))
            to = d["hero"][1] - 3 / FPS
            p = cl((t - to) / (4 / FPS))
            if p > 0:
                put(L, word_sprite(s, f, (0, 0, 0)), x, yb + 8, alpha=0.45 * p * fa, blur=16)
                put(L, word_sprite(s, f, None, (WHITE, (196, 204, 220))), x, yb, alpha=p * fa, blur=10 * (1 - eo(p)), scale=1 + 0.08 * (1 - eo(p)))
                w = f.getlength(s)
                pts = [(x - 30, yb - 60), (x + w * 0.22, yb - 120), (x + w * 0.42, yb - 70), (x + w * 0.62, yb - 150), (x + w * 0.8, yb - 105), (x + w + 40, yb - 205)]
                if fa > 0.05:
                    tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dashed_strike(tmp, t, to + 8 / FPS, pts, dur=12, width=12)
                    if fa < 1: tmp = Image.fromarray((np.asarray(tmp) * np.array([1, 1, 1, fa])).astype(np.uint8), "RGBA")
                    L.alpha_composite(tmp)
        elif sp == "chaos":
            draw_caption(L, words[:-1], t, t_end, y0=1500)
            # giant CHAOS behind the head
            f = F("Black", 236); s = "CHAOS"
            to = d["hero"][1] - 2 / FPS
            heavy(behind, s, f, 0, 640, t, to, RED, center=True)
        elif sp == "crime":
            f = F("Black", 236); to = P[PI["chaos"]]["hero"][1] - 2 / FPS
            fa = 1 - cl((t - (t_end - 4 / FPS)) / (4 / FPS))
            heavy(behind, "CHAOS", f, 0, 640, t, to, RED, alpha=fa, center=True, deepen=False)
            draw_caption(L, words, t, t_end, y0=1500)
        elif sp == "massive":
            draw_caption(L, words[:-1], t, d["t1"], y0=1330)
            neon(base, L, "MASSIVE", F("Black", 190), None, 1580, t, d["hero"][1] - 3 / FPS)
    return L


# ---------- reference motion: whips, camera energy ----------
def whip(top, under, off, off_prev, sgn, enter=True):
    """slide `top` vertically by off*H*0.7 over `under`, with motion blur ~ speed"""
    dy = int(off * H * 0.7); v = abs(off - off_prev) * H * 0.7
    out = under.copy()
    if dy >= 0:
        if dy < H: out[dy:] = top[:H - dy]
    else:
        if -dy < H: out[:H + dy] = top[-dy:]
    if v > 3:
        L = min(int(v * 0.9), 301) | 1; out = cv2.filter2D(out, -1, np.ones((L, 1), np.float32) / L)
    return out

SEG = []
# reference-style redesign shots (rdanim.py): replace the talking-head footage for these ranges
RD = [(1, 0, 42), (3, 87, 185), (10, 591, 628), (16, 956, 1006), (18, 1082, 1209)]   # 4, 6, 13, 15, 19: plain speaker + captions
_talk = [not any(a <= k < e for a, e in [(356, 449), (552, 591), (1006, 1082)] + [(a, b) for _, a, b, _ in I.SCENES] + [(a, b) for _, a, b in RD]) for k in range(1300)]
_st = None
for k in range(1300):
    if _talk[k] and _st is None: _st = k
    if not _talk[k] and _st is not None: SEG.append((_st, k)); _st = None
if _st is not None: SEG.append((_st, 1266))
PH_ON = [int(round(((d["setup"][0][1] if d["setup"] else d["hero"][1]) ) * FPS)) - 1 for d in P]
HERO_F = [int(round(d["hero"][1] * FPS)) for d in P]
SHAKE_F = [int(round(P[PI[n]]["hero"][1] * FPS)) for n in ("clawing", "chaos")]
CX, CY = 540, 560
def camera(fr, k):
    """talking head is never still: slow push-in per segment, wide/close framing alternating per phrase with a 3 f snap,
    zoom punch on every hero word, shake on the two hardest words"""
    seg = next(((a, b) for a, b in SEG if a <= k < b), None)
    if seg is None: return fr
    a, b = seg
    # reference camera: expo settle at the shot start (x0.88/frame) + constant slow push that never stops
    push = 1.0 + 0.05 * 0.88 ** (k - a) + 0.0007 * (k - a)
    # wide/close reframes per phrase as a smooth eased camera move (ease-in-out over 14 f), not a jump cut
    i = max([j for j, f in enumerate(PH_ON) if f <= k], default=0)
    close = 1.10 if i % 2 else 1.0; prevc = 1.0 if i % 2 else 1.10
    st = max(PH_ON[i], a); p = min(max((k - st) / 14, 0), 1); p = p * p * (3 - 2 * p)
    fz = close if st == a else prevc + (close - prevc) * p
    s = push * fz
    dx = dy = 0.0
    M = np.float32([[s, 0, CX * (1 - s) + dx], [0, s, CY * (1 - s) + dy]])
    out = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out
FLASH = {206, 628}

# ---------- render ----------
def main(frames=None, out=None):
    src = "/home/user/Sadaf/clip/clip_40s.mp4"
    M = None
    K = [("kin/k1_{:03d}.png", 356, 449), ("map/m_{:03d}.png", 552, 591), ("kin/k2_{:03d}.png", 1006, 1082)] + \
        [(f"ins/{nm}_{{:03d}}.png", a, b) for nm, a, b, _ in I.SCENES] + \
        [(f"rd/seq/s{n:02d}_{{:03d}}.png", a, b) for n, a, b in RD]
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    wr = None
    if out:
        wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                               "-i", "/home/user/Sadaf/clip/clip_40s_v2.mp4", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
                               "-crf", "12", "-tune", "film", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    k = 0; prev_ins = None
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        if frames is not None and k not in frames:
            k += 1
            if k > max(frames): break
            continue
        fr = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
        talking = not any(a <= k < e for _, a, e in K)
        fr = camera(fr, k)
        for pat, a, e in K:
            if a <= k < e:
                im = np.asarray(Image.open(pat.format(k - a)).convert("RGB")).astype(np.float32)
                if (a, e) in INS and (a, e) != (846, 895):   # shot 14 enters/leaves with its own paper flip
                    q = (k - a) / 16.0
                    if q < 1:  # rises in from below over whatever was on screen: measured expo-out (x0.82/frame), blur ~ speed
                        under = fr
                        for p2, a2, e2 in K:
                            if e2 == a: under = np.asarray(Image.open(p2.format(e2 - a2 - 1)).convert("RGB")).astype(np.float32)
                        j = k - a + 1
                        im = whip(im, under, 0.82 ** j, 0.82 ** (j - 1), +1)
                    r = (k - (e - 6)) / 6.0
                    if r >= 0 and not any(a2 == e for _, a2, _ in K):  # whip out upward, revealing the speaker
                        r1 = (k + 1 - (e - 6)) / 6.0   # leaves upward accelerating (ease-in), blur ~ speed
                        im = whip(im, fr, -min(r1, 1) ** 2.2, -max(r, 0) ** 2.2, -1, enter=False)
                fr = im
        t = k / FPS
        # chaos grade: red tint from chaos onset through crime phrase
        cs, ce = CHAOS_T, P[PI["crime"]]["t1"]
        if cs <= t <= ce:
            g = cl((t - cs) / 0.3) * (1 - cl((t - (ce - 0.3)) / 0.3))
            lum = fr.mean(2, keepdims=True)
            red = np.concatenate([lum * 1.15 + 18, lum * 0.32, lum * 0.34], 2)
            fr = fr * (1 - 0.55 * g) + red * 0.55 * g
        # massive: darken for neon
        ms = P[PI["massive"]]["hero"][1] - 0.2
        if t >= ms: fr = fr * (1 - 0.35 * cl((t - ms) / 0.3))
        behind = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        base = Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)).convert("RGBA")
        if behind.getbbox():
            base.alpha_composite(behind)
            if talking and M is not None:  # put the person back on top
                m = cv2.resize(M[k], (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
                m = np.clip((m - 0.35) / 0.4, 0, 1)[..., None]
                orig = fr
                bb = np.asarray(base)[..., :3].astype(np.float32)
                base = Image.fromarray((orig * m + bb * (1 - m)).astype(np.uint8)).convert("RGBA")
        base.alpha_composite(L)
        o = np.asarray(base.convert("RGB")).copy()
        if k in FLASH:
            o = 255 - o; o[..., 0] = (o[..., 0] * 0.6).astype(np.uint8)  # cyan-ish invert like ref
        if wr: wr.stdin.write(o.tobytes())
        else: Image.fromarray(o).save(f"v3s/f{k:04d}.jpg", quality=88)
        if k % 100 == 0: print(k, flush=True)
        k += 1
    if wr: wr.stdin.close(); wr.wait()
    print("done", k)

if __name__ == "__main__":
    if sys.argv[1] == "test":
        os.makedirs("v3s", exist_ok=True); main(frames=set(int(x) for x in sys.argv[2].split(",")))
    else:
        main(out=sys.argv[2])
