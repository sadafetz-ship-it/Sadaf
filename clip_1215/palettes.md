# Colour palettes (sampled from the footage)

How they were found: k-means over every 10th frame of `raw_cut.mp4`, then direct samples of the set's objects in the upright master. The room is warm throughout (skin, beige blazer, copper bar, brick), so the accent should be warm too.

| Object sampled | Median | Bright |
|---|---|---|
| Guest's lanyard | #A6493D | — |
| Copper bar glow (behind the guest) | #644030 | #BD7360 |
| Event badge | #AE875B | #CCB176 |
| Mustard chair (interviewer) | #7D553F | #AC7D69 |
| Plants | #5B462B | #886856 |

| Option | Ground | Text / support | Accent | Extra | Feel |
|---|---|---|---|---|---|
| **A · Copper & cream** | Paper #F1EAE0 | Ink #17120F | Copper #C9774F | Sand #B9A58F | warm editorial, matches the room |
| **B · Lanyard red** (used in the v1 frame designs) | Night #140F0D | Cream #F1E8DA | Lanyard red #D9472F | Steel #8D8A86 | bold, punchy; matches the red spotlight / 2008 references |
| **C · Badge gold & olive** | Deep olive #1E1C14 | Cream #F3ECDD | Badge gold #E1BC5E | Olive #6E7446 | calm, premium |

**Caption gradient** is separate: it comes from your caption reference (white #F2F5FB → ice blue #AFC6E8), not from the footage. To switch the frame designs to another palette, run `PALETTE=A python3 designs.py` (or `C`).
