#!/usr/bin/env python3
"""Turn a word-timestamped transcript (+ optional scene plan) into a frame-accurate
edit timeline in the premium short-form style, check it against the measured
house numbers, and optionally export a styled .ass caption file for a quick
burned-in preview.

  python3 plan_timeline.py transcript.json --out timeline.json
          [--plan scene_plan.json] [--fps 30] [--ass captions.ass]
          [--accent "#7B5CFF"] [--hero-font "Playfair Display"] [--setup-font "Inter"]
          [--width 1080 --height 1920]

transcript.json: Whisper output with segments[].words[] {word,start,end}
                 (scripts/transcribe.py in the podcast-short-form-editing skill makes it),
                 or a flat list [{word,start,end}, ...].
scene_plan.json: {"scenes": [{"type": "HEAD-HERO", "t0": 0.0, "t1": 2.4,
                              "hero": "biggest", "note": "..."}, ...]}
                 Types: see references/scene_types.md. Times are snapped to word onsets.

House numbers (measured on the 14 reference edits; see references/measurements.md):
  setup word appears on its spoken onset (median lead ~0 f)
  hero entrance starts ~4 f BEFORE its onset (readable on the onset), blur 20->0 px + scale 105->100 % over 6 f
  phrase on screen = 2-4 words, cleared at clause ends
  cut lands on a word onset (83 % within 0.15 s)
  incoming shot: defocus-in ~7 f; outgoing: defocus-out ~4 f
  every shot starts ~104-108 % and settles out to 100 % (ease-out)
  median shot 2.1 s (p10 0.5 s, p90 4.5 s); first insert by ~2.5 s
"""
import json, argparse, re, sys

STOP = set("""a an the and or but so if then that this these those to of in on at for with from by as is are was were be been
being am i you it's i'm you're they're we're that's there's don't can't isn't won't i've you've we've he she it we they me him her us them my your his its our their what which who whom whose when where why how
not no do does did have has had will would can could should just really very like um uh yeah okay also there here than too
about into out up down over under again more most some any all each other such only own same few both now even still""".split())

TYPES = {  # median, p25, p75 shot seconds from the study; 'head' = talking-head family
    'HEAD': (2.4, 1.6, 3.7), 'HEAD-HERO': (2.5, 1.6, 4.4), 'HEAD-ID': (2.5, 2.2, 2.7), 'HEAD-TITLE': (1.6, 1.3, 2.0),
    'HEAD-TAG': (2.1, 1.5, 2.6), 'HEAD-LIST': (3.9, 2.5, 4.5),
    'BROLL': (1.4, 0.65, 2.2), 'PROP': (1.9, 1.3, 2.6), 'DATA': (3.6, 2.4, 6.2), 'TYPE-CARD': (1.2, 0.7, 1.7),
    'UI': (2.0, 1.6, 2.2), 'LIST': (1.2, 1.1, 1.6), 'COMPOSITE': (2.2, 1.8, 2.5), 'MONTAGE': (0.35, 0.3, 0.45),
    'MORPH': (0.2, 0.15, 0.6), 'FLASH': (0.13, 0.07, 0.2), 'BLACKOUT': (0.8, 0.5, 1.0), 'END': (2.0, 1.0, 3.0)}


def load_words(p):
    d = json.load(open(p))
    if isinstance(d, list): ws = d
    else: ws = [w for s in d['segments'] for w in s.get('words', [])]
    return [{'w': w['word'].strip(), 'start': float(w['start']), 'end': float(w['end'])} for w in ws if w['word'].strip()]


def norm(w): return re.sub(r"[^a-z0-9%$']", '', w.lower())


def phrases(words, max_words=4, gap=0.3):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        end_clause = w['w'][-1:] in '.,?!;:'
        nxt_gap = words[i + 1]['start'] - w['end'] if i + 1 < len(words) else 9
        n = norm(w['w'])
        strong = len(cur) >= 2 and n not in STOP and (len(n) >= 6 or re.search(r'\d', n))
        if end_clause or strong or len(cur) >= max_words or nxt_gap > gap:
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def pick_hero(words, idx, forced=None):
    if forced:
        for i in idx:
            if norm(words[i]['w']) == norm(forced): return i
    cand = [i for i in idx if norm(words[i]['w']) not in STOP and len(norm(words[i]['w'])) > 2]
    if not cand: return None
    # numbers win, then the longest content word (a proxy for the meaning-carrying noun/adjective)
    num = [i for i in cand if re.search(r'\d', words[i]['w'])]
    return num[0] if num else max(cand, key=lambda i: len(norm(words[i]['w'])))


def snap(t, words):
    return min((w['start'] for w in words), key=lambda s: abs(s - t)) if words else t


def ass_time(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return '%d:%02d:%05.2f' % (h, m, s)


def ass_colour(hexc):
    h = hexc.lstrip('#'); return '&H00%s%s%s' % (h[4:6], h[2:4], h[0:2])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('transcript'); ap.add_argument('--out', required=True); ap.add_argument('--plan')
    ap.add_argument('--fps', type=float, default=30); ap.add_argument('--ass')
    ap.add_argument('--accent', default='#F5A73A'); ap.add_argument('--hero-font', default='Playfair Display')
    ap.add_argument('--setup-font', default='Inter'); ap.add_argument('--width', type=int, default=1080)
    ap.add_argument('--height', type=int, default=1920); ap.add_argument('--hero-lead-frames', type=int, default=4)
    ap.add_argument('--max-words', type=int, default=5)
    ap.add_argument('--theme', default='tealVenn', help='Remotion kit theme preset name (assets/remotion-kit/src/theme.ts)')
    a = ap.parse_args(); fps = a.fps
    W = load_words(a.transcript)
    if not W: sys.exit('no words in transcript')
    plan = json.load(open(a.plan))['scenes'] if a.plan else []
    forced = {}
    for s in plan:
        if s.get('hero'): forced[norm(s['hero'])] = True
    # captions
    cues = []
    for idx in phrases(W, a.max_words):
        fh = next((i for i in idx if norm(W[i]['w']) in forced), None)
        h = fh if fh is not None else pick_hero(W, idx)
        p_end = W[idx[-1]]['end']
        nxt = next((W[j]['start'] for j in range(idx[-1] + 1, len(W))), p_end + 0.6)
        clear = min(nxt, p_end + 0.6)  # clear at the next phrase (never stack), max 0.6 s hold
        items = []
        for i in idx:
            hero = i == h
            lead = a.hero_lead_frames / fps if hero else 0.0
            items.append({'word': W[i]['w'], 'hero': hero, 'spoken': round(W[i]['start'], 3),
                          'in_f': max(0, round((W[i]['start'] - lead) * fps)),
                          'anim': 'blur20->0 + scale105->100, 6f ease-out' if hero else 'opacity .3->1 + grey->white, 3f'})
        cues.append({'in_f': min(x['in_f'] for x in items), 'out_f': round(clear * fps), 'words': items,
                     'hero': W[h]['w'] if h is not None else None})
    # scenes
    scenes, issues = [], []
    for k, s in enumerate(plan):
        t0 = snap(s['t0'], W) if k else 0.0
        t1 = snap(s['t1'], W) if k + 1 < len(plan) else max(s['t1'], W[-1]['end'] + 0.2)
        if abs(t0 - s['t0']) > 0.15 and k: issues.append('scene %d start %.2fs moved %.2fs to a word onset' % (k, s['t0'], t0 - s['t0']))
        typ = s.get('type', 'HEAD'); dur = t1 - t0
        if typ not in TYPES: issues.append('scene %d: unknown type %s' % (k, typ)); med = (2, 1, 4)
        else: med = TYPES[typ]
        if dur > med[2] * 1.6: issues.append('scene %d %s is %.1fs; references hold this type %.1f-%.1fs (p25-p75) - split it or add a mid-shot change' % (k, typ, dur, med[1], med[2]))
        if dur < med[1] * 0.5 and typ not in ('MONTAGE', 'MORPH', 'FLASH'): issues.append('scene %d %s is only %.2fs - too short to read' % (k, typ, dur))
        cam = {'scale_from': 1.06, 'scale_to': 1.0, 'ease': 'cubic-bezier(.2,.8,.2,1)', 'settle_frames': min(round(dur * fps), 45)}
        if typ in ('DATA', 'UI', 'PROP', 'COMPOSITE'): cam['scale_from'] = 1.08
        if typ in ('MONTAGE', 'FLASH', 'MORPH'): cam = {'scale_from': 1.0, 'scale_to': 1.0}
        scenes.append({'i': k, 'type': typ, 'in_f': round(t0 * fps), 'out_f': round(t1 * fps), 'dur_s': round(dur, 2),
                       'transition_in': 'defocus-in 7f (blur 24->0 px) + settle' if k else 'cold open: caption on frame 0',
                       'transition_out': 'defocus-out 4f' if k + 1 < len(plan) else 'hard cut to end card',
                       'camera': cam, 'hero': s.get('hero'), 'note': s.get('note', ''),
                       **{k2: s[k2] for k2 in ('asset', 'props') if k2 in s}})
    if plan:
        heads = [s for s in scenes if s['type'].startswith('HEAD')]
        share = sum(s['dur_s'] for s in heads) / max(0.01, sum(s['dur_s'] for s in scenes))
        if share > 0.7: issues.append('talking head is %.0f%% of runtime; references sit at 36-67%% (median 58%%)' % (share * 100))
        first_ins = next((s for s in scenes if not s['type'].startswith('HEAD')), None)
        if first_ins is None: issues.append('no inserts at all')
        elif first_ins['in_f'] / fps > 5.5: issues.append('first insert at %.1fs; references break the talking head by ~2.5s (max 6.2s)' % (first_ins['in_f'] / fps))
        run = 0
        for s in scenes:
            run = run + s['dur_s'] if s['type'].startswith('HEAD') else 0
            if run > 7: issues.append('talking head runs %.1fs without an insert near frame %d (keep under ~6s)' % (run, s['out_f'])); run = 0
    nohero = sum(1 for c in cues if c['hero'] is None)
    if cues and nohero / len(cues) > 0.5: issues.append('most phrases have no hero word - check the transcript or force heroes in the plan')
    out = {'fps': fps, 'canvas': [a.width, a.height], 'style': {'theme': a.theme, 'accent': a.accent, 'hero_font': a.hero_font, 'setup_font': a.setup_font},
           'scenes': scenes, 'captions': cues, 'issues': issues}
    json.dump(out, open(a.out, 'w'), indent=1)
    if a.ass:
        Wd, Hd = a.width, a.height; y = int(Hd * 0.62)
        sty = ('[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\nWrapStyle: 2\n\n[V4+ Styles]\n'
               'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n'
               'Style: Setup,%s,%d,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,0,2,5,60,60,0,1\n'
               'Style: Hero,%s,%d,%s,%s,&H00000000,&H64000000,1,1,0,0,100,100,0,0,1,0,3,5,60,60,0,1\n\n'
               '[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n') % (
            Wd, Hd, a.setup_font, int(Wd * 0.04), a.hero_font, int(Wd * 0.12), ass_colour(a.accent), ass_colour(a.accent))
        ev = []
        for c in cues:
            t_end = c['out_f'] / fps
            setup = [x for x in c['words'] if not x['hero']]
            hero = [x for x in c['words'] if x['hero']]
            # setup line: words appear one by one (karaoke-style alpha steps)
            if setup:
                t0 = min(x['in_f'] for x in setup) / fps; txt = ''
                for x in setup:
                    d = int((x['in_f'] / fps - t0) * 1000)
                    txt += '{\\alpha&HB0&\\t(%d,%d,\\alpha&H00&)}%s ' % (d, d + 100, x['word'])
                ev.append('Dialogue: 1,%s,%s,Setup,,0,0,0,,{\\pos(%d,%d)\\fad(0,120)}%s' % (ass_time(t0), ass_time(t_end), Wd // 2, y - int(Hd * 0.045), txt.strip()))
            for x in hero:
                t0 = x['in_f'] / fps
                ev.append('Dialogue: 2,%s,%s,Hero,,0,0,0,,{\\pos(%d,%d)\\blur12\\fscx105\\fscy105\\t(0,200,\\blur0\\fscx100\\fscy100)\\fad(60,120)}%s' % (
                    ass_time(t0), ass_time(t_end), Wd // 2, y + int(Hd * 0.03), x['word']))
        open(a.ass, 'w').write(sty + '\n'.join(ev) + '\n')
    print('scenes', len(scenes), 'caption phrases', len(cues), 'heroes', sum(1 for c in cues if c['hero']))
    for i in issues: print('CHECK:', i)
    if not issues: print('No issues against the house numbers.')


if __name__ == '__main__':
    main()
