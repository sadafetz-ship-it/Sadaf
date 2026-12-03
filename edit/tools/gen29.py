#!/usr/bin/env python3
"""Glass matched to the user's circled “Trial edit” card:
 - a big soft coloured light BEHIND the card (environment glow), so the frosted glass picks the colour up;
 - frosted tinted body (backdrop blur 26 + saturate), thin light border, top highlight;
 - layout: handle + × · centred app icon · small tag · centred bold title · inner rounded row (icon, 2 lines, tag) · dark pill + bright glowing pill.
S21 message card, S20 comment card, S09 calendar (same glass)."""
import runpy, sys, re
W = sys.argv[1]
sys.argv = ['gen7.py', W]
g7 = runpy.run_path(f'{W}/tools/gen7.py')
CSS, CSS6, talk, caption, lockup, ic = g7['CSS'], g7['CSS6'], g7['talk'], g7['caption'], g7['lockup'], g7['ic']
PH = g7['PH']

TG2 = """
.tg2{position:absolute;overflow:hidden;-webkit-backdrop-filter:blur(26px) saturate(1.7) brightness(1.08);backdrop-filter:blur(26px) saturate(1.7) brightness(1.08);
  background:linear-gradient(180deg,rgba(44,42,10,.62),rgba(10,10,4,.80));border:1.5px solid rgba(255,255,255,.24);
  box-shadow:inset 0 1.5px 0 rgba(255,255,255,.38),inset 0 0 50px rgba(255,220,60,.10),0 0 40px rgba(255,214,0,.28),0 30px 60px rgba(0,0,0,.45)}
.tg2 .hd{position:absolute;left:50%;top:14px;width:60px;height:6px;margin-left:-30px;border-radius:3px;background:rgba(255,255,255,.55)}
.tg2 .x{position:absolute;right:26px;top:14px;font:300 34px Inter;color:rgba(255,255,255,.65)}
.tg2 .row{position:absolute;border-radius:24px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.13);box-shadow:inset 0 1px 0 rgba(255,255,255,.12)}
.tg2 .tg2tag{position:absolute;padding:3px 12px;border-radius:7px;background:#FFE23A;color:#141005;font:800 18px Inter;letter-spacing:1px}
.tg2 .btn{position:absolute;height:74px;border-radius:999px;display:flex;align-items:center;justify-content:center;font:700 28px Inter}
.tg2 .no{background:rgba(0,0,0,.48);color:rgba(255,255,255,.72);border:1px solid rgba(255,255,255,.08)}
.tg2 .yes{background:linear-gradient(180deg,#FFF07A,#FFD000);color:#141005;box-shadow:0 0 26px rgba(255,214,0,.85),0 0 60px rgba(255,200,0,.45)}
.tg2 .t{color:#fff}
"""

def glow(x, y, w, h, k=1.0):
    return (f'<div class="abs" style="left:{x-int(220*k)}px;top:{y-int(190*k)}px;width:{w+int(440*k)}px;height:{h+int(380*k)}px;border-radius:50%;'
            f'background:radial-gradient(closest-side,rgba(255,220,40,.55),rgba(255,196,0,.32) 55%,rgba(255,170,0,0) 100%);filter:blur(40px)"></div>')

def card(x, y, w, h, icon_html, tag, title, row_icon_html, l1, l2, rtag, no, yes):
    return (glow(x, y, w, h) +
            f'<div class="tg2" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:46px"><div class="hd"></div><div class="x">×</div>'
            f'<div style="position:absolute;left:50%;top:52px;width:104px;height:104px;margin-left:-52px;border-radius:28px;overflow:hidden;'
            f'background:linear-gradient(135deg,#2a2a2a,#0c0c0c);border:1.5px solid rgba(255,255,255,.25);display:flex;align-items:center;justify-content:center;box-shadow:0 8px 20px rgba(0,0,0,.4)">{icon_html}</div>'
            f'<div class="tg2tag" style="left:50%;top:166px;transform:translateX(-50%)">{tag}</div>'
            f'<div class="t" style="position:absolute;left:0;right:0;top:210px;text-align:center;font:800 44px Inter;letter-spacing:-1px">{title}</div>'
            f'<div class="row" style="left:34px;right:34px;top:292px;height:118px">'
            f'<div style="position:absolute;left:22px;top:22px;width:74px;height:74px;border-radius:18px;overflow:hidden;background:rgba(255,255,255,.1);display:flex;align-items:center;justify-content:center">{row_icon_html}</div>'
            f'<div class="t" style="position:absolute;left:116px;top:24px;font:700 32px Inter">{l1}</div>'
            f'<div style="position:absolute;left:116px;top:66px;font:400 24px Inter;color:rgba(255,255,255,.7)">{l2}</div>'
            f'<div class="tg2tag" style="right:22px;top:44px">{rtag}</div></div>'
            f'<div class="btn no" style="left:34px;top:{h-108}px;width:{(w-88)//2}px">{no}</div>'
            f'<div class="btn yes" style="right:34px;top:{h-108}px;width:{(w-88)//2}px">{yes}</div></div>')

thumb = lambda n, s: f'<img src="{PH}/{n}.jpg" style="width:{s}px;height:{s}px;object-fit:cover">'

def page(name, body, label):
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}{TG2}</style></head><body>{body}<div class="tag">{label}</div></body></html>'
    open(f'{W}/frames/{name}.html', 'w').write(html)

# S21 — message card in the Trial-edit layout
c21 = card(170, 930, 740, 560, thumb('headphones_mic', 104), 'NEW', 'The exact video', thumb('headphones_mic', 74),
           'Sound design', 'sent to you · watch now', 'FREE', 'Later', 'Watch')
page('V29_V7_F14_S', talk(14, over=c21, cap=caption("and I'll send it to you", heavy='right now.', bottom=200)), 'F14 · 29.10s · Trial-edit glass message card')

# S20 — comment card in the Trial-edit layout (title types “effects”)
caret = '<span style="display:inline-block;width:5px;height:50px;background:#FFE23A;margin-left:6px;vertical-align:-6px;box-shadow:0 0 10px #FFE23A"></span>'
c20 = card(170, 1000, 740, 560, ic('chat', 60, '#FFFFFF'), 'COMMENT', 'effects' + caret, ic('send', 46, '#FFE23A'),
           'Get the video', 'comment the word below', 'DM', 'Skip', 'Send')
behind = lockup('Effects', 'JUST COMMENT SOME', 60, 110, 290, tuck=0.0) + g7['orbitsvg']
page('V29_V7_F13_S', talk(13, behind=behind, over=g7['icons'] + c20, cap=''), 'F13 · 27.60s · Effects + Trial-edit glass comment card')

# S09 — calendar keeps its content, restyled to the same glass + glow behind it
s = open(f'{W}/frames/V19_V8_F18.html').read()
MAG = re.compile(r'<div style="position:absolute;inset:0;border-radius:inherit;overflow:hidden">.*?</div>'
                 r'<div style="position:absolute;inset:0;border-radius:inherit;padding:16px.*?</div>'
                 r'<div style="position:absolute;inset:0;border-radius:inherit;background:linear-gradient\(180deg,rgba\(18,10,6.*?</div>', re.S)
s = MAG.sub('', s)
s = s.replace('<div class="lg2" style="left:170px;top:1060px;width:740px;height:430px;border-radius:48px">',
              glow(170, 1060, 740, 430, .8) + '<div class="tg2" style="left:170px;top:1060px;width:740px;height:430px;border-radius:46px"><div class="hd"></div><div class="x">×</div>', 1)
s = s.replace('</style>', TG2 + '</style>', 1)
open(f'{W}/frames/V29_V8_F18_S.html', 'w').write(s)
print('ok')
