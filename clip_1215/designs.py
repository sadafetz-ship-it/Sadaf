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

# ---------- the frames
FR = []
def frame(fid, t0, t1, kind, ref, line, design, still_t):
    def deco(fn): FR.append(dict(id=fid, t0=t0, t1=t1, kind=kind, ref=ref, line=line, design=design, still_t=still_t, fn=fn)); return fn
    return deco

@frame("F01", 0.00, 3.13, "HOOK · type behind speaker", "'2008' behind the keynote speaker",
       "What makes Iconic Sales special?", "Interviewer wide. ICONIC / SALES in Anton, accent red, sits BEHIND her (person cut-out); slams in on 'iconic'.", 2.9)
def f01(t): return with_captions(type_behind(t, ["ICONIC", "SALES"], ACC, 250, 70, 0.9), t)

@frame("F02", 3.13, 7.43, "TALKING HEAD", "plain head + caption",
       "What is the unique value proposition that you offer to your clients at the moment?", "Interviewer close, tracked; captions carry it.", 5.0)
def f02(t): return with_captions(raw(t), t)

@frame("F03", 7.43, 12.10, "PROP · retro computer", "'$60M' on the beige computer, green halftone backdrop",
       "The main premise is we build outbound sales systems", "Beige computer on green seamless; the screen types OUTBOUND / SALES SYSTEMS inside a selection box with handles + cursor; star badge spins in.", 11.0)
def f03(t):
    src = Image.open(HERE + "/assets/computer_green.webp").convert("RGBA")
    s = H / src.height; src = src.resize((int(src.width * s), H), Image.LANCZOS); x0 = (src.width - W) // 2
    img = src.crop((x0, 0, x0 + W, H)); d = ImageDraw.Draw(img)
    sx0, sy0, sx1, sy1 = 200 * s - x0, 385 * s, 555 * s - x0, 665 * s      # screen rectangle
    cx = (sx0 + sx1) / 2
    star = Image.new("RGBA", (360, 360), (0, 0, 0, 0)); ds = ImageDraw.Draw(star)
    pts = [(180 + 170 * math.cos(math.radians(-90 + i * 36)) * (1 if i % 2 == 0 else 0.45),
            180 + 170 * math.sin(math.radians(-90 + i * 36)) * (1 if i % 2 == 0 else 0.45)) for i in range(10)]
    ds.polygon(pts, fill=(34, 104, 30, 255)); img.alpha_composite(rotate(star, 12), (int(sx1) - 40, int(sy0) - 260))
    d = ImageDraw.Draw(img)
    text(d, (cx, sy0 + 120), "OUTBOUND", font("archivo", 60), (24, 60, 20), "mm")
    text(d, (cx, sy0 + 190), "sales systems", font("serif_i", 58), (24, 60, 20), "mm")
    bx0, by0, bx1, by1 = cx - 205, sy0 + 70, cx + 205, sy0 + 232
    d.rectangle((bx0, by0, bx1, by1), outline=(40, 40, 40), width=2)
    for hx, hy in [(bx0, by0), (bx1, by0), (bx0, by1), (bx1, by1)]: d.rectangle((hx - 7, hy - 7, hx + 7, hy + 7), fill=(20, 20, 20))
    text(d, (cx, sy0 + 300), "built once · owned by you", font("medium", 30), (90, 90, 90), "mm")
    d.polygon([(bx0 - 14, by1 + 8), (bx0 - 14, by1 + 46), (bx0 - 4, by1 + 36), (bx0 + 6, by1 + 54), (bx0 + 12, by1 + 50), (bx0 + 2, by1 + 33), (bx0 + 14, by1 + 33)], fill=(255, 255, 255), outline=(0, 0, 0))
    return with_captions(grain(img, 7, 3), t)

@frame("F04", 12.10, 13.90, "TALKING HEAD", "plain head + caption",
       "and implement them in your companies", "Guest medium, tracked.", 13.5)
def f04(t): return with_captions(raw(t), t)

@frame("F05", 13.90, 15.30, "UI · spotlight app tile", "red spotlight + 'TIKTOK SHOP' app tile",
       "with the power of AI", "Red spotlight cone from the top, black rounded app tile 'AI' drops in with overshoot; label 'SALES ENGINE' under it.", 14.95)
def f05(t):
    img = Image.new("RGBA", (W, H), (14, 5, 4, 255))
    cone = Image.new("L", (W, H), 0); ImageDraw.Draw(cone).polygon([(W / 2 - 40, -20), (W / 2 + 40, -20), (W + 180, 1500), (-180, 1500)], fill=200)
    cone = cone.filter(ImageFilter.GaussianBlur(70))
    y = np.linspace(1, 0.15, H)[:, None]
    c = np.asarray(cone, np.float32) / 255 * y
    col = np.array(ACC, np.float32) * 1.05
    a = np.asarray(img.convert("RGB"), np.float32) * (1 - c[..., None]) + col * c[..., None]
    img = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")
    tile = Image.new("RGBA", (360, 360), (0, 0, 0, 0)); dt = ImageDraw.Draw(tile)
    dt.rounded_rectangle((0, 0, 359, 359), 78, fill=(14, 14, 14, 255))
    text(dt, (180, 160), "AI", font("anton", 190), (255, 255, 255), "mm")
    text(dt, (180, 292), "SALES ENGINE", font("semibold", 30), (190, 190, 190), "mm")
    paste_c(img, shadowed(tile, 30, (0, 26), 170), W / 2, 760)
    text(ImageDraw.Draw(img), (W / 2, 1060), "outbound, on autopilot", font("serif_i", 76), CREAM, "mm")
    return with_captions(vignette(grain(img, 9, 5), 0.5), t)

@frame("F06", 16.10, 20.30, "UI · Win95 dialog over footage", "'WHEN YOU WERE LIKE 18' system dialog",
       "where instead of continuously paying for agency fees", "Guest stays on screen; a Win95 dialog 'agency_fees.exe' pops at chest height (UI pop 0→110→100 %) with 'PAY AGAIN?' and a greyed [Cancel].", 19.95)
def f06(t):
    img = raw(t); dlg = Image.new("RGBA", (760, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(dlg)
    d.rectangle((0, 0, 759, 329), fill=(212, 208, 200, 255)); d.rectangle((0, 0, 759, 329), outline=(255, 255, 255), width=3)
    d.line((759, 0, 759, 329), fill=(64, 64, 64), width=4); d.line((0, 329, 759, 329), fill=(64, 64, 64), width=4)
    for i in range(46): d.line((6, 6 + i, 753, 6 + i), fill=(int(10 + i * 0.6), int(20 + i * 1.2), int(110 + i * 2.2)))
    text(d, (22, 29), "agency_fees.exe", font("semibold", 30), (255, 255, 255), "lm")
    d.rectangle((708, 12, 744, 46), fill=(212, 208, 200)); text(d, (726, 29), "×", font("bold", 34), (0, 0, 0), "mm")
    text(d, (380, 128), "PAY AGAIN?", font("anton", 104), (10, 10, 10), "mm")
    text(d, (380, 205), "Monthly retainer due. Again.", font("medium", 30), (60, 60, 60), "mm")
    for bx, lab, en in [(190, "Pay again", True), (430, "Cancel", False)]:
        d.rectangle((bx, 248, bx + 160, 300), fill=(212, 208, 200), outline=(0, 0, 0), width=2)
        text(d, (bx + 80, 274), lab, font("semibold", 28), (0, 0, 0) if en else (140, 140, 140), "mm")
    paste_c(img, shadowed(dlg, 24, (10, 22), 160), W / 2, 1000)
    return with_captions(img, t)

@frame("F07", 20.62, 23.20, "PROP · clipped paper note", "'Paid Ads' torn note in a binder clip",
       "you have a system that you implement, pay for it once", "Footage blurs and darkens to a moody field; a torn paper note on a binder clip swings in (damped ±6°): 'Paid once.'", 22.9)
def f07(t):
    bg = raw(t).filter(ImageFilter.GaussianBlur(28))
    a = np.asarray(bg.convert("RGB"), np.float32) * 0.45 + np.array([10, 26, 12], np.float32)
    img = vignette(Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA"), 0.6)
    note = torn_rect(640, 360, seed=4); dn = ImageDraw.Draw(note)
    text(dn, (320, 160), "Paid once.", font("semibold", 104), (28, 26, 24), "mm")
    text(dn, (320, 262), "the system is yours", font("serif_i", 52), (110, 100, 92), "mm")
    clip = Image.new("RGBA", (260, 180), (0, 0, 0, 0)); dc = ImageDraw.Draw(clip)
    dc.arc((40, 0, 220, 150), 200, 340, fill=(190, 190, 195), width=9)
    dc.polygon([(30, 70), (230, 70), (250, 170), (10, 170)], fill=(18, 18, 20)); dc.line((30, 72, 230, 72), fill=(70, 70, 75), width=3)
    grp = Image.new("RGBA", (700, 560), (0, 0, 0, 0)); grp.alpha_composite(note, (30, 150)); grp.alpha_composite(clip, (220, 30))
    paste_c(img, shadowed(rotate(grp, -4), 26, (8, 26), 170), W / 2, 820)
    return with_captions(grain(img, 8, 7), t)

@frame("F08", 23.20, 25.77, "TALKING HEAD", "plain head + caption",
       "and you can keep it for as long as it works.", "Guest close, tracked.", 25.6)
def f08(t): return with_captions(raw(t), t)

@frame("F09", 25.77, 30.40, "DATA · bar chart", "'If you had 200 followers' yellow bars on white",
       "You build a system, you put in $1, and you get $3, $5, $10 out,", "Light board, ink panel holds the captions. $1 grey bar, then $3 / $5 / $10 bars grow on each spoken number (6–40 f draw-on), chips pop on top.", 29.9)
def f09(t):
    img = Image.new("RGBA", (W, H), (247, 245, 241, 255)); d = ImageDraw.Draw(img)
    d.ellipse((560, -260, 1320, 500), outline=(236, 233, 228), width=60)
    text(d, (90, 230), "put in $1,", font("medium", 64), INK, "la")
    text(d, (90, 312), "get back", font("light", 46), (120, 112, 105), "la")
    base_y, top_y = 1200, 470; bars = [("$1", 1), ("$3", 3), ("$5", 5), ("$10", 10)]
    bw, gap, x = 190, 52, 90
    for i, (lab, v) in enumerate(bars):
        h = (base_y - top_y) * v / 10
        d.rounded_rectangle((x, top_y - 20, x + bw, base_y), 22, fill=(234, 231, 226))
        y = np.linspace(0, 1, int(h))[:, None, None]
        c0 = np.array((205, 200, 194) if i == 0 else tuple(min(255, int(c * 1.25)) for c in ACC), np.float32)
        c1 = np.array((175, 170, 164) if i == 0 else ACC, np.float32)
        g = (c0 * (1 - y) + c1 * y).repeat(bw, 1).astype(np.uint8)
        bar = Image.fromarray(g, "RGB").convert("RGBA"); m = Image.new("L", bar.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, bw - 1, int(h) - 1), 22, fill=255); bar.putalpha(m)
        img.alpha_composite(bar, (x, int(base_y - h)))
        chip = Image.new("RGBA", (150, 60), (0, 0, 0, 0)); dc = ImageDraw.Draw(chip)
        dc.rounded_rectangle((0, 0, 149, 59), 14, fill=INK + (255,)); text(dc, (75, 30), lab, font("bold", 38), (255, 255, 255), "mm")
        img.alpha_composite(chip, (x + bw // 2 - 75, int(base_y - h) - 82)); x += bw + gap
    return with_captions(grain(img, 4, 9), t, panel=True)

@frame("F10", 30.40, 33.17, "HEAD-HERO · red type board + cut-out", "red '2008' board + speaker cut-out",
       "whereas at the end of that process, you are the owner.", "Hard cut to an accent-red board: 'at the end, you are the' (serif italic) and OWNER. (Anton, cream) slam in; the guest, cut out and desaturated, rises from the bottom edge.", 32.95)
def f10(t):
    img = Image.new("RGBA", (W, H), ACC + (255,)); d = ImageDraw.Draw(img)
    rows = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(rows)
    text(dr, (W / 2, 1500), "OWNER", font("anton", 560), (0, 0, 0, 38), "mm")
    img.alpha_composite(rows)
    text(d, (W / 2, 250), "at the end, you are the", font("serif_i", 82), CREAM, "mm")
    text(d, (W / 2, 470), "OWNER.", font("anton", 330), CREAM, "mm")
    fr = raw(t); a = person_alpha(fr)
    g = fr.convert("L").convert("RGBA"); g.putalpha(a)
    g = g.resize((int(W * 0.95), int(H * 0.95)), Image.LANCZOS)
    img.alpha_composite(shadowed(g, 30, (0, 0), 140), (int(W * 0.025), int(H - g.height * 0.62)))
    return with_captions(vignette(grain(img, 9, 17), 0.45), t)

@frame("F11", 33.17, 37.67, "LIST · sticky notes", "'Attention / connection / Trust' notes under the monitor",
       "You own the playbook. You own the copy. You own the lists.", "Footage dims and blurs to a desk; three sticky notes slap on, one per spoken noun (top edge 7 f, flap 8 f), each with a small 'OWNED' stamp.", 37.5)
def f11(t):
    bg = raw(t).filter(ImageFilter.GaussianBlur(22))
    a = np.asarray(bg.convert("RGB"), np.float32) * 0.42
    img = vignette(Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA"), 0.5)
    notes = [("Playbook", (246, 241, 226), -5, 230), ("Copy", (196, 228, 214), 3, 540), ("Lists", (247, 222, 160), -2, 850)]
    for i, (lab, col, rot, cx) in enumerate(notes):
        n = Image.new("RGBA", (290, 290), col + (255,)); dn = ImageDraw.Draw(n)
        dn.rectangle((0, 0, 289, 34), fill=tuple(int(c * 0.93) for c in col) + (255,))
        text(dn, (145, 150), lab, font("caveat", 76), (40, 36, 34), "mm")
        st = Image.new("RGBA", (150, 46), (0, 0, 0, 0)); ds = ImageDraw.Draw(st)
        ds.rounded_rectangle((0, 0, 149, 45), 8, outline=ACC + (255,), width=4); text(ds, (75, 23), "OWNED", font("archivo", 26), ACC + (255,), "mm")
        n.alpha_composite(rotate(st, -8), (120, 205))
        tape = Image.new("RGBA", (130, 40), (235, 232, 220, 170))
        grp = Image.new("RGBA", (330, 340), (0, 0, 0, 0)); grp.alpha_composite(n, (20, 30)); grp.alpha_composite(tape, (100, 12))
        paste_c(img, shadowed(rotate(grp, rot), 16, (6, 16), 160), cx, 860 + (i % 2) * 40)
    text(ImageDraw.Draw(img), (W / 2, 520), "you own the", font("serif_i", 84), CREAM, "mm")
    return with_captions(grain(img, 8, 11), t)

@frame("F12", 37.67, 42.50, "TYPE-CARD · kinetic rows", "'< here's what nobody says >' repeated rows",
       "You own everything that relates to that process,", "Black field; rows of EVERYTHING drift left/right with motion blur; the centre line '< you own everything >' sits sharp with an accent scribble that draws on.", 39.6)
def f12(t):
    img = Image.new("RGBA", (W, H), (8, 8, 8, 255)); rows = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(rows)
    f = font("archivo", 150)
    for i, y in enumerate([170, 340, 510, 1110, 1280]):
        off = (-160 if i % 2 else 60) - i * 37
        text(d, (off, y), "EVERYTHING EVERYTHING", f, (52, 52, 52, 255) if y < 1200 else (34, 34, 34, 255), "la")
    rows = rows.filter(ImageFilter.BoxBlur(3)); img.alpha_composite(rows); d = ImageDraw.Draw(img)
    text(d, (W / 2, 860), "< you own everything >", font("light", 70), (240, 240, 240), "mm")
    pts = [(250 + i * 14, 930 + 9 * math.sin(i * 0.55) + (i % 3)) for i in range(42)]
    d.line(pts, fill=ACC, width=7, joint="curve")
    return with_captions(grain(img, 6, 13), t)

@frame("F13", 42.50, 45.62, "PHOTO · torn paper on texture", "'NVIDIA' torn photo + red dashed slash on wood",
       "and then you can decide whether to hire somebody", "Warm textured board; the guest as a torn-paper photo (bottom left) slides up; HIRE in Archivo Black with a red dashed slash that strikes 'too early' small text, then '?' pops.", 45.3)
def f13(t):
    rng = np.random.default_rng(2); base = np.zeros((H, W, 3), np.float32) + np.array([74, 50, 36], np.float32)
    streak = np.cumsum(rng.normal(0, 1, (H, 1)), 0) * 0.9 + rng.normal(0, 6, (H, W))
    tex = base + streak[..., None] * np.array([1, 0.8, 0.6])
    img = vignette(Image.fromarray(tex.clip(0, 255).astype(np.uint8)).convert("RGBA").filter(ImageFilter.GaussianBlur(1.2)), 0.6)
    d = ImageDraw.Draw(img)
    text(d, (W - 110, 300), "too early?", font("medium", 52), CREAM, "ra")
    text(d, (W / 2 + 20, 520), "HIRE", font("archivo", 260), (245, 240, 232), "mm")
    for i in range(9):
        x = 170 + i * 85; d.line((x, 610 - i * 18, x + 48, 610 - i * 18 - 10), fill=ACC, width=10)
    ph = raw(42.9).crop((140, 300, 940, 1100)).resize((560, 560), Image.LANCZOS)
    frame_ = torn_rect(620, 640, seed=8, jag=16); frame_.alpha_composite(ph, (30, 30))
    paste_c(img, shadowed(rotate(frame_, 4), 24, (10, 24), 170), 380, 1020)
    return with_captions(grain(img, 9, 15), t)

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
