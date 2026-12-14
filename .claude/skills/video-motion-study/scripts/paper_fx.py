"""Paper / prop / screen effects for Python-rendered vertical edits (PIL + numpy + OpenCV).
Built and approved in the ADHD-sensitivity edit (Dec 2026). See references/paper_and_props.md for when to use each.

  paper_note(...)      thin paper sticky note: fibres, wrinkles, tape, curled corner, thin close shadow ("paper, not cards")
  paste_stick(...)     a note STICKS ON: comes in from the camera side, taped top edge touches down, bottom flaps flat
  paste_curl(...)      page turn-over from the TOP-LEFT corner: sheet lands face-down, the corner peels back diagonally
  paste_flip(...)      sheet flips about its vertical axis (perspective), lands and sways
  bar_value(...)       two-bar see-saw keys (one rises while the other drops, % counts with it)
  crt_screen(...)      words written on a CRT screen: power-on line, glow, RGB fringe, scanlines, flicker, person in front
  halo_grade(...)      "halo over the crowd" B&W grade: spotlight backdrop, saturated yellow halo, crushed crowd, glitch streaks
  film(...)            light film finish (warm, grain, halation, fringe; no vignette by default)

Run `python3 paper_fx.py out.jpg` for a self-test sheet (needs a TTF; pass FONT=/path/to/font.ttf).
Every animation helper takes t (seconds) and st (start, seconds) at FPS=30."""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

FPS = 30; F = 1 / FPS

# ---------------- easing
def clamp(x): return max(0.0, min(1.0, x))
def _bez(p1x, p1y, p2x, p2y, n=2048):
    u = np.linspace(0, 1, n); bx = 3*(1-u)**2*u*p1x + 3*(1-u)*u**2*p2x + u**3; by = 3*(1-u)**2*u*p1y + 3*(1-u)*u**2*p2y + u**3
    return lambda x: float(np.interp(clamp(x), bx, by))
E_OUT = _bez(.16, 1, .3, 1)                       # house entrance ease
def eio(x): x = clamp(x); return 4*x**3 if x < .5 else 1-(-2*x+2)**3/2
def back_out(x, k=1.9): x = clamp(x)-1; return 1+(k+1)*x**3+k*x**2

# ---------------- compositing
def paste_c(im, L, cx, cy, s=1.0, a=1.0):
    """alpha-composite RGBA layer L centred at (cx,cy), scale s, opacity a"""
    if a <= 0.003 or s <= 0.01: return
    if abs(s-1) > 1e-3: L = L.resize((max(1, int(L.width*s)), max(1, int(L.height*s))), Image.LANCZOS)
    if a < 0.999: L = L.copy(); L.putalpha(L.getchannel('A').point(lambda v: int(v*a)))
    x, y = int(round(cx-L.width/2)), int(round(cy-L.height/2))
    box = (max(0, x), max(0, y)); crop = (box[0]-x, box[1]-y, min(L.width, im.width-x), min(L.height, im.height-y))
    if crop[2] > crop[0] and crop[3] > crop[1]: im.alpha_composite(L.crop(crop), box)

def text_mask(lines, font_path, size, tracking=0.0, leading=0.92):
    f = ImageFont.truetype(font_path, size); d = ImageDraw.Draw(Image.new('L', (1, 1)))
    lw = lambda s: sum(d.textlength(c, font=f)+tracking*size for c in s)-tracking*size
    ws = [lw(s) for s in lines]; Wm = int(max(ws))+40; asc, desc = f.getmetrics(); lh = int(size*leading)
    Hm = lh*(len(lines)-1)+asc+desc+40; m = Image.new('L', (Wm, Hm), 0); dr = ImageDraw.Draw(m)
    for i, (s, w) in enumerate(zip(lines, ws)):
        x = 20+(Wm-40-w)/2; y = 20+i*lh
        for c in s: dr.text((x, y), c, font=f, fill=255); x += d.textlength(c, font=f)+tracking*size
    bb = m.getbbox(); return m.crop((bb[0]-6, 0, bb[2]+6, Hm))      # full height: words share a baseline

# ---------------- paper sticky note ("paper vibes, not cards")
def paper_note(lines, col, font_path, size=(240, 220), rot=0.0, fs=60, seed=0, curl=True, tape=True, ink=(30, 30, 36)):
    """Muted paper colour; fibre noise + faint low-frequency wrinkle shading; light falloff top->bottom; slightly uneven cut
    edges; bottom-right corner lifted (underside lighter toward the tip, darker shadow under it); translucent tape strip with
    zig-zag ends across the top edge; thin close shadow (2,4 px / blur 3) + soft wide one (6,12 / blur 12). Handwriting ink."""
    w, h = size; M = 40; Wd, Hd = w+2*M, h+2*M; rng = np.random.default_rng(seed)
    p = np.zeros((h, w, 3), np.float32); p[...] = col
    wr = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 14); wr /= np.abs(wr).max()+1e-6
    p *= (1+0.05*wr)[..., None]
    p *= np.linspace(1.04, 0.93, h)[:, None, None]*np.linspace(0.98, 1.02, w)[None, :, None]
    p += rng.normal(0, 3.2, (h, w))[..., None]+cv2.GaussianBlur(rng.normal(0, 6, (h, w)).astype(np.float32), (0, 0), 0.8)[..., None]
    a = np.ones((h, w), np.float32); X, Y = np.meshgrid(np.arange(w), np.arange(h))
    ey = np.clip(rng.normal(0, .6, h).cumsum()*.2, -1.5, 1.5); ex = np.clip(rng.normal(0, .6, w).cumsum()*.2, -1.5, 1.5)
    a[(X < 1) | (X > w-2+ey[:, None])] = 0; a[Y > h-2+ex[None, :]] = 0
    c = int(min(w, h)*0.26)
    if curl:
        d_ = (X-(w-c))+(Y-(h-c)); a[d_ > c] = 0; under = (d_ > c*.35) & (d_ <= c)
        g = np.clip((d_-c*.35)/(c*.65), 0, 1); p[under] = p[under]*(0.86+0.22*g[under])[..., None]
    P = Image.fromarray(np.concatenate([np.clip(p, 0, 255), a[..., None]*255], -1).astype(np.uint8), 'RGBA')
    m = text_mask(lines, font_path, fs); inkL = Image.new('RGBA', m.size, (0, 0, 0, 0)); inkL.paste(ink+(228,), (0, 0), m)
    P.alpha_composite(inkL, ((w-m.width)//2, (h-m.height)//2+6))
    L = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
    sa = Image.new('L', (Wd, Hd), 0); sa.paste(P.getchannel('A'), (M+2, M+4)); sh1 = sa.filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v*.32))
    sb = Image.new('L', (Wd, Hd), 0); sb.paste(P.getchannel('A'), (M+6, M+12)); sh2 = sb.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v*.20))
    if curl:
        cc = Image.new('L', (Wd, Hd), 0); ImageDraw.Draw(cc).polygon([(M+w-c+4, M+h+6), (M+w+6, M+h-c+4), (M+w+10, M+h+10)], fill=150)
        sh2 = ImageChops.lighter(sh2, cc.filter(ImageFilter.GaussianBlur(8)))
    S = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0)); S.paste(Image.new('RGBA', (Wd, Hd), (0, 0, 0, 255)), (0, 0), ImageChops.lighter(sh1, sh2))
    L.alpha_composite(S); L.alpha_composite(P, (M, M))
    if tape:
        tw, th = int(w*.34), 34; T = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
        poly = [(0, 0), (tw, 0)]+[(tw-(4 if k % 2 else 0), k*th/6) for k in range(7)]+[((4 if k % 2 else 0), th-k*th/6) for k in range(7)]
        ImageDraw.Draw(T).polygon(poly, fill=(238, 236, 228, 165))
        ta = np.array(T).astype(np.float32); ta[..., :3] += rng.normal(0, 4, ta.shape[:2])[..., None]; ta[:5, :, :3] += 14
        T = Image.fromarray(np.clip(ta, 0, 255).astype(np.uint8), 'RGBA').rotate(float(rng.uniform(-6, 6)), resample=Image.BICUBIC, expand=True)
        L.alpha_composite(T, (M+w//2-T.width//2, M-T.height//2+2))
    return L.rotate(rot, resample=Image.BICUBIC, expand=True)

# ---------------- sticking a note on (NOT peeling it off a pad)
SAPP, SLAY = 7, 8          # approach frames, lay-down frames
def tilt_bottom(L, th):
    """perspective: the loose bottom edge tilted th degrees toward the camera, top edge fixed"""
    if abs(th) < 0.2: return L
    a = np.array(L); h, w = a.shape[:2]; r = math.radians(th); D = 2.6*max(w, h); k = D/(D-h*math.sin(r)); yb = h*math.cos(r)
    pad = int(w*abs(k-1)/2)+4; src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    dst = np.float32([[pad, 0], [pad+w, 0], [pad+w/2+w*k/2, yb], [pad+w/2-w*k/2, yb]])
    out = cv2.warpPerspective(a, cv2.getPerspectiveTransform(src, dst), (w+2*pad, h)).astype(np.float32)
    out[..., :3] *= 1.0+0.10*math.sin(r); return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')
def paste_stick(im, L, cx, cy, t, st, rot=0.0):
    """0-7 f: comes in from the camera side (130 %, 70 px high, bottom tilted 38 deg), floating shadow; 7 f: the taped top
    edge touches down (put THIS frame on the spoken word: st = word_time - 7 f); 7-15 f: bottom flaps flat (back-out, a 2 %
    press); idle: the loose bottom edge lifts ~3 deg now and then. Sound: ref2_g_drop with its 0.22 s peak on top-edge contact."""
    if t < st: return
    e = (t-st)/F; sc, dy, th, lift = 1.0, 0.0, 0.0, 0.0
    if e < SAPP: q = E_OUT(e/SAPP); sc = 1.30-0.30*q; dy = -70*(1-q); th = 38; lift = 1-q
    elif e < SAPP+SLAY: q = (e-SAPP)/SLAY; th = 38*(1-back_out(q, 1.4)); sc = 1-0.02*math.sin(math.pi*min(1, q*2))
    else: lt = (e-SAPP-SLAY)*F; th = 3*max(0, math.sin(2*math.pi*lt/2.2))**2
    Lw = tilt_bottom(L, max(th, -4))
    if lift > 0.01:
        sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); sh.putalpha(L.getchannel('A').point(lambda v: int(v*.18*lift)))
        sh = sh.filter(ImageFilter.GaussianBlur(10+20*lift))
        if rot: sh = sh.rotate(rot, resample=Image.BICUBIC, expand=True)
        paste_c(im, sh, cx+30*lift, cy+50*lift, 1.0+0.1*lift)
    if rot: Lw = Lw.rotate(rot, resample=Image.BICUBIC, expand=True)
    paste_c(im, Lw, cx, cy+dy, sc, clamp(e/1.5))     # the warp keeps the top edge in place, so no y offset

# ---------------- page turn-over from the top-left corner
CDROP, CURLF = 6, 28
def curl_layer(L, p, back):
    """p 0..1. Cover = plain back colour; fold line perpendicular to the (1,1) diagonal sweeps from the top-left corner.
    Flap = a strip (<= 42 % of the diagonal) mirrored across the fold, lifted toward camera (sin(pi p)), shaded darker at
    the fold, soft shadow growing with the lift; it rolls up tight into the far corner (width -> 1.3*(remaining)+25)."""
    a = np.array(L).astype(np.float32); h, w = a.shape[:2]; pad = int(0.55*max(w, h))
    A = np.zeros((h+2*pad, w+2*pad, 4), np.float32); A[pad:pad+h, pad:pad+w] = a
    m = A[..., 3] > 200; cov = A.copy(); cov[m, :3] = back
    if p <= 0: return Image.fromarray(np.clip(cov, 0, 255).astype(np.uint8), 'RGBA')
    if p >= 1: return Image.fromarray(np.clip(A, 0, 255).astype(np.uint8), 'RGBA')
    Y, X = np.mgrid[0:A.shape[0], 0:A.shape[1]].astype(np.float32); r2 = math.sqrt(2)
    proj = ((X-pad)+(Y-pad))/r2; mp = (w+h)/r2; s = p*mp; WF = min(s, 0.42*mp, 1.3*(mp-s)+25)
    rev = (proj < s)[..., None]; out = np.where(rev, A, cov)
    out[..., :3] *= (1-0.30*np.exp(-np.clip(s-proj, 0, None)/45)*rev[..., 0])[..., None]
    off = np.clip(proj-s, 0, None)*r2; lift = math.sin(math.pi*p)*0.10*np.clip(proj-s, 0, None)
    fl = cv2.remap(m.astype(np.float32), X-off+lift, Y-off+lift, cv2.INTER_LINEAR, borderValue=0)*(proj >= s)*(proj < s+WF)
    lo = 10+22*math.sin(math.pi*p)
    sh = cv2.GaussianBlur(cv2.warpAffine(fl, np.float32([[1, 0, lo], [0, 1, lo*1.5]]), fl.shape[::-1]), (0, 0), 10+10*math.sin(math.pi*p))*0.45*(1-fl)
    oa = out[..., 3:]/255; na = sh[..., None]+oa*(1-sh[..., None])
    out[..., :3] = np.where(na > 1e-4, out[..., :3]*oa*(1-sh[..., None])/np.maximum(na, 1e-4), 0); out[..., 3:] = na*255
    k = np.clip((proj-s)/max(20, WF), 0, 1); fc = np.array(back, np.float32)*1.06*(0.74+0.30*np.sqrt(k))[..., None]
    f3 = fl[..., None]; oa = out[..., 3:]/255; na = f3+oa*(1-f3)
    out[..., :3] = (fc*f3+out[..., :3]*oa*(1-f3))/np.maximum(na, 1e-4); out[..., 3:] = na*255
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')
def paste_curl(im, L, cx, cy, t, st, back, sway=True, rot=0.0):
    """lands face-down 6 f (107->100 %), peels 28 f (ease-in-out), then optional +-1.6 deg / 2.4 s sway.
    Sound: paper_slide.wav, 0.35 s peak on st+(6+14) f (the fold crossing the middle)."""
    if t < st: return
    e = (t-st)/F; sc, al, ang = 1.0, 1.0, 0.0
    if e < CDROP: q = E_OUT(e/CDROP); C = curl_layer(L, 0, back); sc, al = 1.07-0.07*q, clamp(e/2.5)
    elif e < CDROP+CURLF: C = curl_layer(L, eio((e-CDROP)/CURLF), back)
    else:
        C = L
        if sway: lt = (e-CDROP-CURLF)*F; ang = 1.6*math.sin(2*math.pi*lt/2.4)*min(1.0, lt/0.5)
    if abs(rot+ang) > 0.05: C = C.rotate(rot+ang, resample=Image.BICUBIC, expand=True)
    paste_c(im, C, cx, cy, sc, al)

# ---------------- flip about the vertical axis
FLIPF = 18
def paste_flip(im, L, cx, cy, t, st, back, sway=True):
    """18 f: lifted 115 %, 160 px high, twisted 14 deg; turns (ease-in-out) while it drops/untwists (ease-out). The back shows
    plain paper. Too fast (10 f) reads as 'no animation' to this user."""
    if t < st: return
    u = clamp((t-st)/(FLIPF*F))
    if u >= 1:
        ang = 0.0
        if sway: lt = t-st-FLIPF*F; ang = 1.6*math.sin(2*math.pi*lt/2.4)*min(1.0, lt/0.5)
        paste_c(im, L.rotate(ang, resample=Image.BICUBIC, expand=True) if abs(ang) > .05 else L, cx, cy); return
    p = eio(u); d = E_OUT(u); a = np.array(L).astype(np.float32); h, w = a.shape[:2]
    th_ = math.pi*(1-p); c, s_ = math.cos(th_), math.sin(th_)
    if abs(c) < 0.03: return
    D = 2.2*max(w, h); pad = int(0.3*max(w, h)); OW, OH = w+2*pad, h+2*pad; src = np.float32([[0, 0], [w, 0], [w, h], [0, h]]); dst = []
    for (x, y) in src: X = (x-w/2)*c; Z = (x-w/2)*s_; k = D/(D+Z); dst.append([OW/2+X*k, OH/2+(y-h/2)*k])
    if c < 0: b = np.zeros_like(a); b[..., :3] = back; b[..., 3] = (a[..., 3] > 200)*255.0; a = b
    a[..., :3] *= 0.62+0.38*abs(c)
    Lf = Image.fromarray(cv2.warpPerspective(np.clip(a, 0, 255).astype(np.uint8), cv2.getPerspectiveTransform(src, np.float32(dst)), (OW, OH)), 'RGBA')
    paste_c(im, Lf.rotate(14*(1-d), resample=Image.BICUBIC, expand=True), cx, cy-160*(1-d), 1.15-0.15*d)

# ---------------- two-bar see-saw chart
def bar_value(keys, f):
    """keys: [(start_frame, from, to, n_frames)]. n<20 uses the house ease-out (bars rising in, 14 f), >=20 ease-in-out (the
    see-saw swap, 30 f). Example (user-approved): Chores [(0,0,.70,14),(FS,.70,.18,30)], Drawing [(3,0,.30,14),(FS,.30,.95,30)],
    FS = 4 f before the key word. Tag text shows int(v*100) so the % counts during the move."""
    v = 0.0
    for f0, a, z, n in keys:
        if f >= f0: v = a+(z-a)*(E_OUT(clamp((f-f0)/n)) if n < 20 else eio(clamp((f-f0)/n)))
    return v

# ---------------- CRT screen text
def crt_screen(plate, rect, text_rgba, t, t_on, person=None):
    """plate: HxWx3 uint8 with a black CRT screen at rect=(x0,y0,x1,y1). text_rgba: full-frame RGBA layer with the words
    (already animated). Power-on: a bright line opens to full height in 6 f from t_on. Glow (blur 9 + 26), RGB fringe +-4 px,
    scanlines (every 4th row x0.72), mains flicker +-4 %. person: HxW matte (u2net) kept in front of the screen."""
    H, W = plate.shape[:2]; x0, y0, x1, y1 = rect
    sm = np.zeros((H, W), np.float32); sm[y0:y1, x0:x1] = 1; sm = cv2.GaussianBlur(sm, (0, 0), 3)
    if person is not None: sm *= 1-person
    sm = sm[..., None]; on = clamp((t-t_on)/(6*F))
    a = np.array(text_rgba).astype(np.float32); rgb = a[..., :3]*(a[..., 3:]/255)
    glow = cv2.GaussianBlur(rgb, (0, 0), 9)*0.9+cv2.GaussianBlur(rgb, (0, 0), 26)*0.5
    fr = rgb.copy(); fr[..., 0] = np.roll(rgb[..., 0], 4, 1); fr[..., 2] = np.roll(rgb[..., 2], -4, 1)
    scan = np.ones((H, 1, 1), np.float32); scan[::4] = 0.72; scan[1::4] = 0.9
    lum = (fr+glow)*scan*(0.96+0.04*math.sin(t*61.0))
    base = np.full_like(rgb, 10.0)+np.array([4, 10, 8], np.float32)*on
    yy = np.arange(H)[:, None, None].astype(np.float32); band = (np.abs(yy-(y0+y1)/2) <= (y1-y0)*on/2+1).astype(np.float32)
    if on < 1: lum = np.zeros_like(lum)+np.array([235, 240, 235], np.float32)*(1-on)**0.5*band
    scr = (base+lum)*band
    return np.clip(plate.astype(np.float32)*(1-sm)+np.clip(scr, 0, 255)*sm, 0, 255).astype(np.uint8)

# ---------------- halo-over-crowd grade
def _gray(a): g = a[..., 0]*.30+a[..., 1]*.59+a[..., 2]*.11; return np.repeat(g[..., None], 3, -1)
def halo_grade(bg, spk_rgba, crowd_rgba, centre, hk=1.0, t=0.0, halo_col=(255, 214, 64)):
    """User reference (halo behind a man over a crowd), matched by measured luminance: backdrop top ~156, sides ~143, near
    the halo ~186, corners ~105; crowd 16-30 mid, ~33-48 bottom. Layers: B&W backdrop x spotlight (bright behind the head,
    darker top/sides, floor falling into shadow) -> saturated yellow halo (solid core 120 px, 95 px edge, wide bloom) ->
    speaker B&W, contrast 1.18, tinted yellow where the halo falls -> crowd B&W contrast 1.28, darker toward the bottom ->
    heavier grain (sigma 7.5) -> 3 thin RGB glitch streaks across the shoulders, flickering (off 1 frame in 5)."""
    H, W = bg.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt((xx-centre[0])**2+(yy-centre[1])**2)
    spot = (0.98+0.42*np.exp(-(d/650)**2))*(1-0.30*np.clip(((np.abs(xx-W/2)/(W/2))**2+((H*.75-yy).clip(0)/(H*.75))**2)-0.55, 0, 1))
    spot *= 1-0.45*np.clip((yy-H*0.755)/(H*0.245), 0, 1)
    halo = np.clip(1.0-((d-120)/95).clip(0, None), 0, 1)**1.6; halo = (0.85*halo+0.35*np.exp(-(d/260)**2))[..., None]*hk
    out = ((_gray(bg.astype(np.float32))-140)*1.12+140)*spot[..., None]
    out = out*(1-halo)+np.array(halo_col, np.float32)*halo
    sp = np.array(spk_rgba).astype(np.float32); sa = sp[..., 3:]/255
    srgb = ((_gray(sp[..., :3])-120)*1.18+120)*1.05; ta = 0.55*halo; srgb = srgb*(1-ta)+srgb*np.array([1.18, 1.02, .55], np.float32)*ta
    out = out*(1-sa)+srgb*sa
    cr = np.array(crowd_rgba).astype(np.float32); ca = cr[..., 3:]/255
    shade = np.clip(1.0-0.62*((yy-H*.43)/(H*.57)).clip(0, 1)**0.7, 0, 1)[..., None]
    out = out*(1-ca)+np.clip(((_gray(cr[..., :3])-112)*1.28+112)*0.98*shade, 0, 255)*ca
    rng = np.random.default_rng(int(t*30)+900); out += rng.normal(0, 7.5, (H, W))[..., None]
    if int(t*30) % 5 != 3:
        for _ in range(3):
            y0 = int(rng.integers(int(H*.47), int(H*.65))); hh = int(rng.integers(2, 5)); x0 = int(rng.integers(0, W//2)); x1 = x0+int(rng.integers(250, 620))
            sl = out[y0:y0+hh, x0:x1].copy(); s = int(rng.integers(8, 22))
            out[y0:y0+hh, x0:x1, 0] = np.roll(sl[..., 0], s, 1)+40; out[y0:y0+hh, x0:x1, 2] = np.roll(sl[..., 2], -s, 1)+40
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------------- film finish
def film(a, t, warm=0.05, grain=6.0, halation=0.22, fringe=2, contrast=1.06, fade=8):
    """warm grade, moving grain, light halation, slight colour fringe. The user removed the vignette, so none here."""
    x = a.astype(np.float32); x = (x-128)*contrast+128; x = x*(1-fade/255)+fade
    x[..., 0] *= 1+warm; x[..., 2] *= 1-warm
    hi = np.clip(x.mean(-1, keepdims=True)-170, 0, None); x += cv2.GaussianBlur(hi*np.array([1, .45, .25], np.float32), (0, 0), 18)*halation
    if fringe: x[..., 0] = np.roll(x[..., 0], fringe, 1); x[..., 2] = np.roll(x[..., 2], -fringe, 1)
    x += np.random.default_rng(int(t*30)).normal(0, grain, x.shape[:2])[..., None]
    return np.clip(x, 0, 255).astype(np.uint8)

if __name__ == '__main__':                          # self-test sheet: stick-on, curl and a paper note
    font = os.environ.get('FONT') or next((p for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] if os.path.exists(p)), None)
    if not font: sys.exit('set FONT=/path/to/a.ttf')
    out = sys.argv[1] if len(sys.argv) > 1 else 'paper_fx_test.jpg'
    note = paper_note(['misleading'], (206, 204, 200), font, (300, 250), -3, 40, 7)
    tiles = []
    for f in [0, 4, 8, 11, 20]:
        im = Image.new('RGBA', (420, 420), (60, 50, 44, 255)); paste_stick(im, note, 210, 200, f*F, 0); tiles.append(im)
    for f in [3, 12, 20, 28, 40]:
        im = Image.new('RGBA', (420, 420), (60, 50, 44, 255)); paste_curl(im, note, 210, 200, f*F, 0, (232, 226, 212), sway=False); tiles.append(im)
    S = Image.new('RGB', (420*5, 840))
    for i, im in enumerate(tiles): S.paste(im.convert('RGB'), ((i % 5)*420, (i//5)*420))
    S.save(out, quality=88); print('wrote', out)
