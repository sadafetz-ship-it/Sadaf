#!/usr/bin/env python3
"""Storyboard v8: v7 (14 beats) + 7 new in-between beats with more editing techniques from the Dec 2026 references.
New beats written in purple tokens to frames/V8_F<15..21>.html (gradblend recolours them). Also writes tools/sb_v8.json (time-ordered)."""
import runpy, sys, json, random, math
W = sys.argv[1]
sys.argv = ['gen7.py', W]
g = runpy.run_path(f'{W}/tools/gen7.py')
CSS, CSS6, caption, talk, world, ic, ST, PH = g['CSS'], g['CSS6'], g['caption'], g['talk'], g['world'], g['ic'], g['ST'], g['PH']
lockup, checker, letters = g['lockup'], g['checker'], g['letters']
INK, DEEP, VIOLET, LILAC, MIST, MAG, ROSE, CREAM = g['INK'], g['DEEP'], g['VIOLET'], g['LILAC'], g['MIST'], g['MAG'], g['ROSE'], g['CREAM']

def page(n, body, label, t):
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}</style></head><body>{body}<div class="tag">F{n} · {t:.2f}s · {label}</div></body></html>'
    open(f'{W}/frames/V8_F{n}.html', 'w').write(html)

N = {}
# F15 0.10 — V01 light-leak flash intro: warm leak sweeps across, footage soft, first word blurs in
leak = (f'<div class="abs" style="inset:0;background:radial-gradient(60% 45% at 12% 30%,rgba(255,255,255,.95),rgba(128,80,232,.85) 35%,transparent 70%),'
        f'radial-gradient(50% 40% at 85% 75%,rgba(198,91,242,.75),transparent 70%);mix-blend-mode:screen"></div>')
body = (f'<div style="position:absolute;inset:0;filter:blur(6px);transform:scale(1.08)"><img class="bg" src="{ST}/F15.png"></div><div class="tint"></div><div class="grade"></div>'
        + leak + checker(90, 1200, 34) + checker(860, 380, 34) + caption('~Not~'))
N[15] = (0.10, '0.00–0.26', 'light-leak intro', '“Not…”',
         'The reel opens on a warm light leak (white core → yellow → pink) sweeping in from the left while the footage settles from blur 6 px and scale 1.08 → sharp over 9 f. Checker pixels blink at two corners. The first word blurs in. (ref V01 opening flash)',
         'whoosh_air + light-reveal shimmer (no riser: no name lands here)', body)

# F16 5.20 — V02/V03 full-screen photo cutaway on the noun + V03 3D-tracked text on the surface + handwritten write-on
body = (f'<div class="abs" style="inset:0;overflow:hidden"><img src="{PH}/handshake.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform:scale(1.12)"></div>'
        f'<div class="abs" style="inset:0;background:linear-gradient(180deg,rgba(25,13,50,.25),rgba(25,13,50,.7))"></div>'
        f'<div class="abs" style="left:60px;top:1060px;width:960px;perspective:900px"><div style="transform:rotateX(52deg) rotateZ(-8deg);transform-origin:50% 100%;text-align:center">'
        f'<div class="giant ttl" style="position:relative;font-size:200px;letter-spacing:-6px">CLIENTS</div></div></div>'
        f'<div class="abs" style="left:470px;top:1420px;transform:rotate(-10deg);font-family:Pinyon;font-size:170px;color:{ROSE};text-shadow:0 0 18px rgba(255,126,200,.6);'
        f'-webkit-mask-image:linear-gradient(90deg,#000 62%,transparent 70%)">missed</div>'
        + caption("you're missing", heavy=None, bottom=1560))
N[16] = (5.20, '4.58–5.54', 'photo cutaway + 3D text', '“you’re missing clients,”',
         'Hard cut to a full-screen photo (handshake) with a slow Ken Burns push (1.12 → 1.0). “CLIENTS” lies flat on the table in 3D perspective, as if printed on it (ref V03 contract). “missed” writes on in red-pink script ink, left → right, over 12 f (ref V03 “ACCEPTED”). Back to the speaker on “better”.',
         'paper_slide on the cut, soft impact on CLIENTS', body)

# F17 10.40 — V04 3D tilted editing timeline plane behind the speaker
r = random.Random(4)
rows = ''
for k, col in enumerate([VIOLET, MAG, LILAC, DEEP, ROSE]):
    x = 0; blocks = ''
    while x < 1500:
        w = r.randint(90, 260)
        blocks += f'<div style="position:absolute;left:{x}px;top:4px;width:{w-10}px;height:52px;border-radius:10px;background:{col};opacity:.9;box-shadow:0 0 12px {col}"></div>'
        x += w + r.randint(0, 40)
    rows += f'<div style="position:relative;height:64px;margin-bottom:10px;background:rgba(25,13,50,.55);border-radius:12px">{blocks}</div>'
plane = (f'<div class="abs" style="left:-220px;top:260px;width:1520px;perspective:1100px"><div style="transform:rotateX(58deg) rotateZ(-14deg);transform-origin:50% 0;'
         f'padding:26px;border-radius:30px;background:rgba(25,13,50,.82);border:2px solid {LILAC};box-shadow:0 0 60px rgba(128,80,232,.5)">{rows}'
         f'<div style="position:absolute;left:820px;top:0;bottom:0;width:6px;background:{CREAM};box-shadow:0 0 18px #fff"></div></div></div>')
mini = f'''<div class="glass" style="left:640px;top:1040px;width:400px;height:150px;border-radius:30px">
  <div class="abs" style="left:26px;top:20px;font:700 24px Inter;letter-spacing:3px;color:{LILAC}">TIMELINE</div>
  <div class="abs" style="left:26px;top:62px;font:800 56px Inter;color:#fff">200 <span style="font:400 26px Inter;color:{LILAC}">projects</span></div></div>'''
N[17] = (10.40, '9.58–10.72', '3D tilted timeline', '“I’ve edited more than…”',
         'A huge editing timeline tilts in behind you on a 3D plane (rotateX 58°, rotateZ −14°), clips in the blend colours, a glowing playhead sweeping across (ref V04 tilted UI plane). A small glass “TIMELINE · 200 projects” chip pops beside you. Hands over to the counter card on “200”.',
         'ref_wheel (low) as the playhead moves', talk(17, behind=plane, over=mini, cap=caption("I've edited more than", bottom=300)))

# F18 13.40 — V03 random-order letter reveal, mixed fonts
def scramble(text, x, y, fs, seed, shown=0.7):
    rr = random.Random(seed); h = f'<div class="abs" style="left:{x}px;top:{y}px;white-space:nowrap">'
    for i, ch in enumerate(text):
        vis = ch == ' ' or rr.random() < shown
        fam = "font-family:Pinyon;font-weight:400;text-transform:none" if i % 3 == 1 else "font-family:Inter;font-weight:800"
        col = [CREAM, VIOLET, MAG][i % 3]
        h += f'<span class="lt" style="{fam};font-size:{fs}px;color:{col};opacity:{1 if vis else 0};transform:rotate({rr.uniform(-6,6):.0f}deg)">{"&nbsp;" if ch==" " else ch}</span>'
    return h + '</div>'
over = scramble('a FEW weeks', 90, 1180, 118, 9, 0.8) + scramble('AGO', 600, 1330, 150, 3, 0.67) + checker(880, 1180) + checker(120, 1450)
N[18] = (13.40, '12.98–13.88', 'random-order letters', '“…until a few weeks ago”',
         '“a FEW weeks AGO” builds letter by letter in random order, mixing Inter Black caps with the formal script (ref V03 “your own home inspector”). About 2 letters land per frame, so the word is complete by 0.5 s. Checker pixels blink.',
         'ref_typing_b (very low, 0.15)', talk(18, over=over, cap=''))

# F19 15.15 — V01 ink / brush swipe transition into the explainer
ink = (f'<svg class="abs" style="left:0;top:0" width="1080" height="1920"><g fill="#0B0618">'
       f'<path d="M-80 520 C 200 380 420 640 700 430 C 900 280 1100 420 1200 300 L1200 1500 C 900 1640 700 1380 420 1560 C 220 1690 60 1500 -80 1620 Z"/>'
       f'<path d="M820 180 l220 -60 l-40 120 z M120 1700 l160 40 l-120 90 z M960 1580 l120 -20 l-30 110 z" opacity=".85"/></g></svg>')
reveal = (f'<div class="abs" style="inset:0;clip-path:polygon(0 33%,30% 24%,62% 26%,100% 15%,100% 76%,64% 80%,38% 84%,0 86%)">{world(19)}'
          f'<div class="abs" style="left:0;right:0;top:760px;text-align:center"><div class="setup" style="font-size:64px">The importance of</div></div></div>')
N[19] = (15.15, '14.86–15.34', 'ink-swipe transition', '“…this. The importance…”',
         'Dark ink/brush shapes swipe diagonally across the frame (8 f) and the explainer world is revealed inside the brush stroke; flying ink chips trail off the edges (ref V01 LOSSES → Expectations swipe). Replaces the light-beam sweep on this cut.',
         'whoosh + paper_slide (the swipe), no pops', talk(19, over=ink + reveal))

# F20 21.00 — V01 white explainer: rising bar chart + icons
bars = ''.join(f'<div class="abs" style="left:{170+i*150}px;bottom:560px;width:110px;height:{h}px;border-radius:22px 22px 8px 8px;'
               f'background:linear-gradient(0deg,rgba(185,154,245,.35),{VIOLET});box-shadow:0 10px 30px rgba(128,80,232,.35)"></div>' for i, h in enumerate([150, 250, 380, 540, 720]))
arrow = (f'<svg class="abs" style="left:0;top:0" width="1080" height="1920"><path d="M160 1260 L420 1120 L560 1160 L880 860" fill="none" stroke="{MAG}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'
         f'<path d="M840 850 L900 840 L885 905 Z" fill="{MAG}"/></svg>')
pops = ''.join(f'<div class="abs" style="left:{x}px;top:{y}px;width:96px;height:96px;border-radius:28px;background:linear-gradient(180deg,{VIOLET},{DEEP});display:flex;align-items:center;justify-content:center;box-shadow:0 10px 24px rgba(128,80,232,.45)">{ic(i,56)}</div>'
               for x, y, i in [(860, 690, 'play'), (90, 760, 'star'), (930, 1010, 'user')])
white = (f'<div class="abs" style="inset:0;background:radial-gradient(80% 60% at 50% 40%,#FFFFFF,#F6F1FF 60%,#E9DEFF)"></div>' + bars + arrow + pops +
         f'<div class="abs" style="left:0;right:0;top:300px;text-align:center"><div style="font:700 40px Inter;letter-spacing:6px;color:{INK};opacity:.7">BUT YOUR</div>'
         f'<div class="ttl" style="position:relative;display:inline-block;font-family:Pinyon;font-weight:400;letter-spacing:0;line-height:1.15;font-size:190px;padding:0 50px">videos</div></div>')
N[20] = (21.00, '20.50–21.90', 'white chart explainer', '“but your videos get to a…”',
         'Cut to a bright white explainer (ref V01 “chasing LOSSES” / “Expectations”, flipped positive): bars grow left → right (2 f stagger), a trend arrow draws up, and icon tiles (play / star / clients) pop around it. Script “videos” with Inter caps “BUT YOUR” above. Cuts back to you for “new level”.',
         'pop_ui ×3 on the icons, ref_wheel under the bars', white)

# F21 23.40 — V02 colour panel slides in behind the speaker + serif italic accent
panel = (f'<div class="abs" style="left:0;top:0;width:1080px;height:1050px;background:linear-gradient(135deg,{VIOLET},{MAG});'
         f'clip-path:polygon(0 0,100% 0,100% 88%,0 100%);box-shadow:0 0 80px rgba(128,80,232,.6)"></div>')
txt = (f'<div class="abs" style="left:60px;top:170px"><div style="font:700 44px Inter;letter-spacing:6px;color:{INK}">I WANT TO SHARE</div>'
       f'<div class="serif" style="font-size:124px;color:{INK};line-height:1">the exact same</div></div>')
N[21] = (23.40, '22.40–24.06', 'colour panel slide-in', '“I want to share with you the exact same…”',
         'A solid blend-colour panel wipes in behind you from the top (8 f, skewed bottom edge) and your cut-out stays in front (ref V02 teal panel). On it: Inter caps “I WANT TO SHARE” + a serif italic accent line “the exact same” (ref V02 serif italic). The phone card then rises on “video”.',
         'paper_slide on the panel wipe', talk(21, behind=panel + txt, cap=''))

for n, (t, rng, label, words, motion, sfx, body) in N.items():
    page(n, body, label, t)

# time-ordered storyboard: v7 beats + new beats
old = {r['n']: r for r in json.load(open(f'{W}/tools/sb_v7.json'))}
T7 = [1.95, 3.55, 7.95, 9.45, 11.6, 14.9, 16.9, 18.6, 19.9, 22.3, 24.4, 26.3, 27.6, 29.1]
seq = [dict(src=f'V7_F{n}', t=T7[n-1], range=old[n]['t'], mode=old[n]['mode'], words=old[n]['words'], motion=old[n]['motion'], sfx=old[n]['sfx'], new=False) for n in range(1, 15)]
seq += [dict(src=f'V8_F{n}', t=t, range=rng, mode=label, words=words.strip('“”'), motion=motion, sfx=sfx, new=True) for n, (t, rng, label, words, motion, sfx, body) in N.items()]
seq.sort(key=lambda r: r['t'])
for i, r in enumerate(seq, 1): r['s'] = i
json.dump(seq, open(f'{W}/tools/sb_v8.json', 'w'), ensure_ascii=False, indent=0)
print('v8 new beats:', len(N), 'total', len(seq))
