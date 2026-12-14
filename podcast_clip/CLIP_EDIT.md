# Clip: "If I had TikTok Shop now…" (31.4 s, 1080×1920, 30 fps, −14 LUFS)

File: `tiktok_shop_clip_multicam.mp4`

## Why this section
I scored every Q→A exchange in the 3:55 podcast against what a strong short needs: a question that opens on frame 0, a high-curiosity topic, an emotional reaction, a concrete credential, a transferable lesson, and an answer that **resolves**.

| Candidate | Source | Verdict |
|---|---|---|
| "How much time did you have in these live segments?" | 16.6–71.9 | Good story (overnight shows, selling "all the garbage"), but 55 s long and the answer drifts before it lands. |
| **"What do you think social shopping looks like now… TikTok Shop?"** | **84.1–120.1** | **Chosen.** The question is trending and searchable. The reaction is instant ("Oh my god… another level"). The credential is strong ("presenter for 20 years on TV"), the lesson is quotable ("repeat the features and benefits… hit it from different angles"), and it ends on a clean conclusion ("that's what I carry now into real estate"). |
| "How does instant gratification compare to luxury real estate?" | 122.7–234.9 | The question is long (47 s) and the answer becomes a client anecdote with no clear payoff. |

**Tightening (4 audio segments, each cut on a silence and checked by re-transcription):**
- I removed the 2.3 s ramble "I know, I actually was, it was funny" (96.2–98.5).
- I removed the 0.7 s dead air after "I mean…" (103.05–103.72).
- I removed "but, you know, it's, um" (105.84–107.54).
- I kept every word of the question and of the conclusion.

## Multi-camera edit: 16 shots, 5 looks, from 3 physical cameras

| # | Clip time | Look | Source | Words |
|---|---|---|---|---|
| 1 | 0.00–2.58 | Host CU | 84.08 | What do you think if you had your eye on social shopping |
| 2 | 2.58–4.66 | Host tight punch-in | 86.66 | today? What that looks like now in the |
| 3 | 4.66–6.32 | Guest CU, listening reaction | 150.60 | age of social, with whatnot |
| 4 | 6.32–7.69 | Host CU | 90.40 | and TikTok Shop? Have you seen this? |
| 5 | 7.69–9.16 | Guest CU | 91.77 | Oh my god, if I had |
| 6 | 9.16–12.12 | Guest tight + zoom punch on "another level" | 93.24 | TikTok Shop now… another level. |
| 7 | 12.12–14.40 | Guest CU (hides the jump cut) | 98.50 | Somebody the other day was like, why don't we just start doing this |
| 8 | 14.40–15.66 | Host CU, listening reaction | 95.95 | TikTok thing, and I'm like, |
| 9 | 15.66–16.67 | Guest tight | 102.04 | I don't know, I mean… |
| 10 | 16.67–18.79 | Guest CU (hides the jump cut) | 103.72 | I've been a presenter for 20 years on TV. |
| 11 | 18.79–21.61 | Guest tight (hides the jump cut) | 107.54 | You have to keep repeating the features and benefits over and over again |
| 12 | 21.61–23.75 | Wide two-shot, framed on a blurred fill | 73.00 | in a different capacity, in a different way. |
| 13 | 23.75–25.51 | Guest CU | 112.50 | And you have to pick and choose what those features and |
| 14 | 25.51–26.69 | Host CU, listening reaction | 24.80 | benefits are, and then |
| 15 | 26.69–28.51 | Guest tight | 115.44 | continue to hit it from different angles. |
| 16 | 28.51–31.35 | Guest CU, slow push-in to the end | 117.26 | And that's what I carry now into real estate. |

- No angle holds longer than 3.0 s, and the median shot is 1.9 s. Every cut sits on a word onset.
- Shots 1–2, 4–16 are in lip sync with their source. Shots 3, 8 and 14 are reaction cutaways of the listener, taken from moments when that person was silent.
- Shot 12 is a wide-angle cheat. In the source the guest is talking at that moment, so her lips are not synced to these words, but she is small in the frame.

## Premium short-form style (premium-short-form-editor skill)
- **World:** dark cinematic studio. **Accent:** #58C4FF electric blue, picked to match the studio's blue light panels. It is the only accent colour.
- **Type:** the setup words use Inter SemiBold. Each one steps on at its spoken onset, going from 30% to 100% opacity and from grey to white.
- **Hero words:** set in Inter Display Black Italic in the accent colour. Each blurs in 4 frames before it is spoken (blur 14→0, scale 106→100%). The heroes are SOCIAL SHOPPING, NOW, SOCIAL, WHATNOT, TIKTOK SHOP, ANOTHER LEVEL, START, PRESENTER, 20 YEARS, REPEATING, PICK & CHOOSE, ANGLES and REAL ESTATE.
- **Hook title:** on from frame 0, in the top safe zone: "20 years selling on live TV / on TikTok Shop".
- **Motion:** every shot settles from 106% to 100% over 0.5 s with a cubic ease-out, and opens with a 4-frame defocus-in. There is a zoom punch on "another level" and a slow push-in on the final line.
- **Audio:** 12 ms crossfades at the joins, loudnorm to −14 LUFS, and a 0.25 s fade at the end.

## Files
- `tiktok_shop_clip_multicam.mp4`: the finished clip.
- `clip_words.json`: word-by-word timings in clip time.
- `captions.ass`: the caption track, which you can edit and re-burn.
- `TRANSCRIPT_AND_ANGLES.md`: the full podcast transcript, word by word, plus the shot and angle map.
- `full_transcript_words.json`: the raw word timings.
- `frame_by_frame/`: 2 fps labelled contact sheets of the full podcast, plus a one-frame-per-shot overview.
- `build.py`: rebuilds the clip from `src.mp4` with ffmpeg.

## v2: raw clip, clean audio (`tiktok_shop_clip_raw_clean_audio.mp4`)
- **Video:** the same cut and the same 16 camera-angle changes as v1, with no captions, no title and no effects (no settle zooms, punch or blur). The wide shot is now a plain vertical crop of the wide camera instead of the blurred-fill frame. To render it: `python3 build.py out.mp4 --raw`.
- **Audio,** matched to the reference video `hb_1797166370606.mp4`:
  - Removed: the 13–15.4 kHz whine (11 kHz low-pass), broadband hiss (FFT denoise, 24 dB), and rumble below 75 Hz.
  - Tone: the source was thin and harsh. I added body (+5 dB at 170 Hz, +7 dB at 330 Hz) and cut the harshness (−5 dB at 1.5 kHz, −7 dB at 3 kHz, −3 dB at 6 kHz), then de-essed.
  - Room bleed: a soft gate lowers it between words.
  - Level: gentle compression, then loudness raised from −31 dB RMS to −14 LUFS, the same range as the reference.

## v3: echo removed (`tiktok_shop_clip_raw_no_echo.mp4`)
Same raw multi-camera cut as v2, with no captions or effects.

**Diagnosis:**
- Both stereo channels are identical, so there is no cleaner mic to switch to.
- There is no discrete slapback delay.
- The echo is room reverberation plus the other mic picking up the voice.

**Dereverberation,** run on one continuous stretch of source audio (80–125 s) before cutting, so the cuts add no edge artifacts:
1. `wperun.py`: WPE (Weighted Prediction Error) dereverberation, with 24 taps and a delay of 3.
2. `dereverb.py`: late-reverb suppression. It assumes an 0.8 s room decay, treats sound arriving more than 50 ms after the voice as echo, and lowers it by up to 18 dB using Wiener-style gain smoothing.
3. Then the v2 tone EQ, de-esser, a soft gate between words, compression, and −14 LUFS.

**Result:**
- The number of clean word endings went from 9 to 37. Echo no longer smears each word into the next.
- Re-transcription is word-perfect.

**Tested and rejected:** DeepFilterNet3. It garbled the host's question.

## v4: stronger echo removal (`tiktok_shop_clip_raw_no_echo_v2.mp4`)
After v3, echo could still be heard throughout. v4 replaces the dereverb stage with an AI model built for the job:

1. **anvuew BS-RoFormer dereverb**: weights from Hugging Face `anvuew/dereverb_bs_roformer`, loaded in PyTorch weights-only mode. It keeps the model's "noreverb" stem. It was run on source 80–125 s after raising the level by 14 dB (`bsr_dereverb.py`).
2. Late-reverb suppression (`dereverb.py`, T60 0.6 s, floor −12 dB).
3. `finalize_audio.py`: cut the 4 segments, voice EQ, gentle 2:1 compression, then a downward expander between words (up to −18 dB). After that, a **fixed gain** to −14 LUFS plus a limiter. The earlier adaptive loudnorm squeezed the gaps back up and so brought back some of the room sound.

**Checks:**
- In a test with heavy artificial reverb, the model made the gaps between words cleaner than the original dry recording.
- In the clip, the room sound between words is down about 6 dB from the original audio.
- Transcription of the result is word-perfect.

**Tested and rejected:** Resemble Enhance (blocked: its checkpoint would have had to run code from the file to load) and the Reverb_HQ ONNX model (its output depends on input level, and its original settings weren't available).
