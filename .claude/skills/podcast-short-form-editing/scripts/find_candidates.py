#!/usr/bin/env python3
"""Rank candidate short-form clips in a long word-timestamped transcript.

usage: find_candidates.py <transcript.json> [--min 15] [--max 60] [--top 15] [--md out.md]

Input: Whisper JSON (segments[].words[] with start/end/word), e.g. from transcribe.py.
A heuristic shortlist only: it finds windows that START on a hook-like sentence and
END on a payoff-like sentence, then you read the text and decide. Scoring follows
references/hooks_and_structure.md:
  hook  : verdict openers ("I think", "the truth is"), superlatives ("biggest", "one thing",
          "most"), numbers/money, short countable questions ("what are the three ..."),
          contrarian words ("actually", "not", "myth").
  body  : list/signpost words ("first", "second", "and then", "the third", "because",
          "for example"), contrast pairs ("but", "rather than", "not ... but").
  payoff: short final sentence, contrast, "is"-definitions, recap words ("so", "that's why",
          "the big ones", "the power of"), repeats a content word from the hook.
  penalty: windows that start mid-sentence after a filler, long pauses, low word rate.
"""
import argparse, json, re, sys

HOOK = [r"^i think\b", r"^the (biggest|best|worst|one|only|number one)\b", r"\b(biggest|most|only|one thing|number one|never|always)\b",
        r"\$?\d[\d,.]*\s*(%|k|million|billion|thousand|dollars|percent)?", r"^(what|how|why) (are|is|do|does|should)\b.*\?$",
        r"\b(three|four|five|two|3|4|5)\b.*\b(things|ways|skills|rules|steps|mistakes|reasons)\b", r"\b(truth is|actually|myth|nobody|everyone)\b",
        r"^i'?m a (big )?(believer|advocate|fan)\b", r"^if someone"]
BODY = [r"\b(first|second|third|and then|then we|another|also|because|for example|let's say|so when)\b", r"\b(but|rather than|instead)\b"]
PAY = [r"\b(that's why|that is (the|why)|so those are|the (real )?big ones|the power of|is better than|beats|rather than|not .* but)\b",
       r"\b(is|are) (just|really|all|so much)\b"]
FILLER_START = re.compile(r"^(and|so|um|uh|like|yeah|you know|but|or)\b", re.I)
STOP = set("the a an and or but so to of in on for with is are was were be been it that this i you we they he she my your our their me us them do does did have has had not no yes just really very like what how why when where who which there here as at by from up out about into over than then too can will would could should".split())

def sentences(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if w['word'].strip()[-1:] in '.?!':
            out.append(cur); cur = []
    if cur: out.append(cur)
    return [{'start': s[0]['start'], 'end': s[-1]['end'], 'text': ' '.join(x['word'].strip() for x in s), 'n': len(s)} for s in out]

def score_any(pats, text):
    t = text.lower(); return sum(1 for p in pats if re.search(p, t))

def content(text):
    return {w for w in re.findall(r"[a-z']+", text.lower()) if w not in STOP and len(w) > 3}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('json'); ap.add_argument('--min', type=float, default=15); ap.add_argument('--max', type=float, default=60)
    ap.add_argument('--top', type=int, default=15); ap.add_argument('--md')
    a = ap.parse_args()
    r = json.load(open(a.json))
    words = [w for s in r['segments'] for w in s.get('words', [])]
    if not words: sys.exit('no word timestamps in the transcript (run transcribe.py)')
    S = sentences(words)
    cands = []
    for i, h in enumerate(S):
        hs = score_any(HOOK, h['text'])
        if hs == 0 or h['end'] - h['start'] > 8: continue
        for j in range(i, len(S)):
            dur = S[j]['end'] - h['start']
            if dur > a.max: break
            if dur < a.min: continue
            p = S[j]; body = ' '.join(s['text'] for s in S[i+1:j])
            ps = score_any(PAY, p['text']) + (1 if p['n'] <= 12 else 0) + min(2, len(content(h['text']) & content(p['text'])))
            bs = min(3, score_any(BODY, body))
            nw = sum(s['n'] for s in S[i:j+1]); wps = nw / max(dur, 1e-6)
            gaps = [b['start'] - c['end'] for c, b in zip(words, words[1:]) if h['start'] <= c['start'] and b['end'] <= p['end']]
            pen = (1 if FILLER_START.match(h['text']) else 0) + (1 if wps < 2.2 else 0) + sum(1 for g in gaps if g > 2.0)
            sc = 2 * hs + ps + bs - pen
            cands.append((sc, h['start'], p['end'], dur, wps, h['text'], p['text']))
    cands.sort(key=lambda c: (-c[0], c[1]))
    picked = []
    for c in cands:  # drop heavy overlaps
        if all(c[2] <= q[1] or c[1] >= q[2] or (min(c[2], q[2]) - max(c[1], q[1])) < 0.5 * min(c[3], q[3]) for q in picked):
            picked.append(c)
        if len(picked) >= a.top: break
    fmt = lambda t: f"{int(t//60):02d}:{t%60:04.1f}"
    lines = ['| # | score | in → out | dur s | words/s | hook (first sentence) | payoff (last sentence) |', '|---|---|---|---|---|---|---|']
    for k, c in enumerate(picked, 1):
        lines.append(f"| {k} | {c[0]} | {fmt(c[1])} → {fmt(c[2])} | {c[3]:.0f} | {c[4]:.1f} | {c[5]} | {c[6]} |")
    out = '\n'.join(lines)
    print(out)
    if a.md: open(a.md, 'w').write(out + '\n')

if __name__ == '__main__':
    main()
