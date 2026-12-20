# Measurements

These are all the measured numbers behind the skill. They come from the 14 cropped reference edits (`study_dec11/cleaned/all_14`): 12,346 frames at 30 fps, 183 scenes and 173 cuts. The scripts are in this skill's `scripts/` folder; the raw JSON is in `study_dec11/premium/data/`.

## Method
| Script | What it measures |
|---|---|
| `measure_scenes.py` | **Cuts:** found by an HSV histogram jump or a pixel-difference spike above the local median, unless a similarity transform still fits. **Scene palette:** Lab k-means. **Grain:** noise std in flat areas. **Camera:** a frame-to-frame similarity transform (ORB + RANSAC), accumulated into a zoom curve per scene. **Transitions:** sharpness (Laplacian variance) near the cut compared with the scene median; a defocus counts when sharpness falls below 45 %, plus luma spikes, inverted frames and zoom ramps. |
| `ocr_timeline.py` | OCR (RapidOCR) on every second frame at 720 px wide, reusing the previous result when the frame barely changed. |
| `caption_sync.py` | Matches spoken words (Whisper) to their on-screen appearance nearest the onset; computes lead and dwell, flags a hero when the box is at least 1.8× the clip's median caption height, and samples hero colours inside the boxes. |
| `texture_palette.py` | Vignette (corner ÷ centre luma), dot-grid period (FFT of the high-pass image), soft-light range, and palettes pooled separately for the A-roll and graphics worlds. |
| `cut_vs_speech.py` | Where each cut falls relative to word onsets and clause boundaries. |
| (Manual) | Scene-type labels, from the scene contact sheets: `study_dec11/premium/measure/*_scenes.jpg`. |

**Caveats.**
- Camera motion on graphic scenes includes the graphic's own scaling; that is the same visual effect.
- OCR misses tiny or stylised text: coverage is 73 %, and only 53–60 % for V01, V09, V10 and V14, where much of the text is small labels or a hand font.
- Whisper onsets are good to about ±3 f.

## Global
- **Shots:** median 2.1 s; p10 0.48, p25 1.1, p75 2.9, p90 4.5 s (n = 183, excluding end and flash frames).
- **Transitions (171 cuts):**
  - defocus-in 103;
  - defocus-out 51;
  - hard cut 61;
  - flash 7;
  - inverted frames 7;
  - zoom ramp 3.
- **Blur length:** out median 4 f (p25–p75 2–7); in median 7 f (5–10).
- **Camera:**
  - **Settle-out** on 76 % of moving shots: median −10.6 % (p25–p75 −5.8 to −18.3 %); half of the move by 13 f and 90 % by 29 f (median shot 70 f).
  - **Push-in:** median +13 %; half by 11.5 f.
- **Speech sync (1,081 words):**
  - lead median 0.00 s (setup −0.01, hero +0.02);
  - hero p25–p75 −0.05 to +0.14 s;
  - dwell after the spoken end: median 0.20 s (p90 1.2 s).
- **Cuts vs speech:** 83 % within 0.15 s of a word onset; median offset +0.01 s; 48 % at a clause boundary.

## Per clip: rhythm
|Clip|Length s|Scenes|Cuts/min|Median shot s|Talking-head share|Inserts|First insert s|Median gap between inserts s|
|---|---|---|---|---|---|---|---|---|
|V01|19.0|9|25.3|2.1|49 %|4|0.0|5.1|
|V02|20.0|6|15.0|1.8|78 %|3|6.23|6.44|
|V03|17.83|11|33.7|1.47|57 %|5|0.0|3.2|
|V04|55.97|21|21.4|2.33|57 %|10|2.37|6.07|
|V05|34.4|17|27.9|1.93|57 %|10|0.0|2.54|
|V06|29.37|10|18.4|2.23|60 %|6|1.87|2.33|
|V07|33.0|15|25.5|1.33|57 %|11|0.0|1.21|
|V08|47.17|19|22.9|2.33|59 %|9|0.0|5.04|
|V09|31.97|10|16.9|2.67|38 %|4|5.3|5.77|
|V10|21.13|10|25.6|1.5|49 %|5|0.9|4.32|
|V11|40.47|33|47.4|0.7|47 %|25|2.63|0.55|
|V12|19.07|8|22.0|2.33|38 %|4|2.47|4.0|
|V13|15.37|10|35.1|1.27|67 %|5|4.87|1.31|
|V14|43.47|8|9.7|3.95|36 %|4|2.43|10.94|

## Per scene type
|Type|n|Time share|Duration p25–median–p75 s|Settle median %|Camera (counts)|Transition in (counts)|Luma|Sat|
|---|---|---|---|---|---|---|---|---|
|HEAD-HERO|46|32.0 %|1.55–2.53–4.35|-3.45|pan 5, pull-out 27, +shake 5, +punch 12, push-in 9, static 5|defocus-in 26, hard-cut 16, defocus-out 8, inverted-frames 3, flash 2|83.15|110.85|
|HEAD|26|16.5 %|1.58–2.4–3.66|-1.1|push-in 6, pull-out 11, +shake 2, +punch 8, pan 4, static 4, untracked (graphic/blur) 1|defocus-in 14, hard-cut 8, defocus-out 10, inverted-frames 1, flash 1, zoom-ramp-out 1|77.85|118.9|
|DATA|15|16.3 %|2.42–3.57–6.23|-6.5|pull-out 11, +punch 10, push-in 3, +shake 4, static 1|defocus-in 13, defocus-out 8, hard-cut 2|38.9|180.1|
|BROLL|36|12.4 %|0.65–1.44–2.18|-4.1|push-in 4, static 7, pan 8, pull-out 17, +shake 18, +punch 15|defocus-out 10, zoom-ramp-out 1, hard-cut 15, defocus-in 16, inverted-frames 2, flash 1|79.75|113.5|
|PROP|12|5.7 %|1.27–1.94–2.55|-6.45|pull-out 7, +shake 5, +punch 7, pan 2, push-in 3|defocus-out 6, defocus-in 11, inverted-frames 1, hard-cut 1, flash 1|156.85|54.5|
|TYPE-CARD|13|4.0 %|0.7–1.23–1.73|-1.75|pull-out 7, +shake 9, +punch 6, pan 3, push-in 3|flash 1, hard-cut 2, defocus-in 10, defocus-out 4|152.7|57.6|
|COMPOSITE|6|3.1 %|1.79–2.2–2.46|-3.55|pull-out 4, +shake 1, +punch 3, push-in 2|defocus-out 2, defocus-in 4, hard-cut 1|101.0|108.1|
|UI|6|2.6 %|1.59–1.97–2.17|-10.65|pull-out 4, +shake 4, +punch 4, static 1, pan 1|defocus-in 4, hard-cut 1|139.75|65.6|
|HEAD-ID|4|2.2 %|2.23–2.48–2.65|-10.5|pull-out 4, +shake 1, +punch 2|defocus-out 1, defocus-in 3, flash 1|114.25|95.05|
|LIST|4|1.4 %|1.09–1.22–1.58|-4.95|pull-out 2, +shake 3, +punch 3, pan 1, push-in 1|zoom-ramp-out 1, hard-cut 2|187.75|58.85|
|HEAD-LIST|1|0.9 %|3.87–3.87–3.87|-5.5|pull-out 1, +shake 1, +punch 1|defocus-in 1|71.0|132.1|
|HEAD-TITLE|2|0.8 %|1.27–1.64–2.0|-6.15|pan 1, pull-out 1||79.25|121.65|
|MORPH|3|0.7 %|0.17–0.2–1.54|-17.3|static 1, pull-out 1, +shake 1, +punch 1, push-in 1|hard-cut 2, defocus-out 1, defocus-in 1|129.8|47.0|
|MONTAGE|8|0.7 %|0.33–0.35–0.43|-5.3|pull-out 6, +shake 5, +punch 4, static 2|hard-cut 8|100.55|71.9|
|HEAD-TAG|1|0.5 %|2.1–2.1–2.1|-2.6|pull-out 1|hard-cut 1|123.8|103.5|
|BLACKOUT|1|0.2 %|0.8–0.8–0.8|None|untracked (graphic/blur) 1|defocus-out 1|0.2|2.9|
|END|2|0.0 %|0.07–0.07–0.07|None|untracked (graphic/blur) 1, static 1|hard-cut 2|105.75|2.9|
|FLASH|1|0.0 %|0.13–0.13–0.13|None|untracked (graphic/blur) 1||77.0|72.4|
## Per clip: captions (OCR vs Whisper)
|Clip|Words matched / coverage|Setup lead median s|Hero lead median s|Hero share|Words on screen|Caption y (share of height)|
|---|---|---|---|---|---|---|
|V01|35 / 53 %|0.037|0.2|14 %|2.0|0.62|
|V02|50 / 83 %|-0.08|0.0|2 %|2.0|0.527|
|V03|39 / 70 %|0.06|0.347|10 %|1.0|0.552|
|V04|157 / 77 %|-0.004|0.047|11 %|3.0|0.573|
|V05|103 / 83 %|-0.007|0.09|39 %|3.0|0.513|
|V06|103 / 87 %|0.107|-0.03|6 %|4.0|0.733|
|V07|89 / 82 %|-0.007|-0.02|12 %|2.0|0.314|
|V08|110 / 74 %|0.007|0.007|21 %|2.0|0.581|
|V09|66 / 53 %|-0.073|-0.047|38 %|4.0|0.504|
|V10|45 / 60 %|0.087|-0.067|11 %|3.0|0.585|
|V11|112 / 78 %|0.013|0.113|17 %|2.0|0.581|
|V12|33 / 66 %|0.004|0.0|15 %|3.0|0.328|
|V13|46 / 98 %|-0.107|-0.04|41 %|3.0|0.392|
|V14|93 / 59 %|-0.093|-0.033|6 %|2.0|0.561|
## Per clip: texture
|Clip|A-roll vignette (corner/centre)|Graphics vignette|Grain (noise std)|Periodic-pattern scenes (period px; only the 12 px DATA grids of V09/V12 are true dot grids, the rest is image texture)|Soft light range (graphics)|
|---|---|---|---|---|---|
|V01|1.21|0.34|0.5|S2 UI 23|139.0|
|V02|0.48|1.23|0.45|S2 TYPE-CARD 21|47.5|
|V03|0.49|0.44|0.6|S0 BROLL 11, S3 BROLL 21, S5 BROLL 21, S8 BROLL 21|125.0|
|V04|0.46|0.47|0.58|S3 BROLL 32, S6 BROLL 17, S9 BROLL 39, S13 PROP 25|164.5|
|V05|0.97|0.45|0.66|S2 BROLL 28, S4 BROLL 30, S6 BROLL 11, S8 TYPE-CARD 34, S10 TYPE-CARD 30, S11 TY|144.0|
|V06|0.51|0.54|0.66|S1 PROP 21, S2 TYPE-CARD 27, S3 PROP 16, S4 BROLL 38, S7 PROP 17|147.0|
|V07|1.29|0.94|0.53|S0 UI 26, S2 PROP 29, S8 BROLL 27, S9 LIST 26, S10 LIST 39, S11 PROP 21, S12 LIS|136.0|
|V08|1.44|0.86|0.55|S0 LIST 20, S2 BROLL 19, S3 UI 15, S9 BROLL 24, S15 BROLL 15, S18 BROLL 24|134.5|
|V09|0.2|1.04|0.48|S2 DATA 12, S4 DATA 12, S6 DATA 18, S8 DATA 12|76.0|
|V10|0.89|1.23|0.54|S2 DATA 21, S6 PROP 24, S8 TYPE-CARD 15|69.5|
|V11|0.64|1.08|0.46|S1 TYPE-CARD 24, S2 TYPE-CARD 34, S4 COMPOSITE 32, S6 BROLL 29, S7 BROLL 17, S8 |165.0|
|V12|0.23|0.28|0.37|S4 DATA 12, S6 DATA 12, S7 DATA 12|83.5|
|V13|0.5|0.24|0.47|S3 BROLL 34, S4 BROLL 25, S6 COMPOSITE 41, S7 PROP 22|152.0|
|V14|0.32|0.45|0.33|S2 DATA 45, S4 DATA 25, S6 DATA 28|33.5|

## Reference 15 (added Dec 2026): faceless story-board edit, measured with the same scripts
| Metric | Value |
|---|---|
| Length / frames | 38.37 s / 1,151 f (IG end card f1034+ ignored) |
| Hard scenes (measure_scenes) | 18; but the camera moves continuously inside each board |
| Talking-head share | 0 % (voice-over only) |
| Camera | push-ins 10-27 %, pull-outs up to 47 %, roll +/-25 deg, whip-pans; 107 % cumulative zoom on the CTA board |
| Caption lead (caption_sync) | median -0.21 s (text lands ~6 f AFTER the word), p10 -0.41, p90 +0.08; hero share 76 %; 3 words on screen; caption centre y 0.41; coverage 0.48 |
| Board colours | grey #D9DCDB, lime #6E9207, red #6B180F, walnut #39251A, sky #1266AE, near-black #0C0F0E, yellow #DCB002, neon lime #B6E61A |
| Music | ~121 BPM dark beat, sub kick on the beat, ~8 dB under the voice, swells 27-30 s, ends 33.4 s |
| SFX | ~30 events: whoosh-risers on every board change, impacts on hard cuts, glitch clicks on inverted / pixel frames, ticks for digits and the clock, a 1.3 s boom into black before the CTA, a ~1 s riser into the final smear |
Full study: `references/ref15_story_board.md`.
