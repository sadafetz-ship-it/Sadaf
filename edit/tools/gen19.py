#!/usr/bin/env python3
"""v17 S09 “…until a few weeks ago”: time-rewind beat — script lockup behind the head, a new-liquid-glass calendar on the chest
with today highlighted, a date 3 weeks back hand-circled and a dashed rewind arrow, plus tear-off day pages flying off."""
import runpy, sys, random
W = sys.argv[1]
sys.argv = ['gen7.py', W]
g7 = runpy.run_path(f'{W}/tools/gen7.py')
CSS, CSS6, talk, lockup, checker = g7['CSS'], g7['CSS6'], g7['talk'], g7['lockup'], g7['checker']
VIOLET, LILAC, MAG, CREAM = g7['VIOLET'], g7['LILAC'], g7['MAG'], g7['CREAM']
ST = f'file://{W}/stills'

LG2 = open(f'{W}/tools/gen15.py').read().split('LG2 = """')[1].split('"""')[0]
def magnifier(src, L, T, w, h, scale=1.14, rim=1.38):
    ox, oy = L + w / 2, T + h / 2
    im = lambda s, f: (f'<img src="{src}" style="position:absolute;left:{-L}px;top:{-T}px;width:1080px;height:1920px;max-width:none;'
                       f'transform-origin:{ox:.0f}px {oy:.0f}px;transform:scale({s});filter:{f}">')
    return (f'<div style="position:absolute;inset:0;border-radius:inherit;overflow:hidden">{im(scale, "blur(1px) saturate(1.35) brightness(.95)")}</div>'
            f'<div style="position:absolute;inset:0;border-radius:inherit;padding:16px;-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);'
            f'-webkit-mask-composite:xor;mask-composite:exclude;overflow:hidden">{im(rim, "blur(2px) saturate(1.5) brightness(1.15)")}</div>'
            f'<div style="position:absolute;inset:0;border-radius:inherit;background:linear-gradient(180deg,rgba(18,10,6,.45),rgba(18,10,6,.18) 62%,rgba(255,255,255,.06))"></div>')

# calendar card
X, Y, CW, CH = 170, 1060, 740, 430
import calendar
first = calendar.monthrange(2026, 11)[0]   # Mon=0 … Sun=6 → Nov 1 2026 column
RH = 44
def cell(d):
    i = first + d - 1
    return 52 + (i % 7) * 96, 140 + (i // 7) * RH
days = ''
for d in range(1, 31):
    cx, cy = cell(d); style = 'color:#fff;opacity:.9'
    if d == 26:   # today
        days += f'<div style="position:absolute;left:{cx-26}px;top:{cy-6}px;width:52px;height:40px;border-radius:12px;background:linear-gradient(180deg,{LILAC},{VIOLET});box-shadow:0 0 18px {VIOLET}"></div>'
        style = 'color:#190D32;font-weight:800'
    days += f'<div style="position:absolute;left:{cx-26}px;top:{cy}px;width:52px;text-align:center;font:600 24px Inter;{style}">{d}</div>'
(rx, ry), (tx, ty) = cell(5), cell(26)
ry += 14; ty += 14
ring = ('<svg style="position:absolute;left:0;top:0;overflow:visible" width="740" height="430">'
        f'<path d="M{rx+8} {ry-22} C {rx-34} {ry-26}, {rx-40} {ry+20}, {rx-4} {ry+24} C {rx+34} {ry+28}, {rx+46} {ry-4}, {rx+28} {ry-20} C {rx+16} {ry-30}, {rx-8} {ry-28}, {rx-22} {ry-18}" fill="none" stroke="{VIOLET}" stroke-width="6" stroke-linecap="round" style="filter:drop-shadow(0 0 8px {VIOLET})"/>'
        f'<path d="M{tx-30} {ty+10} C {tx-120} {ty+90}, {rx+60} {ry+120}, {rx+14} {ry+34}" fill="none" stroke="{CREAM}" stroke-width="4" stroke-dasharray="10 10" stroke-linecap="round"/>'
        f'<path d="M{rx+2} {ry+52} L{rx+12} {ry+30} L{rx+32} {ry+46}" fill="none" stroke="{CREAM}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>')
cal = (f'<div class="lg2" style="left:{X}px;top:{Y}px;width:{CW}px;height:{CH}px;border-radius:48px">' + magnifier(f'{ST}/F18.png', X, Y, CW, CH) +
       f'<div style="position:absolute;left:44px;top:30px;font:800 40px Inter;color:#fff;letter-spacing:-1px">November</div>'
       f'<div style="position:absolute;right:44px;top:36px;font:600 24px Inter;color:#fff;opacity:.8">◀◀ rewind</div>'
       + ''.join(f'<div style="position:absolute;left:{52+k*96-26}px;top:100px;width:52px;text-align:center;font:600 20px Inter;color:#fff;opacity:.55">{c}</div>' for k, c in enumerate('MTWTFSS'))
       + days + ring +
       f'<div style="position:absolute;left:470px;top:372px;font:700 24px Inter;color:#fff;background:rgba(255,255,255,.18);border:1.5px solid rgba(255,255,255,.5);padding:6px 16px;border-radius:999px">3 weeks ago</div></div>')

# tear-off day pages flying off (side zone, off the face)
r = random.Random(3)
pages = ''
for k, (d, x, y, rot, bl, sc) in enumerate([(25, 800, 420, 18, 0, 1.0), (24, 870, 640, -12, 1.5, .9), (23, 770, 820, 26, 3, .8), (22, 50, 420, -20, 2.5, .85)]):
    pages += (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{170*sc:.0f}px;height:{200*sc:.0f}px;border-radius:16px;background:#FFFFFF;'
              f'transform:rotate({rot}deg);filter:blur({bl}px);box-shadow:0 16px 30px rgba(0,0,0,.4);overflow:hidden">'
              f'<div style="height:{46*sc:.0f}px;background:linear-gradient(180deg,{LILAC},{VIOLET})"></div>'
              f'<div style="text-align:center;font:800 {92*sc:.0f}px Inter;color:#190D32;line-height:1.5">{d}</div></div>')

behind = lockup('a few weeks', 'AGO · REWIND', 20, 140, 190)
body = talk(18, behind=behind, over=pages + cal + checker(90, 1520), cap='')
html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}{LG2}</style></head><body>{body}<div class="tag">F18 · 13.40s · rewind calendar (glass)</div></body></html>'
open(f'{W}/frames/V19_V8_F18.html', 'w').write(html)
print('ok')
