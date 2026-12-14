# Reference motion study: 38.5 s vertical motion-graphics edit

Source: the reference video the user uploaded (1080×1920, 30 fps, 38.5 s, 1 clip). Platform logo and handle ignored.
Sheets: `review_sheets_6fps/` (whole video, 6 fps) and `zoom/` (every frame at the key moves).

## 1. Design principles
- **One world per beat.** Each line gets its own background: grey seamless, red set, wood, sky, black. The colour of the beat carries the emotion (green = money, red = rejection, yellow = conviction).
- **Type is the main graphic.** Three text voices:

| Role | Look | Example |
|---|---|---|
| Running caption | lowercase geometric sans, mixed sizes: key words white and larger, function words grey and smaller | "what's the $ 20B offer / you need to say no to?" |
| Hero word | heavy caps, one solid colour (red, white or gold) | HE SAID NO · NVIDIA · TWENTY BILLION |
| Number | heavy, white-to-grey vertical gradient, digits roll up | 2008 |

- **Objects sit low, text sits high**, or text sits **behind the person** ("2008" behind the head).
- Small accents: a sticker card with a dashed inner border, a dashed red line drawn over a word, a neon glow word, a "< … >" bracket line with a glowing underline.

## 2. Animation logic (measured, 30 fps)

| Move | Recipe | Where (s) |
|---|---|---|
| Word reveal | Each word fades from ~30 % to 100 % with blur → 0 over 4–6 f on its spoken onset. The line builds left to right and the block drifts up ~10 px. | 27.0–29.5, 19.0–20.0 |
| Heavy caps | Per word: opacity 0 → 1 in 4 f, then the colour deepens over ~8 f. The big word lands after the small ones. | 2.1–2.9 HE SAID NO |
| Odometer number | Each digit rises from below with vertical motion blur over 6–8 f, 3–4 f stagger | 4.7–5.2 "2008" |
| Text behind head | Number set at head height; the person is composited back over it | 6.3–8.9 |
| Sticker card | Card grows from a thin sliver to full width in ~8 f with a slight overshoot, tilted about −2°. Line 1 is bold; line 2 types in word by word in a lighter weight. | 7.4–8.3 |
| Dashed strike | Red dashed zig-zag drawn left to right across the word in ~12 f, ending in an arrowhead | 13.4–13.9 NVIDIA |
| Neon word | Letters flicker on in random order (on/off for 2 f), glow in two layers; the word rises slowly | 30.7–31.2 EDITORS |
| Invert flash | 1–2 f cyan invert, then a red-tinted grade on the shot | 9.0–9.5 |
| Shot entry | Defocus or blur-in, slide or drop with motion blur, ~6 f | 0.8, 5.8–6.3, 13.2 |

## 3. Placement and timing
- Text lands **on the spoken word** (≤ 2 f early). One line is on screen at a time and clears with a blur-out.
- Setup words are small and the hero word is big. Every phrase has exactly one hero.
- About every 1.5–3 s there is a new background or a new element.

## 4. How it maps onto our 42 s cut (v3)
The fonts, sizes, colours and positions stay exactly as before (Satoshi Light setup, Satoshi Bold hero with the ice gradient, lower third). Only the motion changes.

| Our line | Reference move used |
|---|---|
| Every setup word | Blur-rise reveal on its spoken onset: 5 f, blur 14 → 5, rise 16 px, scale 106 → 100 % |
| Every hero word | Blur-rise: 6 f, blur 22 → 7, rise 22 px. The phrase exits with a 4 f blur-out. |
| "america", "four" | Odometer: letters roll up 120 px, 2 f stagger, 8 f each |
| "clawing", "chaos", "crime" | Heavy-word move: fades in over 4 f, colour starts washed and deepens over 8 f |
| "two choices" | Sticker-card grow on the text: from a 12 % sliver to 108 %, then 100 % |
| "a gang" | Red dashed zig-zag with an arrow draws across it (12 f) |
| "chaos" | 2 f cyan invert flash, then a red grade through "of crime" |
| "massive" | Neon: letters flicker on in shuffled order with an ice glow; background dims |
| AI images | Defocus-in 6 f with a 106 → 100 % settle and a 3 f defocus-out. The neighbourhood and torn images rise in from below with motion blur. |
