#!/usr/bin/env python3
"""Reference hero-word crops next to the free look-alike font rendered in the design colour.
Usage: python3 font_specimens.py SYNC.json VIDEO_DIR TTF_DIR OUT.jpg"""
import json, sys, os, cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sync, vd, td, out = sys.argv[1:5]
S = json.load(open(sync))
# clip -> (ttf, design colour, background, x-squeeze, uppercase, label)
LOOK = {
    'V01': ('Montserrat-900i', '#8F6FE0', '#141014', 1.0, True, 'Montserrat Black Italic'),
    'V02': ('Inter-800', '#FFFFFF', '#0B120D', 1.0, False, 'Inter ExtraBold'),
    'V03': ('Inter-800', '#D8E021', '#151515', 1.0, True, 'Inter ExtraBold caps'),
    'V04': ('Bodoni-500', '#E8B79A', '#3A2C22', 1.0, False, 'Bodoni Moda 500'),
    'V05': ('Inter-700', '#E2F08A', '#1A1A12', 1.0, False, 'Inter Bold (stamps: Archivo Black)'),
    'V06': ('Quicksand-700', '#C77C33', '#D8CFC5', 1.0, False, 'Quicksand Bold (+ Pinyon Script)'),
    'V07': ('Playfair-700i', '#F29A1E', '#2A1A14', 1.0, False, 'Playfair Display Bold Italic (orange->gold gradient)'),
    'V08': ('Playfair-500i', '#F4EBA0', '#3A3026', 1.0, False, 'Playfair Display Italic'),
    'V09': ('Anton', '#F5A73A', '#1D1914', 1.0, True, 'Anton (setup: Caveat)'),
    'V10': ('Inter-700', '#FFFFFF', '#B5654A', 1.0, False, 'Inter SemiBold, white in terracotta box'),
    'V11': ('Inter-700', '#7B5CFF', '#EEF1F6', 1.0, False, 'Inter Bold on violet box'),
    'V12': ('InstrumentSerif-i', '#D6AD7A', '#00171A', 0.82, False, 'Instrument Serif Italic @82% width'),
    'V13': ('BebasNeue', '#D6C0E2', '#1A0830', 1.0, True, 'Bebas Neue'),
    'V14': ('InstrumentSerif-i', '#3EABF4', '#000A13', 0.85, False, 'Instrument Serif Italic @85% width'),
}
PREF = {'V03': ['men', 'boldest'], 'V04': ['slower', 'impact', 'wake'], 'V05': ['video', 'first', 'works'], 'V07': ['energy'],
        'V12': ['attractive', 'strong', 'same'], 'V13': ['proactive', 'intuitive', 'self'], 'V14': ['duh', 'information']}
rows = []
for c in S['clips']:
    cid = os.path.basename(c['video'])[:3]
    heroes = sorted([w for w in c['words'] if w.get('seen') and w.get('hero')], key=lambda w: -w['h'])
    pref = [w for p_ in PREF.get(cid, []) for w in heroes if w['w'] == p_]
    heroes = pref + heroes
    seen = set(); pick = []
    for w in heroes:
        if w['w'] in seen or len(w['w']) < 3: continue
        seen.add(w['w']); pick.append(w)
        if len(pick) == 2: break
    if not pick: continue
    cap = cv2.VideoCapture(c['video']); W = cap.get(3); k = W / 1080
    ttf, col, bg, sq, up, label = LOOK[cid]
    for w in pick[:1]:
        cap.set(cv2.CAP_PROP_POS_FRAMES, w['f'] + 8); ok, img = cap.read()
        if not ok: continue
        x, y, bw, bh = w['box']; pad = int(0.35 * bh)
        x0, y0 = max(0, int((x - pad) * k)), max(0, int((y - pad) * k))
        x1, y1 = min(img.shape[1], int((x + bw + pad) * k)), min(img.shape[0], int((y + bh + pad) * k))
        crop = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_BGR2RGB)
        ref = Image.fromarray(crop); ref = ref.resize((int(ref.width * 160 / ref.height), 160))
        word = w['w'].upper() if up else w['w']
        f = ImageFont.truetype(os.path.join(td, ttf + '.ttf'), 120)
        tw = int(f.getlength(word)) + 40
        t = Image.new('RGB', (tw, 160), bg); ImageDraw.Draw(t).text((20, 10), word, font=f, fill=col)
        if sq != 1: t = t.resize((int(t.width * sq), 160))
        row = Image.new('RGB', (1500, 200), 'white'); d = ImageDraw.Draw(row)
        lab = ImageFont.truetype(os.path.join(td, 'Inter-700.ttf'), 22)
        d.text((10, 8), f'{cid}  reference', font=lab, fill='black'); d.text((760, 8), f'look-alike: {label}  {col}', font=lab, fill='black')
        row.paste(ref.crop((0, 0, min(ref.width, 730), 160)), (10, 36)); row.paste(t.crop((0, 0, min(t.width, 730), 160)), (760, 36))
        rows.append(row)
sheet = Image.new('RGB', (1500, 200 * len(rows)), 'white')
for i, r in enumerate(rows): sheet.paste(r, (0, i * 200))
sheet.save(out, quality=85); print('rows', len(rows))
