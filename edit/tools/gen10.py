#!/usr/bin/env python3
"""Storyboard v10: curved text in the user's circled V03 “AND WHAT THAT” style
(condensed caps hugging a circle, per-WORD colour: cream / deep red / cream, soft shadow) on 4 beats.
Writes frames/V10_<src>.html and tools/sb_v10.json."""
import runpy, sys, json, math
W = sys.argv[1]
sys.argv = ['gen9.py', W]
g9 = runpy.run_path(f'{W}/tools/gen9.py'); g7 = g9['g7']
CSS, CSS6, caption, talk, face_circle, letters = g7['CSS'], g7['CSS6'], g7['caption'], g7['talk'], g7['face_circle'], g7['letters']
INK, DEEP, VIOLET, LILAC, MAG, CREAM, PH, ST = g7['INK'], g7['DEEP'], g7['VIOLET'], g7['LILAC'], g7['MAG'], g7['CREAM'], g7['PH'], g7['ST']
RED = DEEP  # → dark berry-red in the sunset blend, like the reference's dark crimson word

def curve(cx, cy, r, words, fs, start=200, sweep=140, uid='c'):
    """words: list of (text, colour). Text centred on an arc over (cx, cy)."""
    a0, a1 = math.radians(start), math.radians(start + sweep)
    d = f'M{cx+r*math.cos(a0):.0f} {cy+r*math.sin(a0):.0f} A{r} {r} 0 0 1 {cx+r*math.cos(a1):.0f} {cy+r*math.sin(a1):.0f}'
    spans = ' '.join(f'<tspan fill="{c}"' + (' stroke="rgba(255,240,220,.55)" stroke-width="1.6" paint-order="stroke"' if c == RED else '') + f'>{t}</tspan>' for t, c in words)
    return (f'<svg class="abs" style="left:0;top:0;overflow:visible" width="1080" height="1920"><defs><path id="{uid}" d="{d}"/></defs>'
            f'<text style="font-family:Antonio;font-weight:700;font-size:{fs}px;letter-spacing:3px;filter:drop-shadow(0 3px 6px rgba(0,0,0,.55)) drop-shadow(0 0 1px rgba(0,0,0,.6))">'
            f'<textPath href="#{uid}" startOffset="50%" text-anchor="middle" xml:space="preserve">{spans}</textPath></text></svg>')

def lens(cx, cy, r):
    """Clear glass lens rim like the reference's circle window."""
    return (f'<div class="abs" style="left:{cx-r}px;top:{cy-r}px;width:{2*r}px;height:{2*r}px;border-radius:50%;'
            f'background:radial-gradient(circle at 32% 26%,rgba(255,255,255,.35),rgba(255,255,255,0) 38%),radial-gradient(circle,transparent 78%,rgba(255,255,255,.28) 92%,rgba(255,255,255,.6) 100%);'
            f'box-shadow:0 10px 40px rgba(0,0,0,.45)"></div>')

def page(src, body, label, t):
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CSS6}</style></head><body>{body}<div class="tag">{src} · {t:.2f}s · {label}</div></body></html>'
    open(f'{W}/frames/V10_{src}.html', 'w').write(html)

V = {}
# S13 “it's a whole new world” — exact reference look: photo scene, glass lens window, curved words hugging the top
scene = (f'<div class="abs" style="inset:0;overflow:hidden"><img src="{PH}/console_wide.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform:scale(1.15)"></div>'
         f'<div class="abs" style="inset:0;background:linear-gradient(180deg,rgba(128,80,232,.18),rgba(25,13,50,.55))"></div>'
         + face_circle(8, 540, 1000, 240, 540, 700, 1.0) + lens(540, 1000, 240)
         + curve(540, 1000, 268, [("IT'S", CREAM), ('A WHOLE', RED), ('NEW', CREAM)], 84, 188, 164, 'c13')
         + letters('WORLD', 270, 1350, 175, 5, 0.03))
V['V7_F8'] = (18.6, 'curved words over a glass lens', 'Your circled V03 “AND WHAT THAT”: a clear glass lens window into the scene with “IT’S · A WHOLE · NEW” curving tight over its top, one colour per word (cream / deep red / cream), condensed caps with a soft shadow. The words bend on letter by letter left → right (2 f stagger). “WORLD” lands below.', scene)

# S08 “I've edited more than 200 videos” — words curve over the head along the sunburst dial
dial_body = g9['V']['V7_F5'][3].replace("I\\'ve edited more than", '').replace("I've edited more than", '')
V['V7_F5'] = (11.6, 'curved words along the dial', '“I’VE EDITED · MORE · THAN” curves over your head along the top of the sunburst dial (cream / deep red / cream), the same style as your circled “AND WHAT THAT”. Under it, bottom-left, the serif “200 videos” box. The curved words sit behind your head, so nothing covers your face.',
              talk(5, behind=g9['dial'] + curve(540, 700, 395, [("I'VE EDITED", CREAM), ('MORE', RED), ('THAN', CREAM)], 92, 210, 120, 'c08'), over=g9['box_label'].replace("I\\'ve edited more than", '').replace("I've edited more than", ''), cap=''))

# S18 “the exact same video” — phone arc restyled per word
V['V7_F11'] = (24.4, 'curved words over the phone', '“THE EXACT · SAME · VIDEO” curves over the phone in the circled style (cream / deep red / cream), as if wrapped around an invisible circle the phone sits in.',
               talk(11, over=g7['phone'] + curve(540, 1460, 400, [('THE EXACT', CREAM), ('SAME', RED), ('VIDEO', CREAM)], 84, 207, 126, 'c18'),
                    cap=caption('I want to share with you', bottom=1690)))

# S19 “that helped me master these skills” — curve over the Skills ellipse
skills = (f'<div class="opill" style="left:250px;top:1150px;width:580px;height:250px"></div>'
          f'<div class="abs" style="left:0;right:0;top:1150px;text-align:center"><span class="ttl" style="position:relative;font-family:Pinyon;font-weight:400;letter-spacing:0;line-height:1.2;font-size:200px;padding:0 50px">Skills</span></div>'
          + curve(540, 1360, 330, [('HELPED ME', CREAM), ('MASTER', RED), ('THESE', CREAM)], 66, 192, 156, 'c19')
          + g7['checker'](900, 1230) + g7['checker'](200, 1420))
V['V7_F12'] = (26.3, 'curved words over the Skills ellipse', '“HELPED ME · MASTER · THESE” curves over the glowing “Skills” ellipse (cream / deep red / cream, circled style). The script “Skills” sits inside the ellipse. The caption shortens to “that…” since the curve carries the words.',
               talk(12, over=skills, cap=caption('that', bottom=300)))


# S07 user: “I want the phone mockup not the background” → only the 3D mockup, floating over the real footage; title behind the head
room = g9['V']['V8_F17'][3]
mock = room[room.index('<div class="abs" style="left:90px;top:760px;width:900px;height:900px;perspective:1100px">'):]
mock = mock.replace('<div class="abs" style="left:90px;top:760px;width:900px;height:900px;perspective:1100px">',
                    '<div class="abs" style="left:90px;top:1040px;width:900px;height:900px;perspective:1100px;transform:scale(.8);transform-origin:50% 0;filter:drop-shadow(0 30px 50px rgba(0,0,0,.6))">', 1)
title = (f'<div class="abs" style="left:0;right:0;top:150px;text-align:center"><div style="font:600 30px Inter;letter-spacing:12px;color:#e8e8e8;text-shadow:0 2px 8px rgba(0,0,0,.6)">I\'VE EDITED</div>'
         f'<div style="font-family:Antonio;font-weight:700;font-size:250px;line-height:.9;letter-spacing:-3px;background:{g9["CHROME"]};-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 8px 20px rgba(0,0,0,.6))">MORE THAN</div></div>')
script = f'<div class="abs" style="left:330px;top:340px;font-family:Pinyon;font-size:130px;color:{VIOLET};text-shadow:0 0 20px rgba(128,80,232,.5),0 3px 10px rgba(0,0,0,.6)">200 videos</div>'
V['V8_F17'] = (10.4, '3D mockup over your footage', 'Your real footage stays full-screen (no dark room). Only the 3D mockup floats on the chest: a screen showing your clip with an “AFTER” chip, the editing timeline lying on a floor in front of it with a glowing playhead, and two angled side panels (sound sliders / chrome “RESULTS”). Chrome “MORE THAN” sits behind your head with “I’VE EDITED” above, and the script “200 videos” crosses it. The mockup rises in with a slight 3D tilt-up over 12 f.',
               talk(17, behind=title + script, over=mock, cap=''))

for src, (t, label, motion, body) in V.items():
    page(src, body, label, t)

seq = json.load(open(f'{W}/tools/sb_v9.json'))
for r in seq:
    r['curved'] = r['src'] in V
    if r['curved']:
        t, label, motion, body = V[r['src']]
        r['mode'], r['motion'], r['img'] = label, motion, f'V10_{r["src"]}'
json.dump(seq, open(f'{W}/tools/sb_v10.json', 'w'), ensure_ascii=False, indent=0)
print('v10 curved beats', len(V))
