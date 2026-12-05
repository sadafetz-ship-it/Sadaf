# NumoMedia Sample #1 – 30-second edit plan

**Deadline:** 06/12/2026, 11:30 PM. **Submit at:** https://forms.gle/opPYFr4xQ9EZ9CBW6

## Source
- `raw/facecam.mp4` and `raw/gameplay.mp4` are both 1080p60 and about 34:50 long. **They're already in sync**, so the same timestamp works in both files.
- The game is *Schoolboy Runaway*: sneak out of the house without your mom and dad catching you.
- The facecam audio is the voice track. Mute the gameplay audio, or keep it very low for footsteps and ambience.

## Style to match (from "MiniBloxia Sample V1")
- **Captions:** 1–2 words at a time in **KOMIKA AXIS** (`Assets/font/KOMIKAX_.ttf`), white with a thick dark outline, bottom centre. Use a quick scale-pop on each word.
- **Layout:** full-screen facecam for the hook and talking. During gameplay, use full-screen gameplay with the facecam in a **top-left box** (about 30% wide).
- **Cuts:** every 0.5–1.5 s. Remove every breath, pause and "okay". Add punch-in zooms of 110–125% on the facecam at emphasis words.
- **Meme inserts:** 0.5–1.5 s pop-ups (reaction faces, video clips) to land jokes. They can be full-screen or in a box on the gameplay side.
- **Fail moments:** grayscale or red tint, freeze frame, record scratch.
- **Transitions:** whip blur and white flash, with a whoosh SFX on every transition. Use a hard limiter on the master audio (`premiere presets/hard limiter presets`). The pack says the Malice Smooth Editing Pack presets are the important ones.

## The 30 seconds: "Noob tries to escape the house"
The arc is hook → premise → small win (password) → panic → big fail. Each beat below gives source in/out times in seconds.

| # | Edit time | Source (s) | Line | Visual | SFX / extras |
|---|---|---|---|---|---|
| 1 | 0:00–0:04 | 3.5 – 8.2 | "All right boys, so in today's video we are gonna be going from a noob all the way to a pro" | Full facecam with a punch-in on "noob" and "pro". Flash cut to the game title screen (gameplay 0–5 s), plus a big **NOOB → PRO** title card in KOMIKA | `sfx/intro/Big Whoosh.wav`, `sfx/generic/Anime Shine Sound Effect.mp3` on the title |
| 2 | 0:04–0:08 | 12.7 – 19.9 (cut "but let's like") | "everybody and their grandma… I spent $6 on it… that is like two bags of hot Cheetos" | Facecam, zoom on "$6". Hot Cheetos image pop on "Cheetos" | `sfx/meme type/cha ching-sound effect (download).m4a` on "$6", `sfx/generic/Pop Up 2.wav` on the image |
| 3 | 0:08–0:12 | 33.5 – 39.6, then 45.4 – 49.4 | "we're inside a house and we need to escape… we can not get caught" | Gameplay full-screen (bedroom/window) with the facecam box. Red arrow (`media/arrow red white stroke 2.png`) at the window on "escape" | `sfx/generic/Boost.mp3`, then a low suspense hit on "caught" |
| 4 | 0:12–0:19 | 110.2 – 111.9 → 118.6 – 121.9 → 159.8 – 164.2 → 169.5 – 172.8 | "What is the password?" → "Hint: Andrew plus year of birth" → "2000… did not work" → "2001… 2002… oh my gosh I actually got in" | Zoom into the login screen (the "Andrew" box is readable on screen). Speed-ramp the typing. Red X (`media/CROSS WRONG RED X.png`) on the failed try, then a white flash and full-screen facecam celebrating on "got in" | `sfx/meme type/Windows XP Error.m4a` on the fail, `sfx/generic/correct-answer-tone-2870.wav` and `sfx/generic/ANIME WOW.mp3` on success |
| 5 | 0:19–0:23 | 175.2 – 180.7 | "Wait… I hear footsteps… I need to go in my bed… okay there we go, I'm studying" | Heavy zoom on the facecam and the screen darkens, then gameplay of him diving into bed. Hold 0.3 s on an innocent face for "I'm studying" | `sfx/meme type/Heart Beat [SOUND EFFECT].m4a` under "footsteps", `sfx/funny/- Vine boom sound effect.mp3` on "studying" |
| 6 | 0:23–0:30 | 616.4 – 619.8 → 637.1 – 640.2 → 691.8 – 695.5 | "Oh no, my mom's suspicious" → "You're telling me I gotta mop the floor now?" → "Bro, my dad is literally beating me with a belt. That is crazy." | Show the game subtitles ("Was someone here?" ≈617 s, "…make sure the floor shines!" ≈640 s). On "belt", go grayscale, freeze frame, shake and zoom on his face. End on the face with the caption **"NOOB."** | `sfx/funny/record scratch stop.mp3` before the belt line, `sfx/meme type/BRUH - SOUND EFFECT.mp3` on the freeze, `sfx/meme music/naruto-sad-music-instant.mp3` for the last 2 s |

**Music:** a "playful" or "good vibe" track at about –22 dB under the voice. Try `music/good vibe/ES_Sneaky Fingers - Håkan Eriksson.mp3`, which suits the sneaking theme. Cut the music dead at the record scratch in beat 6.

## Backup lines if you need to swap a beat
- **51.0 – 54.6:** "Wait, what the heck? Why do I hear people screaming? Is that my friend, bro?"
- **298.2 – 316.2:** dad comes in. "Oh no bro, I'm gonna get cooked… my dad is actually trying to find me." On screen: "Why the heck is the door open?!" and "Drop what you're doing, our son is trying to escape again."
- **1399.7 – 1414.7:** "I forgot to turn off the light… now we got to run three laps around the house."
- **1855 – 1879:** "Who turned on the air conditioner? … I gotta do 20 squats."

## Finishing checklist
- Export 1920×1080 at 60 fps (H.264, 15–20 Mbps), about 30 s long.
- Loudness: voice peaks around –6 dB, with the limiter at –1 dB on the master. SFX shouldn't drown out words.
- Check that captions are synced word by word and that no caption covers the facecam box or game subtitles.
- Watch it once with the sound off (are the captions and visuals readable?) and once with your eyes closed (does the audio flow?).

## v3 additions (see `numomedia_storyboard.jpg`)

### Cold open (0:00–0:02)
1. **0:00–0:01:** flash the ending first. Use the grayscale belt moment (source 691.8–695.5 s, about 1 s of it): "…beating me with a belt", with the suspicion meter at **MAX**. Add a bass hit and cut the BRUH short.
2. **0:01–0:02:** VHS rewind. Use chromatic split, scanlines and a "◀◀ REWIND" label, with **"HOW DID WE / GET HERE?"** in gradient text. Add a tape-rewind sound and a record scratch, then go straight into "All right boys…".
3. To stay at about 30 s, trim each later beat by about 0.1–0.2 s. The intro and Cheetos beats have the most room.

### Suspicion meter (gameplay section, top-right)
- **Style:** a dark rounded box with a white outline and the label "SUSPICION". The bar fills green → yellow → red, with the % shown beside it.
- **Values:**

  | Beat | Meter |
  |---|---|
  | escape | 10% |
  | not get caught | 20% |
  | password | 20% |
  | wrong password | 30% |
  | footsteps | 65% |
  | "I'm studying" | 45% (drops: he fooled them) |
  | suspicious | 80% |
  | mop the floor | 95% |
  | belt | MAX |

- **Animation:** animate the bar's width between values over 6–8 frames with easing, and add a tick SFX (`sfx/generic/icon_01.wav`) on each rise. At MAX, flash the box red and shake it.
- **How to build it in Premiere:** two rectangles in Essential Graphics. The fill uses a gradient, with a crop or mask on its width that you keyframe. The % is a text layer that you change at each beat.

## v4 decisions
- **Captions:** each line has one key word in the yellow→orange gradient, and the other words are cyan→blue. **NOOB is always red.** Single-word captions became two words: TO **ESCAPE**, THE **PASSWORD?**, OR **2002?**, HEAR **FOOTSTEPS**, MOM'S **SUSPICIOUS**.
- **Text behind the head:** "ALL RIGHT / **BOYS**" (panel 3) and red "NOOB" (panel 4). Scale the facecam to about 70–80% over a blurred, enlarged copy of the room so the words show around his head.
- **Arrow: A4 Spotlight (panel 8).** Darken the gameplay to about 20% brightness except a soft oval on the right-hand window, which is the only one fully visible past the facecam box. In the 1280×720 frame, the oval is centred near x 815, y 215. A large pack arrow (`arrow red white stroke 2.png` with a white stroke and drop shadow), angled 40°, comes in from the lower left and stops with its tip on the window's lower-left corner. "THE WAY / **OUT!**" sits to the right. Animation: the spotlight closes in over 6 frames, then the arrow slides in and overshoots slightly.
- **Cross: X2 "DENIED" stamp (panel 11).** A red double-border stamp with rough ink texture, rotated –12°. It slams down from 130% to 100% scale in 3 frames, with a stamp thud and the Windows XP error sound, plus a small shake.
- **Hot Cheetos bag (panel 7):** pops in on the right, tilted about –10°, with a white outline. Use a real PNG in the edit.

## Clean clip list (bad takes removed)
These are the storyboard clips with restarts, false starts, fillers and pauses removed. Times are seconds into `facecam.MP4` / `gameplay.mp4`, which are in sync. They total about 35 s, so trim about 5 s in the final edit; "everybody and their grandma" and "does that work?" are the easiest to drop.

| # | Source in → out (s) | Layout | Line |
|---|---|---|---|
| 1 | 693.06 → 694.45 | facecam full | Cold open: 'literally beating me with a belt' |
| 2 | 4.14 → 7.98 | facecam full | All right boys, so in today's video we are gonna be going for a noob all the way to a pro |
| 3 | 12.20 → 13.90 | facecam full | Everybody and their grandma has been playing this game |
| 4 | 14.28 → 15.80 | facecam full | And I spent $6 on it |
| 5 | 18.20 → 19.66 | facecam full | Bro, that is like two bags of hot Cheetos |
| 6 | 33.46 → 34.90 | gameplay + facecam box | Basically we're inside of a house |
| 7 | 36.44 → 38.20 | gameplay + facecam box | we need to escape outside |
| 8 | 45.36 → 46.72 | gameplay + facecam box | So we can not get caught |
| 9 | 110.08 → 111.10 | gameplay + facecam box | What is the password to this thing? |
| 10 | 118.38 → 121.25 | gameplay + facecam box | Hint: Andrew plus year of birth |
| 11 | 159.80 → 161.00 | gameplay + facecam box | So I'll start with 2000 |
| 12 | 162.16 → 162.62 | gameplay + facecam box | Does that work? |
| 13 | 163.12 → 163.95 | gameplay + facecam box | Okay, that did not work |
| 14 | 164.78 → 166.05 | gameplay + facecam box | Let's do 2001 |
| 15 | 169.60 → 170.62 | gameplay + facecam box | 2002? |
| 16 | 170.62 → 172.00 | facecam full | Oh my gosh, I actually got in! |
| 17 | 176.96 → 178.94 | facecam full | Wait, I hear footsteps. Oh my gosh, I need to go in my bed |
| 18 | 179.30 → 180.16 | gameplay + facecam box | Okay there we go, I'm studying |
| 19 | 617.62 → 619.05 | gameplay + facecam box | Oh no, my mom's suspicious |
| 20 | 637.34 → 640.05 | gameplay + facecam box | You're telling me I gotta mop the floor now? |
| 21 | 691.24 → 691.72 | facecam full | Bro, |
| 22 | 692.56 → 695.25 | facecam full | why'd my dad is literally beating me with a belt. That is crazy. |

**Removed takes:** first "All right boys"; "now listen to that" ×2; "But let's like two hot Cheetos out" (false start); first "and we need to,"; "Yup, wait a minute… did my mom hear?"; first "my mom thinks of it"; first "why'd my dad"; "okay?" fillers and pauses over about 0.3 s.

**Premiere:** File → Import → `clean_rough_cut_premiere.xml`. When Premiere asks for the media, point it at `facecam.MP4` and `gameplay.mp4`. V1 is gameplay, V2 is facecam and A1 is the facecam mic.

## v5: no cold open, lighter cuts (replaces the clip list above)
The video now **starts on "All right boys"**. The cold-open belt flash and the rewind are removed, and the belt moment stays only as the ending. Only real bad takes are cut (restarts and false starts). Natural pauses and gameplay are left running, including about 2 s of password typing before "2002?", so it plays like a gaming video. **Length: about 39.7 s.**

| # | Source in → out (s) | Layout | Line |
|---|---|---|---|
| 1 | 4.14 → 8.00 | facecam full | All right boys, so in today's video we are gonna be going for a noob all the way to a pro |
| 2 | 12.20 → 15.85 | facecam full | Everybody and their grandma has been playing this game, okay? And I spent $6 on it |
| 3 | 18.10 → 19.66 | facecam full | Bro, that is like two bags of hot Cheetos |
| 4 | 33.40 → 34.95 | gameplay + facecam box | Basically we're inside of a house |
| 5 | 36.40 → 38.25 | gameplay + facecam box | and we need to escape outside |
| 6 | 45.30 → 46.75 | gameplay + facecam box | So we can not get caught |
| 7 | 110.08 → 111.15 | gameplay + facecam box | What is the password to this thing? |
| 8 | 118.30 → 121.30 | gameplay + facecam box | Hint: Andrew plus year of birth |
| 9 | 159.70 → 167.00 | gameplay + facecam box | So I'll start with 2000, okay? Does that work? Okay, that did not work. Okay, let's do 2001… (typing) |
| 10 | 169.30 → 170.62 | gameplay + facecam box | (typing) 2002? |
| 11 | 170.62 → 172.00 | facecam full | Oh my gosh, I actually got in! |
| 12 | 176.90 → 179.30 | facecam full | Wait, I hear footsteps. Oh my gosh, I need to go in my bed. |
| 13 | 179.30 → 180.25 | gameplay + facecam box | Okay there we go, I'm studying. |
| 14 | 617.55 → 619.05 | gameplay + facecam box | Oh no, my mom's suspicious |
| 15 | 637.30 → 640.10 | gameplay + facecam box | You're telling me I gotta mop the floor now? |
| 16 | 691.20 → 691.72 | facecam full | Bro, |
| 17 | 692.56 → 695.25 | facecam full | why'd my dad is literally beating me with a belt. That is crazy. |

If it needs to be closer to 30 s, drop these whole lines instead of tightening the gameplay: "Everybody and their grandma… okay?" (about 2 s), "Does that work?" (about 1 s), "Basically we're inside of a house" (about 1.5 s) and "Bro," before the belt line (about 0.5 s).

## Extra SFX (`sfx_extra/`, cut from the reel you sent)
| File | Length | Use it on |
|---|---|---|
| `bamboo_hit.wav` | 0.8 s | **"I'm studying"**: the awkward, innocent beat (replaces the vine boom) |
| `bone_crack_1.wav` / `bone_crack_2.wav` | 0.6 s | **"beating me with a belt"**: land it right on "belt", under the record scratch |
| `character_gone.wav` | 0.75 s | **"I need to go in my bed"**: as he dives into bed and vanishes from the door's view |
| `critical_point.wav` | 2.1 s | **"Oh no, my mom's suspicious"**: under the suspicion meter jumping to 80% |
| `done_bell.wav` | 1.7 s | Same as `sfx/funny/Done Bell.mp3` in the pack. Optional on **"I actually got in!"** |
| `outro_hit.wav` | 1.8 s | Spare, for the final **"NOOB."** end card if the BRUH feels weak |

These came from a screen-recorded reel, so they're slightly compressed. Keep them at about –6 dB under the voice.

## Your PNG assets (`png_assets/`, backgrounds removed)
| File | Panel / moment | Animation |
|---|---|---|
| `game_cover.png` | 3: "NOOB TO PRO" title | Card swings in from the left, tilted 6° |
| `cheetos_bag.png` | 5: "two bags of hot Cheetos" | Pop 0→110→100% on the right, small wobble |
| `balaclava_hacker.png` | 8: "What is the password?" | Slides in from bottom-right |
| `troll_hacker.png` | 10: "2002?" | Pops in with a grin just before "I got in" |
| `lol_scream_face.png` | 12: "I hear footsteps" | Pop + shake, under the heartbeat |
| `homer_pretend_study.png` | 13: "I'm studying" | Framed meme card, tilted, with the bamboo hit |
| `mop_lady.png` | 15: "mop the floor?" | Slides up from the bottom-right |
| `game_icon.png` | Spare (end card / corner bug) | – |

Notes:
- The game cover is low-res (190 px wide). Keep it small, or run it through Upscayl (in the asset pack, `software/upscayl`) first.
- The mop-lady image came from a stock site and may carry a faint watermark. It's fine for a test edit.
- There's still no belt or angry-parent image for the ending. The grayscale freeze, bone crack and red "NOOB." carry that moment fine without one.
