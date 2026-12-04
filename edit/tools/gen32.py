#!/usr/bin/env python3
"""S15 + S19 titles in the circled “Tired of getting DENIED” fonts: light setup line + huge condensed solid-yellow word
in a measured dashed selection box with yellow handles, Scripts trail; placed above the head (the glass cards stay on the chest)."""
import runpy, sys
W = sys.argv[1]
sys.argv = ['gen31.py', W]
g31 = runpy.run_path(f'{W}/tools/gen31.py'); g30 = g31['g30']; g7 = g31['g7']
sys.argv = ['gen28.py', W]
g28 = runpy.run_path(f'{W}/tools/gen28.py')
CSS, CSS6, talk, tg3_css, YEL = g7['CSS'], g7['CSS6'], g7['talk'], g30['tg3_css'], g30['YEL']
BOX_JS, add_sx = g28['BOX_JS'], g28['add_sx']
def title(setup, word, size, top):
    return (f'<div class="abs" style="left:0;right:0;top:{top}px;text-align:center"><div class="setup" style="font-size:54px">{setup}</div>'
            f'<div style="display:inline-block;font-family:Antonio;font-weight:700;font-size:{size}px;line-height:.9;letter-spacing:-4px;'
            f'color:#FFD000;filter:drop-shadow(0 6px 24px rgba(0,0,0,.45))">{word}</div></div>')
def page(name, body, label):
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}{tg3_css(YEL)}</style></head><body>{body}<div class="tag">{label}</div>{BOX_JS}</body></html>'
    open(f'{W}/frames/{name}.html', 'w').write(add_sx(html))
page('V32_V7_F10_S', talk(10, behind=title('your videos get to a', 'NEW LEVEL', 230, 120), over=g31['lvl'], cap=''), 'F10 · 22.30s · DENIED-font title + level-up glass card')
page('V32_V7_F13_S', talk(13, behind=title('Just comment some', 'EFFECTS', 260, 110) + g7['orbitsvg'], over=g7['icons'] + g30['c19'], cap=''), 'F13 · 27.60s · DENIED-font title + glass comment card')
print('ok')

# S18 — “SKILLS” in the DENIED style (condensed solid-yellow word + dashed selection box) inside the glass circle
cx, cy, r = 540, 1360, 270
skills = (f'<div class="abs" style="left:0;right:0;top:{cy-78}px;text-align:center">'
          f'<div data-box="1" data-sx="#FFB000" data-sxnosq="1" style="display:inline-block;font-family:Antonio;font-weight:700;font-size:160px;line-height:.9;letter-spacing:-2px;'
          f'color:#FFD000;filter:drop-shadow(0 6px 24px rgba(0,0,0,.45))">SKILLS</div></div>')
curve = g31['curve']
# glass ON TOP of the word: word + its box/pixels (z ≤ 30) sit under the glass disc (z 40); light 3 px blur so the word reads through it
glass = g31['glass_circle'](cx, cy, r).replace('style="left:', 'style="z-index:40;-webkit-backdrop-filter:blur(3px) saturate(1.25);backdrop-filter:blur(3px) saturate(1.25);left:', 1)
glass = glass.replace('pointer-events:none"', 'pointer-events:none;z-index:41"')
top = (f'<div style="position:absolute;inset:0;z-index:50">' + g31['chips'] +
       curve(cx, cy, r + 40, [('HELPED ME', '#FFD000'), ('MASTER', '#FFD000'), ('THESE', '#FFD000')], 66, 192, 156, 'c18') + '</div>')
body = talk(12, over=glass + '<div style="position:absolute;inset:0;z-index:50">' + skills + '</div>' + top, cap='')  # word ON the glass, sharp
page('V32_V7_F12_S', body, 'F12 · 26.30s · SKILLS on the glass, sharp')
# effect (selection box + handles + pixel clusters, added in-page) sits ABOVE the glass (z 60); the word itself stays under it
_p = f'{W}/frames/V32_V7_F12_S.html'; _s = open(_p).read()
_s = _s.replace('z-index:30', 'z-index:60').replace('z-index:25', 'z-index:60')
open(_p, 'w').write(_s)
print('S18 ok')

# S16 — no yellow panel; DENIED fonts only (light setup + condensed solid-yellow words) above the head
page('V32_V8_F21_S', talk(21, behind=title('I want to share with you', 'THE EXACT SAME', 165, 150), cap=''), 'F21 · 23.40s · DENIED-font title, no panel')
print('S16 ok')
