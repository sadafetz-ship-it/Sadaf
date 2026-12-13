"""Caption system taken from the user's text-animation reference video (hb_1797166370606.mp4):
  RUNNING  1-3 words, Inter Bold, centred at ~60 % height, hard swap on each phrase onset, no animation.
  LOCKUP   key lines rebuilt as a collage of bold sans + small sans + Great Vibes script, left-aligned block.
           Each word fades in on its spoken onset: starts 2 f early, ghost grey -> solid over the first 3 f,
           opacity 0->1 + blur 8->0 px over 5 f (script 6 f, hero 7 f with blur 14->0 and scale 104->100 %).
           The block holds, then hard-cuts away (a riser whoosh leads into that cut in the mix).
Colours keep the edit's style system: hero (big bold) words carry the white->pale-amber gradient on footage,
ink->deep-amber on paper; everything else is white on footage, ink on paper."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from sb_lib import W, H, INK, DEEP, PALE, ttf, BOLD, XB

SCRIPT = ttf('great-vibes-latin-400-normal')
SIZES = {'s': 48, 'm': 72, 'b': 150, 'c': 118}
FONT = {'s': BOLD, 'm': BOLD, 'b': XB, 'c': SCRIPT}
GHOST_DARK = (165, 165, 165); GHOST_LIGHT = (178, 172, 164)
F = 1 / 30

def _bez(p1x, p1y, p2x, p2y, n=2048):
    u = np.linspace(0, 1, n); bx = 3*(1-u)**2*u*p1x + 3*(1-u)*u**2*p2x + u**3; by = 3*(1-u)**2*u*p1y + 3*(1-u)*u**2*p2y + u**3
    return lambda x: float(np.interp(min(1, max(0, x)), bx, by))
E_OUT = _bez(.16, 1, .3, 1)

def _blur_rgba(l, sig):
    if sig < 0.3: return l
    a = np.array(l).astype(np.float32); al = a[..., 3:4] / 255
    import cv2
    pm = cv2.GaussianBlur(np.concatenate([a[..., :3]*al, a[..., 3:4]], -1), (0, 0), sig)
    out = np.concatenate([np.clip(pm[..., :3] / np.maximum(pm[..., 3:4] / 255, 1e-3), 0, 255), pm[..., 3:4]], -1)
    return Image.fromarray(out.astype(np.uint8), 'RGBA')
def _fade(l, a):
    if a >= 0.999: return l
    l = l.copy(); al = np.array(l.split()[3]).astype(np.float32) * a; l.putalpha(Image.fromarray(al.astype(np.uint8))); return l

class Word:
    """one word as a pre-rendered layer (solid + ghost), placed at (x, baseline)"""
    def __init__(s, text, style, x, base, light, t, k=1.0):
        s.style, s.t = style, t
        f = ImageFont.truetype(FONT[style], int(SIZES[style]*k))
        x0, y0, x1, y1 = f.getbbox(text, anchor='ls')
        pad = 40 if style in 'bc' else 26
        w, h = int(x1 - x0) + 2*pad, int(y1 - y0) + 2*pad
        s.pos = (int(x + x0 - pad), int(base + y0 - pad))
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).text((pad - x0, pad - y0), text, font=f, fill=255, anchor='ls')
        if style == 'b':
            g = np.clip((np.arange(w) - pad) / max(1, w - 2*pad), 0, 1)[None, :, None] ** 1.2
            c0, c1 = (np.array(INK), np.array(DEEP)) if light else (np.array([255, 255, 255]), np.array(PALE))
            col = np.broadcast_to((1 - g)*c0 + g*c1, (h, w, 3)).astype(np.uint8)
        else:
            col = np.broadcast_to(np.array(INK if light else (255, 255, 255), np.uint8), (h, w, 3))
        solid = Image.fromarray(np.ascontiguousarray(col)).convert('RGBA'); solid.putalpha(m)
        L = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        if not light:
            sh = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sh.putalpha(m.point(lambda v: v * 120 // 255))
            L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
        L.alpha_composite(solid); s.solid = L
        gh = Image.new('RGBA', (w, h), (GHOST_LIGHT if light else GHOST_DARK) + (255,)); gh.putalpha(m); s.ghost = gh
        s.w = f.getlength(text)
    def draw(s, im, t):
        if s.t is None: return
        st = s.t - 2*F
        if t < st: return
        n = {'s': 5, 'm': 5, 'c': 6, 'b': 7}[s.style]; bl = 14 if s.style == 'b' else 8
        p = E_OUT((t - st) / (n*F))
        lay = s.ghost if (t - st) < 3*F else s.solid
        if p < 0.999:
            lay = _blur_rgba(lay, bl*(1 - p))
            if s.style == 'b':
                k = 1.04 - 0.04*p; nw, nh = int(lay.width*k), int(lay.height*k)
                lay2 = lay.resize((nw, nh), Image.LANCZOS); x, y = s.pos[0] - (nw - lay.width)//2, s.pos[1] - (nh - lay.height)//2
                im.alpha_composite(_fade(lay2, p), (max(0, x), max(0, y))); return
            lay = _fade(lay, p)
        im.alpha_composite(lay, (max(0, s.pos[0]), max(0, s.pos[1])))

class Lockup:
    """spec: lines separated by ' / '; tokens 'style:text' separated by ' + '; a stacked pair of small lines is
    's2:top|bottom'. times: list of spoken onsets, one per word in reading order. The block is centred and
    scaled down to fit the frame width."""
    def __init__(s, spec, times, y, light=False, x_margin=70):
        s.lines = [[tok.split(':', 1) for tok in ln.split(' + ')] for ln in spec.split(' / ')]
        flat, maxw = s._layout(1.0, y)
        k = min(1.0, (W - 2*x_margin) / maxw)
        if k < 1.0: flat, maxw = s._layout(k, y)
        x0 = (W - maxw) / 2; ti = iter(times)
        s.words = [Word(wd, st, x0 + x, b, light, next(ti, None), k) for (x, b, st, wd) in flat]
    def _layout(s, k, y):
        def fnt(st): return ImageFont.truetype(FONT[st], int(SIZES[st]*k))
        def asc(st): return -fnt(st).getbbox('Hd', anchor='ls')[1]
        flat = []; base = y; maxw = 0
        for li, ln in enumerate(s.lines):
            hts = [(asc('s')*2.3 if st == 's2' else asc(st)) for st, _ in ln]
            base += max(hts) * (1.0 if li == 0 else 0.98) + (0 if li == 0 else 10*k)
            x = 0
            for st, txt in ln:
                if st == 's2':
                    top, bot = txt.split('|'); fs = fnt('s')
                    flat.append((x, base - asc('s')*1.3, 's', top)); flat.append((x, base, 's', bot))
                    x += max(fs.getlength(top), fs.getlength(bot)) + 18*k
                else:
                    f = fnt(st)
                    for wd in txt.split(' '):
                        dy = SIZES['c']*k*0.08 if st == 'c' else 0
                        flat.append((x, base + dy, st, wd)); x += f.getlength(wd + ' ') - (6*k if st == 'c' else 0)
                    x += 8*k
            maxw = max(maxw, x)
        return flat, maxw
    def draw(s, im, t):
        for w in s.words: w.draw(im, t)

class Running:
    def __init__(s, text, light=False, y=1160, size=66):
        f = ImageFont.truetype(BOLD, size); w = f.getlength(text)
        L = Image.new('RGBA', (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        if not light:
            sh = Image.new('RGBA', (W, 260), (0, 0, 0, 0)); ImageDraw.Draw(sh).text(((W - w)/2, 130), text, font=f, fill=(0, 0, 0, 150), anchor='ls')
            L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
        d.text(((W - w)/2, 130), text, font=f, fill=(INK + (255,)) if light else (255, 255, 255, 255), anchor='ls')
        s.L = L; s.y = y - 130
    def draw(s, im, t): im.alpha_composite(s.L, (0, s.y))
