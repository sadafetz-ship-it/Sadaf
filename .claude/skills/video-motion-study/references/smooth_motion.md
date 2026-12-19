# Smooth, "After Effects-grade" motion on finished frames

Learned on the ADHD-sensitivity clip (Dec 2026, versions v5→v7). The user asked: *"The frame should be same. I just want
smooth animation like those in my reference video"*. Then: *"Hyper active scene is not like that"* → *"Where are the
whoosh"* → *"Please do the wood animation cleanly"*. Each step is below with what worked.

Code: `scripts/motion_pass.py` (pass over a rendered video) and `scripts/shutter_cam.py` (world-space board + virtual
camera + shutter blur; self-test renders a strip).

---

## 1. What makes motion read as "smooth" / "After Effects"
| Ingredient | After Effects equivalent | How we do it |
|---|---|---|
| Eased keyframes | Easy Ease / speed graph | `E_OUT` = bezier(.16,1,.3,1) for entrances; cubic in-out (`eio`) for camera moves |
| Motion blur | per-layer motion blur, 180° shutter | **average N sub-frame renders** across ±0.25 f (`shutter_cam.shutter`). N so that one sample step ≤ 2.5 px: slide 1100 px/13 f → 32; camera fly 8 f → 48; type drop 560 px/6 f → 24 |
| Camera | 3D camera / null-parented comp | one board in **world space**, a camera = (zoom, centre). Interpolate zoom in **log space**, centre linearly, eased |
| Continuity | one comp | never cut between two layouts to fake a move; fly the camera from framing A to framing B |
| Clean textures | a big wood/paper plate | generate the texture over the **whole area the camera sees** (world canvas). Reflect padding mirrors knots and planks: visible, rejected |

Rejected looks (user: "not clean"): stepped ghost copies (too few samples), directional box-blur smears over a jump,
mirrored edges, text that streaks with a vertical box blur, motion blur on top of motion blur (a generic pass over a scene
that already has its own).

## 2. Generic motion pass over a finished edit (`motion_pass.py`)
Use when the frames must stay exactly the same and only the motion changes. In → `video_only.mp4`, out → new video +
`transitions.json` (for the SFX).
1. **Element motion blur from optical flow:** Farneback flow at ¼ res (current → previous), ×4, smoothed; weight
   `clip((|v|−5)/10)` so lips and small gestures stay sharp; sample the frame along ±0.275·v (samples = |v|·0.55/2.5,
   9–41); skip on cuts/flashes (mean diff > 40).
2. **Camera drift per scene:** alternate push 1.00→1.06 / pull 1.06→1.00 (≤ 1.03 for scenes < 1 s), ±10–18 px drift,
   ±0.3–0.5° roll, smoothstep over the scene. 6 % max keeps edge text in frame.
3. **Transitions on hard cuts** (all from reference 15, `story_board_style.md`):
   - `whip` / `whipv`: out 4 f (5/18/42/80 % of 1400 px) + in 4 f (75/38/14/3 %), directional blur = per-frame travel × 0.9;
   - `roll`: out 5 f, roll to 25° and scale 1.1 with an **arc smear around the rotated angle** (not around 0°, which
     barely shows), 1 colour-fringe frame (RGB ±12 px), in 4 f settle;
   - `invert1` / `invert3`: 255 − frame on the first 1 or 3 incoming frames;
   - `flash` / `flash2`: gaussian 40 + lift to ~85 % white for 1–2 frames;
   - `glitch`: 2 f of 24 px pixelation, shifted bands and a red push, then 1 white blur frame;
   - end: scale 1→0.88 and fade to black over the last 8 f.
4. **Exclusions:** the user's own designed transitions (lens flick, page turn) and any scene that animates its own camera
   (`DESIGNED` ranges skip camera drift and flow blur).
5. **Map used** (ADHD clip): host/guest jump = flash; board→talking head = whip; venn→sky = roll; popup→puzzle = glitch;
   puzzle→"name is dumb" = invert3; "I hate it"→crowd = whipv; crowd→room = flash; room→CRT = roll; CRT→bars = flash2;
   hyperactive→desk = glitch; notes→"I hate it" = invert1. Pick the big beats (insults, reveals) for invert3/glitch.

## 3. The clean wood-board scene (reference 15's NVIDIA board, f358–458)
The reference's scene beats: torn photo slides in from the right edge → small line types letter by letter + a thin
white dashed arc → **re-frame cut** closer on a stressed word → **camera whips down-left and out** → the hero word drops
from the top with blur → red dashed zig-zag slash draws → small line types top-right. Our "hyperactive" board
(32.6–36.7 s, `render_v4.py shot12b`):

| Frames | What | How |
|---|---|---|
| 979–992 | torn photo slides in from the right (1100 px, E_OUT 13 f) | 32 shutter samples of the photo's travel |
| 996–1014 | white dashed arc (dash 14 / gap 10, 4 px) draws | eased over 18 f, in world space |
| word + 4 f | "sometimes people / don't present as / classically" types, 1 letter/frame, Inter Light 70 | in world space, so it scales with the camera |
| "don't" + 6 f | re-frame cut to 1.35×, anchored on the text corner, then a slow push to 1.41× | camera keeps the anchor point fixed: `c = w − (s − screen_centre)/z` |
| 1066–1074 | camera flies to the final framing (log-zoom, eased in-out, 8 f) | 48 shutter samples of the camera path |
| 1072–1078 | HYPER/ACTIVE. drops 560 px from the top (E_OUT 6 f) | 24 shutter samples of the text layer |
| 1080–1088 | red dashed zig-zag slash (dash 46 / gap 26, 18 px) draws | eased |

- The top-right setup line **lives on the board**: the camera reveals it during the fly (like the reference's "$3trillion").
- The world canvas is 1530 × 2750 (x from −450): big enough for every camera position; the wood is generated on it.
- The photo shows **the guest from the first frame** (a frozen clean frame until she speaks), not the host.
- The generic motion pass must skip this scene (it has its own camera and blur).

## 4. Sound for smooth motion
- Reference swish files were ~−28 dB under the voice: inaudible ("Where are the whoosh"). Use the user's `whoosh_air`
  trimmed to 0.35–1.25 s (peak at 0.37 s, 20 ms fade-in, 250 ms fade-out), **peak on the cut / mid-move**:
  - whip / roll / camera fly: −6 to −7 dB (≈ voice RMS);
  - photo slide-in, re-frame: −12 to −13 dB; invert: −13 dB + click + thump; white flash: −15 dB + camera click;
  - glitch: riser −14 dB into double-click + thump;
  - hero landing: a sub thump on the landing frame; typing: soft typing loop at −20 dB per line.
- Check: whoosh RMS vs voice RMS in a 0.25 s window around each cut (should be within ~3 dB). Don't drop a whoosh
  because another hit is nearby.

## 5. Tools: what worked here
- **Python frame renderer + ffmpeg pipe** gave full control and was the one that shipped. A full 40 s render ≈ 12 min;
  the motion pass ≈ 3 min; preview single frames with `PREVIEW=` before every full render.
- **Blender 4.0 (apt) headless** works for 3D props (`blender -b -P props.py -- OUTDIR`):
  - Cycles on CPU works; the apt build has **no OpenImageDenoise**, so `use_denoising=False` and raise the samples (128+);
  - Eevee also renders headless despite EGL errors;
  - use AgX look "Punchy" for saturated brand colours (the default greys lime out);
  - **glass/transmission on a transparent film renders grey**: use a low-alpha glossy material instead;
  - render the layers of one prop with the same camera (`hide_render` the others) so the PNGs stack;
  - autocrop with the union bbox afterwards.
- **Remotion** (kit in `premium-short-form-editor/assets/remotion-kit`): use `<OffthreadVideo startFrom>` for lip-synced
  video inside boards and `transparent` for alpha webm. Point the browser at `/opt/pw-browsers/chromium`. This edit did
  not ship with it (the user wanted the existing frames kept).
- **After Effects** (the user's benchmark): it isn't available in the Linux container. Options:
  1. write an ExtendScript `.jsx` that builds the whole project (comps per scene, eased keyframes, motion blur switches,
     a 3D camera, effects); the user runs File → Scripts → Run Script File and sends back a render;
  2. computer use on the user's own machine: install the Claude desktop app, turn on Settings → System → Computer use
     (or Settings → Capabilities), pull the repo there, allow scripts in AE (Preferences → Scripting & Expressions →
     "Allow Scripts to Write Files and Access Network"), then start a new chat on that computer and approve AE access.
     Even then, drive AE through a generated `.jsx`, not by clicking.
