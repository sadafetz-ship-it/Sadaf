#!/usr/bin/env python3
"""v23: no colour mixtures inside text (user). Inline gradient-filled words → one solid colour (first gradient stop;
chrome → light grey). Writes frames/<img>_S.html; the solid recolour step (gradblend_solid.py) handles .ttl / .heavy."""
import sys, re, json
W = sys.argv[1]
GRAD = re.compile(r'background:(linear-gradient\((?:[^()]|\([^()]*\))*\));-webkit-background-clip:text;(?:background-clip:text;)?color:transparent')
def solid(m):
    g = m.group(1)
    if '#FFFFFF 0%,#E9E9E9' in g: return 'color:#EDEDED'          # chrome MORE THAN / RESULTS
    c = re.search(r'#[0-9A-Fa-f]{6}', g).group(0)
    return f'color:{c}'
sb = json.load(open(f'{W}/tools/sb_v22.json')); done = []
for r in sb:
    if r['src'] == 'V8_F20': continue                               # S15 locked
    s = open(f'{W}/frames/{r["img"]}.html').read()
    s2, n = GRAD.subn(solid, s)
    open(f'{W}/frames/{r["img"]}_S.html', 'w').write(s2); done.append((r['img'], n))
print(done)
