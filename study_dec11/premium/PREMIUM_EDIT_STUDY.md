# Premium short-form edit study: design, animation, timing, scene types

This study covers the 14 reference edits, using the cleaned and cropped versions (`../cleaned/all_14`): the edit panel for side-by-side reels, the full frame for the rest. It builds on:
- the word-by-word transcripts (`../TRANSCRIPTS.md`);
- the frame-by-frame breakdown (`../per_clip_breakdown.md`, `../frame_by_frame/`);
- the script analysis (`../SCRIPT_ANALYSIS.md`).

Everything here was **measured** with the scripts in `scripts/`, or read from the contact sheets in `measure/`. The results are turned into the **Premium Short-Form Editor** skill at `.claude/skills/premium-short-form-editor/`, which includes a Remotion kit that renders the style.

No PDF breakdown was provided, so the scene-type catalogue was built from the videos themselves. If you send the PDF, it can be checked against this catalogue.

## What's in this folder
| Path | Contents |
|---|---|
| `measure/V??_scenes.jpg` | A contact sheet per clip: the middle frame of every scene, labelled with time and camera move |
| `measure/V??.json` | Per scene: palette, luma, saturation, grain, sharpness, camera zoom curve, pan, shake, punches. Per cut: transition signature and blur length |
| `ocr/V??.json` | On-screen text every second frame, with boxes |
| `data/scene_labels.json` | The scene type of all 183 scenes |
| `data/aggregate.json` | Statistics by type and by clip |
| `data/caption_sync.json` | 1,081 spoken words matched to their on-screen appearance: lead, dwell, hero, position, colour |
| `data/cut_vs_speech.json` | Each cut compared with word onsets and clause boundaries |
| `data/palette_texture.json` | A-roll and graphics palettes, hero colours, vignette, dot grid, soft light, grain |
| `design/palettes.png` | Swatches for every clip: A-roll world, graphics world, hero text colours |
| `design/font_specimens.jpg` | Each clip's hero word next to its free look-alike font in the design colour |
| `design/dot_grid_scenes.jpg` | Scenes with a periodic texture |
| `scripts/` | The measurement and specimen scripts |

## 1. Design: colours, fonts, textures, layouts
- **One accent per video**, carried only by heroes, highlight boxes, diagram strokes and chips. At most one semantic colour: red for negatives and events, or black chips for neutral labels.
- **Two worlds of one temperature.**
  - The A-roll is the footage grade.
  - The graphics world is a flat, quiet version of it: paper or cream under warm footage, teal, navy or black-violet under dark footage.
  - Graphics are very light (luma 150–190) or very dark (luma 0–40), never mid-grey.
- **Two type voices.**
  - Setup: a neutral sans, Inter-like.
  - Hero, one of four families matched to the topic:
    - italic high-contrast serif (V04, V07, V08, V12, V14);
    - condensed heavy caps (V09, V13);
    - script (V06);
    - heavy or italic grotesk (V01, V02, V03, V05, V10, V11).
  - The hero is 2.5–4× the setup size, with tight tracking, and overlaps the setup line on serif and script heroes.
- **Free look-alikes** were checked side by side in `design/font_specimens.jpg`:
  - Montserrat Black Italic (V01), Inter ExtraBold (V02, V03), Bodoni Moda (V04), Inter Bold / Archivo Black (V05), Quicksand Bold + Pinyon Script (V06);
  - Playfair Display Italic (V07, V08), Anton + Caveat (V09), Inter SemiBold in a box (V10, V11), Instrument Serif Italic squeezed to 82–85 % (V12, V14), Bebas Neue (V13).
- **Textures (measured).**
  - Bottom/corner vignette on dark A-roll: corner/centre luma 0.20–0.50.
  - A 12 px dot grid on every V09 and V12 diagram; 21–24 px on UI cards.
  - Window-light gobo on paper and cream.
  - Paper/fabric seamless; accent glow.
  - Almost no grain: noise std 0.33–0.66.
- **Layout.**
  - Eyes at 22–30 % of height, captions at a median 0.55.
  - Insert titles at 0.05–0.25, diagrams at 0.35–0.65, captions under diagrams at about 0.8.
  - Lower thirds and chips in a left column at x ≈ 70 px.
  - 2–4 words on screen at a time.

Full tables: `.claude/skills/premium-short-form-editor/references/design_system.md`.

## 2. Animation logic: text, objects, camera, transitions
- **Camera.**
  - **Settle-out** on 76 % of moving shots: the shot opens about 6–18 % too big and eases out, half the move in 13 f and 90 % in 29 f, then sits nearly still.
  - Push-ins are used for intensity.
  - **Zoom punches** (+2.5–5 % in 1–2 f) on stressed words.
  - Shake only on kinetic B-roll and type cards.
- **Transitions.** Defocus-in on 60 % of cuts (median 7 f) and defocus-out on 30 % (median 4 f). The blur-in is longer than the blur-out.
  - Hard cuts are for montage and list chains.
  - An inverted-frame flicker (4 f) or a flash marks the exit from the hook.
  - Morph bridges carry one element into the next scene.
  - A blackout beat sits before the last line.
- **Text.**
  - Setup words step on: ghost to solid in 3 f.
  - Heroes blur in: 20 → 0 px and 105 → 100 % over 6 f.
  - Highlight boxes wipe L → R before their word.
  - Stamps scale 1.15 → 1 with an offset shadow.
  - Odometer counters, typewriter caps, letter scatter.
  - Lower thirds slide in from the left over 8 f.
- **Objects.**
  - Trim-path draw-ons: 12 f for circles, 30–40 f for chart lines.
  - The Venn diagram builds one circle per clause, and the lens fills on the payoff word.
  - Chart markers drop in on their spoken word.
  - Chips and tiles pop 0 → 110 → 100 % in 6–7 f.
  - Carousels move one card per item.

Full recipes with frame counts: `references/animation_library.md`.

## 3. Animations against the script: timing and psychology
- **Text is readable on the spoken onset.** Setup median lead 0.00 s; hero +0.02 s (IQR −0.05 to +0.14 s), so hero entrances start about 4 f early. V01 and V03 push heroes 6–10 f early.
- **Words leave about 0.2 s after they are spoken.** Phrases are wiped at clause ends and never stacked.
- **Cuts land on word onsets.** 83 % are within 0.15 s; 48 % are at a clause boundary.
- **Inserts start on the first word of the phrase.** That word is usually "so", "you", "they", "but". The image is up *before* the noun it shows.
- **Rhythm.**
  - Median shot 2.1 s; 15–47 cuts/min.
  - The talking head takes 36–78 % of runtime (median 57 %).
  - The first insert comes at a median of 2.5 s; 5 clips open on an insert.
  - Diagrams hold 2.4–6.2 s; B-roll 0.65–2.2 s.
- **Why it works:**
  - reading and hearing happen together (dual coding);
  - a hierarchy of heroes lets mute viewers follow the argument;
  - the picture changes about every 2 s;
  - the settle and defocus feel like a camera operator, not a jump;
  - the image arrives before the noun, so the voice confirms what was seen;
  - concrete objects stand in for abstract ideas;
  - one accent trains the eye;
  - the world changes at the turn of the argument;
  - social proof comes early;
  - ending on the hero gives closure and a clean loop.

Full discussion: `references/timing_psychology.md`.

## 4. Scene types (instead of the PDF)
There are 14 scene types plus punctuation:

| Type | Time share | Type | Time share |
|---|---|---|---|
| HEAD-HERO | 32 % | COMPOSITE | 3 % |
| HEAD | 17 % | UI | 3 % |
| DATA | 16 % | HEAD-ID | 2 % |
| BROLL | 12 % | LIST | 1.4 % |
| PROP | 6 % | MONTAGE | 0.7 % |
| TYPE-CARD | 4 % | HEAD-TITLE, HEAD-TAG/LIST | <1 % each |

Punctuation: FLASH, MORPH, BLACKOUT, END.

Each type is defined with when to use it, how it's built, measured durations and camera, and reference timestamps in `references/scene_types.md`. The decision order maps a script line to a type: number → DATA, list → LIST, abstract noun → PROP, place or feeling → BROLL, "everyone" → MONTAGE, self → COMPOSITE, punchline → TYPE-CARD, platform → UI, otherwise HEAD or HEAD-HERO.

## 5. Every scene, clip by clip
Columns:
- **Camera:** the measured move and its total zoom over the scene. Graphic scenes include the graphic's own scaling.
- **Into this scene:** the transition signature at the cut; the number in brackets is the blur-in length.
- **Spoken during the scene:** the Whisper words.

### V01 (My_Edit) · 19.0 s · 9 scenes

| # | Time | Type | Camera | Into this scene | Spoken during the scene | Palette (top 3) |
|---|---|---|---|---|---|---|
| S0 | 0.00–3.87 | COMPOSITE | pull-out+shake+punch -68 % | start | I think the biggest challenge for Aussie creators is finding commun… | #4E3687 #130D25 #2B1E4E |
| S1 | 3.87–5.10 | HEAD-HERO | pan +0 % | defocus-in (2 f) | Because if you think about it, | #0A0607 #AA7A5A #E1BCA0 |
| S2 | 5.10–7.27 | UI | pull-out+shake+punch -9 % | defocus-in (5 f) | like you and I have been doing this for four or five years. | #4D3887 #130D25 #32235A |
| S3 | 7.27–11.70 | HEAD-HERO | pull-out -10 % | defocus-in (0 f) | And so far, there's been no spaces for us to connect with anyone. | #100A09 #A47452 #DFBA9C |
| S4 | 11.70–13.23 | HEAD-HERO | pull-out -4 % | hard-cut | It's really frustrating because like, | #17110F #8B7269 #675355 |
| S5 | 13.23–13.37 | MORPH | static | hard-cut | — | #1A1319 #7C6566 #5D4C50 |
| S6 | 13.37–16.83 | DATA | pull-out -4 % | defocus-in (6 f) | where do you go to collaborate with other creators? And also | #4B3582 #130E29 #2A1D4D |
| S7 | 16.83–18.93 | HEAD-HERO | pull-out+shake+punch -12 % | hard-cut | also when you have questions, like, who do you ask? | #16100D #86716D #665048 |
| S8 | 18.93–19.00 | END | untracked (graphic/blur) | hard-cut | — | #000102 #020200 #000300 |

### V02 (OUR_WORK) · 20.0 s · 6 scenes

| # | Time | Type | Camera | Into this scene | Spoken during the scene | Palette (top 3) |
|---|---|---|---|---|---|---|
| S0 | 0.00–6.23 | HEAD | push-in +15 % | start | Whatever reasons that we usually give ourselves in the beginning fo… | #000405 #13160C #34302C |
| S1 | 6.23–8.60 | TYPE-CARD | pull-out+shake+punch -30 % | flash | only just someone, but someone who's achieved world | #000200 #040C05 #0F140F |
| S2 | 8.60–9.83 | TYPE-CARD | pan +1 % | hard-cut | -class levels of | #152515 #0A2012 #00170B |
| S3 | 9.83–19.10 | HEAD-HERO | push-in+shake+punch +41 % | hard-cut | success with worse conditions than you currently have, which then m… | #020504 #181B15 #AE9889 |
| S4 | 19.10–19.90 | BLACKOUT | untracked (graphic/blur) | defocus-out | — | #000100 #D7D8D6 #9DA19E |
| S5 | 19.90–20.00 | HEAD-HERO | static | hard-cut | — | #020608 #181913 #3E3D3C |

### V03 (Final) · 17.83 s · 11 scenes

| # | Time | Type | Camera | Into this scene | Spoken during the scene | Palette (top 3) |
|---|---|---|---|---|---|---|
| S0 | 0.00–1.47 | BROLL | push-in +14 % | start | I think as a woman, especially as | #56381B #191513 #736405 |
| S1 | 1.47–2.80 | HEAD-HERO | pull-out -6 % | defocus-in (12 f) | we've seen in the world, | #161512 #959694 #3C3127 |
| S2 | 2.80–5.00 | HEAD-HERO | push-in+punch +17 % | hard-cut | we are not equal to men. We don't have | #161512 #716152 #47372A |
| S3 | 5.00–5.60 | BROLL | static -1 % | defocus-out, zoom-ramp-out | have autonomy over | #5A3121 #3B2223 #7A4B32 |
| S4 | 5.60–7.00 | BROLL | pan +1 % | hard-cut | our bodies. And so | #888172 #666562 #AAA597 |
| S5 | 7.00–8.20 | BROLL | static +0 % | hard-cut | it for me using | #731901 #8F2502 #3F0C02 |
| S6 | 8.20–9.93 | HEAD | pull-out+shake+punch -39 % | defocus-in (10 f) | my platform right now to be like, | #12110F #634E3C #767068 |
| S7 | 9.93–12.57 | HEAD-HERO | pan +0 % | defocus-in (12 f) | let me be the boldest I can be. | #7A5E46 #93908B #4D3A2A |
| S8 | 12.57–15.33 | BROLL | pull-out+shake+punch -23 % | defocus-in (0 f) | Even if people are a little taken aback, I | #131A1D #2D3437 #425560 |
| S9 | 15.33–17.77 | HEAD-HERO | static +0 % | defocus-in (12 f) | I hope it just helps other women. | #0F100E #654D36 #7D7367 |
| S10 | 17.77–17.83 | END | static | hard-cut | — | #DCDFDE #C9CBCB #EFF4F1 |

### V04 (full frame) · 55.97 s · 21 scenes

| # | Time | Type | Camera | Into this scene | Spoken during the scene | Palette (top 3) |
|---|---|---|---|---|---|---|
| S0 | 0.00–2.37 | HEAD-TITLE | pan -1 % | start | If someone said to me what is the one thing | #B88E65 #987253 #6A523D |
| S1 | 2.37–5.27 | BROLL | pull-out -2 % | defocus-out, defocus-in (7 f) | that would impact your skin the most, | #C6B3A6 #513F35 #756155 |
| S2 | 5.27–6.83 | HEAD | pan -1 % | hard-cut | for me it is not enough sleep. | #B78E63 #967150 #0F0D08 |
| S3 | 6.83–8.97 | BROLL | pull-out+shake -14 % | defocus-out, defocus-in (7 f) | But by the time we hit our 30s we | #A19283 #756354 #473A30 |
| S4 | 8.97–12.67 | PROP | pull-out -9 % | defocus-out, defocus-in (6 f) | lose 8 % of that mitochondrial function every | #C4A885 #A88F71 #DEC29A |
| S5 | 12.67–17.23 | HEAD-HERO | pull-out -6 % | defocus-out, defocus-in (7 f) | decade. So everything is slower, we heal slower. | #BA9166 #9B7856 #74583F |
| S6 | 17.23–18.57 | BROLL | pan+shake -1 % | defocus-in (10 f) | Now when you wake up and | #0E0702 #462F1C #6C5339 |
| S7 | 18.57–21.53 | BROLL | pan -1 % | defocus-out, defocus-in (9 f) | you don't, the skin doesn't kind of go back the way it did. You | #170E0C #402C23 #6C4E42 |
| S8 | 21.53–25.47 | HEAD-HERO | pull-out -10 % | hard-cut | You can't remember someone's name in the middle of the day and you … | #B68D64 #95704F #6D543C |
| S9 | 25.47–27.67 | BROLL | pull-out+shake+punch -13 % | defocus-out, defocus-in (8 f) | You just don't feel yourself anymore. All | #9B7760 #735747 #493A33 |
| S10 | 27.67–28.73 | HEAD | pull-out -2 % | hard-cut | of this is because we | #B58C63 #946F4E #6D523B |
| S11 | 28.73–30.93 | BROLL | push-in +5 % | hard-cut | we now have a mitochondrial dysfunction and | #4D362E #2F1E17 #705247 |
| S12 | 30.93–34.80 | HEAD | pan -1 % | defocus-in (6 f) | it targets something called the mitochondria. If we want to stimula… | #B78E63 #967150 #6E533C |
| S13 | 34.80–37.13 | PROP | pull-out -6 % | defocus-out, defocus-in, inverted-frames (7 f) | we can trigger the fibroblast cell, for | #887979 #B3AAB4 #70534A |
| S14 | 37.13–42.30 | HEAD-HERO | pull-out+punch -10 % | hard-cut | example, the opportunity to be able to produce collagen and elastin… | #BA9166 #947252 #6D543C |
| S15 | 42.30–43.93 | BROLL | pull-out+shake+punch -12 % | defocus-in (6 f) | UV light, we know, does damage because | #7E7F83 #A8A6A6 #2A3136 |
| S16 | 43.93–47.80 | HEAD-LIST | pull-out+shake+punch -6 % | defocus-in (12 f) | you can get skin cancer and signs of aging, etc. It can also have a… | #090906 #866546 #65462C |
| S17 | 47.80–48.90 | HEAD-HERO | static -0 % | hard-cut | But if I'm feeling tired, | #241B13 #8A5C34 #593C26 |
| S18 | 48.90–51.07 | BROLL | pull-out+shake -4 % | defocus-in (12 f) | I have a quick power nap under the red light and I'm like, | #484141 #9B96A1 #746364 |
| S19 | 51.07–51.87 | HEAD | static -0 % | hard-cut | like, ready to go. | #241B13 #8B5A34 #5A3C24 |
| S20 | 51.87–55.97 | HEAD-HERO | pull-out+punch -10 % | hard-cut | That is the power of red light and why everyone's talking about it … | #AD835D #0B0A07 #7E5E40 |

### V05 (full frame) · 34.4 s · 17 scenes

| # | Time | Type | Camera | Into this scene | Spoken during the scene | Palette (top 3) |
|---|---|---|---|---|---|---|
| S0 | 0.00–0.13 | FLASH | untracked (graphic/blur) | start | posted | #131109 #312918 #A5928A |
| S1 | 0.13–2.07 | HEAD-ID | pull-out+shake+punch -10 % | defocus-out, defocus-in, flash (3 f) | that first video and did | #15120A #322A1B #A4928A |
| S2 | 2.07–4.53 | BROLL | push-in+shake+punch +3 % | defocus-in, inverted-frames (0 f) | $120 ,000 in pre -sales in three days. | #130B06 #BCB3AB #845A37 |
| S3 | 4.53–7.67 | HEAD-HERO | push-in +12 % | hard-cut | And sometimes you have to assume it's gonna work, and if it works | #15120A #312917 #A39088 |
| S4 | 7.67–9.97 | BROLL | pull-out+shake+punch -16 % | defocus-in (4 f) | you need to be prepared for what that looks like. It's | #0E0E0A #918473 #66574A |
| S5 | 9.97–12.13 | HEAD | push-in +4 % | hard-cut | It's easy to go into and be like, what are the odds? But sometimes | #15100B #948C87 #C7C2C3 |
| S6 | 12.13–13.70 | BROLL | push-in+shake+punch +11 % | defocus-in, flash (5 f) | sometimes you you will strike oil. | #40433D #5F5F59 #BCB8AF |
| S7 | 13.70–14.67 | HEAD | push-in +5 % | hard-cut | In those questions you | #111209 #2B2B1B #A78D83 |
| S8 | 14.67–17.10 | TYPE-CARD | push-in+shake+punch +10 % | defocus-in (7 f) | you learn what you don't even know. | #171817 #9B5F10 #983E31 |
| S9 | 17.10–21.63 | HEAD-HERO | pull-out -12 % | defocus-out, defocus-in (15 f) | My goal is not to get you to produce something that I already know … | #15140D #322C1F #694F42 |
| S10 | 21.63–22.30 | TYPE-CARD | pull-out+shake -2 % | defocus-in (4 f) | My goal is | #000300 #A9680F #49301B |
| S11 | 22.30–23.50 | TYPE-CARD | pan+shake -1 % | defocus-in (8 f) | to get you to produce something that | #CED1D0 #1F4131 #296B50 |
| S12 | 23.50–25.23 | TYPE-CARD | push-in+punch +11 % | defocus-in (13 f) | I literally can't do. | #000302 #6D0C05 #CBCDCD |
| S13 | 25.23–27.53 | HEAD-HERO | pull-out -2 % | defocus-in (12 f) | Show me my blind spots, show me my assumptions. | #14130B #322A1B #A6948C |
| S14 | 27.53–28.33 | BROLL | pull-out+shake+punch -8 % | defocus-in (4 f) | You're asking it | #0C0403 #3F0D06 #CFD0D2 |
| S15 | 28.33–29.57 | BROLL | pull-out+shake -5 % | hard-cut | to expose being | #0A0202 #3E120D #C7CACB |
| S16 | 29.57–34.40 | HEAD-HERO | pull-out -3 % | inverted-frames | a creator is the most unfair advantage that you can possibly have a… | #16140A #3A2E22 #A8968E |

### V06 (full frame) · 29.37 s · 10 scenes

| # | Time | Type | Camera | Into this scene | Spoken during the scene | Palette (top 3) |
|---|---|---|---|---|---|---|
| S0 | 0.00–1.87 | HEAD-HERO | push-in+shake +7 % | start | I've got a mind that likes to solve problems. | #3A2B2F #191418 #6E4739 |
| S1 | 1.87–3.77 | PROP | pull-out+shake+punch -26 % | defocus-in (12 f) | I'm just trying to give it good problems to solve. I think | #D2C4B9 #B0A296 #867D76 |
| S2 | 3.77–6.10 | TYPE-CARD | pull-out+shake -2 % | defocus-out, defocus-in (15 f) | I think lots of people have a problem -solving brain, but | #D1C3B8 #80746C #ABA299 |
| S3 | 6.10–9.30 | PROP | pull-out+shake+punch -7 % | defocus-out, defocus-in (15 f) | but only some people have great problems that they're going to solv… | #CEC1B6 #AEA197 #6F5743 |
| S4 | 9.30–9.57 | BROLL | static -0 % | hard-cut | very difficult | #191313 #8D5E43 #53352C |
| S5 | 9.57–17.47 | HEAD-HERO | pull-out -16 % | hard-cut | difficult to worry about the future when you feel like you're movin… | #161215 #2B303F #543427 |
| S6 | 17.47–19.60 | PROP | pull-out+shake+punch -40 % | defocus-in (4 f) | because they have a brain that likes to solve problems, but | #CEC1B6 #AE988A #806E68 |
| S7 | 19.60–21.57 | PROP | pan -1 % | defocus-out, defocus-in (10 f) | they don't have any good problems to solve. So | #CFC2B7 #B2A095 #8F7C74 |
| S8 | 21.57–25.47 | HEAD | push-in +5 % | hard-cut | they pay attention to politics or porn or their ex or | #14141B #352B34 #93726C |
| S9 | 25.47–29.37 | HEAD | pan +0 % | defocus-out | a situation that's outside of their control in some foreign country… | #131219 #382C32 #835743 |

### V07 (EDITED) · 33.0 s · 15 scenes

| # | Time | Type | Camera | Into this scene | Spoken during the scene | Palette (top 3) |
|---|---|---|---|---|---|---|
| S0 | 0.00–2.60 | UI | pull-out+punch -15 % | start | The word glucose to me is overwhelming. | #C5BCBA #0D0907 #5D3B2D |
| S1 | 2.60–4.37 | UI | static +0 % | defocus-in (4 f) | So glucose is your body's energy. | #DDBAA2 #1D110D #B08772 |
| S2 | 4.37–5.30 | PROP | push-in+shake+punch +25 % | defocus-out, defocus-in (6 f) | All of our brains are | #6F5041 #886251 #CEB4A7 |
| S3 | 5.30–6.63 | PROP | push-in+punch +10 % | defocus-in (5 f) | using glucose to think. | #C1AB94 #DAC4AE #EDDEC9 |
| S4 | 6.63–12.93 | HEAD | pull-out+punch -6 % | defocus-out, defocus-in (5 f) | Hand muscles are using glucose to move. So it's the energy your bod… | #1D100C #D9B69E #7A5749 |
| S5 | 12.93–14.73 | BROLL | pan +0 % | defocus-out, defocus-in (8 f) | By eating foods that contain it. | #F3EADD #8F8D8F #E1A065 |
| S6 | 14.73–17.63 | HEAD-HERO | pan +1 % | hard-cut | Carbs basically contain glucose. And you have two categories. | #DDBDA6 #211410 #B1816B |
| S7 | 17.63–17.80 | BROLL | pan+shake | defocus-out | — | #4F2F15 #301808 #C29859 |
| S8 | 17.80–18.37 | BROLL | pull-out+shake+punch -20 % | hard-cut | Starches, | #502E16 #2F1809 #975F2D |
| S9 | 18.37–19.70 | LIST | pull-out+shake+punch -20 % | zoom-ramp-out | bread, pasta, rice, | #EBDBBE #D0B18E #AF7C48 |
| S10 | 19.70–20.80 | LIST | pull-out+shake+punch -10 % | hard-cut | rice, potatoes, | #EEDFC4 #DFD0B5 #C6A475 |
| S11 | 20.80–21.87 | PROP | pull-out+punch -10 % | hard-cut | and then sugars. | #EBE8E3 #DDDAD4 #CFCDC7 |
| S12 | 21.87–22.93 | LIST | pan -0 % | hard-cut | So anything sweet. | #DCD7D2 #C3A696 #987563 |
| S13 | 22.93–29.80 | HEAD-HERO | push-in+punch +24 % | defocus-out, defocus-in (5 f) | So when you eat either starches or sugars, the glucose molecules go… | #DDBAA2 #1B0F0A #BA876E |
| S14 | 29.80–33.00 | HEAD | push-in+punch +2 % | defocus-out, defocus-in (6 f) | where the glucose gets brought to all of your cells. | #DDBCA3 #1D100C #7D5B4E |

### V08 (Final_Output) · 47.17 s · 19 scenes

| # | Time | Type | Camera | Into this scene | Spoken during the scene | Palette (top 3) |
|---|---|---|---|---|---|---|
| S0 | 0.00–2.33 | LIST | push-in+shake+punch +266 % | start | I have over 1 .2 million followers and when | #97ADB6 #D4D7CC #2F2A2D |
| S1 | 2.33–4.67 | HEAD-ID | pull-out -11 % | defocus-in (1 f) | when I deleted it, I know a lot of | #A89887 #906F57 #D1C19D |
| S2 | 4.67–5.87 | BROLL | pull-out+shake+punch -33 % | defocus-in (0 f) | of people were texting me because they're | #39291D #4F3C2E #1C140F |
| S3 | 5.87–7.40 | UI | pan+shake -0 % | defocus-in (10 f) | they're like, I can't use or not found | #B4B8BB #899CAD #527BA0 |
| S4 | 7.40–9.03 | HEAD | pull-out -2 % | hard-cut | and people thought I was spiraling. | #A99787 #8E6D56 #5B3D28 |
| S5 | 9.03–11.73 | HEAD-ID | pull-out+punch -24 % | defocus-in (5 f) | We tell ourselves we're switching off, but in reality we're literally | #B5A087 #DAC89F #8C715F |
| S6 | 11.73–14.60 | MORPH | pull-out+shake+punch -17 % | defocus-out, defocus-in (2 f) | jacking ourselves with so many emotions from the | #F6F9F4 #F5F0AF #DEDCCC |
| S7 | 14.60–16.70 | HEAD-TAG | pull-out -3 % | hard-cut | big ones for me are comparison and guilt. | #B5A089 #8E705F #D9C79E |
| S8 | 16.70–21.90 | HEAD-HERO | pan -1 % | hard-cut | I think I've been outsourcing confirmation of my existence from eve… | #A99787 #916D55 #CEBF9B |
| S9 | 21.90–24.47 | BROLL | pull-out+punch -24 % | hard-cut | And if people witnessed it, then I felt validated. | #1F191F #986A3F #3D3F47 |
| S10 | 24.47–26.10 | HEAD-HERO | static -1 % | defocus-in, inverted-frames (9 f) | You're literally curating your | #B19D87 #D8C69B #170E0A |
| S11 | 26.10–27.73 | BROLL | pull-out+shake+punch -31 % | hard-cut | online persona based | #040603 #201917 #3F2D2B |
| S12 | 27.73–30.63 | HEAD-HERO | pull-out -4 % | hard-cut | on what other people are telling you working rather than saying han… | #B39F89 #170E0A #D7C59C |
| S13 | 30.63–32.80 | COMPOSITE | pull-out -4 % | defocus-out, defocus-in (3 f) | a minute do I like posting this. | #D4D3B9 #F2EDA2 #180F0B |
| S14 | 32.80–36.03 | HEAD | static +1 % | defocus-out, defocus-in (3 f) | Every platform wants you to show up in a different way and it makes… | #A99787 #8F6E57 #5B3D28 |
| S15 | 36.03–37.87 | BROLL | pan +1 % | hard-cut | completely put on a mask. | #171310 #54453D #382D28 |
| S16 | 37.87–42.67 | HEAD-HERO | pull-out -2 % | hard-cut | We're not meant to be curated right we were meant to be whole versi… | #A79480 #5D3A26 #8A654C |
| S17 | 42.67–43.90 | HEAD | static +0 % | hard-cut | I don't want to be | #A89686 #8C6B54 #603F29 |
| S18 | 43.90–47.17 | BROLL | pull-out+shake+punch -44 % | hard-cut | somebody just on the shelf for everybody else to shop for. | #949093 #B1AEAF #773C37 |

### V09 (full frame) · 31.97 s · 10 scenes

| # | Time | Type | Camera | Into this scene | Spoken during the scene | Palette (top 3) |
|---|---|---|---|---|---|---|
| S0 | 0.00–2.90 | HEAD-HERO | pull-out -8 % | start | What's the 30 ,000 foot view on how to get perfect sleep? | #0D0B06 #2B2017 #4D3623 |
| S1 | 2.90–5.30 | HEAD-HERO | push-in +4 % | defocus-in, flash, inverted-frames (0 f) | Lower your resting heart rate before bed. | #080B07 #563B27 #2D2319 |
| S2 | 5.30–9.17 | DATA | pull-out -4 % | defocus-in (15 f) | It's the highest value biomarker you can track on a daily basis. Ti… | #EEE8DD #D7D2C9 #9C958B |
| S3 | 9.17–10.33 | HEAD-HERO | pull-out+shake -4 % | defocus-out, defocus-in (12 f) | Timing of food is really important. So | #080B07 #593E2A #2E241B |
| S4 | 10.33–16.17 | DATA | pull-out+punch -47 % | defocus-in (15 f) | So if your bedtime is 10pm, you want to have your final meal the da… | #D5D1C8 #ECE7DC #1E1914 |
| S5 | 16.17–18.60 | HEAD | pull-out -7 % | defocus-out, defocus-in (9 f) | So that's very hard because we're all addicted to our phones. | #0F0E0C #2E2928 #68422D |
| S6 | 18.60–22.17 | DATA | push-in+punch +23 % | defocus-in (8 f) | You want to have a 60 minute wind down so when screens are off, you | #D5D1C8 #ECE7DC #AB8A78 |
| S7 | 22.17–24.37 | HEAD | pull-out+shake+punch -14 % | defocus-out, defocus-in (5 f) | you just need to kind of be with yourself. | #0A0C09 #563B27 #2D241A |
| S8 | 24.37–31.00 | DATA | pull-out+punch -75 % | defocus-in (8 f) | Caffeine. So you want to have your final caffeine around noon each … | #D8D1C9 #ECE7DC #B89C8C |
| S9 | 31.00–31.97 | HEAD-HERO | push-in+punch +4 % | defocus-out, defocus-in (8 f) | those are the real big ones. | #0F0E0C #342A25 #664430 |

### V10 (After) · 21.13 s · 10 scenes

| # | Time | Type | Camera | Into this scene | Spoken during the scene | Palette (top 3) |
|---|---|---|---|---|---|---|
| S0 | 0.00–0.90 | HEAD-TITLE | pull-out -11 % | start | What are the three | #120705 #2F201F #9D6953 |
| S1 | 0.90–1.10 | MORPH | push-in | hard-cut | sales | #6D635E #81726F #A18579 |
| S2 | 1.10–5.13 | DATA | push-in+shake+punch +74 % | defocus-out, defocus-in (7 f) | sales skills that we can use everywhere in our life to get everythi… | #E5DDD5 #DAD5CC #D3CFC6 |
| S3 | 5.13–6.10 | HEAD-HERO | pull-out -14 % | defocus-in (5 f) | Knowing somebody's leverage. | #170E0C #301E1B #56352A |
| S4 | 6.10–6.23 | HEAD-HERO | static | defocus-in (0 f) | — | #6B645E #7B6F6B #978075 |
| S5 | 6.23–9.73 | PROP | push-in+shake+punch +79 % | defocus-out, defocus-in (15 f) | You can sell the same thing 10 different ways. And then building va… | #D7D0C8 #E0DCD5 #CEAB99 |
| S6 | 9.73–11.43 | PROP | pull-out -12 % | defocus-in (15 f) | So if you can provide value, you | #EFE7DF #B8704E #9E5430 |
| S7 | 11.43–16.03 | HEAD-HERO | pull-out -7 % | defocus-in (4 f) | you will never be broke again because you can build value with peop… | #170E0C #301E1B #58362B |
| S8 | 16.03–17.33 | TYPE-CARD | pull-out+punch -10 % | defocus-in (4 f) | which is just ask. You | #E2DBD3 #EBE1D9 #DAD5CC |
| S9 | 17.33–21.13 | HEAD | static -1 % | defocus-in (5 f) | You never get anything done if you don't ask for it. | #170E0C #321F1C #5B382B |

### V11 (Final_Output) · 40.47 s · 33 scenes

| # | Time | Type | Camera | Into this scene | Spoken during the scene | Palette (top 3) |
|---|---|---|---|---|---|---|
| S0 | 0.00–2.63 | HEAD-ID | pull-out -10 % | start | Perfectionism often feels very productive for a lot of us. | #6E6C72 #8D8990 #1B1B1E |
| S1 | 2.63–3.10 | TYPE-CARD | pull-out+shake+punch -13 % | defocus-in (3 f) | So the truth | #F0F6F7 #D9DDDE #744EDB |
| S2 | 3.10–3.47 | TYPE-CARD | pull-out+shake -4 % | hard-cut | is, | #F2F4F7 #D8DAE2 #7B55F3 |
| S3 | 3.47–3.63 | BROLL | pan+shake | defocus-out | — | #EBEBF2 #17110D #C0C2B9 |
| S4 | 3.63–5.87 | COMPOSITE | push-in +2 % | defocus-in (3 f) | perfectionism is often just procrastination, | #F2F1F5 #130E08 #C3C4BF |
| S5 | 5.87–6.53 | BROLL | pull-out+shake+punch -14 % | defocus-out, inverted-frames | but it's wearing a | #1B2E35 #5E6EC8 #3C5391 |
| S6 | 6.53–7.13 | BROLL | static +0 % | hard-cut | very expensive | #4A3B23 #1C1914 #7C5B35 |
| S7 | 7.13–7.37 | BROLL | static +0 % | hard-cut | disguise. | #09060A #2D1F19 #5A3A2B |
| S8 | 7.37–7.90 | BROLL | static -0 % | hard-cut | disguise. | #07060C #282527 #514551 |
| S9 | 7.90–9.73 | HEAD-HERO | pull-out -3 % | defocus-in (4 f) | I'll just tweak this deck for the sixth time. | #6F696C #938788 #191A1E |
| S10 | 9.73–10.70 | HEAD-HERO | pan -1 % | defocus-in (6 f) | But really, a lot of the time, | #867D7F #6A5A57 #9BA9BB |
| S11 | 10.70–10.87 | BROLL | static | hard-cut | you're | #F2F2F8 #4D4D40 #201E15 |
| S12 | 10.87–12.93 | BROLL | pull-out+punch -16 % | defocus-in (5 f) | you're just stalling, actually having got it done. | #F0F0F6 #BFB4E7 #9077F4 |
| S13 | 12.93–15.00 | HEAD-HERO | pull-out -6 % | defocus-in (14 f) | The most successful women that I've met do | #6C6A70 #8B878E #1A1C1E |
| S14 | 15.00–17.53 | COMPOSITE | pull-out -3 % | hard-cut | not sit around waiting for the planets to align before | #F5F6FC #D9DAE0 #BEB1D8 |
| S15 | 17.53–19.90 | HEAD | pull-out -11 % | defocus-in (0 f) | they make a decision or before they finish a task. | #6C6B72 #1E1E21 #4E4648 |
| S16 | 19.90–20.73 | UI | pull-out+shake+punch -18 % | hard-cut | They seek clarity, | #F4F3F8 #DFDBEB #0E0F10 |
| S17 | 20.73–21.67 | TYPE-CARD | pull-out+shake+punch -22 % | defocus-out, defocus-in (8 f) | not perfection, and | #F2F2F8 #D7D0F6 #DADBE1 |
| S18 | 21.67–21.83 | MONTAGE | pull-out+shake+punch | hard-cut | they | #CCC7C9 #0E0C12 #443537 |
| S19 | 21.83–22.23 | MONTAGE | static +1 % | hard-cut | seek getting it | #C9C2C6 #0E0D15 #AA9895 |
| S20 | 22.23–22.73 | MONTAGE | pull-out+shake+punch -5 % | hard-cut | it done | #82786C #9F9D94 #B7C8CC |
| S21 | 22.73–23.07 | MONTAGE | pull-out+shake+punch -9 % | hard-cut | rather | #181716 #635C57 #DC7D52 |
| S22 | 23.07–23.40 | MONTAGE | pull-out -2 % | hard-cut | than doing | #1D1F26 #78706E #BED3E6 |
| S23 | 23.40–23.73 | MONTAGE | pull-out+shake -2 % | hard-cut | it | #BEB1A1 #4A4540 #0E0F10 |
| S24 | 23.73–24.23 | MONTAGE | pull-out+shake+punch -14 % | hard-cut | perfect. | #070D0D #6C6055 #A49082 |
| S25 | 24.23–24.60 | MONTAGE | static -1 % | hard-cut | They ask | #0E0F0D #A49C9C #2F2929 |
| S26 | 24.60–28.70 | HEAD-HERO | pull-out+punch -20 % | hard-cut | the so -called stupid questions, they make the call, and then they … | #7D7C83 #625655 #98A9BD |
| S27 | 28.70–30.87 | UI | pull-out+shake+punch -12 % | defocus-in (5 f) | know that progress beats perfection every | #F4F3F8 #DADBDD #7858F6 |
| S28 | 30.87–32.33 | TYPE-CARD | push-in +2 % | defocus-out, defocus-in (7 f) | single time. | #F4F3F8 #E6E4EB #D8D6DC |
| S29 | 32.33–35.73 | HEAD-HERO | pull-out -6 % | defocus-in (10 f) | I love the 80 % rule, which basically means that if | #7F8691 #6E666A #9FB4CD |
| S30 | 35.73–38.17 | DATA | push-in+shake+punch +36 % | hard-cut | something meets 80 % of your criteria, | #F4F3F8 #A58FF6 #DEDBE6 |
| S31 | 38.17–38.87 | TYPE-CARD | pan+shake +0 % | defocus-out, defocus-in (7 f) | act on it. | #F4F3F8 #DBDBDF #7459F3 |
| S32 | 38.87–40.47 | HEAD-HERO | pull-out -6 % | defocus-in (10 f) | Done is so much better than perfect. | #83848F #6E6263 #1E1F22 |

### V12 (full frame) · 19.07 s · 8 scenes

| # | Time | Type | Camera | Into this scene | Spoken during the scene | Palette (top 3) |
|---|---|---|---|---|---|---|
| S0 | 0.00–0.13 | HEAD | untracked (graphic/blur) | start | What | #F8F8F8 #EEE6E2 #C2CDDB |
| S1 | 0.13–2.47 | HEAD | pull-out -8 % | defocus-in, inverted-frames (5 f) | makes someone really attractive is | #000509 #0F191E #3B2E20 |
| S2 | 2.47–9.50 | DATA | pull-out+punch -6 % | defocus-out, defocus-in (15 f) | not one dimension of something. It's when you see two different qua… | #01181A #7F7052 #4D4C39 |
| S3 | 9.50–12.63 | HEAD | pull-out+punch -11 % | defocus-out, defocus-in (14 f) | you have someone who knows how to be resilient, | #000509 #0E191E #3B2E20 |
| S4 | 12.63–15.03 | DATA | pull-out -12 % | defocus-out, defocus-in (8 f) | knows how to be strong, can lead, | #01181A #2C352D #7E745B |
| S5 | 15.03–16.63 | HEAD-HERO | pull-out+shake+punch -14 % | defocus-out, defocus-in (12 f) | but who at the same time can | #000509 #0F191E #3D3123 |
| S6 | 16.63–18.97 | DATA | pull-out -2 % | defocus-out, defocus-in (8 f) | be intensely vulnerable and sensitive. | #01181A #2D3832 #B59A75 |
| S7 | 18.97–19.07 | DATA | static | hard-cut | — | #00171A #2D3832 #D6AD7A |

### V13 (After) · 15.37 s · 10 scenes

| # | Time | Type | Camera | Into this scene | Spoken during the scene | Palette (top 3) |
|---|---|---|---|---|---|---|
| S0 | 0.00–1.47 | HEAD-HERO | pull-out+punch -32 % | start | I think it's self -realization. | #09080D #221C25 #571294 |
| S1 | 1.47–4.87 | HEAD-HERO | push-in +15 % | defocus-in, flash (0 f) | So I'm constantly aware of my habits. I'm constantly aware | #0D0F13 #CD8187 #350B5E |
| S2 | 4.87–6.53 | COMPOSITE | pull-out+punch -45 % | defocus-out, defocus-in (5 f) | of my mental thoughts. I'm constantly | #02020F #2A0944 #56157F |
| S3 | 6.53–7.50 | BROLL | pan -0 % | defocus-out, defocus-in (3 f) | aware of people | #06020F #5A1095 #2E094C |
| S4 | 7.50–8.47 | BROLL | pull-out+punch -16 % | hard-cut | that I hang out with. | #09020F #331052 #6918A8 |
| S5 | 8.47–9.80 | HEAD | push-in+punch +17 % | defocus-out, defocus-in, flash, zoom-ramp-out (6 f) | And in that, you kind of develop | #090A10 #231D26 #5B0F97 |
| S6 | 9.80–10.57 | COMPOSITE | push-in+punch +47 % | defocus-in (4 f) | an awareness for | #3C1E56 #060213 #6A20A5 |
| S7 | 10.57–11.27 | PROP | pan -1 % | defocus-in, flash (2 f) | the world. It's | #05010F #391F51 #7524A8 |
| S8 | 11.27–14.17 | HEAD-HERO | pull-out+punch -35 % | defocus-out, defocus-in (1 f) | It's not an intuitive awareness. It's a proactive | #0A0B11 #2B1F24 #5D1098 |
| S9 | 14.17–15.37 | HEAD-HERO | pull-out -3 % | defocus-in (1 f) | proactive awareness. | #0F0F13 #6212A0 #B16567 |

### V14 (Edit) · 43.47 s · 8 scenes

| # | Time | Type | Camera | Into this scene | Spoken during the scene | Palette (top 3) |
|---|---|---|---|---|---|---|
| S0 | 0.00–2.43 | HEAD | pull-out -18 % | start | I'm a big advocate for boring breaks. | #000405 #111413 #38281A |
| S1 | 2.43–17.53 | DATA | pull-out+shake+punch -22 % | defocus-out, defocus-in (8 f) | Let's say you're trying to learn something or read a book or you wa… | #000A10 #0A1D2C #2A4760 |
| S2 | 17.53–18.90 | DATA | pull-out+punch -9 % | defocus-out, defocus-in (10 f) | of new information. And | #000A10 #42ADF6 #1E2C3C |
| S3 | 18.90–24.63 | HEAD | pull-out+punch -19 % | defocus-out, defocus-in (7 f) | this is something that we've given up largely because of our smartp… | #020608 #271E16 #48301E |
| S4 | 24.63–32.73 | DATA | pull-out+shake+punch -61 % | defocus-out, defocus-in (5 f) | reading, rereading, note taking, highlighting. It's all fine, but i… | #000A10 #3D4D59 #263743 |
| S5 | 32.73–35.57 | HEAD | pan+punch +1 % | defocus-out, defocus-in (7 f) | should think you know yeah, how much can I remember about that conv… | #000405 #0F1314 #3D2A1B |
| S6 | 35.57–38.93 | DATA | pull-out+punch -7 % | defocus-out, defocus-in (6 f) | What was tricky? Okay? I don't remember that piece I'm gonna go bac… | #000A10 #41AAF1 #0D2336 |
| S7 | 38.93–43.47 | HEAD-HERO | push-in+punch +7 % | defocus-out, defocus-in (11 f) | all learning is and this will sound like a giant duh But all learni… | #020608 #312418 #644B39 |