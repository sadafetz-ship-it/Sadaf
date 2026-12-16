# Scene-type catalogue

The 14 reference edits contain 183 scenes. Every scene fits one of the 14 types below; four more "punctuation" types are only bridges between scenes.
Each type card lists:

- **Use when**: the line in the script that triggers the type.
- **Build**: layout, design and motion.
- **Numbers**: measured from the references.
- **See**: reference clip and time, so you can look at the original.

The duration numbers are p25–p75 / median, in seconds. "Settle" means the shot opens scaled up and eases back to 100 % (see `animation_library.md` §Camera).

Time share across all references:

| Type | Share | Type | Share |
|---|---|---|---|
| HEAD-HERO | 32 % | TYPE-CARD | 4 % |
| HEAD | 17 % | COMPOSITE | 3 % |
| DATA | 16 % | UI | 3 % |
| BROLL | 12 % | HEAD-ID | 2 % |
| PROP | 6 % | LIST, MONTAGE, TITLE, TAG, punctuation | ≤1.5 % each |

So about half the runtime is the speaker (36–78 % per clip, median 58 %). The other half is cutaways.

---

## A-roll family (the speaker on screen)

### 1. HEAD: talking head + running caption
- **Use when:** setup sentences, connective tissue, or anything with no single strong word.
- **Build:**
  - **Framing.** A chest-up medium close-up with eyes in the top third (y ≈ 22–30 %). Each speaker keeps one framing.
  - **Captions.**
    - A single line of 2–5 words in the setup face, about 4 % of frame width per character height, centred at y ≈ 55–62 %.
    - Words appear on their spoken onset.
    - The line clears at clause ends.
  - **Grade.** Darken the bottom quarter with a vignette so the captions sit on darker cloth.
- **Numbers:** 1.6–3.7 s / 2.4 s. The camera settles out by about 1–3 % over the shot; push-ins are rarer.
- **See:** V02 0–6 s, V12 0–2.5 s, V14 0–2.4 s.

### 2. HEAD-HERO: talking head + setup/hero lockup (the signature shot)
- **Use when:** the phrase contains the meaning-carrying noun or adjective, the number, or the emotional word.
- **Build:**
  - **Lockup.** A small setup line, then the **hero word at 2.5–4× size** in the expressive face and accent colour, then an optional tiny tag line under it ("…awareness", "…of my existence").
  - **Overlap.** The lockup overlaps itself: the setup line touches or crosses the hero's cap height.
  - **Placement.** The hero sits on the chest, sometimes partly *behind* the head or mic.
  - **Hero entrance.** Blur 20 → 0 px and scale 105 → 100 % over about 6 f, starting about 4 f **before** the word is said, so it is readable on the spoken onset (OCR-measured median: legible at +0.02 s, IQR −0.05…+0.14 s).
- **Numbers:** 1.6–4.4 s / 2.5 s. Usually opens on a defocus-in.
- **See:**
  - V09 0–2.9 s: "30,000 FT", condensed caps in amber.
  - V12 15 s: "same time", serif italic in sand.
  - V06 9.6 s: "Brain", gold script with glow.
  - V13 11–15 s: "INTUITIVE" then "PROACTIVE", condensed caps in lilac.
  - V08 16.7 s: "Confirmation", script in butter yellow.

### 3. HEAD-ID: speaker introduction
- **Use when:** a speaker appears for the first time, within their first 2–3 s.
- **Build:**
  - A name in semibold sans (≈3 % of width), with the role in a small pill or line under it ("Podcaster, Model & Skydiver").
  - It sits left-aligned at y ≈ 62–70 %, under or beside the hero lockup.
  - It slides in from the left over about 8 f with ease-out, holds about 2 s, then fades.
- **Numbers:** 2.2–2.7 s. A strong settle (about −10 %) makes the shot feel like a reveal.
- **See:** V05 0.1 s, V08 2.3 s and 9 s, V11 0 s.

### 4. HEAD-TITLE: topic banner over the speaker
- **Use when:** the cold open, to label the topic in under 2 s ("Why Your Skin Ages Faster Than You Think", "Three Sales Skills").
- **Build:**
  - A title pill or banner in the accent colour, with tiny tracked caps above it as a kicker.
  - It sits in the top third (V04) or across the chest (V10).
  - On the next cut the pill is carried or morphed into the first insert (V10 0.9 s, where the pill blurs and slides into the 1-2-3 tiles).
- **Numbers:** 1.3–2.0 s.
- **See:** V04 0 s, V10 0 s.

### 5. HEAD-TAG / HEAD-LIST: talking head + chips
- **Use when:** the speaker names a category ("Comparison"), a list ("skin cancer, signs of ageing") or a warning.
- **Build:**
  - **Chips.** Pills in the accent colour (or dark with a white "!" icon) pop one per spoken item, stacking downward and left-aligned near the speaker's free side.
  - **Chip pop.** Scale 0 → 110 → 100 % over 6 f.
  - **Stagger.** One chip per spoken item, timed to the speech.
- **Numbers:** 2–4 s.
- **See:** V08 14.6 s ("! Comparison"), V04 43.9 s (stacked tags).

## Insert family (cutaways)

### 6. BROLL: full-bleed cinematic insert
- **Use when:** a concrete image is named (sun, popcorn cinema, phone at night, city walk), a feeling needs a picture, or it's a pattern break.
- **Build:**
  - **Footage.** AI or stock footage graded to the clip's world (same accent and contrast), with the caption carried over the cut.
  - **Title.** Insert titles sit in the top third (V04 "we hit our 30s", V08 "witnessed it"); otherwise the caption stays at chest height.
  - **Framed-card variant (V11).** The footage sits in a rounded card on the white seamless, with a violet geometric shard behind it and a soft shadow.
- **Numbers:** 0.65–2.2 s / 1.4 s, the shortest of the main types. More than half have shake or zoom punches, so it is the most kinetic type.
- **See:** V03 5–8 s (autonomy, brain, face trio at about 1.3 s each), V04 28.7 s (macro skin with "MITOCHONDRIAL" typed in), V08 21.9 s, V11 5.9–7.9 s.

### 7. PROP: hero object on a seamless
- **Use when:** an abstract noun can be made into one object (brain, idea → lightbulb, problem → jigsaw, energy → coffee, glucose → sugar cubes, cell → mitochondrion).
- **Build:**
  - **Object.** A single 3D render or cut-out, centred or bleeding off one edge.
  - **Backdrop.** A soft seamless or paper backdrop in the clip's light base colour, with a long soft drop shadow.
  - **Title.** A setup/hero title in the top third, sometimes *behind* the object.
  - **Labels.** Little label chips with leader lines orbiting the object (V10 coffee: "Morning ritual", "Stay focused").
  - **Idle motion.** A slow settle or orbit, and a bob on the object.
- **Numbers:** 1.3–2.6 s / 1.9 s. The settle is the strongest of any type (about −6.5 %).
- **See:** V06 1.9 s (bulb), 6.1 s (puzzle), 17.5 s (brain); V07 4.4 s (BRAINS), 5.3 s (glucose / sugar cubes); V10 6.2 s (coffee); V04 9 s (mitochondrion).

### 8. TYPE-CARD: words only
- **Use when:** a punchline, a contrast ("not perfection"), a direct address ("MY GOAL", "I LITERALLY CAN'T") or a reset between ideas. The words *are* the image.
- **Build:**
  - **Background.** Solid black, off-white or paper/notepad texture, with nothing else on screen.
  - **Words.** Setup words in white or black sans; the hero sits in an accent highlight box that wipes L → R (V11) or is stamped heavy with an offset shadow (V05).
  - **Entrance.** Each word defocuses in over 3–4 f, on its spoken word.
  - **Alternative.** Hold one word over 8–15 f of black, as a "blackout beat" (V02 19.2 s).
- **Numbers:** 0.7–1.7 s / 1.2 s.
- **See:** V05 21.6–25.2 s (three cards in a row), V11 2.6 s ("So the truth is" + highlight wipe), 20.7 s ("not perfection"), 38.2 s ("act on it"); V02 6.2–9.8 s.

### 9. DATA: diagram that builds with the explanation
- **Use when:** the speaker explains a mechanism, a comparison, a cause → effect, a percentage, a timeline or "two things in one person".
- **Build:**
  - **Background.** A flat background in the clip's base colour: dark teal (V12), navy (V14), paper with a window-light gobo (V09) or white (V11).
  - **Diagram style.** Thin 2–3 px strokes in the accent colour; dot-grid or hatch fills; tiny tracked-caps labels; one bright marker dot.
  - **Build rule.** The diagram builds **one element per clause**:
    - a circle draws on, then the second circle, then the overlap fills (Venn);
    - a line draws on, then event markers drop in (chart);
    - a ring segment grows, or a bar rises.
  - **Captions.** They continue in the lower third and are often the hero word inside the graphic (V12 "attractive" in the Venn lens).
- **Numbers:** 2.4–6.2 s / 3.6 s, the longest type. Diagrams are allowed to hold because they keep changing. The settle is about −6.5 % with occasional punches on each new element.
- **See:** V09 5.3, 10.3, 18.6 and 24.4 s (heart-rate chart with MEAL / CAFFEINE / bed markers); V12 2.5–19 s (Venn); V14 2.4–17.5 s (rings, bars); V11 35.7 s (74 % donut); V10 1.1 s (1-2-3 tiles).

### 10. UI: interface mock-up
- **Use when:**
  - **Social proof.** Who the speaker is (profile chip with followers).
  - **A platform behaviour.** Posting, deleting, "user not found".
  - **Scheduling.** A calendar.
  - **An action.** A button ("Progress").
- **Build:** a clean recreation of an app element: rounded cards, real-looking numbers, a calm pastel version of the accent. It enters with a staggered grid build (1–2 f per tile) or a card pop.
- **Numbers:** 1.6–2.2 s. A strong settle (about −10 %).
- **See:** V07 0–4.4 s (profile chips over guest and host), V01 5.1 s (calendar), V08 5.9 s (retro instagram.exe window), V11 28.7 s (Progress button).

### 11. LIST: several items, one per spoken word
- **Use when:** the speaker lists 3+ concrete things ("bread, pasta, rice, potatoes"), or a collage of the speaker's career.
- **Build:** a carousel sliding R → L (one card per item, about 0.5 s each), a photo grid filling, or a photo stack cascading every 4–5 f. Each item lands on its spoken word.
- **Numbers:** 1.1–1.6 s per scene; chains of 2–3 scenes.
- **See:** V07 18.4–22.9 s (carousel → sugars → sweets grid), V08 0 s (photo-stack + "1.2M").

### 12. COMPOSITE: speaker or subject merged with graphics
- **Use when:** the idea is *about the speaker's mind or self* (awareness, perfectionism, quoting oneself), or to put the speaker "inside" the story.
- **Build:**
  - A cut-out (rotoscoped) speaker or subject placed on a graphic stage. Examples:
    - a profile with a glowing brain overlay and viewfinder brackets (V13);
    - the speaker inside a yellow note card with a giant quote mark (V08);
    - a woman on a stool under orbiting planets (V11);
    - a brain on top of giant extruded type (V13 9.8 s).
  - Glow in the accent colour; big background type at 20–40 % opacity.
- **Numbers:** 1.8–2.5 s.
- **See:** V13 4.9 s, 9.8 s, 10.6 s; V08 30.6 s; V11 3.6 s and 15 s; V01 0 s (circle-masked speaker on a violet field).

### 13. MONTAGE: burst of short clips
- **Use when:** "they…", "successful women…", "everyone…", which is a claim about many people. The montage proves it with faces.
- **Build:** 4–8 clips of 0.3–0.5 s each, hard cuts, one caption line running across all of them, and small zoom punches.
- **Numbers:** 0.33–0.43 s / 0.35 s per shot, hard cuts only.
- **See:** V11 21.7–24.6 s.

### 14. BOARD: faceless story set (reference 15)
**Use** when there is no usable A-roll (voice-over story, documentary explainer) or the user asks for the "story board" look.
**Build** one designed set per sentence: a colour field or plate in the line's symbolic colour, cut-out props that *are* the nouns (cash envelope, two hands = a deal, a torn photo of the subject, a funnel for "safe exit", a clock for "timeline"), and one heavy word lockup. A virtual camera flies over the set (push 10-27 %, re-frame jump cuts on stressed words), and the next board arrives through a graphic transition (inverted frame, pixel glitch, whip-rotate, object wipe).
**Durations** 0.5-6 s (median ~2 s); montage clips 0.5 s stitched by 1-frame white blur flashes.
**Reference** ref15 0.0-34.4 s. Recipes and code: `ref15_story_board.md`, video-motion-study `scripts/board_fx.py`.

## Punctuation (bridges, not scenes)

| Type | What | Length | See |
|---|---|---|---|
| **FLASH / invert** | 1–3 frames of a white or colour-inverted image on the cut out of the hook | 2–4 f | V09 2.9 s, V12 0 s, V05 0 s |
| **MORPH** | The outgoing element (pill, gear, note card) blurs and transforms into the next scene's first element | 5–20 f | V10 0.9 s, V01 13.2 s, V08 11.7 s |
| **BLACKOUT** | Hard black for a beat, then one word | 15–25 f | V02 19.2 s |
| **END** | Last frame or end card (comparison and CTA layouts) | — | V01, V03 |

---

## Choosing the type from the script (decision order)

1. **A number or measurable claim?** Use DATA. If the number is the headline, use HEAD-HERO with a counter.
2. **A list of 3+ concrete things?** Use LIST, or HEAD-LIST if it's short.
3. **A concrete noun that can be one object?** Use PROP. Use BROLL if it's a place, action or scene.
4. **A claim about many people?** Use MONTAGE.
5. **About the speaker's mind, self or identity?** Use COMPOSITE.
6. **A punchline, contrast, imperative or emotional peak?** Use TYPE-CARD, or HEAD-HERO when the face carries the emotion.
7. **A platform, app or social-proof fact?** Use UI.
8. **Anything else?** Use HEAD with captions. Promote it to HEAD-HERO when the phrase has a hero word.

## Sequencing rules
- **Open (0–2.5 s).** Open on HEAD-HERO or HEAD-TITLE, with the caption on frame 0. The first insert comes by about 2.5 s (median; latest 6.2 s).
- **Alternate.** Go A-roll → insert → A-roll. Two inserts back to back are fine when they are the same idea (V03's 3-insert trio, V07's list chain, V11's montage). Never run the talking head longer than about 6 s without a cutaway or a type change.
- **One type per idea.** A diagram stays while the explanation continues (V12 holds its Venn for 7 s while it builds). Don't cut away from a diagram mid-build.
- **Close.** End on HEAD-HERO with the payoff word as the hero, or on the completed diagram. Don't end on a B-roll.
