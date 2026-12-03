#!/usr/bin/env python3
"""Improve S15–S18 (user): consistent with the current system — solid-colour words, script+Inter lockups,
Trial-edit glass (tg3 + yellow hotspot rim), nothing on the face."""
import runpy, sys, math, json
W = sys.argv[1]
sys.argv = ['gen30.py', W]
g30 = runpy.run_path(f'{W}/tools/gen30.py'); g7 = g30['g7']
CSS, CSS6, talk, caption, lockup, checker, ic, PH = g7['CSS'], g7['CSS6'], g7['talk'], g7['caption'], g7['lockup'], g7['checker'], g7['ic'], g7['PH']
tg3_css, hotrim, thumb, YEL = g30['tg3_css'], g30['hotrim'], g30['thumb'], g30['YEL']
sh = json.load(open(f'{W}/tools/shades.json'))
ST = f'file://{W}/stills'

def page(name, body, label):
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}{tg3_css(YEL)}</style></head><body>{body}<div class="tag">{label}</div></body></html>'
    open(f'{W}/frames/{name}.html', 'w').write(html)

def curve(cx, cy, r, words, fs, start, sweep, uid):
    a0, a1 = math.radians(start), math.radians(start + sweep)
    d = f'M{cx+r*math.cos(a0):.0f} {cy+r*math.sin(a0):.0f} A{r} {r} 0 0 1 {cx+r*math.cos(a1):.0f} {cy+r*math.sin(a1):.0f}'
    spans = ' '.join(f'<tspan fill="{c}">{t}</tspan>' for t, c in words)
    return (f'<svg class="abs" style="left:0;top:0;overflow:visible" width="1080" height="1920"><defs><path id="{uid}" d="{d}"/></defs>'
            f'<text style="font-family:Antonio;font-weight:700;font-size:{fs}px;letter-spacing:3px;filter:drop-shadow(0 3px 6px rgba(0,0,0,.6))">'
            f'<textPath href="#{uid}" startOffset="50%" text-anchor="middle" xml:space="preserve">{spans}</textPath></text></svg>')

def glass_circle(cx, cy, r):
    """Clear glass disc in the Trial-edit glass (light frost + thin rim) with yellow hotspot glow on its rim."""
    return (f'<div class="tg3" style="left:{cx-r}px;top:{cy-r}px;width:{2*r}px;height:{2*r}px;border-radius:50%;'
            f'background:linear-gradient(180deg,rgba(255,208,0,.06),rgba(255,208,0,.16)),rgba(10,10,4,.18)"></div>' + hotrim(cx - r, cy - r, 2 * r, 2 * r, r))

# ---------- S15 “…get to a new level.” ----------
bar = ('<div style="position:absolute;left:134px;right:40px;top:262px;height:12px;border-radius:6px;background:rgba(255,255,255,.15)">'
       '<div style="width:100%;height:100%;border-radius:6px;background:#FFD000;box-shadow:0 0 12px rgba(255,208,0,.9)"></div></div>')
x, y, w, h = 220, 1060, 640, 420
lvl = (f'<div class="tg3" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:34px"><div class="hd"></div><div class="x">×</div>'
       f'<div class="tile" style="left:{w//2-42}px;top:40px;width:84px;height:84px">{ic("wave", 60, "#FFD000")}</div>'
       f'<div class="chip3" style="left:50%;top:114px;transform:translateX(-50%)">LEVEL 2</div>'
       f'<div class="ttl3" style="top:146px">Level up</div>'
       f'<div class="gtile" style="left:40px;top:216px;width:74px;height:74px">{ic("star", 40, "#FFD000")}</div>'
       f'<div style="position:absolute;left:134px;top:222px;font:600 24px Inter;color:#fff">Sound design unlocked</div>'
       f'<div class="chip3" style="right:40px;top:222px">100%</div>' + bar +
       f'<div class="b3 no3" style="left:40px;top:{h-80}px;width:{int((w-96)*0.44)}px">Later</div>'
       f'<div class="b3 yes3" style="right:40px;top:{h-80}px;width:{int((w-96)*0.56)}px">Claim</div></div>' + hotrim(x, y, w, h, 34))
page('V31_V7_F10_S', talk(10, behind=lockup('new level', 'YOUR VIDEOS GET TO A', 30, 140, 230), over=lvl, cap=''),
     'F10 · 22.30s · lockup + level-up glass card')

# ---------- S16 “I want to share with you the exact same…” ----------
panel = (f'<div class="abs" style="left:0;top:0;width:1080px;height:1020px;background:#FFD000;clip-path:polygon(0 0,100% 0,100% 86%,0 100%);'
         f'box-shadow:0 0 80px rgba(255,208,0,.5)"></div>'
         f'<div class="abs" style="left:60px;top:150px"><div style="font:700 42px Inter;letter-spacing:6px;color:#141005">I WANT TO SHARE WITH YOU</div>'
         f'<div style="font-family:Pinyon;font-size:170px;line-height:1.15;color:#141005;margin-top:-6px">the exact same</div></div>')
page('V31_V8_F21_S', talk(21, behind=panel, over=checker(880, 1100), cap=''), 'F21 · 23.40s · solid yellow panel + font pair')

# ---------- S17 “…the exact same video” ----------
cx, cy, r = 540, 1440, 360
phone = f'''<div class="abs" style="left:380px;top:1135px;width:320px;height:620px;border-radius:58px;padding:9px;transform:rotate(-6deg);
  background:linear-gradient(135deg,#d9d9d9,#7a7a7a 40%,#e8e8e8 60%,#8a8a8a);box-shadow:0 30px 60px rgba(0,0,0,.55),0 0 0 1px rgba(0,0,0,.6)">
  <div style="width:100%;height:100%;border-radius:50px;background:#050505;overflow:hidden;position:relative">
    <div style="position:absolute;left:50%;top:14px;width:96px;height:28px;margin-left:-48px;border-radius:14px;background:#000;z-index:3"></div>
    <img src="{PH}/headphones_mic.jpg" style="position:absolute;left:0;top:0;width:100%;height:62%;object-fit:cover">
    <div style="position:absolute;left:0;right:0;top:44%;height:18%;background:linear-gradient(180deg,transparent,#050505)"></div>
    <div style="position:absolute;left:50%;top:26%;width:76px;height:76px;margin-left:-38px;border-radius:50%;background:rgba(255,255,255,.22);
      -webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);border:1.5px solid rgba(255,255,255,.5);display:flex;align-items:center;justify-content:center">{ic('play', 36, '#fff')}</div>
    <div style="position:absolute;left:22px;right:22px;top:66%;font:700 26px Inter;color:#fff">The exact video</div>
    <div style="position:absolute;left:22px;right:22px;top:72%;font:400 17px Inter;color:rgba(255,255,255,.6)">sound design · 12:48</div>
    <div style="position:absolute;left:22px;right:22px;top:80%;height:6px;border-radius:3px;background:rgba(255,255,255,.2)"><div style="width:6%;height:100%;border-radius:3px;background:#FFD000"></div></div>
  </div></div>'''
c = sh['V7_F11']
page('V31_V7_F11_S', talk(11, over=glass_circle(cx, cy, r) + phone + curve(cx, cy, r + 40, [('THE EXACT', c['light']), ('SAME', c['accent']), ('VIDEO', c['light'])], 80, 207, 126, 'c17'), cap=''),
     'F11 · 24.40s · phone in glowing glass circle')

# ---------- S18 “…helped me master these skills.” ----------
cx, cy, r = 540, 1360, 270
c = sh['V7_F12']
chips = ''.join(f'<div class="tg3" style="left:{x}px;top:{y}px;padding:12px 22px;border-radius:999px;font:600 26px Inter;color:#fff;white-space:nowrap">{t}</div>'
                for x, y, t in [(30, 1300, 'Risers'), (850, 1300, 'Foley'), (40, 1560, 'Whooshes'), (840, 1560, 'Mixing')])
skills = f'<div class="abs" style="left:0;right:0;top:{cy-130}px;text-align:center"><span class="ttl" style="position:relative;font-family:Pinyon;font-weight:400;letter-spacing:0;line-height:1.2;font-size:200px;padding:0 50px">Skills</span></div>'
page('V31_V7_F12_S', talk(12, over=glass_circle(cx, cy, r) + skills + chips + curve(cx, cy, r + 40, [('HELPED ME', c['light']), ('MASTER', c['accent']), ('THESE', c['light'])], 66, 192, 156, 'c18'), cap=''),
     'F12 · 26.30s · Skills in glowing glass circle + skill chips')
print('ok')
