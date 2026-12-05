# Split S1/S8 into the two plates Remotion needs around the yellow light:
# under = raw footage + layer A + speaker cut-out (what the light washes over); top = layer B without the wash (glow blocks, cursor, caption)
import json, sys, os
from PIL import Image
W, P = sys.argv[1], sys.argv[2]; B = f'{W}/build'; FPS = 30
TL = {s: (a, b) for s, a, b in json.load(open(f'{W}/tools/timeline.json'))}
for s in (1, 8):
    a, b = TL[s]; d = f'{B}/Lnw/S{s}'; m = json.load(open(f'{d}/meta.json'))
    o = f'{P}/S{s}'; os.makedirs(o, exist_ok=True)
    f0, f1 = round(a * FPS), round(b * FPS)
    for f in range(f0, f1):
        k = min(f - f0, m['lastAnim'])
        raw = Image.open(f'{B}/raw/{f:04d}.png').convert('RGBA')
        img = Image.alpha_composite(raw, Image.open(f'{d}/A_{k:03d}.png').convert('RGBA'))
        cut = raw.copy(); cut.putalpha(Image.open(f'{B}/mask/{f:04d}.png')); img = Image.alpha_composite(img, cut)
        img.convert('RGB').save(f'{o}/under_{f-f0:03d}.jpg', quality=94)
        Image.open(f'{d}/B_{k:03d}.png').save(f'{o}/top_{f-f0:03d}.png')
    print('S', s, f1 - f0)
