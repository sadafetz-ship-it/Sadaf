#!/usr/bin/env python3
"""v14 S15: replace the hand-drawn gold objects with Figma AI renders (figma_ai/*_cut.png)."""
import sys, re
W = sys.argv[1]; F = f'file://{W}/figma_ai'
s = open(f'{W}/frames/V11_V8_F20.html').read()
s = re.sub(r'<svg class="abs" style="left:[^"]*" viewBox="0 0 400 400">.*?</svg>', '', s, flags=re.S)
def img(n, x, y, w, rot, blur=0):
    return (f'<img src="{F}/{n}_cut.png" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;transform:rotate({rot}deg);'
            f'filter:blur({blur}px) drop-shadow(0 34px 40px rgba(150,95,0,.30)) drop-shadow(0 8px 12px rgba(120,80,0,.25))">')
# arranged like the reference's two credit cards: big, tilted diagonally, bleeding off the top-left and bottom-right corners
objs = (img('headphones', -300, -170, 780, -30) + img('mic', 600, 1180, 520, 26, 1.5))
s = s.replace('<div class="abs" style="left:60px;top:830px">', objs + '<div class="abs" style="left:60px;top:830px">', 1)
s = s.replace('white & gold explainer, sound objects', 'white & gold explainer, Figma AI objects')
open(f'{W}/frames/V14_V8_F20.html', 'w').write(s)
print('ok')
