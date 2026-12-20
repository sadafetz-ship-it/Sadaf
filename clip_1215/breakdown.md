# Iconic Sales clip: frame-by-frame breakdown, clip analysis and edit

**Deliverable:** `clip_final.mp4`, 49.5 s, vertical 1080×1920, 30 fps, 15 shots, 5 camera angles, loudness −14 LUFS.
**Skill:** premium-short-form-editor (clip selection, cut placement and shot motion).

## 1. The source, analysed frame by frame

- **File:** 1600×720 with a −90° rotation flag, so the picture is stored sideways. The real picture is a 1280×720 landscape frame inside black bars. It was rotated 90° counter-clockwise and cropped to `x=160, w=1280` to get an upright master.
- **Method:** every one of the 2,961 frames was compared with the one before it (HSV-histogram correlation and mean pixel difference). Normal frame-to-frame motion has a median pixel difference of 0.6. The three real cuts score 51–56, and nothing else scores above 7.

| Shot | Frames | Time | Camera | What happens |
|---|---|---|---|---|
| 1 | 0–17 | 0.00–0.60 | Guest, medium | tail of the previous answer |
| 2 | 18–317 | 0.60–10.60 | Interviewer, medium side-on (facing right) | "Yeah, absolutely. And what makes Iconic Sales special? What is the unique value proposition…" At 9.7–10.55 s she is **silent and listening**, so it can be used as a reaction shot |
| 3 | 318–2736 | 10.60–91.23 | Guest, medium (facing left, distillery and glass doors behind) | the whole 80 s answer in **one unbroken locked-off shot**. People walk behind him; he doesn't move much |
| 4 | 2737–2960 | 91.23–98.79 | Interviewer, medium | next question ("And how long have you been building this?…") |

**What this means:** there are only **2 real cameras**, and the guest's answer has no cuts at all. Multiple angles in the guest section therefore have to come from **crops of the 1280×720 master** (wide, medium and close), which is how editors cut multicam podcasts. The real interviewer camera covers the question and gives one clean reaction insert.

### Angles used (crop of the 1280×720 master, then scaled to 1080×1920)

| Angle | Zoom | Centre (x, y) | Look |
|---|---|---|---|
| INT_WIDE | 1.00 | 560, 360 | interviewer with mic, T-shirt logo, window |
| INT_CLOSE | 1.45 | 650, 300 | face and mic, with space in front of her face |
| GST_WIDE | 1.00 | 600, 360 | guest, lanyard, bar behind |
| GST_MED | 1.30 | 615, 330 | head and shoulders |
| GST_CLOSE | 1.65 | 620, 300 | tight face, space in front of his face |

## 2. Clip analysis: what a good clip needs, checked against this transcript

| A good clip… | Full answer (11.9–90.6 s) | Chosen cut |
|---|---|---|
| opens on a question that hooks | the question is good, but the answer then spends 15 s on backstory ("ever since I went solo… rebranded…") | starts on "**What makes Iconic Sales special?**" and goes straight to "The main premise is…" |
| has one clear idea | system you own vs. agency fees you rent | kept |
| has concrete numbers or a picture | "$1 in → $3, $5, $10 out"; "90 to 120 days" | kept the $ line. Cut the duration aside because it breaks the flow into "you are the owner" |
| builds with rhythm | "You own the playbook. You own the copy. You own the lists. You own everything…" | kept whole; it's the strongest passage |
| ends on a payoff | "That's when you hire somebody, when you have a working system." | ends on that line, in close-up |
| runs 30–60 s | 79 s of answer | 49.5 s total |

**Cut out:** the backstory (11.9–27.4 s), "obviously", a 2 s hesitation, "and implement once", "as long as you operate it properly, meaning", "and that is the promise and the value of implementing a system", "which usually takes like 90 to 120 days, depending on how complex the system is", and dead air. Each jump cut is hidden by **a change of angle** at the same moment.

The interviewer's "And" runs into "what" with no gap between them, so the clip starts at 2.28 s with a 40 ms fade-in. Whisper then reads the opening as a clean "What makes…".

## 3. Edit decision list (the final clip)

| # | Clip time | Source | Angle | Words |
|---|---|---|---|---|
| 1 | 0.00–3.13 | 2.28–5.40 | INT_WIDE | What makes Iconic Sales special? |
| 2 | 3.13–7.43 | 5.40–9.70 | INT_CLOSE | What is the unique value proposition that you offer to your clients at the moment? |
| 3 | 7.43–13.97 | 27.80–34.32 | GST_MED | The main premise is we build outbound sales systems and implement them in your companies, |
| 4 | 13.97–17.37 | 34.74–38.14 | GST_CLOSE | with the power of AI, where instead of |
| 5 | 17.37–20.37 | 40.16–43.16 | GST_WIDE | continuously paying for agency fees, |
| 6 | 20.37–23.20 | 43.60–46.44 | GST_MED | you have a system that you implement, pay for it once, |
| 7 | 23.20–25.77 | 47.52–50.08 | GST_CLOSE | and you can keep it for as long as it works. |
| 8 | 25.77–30.37 | 54.34–58.94 | GST_WIDE | You build a system, you put in $1, and you get $3, $5, $10 out, |
| 9 | 30.37–32.30 | 65.26–67.20 | GST_MED | whereas at the end of that process, |
| 10 | 32.30–33.17 | 73.12–73.98 | GST_CLOSE | you are the owner. |
| 11 | 33.17–36.90 | 74.26–78.00 | GST_MED | You own the playbook. You own the copy. You own the… |
| 12 | 36.90–37.67 | picture 9.78–10.55 / sound 78.00–78.77 | INT_CLOSE (reaction) | …lists. (guest audio continues under the interviewer listening) |
| 13 | 37.67–43.00 | 78.77–84.10 | GST_WIDE | You own everything that relates to that process, |
| 14 | 43.00–46.20 | 84.40–87.60 | GST_MED | and then you can decide whether to hire somebody, right? |
| 15 | 46.20–49.47 | 87.60–90.95 | GST_CLOSE | That's when you hire somebody, **when you have a working system.** |

**Rhythm:** the angle changes every 3.2 s on average (0.8 to 6.5 s) and the same angle never plays twice in a row. The guest's longest single angle is 6.5 s.

**Shot motion (from the skill):** every shot settles from 104% to 100% over 12 frames with an ease-out. The reaction insert has no settle, so it reads as a "live" cutaway.

**Cut points:** each audio cut was placed in a silence found by 20 ms RMS energy analysis, not just on Whisper's timestamps, with 8 ms fades at every jump. The finished clip was transcribed again to check it: every word is intact and none is doubled.

## 4. Files

- `clip_final.mp4`: the clip.
- `transcript.md` / `transcript.json`: the full word-by-word transcript of the source.
- `edl.json`: the edit (angles and segments); change it and re-render with `python3 render_clip.py edl.json source.mp4 upright.mp4 out.mp4`. `upright.mp4` is rebuilt with `ffmpeg -i source.mp4 -vf "transpose=2,crop=1280:720:160:0" -c:v libx264 -crf 10 -g 1 -an upright.mp4`.
- `contact_sheet_source.jpg`: the source at 1 frame per second. `shots_final.jpg`: one still from each of the 15 shots.

**Next step if you want it:** a skill pass with captions (setup words plus one hero word), a warm editorial accent to match the set, and cutaways (a DATA board for "$1 → $3/$5/$10", a TYPE-CARD for "you are the owner").
