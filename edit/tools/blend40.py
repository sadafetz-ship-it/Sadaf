#!/usr/bin/env python3
"""Big words → colour blend like the user's DENIED reference (accent on the left melting into a neutral on the right).
Dark footage: yellow → warm white. Cream boards: gold → dark ink. Done in-page from each word's measured text box."""
import json, sys
W = sys.argv[1]
DARK = 'linear-gradient(90deg,#FFC400 0%,#FFD000 30%,#FFE97A 58%,#FFF8E6 80%,#FFFFFF 100%)'
LIGHT = 'linear-gradient(90deg,#E8A800 0%,#C48A00 30%,#7A5606 60%,#2A1E06 82%,#141005 100%)'
JOBS = {  # beat → (source frame, [texts], gradient)
 2: ('V28_V7_F1_S', ['ONE THING'], DARK), 3: ('V39_V7_F2_S', [], DARK), 4: ('V9_V8_F16_S', ['CLIENTS'], DARK),
 5: ('V9_V7_F3_S', ['opportunities'], DARK), 6: ('V39_V7_F4_S', [], DARK), 7: ('V28_V8_F17_S', ['EDITED'], DARK),
 8: ('V23_V7_F5_S', ['200 videos'], DARK), 9: ('V30_V8_F18_S', ['a few weeks'], DARK),
 11: ('V33_V7_F7_S', ['design'], DARK), 15: ('V32_V7_F10_S', ['NEW LEVEL'], DARK),
 16: ('V32_V8_F21_S', ['THE EXACT SAME'], DARK), 18: ('V32_V7_F12_S', ['SKILLS'], DARK), 19: ('V32_V7_F13_S', ['EFFECTS'], DARK),
 20: ('V30_V7_F14_S', ['right now'], DARK)}
JS = """<script>
document.fonts.ready.then(()=>{const T=%s,G=%s;
 const norm=s=>s.replace(/\\s+/g,' ').trim();
 T.forEach(t=>{let best=null;document.querySelectorAll('body *').forEach(el=>{if(el.closest('svg')&&el.tagName!=='text')return;
   const x=norm(el.textContent);if(x.startsWith(t)&&x.length<=t.length+2)best=el});
  if(!best){console.log('MISS '+t);return}
  const el=best,b=el.getBoundingClientRect(),r=document.createRange();r.selectNodeContents(el);const q=r.getBoundingClientRect();
  const cs=getComputedStyle(el),ts=cs.textShadow,P=(k,v)=>el.style.setProperty(k,v,'important');
  P('background-image',G);P('background-color','transparent');P('background-repeat','no-repeat');
  P('background-size',(q.width/b.width*100)+'%% 100%%');P('background-position',((q.left-b.left)/Math.max(1,b.width-q.width)*100||0)+'%% 0');
  P('-webkit-background-clip','text');P('background-clip','text');P('color','transparent');P('-webkit-text-fill-color','transparent');
  if(ts&&ts!=='none'){P('text-shadow','none');P('filter',(cs.filter==='none'?'':cs.filter)+' drop-shadow(0 4px 14px rgba(0,0,0,.4))')}
  el.querySelectorAll('*').forEach(c=>{if(norm(c.textContent)==='.')return;c.style.color='transparent';c.style.webkitTextFillColor='transparent';c.style.textShadow='none';c.style.background='none'});
  console.log('OK '+t)});});
</script>"""
for s, (src, texts, g) in JOBS.items():
    h = open(f'{W}/frames/{src}_gsunset.html').read()
    if src.startswith('V39'):
        out = src.replace('V39', 'V40')
    else:
        out = 'V40' + src[src.index('_'):]
        h = h.replace('</body>', JS % (json.dumps(texts), json.dumps(g)) + '</body>', 1)
    open(f'{W}/frames/{out}_gsunset.html', 'w').write(h); print(s, out)
