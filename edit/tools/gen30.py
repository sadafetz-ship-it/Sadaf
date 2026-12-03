#!/usr/bin/env python3
"""Glass v4 — built to copy the circled “Trial edit” card exactly:
 neon rim (2 px line + outer and inner glow, brightest along the bottom), see-through body (light blur only),
 handle + thin ×, dark icon tile, small solid tag, smaller title with a soft glow, row with a glowing-outlined icon tile and a small tag,
 slim rounded buttons: dark “deny” + solid glowing “accept”. Accent A = palette yellow (or lime for a comparison)."""
import runpy, sys, re
W = sys.argv[1]
sys.argv = ['gen7.py', W]
g7 = runpy.run_path(f'{W}/tools/gen7.py')
CSS, CSS6, talk, caption, lockup, ic, PH = g7['CSS'], g7['CSS6'], g7['talk'], g7['caption'], g7['lockup'], g7['ic'], g7['PH']

def tg3_css(A):
    r, g, b = A
    a = lambda o: f'rgba({r},{g},{b},{o})'
    return f"""
.tg3{{position:absolute;overflow:hidden;-webkit-backdrop-filter:blur(12px) saturate(1.3);backdrop-filter:blur(12px) saturate(1.3);
  background:linear-gradient(180deg,{a(.10)},{a(.24)}),linear-gradient(180deg,rgba(18,20,8,.30),rgba(8,10,4,.38));border:1.5px solid rgba(255,255,255,.22);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.22),0 24px 50px rgba(0,0,0,.35)}}
.tg3::before{{content:'';position:absolute;inset:0;border-radius:inherit;pointer-events:none;
  background:none}}
.tg3 .hd{{position:absolute;left:50%;top:14px;width:46px;height:5px;margin-left:-23px;border-radius:3px;background:rgba(255,255,255,.75)}}
.tg3 .x{{position:absolute;right:22px;top:8px;font:200 34px Inter;color:rgba(255,255,255,.75)}}
.tg3 .tile{{position:absolute;border-radius:18px;background:linear-gradient(160deg,#2b2b2b,#0b0b0b);border:1px solid rgba(255,255,255,.18);display:flex;align-items:center;justify-content:center;overflow:hidden}}
.tg3 .gtile{{position:absolute;border-radius:16px;border:2px solid {a(.85)};box-shadow:0 0 12px {a(.6)},inset 0 0 10px {a(.35)};background:rgba(0,0,0,.25);display:flex;align-items:center;justify-content:center;overflow:hidden}}
.tg3 .chip3{{position:absolute;padding:2px 10px;border-radius:5px;background:{a(1)};color:#141005;font:700 15px Inter;letter-spacing:.5px}}
.tg3 .ttl3{{position:absolute;left:0;right:0;text-align:center;font:700 36px Inter;letter-spacing:-.8px;color:#fff;text-shadow:0 0 14px {a(.55)}}}
.tg3 .b3{{position:absolute;height:54px;border-radius:14px;display:flex;align-items:center;justify-content:center;font:600 20px Inter}}
.tg3 .no3{{background:rgba(0,0,0,.6);color:rgba(255,255,255,.6)}}
.tg3 .yes3{{background:{a(1)};color:#141005;box-shadow:0 0 16px {a(.9)},0 0 40px {a(.45)}}}
"""

def card(x, y, w, h, icon, tag, title, row_icon, l1, l2, rtag, no, yes):
    return (f'<div class="tg3" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:34px"><div class="hd"></div><div class="x">×</div>'
            f'<div class="tile" style="left:{w//2-42}px;top:40px;width:84px;height:84px">{icon}</div>'
            f'<div class="chip3" style="left:50%;top:114px;transform:translateX(-50%)">{tag}</div>'
            f'<div class="ttl3" style="top:146px">{title}</div>'
            f'<div class="gtile" style="left:40px;top:216px;width:74px;height:74px">{row_icon}</div>'
            f'<div style="position:absolute;left:134px;top:224px;font:600 26px Inter;color:#fff">{l1}</div>'
            f'<div style="position:absolute;left:134px;top:260px;font:400 19px Inter;color:rgba(255,255,255,.62)">{l2}</div>'
            f'<div class="chip3" style="right:40px;top:242px">{rtag}</div>'
            f'<div class="b3 no3" style="left:40px;top:{h-80}px;width:{int((w-96)*0.44)}px">{no}</div>'
            f'<div class="b3 yes3" style="right:40px;top:{h-80}px;width:{int((w-96)*0.56)}px">{yes}</div></div>' + hotrim(x, y, w, h, 34))

HOT = ('conic-gradient(from 0deg,rgba(255,208,0,0) 0deg,rgba(255,208,0,.55) 48deg,rgba(255,208,0,0) 80deg,rgba(255,208,0,0) 135deg,'
       'rgba(255,208,0,1) 165deg,rgba(255,230,90,1) 190deg,rgba(255,208,0,.9) 232deg,rgba(255,208,0,0) 262deg,rgba(255,208,0,0) 292deg,'
       'rgba(255,208,0,.6) 312deg,rgba(255,208,0,0) 336deg)')
def hotrim(x, y, w, h, r):
    ring = (f'<div style="position:absolute;inset:0;border-radius:{r}px;padding:3px;background:{HOT};'
            f'-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude"></div>')
    box = f'position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{r}px;pointer-events:none'
    return (f'<div style="{box};filter:blur(14px);opacity:.95">{ring}</div><div style="{box};filter:blur(5px)">{ring}</div><div style="{box}">{ring}</div>')

thumb = lambda n, s: f'<img src="{PH}/{n}.jpg" style="width:{s}px;height:{s}px;object-fit:cover">'
caret = '<span style="display:inline-block;width:4px;height:40px;background:#fff;margin-left:5px;vertical-align:-5px;box-shadow:0 0 8px #fff"></span>'

def page(name, body, label, A):
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}{tg3_css(A)}</style></head><body>{body}<div class="tag">{label}</div></body></html>'
    open(f'{W}/frames/{name}.html', 'w').write(html)

YEL, LIME = (255, 208, 0), (212, 255, 58)
c20 = lambda: card(220, 1010, 640, 420, thumb('headphones_mic', 92), 'NEW', 'The exact video', thumb('headphones_mic', 74), 'Sound design', 'sent to you · watch now', 'FREE', 'Later', 'Watch')
for nm, A in (('V30_V7_F14_S', YEL), ('V30L_V7_F14_S', LIME)):
    page(nm, talk(14, over=c20(), cap=caption("and I'll send it to you", heavy="right now.", bottom=150)), 'F14 · Trial-edit glass v4', A)
c19 = card(220, 1020, 640, 420, ic('chat', 54, '#FFFFFF'), 'COMMENT', 'effects' + caret, ic('send', 40, '#FFFFFF'), 'Get the video', 'comment the word below', 'DM', 'Skip', 'Send')
page('V30_V7_F13_S', talk(13, behind=lockup('Effects', 'JUST COMMENT SOME', 60, 110, 290, tuck=0.0) + g7['orbitsvg'], over=g7['icons'] + c19, cap=''), 'F13 · Trial-edit glass v4', YEL)

# calendar: same glass on its own content
s = open(f'{W}/frames/V19_V8_F18.html').read()
MAG = re.compile(r'<div style="position:absolute;inset:0;border-radius:inherit;overflow:hidden">.*?</div>'
                 r'<div style="position:absolute;inset:0;border-radius:inherit;padding:16px.*?</div>'
                 r'<div style="position:absolute;inset:0;border-radius:inherit;background:linear-gradient\(180deg,rgba\(18,10,6.*?</div>', re.S)
s = MAG.sub('', s).replace('<div class="lg2" style="left:170px;top:1060px;width:740px;height:430px;border-radius:48px">',
                           '<div class="tg3" style="left:170px;top:1060px;width:740px;height:430px;border-radius:34px"><div class="hd"></div><div class="x">×</div>', 1)
s = s.replace('<div class="tag">', hotrim(170, 1060, 740, 430, 34) + '<div class="tag">', 1)
s = s.replace('</style>', tg3_css(YEL) + '</style>', 1)
open(f'{W}/frames/V30_V8_F18_S.html', 'w').write(s)
print('ok')
