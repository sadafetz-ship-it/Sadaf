---
name: premium-short-form-editor
description: 'Design, animate and time premium vertical short-form edits (Reels, TikTok, Shorts) of talking-head and podcast footage in a polished motion-designer style measured from 14 reference edits: scene types (talking head + hero word, B-roll, 3D prop, type card, data diagram, UI, list, composite, montage), design system (one accent colour, setup/hero font pairing, textures, layout), animation (word-by-word captions with a keyboard click on every word, hero blur-in, settle-out camera, defocus transitions, draw-on diagrams) and frame timing against the voice, plus a Remotion kit that renders it. Use whenever the user wants to edit, storyboard, design, animate or caption a short-form video, asks for a premium, high-end or motion-graphics look, shares talking-head footage or a transcript to turn into a polished reel, asks which visual fits a line, or wants a scene plan, caption style, colour palette, fonts or Remotion build. Pair with podcast-short-form-editing when the clip must first be chosen from a long recording.'
---

# Premium short-form editor

This skill turns a script into a finished-looking vertical edit by following one house style. The style was reverse-engineered from 14 professional reference edits: 183 scenes, 7 min of footage, every word timestamped and the on-screen text recognised every second frame. The numbers here are **measured**, not guessed. `references/measurements.md` gives each number and how it was measured.

The premium look comes down to three things working together:
1. **The words are the design.** Each spoken phrase is rebuilt on screen as small *setup* words plus one big *hero* word in an expressive face and the video's single accent colour.
2. **The picture changes every ~2 s, always for a reason.** The speaker alternates with a cutaway chosen *by what the line means*: a diagram for a mechanism, an object for an abstract noun, a montage for "everyone".
3. **Nothing is ever still and nothing snaps.** Every shot opens slightly scaled up and soft, then settles into focus. Text arrives a hair before the voice, so the viewer reads exactly what they hear.

If the clip still has to be found inside a long recording (hook choice, cuts, 4-beat structure), do that first with the `podcast-short-form-editing` skill. This skill starts once the words are fixed.

## Workflow

### 1. Get word timings
Everything is timed to words. Use the user's transcript JSON if they have one. Otherwise run `scripts/transcribe.py` from the podcast-short-form-editing skill, or any Whisper with `word_timestamps=True`. If the user only has a text script, plan in phrases and say the frames will be confirmed once there's audio.

### 2. Set the design system (one decision per video)
Read `references/design_system.md`, then fix these choices *before* placing any scene:

- **World.** The base: dark cinematic (teal, navy, amber-black), light seamless (white, cream, paper), or warm editorial (beige, terracotta).
  - Match it to the footage's grade: a warm room gets a warm accent, a cool or dark room gets a cool one.
- **One accent colour.** Use it only for hero words, tags, highlights and diagram strokes. Everything else stays white, off-white or black.
  - Optionally add one *semantic* colour, such as red for a negative or warning word.
- **Type pair.**
  - Setup words use a clean sans (Inter, Manrope or SF), light to semibold.
  - The hero uses one expressive voice that matches the topic's emotion:

    | Hero voice | Fits |
    |---|---|
    | Italic Didone/serif | beauty, relationships, reflection |
    | Condensed heavy caps | performance, health data, authority |
    | Gold script | warmth, inspiration |
    | Heavy italic grotesk | creator, energy |
- **Texture set.** Pick one or two from: dot grid, window-light gobo, paper or fabric seamless, halftone, soft vignette, chromatic fringe on motion, long soft drop shadows. Keep film grain very low; the references are clean.

Write these down as a style block (the format is in the scene plan template below). This is what makes 20 different scenes read as one video.

### 3. Write the scene plan
Go through the script phrase by phrase. Choose a scene type for each beat with the decision order in `references/scene_types.md`:

1. A number, mechanism or comparison → **DATA**.
2. A list → **LIST**, or **HEAD-LIST** if it's short.
3. An abstract noun that can be one object → **PROP**.
4. A place, action or feeling → **BROLL**.
5. "Everyone" or "they" → **MONTAGE**.
6. The speaker's mind or self → **COMPOSITE**.
7. A punchline, contrast or imperative → **TYPE-CARD**.
8. A platform or social-proof fact → **UI**.
9. Otherwise → **HEAD** or **HEAD-HERO**.

Check the plan against the rhythm the references follow:

| Item | Target |
|---|---|
| Hook | caption on frame 0; HEAD-HERO or HEAD-TITLE |
| First cutaway | by ~2.5 s (never later than ~6 s) |
| Median shot | ~2.1 s (p10 0.5 s, p90 4.5 s) |
| Talking head share | ~50–60 % of runtime (36–78 %) |
| Longest talking-head run | under ~6 s |
| Cutaway start | at the **start of the phrase** that names the thing, so the noun lands while the image is already up |
| DATA scenes | may hold 3–7 s, because they keep building |
| BROLL scenes | 0.7–2.2 s |
| End | HEAD-HERO on the payoff word, or the finished diagram |

### 4. Spec the animation
Use the recipes in `references/animation_library.md`. The non-negotiables:

**Captions**
- **Setup words** appear on their spoken onset: opacity 30 → 100 % and grey → white over 3 f.
- **Hero words** start their entrance about **4 f early** (blur 20 → 0 px, scale 105 → 100 %, 6 f ease-out), so they are readable *on* the spoken onset. Across 1,081 matched words the measured median lead is 0.00 s for setup words and +0.02 s for heroes.
- **Phrase length.** Keep 2–4 words on screen. The phrase is replaced, never stacked, and clears at the clause end.
- **Caption gradient follows the accent.** A light per-word gradient on caption words runs from near-white to a **light tint of this video's accent** (accent mixed ~50 % into white, e.g. palm green #6E9A2B → #F5F8F0 → #B7CC91). Use the accent the user picked (check the plan page `plan/_meta` palette) before falling back to the one sampled from the footage. Never reuse a reference's tint (the pale blue of a blue-accent reference) on a video with another accent: the user rejected that mismatch (Dec 2026).
- **Sound on every word: a sharp keyboard click** (the user's chosen caption sound, Dec 2026). Each word gets one short key click (~40 ms: switch click, plastic ping, bottom-out tap) that lands 1 f after the word starts its pop-in. Hero/bold words get a lower, heavier click, like a spacebar. Level: about −9 dB setup, −7 dB hero, under a voice at −14 LUFS, so it is clearly heard but never covers the words. Don't use faint ticks, soft blips or `pop_ui` for per-word caption sound: the user rejected them as unclear ("I want it to sound like tak tak", then "sharper, like a keyboard click"). Build and mix it with `scripts/key_click.py` (step 5).

**Shots**
- **Opening.** Every shot opens at ~104–108 % and **settles out** to 100 % with an ease-out. This happens on 60 % of all shots.
- **Inserts.** DATA, PROP and UI shots settle harder: about 6–10 % over the shot.
- **Transitions.** The default is **defocus-out ~4 f → hard cut → defocus-in ~7 f**. It is used on 60 % of cuts, and the blur-in is slower than the blur-out.
- **Cut placement.** The cut sits on a word onset (83 % of cuts are within 0.15 s of one).

**Diagrams**
- Build one element per clause, with 6–40 f trim-path draw-ons.
- Markers and chips pop (scale 0 → 110 → 100 %, 6 f), timed to their spoken word.

**Accents (use sparingly)**
- 2–4 f inverted or white flash on the cut out of the hook.
- Zoom punch (2–5 % in 1–2 f) on a stressed word.
- Shake on kinetic B-roll.
- A blackout beat before the final line.

### 5. Make the timeline
`scripts/plan_timeline.py` turns the transcript and your scene plan into a frame-accurate timeline:
- caption cues with hero lead times;
- scene in/out frames snapped to word onsets;
- transition and camera keyframes;
- a list of **CHECK** lines wherever the plan breaks the house numbers (too long on the talking head, late first cutaway, shots too short to read).

```
python3 scripts/plan_timeline.py transcript.json --plan scene_plan.json --theme tealVenn --out timeline.json \
        --ass captions.ass --accent "#7B5CFF" --hero-font "Playfair Display" --setup-font "Inter"
ffmpeg -i talking_head.mp4 -vf "ass=captions.ass:fontsdir=./fonts" -c:a copy caption_preview.mp4
```

The `.ass` file is a quick **caption preview**: setup words step on and heroes blur in at their lead time. It lets the user approve the timing and the hero picks before the full motion build.
- Heroes are auto-picked (a number, else the longest content word). Override any weak pick with `"hero"` in the plan.
- Install the chosen fonts or pass `fontsdir`. Otherwise libass falls back to a default face.

Add the per-word keyboard click to any captioned render (it reads `timeline.json`, or a flat list of `{"t", "kind"}` cues):
```
python3 scripts/key_click.py mix captioned.mp4 timeline.json captioned_click.mp4      # --db -9 --bold-db -7 --offset-frames 1
```
`assets/sfx/key_click_preview.wav` plays the sound on its own ("click click click CLACK"); send it with the video so the user can judge the sound alone.

### 6. Build: the Remotion kit
`assets/remotion-kit` is a working Remotion project for this style. Copy it into a work folder and run `npm install`; this also copies the 18 free look-alike fonts into `public/fonts`.

It contains:
- **Theme presets** (`src/theme.ts`): one for each reference world, with accent, type pair and textures. Copy the closest one and change only the accent, the fonts and the textures.
- **Components:**
  - `CaptionTrack` and `CaptionLockup` (setup/hero/tag), `SettleShot` (settle-out, defocus, zoom punch), `InvertFlicker`;
  - `HighlightWord`, `TypeCard` (clean, highlight or stamp), `Chip`, `LowerThird`, `Counter`, `NumberTiles`, `Carousel`;
  - `Venn`, `LineChart`, `Ring`, `Bars`, `DrawPath`;
  - textures: `DotGrid`, `Gobo`, `Vignette`, `Grain`, `Paper`, `Glow`, `chromatic()`.
- **`Edit` composition.** It renders the timeline from step 5 straight from `props.json`:
  - talking-head scenes come from the source video, with one continuous audio track;
  - inserts come from each scene's `asset`, or from `props` (`venn`, `line`, `ring`, `bars`, `tiles`, `counter`, `carousel`, `typecard`, lower-third name, chips, flicker, punches);
  - a scene with neither renders a themed placeholder, so the rhythm can be reviewed before the assets exist.
- **`Showcase` composition.** It renders every component in its reference theme with no footage. Use it to show the user the look before editing.

```
cp -r <skill>/assets/remotion-kit ./edit && cd edit && npm install
python3 -c "import json;json.dump({'timeline':json.load(open('timeline.json')),'video':'input.mp4'},open('props.json','w'))"
npx remotion render src/index.ts Edit out/edit.mp4 --props=props.json      # add --browser-executable=<chrome> if needed
```

The kit's README lists every props field. If the user works in After Effects or CapCut instead, hand over the timeline JSON plus `references/animation_library.md`: every move there is given as numbers, so it carries across to any tool.

### 7. Check before delivering
Look at stills and every-frame strips of your render, not just the timeline. The deliverable is a rendered video for the user to watch; send it, don't summarise it. Check:
- [ ] Frame 0 shows the hook caption.
- [ ] There is exactly one accent colour, plus at most one semantic colour.
- [ ] Every phrase has at most one hero, and heroes are meaning words, never function words.
- [ ] No caption covers the eyes or mouth. Captions sit around 55–65 % height, titles in the top 25 %.
- [ ] Every cut is on a word onset, and no shot is static.
- [ ] Each cutaway's image *is* the noun being said, not generic stock.
- [ ] Diagrams finish building before they leave the screen.
- [ ] The end lands on the payoff word.
- [ ] Every caption word has its keyboard click, on the pop-in, clearly audible, and the mix peaks under −1 dBTP.

## Deliverable: scene plan template
When the user asks for a plan, storyboard or edit spec, use this shape. When they ask for an edit, produce it on the way to the render.

```
STYLE  world: dark teal cinematic | accent #D6AD7A sand | hero: italic Didone (Playfair Italic) | setup: Inter Light
       textures: dot-grid on graphics, bottom vignette | semantic: none
# | time        | type       | on screen (setup / HERO / tag)            | picture & motion                                | transition in
1 | 0.00-2.47   | HEAD-HERO  | what makes someone really / ATTRACTIVE     | MCU, settle 106→100 %                           | cold open (flicker-in 4 f)
2 | 2.47-9.50   | DATA       | is not one / DIMENSION                     | Venn: circle A draws (12 f) on "one", B on "two" | defocus 4 f / 7 f
...
```

## Reference files
- `references/scene_types.md`: the 14 scene types plus bridges. For each: when to use it, how it's built, measured durations, and reference timestamps. Read it when planning.
- `references/design_system.md`: palettes (measured hex per reference), type pairings, textures, layout zones and safe areas. Read it at step 2.
- `references/animation_library.md`: every move with frame counts and easing, transitions, camera, and Remotion snippets. Read it at step 4.
- `references/timing_psychology.md`: how visuals sync to the voice, and *why* each pattern holds attention. Read it when you need to justify or adapt a rule.
- `references/podcast_genres.md`: **podcast niches, each from a real project the user approved**: mental health / education ("ADHD is a misleading name"), marketing ("If I had TikTok Shop now…"), entrepreneur ("The Playbook", Blackstone story, 16:9, music cue map) and school days ("Education or a gang?"). For each: clip selection, board map, palette, captions, motion, sound and music. Plus the **upload description** template with the categories ("description about the type of video", long and short).
- Smooth, After Effects-grade motion over finished frames (shutter blur, one continuous camera, whoosh levels): `video-motion-study/references/smooth_motion.md`.
- `references/ref15_story_board.md`: reference 15, a **faceless voice-over "story board" edit** (no talking head; one designed board per sentence; virtual camera flying over boards; text lands ~6 f AFTER the word; graphic transitions). Use it when the user wants that look or has no usable A-roll. The code for its moves is in the video-motion-study skill: `scripts/board_fx.py`.
- `references/measurements.md`: all measured numbers, per clip and per type, with method. Use it to calibrate or extend.
- `assets/remotion-kit/`: the Remotion project (themes, components, textures, the Edit and Showcase compositions, font loader). Its README documents the props.
- `scripts/plan_timeline.py`: transcript + plan → timeline JSON (with `--theme`), CHECK report and `.ass` caption preview.
- `scripts/key_click.py` + `assets/sfx/key_click.wav`, `key_click_bold.wav`, `key_click_preview.wav`: the per-word keyboard-click caption sound; `make` rebuilds the sounds, `mix` lays one click per word onto a video.
- `scripts/measure_scenes.py`, `scripts/ocr_timeline.py`, `scripts/caption_sync.py`, `scripts/texture_palette.py`, `scripts/cut_vs_speech.py`, `scripts/aggregate.py`: measure a *new* reference the same way (cuts, palettes, camera, transitions, caption lead times). These need `opencv-python-headless`, and `rapidocr-onnxruntime` for OCR. Use them when the user brings new references and wants the style updated.
