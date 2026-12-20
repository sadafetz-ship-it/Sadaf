#!/usr/bin/env python3
"""Where do cuts land relative to speech?
Usage: python3 cut_vs_speech.py MEASURE_DIR LABELS.json TRANSCRIPT_DIR OUT.json
Clip stem's first 3 chars name the transcript (V01_My_Edit -> V01.json)."""
import json, sys, os
import numpy as np
md, lp, td, out = sys.argv[1:5]
L = json.load(open(lp)); rows = []; res = {}
for stem, labels in L.items():
    d = json.load(open(os.path.join(md, stem + '.json')))
    T = json.load(open(os.path.join(td, stem[:3] + '.json')))
    W = [w for s in T['segments'] for w in s.get('words', [])]
    starts = np.array([w['start'] for w in W]); ends = np.array([w['end'] for w in W])
    for s, prev, l, pl in zip(d['scenes'][1:], d['scenes'][:-1], labels[1:], labels[:-1]):
        t = s['t0']
        inside = bool(((starts < t - 0.04) & (ends > t + 0.04)).any())
        j = int(np.argmin(np.abs(starts - t)))
        sent_start = j == 0 or W[j - 1]['word'].strip()[-1:] in '.?!,'
        rows.append({'clip': stem[:3], 't': t, 'from': pl, 'to': l, 'mid_word': inside,
                     'nearest_onset_dt': round(float(starts[j] - t), 3), 'word': W[j]['word'].strip(),
                     'after_punct': sent_start})
dt = np.array([r['nearest_onset_dt'] for r in rows])
ins = [r for r in rows if not r['to'].startswith('HEAD')]
summ = {'cuts': len(rows), 'mid_word_share': round(np.mean([r['mid_word'] for r in rows]), 2),
        'onset_dt_median': round(float(np.median(dt)), 3), 'onset_within_0.15s': round(float(np.mean(np.abs(dt) <= 0.15)), 2),
        'at_clause_boundary_share': round(np.mean([r['after_punct'] for r in rows]), 2),
        'insert_entry_words': [(r['clip'], r['word'], r['to']) for r in ins]}
json.dump({'summary': summ, 'cuts': rows}, open(out, 'w'), indent=1)
print(json.dumps(summ, indent=0)[:3000])
