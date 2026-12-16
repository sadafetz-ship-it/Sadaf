#!/usr/bin/env python3
"""Aggregate measure_scenes.py output + scene-type labels into study tables.

Usage: python3 aggregate.py MEASURE_DIR LABELS.json OUT.json
LABELS.json maps clip stem -> list of scene-type labels (one per scene).
"""
import json, sys, os, colorsys
import numpy as np
from collections import Counter, defaultdict

md, lab_path, out = sys.argv[1:4]
L = json.load(open(lab_path))


def chroma(h):
    r, g, b = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
    return ss * (1 - abs(2 * ll - 1)), ll


T = defaultdict(lambda: {'n': 0, 'secs': 0.0, 'durs': [], 'cam': Counter(), 'zoom': [], 'tin': Counter(),
                         'luma': [], 'sat': [], 'grain': []})
clips, all_durs, tr_all, blur_out, blur_in = {}, [], Counter(), [], []
for stem, labels in L.items():
    d = json.load(open(os.path.join(md, stem + '.json')))
    sc = d['scenes']; tr = {t['at_f']: t for t in d['transitions']}
    head = sum(s['dur_s'] for s, l in zip(sc, labels) if l.startswith('HEAD'))
    ins_starts = [s['t0'] for s, l in zip(sc, labels) if not l.startswith('HEAD') and l not in ('END',)]
    accents = Counter(); bases = Counter()
    for s, l in zip(sc, labels):
        t = T[l]; t['n'] += 1; t['secs'] += s['dur_s']; t['durs'].append(s['dur_s'])
        t['cam'][s['camera']['kind'].split('+')[0]] += 1
        if 'shake' in s['camera']['kind']: t['cam']['+shake'] += 1
        if 'punch' in s['camera']['kind']: t['cam']['+punch'] += 1
        if s['camera']['tracked_frames'] > 10: t['zoom'].append(s['camera']['zoom_pct'])
        t['luma'].append(s['luma']); t['sat'].append(s['sat'])
        if s['grain'] is not None: t['grain'].append(s['grain'])
        if s['start_f'] in tr:
            for g in tr[s['start_f']]['tags']: t['tin'][g] += 1
        if l not in ('END', 'BLACKOUT', 'FLASH'): all_durs.append(s['dur_s'])
        for p in s['palette']:
            c, li = chroma(p['hex'])
            w = p['share'] * s['dur_s']
            if c > 0.25 and 0.15 < li < 0.9 and p['share'] > 0.01: accents[p['hex']] += w
            if p['share'] > 0.3: bases[p['hex']] += w
    for t in d['transitions']:
        for g in t['tags']: tr_all[g] += 1
        if t['blur_out_frames']: blur_out.append(t['blur_out_frames'])
        if t['blur_in_frames']: blur_in.append(t['blur_in_frames'])
    gaps = np.diff(ins_starts) if len(ins_starts) > 1 else []
    clips[stem] = {'dur_s': d['dur_s'], 'scenes': d['n_scenes'], 'cuts_per_min': round(60 * (d['n_scenes'] - 1) / d['dur_s'], 1),
                   'median_shot_s': round(float(np.median([s['dur_s'] for s in sc])), 2),
                   'head_share': round(head / d['dur_s'], 2), 'inserts': len(ins_starts),
                   'insert_gap_med_s': round(float(np.median(gaps)), 2) if len(gaps) else None,
                   'first_insert_s': ins_starts[0] if ins_starts else None,
                   'types': dict(Counter(labels)),
                   'accent_candidates': [h for h, _ in accents.most_common(4)],
                   'base_candidates': [h for h, _ in bases.most_common(3)]}


def q(a, p): return round(float(np.percentile(a, p)), 2) if len(a) else None


types = {}
tot = sum(v['secs'] for v in T.values())
for k, v in sorted(T.items(), key=lambda kv: -kv[1]['secs']):
    types[k] = {'n': v['n'], 'time_share': round(v['secs'] / tot, 3), 'dur_med': q(v['durs'], 50), 'dur_p25': q(v['durs'], 25),
                'dur_p75': q(v['durs'], 75), 'camera': dict(v['cam']), 'zoom_med_pct': q(v['zoom'], 50),
                'transition_in': dict(v['tin']), 'luma_med': q(v['luma'], 50), 'sat_med': q(v['sat'], 50),
                'grain_med': q(v['grain'], 50)}
res = {'clips': clips, 'types': types,
       'shots': {'n': len(all_durs), 'median': q(all_durs, 50), 'p10': q(all_durs, 10), 'p25': q(all_durs, 25),
                 'p75': q(all_durs, 75), 'p90': q(all_durs, 90)},
       'transitions': dict(tr_all),
       'blur_out_frames': {'n': len(blur_out), 'median': q(blur_out, 50), 'p25': q(blur_out, 25), 'p75': q(blur_out, 75)},
       'blur_in_frames': {'n': len(blur_in), 'median': q(blur_in, 50), 'p25': q(blur_in, 25), 'p75': q(blur_in, 75)}}
json.dump(res, open(out, 'w'), indent=1)
print(json.dumps({k: res[k] for k in ('shots', 'transitions', 'blur_out_frames', 'blur_in_frames')}, indent=0))
for k, v in types.items(): print(k, v)
for k, v in clips.items(): print(k, v)
