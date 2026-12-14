"""AI-image inserts for the 42 s cut, styled after the user's references."""
import math, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS = 1080, 1920, 30
D = "/home/user/Sadaf/clip/assets/ai_images/"
FONT = "/tmp/claude-0/s/379116401015/scratchpad/fonts/sat/"
ICE = (0x9E, 0xC6, 0xFF); RED = (214, 52, 60)
def B(s): return ImageFont.truetype(FONT + "Satoshi-Bold.otf", s)
def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3

_cache = {}
def img(name):
    if name not in _cache:
        im = Image.open(D + name + ".png").convert("RGB").resize((W, H), Image.LANCZOS)
        _cache[name] = im.filter(ImageFilter.UnsharpMask(1.2, 60, 2))
    return _cache[name]

def kenburns(im, k, n, z0=1.08, z1=1.0, drift=0.02, cy=0.5):
    z = z0 + (z1 - z0) * ease(k / 16) + drift * k / n
    w, h = int(W * z), int(H * z); s = im.resize((w, h), Image.BICUBIC)
    l = (w - W) // 2; t = int((h - H) * cy)
    out = s.crop((l, t, l + W, t + H))
    if k < 5: out = out.filter(ImageFilter.GaussianBlur((5 - k) * 2.2))
    return out

def bottom_shade(im, a=150):
    g = Image.linear_gradient("L").resize((W, H)).point(lambda v: max(0, (v - 140)) * a // 115)
    im.paste((0, 0, 0), (0, 0), g); return im

def scanlines(im, strength=0.12, region=None):
    arr = np.asarray(im, np.float32)
    lines = (np.arange(H) % 4 < 2)[:, None, None] * strength
    if region:
        x0, y0, x1, y1 = region; m = np.zeros((H, W, 1), np.float32); m[y0:y1, x0:x1] = 1; lines = lines * m
    return Image.fromarray(np.clip(arr * (1 - lines), 0, 255).astype(np.uint8))

def glitch(im, amt):
    if amt <= 0: return im
    r, g, b = im.split(); s = int(14 * amt)
    r = ImageChops.offset(r, s, 0); b = ImageChops.offset(b, -s, 0)
    out = Image.merge("RGB", (r, g, b)); arr = np.asarray(out).copy()
    rng = np.random.default_rng(int(amt * 1000))
    for _ in range(int(10 * amt)):
        y = rng.integers(0, H - 40); hgt = rng.integers(6, 40); dx = rng.integers(-40, 40)
        arr[y:y + hgt] = np.roll(arr[y:y + hgt], dx, axis=1)
    return Image.fromarray(arr)


# ---------------- cinematic look (user references: B&W / moody grade, grain, halation, CA, scanline glitch) ----------------
import cv2
_yy, _xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.5 * (((_xx - W / 2) / (W * 0.72)) ** 2 + ((_yy - H / 2) / (H * 0.68)) ** 2)).clip(0.35, 1)[..., None].astype(np.float32)
def grade(im, k, mode="bw", grain=9, ca=3):
    a = np.asarray(im, np.float32) / 255
    lum = (a @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    if mode == "bw": a = lum * np.array([1.0, 0.985, 0.96], np.float32)
    elif mode == "moody": a = (a * 0.55 + lum * 0.45) * np.array([1.05, 0.97, 0.86], np.float32)
    a = np.clip(a, 0, 1); a = (a * a * (3 - 2 * a)) * 0.85 + a * 0.15      # S-curve
    a = 0.045 + 0.93 * a                                                   # matte blacks
    hi = np.clip(a.mean(2, keepdims=True) - 0.68, 0, 1)
    a = a + cv2.GaussianBlur(hi, (0, 0), 16)[..., None] * np.array([1.0, 0.78, 0.55], np.float32) * 1.1  # halation
    a = np.clip(a * VIG, 0, 1) * 255
    if ca: a[..., 0] = np.roll(a[..., 0], ca, 1); a[..., 2] = np.roll(a[..., 2], -ca, 1)
    if grain:
        g = np.random.default_rng(k * 7 + 3).normal(0, grain, (H // 2, W // 2)).astype(np.float32)
        a = a + cv2.resize(g, (W, H))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def streaks(im, k, y0=0, strength=0.55):
    """reference 'Don't copy the noise': horizontal line texture on the darker subjects + a few sliced bands with RGB split"""
    a = np.asarray(im, np.float32); lum = a.mean(2, keepdims=True) / 255
    lines = ((np.arange(H) % 5) < 2)[:, None, None].astype(np.float32)
    m = np.zeros((H, 1, 1), np.float32); m[y0:] = 1
    a = a * (1 - lines * m * strength * (1 - lum) * 0.8) + lines * m * (lum > 0.25) * 18
    rng = np.random.default_rng(k // 3)
    for _ in range(6):
        y = int(rng.integers(y0, H - 60)); h = int(rng.integers(4, 26)); dx = int(rng.integers(-18, 18))
        band = a[y:y + h].copy(); band[..., 0] = np.roll(band[..., 0], dx + 6, 1); band[..., 2] = np.roll(band[..., 2], dx - 6, 1)
        a[y:y + h] = np.roll(band, dx // 2, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def torn_mask(box, seed, amp=34, out=0.0, seed2=None):
    """torn-paper outline: smooth low-frequency wobble + fine fibre jitter; `out` pushes it outward by a varying rim width"""
    from scipy.ndimage import gaussian_filter1d
    x0, y0, x1, y1 = box
    corners = [(x0, y0 + 40), (x1, y0 - 20), (x1 - 60, y1), (x0, y1 + 10)]
    base = []
    for i in range(4):
        p, q = corners[i], corners[(i + 1) % 4]; n = int(math.dist(p, q) / 6)
        for j in range(n):
            t = j / n; base.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    base = np.array(base); N = len(base)
    c = base.mean(0); nrm = base - c; nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    r1 = np.random.default_rng(seed)
    wob = gaussian_filter1d(r1.normal(0, 1, N), 9, mode="wrap"); wob = wob / np.abs(wob).max() * amp
    fib = gaussian_filter1d(r1.normal(0, 1, N), 1.2, mode="wrap") * 4
    d = wob + fib
    if out:
        r2 = np.random.default_rng(seed2 or seed + 1)
        w = gaussian_filter1d(r2.normal(0, 1, N), 5, mode="wrap"); w = (w - w.min()) / (np.ptp(w) + 1e-6)
        d = d + out * (0.35 + 0.9 * w) + gaussian_filter1d(r2.normal(0, 1, N), 0.8, mode="wrap") * 3
    pts = base + nrm * d[:, None]
    return [tuple(p) for p in pts]

# ---------------- layered parallax (reference: objects are separate layers that fly in after the background) ----------------
MATTES = "/tmp/claude-0/s/379116401015/scratchpad/work/mattes/"
_LY = {}
def _layers(name, box=None):
    if name in _LY: return _LY[name]
    im = np.asarray(img(name)); a = np.asarray(Image.open(MATTES + name + ".png").convert("L"), np.float32) / 255
    a = np.clip((a - 0.3) / 0.4, 0, 1)
    m = a.copy(); front = None
    if box:
        x0, y0, x1, y1 = box; m = np.zeros_like(a); m[y0:y1, x0:x1] = a[y0:y1, x0:x1]
        front = a * (1 - (m > 0.05)); front[y1:] = np.maximum(front[y1:], a[y1:])
    m = cv2.GaussianBlur(m, (0, 0), 1.0)
    hole = cv2.dilate((m > 0.08).astype(np.uint8) * 255, np.ones((31, 31), np.uint8))
    h = cv2.GaussianBlur(hole.astype(np.float32) / 255, (0, 0), 12)[..., None]
    bg = Image.fromarray((im * (1 - h) + cv2.GaussianBlur(im, (0, 0), 28) * h * 0.85).astype(np.uint8))
    subj = Image.fromarray(np.dstack([im, (m * 255).astype(np.uint8)]), "RGBA")
    fr = Image.fromarray(np.dstack([im, (cv2.GaussianBlur(front, (0, 0), 1.0) * 255).astype(np.uint8)]), "RGBA") if front is not None else None
    ys, xs = np.where(m > 0.5); anchor = (float(xs.mean()), float(ys.max()))
    _LY[name] = (bg, subj, fr, anchor); return _LY[name]

def eob(x, c=1.5):
    x = min(max(x, 0), 1); return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def layered(name, k, n, z0=1.08, z1=1.0, drift=0.02, cy=0.5, box=None, k0=3, rise=300):
    """bg: settle zoom-out. subject: rises in from below (6 f, back-ease, motion blur) k0 frames after the bg, then keeps
    scaling toward camera (1.00 -> 1.05) while the bg recedes = parallax depth."""
    bg, subj, fr, (ax, ay) = _layers(name, box)
    out = kenburns(bg, k, n, z0, z1, drift, cy).convert("RGB")
    sb = kenburns(subj, k, n, z0, z1, drift, cy)
    q = (k - k0) / 6.0
    if q > 0:
        e = eob(q); e_prev = eob((k - 1 - k0) / 6.0); v = abs(e - e_prev) * rise
        dy = rise * (1 - e); sc = 1.0 + 0.05 * (k / max(n, 1))
        M = np.float32([[sc, 0, ax * (1 - sc)], [0, sc, ay * (1 - sc) + dy]])
        arr = cv2.warpAffine(np.asarray(sb), M, (W, H), flags=cv2.INTER_LINEAR)
        if v > 2:
            L = int(v * 1.4) | 1; arr = cv2.filter2D(arr, -1, np.ones((L, 1), np.float32) / L)
        alpha = 1.0 if k0 == 0 else min(1, q * 3)
        arr = arr.astype(np.float32); arr[..., 3] *= alpha
        sp = Image.fromarray(arr.astype(np.uint8), "RGBA"); out.paste(sp, (0, 0), sp)
    if fr is not None:
        fs = kenburns(fr, k, n, z0, z1, drift, cy); out.paste(fs, (0, 0), fs)
    return out

def brackets(d, box, p, col=(255, 255, 255), L=46, w=5):
    """corner brackets drawing on (p 0..1) + thin full outline fading in"""
    x0, y0, x1, y1 = box; l = L * ease(p)
    if p <= 0: return
    for (cx, cy, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.line([(cx, cy + sy * l), (cx, cy), (cx + sx * l, cy)], fill=col, width=w, joint="curve")
    a = int(150 * ease((p - 0.4) / 0.6))
    if a > 0: d.rectangle(box, outline=col[:3] + (a,), width=2)

def arrow(d, pts, p, col=(255, 255, 255), w=5):
    n = max(2, int(len(pts) * ease(p)))
    if p <= 0: return
    d.line(pts[:n], fill=col, width=w, joint="curve")
    if p >= 0.98:
        (xa, ya), (xb, yb) = pts[-6], pts[-1]; ang = math.atan2(yb - ya, xb - xa)
        for s in (2.6, -2.6):
            d.line([(xb, yb), (xb - 26 * math.cos(ang + s / 4), yb - 26 * math.sin(ang + s / 4))], fill=col, width=w)

def bezier(p0, p1, p2, n=60):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / (n - 1) for i in range(n)]]

def label(im, text, xy, k0, k, col=(255, 255, 255), size=96):
    a = ease((k - k0) / 6)
    if a <= 0: return
    lay = Image.new("L", (W, H), 0); ImageDraw.Draw(lay).text(xy, text, font=B(size), fill=255, anchor="ls")
    if a < 1: lay = lay.filter(ImageFilter.GaussianBlur((1 - a) * 12))
    sh = lay.filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * 0.7 * a)
    im.paste((0, 0, 0), (0, 0), sh); im.paste(col, (0, 0), lay.point(lambda v: v * a))

def annotate(im, k, box, lab, lab_xy, curve, col_lab):
    """user reference: corner-bracket box around the object, curved arrow from the word, scanlines inside the box"""
    im = scanlines(im, 0.18 * ease((k - 4) / 6), box)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    brackets(d, box, (k - 4) / 9)
    arrow(d, bezier(*curve), (k - 9) / 9)
    im.paste(lay, (0, 0), lay)
    label(im, lab, lab_xy, 8, k, col_lab)
    return im

# ---------------- scenes: (frames in the 42 s cut, render function) ----------------
def s01(k, n): return bottom_shade(kenburns(img("s01_arrival"), k, n))
def s02(k, n): return bottom_shade(grade(layered("s02_growing_up", k, n), k, "bw"), 110)
def s05(k, n):
    im = layered("s05_success", k, n, 1.1, 1.0, 0.03, 0.4, box=(300, 540, 780, 1010), k0=4, rise=380)
    # pale halo pulse behind the man (reference), scanline texture, glitch on entry
    im = grade(im, k, "bw", grain=7)
    # yellow sun disc behind the man (multiply, so he stays in front), soft edge, slow pulse
    halo = Image.new("L", (W, H), 0); r = 175 + 8 * math.sin(k / 6)
    ImageDraw.Draw(halo).ellipse((540 - r, 640 - r, 540 + r, 640 + r), fill=255)
    hm = np.asarray(halo.filter(ImageFilter.GaussianBlur(14)), np.float32)[..., None] / 255
    a = np.asarray(im, np.float32); hm = hm * np.clip((a.mean(2, keepdims=True) - 120) / 60, 0, 1); a = a * (1 - hm) + a * np.array([1.0, 0.93, 0.48], np.float32) * 1.08 * hm
    im = streaks(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), k, y0=780)
    return bottom_shade(glitch(im, max(0, 1 - k / 7)), 110)
# ---- shot 8: swinging lamp + golden orbs (user reference) ----
import cv2
from scipy.ndimage import gaussian_filter
PIV = (577, -320)                                   # pendulum pivot, above the frame
def _lamp_layers():
    base = np.asarray(img("s08_poverty")).copy()
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    d.polygon([(500, 0), (655, 0), (705, 60), (728, 88), (428, 88), (452, 55)], fill=255)
    d.ellipse((424, 58, 732, 116), fill=255)
    m = m.filter(ImageFilter.MaxFilter(5))
    lamp = Image.fromarray(base).convert("RGBA"); lamp.putalpha(m.filter(ImageFilter.GaussianBlur(1.5)))
    big = m.filter(ImageFilter.MaxFilter(21))
    plate = cv2.inpaint(base, np.asarray(big), 9, cv2.INPAINT_TELEA)
    plate = Image.fromarray(plate)
    # cord: from above the frame to the shade top
    return plate, lamp
_LAMP = None
def orb_sprite(R, seed):
    rng = np.random.default_rng(seed); n = 2 * R + 1
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1] / R; rr = np.sqrt(xx ** 2 + yy ** 2)
    inside = (rr <= 1).astype(np.float32)
    f = gaussian_filter(rng.standard_normal((n, n)), R / 7) ; f /= np.abs(f).max() + 1e-9
    swirl = 0.5 + 0.5 * np.sin(f * 26 + rr * 9)
    lines = np.clip((swirl - 0.8) * 5, 0, 1)                       # thin darker curls
    base = np.stack([255 - 8 * rr, 232 - 50 * rr, 120 - 95 * rr], -1)
    col = base * (1 - 0.3 * lines[..., None]) + np.array([255, 250, 210]) * np.clip(rr - 0.82, 0, 1)[..., None] * 3
    spark = np.exp(-((xx + 0.05) ** 2 + (yy + 0.05) ** 2) / 0.008) + 0.15 * np.exp(-(xx ** 2 + yy ** 2) / 0.2)
    col = col + spark[..., None] * np.array([255, 255, 255])
    alpha = np.clip((1 - rr) * R / 3, 0, 1) * inside
    rgba = np.dstack([np.clip(col, 0, 255), alpha * 255]).astype(np.uint8)
    P = R // 2; out = Image.new("RGBA", (n + 2 * P, n + 2 * P), (0, 0, 0, 0)); out.paste(Image.fromarray(rgba, "RGBA"), (P, P))
    return out.filter(ImageFilter.GaussianBlur(R / 34))
GOLD = [(170, 700, 92, 1, 0.0), (880, 1120, 150, 2, 1.9), (140, 1890, 205, 3, 3.3)]
_SPR = {}
def s08(k, n):
    global _LAMP
    if _LAMP is None: _LAMP = _lamp_layers()
    plate, lamp = _LAMP
    t = k / FPS
    ang = 7.0 * math.sin(2 * math.pi * t / 1.7 + 0.6)               # degrees, ~2 swings over the shot
    im = plate.copy()
    # moving pool of light under the lamp
    off = (PIV[1] - 60) * math.sin(math.radians(ang)) * -1
    pool = Image.new("L", (W, H), 0); ImageDraw.Draw(pool).ellipse((577 + off - 520, 40, 577 + off * 2.2 + 520, 1500), fill=70)
    pool = pool.filter(ImageFilter.GaussianBlur(160))
    im = Image.fromarray(np.clip(np.asarray(im, np.float32) * (0.86 + np.asarray(pool, np.float32)[..., None] / 255 * 0.9), 0, 255).astype(np.uint8))
    rot = lamp.rotate(ang, resample=Image.BICUBIC, center=PIV)
    d = ImageDraw.Draw(im)
    tx = PIV[0] + (0 - PIV[1]) * math.sin(math.radians(ang)) * -1
    im.paste(rot, (0, 0), rot)
    # bulb glow follows the lamp
    bx = 577 + (75 - PIV[1]) * math.sin(math.radians(-ang)); by = 75
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((bx - 60, by - 40, bx + 60, by + 40), fill=160)
    im.paste((255, 250, 235), (0, 0), g.filter(ImageFilter.GaussianBlur(40)))
    im = grade(kenburns(im, k, n, 1.05, 1.0, 0.02, 0.0), k, "bw")
    # golden orbs, floating, with a warm glow
    a = ease(k / 8)
    glow = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(glow)
    pos = []
    for x, y, R, sd, ph in GOLD:
        xx = x + 10 * math.sin(t * 1.3 + ph); yy = y - 18 * t + 12 * math.sin(t * 1.7 + ph)
        pos.append((xx, yy, R, sd)); gd.ellipse((xx - R * 1.25, yy - R * 1.25, xx + R * 1.25, yy + R * 1.25), fill=200)
    arr = np.asarray(im, np.float32) + np.asarray(glow.filter(ImageFilter.GaussianBlur(55)), np.float32)[..., None] / 255 * a * np.array([255, 200, 70]) * 0.6
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    for xx, yy, R, sd in pos:
        if (R, sd) not in _SPR: _SPR[(R, sd)] = orb_sprite(R, sd)
        sp = _SPR[(R, sd)].rotate(t * 25 * (1 if sd % 2 else -1), resample=Image.BICUBIC)
        if a < 1: sp.putalpha(sp.getchannel("A").point(lambda v: int(v * a)))
        im.paste(sp, (int(xx - sp.size[0] / 2), int(yy - sp.size[1] / 2)), sp)
    return bottom_shade(im, 120)
def s11(k, n):
    im = bottom_shade(grade(layered("s11_study", k, n, 1.06, 1.0, 0.015, k0=0, rise=160), k, "moody"), 110)
    return annotate(im, k, (24, 800, 420, 1290), "education", (430, 560),
                    ((560, 590), (720, 760), (430, 900)), ICE)
def s12(k, n):
    im = bottom_shade(grade(layered("s12_gang", k, n, 1.06, 1.0, 0.015, k0=0, rise=160), k, "moody"), 110)
    return annotate(im, k, (150, 620, 930, 1390), "gang", (120, 420),
                    ((210, 450), (80, 560), (190, 680)), (255, 120, 126))
def s13(k, n):
    a = kenburns(img("s11_study"), 20, n).crop((400, 0, 940, H))
    b = kenburns(img("s12_gang"), 20, n).crop((260, 0, 800, H))
    im = Image.new("RGB", (W, H), (8, 8, 12))
    off = int(80 * (1 - ease(k / 10)))
    im.paste(a.crop((0, 0, 540, H)), (-off, 0)); im.paste(b.crop((0, 0, 540, H)), (540 + off, 0))
    d = ImageDraw.Draw(im); d.line((540, 0, 540, H), fill=(255, 255, 255), width=4)
    im = bottom_shade(grade(im, k, "moody", ca=2), 140)
    label(im, "education", (60, 360), 4, k, ICE, 84); label(im, "a gang", (600, 360), 8, k, (255, 120, 126), 84)
    return im
def s14(k, n):
    """reference 'NVIDIA': photo inside a torn-paper hole on dark wood"""
    wood = np.asarray(kenburns(img("wood"), k, n, 1.04, 1.0, 0.02), np.float32) * 1.35
    photo = grade(layered("s14_torn", k, n, 1.12, 1.02, 0.03, k0=4), k, "bw", grain=0, ca=0)
    p = ease(k / 7); box = (-40, 380, 780, 1720)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(torn_mask(box, 5), fill=255)
    rim = Image.new("L", (W, H), 0); ImageDraw.Draw(rim).polygon(torn_mask(box, 5, out=26, seed2=11), fill=255)
    # tear-open: scale the hole from 85 % about its centre
    sc = 0.85 + 0.15 * p; cx, cy = 370, 1050
    M = cv2.getRotationMatrix2D((cx, cy), -2 * (1 - p), sc)
    m = np.asarray(m, np.float32); rim = np.asarray(rim, np.float32)
    m = cv2.warpAffine(m, M, (W, H)) / 255; rim = np.maximum(cv2.warpAffine(rim, M, (W, H)) / 255, m)
    m = cv2.GaussianBlur(m, (3, 3), 0)[..., None]; rim = cv2.GaussianBlur(rim, (3, 3), 0)[..., None]
    sh = cv2.GaussianBlur(np.roll(rim, 14, 0), (0, 0), 16)[..., None] if False else cv2.GaussianBlur(np.roll(rim[..., 0], 14, 0), (0, 0), 16)[..., None]
    fib = np.random.default_rng(1).normal(0, 10, (H, W, 1)).astype(np.float32)
    paper = np.array([238, 234, 226], np.float32) + fib
    a = wood * (1 - 0.6 * sh)
    a = a * (1 - rim) + paper * rim
    a = a * (1 - m) + np.asarray(photo, np.float32) * m
    im = grade(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), k, "none", grain=8, ca=2)
    return bottom_shade(im, 110)

# ---- shot 5 v2: reference-style layered build with beats on "defined" / "became?" ----
def _vblur(arr, v):
    if v <= 2: return arr
    L = int(v) | 1; return cv2.filter2D(arr, -1, np.ones((L, 1), np.float32) / L)

def _shift(arr, dy):
    M = np.float32([[1, 0, 0], [0, 1, dy]])
    return cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if arr.shape[2] == 3 else cv2.BORDER_CONSTANT)

_S5 = {}
def _s05_layers():
    if _S5: return _S5
    bg, subj, _, anchor = _layers("s05_success", (300, 540, 780, 1010))
    full = np.asarray(img("s05_success"), np.float32)
    crowd = np.load("crowd5.npy").astype(np.float32)
    man_a = np.asarray(subj, np.float32)[..., 3] / 255
    hole = cv2.dilate((man_a > 0.05).astype(np.uint8), np.ones((71, 71), np.uint8)).astype(np.float32)
    wgt = (1 - hole) * (1 - (crowd > 0.02)); wgt[1000:] = 0
    num = cv2.GaussianBlur(full * wgt[..., None], (0, 0), 45); den = cv2.GaussianBlur(wgt, (0, 0), 45)[..., None]
    wall = num / np.maximum(den, 1e-3)
    # rows below the wall: continue the last good wall row, darkening toward the floor
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    ext = cv2.GaussianBlur(wall[880:900].mean(0, keepdims=True), (0, 0), 160) * np.clip(1 - (yy - 900) / 2600, 0.55, 1)
    wall = np.where(yy > 900, ext, wall)
    keep = (wgt[..., None] > 0.5).astype(np.float32); keep = cv2.GaussianBlur(keep[..., 0], (0, 0), 14)[..., None]
    plate = full * keep + wall * (1 - keep)
    reg = np.zeros((H, W), np.float32); reg[985:, 340:740] = 1; reg = cv2.GaussianBlur(reg, (0, 0), 8)[..., None]
    plate = plate * (1 - reg) + full * reg
    _S5.update(plate=plate, crowd=np.dstack([full, crowd * 255]), man=np.asarray(subj, np.float32), anchor=anchor)
    return _S5

def _eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
K_DEF, K_WHO, K_BEC = 43, 61, 65          # frame offsets inside the shot for "defined", "who", "became?"

def _halo(plate, k, r_scale):
    if r_scale <= 0: return plate
    halo = Image.new("L", (W, H), 0); r = (175 + 8 * math.sin(k / 5)) * r_scale
    ImageDraw.Draw(halo).ellipse((540 - r, 640 - r, 540 + r, 640 + r), fill=255)
    hm = np.asarray(halo.filter(ImageFilter.GaussianBlur(14)), np.float32)[..., None] / 255
    hm = hm * np.clip((plate.mean(2, keepdims=True) - 110) / 60, 0, 1)
    return plate * (1 - hm) + plate * np.array([1.0, 0.93, 0.48], np.float32) * 1.1 * hm

def _ring(a, k, k0, col):
    q = (k - k0) / 10.0
    if not 0 <= q <= 1: return a
    r = 190 + 420 * _eo(q); ring = Image.new("L", (W, H), 0)
    ImageDraw.Draw(ring).ellipse((540 - r, 640 - r, 540 + r, 640 + r), outline=255, width=max(2, int(10 * (1 - q))))
    m = np.asarray(ring.filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255 * (1 - q)
    return a * (1 - m) + np.array(col, np.float32) * m

def s05(k, n):
    L = _s05_layers()
    # 1. wall plate whips down from above (0-5 f) with motion blur
    e = _eo(k / 5); v = (_eo(k / 5) - _eo((k - 1) / 5)) * 900
    halo_s = eob((k - 7) / 6, 2.2) if k >= 7 else 0               # halo pops in (overshoot) after the man lands
    plate = _halo(L["plate"], k, halo_s)
    a = _vblur(_shift(plate, -900 * (1 - e)), v * 1.2)
    # 2. man rises from behind the crowd (4-10 f), back-ease
    q = (k - 4) / 6
    if q > 0:
        em = eob(q); vm = abs(em - eob((k - 5) / 6)) * 520
        ax, ay = L["anchor"]; sc = 1 + 0.05 * k / n
        M = np.float32([[sc, 0, ax * (1 - sc)], [0, sc, ay * (1 - sc) + 520 * (1 - em)]])
        man = _vblur(cv2.warpAffine(L["man"], M, (W, H)), vm * 1.3)
        al = man[..., 3:] / 255; a = a * (1 - al) + man[..., :3] * al
    # 3. crowd rises from below (1-7 f) and keeps drifting up slowly (parallax)
    qc = (k - 1) / 6; ec = eob(qc, 1.2) if qc > 0 else 0
    vc = abs(ec - (eob((k - 2) / 6, 1.2) if k > 1 else 0)) * 760
    cr = _vblur(_shift(L["crowd"], 760 * (1 - ec) - 0.6 * k), vc * 1.3)
    al = cr[..., 3:] / 255; a = a * (1 - al) + cr[..., :3] * al
    # rings: on halo pop and on "defined"
    a = _ring(a, k, 8, (255, 236, 170)); a = _ring(a, k, K_DEF, (158, 198, 255))
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    # 4. camera: settle out, then snap in on "defined" (3 f, blur), slow push, shake on "became?"
    z = 1.08 - 0.08 * _eo(k / 14)
    sx = sy = 0
    cx, cy = 540, 700
    M = np.float32([[z, 0, cx * (1 - z) + sx], [0, z, cy * (1 - z) + sy]])
    arr = cv2.warpAffine(np.asarray(im), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    im = Image.fromarray(arr)
    # 5. grade switch: cold ice duotone before "defined", B&W + gold after (reference switches grade mid-scene)
    if k < K_DEF:
        g = np.asarray(grade(im, k, "bw", grain=7), np.float32) / 255
        l = g.mean(2, keepdims=True)
        g = (np.array([0.05, 0.05, 0.28]) * (1 - l) + np.array([0.70, 0.82, 1.0]) * l) * 0.75 + g * 0.25
        im = Image.fromarray(np.clip(g * 255, 0, 255).astype(np.uint8))
    else:
        im = grade(im, k, "bw", grain=7)
        a = np.asarray(im, np.float32); a = _halo(a, k, 1.0); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if k == K_DEF:                                              # 1-frame cyan invert flash cut
        inv = 255 - np.asarray(im, np.float32); im = Image.fromarray(np.clip(inv * np.array([0.55, 1.0, 1.0]), 0, 255).astype(np.uint8))
    im = streaks(im, k, y0=780)
    return bottom_shade(glitch(im, max(0, 1 - k / 7) + (0.6 if K_DEF <= k < K_DEF + 2 else 0)), 110)

# ---- shot 14 v2: paper-scrap turn-over (user request): the torn scrap flips over onto the wood, small scraps flutter in,
#      the scrap flips away at the end. Timings must match paper_sfx.py.
S14_FLIP_IN = (0, 10)          # big scrap: back -> front, frames
S14_SMALL = [(3, (905, 520), (170, 130), 16, 21), (6, (930, 1330), (150, 190), -11, 22), (9, (880, 330), (120, 100), 34, 23)]
S14_FLIP_OUT = 43              # flips away over the last 6 frames

def _flip_quad(box, theta, lift, cx=None):
    """4 corners of box after rotating `theta` (deg) about the vertical centre axis, with perspective keystone and lift"""
    x0, y0, x1, y1 = box; cx = (x0 + x1) / 2 if cx is None else cx; cy = (y0 + y1) / 2
    c = math.cos(math.radians(theta)); s = math.sin(math.radians(theta))
    pts = []
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        dx = (x - cx) * c; k = 1 + 0.22 * s * (x - cx) / max(x1 - x0, 1)    # near edge grows, far edge shrinks
        pts.append((cx + dx * lift, cy + (y - cy) * k * lift))
    return np.float32(pts)

def _paper_tex(h, w, seed, tone=(238, 234, 226)):
    r = np.random.default_rng(seed)
    fib = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.2) * 9 + r.normal(0, 4, (h, w)).astype(np.float32)
    return np.clip(np.array(tone, np.float32) + fib[..., None], 0, 255)

def _warp_layer(rgb, alpha, box, theta, lift):
    """warp an RGBA layer defined on the full frame so that `box` maps onto its flipped quad"""
    x0, y0, x1, y1 = box
    src = np.float32([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    M = cv2.getPerspectiveTransform(src, _flip_quad(box, theta, lift))
    return cv2.warpPerspective(rgb, M, (W, H)), cv2.warpPerspective(alpha, M, (W, H))

def _shadow(alpha, lift):
    off = int(14 + 60 * (lift - 1) * 10)
    return cv2.GaussianBlur(np.roll(np.roll(alpha, off, 0), off // 2, 1), (0, 0), 12 + 120 * (lift - 1))

_S14 = {}
def s14(k, n):
    wood = np.asarray(kenburns(img("wood"), k, n, 1.04, 1.0, 0.02), np.float32) * 1.35
    if not _S14:
        box = (-40, 380, 780, 1720)
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(torn_mask(box, 5), fill=255)
        rim = Image.new("L", (W, H), 0); ImageDraw.Draw(rim).polygon(torn_mask(box, 5, out=26, seed2=11), fill=255)
        m = cv2.GaussianBlur(np.asarray(m, np.float32) / 255, (3, 3), 0); rim = np.maximum(cv2.GaussianBlur(np.asarray(rim, np.float32) / 255, (3, 3), 0), m)
        smalls = []
        for kk, (sx, sy), (sw, sh), rot, seed in S14_SMALL:
            b = (sx - sw / 2, sy - sh / 2, sx + sw / 2, sy + sh / 2)
            mm = Image.new("L", (W, H), 0); ImageDraw.Draw(mm).polygon(torn_mask(b, seed, amp=12), fill=255)
            mm = np.asarray(mm.rotate(rot, center=(sx, sy), resample=Image.BICUBIC), np.float32) / 255
            smalls.append((kk, b, cv2.GaussianBlur(mm, (3, 3), 0)))
        _S14.update(box=box, m=m, rim=rim, paper=_paper_tex(H, W, 1), back=_paper_tex(H, W, 2, (214, 208, 196)), smalls=smalls)
    S = _S14; box = S["box"]
    # big scrap angle: 180 (back up) -> 0 (front) with a small settle overshoot; flips away at the end
    a0, a1 = S14_FLIP_IN
    q = (k - a0) / (a1 - a0)
    sm = lambda x: (lambda y: y * y * (3 - 2 * y))(min(max(x, 0), 1))
    theta = 180 * (1 - sm(q)) if q < 1 else 0.0
    if k >= S14_FLIP_OUT: theta = -90 * sm((k - S14_FLIP_OUT) / 4)
    lift = 1.0 + 0.09 * max(0.0, 1 - q) ** 2 + (0.05 * ease((k - S14_FLIP_OUT) / 5) if k >= S14_FLIP_OUT else 0)
    a = wood.copy()
    # small scraps (drawn first, under the big one)
    for kk, b, mm in S["smalls"]:
        qq = (k - kk) / 7
        if qq <= 0: continue
        th = 180 * (1 - (lambda y: y * y * (3 - 2 * y))(min(qq, 1))); lf = 1 + 0.25 * max(0.0, 1 - qq) ** 2
        tex = S["back"] if abs(th) > 90 else S["paper"]
        mmx = mm[:, ::-1] if False else mm
        rgb, al = _warp_layer(tex, mmx, b, th, lf)
        shd = _shadow(al, lf)
        a = a * (1 - 0.55 * shd[..., None]); a = a * (1 - al[..., None]) + rgb * al[..., None]
    if abs(theta) < 88 or abs(theta) > 92:
        if abs(theta) > 90:      # back of the scrap: plain paper, mirrored outline
            rgb_w, al_w = _warp_layer(S["back"], S["rim"], box, theta, lift)   # negative cos mirrors it
        else:                    # front: photo inside the paper rim; the boy rises once the scrap has landed
            photo = np.asarray(grade(layered("s14_torn", k, n, 1.12, 1.02, 0.03, k0=a1 + 2), k, "bw", grain=0, ca=0), np.float32)
            front = S["paper"] * (1 - S["m"][..., None]) + photo * S["m"][..., None]
            rgb_w, al_w = _warp_layer(front, S["rim"], box, theta, lift)
        shd = _shadow(al_w, lift)
        a = a * (1 - 0.6 * shd[..., None])
        # light the scrap by its angle (darker when tilted away)
        lit = 0.75 + 0.25 * abs(math.cos(math.radians(theta)))
        a = a * (1 - al_w[..., None]) + rgb_w * lit * al_w[..., None]
    im = grade(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), k, "none", grain=8, ca=2)
    return bottom_shade(im, 110)

SCENES = [("s02", 42, 87, s02), ("s05", 206, 293, s05), ("s08", 449, 552, s08),
          ("s11", 628, 710, s11), ("s12", 710, 787, s12), ("s13", 787, 846, s13), ("s14", 846, 895, s14)]

if __name__ == "__main__":
    import sys
    os.makedirs("ins", exist_ok=True)
    want = sys.argv[1:]
    for nm, a, b, fn in SCENES:
        if want and nm not in want: continue
        for k in range(b - a): fn(k, b - a).save(f"ins/{nm}_{k:03d}.png")
        print(nm, b - a)
