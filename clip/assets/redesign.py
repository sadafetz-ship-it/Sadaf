"""Reference-style redesign stills: speaker cut-outs on bold backdrops, props, tags, dialog boxes.
Fonts stay Satoshi (the user's font); only layout / assets change."""
import sys, math, numpy as np, cv2, onnxruntime as ort
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
AI = "/home/user/Sadaf/clip/assets/ai_images/"
FD = "/tmp/claude-0/s/379116401015/scratchpad/fonts/sat/"
def F(sz, w="Bold"): return ImageFont.truetype(FD + f"Satoshi-{w}.otf", sz)
ICE = (158, 198, 255); RED = (206, 38, 44); YEL = (246, 206, 46)

_S = None
def matte(rgb):
    """birefnet-lite person/foreground matte, float 0..1 at full res"""
    global _S
    if _S is None: _S = ort.InferenceSession("/opt/anim-tools/models/birefnet_lite.onnx", providers=["CPUExecutionProvider"])
    x = cv2.resize(rgb, (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    m = _S.run(None, {"input_image": x})[0][0, 0]
    m = 1 / (1 + np.exp(-m)) if m.min() < 0 or m.max() > 1 else m
    return np.clip(cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1)

def place(f, m, s=0.68, dx=0, dy=0):
    """scale the speaker + matte about the bottom centre (cut-out sits low, head mid-frame)"""
    M = np.float32([[s, 0, W / 2 * (1 - s) + dx], [0, s, H * (1 - s) + dy]])
    fg = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    al = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR)
    # fade the cut-out's sides and lower body into the backdrop (no hard box edges from the tight source crop)
    x0 = W / 2 * (1 - s) + dx; x1 = x0 + W * s
    xx = np.arange(W, dtype=np.float32)[None, :]; yy = np.arange(H, dtype=np.float32)[:, None]
    side = np.clip((xx - x0) / 160, 0, 1) * np.clip((x1 - xx) / 160, 0, 1)
    side = side ** 0.7
    low = np.clip(1 - (yy - H * 0.70) / (H * 0.26), 0, 1)
    al = al * np.maximum(side, 1 - np.clip((yy - H * 0.45) / 200, 0, 1)) * low
    return fg, al

def frame(n): return np.asarray(Image.open(f"rd/f{n}.png").convert("RGB"), np.float32)
def bw(a, contrast=1.25, lift=0):
    l = a @ np.array([0.3, 0.59, 0.11], np.float32)
    l = np.clip((l - 128) * contrast + 128 + lift, 0, 255)
    return np.repeat(l[..., None], 3, 2)
def grain(a, s=7, seed=0):
    return np.clip(a + np.random.default_rng(seed).normal(0, s, a.shape[:2])[..., None], 0, 255)
def vignette(a, k=0.55):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - W / 2) / (W * 0.75), (yy - H * 0.45) / (H * 0.62))
    return a * np.clip(1 - k * r ** 2, 0.25, 1)[..., None]
def halftone(a, step=7, amt=0.10):
    yy, xx = np.mgrid[0:H, 0:W]
    d = ((np.sin(xx * 2 * math.pi / step) * np.sin(yy * 2 * math.pi / step)) * 0.5 + 0.5)
    return a * (1 - amt + amt * d[..., None])
def comp(bg, fg, al, shadow=0.0, off=(18, 26)):
    if shadow:
        sh = cv2.GaussianBlur(np.roll(np.roll(al, off[1], 0), off[0], 1), (0, 0), 22) * shadow
        bg = bg * (1 - sh[..., None])
    return bg * (1 - al[..., None]) + fg * al[..., None]
def cover(path, z=1.0, cy=0.5):
    im = Image.open(path).convert("RGB"); w, h = int(W * z), int(H * z)
    im = im.resize((w, h), Image.LANCZOS); t = int((h - H) * cy); l = (w - W) // 2
    return np.asarray(im.crop((l, t, l + W, t + H)), np.float32)
def grad_bg(top, bot):
    t = np.linspace(0, 1, H)[:, None, None]
    return np.broadcast_to(np.array(top, np.float32) * (1 - t) + np.array(bot, np.float32) * t, (H, W, 3)).copy()
def text_layer(draw_fn):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(im), im); return im
def paste_rgba(a, layer):
    l = np.asarray(layer, np.float32); al = l[..., 3:] / 255
    return a * (1 - al) + l[..., :3] * al
def center_text(d, y, s, font, fill, x=W / 2, anchor="mm", **kw):
    d.text((x, y), s, font=font, fill=fill, anchor=anchor, **kw)
def fit_font(s, maxw, sz, w="Bold"):
    while sz > 20 and F(sz, w).getlength(s) > maxw: sz -= 4
    return F(sz, w)

def tag(a, box_xy, lines, bg=YEL, fg=(18, 18, 18), rot=-3, pad=(30, 18)):
    """a little printed label / sticker, rotated, with drop shadow (ref: 'not because' tag)"""
    f1 = F(lines[0][1]); f2 = F(lines[1][1], "Regular") if len(lines) > 1 else None
    w = int(max(f1.getlength(lines[0][0]), f2.getlength(lines[1][0]) if f2 else 0)) + 2 * pad[0]
    h = lines[0][1] + (lines[1][1] + 6 if f2 else 0) + 2 * pad[1] + 8
    t = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rectangle((4, 4, w + 4, h + 4), fill=bg + (255,), outline=(0, 0, 0, 255), width=3)
    d.text((4 + w / 2, 4 + pad[1] + lines[0][1] / 2 + 2), lines[0][0], font=f1, fill=fg, anchor="mm")
    if f2: d.text((4 + w / 2, 4 + pad[1] + lines[0][1] + 8 + lines[1][1] / 2), lines[1][0], font=f2, fill=fg, anchor="mm")
    t = t.rotate(rot, Image.BICUBIC, expand=True)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); layer.paste(t, (int(box_xy[0] - t.width / 2), int(box_xy[1] - t.height / 2)), t)
    al = np.asarray(layer, np.float32)[..., 3] / 255
    sh = cv2.GaussianBlur(np.roll(np.roll(al, 14, 0), 10, 1), (0, 0), 10) * 0.55
    a = a * (1 - sh[..., None])
    return paste_rgba(a, layer)

def paper_note(a, cx, cy, w, h, lines, rot=-2, tape=True, seed=3):
    """torn-edge paper note with masking tape (ref: 'ACCELERATE', 'Paid Ads')"""
    r = np.random.default_rng(seed)
    p = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    pts = []
    for i in range(41): pts.append((40 + w * i / 40, 40 + r.uniform(-5, 5)))
    for i in range(41): pts.append((40 + w + r.uniform(-4, 4), 40 + h * i / 40))
    for i in range(41): pts.append((40 + w - w * i / 40, 40 + h + r.uniform(-7, 7)))
    for i in range(41): pts.append((40 + r.uniform(-4, 4), 40 + h - h * i / 40))
    d.polygon(pts, fill=(236, 232, 222, 255))
    pa = np.asarray(p, np.float32); fib = cv2.GaussianBlur(r.normal(0, 1, pa.shape[:2]).astype(np.float32), (0, 0), 1.3) * 7
    pa[..., :3] = np.clip(pa[..., :3] + fib[..., None] - 10 * np.linspace(0, 1, pa.shape[0])[:, None, None], 0, 255)
    p = Image.fromarray(pa.astype(np.uint8), "RGBA"); d = ImageDraw.Draw(p)
    y = 40 + h / 2 - sum(s for _, s, *_ in lines) / 2 - 8 * (len(lines) - 1) / 2
    for s, sz, wt, col in lines:
        d.text((40 + w / 2, y + sz / 2), s, font=F(sz, wt), fill=col, anchor="mm"); y += sz + 8
    if tape:
        tp = Image.new("RGBA", (170, 50), (214, 200, 160, 200)); tp = tp.rotate(4, expand=True)
        p.alpha_composite(tp, (int(40 + w / 2 - 90), 14))
    p = p.rotate(rot, Image.BICUBIC, expand=True)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); layer.paste(p, (int(cx - p.width / 2), int(cy - p.height / 2)), p)
    al = np.asarray(layer, np.float32)[..., 3] / 255
    sh = cv2.GaussianBlur(np.roll(np.roll(al, 26, 0), 14, 1), (0, 0), 24) * 0.7
    return paste_rgba(a * (1 - sh[..., None]), layer)

def caption(a, setup, hero, y=1180, hero_col=ICE):
    """same caption style as the video: small setup + bold hero (Satoshi)"""
    L = text_layer(lambda d, im: (d.text((60, y - 52), setup, font=F(38, "Regular"), fill=(235, 235, 235)),
                                  d.text((60, y), hero, font=F(84), fill=hero_col)))
    sh = np.asarray(L, np.float32)[..., 3] / 255; sh = cv2.GaussianBlur(sh, (0, 0), 8) * 0.6
    return paste_rgba(a * (1 - sh[..., None]), L)

def finish(a, n, g=6):
    return Image.fromarray(np.clip(grain(vignette(a, 0.35), g, n), 0, 255).astype(np.uint8))

# ---------------------------------------------------------------- shots
def sh01():
    """hook: host footage, cinematic dark grade + retro OS dialog 'WHEN YOU WERE FOUR' (ref: 'WHEN YOU WERE LIKE 18')"""
    a = frame(40); a = a * 0.62 + bw(a) * 0.18; a = vignette(a, 0.7)
    bx0, by0, bx1, by1 = 120, 1010, 960, 1330
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rectangle((bx0, by0, bx1, by1), fill=(236, 236, 236, 255), outline=(20, 20, 20, 255), width=4)
    d.rectangle((bx0 + 4, by0 + 4, bx1 - 4, by0 + 56), fill=(24, 52, 150, 255))
    d.text((bx0 + 20, by0 + 30), "Life.exe", font=F(30), fill=(255, 255, 255), anchor="lm")
    d.rectangle((bx1 - 50, by0 + 12, bx1 - 14, by0 + 48), fill=(210, 210, 210, 255), outline=(20, 20, 20, 255), width=2)
    d.text((bx1 - 32, by0 + 30), "x", font=F(28), fill=(20, 20, 20), anchor="mm")
    d.text(((bx0 + bx1) / 2, by0 + 150), "WHEN YOU WERE FOUR", font=fit_font("WHEN YOU WERE FOUR", bx1 - bx0 - 80, 84), fill=(14, 14, 14), anchor="mm")
    d.rectangle((W / 2 - 110, by1 - 92, W / 2 + 110, by1 - 34), fill=(222, 222, 222, 255), outline=(20, 20, 20, 255), width=3)
    d.text((W / 2, by1 - 63), "Done", font=F(34, "Regular"), fill=(14, 14, 14), anchor="mm")
    al = np.asarray(L, np.float32)[..., 3] / 255
    a = a * (1 - cv2.GaussianBlur(np.roll(al, 22, 0), (0, 0), 20)[..., None] * 0.7)
    a = paste_rgba(a, L)
    return finish(a, 1)

def sh03():
    """host cut-out (B&W) in front of the blurred neighbourhood, yellow tag 'low income' (ref: Jensen + 'not because' tag)"""
    f = frame(140); m = matte(f.astype(np.uint8))
    bg = cover(AI + "s02_growing_up.png", 1.15); bg = cv2.GaussianBlur(bw(bg, 1.1, -30), (0, 0), 14)
    bg = halftone(bg, 6, 0.12)
    fg = bw(f, 1.35, 5)
    fg, m = place(fg, m, 0.72, 0, 40)
    a = comp(bg, fg, m, 0.6)
    a = tag(a, (540, 1290), [("low income", 86), ("neighborhoods", 44)], rot=-4)
    return finish(a, 3)

def big_behind(bg, word, col, y, sz=300, outline=False):
    L = text_layer(lambda d, im: d.text((W / 2, y), word, font=fit_font(word, W - 40, sz), fill=col, anchor="mm",
                                        **({"stroke_width": 4, "stroke_fill": col} if outline else {})))
    return paste_rgba(bg, L)

def sh04():
    """'Is there': guest cut-out on deep navy, repeated ghost type behind (ref: 'NOBODY SAYS')"""
    f = frame(200); m = matte(f.astype(np.uint8))
    bg = grad_bg((10, 14, 40), (4, 6, 16))
    for i, y in enumerate(range(140, 1900, 190)):
        L = text_layer(lambda d, im, y=y, i=i: d.text((-120 * (i % 2), y), "IS THERE  IS THERE  IS THERE", font=F(170), fill=(40, 52, 110, 255)))
        bg = paste_rgba(bg, L)
    fg, m = place(f * 0.95, m, 0.72, 0, 40)
    a = comp(bg, fg, m, 0.5)
    a = caption(a, "", "is there?", 1180)
    return finish(a, 4)

def sh06():
    """'one of the biggest moments of my life': guest cut-out on red, huge word behind his head (ref: Jensen + '2008' on red)"""
    f = frame(325); m = matte(f.astype(np.uint8))
    bg = grad_bg((150, 22, 26), (60, 6, 10)); bg = halftone(bg, 6, 0.10)
    bg = big_behind(bg, "BIGGEST", (238, 232, 226), 560, 300)
    fg = bw(f, 1.25, 8) * np.array([1.0, 0.97, 0.95])
    fg, m = place(fg, m, 0.66, 0, 30)
    a = comp(bg, fg, m, 0.65)
    a = tag(a, (540, 1330), [("moment of my life", 64)], bg=(240, 236, 228), rot=-3)
    return finish(a, 6)

def sh10():
    """'I only knew': retro computer, words on its screen in a selection box with a cursor (ref: '$60M' computer)"""
    a = cover(AI + "p10_computer.png", 1.55, 0.5)
    a = halftone(a, 6, 0.10)
    # find the bright screen
    l = a.mean(2); ys, xs = np.where(l[200:1300] > 200); ys = ys + 200
    cx, cy = int(np.median(xs)), int(np.median(ys)); sw = int(np.percentile(xs, 95) - np.percentile(xs, 5))
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    f = fit_font("I only knew", sw * 0.78, 110)
    tw = f.getlength("I only knew"); th = f.size
    d.text((cx, cy - 10), "I only knew", font=f, fill=(20, 40, 90), anchor="mm")
    x0, y0, x1, y1 = cx - tw / 2 - 18, cy - 10 - th / 2 - 8, cx + tw / 2 + 18, cy - 10 + th / 2 + 14
    d.rectangle((x0, y0, x1, y1), outline=(40, 40, 40, 255), width=2)
    for px, py in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): d.rectangle((px - 6, py - 6, px + 6, py + 6), fill=(20, 20, 20, 255))
    d.text((cx, y1 + 34), "two kinds of people", font=F(30, "Regular"), fill=(60, 60, 60), anchor="mm")
    d.polygon([(x0 - 2, y1 + 2), (x0 - 2, y1 + 34), (x0 + 7, y1 + 26), (x0 + 15, y1 + 40), (x0 + 20, y1 + 37), (x0 + 13, y1 + 23), (x0 + 24, y1 + 23)], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))
    a = paste_rgba(a, L)
    return finish(a, 10, 5)

def sh15():
    """'or joining a gang': guest cut-out, gritty dark street behind, red tag (ref: speaker + tag)"""
    f = frame(930); m = matte(f.astype(np.uint8))
    bg = cover(AI + "s12_gang.png", 1.1); bg = cv2.GaussianBlur(bw(bg, 1.2, -40), (0, 0), 10)
    bg = bg * np.array([1.0, 0.85, 0.85]); bg = halftone(bg, 6, 0.12)
    fg, m = place(bw(f, 1.35), m, 0.70, 0, 40)
    a = comp(bg, fg, m, 0.6)
    a = tag(a, (520, 1300), [("a gang.", 96)], bg=RED, fg=(250, 245, 240), rot=3)
    return finish(a, 15)

def sh16():
    """'So I decided I'm gonna': chessboard, lone knight, label above it (ref: 'ARTIST / DON'T LET PEOPLE DEFINE YOU')"""
    a = cover(AI + "p16_chess_gfx.png", 1.0)     # halftone duotone print version (user: too realistic)
    a = tag(a, (540, 330), [("I DECIDED", 110)], bg=ICE, fg=(12, 18, 40), rot=-2, pad=(40, 22))
    a = tag(a, (560, 1560), [("so i'm gonna...", 56)], bg=(236, 232, 222), rot=2)
    return finish(a, 16)

def sh18():
    """'choosing a stable life...': taped paper note over a blurred warm home (ref: 'Paid Ads' note on blur)"""
    a = cover(AI + "p18_stable_bg.png", 1.05); a = cv2.GaussianBlur(a, (0, 0), 4) * 0.9
    a = paper_note(a, 540, 820, 760, 360, [("choosing", 46, "Regular", (60, 60, 60)), ("a stable life", 104, "Bold", (24, 24, 30))], rot=-3)
    a = tag(a, (720, 1130), [("vs. the chaos of crime", 46)], bg=RED, fg=(250, 245, 240), rot=4)
    return finish(a, 18)

def sh19():
    """payoff: guest cut-out on ice-blue, huge 'MASSIVE' behind him (ref: '2008' / 'NVIDIA $3trillion')"""
    f = frame(1259); m = matte(f.astype(np.uint8))
    bg = grad_bg((214, 228, 248), (120, 150, 200)); bg = halftone(bg, 6, 0.06)
    bg = big_behind(bg, "MASSIVE", (16, 24, 60), 600, 260)
    fg, m = place(f, m, 0.66, 0, 30)
    a = comp(bg, fg, m, 0.5)
    a = tag(a, (540, 1330), [("yeah, that was", 52)], bg=(16, 24, 60), fg=(236, 240, 250), rot=-2)
    return finish(a, 19, 5)

SHOTS = {1: sh01, 3: sh03, 4: sh04, 6: sh06, 10: sh10, 15: sh15, 16: sh16, 18: sh18, 19: sh19}
if __name__ == "__main__":
    want = [int(x) for x in sys.argv[1:]] or list(SHOTS)
    for n in want:
        SHOTS[n]().save(f"rd/shot{n:02d}.jpg", quality=93); print("ok", n, flush=True)
