#!/usr/bin/env python3
"""Render a tightened rough cut: keep the chosen ranges, remove dead air inside them.

usage: tighten.py <media> <transcript.json> <ranges.json> <out.mp4> [--max-gap 0.25] [--pad 0.06] [--vertical] [--dry-run]

ranges.json - list of kept source ranges in playback order (order may differ from the source,
e.g. to move the hook to the front):
  [{"start": 724.3, "end": 761.0, "note": "hook + why"},
   {"start": 1870.2, "end": 1878.9, "note": "payoff from later in the episode"}]
Each range is snapped outward to the nearest word boundaries. Inside a range, every
gap between consecutive words longer than --max-gap is cut down to --max-gap (keeping
--pad of air on each side of speech so plosives and breaths aren't clipped). Pieces are
joined with 10 ms audio fades to avoid clicks.
--vertical centre-crops 16:9 sources to 9:16 at 1080x1920 (reframe properly in the editor).
Prints the edit decision list and the resulting words/s so you can check the pacing target
(about 3.3-4.3 words/s for explainers). Needs ffmpeg on PATH.
"""
import argparse, json, subprocess, sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('media'); ap.add_argument('json'); ap.add_argument('ranges'); ap.add_argument('out')
    ap.add_argument('--max-gap', type=float, default=0.25); ap.add_argument('--pad', type=float, default=0.06)
    ap.add_argument('--vertical', action='store_true'); ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    r = json.load(open(a.json)); words = [w for s in r['segments'] for w in s.get('words', [])]
    ranges = json.load(open(a.ranges))
    pieces, nwords = [], 0
    for rg in ranges:
        ws = [w for w in words if w['end'] > rg['start'] and w['start'] < rg['end']]
        if not ws: print(f"warning: no words in range {rg}", file=sys.stderr); continue
        nwords += len(ws)
        s = ws[0]['start'] - a.pad; e = ws[0]['end']
        for w in ws[1:]:
            if w['start'] - e > a.max_gap:
                pieces.append((max(0, s), e + a.pad)); s = w['start'] - a.pad
            e = w['end']
        pieces.append((max(0, s), e + a.pad))
    # merge pieces that now overlap (padding)
    merged = []
    for p in pieces:
        if merged and p[0] <= merged[-1][1] and p[0] >= merged[-1][0]: merged[-1] = (merged[-1][0], max(merged[-1][1], p[1]))
        else: merged.append(p)
    total = sum(e - s for s, e in merged)
    for k, (s, e) in enumerate(merged, 1): print(f"{k:3d}  {s:9.2f} -> {e:9.2f}  ({e-s:5.2f} s)")
    print(f"pieces={len(merged)}  length={total:.2f} s  words={nwords}  words/s={nwords/max(total,1e-6):.2f}")
    if a.dry_run: return
    vf = ',crop=ih*9/16:ih,scale=1080:1920' if a.vertical else ''
    fc = []
    for k, (s, e) in enumerate(merged):
        d = e - s; fo = max(0.0, d - 0.01)
        fc.append(f"[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS{vf}[v{k}]")
        fc.append(f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={fo:.3f}:d=0.01[a{k}]")
    fc.append(''.join(f"[v{k}][a{k}]" for k in range(len(merged))) + f"concat=n={len(merged)}:v=1:a=1[v][a]")
    script = a.out + '.filter.txt'; open(script, 'w').write(';\n'.join(fc))
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', a.media, '-filter_complex_script', script, '-map', '[v]', '-map', '[a]',
           '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', a.out]
    subprocess.run(cmd, check=True); print('wrote', a.out)

if __name__ == '__main__':
    main()
