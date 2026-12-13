"""Kinetic-type inserts (user reference: blurred repeating words behind, centred line, glowing scribble underline) in ice blue."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

F = "/tmp/claude-0/s/379116401015/scratchpad/fonts/sat/"
W, H, FPS = 1080, 1920, 30
ICE = (0x9E, 0xC6, 0xFF)
def B(s): return ImageFont.truetype(F + "Satoshi-Bold.otf", s)
def Rg(s): return ImageFont.truetype(F + "Satoshi-Regular.otf", s)

SCENES = {
    "k1": dict(f0=356, f1=449, bg="10TH GRADE",
               words=[("the", 11.92), ("summer", 12.12), ("after", 13.36), ("10th", 13.91), ("grade", 14.12)],
               hi=(3, 5), draw_at=13.91),
    "k2": dict(f0=1006, f1=1082, bg="EDUCATION",
               words=[("really", 33.40), ("take", 33.66), ("education", 34.67), ("seriously", 35.06)],
               hi=(2, 4), draw_at=34.67),
}

def bg_row(text, size=250, grey=64):
    f = B(size); unit = text + "  "; w = int(f.getlength(unit))
    im = Image.new("L", (w * 3, int(size * 1.25)), 0); d = ImageDraw.Draw(im)
    for i in range(3): d.text((i * w, size * 0.05), unit, font=f, fill=grey)
    return im.filter(ImageFilter.GaussianBlur(7)), w

def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3

def scribble_path(x0, x1, y):
    """[(x, y, radius)] like a fast hand-drawn neon underline: stroke 1 under the words, a sharp turn, stroke 2 sweeping back lower and tapering"""
    P = []; L = x1 - x0
    for i in range(300):
        t = i / 299
        P.append((x0 + L * t, y + 6 * math.sin(t * math.pi) - 5 * t ** 2, 2.6 + 1.0 * math.sin(t * math.pi)))
    for i in range(24):                                     # tight turn
        t = i / 23; ang = -math.pi / 2 + math.pi * t
        P.append((x1 + 7 * math.cos(ang), y - 5 + 6 + 6 * math.sin(ang), 2.6))
    for i in range(340):
        t = i / 339
        P.append((x1 - (L + 70) * t, y + 7 + 22 * t + 8 * math.sin(t * math.pi), max(0.5, 2.6 * (1 - t) ** 1.1)))
    return P

def scribble(img, x0, x1, y, p, scale=1.0):
    """draw at 4x on a local canvas and downsample, so thin parts stay smooth"""
    P = scribble_path(x0, x1, y); n = int(len(P) * p)
    if n < 2: return
    S = 4; bx0, by0 = int(x0 - 110), int(y - 30); bw, bh = int(x1 - x0 + 150), 100
    c = Image.new("L", (bw * S, bh * S), 0); d = ImageDraw.Draw(c)
    for (xa, ya, ra), (xb, yb, rb) in zip(P[:n - 1], P[1:n]):
        r = max(0.35, ra * scale) * S
        d.line(((xa - bx0) * S, (ya - by0) * S, (xb - bx0) * S, (yb - by0) * S), fill=255, width=max(1, int(2 * r)))
        d.ellipse(((xb - bx0) * S - r, (yb - by0) * S - r, (xb - bx0) * S + r, (yb - by0) * S + r), fill=255)
    img.paste(255, (bx0, by0), c.resize((bw, bh), Image.LANCZOS))

def render(name, out_dir):
    S = SCENES[name]; n = S["f1"] - S["f0"]
    rows = [(380, +1), (620, -1), (860, +1), (1240, -1), (1480, +1), (1720, -1)]
    strip, uw = bg_row(S["bg"])
    f = Rg(78); words = [w for w, _ in S["words"]]
    line = "< " + " ".join(words) + " >"
    while f.getlength(line) > 1000: f = Rg(f.size - 2)
    lx = (W - f.getlength(line)) / 2; ly = 1010
    # x positions of each word
    xs = []; x = lx + f.getlength("< ")
    for w in words: xs.append(x); x += f.getlength(w + " ")
    hx0 = xs[S["hi"][0]] - 6; hx1 = xs[S["hi"][1] - 1] + f.getlength(words[S["hi"][1] - 1]) + 8
    vign = Image.new("L", (W, H), 0); ImageDraw.Draw(vign).ellipse((-200, 500, W + 200, 1500), fill=110)
    vign = vign.filter(ImageFilter.GaussianBlur(160))
    navy = Image.new("RGB", (W, H), (14, 10, 70))
    for k in range(n):
        t = (S["f0"] + k + 0.5) / FPS
        im = Image.new("RGB", (W, H), (8, 8, 12)); im.paste(navy, (0, 0), vign)
        # drifting blurred background words
        for i, (y, dirn) in enumerate(rows):
            off = int((i * 173 + k * 1.6 * dirn) % uw)
            im.paste((92, 94, 104), (0, y - 120), strip.crop((off, 0, off + W, strip.size[1])))
        # vertical fade of background toward the centre line
        fade = Image.new("L", (W, H), 0); ImageDraw.Draw(fade).rectangle((0, 880, W, 1160), fill=255)
        im.paste((8, 8, 12), (0, 0), fade.filter(ImageFilter.GaussianBlur(90)).point(lambda v: v * 0.9))
        # centre line: settle 104→100 % over the first 12 frames
        txt = Image.new("L", (W, H), 0); dt = ImageDraw.Draw(txt)
        dt.text((lx, ly), "<", font=f, fill=255, anchor="ls")
        dt.text((xs[-1] + f.getlength(words[-1] + " "), ly), ">", font=f, fill=255, anchor="ls")
        for (w, on), x in zip(S["words"], xs):
            a = 0.28 + 0.72 * ease((t - on + 0.02) / 0.1)
            dt.text((x, ly), w, font=f, fill=int(255 * a), anchor="ls")
        und = Image.new("L", (W, H), 0); core = Image.new("L", (W, H), 0)
        pr = ease((t - S["draw_at"]) / 0.5)
        scribble(und, hx0, hx1, ly + 22, pr); scribble(core, hx0, hx1, ly + 22, pr, 0.4)
        sc = 1.04 - 0.04 * ease(k / 12)
        if sc != 1:
            def z(m):
                s = m.resize((int(W * sc), int(H * sc)), Image.BICUBIC); l = (s.size[0] - W) // 2; tp = int(1010 * sc - 1010)
                return s.crop((l, tp, l + W, tp + H))
            txt, und, core = z(txt), z(und), z(core)
        glow_t = txt.filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * 0.5)
        glow_u = und.filter(ImageFilter.GaussianBlur(7)); bloom = und.filter(ImageFilter.GaussianBlur(40))
        arr = np.asarray(im, np.float32)
        def add(mask, col, gain):
            nonlocal arr
            m = np.asarray(mask, np.float32)[..., None] / 255 * gain
            arr = arr + m * np.array(col, np.float32)
        add(bloom, (40, 110, 255), 3.0); add(glow_u, (70, 140, 255), 2.4); add(glow_t, (255, 255, 255), 0.35)
        arr = np.clip(arr, 0, 255)
        out = Image.fromarray(arr.astype(np.uint8))
        out.paste((255, 255, 255), (0, 0), txt); out.paste(ICE, (0, 0), und); out.paste((232, 242, 255), (0, 0), core)
        out.save(f"{out_dir}/{name}_{k:03d}.png")
    return n

if __name__ == "__main__":
    import os, sys
    os.makedirs("kin", exist_ok=True)
    for nm in (sys.argv[1:] or SCENES): print(nm, render(nm, "kin"))
