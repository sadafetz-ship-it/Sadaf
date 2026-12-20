# Animation library

Every move below comes with its numbers: frames at 30 fps, px on a 1080-wide canvas, % and easing.
- "Measured" means it was computed by the analysis scripts across all 14 references.
- "Counted" means it was read off every-frame sheets.

The Remotion kit (`assets/remotion-kit`) implements every move. The file is named in brackets after each one.

## 1. Camera: the settle-out (the move that makes it feel expensive)

Every shot opens slightly scaled up and soft, then **settles out** to 100 %. Measured over all shots with tracked motion:

| | Count | Size (median, p25–p75) | Half done | 90 % done |
|---|---|---|---|---|
| Settle-out (scale down) | 91 shots, **76 %** of moving shots | −10.6 % (−5.8 to −18.3) | 13 f | 29 f |
| Push-in (scale up) | 28 shots | +13 % | 11.5 f | 25.5 f |

- **Curve.** About 59 % of the move happens in the first quarter of the shot. That is an **ease-out quad over about 45 f**: after the first second the shot is nearly still. It is *not* a linear Ken Burns zoom.
- **Size by type.**
  - A-roll: 1.04–1.08 → 1.00.
  - DATA, UI and PROP: 1.08–1.12 → 1.00.
  - HEAD-ID reveals: about 1.10.
- **Push-ins.** Use them for intensity: the last line, an emotional word, or a B-roll the viewer should walk into.
- **Zoom punch.** +2.5–5 % in 1–2 f, relaxing over about 8 f, on a stressed word. It appears in about 40 % of BROLL, PROP, DATA and UI shots, often several times a shot.
- **Shake.** Hand-held jitter of 3–6 px per frame on kinetic B-roll and type cards: 18 of 36 B-rolls and 9 of 13 type cards. Never use it on the calm A-roll.

Kit: `SettleShot` (`from`, `punchAt`), and `settleScale()` in `timing.ts`.

## 2. Transitions

171 cuts were measured.

| Signature | Share of cuts | Recipe |
|---|---|---|
| **Defocus-in** on the incoming shot | 60 % (103) | Gaussian 24 → 0 px, **median 7 f** (p25–p75 5–10), ease-out. Runs together with the settle-out. |
| **Defocus-out** on the outgoing shot | 30 % (51) | 0 → 16 px, **median 4 f** (2–7), ease-in. The blur-out is shorter than the blur-in. |
| Hard cut, no blur | 36 % (61) | Montage bursts, list chains, cuts between two A-roll angles. |
| **Inverted / white flicker** | 4 % | 1–3 frames colour-inverted in a 4-frame pattern (inv, normal, inv, inv), on the cut out of the hook (V09 2.9 s, V12 0 s). |
| Flash | 4 % | A 1–2 f luma spike, used as a hard accent. |
| Zoom-ramp out | 2 % | The outgoing shot scales 6 %+ in its last 4 f, as a whip feel. |
| MORPH bridge | 3 cuts | The outgoing element (pill, gear, note) blurs and slides into the first element of the next scene over 5–20 f (V10 0.9 s, V01 13.2 s). |
| Blackout beat | 1 | 15–25 f of black before the last line (V02 19.2 s). |

**Default transition:** defocus-out 4 f → cut on the next word's onset → defocus-in 7 f with the settle. If in doubt, use this.

Kit: `SettleShot` (`blurIn`, `blurOut`), `InvertFlicker`, and `defocus()` in `timing.ts`.

## 3. Text

| Move | Recipe | Kit |
|---|---|---|
| **Setup word step-on** | Appears on its spoken onset as a ghost (30 % opacity, grey), then goes solid white in 3 f. Appended in place; the line never re-centres while it builds. | `CaptionLockup` |
| **Hero blur-in** | Blur 20 → 0 px, scale 105 → 100 %, opacity 0 → 1, **6 f ease-out**, started about **4 f before** the spoken onset so it is readable *on* the onset. Measured over 186 heroes: legible at a median of 0.02 s before the voice (IQR −0.05 to +0.14 s). Some editors push it 6–10 f early (V01 +0.20 s, V03 +0.35 s). | `CaptionLockup` |
| **Lockup geometry** | Setup line 44–52 px. Hero 2.5–4× the setup height (110–170 px). The setup line overlaps the hero's cap height by about 15–20 % for serif and script heroes, and sits on top for caps. A tag line at 0.7× sits under the hero, right-aligned or centred. | `CaptionLockup` |
| **Phrase clear** | Blur 0 → 10 px and fade over 4 f at the clause end. The next phrase replaces it; phrases never stack. | `CaptionLockup` |
| **Highlight wipe** | The accent box scales X 0 → 1 from the left over 6 f; the word reveals inside it 2 f later (clip-path L → R). | `HighlightWord` |
| **Stamp** | Heavy caps scale 1.15 → 1 and blur 10 → 0 over 4 f, with a hard offset shadow (4 + 8 px) in a darker tone. Red is used for negatives. | `TypeCard variant="stamp"` |
| **Letter scatter** | Letters appear in random order, all in within 4–6 f (V04, V05, V07). | (use a per-letter random delay) |
| **Typewriter caps** | About 1 glyph per 2 f, tiny tracked caps (V04 "MITOCHONDRIAL"). | (use a per-letter delay) |
| **Odometer** | The number counts with ease-out over about 18 f, with a 4 px motion-blur kick while running. | `Counter` |
| **Lower third** | Name and role pill slide in from the left (−60 px) over 8 f with ease-out, hold about 2 s, fade over 6 f. | `LowerThird` |
| **Chromatic fringe** | A 2 px red/cyan split on type while it moves (V06). | `chromatic()` |

## 4. Objects and diagrams

| Move | Recipe | Kit |
|---|---|---|
| **Trim-path draw-on** | 12 f for circles, 30–40 f for a chart line; ease-in-out cubic. | `DrawPath` |
| **Venn build** | Circle A draws (12 f) on its clause, then circle B on the next. A dot-hatch fill fades in 10 f after each. On the payoff word the lens fills solid accent with the hero word inside it. | `Venn` |
| **Chart events** | The line draws first. Event markers then drop 20 px into place over 8 f, each with a vertical rule and a coloured label (semantic red for events, black for "bed"). A pulsing end dot follows. | `LineChart` |
| **Ring / donut** | The arc grows to its value over 24 f; the centre dot fades in over 6 f. Use a segmented ring for "parts of a whole". | `Ring` |
| **Bars** | Bars rise one per spoken item over 10 f each. | `Bars` |
| **Chip / tile pop** | Scale 0 → 110 → 100 % over 6–7 f, one per spoken item. | `Chip`, `NumberTiles` |
| **Carousel** | One card per item slides R → L (8 f ease-out); the title sits above each card. | `Carousel` |
| **Photo-stack cascade** | Photos land centre-out every 4–5 f with a 110 → 100 % pop. | (stack of `Img` with `Chip`-style pop) |
| **Idle motion** | The object bobs ±6 px over about 2 s, or orbits slowly. Diagrams keep their settle. Nothing in a premium edit is fully static for more than about 1 s. | — |

### 4b. Paper props, see-saw chart and screens (user-approved, Dec 2026)
The full recipes and Python code are in the **video-motion-study** skill: `references/paper_and_props.md` and
`scripts/paper_fx.py`. The rules that override §4 for this user:
- **Bars:** the 10 f rise read as "no animation". Rise bars in over 14 f (ease-out). For a comparison, run a **30 f ease-in-out
  see-saw** (one bar rises while the other drops, 4 f before the key word) with the % in the tags counting along. Colour the
  bars in the theme accent shades.
- **Sticky notes stick on:** the taped top edge touches down on the spoken word (7 f in), then the bottom flaps flat (8 f).
  They must look like thin paper (fibres, tape, curled corner, thin shadow), not cards. One note per word.
- **Torn paper / scraps:** turn over from the top-left corner (land face-down 6 f, peel 28 f). Signs flip about the vertical
  axis over 18 f, then sway ±1.6°.
- **Words on a screen** (retro CRT plate): a power-on line, then words flicker on (setup) or slam in from 118 % (hero), with
  glow, RGB fringe and scanlines, and the person kept in front.
- **Static design elements still move:** dashed borders crawl, brackets breathe ±3 %, backgrounds turn slowly (rays at
  5°/s).

## 5. Easing cheat-sheet
- **Entrances** use ease-out: `cubic-bezier(.16, 1, .3, 1)`. Everything arrives fast and lands soft.
- **Settles** use an ease-out quad over 45 f.
- **Exits** are blur-outs (ease-in, 4 f). Motion exits are rare.
- **Draw-ons** use ease-in-out cubic.
- **Staggers** follow the speech (one element per spoken word), not a fixed interval. For UI grids with no speech, use 1–2 f.

## Remotion core (copy-paste)
```tsx
// timing.ts
export const settleScale = (f: number, from = 1.06, frames = 45) =>
  1 + (from - 1) * (1 - easeOutQuad(Math.min(1, Math.max(0, f / frames))));
export const defocus = (f: number, dur: number, inF = 7, outF = 4) =>
  f < inF ? interpolate(f, [0, inF], [24, 0]) : f > dur - outF ? interpolate(f, [dur - outF, dur], [0, 16]) : 0;

// hero word (frame is absolute; hero.in_f is already ~4 f before the spoken onset)
const p = easeOut(interpolate(frame, [hero.in_f, hero.in_f + 6], [0, 1], clamp));
<div style={{ opacity: p, filter: `blur(${(1 - p) * 20}px)`, transform: `scale(${1.05 - 0.05 * p})` }}>{hero.word}</div>
```
