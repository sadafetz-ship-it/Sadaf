# Motion & Design Study: 5 reel references (Before/After edits)

Five uploads, five clips. Each upload is a Before/After showcase; only the **After** edit was cut out and studied (reels 1 and 5: the right-hand phone card; reel 2: the middle band; reel 4: the "AFTER" monitor panel; reel 3: full frame). Platform UI, handles, the "Raw" send bar and the outro cards are ignored.

| What | Where |
|---|---|
| The five After clips (540p, for committing) | `clips/` |
| Every frame on numbered contact sheets | `frame_by_frame/<clip>/sheet_NNN.jpg` |
| 6 fps overview sheets | `review_sheets_6fps/` |
| Timestamped beat-by-beat notes | `per_clip_breakdown.md` |
| This synthesis | `STUDY.md` |

### Clip index

| Clip | Source | Content | Style family |
|---|---|---|---|
| V01 | VID_20261201_060224 | Trading talking head, "Overtrading is one of the fastest ways to blow an account" | Neon cinematic (violet), UI inserts |
| V02 | VID_20261201_060506 | 16:9 long-form talking head, "Money can buy happiness" | Warm premium room, teal accent, serif hero |
| V03 | VID_20261201_060512 | Real-estate talking head, "home inspection vs appraisal" | Kinetic varsity type + cinematic inserts |
| V04 | VID_20261201_060540 | 16:9 talking head inside a dark 3D UI showcase, "Customers don't want…" | Dark product-UI canvas |
| V05 | VID_20261201_060843 | Credit-repair talking head, "Tired of getting denied?" | Acid-lime neon, glass cards, mock-ups |

---

## 1. Design principles

### 1.1 Core recipe (shared by all five)
1. **One base world + one loud accent.** Violet (V01), teal (V02), crimson + cream (V03), silver on charcoal (V04), acid lime (V05). The accent marks the hero word, pills and particles only; supporting text stays white.
2. **Two-tier type.** A small light setup line ("fastest way to blow an", "Tired of getting", "Money can buy") over a huge hero word ("ACCOUNT", "DENIED", "Happiness"); size ratio about **1 : 4–6**. Seen in all five.
3. **A third voice** for emotion: bold italic serif (V02 "Happiness", "things"; V04 "They don't actually / They want solutions") or handwritten (V03 "to check the", "ACCEPTED").
4. **Depth by cut-out.** The hero sits **behind the speaker's head** in the top third (V01 "OVERTRADING", V03 "WHAT", V04 "CUSTOMERS", V05 "HELP"), or a coloured panel/band sits behind the speaker (V02 teal panel and band, V01 red chart, V05 lime wash).
5. **Lists and nouns become objects.** List items → UI (V01 avatar tray, V05 Car/Home/Credit card stack, V03 floating paper labels "Structure/Plumbing/Electrical system"); concrete nouns → real imagery (V02 car/house/boat b-roll, V05 phone with credit-score gauge, V03 contract on a desk).
6. **Glow + particles as the finish**: pixel squares (V01, V03, V05), light streaks and comet arcs (V01, V05), ripple rings (V01, V05).

### 1.2 Palettes (hex approximate)
| Clip | Base | Accent | Where the accent goes |
|---|---|---|---|
| V01 | violet-graded dark room, deep violet → black void | #8b3dff → #c9a6ff gradient | hero letters, pills, chips, rings |
| V02 | warm dark room | teal #0f8a96 + cyan glow | background panel, band, serif keyword |
| V03 | red brick, warm | crimson #c0303c, cream #f3ead8, cyan for "cooling" | alternating letter fills, stamps |
| V04 | charcoal #141414, silver ribs | white/silver chrome | hero, italic serif lines |
| V05 | olive plant wall | lime #c8f000; red #e3263a = danger; gold #f0b429 = money | hero, pills, rings, wash |

**Colour rules.** (a) Colour = meaning: red for bankruptcy/credit damage (V05), orange-red "HEATING" vs cyan "COOLING" (V03). (b) A full-frame wash of the accent marks a section switch (V01 violet/white flash, V05 lime wash). (c) Only one accent family is on screen at a time.

### 1.3 Typography roles
| Role | Look-alike | Size (of frame height) | Seen in |
|---|---|---|---|
| Hero (shout) | ultra-condensed Anton/Druk, often white→accent gradient | 15–30 % | V01, V03, V04, V05 |
| Hero (friendly) | rounded heavy geometric (Poppins/Gilroy Black) | 8–12 % | V01 "realize/accept", V05 "credit/rebuild/Don't" |
| Emotion | bold italic serif (Playfair-like) or handwritten | 6–10 % | V02, V03, V04 |
| Setup / running caption | light sans, white | 2–3 % | all |
| Tag | small text inside an accent pill/highlighter bar | 2 % | V01, V05 |

### 1.4 Placement zones
- **Top third behind the head**: shout hero (V01, V03, V04, V05).
- **Chest height, centre**: setup lines, running captions, friendly heroes (all).
- **Beside the head / shoulders**: props, emoji, chips, photo stickers (V02, V03, V05).
- **Full frame**: cinematic inserts, white/void graphic canvases, phone mock-ups (V01, V03, V05).
- **The face is never covered** — even the stacked cards in V05 darken and blur the speaker rather than cover the face with text.

---

## 2. Animation logic library

### 2.1 Text entrances
| Name | Recipe | Seen in |
|---|---|---|
| Per-letter stretch-rise | glyphs L→R, each scales y 0→100 % from the baseline over ~3 f, **1.5 f stagger** (11 letters in 16 f) | V01 "OVERTRADING", "ACCOUNT"; V04 "CUSTOMERS" |
| Ghost-to-solid | hero appears grey at ~40 % for 1 f, reaches full accent in 3 f | V05 "DENIED"; V01 "ONE" |
| Word-by-word fade-up | each setup word on its spoken word, ~5 f apart | all five |
| Masked slide | words slide in from the left inside a clipping mask, 6–8 f | V02 "Money can buy / Happiness" |
| Letter-spacing settle | wide tracking → tight over ~10 f | V01 "trades" |
| Highlighter-bar tag | an accent bar wipes L→R under the hero, tag text types on it | V01 "they're doing it"; V05 "I'm here to help you fix it" |
| Text on a path | words follow an arc around an object | V03 "AND WHAT THAT"; V05 "When was the last time…" |
| Scramble / stamp | glyphs cycle, then stamp with grain | V03 |

### 2.2 Object / UI entrances
| Name | Recipe | Seen in |
|---|---|---|
| Pop with overshoot | scale 70→105→100 % in 6–7 f | V05 cards (7 f), V03 photo stickers, V01 chips |
| Staggered cascade | identical items 3 f apart | V01 avatar tray, V04 orbit chips |
| Draw-on ring / box | stroke trim 0→100 % in 3–8 f | V05 selection box (3 f), face ring (~8 f) |
| Pixel-block build | accent squares scale up then dissolve into the object, ~6 f | V05 "DENIED", message card; V02 band edge |
| Odometer | a value counts toward its final figure | V01 -927 → -109 USD |
| Shape morph | the speaker shrinks into a rounded card (scene-recap) | V01, V05 |
| Cursor click | a hand/arrow cursor clicks a chip/button, which reacts | V01, V05 |

### 2.3 Idle motion
Gentle sway on props and chips (±4–6 px, V05), slow parallax drift on cards (V05 gold cards), rotating/ripple rings (V01, V05), a slow camera drift on cinematic inserts (V03). Nothing is ever fully static for more than ~1 s.

### 2.4 Exits and transitions
| Name | Length | Seen in |
|---|---|---|
| Zoom/defocus entry or switch | 2–8 f | V01 (2 f), V02 (8 f), V03 (3–4 f) |
| Accent wash / white overexposure flash | 1–5 f | V01, V05 |
| Pixel/halftone disintegrate | ~6 f | V03 "WHAT", V01 |
| Camera push into a UI canvas and back | ~8 f each | V04 |
| Hard cut close ↔ wide | 0 f | V02 |
| Flying 3D props as a wipe | ~1 s | V01 dollar bills |

### 2.5 Easing and speed
Entrances are fast-out/slow-in (ease-out), 3–8 f; overshoot on objects only, never on text; holds are long enough to read (≥ 0.8 s for a hero). Long-form V02 is calmer: one graphic beat every 2–3 s with clean shots between — the right tempo for a YouTube talking head.

---

## 3. Placement and timing relative to the script

### 3.1 Setup → hero → tag
| Setup | Hero | Tag | Clip |
|---|---|---|---|
| fastest way to blow an | ACCOUNT | — | V01 |
| most traders don't even | realize | they're doing it | V01 |
| Tired of getting | DENIED | (selection box) | V05 |
| can crush your | credit | (warning props) | V05 |
| — | HELP | I'm here to help you fix it | V05 |
| Money can buy | Happiness | I'm gonna stand by that | V02 |
| are the worst at buying | Happiness | — | V02 (same spot as the first = contrast pair) |

### 3.2 Sync rules
- The hero lands **on the frame it is spoken** (V05 "DENIED" full at f13, within 2 f of the word); setup words appear one per spoken word.
- **One hero per sentence**; the next sentence replaces the last.
- **Lists build per spoken item** (V01 tray, V03 labels, V05 cards).
- **Repeated ideas reuse the same position** (V02 "Happiness" ×2).

### 3.3 Beat structure
- Shorts (V01, V03, V05): a visible change every 0.3–0.7 s; mode switch every 1.5–3 s; modes alternate caption → hero behind head → UI insert → full-frame graphic.
- Long-form (V02): a graphic beat every 2–3 s, close/wide alternation every 3–6 s, b-roll on concrete nouns.

---

## 4. Quick spec sheet (to reproduce on a 1920×1080 long-form edit)
- **Hero behind the head**: ultra-condensed, 300–470 px, white→accent gradient, top third; speaker cut out in front; split the word around the head if the head would hide middle letters.
- **Hero entrance**: per-letter stretch-rise, 1.5 f stagger, ~3 f per glyph, ease-out; or ghost-to-solid in 3 f.
- **Setup line**: 40–48 px light/semibold sans, word per spoken word, 5 f fade-up.
- **Tag**: accent highlighter bar wipes L→R in 6 f, text types on it.
- **Graphic cut-in**: zoom/defocus entry — blur 12→0 px, scale 106→100 %, 5 f.
- **Objects**: pop 70→105→100 % in 7 f; cascades 3 f apart; idle sway ±4 px.
- **Tempo for long-form**: one graphic beat every 2–3 s, clean shots between, no flashes or light-leak transitions (per the client's brief).
