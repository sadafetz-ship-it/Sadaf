# Podcast clip genres: what to show, how it moves, how to describe it

The user cuts podcast clips into premium Shorts/Reels in four niches. Each section is taken from a real project in the
repo (branch in brackets), so the numbers are ones the user approved:
- **mental health / education:** "ADHD is a misleading name" (`claude/relaxed-goodall-jg4x8z`,
  `clips/adhd_sensitivity_question/`);
- **marketing / social commerce:** "If I had TikTok Shop now…" (`claude/tender-franklin-r873rs`, `podcast_clip/`);
- **entrepreneur / business history:** "The Playbook", the Blackstone origin story (`ccr-ce004c81-bncl16`, `edit/playbook/`);
- **school days / growing up:** "Education or a gang?" (`claude/modest-curie-4dgklx`, `clip/`).

Shared rules for every genre:
- **Pick the section by scoring each Q→A exchange.** A good section has:
  - a question that opens on frame 0;
  - a curious or searchable topic and an instant emotional reaction;
  - a concrete credential ("presenter for 20 years on TV");
  - a quotable, transferable lesson;
  - an answer that resolves.

  Drop the ones that drift or run long (TikTok Shop clip: 3 candidates scored, one 36 s section chosen).
- **Tighten on silences only:** cut rambles and dead air, keep every word of the question and the pay-off, re-transcribe
  to check, 12 ms crossfades, −14 LUFS.
- **One board per sentence** and **one accent per board** that symbolises the line. The hero word is the payload. The hook
  title is on from frame 0 in the top safe zone. End on the pay-off word: slow push-in, then a 6-frame blackout or a
  short fade. No "save this" recap.
- **The speaker stays on screen** for lip-synced lines: inside a torn-paper photo, a retro TV, a cut-out or full frame.
  Never show the wrong person on a board (freeze a clean frame of the right speaker until they talk).
- **Smooth motion** (`video-motion-study/references/smooth_motion.md`): eased keyframes, shutter-sample motion blur,
  one continuous camera per board, reference-15 transitions only at the 2–3 turning points (defocus cut elsewhere),
  and whooshes at voice level.
- **Real sound files**, peak-synced (`peaks.json`). The free Mixkit set used on the TikTok Shop clip:
  - whoosh_soft 1489, whoosh 1492, whip 3115, riser 790, impact 772, impact_big 2908, boom 563;
  - pop 3005, pop_long 2358, paper 1530, newspaper 386, tape 3102, tick 1061, sparkle 871;
  - click 1125, typing 1376, glitch 2951, scribble 2369; music bed 188, low-passed, at −20 LUFS.
  - Drop the Instagram end "boom ring" when the user asks.

---

## 1. Mental health / education (ADHD clip, Dec 2026)
- **Shape:** host question hook ("I've never heard of the tie between sensitivity and ADHD") → expert reframes a label →
  breaks the term down → counter-examples → verdict ("misleading, confusing… I hate it").
- **Boards that worked:**
  - a Venn of the two ideas, then the link;
  - hourglass/sky for "a long time";
  - an error popup for "not classified correctly";
  - **puzzle pieces + S-curve dashed connectors** for an acronym's full form (one piece lands per spoken word);
  - B/W + red type for "dumb / I hate it";
  - a crowd with one lit person for "not everybody";
  - a CRT/monitor for "attention excess";
  - **see-saw bars** for "attention vs hyperfocus";
  - **wood board + torn photo + tilted white HYPER/ACTIVE. + red dashed zig-zag slash** for a label that doesn't fit;
  - sticky notes sticking on one word at a time.
- **Palette:** warm cream paper / dark warm room, one accent per board (amber; red for refusal).
- **Sound:** paper slides/page turns, a thud on the verdict. Per-word caption sound is now the **keyboard click** (`scripts/key_click.py`), replacing the soft blips and `pop_ui` this clip first used.

## 2. Marketing / social commerce ("If I had TikTok Shop now…", 31.4 s, 9:16)
- **Edit:**
  - multicam from 3 cameras, 16 shots / 5 looks;
  - no angle over 3.0 s, median shot 1.9 s, every cut on a word onset;
  - listener reaction cutaways taken only from moments when that person was silent;
  - a wide two-shot cheat where lips don't matter;
  - a zoom punch on "another level" and a slow push-in on the last line.
- **Design:**
  - dark cinematic studio, **one accent sampled from the studio's own light panels** (#58C4FF / Studio LED Blue
    #2F5BFF); the user picked it from 3 options sampled off the background;
  - setup words in Inter SemiBold, stepping on at onset (grey → white, 30 → 100 %);
  - heroes in Display Black Italic in the accent, blur-in 4 f early (blur 14→0, 106→100 %). The approved later pairing
    was Instrument Serif italic + Anton.
- **Boards (14 shots, all props built in code: paper, tape, Win95 window, CRT, sticky notes, sky desktop):**
  - question → a Win95 "question.exe" dialog that types it;
  - the platform → a retro computer flying up and landing with overshoot, plus a star sparkle;
  - NOW → a stamp with a scribble;
  - platforms → cards sliding in on a red light beam;
  - "Oh my god" → a paper strip unfolding from the middle;
  - "another level" → extruded type, word by word;
  - the "why don't we just START?" idea → a polaroid + sticky note on blue lockers;
  - the credential → **the guest inside a retro TV**, "20 YEARS" counting up, then "on TV.";
  - "repeating over and over" → a paper wall of words;
  - "pick & choose" → sticky notes crossed out or circled on a cutting mat;
  - "different angles" → a grid of camera tiles with the live one boxed red;
  - pay-off → a clip note swinging in on a string (damped ±6°) with REAL ESTATE stamping.
- **Motion:**
  - between shots, a defocus cut (4 f out / 7 f in); hard accents (invert flash, rotate-zoom whip) only into the 3
    turning points;
  - a neon underline drawing on with a glowing tip; 3D paper on the lockers; speaker cut-outs via MODNet matting.

## 3. Entrepreneur / business history ("The Playbook", 39.1 s, **16:9 1920×1080**)
- **Format:** a "secret playbook" hook + a mini-documentary origin story ("when Steve Schwarzman left Lehman Brothers in
  1985… he didn't have… ×3… a strategy so powerful"). Talking head in a suit, skyline behind; 164 wpm.
- **Design:** navy + lime (colours only from the reference), premium UI widgets (step/level timelines, a growth path
  with step widgets, sparkle list). Figma AI images for the period shots:
  - a tower card and the exchange facade;
  - the 1960s trading floor inside a CLASSIFIED frame;
  - the 1985 walk-out card and a trading-floor background.

  **Ghost background words must stay readable** (brighter, lime outline); setup words go on dark pills. Light grade
  "B" (natural colours) was chosen from options A/B/C.
- **Music (the genre's key lever):** dark cinematic piano + strings over a half-time pulse, minor, 85–100 BPM.
  - Cue map: a low hit on the hook ("listen up"), stripped back on "gatekeeping/hidden", drums on the name, stop-hits on
    each "didn't have", a riser into the **drop on the payoff word**.
  - The user's pick: *Succession* main title, with the beat on "playbook". Songs are **added in-app, never baked into the
    export**.
  - Mixer lessons:
    - keep the music at a steady level with slow ramps; fast ducking and stop-hits **sounded like cuts** and were removed;
    - rank the user's own song list for the video;
    - give royalty-free alternatives.
- **Thumbnails:** 3 options in the real room at 1280×720 + 2560×1440, checked at feed size.

## 4. School days / growing up ("Education or a gang?", 42 s cut of a 63 s answer, 9:16)
- **Story shape:**
  - the host's long setup ("coming to America when you were four… low income neighborhoods");
  - the turning point ("the summer after 10th grade");
  - two choices ("double down on education or join a gang");
  - the decision → the pay-off ("accepted to Wesleyan… stable life vs chaos… that was massive").
- **Design:**
  - navy studio (#0B064F / #08090F), accent ice blue #9EC6FF with a periwinkle → ice → white gradient
    (#8D85FF→#9EC6FF→#FFFFFF);
  - **semantic red only for gang / chaos / crime**;
  - Satoshi for titles;
  - captions **Playfair Display Italic setup + Anton hero, words sliding up one by one**;
  - textures: rough cloth, halftone dots, paper.
- **Boards:**
  - hook title "Education / or a gang?" on frame 0;
  - AI pictures of the guest as a child arriving / growing up (cinematic, desaturated, grain);
  - **kinetic type**: blurred "10TH GRADE" rows drifting, a centred "< the summer after 10th grade >" and a glowing
    ice-blue scribble under it;
  - poverty → B/W photo with a tear and warm orbs;
  - a crowd from behind with one lit figure ("who you became");
  - a **VS split** EDUCATION (ice blue) vs GANGS (red), then a **fork diagram** with a "2 CHOICES" chip, each path lighting
    on its word;
  - jail → bars, desaturated, metal slam;
  - **halftone duotone collage** graphics with a scan grid on cut-out objects;
  - a low-angle worn apartment building against blue sky with crows (the user's reference);
  - an outline US map with blue haze on black;
  - stable life vs chaos split card (red/blue flicker);
  - the pay-off with a slow push and a 6-frame blackout.
- **Motion:** measured reference ease-out curves on every animated shot (the user asked for "smooth"); zoom punch 3 % in
  2 f on emotional words; a 3-frame white flash from the question into the answer.
- **Sound:** a tense minimal bed (A) that **switches to a brighter bed (B) on "So I decided"** (same key/tempo, so it
  reads as a turn); pen draw-on ticks for the diagrams; a sub thump on "gang"; electrical buzz on "chaos"; a riser into
  "massive", then a hard cut to silence on the blackout. The user's clean recording replaces the audio, lip-synced.

## 5. Which genre? Quick check
| The clip talks about… | Genre | First board to try |
|---|---|---|
| a condition, a label, how the brain works, therapy | mental health / education | a Venn or acronym puzzle |
| selling, platforms, content, ads, audience | marketing | the platform as a retro prop (computer, TV, Win95 dialog) |
| money, a company, a founder, a decision, an offer | entrepreneur | a hook title + period image card, digit drop, B/W + red |
| a teacher, a grade, a childhood choice, growing up | school days | kinetic "10TH GRADE" type, a VS split or fork diagram |

## 6. Upload description ("description about the type of video")
The user asks for a short blurb about the video's type. Write it like their example (one paragraph, plain words):
> This is an **{genre} Short** {cut from a podcast / in the talking-head style}. In {N} seconds, {speaker + credential}
> {what they explain / argue}, with motion graphics and captions on top. It opens with {the hook in quotes} and ends
> with {the pay-off or CTA}. When you upload, choose the **{category}** category.

- Default length: 3–4 sentences. "Little long" → add the main points and the hook/ending. "Little short half" → 2
  sentences: type + core idea + category.
- **Categories (YouTube):** mental health / school lessons / how-to → **Education**; marketing and entrepreneur →
  **Education** when it teaches, **People & Blogs** for personal stories; school-days nostalgia/funny stories →
  **People & Blogs** or **Comedy** if it's mainly funny.
- Name the speaker only as the clip names them (e.g. "Dr. Sasha Hamdani on The Wellness Process"); don't invent
  credentials.

ADHD clip versions given (for calibration):
- Long: "This is an educational mental-health Short cut from a podcast. In 40 seconds, ADHD specialist Dr. Sasha Hamdani
  explains the link between ADHD and sensitivity on The Wellness Process… When you upload, choose the Education category."
- Short: "This is an educational mental-health Short cut from a podcast, with motion graphics and captions. In 40 seconds,
  ADHD specialist Dr. Sasha Hamdani explains why the name 'ADHD' is misleading: not everyone has an attention deficit or
  hyperactivity, and some people have hyperfocus instead. When you upload, choose the Education category."
