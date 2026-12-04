# Sound effects cut from the reference video (VID_20261201_060224_117.mp4)

**How they were made:**
1. Demucs (htdemucs, two stems) removed the voice.
2. REPET-SIM removed the repeating music bed, leaving the one-off sounds.
3. Each event was cut, given 4 ms / 60 ms fades, and peak-normalised to 0.89.

**Checks:** each cut was compared against the voice track and run through Whisper. Five candidates were dropped because they were leftover speech or too faint.

`peaks.json` gives the hit point of each file in seconds. To land a hit on frame t, start the file at t − peak. For risers, the hit is the end of the swell.

| File | Taken from (ref time) | Use |
|---|---|---|
| ref3_riser | 0.3–1.15 s, swell into the first boom | builds into a big word |
| ref3_riser_short | 12.9–13.7 s, into "ONE" | shorter build |
| ref3_whoosh_impact | 1.15–2.0 s, blur transition + boom | scene change |
| ref3_swish | 20.2–20.65 s, sweep into the red screen | cut / swipe |
| ref3_whoosh_low | 16.5–17.15 s, black swipe | soft transition |
| ref3_impact_boom | 3.3–4.2 s, on the ACCOUNT cut | big word lands |
| ref3_impact_boom2 | 14.05–14.8 s, star flash into LOSSES | big word lands |
| ref3_hit / ref3_hit2 | 5.55 s white flash / 10.4 s purple flash | medium hit |
| ref3_text_write / ref3_text_write2 | ACCOUNT / "trades" writing on | text sliding in |
| ref3_typing | 20.6–21.25 s, "trader" | typing |
| ref3_pop | 11.75–12.2 s | card / chip appears |
| ref3_click_pop | 19.3–19.8 s, "accept" + cursor | click, box, button |
| ref3_outro_hit | 22.45–24.2 s, logo outro | ending sting |
