"""AI-image inserts for the 42 s cut, styled after the user's references."""
import math, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS = 1080, 1920, 30
D = "/home/user/Sadaf/clip/assets/ai_images/"
FONT = "/tmp/claude-0/s/379116401015/scratchpad/fonts/sat/"
ICE = (0x9E, 0xC6, 0xFF); RED = (214, 52, 60)
def B(s): return ImageFont.truetype(FONT + "Satoshi-Bold.otf", s)
def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
DEC = 0.82                                   # measured on the reference: remaining distance x0.82 per frame
def xo(k): return 0.0 if k <= 0 else 1 - DEC ** k

_cache = {}
def img(name):
    if name not in _cache:
        im = Image.open(D + name + ".png").convert("RGB").resize((W, H), Image.LANCZOS)
        _cache[name] = im.filter(ImageFilter.UnsharpMask(1.2, 60, 2))
    return _cache[name]

def kenburns(im, k, n, z0=1.08, z1=1.0, drift=0.02, cy=0.5):
    z = z1 + (z0 - z1) * 0.88 ** k + drift * k / n   # expo settle + constant push (never stops)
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

_LAST_A = [None]
def layered(name, k, n, z0=1.08, z1=1.0, drift=0.02, cy=0.5, box=None, k0=3, rise=300):
    """bg: settle zoom-out. subject: rises in from below (6 f, back-ease, motion blur) k0 frames after the bg, then keeps
    scaling toward camera (1.00 -> 1.05) while the bg recedes = parallax depth."""
    bg, subj, fr, (ax, ay) = _layers(name, box)
    out = kenburns(bg, k, n, z0, z1, drift, cy).convert("RGB")
    sb = kenburns(subj, k, n, z0, z1, drift, cy)
    _LAST_A[0] = None
    q = (k - k0) / 4.0
    rise = rise * 1.8
    if k > k0:
        e = xo(k - k0); v = (xo(k - k0) - xo(k - k0 - 1)) * rise
        dy = rise * (1 - e) - 0.6 * (k - k0); sc = 1.0 + 0.05 * (k / max(n, 1))
        M = np.float32([[sc, 0, ax * (1 - sc)], [0, sc, ay * (1 - sc) + dy]])
        arr = cv2.warpAffine(np.asarray(sb), M, (W, H), flags=cv2.INTER_LINEAR)
        if v > 2:
            L = min(int(v * 1.2), 151) | 1; arr = cv2.filter2D(arr, -1, np.ones((L, 1), np.float32) / L)
        alpha = 1.0 if k0 == 0 else min(1, q * 3)
        arr = arr.astype(np.float32); arr[..., 3] *= alpha
        sp = Image.fromarray(arr.astype(np.uint8), "RGBA"); out.paste(sp, (0, 0), sp)
        _LAST_A[0] = arr[..., 3] / 255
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
    return bottom_shade(im, 110)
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
def scan_grid(im, k, col=(158, 198, 255), x0=0, x1=W, mask=None):
    """scan grid overlay (user request for shots 11-13): fine grid, brighter major lines, crosshair ticks at the major
    crossings, frame-corner marks and a soft scan line sweeping down the frame"""
    a = np.asarray(im, np.float32); c = np.array(col, np.float32)
    g = np.zeros((H, W), np.float32)
    step = 54
    g[:, x0 % step::step] = 0.10; g[::step, x0:x1] = np.maximum(g[::step, x0:x1], 0.10)
    g[:, x0 % (step * 4)::step * 4] = 0.20; g[::step * 4, x0:x1] = np.maximum(g[::step * 4, x0:x1], 0.20)
    g[:, :x0] = 0; g[:, x1:] = 0
    for y in range(0, H, step * 4):
        for x in range(x0 - x0 % (step * 4), x1, step * 4):
            if x < x0: continue
            g[max(0, y - 10):y + 11, max(0, x - 1):x + 2] = 0.65; g[max(0, y - 1):y + 2, max(0, x - 10):x + 11] = 0.65
    # moving scan line: bright thin line + fading trail above it
    sy = (k * 46) % (H + 300) - 150
    yy = np.arange(H, dtype=np.float32)[:, None]
    trail = np.clip(1 - (sy - yy) / 260, 0, 1) * (yy <= sy) * 0.22 + np.exp(-((yy - sy) / 2.5) ** 2) * 0.8
    trail = np.broadcast_to(trail, (H, W)).copy(); trail[:, :x0] = 0; trail[:, x1:] = 0
    ov = g * 0.9 + trail * 0.5
    if mask is not None: ov = np.clip(ov * 1.9, 0, 1) * mask   # grid only on the object (stronger there), not over the frame
    a = a + ov[..., None] * (c - a * 0.6)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def s11(k, n):
    # printed / collage graphic version (user: too realistic) - no photo grade, just grain
    im = grade(layered("s11_study_gfx", k, n, 1.06, 1.0, 0.015, k0=0, rise=160), k, "none", grain=5, ca=2)
    im = bottom_shade(scan_grid(im, k, mask=_LAST_A[0] if _LAST_A[0] is not None else 0), 110)
    return annotate(im, k, (24, 800, 420, 1290), "education", (430, 560),
                    ((560, 590), (720, 760), (430, 900)), ICE)
def s12(k, n):
    im = grade(layered("s12_gang_gfx", k, n, 1.06, 1.0, 0.015, k0=0, rise=160), k, "none", grain=5, ca=2)
    im = bottom_shade(scan_grid(im, k, (255, 140, 146), mask=_LAST_A[0] if _LAST_A[0] is not None else 0), 110)
    return annotate(im, k, (150, 620, 930, 1390), "gang", (120, 420),
                    ((210, 450), (80, 560), (190, 680)), (255, 120, 126))
def s13(k, n):
    a = kenburns(img("s11_study_gfx"), 20, n).crop((400, 0, 940, H))
    b = kenburns(img("s12_gang_gfx"), 20, n).crop((260, 0, 800, H))
    im = Image.new("RGB", (W, H), (8, 8, 12))
    off = int(80 * (1 - ease(k / 10)))
    im.paste(a.crop((0, 0, 540, H)), (-off, 0)); im.paste(b.crop((0, 0, 540, H)), (540 + off, 0))
    d = ImageDraw.Draw(im); d.line((540, 0, 540, H), fill=(255, 255, 255), width=4)
    im = grade(im, k, "none", grain=6, ca=2)
    ma = np.asarray(kenburns(Image.open(MATTES + "s11_study_gfx.png").convert("L").resize((W, H)), 20, n).crop((400, 0, 940, H)), np.float32) / 255
    mb = np.asarray(kenburns(Image.open(MATTES + "s12_gang_gfx.png").convert("L").resize((W, H)), 20, n).crop((260, 0, 800, H)), np.float32) / 255
    mk = np.zeros((H, W), np.float32); mk[:, :540 - off] = ma[:, off:540]; mk[:, 540 + off:] = mb[:, :540 - off]   # follow the slide-in
    im = scan_grid(scan_grid(im, k, (158, 198, 255), 0, 540, mk), k, (255, 140, 146), 544, W, mk)
    im = bottom_shade(im, 140)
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
    # the light spot behind the man, separated so it can be switched off and flicked on
    yy2, xx2 = np.mgrid[0:H, 0:W].astype(np.float32); rr = np.hypot(xx2 - 540, yy2 - 640)
    ann = (rr > 300) & (rr < 360) & (yy2 < 820)
    base = plate[ann].mean(0)
    rad = np.clip(1 - (rr - 260) / 140, 0, 1)[..., None]
    glow = np.maximum(cv2.GaussianBlur(plate, (0, 0), 6) - base, 0) * rad
    _S5.update(glow=glow)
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

K_RISE = (5, 22)                           # man rises out of the crowd
K_GLOW = (24, 27, 31)                      # glow spot: flick on at 24, flick on at 27, then fade up from 31

def _glow_level(k):
    f1, f2, f3 = K_GLOW
    if k < f1: return 0.0
    if k < f1 + 2: return 0.9 if k == f1 else 0.25          # flick 1: on, decays
    if k < f2: return 0.0
    if k < f2 + 2: return 1.0 if k == f2 else 0.3           # flick 2
    if k < f3: return 0.0
    return _eo((k - f3) / 10)                                # then fades in and stays

def _halo_glow(a, k):
    g = _glow_level(k)
    if g <= 0: return a
    return a * (1 - g) + _halo(a, k, 1.0) * g

def s05(k, n):
    L = _s05_layers()
    # 1. wall plate whips down from above (0-5 f) with motion blur
    e = xo(k + 1); v = (xo(k + 1) - xo(k)) * 900
    plate = L["plate"] - L["glow"] * (1 - _glow_level(k))
    a = _vblur(_shift(plate, -900 * (1 - e)), v * 1.2)
    # 2. man emerges slowly from the bottom of the crowd (K_RISE), smooth ease-out, no overshoot
    q = (k - K_RISE[0]) / (K_RISE[1] - K_RISE[0])
    if q > 0:
        j = k - K_RISE[0]; em = 1 - 0.86 ** j; vm = (0.86 ** (j - 1) - 0.86 ** j) * 520 if j > 0 else 0
        ax, ay = L["anchor"]; sc = 1 + 0.05 * k / n
        M = np.float32([[sc, 0, ax * (1 - sc)], [0, sc, ay * (1 - sc) + 520 * (1 - em)]])
        man = _vblur(cv2.warpAffine(L["man"], M, (W, H)), vm * 1.3)
        al = man[..., 3:] / 255; a = a * (1 - al) + man[..., :3] * al
    # 3. crowd rises from below (1-7 f) and keeps drifting up slowly (parallax)
    qc = (k - 1) / 6; ec = xo(k - 1)
    vc = (xo(k - 1) - xo(k - 2)) * 760
    cr = _vblur(_shift(L["crowd"], 760 * (1 - ec) - 0.6 * k), vc * 1.3)
    al = cr[..., 3:] / 255; a = a * (1 - al) + cr[..., :3] * al
    # rings: on halo pop and on "defined"
    a = _ring(a, k, K_GLOW[-1], (255, 236, 170)); a = _ring(a, k, K_DEF, (158, 198, 255))
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    # 4. camera: settle out, then snap in on "defined" (3 f, blur), slow push, shake on "became?"
    z = 1.0 + 0.08 * 0.88 ** k + 0.0006 * k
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
        a = np.asarray(im, np.float32); a = _halo_glow(a, k); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    else:
        im = grade(im, k, "bw", grain=7)
        a = np.asarray(im, np.float32); a = _halo_glow(a, k); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if k == K_DEF:                                              # 1-frame cyan invert flash cut
        inv = 255 - np.asarray(im, np.float32); im = Image.fromarray(np.clip(inv * np.array([0.55, 1.0, 1.0]), 0, 255).astype(np.uint8))
    im = streaks(im, k, y0=780)
    return bottom_shade(im, 110)

def _paper_tex(h, w, seed, tone=(238, 234, 226)):
    r = np.random.default_rng(seed)
    fib = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.2) * 9 + r.normal(0, 4, (h, w)).astype(np.float32)
    return np.clip(np.array(tone, np.float32) + fib[..., None], 0, 255)

# ---- paper (not card) turn-over: the sheet turns about its vertical centre line while it cups/curls (edges lag, like
#      paper in air), drops onto the table from slightly above, then flutters flat. Rendered as vertical strips with perspective.
def paper_render(base, front, back, alpha, box, ang, bend, lift=0.0, dy=0.0, f=2600.0, nstr=40):
    """ang: turn angle in degrees (0 = front up, 180 = back up). bend: cup curl at the edges (deg).
    lift: height of the sheet centre above the table toward the camera (px). Returns composite and shadow mask."""
    x0, y0, x1, y1 = box; cx = (x0 + x1) / 2; cy = (y0 + y1) / 2; hw = (x1 - x0) / 2
    s = np.linspace(-1, 1, nstr + 1)
    phi = np.radians(ang + bend * s * np.abs(s))                 # local angle: edges lag the centre -> soft curl
    ds = hw / (nstr / 2)
    X = np.zeros(nstr + 1); Z = np.zeros(nstr + 1); mid = nstr // 2
    for i in range(mid, nstr):                                   # integrate outward from the centre line
        X[i + 1] = X[i] + math.cos(phi[i]) * ds; Z[i + 1] = Z[i] + math.sin(phi[i]) * ds
    for i in range(mid, 0, -1):
        X[i - 1] = X[i] - math.cos(phi[i - 1]) * ds; Z[i - 1] = Z[i] - math.sin(phi[i - 1]) * ds
    Z = Z + lift
    P = f / (f - Z)
    out = base.copy(); shadow = np.zeros((H, W), np.float32)
    ccx, ccy = 540.0, cy + dy
    for i in np.argsort(Z[:-1] + Z[1:]):
        xa, xb = x0 + (i) * ds, x0 + (i + 1) * ds
        pa, pb = P[i], P[i + 1]
        dst = np.float32([(ccx + (cx + X[i] - ccx) * pa, ccy + (y0 - cy) * pa), (ccx + (cx + X[i + 1] - ccx) * pb, ccy + (y0 - cy) * pb),
                          (ccx + (cx + X[i + 1] - ccx) * pb, ccy + (y1 - cy) * pb), (ccx + (cx + X[i] - ccx) * pa, ccy + (y1 - cy) * pa)])
        src = np.float32([(xa, y0), (xb + 1, y0), (xb + 1, y1), (xa, y1)])
        if abs(dst[1, 0] - dst[0, 0]) < 0.3: continue
        M = cv2.getPerspectiveTransform(src, dst)
        cphi = math.cos((phi[i] + phi[i + 1]) / 2)
        tex = front if cphi >= 0 else back
        xi0, xi1 = int(max(0, xa - 2)), int(min(W, xb + 3))
        strip_a = np.zeros_like(alpha)
        if xi1 > xi0: strip_a[:, xi0:xi1] = alpha[:, xi0:xi1]
        bx = cv2.boundingRect(np.round(dst).astype(np.int32)); bx0, by0 = max(0, bx[0] - 2), max(0, bx[1] - 2)
        bx1, by1 = min(W, bx[0] + bx[2] + 2), min(H, bx[1] + bx[3] + 2)
        if bx1 <= bx0 or by1 <= by0: continue
        T = np.float32([[1, 0, -bx0], [0, 1, -by0], [0, 0, 1]]) @ M
        rgb = cv2.warpPerspective(tex, T, (bx1 - bx0, by1 - by0)); al = cv2.warpPerspective(strip_a, T, (bx1 - bx0, by1 - by0))[..., None]
        lit = 0.6 + 0.4 * abs(cphi)
        reg = out[by0:by1, bx0:bx1]; reg[:] = reg * (1 - al) + rgb * lit * al
        sh = shadow[by0:by1, bx0:bx1]; sh[:] = np.maximum(sh, al[..., 0])
    return out, shadow

def paper_angles(k, k_in0, k_in1, k_out, n):
    """(angle, bend, lift, dy) for: turn-over while dropping (back -> front), settle flutter, flip away + rise at the end"""
    sm = lambda x: (lambda y: y * y * (3 - 2 * y))(min(max(x, 0), 1))
    if k < k_in1:
        q = min(max((k - k_in0) / (k_in1 - k_in0), 0), 1)
        return 180 * (1 - sm(q)), -85 * math.sin(math.pi * q), 420 * (1 - q) ** 2, -120 * (1 - q) ** 2
    if k_out is not None and k >= k_out:
        q = (k - k_out) / max(n - 1 - k_out, 1)
        return -180 * sm(q), 75 * math.sin(math.pi * q), 380 * sm(q) ** 1.5, -700 * sm(q) ** 2
    d = k - k_in1
    return 0.0, -16 * math.exp(-d / 3.0) * math.cos(d * 1.1), 30 * math.exp(-d / 2.5), 0.0

def corner_curl(front, back, alpha, box, c, R=0.11, ang_deg=38.0):
    """Paper turning over with a curl that starts at the TOP-LEFT corner and sweeps diagonally to the bottom-right.
    c: curl line position along the diagonal (0 = top-left corner, 1 = bottom-right). Behind the line (u < c - R) the
    sheet shows its front; ahead of it (u > c) still its back; in the band the lifted fold shows the back curving over,
    lit like a cylinder, casting a soft shadow. Returns (rgb, alpha) for the full frame."""
    x0, y0, x1, y1 = box
    th = math.radians(ang_deg); dx, dy = math.cos(th), math.sin(th)
    span = (x1 - x0) * dx + (y1 - y0) * dy
    u = ((_xx - x0) * dx + (_yy - y0) * dy) / span                       # 0 at top-left corner, 1 at bottom-right
    rgb = np.where((u < c)[..., None], front, back).astype(np.float32)
    al = alpha.copy()
    band = (u >= c - R) & (u < c)
    if band.any():
        tt = np.clip((c - u) / R, 0, 1)                                  # 0 at the fold line, 1 at the curl's top
        # source of the fold: the part of the sheet beyond the line, folded back (mirrored about the line, stretched)
        us = c + (c - u) * 1.7
        shift = (us - u) * span
        sx = (_xx + shift * dx).astype(np.float32); sy = (_yy + shift * dy).astype(np.float32)
        fold = cv2.remap(back, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        fa = cv2.remap(alpha, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        lit = (0.62 + 0.55 * np.sin(np.pi * (0.15 + 0.7 * tt)) - 0.25 * tt ** 3)[..., None]
        fa = fa * band
        rgb = rgb * (1 - fa[..., None]) + fold * lit * fa[..., None]
        al = np.maximum(al, fa)
    # shadows: under the curl onto the turned (front) side, and a thin crease shade just ahead of the line
    sh_front = np.clip(1 - np.abs((c - R - u) / 0.07), 0, 1) * (u < c - R) * 0.55
    sh_crease = np.clip(1 - (u - c) / 0.025, 0, 1) * (u >= c) * 0.35
    rgb = rgb * (1 - (sh_front + sh_crease)[..., None])
    return rgb, al

S14_CURL = (2, 15)            # top-left corner curl sweeps across the big sheet (frames)
S14_OUT = 43                  # curls back over from the top-left corner and lifts away
S14_SMALL = [(4, (905, 520), (170, 130), 16, 21), (7, (930, 1330), (150, 190), -11, 22), (10, (880, 330), (120, 100), 34, 23)]
_S14 = {}
def s14(k, n):
    wood = np.asarray(kenburns(img("wood"), k, n, 1.04, 1.0, 0.02), np.float32) * 1.35
    sm = lambda x: (lambda y: y * y * (3 - 2 * y))(min(max(x, 0), 1))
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
            smalls.append((kk, (b[0] - 25, b[1] - 25, b[2] + 25, b[3] + 25), cv2.GaussianBlur(mm, (3, 3), 0)))
        _S14.update(box=(-60, 360, 800, 1740), m=m, rim=rim, paper=_paper_tex(H, W, 1), back=_paper_tex(H, W, 2, (222, 216, 204)), smalls=smalls)
    S = _S14
    a = wood.copy()
    def put(rgb, al, drop):
        nonlocal a
        shd = cv2.GaussianBlur(np.roll(np.roll(al, int(14 + drop), 0), int(7 + drop / 2), 1), (0, 0), 10 + drop)[..., None]
        a = a * (1 - 0.55 * shd); a = a * (1 - al[..., None]) + rgb * al[..., None]
    for kk, b, mm in S["smalls"]:                       # small scraps drop in and curl over from their top-left corners too
        if k < kk - 2: continue
        q = (k - kk) / 7; c = -0.15 + 1.4 * sm(q)
        rgb, al = corner_curl(S["paper"], S["back"], mm, b, c, R=0.16)
        sc = 1 + 0.12 * (1 - sm((k - kk + 2) / 3))
        if sc > 1.001:
            cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; M = np.float32([[sc, 0, cx * (1 - sc)], [0, sc, cy * (1 - sc)]])
            rgb = cv2.warpAffine(rgb, M, (W, H)); al = cv2.warpAffine(al, M, (W, H))
        put(rgb, al, 20 * (sc - 1) / 0.12)
    # big sheet: drops in back-up (0-2 f), curl from the top-left corner turns it over (2-15 f), curls back + lifts at the end
    photo = np.asarray(grade(layered("s14_torn", k, n, 1.12, 1.02, 0.03, k0=S14_CURL[1] + 1), k, "bw", grain=0, ca=0), np.float32)
    front = S["paper"] * (1 - S["m"][..., None]) + photo * S["m"][..., None]
    if k < S14_OUT:
        q = (k - S14_CURL[0]) / (S14_CURL[1] - S14_CURL[0]); c = -0.15 + 1.32 * sm(q)
        rgb, al = corner_curl(front, S["back"], S["rim"], S["box"], c)
        sc = 1 + 0.06 * (1 - sm(k / 3)); drop = 30 * (1 - sm(k / 3))
    else:                                               # turning back over from the top-left, then lifting off
        q = (k - S14_OUT) / (n - 1 - S14_OUT); c = -0.15 + 1.32 * sm(q * 1.15)
        rgb, al = corner_curl(S["back"], front, S["rim"], S["box"], c)
        sc = 1 + 0.08 * sm((q - 0.6) / 0.4); drop = 40 * sm((q - 0.6) / 0.4)
    if sc > 1.001:
        M = np.float32([[sc, 0, 370 * (1 - sc)], [0, sc, 1050 * (1 - sc)]])
        rgb = cv2.warpAffine(rgb, M, (W, H)); al = cv2.warpAffine(al, M, (W, H))
    put(rgb, al, drop)
    im = grade(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), k, "none", grain=8, ca=2)
    return bottom_shade(im, 110)

SCENES = [("s02", 42, 87, s02), ("s05", 206, 293, s05), ("s08", 449, 552, s08),
          ("s11", 628, 710, s11), ("s12", 710, 787, s12), ("s14", 846, 895, s14)]

if __name__ == "__main__":
    import sys
    os.makedirs("ins", exist_ok=True)
    want = sys.argv[1:]
    for nm, a, b, fn in SCENES:
        if want and nm not in want: continue
        for k in range(b - a): fn(k, b - a).save(f"ins/{nm}_{k:03d}.png")
        print(nm, b - a)
