# Iconic Sales clip

**v2 (vertical, face-tracked, captioned)**
- `raw_cut.mp4`: the raw cut, 1080×1920. Every speaker is tracked so the nose sits on the centre line, in the upper half of the frame (`track.py`, `render_raw.py`).
- `raw_cut_breakdown.md` and `frames.csv`: frame-by-frame breakdown. `frames.csv` has one row per output frame.
- `raw_transcript.md` / `.json`: the full word-by-word transcript of the raw cut.
- `captioned.mp4`: word-by-word captions in the lower third with a slide-up on each word. Setup words get a blip and each caption's first hero word gets a pop (`captions.py`, `captions_plan.json`, `caption_sfx_cues.json`).
- `designs/`: the frame designs (F01–F14) and `storyboard.jpg` (`designs.py`).
- `palettes.md`: the colours extracted from the footage and the three palette options.
- `plan_page/`: the edit-plan page (the claude.ai artifact "Iconic Sales edit plan").

**v1**
- `clip_final.mp4`, `breakdown.md`, `transcript.md`, `edl.json`, `render_clip.py`.

**Re-run, in order:** `render_raw.py` → `captions.py` → `designs.py`. You need the upright master first; build it with `ffmpeg -i source.mp4 -vf "transpose=2,crop=1280:720:160:0" -c:v libx264 -crf 10 -g 1 -an upright.mp4`.
