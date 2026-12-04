# Storyboard v16 (F6 gold-card board, 21 beats): “sound design” reel

House style (video-motion-study skill), **yellow-led gradient blend** (user: “blend, not separate colours”). Every element is one gradient that starts in yellow and melts into orange and pink: `#FFD000` (yellow holds ~40–60 %) → `#FF9A3C` → `#FF4D8D`. This covers titles, the script pill, heavy-word fill, highlight bars, card borders, buttons, the light ribbon, waveform, meter bars, pixel clusters and the explainer light pools. Dark berry-ink `#170A12` / `#34142A` for card bodies and the explainer world, text `#FFFBEA`. Other blends are compared in `accents/yellow_gradient_blends.jpg` (citrus, gold→sky). Format stays **9:16, 1080×1920**. Face box measured with U²-Net on every still: head at y ≈ 470–990. Titles go in the top zone behind the head, cards on the chest (y 1010–1380), captions in the lower third (bottom edge 270 px up).

Preview stills: `storyboard_v24_trial_glass/S01–S20.jpg`. Labelled boards: `storyboard_v24_trial_glass/board_1.jpg`, `board_2.jpg`, `board_3.jpg`. (Earlier versions are kept for comparison: v1 purple in `storyboard_v1/`, v2 yellow-only in `storyboard_v2_yellow/`, v3 yellow + separate blue in `storyboard_v3_yellow_blue/`, v4 sunset blend without photos in `storyboard_v4_yellow_sunset_blend/`, v5 photos in `storyboard_v5_sunset_photos/`, v6 reference graphics in `storyboard_v6_reference_graphics/`.)

**v7 fonts** (user’s circled reference “Cinematic / DESIGN FOR ATTENTION.”, a Tempting + Inter pairing): Tempting is a paid font, so the stand-in is **Pinyon Script** (free, closest match; see `storyboard_v7_fonts/font_match_comparison.jpg`). It is paired with **Inter Bold caps** in a lockup: big script word, small tracked caps tucked under its right side. Used for hero titles (F1, F7, F13), the caption pill and “Skills” (F12). Inter replaces the condensed font everywhere else (giant/ghost words, two-tone letters, arc text). Swap in the real Tempting file if you own it: same layout, one font line.

**v6 graphics** (user: “add these types of graphics and animation”, 5 reference reels from 1 Dec 2026). Study notes and sheets: `references_dec2026/`. The per-frame technique and reference for each beat are written on the boards (`board_A`, `board_B`) and in `tools/sb_v6.json`.

**Real photos** (user: “take the pictures from the internet”): openly licensed photos from Wikimedia Commons in F2, F3, F7, F8, F10, F11, F12 and F14. Files and licences: `web_photos/CREDITS.md`.

**Status: preview only, not built.** Waiting for approval before the Remotion build.

| # | time (s) | mode | spoken | on screen / motion | SFX |
|---|---|---|---|---|---|
| F1 | 0.00–2.02 | title behind head | Not focusing on this ONE THING | Scripts lockup “ONE / THING” stacked in the top zone, behind the cut-out head. ONE lands 1.38 s, THING 1.70 s: ink line drop 4 f → slide from −90 px, blur 16→0 (15 f) + ghost trail → yellow→orange→pink stair-step pixel clusters (~30 f). Setup words “focusing on … this” blur in above. Slow push-in starts. | riser (ends 1.38) → air whoosh → impact on ONE |
| F2 | 2.02–3.70 | chest card | is ruining your videos. | Muted-video glass card zoom-drops onto the chest (16 f, tilt settles). Warm pink edge flash on “ruining” (2 f up, 12 f down). “videos” blooms in as the heavy word (16 f) + yellow→pink dot. | zoom drop-in (ref2_g_drop); dissolve under the flash |
| F3 | 3.72–8.00 | chest row | you're missing clients, better videos and so many opportunities. | Three tiles arrive by comet + glow reveal, each on its spoken word (4.90 / 6.04 / 7.44): comet arcs in 8 f, tile flashes white and develops (scale 0.6→1.06→1). Each carries a gradient “missing” chip. Card row held to 8.3 s. | pop_media ×3 (one per tile), comet whoosh on first |
| F4 | 8.38–9.50 | caption-only | Just because one thing, | No graphics: full three-line lockup. “one” pops in the yellow script pill (13 f, then writes on), “thing” blooms + Scripts pixel clusters + highlight bar wipe (+6–20 f). 8 f punch-in on “thing”, scaled about the face. | none (captions stay silent) |
| F5 | 9.58–11.84 | chest gauge | I've edited more than 200 videos | Pixel-mosaic dissolve → glass gauge pops (12 f). Dial ticks light one by one over 18 f, number rolls up and lands “200+” on the spoken “200” (10.72). | ref_wheel under the roll (low), pop_ui on landing |
| F6 | 11.84–15.20 | → explainer | …a few weeks ago that I discovered this. | Captions carry “wasn't until a few weeks ago”. On “this.” (14.86) a light-beam sweep opens from a ring pivot top-left: cone widens 0°→230° over 20 f, glowing cream edges, 1 f white flash. | whoosh + digital burst + light-reveal shimmer (scene cut) |
| F7 | 15.34–17.00 | EXPLAINER | The importance of sound designing, | Full-screen dark-ink world (light pools, faint grid, rising particles). “Sound Design” product card develops from white (8 f), stars pop 2 f apart, a thick cream light ribbon draws a loop around it (30 f) then flows. Blurred ghost cards “Color” / “Captions” at the sides. Pill caption “sound designing”. | light reveal + soft impact on card open; ref2_g_comet as ribbon draws |
| F8 | 17.24–18.70 | EXPLAINER | it's a whole new world. | Card zooms back and dissolves into a glowing waveform; sound rings ripple outward (20 f) on “world”. Heavy word “world” swings in 3D (rotateY 75°→−18°→−10°, 22 f). | ripple swell (short), impact on “world” |
| F9 | 19.02–20.16 | caption-only | You may not get it now, | Cut back to speaker: zoom-blur (1.12→1, blur 28→0, 9 f) + 1 f white flash at 19.0. Caption-only beat: “now,” in the script pill. | whoosh only (screen change stays clean) |
| F10 | 20.50–22.34 | chest card | but your videos get to a new level. | Audio level-meter glass card pops on the chest at 20.6 (early, so it settles). 16 bars climb on the words and peak at the top with a pink-orange glow exactly on “level” (22.06). “new level” heavy + highlight bar. | ref_riser short build into “level” (no impact), pop_ui when card appears |
| F11 | 22.40–24.44 | chest card | I want to share with you the exact same video | Video card whips in from the right (15 f, skew/blur, overshoot settles +11 f). Cursor glides to the play button and presses it on “video” (24.06): scale 0.93, glow flash, ripple. | whoosh (whip), ref_click on the press |
| F12 | 24.44–26.36 | card held | that helped me master these skills. | Same card held (≥1.2 s): now playing, progress bar fills, waveform tile pulses. “skills” heavy word with highlight bar. | none |
| F13 | 26.40–27.88 | CTA · title + card | Just comment some EFFECTS | Card morphs into the comment box (quest-card morph, 14 f); “effects” types in the field behind a glowing caret. EFFECTS lands behind the head as a Scripts title on 27.12 (removed from the caption to avoid doubling). | riser → whoosh → impact on EFFECTS; ref_typing_b low (0.18) |
| F14 | 27.88–29.20 | END | and I send it to you right now. | Send button pressed → comment box turns into a “Sent to you ✓✓” DM card; paper-plane comet flies off top-right. Short fade to black from 29.2. Trim “Also, you know that.” (29.16–30.34, sounds like an outtake). | pop_ui on send, whoosh_air on the plane |

Mode rhythm: title → card → row → caption-only → gauge → explainer ×2 → caption-only → card → card → CTA. That is a switch every ~1.3–2.5 s, and every graphic holds for at least 1.2 s.


## v8: more editing from the Dec 2026 references
7 new in-between beats (marked NEW / yellow border on the boards), 21 beats in total, all in time order in `tools/sb_v8.json`:

| beat | time (s) | technique | reference |
|---|---|---|---|
| S01 | 0.00–0.26 | light-leak intro, footage settles from blur | V01 opening |
| S04 | 4.58–5.54 | full-screen photo cutaway on “clients”, 3D text lying on the table, “missed” script write-on | V02 cutaways, V03 contract / ACCEPTED |
| S07 | 9.58–10.72 | 3D tilted editing timeline behind the speaker | V04 tilted UI plane |
| S09 | 12.98–13.88 | random-order letter reveal, mixed script + Inter | V03 “your own home inspector” |
| S11 | 14.86–15.34 | ink/brush swipe transition into the explainer (replaces the light-beam sweep) | V01 swipe |
| S15 | 20.50–21.90 | white chart explainer, bars + trend arrow + icons | V01 LOSSES / Expectations |
| S17 | 22.40–24.06 | colour panel slides in behind the speaker, serif italic line | V02 teal panel |

## v9: your circled styles (screenshots in `references_dec2026/circled/`)
| beat | your circled reference | applied as |
|---|---|---|
| S03 | V05 “Tired of getting DENIED” + selection box + 😫 | “is ruining your VIDEOS”, condensed yellow → white word, dashed box with handles, stickers |
| S04 | V03 contract with text lying on the paper | “YOU’RE MISSING” pill + “CLIENTS” lying on the table, “missed” script write-on |
| S05 | V05 Car / Home / Credit card stack | Clients / Better videos / Opportunities glossy cards, “Learn more” links |
| S07 | V04 3D room “EDITED by Claude” | chrome “MORE THAN” + script “200 videos”, footage on the back wall, timeline on the floor |
| S08 | V02 “Money can buy Happiness” | sunburst dial behind the head, serif “200 videos” in a solid box |
| S13 | V03 arc text around a circle window in a scene | “IT’S A WHOLE NEW” arcing over a round window, “WORLD” below |
| S15 | V05 “Let’s rebuild your credit” | white/gold “Let’s level up · your videos”, gold cards flying in |
| S16 | V05 14.0 s glow blocks + cursor | glowing checker blocks + cursor on the cut back |
Fonts inside these styles follow the references (condensed for VIDEOS / MORE THAN, serif italic for “200 videos”); hero titles elsewhere keep your Tempting-style script + Inter pair.

## v10 updates
- **Curved text in your circled V03 “AND WHAT THAT” style** (condensed caps hugging a circle, one colour per word: cream / deep red / cream, soft shadow; the red word has a faint light edge): S08 “I’VE EDITED · MORE · THAN” over the head along the dial, S13 “IT’S · A WHOLE · NEW” over a glass lens window, S18 “THE EXACT · SAME · VIDEO” over the phone, S19 “HELPED ME · MASTER · THESE” over the Skills ellipse.
- **S07, user: “I want the phone mockup not the background”**: the dark ribbed room is gone. Your real footage stays full-screen, and only the 3D mockup (screen with your clip, timeline floor, side panels) floats on the chest; chrome “MORE THAN” sits behind your head.

## v11: style from the references, objects and colours from your video
- **Rule (user):** “I want the style, not the exact elements. The elements should match the subject.” Every circled style keeps its look, but objects and words come from sound design and your script.
- **Text takes the shade of the objects** (user): the curved words are coloured with shades sampled from the shot (`tools/shade.py` → `tools/shades.json`). In the console shot: LED red + fader-cap cream. In your room: door-wood copper + lit-wall cream (the wood is lifted a little so it reads on the dark frame).
- **S15:** gold headphones, microphone, waveform coin and mixer knob replace the reference’s credit cards.
- **S08:** the sunburst behind your head is now a round audio-spectrum visualiser.
- **S05:** the “Learn more” links became “✕ missing” tags.

## v12: curved text with the circle (user: “like the reference screenshot with circle”)
Every curved line now rides the rim of a clear glass circle, like the circled V03 “AND WHAT THAT” lens with the person inside: S08 (your head inside the circle, the audio halo behind it), S13 (lens window into the console scene), S18 (the phone inside the circle), S19 (“Skills” inside the circle; it replaces the outline ellipse). The circle is clear glass (white rim, soft glare), so your face shows through it untouched.

## v13: liquid glass (user’s screenshot `references_dec2026/circled/circled_liquid_glass.jpg`)
Apple-style liquid glass: backdrop blur 22 px + saturate 1.9 + brighten 1.18, a white 30 % → 10 % gradient body, a bright 1.5 px rim, inner edge glints and a soft drop shadow (CSS class `.lg` in `tools/gen13.py`).
- **S10** “…that I discovered this”: a new liquid-glass music player, “Sound design · the thing I discovered” (subject-matched version of the screenshot’s player).
- **S20**: the comment bar → liquid glass.
- **S21**: the message card → liquid glass.

## v14: Figma AI assets (user: “the assets are not looking good, download them or make them in Figma AI”)
Four 3D gold objects generated with Figma AI (gpt-image-2.5-flare) in the Figma file “Sound design reel – AI assets”: headphones, studio microphone, waveform coin, mixer knob. White backdrops removed (edge-connected + large enclosed white areas → transparent, 1 px feather). Cut-outs in `figma_ai_assets/` (PNG with alpha). Used on S15 in place of the hand-drawn SVG objects, arranged like the reference’s two credit cards (user: “arrange them like those ATM cards”): big headphones bleeding off the top-left corner, big microphone bleeding off the bottom-right, both tilted; coin and knob kept as spare assets.

## v15: the NEW liquid glass (`references_dec2026/circled/circled_liquid_glass_new.jpg`, “Liquid Glass in 15 seconds”)
A thick clear slab instead of frosted glass. Built in `tools/gen15.py` (class `.lg2`):
- the content behind is re-drawn inside the card enlarged ×1.14 (1 px blur, +35 % saturation);
- a 16 px rim band is enlarged ×1.38, so the edges bend harder, like real thick glass;
- bevel highlights (inset top/bottom glints), a diagonal specular sheen and a soft drop shadow.

Used on S10 (player), S20 (comment bar), S21 (message card), replacing the v13 frosted glass.

**S15 is LOCKED** (user: “the level up board was perfect, don’t disrupt it”). It stays the v14 version: Figma AI gold headphones bleeding off the top-left corner and the microphone off the bottom-right, on the plain cream background, “Let’s level up · your videos”. The glass-card experiment is reverted; new glass is used only on S10, S20 and S21.

## v16: F6 (S10, “…that I discovered this.”) = the gold-card board
User: “I want this for the sound design boards F6” (the v9 cream board with two gold “SFX · 0200” cards). The same board, words changed to F6’s: “that I discovered / this. / [sound design]”. Source: `tools/V16_V7_F6.html`. The liquid-glass player that was on this beat is off the board; it can go on another beat if wanted. S15 (Figma AI objects) stays locked.

## v16: F6 (S10, “…that I discovered this.”) = the gold-card board with real assets
User: “I want this for the sound design boards F6”, then “the assets 😭” (the flat drawn cards looked bad). So F6 uses the cream gold-card board layout with **two Figma AI stylised gold cards** (smooth glossy gold, clean app-icon 3D look; user: “not this much realistic”, so the photo-real brushed-metal version was dropped). Words: “that I discovered / this. / [sound design]”. Card cut-outs: `figma_ai_assets/gold_card3_stylised.png`, `gold_card4_stylised.png` (in use); `gold_card1.png`, `gold_card2.png` (realistic, not used). Source: `tools/V18_V7_F6.html`. The liquid-glass player is off this beat (it can go elsewhere). S15 stays locked.

## v17: S09 “…until a few weeks ago”, made interesting
The random-letter version is replaced by a time-rewind beat (`tools/gen19.py`):
- script + Inter lockup “a few weeks / AGO · REWIND” behind the head;
- a November 2026 calendar in the new liquid glass, laid out with the real weekdays: today (26) glows, a dashed arrow sweeps back to a hand-circled 5th (exactly 3 weeks earlier) and a “3 weeks ago” tag pops;
- tear-off day pages (25 → 22) peel off and fly out beside the head with motion blur.
SFX: reversed whoosh (tape rewind) + paper flicks.

## v18: liquid glass v3 (user: “not looking like the glass I sent”)
`tools/lg3.py` replaces the v15 magnify-only glass on every glass panel (S09 calendar, S20 comment bar, S21 message card):
- **Edge refraction:** an SVG `feDisplacementMap` driven by a map computed from each panel’s rounded-rect shape. Inside an 80 px rim band, pixels are sampled up to ~130 px outside the panel, so the surroundings bend in around the edge like a thick lens. The middle is enlarged ~13 %.
- **Chromatic fringe:** R/G/B are displaced at 0.91 / 1.0 / 1.09 × strength.
- **Rim light:** bright 2.5 px top highlight, softer side and bottom rims, a 3 px faint inner band, a top sheen, a soft drop shadow, and no dark tint.

The build uses the same map on the live footage. Reference vs ours: `storyboard_v18_liquid_glass_v3/compare_reference_vs_ours.jpg`.

## v19: S06 “Just because one thing,” in the circled V02 “Money can buy Happiness” look
`tools/gen21.py`: a see-through band from the left edge **behind** the head (door-wood colour sampled from the room). Small “Just because” sits above it; big white serif “one thing” sits in it, sized from the measured head edge (x ≈ 300 px at band height) so only the last letter tucks behind the head, like “Happines”. A dial of ticks rings the head; a small “sound design” line runs under the band. **Reverted** (user: “remove visuals for just because this one thing and preserve the previous one”): S06 keeps its previous ghost “ONE THING” + “just because” pill visuals. The band design is kept in `tools/gen21.py` (frame `V21_V7_F4`) for use on another beat if wanted.

## v20: F4 (S06) “Just because one thing,” in the circled V05 “DENIED” style
User: “Add this for F4”. Small “Just because one” + huge condensed “THING” (yellow → white fill) in a dashed selection box with corner handles, ☝️ and 🤯 stickers either side (`tools/gen22.py`). Replaces the ghost-word visuals on this beat. Same lockup family as S03 “VIDEOS”.

## v21: F5 (S08) “I’ve edited more than 200 videos” = the circled V05 14 s look
User: “Use this for F5”. A full-frame colour wash (palette yellow; `mix-blend-mode: color` + a screen glow from the left), big glowing checker blocks on the left edge, a cursor drifting in, and the caption “I’ve edited more than / 200 videos.” (`tools/gen23.py`). The curved-text circle, audio halo and serif box are gone from this beat.

## v22: three circled references (`references_dec2026/circled/circled_v22_1-3.jpg`), built in `tools/gen24.py`
1. **S12 “The importance of sound designing” → “This one tip / Will change your / Life” style.** User: “with the room background”, so it is built on the real footage (frame `V25_V7_F7`). A yellow pill “The importance of”, a light “sound” line, bubbles, and a huge “design” behind the head via the speaker cut-out; the hair overlaps the word’s bottom edge. The studio-backdrop version (`V24_V7_F7`) is kept as an alternative.
2. **All glass panels → “Trial edit” glowing glass card** (S09 calendar, S20 comment bar, S21 message card): dark frosted body (blur 20, 58–78 % dark), gold hairline border, yellow glow halo (50 / 130 px), a handle bar and ×, a dark button beside a bright one.
3. **Big words → red “Make better Scripts” effect** (S03 VIDEOS, S06 THING, S07 MORE THAN, S10 this., S12 design, S13 WORLD, S16 NEW LEVEL): a horizontal motion-blur trail (two offset drop-shadows), stair-step pixel clusters at 4 anchors around the word’s real box, and outline squares at its sides. Added in-page by JS from each word’s measured box. **S15 (“level up”) stays locked and untouched.**

## v23: no colour mixtures inside text (user rule: “Not mixture of colour for text”)
Every word is one solid colour. Script / title words (One thing, Effects, CLIENTS, Skills, design, VIDEOS, THING) are solid yellow `#FFD000`; heavy caption words are solid white; chrome MORE THAN is solid light grey `#EDEDED`; the WORLD letters are console cream `#E0DDD3` and the NEW LEVEL letters cream. Gradients stay only on backgrounds, pills, cards and glows, never on letters. Tools: `tools/solidify.py` (inline gradient text → first stop colour) and `tools/gradblend_solid.py` (.ttl / .heavy solid). The curved text keeps one colour per word (cream / copper), as in your “AND WHAT THAT” reference. S15 is untouched (locked).

**S01 (intro, “Not…”)** now uses the F5 look (user: “this like F5”): yellow colour wash over the whole shot, glowing blocks on the left edge, cursor, caption “Not”. Replaces the light-leak intro (`tools/gen26.py`).

**S07 (“I’ve edited more than…”)** now uses the F1 look (user: “this like F1”): script “I’ve edited” + Inter caps “MORE THAN” behind the head on a clean shot. Replaces the 3D mockup (`tools/gen27.py`).

**F1 (S02) and F17 (S07)** now use the F4 look (user: “F1 and F17 like F4”): huge condensed solid-yellow word in a measured dashed selection box with stickers and the Scripts trail. S02 “Not focusing on this · ONE THING” 🙈 🎯; S07 “I’ve · EDITED · more than…” ✂️ 🎬 (`tools/gen28.py`).

**Emoji stickers removed** (user): the 8 stickers on S02, S03, S06 and S07 are gone; the words, selection boxes and Scripts effects stay. No emoji stickers on these lockups from now on.

**S10 reverted** (user: “previous was better”): the cream gold-card board is back to its clean version, with no Scripts trail or pixels on “this.”. Rule: keep the Scripts effect off the clean cream boards (S10, S15).

## v24: Trial-edit glass, 20 beats
- **Ink-swipe transition removed** (user: “remove this”). The reel now has 20 beats (S01–S20); the explainer is entered by a straight cut.
- **Glass matched to the circled “Trial edit” card** (`tools/gen29.py`, class `.tg2`): a soft yellow light behind each card that the frosted glass picks up (radial glow, blur 40), a dark tinted frosted body (backdrop blur 26, saturate 1.7), a thin light border and top highlight, and a handle + ×. Layout: centred app icon, small yellow tag, centred title, inner rounded row (icon, two lines, tag), and a dark pill + bright glowing pill. Used on the message card (now S20), the comment card (now S19) and the calendar (S09).

**“It’s a whole new world.”** now uses the F6 cream gold-card board (user: “this should look like F6”): “it’s a whole new / world. / [of sound]” with the two stylised gold cards. The mixing-desk circle and curved text are removed from this beat.

**Glass v4** (user: “it should look like that exactly”), `tools/gen30.py`, class `.tg3`: copies the Trial-edit card. See-through body lit with the accent, an even yellow neon glow all around the border, handle + ×, dark icon tile + small tag, softly glowing title, a row with a glowing-outlined icon tile and tag, slim buttons (dark + solid glowing). Yellow is used; a lime version for comparison is in `storyboard_v24_trial_glass/glass_reference_vs_yellow_vs_lime.jpg`.

**Glass rim** (user: “the glow at border is not everywhere and it should be yellow”): an even yellow neon border all the way round (2 px yellow line, 8/24/50 px outer glow, 10/26 px inner glow); the bottom-only emphasis is removed.

**Glass rim, fixed for every side** (user: “not everywhere”): the glow faded where the card sat over bright areas (face, wall). The rim is now a 3 px solid yellow line with a thin dark keyline outside, a bright inner keyline, a strong inner glow (14 / 34 px) and an outer glow (10 / 26 / 54 px), so it reads evenly on all four sides over any background.

**S15–S18 improved** (`tools/gen31.py`): S15 lockup “new level / YOUR VIDEOS GET TO A” + glass level-up card (progress to 100%); S16 solid yellow panel with Inter caps + script; S17 phone mockup in a glowing glass circle with curved text; S18 “Skills” in a glowing glass circle with skill chips (Risers, Foley, Whooshes, Mixing). Repeated captions and the glow-block/cursor repeat were removed.

**Curved text on S17/S18** (user): solid yellow #FFD000 for every word, matching the other text (the room-colour cream/copper is dropped).

**S15 and S19 titles** (user: “like this in the circled fonts”): the DENIED lettering (light Inter Display setup + huge condensed Antonio solid-yellow word in a selection box), placed above the head: “your videos get to a / NEW LEVEL” and “Just comment some / EFFECTS” (`tools/gen32.py`).

**S18**: “SKILLS” in the DENIED style (condensed solid-yellow word + dashed selection rectangle with yellow handles) inside the glass circle (user request).

**S15 and S19**: titles keep only the DENIED fonts (light setup + condensed solid-yellow word), with no selection box and no trail or pixels (user). **S18** keeps the box and effect.

**S18**: “SKILLS” now sits under the glass circle (glass on top with a 3 px blur, the rim glow above it), so the word shows through the glass.

**S18**: the word sits under the glass, and its effect (selection rectangle, handles, pixel clusters) sits on top of the glass (user).

**S18 final**: “SKILLS” sits on top of the glass circle, fully sharp, with its rectangle and pixels on top (user chose “word on top, sharp”).

**S18**: “SKILLS” resized (160 px) so the word, its rectangle and its pixels stay inside the glass circle (user: “should not cross the line”).

**S11**: the Scripts trail, pixels and pill are now the theme yellow. **S12**: the bank cards are replaced by Figma AI stylised gold assets that match “a whole new world”: a globe ringed with sound waves and a speaker sending out waves (`figma_ai_assets/gold_globe.png`, `gold_speaker.png`).

**S16**: yellow panel removed; title in the DENIED fonts above the head (“I want to share with you / THE EXACT SAME”), fonts only.

**S12 assets** (user: “looking very cheap”, then “no cards”, then “reduce the realism”): semi-stylised satin-gold globe with sound-wave rings + studio speaker (Figma AI), big and bleeding off the corners like the level-up board (`figma_ai_assets/gold_globe2_satin.png`, `gold_speaker2_satin.png`).

**S12 stays on the satin-gold globe + speaker**: a flat 2D version was tried and rejected (user: “the previous ones were better”).

## Update: S03 / S06
- Removed the Scripts text effect (motion trail + pixel clusters) and the dashed selection box with its corner handles.
- “VIDEOS” and “THING” now use a colour blend, following the “Tired of getting DENIED” reference: solid yellow on the left fades into warm white on the right.

## Update: colour blend on all big words
- Every big word on the footage beats now blends from yellow (left) to warm white (right), like the DENIED reference: S02, S03, S04, S05, S06, S07, S08, S09, S11, S15, S16, S18, S19, S20.
- The cream boards (S10, S12, S14) are unchanged.
- tools/blend40.py measures each word in the page so the blend spans the word itself, not the whole layout box.

## Update: S09
- The title now uses the DENIED fonts: a small light “until a few”, a big condensed “WEEKS” in the yellow-to-white blend, and a small “ago” under it.
- The title sits above the colour grade so it stays crisp.
- The calendar and the tear-off pages are unchanged.
- S09 layout: “until a few” sits top left and “ago” bottom right of WEEKS. The “25” page moved to the left wall so it no longer covers “ago”.

## Build v1 (render/sound_design_v1.mp4, 1080×1920, 30 fps, 30.57 s)
- **Source:** the approved storyboard pages, animated directly. Each element pops in on its spoken word (`tools/render_layers.js`). Big words (≥120 px) slam in on their own word. Selection boxes and pixel bits draw on just after the word lands. Glass cards arrive together with their glow.
- **Speaker cut-out:** done for every frame with U²-Net (`tools/cut_video.py`), so text behind the head stays behind it the whole time.
- **Compositing:** footage → layer under the speaker → speaker cut-out → layer over the speaker (`tools/composite.py`). Beat times are in `tools/timeline.json`.
- **Sound:** 45 SFX cues from the house library, each landed on its animation (`tools/mix.py`). Voice at 0.88, limiter at 0.85, no clipping.
- v2: on the cream boards (S10, S12, S14) the objects emerge from their own corners. Each fades in from about 150 px outside the corner, eases into place over 0.7 s, then slowly tilts about 1.5° for the rest of the beat.
- v3: all text uses the slide-up from the “Money can buy Happiness” reference. Letters rise from a hidden line about 1 frame apart, each taking 330 ms with an expo ease-out, and each word starts on its spoken word. The yellow-to-white blend is carried across the split letters. Cards, pills, chips and the curved text keep their own animations.
- v3 sound: every effect is now cut from the user's reference video (see `sfx_from_reference/`), 74 cues placed by `tools/mix3.py`. Text-writing sounds play on the slide-ups; risers and impacts land on the big words; whooshes and swishes cover the cuts; pops and clicks go on cards, chips and boxes; typing goes under “effects”; the outro hit plays at the end. Peak 0.81, no clipping.
- v4, slower animation: letters rise over 620 ms (was 330 ms), up to 60 ms apart (was 33 ms). Cards and boxes pop over 620 ms (was 340 ms). Cream-board objects emerge over 1.2 s (was 0.7 s). Each word is started early enough to finish before its beat cuts.
- v4, cleaner sound (`sfx_from_reference_v2/`, `tools/mix4.py`, 48 cues instead of 74):
  - The reference effects were re-cut with a stronger music mask, tonal content removed and a 30 dB gate.
  - The reference "riser" and "pop" turned out to be notes of the backing music, so the riser and pop now come from the user's own library (`lib_riser`, `lib_pop`).
  - Text-writing sounds now play only on the main title lines.
- v5 sound (`tools/mix5.py`, 66 cues): every asset entrance gets riser → whoosh → impact. The riser builds into the settle, the whoosh peaks 0.18 s into the motion, and the impact lands at +0.43 s when the asset settles. This covers the cards (S05), calendar and pages (S09), cream-board objects (S10, S12, S14), paper tags (S13), level-up card (S15), phone (S17), glass circle and chips (S18), comment card (S19) and message card (S20). Where an asset lands next to a big word, the two share one combo. The separate word hits on the cream boards were removed.
- v6: background music added. `music/sound_design_bed_100bpm.wav` is an original track synthesised by `tools/make_music.py` (100 BPM, A minor, Am–F–C–G): a pad-only intro bar, the groove from bar 2, a breakdown at 15.34 s and a fade at the end. It sits about 15 dB under the voice and dips further while the voice speaks (sidechain).
- v7, S01/S08 colour-wash animation: the yellow wash floods in over 260 ms with a brightness flash. The five glow blocks slide in from the left edge one by one (55 ms apart), flicker for 10 frames, then breathe slowly. The cursor drifts up from the lower right, clicks (scales to 0.78) and sends out a yellow ripple ring. The caption slides up. S01 runs the same sequence compressed into its 0.26 s.
