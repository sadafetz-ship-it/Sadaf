"""'Story board' effects for faceless, voice-over vertical edits (PIL + numpy + OpenCV), measured frame by frame from
reference 15 (the NVIDIA "$20 billion, he said no" edit). See references/story_board_style.md for when to use each.

Frames are 1080x1920 RGB uint8 arrays; layers are RGBA PIL images. Every animated helper takes t and st (seconds, FPS=30).

  motion_blur(a, length, angle)     directional blur (whips, drops, smears)
  invert_flash(a)                   inverted frame (1 f soft beat, 3 f big beat)
  pixel_glitch(a, p, tint)          red pixelation dissolve (2 f) before a white blur frame
  white_flash(a, p)                 white blur flash that stitches montage clips (1-2 f)
  whip_rotate(a, p, deg, zoom)      roll + push + arc blur + RGB split (5 f into a new board)
  desaturate(a, p)                  selective-colour B/W ramp (6 f) under red type
  digit_drop(text, font, t, st)     characters drop in from below one by one (3 f apart, 5 f each)
  typewriter(words, font, t)        small setup words: 3 f grey->white + 4 px rise, each at its own time
  scramble_reveal(text, font, t, st) neon letters switch on in random order with flicker + bloom
  glow(L, col, r, k)                bloom under a layer
  marquee(word, font, t, ...)       giant ghost outline rows scrolling in opposite directions
  highlight_label(lines, fonts, t, st)  mustard box wipes on (5 f), dashed white outline, text types 2 chars/f
  sunburst(t, st, ...)              rotating rays + disc board
  clock_face(r, t, st)              wall clock that strobes in and whose hands sweep fast
  card_fan(card, n, t, st)          a hand of bills/cards fanning open from a corner pivot
  dashed_path(d, pts, upto, ...)    dashed connector drawing on (glow by drawing on a blurred twin)
  rise(t, st, frames, dist)         cut-out rise offset + blur amount (8-12 f ease-out)

Run `python3 board_fx.py out.jpg` for a self-test strip (FONT=/path/to/bold.ttf LIGHT=/path/to/light.ttf)."""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS = 30; F = 1 / FPS
W, H = 1080, 1920

def clamp(x): return max(0.0, min(1.0, x))
def _bez(p1x, p1y, p2x, p2y, n=2048):
    u = np.linspace(0, 1, n); bx = 3*(1-u)**2*u*p1x + 3*(1-u)*u**2*p2x + u**3; by = 3*(1-u)**2*u*p1y + 3*(1-u)*u**2*p2y + u**3
    return lambda x: float(np.interp(clamp(x), bx, by))
E_OUT = _bez(.16, 1, .3, 1)
def eio(x): x = clamp(x); return 4*x**3 if x < .5 else 1-(-2*x+2)**3/2
def prog(t, st, frames): return clamp((t-st)/(frames*F))

def paste_c(im, L, cx, cy, s=1.0, a=1.0):
    if a <= 0.003 or s <= 0.01: return
    if abs(s-1) > 1e-3: L = L.resize((max(1, int(L.width*s)), max(1, int(L.height*s))), Image.LANCZOS)
    if a < 0.999: L = L.copy(); L.putalpha(L.getchannel('A').point(lambda v: int(v*a)))
    x, y = int(round(cx-L.width/2)), int(round(cy-L.height/2))
    box = (max(0, x), max(0, y)); crop = (box[0]-x, box[1]-y, min(L.width, im.width-x), min(L.height, im.height-y))
    if crop[2] > crop[0] and crop[3] > crop[1]: im.alpha_composite(L.crop(crop), box)

def text_layer(txt, font, col=(255, 255, 255, 255), tracking=0.0, pad=20):
    d = ImageDraw.Draw(Image.new('L', (1, 1))); w = sum(d.textlength(c, font=font)+tracking for c in txt)-tracking
    L = Image.new('RGBA', (int(w)+2*pad, int(font.size*1.45)+2*pad), (0, 0, 0, 0)); dd = ImageDraw.Draw(L); x = pad
    for c in txt: dd.text((x, pad), c, font=font, fill=col); x += d.textlength(c, font=font)+tracking
    return L

# ---------------- frame transitions
def motion_blur(a, length, angle=0.0):
    """directional blur: length px along angle (deg, 0 = horizontal). Works on RGB arrays or RGBA PIL layers."""
    pil = isinstance(a, Image.Image); arr = np.array(a) if pil else a
    n = max(1, int(abs(length)))
    if n < 2: return a
    k = np.zeros((n, n), np.float32); k[n//2, :] = 1.0
    k = cv2.warpAffine(k, cv2.getRotationMatrix2D((n/2-.5, n/2-.5), angle, 1.0), (n, n)); k /= max(k.sum(), 1e-6)
    out = cv2.filter2D(arr, -1, k, borderType=cv2.BORDER_REPLICATE)
    return Image.fromarray(out, 'RGBA') if pil else out

def invert_flash(a): return 255-a

def pixel_glitch(a, p, tint=(220, 30, 26), block=24):
    """p 0..1 over 2 f: pixelate, keep only the red-ish channel energy, black the rest"""
    b = max(2, int(block*(0.4+0.6*p)))
    small = cv2.resize(a, (W//b, H//b), interpolation=cv2.INTER_AREA); px = cv2.resize(small, (W, H), interpolation=cv2.INTER_NEAREST)
    lum = px.astype(np.float32).mean(-1, keepdims=True)/255
    out = lum**(0.8+0.8*p)*np.array(tint, np.float32)*1.3
    rows = (np.arange(H)//b % 3 == int(p*3)) * int(18*p)            # a few block rows slip sideways
    out = np.stack([np.roll(out[y], rows[y], 0) if rows[y] else out[y] for y in range(H)])
    return np.clip(out, 0, 255).astype(np.uint8)

def white_flash(a, p=1.0):
    bl = cv2.GaussianBlur(a, (0, 0), 40*p+1).astype(np.float32)
    return np.clip(bl*(1-0.75*p)+235*0.75*p, 0, 255).astype(np.uint8)

def whip_rotate(a, p, deg=-25, zoom=0.10, split=12):
    """p 0..1 over ~5 f: roll + push with arc blur; at p>0.8 add an RGB split (the one smeared colour frame)"""
    M = cv2.getRotationMatrix2D((W/2, H/2), deg*eio(p), 1+zoom*eio(p))
    r = cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    r = motion_blur(r, 6+90*math.sin(math.pi*clamp(p)), 90+deg*0.5)
    if p > 0.8:
        s = int(split*(p-0.8)/0.2)+1; r = r.copy(); r[..., 0] = np.roll(r[..., 0], s, 1); r[..., 2] = np.roll(r[..., 2], -s, 1)
    return r

def desaturate(a, p):
    g = (a.astype(np.float32)*[.30, .59, .11]).sum(-1, keepdims=True)
    return np.clip(a*(1-p)+g*p, 0, 255).astype(np.uint8)

def rise(t, st, frames=10, dist=900):
    """cut-out rise from below: returns (dy, blur_px). dy is added to the rest y."""
    q = prog(t, st, frames); e = E_OUT(q); v = (E_OUT(min(1, q+.05))-e)*dist
    return dist*(1-e), min(40, abs(v)*1.2)

# ---------------- text
def digit_drop(text, font, t, st, col=(236, 232, 228, 255), gap=3, frames=5, dist=60):
    """characters drop in one by one from below (gap f apart, frames each) with vertical blur"""
    d = ImageDraw.Draw(Image.new('L', (1, 1))); ws = [d.textlength(c, font=font) for c in text]
    L = Image.new('RGBA', (int(sum(ws))+40, int(font.size*1.6)+dist), (0, 0, 0, 0)); x = 20
    for i, c in enumerate(text):
        q = prog(t, st+i*gap*F, frames)
        if q > 0:
            e = E_OUT(q); C = text_layer(c, font, col, pad=10)
            C = motion_blur(C, 24*(1-e), 90); C.putalpha(C.getchannel('A').point(lambda v: int(v*min(1, e*1.6))))
            L.alpha_composite(C, (int(x)-10, int(dist*(1-e))))
        x += ws[i]
    return L

def typewriter(words, font, t, col=(255, 255, 255), grey=(120, 120, 120), gap=12, rise_px=4, frames=3):
    """words = [(word, t_on), ...] on one line; each 3 f from 30->100 % and grey->white with a 4 px rise"""
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    tot = sum(d.textlength(w, font=font) for w, _ in words)+gap*(len(words)-1)
    L = Image.new('RGBA', (int(tot)+20, int(font.size*1.5)+rise_px+10), (0, 0, 0, 0)); x = 10
    for w, ton in words:
        q = prog(t, ton, frames); ww = d.textlength(w, font=font)
        if t >= ton:
            c = tuple(int(g+(cc-g)*q) for g, cc in zip(grey, col)); a = int(255*(0.3+0.7*q))
            ImageDraw.Draw(L).text((x, rise_px*(1-q)+4), w, font=font, fill=c+(a,))
        x += ww+gap
    return L

def glow(L, col=(182, 230, 26), r=30, k=0.6):
    a = L.getchannel('A').filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(min(255, v*k*2)))
    G = Image.new('RGBA', L.size, col+(0,)); G.putalpha(a); G.alpha_composite(L); return G

def scramble_reveal(text, font, t, st, col=(182, 230, 26), frames=12, seed=7, shimmer=0.04):
    """letters switch on in a seeded random order over `frames`, each flickers on-off-on; bloom + shimmer"""
    rng = np.random.default_rng(seed); order = rng.permutation(len(text)); f = (t-st)/F
    d = ImageDraw.Draw(Image.new('L', (1, 1))); L = Image.new('RGBA', (int(d.textlength(text, font=font))+120, int(font.size*1.6)+80), (0, 0, 0, 0))
    x = 60
    for i, c in enumerate(text):
        k = int(np.where(order == i)[0][0]); on_f = k*frames/len(text); e = f-on_f
        vis = e >= 0 and not (1 <= e < 2)                            # on, off one frame, on
        b = 1+shimmer*math.sin(f*2.3+i*1.7)
        if vis: ImageDraw.Draw(L).text((x, 40), c, font=font, fill=tuple(min(255, int(cc*b)) for cc in col)+(255,))
        x += d.textlength(c, font=font)
    return glow(L, col, 30, 0.6)

def marquee(word, font, t, rows=3, speed=10, alpha=0.2, stroke=2, gap=60):
    """full-width strip of giant ghost outline rows; alternate rows scroll opposite ways at speed px/f"""
    d = ImageDraw.Draw(Image.new('L', (1, 1))); unit = d.textlength(word+' ', font=font)+gap; rh = int(font.size*1.05)
    L = Image.new('RGBA', (W, rh*rows), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
    for r in range(rows):
        off = ((t*FPS*speed*(1 if r % 2 else -1)) % unit)-unit
        x = off
        while x < W:
            dd.text((x, r*rh), word, font=font, fill=(0, 0, 0, 0), stroke_width=stroke, stroke_fill=(200, 200, 200, int(255*alpha))); x += unit
    return motion_blur(L, speed*0.8, 0)

def highlight_label(lines, fonts, t, st, box=(224, 176, 0), pad=(34, 18), radius=16, dash=(18, 12), cps=2):
    """lines = [str, ...], fonts = [font per line]. Box wipes on from the left over 5 f, then text types cps chars/frame."""
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    ws = [d.textlength(s, font=f) for s, f in zip(lines, fonts)]; hs = [int(f.size*1.05) for f in fonts]
    bw, bh = int(max(ws))+2*pad[0], sum(hs)+2*pad[1]; Wd, Hd = bw+40, bh+40
    L = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    wipe = E_OUT(prog(t, st, 5)); x1 = 20+int(bw*wipe)
    if x1 > 22:
        M = Image.new('L', (Wd, Hd), 0); ImageDraw.Draw(M).rounded_rectangle([20, 20, 20+bw, 20+bh], radius, fill=255)
        cut = Image.new('L', (Wd, Hd), 0); ImageDraw.Draw(cut).rectangle([0, 0, x1, Hd], fill=255)
        B = Image.new('RGBA', (Wd, Hd), box+(255,)); B.putalpha(Image.fromarray(np.minimum(np.array(M), np.array(cut))))
        L.alpha_composite(B)
        per = 2*(bw+bh); k = 0.0                                     # dashed white outline, 8 px outside the box
        pts = [(12, 12), (28+bw, 12), (28+bw, 28+bh), (12, 28+bh), (12, 12)]
        for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
            n = math.hypot(bx-ax, by-ay); s = 0.0
            while s < n:
                e = min(n, s+dash[0]); p0 = (ax+(bx-ax)*s/n, ay+(by-ay)*s/n); p1 = (ax+(bx-ax)*e/n, ay+(by-ay)*e/n)
                if min(p0[0], p1[0]) < x1: dl.line([p0, p1], fill=(255, 255, 255, 230), width=4)
                s += dash[0]+dash[1]
    nch = int(max(0, (t-st-5*F)/F)*cps); y = 20+pad[1]
    for s, f, h in zip(lines, fonts, hs):
        if nch > 0:
            sub = s[:nch]; dl.text((22+pad[0], y+3), sub, font=f, fill=(60, 40, 0, 140)); dl.text((20+pad[0], y), sub, font=f, fill=(255, 255, 255, 255))
        nch -= len(s); y += h
    return L

# ---------------- boards and props
def sunburst(t, st, rays=6, col=(220, 176, 2), bg=(6, 6, 6), disc=230, cx=W/2, cy=H/2):
    f = (t-st)/F; ang = 4*f-1.5*f*f/40 if f < 40 else 100+(f-40)           # 4 deg/f easing down to 1 deg/f over 40 f
    a = np.zeros((H, W, 3), np.uint8); a[...] = bg
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); th = (np.degrees(np.arctan2(yy-cy, xx-cx))+ang) % (360/rays)
    m = th < (360/rays)*0.42; a[m] = col
    cv2.circle(a, (int(cx), int(cy)), disc, col, -1, cv2.LINE_AA)
    return a

def clock_face(r, t, st, face=(222, 180, 20), ink=(60, 50, 20), font=None, speed=14):
    """RGBA clock; strobes in (on f0, off f1-2, on f3, off f4-8, on f9..) and the minute hand turns speed deg/f"""
    f = int((t-st)/F)
    if f < 0 or f in (1, 2, 4, 5, 6, 7, 8): return None
    S = 2*r+20; L = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = S/2
    d.ellipse([10, 10, S-10, S-10], fill=face+(255,), outline=(70, 60, 30, 255), width=max(4, r//25))
    for h in range(1, 13):
        a = math.radians(h*30-90)
        if font: d.text((c+0.8*r*math.cos(a), c+0.8*r*math.sin(a)), str(h), font=font, fill=ink+(255,), anchor='mm')
    mn = math.radians(f*speed-90); hr = math.radians(f*speed/12+60-90)
    d.line([(c, c), (c+0.85*r*math.cos(mn), c+0.85*r*math.sin(mn))], fill=ink+(255,), width=max(3, r//40))
    d.line([(c, c), (c+0.5*r*math.cos(hr), c+0.5*r*math.sin(hr))], fill=ink+(255,), width=max(5, r//28))
    return L

def card_fan(card, n, t, st, pivot=(0, H), spread=120, frames=20, stagger=1, sway=2.0, base=-10):
    """n copies of an RGBA card pivoting on its bottom-left corner at `pivot`, fanning 0->spread deg"""
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); f = (t-st)/F
    for i in range(n):
        q = E_OUT(clamp((f-i*stagger)/frames)); ang = base-spread*q*i/max(1, n-1)+sway*math.sin(f/9+i*.3)*q
        C = Image.new('RGBA', (card.width*2, card.height*2), (0, 0, 0, 0)); C.alpha_composite(card, (card.width, 0))
        C = C.rotate(ang, resample=Image.BICUBIC, center=(card.width, card.height))
        out.alpha_composite(C, (int(pivot[0]-card.width), int(pivot[1]-card.height)))
    return out

def dashed_path(d, pts, seg, upto, col, w=6, dash=22, gap=14, phase=0.0):
    """pts (N,2) float32 path, seg its cumulative length; draws dashes up to `upto` px (draw on a blurred twin for glow)"""
    k = phase
    while k < upto:
        a, b = k, min(k+dash, upto)
        if b > a+1:
            i0, i1 = np.searchsorted(seg, [a, b]); sub = pts[i0:max(i1, i0+2)]
            d.line([tuple(p) for p in sub], fill=col, width=w, joint='curve')
            for e in (sub[0], sub[-1]): d.ellipse([e[0]-w/2, e[1]-w/2, e[0]+w/2, e[1]+w/2], fill=col)
        k += dash+gap

def l_curve(p0, p3, n=400):
    """L-shaped connector (down then right, like the reference) as a cubic: returns pts, seg"""
    c = (p0[0], p3[1]); P = [np.array(p, np.float32) for p in (p0, (p0[0], p0[1]+(c[1]-p0[1])*0.9), (c[0]+(p3[0]-c[0])*0.1, c[1]), p3)]
    u = np.linspace(0, 1, n)[:, None]; pts = (1-u)**3*P[0]+3*(1-u)**2*u*P[1]+3*(1-u)*u**2*P[2]+u**3*P[3]
    return pts.astype(np.float32), np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'board_fx_test.jpg'
    fb = os.environ.get('FONT', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
    fl = os.environ.get('LIGHT', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
    big, mid, small = ImageFont.truetype(fb, 200), ImageFont.truetype(fb, 64), ImageFont.truetype(fl, 44)
    tiles = []
    def tile(a): tiles.append(Image.fromarray(a).resize((270, 480)))
    # 1 digit drop mid-way
    im = Image.new('RGBA', (W, H), (107, 24, 15, 255)); paste_c(im, digit_drop("2008", big, 0.20, 0.0), W/2, 500); tile(np.array(im.convert('RGB')))
    # 2 highlight label typing
    im = Image.new('RGBA', (W, H), (40, 20, 18, 255)); paste_c(im, highlight_label(["not because", "it wasn't enough"], [mid, small], 0.6, 0.0), W/2, 1400); tile(np.array(im.convert('RGB')))
    # 3 scramble neon + typewriter + dashed connector
    im = Image.new('RGBA', (W, H), (12, 14, 12, 255)); paste_c(im, scramble_reveal("EDITORS", big, 0.22, 0.0), W/2, 600)
    paste_c(im, typewriter([("Visit", 0.0), ("now", 0.1), ("and", 0.2)], small, 0.25), 760, 1300)
    G = Image.new('RGBA', (W, H), (0, 0, 0, 0)); pts, seg = l_curve((300, 900), (640, 1300)); dashed_path(ImageDraw.Draw(G), pts, seg, seg[-1], (182, 230, 26, 255))
    im.alpha_composite(G.filter(ImageFilter.GaussianBlur(6))); im.alpha_composite(G); tile(np.array(im.convert('RGB')))
    # 4 marquee ghost rows
    im = Image.new('RGBA', (W, H), (8, 8, 8, 255)); m = marquee("NOBODY SAYS", big, 0.4); im.alpha_composite(m, (0, 60)); im.alpha_composite(m, (0, H-m.height-60)); tile(np.array(im.convert('RGB')))
    # 5 sunburst + clock
    a = sunburst(0.5, 0.0); im = Image.fromarray(a).convert('RGBA'); c = clock_face(220, 0.5, 0.0, font=small)
    if c: paste_c(im, c, W/2, H/2)
    tile(np.array(im.convert('RGB')))
    # 6 transitions: whip-rotate, pixel glitch, invert, white flash on the sunburst frame
    for fx in (lambda x: whip_rotate(x, 0.9), lambda x: pixel_glitch(x, 0.6), invert_flash, lambda x: white_flash(x, 0.8)): tile(fx(a))
    S = Image.new('RGB', (280*len(tiles), 480), 'white')
    for k, T in enumerate(tiles): S.paste(T, (k*280, 0))
    S.save(out, quality=88); print('wrote', out)
