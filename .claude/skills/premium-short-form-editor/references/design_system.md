# Design system: colour, type, texture, layout

Every reference edit is built from the same four choices, made once per video:
1. a **world**, the base the graphics live on;
2. **one accent colour**;
3. a **setup + hero type pair**;
4. a **texture set**.

The sections below give the measured values for each of the 14 references and the rules that hold across all of them. The swatch sheet is `study_dec11/premium/design/palettes.png` and the font specimen sheet is `study_dec11/premium/design/font_specimens.jpg`. The Remotion kit has all 14 as theme presets.

## 1. Colour

### Measured palettes
The table was built in three steps:
1. Every scene's middle frame was k-means clustered in Lab space and pooled per clip.
2. The pools were split into the **A-roll world** (talking-head shots) and the **graphics world** (inserts).
3. **Hero text colours** were sampled inside the hero-word boxes found by OCR (2-cluster k-means inside each box; the cluster farthest from the box border is taken as the text colour).

Video compression greys and darkens small text a little, so treat hero samples as slightly desaturated versions of the source colour. The "design hex" column is the cleaned value to build with.

| Ref | World | A-roll (measured) | Graphics base (measured) | Hero text (sampled in OCR boxes) | **Design accent** | Secondary / semantic | Kit preset |
|---|---|---|---|---|---|---|---|
| V01 | warm room + violet field | #120D0C #D5B49C #65493B | #4B3686 #130C24 #2B2050 | #9079C7 #8C6FCC #9C82D4 | **#8F6FE0 → #3B1A8A** gradient | lilac #D6C4E5 | `creatorViolet` |
| V02 | teal-black cinematic | #000402 #151912 #B09988 | #000300 #122315 (green card) | #CBD6CA (white, graded) | **#FFFFFF** (no colour) | dark green card #122315 | `monoDark` |
| V03 | dark room + saturated AI B-roll | #121412 #6C5642 #919391 | #201F1F #6B3115 #726404 | #A89206 #ADAA30 | **#D8E021** yellow-lime | rust #6B3115 on the hook card | `boldYellow` |
| V04 | beige editorial room | #B58C63 #937151 #70543B | #B29D8E #6C574B #45372F | #F4C8A0 peach, #7D4B3E terracotta | **#E8B79A** peach on footage / **#7A3E2E** on light | cream #F3E6D8 | `warmEditorial` |
| V05 | cool daylight + dark cards | #12130A #332B1E #A0928A | #120D0A #C4C1BA #905A2E | #D2D195 #CDCD95 | **#E2F08A** lime | red #D33A2C, forest #2F5A3A, orange | `limeCreator` |
| V06 | dark amber podcast + paper world | #131219 #322C37 #7E584B | #CCC2B8 #AC9F95 #91541D | #C9895A #CB9F77 #C49166 | **#C77C33** orange | gold script glow #F2B24A | `paperOrange` |
| V07 | warm cream + chocolate | #DABAA3 #1D100C #B2836D | #E5DECF #CDB7A3 #7F5943 | #F4E0AD #C8985B #C99659 | **#F29A1E → #FFC24A** orange-gold | chocolate #5A2E22 labels | `creamFood` |
| V08 | grey-beige seamless | #A69685 #8D6C56 #D0C29C | #E6E6C9 #A1A8AA #131212 | #CEC39D #C9B99A | **#F4EBA0** butter | black UI chips | `butterMagazine` |
| V09 | amber-black + paper charts | #0D0B09 #2B231C #523A27 | #ECE7DC #D5D1C8 #1D1914 | #ECB05D #EFB25D, ink #322C22 | **#F5A73A** amber | red #D4633F markers, black "bed" | `amberData` |
| V10 | warm dark studio + cream tiles | #140D0B #2E1F1B #57372C | #EEE6DE #D5D1C8 #CAAB9A | #BA704E box, #F4D5C2 | **#B5654A** terracotta (box) | white text in box | `terracottaTiles` |
| V11 | blue-grey office + white seamless | #83838C #6B696F #98AFC6 | #EEF1F6 #171818 #C2BBD3 | #DBC6F8 #EADDF7 on video; violet on white | **#7B5CFF** violet | lilac #E6DDFF circles | `violetWhite` |
| V12 | teal-black cinematic | #000609 #0E191E #392F20 | #00171A #2B3631 #BDA078 | #C7A578 #CBA87E (very consistent) | **#D6AD7A** sand | teal #2F7F6E | `tealVenn` |
| V13 | black + neon purple | #0A0D12 #5C139B #261D25 | #040110 #31154E #641C9E | #CAA9E3 #D4C2E1 #C592F3 | **#D6C0E2 → #FFFFFF** on **#8A2BE2** glow | pink #CE7FB8 | `neonPurple` |
| V14 | navy cinematic + navy infographics | #000509 #2B2118 #695242 | #000A13 #162A3A #3F6C91 | #539CD1 #4D9BD6 | **#3EABF4** sky blue | steel #34495B | `navySky` |

### Colour rules
1. **One accent per video, used only for meaning.** It goes on hero words, the highlight box, diagram strokes, chips and the end dot. The setup text is white on footage and near-black on light graphics. Across 797 on-screen words the accent was carried by the hero only, on about 10–40 % of words depending on the clip.
2. **Two worlds, one family.**
   - The A-roll world is the footage grade: warm rooms or dark cinematic.
   - The graphics world is a flat, quieter version of the same temperature: cream or paper for warm footage, deep teal, navy or black-violet for dark footage.
   - Measured: V09's graphics base is paper #ECE7DC under amber-black footage, V12's is teal-black #00171A under teal footage, and V14's is navy #000A13 under a navy grade.
   - The accent is the **bridge** that appears in both worlds.
3. **Temperature match.** Warm accents (terracotta #B5654A, amber #F5A73A, orange #C77C33, sand #D6AD7A, butter #F4EBA0) go with warm grades. Cool accents (violet #7B5CFF, neon purple #8A2BE2, sky #3EABF4) go with cool or dark grades or white seamless.
4. **At most one semantic colour, and only for meaning.**
   - Red #D33A2C / #D4633F is used for negatives ("CAN'T", "EXPOSE") and chart events (MEAL, CAFFEINE).
   - Black chips with white text are used for neutral labels ("bed", "! Comparison").
5. **Value structure.**
   - Graphics are either *very* light (luma about 150–190: paper, cream, white) or *very* dark (luma about 0–40: teal, navy, black).
   - They are never mid-grey, so a cut between graphics and footage always reads as a deliberate change.
   - Median luma: PROP 157, TYPE-CARD 153, LIST 188, against A-roll 78–83 and DATA 39 (mostly dark).
6. **Saturation stays low except for the accent.** A-roll saturation median is about 110–120 out of 255. Graphics are low-saturation backgrounds with a single saturated accent. DATA scenes measure saturation 180 because the dark teal and navy grounds are chromatic, not grey.

## 2. Typography

### Identified faces and free look-alikes
The identification was made from hero-word crops; see the specimen sheet. The free alternatives are all OFL fonts, bundled in the Remotion kit through @fontsource.

| Ref | Setup voice | Hero voice (as seen) | Closest free look-alike | Notes |
|---|---|---|---|---|
| V01 | thin sans, tight tracking | heavy italic grotesk caps, violet vertical gradient, soft glow | **Montserrat Black Italic**, setup **Inter Light** | the hero sits just under the setup line |
| V02 | sans medium | bold grotesk, very tight tracking, white with a full stop ("possible.", "of success.") | **Inter ExtraBold** (−3 % tracking) | a monochrome, Apple-keynote feel |
| V03 | sans semibold, small | heavy grotesk caps in yellow-lime ("MEN"); bold sans in white ("boldest"); slab typewriter on the hook card ("woman") | **Inter Black / ExtraBold**; **Courier Prime Bold** for the slab | three voices, all kept on screen together only at the hook |
| V04 | sans regular; tiny tracked caps as kickers | high-contrast Didone serif ("impact your", "WAKE UP"), roman and caps | **Bodoni Moda 500**, **Playfair Display**; kicker **Inter** at +20 % tracking | editorial skincare magazine look |
| V05 | sans | bold soft grotesk in lime ("first video"); heavy black grotesk with a stacked 3D shadow ("PRE-SALES", "MY GOAL") | **Inter Bold**; **Archivo Black** for stamps | stamps use a two-tone offset shadow |
| V06 | rounded geometric sans, dark grey | the same rounded sans, huge, in an orange gradient ("Problem", "Brain"); gold copperplate script with glow on the speaker ("Brain") | **Quicksand Bold**; **Pinyon Script** + double glow | chromatic fringe on moving type |
| V07 | geometric sans | bold serif italic caps on a cream label ("BRAINS"), serif italic engraved into the image ("STARCHES") | **Playfair Display Bold Italic** | serif in caps reads "recipe book" |
| V08 | sans | swash-like italic serif in butter yellow ("Confirmation", "deleted it"); big light grotesk numerals ("1.2M") | **Playfair Display Italic 500**; numerals **Inter Medium** | lower third in a medium grotesk with a role pill |
| V09 | narrow hand-lettered italic ("whats the", "final meal at") | condensed heavy grotesk caps ("30,000 FT", "BIOMARKER", "6 PM") | **Anton**; setup **Caveat** | hand + condensed = "notebook data" |
| V10 | sans | sans semibold, white ("Leverage", "Value With People") | **Inter SemiBold** | the plainest system; the colour is in the tiles |
| V11 | sans | sans semibold in white on a violet highlight box, or violet on white | **Inter SemiBold/Bold** | the highlight box *is* the hero voice |
| V12 | light italic sans | **condensed** high-contrast italic Didone in sand ("attractive", "strong", "same time") | **Instrument Serif Italic** squeezed to about 82 % width (or Bodoni Moda Italic) | the most "premium" voice in the set |
| V13 | sans, sometimes rotated | condensed bold caps, lilac-to-white, purple glow ("SELF", "PROACTIVE") | **Bebas Neue** / **Oswald SemiBold** | giant background type at 20–40 % opacity |
| V14 | light italic sans with the key word in sky blue | condensed italic Didone in sky blue ("duh") | **Instrument Serif Italic** + **Inter Light Italic** | |

### Type rules
1. **Exactly two voices on screen.** The setup voice is always a neutral sans. The hero voice is one of four families, chosen by the topic's emotion:

   | Hero family | Used for | References |
   |---|---|---|
   | **Italic / high-contrast serif** | beauty, relationships, self, introspection | V04, V07, V08, V12, V14 |
   | **Condensed heavy caps** | health data, performance, authority, "facts" | V09, V13, V05 stamps |
   | **Script** | warmth, inspiration, a single emotional noun | V06 |
   | **Heavy / italic grotesk** | creator energy, business, punchlines | V01, V02, V03, V05, V10, V11 |

2. **Size ratio.** The hero is 2.5–4× the setup cap height. OCR gives a median caption box height of 33–60 px for setup words on a 1080-wide frame, and heroes are about 1.8× and up.
3. **Tight tracking.** Setup −1 %, hero −2 to −3 %. Condensed caps run tight with almost no leading. Only tiny kicker caps are tracked open (+15–25 %).
4. **Case.** Serif heroes are lower case or title case; caps heroes are all caps. Setup is always lower or sentence case, never caps.
5. **Overlap is intentional.** The setup line overlaps the top of a serif or script hero by about 15–20 % of the hero size, which locks the two into one unit. Caps heroes sit directly under the setup line.
6. **Glow only on the script or neon voices.** Use two stacked glows at about 30 % and 60 % opacity in the accent's lighter tint. Everything else is flat, with at most a soft drop shadow (0 2 12 px at 35 % black) on footage.

## 3. Texture

The measurements were taken per scene on the 540-px analysis frames:
- **Vignette:** corner luma divided by centre luma.
- **Dot grid:** a high-frequency periodic peak in the FFT.
- **Soft light:** the luma range of a heavily blurred frame.
- **Grain:** noise std in flat areas.

| Texture | What it looks like | Measured where | Recipe (kit) |
|---|---|---|---|
| **Bottom + corner vignette** | darkens the lower quarter under captions and the corners | A-roll corner/centre ratio is 0.20–0.50 in the dark worlds (V09 0.20, V12 0.23, V14 0.32, V04 0.46, V03 0.49); light seamless worlds have none (V01, V07, V08 >1) | `Vignette` corner 0.55, bottom 0.55 |
| **Dot grid** | fine dots at a **12 px period** (1080 basis); 21–24 px on UI cards | DATA scenes of V09 and V12 (every chart and Venn); V10 tiles and coffee; V01 calendar | `DotGrid` spacing 12, dot 1.3 px, 14–18 % opacity, plus hatch fills inside shapes |
| **Window-light gobo** | soft diagonal bars of light falling across paper or cream | V09 paper charts, V07 sugar cubes, V08 note card | `Gobo` soft-light blend, blur about 38 px, about 30° |
| **Paper / fabric seamless** | warm off-white with a light pool and fold shadows | V06 (all inserts), V04 product shots, V10 | `Paper` |
| **Soft light falloff** | a big radial light pool on the graphic ground | high on light worlds (V04 165, V11 165, V13 152); low on flat dark ones (V14 34, V10 70, V09 76) | radial gradient in `Paper` / `Glow` |
| **Accent glow** | a big radial glow of the accent behind a subject or on type | V13 (purple), V06 (gold script), V14 (blue rings) | `Glow`, `heroGlow` |
| **Chromatic fringe** | a 2 px red/cyan split on moving type | V06 | `chromatic()` |
| **Halftone flash** | a halftone texture for one transition | V13 11.3 s | (a `DotGrid` at a large spacing for 6 f) |
| **Film grain** | almost none | noise std 0.33–0.66 on every clip; clean digital look | `Grain` at 4–6 % at most, or skip |

**Rule:** use one or two textures per video, always the same ones. Textures belong to the graphics world; the A-roll only gets the vignette.

## 4. Layout (1080×1920, measured with OCR)

| Zone | Measured | Use |
|---|---|---|
| Eyes | y ≈ 22–30 % | never covered |
| Caption lockup centre | median y ≈ 0.55 of height on A-roll (per-clip medians 0.50–0.62; V06 0.73 on wide shots). Clips with many insert titles measure higher overall (V07 0.31, V12 0.33, V13 0.39) | setup + hero on the chest |
| Insert titles | y ≈ 0.05–0.25 | title above the object or diagram |
| Diagram / object | y ≈ 0.35–0.65, centred | the graphic |
| Caption under a diagram | y ≈ 0.78–0.85 | V14 "of new information", V12 labels |
| Lower third | left-aligned at x ≈ 70 px, y ≈ 0.62–0.70 | name + role pill |
| Chips | left column at x ≈ 70 px, stacked downward, 4 % of height apart | tags and lists |
| Side margins | ≥ 60 px; hero lines may run to about 40 px | — |
| Platform UI safe area | keep everything critical out of the bottom ~18 % and the right ~12 % | captions sit above the UI |

Words on screen at once: median 2–4 (V03 1, V06 and V09 4). A caption line is never longer than one line of setup words plus one hero.
