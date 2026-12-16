#!/usr/bin/env python3
"""Per-clip palette and texture measurements, plus swatch and texture sheets.

Usage: python3 texture_palette.py MEASURE_DIR LABELS.json VIDEO_DIR OUT_DIR [SYNC.json]

Per scene (middle frame, 1080-wide basis):
  vignette   = mean luma of the 4 corner patches / centre patch (HEAD scenes; <0.8 = visible vignette)
  dot_grid   = periodic fine pattern found by FFT of the high-passed frame: spacing in px, strength
  gradient   = luma range of a heavily blurred frame (soft light falloff / window gobo) and its direction
  grain      = from measure_scenes (noise std in flat areas)
Per clip:
  palette    = weighted Lab k-means over all scene palettes, split into the A-roll world and the graphics world
  hero colours (if SYNC.json from caption_sync.py is given)
"""
import json, sys, os, glob
import cv2, numpy as np

md, lp, vd, od = sys.argv[1:5]
sync = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else None
os.makedirs(od, exist_ok=True)
L = json.load(open(lp))


def hex2lab(h):
    bgr = np.uint8([[[int(h[5:7], 16), int(h[3:5], 16), int(h[1:3], 16)]]])
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)[0, 0].astype(np.float32)


def lab2hex(l):
    b, g, r = cv2.cvtColor(np.uint8([[l]]), cv2.COLOR_LAB2BGR)[0, 0]
    return '#%02X%02X%02X' % (r, g, b)


def pool(items, k=6):
    if not items: return []
    X = np.array([hex2lab(h) for h, _ in items]); w = np.array([w for _, w in items])
    X = np.repeat(X, np.maximum(1, (w / w.sum() * 400).astype(int)), axis=0)
    k = min(k, len(np.unique(X, axis=0)))
    _, lbl, cen = cv2.kmeans(X, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, .5), 4, cv2.KMEANS_PP_CENTERS)
    cnt = np.bincount(lbl.ravel(), minlength=k) / len(lbl)
    o = np.argsort(-cnt)
    return [{'hex': lab2hex(cen[i]), 'share': round(float(cnt[i]), 3)} for i in o]


def dot_grid(g):
    h, w = g.shape
    hp = g.astype(np.float32) - cv2.GaussianBlur(g, (0, 0), 3).astype(np.float32)
    win = np.outer(np.hanning(h), np.hanning(w))
    F = np.abs(np.fft.fftshift(np.fft.fft2(hp * win)))
    cy, cx = h // 2, w // 2
    yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((yy - cy) / h, (xx - cx) / w)  # cycles per px
    band = (r > 1 / 45) & (r < 1 / 5)
    vals = F[band]; peak = vals.max(); med = np.median(vals)
    iy, ix = np.unravel_index(np.argmax(np.where(band, F, 0)), F.shape)
    period = 1 / max(1e-6, np.hypot((iy - cy) / h, (ix - cx) / w))
    return round(float(peak / med), 1), round(float(period), 1)


def vignette(g):
    h, w = g.shape; p = int(min(h, w) * 0.12)
    corners = [g[:p, :p], g[:p, -p:], g[-p:, :p], g[-p:, -p:]]
    c = g[h // 2 - p:h // 2 + p, w // 2 - p:w // 2 + p]
    return round(float(np.mean([x.mean() for x in corners]) / max(1, c.mean())), 2), \
        round(float(np.mean([g[:p].mean(), g[-p:].mean()][1:]) / max(1, c.mean())), 2)


res = {}; tiles = []
for stem, labels in L.items():
    d = json.load(open(os.path.join(md, stem + '.json')))
    cap = cv2.VideoCapture(os.path.join(vd, stem + '.mp4'))
    head, gfx, scenes = [], [], []
    for s, lab in zip(d['scenes'], labels):
        for p in s['palette']:
            (head if lab.startswith('HEAD') else gfx).append((p['hex'], p['share'] * s['dur_s']))
        if lab in ('END', 'FLASH', 'BLACKOUT', 'MORPH'): continue
        cap.set(cv2.CAP_PROP_POS_FRAMES, (s['start_f'] + s['end_f']) // 2); ok, fr = cap.read()
        if not ok: continue
        fr = cv2.resize(fr, (540, int(fr.shape[0] * 540 / fr.shape[1])))
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        ratio, period = dot_grid(g)
        v, bottom = vignette(g)
        bl = cv2.GaussianBlur(g, (0, 0), 40).astype(np.float32)
        gy, gx = np.gradient(bl)
        ang = float(np.degrees(np.arctan2(gy.mean(), gx.mean())))
        sc = {'i': s['i'], 'type': lab, 'vignette_corner_ratio': v, 'bottom_ratio': bottom,
              'dot_grid_strength': ratio, 'dot_grid_period_px1080': round(period * 2, 1),
              'soft_light_range': round(float(bl.max() - bl.min()), 1), 'light_dir_deg': round(ang),
              'grain': s['grain'], 'luma': s['luma'], 'sat': s['sat']}
        scenes.append(sc)
        if ratio > 9 and not lab.startswith('HEAD'):
            tiles.append((stem[:3], s['i'], 'dot grid %.0fpx' % (period * 2), fr))
    hv = [x for x in scenes if x['type'].startswith('HEAD')]
    gv = [x for x in scenes if not x['type'].startswith('HEAD')]
    res[stem] = {'aroll_palette': pool(head), 'graphics_palette': pool(gfx),
                 'aroll_vignette_med': float(np.median([x['vignette_corner_ratio'] for x in hv])) if hv else None,
                 'graphics_vignette_med': float(np.median([x['vignette_corner_ratio'] for x in gv])) if gv else None,
                 'grain_med': float(np.median([x['grain'] for x in scenes if x['grain'] is not None])),
                 'dot_grid_scenes': [(x['i'], x['type'], x['dot_grid_period_px1080']) for x in gv if x['dot_grid_strength'] > 9],
                 'soft_light_graphics_med': float(np.median([x['soft_light_range'] for x in gv])) if gv else None,
                 'scenes': scenes}
    if sync:
        c = next((c for c in sync['clips'] if os.path.basename(c['video']).startswith(stem[:3])), None)
        if c: res[stem]['hero_colours'] = c['hero_colours']
json.dump(res, open(os.path.join(od, 'palette_texture.json'), 'w'), indent=1)

# swatch sheet: one row per clip -> A-roll palette | graphics palette | hero colours
rowh, sw = 70, 60
img = np.full((rowh * len(res) + 40, 1320, 3), 250, np.uint8)
for x_, t_ in ((70, 'A-roll world'), (470, 'graphics world'), (870, 'hero text colours (OCR boxes)')): cv2.putText(img, t_, (x_, 26), 0, .55, (0, 0, 0), 1)
for r, (stem, v) in enumerate(res.items()):
    y = 40 + r * rowh
    cv2.putText(img, stem[:3], (8, y + 38), 0, .7, (0, 0, 0), 2)
    for blk, (x0, pal) in enumerate([(70, v['aroll_palette']), (470, v['graphics_palette']), (870, [{'hex': c['hex']} for c in v.get('hero_colours', [])][:7])]):
        for j, p in enumerate(pal[:7 if blk == 2 else 6]):
            hx = p['hex']; col = (int(hx[5:7], 16), int(hx[3:5], 16), int(hx[1:3], 16))
            cv2.rectangle(img, (x0 + j * sw, y), (x0 + j * sw + sw - 4, y + 44), col, -1)
            cv2.putText(img, hx[1:], (x0 + j * sw, y + 58), 0, .36, (40, 40, 40), 1)
cv2.imwrite(os.path.join(od, 'palettes.png'), img)
if tiles:
    T = [cv2.putText(cv2.resize(t[3], (270, int(270 * t[3].shape[0] / t[3].shape[1])))[:400].copy(), '%s S%d %s' % t[:3], (4, 20), 0, .5, (0, 0, 255), 1) for t in tiles[:16]]
    h = min(x.shape[0] for x in T); T = [x[:h] for x in T]
    while len(T) % 4: T.append(np.full_like(T[0], 255))
    rows = [np.hstack(T[i:i + 4]) for i in range(0, len(T), 4)]
    cv2.imwrite(os.path.join(od, 'dot_grid_scenes.jpg'), np.vstack(rows))
for k, v in res.items():
    print(k, 'vigA', v['aroll_vignette_med'], 'vigG', v['graphics_vignette_med'], 'grain', round(v['grain_med'], 2),
          'dots', v['dot_grid_scenes'], 'light', v['soft_light_graphics_med'],
          'gfx', [p['hex'] for p in v['graphics_palette']])
