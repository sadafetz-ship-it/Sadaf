#!/usr/bin/env python3
"""v11: recolour the curved words (and S13's WORLD letters) with shades sampled from the objects in each shot."""
import sys, re, json
W = sys.argv[1]; sh = json.load(open(f'{W}/tools/shades.json'))
for src, c in sh.items():
    s = open(f'{W}/frames/V10_{src}.html').read()
    def recol(m):
        t = m.group(0).replace('fill="#F4EEFF"', f'fill="{c["light"]}"').replace('fill="#5426A8"', f'fill="{c["accent"]}"')
        return t.replace('stroke="rgba(255,240,220,.55)"', 'stroke="rgba(255,240,220,.35)"')
    s = re.sub(r'<text style="font-family:Antonio.*?</text>', recol, s, flags=re.S)
    if src == 'V7_F8':  # WORLD letters: light / accent alternating, from the console
        cyc = iter([c['light'], c['accent'], c['light'], c['accent'], c['light']])
        s = re.sub(r'(class="lt" style="font-size:175px;color:)(#[0-9A-Fa-f]{6})', lambda m: m.group(1) + next(cyc), s)
    open(f'{W}/frames/V11_{src}.html', 'w').write(s)
print('ok')
