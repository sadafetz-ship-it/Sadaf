#!/usr/bin/env python3
"""v15: NEW liquid glass (user's 2nd reference “Liquid Glass in 15 seconds”): a thick clear slab that MAGNIFIES what is behind it
and BENDS it at the rim, bright bevel highlights, bold white text. Replaces the frosted .lg panels on S10 / S20 / S21,
and S15 gets the ATM-card layout back as two glass sound-design cards with the Figma AI objects."""
import sys, re
W = sys.argv[1]
ST = f'file://{W}/stills'; FA = f'file://{W}/figma_ai'

LG2 = """
.lg2{position:absolute;overflow:hidden;border:2px solid rgba(255,255,255,.8);
  box-shadow:inset 0 2px 1px rgba(255,255,255,.95),inset 0 -2px 2px rgba(255,255,255,.6),inset 0 18px 28px -14px rgba(255,255,255,.45),
             inset 0 -30px 40px -20px rgba(255,255,255,.35),inset 0 0 0 1px rgba(0,0,0,.08),0 26px 50px rgba(0,0,0,.42)}
.lg2::after{content:'';position:absolute;inset:0;border-radius:inherit;pointer-events:none;
  background:linear-gradient(168deg,rgba(255,255,255,.38) 0%,rgba(255,255,255,0) 28%,rgba(255,255,255,0) 72%,rgba(255,255,255,.2) 100%)}
.lg2 .t,.lg2 .t *{color:#fff}
"""

def magnifier(src, L, T, w, h, scale=1.14, rim=1.38, extra=''):
    """Content behind the card, magnified in the middle and bent harder at the rim (like thick glass)."""
    ox, oy = L + w / 2, T + h / 2
    def im(s, f):
        return (f'<img src="{src}" style="position:absolute;left:{-L}px;top:{-T}px;width:1080px;height:1920px;max-width:none;'
                f'transform-origin:{ox:.0f}px {oy:.0f}px;transform:scale({s});filter:{f}">')
    return (f'<div style="position:absolute;inset:0;border-radius:inherit;overflow:hidden">{im(scale, "blur(1px) saturate(1.35) brightness(.95)")}{extra}</div>'
            f'<div style="position:absolute;inset:0;border-radius:inherit;padding:16px;-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);'
            f'-webkit-mask-composite:xor;mask-composite:exclude;overflow:hidden">{im(rim, "blur(2px) saturate(1.5) brightness(1.15)")}</div>'
            f'<div style="position:absolute;inset:0;border-radius:inherit;background:linear-gradient(180deg,rgba(18,10,6,.38),rgba(18,10,6,.08) 62%,rgba(255,255,255,.06))"></div>')

def upgrade(name_in, name_out, still):
    s = open(f'{W}/frames/{name_in}.html').read()
    def rep(m):
        style = m.group(1)
        g = {k: float(v) for k, v in re.findall(r'(left|top|width|height):(-?[\d.]+)px', style)}
        return f'<div class="lg2" style="{style}">' + magnifier(f'{ST}/{still}.png', g['left'], g['top'], g['width'], g['height'])
    s, n = re.subn(r'<div class="lg" style="([^"]*)">', rep, s)
    s = s.replace('</style>', LG2 + '</style>', 1)
    # card children sit above the glass layers
    s = s.replace('<div class="lg2"', '<div class="lg2"', 1)
    open(f'{W}/frames/{name_out}.html', 'w').write(s)
    return n

print('S10', upgrade('V13_V7_F6', 'V15_V7_F6', 'F6'))
print('S20', upgrade('V13_V7_F13', 'V15_V7_F13', 'F13'))
print('S21', upgrade('V13_V7_F14', 'V15_V7_F14', 'F14'))

# S15 — ATM-card layout back, as thick liquid-glass sound-design cards over a warm gold backdrop, Figma AI objects popping out
bg_css = ('radial-gradient(38% 26% at 18% 16%,rgba(255,196,64,.85),transparent 70%),radial-gradient(40% 28% at 86% 84%,rgba(255,140,60,.75),transparent 70%),'
          'radial-gradient(30% 22% at 80% 22%,rgba(255,220,120,.55),transparent 70%),radial-gradient(70% 50% at 45% 50%,#FFFFFF,#FFF9EC 55%,#FBEFD2)')
open(f'{W}/frames/s15_bg.html', 'w').write(f'<!doctype html><html><body style="margin:0;width:1080px;height:1920px;background:{bg_css}"></body></html>')

def card(x, y, w, h, rot, title, number, obj, ox, oy, ow, orot, tl=40):
    return (f'<div class="lg2" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:42px;transform:rotate({rot}deg)">'
            + magnifier(f'file://{W}/frames/s15_bg.png', x, y, w, h, 1.18, 1.45).replace('rgba(18,10,6,.38),rgba(18,10,6,.08) 62%,rgba(255,255,255,.06)', 'rgba(214,140,20,.42),rgba(240,170,40,.22) 55%,rgba(255,236,190,.30)').replace('blur(2px) saturate(1.5) brightness(1.15)','blur(2px) saturate(1.6) brightness(.78)') +
            f'<div class="t" style="position:absolute;left:{tl}px;top:34px;z-index:6;font:800 52px Inter;letter-spacing:-1.5px;line-height:1;text-shadow:0 2px 10px rgba(120,70,0,.45)">{title}</div>'
            f'<div style="position:absolute;left:{tl}px;top:140px;z-index:6;width:74px;height:56px;border-radius:12px;background:linear-gradient(135deg,#FFF1BF,#E2A93A);box-shadow:inset 0 1px 0 #fff"></div>'
            f'<div class="t" style="position:absolute;left:{tl}px;bottom:34px;z-index:6;font:600 34px Inter;letter-spacing:7px;text-shadow:0 2px 8px rgba(120,70,0,.45)">{number}</div></div>'
            f'<img src="{FA}/{obj}_cut.png" style="position:absolute;left:{ox}px;top:{oy}px;width:{ow}px;transform:rotate({orot}deg);filter:drop-shadow(0 30px 36px rgba(150,95,0,.35))">')

INK = '#190D32'
body = (f'<div class="abs" style="inset:0;background:{bg_css}"></div>'
        + card(-110, 170, 620, 380, -24, 'Sound<br>Design', 'SFX · 0200', 'headphones', 360, 20, 300, -14, 150)
        + card(560, 1360, 620, 380, 22, 'Pro<br>Pack', 'MIX · 2026', 'mic', 400, 1290, 210, -16) +
        f'<div class="abs" style="left:60px;top:830px"><div style="font:600 64px Inter;color:{INK};letter-spacing:-1.5px">Let\'s</div>'
        f'<div style="font:800 230px Inter;color:{INK};letter-spacing:-12px;line-height:.86">level up</div>'
        f'<div style="margin:14px 0 0 300px"><span style="display:inline-block;padding:8px 30px;border-radius:999px;background:linear-gradient(90deg,#F2B536,#E89A1E);'
        f'font:600 44px Inter;color:#fff;box-shadow:0 8px 20px rgba(200,120,0,.35)">your videos</span></div></div>')
src14 = open(f'{W}/frames/V14_V8_F20.html').read()
head = src14[:src14.index('<body>') + 6]
html = head.replace('</style>', LG2 + '</style>', 1) + body + '<div class="tag">V8_F20 · 21.00s · liquid-glass ATM cards + Figma AI objects</div></body></html>'
open(f'{W}/frames/V15_V8_F20.html', 'w').write(html)
print('ok')
