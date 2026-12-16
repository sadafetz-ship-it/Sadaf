"""Halftone duotone collage ('print') look for ANY frame, same recipe as the approved shot 11-13 / 16 graphics:
background -> posterised duotone + halftone dots, highlights -> flat cream, subject -> high-contrast halftone with a
white sticker edge + drop shadow, paper fibre grain, slight misregistration, scan grid."""
import math, numpy as np, cv2
import onnxruntime as ort

W, H = 1080, 1920
CREAM = np.array([240, 236, 226], np.float32); INK = np.array([14, 16, 30], np.float32)
PAL = {"navy": ((10, 18, 52), (46, 72, 140), (158, 198, 255)),
       "red": ((30, 8, 12), (110, 30, 36), (255, 120, 126))}
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_S = None

def matte(rgb):
    global _S
    if _S is None: _S = ort.InferenceSession("/opt/anim-tools/models/birefnet_lite.onnx", providers=["CPUExecutionProvider"])
    x = cv2.resize(rgb.astype(np.uint8), (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    m = _S.run(None, {"input_image": x})[0][0, 0]
    if m.min() < 0 or m.max() > 1: m = 1 / (1 + np.exp(-m))
    return np.clip(cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1)

def halftone(l, cell, ang, ox=0.0, oy=0.0):
    c, s = math.cos(ang), math.sin(ang)
    u = ((_xx + ox) * c + (_yy + oy) * s) / cell; v = (-(_xx + ox) * s + (_yy + oy) * c) / cell
    du = u - np.floor(u) - 0.5; dv = v - np.floor(v) - 0.5
    d = np.sqrt(du * du + dv * dv) / 0.7071
    return np.clip((np.sqrt(1 - l) - d) * 6 + 0.5, 0, 1)

def stylize(rgb, m=None, pal="navy", glow=None, sticker=True, seed=0, subject_lift=None, keep_accents=True):
    """rgb float (H,W,3) 0..255, m subject matte 0..1 (None = compute). Returns float RGB."""
    dark, mid, ice = (np.array(c, np.float32) for c in PAL[pal])
    if m is None: m = matte(rgb)
    m = np.clip((m - 0.3) / 0.4, 0, 1)
    lum = cv2.GaussianBlur(rgb @ np.array([0.299, 0.587, 0.114], np.float32), (0, 0), 1.2) / 255
    lb = np.clip((lum - 0.04) / 0.5, 0, 1) ** 0.8
    post = np.round(lb * 3) / 3
    bg = dark * (1 - post[..., None]) + mid * post[..., None]
    bg = bg * (1 - 0.35 * halftone(np.clip(lb * 1.3, 0, 1), 11, math.radians(45))[..., None])
    if glow is not None:
        g = np.clip(1 - np.hypot(_xx - glow[0], _yy - glow[1]) / glow[2], 0, 1); g = np.round(g * 4) / 4 * 0.55
        bg = bg * (1 - g[..., None]) + ice * 0.55 * g[..., None]
    hi = cv2.GaussianBlur((lum > 0.55).astype(np.float32), (0, 0), 2)
    bg = bg * (1 - hi[..., None]) + CREAM * hi[..., None]
    if subject_lift is None:                     # auto exposure from the subject's own tones
        sel = lum[m > 0.5] if (m > 0.5).sum() > 500 else lum.ravel()
        p5, p95 = np.percentile(sel, 5), np.percentile(sel, 97)
        subject_lift = (p5, max(p95 - p5, 0.08), 0.85)
    a0, a1, gam = subject_lift
    ls = np.clip((lum - a0) / a1, 0, 1) ** gam; ls = ls * ls * (3 - 2 * ls)
    sd = halftone(ls, 7, math.radians(15))
    subj = CREAM * (1 - sd[..., None]) + INK * sd[..., None]
    subj = subj * (1 - 0.18 * (1 - ls[..., None])) + ice * 0.12 * ls[..., None]
    mh = (m > 0.5).astype(np.uint8)
    ms = cv2.GaussianBlur(mh.astype(np.float32), (0, 0), 1.0)
    out = bg
    if sticker and mh.any():
        edge = cv2.GaussianBlur(cv2.dilate(mh, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))).astype(np.float32), (0, 0), 1.2)
        sh = cv2.GaussianBlur(np.roll(np.roll(edge, 18, 0), 12, 1), (0, 0), 14) * 0.6
        out = out * (1 - sh[..., None]); out = out * (1 - edge[..., None]) + CREAM * edge[..., None]
    out = out * (1 - ms[..., None]) + subj * ms[..., None]
    if keep_accents:                              # saturated colour accents (gold halo, coins, red pin) stay in colour
        mx = rgb.max(2); mn = rgb.min(2); sat = (mx - mn) / (mx + 1e-3)
        acc = np.clip((sat - 0.38) / 0.15, 0, 1) * np.clip((mx - 110) / 50, 0, 1)
        acc = cv2.GaussianBlur(acc, (0, 0), 1.5)[..., None]
        out = out * (1 - acc) + np.clip(rgb * 1.08, 0, 255) * acc
    r = np.random.default_rng(seed)
    fib = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.5) * 6 + r.normal(0, 3, (H, W)).astype(np.float32)
    out = out + fib[..., None]; out[..., 2] = np.roll(out[..., 2], 3, 1)
    return np.clip(out, 0, 255)

def scan_grid(a, k, col=(158, 198, 255), x0=0, x1=W):
    c = np.array(col, np.float32); g = np.zeros((H, W), np.float32); step = 54
    g[:, x0 % step::step] = 0.10; g[::step, x0:x1] = np.maximum(g[::step, x0:x1], 0.10)
    g[:, x0 % (step * 4)::step * 4] = 0.20; g[::step * 4, x0:x1] = np.maximum(g[::step * 4, x0:x1], 0.20)
    g[:, :x0] = 0; g[:, x1:] = 0
    for y in range(0, H, step * 4):
        for x in range(x0 - x0 % (step * 4), x1, step * 4):
            if x < x0: continue
            g[max(0, y - 10):y + 11, max(0, x - 1):x + 2] = 0.65; g[max(0, y - 1):y + 2, max(0, x - 10):x + 11] = 0.65
    sy = (k * 46) % (H + 300) - 150; yy = np.arange(H, dtype=np.float32)[:, None]
    tr = np.clip(1 - (sy - yy) / 260, 0, 1) * (yy <= sy) * 0.22 + np.exp(-((yy - sy) / 2.5) ** 2) * 0.8
    tr = np.broadcast_to(tr, (H, W)).copy(); tr[:, :x0] = 0; tr[:, x1:] = 0
    return np.clip(a + (g[..., None] * 0.9 + tr[..., None] * 0.5) * (c - a * 0.6), 0, 255)

def paper_only(a, seed=0):
    """text-heavy frames: no dots / posterise, just paper fibre grain (the grid is added separately)"""
    r = np.random.default_rng(seed)
    fib = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.5) * 6 + r.normal(0, 3, (H, W)).astype(np.float32)
    return np.clip(a + fib[..., None], 0, 255)
