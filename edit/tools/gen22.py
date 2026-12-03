#!/usr/bin/env python3
"""v20 F4 (S06) “Just because one thing,”: the circled V05 “Tired of getting DENIED” lockup (same as S03):
small setup + huge condensed word filled yellow→white inside a dashed selection box with corner handles, a sticker each side."""
import runpy, sys
W = sys.argv[1]
sys.argv = ['gen9.py', W]
g9 = runpy.run_path(f'{W}/tools/gen9.py'); g7 = g9['g7']
CSS, CSS6, talk, selbox = g7['CSS'], g7['CSS6'], g7['talk'], g9['selbox']
VIOLET, LILAC = g7['VIOLET'], g7['LILAC']
word = (f'<div class="abs" style="left:0;right:0;top:1150px;text-align:center"><div class="setup" style="font-size:56px">Just because one</div>'
        f'<div style="display:inline-block;font-family:Antonio;font-weight:700;font-size:340px;line-height:.9;letter-spacing:-4px;'
        f'background:linear-gradient(90deg,{VIOLET} 0%,{LILAC} 48%,#FFFFFF 62%,#FFFFFF 100%);-webkit-background-clip:text;color:transparent;'
        f'filter:drop-shadow(0 6px 24px rgba(0,0,0,.45))">THING</div></div>')
emo = ('<div class="abs" style="left:40px;top:900px;font-size:150px;transform:rotate(-12deg)">☝️</div>'
       '<div class="abs" style="left:850px;top:860px;font-size:170px;transform:rotate(10deg)">🤯</div>')
body = talk(4, over=emo + word + selbox(200, 1225, 680, 340), cap='')
html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}</style></head><body>{body}<div class="tag">F4 · 9.45s · DENIED-style word + selection box</div></body></html>'
open(f'{W}/frames/V22_V7_F4.html', 'w').write(html)
print('ok')
