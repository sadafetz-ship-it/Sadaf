# Sound-effect analysis: blue reference video (65.6 s, talking head on blue, @josephswork style)

## Method
The audio was split into voice / drums / bass / other with Demucs (htdemucs, 4 stems).

The music turned out to be a loop: one beat is 0.432 s (139 BPM, or 69.5 half-time), one bar is 1.73 s, and the pattern repeats every 5.18 s and 10.36 s.
Every moment was compared with the same point one and two loops earlier and later. Anything that does **not** repeat is an added sound, not music.
Voice bleed was masked out. Each surviving sound was then checked against the frames on screen at that instant.

Levels are measured against the voice. Times are seconds in the reference.

## The sound bed
| Layer | What it is | Level |
|---|---|---|
| Music | Lo-fi/trap loop: hi-hats and claps on a 0.432 s beat. Intro (0–8.2 s) has no bass. | about **-10 dB under the voice** for the whole video |
| Music drop | 808 bass line comes in at **8.2 s**, exactly on the "2026" reveal (the edit is cut to the drop) | same level |
| Silence | Music and voice cut to dead silence at **61.45–61.9 s**, right before the outro | -61 dB |
| Outro stinger | Loud tonal hit plus logo sound under the Instagram end card | about **+5 dB over the voice** |

## Every sound effect, in order
| # | Time (s) | On screen | Sound | Length | Pitch / band | Level vs voice |
|---|---|---|---|---|---|---|
| 1 | 0.40 | first app-icon card slides in (top row) | short **swish-pop**, rising | 80 ms | broadband, centroid 0.7 → 1.5 kHz | -12 dB |
| 2 | 0.71 | more icons slide in | **downward whoosh** | 190 ms | 6.3 kHz → 0.9 kHz | -16 dB |
| 3 | 1.78 | icon carousel steps | tiny high **tick** | 60 ms | ~5 kHz | -16 dB |
| 4 | 3.29 → 4.07 | "AI is completely going to replace video editors" lockup, hard cut out to "Or" | **riser whoosh**, cut dead on the hard cut | 0.8 s | filtered noise, rising 0.4 → 0.6 kHz body with air | -9 dB |
| 5 | 4.75 | cut to "is it" | short low **thud** | 50 ms | 40–140 Hz, pitch dropping | about -2 dB |
| 6 | 5.38 | "The most common question" lockup starts | **click** plus soft **sub boom** | click + 230 ms | sub 40–100 Hz | -9 dB |
| 7 | 6.02 | "common question" fills in | soft low-mid **swell** | 210 ms | 0.3 → 0.6 kHz | -15 dB |
| 8 | 6.51 | last lockup word lands | **sparkle tick** | 60 ms | 6–16 kHz | -20 dB |
| 9 | 7.64 | "editors / in 2026" | very faint tick (barely audible) | 50 ms | 4 kHz → 0.5 kHz | -24 dB |
| 10 | 8.20 | **"2026"** big reveal | music drop: 808 bass and beat start | — | — | music |
| 11 | 9.17 | app bar pops up from the bottom (ChatGPT, Ps) | tonal **UI pop / bloop** | 290 ms | ~650 Hz tone | -14 dB |
| 12 | 9.75 | Ae / Pr icons join the bar | small **tick** | 90 ms | 2.7 → 0.9 kHz | -21 dB |
| 13 | 13.68 | Ps / Ae / Pr icons come back | high **tick** | 50 ms | 4–16 kHz | -15 dB |
| 14 | 15.54 | hero word **"wrong"** lands | **impact hit**: bright attack falling into a low body | 90 ms (+ tail) | 4 kHz → 135 Hz | about -3 dB |
| 15 | 17.44 + 17.68 | blue **"1" badge** pops | **click**, then punchy **sub boom** 0.25 s later | 70 ms + boom | click 2–12 kHz, boom ~85 Hz falling | about -1 dB |
| 16 | 18.47 | "Video Editing" lockup starts | bright **air swish** | 100 ms | 7–14 kHz, falling | -3 dB |
| 17 | 20.93 | "Design" glass card pops in | **click** plus soft tonal **pop** rising | 220 ms | ~500 Hz → 1.2 kHz | -11 dB |
| 18 | 22.31 | "Programs" card joins | short **tick** | 50 ms | 1–4 kHz | -10 dB |
| 19 | 33.13 | blue **"2" badge** pops | bright **pop/click**, loud | 280 ms | 1–16 kHz | about -2 dB |
| 20 | 34.52 | "Content" word | faint high tick | 100 ms | 6–14 kHz | -18 dB |
| 21 | 36.79 | "driven by uniqueness" completes | **tick** | 70 ms | 2–14 kHz, ~4.8 kHz centre | -14 dB |
| 22 | 37.39 | cut to the "People really only want to watch" lockup | **impact hit** (bright attack falling low) | 100 ms | 4.9 kHz → 360 Hz | about -1 dB |
| 23 | 39.25 | "what is special" lands | high **tick** | 50 ms | 0.6–14 kHz, rising | -8 dB |
| 24 | 41.44 | YouTube video card slides in | tonal **UI pop** | 170 ms | ~870 Hz | -16 dB |
| 25 | 45.62 | YouTube card leaves | low **thump** | 50 ms | falling to ~170 Hz | -4 dB |
| 26 | 50.05 | "I'm going to be taking…" lockup starts | **swish**, falling | 100 ms | 10.6 kHz → 1.9 kHz | -16 dB |
| 27 | 52.0–54.4 | Claude app card in | soft tonal pop (faint) | 300 ms | ~600 Hz | -19 dB |
| 28 | 55.53 | Claude card leaves | **swish down** | 100 ms | 2 kHz → 0.9 kHz | -17 dB |
| 29 | 58.98 | "Comment down below" | **sub drop / boom** | 550 ms | 40–110 Hz, falling 110 → 55 Hz | about 0 dB |
| 30 | 61.45–61.9 | before the outro | **dead silence** (music and voice cut) | 0.45 s | — | — |
| 31 | 61.98 + 62.22 | Instagram logo end card | **outro stinger**: two tonal hits plus logo sound, tail to ~63.5 s | ~0.8 s + tail | 60 Hz – 1 kHz, tone ~300 Hz | about +5 to +11 dB |

## The rules this editor follows
1. **Plain running captions (single white words) get no sound.** In the whole video, not one plain word has an effect. Sounds only go on *designed* moments.
2. **Lockup starts** (the mixed-font titles) get a **click or swish**: #6, 16, 26. Some get a soft sub boom under the click (#6).
3. **Lockup exits with a hard cut** get a **riser** that stops dead on the cut (#4).
4. **Hero words that hit hard** ("wrong", "People really…") get an **impact**: a bright attack that drops into a low body, at about voice level (#14, 22).
5. **Badges** (the numbered diamonds) get the strongest treatment: **click, then sub boom**, at voice level (#15, 19).
6. **Cards and app UI** sliding in get a **tonal UI pop** (~500–900 Hz, 170–300 ms, quiet, -11 to -16 dB). Cards leaving get a **swish or low thump** (#11, 17, 24, 27 in; #25, 28 out).
7. **Small follow-up elements** (extra icons, a second card, the last word of a lockup) get a tiny **tick**, -10 to -21 dB (#3, 8, 12, 13, 18, 21, 23).
8. **The music is structural:** the 808 drop lands on the big "2026" reveal (#10). The track cuts to silence for 0.45 s before the outro, then a loud logo stinger closes the video (#30–31).
9. **Density:** about 30 sounds in 65 s, roughly one every 2 s. Never more than one sound per visual event.

## Notes on confidence
- **Firm** (clear in the audio and tied to a visible event): #1, 2, 4, 6, 11, 14, 15, 16, 17, 19, 22, 24, 25, 29, 30, 31.
- **Faint** (real but quiet, would be felt more than heard): #3, 7, 8, 9, 12, 20, 21, 27.
- Some music hits land near graphics by chance; those were left out because they repeat with the loop.
