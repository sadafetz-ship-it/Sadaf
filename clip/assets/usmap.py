"""Shot 9 (0:18.40-0:19.70): grey relief map of the US with a red pin and a highlighted label, in the user's reference style."""
import json, math, os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter, distance_transform_edt

W, H, FPS = 1080, 1920, 30
F0, F1 = 552, 591                        # frames in the 42 s cut
FONT = "/tmp/claude-0/s/379116401015/scratchpad/fonts/sat/"
ICE = (0x9E, 0xC6, 0xFF); RED = (214, 52, 60); INK = (14, 15, 22)
WORDS = [("since", 18.41), ("we", 18.49), ("got", 18.65), ("to", 18.83), ("the", 19.01)]; HERO_ON = 18.90
TOPO = "/tmp/claude-0/s/379116401015/scratchpad/usatlas/package/nation-albers-10m.json"

# ---------- decode TopoJSON (pre-projected Albers, 975x610) ----------
tj = json.load(open(TOPO)); tr = tj.get("transform")
def arc(i):
    a = tj["arcs"][i if i >= 0 else ~i]; pts = []; x = y = 0
    for p in a:
        if tr: x += p[0]; y += p[1]; pts.append((x * tr["scale"][0] + tr["translate"][0], y * tr["scale"][1] + tr["translate"][1]))
        else: pts.append(tuple(p))
    return pts if i >= 0 else pts[::-1]
def ring(r):
    out = []
    for i in r: out += arc(i)[(1 if out else 0):]
    return out
polys = []
geom = tj["objects"]["nation"]["geometries"][0]
for poly in (geom["arcs"] if geom["type"] == "MultiPolygon" else [geom["arcs"]]):
    polys.append([ring(r) for r in poly])
# lower 48 only: drop Alaska / Hawaii insets (bottom-left of the Albers USA layout)
def keep(p):
    xs = [q[0] for q in p[0]]; ys = [q[1] for q in p[0]]
    return not (max(xs) < 400 and min(ys) > 380)
polys = [p for p in polys if keep(p)]
allp = [q for p in polys for q in p[0]]
mx0, mx1 = min(q[0] for q in allp), max(q[0] for q in allp); my0, my1 = min(q[1] for q in allp), max(q[1] for q in allp)

# ---------- relief map layer (RGBA) ----------
S = 2; MW = 1000                            # map width on screen
sc = MW / (mx1 - mx0); MH = int((my1 - my0) * sc)
mask = Image.new("L", (MW * S, MH * S), 0); d = ImageDraw.Draw(mask)
for p in polys:
    d.polygon([((x - mx0) * sc * S, (y - my0) * sc * S) for x, y in p[0]], fill=255)
    for hole in p[1:]: d.polygon([((x - mx0) * sc * S, (y - my0) * sc * S) for x, y in hole], fill=0)
m = np.asarray(mask, np.float32) / 255
h, w = m.shape; yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
rng = np.random.default_rng(7)
def noise(sig): n = gaussian_filter(rng.standard_normal((h, w)), sig if isinstance(sig, tuple) else sig); return n / (np.abs(n).max() + 1e-9)
def ridge(cx, wid, amp, y0=0, y1=1):     # a mountain band at a fraction of the map width
    band = np.exp(-((xx - cx) / wid) ** 2) * ((yy > y0) & (yy < y1))
    return amp * gaussian_filter(band.astype(np.float32), 6) * (0.55 + 0.9 * np.abs(noise((12, 5))))
hgt = (0.2 * noise(40) + 0.004 * noise(3)
       + ridge(0.30, 0.09, 1.6, 0.0, 0.85) + ridge(0.22, 0.05, 0.9) + ridge(0.07, 0.035, 1.2, 0.0, 0.8)
       + ridge(0.77, 0.035, 0.7, 0.15, 0.75) - 0.25 * np.exp(-((xx - 0.46) / 0.25) ** 2))
hgt = hgt * (m > 0) + 0.9 * gaussian_filter(m, 8)          # rounded coast bevel
gy, gx = np.gradient(gaussian_filter(hgt, 2.6))
lx, ly, lz = -0.6, -0.7, 0.45; nrm = np.sqrt(gx ** 2 * 400 + gy ** 2 * 400 + 1)
shade = (-gx * 20 * lx - gy * 20 * ly + lz) / nrm / math.sqrt(lx * lx + ly * ly + lz * lz)
tone = np.clip(0.42 + 0.75 * shade, 0, 1) ** 1.1
grey = (70 + 150 * tone)[..., None] * np.array([1.0, 1.0, 1.02])
rgba = np.dstack([np.clip(grey, 0, 255), m * 255]).astype(np.uint8)
MAP = Image.fromarray(rgba, "RGBA").resize((MW, MH), Image.LANCZOS)
SHADOW = MAP.getchannel("A").filter(ImageFilter.GaussianBlur(18))

def proj(lon, lat):
    """rough Albers USA for the pin; tuned on the map's bounds"""
    import math as M
    p0, l0, p1, p2 = M.radians(38.0), M.radians(-96.0), M.radians(29.5), M.radians(45.5)
    n = (M.sin(p1) + M.sin(p2)) / 2; C = M.cos(p1) ** 2 + 2 * n * M.sin(p1); r0 = M.sqrt(C - 2 * n * M.sin(p0)) / n
    ph, la = M.radians(lat), M.radians(lon); r = M.sqrt(C - 2 * n * M.sin(ph)) / n; th = n * (la - l0)
    x, y = r * M.sin(th), r0 - r * M.cos(th)
    X = 487.5 + 1300 * x; Y = 305 - 1300 * y          # d3.geoAlbersUsa default scale 1300, translate [487.5, 305]
    return (X - mx0) * sc, (Y - my0) * sc

PIN_LL = (-97.5, 39.0)                  # placeholder: centre of the country (move to the family's real arrival city)

def B(s): return ImageFont.truetype(FONT + "Satoshi-Bold.otf", s)
def L(s): return ImageFont.truetype(FONT + "Satoshi-Light.otf", s)
def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def back(x):
    x = min(1, max(0, x)); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def background():
    paper = Image.open("/home/user/Sadaf/clip/textures/paper.png").convert("RGB").resize((W, H))
    bg = Image.blend(paper, Image.new("RGB", (W, H), (250, 250, 252)), 0.86)
    glow = Image.new("L", (W, H), 0); g = ImageDraw.Draw(glow)
    g.ellipse((-400, -400, 500, 500), fill=150); g.ellipse((600, 1450, 1500, 2350), fill=150)
    bg.paste(ICE, (0, 0), glow.filter(ImageFilter.GaussianBlur(160)))
    return bg
STYLE = os.environ.get("MAPSTYLE", "C")       # A relief map on black, B halftone-dot map, C glowing outline + grid
def background_black():
    bg = Image.new("RGB", (W, H), (6, 7, 10))
    glow = Image.new("L", (W, H), 0); g = ImageDraw.Draw(glow)
    g.ellipse((-400, -400, 500, 500), fill=170); g.ellipse((600, 1450, 1500, 2350), fill=170)   # blue haze corners (as the original)
    bg.paste((70, 110, 200), (0, 0), glow.filter(ImageFilter.GaussianBlur(170)))
    g2 = Image.new("L", (W, H), 0); ImageDraw.Draw(g2).ellipse((90, 330, 990, 1000), fill=60)
    bg.paste((40, 52, 90), (0, 0), g2.filter(ImageFilter.GaussianBlur(200)))
    return bg
BG = background_black()
INK = (244, 244, 248)                       # text is light on the black background
def _dots(rgba):
    a = np.asarray(rgba, np.float32); al = a[..., 3] / 255; lum = a[..., :3].mean(2) / 255
    hh, ww = al.shape; yy, xx = np.mgrid[0:hh, 0:ww]; cell = 9
    du = (xx % cell) - cell / 2; dv = (yy % cell) - cell / 2; d = np.sqrt(du * du + dv * dv) / (cell * 0.5)
    ink = np.clip((np.sqrt(0.25 + 0.75 * lum) - d) * 4 + 0.5, 0, 1) * al
    out = np.zeros_like(a); out[..., :3] = np.array(ICE, np.float32); out[..., 3] = ink * 255
    return Image.fromarray(out.astype(np.uint8), "RGBA")
def _outline(rgba):
    al = np.asarray(rgba.getchannel("A"), np.float32) / 255
    e = cv2.morphologyEx((al > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)).astype(np.float32)
    glow = cv2.GaussianBlur(e, (0, 0), 6) * 0.9
    hh, ww = al.shape; g = np.zeros((hh, ww), np.float32); g[:, ::24] = 0.35; g[::24, :] = 0.35
    fill = (al > 0.5) * (0.10 + g)
    lvl = np.clip(np.maximum(np.maximum(e, glow), fill), 0, 1)
    out = np.zeros((hh, ww, 4), np.float32); out[..., :3] = np.array(ICE, np.float32); out[..., 3] = lvl * 255
    return Image.fromarray(out.astype(np.uint8), "RGBA")
import cv2
if STYLE == "B": MAP = _dots(MAP)
if STYLE == "C": MAP = _outline(MAP)

def frame(k):
    t = (F0 + k + 0.5) / FPS
    im = BG.copy()
    # map: settle 106 -> 100 %, defocus-in over 7 frames, then a slow push
    z = 1.06 - 0.06 * ease(k / 14) + 0.012 * k / 39
    mw, mh = int(MW * z), int(MH * z); mp = MAP.resize((mw, mh), Image.LANCZOS); sh = SHADOW.resize((mw, mh))
    blur = max(0, 7 - k) * 1.6
    if blur: mp = mp.filter(ImageFilter.GaussianBlur(blur))
    mx, my = (W - mw) // 2, 520 - (mh - MH) // 2
    if STYLE == "A": im.paste((0, 0, 0), (mx + 14, my + 26), sh.point(lambda v: v * 0.6))
    im.paste(mp, (mx, my), mp)
    # pin drops in at frame 6 with an overshoot
    px, py = proj(*PIN_LL); px = mx + px * z; py = my + py * z
    p = back((k - 6) / 7)
    if k >= 6:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        s = 1.25 * p; drop = (1 - ease((k - 6) / 6)) * 120
        d.ellipse((px - 20 * s, py - 6 * s, px + 20 * s, py + 6 * s), fill=(0, 0, 0, int(90 * min(1, p))))
        # ripple on landing
        if k >= 12:
            q = ease((k - 12) / 14); rr = 18 + 70 * q
            d.ellipse((px - rr, py - rr * 0.32, px + rr, py + rr * 0.32), outline=RED + (int(200 * (1 - q)),), width=4)
        tip = (px, py - drop); r = 30 * s; Q = 4
        pc = Image.new("RGBA", (int(r * 2.4 * Q) + 8, int(r * 3.4 * Q) + 8), (0, 0, 0, 0)); pd = ImageDraw.Draw(pc)
        cx = pc.size[0] / 2; cy = r * 1.15 * Q; R = r * Q; ty = cy + 2.05 * R
        pd.polygon([(cx, ty), (cx - R * 0.78, cy + R * 0.62), (cx + R * 0.78, cy + R * 0.62)], fill=RED + (255,))
        pd.ellipse((cx - R, cy - R, cx + R, cy + R), fill=RED + (255,))
        pd.ellipse((cx - R * 0.38, cy - R * 0.38, cx + R * 0.38, cy + R * 0.38), fill=(255, 255, 255, 255))
        pc = pc.resize((pc.size[0] // Q, pc.size[1] // Q), Image.LANCZOS)
        lay.paste(pc, (int(tip[0] - pc.size[0] / 2), int(tip[1] - ty / Q)), pc)
        im.paste(lay, (0, 0), lay)
    # label: setup words step on, hero gets the ice-blue highlighter swash
    d = ImageDraw.Draw(im); fs, fh = L(72), B(140)
    x = 96
    for w, on in WORDS:
        a = 0.3 + 0.7 * ease((t - on + 0.02) / 0.1); c = tuple(int(255 - (255 - v) * a) for v in INK)
        d.text((x, 1440), w, font=fs, fill=c, anchor="ls"); x += fs.getlength(w + " ")
    hero = "United States"; hw = fh.getlength(hero)
    sw = ease((t - (HERO_ON - 4 / FPS)) / 0.3)
    if sw > 0:
        sl = Image.new("L", (W, H), 0); sd = ImageDraw.Draw(sl)
        x0, x1 = 80, 80 + (hw + 40) * sw
        sd.polygon([(x0, 1500), (x1, 1478), (x1 + 6, 1592), (x0 + 4, 1612)], fill=210)
        im.paste((40, 70, 140), (0, 0), sl.filter(ImageFilter.GaussianBlur(2)))   # deep-blue highlighter on black
    ha = ease((t - (HERO_ON - 4 / FPS)) / 0.2)
    if ha > 0:
        tl = Image.new("L", (W, H), 0); ImageDraw.Draw(tl).text((96, 1575), hero, font=fh, fill=int(255 * ha), anchor="ls")
        if ha < 1: tl = tl.filter(ImageFilter.GaussianBlur((1 - ha) * 10))
        im.paste((255, 255, 255), (0, 0), tl)
    return im

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        frame(36).save(f"rd/map_{STYLE}.jpg", quality=92); raise SystemExit
    os.makedirs("map", exist_ok=True)
    for k in range(F1 - F0): frame(k).save(f"map/m_{k:03d}.png")
    print(F1 - F0, "frames; map", MW, "x", MH)
