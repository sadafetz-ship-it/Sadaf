#!/usr/bin/env python3
"""Compare on-screen words (OCR timeline) with spoken words (Whisper word timestamps).

For every spoken word, find the moment the same word appears on screen nearest
its onset. Reports per clip and overall:
  lead_s     onset - appear time (positive = text arrives BEFORE the voice)
  dwell_s    disappear time - spoken end (how long it stays after being said)
  hero       box height >= 1.8x the clip's median caption height
  coverage   share of spoken words that ever appear on screen
  words_on_screen   median number of caption words visible at once
  caption_y  vertical centre of caption boxes as a share of frame height
  hero colours  sampled text colour inside hero boxes

Usage: python3 caption_sync.py OUT.json VIDEO OCR.json TRANSCRIPT.json [VIDEO OCR TRANSCRIPT ...]
"""
import json, sys, re, cv2
import numpy as np


def norm(w): return re.sub(r"[^a-z0-9%$]", "", w.lower())


def close(a, b):
    if a == b: return True
    if len(a) >= 5 and len(b) >= 5:
        if a in b or b in a: return True
        # one edit
        if abs(len(a) - len(b)) <= 1:
            d = sum(x != y for x, y in zip(a, b)) + abs(len(a) - len(b))
            return d <= 1
    return False


def text_colour(img, x, y, w, h):
    H, W = img.shape[:2]; k = W / 1080.0
    x0, y0, x1, y1 = int(x * k), int(y * k), int((x + w) * k), int((y + h) * k)
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
    roi = img[y0:y1, x0:x1]
    if roi.size < 300: return None
    px = roi.reshape(-1, 3).astype(np.float32)
    _, lbl, cen = cv2.kmeans(px, 2, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1), 2, cv2.KMEANS_PP_CENTERS)
    border = np.concatenate([roi[0], roi[-1], roi[:, 0], roi[:, -1]]).astype(np.float32).mean(0)
    i = int(np.argmax([np.linalg.norm(c - border) for c in cen]))
    b, g, r = [int(v) for v in cen[i]]
    return '#%02X%02X%02X' % (r, g, b)


def one(video, ocr_p, tr_p):
    O = json.load(open(ocr_p)); T = json.load(open(tr_p))
    fr = O['frames']; ts = np.array([f['t'] for f in fr])
    cap = cv2.VideoCapture(video); Wv, Hv = cap.get(3), cap.get(4); Hn = 1080 * Hv / Wv
    toks = []  # per sample: list of (token, h, y, item)
    hs = []
    for f in fr:
        row = []
        for it in f['items']:
            if it['conf'] < 0.5: continue
            ws = [norm(x) for x in it['text'].split()]
            ws = [x for x in ws if x]
            if not ws: continue
            for x in ws: row.append((x, it['h'], it['y'] + it['h'] / 2, it))
            hs.append(it['h'])
        toks.append(row)
    medh = float(np.median(hs)) if hs else 0
    words = [w for s in T['segments'] for w in s.get('words', [])]
    res = []
    for w in words:
        n = norm(w['word'])
        if len(n) < 2: continue
        lo, hi = np.searchsorted(ts, w['start'] - 2.0), np.searchsorted(ts, w['start'] + 1.0)
        present = [any(close(n, t[0]) for t in toks[i]) for i in range(lo, hi)]
        events = [lo + j for j in range(len(present)) if present[j] and (j == 0 or not present[j - 1])]
        if not events:
            res.append({'w': n, 't': w['start'], 'seen': False}); continue
        i = min(events, key=lambda e: abs(ts[e] - w['start']))
        hit = next(t for t in toks[i] if close(n, t[0]))
        j = i
        while j < len(toks) and any(close(n, t[0]) for t in toks[j]): j += 1
        gone = ts[j] if j < len(ts) else ts[-1]
        res.append({'w': n, 't': w['start'], 'end': w['end'], 'seen': True, 'appear': float(ts[i]),
                    'lead_s': round(w['start'] - float(ts[i]), 3), 'dwell_s': round(float(gone) - w['end'], 3),
                    'h': hit[1], 'y_share': round(hit[2] / Hn, 3), 'hero': medh > 0 and hit[1] >= 1.8 * medh,
                    'box': [hit[3]['x'], hit[3]['y'], hit[3]['w'], hit[3]['h']], 'f': fr[i]['f']})
    seen = [r for r in res if r['seen']]
    # hero colours (sample up to 12 hero words, a few frames after appearing)
    cols = []
    for r in [r for r in seen if r['hero']][:12]:
        cap.set(cv2.CAP_PROP_POS_FRAMES, r['f'] + 6); ok, img = cap.read()
        if ok:
            c = text_colour(img, *r['box'])
            if c: cols.append({'word': r['w'], 'hex': c})
    nos = [len({t[0] for t in row}) for row in toks if row]

    def st(a):
        a = np.array(a)
        return None if not len(a) else {'n': int(len(a)), 'median': round(float(np.median(a)), 3),
                                        'p25': round(float(np.percentile(a, 25)), 3), 'p75': round(float(np.percentile(a, 75)), 3)}
    return {'video': video, 'spoken_words': len(res), 'coverage': round(len(seen) / max(1, len(res)), 2),
            'median_caption_h_px': medh,
            'lead_all': st([r['lead_s'] for r in seen]),
            'lead_setup': st([r['lead_s'] for r in seen if not r['hero']]),
            'lead_hero': st([r['lead_s'] for r in seen if r['hero']]),
            'dwell_all': st([r['dwell_s'] for r in seen]),
            'dwell_hero': st([r['dwell_s'] for r in seen if r['hero']]),
            'hero_share': round(sum(r['hero'] for r in seen) / max(1, len(seen)), 2),
            'hero_words': [r['w'] for r in seen if r['hero']],
            'words_on_screen': st(nos), 'caption_y': st([r['y_share'] for r in seen]),
            'hero_y': st([r['y_share'] for r in seen if r['hero']]),
            'hero_colours': cols, 'words': res}


def main():
    out = sys.argv[1]; a = sys.argv[2:]
    allr = [one(*a[i:i + 3]) for i in range(0, len(a), 3)]
    seen = [w for r in allr for w in r['words'] if w['seen']]

    def st(x):
        x = np.array(x)
        return {'n': int(len(x)), 'median': round(float(np.median(x)), 3), 'p10': round(float(np.percentile(x, 10)), 3),
                'p25': round(float(np.percentile(x, 25)), 3), 'p75': round(float(np.percentile(x, 75)), 3),
                'p90': round(float(np.percentile(x, 90)), 3)} if len(x) else None
    summ = {'lead_all': st([w['lead_s'] for w in seen]), 'lead_setup': st([w['lead_s'] for w in seen if not w['hero']]),
            'lead_hero': st([w['lead_s'] for w in seen if w['hero']]), 'dwell_all': st([w['dwell_s'] for w in seen]),
            'dwell_hero': st([w['dwell_s'] for w in seen if w['hero']]),
            'coverage': round(len(seen) / max(1, sum(r['spoken_words'] for r in allr)), 2)}
    json.dump({'summary': summ, 'clips': allr}, open(out, 'w'), indent=1)
    print(json.dumps(summ, indent=1))
    for r in allr:
        print(r['video'].split('/')[-1], 'cov', r['coverage'], 'lead', r['lead_all'] and r['lead_all']['median'],
              'hero lead', r['lead_hero'] and r['lead_hero']['median'], 'hero%', r['hero_share'],
              'wos', r['words_on_screen'] and r['words_on_screen']['median'], 'y', r['caption_y'] and r['caption_y']['median'],
              'cols', [c['hex'] for c in r['hero_colours']][:6], r['hero_words'][:8])


if __name__ == '__main__':
    main()
