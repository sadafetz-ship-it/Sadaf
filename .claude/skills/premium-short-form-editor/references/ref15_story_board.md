<!-- Copied from reference_analysis/hb_1797166648798/ANALYSIS.md: the full frame-by-frame study of reference 15. Code for every move: scripts/board_fx.py -->
# Reference 15 — "$20 billion, he said no" (NVIDIA / Jensen Huang story edit)

Source: `hb_1797166648798.mp4` (user upload). 1080×1920, 30 fps, 38.37 s, 1,151 frames.
The Instagram logo, handle and end card (f1034–1150) are ignored, as asked.

How it was measured (premium-short-form-editor skill pipeline):
- `measure_scenes.py`: cuts, palettes, camera, transitions → `measure/ref.json`, contact sheet `measure/ref_scenes.jpg`.
- `ocr_timeline.py` (RapidOCR, every 2nd frame) → `measure/ocr.json`.
- Whisper small.en word timestamps → `audio/transcript.json`.
- `caption_sync.py` → `measure/sync.json`.
- Demucs voice / no-voice split, residual-over-bed transient detection and a marked spectrogram → `audio/`.
- **Every frame was looked at.** There are 20 numbered contact sheets of 60 frames in `sheets/`. The raw per-frame notes are in `notes_raw.md`.

---

## 1. What makes this edit different from the 14 house references

| Item | House style (14 refs) | This reference |
|---|---|---|
| Talking head | 50–60 % of the runtime | **0 %**. It is a faceless, voice-over story. Every second is a designed "board" |
| Camera | settle-out 104→100 % | A **virtual camera flies over each board**: push-ins of 10–27 %, pull-outs of up to 47 %, roll ±25°, whip-pans, re-frames |
| Text timing | setup on the onset, hero 4 f early | Text lands about **0.2 s (6 f) *after*** the word (median −0.21 s, p90 +0.08 s), so it confirms the word. 76 % of the text is hero-sized, about 3 words are on screen, and captions are centred at **41 % height** |
| Transitions | defocus out 4 f / in 7 f | Graphic transitions: 1 or 3 **inverted frames**, a **red pixel-glitch** dissolve, **white blur flashes** between montage clips, a **whip-rotate smear**, a **foreground-object wipe** (a crow), 3 f to black, and a scale-down plus fade |
| Colour | one accent | **One accent per board**, each a symbol of the line: lime (money), red (no / offer), walnut brown (history), sky blue (success), yellow (conviction), NVIDIA green (CTA). The neutrals are always black, grey or white |
| Music | — | A dark beat at **121 BPM** (sub kick on the beat, a sustained pad around 2 kHz), about 8 dB under the voice. It swells in the CTA (27–30 s) and ends at 33.4 s |

Use it as a **"story board"** style: a narrated, faceless explainer where each sentence becomes one designed set that the camera flies through.

## 2. Style block (scene plan template)

```
STYLE  world: per-board colour fields on near-black (#0C0F0E), cut-out photo props, 3D-ish renders
       accents (one per board): lime #98B53C / #6E9207, red #C8102E / #6B180F, walnut #39251A, sky #1266AE, yellow #DCB002, neon lime #B6E61A
       hero: heavy wide grotesk caps (Archivo Black / Druk Wide look-alike); numbers: geometric extrabold silver (Inter ExtraBold)
       setup: Inter Light / Manrope Light, small (34–46 px), white or grey; highlight label: rounded heavy (Nunito Black) on mustard
       textures: soft centre light, faint film grain, diagonal stripe pattern (red board), ghost outline type, neon bloom
       semantic: red = refusal; black-and-white = "the past / no"
       camera: continuous fly-over, whip and roll between boards, never still
```

## 3. Scene by scene (frame numbers at 30 fps)

| # | Frames (s) | Voice | Board, assets and motion | Text animation | Transition out |
|---|---|---|---|---|---|
| 1 | 0–14 (0–0.47) | "$20 billion" | Light grey seamless (#D9DCDB, soft centre light). f0–5 empty | **TWENTY** in lime heavy wide caps, vertical blur-in at f6 (2 f), settles by f9 while drifting down from 45 % to 60 % height (camera tilt) | f12–14: the word whips left and shrinks, with horizontal motion blur |
| 2 | 15–23 (0.5–0.77) | "billion" | The grey fades to charcoal in 3 f (#1A1D1C) | **BILLION** big lime, with TWENTY now tiny and rotated 90° beside the B: a lockup | green tint fades in |
| 3 | 24–38 (0.8–1.27) | "dollars" | A green puffer envelope full of $100 bills rises from the bottom with motion blur (4 f), settles tilted −8°. Lime field #6E9207 | BILLION turns **black**, tilts −5°, and a black-and-white zipper ribbon hangs from the B | f39: a yellow 4-point **star sparkle** pops on the envelope corner |
| 4 | 39–92 (1.3–3.07) | "On the table, he said no" | The camera **pulls back** 30 %: a walnut round side table rises in (f42–51), clouds drift in, a green hill rises at the bottom. The envelope sits on the table in the open field. f63–69: the **whole picture desaturates to black and white** (6 f) | **HE** (f64), **SAID** (f70), **NO** (f75–78, giant) in red #C8102E heavy caps, fading 50→100 % with a scale-settle. Selective colour: red type on a B/W world | **f93: one inverted frame** (red becomes cyan) |
| 5 | 93–269 (3.1–8.97) | "Intel's offer for Nvidia in 2008 … Jensen Huang turned it down. Not because it wasn't enough" | **Red board.** Deep red #6B180F with large faint diagonal stripes and a huge ghost word "OFFER" at the bottom (outline, about 15 % opacity). A B/W cut-out hand holding cash slides in from the right and rotates to settle (f94–111, about 10 f). A black sleeve carries the green NVIDIA logo in from the left (f112–125): two hands = the deal. The camera pushes in 27 % over the board | **2008**: silver digits drop in one at a time from below with vertical blur (2 at f142, 0 at f145, 0 at f148, 8 at f151; 3 f apart, each settles in 4–5 f). **Jensen cut-out rises from the bottom** (f176–190, about 12 f, ease-out) **in front of "2008"**, so the date sits behind his head. f195–199: the hands fade and a red radial glow swells behind him. **Highlight label:** a mustard rounded box (#E0B000) with a white **dashed outline** wipes on from the left (f225–229, 5 f), then "not because" types in (bold white rounded, dark shadow) and "it wasn't enough" (lighter, second line). The label blurs out at f267–269 | **f270–272: three inverted frames** |
| 6 | 273–290 (9.1–9.67) | "he could see" | Grade: B/W with crushed red shadows; **red light glows over his glasses** ("see"); 2008 drops to 40 % | — | **f289–290: red pixel-glitch** dissolve (about 24 px blocks), then f291 one white blur frame |
| 7 | 292–357 (9.73–11.9) | "something nobody else had language for yet" | **Montage** of the brand's own ad footage, 0.5–0.6 s each, kept with its own subtitles and HUD: space capsule → wave-energy rig → yellow robot → humanoid robot. Gentle pan, slightly dark | (the footage's own lower-third subtitles) | each clip is stitched with **one soft white/grey blur flash frame** (f309, f324, f340–341) |
| 8 | 358–458 (11.93–15.27) | "15 years later, Nvidia crossed $3 trillion" | **Walnut board** (#39251A, knots, dark edge falloff). A **torn-paper photo** of Jensen (ragged white rim, black backing) slides in from the right edge (f358–371, ease-out) | "15 years later": small white light sans types in letter by letter, lower left (f362–371). **f372: re-frame cut** (the camera jumps closer). f394–397: the camera whips down; the photo slides left and zooms out. **NVIDIA** drops in from the top with blur (f397–400), white wide caps tilted +8°. A **red dashed zig-zag slash** draws left to right through it (f404–412, 8–9 f). "$3trillion" types in above right (f426–434) | f453–458: **whip-rotate** (−25° roll plus push, motion blur), f459 one orange RGB-fringe smear frame, f460–461 two dark blue smoky frames |
| 9 | 462–533 (15.4–17.77) | "the most valuable company on earth" | **Sky board**: bright blue sky (#1266AE), a big white cloud, an NVIDIA server tower rising from the bottom (f463–470, 8 f ease-out) on a building silhouette | "THE MOST VALUABLE / COMPANY ON EARTH": mustard heavy wide caps, word by word, top left (y 18 %) | **f487–500: crow wipe.** A crow flies at the camera and fills the frame; under its wings the scene becomes a **globe with the server tower on top**, with a cloud bank at the bottom, then a slow pull-out (25 %) |
| 10 | 534–569 (17.8–18.97) | "Built on a single no" | Dark **keynote stage** footage (small speaker, big UI screen) | "BUILT ON A" white heavy caps with a dark shadow, top left. "SINGLE" drops in under it with a horizontal glitch blur (f537). "NO" slides in from the right (f541–545). A ghost raster of the UI text sits behind | f568: cut to black |
| 11 | 570–609 (19.0–20.3) | "Here's what nobody says" | Black | "< here's what nobody says >": small white light sans in code brackets, typed word by word at the centre (y 58 %). "nobody says" gets a **lime neon underline/glow** that grows (f586–590). Huge dark ghost rows of "NOBODY SAYS" **scroll as a marquee** at the top and bottom (about 10 px/f, 15–25 % opacity, motion-blurred) | f600–609: the whole board scales down 100→85 % with a blur fade to black |
| 12 | 610–662 (20.33–22.07) | "the people who took the safe exit" | Black textured. A **glossy 3D lime spiral funnel** rises from the bottom with motion blur (f612–619, 8 f, slight overshoot). **Grey 3D person icons** drop in from the top one by one (f628–640, about 3 f apart) and fall into the funnel; **one white icon pops out of the tip** (f652–660) | — | f663: one-frame diagonal whip |
| 13 | 664–690 (22.13–23.0) | "you don't know their names" | Re-framed: the funnel at top right; the white icons that came out line up in a **row and move left like a conveyor** (about 6 px/f) | — | f691–692: **yellow rays whip in** from the right (2 f motion blur) |
| 14 | 691–807 (23.03–26.9) | "Conviction looks exactly like stubbornness until the timeline catches up" | **Sunburst board**: a yellow (#DCB002) disc with 6 thick rays on black, **rotating** (fast at first, then slowly; the camera rolls back and forth) | "conviction" (blue-grey light sans) blurs in on the disc (f696–699), "looks" (f704–708), then the second line "exactly like stubbornness" smaller and grey, word by word. Text fades at f760–764. A **wall clock strobes in** on the disc (it flickers on and off: f765, 768, 774, 777), then its hands sweep fast ("timeline catches up"). The camera pushes in 100→130 % | **f808–810: three frames of black** |
| 15 | 811–889 (27.03–29.63) | "So what's the $20 billion offer you need to say no to?" | Black. A **fan of B/W $100 bills** spreads open from the bottom-left corner like a hand of cards (f816–839, about 12 bills over 120°), sways, then rotates out to the bottom right (f870–889) | "what's the $20B offer / you need to say no to?": small white light sans, word by word (each word grey→white, rises 4 px, 3 f). The block scales up 100→115 % as the bills leave | f890–891: the text smears out with horizontal motion blur; f892–893 black |
| 16 | 894–989 (29.8–32.97) | "Editors. Project files on earnedits.com" | Black. **EDITORS** in neon lime #B6E61A, wide semibold, with a soft bloom (about 30 px). **Scrambled reveal**: the letters flicker on in random order (f894–905), then shimmer slightly | "project files on EarnEdits.com": small grey, word by word under it, with the site name in green. **A website screenshot card rises** from the bottom with motion blur (f943–950, 8 f, slight tilt and 3D) | f990: one diagonal whip-blur frame |
| 17 | 991–1033 (33.03–34.43) | "Visit now and download it" | Re-framed lower on the card. A **lime dashed connector** (glowing) draws down from the card and curves right (an L-curve, about 10 f) | "Visit / now / and / download / it": white light sans, word by word at the end of the line | f1034: fades to about 25 % → IG end card (ignored) |

## 4. Motion recipes (new to the library)

All of these are implemented in `.claude/skills/video-motion-study/scripts/board_fx.py` (a self-test renders a demo strip).

| Move | Recipe |
|---|---|
| **Word whip-handoff** | The outgoing word moves 400 px sideways and scales 100→35 % over 3 f with directional motion blur (length = speed). The next word lands big while the old one stays as a tiny rotated tag (lockup) |
| **Digit drop** | Each character starts 60 px below at 0 % opacity with a 24 px vertical blur; 5 f ease-out (cubic) to its place; characters 3 f apart |
| **Cut-out rise** | Photo or prop from below the frame to its rest point in 8–12 f, ease-out (`E_OUT`), vertical motion blur ∝ velocity, no overshoot (the funnel has a 4 % overshoot) |
| **Selective-colour B/W** | Desaturate the whole picture over 6 f (lerp saturation 1→0). Red heavy type then appears on top |
| **Inverted-frame flash** | 1 frame (soft hit) or 3 frames (big beat) of `255 − frame` on the cut |
| **Red pixel-glitch dissolve** | 2 f: pixelate (block 24 px), boost red, black out the non-red; then 1 frame of white blur |
| **White blur flash (montage stitch)** | 1–2 f: gaussian 40 px plus lift to about 85 % white between two clips |
| **Whip-rotate smear** | 5 f: roll −25°, scale +10 %, motion blur along the arc, then 1 frame with an RGB split of ±12 px and an orange or blue tint |
| **Foreground object wipe** | A cut-out (the crow) scales 0.4→3.0 over 12 f towards the camera; the cut happens behind it on the frame where it covers more than 90 % of the picture |
| **Highlight label** | Mustard rounded rectangle (radius 16), 6 px white dashed outline offset 8 px. Wipes on from the left over 5 f; text types at 2 characters per frame; the label blur-fades out over 3 f |
| **Typewriter small words** | Inter Light 40 px; each word 3 f from 30→100 % opacity, grey→white, 4 px rise; lands about 6 f after the spoken word |
| **Neon reveal** | Letters switch on in a seeded random order over 12 f (1–2 per frame, each flickering on, off, on), with a bloom (gaussian 30 px, 60 %) and ±4 % brightness shimmer |
| **Marquee ghost rows** | 3 rows of a giant outline word at 15–25 % opacity, alternate rows moving opposite ways at 10 px/f, with horizontal motion blur |
| **Sunburst** | 6 rays plus a disc; rotation speed 4°/f falling to 1°/f (ease-out), plus a camera roll of ±3° |
| **Clock strobe** | The clock face alternates on and off on f0, f3, f9 and f12, then stays on; the minute hand turns at 14°/f |
| **Card fan** | N copies of a bill image pivoting on the bottom-left corner, spread 0→120° over 20 f (ease-out) with a 1 f stagger, then sway ±2° |
| **Dashed connector** | Dash 22 px, gap 14 px, 6 px wide, a glow of the same colour (blur 6); draws over 10 f (ease-in-out); words land at the end of the line |
| **Re-frame cut** | A jump cut on the same board to a 1.3–1.6× closer framing, landing on a stressed word |

## 5. Sound design (from the separated music/effects stem)

The music bed runs at 121 BPM, with a sub kick on every beat (0.14, 0.64, 1.14, … s), about 8 dB under the voice. It swells over 27–30 s and ends at 33.4 s. The effects sit on top:

| Time (frame) | Visual event | Sound | Character |
|---|---|---|---|
| 0.10 (f3) | board opens | soft impact | sub plus high air, 80 ms |
| 0.63–0.90 (f19–28) | BILLION, then the envelope rises | **whoosh-riser** | noise, rises over 300 ms, 570 ms long, peaks as the envelope lands |
| 1.30 (f39) | star sparkle | **sparkle chime** | tonal lines at about 5 kHz |
| 3.10 (f93) | inverted frame | **glitch hit** | short broadband click plus sub |
| 4.9–5.15 (f145–154) | 2008 digits | **ticks** | one short click per digit |
| 5.58 (f167) | Jensen rises | **whoosh up** | 370 ms, fast attack |
| 7.50 (f225) | highlight label wipes | **pop** | short mid pop |
| 9.47–9.67 (f284–290) | 3 inverted frames, then pixel glitch | **riser into a glitch burst** | rises over 216 ms, about 370 ms broadband |
| 10.3 / 10.8 / 11.3 | montage flashes | **camera-flash clicks** | one click per stitch |
| 11.68–12.0 (f350–362) | the wood board enters | **paper whoosh** | rises over 400 ms, about 520 ms |
| 12.78–13.1 (f383–394) | re-frame and whip, NVIDIA drops | **whoosh plus thud** | about 330 ms |
| 13.5 (f406) | red slash draws | **marker scratch** | short |
| 14.2 (f426) | $3trillion types in | **typing ticks** | soft |
| 15.2–15.5 (f456–465) | whip-rotate into the sky | **swish** | fast |
| 16.3–17.1 (f489–513) | crow wipe | **wing-flap whoosh** | noisy, 800 ms, rises over 216 ms |
| 17.3–17.7 (f519–532) | pull-out | whoosh tail | — |
| 17.8 (f534) | BUILT ON A | **impact** | sub thump |
| 18.73 (f562) | text glitch-in | **digital glitch** | high band |
| 20.0 (f599) | type board shrinks out | **reverse whoosh** | noisy (flatness 0.05), 330 ms |
| 21.45–21.8 (f644–652) | people fall into the funnel | **drop whooshes** | rises over 266 ms |
| 22.1 / 22.8–23.05 (f663 / f684–691) | whip, then rays whip in | **swish into the rays** | mid/high only, no sub |
| 25.6–26.3 (f768–790) | clock strobes in and runs | **clock ticks** | high-band ticks about 0.15–0.2 s apart |
| 26.7–27.9 (f800–806, tail to 1.3 s) | cut to black | **big boom plus reverb tail** | sub-heavy, 1.3 s |
| 27.3–29.0 | bill fan opens | **money riffle** | noise texture |
| 28.7–29.6 (f861–890) | text scales up and smears out | **long riser** | rises over 966 ms, ends on the smear |
| 30.0–31.0 (f900–930) | EDITORS neon flicker | **electric glitch clicks** | short vertical bursts |
| 31.4 (f942) | site card rises | **whoosh up** | short |
| 32.9–33.4 (f987–1001) | whip and connector draw | **swish plus soft tick** | — |

**Mapping to the skill library** (`video-motion-study/assets/sfx`):

| Sound here | Library file |
|---|---|
| whoosh-risers | `whoosh_air` |
| impacts | `ref2_g_drop` or a synthesized sub thump |
| pops | `pop_ui` / `pop_media` |
| glitch clicks | `double_click` / `ref_click` |
| ticks | `ref_click` at −12 dB |
| sparkle | `ref_ding` |
| marker scratch | `gears` |
| paper whoosh | `paper_slide` |

The boom, riser and blips are synthesized in `mix_audio.py` (`thump`, `riser`, `blip`).

## 6. Assets needed to rebuild it

The cut-outs and renders are the look. The motion is simple, so the assets carry the scenes.
- **Cut-outs** (person matte via `CL.person_mask` / u2net, or PNGs):
  - the subject photo, and a torn-paper version;
  - hands (one with cash, one with a logo);
  - the bill envelope, a single $100 bill, the server tower, the crow, a 3D globe, the wall clock, the side table.
- **3D-look renders** (Figma AI `generate_image` on transparent or flat backgrounds): the glossy green spiral funnel, grey and white 3D person icons, the green puffer envelope.
- **Boards:**
  - procedural: grey seamless, lime field, the red stripe field with ghost word, walnut (WOOD12 in `render_v4.py`), the sunburst;
  - photo plates: sky with cloud, the grassy hill.
- **Footage:** short brand or B-roll clips (0.5 s each) for the montage, and stage footage for "BUILT ON A SINGLE NO".
- **Fonts:**
  - Archivo Black (`HEAVY`) for the heavy wide caps;
  - Inter ExtraBold (`XB`) for the numbers and NVIDIA;
  - Inter Light (`LIGHT`) for the small words;
  - Nunito Black (or Syne Bold) for the label;
  - Syne SemiBold for the neon wide word.

## 7. Tools used and installed

All of these are installed in this environment:
- `opencv-python-headless`, `rapidocr-onnxruntime` (installed now), `scenedetect` (installed now);
- `openai-whisper`, `demucs`, `librosa`;
- `ffmpeg`;
- the premium-short-form-editor measuring scripts, and the video-motion-study renderer (PIL/numpy/cv2 → ffmpeg) plus `paper_fx.py` and the new `board_fx.py`.
