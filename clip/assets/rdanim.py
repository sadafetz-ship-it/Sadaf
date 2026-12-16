"""Animate the 9 approved redesign shots into frame sequences rd/seq/s{n}_{k:03d}.png, timed to the spoken words.
Moves: background settle 1.05 -> 1.0, speaker cut-out rises in (back-ease), big word slides up behind the speaker on its
word, labels / dialog / note pop in (scale 0.6 -> 1.06 -> 1, 6 f) on their word, computer screen types word by word."""
import sys, os, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
import redesign as R
from redesign import W, H, F, ICE, RED, YEL, AI

os.makedirs("rd/seq", exist_ok=True)
def eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def eob(x, c=1.6): x = min(max(x, 0), 1); return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def element(a, fn):
    """render an element with fn on a copy; return (composite, mask of what it changed)"""
    c = fn(a.copy()); m = (np.abs(c - a).max(2) > 1.0).astype(np.float32)
    m = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)), (0, 0), 0.8)
    return c, m

# ---- reference motion (measured on the user's green reference, 30 fps) ----
# entrances: exponential ease-out, remaining distance x0.82 every frame (lands in ~20-25 f), motion blur ~ speed,
# opacity up in the first 4 f; after landing nothing stops: a slow constant drift keeps going.
DEC = 0.82
def xo(k):                       # 0 -> 1, measured expo-out
    return 0.0 if k <= 0 else 1 - DEC ** k
def _blur_dir(img, v, vert=True):
    L = int(abs(v)) | 1
    if L < 3: return img
    L = min(L, 151); ker = np.ones((L, 1) if vert else (1, L), np.float32) / L
    return cv2.filter2D(img, -1, ker)

def pop(a, fn, k, k0, cx, cy, dur=None, dy0=170, s0=0.9, drift=0.5):
    """element glides up into place: expo-out from dy0 px below and scale s0, vertical blur ~ speed, then keeps drifting up"""
    if k < k0: return a
    j = k - k0; e = xo(j); v = dy0 * (xo(j) - xo(j - 1))
    c, m = element(a, fn)
    dy = dy0 * (1 - e) - drift * j; s = s0 + (1 - s0) * e; al = min(1.0, j / 4 + 0.15)
    M = np.float32([[s, 0, cx * (1 - s)], [0, s, cy * (1 - s) + dy]])
    cw = cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    mw = cv2.warpAffine(m, M, (W, H)) * al
    cw = _blur_dir(cw, v * 1.2); mw = _blur_dir(mw, v * 1.2)
    return a * (1 - mw[..., None]) + cw * mw[..., None]

def slide(a, fn, k, k0, dy0=140, dur=None):
    return pop(a, fn, k, k0, W / 2, H / 2, dy0=dy0, s0=1.0, drift=0.3)

def settle(a, k, z0=1.05, dur=None, push=0.0007):
    """camera: expo settle from z0 (x0.88/frame) plus a constant slow push that never stops"""
    z = 1 + (z0 - 1) * 0.88 ** k + push * k
    M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]])
    return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def rise(k, k0=0, dur=None, d0=300):
    return d0 * (1 - xo(k - k0))

def fin(a, k, seed):
    return R.finish(a, seed * 1000 + k)

# ------------------------------------------------------------------ shots (k = frame inside the shot, f = frame RGB float)
def s01(k, f, m):
    a = f * 0.62 + R.bw(f) * 0.18; a = R.vignette(a, 0.7)
    a = pop(a, dialog, k, 19 - 3, 540, 1170)
    return fin(settle(a, k), k, 1)

def dialog(a):
    bx0, by0, bx1, by1 = 120, 1010, 960, 1330
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rectangle((bx0, by0, bx1, by1), fill=(236, 236, 236, 255), outline=(20, 20, 20, 255), width=4)
    d.rectangle((bx0 + 4, by0 + 4, bx1 - 4, by0 + 56), fill=(24, 52, 150, 255))
    d.text((bx0 + 20, by0 + 30), "Life.exe", font=F(30), fill=(255, 255, 255), anchor="lm")
    d.rectangle((bx1 - 50, by0 + 12, bx1 - 14, by0 + 48), fill=(210, 210, 210, 255), outline=(20, 20, 20, 255), width=2)
    d.text((bx1 - 32, by0 + 30), "x", font=F(28), fill=(20, 20, 20), anchor="mm")
    d.text(((bx0 + bx1) / 2, by0 + 150), "WHEN YOU WERE FOUR", font=R.fit_font("WHEN YOU WERE FOUR", bx1 - bx0 - 80, 84), fill=(14, 14, 14), anchor="mm")
    d.rectangle((W / 2 - 110, by1 - 92, W / 2 + 110, by1 - 34), fill=(222, 222, 222, 255), outline=(20, 20, 20, 255), width=3)
    d.text((W / 2, by1 - 63), "Done", font=F(34, "Regular"), fill=(14, 14, 14), anchor="mm")
    al = np.asarray(L, np.float32)[..., 3] / 255
    a = a * (1 - cv2.GaussianBlur(np.roll(al, 22, 0), (0, 0), 20)[..., None] * 0.7)
    return R.paste_rgba(a, L)

_BG3 = None
def s03(k, f, m):          # frames 87-185: low-angle street view up at the worn apartment building, blue sky, crows (user ref)
    global _BG3
    if _BG3 is None:
        _BG3 = R.cover(AI + "p03d_lowangle_building.png", 1.0)
    # camera: settle in from 1.10, then keep a slow push + tilt up toward the sky (building sinks slightly)
    z = 1.03 + 0.07 * 0.88 ** k + 0.03 * k / 98
    ty = 30 * k / 98
    M = np.float32([[z, 0, 540 * (1 - z)], [0, z, 1200 * (1 - z) + ty]])
    a = cv2.warpAffine(_BG3, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return fin(a, k, 3)

def s04(k, f, m):          # 185-206
    bg = R.grad_bg((10, 14, 40), (4, 6, 16))
    for i, y in enumerate(range(140, 1900, 190)):
        off = (k * 7) * (1 if i % 2 else -1) - 120 * (i % 2)
        L = R.text_layer(lambda d, im, y=y, off=off: d.text((off - 200, y), "IS THERE  IS THERE  IS THERE  IS THERE", font=F(170), fill=(40, 52, 110, 255)))
        bg = R.paste_rgba(bg, L)
    fg, mm = R.place(f * 0.95, m, 0.72, 0, 40 + rise(k, 0, 6, 260))
    a = R.comp(bg, fg, mm, 0.5)
    return fin(settle(a, k), k, 4)

def s06(k, f, m):          # 293-356
    F0 = 293
    bg = R.grad_bg((150, 22, 26), (60, 6, 10)); bg = R.halftone(bg, 6, 0.10)
    bg = slide(bg, lambda x: R.big_behind(x, "BIGGEST", (238, 232, 226), 560, 300), k, 305 - 4 - F0)
    fg = R.bw(f, 1.25, 8) * np.array([1.0, 0.97, 0.95])
    fg, mm = R.place(fg, m, 0.66, 0, 30 + rise(k))
    a = R.comp(bg, fg, mm, 0.65)
    a = pop(a, lambda x: R.tag(x, (540, 1330), [("moment of my life", 64)], bg=(240, 236, 228), rot=-3), k, 322 - 3 - F0, 540, 1330)
    return fin(settle(a, k), k, 6)

_C10 = None
def s10(k, f, m):          # 591-628
    global _C10
    F0 = 591
    if _C10 is None:
        a = R.cover(AI + "p10_computer.png", 1.55, 0.5); a = R.halftone(a, 6, 0.10)
        l = a.mean(2); ys, xs = np.where(l[200:1300] > 200); ys = ys + 200
        _C10 = (a, int(np.median(xs)), int(np.median(ys)), int(np.percentile(xs, 95) - np.percentile(xs, 5)))
    a, cx, cy, sw = _C10; a = a.copy()
    t = k + F0
    words = [w for w, on in (("I", 594), ("only", 605), ("knew", 611)) if t >= on - 2]
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    f_ = R.fit_font("I only knew", sw * 0.78, 110); full = f_.getlength("I only knew"); th = f_.size
    x0t = cx - full / 2
    d.text((x0t, cy - 10), " ".join(words), font=f_, fill=(20, 40, 90), anchor="lm")
    if t < 613 and ((k // 4) % 2 == 0 or t < 611):   # blinking caret while typing
        cxr = x0t + f_.getlength(" ".join(words)) + 6 if words else x0t
        d.rectangle((cxr, cy - 10 - th / 2, cxr + 6, cy - 10 + th / 2), fill=(20, 40, 90, 255))
    if t >= 613:                       # selection box + handles + cursor once the line is typed
        x0, y0, x1, y1 = x0t - 18, cy - 10 - th / 2 - 8, x0t + full + 18, cy - 10 + th / 2 + 14
        d.rectangle((x0, y0, x1, y1), outline=(40, 40, 40, 255), width=2)
        for px, py in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): d.rectangle((px - 6, py - 6, px + 6, py + 6), fill=(20, 20, 20, 255))
        d.polygon([(x0 - 2, y1 + 2), (x0 - 2, y1 + 34), (x0 + 7, y1 + 26), (x0 + 15, y1 + 40), (x0 + 20, y1 + 37), (x0 + 13, y1 + 23), (x0 + 24, y1 + 23)], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))
    if t >= 622:
        d.text((cx, cy - 10 + th / 2 + 48), "two kinds of people", font=F(30, "Regular"), fill=(60, 60, 60), anchor="mm")
    a = R.paste_rgba(a, L)
    return fin(settle(a, k, 1.08, 14), k, 10)

_BG15 = None
def s15(k, f, m):          # 895-956
    global _BG15
    F0 = 895
    if _BG15 is None:
        bg = R.cover(AI + "s12_gang.png", 1.1); bg = cv2.GaussianBlur(R.bw(bg, 1.1, 40), (0, 0), 8)
        _BG15 = R.halftone(bg * np.array([1.05, 0.85, 0.85]), 6, 0.10)          # brighter (user: too dark)
    fg, mm = R.place(np.clip(R.bw(f, 1.2, 55) * 1.15, 0, 255), m, 0.70, 0, 40 + rise(k))
    a = R.comp(_BG15, fg, mm, 0.45)
    a = pop(a, lambda x: R.tag(x, (520, 1300), [("a gang.", 96)], bg=RED, fg=(250, 245, 240), rot=3), k, 924 - 3 - F0, 520, 1300)
    return fin(settle(a, k), k, 15)

def s16(k, f, m):          # 956-1006
    F0 = 956
    a = R.cover(AI + "p16_chess_gfx.png", 1.0)
    a = pop(a, lambda x: R.tag(x, (540, 330), [("I DECIDED", 110)], bg=ICE, fg=(12, 18, 40), rot=-2, pad=(40, 22)), k, 969 - 3 - F0, 540, 330)
    a = pop(a, lambda x: R.tag(x, (560, 1250), [("so i'm gonna...", 56)], bg=(236, 232, 222), rot=2), k, 984 - 3 - F0, 560, 1250)
    return fin(settle(a, k, 1.08, 16), k, 16)

_BG18 = None
def s18(k, f, m):          # 1082-1209
    global _BG18
    F0 = 1082
    if _BG18 is None:
        _BG18 = cv2.GaussianBlur(R.cover(AI + "p18_stable_bg.png", 1.05), (0, 0), 4) * 0.9
    a = _BG18.copy()
    note = lambda x: R.paper_note(x, 540, 820, 760, 360, [("choosing", 46, "Regular", (60, 60, 60)), ("a stable life", 104, "Bold", (24, 24, 30))], rot=-3)
    a = pop(a, note, k, 0, 540, 820, dur=7)
    a = pop(a, lambda x: R.tag(x, (720, 1130), [("vs. the chaos of crime", 46)], bg=RED, fg=(250, 245, 240), rot=4), k, 1152 - 3 - F0, 720, 1130)
    return fin(settle(a, k, 1.06, 20), k, 18)

def s19(k, f, m):          # 1209-1266
    F0 = 1209
    bg = R.grad_bg((214, 228, 248), (120, 150, 200)); bg = R.halftone(bg, 6, 0.06)
    bg = slide(bg, lambda x: R.big_behind(x, "MASSIVE", (16, 24, 60), 600, 260), k, 1245 - 4 - F0)
    fg, mm = R.place(f, m, 0.66, 0, 30 + rise(k))
    a = R.comp(bg, fg, mm, 0.5)
    a = pop(a, lambda x: R.tag(x, (540, 1330), [("yeah, that was", 52)], bg=(16, 24, 60), fg=(236, 240, 250), rot=-2), k, 1211 - 3 - F0, 540, 1330)
    return fin(settle(a, k), k, 19)

# shot -> (first frame, end frame, fn, needs speaker matte)
SHOTS = {1: (0, 42, s01, False), 3: (87, 185, s03, False), 4: (185, 206, s04, True), 6: (293, 356, s06, True),
         10: (591, 628, s10, False), 15: (895, 956, s15, True), 16: (956, 1006, s16, False),
         18: (1082, 1209, s18, False), 19: (1209, 1266, s19, True)}

if __name__ == "__main__":
    want = [int(x) for x in sys.argv[1:]] or list(SHOTS)
    src = "rd/v3_base_src.mp4"
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    k = 0; last = max(SHOTS[n][1] for n in want)
    while k < last:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        for n in want:
            a0, a1, fn, need = SHOTS[n]
            if a0 <= k < a1:
                f = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
                m = R.matte(f.astype(np.uint8)) if need else None
                fn(k - a0, f, m).save(f"rd/seq/s{n:02d}_{k - a0:03d}.png", compress_level=1)
        if k % 50 == 0: print(k, flush=True)
        k += 1
    rd.kill(); print("done")
