"""Shot 11: turn the realistic study photo into a printed / collage graphic (less realistic, per user):
navy duotone + halftone background, flat ice lamp glow, high-contrast halftone student with a white sticker edge."""
import numpy as np, cv2, math
from PIL import Image

W, H = 1080, 1920
import sys
NAME = sys.argv[1] if len(sys.argv) > 1 else "s11_study"
SRC = f"/home/user/Sadaf/clip/assets/ai_images/{NAME}.png"
MAT = f"/tmp/claude-0/s/379116401015/scratchpad/work/mattes/{NAME}.png"
OUT = f"/home/user/Sadaf/clip/assets/ai_images/{NAME}_gfx.png"
PAL = {"s11_study": ((10, 18, 52), (46, 72, 140), (158, 198, 255), (190, 520)),     # education: navy / ice
       "p16_chess": ((8, 14, 40), (40, 62, 120), (158, 198, 255), (540, 700)),     # decision: navy / ice
       "s12_gang": ((30, 8, 12), (110, 30, 36), (255, 120, 126), (820, 260))}       # gang: deep red / coral
p = PAL[NAME]
NAVY = np.array(p[0], np.float32); MID = np.array(p[1], np.float32)
ICE = np.array(p[2], np.float32); CREAM = np.array([240, 236, 226], np.float32); GX, GY = p[3]

im = np.asarray(Image.open(SRC).convert("RGB").resize((W, H), Image.LANCZOS), np.float32)
m = np.asarray(Image.open(MAT).convert("L").resize((W, H)), np.float32) / 255
m = np.clip((m - 0.3) / 0.4, 0, 1)
lum = cv2.GaussianBlur(im @ np.array([0.299, 0.587, 0.114], np.float32), (0, 0), 1.2) / 255
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

def halftone(l, cell, ang):
    """classic rotated dot screen: dot radius grows with darkness"""
    c, s = math.cos(ang), math.sin(ang)
    u = (xx * c + yy * s) / cell; v = (-xx * s + yy * c) / cell
    du = u - np.floor(u) - 0.5; dv = v - np.floor(v) - 0.5
    d = np.sqrt(du * du + dv * dv) / 0.7071          # 0 at cell centre, 1 at corner
    ink = 1 - l
    return np.clip((np.sqrt(ink) - d) * 6 + 0.5, 0, 1)   # 1 = ink

# background: posterised navy duotone + coarse halftone
lb = np.clip((cv2.GaussianBlur(lum, (0, 0), 2.5 if NAME == "s11_study" else 7) - 0.04) / 0.5, 0, 1) ** 0.8 * 0.8
post = np.round(lb * 3) / 3
bg = NAVY * (1 - post[..., None]) + MID * post[..., None]
dots = halftone(np.clip(lb * 1.3, 0, 1), 9, math.radians(45))
bg = bg * (1 - 0.22 * dots[..., None])
# lamp + bright highlights -> flat ice / cream shapes with a soft flat glow disc behind the lamp
hi = cv2.GaussianBlur((cv2.GaussianBlur(lum, (0, 0), 4) > 0.6).astype(np.float32), (0, 0), 3) * (1 - m) * 0.8
glow = np.clip(1 - np.hypot(xx - GX, yy - GY) / 520, 0, 1)
glow = np.round(glow * 4) / 4 * 0.55
bg = bg * (1 - glow[..., None]) + ICE * 0.55 * glow[..., None] + bg * 0.45 * glow[..., None] * 0
bg = bg * (1 - hi[..., None]) + CREAM * hi[..., None]

# subject: high-contrast B&W, halftone shading, slight ice duotone
ls = np.clip((lum - 0.015) / 0.2, 0, 1) ** 0.65
ls = ls * ls * (3 - 2 * ls)
sd = halftone(ls, 4.5, math.radians(15))
tone = CREAM * ls[..., None] + np.array([14, 16, 30], np.float32) * (1 - ls[..., None])
subj = tone * 0.6 + (CREAM * (1 - sd[..., None]) + np.array([14, 16, 30], np.float32) * sd[..., None]) * 0.4
subj = subj * (1 - 0.18 * (1 - ls[..., None])) + ICE * 0.12 * ls[..., None]

# white sticker edge + drop shadow around the cut-out
mh = (m > 0.5).astype(np.uint8)
edge = cv2.dilate(mh, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))).astype(np.float32)
edge = cv2.GaussianBlur(edge, (0, 0), 1.2)
sh = cv2.GaussianBlur(np.roll(np.roll(edge, 18, 0), 12, 1), (0, 0), 14) * 0.6
out = bg * (1 - sh[..., None])
out = out * (1 - edge[..., None]) + CREAM * edge[..., None]
ms = cv2.GaussianBlur(mh.astype(np.float32), (0, 0), 1.0)
out = out * (1 - ms[..., None]) + subj * ms[..., None]

# paper fibre texture + light misregistration (print look)
r = np.random.default_rng(11)
fib = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.5) * 6 + r.normal(0, 3, (H, W)).astype(np.float32)
out = out + fib[..., None]
out[..., 2] = np.roll(out[..., 2], 3, 1)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT)
# matte for the layered rise-in = the sticker shape
Image.fromarray((np.maximum(edge, ms) * 255).astype(np.uint8)).save(MAT.replace(NAME, NAME + "_gfx"))
print("ok")
