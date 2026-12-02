#!/usr/bin/env python3
"""v12: every curved line sits on a clear glass circle like the user's circled V03 screenshot (“AND WHAT THAT” over a lens with the subject inside)."""
import sys, re
W = sys.argv[1]
def lens(cx, cy, r):
    return (f'<div class="abs" style="left:{cx-r}px;top:{cy-r}px;width:{2*r}px;height:{2*r}px;border-radius:50%;'
            f'background:radial-gradient(circle at 30% 22%,rgba(255,255,255,.30),rgba(255,255,255,0) 34%),'
            f'radial-gradient(circle at 50% 50%,rgba(255,255,255,.04) 0,rgba(255,255,255,.07) 70%,rgba(255,255,255,.22) 93%,rgba(255,255,255,.55) 100%);'
            f'border:3px solid rgba(255,255,255,.55);box-shadow:0 18px 50px rgba(0,0,0,.35),0 0 18px rgba(255,255,255,.25),inset 0 -20px 40px rgba(255,255,255,.12)"></div>'
            f'<div class="abs" style="left:{cx-r*0.62:.0f}px;top:{cy-r*0.86:.0f}px;width:{r*0.5:.0f}px;height:{r*0.16:.0f}px;border-radius:50%;'
            f'background:rgba(255,255,255,.35);filter:blur(6px);transform:rotate(-28deg)"></div>')
JOBS = {'V7_F5': (540, 720, 345), 'V7_F11': (540, 1450, 345), 'V7_F12': (540, 1340, 290)}
for src, (cx, cy, r) in JOBS.items():
    s = open(f'{W}/frames/V11_{src}.html').read()
    if src == 'V7_F12':
        s = re.sub(r'<div class="opill"[^>]*></div>', '', s)  # the glass circle replaces the outline ellipse
    if src == 'V7_F5':   # head inside the glass: lens goes in front of the cut-out, curve stays on its rim
        anchor = 'F5_cut.png">'; i = s.index(anchor) + len(anchor)
    else:
        i = s.index('<svg class="abs" style="left:0;top:0;overflow:visible"')
    s = s[:i] + lens(cx, cy, r) + s[i:]
    open(f'{W}/frames/V12_{src}.html', 'w').write(s)
print('ok')
