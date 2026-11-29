#!/usr/bin/env python3
"""Put openly licensed web photos (Wikimedia Commons, see CREDITS.md) into the v4 sunset frames → F<n>_photo.html."""
import re, sys, shutil
W = sys.argv[1]; P = f'file://{W}/web'
def bg(name, tint='rgba(23,10,18,.18)'): return f'background:linear-gradient({tint},{tint}),url({P}/{name}.jpg) center/cover;'
def sub1(pat, rep, s, last=False):
    m = list(re.finditer(pat, s, flags=re.S)); assert m, pat
    m = m[-1] if last else m[0]
    return s[:m.start()] + (rep(m) if callable(rep) else rep) + s[m.end():]
for n in range(1, 15):
    s = open(f'{W}/frames/F{n}_gsunset.html').read()
    if n == 2:
        s = sub1(r'(left:28px;top:28px;width:250px;height:194px;border-radius:28px;)background:[^;]+;', lambda m: m.group(1) + bg('studio_video'), s)
    if n == 3:
        for name in ['handshake', 'camera', 'door']:
            s = sub1(r'<div style="width:96px;height:96px;border-radius:28px;background:[^"]*">.*?</svg></div>',
                     f'<div style="width:236px;height:128px;border-radius:24px;{bg(name, "rgba(0,0,0,0)")}box-shadow:0 0 22px rgba(255,154,60,.55);border:2px solid rgba(255,232,102,.7)"></div>', s)
        s = s.replace('justify-content:center;height:100%;gap:14px', 'justify-content:center;height:100%;gap:10px')
    if n == 7:
        s = sub1(r'(<div style="height:46%;)background:[^;]+;', lambda m: m.group(1) + bg('console', 'rgba(255,154,60,.18)'), s, last=True)
    if n == 8:
        s = s.replace('<div class="grid"></div>', f'<div class="abs" style="inset:0;{bg("faders","rgba(0,0,0,0)")}opacity:.28;mix-blend-mode:luminosity"></div><div class="grid"></div>', 1)
    if n == 10:
        s = s.replace('<div class="glass" style="left:230px;top:1010px;width:620px;height:300px">', f'<div class="glass" style="left:230px;top:1010px;width:620px;height:300px"><div class="abs" style="inset:0;{bg("console_wide","rgba(23,10,18,.35)")}opacity:.45"></div>', 1)
    if n in (11, 12):
        s = sub1(r'(left:28px;top:28px;width:300px;height:244px;border-radius:30px;)background:[^;]+;', lambda m: m.group(1) + bg('headphones_mic', 'rgba(23,10,18,.30)'), s)
        s = sub1(r'<svg width="150" height="150".*?</svg>', '', s)
    if n == 14:
        s = sub1(r'(left:34px;top:32px;width:200px;height:216px;border-radius:30px;)background:[^;]+;', lambda m: m.group(1) + bg('headphones_mic', 'rgba(23,10,18,.30)'), s)
    open(f'{W}/frames/F{n}_photo.html', 'w').write(s)
print('ok')
