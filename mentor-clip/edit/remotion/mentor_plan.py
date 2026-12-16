"""Scene plan for the mentor edit (palette A). Writes src/mentor/data.ts for the Remotion build and plan.json for the planner."""
import json, re
S = '/tmp/claude-0/s/678678331879/scratchpad'
FPS = 30
shots = json.load(open(S + '/work/raw_shots.json'))
words = [{'w': w['w'], 's': w['s'], 'e': w['e']} for sh in shots for w in sh['words']]
# merge "well" + "-being"
m = []
for w in words:
    if w['w'].startswith('-') and m: m[-1]['w'] += w['w']; m[-1]['e'] = w['e']
    else: m.append(dict(w))
words = m
f = lambda t: round(t * FPS)

# Inserts: (t0, t1, kind, props, plan text for the planner)
INS = [
 (1.70, 3.40, 'path', {}, ('Data / diagram', 'Dark background with dot grid. A red path draws upward ("along the way") between two paper sticky notes: "you" at the bottom, MENTOR pops at the top on "guiding".', 'you → MENTOR', 'Path draw-on 1.1 s, marker pop on "guiding"')),
 (7.20, 8.55, 'chess', {'at': 8.24}, ('3D prop / object', 'Flat black-and-white checkerboard (reference layout): one white king standing in the middle, black pawns around; red speech bubble THE ONE points at it, paper label I HAD A FEW, BUT… below.', 'I had a few, but / THE ONE', 'Image settles 108→100 %; hero on "one"')),
 (9.45, 10.87, 'computer', {'name': 'DR. HARRISON', 'at': 9.68}, ('UI / screen', 'Beige retro computer on a green studio backdrop. A retro window "mentor.exe" opens on the screen and types DR. HARRISON.', 'DR. HARRISON', 'Window pops on "Dr.", name types on')),
 (10.87, 12.90, 'gift', {'at': 12.20}, ('3D prop / object', 'Halftone cut-out gift box (red ribbon the only colour) with sparkle doodles on dark charcoal. Setup line at the top, TREMENDOUS WAYS blurs in.', 'he blessed me in TREMENDOUS WAYS', 'Push-in; hero blur-in on "tremendous"')),
 (14.10, 15.80, 'poster', {'title': 'LIKE A MOVIE', 'at': 14.55}, ('Composite / collage', 'SKY SCENE 1: fairy-tale castle on the clouds; his black-and-white shot as a film poster floating in front; five stars.', 'LIKE A MOVIE', 'Poster slams in over the castle, title on "movie"')),
 (15.80, 16.95, 'stickies', {'notes': [['at one point', 15.80, 'hand'], ['I can do', 16.18, 'hand'], ['NOTHING', 16.50, 'heavy'], ['but…', 16.70, 'hand']]}, ('List', 'Dark background with dot grid. Paper-texture sticky notes pin on one by one with his words: at one point / I can do / NOTHING (red note) / but… Then cut back to his black-and-white shot on CRY.', 'I can do NOTHING but…', 'Each note pops 0→110→100 % on its word, slight shake')),
 (19.85, 20.97, 'stamp', {'text': 'NEVER BEFORE', 'at': 19.92}, ('Talking head + hero word', 'Wide shot kept bright and clear; a red ink stamp hits low in the frame.', 'NEVER BEFORE', 'Stamp scale 140→100 % with shake on "before"')),
 (23.00, 24.53, 'typecard', {'setup': 'you would think it would only come from', 'hero': 'FAMILY', 'at': 23.70}, ('Type card', 'Warm family dinner table from above (hands only); a taped cream card with a huge red FAMILY.', 'only come from FAMILY', 'Setup types on; FAMILY blurs in on its word')),
 (28.60, 31.75, 'notes', {'title': 'BLESSED ME WITH', 'items': [['Scholarships', 29.00], ['Things I needed', 29.72], ['A place to stay', 30.92]]}, ('List', 'Dark desk with cash stacks, grad cap, diploma and a house key under a lamp; three paper notes pin on, one per item, as he says them.', 'Scholarships · Things I needed · A place to stay', 'Each note pops 0→110→100 % on its word')),
 (34.80, 36.40, 'polaroid', {'text': 'like a second child', 'at': 35.30}, ('Composite / collage', 'Family-album feel: his shot in a tilted warm black-and-white polaroid, a second print behind; handwritten red caption.', 'like a second child', 'Polaroid drops and settles; handwriting on "second"')),
 (39.70, 41.40, 'redcard', {'setup': 'there are', 'hero': 'GOOD PEOPLE', 'tag': 'out there', 'ats': [39.96, 40.22, 40.76]}, ('Type card', 'Red stage spotlight. "there are" small, GOOD PEOPLE huge, "out there" small. Covers the host listening shot.', 'GOOD PEOPLE', 'Hard cut in; words land on their syllables')),
 (44.30, 45.47, 'hands', {'at': 45.04}, ('B-roll', 'SKY SCENE 2: a hand reaching down from the clouds to pull another hand up. Setup line, HELPED blurs in.', 'when you are being HELPED', 'Slow push-in; hero on "helped"')),
 (46.85, 48.33, 'endcard', {'words': [['PAY', 46.96], ['IT', 47.42], ['FORWARD', 47.58]]}, ('Type card', 'His black-and-white halftone shot under a red wash; PAY / IT / FORWARD stack up word by word; FORWARD on a cream box.', 'PAY IT FORWARD', 'Each word slams on its syllable; hold to the end')),
]
# Footage treatments (times in raw-cut seconds)
TREAT = {'dull': [[3.40, 4.33], [31.75, 33.67]], 'gray': [[16.95, 17.50], [19.85, 20.97]], 'punch': [6.62, 16.98, 39.18, 44.24], 'focus': [43.95, 44.24]}
HEROES = {'mentor', 'process', 'definitely', 'few', 'blessed', 'tremendous', 'cry', 'never', 'stuff', 'done', 'barely', 'knew',
          'awesome', 'treated', 'needed', 'care', 'well-being', 'know', 'realize', 'helped', 'take', 'sticks', 'disney'}
TEXT_INSERTS = {'stickies', 'path', 'chess', 'computer', 'gift', 'poster', 'stamp', 'typecard', 'notes', 'polaroid', 'redcard', 'hands', 'endcard'}

# blocks: footage split at raw shot boundaries and insert edges
edges = sorted({0.0, shots[-1]['t1']} | {s['t0'] for s in shots} | {i[0] for i in INS} | {i[1] for i in INS})
blocks = []
for a, b in zip(edges, edges[1:]):
    if b - a < 0.02: continue
    ins = next((i for i in INS if i[0] <= a + 1e-6 and b <= i[1] + 1e-6), None)
    if ins and blocks and blocks[-1].get('kind') == ins[2] and blocks[-1]['t0'] == ins[0]: continue
    if ins: blocks.append({'kind': ins[2], 't0': ins[0], 't1': ins[1], 'props': ins[3]})
    else:
        sh = next(s for s in shots if s['t0'] <= a + 1e-6 < s['t1'])
        blocks.append({'kind': 'footage', 't0': a, 't1': b, 'props': {'framing': sh['framing']}})
for b in blocks: b['f0'], b['f1'] = f(b['t0']), f(b['t1'])

# captions: 2-4 word phrases, one hero max, hidden under text inserts
clean = lambda w: re.sub(r'[.,?!]+$', '', w)
phr, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    gap = words[i + 1]['s'] - w['e'] if i + 1 < len(words) else 9
    if w['w'][-1] in '.,?!' or len(cur) >= 4 or gap > 0.3 or (len(cur) >= 2 and clean(w['w']).lower() in HEROES):
        phr.append(cur); cur = []
if cur: phr.append(cur)
cues = []
for k, p in enumerate(phr):
    st = p[0]['s']
    ins = next((i for i in INS if i[2] in TEXT_INSERTS and i[0] - 0.05 <= st < i[1]), None)
    if ins: continue
    hero_done = False; items = []
    for w in p:
        h = not hero_done and clean(w['w']).lower() in HEROES
        hero_done |= h
        items.append({'word': clean(w['w']) if not w['w'].endswith('?') else w['w'], 'hero': h, 'in_f': max(0, f(w['s']) - (4 if h else 0))})
    nxt = phr[k + 1][0]['s'] if k + 1 < len(phr) else 99
    end = min(nxt, p[-1]['e'] + 0.6)
    ins_next = next((i for i in INS if i[2] in TEXT_INSERTS and st < i[0] < end), None)
    if ins_next: end = ins_next[0]
    cues.append({'in_f': min(x['in_f'] for x in items), 'out_f': f(end), 'words': items})
cues[0]['in_f'] = 0
ins_starts = {f(i[0]) for i in INS if i[2] in TEXT_INSERTS}
cues.append({'in_f': f(16.95), 'out_f': f(17.28), 'words': [{'word': 'cry', 'hero': True, 'in_f': f(16.95)}]})
cues.sort(key=lambda c: c['in_f'])
cues = [c for c in cues if not (c['out_f'] - c['in_f'] < 6 and c['out_f'] in ins_starts)]

# strict word-by-word: each word starts its entrance >= GAP frames after the previous one (reading order),
# and every word gets on screen at least HOLD frames before the phrase leaves (compress the spacing if needed)
GAP, HOLD = 4, 8
for a, b in zip(cues, cues[1:]):   # no overlapping phrases: the earlier one ends where the next begins
    if a['out_f'] > b['in_f']: a['out_f'] = b['in_f']
# a phrase too short to show its words one at a time continues the previous phrase (if it runs straight on)
merged = []
for c in cues:
    need = (len(c['words']) - 1) * GAP + HOLD + 1
    p = merged[-1] if merged else None
    if p and c['out_f'] - c['in_f'] < need and p['out_f'] >= c['in_f'] - 1 and len(p['words']) + len(c['words']) <= 8:
        ph = any(w['hero'] for w in p['words'])   # one hero per phrase: a second one becomes a normal word
        p['words'] = p['words'] + [dict(w, hero=False, in_f=w['in_f'] + 2) if (w['hero'] and ph) else w for w in c['words']]
        p['out_f'] = c['out_f']
    else: merged.append(c)
cues = merged
for c in cues:
    ws = c['words']; lead = [2 if w['hero'] else 1 for w in ws]
    st = [w['in_f'] - l for w, l in zip(ws, lead)]
    for i in range(1, len(st)): st[i] = max(st[i], st[i - 1] + GAP)
    last_ok = c['out_f'] - HOLD
    if st[-1] > last_ok and len(st) > 1:
        g = max(2, (last_ok - st[0]) / (len(st) - 1))
        if st[0] + g * (len(st) - 1) > last_ok: st[0] = max(c['in_f'] - 1, last_ok - round(g * (len(st) - 1)))
        st = [round(st[0] + g * i) for i in range(len(st))]
    for w, l, s0 in zip(ws, lead, st): w['in_f'] = s0 + l
total = f(shots[-1]['t1'])
data = {'fps': FPS, 'total': total, 'blocks': blocks, 'cues': cues, 'treat': TREAT}
open(S + '/edit/src/mentor/data.ts', 'w').write('// generated by mentor_plan.py\nexport const DATA = ' + json.dumps(data) + ' as const;\n')

# planner rows: what happens in each raw shot
plan = {}
for sh in shots:
    over = [i for i in INS if i[0] < sh['t1'] - 0.05 and i[1] > sh['t0'] + 0.05]
    hs = [clean(w['w']).upper() for w in sh['words'] if clean(w['w']).lower() in HEROES]
    if over:
        i = over[0]; typ, vis, txt, mot = i[4]
        if len(over) > 1 or i[0] > sh['t0'] + 0.2:
            vis = f"Talking head ({sh['framing']}) until {i[0] - sh['t0']:.1f}s into the shot, then: " + vis
    else:
        typ, vis, txt = 'Talking head + hero word', f"{sh['framing']}. Footage settles from 106 %. Word-by-word captions at chest height; italic serif setup line over the hero word in heavy white condensed caps.", ' / '.join(hs)
        mot = 'Defocus-in 7 f, settle-out'
    if any(a <= p < sh['t1'] and p >= sh['t0'] for p in TREAT['punch'] for a in [sh['t0']]): mot += '; zoom punch on stressed word'
    if any(g[0] < sh['t1'] and g[1] > sh['t0'] for g in TREAT['gray']) and not over: vis += ' Drops to black and white on the emotional word.'
    plan[sh['id']] = {'type': typ, 'visual': vis, 'text': txt, 'motion': mot}
plan['s19']['motion'] += '; focus pull on "realize"'
json.dump(plan, open(S + '/work/plan_rows.json', 'w'), indent=1)
print(len(blocks), 'blocks', len(cues), 'cues; insert time', round(sum(i[1] - i[0] for i in INS), 2), 's of', round(total / FPS, 2))
for b in blocks: print(f"{b['t0']:6.2f}-{b['t1']:6.2f} {b['kind']:9s} {b['props'].get('framing', '')}")
