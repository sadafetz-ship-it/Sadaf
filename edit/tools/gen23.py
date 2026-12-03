#!/usr/bin/env python3
"""v21 F5 (S08) “I've edited more than 200 videos”: the circled V05 14.0 s look — whole shot washed in one strong colour
(yellow from the palette instead of the reference lime), big glowing checker blocks on the left edge, a cursor drifting in, caption kept."""
import runpy, sys
W = sys.argv[1]
sys.argv = ['gen7.py', W]
g7 = runpy.run_path(f'{W}/tools/gen7.py')
CSS, CSS6, talk, caption = g7['CSS'], g7['CSS6'], g7['talk'], g7['caption']
VIOLET, LILAC, MAG = g7['VIOLET'], g7['LILAC'], g7['MAG']
wash = ('<div class="abs" style="inset:0;background:rgba(128,80,232,.62);mix-blend-mode:color"></div>'
        '<div class="abs" style="inset:0;background:radial-gradient(70% 55% at 20% 40%,rgba(185,154,245,.55),rgba(128,80,232,.18) 60%,rgba(25,13,50,.15));mix-blend-mode:screen"></div>')
blocks = ''.join(f'<div class="abs" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;background:{c};opacity:{o};box-shadow:0 0 40px {c},0 0 100px {c}"></div>'
                 for x, y, s, c, o in [(0, 520, 130, VIOLET, .9), (130, 650, 130, LILAC, .75), (0, 780, 130, VIOLET, .6), (130, 390, 130, LILAC, .5), (0, 260, 130, VIOLET, .3)])
cur = '<svg class="abs" style="left:450px;top:1250px" width="70" height="82" viewBox="0 0 24 28"><path d="M2 2l18 11-8 2 5 9-3 2-5-9-6 6z" fill="#fff" stroke="#000" stroke-width="1.2"/></svg>'
body = talk(5, over=wash + blocks + cur, cap=caption("I've edited more than", heavy='200 videos.', bottom=300))
html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}</style></head><body>{body}<div class="tag">F5 · 11.60s · colour wash + glow blocks + cursor (V05 14 s)</div></body></html>'
open(f'{W}/frames/V23_V7_F5.html', 'w').write(html)
print('ok')
