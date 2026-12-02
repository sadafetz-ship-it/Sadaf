#!/usr/bin/env python3
"""Storyboard v6: the user's 5 reference reels' graphic techniques mapped onto the 14 beats.
Written in the purple token set (so gradblend.py can recolour it into the sunset blend). Writes frames/V7_F<n>.html. v7 = v6 with the user's font pair: Tempting-style formal script (Pinyon Script) + Inter Bold caps."""
import runpy, sys, random, math, json
W = sys.argv[1]
sys.argv = ['gen.py', W]
g = runpy.run_path(f'{W}/tools/gen.py')
CSS, caption, pixels, talk, world, ic, ST = g['CSS'], g['caption'], g['pixels'], g['talk'], g['world'], g['ic'], g['ST']
INK, DEEP, VIOLET, LILAC, MIST, MAG, ROSE = g['INK'], g['DEEP'], g['VIOLET'], g['LILAC'], g['MIST'], g['MAG'], g['ROSE']
CREAM = '#F4EEFF'
PH = f'file://{W}/web'
PLAY = 'file:///opt/anim-tools/node_modules/@fontsource/playfair-display/files/playfair-display-latin-700-italic.woff2'

CSS6 = f"""
@font-face{{font-family:Pinyon;src:url(file:///tmp/claude-0/-home-user-Sadaf/e8f29c23-4515-5d6c-a2cb-f4669b957d84/scratchpad/edit/fonts/node_modules/@fontsource/pinyon-script/files/pinyon-script-latin-400-normal.woff2)}}
.pill{{font-family:Pinyon!important;font-size:96px!important;padding:2px 60px 12px!important}}
.lock{{position:absolute}}
.lock .scr{{position:relative;font-family:Pinyon;font-weight:400;letter-spacing:0;line-height:1.15;white-space:nowrap;padding:0 50px;filter:drop-shadow(0 4px 18px rgba(0,0,0,.45))}}
.lock .caps{{font-family:Inter;font-weight:700;letter-spacing:1px;color:{CREAM};text-shadow:0 2px 12px rgba(0,0,0,.6);white-space:nowrap}}
@font-face{{font-family:PlayfairI;font-style:italic;font-weight:700;src:url({PLAY})}}
.giant{{position:absolute;font-family:Inter;font-weight:800;text-transform:uppercase;line-height:.84;letter-spacing:-3px;white-space:nowrap}}
.ht{{-webkit-mask-image:linear-gradient(90deg,#000 52%,transparent 80%),radial-gradient(circle,#000 42%,transparent 46%);
     -webkit-mask-size:100% 100%,18px 18px;-webkit-mask-composite:source-over}}
.lt{{display:inline-block;font-family:Inter;font-weight:800;text-transform:uppercase;line-height:1;text-shadow:0 4px 16px rgba(0,0,0,.45)}}
.paper{{position:absolute;background:#FFFFFF;color:#141005;font:600 30px 'Inter Display';padding:10px 22px;letter-spacing:-.5px;
  clip-path:polygon(0 6%,4% 0,30% 4%,52% 0,78% 5%,100% 1%,98% 52%,100% 96%,70% 100%,44% 95%,18% 100%,0 94%,2% 50%);box-shadow:0 10px 24px rgba(0,0,0,.4)}}
.pcard{{position:absolute;border-radius:28px;overflow:hidden;border:3px solid {LILAC};box-shadow:0 0 26px rgba(128,80,232,.6),0 16px 30px rgba(0,0,0,.45)}}
.pcard img{{width:100%;height:100%;object-fit:cover;display:block}}
.bracket{{position:absolute;width:70px;height:70px;border:6px solid {CREAM};filter:drop-shadow(0 0 8px rgba(0,0,0,.5))}}
.sel{{position:absolute;border:3px dashed {LILAC}}}
.sel i{{position:absolute;width:18px;height:18px;background:{CREAM};border:3px solid {VIOLET}}}
.opill{{position:absolute;border:5px solid {VIOLET};border-radius:50%;box-shadow:0 0 22px {VIOLET},inset 0 0 18px rgba(128,80,232,.5)}}
.serif{{font-family:PlayfairI;font-style:italic;font-weight:700}}
.subpill{{display:inline-block;padding:6px 22px;border-radius:999px;background:{VIOLET};color:{INK};font:600 34px 'Inter Display';letter-spacing:-.5px;box-shadow:0 0 18px rgba(128,80,232,.6)}}
.alert{{position:absolute;width:0;height:0;border-left:34px solid transparent;border-right:34px solid transparent;border-bottom:60px solid {ROSE};filter:drop-shadow(0 0 12px {ROSE})}}
.alert::after{{content:'!';position:absolute;left:-7px;top:12px;font:900 40px Inter;color:#fff}}
"""

def page(n, body, label, t):
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}</style></head><body>{body}<div class="tag">F{n} · {t:.2f}s · {label}</div></body></html>'
    open(f'{W}/frames/V7_F{n}.html', 'w').write(html)

def lockup(word, caps, x, y, fs, center=False, tuck=0.16):
    """User's font pair (ref 'Cinematic / DESIGN FOR ATTENTION.'): big formal script word, Inter Bold caps tucked under its right side."""
    pos = 'left:0;right:0;text-align:center' if center else f'left:{x}px'
    return (f'<div class="lock" style="{pos};top:{y}px"><div style="display:inline-block;text-align:left">'
            f'<div class="scr ttl" style="font-size:{fs}px">{word}</div>'
            f'<div class="caps" style="font-size:{fs*0.17:.0f}px;text-align:right;margin-top:{-fs*tuck:.0f}px;padding-right:60px">{caps}</div></div></div>')

def giant(lines, x, y, fs, ht=False, extra=''):
    h = ''
    for i, (txt, dx) in enumerate(lines):
        cls = 'giant ttl' + (' ht' if ht and i == len(lines) - 1 else '')
        h += f'<div class="{cls}" style="left:{x+dx}px;top:{y+i*fs*0.84:.0f}px;font-size:{fs}px;letter-spacing:-3px;{extra}">{txt}</div>'
    return h

def letters(word, x, y, fs, seed, gap=0.0):
    """V03 two-tone scattered letters: alternating cream / accent, each tilted and jittered."""
    r = random.Random(seed); cols = [CREAM, VIOLET, CREAM, MAG]
    h = f'<div class="abs" style="left:{x}px;top:{y}px;white-space:nowrap">'
    for i, ch in enumerate(word):
        rot = r.uniform(-14, 14); dy = r.uniform(-.12, .12) * fs; sc = r.uniform(.9, 1.12)
        h += f'<span class="lt" style="font-size:{fs}px;color:{cols[i % 4]};transform:translateY({dy:.0f}px) rotate({rot:.0f}deg) scale({sc:.2f});margin-right:{gap*fs:.0f}px">{ch}</span>'
    return h + '</div>'

def checker(x, y, c=26):
    return ''.join(f'<div class="px" style="--c:{c}px;left:{x+dx*c}px;top:{y+dy*c}px;background:{col};box-shadow:0 0 10px {col}"></div>'
                   for dx, dy, col in [(0, 0, CREAM), (1, 1, CREAM), (1, 0, MAG), (0, 1, DEEP)])

def brackets(x0, y0, x1, y1):
    s = 'border-right:none;border-bottom:none', 'border-left:none;border-bottom:none', 'border-right:none;border-top:none', 'border-left:none;border-top:none'
    pos = [(x0, y0), (x1 - 70, y0), (x0, y1 - 70), (x1 - 70, y1 - 70)]
    return ''.join(f'<div class="bracket" style="left:{px}px;top:{py}px;{st}"></div>' for (px, py), st in zip(pos, s))

def selbox(x, y, w, h):
    hs = ''.join(f'<i style="left:{a}px;top:{b}px"></i>' for a, b in [(-11, -11), (w - 9, -11), (-11, h - 9), (w - 9, h - 9)])
    return f'<div class="sel" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{hs}</div>'

def heavy_block(setup, word, y, fs, sub=None, extra_word_style=''):
    sb = f'<div class="setup" style="margin-bottom:4px">{setup}</div>' if setup else ''
    sp = f'<div style="margin-top:10px"><span class="subpill">{sub}</span></div>' if sub else ''
    return (f'<div class="abs" style="left:0;right:0;top:{y}px;text-align:center">{sb}'
            f'<div class="heavyrow" style="font-size:{fs}px;{extra_word_style}"><div class="heavy">{word.rstrip('.,')}</div><div class="dot"></div></div>{sp}</div>')

def arc_text(cx, cy, r, text, fs, start=200, sweep=140, cls='lt', color=CREAM):
    a0, a1 = math.radians(start), math.radians(start + sweep)
    x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0); x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    pid = f'arc{cx}{cy}{r}'
    return (f'<svg class="abs" style="left:0;top:0;overflow:visible" width="1080" height="1920"><defs><path id="{pid}" d="M{x0:.0f} {y0:.0f} A{r} {r} 0 0 1 {x1:.0f} {y1:.0f}"/></defs>'
            f'<text style="font-family:Inter;font-weight:700;font-size:{fs}px;letter-spacing:4px;fill:{color};filter:drop-shadow(0 3px 8px rgba(0,0,0,.5))">'
            f'<textPath href="#{pid}" startOffset="50%" text-anchor="middle">{text}</textPath></text></svg>')

def photo_card(x, y, w, h, img, rot=0, label=None):
    lab = f'<div style="position:absolute;left:14px;bottom:12px;font:700 26px Inter;color:#fff;text-shadow:0 2px 8px #000">{label}</div>' if label else ''
    return f'<div class="pcard" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;transform:rotate({rot}deg)"><img src="{PH}/{img}.jpg">{lab}</div>'

def face_circle(n, cx, cy, r, fx=540, fy=720, zoom=1.0):
    s = 2 * r / (560 * zoom) * 1.0
    return (f'<div class="abs" style="left:{cx-r}px;top:{cy-r}px;width:{2*r}px;height:{2*r}px;border-radius:50%;overflow:hidden;'
            f'background:url({ST}/F{n}.png) no-repeat;background-size:{1080*s:.0f}px {1920*s:.0f}px;background-position:{-(fx*s-r):.0f}px {-(fy*s-r):.0f}px"></div>')

B = {}
# F1 — V01/V03/V05 giant condensed word behind head (fills top) + halftone dissolve on THING + checker pixels
b = lockup('One thing', 'NOT FOCUSING ON THIS', 10, 130, 270)
over = checker(120, 1080) + checker(900, 980)
B[1] = ('script + Inter lockup behind head', talk(1, behind=b, over=over, cap=''))

# F2 — V03 two-tone scattered letters "RUINING" + V05 alert icons + V03 rounded photo card (muted clip) top-right
over = (photo_card(760, 250, 260, 330, 'studio_video', 6) + f'<div class="abs" style="left:890px;top:520px">{ic("mute",70)}</div>' +
        f'<div class="alert" style="left:150px;top:420px;transform:rotate(-12deg)"></div><div class="alert" style="left:880px;top:700px;transform:rotate(10deg)"></div>' +
        f'<div class="abs" style="left:96px;top:590px;font-size:96px;transform:rotate(-10deg)">😩</div>' +
        letters('RUINING', 170, 1180, 190, 7) + checker(110, 1460))
B[2] = ('two-tone letters + alerts + photo card', talk(2, over=over, cap=caption('is ruining your', heavy='videos.', bottom=230)))

# F3 — V05 stacked product cards on a blurred, darkened frame
def prow(y, label, img, sub):
    return f'''<div class="glass" style="left:190px;top:{y}px;width:700px;height:200px;border-radius:40px">
      <div class="abs" style="left:34px;top:30px;font:700 44px 'Inter Display';letter-spacing:-1.5px">{label}</div>
      <div class="abs" style="left:34px;top:96px;font:400 26px Inter;color:{LILAC}">{sub}</div>
      <div class="abs" style="left:34px;top:142px"><span class="chip" style="font-size:20px;padding:4px 12px"><span class="cdot" style="width:9px;height:9px"></span>missing</span></div>
      <div class="abs" style="right:22px;top:20px;width:300px;height:160px;border-radius:26px;overflow:hidden"><img src="{PH}/{img}.jpg" style="width:100%;height:100%;object-fit:cover"></div></div>'''
dim = '<div class="abs" style="inset:0;backdrop-filter:blur(10px) brightness(.55) saturate(1.2)"></div>'
spark = f'<div class="abs" style="left:150px;top:640px;width:6px;height:120px;background:linear-gradient({LILAC},transparent);box-shadow:0 0 14px {VIOLET}"></div>'
over = dim + spark + prow(470, 'Clients', 'handshake', 'deals you never hear about') + prow(700, 'Better videos', 'camera', 'the edit that stops the scroll') + prow(930, 'Opportunities', 'door', 'doors that stay closed')
B[3] = ('stacked product cards (blurred bg)', talk(3, over=over, cap=caption('better videos and so many', heavy='opportunities.', bottom=330)))

# F4 — V01 ghost/outline giant word on chest + highlight pill over it
ghost = (f'<div class="giant" style="left:0;right:0;text-align:center;top:1180px;font-size:180px;color:transparent;-webkit-text-stroke:3px rgba(244,238,255,.55);'
         f'background:linear-gradient(180deg,rgba(244,238,255,.25),transparent);-webkit-background-clip:text">ONE THING</div>')
over = ghost + f'<div class="abs" style="left:0;right:0;top:1290px;text-align:center"><span class="subpill" style="font-size:44px;padding:8px 30px">just because</span></div>' + checker(820, 1150)
B[4] = ('ghost giant word + highlight pill', talk(4, over=over, cap=heavy_block('', 'one thing.', 1480, 150)))

# F5 — V01 glass app UI card with counter + rising chart line behind the speaker
chart = (f'<svg class="abs" style="left:0;top:0" width="1080" height="1920"><path d="M-10 1020 L120 980 L220 1000 L330 900 L430 930 L560 780 L660 820 L780 640 L880 680 L1090 470" fill="none" '
         f'stroke="{VIOLET}" stroke-width="10" stroke-linejoin="round" style="filter:drop-shadow(0 0 14px {VIOLET})"/></svg>')
app = f'''<div class="glass" style="left:300px;top:110px;width:480px;height:330px;border-radius:44px">
  <div class="abs" style="left:34px;top:26px;font:700 34px 'Inter Display'">Projects</div>
  <div class="abs" style="right:30px;top:30px"><span class="chip" style="font-size:18px;padding:4px 12px">▲ edited</span></div>
  <div class="abs" style="left:34px;top:84px;width:412px;height:150px;border-radius:24px;background:rgba(255,255,255,.95);padding:18px 24px;color:{INK}">
    <div style="font:500 22px Inter;color:#6b6470">Videos edited</div><div style="font:700 92px Antonio;line-height:1;margin-top:4px">200<span style="font-size:52px">+</span></div></div>
  <div class="abs" style="left:34px;top:256px;font:400 22px Inter;color:{LILAC}">counting up… 87 → 143 → 200</div></div>'''
B[5] = ('app UI counter card + rising chart', talk(5, behind=chart + app, cap=caption("I've edited more than", heavy='200 videos.', bottom=260)))

# F6 — V05 viewfinder corner brackets on the face + dashed selection box around the heavy word
over = brackets(240, 400, 860, 1060) + selbox(370, 1440, 340, 160)
B[6] = ('focus brackets + selection box', talk(6, over=over, cap=heavy_block('that I discovered', 'this.', 1400, 170)))

# F7 — V01 picture-in-picture: frame shrinks onto explainer bg, headline above, rings, chips + cursor
rings = ''.join(f'<circle cx="540" cy="1040" r="{r}" fill="none" stroke="{LILAC}" stroke-opacity="{o}" stroke-width="3"/>' for r, o in [(330, .5), (430, .3), (530, .16)])
chips = ''.join(f'<div class="abs" style="left:{x}px;top:{y}px"><span class="chip" style="font-size:28px;padding:10px 22px;background:rgba(25,13,50,.85)">{ic(i,30)} {t}</span></div>'
                for x, y, t, i in [(70, 700, 'Whooshes', 'wave'), (690, 660, 'Risers', 'wave'), (60, 1400, 'Ambience', 'wave'), (720, 1430, 'Impacts', 'wave')])
cursor = f'<svg class="abs" style="left:820px;top:700px" width="60" height="70" viewBox="0 0 24 28"><path d="M2 2l18 11-8 2 5 9-3 2-5-9-6 6z" fill="#fff" stroke="{INK}" stroke-width="1.5"/></svg>'
pip = (f'<div class="abs" style="left:250px;top:800px;width:580px;height:480px;border-radius:44px;overflow:hidden;border:3px solid {LILAC};box-shadow:0 0 40px rgba(128,80,232,.6)">'
       f'<img src="{ST}/F7.png" style="width:100%;height:100%;object-fit:cover;object-position:50% 33%"></div>')
head = lockup('Sound Design', 'THE IMPORTANCE OF', 0, 330, 165, center=True)
ex = world(7, f'<svg class="abs" style="left:0;top:0" width="1080" height="1920">{rings}</svg>' + head + pip + chips + cursor)
B[7] = ('picture-in-picture + chips + cursor', ex)

# F8 — V03 circle inset with arc text + V05 glowing ring with orbiting photo chips
ring = (f'<div class="abs" style="left:250px;top:610px;width:580px;height:580px;border-radius:50%;border:10px solid {VIOLET};box-shadow:0 0 50px {VIOLET},inset 0 0 30px rgba(128,80,232,.6)"></div>')
orbit = (photo_card(60, 330, 230, 170, 'headphones_mic', -8, 'Mic') + photo_card(790, 350, 230, 170, 'console', 7, 'Mix') +
         photo_card(110, 1180, 230, 170, 'faders', 6, 'Faders') + photo_card(770, 1150, 230, 170, 'console_wide', -6, 'Desk'))
ex = world(8, face_circle(8, 540, 900, 270, 540, 700, 1.0) + ring + arc_text(540, 900, 345, "IT'S A WHOLE NEW", 78, 200, 140) + orbit)
B[8] = ('circle inset + arc text + orbit chips', ex + heavy_block('', 'world.', 1450, 190, extra_word_style='transform:perspective(900px) rotateY(-10deg) rotateZ(-3deg)'))

# F9 — V03 floating paper label tags around the head, near ones big + defocused
tags = [(70, 330, 'Whooshes', -4, 0), (700, 300, 'Room tone', 3, 0), (40, 760, 'Risers', -2, 0), (800, 830, 'Foley', 4, 0), (90, 1130, 'Music bed', 3, 0),
        (760, 1180, 'Impacts', -3, 0), (380, 230, 'Ambience', 1, 0), (-60, 1700, 'Sound design', -5, 7), (720, 60, 'SFX', 6, 5)]
over = ''.join(f'<div class="paper" style="left:{x}px;top:{y}px;transform:rotate({r}deg) scale({1+bl*.28:.2f});filter:blur({bl}px);opacity:{1 if bl==0 else .85}">{t}</div>' for x, y, t, r, bl in tags)
B[9] = ('floating paper tags with depth', talk(9, over=over, cap=caption('You may not get it', pill='now,', bottom=300)))

# F10 — V03 element particle: two-tone "LEVEL" with a glowing spark travelling + level meter as a photo card
spark = (f'<svg class="abs" style="left:0;top:0" width="1080" height="1920"><path d="M120 1460 Q 420 1340 760 1400" fill="none" stroke="{LILAC}" stroke-width="5" stroke-dasharray="4 14" opacity=".8"/>'
         f'<circle cx="760" cy="1400" r="16" fill="#fff" style="filter:drop-shadow(0 0 18px {VIOLET}) drop-shadow(0 0 30px {MAG})"/></svg>')
meter = ''.join(f'<div class="abs" style="left:{20+i*20}px;bottom:18px;width:12px;height:{int(h*150)}px;border-radius:4px;background:linear-gradient(0deg,{DEEP},{VIOLET} 45%,{LILAC} 80%,{ROSE})"></div>'
                for i, h in enumerate([.3, .45, .6, .75, .88, 1, 1, .92, .8, .62, .45, .3]))
mcard = f'<div class="glass" style="left:790px;top:300px;width:270px;height:200px;border-radius:30px;transform:rotate(5deg)">{meter}</div>'
over = mcard + letters('NEW LEVEL', 120, 1430, 128, 21, 0.02) + spark + checker(90, 1360)
B[10] = ('two-tone letters + spark particle', talk(10, over=over, cap=caption('but your videos get to a', bottom=560)))

# F11 — V05 phone with UI + arc text around it
phone = f'''<div class="abs" style="left:350px;top:1130px;width:380px;height:620px;border-radius:56px;background:#0b0610;border:6px solid #2a2230;box-shadow:0 0 40px rgba(128,80,232,.55),0 30px 60px rgba(0,0,0,.6);transform:rotate(-6deg);overflow:hidden">
  <div style="margin:18px auto 0;width:110px;height:26px;border-radius:14px;background:#000"></div>
  <div style="margin:18px 18px 0;height:230px;border-radius:26px;overflow:hidden;position:relative"><img src="{PH}/headphones_mic.jpg" style="width:100%;height:100%;object-fit:cover">
    <div style="position:absolute;left:50%;top:50%;width:84px;height:84px;margin:-42px;border-radius:50%;background:linear-gradient(180deg,{LILAC},{VIOLET});display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 14px rgba(185,154,245,.3)">{ic('play',44,INK)}</div></div>
  <div style="margin:20px 26px 0;font:700 32px 'Inter Display';color:#fff;line-height:1.1">The exact video</div>
  <div style="margin:8px 26px;font:400 22px Inter;color:{LILAC}">that taught me sound design</div>
  <div style="margin:18px 26px;height:8px;border-radius:4px;background:rgba(185,154,245,.3)"><div style="width:8%;height:100%;background:{LILAC}"></div></div></div>'''
over = phone + arc_text(540, 1460, 400, 'THE EXACT SAME VIDEO', 60, 205, 130)
B[11] = ('phone UI + arc text', talk(11, over=over, cap=caption('I want to share with you', bottom=1690)))

# F12 — V03 outline pill around the word, colour-cycling
over = (f'<div class="opill" style="left:250px;top:1150px;width:580px;height:250px"></div>'
        f'<div class="abs" style="left:0;right:0;top:1150px;text-align:center"><span class="ttl" style="position:relative;font-family:Pinyon;font-weight:400;letter-spacing:0;line-height:1.2;font-size:200px;padding:0 50px">Skills</span></div>' + checker(820, 1110) + checker(200, 1420))
B[12] = ('outline pill word', talk(12, over=over, cap=caption('that helped me master these', bottom=300)))

# F13 — V04 giant chrome word behind head + orbit ring of icons + V04 prompt bar typing "effects"
orbitsvg = f'<svg class="abs" style="left:0;top:0" width="1080" height="1920"><ellipse cx="540" cy="760" rx="440" ry="120" fill="none" stroke="{LILAC}" stroke-width="3" stroke-opacity=".7" transform="rotate(-8 540 760)"/></svg>'
icons = ''.join(f'<div class="abs" style="left:{x}px;top:{y}px;width:76px;height:76px;border-radius:22px;background:linear-gradient(180deg,{VIOLET},{DEEP});display:flex;align-items:center;justify-content:center;box-shadow:0 0 18px {VIOLET}">{ic(i,44)}</div>'
                for x, y, i in [(110, 790, 'chat'), (880, 650, 'send'), (930, 880, 'star')])
bar = f'''<div class="abs" style="left:120px;top:1330px;width:840px;height:110px;border-radius:999px;background:rgba(25,13,50,.88);border:2px solid {LILAC};box-shadow:0 0 30px rgba(128,80,232,.55)">
  <div class="abs" style="left:34px;top:30px">{ic('chat',48)}</div><div class="abs" style="left:104px;top:26px;font:600 48px Inter;color:#fff">effects<span style="display:inline-block;width:4px;height:50px;background:{LILAC};margin-left:6px;vertical-align:-8px;box-shadow:0 0 10px #fff"></span></div>
  <div class="abs" style="right:14px;top:14px;width:82px;height:82px;border-radius:50%;background:linear-gradient(180deg,{LILAC},{VIOLET});display:flex;align-items:center;justify-content:center">{ic('send',42,INK)}</div></div>'''
b = lockup('Effects', 'JUST COMMENT SOME', 60, 110, 290, tuck=0.0) + orbitsvg
B[13] = ('giant word + orbit icons + prompt bar', talk(13, behind=b, over=icons + bar, cap=''))

# F14 — V05 white notification / message card on chest
note = f'''<div class="abs" style="left:150px;top:1040px;width:780px;height:300px;border-radius:40px;background:#FFFFFF;box-shadow:0 30px 60px rgba(0,0,0,.45),0 0 40px rgba(128,80,232,.45);color:{INK}">
  <div class="abs" style="left:60px;top:50px;width:96px;height:96px;border-radius:50%;overflow:hidden"><img src="{ST}/F14.png" style="width:560px;margin:-300px 0 0 -230px"></div>
  <div class="abs" style="left:180px;top:52px;font:700 38px 'Inter Display';letter-spacing:-1px">New message</div>
  <div class="abs" style="left:180px;top:102px;font:400 28px Inter;color:#5c5560">Here's the exact video 🎧</div>
  <div class="abs" style="left:60px;top:190px;width:320px;height:76px;border-radius:22px;background:linear-gradient(90deg,{LILAC},{VIOLET});display:flex;align-items:center;justify-content:center;font:700 30px Inter">Watch</div>
  <div class="abs" style="left:400px;top:190px;width:320px;height:76px;border-radius:22px;background:{INK};color:#fff;display:flex;align-items:center;justify-content:center;font:700 30px Inter">Reply</div></div>'''
B[14] = ('white message card CTA', talk(14, over=note, cap=caption("and I'll send it to you", heavy='right now.', bottom=230)))

TIMES = [1.95, 3.55, 7.95, 9.45, 11.6, 14.9, 16.9, 18.6, 19.9, 22.3, 24.4, 26.3, 27.6, 29.1]
for n in range(1, 15):
    label, body = B[n]; page(n, body, label, TIMES[n - 1])
print('v6 written')
