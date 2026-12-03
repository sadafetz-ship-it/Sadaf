#!/usr/bin/env python3
"""v18: swap every glass panel to liquid glass v3 (tools/lg3.py): S09 calendar, S20 comment bar, S21 message card."""
import sys, re, importlib.util
W = sys.argv[1]
spec = importlib.util.spec_from_file_location('lg3', f'{W}/tools/lg3.py'); lg3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(lg3)
ST = f'file://{W}/stills'
MAG = re.compile(r'<div style="position:absolute;inset:0;border-radius:inherit;overflow:hidden">.*?</div>'
                 r'<div style="position:absolute;inset:0;border-radius:inherit;padding:16px.*?</div>'
                 r'<div style="position:absolute;inset:0;border-radius:inherit;background:linear-gradient\(180deg,rgba\(18,10,6.*?</div>', re.S)
def convert(src_html, out, still):
    s = open(f'{W}/frames/{src_html}.html').read()
    s = MAG.sub('', s)
    def rep(m):
        style = m.group(2)
        g = {k: float(v) for k, v in re.findall(r'(left|top|width|height):(-?[\d.]+)px', style)}
        rad = re.search(r'border-radius:(\d+)px', style); r = min(float(rad.group(1)) if rad else 40, g['height'] / 2, g['width'] / 2)
        rest = re.sub(r'(left|top|width|height|border-radius):[^;]*;?', '', style)
        return lg3.opening(int(g['left']), int(g['top']), int(g['width']), int(g['height']), int(r), rest) + \
               lg3.layers(f'{ST}/{still}.png', int(g['left']), int(g['top']), int(g['width']), int(g['height']), int(r))
    s, n = re.subn(r'<div class="(lg2?)" style="([^"]*)">', rep, s)
    s = s.replace('</style>', lg3.CSS + '</style>', 1)
    open(f'{W}/frames/{out}.html', 'w').write(s); return n
print('S09', convert('V19_V8_F18', 'V20_V8_F18', 'F18'))
print('S20', convert('V13_V7_F13', 'V20_V7_F13', 'F13'))
print('S21', convert('V13_V7_F14', 'V20_V7_F14', 'F14'))
