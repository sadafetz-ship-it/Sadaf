#!/usr/bin/env python3
"""v13: Apple-style liquid glass (user's screenshot: frosted music-player pill) — new player on S10, comment bar S20, message card S21."""
import runpy, sys
W = sys.argv[1]
sys.argv = ['gen7.py', W]
g7 = runpy.run_path(f'{W}/tools/gen7.py')
CSS, CSS6, talk, ic, PH, INK, LILAC, VIOLET = g7['CSS'], g7['CSS6'], g7['talk'], g7['ic'], g7['PH'], g7['INK'], g7['LILAC'], g7['VIOLET']
heavy_block, selbox = g7['heavy_block'], g7['selbox']

LG = """
.lg{position:absolute;-webkit-backdrop-filter:blur(22px) saturate(1.9) brightness(1.18);backdrop-filter:blur(22px) saturate(1.9) brightness(1.18);
  background:linear-gradient(135deg,rgba(255,255,255,.30),rgba(255,255,255,.10) 45%,rgba(255,255,255,.18));
  border:1.5px solid rgba(255,255,255,.55);
  box-shadow:inset 0 1.5px 0 rgba(255,255,255,.9),inset 0 -1px 0 rgba(255,255,255,.35),inset 0 0 26px rgba(255,255,255,.22),
             inset 10px 0 18px -14px rgba(255,255,255,.7),inset -10px 0 18px -14px rgba(255,255,255,.5),0 22px 50px rgba(0,0,0,.35)}
.lg::after{content:'';position:absolute;inset:0;border-radius:inherit;pointer-events:none;
  background:radial-gradient(60% 40% at 18% 0%,rgba(255,255,255,.45),transparent 60%),radial-gradient(40% 30% at 92% 100%,rgba(255,255,255,.25),transparent 70%)}
.lg .t{color:#fff;text-shadow:0 1px 6px rgba(0,0,0,.35)}
"""

def page(name, body, label, t):
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}{LG}</style></head><body>{body}<div class="tag">{name} · {t:.2f}s · {label}</div></body></html>'
    open(f'{W}/frames/V13_{name}.html', 'w').write(html)

# S10 — liquid-glass music player: “Sound design · the thing I discovered”
bars = ''.join(f'<i style="display:inline-block;width:5px;height:{h}px;margin-right:4px;border-radius:3px;background:#fff;vertical-align:middle"></i>' for h in (14, 26, 18, 32, 12, 22))
player = f'''<div class="lg" style="left:190px;top:1050px;width:700px;height:250px;border-radius:56px">
  <div style="position:absolute;left:34px;top:30px;width:96px;height:96px;border-radius:22px;overflow:hidden;box-shadow:0 6px 16px rgba(0,0,0,.35)"><img src="{PH}/headphones_mic.jpg" style="width:100%;height:100%;object-fit:cover"></div>
  <div class="t" style="position:absolute;left:150px;top:38px;font:700 38px 'Inter Display';letter-spacing:-1px">Sound design</div>
  <div class="t" style="position:absolute;left:150px;top:86px;font:400 27px Inter;opacity:.85">the thing I discovered</div>
  <div style="position:absolute;right:40px;top:50px">{bars}</div>
  <div class="t" style="position:absolute;left:36px;top:150px;font:500 20px Inter;opacity:.85">0:14</div>
  <div style="position:absolute;left:100px;right:110px;top:160px;height:8px;border-radius:4px;background:rgba(255,255,255,.35)"><div style="width:38%;height:100%;border-radius:4px;background:#fff"></div></div>
  <div class="t" style="position:absolute;right:36px;top:150px;font:500 20px Inter;opacity:.85">-2:37</div>
  <div class="t" style="position:absolute;left:0;right:0;top:186px;display:flex;justify-content:space-around;align-items:center;padding:0 40px;font:700 40px Inter">
    <span>★</span><span>⏮</span><span style="font-size:46px">⏸</span><span>⏭</span><span>{ic('wave',40,'#fff')}</span></div></div>'''
page('V7_F6', talk(6, over=player + selbox(370, 1440, 340, 160), cap=heavy_block('that I discovered', 'this.', 1400, 170)), 'liquid-glass player', 14.9)

# S20 — comment bar → liquid glass
s = open(f'{W}/frames/V7_F13.html').read()
old = '<div class="abs" style="left:120px;top:1330px;width:840px;height:110px;border-radius:999px;background:rgba(25,13,50,.88);border:2px solid #B99AF5;box-shadow:0 0 30px rgba(128,80,232,.55)">'
assert old in s, 'bar not found'
s = s.replace(old, '<div class="lg" style="left:120px;top:1330px;width:840px;height:110px;border-radius:999px">', 1)
s = s.replace('</style>', LG + '</style>', 1)
open(f'{W}/frames/V13_V7_F13.html', 'w').write(s)

# S21 — message card → liquid glass (white text, glass Reply button)
s = open(f'{W}/frames/V7_F14.html').read()
s = s.replace('<div class="abs" style="left:150px;top:1040px;width:780px;height:300px;border-radius:40px;background:#FFFFFF;box-shadow:0 30px 60px rgba(0,0,0,.45),0 0 40px rgba(128,80,232,.45);color:#190D32">',
              '<div class="lg" style="left:150px;top:1040px;width:780px;height:300px;border-radius:48px;color:#fff;text-shadow:0 1px 6px rgba(0,0,0,.3)">', 1)
s = s.replace('color:#5c5560', 'color:rgba(255,255,255,.85)').replace('background:#190D32;color:#fff;display:flex', 'background:rgba(255,255,255,.18);border:1.5px solid rgba(255,255,255,.5);color:#fff;display:flex')
s = s.replace('</style>', LG + '</style>', 1)
open(f'{W}/frames/V13_V7_F14.html', 'w').write(s)
print('ok')
