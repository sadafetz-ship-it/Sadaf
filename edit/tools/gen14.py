#!/usr/bin/env python3
"""v14 S15: replace the hand-drawn gold objects with Figma AI renders (figma_ai/*_cut.png)."""
import sys, re
W = sys.argv[1]; F = f'file://{W}/figma_ai'
s = open(f'{W}/frames/V11_V8_F20.html').read()
s = re.sub(r'<svg class="abs" style="left:[^"]*" viewBox="0 0 400 400">.*?</svg>', '', s, flags=re.S)
def img(n, x, y, w, rot, blur=0):
    return (f'<img src="{F}/{n}_cut.png" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;transform:rotate({rot}deg);'
            f'filter:blur({blur}px) drop-shadow(0 34px 40px rgba(150,95,0,.30)) drop-shadow(0 8px 12px rgba(120,80,0,.25))">')
objs = (img('headphones', -70, 70, 470, -16) + img('coin', 760, 360, 250, 12) +
        img('mic', 760, 1290, 300, 16, 1.5) + img('knob', 40, 1480, 230, -12, 2.5))
s = s.replace('<div class="abs" style="left:60px;top:830px">', objs + '<div class="abs" style="left:60px;top:830px">', 1)
s = s.replace('white & gold explainer, sound objects', 'white & gold explainer, Figma AI objects')
open(f'{W}/frames/V14_V8_F20.html', 'w').write(s)
print('ok')
