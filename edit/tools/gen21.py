#!/usr/bin/env python3
"""v19 S06 “Just because one thing,”: the circled V02 “Money can buy Happiness” look —
small words over a translucent band that enters from the left edge BEHIND the head, big white serif word in it (the head hides its tail),
a dial of ticks ringed around the head, small sub-line under the band. Band colour = the room's door wood."""
import runpy, sys, math, json
W = sys.argv[1]
sys.argv = ['gen7.py', W]
g7 = runpy.run_path(f'{W}/tools/gen7.py')
CSS, CSS6, talk, checker = g7['CSS'], g7['CSS6'], g7['talk'], g7['checker']
VIOLET, LILAC, CREAM = g7['VIOLET'], g7['LILAC'], g7['CREAM']
wood = json.load(open(f'{W}/tools/shades.json'))['V7_F5']['raw_accent'].lstrip('#')
WR, WG, WB = [int(wood[i:i+2], 16) for i in (0, 2, 4)]
WR, WG, WB = min(255, int(WR * 2.4)), min(255, int(WG * 2.4)), min(255, int(WB * 2.4))   # lift the dark wood so the band reads

cx, cy = 480, 730
ticks = ''.join(f'<line x1="{cx+300*math.cos(a):.0f}" y1="{cy+300*math.sin(a):.0f}" x2="{cx+(345 if i%3==0 else 325)*math.cos(a):.0f}" y2="{cy+(345 if i%3==0 else 325)*math.sin(a):.0f}" '
                f'stroke="{LILAC}" stroke-width="{5 if i%3==0 else 3}" stroke-linecap="round" stroke-opacity=".85"/>' for i, a in enumerate([k * 2 * math.pi / 90 for k in range(90)]))
dial = (f'<svg class="abs" style="left:0;top:0" width="1080" height="1920"><circle cx="{cx}" cy="{cy}" r="290" fill="rgba(128,80,232,.14)"/>'
        f'<circle cx="{cx}" cy="{cy}" r="372" fill="none" stroke="{LILAC}" stroke-opacity=".35" stroke-width="2" stroke-dasharray="3 9"/>'
        f'<g style="filter:drop-shadow(0 0 8px rgba(128,80,232,.6))">{ticks}</g></svg>')
band = (f'<div class="abs" style="left:0;top:660px;width:820px;height:140px;background:linear-gradient(90deg,rgba({WR},{WG},{WB},.92),rgba({WR},{WG},{WB},.78) 70%,rgba({WR},{WG},{WB},.0));'
        f'box-shadow:0 14px 34px rgba(0,0,0,.35)"></div>'
        f'<div class="abs" style="left:30px;top:600px;font:300 44px \'Inter Display\';letter-spacing:-1.5px;color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.5)">Just because</div>'
        f'<div class="abs serif" style="left:24px;top:684px;font-size:82px;line-height:1.05;color:#fff;white-space:nowrap;text-shadow:0 4px 16px rgba(0,0,0,.35)">one thing</div>'
        f'<div class="abs" style="left:30px;top:812px;font:400 26px Inter;letter-spacing:1px;color:#fff;opacity:.75;text-shadow:0 2px 8px rgba(0,0,0,.6)">sound design</div>')
body = talk(4, behind=dial + band, over=checker(880, 1180), cap='')
html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}</style></head><body>{body}<div class="tag">F4 · 9.45s · band behind head (V02 Happiness style)</div></body></html>'
open(f'{W}/frames/V21_V7_F4.html', 'w').write(html)
print('ok', (WR, WG, WB))
