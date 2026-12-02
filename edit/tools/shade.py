#!/usr/bin/env python3
"""Pick text colours from the objects in each shot (k-means on the background, speaker masked).
accent = the deepest saturated object shade, light = the brightest object highlight."""
import sys, json, colorsys, numpy as np
from PIL import Image
W = sys.argv[1]
JOBS = {  # beat → (background image, speaker cut-out to mask or None)
 'V7_F8':  (f'{W}/web/console_wide.jpg', None),
 'V7_F5':  (f'{W}/stills/F5.png', f'{W}/stills/F5_cut.png'),
 'V7_F11': (f'{W}/stills/F11.png', f'{W}/stills/F11_cut.png'),
 'V7_F12': (f'{W}/stills/F12.png', f'{W}/stills/F12_cut.png'),
}
out = {}
for k, (img, cut) in JOBS.items():
    im = Image.open(img).convert('RGB').resize((270, 480) if cut else (320, 240))
    a = np.asarray(im).reshape(-1, 3).astype(float)
    if cut:
        m = np.asarray(Image.open(cut).resize((270, 480)))[..., 3].reshape(-1)
        a = a[m < 40]
    rng = np.random.default_rng(1); C = a[rng.choice(len(a), 8, replace=False)]
    for _ in range(25):
        l = ((a[:, None] - C[None]) ** 2).sum(-1).argmin(1)
        C = np.array([a[l == i].mean(0) if (l == i).any() else C[i] for i in range(8)])
    hsv = [colorsys.rgb_to_hsv(*(c / 255)) for c in C]
    cnt = np.bincount(l, minlength=8)
    # accent: saturated, mid-dark object shade (like the reference's maroon shutters)
    acc = max(range(8), key=lambda i: (hsv[i][1] * (1 - abs(hsv[i][2] - .45))) * (cnt[i] > 20))
    lit = max(range(8), key=lambda i: hsv[i][2] * (1.2 - hsv[i][1]) * (cnt[i] > 20))
    def fix(c, v_lo, v_hi, s_min=0):
        h, s, v = colorsys.rgb_to_hsv(*(c / 255)); v = min(max(v, v_lo), v_hi); s = max(s, s_min)
        return '#%02X%02X%02X' % tuple(int(x * 255) for x in colorsys.hsv_to_rgb(h, s, v))
    out[k] = dict(accent=fix(C[acc], .45, .72, .55), light=fix(C[lit], .88, .98), raw_accent='#%02X%02X%02X' % tuple(C[acc].astype(int)), raw_light='#%02X%02X%02X' % tuple(C[lit].astype(int)))
    print(k, out[k])
json.dump(out, open(f'{W}/tools/shades.json', 'w'), indent=1)
