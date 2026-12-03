#!/usr/bin/env python3
"""F1 (S02) and F17 (S07) in the F4 look: small setup + huge condensed solid-yellow word in a dashed selection box
(sized from the word's measured box), a sticker each side, Scripts trail + pixel clusters (no side squares)."""
import runpy, sys
W = sys.argv[1]
sys.argv = ['gen24.py', W]
g24 = runpy.run_path(f'{W}/tools/gen24.py'); g7 = g24['g7']
CSS, CSS6, talk, add_sx = g7['CSS'], g7['CSS6'], g7['talk'], g24['add_sx']
VIOLET = g7['VIOLET']
BOX_JS = """<script>document.fonts.ready.then(()=>{document.querySelectorAll('[data-box]').forEach(el=>{const b=el.getBoundingClientRect(),p=18;
 const d=document.createElement('div');d.style.cssText=`position:absolute;left:${b.left-p}px;top:${b.top+b.height*0.06}px;width:${b.width+2*p}px;height:${b.height*0.9}px;border:3px dashed rgba(244,238,255,.75);z-index:25`;
 [[-12,-12],[1,-12],[-12,1],[1,1]].forEach(([x,y])=>{const h=document.createElement('i');h.style.cssText=`position:absolute;${x<0?'left:-12px':'right:-12px'};${y<0?'top:-12px':'bottom:-12px'};width:22px;height:22px;background:#FFD000;box-shadow:0 0 10px #FFD000`;d.appendChild(h)});
 document.body.appendChild(d)})});</script>"""
def denied(n, setup, word, size, el, er, tail='', top=1150, name=''):
    w = (f'<div class="abs" style="left:0;right:0;top:{top}px;text-align:center"><div class="setup" style="font-size:56px">{setup}</div>'
         f'<div data-box="1" data-sx="#FFB000" data-sxnosq="1" style="display:inline-block;font-family:Antonio;font-weight:700;font-size:{size}px;line-height:.9;letter-spacing:-4px;'
         f'color:{VIOLET};filter:drop-shadow(0 6px 24px rgba(0,0,0,.45))">{word}</div>'
         + (f'<div class="setup" style="font-size:48px;margin-top:22px">{tail}</div>' if tail else '') + '</div>')
    emo = (f'<div class="abs" style="left:40px;top:{top-250}px;font-size:150px;transform:rotate(-12deg)">{el}</div>'
           f'<div class="abs" style="left:850px;top:{top-290}px;font-size:170px;transform:rotate(10deg)">{er}</div>')
    html = (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}</style></head><body>{talk(n, over=emo + w, cap="")}'
            f'<div class="tag">F{n} · F4-style word + selection box</div>{BOX_JS}</body></html>')
    open(f'{W}/frames/{name}.html', 'w').write(add_sx(html))
denied(1, 'Not focusing on this', 'ONE THING', 230, '🙈', '🎯', top=1170, name='V28_V7_F1_S')
denied(17, "I've", 'EDITED', 320, '✂️', '🎬', tail='more than…', top=1120, name='V28_V8_F17_S')
print('ok')
