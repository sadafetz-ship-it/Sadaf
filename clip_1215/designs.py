"""Frame designs (storyboard stills) for the Iconic Sales clip, one per beat, built from the user's reference
boards + the raw cut. Every still carries the real word-by-word caption state at that moment (lower third).
Palette B "Lanyard red" by default (accent #D9472F, ink #140F0D, cream #F1E8DA); change PALETTE to try A or C.
Usage: python3 designs.py  -> designs/F01..F14.png + designs/storyboard.jpg"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import captions as CAP

W, H = 1080, 1920
PALETTES = {
    "A": dict(name="Copper & cream", accent=(201, 119, 79), ink=(23, 18, 15), cream=(241, 234, 224), support=(185, 165, 143)),
    "B": dict(name="Lanyard red", accent=(217, 71, 47), ink=(20, 15, 13), cream=(241, 232, 218), support=(141, 138, 134)),
    "C": dict(name="Badge gold & olive", accent=(225, 188, 94), ink=(30, 28, 20), cream=(243, 236, 221), support=(110, 116, 70)),
}
P = PALETTES[os.environ.get("PALETTE", "B")]
ACC, INK, CREAM = P["accent"], P["ink"], P["cream"]
FD = HERE + "/assets/fonts/"
def font(name, size):
    return ImageFont.truetype({"anton": FD + "anton-latin-400-normal.ttf", "archivo": FD + "archivo-black-latin-400-normal.ttf",
                               "serif_i": FD + "instrument-serif-latin-400-italic.ttf", "caveat": FD + "caveat-latin-700-normal.ttf",
                               "marker": FD + "permanent-marker-latin-400-normal.ttf", "light": FD + "InterDisplay-Light.otf",
                               "bold": FD + "InterDisplay-ExtraBold.otf",
                               "serif_bi": "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf",
                               "medium": "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf",
                               "semibold": "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"}[name], size)

# ---------- footage + helpers
def raw(t):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", HERE + "/raw_cut.mp4", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True, check=True).stdout
    return Image.frombytes("RGB", (W, H), b).convert("RGBA")

_seg = None
def person_alpha(img):
    global _seg
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    if _seg is None:
        _seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
            base_options=BaseOptions(model_asset_path="/tmp/claude-0/s/498009736974/scratchpad/models/selfie_multiclass.tflite"),
            output_confidence_masks=True))
    r = _seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.asarray(img.convert("RGB")).copy()))
    bg = np.squeeze(r.confidence_masks[0].numpy_view())
    a = np.clip((1 - bg - 0.35) / 0.3, 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))

def _seg_any(img):
    """person matte for any RGB image (used on AI-generated portraits, not on the footage)"""
    import mediapipe as mp
    r = _seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.asarray(img.convert("RGB")).copy()))
    bg = np.squeeze(r.confidence_masks[0].numpy_view())
    return Image.fromarray((np.clip((1 - bg - 0.35) / 0.3, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))

def grain(img, amt=10, seed=0):
    n = np.random.default_rng(seed).normal(0, amt, (H, W, 1))
    a = np.asarray(img.convert("RGB"), np.float32) + n
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")

def vignette(img, strength=0.55):
    y, x = np.mgrid[0:H, 0:W]; d = np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H * 0.45) / (H * 0.62)) ** 2)
    m = 1 - strength * np.clip(d, 0, 1) ** 2.2
    a = np.asarray(img.convert("RGB"), np.float32) * m[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")

def with_captions(img, t, panel=False):
    """apply the same bottom scrim + caption overlay the video uses (panel=True: solid ink lower third for light boards)"""
    a = np.asarray(img.convert("RGB"), np.float32)
    if panel:
        a[1280:] = np.array(INK, np.float32)
    else:
        a = a * (1 - CAP.scrim)
    base = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")
    base.alpha_composite(CAP.overlay(t)); return base

def text(draw, xy, s, f, fill, anchor="la", **kw): draw.text(xy, s, font=f, fill=fill, anchor=anchor, **kw)

def shadowed(layer, blur=18, off=(0, 14), alpha=150):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0)); sh.putalpha(layer.getchannel("A").point(lambda v: v * alpha // 255))
    sh = sh.filter(ImageFilter.GaussianBlur(blur)); out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    out.alpha_composite(sh, off); out.alpha_composite(layer); return out

def torn_rect(w, h, seed=1, jag=10, color=(246, 243, 236, 255)):
    rng = np.random.default_rng(seed); pts = []
    for x in np.linspace(0, w, 40): pts.append((x, rng.uniform(0, jag)))
    for y in np.linspace(0, h, 60): pts.append((w - rng.uniform(0, jag), y))
    for x in np.linspace(w, 0, 40): pts.append((x, h - rng.uniform(0, jag)))
    for y in np.linspace(h, 0, 60): pts.append((rng.uniform(0, jag), y))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    L = Image.new("RGBA", (w, h), color); L.putalpha(m); return L

def rotate(layer, deg): return layer.rotate(deg, resample=Image.BICUBIC, expand=True)
def paste_c(base, layer, cx, cy): base.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))

def type_behind(t, words, color, size=330, top=150, lead=0.86):
    """big condensed type placed behind the speaker (ref: '2008' behind the keynote speaker)"""
    bg = raw(t); a = person_alpha(bg)
    T = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(T); y = top
    for wd in words:
        f = font("anton", size)
        while f.getlength(wd) > W - 60: size -= 10; f = font("anton", size)
        text(d, (W / 2, y), wd, f, color + (255,), "ma"); y += int(size * lead)
    out = bg.copy(); out.alpha_composite(shadowed(T, 22, (0, 10), 90))
    person = bg.copy(); person.putalpha(a); out.alpha_composite(person); return out


def cap_index(t):
    for i, (st, end) in enumerate(CAP.win):
        if st <= t < end + 3 * CAP.F: return i
    return None

def caption_at(img, t, cy, color=None, scrim=False, gap=0):
    """the same animated caption, moved out of the lower third to the reference's text spot, each line centred.
    color=None keeps the white->ice gradient; an RGB tuple recolours it (shadow dropped) for light boards."""
    i = cap_index(t); out = img.copy()
    if scrim: out = with_captions(out, -1)
    if i is None: return out
    row = CAP.layout[i]; hero_y = None
    for kind, rise in (("setup", 46), ("hero", 70)):
        ws = [w for w in row if w["kind"] == kind]
        if not ws: continue
        x0 = min(w["x"] for w in ws); x1 = max(w["x"] + w["img"].width for w in ws)
        y0 = min(w["y"] for w in ws); y1 = max(w["y"] + w["img"].height for w in ws) + rise
        layer = CAP.overlay(t, kind).crop((x0, y0, x1, y1))
        if color is not None:
            a = np.asarray(layer, np.float32); lum = a[..., :3].mean(-1)
            al = a[..., 3] * np.clip((lum - 60) / 120, 0, 1)
            layer = Image.new("RGBA", layer.size, tuple(color) + (0,)); layer.putalpha(Image.fromarray(al.astype(np.uint8)))
        dy = cy - CAP.HERO_BASE_Y + (gap if kind == "hero" else 0)
        out.alpha_composite(layer, (int(W / 2 - (x1 - x0) / 2), int(y0 + dy)))
    return out

def film(img, bloom=0.35, thr=170, tint=(255, 200, 150), ca=2, vig=0.5, gr=9, seed=1):
    """reference film look: halation bloom on highlights, slight colour fringing, vignette, grain"""
    a = np.asarray(img.convert("RGB"), np.float32)
    hi = np.clip((a.mean(-1, keepdims=True) - thr) / (255 - thr), 0, 1) * a
    b = np.asarray(Image.fromarray(hi.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(28)), np.float32)
    a = a + bloom * b * (np.array(tint, np.float32) / 255)
    if ca:
        a[..., 0] = np.roll(a[..., 0], ca, 1); a[..., 2] = np.roll(a[..., 2], -ca, 1)
    return grain(vignette(Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA"), vig), gr, seed)

def cover(path, dy=0):
    im = Image.open(path).convert("RGB"); s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x0 = (im.width - W) // 2; y0 = (im.height - H) // 2
    im = im.crop((x0, y0, x0 + W, y0 + H)).convert("RGBA")
    if dy:   # push the picture down, repeat the floor row
        a = np.asarray(im); a = np.concatenate([a[dy:dy + 1].repeat(0, 0), a], 0)
        top = np.asarray(im)[:1].repeat(dy, 0) if dy > 0 else None
        a = np.concatenate([np.asarray(im)[:dy][::-1], np.asarray(im)[:-dy]], 0)
        im = Image.fromarray(a)
    return im

def cutout(t, ell=None):
    import cv2
    fr = raw(t); a = np.asarray(person_alpha(fr)).copy()
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 80).astype(np.uint8))
    if n > 1:
        keep = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); a[lab != keep] = 0
    if ell:   # soft ellipse (cx, cy, rx, ry) to drop wall that touches the body
        yy, xx = np.mgrid[0:H, 0:W]; e = ((xx - ell[0]) / ell[2]) ** 2 + ((yy - ell[1]) / ell[3]) ** 2
        a = (a * np.clip((1.15 - e) / 0.3, 0, 1)).astype(np.uint8)
    fr.putalpha(Image.fromarray(a).filter(ImageFilter.GaussianBlur(1))); return fr

def shear_text(s, f, fill, k=0.2):
    l, tp, r, b = f.getbbox(s); w, h = r - l + 40, b - tp + 20
    L = Image.new("RGBA", (w + int(h * k), h), (0, 0, 0, 0)); ImageDraw.Draw(L).text((20 - l + int(h * k), 10 - tp), s, font=f, fill=fill)
    return L.transform(L.size, Image.AFFINE, (1, k, 0, 0, 1, 0), Image.BICUBIC)

# ---------- the frames
FR = []
def frame(fid, t0, t1, kind, ref, line, design, still_t):
    def deco(fn): FR.append(dict(id=fid, t0=t0, t1=t1, kind=kind, ref=ref, line=line, design=design, still_t=still_t, fn=fn)); return fn
    return deco

@frame("F01", 0.00, 3.13, "HOOK · type behind speaker", "'2008' behind the keynote speaker",
       "What makes Iconic Sales special?", "Interviewer wide. Background dims + softens so ICONIC (full width, above her head) and SALES (right of her face) read clearly in accent red; she stays bright in front of the type.", 2.9)
def f01(t):
    bg = raw(t); a = person_alpha(bg)
    dark = Image.fromarray((np.asarray(bg.filter(ImageFilter.GaussianBlur(5)).convert("RGB"), np.float32) * 0.38).astype(np.uint8)).convert("RGBA")
    T = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(T)
    text(d, (W / 2, 40), "ICONIC", font("anton", 400), ACC + (255,), "ma")
    text(d, (W - 40, 420), "SALES", font("anton", 215), ACC + (255,), "ra")
    out = dark; out.alpha_composite(shadowed(T, 26, (0, 12), 120))
    person = bg.copy(); person.putalpha(a); out.alpha_composite(person)
    return with_captions(grain(out, 5, 1), t)

@frame("F02", 3.13, 7.43, "TALKING HEAD", "plain head + caption",
       "What is the unique value proposition that you offer to your clients at the moment?", "Interviewer close, tracked; captions carry it.", 5.0)
def f02(t): return with_captions(raw(t), t)

@frame("F03", 7.43, 12.10, "AI PHOTO · speaker in the sky", "user ref: man with laptop in the clouds, 'who might have / very tiny audiences'",
       "The main premise is we build outbound sales systems", "Matches the ref: a real-photo man (Figma AI) on a black sofa with a laptop, typing and looking down, sits right of centre in a blue sky; soft blurred clouds in front hide the sofa and legs; grainy dreamy film look. Caption sits in the sky above his head (ref text spot), centred. Clouds drift slowly.", 11.0)
def f03(t):
    sky = cover(HERE + "/assets/figma/sky.png").filter(ImageFilter.GaussianBlur(5))
    sa = np.asarray(sky, np.float32); sa[..., :3] = sa[..., :3] * np.array([0.82, 0.97, 1.0]) + np.array([0, 10, 8]); sky = Image.fromarray(sa.clip(0, 255).astype(np.uint8))
    man = Image.open(HERE + "/assets/figma/man_laptop.png").convert("RGB")      # Figma AI photo, matte made with GrabCut
    m = man.convert("RGBA"); m.putalpha(Image.open(HERE + "/assets/figma/man_laptop_mask.png").convert("L").filter(ImageFilter.GaussianBlur(1.6)))
    ma = np.asarray(m, np.float32); ma[..., :3] = ma[..., :3] * np.array([0.97, 0.99, 1.04]); m = Image.fromarray(ma.clip(0, 255).astype(np.uint8))
    sc = 1.08; m = m.resize((int(1024 * sc), int(1024 * sc)), Image.LANCZOS)
    img = sky.copy(); img.alpha_composite(m, (-20, int(840 - 120 * sc)))
    s_ = np.asarray(sky, np.float32); lum = s_[..., :3].mean(-1)
    ca = np.clip((lum - 205) / 30, 0, 1); ca[:1600] = 0
    ca = np.asarray(Image.fromarray((ca * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(16)), np.float32) / 255
    front = sky.filter(ImageFilter.GaussianBlur(10)); front.putalpha(Image.fromarray((ca * 255).astype(np.uint8))); img.alpha_composite(front)
    puff = Image.new("L", (W, H), 0); dp = ImageDraw.Draw(puff)
    for cx, cy, r in [(40, 1640, 300), (260, 1840, 320), (900, 1700, 260), (1080, 1560, 220), (560, 1960, 380), (980, 1900, 300)]:
        dp.ellipse((cx - r, cy - r * 0.62, cx + r, cy + r * 0.62), fill=250)
    puff = puff.filter(ImageFilter.GaussianBlur(70))
    white = Image.new("RGBA", (W, H), (244, 247, 252, 0)); white.putalpha(puff); img.alpha_composite(white)
    shade = Image.new("L", (W, H), 0); ImageDraw.Draw(shade).ellipse((780, 1560, 1180, 1860), fill=110)
    sh = Image.new("RGBA", (W, H), (120, 130, 145, 0)); sh.putalpha(shade.filter(ImageFilter.GaussianBlur(60))); img.alpha_composite(sh)
    out = film(img.filter(ImageFilter.GaussianBlur(0.6)), 0.22, 205, (255, 255, 255), 1, 0.22, 14, 3)
    return caption_at(out, t, 600, gap=14)

@frame("F04", 12.10, 13.90, "TALKING HEAD", "plain head + caption",
       "and implement them in your companies", "Guest medium, tracked.", 13.5)
def f04(t): return with_captions(raw(t), t)

@frame("F05", 13.90, 15.30, "PROP · 3D object + highlighted word", "user ref: 'all of our / BRAINS' with the 3D brain",
       "with the power of AI", "Palette B: ink board with a soft accent-red glow; 'with the power of' thin cream line, then AI pops in a cream tag in accent-red bold serif italic (like BRAINS); the brain-shaped AI chip drops in below with a soft shadow + slow float.", 14.95)
def f05(t):
    chip = Image.open(HERE + "/assets/figma/ai_chip.png").convert("RGB")
    a = np.asarray(chip, np.float32); bgc = np.median(a[:60, :60].reshape(-1, 3), 0)
    dist = np.sqrt(((a - bgc) ** 2).sum(-1)); m = np.clip((dist - 28) / 30, 0, 1)
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.5)))
    obj = chip.convert("RGBA"); obj.putalpha(Image.fromarray(m)); obj = obj.resize((980, 980), Image.LANCZOS)
    img = Image.new("RGBA", (W, H), INK + (255,))
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / 1.0) ** 2 + ((yy - 1000) / 1.1) ** 2)
    g = np.clip(1 - r / 640, 0, 1) ** 1.8 * 0.55
    base = np.asarray(img.convert("RGB"), np.float32) * (1 - g[..., None]) + np.array(ACC, np.float32) * g[..., None]
    img = Image.fromarray(base.astype(np.uint8)).convert("RGBA")
    paste_c(img, shadowed(obj, 40, (0, 40), 200), W / 2, 1000); d = ImageDraw.Draw(img)
    text(d, (W / 2, 400), "with the power of", font("light", 78), CREAM, "mm")
    f = font("serif_bi", 190); tw = f.getlength("AI")
    tag = Image.new("RGBA", (int(tw + 150), 230), (0, 0, 0, 0)); dt = ImageDraw.Draw(tag)
    dt.rounded_rectangle((0, 0, tag.width - 1, 229), 26, fill=CREAM + (255,))
    text(dt, (tag.width / 2, 120), "AI", f, ACC, "mm")
    paste_c(img, shadowed(tag, 22, (0, 12), 140), W / 2, 560)
    return vignette(grain(img, 7, 5), 0.4)

@frame("F06", 16.10, 20.30, "UI · Win95 dialog over footage", "'WHEN YOU WERE LIKE 18' system dialog",
       "where instead of continuously paying for agency fees", "Guest stays on screen; a Win95 dialog 'agency_fees.exe' pops BELOW his face, at chest height (UI pop 0→110→100 %), with 'PAY AGAIN?' and a greyed [Cancel]; clear of the captions.", 19.95)
def f06(t):
    img = raw(t); dlg = Image.new("RGBA", (720, 310), (0, 0, 0, 0)); d = ImageDraw.Draw(dlg)
    d.rectangle((0, 0, 719, 309), fill=(212, 208, 200, 255)); d.rectangle((0, 0, 719, 309), outline=(255, 255, 255), width=3)
    d.line((719, 0, 719, 309), fill=(64, 64, 64), width=4); d.line((0, 309, 719, 309), fill=(64, 64, 64), width=4)
    for i in range(44): d.line((6, 6 + i, 713, 6 + i), fill=tuple(int(c * (0.78 + i * 0.006)) for c in ACC))
    text(d, (22, 28), "agency_fees.exe", font("semibold", 28), (255, 255, 255), "lm")
    d.rectangle((670, 11, 704, 45), fill=(212, 208, 200)); text(d, (687, 28), "×", font("bold", 32), (0, 0, 0), "mm")
    text(d, (360, 120), "PAY AGAIN?", font("anton", 96), (10, 10, 10), "mm")
    text(d, (360, 192), "Monthly retainer due. Again.", font("medium", 28), (60, 60, 60), "mm")
    for bx, lab, en in [(180, "Pay again", True), (400, "Cancel", False)]:
        d.rectangle((bx, 232, bx + 150, 282), fill=(212, 208, 200), outline=(0, 0, 0), width=2)
        text(d, (bx + 75, 257), lab, font("semibold", 26), (0, 0, 0) if en else (140, 140, 140), "mm")
    paste_c(img, shadowed(dlg, 24, (10, 22), 160), W / 2, 1105)
    return with_captions(img, t)

@frame("F07", 20.62, 23.20, "PROP · clipped paper note", "'Paid Ads' torn note in a binder clip",
       "you have a system that you implement, pay for it once", "Footage blurs and darkens to a warm ink field (palette B); a torn paper note on a binder clip swings in (damped ±6°): 'Paid once.'", 22.9)
def f07(t):
    bg = raw(t).filter(ImageFilter.GaussianBlur(28))
    a = np.asarray(bg.convert("RGB"), np.float32).mean(-1, keepdims=True) * 0.42 * np.array([1.0, 0.86, 0.8]) + np.array(INK, np.float32) * 0.6 + np.array(ACC, np.float32) * 0.08
    img = vignette(Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA"), 0.6)
    note = torn_rect(640, 360, seed=4, color=CREAM + (255,)); dn = ImageDraw.Draw(note)
    text(dn, (320, 160), "Paid once.", font("semibold", 104), (28, 26, 24), "mm")
    text(dn, (320, 262), "the system is yours", font("serif_i", 52), ACC, "mm")
    clip = Image.new("RGBA", (260, 180), (0, 0, 0, 0)); dc = ImageDraw.Draw(clip)
    dc.arc((40, 0, 220, 150), 200, 340, fill=(190, 190, 195), width=9)
    dc.polygon([(30, 70), (230, 70), (250, 170), (10, 170)], fill=(18, 18, 20)); dc.line((30, 72, 230, 72), fill=(70, 70, 75), width=3)
    grp = Image.new("RGBA", (700, 560), (0, 0, 0, 0)); grp.alpha_composite(note, (30, 150)); grp.alpha_composite(clip, (220, 30))
    paste_c(img, shadowed(rotate(grp, -4), 26, (8, 26), 170), W / 2, 820)
    return with_captions(grain(img, 8, 7), t)

@frame("F08", 23.20, 25.77, "TALKING HEAD", "plain head + caption",
       "and you can keep it for as long as it works.", "Guest close, tracked.", 25.6)
def f08(t): return with_captions(raw(t), t)

@frame("F09", 25.77, 30.40, "DATA · bar chart", "user ref: 'If you had 200 followers' bars on off-white",
       "You build a system, you put in $1, and you get $3, $5, $10 out,", "Off-white board like the ref: faint ring top-left, the caption sits where 'If you had 200 followers' is (centred, ink). Four tall track bars bleed off the bottom; glowing accent fills grow on each spoken number, amount tags ride the top of each bar.", 29.9)
def f09(t):
    img = Image.new("RGBA", (W, H), (248, 247, 244, 255)); d = ImageDraw.Draw(img)
    d.ellipse((-460, -560, 520, 420), outline=(239, 238, 235), width=110)
    bw, gap, x0, top = 200, 26, 101, 820; bars = [("$1", 1, False), ("$3", 3, True), ("$5", 5, True), ("$10", 10, True)]
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(glow); fills = []
    for i, (lab, v, hot) in enumerate(bars):
        x = x0 + i * (bw + gap); d.rounded_rectangle((x, top, x + bw, H + 40), 16, fill=(239, 238, 235))
        h = int(max(150, (H - top - 60) * v / 10)); y = H - h
        yy = np.linspace(0, 1, h)[:, None, None]
        if hot: c0, c1 = np.array((247, 96, 66), np.float32), np.array((252, 226, 214), np.float32)
        else: c0, c1 = np.array((196, 192, 187), np.float32), np.array((236, 234, 231), np.float32)
        g = (c0 * (1 - yy ** 1.3) + c1 * yy ** 1.3).repeat(bw, 1).astype(np.uint8)
        bar = Image.fromarray(g, "RGB").convert("RGBA"); m = Image.new("L", bar.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, bw - 1, h + 30), 16, fill=255); bar.putalpha(m)
        if hot: dg.rounded_rectangle((x - 6, y - 6, x + bw + 6, y + int(h * 0.5)), 20, fill=ACC + (150,))
        fills.append((bar, x, y, lab, hot))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(34)))
    for bar, x, y, lab, hot in fills:
        img.alpha_composite(bar, (x, y))
        f = font("semibold", 34); tw = int(f.getlength(lab)) + 44
        tag = Image.new("RGBA", (tw, 54), (0, 0, 0, 0)); dt = ImageDraw.Draw(tag)
        dt.rounded_rectangle((0, 0, tw - 1, 53), 8, fill=(ACC if hot else (150, 146, 141)) + (255,)); text(dt, (tw / 2, 27), lab, f, (255, 255, 255), "mm")
        img.alpha_composite(tag, (x + bw // 2 - tw // 2, y + 26))
        d = ImageDraw.Draw(img); d.ellipse((x + bw // 2 - 7, y - 7, x + bw // 2 + 7, y + 7), fill=(255, 255, 255), outline=ACC if hot else (150, 146, 141), width=3)
    return caption_at(grain(img, 3, 9), t, 560, INK, gap=22)

@frame("F10", 30.40, 33.17, "AI PHOTO · one man behind the crowd", "user ref: 'Don't copy the noise' crowd + yellow glow",
       "whereas at the end of that process, you are the owner.", "Matches the ref: high-key black-and-white photo crowd from behind, large dark backlit figures on a glowing white backdrop (Figma AI), one man in a suit and tie at the back centre facing camera with a calm, serious look (Figma AI portrait), a soft pale-yellow disc glowing behind his head; he rises from behind the crowd in the edit. Caption above in serif italic ink, spread like 'Don't  copy the  noise'. Faded film, grain, faint scan lines.", 32.95)
def f10(t):
    crowd = cover(HERE + "/assets/figma/crowd4.png").convert("L"); c = np.asarray(crowd, np.float32)
    edge = np.full(W, H, np.int32)
    for x in range(W):
        col = np.where(c[780:, x] < 150)[0]
        if len(col): edge[x] = 780 + col[0]
    edge = np.convolve(np.pad(edge, 6, mode="edge"), np.ones(13) / 13, "valid").astype(int)
    fg = np.zeros((H, W), np.uint8); fg[np.arange(H)[:, None] >= edge[None, :] + 3] = 255
    fg = Image.fromarray(fg).filter(ImageFilter.GaussianBlur(2))
    base = Image.fromarray(np.dstack([c] * 3).astype(np.uint8)).convert("RGBA")
    img = base.copy(); hx, hy = W // 2, 772
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt((xx - hx) ** 2 + (yy - hy) ** 2)
    ga = np.clip(1 - (r - 118) / 26, 0, 1) * 0.85
    glow = Image.new("RGBA", (W, H), (240, 228, 128, 0)); glow.putalpha(Image.fromarray((ga * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(8)))
    img.alpha_composite(glow)
    man = Image.open(HERE + "/assets/figma/man_suit.png").convert("RGB")
    person_alpha(Image.new("RGB", (W, H))); al = _seg_any(man)
    man = man.convert("L").convert("RGBA"); man.putalpha(al)
    sc = 0.4; man = man.resize((int(1024 * sc), int(1024 * sc)), Image.LANCZOS)
    img.alpha_composite(man, (int(hx - 512 * sc), int(hy - 222 * sc)))
    front = base.copy(); front.putalpha(fg); img.alpha_composite(front)
    d = ImageDraw.Draw(img); f = font("serif_i", 74)
    for s_, x in [("You", 250), ("are the", 540), ("owner.", 830)]: text(d, (x, 612), s_, f, (24, 22, 20), "mm")
    out = film(img, 0.28, 170, (255, 252, 245), 2, 0.28, 5, 17)
    a = np.asarray(out, np.float32); a[..., :3] *= np.array([1.0, 0.99, 0.965]); a[::4, :, :3] *= 0.975
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

@frame("F11", 33.17, 37.67, "LIST · three equal cards over blur", "user ref: '01 learn something / 02 read a book / 03 build a habit' cards",
       "You own the playbook. You own the copy. You own the lists.", "Footage blurs + darkens behind; three equal dark glass cards (01 / 02 / 03) land one per spoken noun, each with a small icon (book, page + pen, checklist) and the word Playbook / Copy / List in light italic.", 37.5)
def f11(t):
    bg = raw(t).filter(ImageFilter.GaussianBlur(26))
    a = np.asarray(bg.convert("RGB"), np.float32) * 0.34 + np.array([2, 4, 10], np.float32)
    img = vignette(Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA"), 0.5)
    cw, ch, gap = 292, 380, 22; x0 = (W - 3 * cw - 2 * gap) // 2; y0 = 640
    labs = ["Playbook", "Copy", "List"]; WH = (235, 235, 238, 255)
    for i, lab in enumerate(labs):
        c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); dc = ImageDraw.Draw(c)
        dc.rectangle((0, 0, cw - 1, ch - 1), fill=(10, 11, 14, 215), outline=(96, 98, 108, 255), width=2)
        text(dc, (26, 24), f"0{i+1}", font("light", 34), (190, 190, 196), "la")
        cx, cy = cw // 2, 168
        if i == 0:   # filled accent open book with glow
            ic = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); di = ImageDraw.Draw(ic)
            di.polygon([(cx - 4, cy - 46), (cx - 92, cy - 62), (cx - 92, cy + 40), (cx - 4, cy + 56)], fill=ACC + (255,))
            di.polygon([(cx + 4, cy - 46), (cx + 92, cy - 62), (cx + 92, cy + 40), (cx + 4, cy + 56)], fill=ACC + (255,))
            gl = ic.filter(ImageFilter.GaussianBlur(14)); c.alpha_composite(gl); c.alpha_composite(ic)
            for k in range(3): dc.line((cx + 20, cy - 30 + k * 22, cx + 72, cy - 38 + k * 22), fill=(255, 220, 210), width=4)
        elif i == 1:  # page + pen, white line icon
            dc.rounded_rectangle((cx - 56, cy - 70, cx + 40, cy + 60), 8, outline=WH, width=5)
            for k in range(4): dc.line((cx - 38, cy - 40 + k * 24, cx + 22 - (k == 3) * 30, cy - 40 + k * 24), fill=WH, width=4)
            dc.line((cx + 70, cy - 66, cx + 20, cy + 40), fill=ACC + (255,), width=12); dc.polygon([(cx + 14, cy + 36), (cx + 26, cy + 44), (cx + 12, cy + 58)], fill=WH)
        else:         # checklist rows
            for k in range(3):
                yy = cy - 52 + k * 50; dc.rounded_rectangle((cx - 84, yy - 16, cx - 52, yy + 16), 6, outline=WH, width=4)
                if k < 2: dc.line([(cx - 78, yy), (cx - 69, yy + 9), (cx - 55, yy - 12)], fill=ACC + (255,), width=6)
                dc.line((cx - 34, yy, cx + 84 - k * 26, yy), fill=WH if k < 2 else (130, 130, 138, 255), width=6)
        L = shear_text(lab, font("light", 58), (240, 240, 244, 255), 0.18)
        c.alpha_composite(L, (cw // 2 - L.width // 2, 270))
        img.alpha_composite(shadowed(c, 24, (0, 16), 170), (x0 + i * (cw + gap) - 0, y0 - 0))
    return with_captions(grain(img, 7, 11), t)

@frame("F12", 37.67, 42.50, "TYPE-CARD · kinetic rows", "user ref: '< here's what nobody says >' blurred rows + glowing underline",
       "You own everything that relates to that process,", "Exactly the ref layout: black field, big defocused grey EVERYTHING rows drift (3 top, 3 bottom), the line '< you own everything >' sits sharp in the centre; a glowing accent-red double scribble draws on under 'everything' only. No lower-third caption on this card.", 39.6)
def f12(t):
    img = Image.new("RGBA", (W, H), (12, 12, 12, 255))
    f = font("bold", 205)
    for i, (y, x, gcol, bl) in enumerate([(60, 110, 62, 7), (270, -110, 50, 9), (470, -60, 44, 11), (1290, 420, 44, 11), (1480, 150, 62, 6), (1680, -80, 50, 9)]):
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); text(ImageDraw.Draw(L), (x, y), "EVERYTHING", f, (gcol, gcol, gcol, 255), "la")
        img.alpha_composite(L.filter(ImageFilter.GaussianBlur(bl)))
    haze = Image.new("RGBA", (W, H), ACC + (0,)); hm = Image.new("L", (W, H), 0)
    ImageDraw.Draw(hm).ellipse((380, 900, 1020, 1160), fill=70); haze.putalpha(hm.filter(ImageFilter.GaussianBlur(90))); img.alpha_composite(haze)
    d = ImageDraw.Draw(img); fl = font("medium", 64)
    line = "< you own everything >"; x = W / 2 - fl.getlength(line) / 2
    text(d, (x, 960), line, fl, (238, 238, 238), "ls")
    ex0 = x + fl.getlength("< you own "); ex1 = x + fl.getlength("< you own everything")
    sc = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sc)
    p1 = [(ex0 - 4 + k * (ex1 - ex0 + 20) / 40, 1000 - 3 * math.sin(k / 40 * math.pi) - k * 0.15) for k in range(41)]
    p2 = [(ex1 + 6 - k * (ex1 - ex0 + 10) / 40, 1022 + 3 * math.sin(k / 40 * math.pi) + k * 0.12) for k in range(41)]
    ds.line(p1, fill=ACC + (255,), width=7, joint="curve"); ds.line(p2, fill=ACC + (255,), width=4, joint="curve")
    ds.line([(ex0 - 30 + k * 6, 1036 + k * 0.1) for k in range(30)], fill=ACC + (120,), width=2)
    img.alpha_composite(sc.filter(ImageFilter.GaussianBlur(16))); img.alpha_composite(sc.filter(ImageFilter.GaussianBlur(5)))
    core = sc.copy(); core.putalpha(sc.getchannel("A").point(lambda v: v // 2))
    cc = Image.new("RGBA", (W, H), (255, 190, 170, 0)); cc.putalpha(core.getchannel("A")); img.alpha_composite(sc); img.alpha_composite(cc)
    return grain(img, 6, 13)

@frame("F13", 42.50, 45.62, "PHOTO · busy at the computer", "user ref: 'YOU NEED TO BE PREPARED' CRT + sticky notes",
       "and then you can decide whether to hire somebody", "Figma AI photo: a busy man from behind at a beige CRT, phone to his ear, typing. The screen glows with 'DECIDE WHEN TO / HIRE.' (chunky, cream, RGB fringe + accent swoosh); the sticky notes get handwritten Playbook / Copy / Lists / System. Warm film grade, halation, vignette.", 45.3)
def f13(t):
    img = cover(HERE + "/assets/figma/desk3.png")
    s = W / 864; sx0, sy0, sx1, sy1 = 186 * 2, 218 * 2, 436 * 2, 416 * 2
    scr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(scr); cx = (sx0 + sx1) / 2
    f1, f2 = font("archivo", 42), font("archivo", 112)
    for dx, col in [(-3, (255, 60, 60, 160)), (3, (60, 200, 255, 160)), (0, (246, 236, 196, 255))]:
        text(d, (cx + dx, sy0 + 150), "DECIDE WHEN TO", f1, col, "mm"); text(d, (cx + dx, sy0 + 252), "HIRE.", f2, col, "mm")
    sw = [(sx0 + 70 + k * 9, sy0 + 330 - 14 * math.sin(k / 38 * math.pi) + k * 0.4) for k in range(39)]
    d.line(sw, fill=ACC + (255,), width=6, joint="curve")
    glow = scr.filter(ImageFilter.GaussianBlur(14)); img.alpha_composite(glow); img.alpha_composite(scr)
    d = ImageDraw.Draw(img); fh = font("caveat", 27)
    for (x, y, lab, rot) in [(333, 438, "Playbook", 4), (320, 564, "Copy", -3), (896, 434, "Lists", -4), (922, 786, "System", 3)]:
        L = Image.new("RGBA", (150, 60), (0, 0, 0, 0)); text(ImageDraw.Draw(L), (75, 30), lab, fh, (40, 34, 30, 255), "mm")
        paste_c(img, rotate(L, rot), x, y)
    return with_captions(film(img, 0.45, 150, (255, 190, 130), 2, 0.55, 11, 15), t)

@frame("F14", 45.62, 49.47, "HEAD-HERO · payoff", "end on the pay-off word",
       "That's when you hire somebody, when you have a working system.", "Guest close, slow push-in 100→106 %; 'working system.' lands as the last hero; 6-frame fade to black.", 49.0)
def f14(t): return with_captions(raw(t), t)

if __name__ == "__main__":
    os.makedirs(HERE + "/designs", exist_ok=True); thumbs = []
    only = sys.argv[1:]
    for fr in FR:
        if only and fr["id"] not in only: continue
        im = fr["fn"](fr["still_t"]).convert("RGB"); im.save(HERE + f"/designs/{fr['id']}.png"); print("saved", fr["id"], flush=True)
    meta = [{k: v for k, v in fr.items() if k != "fn"} for fr in FR]
    json.dump(dict(palette=P["name"], frames=meta), open(HERE + "/designs/frames.json", "w"), indent=1)
    ims = [Image.open(HERE + f"/designs/{fr['id']}.png").resize((270, 480), Image.LANCZOS) for fr in FR if os.path.exists(HERE + f"/designs/{fr['id']}.png")]
    sheet = Image.new("RGB", (7 * 280 + 10, 2 * 530 + 10), (18, 18, 18)); d = ImageDraw.Draw(sheet)
    for i, (im, fr) in enumerate(zip(ims, FR)):
        x, y = 10 + (i % 7) * 280, 10 + (i // 7) * 530; sheet.paste(im, (x, y + 40))
        d.text((x, y + 6), f"{fr['id']}  {fr['t0']:.1f}-{fr['t1']:.1f}s", font=font("semibold", 22), fill=(230, 230, 230))
    sheet.save(HERE + "/designs/storyboard.jpg", quality=90)
