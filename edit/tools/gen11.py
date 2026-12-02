#!/usr/bin/env python3
"""v11 S15: keep the circled V05 “Let's rebuild” STYLE (white/cream explainer, heavy word, gold pill, glossy gold objects flying in
from the corners) but swap the reference's credit cards for sound-design objects: gold headphones, microphone, waveform coin, mixer knob."""
import runpy, sys
W = sys.argv[1]
sys.argv = ['gen9.py', W]
g9 = runpy.run_path(f'{W}/tools/gen9.py'); g7 = g9['g7']
CSS, CSS6, INK = g7['CSS'], g7['CSS6'], g7['INK']

GOLD = '''<defs>
 <linearGradient id="gd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF1BF"/><stop offset=".35" stop-color="#F4BE45"/><stop offset=".65" stop-color="#C98512"/><stop offset="1" stop-color="#FFD86E"/></linearGradient>
 <linearGradient id="gd2" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#B87510"/><stop offset=".5" stop-color="#FFE08A"/><stop offset="1" stop-color="#D99A22"/></linearGradient>
 <radialGradient id="hl" cx=".3" cy=".25" r=".6"><stop offset="0" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>'''

def obj(svg, x, y, w, rot, blur=0):
    return (f'<svg class="abs" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate({rot}deg);filter:blur({blur}px) drop-shadow(0 30px 40px rgba(160,100,0,.35))" '
            f'viewBox="0 0 400 400">{GOLD}{svg}</svg>')

headphones = ('<path d="M70 230 C70 90 330 90 330 230" fill="none" stroke="url(#gd)" stroke-width="34" stroke-linecap="round"/>'
              '<path d="M70 230 C70 100 330 100 330 230" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="6"/>'
              '<rect x="30" y="200" width="90" height="150" rx="40" fill="url(#gd2)"/><rect x="280" y="200" width="90" height="150" rx="40" fill="url(#gd2)"/>'
              '<rect x="30" y="200" width="90" height="150" rx="40" fill="url(#hl)"/><rect x="280" y="200" width="90" height="150" rx="40" fill="url(#hl)"/>'
              '<rect x="108" y="222" width="22" height="106" rx="10" fill="#9C6008"/><rect x="270" y="222" width="22" height="106" rx="10" fill="#9C6008"/>')
mic = ('<rect x="135" y="30" width="130" height="200" rx="65" fill="url(#gd)"/><rect x="135" y="30" width="130" height="200" rx="65" fill="url(#hl)"/>'
       + ''.join(f'<line x1="150" y1="{y}" x2="250" y2="{y}" stroke="#A86A0C" stroke-width="5" stroke-opacity=".7"/>' for y in range(70, 200, 22)) +
       '<path d="M100 160 C100 280 300 280 300 160" fill="none" stroke="url(#gd2)" stroke-width="22" stroke-linecap="round"/>'
       '<rect x="188" y="262" width="24" height="80" fill="url(#gd2)"/><rect x="120" y="335" width="160" height="30" rx="15" fill="url(#gd)"/>')
coin = ('<circle cx="200" cy="200" r="170" fill="url(#gd)"/><circle cx="200" cy="200" r="140" fill="none" stroke="#B87510" stroke-width="8" stroke-opacity=".6"/>'
        + ''.join(f'<rect x="{104+i*24}" y="{200-h/2}" width="14" height="{h}" rx="7" fill="#8C5506" fill-opacity=".85"/>' for i, h in enumerate([40, 80, 130, 190, 120, 160, 90, 50, 30])) +
        '<circle cx="200" cy="200" r="170" fill="url(#hl)"/>')
knob = ('<circle cx="200" cy="200" r="160" fill="url(#gd2)"/>'
        + ''.join(f'<line x1="{200+150*__import__("math").cos(a/57.3):.0f}" y1="{200+150*__import__("math").sin(a/57.3):.0f}" x2="{200+168*__import__("math").cos(a/57.3):.0f}" y2="{200+168*__import__("math").sin(a/57.3):.0f}" stroke="#8C5506" stroke-width="7"/>' for a in range(0, 360, 15)) +
        '<circle cx="200" cy="200" r="120" fill="url(#gd)"/><rect x="192" y="95" width="16" height="70" rx="8" fill="#6E4204"/><circle cx="200" cy="200" r="120" fill="url(#hl)"/>')

body = (f'<div class="abs" style="inset:0;background:radial-gradient(70% 50% at 45% 50%,#FFFFFF,#FFF9EC 55%,#FBEFD2)"></div>'
        + obj(headphones, -80, 90, 520, -24) + obj(mic, 690, 1400, 420, 22, 2) + obj(coin, 760, 330, 230, 14) + obj(knob, 70, 1520, 200, -10, 3) +
        f'<div class="abs" style="left:60px;top:830px"><div style="font:600 64px Inter;color:{INK};letter-spacing:-1.5px">Let\'s</div>'
        f'<div style="font:800 230px Inter;color:{INK};letter-spacing:-12px;line-height:.86">level up</div>'
        f'<div style="margin:14px 0 0 300px"><span style="display:inline-block;padding:8px 30px;border-radius:999px;background:linear-gradient(90deg,#F2B536,#E89A1E);'
        f'font:600 44px Inter;color:#fff;box-shadow:0 8px 20px rgba(200,120,0,.35)">your videos</span></div></div>')
html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}</style></head><body>{body}<div class="tag">V8_F20 · 21.00s · white & gold explainer, sound objects</div></body></html>'
open(f'{W}/frames/V11_V8_F20.html', 'w').write(html)
print('ok')
