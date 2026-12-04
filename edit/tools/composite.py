import json, sys, os, numpy as np
from PIL import Image
W = sys.argv[1]; B = f'{W}/build'; FPS = 30; N = 917
TL = json.load(open(f'{W}/tools/timeline.json')); only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
os.makedirs(f'{B}/out', exist_ok=True)
for s, a, b in TL:
    if only and str(s) not in only: continue
    d = f'{B}/L/S{s}'; m = json.load(open(f'{d}/meta.json'))
    f0, f1 = round(a * FPS), min(N, round(b * FPS))
    cache = {}
    for f in range(f0, f1):
        k = min(f - f0, m['lastAnim'])
        get = lambda L: cache.setdefault((L, k), Image.open(f'{d}/{L}_{k:03d}.png').convert('RGBA'))
        if m['hasFoot']:
            raw = Image.open(f'{B}/raw/{f:04d}.png').convert('RGBA')
            img = Image.alpha_composite(raw, get('A'))
            if m['hasCut']:
                cut = raw.copy(); cut.putalpha(Image.open(f'{B}/mask/{f:04d}.png'))
                img = Image.alpha_composite(img, cut)
                img = Image.alpha_composite(img, get('B'))
        else:
            img = Image.alpha_composite(Image.new('RGBA', (1080, 1920), (0, 0, 0, 255)), get('A'))
        img.convert('RGB').save(f'{B}/out/{f:04d}.jpg', quality=93)
        if len(cache) > 6: cache.clear()
    print('S', s, f0, f1, flush=True)
