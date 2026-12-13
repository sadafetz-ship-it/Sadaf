"""Storyboard v2: Satoshi gradient captions on tracked frames; planned scenes on the neutral textures."""
import json, re, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

F = "/tmp/claude-0/s/379116401015/scratchpad/fonts/sat/"
TX = "/home/user/Sadaf/clip/textures/"
def L(s): return ImageFont.truetype(F + "Satoshi-Light.otf", s)
def Rg(s): return ImageFont.truetype(F + "Satoshi-Regular.otf", s)
def B(s): return ImageFont.truetype(F + "Satoshi-Bold.otf", s)
W, H = 1080, 1920
INK = (14, 15, 22); MUTE = (92, 96, 112); ICE = (0x9E, 0xC6, 0xFF); PERI = (0x8D, 0x85, 0xFF)
RED = (214, 52, 60)
STOPS = [(0.0, PERI), (0.5, ICE), (1.0, (255, 255, 255))]
SEM = {"poverty", "gangs", "gang", "jail", "crime", "chaos"}

def tex(name, soften=0.0):
    im = Image.open(TX + name + ".png").convert("RGB").resize((W, H))
    return Image.blend(im, Image.new("RGB", (W, H), "white"), soften) if soften else im

# ---------- captions from the burned-in ASS file ----------
def t2s(t):
    h, m, s = t.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)
CAP = []
for ln in open(os.environ.get("CAPS","captions_satoshi.ass")):
    if not ln.startswith("Dialogue"): continue
    p = ln.rstrip("\n").split(",", 9)
    st, en, sty, txt = t2s(p[1]), t2s(p[2]), p[3], p[9]
    if sty == "Setup":
        words = [(int(a) / 1000, w.strip()) for a, w in re.findall(r"\\t\((\d+),\d+,\\1a&H00&\)\}([^{]+)", txt)]
        CAP.append(("S", st, en, words))
    else:
        on = int(re.search(r"\\t\((\d+),", txt).group(1)) / 1000
        CAP.append(("H", st, en, (on, re.sub(r"\{[^}]*\}", "", txt))))

def caps_at(T):
    setup = hero = None
    for kind, st, en, v in CAP:
        if st <= T < en:
            if kind == "S": setup = [(w, T >= st + a) for a, w in v]
            elif T >= st + v[0]: hero = v[1]
    return setup, hero

def gcol(m):
    for (p0, c0), (p1, c1) in zip(STOPS, STOPS[1:]):
        if m <= p1:
            f = (m - p0) / (p1 - p0); return tuple(round(a + (b - a) * f) for a, b in zip(c0, c1))

def draw_grad(d, x, y, text, font, track=-3):
    total = font.getlength(text) + track * (len(text) - 1) or 1; cx = x
    for ch in text:
        w = font.getlength(ch); col = gcol(min(1, max(0, (cx - x + w / 2) / total)))
        d.text((cx, y), ch, font=font, fill=col, anchor="ls"); cx += w + track

def glow(im, draw_fn, rad=10, alpha=150):
    m = Image.new("L", im.size, 0); draw_fn(ImageDraw.Draw(m), True)
    m = m.filter(ImageFilter.GaussianBlur(rad)).point(lambda v: min(255, v * alpha // 255 * 2))
    im.paste(Image.new("RGB", im.size, (0, 0, 0)), (0, 0), m)

def caption_on_video(im, T):
    setup, hero = caps_at(T)
    if not setup and not hero: return im
    fs, fh = L(60), B(118)
    def paint(d, mask=False):
        x = 120
        for w, on in (setup or []):
            d.text((x, 1088), w, font=fs, fill=255 if mask else ((255, 255, 255) if on else (150, 150, 158)), anchor="ls")
            x += fs.getlength(w + " ")
        if hero:
            if mask: d.text((120, 1200), hero, font=fh, fill=255, anchor="ls")
            else: draw_grad(d, 120, 1200, hero, fh)
    glow(im, paint, 12, 120); paint(ImageDraw.Draw(im)); return im

# ---------- light-background caption (cutaways on texture) ----------
def caption_on_light(im, setup, hero, y=None, red=False):
    d = ImageDraw.Draw(im); fs = L(72); hs = 140
    if setup:
        while fs.getlength(setup) > 888 and fs.size > 48: fs = L(fs.size - 2)
        d.text((96, 1440), setup, font=fs, fill=INK, anchor="ls")
    if hero:
        while B(hs).getlength(hero) > 888 and hs > 84: hs -= 4
        fh = B(hs); w = fh.getlength(hero)
        d.rectangle((84, 1575 - int(hs * .78), 108 + w, 1575 + int(hs * .22)), fill=(RED if red else ICE))
        d.text((96, 1575), hero, font=fh, fill=((255, 255, 255) if red else INK), anchor="ls")

def tag(im, t, sub=None):
    d = ImageDraw.Draw(im); f = B(34); w = d.textlength(t, font=f)
    d.rounded_rectangle((40, 40, 84 + w, 104), 14, fill=INK); d.text((62, 84), t, font=f, fill=ICE, anchor="ls")
    if sub:
        sw = d.textlength(sub, font=Rg(30)); d.rounded_rectangle((40, 118, 68 + sw, 166), 12, fill=(255, 255, 255))
        d.text((54, 153), sub, font=Rg(30), fill=INK, anchor="ls")

def wrap(text, font, maxw):
    out, cur = [], ""
    for w in text.split():
        if font.getlength((cur + " " + w).strip()) > maxw: out.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return out + [cur]

def photo_window(im, box, desc, ref="Your reference goes here"):
    d = ImageDraw.Draw(im); x0, y0, x1, y1 = box
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle((x0 + 10, y0 + 24, x1 + 10, y1 + 24), 34, fill=90)
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(26)))
    d.rounded_rectangle(box, 34, fill=(236, 236, 238), outline=INK, width=4)
    d.line((x0 + 40, y1 - 40, x0 + 260, y0 + 300, x0 + 420, y1 - 160, x0 + 560, y0 + 380, x1 - 40, y1 - 40), fill=(190, 190, 196), width=6)
    d.ellipse((x1 - 190, y0 + 60, x1 - 90, y0 + 160), outline=(190, 190, 196), width=6)
    y = y0 + 90
    for ln in wrap(desc, B(46), x1 - x0 - 120): d.text((x0 + 60, y), ln, font=B(46), fill=INK, anchor="ls"); y += 60
    d.text((x0 + 60, y1 - 60), ref, font=Rg(32), fill=MUTE, anchor="ls")

def fork(d, lit=None, tick=False, cx=540, base=1350, top=620):
    grey = (170, 172, 180)
    d.line((cx, base, cx, 980), fill=INK, width=14)
    ca = ICE if lit in ("A", "both") else grey; cb = RED if lit in ("B", "both") else grey
    d.line((cx, 980, cx - 300, top), fill=ca, width=18); d.line((cx, 980, cx + 300, top), fill=cb, width=18)
    d.ellipse((cx - 22, 958, cx + 22, 1002), fill=INK)
    d.text((cx - 300, top - 40), "education", font=B(64), fill=INK, anchor="ms")
    d.text((cx + 300, top - 40), "a gang", font=B(64), fill=(RED if lit in ("B", "both") else INK), anchor="ms")
    if tick:
        d.line((cx - 380, top - 190, cx - 330, top - 140), fill=INK, width=18); d.line((cx - 330, top - 140, cx - 230, top - 260), fill=INK, width=18)

def cutout(base, im, box=(150, 760, 930, 1920)):
    c = base.resize((W, H)).crop((140, 140, 940, 1500)).resize((box[2] - box[0], box[3] - box[1]))
    m = Image.new("L", c.size, 0); ImageDraw.Draw(m).ellipse((60, 0, c.size[0] - 60, c.size[1] + 400), fill=255)
    im.paste(c, box[:2], m.filter(ImageFilter.GaussianBlur(30)))

BROLL_DESC = {2: "Child arriving: airport window, small hand in a parent's hand",
              3: "Working-class street: row houses, chain-link fence, laundromat",
              7: "Empty school hallway, lockers, summer light",
              10: "Hardship: bills on a kitchen table, a night shift",
              11: "Old family / arrival photo, slow Ken Burns",
              18: "Cell door closing, prison bars (desaturated)",
              21: "Late-night study: desk lamp, notebooks, pen writing",
              22: "Senior year: cap and gown, calendar flip"}

rows = json.load(open("rows_rec.json"))

def mock(r, b, base, T):
    t, n = b["type"], r["n"]
    if t in ("HEAD", "HEAD-HERO", "HEAD-TITLE", "FLASH"):
        im = base.resize((W, H), Image.LANCZOS)
        if t == "FLASH": im = Image.blend(im, Image.new("RGB", (W, H), "white"), 0.5)
        if t == "HEAD-TITLE":
            d = ImageDraw.Draw(im)
            def paint(dd, mask=False):
                dd.text((120, 330), "Education", font=B(130), fill=255 if mask else (255, 255, 255), anchor="ls")
                if mask: dd.text((120, 470), "or a gang?", font=B(130), fill=255, anchor="ls")
            glow(im, paint, 16, 130); paint(ImageDraw.Draw(im)); draw_grad(ImageDraw.Draw(im), 120, 470, "or a gang?", B(130))
        im = caption_on_video(im, T)
    elif t == "BROLL":
        im = tex("rough_cloth"); tag(im, "B-ROLL", f"lands on “{b['word']}”")
        photo_window(im, (90, 260, 990, 1180), BROLL_DESC.get(n, b["rec"][:80]))
        s, h = caps_at(T); hw = h.strip(",.?") if h else None
        caption_on_light(im, " ".join(w for w, _ in s) if s else "", hw, 1380, red=bool(hw and hw.lower() in SEM))
    elif t == "MONTAGE":
        im = tex("rough_cloth"); tag(im, "MONTAGE", "0.3–0.4 s per cut"); d = ImageDraw.Draw(im)
        labs = {8: ["empty desk", "backpack", "front stoop", "hallway"], 25: ["notebook", "desk lamp", "pen", "late night"]}[n]
        for i, l in enumerate(labs):
            x = 90 + (i % 2) * 470; y = 260 + (i // 2) * 600
            d.rounded_rectangle((x, y, x + 430, y + 540), 28, fill=(236, 236, 238), outline=INK, width=4)
            d.text((x + 40, y + 80), f"0{i+1}", font=B(44), fill=MUTE, anchor="ls")
            d.text((x + 40, y + 480), l, font=B(48), fill=INK, anchor="ls")
        s, h = caps_at(T); caption_on_light(im, " ".join(w for w, _ in s) if s else "", h.strip(",.?") if h else None, 1530)
    elif t == "COMPOSITE":
        im = tex("halftone_dots", 0.72); d = ImageDraw.Draw(im); tag(im, "COMPOSITE", "guest cut-out + the fork draws on")
        fork(d, top=560); cutout(base, im)
    elif t == "DATA":
        im = tex("paper"); d = ImageDraw.Draw(im); tag(im, "DATA", f"builds on “{b['word']}”")
        if n in (13, 14):
            d.rounded_rectangle((70, 420, 520, 1200), 34, outline=INK, width=8, fill=ICE)
            d.text((295, 860), "education", font=B(66), fill=INK, anchor="ms")
            if n == 14:
                d.rounded_rectangle((560, 420, 1010, 1200), 34, outline=INK, width=8, fill=RED)
                d.text((785, 860), "gangs", font=B(76), fill=(255, 255, 255), anchor="ms")
            else:
                d.rounded_rectangle((560, 420, 1010, 1200), 34, outline=(190, 190, 196), width=6)
                d.text((785, 860), "?", font=B(90), fill=(190, 190, 196), anchor="ms")
            d.text((540, 1300), "vs", font=L(70), fill=INK, anchor="ms")
        else:
            fork(d, {15: None, 16: "A", 17: "both", 26: "A"}[n], tick=(n == 26))
            if n == 15:
                d.rounded_rectangle((340, 230, 740, 340), 55, fill=INK); d.text((540, 305), "2 choices", font=B(60), fill=ICE, anchor="ms")
        s, h = caps_at(T); hw = h.strip(",.?") if h else None
        caption_on_light(im, " ".join(w for w, _ in s) if s else "", hw, 1530, red=bool(hw and hw.split()[-1].lower() in SEM))
    elif t == "UI":
        im = tex("paper"); tag(im, "UI", "generic letter, no real branding"); d = ImageDraw.Draw(im)
        sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle((130, 380, 970, 1320), 30, fill=110)
        im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(34)))
        d.rounded_rectangle((110, 340, 950, 1280), 30, fill=(255, 255, 255), outline=INK, width=3)
        d.text((180, 500), "Congratulations!", font=B(82), fill=INK, anchor="ls")
        d.rectangle((180, 540, 560, 552), fill=ICE)
        for i, l in enumerate(["We are pleased to offer you", "admission to the Class of …"]):
            d.text((180, 660 + i * 70), l, font=Rg(44), fill=MUTE, anchor="ls")
        for i in range(4): d.rounded_rectangle((180, 860 + i * 70, 880 - i * 90, 884 + i * 70), 12, fill=(228, 229, 233))
        s, h = caps_at(T); caption_on_light(im, " ".join(w for w, _ in s) if s else "", h.strip(",.?") if h else None, 1530)
    elif t == "TYPE-CARD":
        top = tex("paper").crop((0, 0, W, H // 2)); bot = tex("halftone_dots", 0.62).crop((0, H // 2, W, H))
        im = Image.new("RGB", (W, H)); im.paste(top, (0, 0)); im.paste(bot, (0, H // 2)); d = ImageDraw.Draw(im)
        tag(im, "TYPE-CARD", "split card on “stable” / “chaos”")
        d.text((120, 560), "choosing a", font=L(64), fill=INK, anchor="ls")
        w = B(150).getlength("stable life"); d.rectangle((105, 600, 135 + w, 760), fill=ICE)
        d.text((120, 720), "stable life", font=B(150), fill=INK, anchor="ls")
        d.text((120, 1230), "as opposed to the", font=L(64), fill=INK, anchor="ls")
        w = B(190).getlength("chaos"); d.rectangle((105, 1270, 135 + w, 1470), fill=RED)
        d.text((120, 1430), "chaos", font=B(190), fill=(255, 255, 255), anchor="ls")
    return im.resize((540, 960), Image.LANCZOS)

if __name__ == "__main__":
    import sys
    only = set(map(int, sys.argv[1].split(","))) if len(sys.argv) > 1 else None
    os.makedirs("sb2", exist_ok=True); n_out = 0
    for r in rows:
        if only and r["n"] not in only: continue
        for i, b in enumerate(r["beats"]):
            f = min(max(b["frame"], r["f0"]), r["f1"])
            base = Image.open(f"sb/f{f:04d}.jpg").convert("RGB")
            mock(r, b, base, (f + 0.5) / 30).save(f"sb2/m{r['n']:02d}_{i}.jpg", quality=84); n_out += 1
    print(n_out, "plan panels")

def captioned_cam(f):
    im = Image.open(f"sb/f{f:04d}.jpg").convert("RGB").resize((W, H), Image.LANCZOS)
    return caption_on_video(im, (f + 0.5) / 30).resize((540, 960), Image.LANCZOS)
