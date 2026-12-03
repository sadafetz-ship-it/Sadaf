#!/usr/bin/env python3
"""v22 — three user requests:
 1. S12 “The importance of sound designing” in the circled “This one tip / Will change your / Life” style: light studio backdrop,
    you cut out in front, pill + small line + HUGE word behind your head, little bubbles.
 2. Every glass panel → the circled “Trial edit” glowing glass card: dark frosted card, coloured glow halo, top handle + ×.
 3. Big display words get the circled red “Make better Scripts” effect: horizontal motion-blur trail, stair-step pixel clusters,
    small outline squares at the sides (done in-page with JS from each word's real box, so it fits any word)."""
import runpy, sys, re
W = sys.argv[1]
ST = f'file://{W}/stills'

SX_JS = """<script>
document.fonts.ready.then(()=>{
 const R=(s)=>{let x=Math.sin(s)*10000;return x-Math.floor(x)};
 document.querySelectorAll('[data-sx]').forEach((el,k)=>{
  const c=el.dataset.sx, dark=el.dataset.sxdark==='1', b=el.getBoundingClientRect();
  // motion-blur trail (ghost copies streaking to the right)
  el.style.filter=(el.style.filter||'')+` drop-shadow(34px 0 6px ${c}88) drop-shadow(72px 0 14px ${c}44)`;
  const cell=Math.max(16,Math.min(40,b.height*0.13)), pal=[c,c+'cc',c+'88','#ffffff'];
  const shapes=[[[0,0],[1,0],[1,1],[2,1]],[[0,0],[0,1],[1,1]],[[0,0],[1,0],[2,0],[2,1]],[[0,1],[1,1],[1,0]]];
  const anchors=[[b.right-cell*0.5,b.top-cell*1.6],[b.left+b.width*0.08,b.bottom+cell*0.2],[b.right+cell*0.3,b.bottom-cell*1.4],[b.left-cell*2.2,b.top+cell*0.2]];
  anchors.forEach((a,i)=>{const sh=shapes[(i+k)%4];sh.forEach(([dx,dy],j)=>{const p=document.createElement('div');const col=pal[(i+j+k)%3];
    p.style.cssText=`position:absolute;left:${a[0]+dx*cell}px;top:${a[1]+dy*cell}px;width:${cell}px;height:${cell}px;background:${col};box-shadow:0 0 ${cell*0.5}px ${col};opacity:${0.65+0.35*R(i*7+j+k)};z-index:30`;
    document.body.appendChild(p)})});
  if(el.dataset.sxnosq!=='1'){[[b.left-58,0],[b.right+30,0]].forEach(([x])=>{const q=document.createElement('div');
    q.style.cssText=`position:absolute;left:${x}px;top:${b.top+b.height/2-14}px;width:26px;height:26px;border:3px solid ${dark?'#5c5560':'rgba(244,238,255,.85)'};border-radius:4px;z-index:30`;
    document.body.appendChild(q)})}
 });
});
</script>"""

TG = """
.tg{position:absolute;overflow:hidden;-webkit-backdrop-filter:blur(20px) saturate(1.5);backdrop-filter:blur(20px) saturate(1.5);
  background:linear-gradient(180deg,rgba(46,36,10,.58),rgba(14,10,4,.78));
  border:1.5px solid rgba(255,226,120,.42);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.28),inset 0 0 0 1px rgba(255,255,255,.05),inset 0 -30px 50px -30px rgba(255,208,0,.25),
             0 0 50px rgba(255,208,0,.38),0 0 130px rgba(255,170,0,.28),0 24px 50px rgba(0,0,0,.45)}
.tg .hd{position:absolute;left:50%;top:10px;width:54px;height:6px;margin-left:-27px;border-radius:3px;background:rgba(255,255,255,.5)}
.tg .x{position:absolute;right:20px;top:10px;font:400 28px Inter;color:rgba(255,255,255,.6)}
"""

def add_sx(s):
    return s.replace('</body>', SX_JS + '</body>', 1)

def mark(src, out, pairs):
    s = open(f'{W}/frames/{src}.html').read()
    for a, b in pairs:
        assert a in s, (src, a[:60]); s = s.replace(a, b, 1)
    open(f'{W}/frames/{out}.html', 'w').write(add_sx(s))

# ---- 3. Scripts effect on the big words ----
mark('V9_V7_F2', 'V24_V7_F2', [('<div style="display:inline-block;font-family:Antonio;font-weight:700;font-size:330px', '<div data-sx="#FFB000" data-sxnosq="1" style="display:inline-block;font-family:Antonio;font-weight:700;font-size:330px')])
mark('V22_V7_F4', 'V24_V7_F4', [('<div style="display:inline-block;font-family:Antonio;font-weight:700;font-size:340px', '<div data-sx="#FFB000" data-sxnosq="1" style="display:inline-block;font-family:Antonio;font-weight:700;font-size:340px')])
mark('V10_V8_F17', 'V24_V8_F17', [('<div style="font-family:Antonio;font-weight:700;font-size:250px', '<div data-sx="#E8E8E8" style="display:inline-block;font-family:Antonio;font-weight:700;font-size:250px')])
mark('V11_V7_F8', 'V24_V7_F8', [('<div class="abs" style="left:270px;top:1350px;white-space:nowrap">', '<div class="abs" data-sx="#B72A06" style="left:270px;top:1350px;white-space:nowrap">')])
mark('V9_V7_F10', 'V24_V7_F10', [('<div class="abs" style="left:120px;top:1430px;white-space:nowrap">', '<div class="abs" data-sx="#FF9A3C" style="left:120px;top:1430px;white-space:nowrap">')])
mark('V18_V7_F6', 'V24_V7_F6', [('<div style="font:800 230px Inter;color:#190D32', '<div data-sx="#E8322A" data-sxdark="1" style="display:inline-block;font:800 230px Inter;color:#190D32')])

# ---- 2. Trial-edit glowing glass on every glass panel ----
LG3 = re.compile(r'<div class="lg3" style="([^"]*)"><svg width="0".*?</svg><img [^>]*><div class="rim"></div><div class="sheen"></div>', re.S)
def to_tg(src, out):
    s = open(f'{W}/frames/{src}.html').read()
    s, n = LG3.subn(lambda m: f'<div class="tg" style="{m.group(1)}"><div class="hd"></div><div class="x">×</div>', s)
    s = s.replace('</style>', TG + '</style>', 1)
    # Trial-edit buttons: dark “deny” + bright glowing “accept”
    s = s.replace('background:rgba(255,255,255,.18);border:1.5px solid rgba(255,255,255,.5);color:#fff;display:flex', 'background:rgba(0,0,0,.45);border:1px solid rgba(255,255,255,.12);color:rgba(255,255,255,.75);display:flex')
    open(f'{W}/frames/{out}.html', 'w').write(s); return n
print('tg', to_tg('V20_V8_F18', 'V24_V8_F18'), to_tg('V20_V7_F13', 'V24_V7_F13'), to_tg('V20_V7_F14', 'V24_V7_F14'))

# ---- 1. S12 in the “This one tip will change your Life” style ----
sys.argv = ['gen7.py', W]
g7 = runpy.run_path(f'{W}/tools/gen7.py')
CSS, CSS6 = g7['CSS'], g7['CSS6']
VIOLET, LILAC, MAG, INK = g7['VIOLET'], g7['LILAC'], g7['MAG'], g7['INK']
bubbles = ''.join(f'<div class="abs" style="left:{x}px;top:{y}px;width:{d}px;height:{d}px;border-radius:50%;border:3px solid #6b6470"></div>' for x, y, d in [(110, 430, 16), (86, 470, 26), (106, 520, 40)])
body = (f'<div class="abs" style="inset:0;background:radial-gradient(80% 60% at 50% 45%,#FAF9F7,#EEECE8 60%,#E2DFDA)"></div>'
        f'<div class="abs" style="left:170px;top:330px;padding:8px 36px 12px;border-radius:999px;background:linear-gradient(90deg,{LILAC},{VIOLET});'
        f'font:600 52px Inter;letter-spacing:-2px;color:{INK};box-shadow:0 10px 24px rgba(128,80,232,.25)">The importance of</div>'
        f'<div class="abs" style="left:250px;top:420px;font:500 64px Inter;letter-spacing:-2.5px;color:#1d1a1f">sound</div>'
        + bubbles +
        f'<div class="abs" data-sx="#FF5A3C" data-sxdark="1" style="left:160px;top:470px;font:800 250px Inter;letter-spacing:-13px;line-height:1;'
        f'background:linear-gradient(90deg,{VIOLET} 0%,#FF9A3C 55%,{MAG} 100%);-webkit-background-clip:text;color:transparent">design</div>'
        f'<div class="abs" style="left:240px;top:1840px;width:600px;height:60px;border-radius:50%;background:rgba(0,0,0,.18);filter:blur(22px)"></div>'
        f'<img src="{ST}/F7_full.png" style="position:absolute;left:97px;top:215px;width:886px;height:1575px;-webkit-mask-image:linear-gradient(180deg,#000 82%,transparent 100%);filter:drop-shadow(0 20px 30px rgba(0,0,0,.18))">')
html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}</style></head><body>{body}<div class="tag">F7 · 16.90s · “This one tip” style + Scripts effect</div></body></html>'
open(f'{W}/frames/V24_V7_F7.html', 'w').write(add_sx(html))
print('ok')

# ---- S12 v2 (user: “with the room background”): same layout on the real footage; “design” behind the head via the cut-out ----
talk = g7['talk']
bub2 = ''.join(f'<div class="abs" style="left:{x}px;top:{y}px;width:{d}px;height:{d}px;border-radius:50%;border:3px solid rgba(244,238,255,.85);filter:drop-shadow(0 2px 6px rgba(0,0,0,.5))"></div>' for x, y, d in [(110, 310, 16), (86, 350, 26), (106, 400, 40)])
front = (f'<div class="abs" style="left:170px;top:210px;padding:8px 36px 12px;border-radius:999px;background:linear-gradient(90deg,{LILAC},{VIOLET});'
         f'font:600 52px Inter;letter-spacing:-2px;color:{INK};box-shadow:0 10px 24px rgba(0,0,0,.35)">The importance of</div>'
         f'<div class="abs" style="left:250px;top:300px;font:500 64px Inter;letter-spacing:-2.5px;color:#FFF4DE;text-shadow:0 2px 12px rgba(0,0,0,.55)">sound</div>' + bub2)
word = (f'<div class="abs" data-sx="#FF5A3C" style="left:160px;top:350px;font:800 250px Inter;letter-spacing:-13px;line-height:1;'
        f'background:linear-gradient(90deg,{VIOLET} 0%,#FF9A3C 55%,{MAG} 100%);-webkit-background-clip:text;color:transparent;'
        f'filter:drop-shadow(0 6px 20px rgba(0,0,0,.35))">design</div>')
body2 = talk(7, behind=word, over=front, cap='')
html2 = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}</style></head><body>{body2}<div class="tag">F7 · 16.90s · “This one tip” style on the room + Scripts effect</div></body></html>'
open(f'{W}/frames/V25_V7_F7.html', 'w').write(add_sx(html2))
print('S12 room ok')
