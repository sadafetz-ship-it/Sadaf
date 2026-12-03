#!/usr/bin/env python3
"""S07 “I've edited more than…” in the F1 look: script + Inter caps lockup behind the head, clean shot, a few checker pixels."""
import runpy, sys
W = sys.argv[1]
sys.argv = ['gen7.py', W]
g7 = runpy.run_path(f'{W}/tools/gen7.py')
CSS, CSS6, talk, lockup, checker = g7['CSS'], g7['CSS6'], g7['talk'], g7['lockup'], g7['checker']
behind = lockup("I've edited", 'MORE THAN', 10, 140, 235)
body = talk(17, behind=behind, over=checker(120, 1080) + checker(900, 980), cap='')
html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}</style></head><body>{body}<div class="tag">F17 · 10.40s · script + Inter lockup behind head (like F1)</div></body></html>'
open(f'{W}/frames/V27_V8_F17_S.html', 'w').write(html)
print('ok')
