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

def scribble(d, x0, x1, y, p, width=7, col=255):
    """two-stroke underline: left→right just under the words, then a loop back slightly lower; drawn to progress p"""
    pts = []
    for i in range(60): t = i / 59; pts.append((x0 + (x1 - x0) * t, y + 6 * math.sin(t * math.pi) - 4 * t))
    for i in range(60): t = i / 59; pts.append((x1 - 20 - (x1 - x0 - 60) * t, y + 22 + 8 * math.sin(t * math.pi * .9) + 6 * t))
    n = max(2, int(len(pts) * p))
    if p > 0: d.line(pts[:n], fill=col, width=width, joint="curve")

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
        und = Image.new("L", (W, H), 0)
        scribble(ImageDraw.Draw(und), hx0, hx1, ly + 26, ease((t - S["draw_at"]) / 0.45))
        sc = 1.04 - 0.04 * ease(k / 12)
        if sc != 1:
            def z(m):
                s = m.resize((int(W * sc), int(H * sc)), Image.BICUBIC); l = (s.size[0] - W) // 2; tp = int(1010 * sc - 1010)
                return s.crop((l, tp, l + W, tp + H))
            txt, und = z(txt), z(und)
        glow_t = txt.filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * 0.5)
        glow_u = und.filter(ImageFilter.GaussianBlur(18))
        arr = np.asarray(im, np.float32)
        def add(mask, col, gain):
            nonlocal arr
            m = np.asarray(mask, np.float32)[..., None] / 255 * gain
            arr = arr + m * np.array(col, np.float32)
        add(glow_u, ICE, 2.4); add(glow_t, (255, 255, 255), 0.35)
        arr = np.clip(arr, 0, 255)
        out = Image.fromarray(arr.astype(np.uint8))
        out.paste((255, 255, 255), (0, 0), txt); out.paste(ICE, (0, 0), und)
        out.save(f"{out_dir}/{name}_{k:03d}.png")
    return n

if __name__ == "__main__":
    import os, sys
    os.makedirs("kin", exist_ok=True)
    for nm in (sys.argv[1:] or SCENES): print(nm, render(nm, "kin"))
