# Sound effects cut from your 4 videos

Method: the voice-over was removed from each video with Demucs (htdemucs, two stems), each effect was cut where the voice was quiet,
the music bed under it was subtracted using a quiet stretch just before it, then it was faded and normalised to -1 dBFS.
`peaks.json` gives the time (s) of each hit, used to land it on the right frame. Leftover voice in every file measured 21-43 dB below the effect.

| File | Cut from |
|---|---|
| whoosh | video 1 (VID_20261216_023332_048 (ship / Mary Celeste)), 29.35-30.10 s |
| whoosh_soft | video 1 (VID_20261216_023332_048 (ship / Mary Celeste)), 35.70-36.45 s |
| whip | video 4 (VID_20261216_023602_800 (McDonald's real estate)), 7.20-7.60 s |
| riser | video 1 (VID_20261216_023332_048 (ship / Mary Celeste)), 31.40-32.40 s |
| impact | video 3 (VID_20261216_023455_943 (destroying the moon)), 14.90-15.50 s |
| impact_big | video 1 (VID_20261216_023332_048 (ship / Mary Celeste)), 19.42-20.05 s |
| boom_ring | video 2 (VID_20261216_023342_293), 38.40-39.80 s |
| pop | video 1 (VID_20261216_023332_048 (ship / Mary Celeste)), 23.12-23.45 s |
| pop_long | video 3 (VID_20261216_023455_943 (destroying the moon)), 10.42-10.75 s |
| tick | video 1 (VID_20261216_023332_048 (ship / Mary Celeste)), 27.57-27.66 s |
| click | video 1 (VID_20261216_023332_048 (ship / Mary Celeste)), 28.60-28.69 s |
| paper | video 3 (VID_20261216_023455_943 (destroying the moon)), 11.85-12.14 s |
| newspaper | video 3 (VID_20261216_023455_943 (destroying the moon)), 11.85-12.25 s |
| tape | video 3 (VID_20261216_023455_943 (destroying the moon)), 10.06-10.32 s |
| typing | built from tick + click (video 1) |
| sparkle | = click (no sparkle sound in the four videos) |
| glitch | = whip (no glitch sound in the four videos) |
| scribble | = paper (no scribble sound in the four videos) |

Videos: 1 = VID_20261216_023332_048 (ship / Mary Celeste); 2 = VID_20261216_023342_293; 3 = VID_20261216_023455_943 (destroying the moon); 4 = VID_20261216_023602_800 (McDonald's real estate)

The low music bed under the edit is still the Mixkit "Echoes" track (sfx_real/bed.wav).
