# Cleaned videos

Made from the 13 uploaded reels (V01–V13, same IDs as `../STUDY.md`).

## `full/` – whole frame, overlays removed (13 files, 1080x1920 except V07 720x1282)
- **Platform top bar removed**: the account name (top left) and countdown timer (top right). Found in V01, V03, V04, V05, V06, V08 and V11.
- **IG logo + @handle removed**: this overlay switches between top-right and bottom-left about every 8 s. Found in V02, V07, V09, V10, V12 and V13. It is tracked frame by frame.
- **Other handles/marks removed**:
  - V11: the `@…` footer inside the Final Output card
  - V12: the faint `@…` watermark at the bottom
  - V09: the "L" brand mark at the bottom
- **End cards trimmed**:

  | Clip | Ends at |
  |---|---|
  | V02 | 20.00 s |
  | V07 | 33.00 s |
  | V09 | 31.97 s |
  | V10 | 21.13 s |
  | V12 | 19.07 s |
  | V13 | 15.37 s |
  | V08 ("Created by" card) | 47.17 s |
  | V06 (one black frame) | 29.37 s |

- The removed areas are filled by inpainting from the surrounding pixels. The original audio is kept.

## `edit_panels/` – only the edited card from the comparison layouts (native resolution, cropped 16 px inside the rounded corners)

| File | Panel | Size |
|---|---|---|
| V01_My_Edit.mp4 | "My Edit" | 576x1050 |
| V02_OUR_WORK.mp4 | "OUR WORK" | 482x892 |
| V03_Final.mp4 | "Final" | 496x910 |
| V07_EDITED.mp4 | "EDITED" | 330x576 |
| V08_Final_Output.mp4 | "Final Output" | 558x1024 |
| V10_After.mp4 | "After" | 536x950 |
| V11_Final_Output.mp4 | "Final Output" | 558x1018 |
| V13_After.mp4 | "After" | 548x1002 |

## Known residue
- V04, 0–2 s: the two-line account name sits directly over the opening title. Some letters of "Faster Than You Think?" are softened.
- V03: the account name touches the top of the "Final" label, so the "F" is slightly smudged.
- V07: the IG handle overlay slightly nicks the "C" of "Comment" while it is in the bottom-left position.
- On plain grey backgrounds, a very faint soft band can remain where the top-bar text was.
- Kept on purpose, because they are part of the edit rather than IG overlays:
  - the "HaryEditor" signature in V01
  - the IG profile screenshot inside V07's card

`scripts/` contains the cleaning script, in case anything needs re-running.
