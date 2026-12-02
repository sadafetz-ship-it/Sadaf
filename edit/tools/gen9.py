#!/usr/bin/env python3
"""Storyboard v9: the user's CIRCLED reference styles applied to 8 of the 21 v8 beats.
Writes frames/V9_<src>.html (purple tokens; gradblend recolours) and tools/sb_v9.json."""
import runpy, sys, json, math, random
W = sys.argv[1]
sys.argv = ['gen8.py', W]
g8 = runpy.run_path(f'{W}/tools/gen8.py'); g7 = g8['g']
CSS, CSS6, caption, talk, world, ic, ST, PH = g7['CSS'], g7['CSS6'], g7['caption'], g7['talk'], g7['world'], g7['ic'], g7['ST'], g7['PH']
letters, checker, face_circle, B7 = g7['letters'], g7['checker'], g7['face_circle'], g7['B']
INK, DEEP, VIOLET, LILAC, MAG, ROSE, CREAM = g7['INK'], g7['DEEP'], g7['VIOLET'], g7['LILAC'], g7['MAG'], g7['ROSE'], g7['CREAM']
ORANGE = '#5B6CFF'   # 'sec2' token → orange in the sunset blend
CHROME = 'linear-gradient(180deg,#FFFFFF 0%,#E9E9E9 38%,#8E8E8E 52%,#F4F4F4 70%,#B5B5B5 100%)'

def page(src, body, label, t):
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}</style></head><body>{body}<div class="tag">{src} · {t:.2f}s · {label}</div></body></html>'
    open(f'{W}/frames/V9_{src}.html', 'w').write(html)

def selbox(x, y, w, h):
    hs = ''.join(f'<i style="position:absolute;left:{a}px;top:{b}px;width:22px;height:22px;background:{VIOLET};box-shadow:0 0 10px {VIOLET}"></i>'
                 for a, b in [(-12, -12), (w - 10, -12), (-12, h - 10), (w - 10, h - 10)])
    return f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border:3px dashed rgba(244,238,255,.75)">{hs}</div>'

V = {}
# ① V05 “Tired of getting DENIED” → S03 “is ruining your VIDEOS”
word = (f'<div class="abs" style="left:0;right:0;top:1170px;text-align:center"><div class="setup" style="font-size:56px">is ruining your</div>'
        f'<div style="display:inline-block;font-family:Antonio;font-weight:700;font-size:330px;line-height:.9;letter-spacing:-4px;'
        f'background:linear-gradient(90deg,{VIOLET} 0%,{LILAC} 48%,#FFFFFF 62%,#FFFFFF 100%);-webkit-background-clip:text;color:transparent;'
        f'filter:drop-shadow(0 6px 24px rgba(0,0,0,.45))">VIDEOS</div></div>')
emo = ('<div class="abs" style="left:40px;top:930px;font-size:150px;transform:rotate(-12deg)">😫</div>'
       '<div class="abs" style="left:850px;top:880px;font-size:170px;transform:rotate(10deg)">😫</div>')
V['V7_F2'] = ('DENIED-style word + selection box', 'is ruining your videos.',
              'Small setup “is ruining your” + a huge condensed “VIDEOS” filled yellow → white left to right, inside a dashed selection box with square corner handles, a 😫 sticker each side (your circled V05 “Tired of getting DENIED”). The box draws on its 4 sides in 6 f after the word lands; the stickers pop 4 f apart.',
              talk(2, over=emo + word + selbox(190, 1245, 700, 330), cap=''))

# ② V05 stacked Car / Home / Credit card → S05 clients / better videos / opportunities
def vcard(x, y, w, h, bg, label, img, dark=False, extra=''):
    fade = '-webkit-mask-image:linear-gradient(90deg,transparent 0%,#000 30%)'
    return f'''<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:42px;overflow:hidden;background:{bg};
      box-shadow:0 24px 50px rgba(0,0,0,.5),inset 0 2px 0 rgba(255,255,255,.35),inset 0 -2px 0 rgba(0,0,0,.25);{extra}">
      <div class="abs" style="inset:0;background:linear-gradient(115deg,rgba(255,255,255,.28) 0%,transparent 35%)"></div>
      <img src="{PH}/{img}.jpg" style="position:absolute;right:0;top:0;width:58%;height:100%;object-fit:cover;{fade}">
      <div class="abs" style="left:38px;top:30px;font:600 58px 'Inter Display';letter-spacing:-1.5px;color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.35)">{label}</div>
      <div class="abs" style="left:38px;bottom:28px;display:flex;align-items:center;gap:10px;font:500 24px Inter;color:rgba(255,255,255,.85)">
        <span style="width:34px;height:34px;border-radius:50%;border:2px solid rgba(255,255,255,.85);display:flex;align-items:center;justify-content:center;font-size:18px">✕</span>missing</div></div>'''
tint = f'<div class="abs" style="inset:0;backdrop-filter:blur(14px) brightness(.5);background:radial-gradient(70% 50% at 50% 50%,rgba(128,80,232,.35),rgba(25,13,50,.55))"></div>'
streak = f'<div class="abs" style="left:800px;top:1180px;width:10px;height:150px;border-radius:5px;background:linear-gradient({CREAM},{VIOLET});box-shadow:0 0 22px {VIOLET},0 0 50px {VIOLET}"></div>'
cards = (vcard(170, 420, 680, 280, 'linear-gradient(135deg,#4a4a4a,#141414 55%,#2c2c2c)', 'Clients', 'handshake') +
         vcard(180, 760, 660, 280, f'linear-gradient(135deg,{LILAC},{VIOLET})', 'Better videos', 'camera') +
         vcard(250, 1100, 500, 240, f'linear-gradient(135deg,{ORANGE},{MAG})', 'Opportunities', 'door'))
V['V7_F3'] = ('stacked product cards (Car/Home/Credit-card style)', "you're missing clients, better videos and so many opportunities.",
              'The frame blurs and darkens with a warm tint. Three glossy cards drop in one by one on their spoken words, each a different material like your circled V05 Car / Home / Credit card: dark graphite “Clients”, glossy yellow “Better videos”, orange → pink “Opportunities” (smaller, inset). The photo fades in on the right of each card, with a “✕ missing” tag bottom-left (style of the reference’s “Learn more” link, content from your script). A glowing light streak flicks beside the last card.',
              talk(3, over=tint + cards + streak, cap=caption('better videos and so many', heavy='opportunities.', bottom=300)))

# ③ V02 “Money can buy Happiness” sunburst + box label → S08 “I've edited more than 200 videos”
_rr = random.Random(7)
_spec = [0.35 + 0.65 * abs(math.sin(k * 0.21) * math.cos(k * 0.07)) * _rr.uniform(.6, 1.0) for k in range(72)]
ticks = ''.join(f'<line x1="{540+255*math.cos(a):.0f}" y1="{700+255*math.sin(a):.0f}" x2="{540+(255+150*_spec[i])*math.cos(a):.0f}" y2="{700+(255+150*_spec[i])*math.sin(a):.0f}" stroke="{VIOLET}" stroke-width="9" stroke-linecap="round"/>'
                for i, a in enumerate([k * 2 * math.pi / 72 for k in range(72)]))  # radial audio-spectrum bars (subject: sound)
dots = ''.join(f'<circle cx="{540+r*math.cos(a):.0f}" cy="{700+r*math.sin(a):.0f}" r="4" fill="{LILAC}"/>' for r in (370, 400) for a in [k * 2 * math.pi / 60 for k in range(60)])
dial = (f'<svg class="abs" style="left:0;top:0" width="1080" height="1920"><circle cx="540" cy="700" r="240" fill="rgba(128,80,232,.35)"/>'
        f'<g style="filter:drop-shadow(0 0 10px {VIOLET})">{ticks}</g>{dots}</svg>')
box_label = (f'<div class="abs" style="left:40px;top:1050px"><div style="font:300 54px \'Inter Display\';color:{CREAM};letter-spacing:-1.5px;margin:0 0 10px 6px">I\'ve edited more than</div>'
         f'<div style="display:inline-block;background:linear-gradient(90deg,rgba(128,80,232,.95),rgba(198,91,242,.9));padding:10px 34px 18px;border-radius:6px;box-shadow:0 12px 30px rgba(0,0,0,.35)">'
         f'<span class="serif" style="font-size:150px;color:{INK};line-height:1">200 videos</span></div>'
         f'<div style="font:400 26px Inter;color:{CREAM};opacity:.8;margin:12px 0 0 6px">and counting</div></div>')
V['V7_F5'] = ('sunburst dial + box label', "I've edited more than 200 videos",
              'A round audio visualiser (72 spectrum bars of varying length, pulsing to the voice, + dotted rings) glows behind your head, the sunburst style of (your circled V02 “Money can buy Happiness”). Bottom-left: small “I’ve edited more than” over a solid colour box that wipes in left → right (8 f) holding bold serif italic “200 videos”, with a tiny “and counting” under it.',
              talk(5, behind=dial, over=box_label, cap=''))

# ④ V04 3D room “EDITED by Claude” → S07 “I've edited more than…”
ribs = 'repeating-linear-gradient(90deg,#141414 0 18px,#3a3a3a 18px 26px,#1c1c1c 26px 44px)'
room = f'''<div class="abs" style="inset:0;background:{ribs}"></div>
<div class="abs" style="inset:0;background:radial-gradient(60% 45% at 50% 55%,rgba(255,255,255,.18),rgba(0,0,0,.75))"></div>
<div class="abs" style="left:0;right:0;top:170px;text-align:center"><div style="font:600 30px Inter;letter-spacing:12px;color:#d9d9d9">I'VE EDITED</div>
  <div style="font-family:Antonio;font-weight:700;font-size:250px;line-height:.9;letter-spacing:-3px;background:{CHROME};-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 8px 20px rgba(0,0,0,.6))">MORE THAN</div>
  <div style="margin-top:-70px;margin-left:260px;font-family:Pinyon;font-size:130px;color:{VIOLET};text-shadow:0 0 20px rgba(128,80,232,.5)">200 videos</div></div>
<div class="abs" style="left:90px;top:760px;width:900px;height:900px;perspective:1100px">
  <div style="position:absolute;left:150px;top:60px;width:600px;height:330px;border-radius:18px;overflow:hidden;border:2px solid #555;background:#111">
    <img src="{ST}/F17.png" style="width:100%;height:100%;object-fit:cover;object-position:50% 30%;filter:grayscale(.2)">
    <div style="position:absolute;left:50%;top:14px;transform:translateX(-50%);font:700 18px Inter;letter-spacing:4px;color:#fff;background:rgba(0,0,0,.6);padding:4px 14px;border-radius:999px">AFTER</div></div>
  <div style="position:absolute;left:0;top:390px;width:900px;height:460px;transform:rotateX(55deg);transform-origin:50% 0;background:linear-gradient(180deg,#2a2a2a,#0d0d0d);border-radius:12px;padding:30px 40px">
    {''.join(f'<div style="height:52px;margin-bottom:16px;border-radius:10px;background:#1b1b1b;position:relative">' + ''.join(f'<div style="position:absolute;left:{x}px;top:6px;width:{w}px;height:40px;border-radius:8px;background:{c};box-shadow:0 0 10px {c}"></div>' for x, w in blocks) + '</div>'
              for c, blocks in [(VIOLET, [(0, 300), (320, 200), (540, 260)]), (MAG, [(80, 220), (330, 340)]), (LILAC, [(0, 160), (190, 180), (400, 120), (560, 220)]), (ORANGE, [(120, 420), (580, 180)])])}
    <div style="position:absolute;left:470px;top:0;bottom:0;width:5px;background:#fff;box-shadow:0 0 16px #fff"></div></div>
  <div style="position:absolute;left:-60px;top:60px;width:210px;height:330px;transform:perspective(700px) rotateY(55deg);transform-origin:100% 50%;background:linear-gradient(90deg,#0c0c0c,#222);border-radius:12px;padding:30px">
    <div style="font:600 20px Inter;color:#bbb;margin-bottom:14px">Sound</div>{''.join(f'<div style="height:6px;border-radius:3px;background:#444;margin:22px 0;position:relative"><div style="position:absolute;left:{p}%;top:-8px;width:20px;height:20px;border-radius:50%;background:{VIOLET}"></div></div>' for p in (30, 70, 50))}</div>
  <div style="position:absolute;left:750px;top:60px;width:210px;height:330px;transform:perspective(700px) rotateY(-55deg);transform-origin:0 50%;background:linear-gradient(270deg,#0c0c0c,#222);border-radius:12px;padding:30px;text-align:right">
    <div style="font-family:Antonio;font-weight:700;font-size:52px;background:{CHROME};-webkit-background-clip:text;color:transparent">RESULTS</div>
    <div style="font:400 20px Inter;color:#aaa">200+ projects</div></div></div>'''
V['V8_F17'] = ('3D room (EDITED by Claude style)', "I've edited more than…",
               'Full-screen dark ribbed-curtain room (your circled V04 “THIS REEL WAS EDITED by Claude”). A chrome condensed “MORE THAN” under small tracked “I’VE EDITED”, with a script “200 videos” crossing it. Below, a 3D stage: your footage on the back wall with an “AFTER” chip, an editing timeline lying on the floor with a glowing playhead, side walls angled in with sound sliders and a chrome “RESULTS”. Camera dollies in slightly over 1 s.',
               room)

# ⑤ V03 contract / 3D-tracked text + outlined pill → S04 “you're missing clients”
surf = (f'<div class="abs" style="inset:0;overflow:hidden"><img src="{PH}/handshake.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform:scale(1.12)"></div>'
        f'<div class="abs" style="inset:0;background:linear-gradient(180deg,rgba(25,13,50,.15),rgba(25,13,50,.65))"></div>'
        f'<div class="abs" style="left:40px;top:880px;width:1000px;perspective:900px"><div style="transform:rotateX(50deg) rotateZ(-9deg);transform-origin:50% 100%;text-align:center">'
        f'<div style="display:inline-block;padding:4px 46px;border:7px solid {CREAM};border-radius:999px;font-family:Antonio;font-weight:700;font-size:120px;color:{CREAM};'
        f'box-shadow:0 0 24px rgba(0,0,0,.4)">YOU\'RE MISSING</div>'
        f'<div class="giant ttl" style="position:relative;font-size:220px;letter-spacing:-6px;margin-top:10px">CLIENTS</div></div></div>'
        f'<div class="abs" style="left:430px;top:1440px;transform:rotate(-10deg);font-family:Pinyon;font-size:170px;color:{ROSE};text-shadow:0 0 18px rgba(255,126,200,.6);'
        f'-webkit-mask-image:linear-gradient(90deg,#000 62%,transparent 70%)">missed</div>')
V['V8_F16'] = ('3D-tracked text on the surface', "you're missing clients,",
               'Full-screen photo cutaway. The words lie flat on the table in perspective and track with the slow push-in, like your circled V03 contract: “YOU’RE MISSING” inside an outlined pill, “CLIENTS” big below it, and a red-pink script “missed” writing on beside them. No separate caption: the text on the surface is the caption.',
               surf)

# ⑥ V03 arc text around a circle window in a scene → S13 “it's a whole new world.”
def arc2(cx, cy, r, text, fs, start, sweep):
    a0, a1 = math.radians(start), math.radians(start + sweep)
    d = f'M{cx+r*math.cos(a0):.0f} {cy+r*math.sin(a0):.0f} A{r} {r} 0 0 1 {cx+r*math.cos(a1):.0f} {cy+r*math.sin(a1):.0f}'
    spans = ''.join(f'<tspan fill="{[CREAM, MAG][(i // 1) % 2 if ch != " " else 0]}">{ch}</tspan>' for i, ch in enumerate(text))
    return (f'<svg class="abs" style="left:0;top:0;overflow:visible" width="1080" height="1920"><defs><path id="a{r}" d="{d}"/></defs>'
            f'<text style="font-family:Antonio;font-weight:700;font-size:{fs}px;letter-spacing:6px;filter:drop-shadow(0 4px 10px rgba(0,0,0,.6))">'
            f'<textPath href="#a{r}" startOffset="50%" text-anchor="middle">{spans}</textPath></text></svg>')
scene = (f'<div class="abs" style="inset:0;overflow:hidden"><img src="{PH}/console_wide.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform:scale(1.15)"></div>'
         f'<div class="abs" style="inset:0;background:linear-gradient(180deg,rgba(128,80,232,.18),rgba(25,13,50,.55))"></div>'
         + face_circle(8, 540, 980, 250, 540, 700, 1.0) +
         f'<div class="abs" style="left:290px;top:730px;width:500px;height:500px;border-radius:50%;border:6px solid rgba(244,238,255,.85);box-shadow:0 0 30px rgba(0,0,0,.5),inset 0 0 40px rgba(0,0,0,.4)"></div>'
         + arc2(540, 980, 300, "IT'S A WHOLE NEW", 92, 195, 150) + letters('WORLD', 270, 1350, 175, 5, 0.03))
V['V7_F8'] = ('arc text around a circle window', "it's a whole new world.",
              'Full-screen photo scene (mixing desk) with a round window cut into it showing you, like your circled V03 “AND WHAT THAT”. “IT’S A WHOLE NEW” arcs over the window in condensed two-tone letters (cream / pink alternating), and “WORLD” lands below in big tilted two-tone letters. The window rim glows white.',
              scene)

# ⑦ V05 “Let's rebuild your credit” white/gold explainer → S15 “but your videos get to a…”
def gold_card(x, y, rot, blur=0):
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:520px;height:320px;border-radius:34px;transform:rotate({rot}deg);filter:blur({blur}px);'
            f'background:linear-gradient(135deg,#FFE9A8,#F2B536 45%,#C98410 75%,#FFD772);box-shadow:0 30px 60px rgba(160,100,0,.35)">'
            f'<div style="position:absolute;left:40px;top:96px;width:76px;height:58px;border-radius:12px;background:linear-gradient(135deg,#fff4c7,#d9a43b)"></div>'
            f'<div style="position:absolute;left:40px;bottom:44px;font:600 40px \'Inter\';letter-spacing:6px;color:rgba(90,55,0,.75)">SFX · 0200</div>'
            f'<div style="position:absolute;right:36px;top:36px">{ic("wave",60,"#7a4c00")}</div></div>')
white = (f'<div class="abs" style="inset:0;background:radial-gradient(70% 50% at 45% 50%,#FFFFFF,#FFF9EC 55%,#FBEFD2)"></div>'
         + gold_card(-200, 120, -32) + gold_card(700, 1520, 28, 2) +
         f'<div class="abs" style="left:60px;top:830px"><div style="font:600 64px Inter;color:{INK};letter-spacing:-1.5px">Let\'s</div>'
         f'<div style="font:800 230px Inter;color:{INK};letter-spacing:-12px;line-height:.86">level up</div>'
         f'<div style="margin:14px 0 0 300px"><span style="display:inline-block;padding:8px 30px;border-radius:999px;background:linear-gradient(90deg,#F2B536,#E89A1E);'
         f'font:600 44px Inter;color:#fff;box-shadow:0 8px 20px rgba(200,120,0,.35)">your videos</span></div></div>')
V['V8_F20'] = ('white & gold explainer', 'but your videos get to a…',
               'Cut to a bright white/cream explainer (your circled V05 “Let’s rebuild your credit”): small “Let’s”, a heavy “level up”, and a gold pill “your videos” under it. Two gold cards (sound-pack cards with a chip and waveform) fly in from the top-left and bottom-right corners, tilted, one with motion blur.',
               white)

# ⑧ V05 14.0 s glowing checker blocks + cursor on the cut back → S16 “new level.”
blocks = ''.join(f'<div class="abs" style="left:{x}px;top:{y}px;width:110px;height:110px;background:{c};opacity:{o};box-shadow:0 0 40px {c},0 0 90px {c}"></div>'
                 for x, y, c, o in [(0, 560, VIOLET, .85), (110, 670, LILAC, .7), (0, 780, VIOLET, .55), (110, 450, MAG, .45)])
cur = '<svg class="abs" style="left:430px;top:1660px" width="64" height="74" viewBox="0 0 24 28"><path d="M2 2l18 11-8 2 5 9-3 2-5-9-6 6z" fill="#fff" stroke="#000" stroke-width="1.2"/></svg>'
lab10, body10 = B7[10]
V['V7_F10'] = ('glow checker blocks + cursor', 'but your videos get to a new level.',
               'Back on you with the cut: big glowing checker blocks flash on the left edge and fade over 10 f, and a cursor drifts in from below (your circled V05 cut at 14.0 s). Then “NEW LEVEL” lands in two-tone letters with the spark travelling across, and the level meter sits top-right.',
               body10 + blocks + cur)

TIMES = {'V7_F2': 3.55, 'V7_F3': 7.95, 'V7_F5': 11.6, 'V8_F17': 10.4, 'V8_F16': 5.2, 'V7_F8': 18.6, 'V8_F20': 21.0, 'V7_F10': 22.3}
for src, (label, words, motion, body) in V.items():
    page(src, body, label, TIMES[src])

seq = json.load(open(f'{W}/tools/sb_v8.json'))
for r in seq:
    r['circled'] = r['src'] in V
    if r['circled']:
        label, words, motion, body = V[r['src']]
        r['mode'], r['motion'], r['img'] = label, motion, f'V9_{r["src"]}'
    else:
        r['img'] = r['src']
json.dump(seq, open(f'{W}/tools/sb_v9.json', 'w'), ensure_ascii=False, indent=0)
print('v9 restyled', len(V))
