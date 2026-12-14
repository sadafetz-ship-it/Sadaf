# Paper, props, screens and grades: the cinematic "look v4" kit (Dec 2026)

Built and approved frame by frame in the user's 9:16 ADHD-sensitivity podcast edit (40.6 s, 1080×1920, 30 fps, Python
renderer). Code: `scripts/paper_fx.py`. Every number below is what the user finally accepted. Earlier, faster versions were
rejected.

## Contents
1. The look (what "make it look like these 20 references" turned into)
2. Paper sticky notes: paper, not cards; they STICK ON
3. Page turn-over from the top-left corner (torn paper, scraps)
4. Flip about the vertical axis (signs, boards)
5. Two-bar see-saw chart (hyperfocus frame)
6. Words on a retro CRT screen
7. Halo-over-the-crowd light grade
8. Other scene recipes (torn photo on wood, words behind the speaker, red rays, label box, brackets)
9. Captions in this look
10. Sound map for all of the above
11. Workflow lessons from this edit

---

## 1. The look
The user sent 20 reference screenshots: magazine / cinematic collage reels. Their shared recipe:
- **Type.** Huge **3D extruded heavy type** (Archivo Black, face + 6–7 % depth side + soft shadow), often **behind the speaker**
  (u2net human matte).
- **Setup words** in a small **italic serif** (Instrument Serif Italic), cream on dark or ink on light.
- **Other faces:** condensed (Anton) for tall shouty words, handwriting (Caveat 700) on paper, Syne for clean chart titles.
- **Props:** torn paper, sticky notes, label boxes with a dashed border, corner brackets, red hand-drawn dashed strikes.
- **Film finish on every frame:** `film(warm=.05, grain=6, halation=.22, fringe=2, contrast=1.06, fade=8)`,
  **no vignette** (the user removed it).
- **Clean-up:** remove platform chrome from reference sheets before showing them back (logo, handle, player bar, phone status
  bar). Use `cv2.inpaint` with a bright-only mask (threshold ~7) for white logos, so letters underneath don't smear.

## 2. Paper sticky notes
User, verbatim:
- "The sticky notes should appear to be sticking on the background rather than pulling off the notes from the bundle."
- "The sticky notes should give paper vibes not cards."
- "Stick one by one with the respective words."

**Look (`paper_note`):**

| Feature | Spec |
|---|---|
| Colour | Muted: grey-white `(206,204,200)`, mint `(156,194,182)`, beige `(198,188,176)`. In bright scenes: yellow `(236,212,120)`, blue `(168,206,214)`, pink `(228,150,170)`. Never saturated plastic colours. |
| Texture | Fibre noise σ 3.2 + fine blurred noise, plus low-frequency wrinkle shading ±5 % |
| Light | Falls off top→bottom 1.04→0.93 |
| Edges | Slightly uneven cut edges |
| Corner | Bottom-right lifted (26 % of the short side); its underside gets lighter toward the tip, with a darker shadow under it |
| Tape | Translucent strip (alpha 165, 34 % of the width) with zig-zag ends, across the top edge, rotated ±6° |
| Shadow | Thin and close: (2,4) px blur 3 at 32 % + (6,12) blur 12 at 20 %. A heavy card shadow is what made them read as "cards". |
| Ink | Handwriting, dark ink `(30,30,36)` at alpha 228, filling ~70–80 % of the note width (reference) |

**Motion (`paste_stick`), about 0.5 s:**
1. **0–7 f:** comes in from the camera side at 130 % size, 70 px high, its loose bottom tilted 38° toward the viewer, with a
   faint floating shadow.
2. **7 f:** the taped top edge touches down, with a 2 % press. **Put this frame on the spoken word**
   (`st = word_time − 7 f`).
3. **7–15 f:** the bottom flaps down flat (back-out, small bounce).
4. **Idle:** the loose bottom edge lifts ~3° now and then.

**Do not:**
- peel the note off a pad (the earlier page-curl version was rejected for notes);
- flip it like a card;
- give it a thick drop shadow.

**Layout:**
- **Frame 13** (reference: three notes taped along the bottom bezel of a monitor at night): notes 300×250 hang from the
  bezel in a row, each on its word.
- **Frame 10** (CRT reference): four notes stuck around the monitor, partly over the bezel, staggered between the spoken
  hero words.

## 3. Page turn-over from the top-left corner
For torn-paper photos and scraps ("Add paper turnover from the top left corner"). `paste_curl`:
1. **Land face-down:** 6 f as plain paper (107→100 %).
2. **Peel:** the top-left corner peels back diagonally over **28 f** (ease-in-out).
   - The fold line, perpendicular to the (1,1) diagonal, sweeps to the bottom-right, uncovering the design.
   - **The flap is a strip, not the whole mirrored sheet.** A full mirror leaves a detached ghost floating off the corner,
     which the user saw. The strip is ≤ 42 % of the diagonal, shows the back of the paper (darker at the fold) and is lifted
     toward the camera by `sin(πp)`. Its shadow grows with the lift.
   - **The flap rolls up tight into the far corner** (width → 1.3 × remaining + 25 px), so it stays attached.
3. **Optional sway** after landing (off for full-frame photos).

**Pitfall:** never shift a shadow with `np.roll`. It wraps the bottom-edge flap to the top of the canvas as a grey bar. Use
`cv2.warpAffine` with a translation.

## 4. Flip about the vertical axis
For a sign board or scrap that turns over (`paste_flip`):
- **18 f:** lifted to 115 %, 160 px high, twisted 14°.
- It turns (ease-in-out) while it drops and untwists (ease-out). The back shows plain paper.
- **Sway:** ±1.6° / 2.4 s after landing.
- The user said "you haven't animated the sticky notes" when the flip was 10–11 f, so **≥18 f, visibly slow**.

## 5. Two-bar see-saw chart
Reference: a yellow two-bar chart ("If you had 200 followers"). Story: Chores high and Drawing low; on "hyperfocus",
**Drawing rises while Chores goes down**.

| Element | Spec |
|---|---|
| Card | White (247,247,245) with faint rings and grey bar tracks |
| Bars | **Theme accent shades only** (user: "colour of the bars should match the theme's colour accent"): pale amber `(247,196,128)` and amber `(245,167,58)`, each fading to a lighter tint at the bottom |
| Bars in | Ease-out over 14 f, 3 f apart |
| Swap | **30 f ease-in-out**, starting 4 f before the key word. Keys: Chores `[(0,0,.70,14),(FS,.70,.18,30)]`, Drawing `[(3,0,.30,14),(FS,.30,.95,30)]` (`bar_value`). |
| Tags | Ink pill tags ("Chores 18 %"). **The % counts during the move.** They pop 0→110→100 % over 6 f as each bar lands, have a connector line + dot, and bob ±6 px / 2 s. |
| Edges | Keep tags inside the frame: narrow the bars (195 px wide, at x 300–495 and 535–730) |
| Sound | `gears` (peak 0.10) on the bars rising in and again on the swap; `pop_ui` on each tag at −7 dB |

## 6. Words on a retro CRT screen (frame 10)
Reference: a woman from behind at a cluttered desk, a beige CRT showing "YOU NEED TO BE / PREPARED", sticky notes around it.
The user: write the frame's words on the computer where the reference's text is.

**Plate:** generate an original one with Figma AI (`generate_image`, 864×1536, gpt-image-2.5-flare). The prompt asks for:
- a beige 1990s CRT with a **completely blank pure-black screen**;
- a woman from behind with her hair in a bun with pencils, on the phone;
- a cluttered desk, warm tungsten light, 35 mm film look;
- **no text, no logos, no sticky notes on the monitor**.

Then upscale it to 1080×1920 with Lanczos.

**Screen rectangle:** take the largest connected component with luminance < 28 in the middle of the frame. Here it was
x 262–816, y 549–948.

**Layout on the screen:**
- line 1: setup words in white heavy caps, sized to fit 500 px;
- lines 2–3: hero words in cream-yellow `(248,236,170)` heavy caps, sized to fit 505 px;
- an **orange hand-drawn swoosh** `(232,126,40)` under the last hero word, drawn on over 8 f.

**Animation:**
- **Screen:** switches on at the cut (a bright line opens to full height in 6 f).
- **Setup words:** flicker on (alpha 0,1,.3,1 over 4 f) on their spoken word.
- **Hero words:** slam in from 118 %.

**CRT look (`crt_screen`):**
- glow (blur 9 + blur 26);
- RGB fringe ±4 px;
- scanlines (every 4th row ×0.72);
- mains flicker ±4 %;
- the person's u2net matte stays in front of the screen.

## 7. Halo-over-the-crowd light grade (frame 9a, "those symptoms")
The user asked to "adjust light, contrast, exposure, darkness, shadow" to match a reference: a halo behind a man standing
over a crowd. **Match by measured mean luminance per zone** (reference vs ours), not by eye:

| Zone | Reference |
|---|---|
| Top | 156 |
| Sides | 143 |
| Near the halo | 186 |
| Corners | 105 |
| Crowd, middle | 28 |
| Crowd, bottom | 33 |

The first pass was 40 levels too dark on the backdrop.

`halo_grade` builds it in layers:
1. **Backdrop:** B&W × spotlight (bright behind the head, darker top and sides, the floor falling into shadow).
2. **Halo:** saturated yellow `(255,214,64)`, solid 120 px core, 95 px edge, plus a wide bloom. It keeps its flicker-on
   timing.
3. **Speaker:** B&W, contrast 1.18, **tinted yellow where the halo falls**.
4. **Crowd:** B&W, contrast 1.28, darker toward the bottom.
5. **Texture:** grain σ 7.5, and 3 thin RGB glitch streaks across the shoulders that flicker (off 1 frame in 5).

## 8. Other scene recipes
- **Torn photo on wood (frame 4):**
  - the speaker's footage on a torn-paper mask (white torn edge, −2.5° rotation) over a procedural wood texture;
  - a red hand-drawn dashed strike wipes on under the hero line over 10 f (sound: `gears`);
  - the opening uses the top-left page turn.
- **Words behind the speaker:** extruded hero type, then the u2net matte of the speaker's frame composited back on top. Keep
  hero rows ≥ 330 px from the top edge, because tall extruded caps got clipped at 250.
- **"HYPER / ACTIVE."** (frame 12):
  - speaker scaled to 82 % over solid red `(196,58,40)` with **20 slowly turning rays** (5°/s, darker red `(178,44,30)`);
  - condensed cream extruded words behind the head.
- **Yellow label box (frame 3):** amber rounded box with a **white dashed border that crawls** (28 px per 0.6 s), popping in
  with overshoot (`pop_media`).
- **Corner brackets around the speaker:** pop with overshoot, then breathe ±3 % / 1.6 s (`pop_ui`).
- **Green sign scrap (frame 9b):** torn green paper with a white torn edge and heavy white text. It flips in with
  `paste_flip` (`paper_slide`).

## 9. Captions in this look
- Words arrive one by one, sliding up (setup 46 px / 14 f, hero 70 px / 18 f), at least 5 f apart.
- **Setup words** add a back-out pop: 88→104→100 % over 8 f, blur 4→0.
- **Hero words** pop larger: 62→108→100 % over 10 f, blur-in 9→0.
- Pops and canvases (box, brackets) use the overshoot `0.55 + 0.45 × back_out(q, 2.2)` over 9 f.
- **Word spacing for padded text masks:** gap = size × k − 52.
- **Row pitch:** size × 0.86 for extruded/heavy, 0.9 for condensed, 1.0 for the rest.
- **Keep the full mask height**, so words share a baseline.

## 10. Sound map

| Event | Sound | Placement |
|---|---|---|
| Page turn-over (top-left) | `paper_slide` | peak 0.35 on st + 20 f (fold mid-sheet), −8 dB |
| Sign / board flip | `paper_slide` | peak mid-turn, −8 dB |
| Sticky note sticks on | `ref2_g_drop` | 0.22 peak on top-edge contact, −8 dB |
| CRT switches on at the cut | `dissolve` | peak on cut + 2 f, −9 dB |
| Label box pops in | `pop_media` | −9 dB |
| Corner brackets pop | `pop_ui` | −8 dB |
| Red strike / line draws on | `gears` | −9 dB |
| Chart bars move | `gears` | −6 / −4.5 dB |
| Chart tags pop | `pop_ui` | −7 dB |
| Setup caption word | soft synthetic blip (2–6 kHz click + 1 kHz→180 Hz drop, 90 ms), 5 variants round-robin | −21 dB |
| First hero word of a line | `pop_ui` | −10 dB |
| Later hero words | deeper blip (900→150 Hz) | −18 dB |

**Collision rule:** skip any word sound within 0.15 s of another hit. Count plays per file: here the blip played 30 times
(5 variants), `pop_ui` 8, `paper_slide` 6, `ref2_g_drop` 7. Effects RMS sits ~13 dB under the voice; peak −2 dBFS after a
soft limiter.

The user once said the paper sounds were "in the previous video". None were found in any upload, so the user was asked to send
them, and a synthesised paper flip stood in until they chose `paper_slide`. **Never invent that a file exists: search the
uploads, then ask.**

## 11. Workflow lessons from this edit
- **Verify motion with frame strips taken from the final mp4**: 5–6 frames across each animation, side by side.
  - Before sending, look for detached pieces, wrap-around artefacts, clipped words and edges.
  - The user notices when motion is too quick to read. Default to slow and visible: flips ≥ 18 f, curls 34 f, see-saw 30 f.
- **"Give me the different frames":**
  - one representative still per beat (here 21);
  - a labelled contact sheet;
  - a zip of the numbered stills.
  - Fix any clipping found while making them (e.g. "THE TIE." cut off at the top).
- **Reference screenshot for a frame:**
  1. Rebuild the scene from an original generated plate. Never reuse the reference's people, brand or handle.
  2. Put the frame's spoken words where the reference's text sits.
  3. Keep the edit's timing.
- **"Animate and put the sound effects" is ambiguous:** ask which part (page turns / design elements / captions). The user
  answered "all 3".
- **GitHub rejects files > 100 MB.** Re-encode the final mux at CRF 19–21 (heavier grain grows the file). Check the size
  before committing; a pushed commit with a > 100 MB file is rejected whole.
- **Renderer pattern (Python):**
  - `render_v4.py` execs the base renderer up to its preview block, then overrides captions, shots and finish.
  - `PREVIEW=t1,t2` renders stills.
  - A full render takes ~8 min in the background: poll with `until grep "video done"`.
  - Mux: `-c:v libx264 -crf 19..21 -c:a aac -b:a 256k -shortest -movflags +faststart`.
