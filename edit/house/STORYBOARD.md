# Storyboard v5: photos added (waiting for approval)

Six AI-generated golden-hour photos (`edit/house/photos/`) placed in side zones or inside the full-screen scenes, never over the face; captions stay in the lower third.
Every photo sits in a gold-edged glass frame (radius 28, warm glow) with a slow zoom inside (scale 1.00 → 1.08) and enters at the slower house pace.

| # | Time | Words | Photo | Where | Motion |
|---|---|---|---|---|---|
| 1 | 0.8–2.0 s | buying a new **home** | 01 dream house | right zone (HOME builds on the left) | drop-in on "buying" (f24) with light-sweep reveal; holds ~1.2 s; shrinks and **morphs into the "10 yrs" gauge** on "10" (f58) |
| 2 | 2.0–2.6 s | in the next 10 years? | (gauge) | right zone | unchanged |
| 3 | 3.2–4.4 s | If you're in your **late twenties** | 03 couple moving in | left zone | whip-in from the left on "late" (f97); blur-out before the cut (f128) |
| 4 | 4.9–5.9 s | plan your **finances** | 04 savings jar | explainer A: tilted photo card on the left | glow reveal (develops from white) on "plan" (f152); exits with the bar and card at f177 |
| 5 | 5.9–7.1 s | over the next 10 years | (timeline) | – | unchanged |
| 6 | 7.9–9.4 s | buy a **home** before… thirties | 02 keys in hand | left: Homeowner card grows to 560×420 with the photo across its top | card whips in as now; photo fades in on "home" (f242); gold 3D key still drops in on the right |
| 7 | 9.7–12.2 s | STEP BY STEP · calendar → Get started | – | – | unchanged |
| 8 | 12.8–15.3 s | biggest financial **goals** | 06 starter home | explainer B: photo fills the top of the "Buy a home" card, small house badge on its corner | glow reveal on "home" (f383); ribbon loop as now |
| 9 | 15.7–17.2 s | but as you're likely aware | – | captions only | unchanged |
| 10 | 17.2–18.7 s | it's gotten pretty **pricey** | 05 for-sale sign | right zone, replaces the floating "$$$" | drop-in on "it's" (f516); "$$$" drops onto the blank sign panel one glyph at a time (rising pitch); sign pulses + ember edge flash on "pricey" (f538) |

Sound: soft drop (#1, #10), whoosh slide (#3), glow-reveal sound (#4, #8), soft pop (#6). The big riser → whoosh → impact hits are unchanged; no file plays more than 8 times.
Unchanged: warm gradient background, captions, HOME and STEP BY STEP titles, timings and pace.

---

# House video: storyboard v3 (waiting for approval, not built)

## v3.1: F8 is now a sequence: calendar → click on 23 → "Your home plan" card opens out of it (left zone)

## v3 changes: 16:9 frame, captions in the lower third, nothing on the face
- **Canvas:** 1920×1080 (16:9). This is the full source frame, with no crop and no upscale.
- **Captions** sit in the **lower third**. Each caption block ends 64 px above the bottom edge and never starts above y = 720.
  - L1 (setup line): 46 px.
  - Pill (script): 76 px.
  - Heavy word: up to 118 px.
- **Face zone is kept clear.** Across all shots the face sits at x 690–1165, y 60–540 (measured with the cut-out mask). Every graphic goes into one of two side zones:

| Side | Area | What goes there |
|---|---|---|
| Left | x 60–620, y 150–620 | HOME (Scripts style, now fully readable), Homeowner card |
| Right | x 1240–1860, y 110–620 | gauge, PLAN, key + orbit, player card, $$$ |

- **Explainer scenes** (#4, #5, #9) are full-frame, so they are laid out across the whole 16:9 frame.
- The behind-head name layout is dropped for this video. HOME and PLAN sit beside the speaker, the way "Scripts" sits in clear space in the reference.
- The v3 frames are in `preview_v3/`, with all of them on one sheet in `preview_v3/board_v3.jpg`. The 9:16 v1 and v2 frames are kept for reference.


## v2 changes (from your feedback on v1)
1. **HOME and PLAN use the "Make better Scripts" style.** Each sits behind the head and is built like this:
   - **Word:** a flat solid accent (`#FFB21A`) in tight bold, with no gradient and no glow.
   - **Setup words:** two small cream words sit above the left and right ends ("buying a … new" / "your … 10-year"), plus a small outline square on the left.
   - **Pixels:** chunky stair-step clusters in the same hue sit at the lower-left and upper-right.
   - **Entry:** the word arrives with a motion-blur ghost that trails it, then clears.
   - The old pill tags ("THE GOAL" / "STEP BY STEP") are removed.
2. **Bold words now glow much less, like "Nexus." and "$10,000 per month".**
   - The fill fades from white to pale gold.
   - The glow is a single soft 8 px shadow, and the dot after the word is amber.
   - On "twenties", "10 years" and "pricey", a **glowing highlight bar** (umber → ember → amber) sits behind the lower half of the word.
3. **New motion graphics from your reference grid** (4 clips, studied at 6 fps):

| Reference | What it does | Used at |
|---|---|---|
| Rc "Performance 48°" | A glass gauge widget appears out of a pixel-mosaic dissolve, its dial ticks fill in, and the number rolls up | #2 "10 yrs" gauge (replaces the tile deck) |
| Rc product cards | Cards have a light top and a dark bottom with an italic bold title, a subtitle and stars. A glowing light ribbon loops around the card, and the cards swap in turn. | #9 "Buy a home" goal card (replaces the list board) |
| Rb music player | A player card uses the speaker as album art and the steps as tracks; the play button gets pressed | #8 "The 10-Year Plan" player, play pressed on "started" |
| Ra "Consistency is the Key" | A glowing 3D gold key, and a thin orbit circle with a dot travelling along it | #6 next to the Homeowner card |
| Ra "Multibillion dollar / $$$" | The heavy word swings in with a 3D tilt, over a big pale "$$$" in condensed type with thin V lines | #11 "pricey" (replaces the chart) |
| Rb light-beam sweep | A cone of light pivots from a small ring and wipes to the next scene | cut into each explainer (#4, #9) |
| Rc light ribbon | A glowing neon line curves through the background | behind the explainer scenes (#4, #9) |
| Rb small header | Small header words blur in one at a time | caption L1 type-on |

The v2 frames are in `preview_v2/`, and `preview_v2/board_v2.jpg` shows them all on one sheet. The v1 frames are kept in `preview_v1/`.


**Output:** 1080×1920 vertical, 30 fps, 18.7 s (560 f). The source is 16:9, so each shot is a 608×1080 crop that follows the speaker's head (centre x ≈ 870–1090 px), scaled up 1.78×.
**Previews:** `preview_v1/frame_01–11.jpg`, plus everything on one sheet in `preview_v1/board_v1.jpg`.

## Accent: the circled "Golden Hour" (from reference V01c, 4.5–5.9 s)
Measured frame by frame (30 fps):

| f | What happens |
|---|---|
| 0 | 1-frame **white flash** cut. Frames 1–2 are overexposed, then fade to normal. |
| 1 | The **"Golden" script** sits in a glowing pill. The pill is an orange→yellow gradient and the script is dark ink. It appears at once. |
| 1–12 | **"Hour"** types on letter by letter, about 3–4 f per letter (H → Ho → Hou → Hour). Font is a heavy rounded sans. The fill is a gradient from white-yellow at the top to orange at the bottom, with a strong orange glow. |
| 1–17 | **Stair-step pixel clusters** around the word: orange (#EB8858) on the left, yellow (#FFC000) on the right, each with a glow. They jitter and blink out one by one by about f17. |
| 17+ | The lockup holds on the chest with a soft glow. |

The reference's swatch chips gave the palette directly: **#EB8858 · #EDBF1E · #FFC000**.

### How it maps onto this edit
This **Golden Hour palette replaces the default purple set** for this video:

| Token | Hex | Use |
|---|---|---|
| Ink | `#160C06` | Explainer worlds, card bodies, script text on pills |
| Umber | `#6B3410` | Gradient starts, empty tracks |
| Ember | `#EB8858` | Left pixel clusters, dot after heavy words, edge flash |
| Gold | `#EDBF1E` | Secondary glow, chips |
| Amber | `#FFC000` | Main accent: glows, lines, nodes, right pixel clusters |
| Cream | `#FFF4DE` | All main text |

How each element uses it:
- **Caption line 2 (script):** the reference pill exactly. Allura in ink on a glowing amber→orange pill.
- **Caption line 3 (heavy) and behind-head names:** Golden Hour fill + glow.
  - Fill: `#FFFBE6 → #FFE27A → #FFC000 → #EB8858`, top to bottom.
  - Glow: cream, amber, ember and orange drop-shadows.
- **Scripts pixel reveal on heavy words:** recoloured to ember on the left and amber/gold on the right, as in the reference.
- **Grade:** a light warm soft-light pass plus a vignette, so the cool room picks up some golden hour light. The blue hoodie works as the complementary colour.

## Beat table
The caption lockup is: L1 = Inter Display Light 58 px (the current word types on in amber), L2 = script pill, L3 = heavy word with Golden Hour glow and an ember dot.

| # | Time (s) | Spoken words | Mode | Caption (L1 / pill / heavy) | On screen | Triggers (frame @30) | Preview |
|---|---|---|---|---|---|---|---|
| 1 | 0.00–1.62 | Are you thinking about buying a new home | **Name behind head** | Are you thinking about / *buying a new* / — | **HOME** behind the head (Golden Hour, line drop → bloom → pixels). Pill tag "THE GOAL" with a cursor. Zoom-blur entry. | HOME lands on "home" f41 · pill f24 | F1 |
| 2 | 1.62–2.60 | in the next 10 years? | **Card on chest** | in the next 10 years? | **"10 YEARS" number-tile deck** (3 stacked tiles with crack lines, newest in front). Comet + glow reveal. | tile on "10" f62 | F2 |
| 3 | 2.68–4.30 | If you're in your late twenties right now, | **Caption only** | If you're in your / *late* / **twenties** (+ "right now," types under) | 4 f punch-in on "twenties". Pixel reveal. | late f97 · twenties f103 · right now f111 | F3 |
| 4 | 4.50–5.90 | I'll show you how to plan your finances | **Full-background explainer** | I'll show you how to / *plan your* / **finances** | Warm ink world with amber light pools, faint grid and particles. **Input bar types "Plan your finances"** behind a spark caret. A "10-YEAR PLAN" card with an Age 28→38 progress bar unfolds below it. | cut f135 (riser→whoosh→impact) · finances f164 | F4 |
| 5 | 5.90–7.12 | over the next 10 years. | Explainer (continues) | over the next / **10 years** | **10-year timeline**: an amber ink line draws through nodes YR 1 → 3 → 5 → 7 → 10. Each node goes from ghost to sharp. The YR 10 node is a house icon. | line starts f177 · YR10 on "years" f206 | F5 |
| 6 | 7.18–9.44 | So you can buy a home before you're out of your thirties. | **Card on chest** | So you can buy a home before you're out of your / **thirties** | **Whip-in milestone card**: house icon, "Homeowner", chips "Before 40" and "Keys ready". Zoom-blur cut back to the speaker. | cut f215 · card on "home" f242 · thirties f274 | F6 |
| 7 | 9.70–10.94 | Let's break it down step by step | **Scripts title (right zone)** | Let's break it down *(no pill — "step by step" is the title)* | **STEP BY / STEP** stacked Scripts title: small "Let's break … it down" above; STEP lands f308, BY f315, STEP f320, each with slide/blur, ghost and pixel clusters. Riser → whoosh → impact on the first STEP. | STEP f308 · BY f315 · STEP f320 | F7 |
| 8 | 10.94–12.20 | so you can get started today. | **Card sequence (left zone)** | so you can get / *started* / **today** | (a) A glass **"Day 1" calendar** pops in, and the cursor **clicks 23** (today) with a ripple. (b) The 23 cell **expands into the "Your home plan" card**, using the quest-card morph: clip-path inset + radius over 8 f, with a glow bloom. The calendar blurs and dims behind it. On "today" the cursor **presses "Get started"**. | calendar in f328 · click 23 f335 · card morph f335–343 · "Get started" pressed f356 | F8a, F8b |
| 9 | 12.44–15.32 | Buying a home is one of the biggest financial goals for a lot of people, | **Full-background explainer** | Buying a home is one of the biggest / *financial* / **goals** → then "for a lot of people," | **Goals board** (input bar → card): Emergency fund · Retirement · Pay off debt · **Buy a home** (highlighted, cursor click) | cut f373 · highlight on "home" f383 · goals f422 | F9 |
| 10 | 15.66–16.98 | but as you're likely aware, | **Caption only** | but as you're likely / *aware,* | Cut back to the speaker. Slow push. | aware f497 | F10 |
| 11 | 17.20–18.67 | it's gotten pretty pricey. | **Card on chest** | it's gotten pretty / **pricey** | **"Home prices" card**: the amber line chart draws upward and a $ tile drops in. Ember edge flash on "pricey". Then a short fade to end. | chart f516 · pricey + flash f538 · fade f548–560 | F11 |

The mode changes every **1.0–2.8 s**: behind head → card → caption → explainer ×2 → card → behind head → caption → explainer → caption → card.

## Motion (house recipes, recoloured gold)
- **Heavy words and behind-head names:** Scripts pixel reveal, run as one sequence:
  1. A 4 px amber line drops onto the word (4 f).
  2. The word blooms in: blur 16→0, brightness 1.6→1, scale 1.08→1 over 10 f.
  3. Pixel clusters at 6 anchors (orange left, yellow right) jitter every 3 f and blink out by about 18 f.
- **Golden Hour type-on:** for **behind-head names**, the reference letter-by-letter type-on (about 3 f per letter) plays together with the bloom.
- **Script pill:** pops in (scale 0.6→1.06→1, 7 f) and the script writes on left to right under a mask.
- **Cards:**

  | Card | Recipe |
  |---|---|
  | Tile deck (#2) | Comet + glow reveal |
  | Milestone card (#6) | Whip-in |
  | Price card (#11) | Zoom drop-in |
  | Explainer boards (#4, #9) | Input bar → orb → card |
  | Timeline (#5) | Line path + ghost-to-sharp |

- **Camera:**
  - Slow push on every talking stretch.
  - 4 f punch-ins on "twenties", "today" and "aware".
  - Zoom-blur on cuts: scale 1.12→1, blur 28→0, 5 f.
  - The cut into each explainer gets the reference's **1-frame white flash + overexposed fade**.

## Sound (house rules)
- **Captions:** one soft click on every caption.
- **Heavy words:** every heavy word gets the same Scripts hit (`ref2_g_scripts`), and the Golden Hour reveals use `ref2_g_golden`.
- **Screen changes:** each cut into or out of an explainer gets riser → whoosh → impact.
- **Card sounds:** comet for the tile, typing for the input bars, a click on the "Buy a home" cursor.
- **Ending:** no recap board. The video ends on "pricey" with a short fade.

## Open questions
- The "GALICI FINANCIAL" hoodie logo sits right behind the lower-third captions. Options: keep it as is, or put a soft dark gradient under the captions.
- "Before 40" on the milestone card is my reading of "before you're out of your thirties". Should it say something else?
