"""AI-image inserts for the 42 s cut, styled after the user's references."""
import math, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS = 1080, 1920, 30
D = "/home/user/Sadaf/clip/assets/ai_images_v2/"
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
def s02(k, n): return bottom_shade(kenburns(img("s02_growing_up"), k, n))
def s05(k, n):
    im = kenburns(img("s05_success"), k, n, 1.1, 1.0, 0.03, 0.4)
    # pale halo pulse behind the man (reference), scanline texture, glitch on entry
    halo = Image.new("L", (W, H), 0); r = 190 + 12 * math.sin(k / 6)
    ImageDraw.Draw(halo).ellipse((540 - r, 620 - r, 540 + r, 620 + r), fill=120)
    im.paste((255, 244, 200), (0, 0), halo.filter(ImageFilter.GaussianBlur(60)))
    im = scanlines(im, 0.07)
    return bottom_shade(glitch(im, max(0, 1 - k / 7)), 120)
# ---- shot 8: swinging lamp + golden orbs (user reference) ----
import cv2
from scipy.ndimage import gaussian_filter
PIV = (540, -320)                                   # pendulum pivot, above the frame
def _lamp_layers():
    base = np.asarray(img("s08_poverty")).copy()
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    d.polygon([(530, 0), (550, 0), (550, 126), (556, 126), (617, 266), (617, 284), (463, 284), (463, 266), (524, 126), (530, 126)], fill=255)
    d.ellipse((460, 256, 620, 292), fill=255)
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
    pool = Image.new("L", (W, H), 0); ImageDraw.Draw(pool).ellipse((540 + off * 2.2 - 480, 280, 540 + off * 2.2 + 480, 1700), fill=70)
    pool = pool.filter(ImageFilter.GaussianBlur(160))
    im = Image.fromarray(np.clip(np.asarray(im, np.float32) * (0.86 + np.asarray(pool, np.float32)[..., None] / 255 * 0.9), 0, 255).astype(np.uint8))
    rot = lamp.rotate(ang, resample=Image.BICUBIC, center=PIV)
    d = ImageDraw.Draw(im)
    tx = PIV[0] + (0 - PIV[1]) * math.sin(math.radians(ang)) * -1
    im.paste(rot, (0, 0), rot)
    # bulb glow follows the lamp
    bx = 540 + (275 - PIV[1]) * math.sin(math.radians(-ang)); by = 275
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((bx - 60, by - 40, bx + 60, by + 40), fill=160)
    im.paste((255, 250, 235), (0, 0), g.filter(ImageFilter.GaussianBlur(40)))
    im = kenburns(im, k, n, 1.05, 1.0, 0.02, 0.0)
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
    im = bottom_shade(kenburns(img("s11_study"), k, n, 1.06, 1.0, 0.015), 110)
    return annotate(im, k, (200, 460, 880, 1530), "education", (300, 230),
                    ((520, 350), (760, 360), (700, 450)), (255, 255, 255))
def s12(k, n):
    im = bottom_shade(kenburns(img("s12_gang"), k, n, 1.06, 1.0, 0.015), 110)
    return annotate(im, k, (260, 450, 870, 1460), "gang", (400, 230),
                    ((520, 350), (760, 360), (700, 440)), (255, 120, 126))
def s13(k, n):
    a = kenburns(img("s11_study"), 20, n).crop((270, 0, 810, H))
    b = kenburns(img("s12_gang"), 20, n).crop((270, 0, 810, H))
    im = Image.new("RGB", (W, H), (8, 8, 12))
    off = int(80 * (1 - ease(k / 10)))
    im.paste(a.crop((0, 0, 540, H)), (-off, 0)); im.paste(b.crop((0, 0, 540, H)), (540 + off, 0))
    d = ImageDraw.Draw(im); d.line((540, 0, 540, H), fill=(255, 255, 255), width=4)
    im = bottom_shade(im, 140)
    label(im, "education", (60, 360), 4, k, (255, 255, 255), 84); label(im, "a gang", (600, 360), 8, k, (255, 120, 126), 84)
    return im
def s14(k, n): return bottom_shade(kenburns(img("s14_torn"), k, n, 1.08, 1.0, 0.03), 120)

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
