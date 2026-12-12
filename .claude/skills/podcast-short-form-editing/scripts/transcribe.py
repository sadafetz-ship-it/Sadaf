#!/usr/bin/env python3
"""Word-level transcript for clip mining and cut lists.

usage: transcribe.py <media> <out_dir> [--model medium] [--language en]
writes <out_dir>/<name>.json (Whisper result, segments[].words[] with start/end)
and <out_dir>/<name>.txt (full text, then one "start-end word" line per word).
Needs: pip install openai-whisper (and ffmpeg on PATH). 'medium' is clearly
better than 'small' on names and numbers; 'small' is ~3x faster for a first pass.
"""
import argparse, json, os, sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('media'); ap.add_argument('out_dir')
    ap.add_argument('--model', default='medium'); ap.add_argument('--language', default='en')
    a = ap.parse_args()
    try:
        import whisper
    except ImportError:
        sys.exit('openai-whisper is not installed: pip install openai-whisper')
    os.makedirs(a.out_dir, exist_ok=True)
    name = os.path.splitext(os.path.basename(a.media))[0]
    m = whisper.load_model(a.model)
    r = m.transcribe(a.media, word_timestamps=True, language=a.language,
                     condition_on_previous_text=False)
    json.dump(r, open(os.path.join(a.out_dir, name + '.json'), 'w'))
    with open(os.path.join(a.out_dir, name + '.txt'), 'w') as f:
        f.write(r['text'].strip() + '\n\n')
        for s in r['segments']:
            for w in s.get('words', []):
                f.write(f"{w['start']:8.2f}-{w['end']:8.2f} {w['word'].strip()}\n")
    n = sum(len(s.get('words', [])) for s in r['segments'])
    print(f'{name}: {n} words -> {a.out_dir}/{name}.json')

if __name__ == '__main__':
    main()
