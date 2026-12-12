---
name: podcast-short-form-editing
description: >-
  Turn a long podcast, interview or talking-head recording into vertical short-form clips (Reels, TikTok, Shorts) in the house style learned from 14 reference edits. It covers four things. (1) Mining the full transcript for clip-worthy answers. (2) Choosing and shaping the hook. (3) Building the 4-beat script: hook → why → proof/list → turn + payoff. (4) Deciding what to cut and what to keep: dead air, questions, run-ups, tangents. It also says where transitional lines must land, and how captions, hero words and motion inserts follow the script. Use this whenever the user has a podcast episode, interview, YouTube long-form, webinar or raw talking-head footage and wants shorts, reels, clips, highlights, a hook, a "viral moment", a clip script, a cut list or an edit plan. It also applies when they only paste a transcript, or ask "which part should I clip?" or "how do I make this into a reel?".
---

# Podcast short-form editing

This skill teaches how a 30–90 minute conversation becomes a 15–60 s vertical clip that holds attention. The rules come from a frame-by-frame and word-by-word study of 14 professional podcast edits. The full evidence is in `references/examples.md`. The patterns are consistent enough to follow as a recipe, but each rule says *why* it works, so you can bend it when the material needs it.

The job has two layers. Do them in this order, because the visuals are driven by the words:

1. **Script layer:** what is said. Pick the answer, choose the hook, order the beats, and cut everything between the words that carry the point.
2. **Visual layer:** how it is shown. Caption system, hero words, inserts and transitions placed on the script's structure. See `references/visual_layer.md`.

## Workflow

### 1. Get a word-level transcript

You need word timestamps, not just text, because every later decision is a time range.
- If the user gives media: `python3 scripts/transcribe.py <media> <out_dir> [--model medium]` writes `<name>.json` (Whisper, with word timestamps) and `<name>.txt`. Whisper `medium` is noticeably better than `small` on names and numbers. Use it when time allows.
- If the user pastes a transcript without timings, you can still do steps 2–4 on the text. Say that the cut list will be in quotes rather than in timecodes.

### 2. Mine candidate clips

Run `python3 scripts/find_candidates.py <transcript.json> [--min 15 --max 60 --top 15]` for a ranked shortlist. Then read the surrounding text yourself: the script is a heuristic and only points you at likely places. A good candidate is a **self-contained answer**:
- it **opens on a claim** (a verdict, a superlative, a number, or a short countable question);
- it **closes on a quotable restatement of that same claim**.

If you can't find the closing line, it isn't a clip yet. Look further on in the answer, or for the same idea said better elsewhere in the episode.

Prefer answers that are already **a list** (3 skills, 4 sleep levers), **a contrast** (progress vs perfection), **a mechanism + everyday example**, or **a metaphor** ("procrastination wearing an expensive disguise"). These are the passages that give the motion designer something to draw and the viewer a reason to keep watching.

### 3. Choose and shape the hook

The hook is the first sentence, spoken on frame 0, finished within about 5 s, and it holds one "hero word". Use one of the five shapes in `references/hooks_and_structure.md`:
- **answer-first verdict**;
- **"biggest / one thing" superlative**;
- **big number / result first**;
- **short countable host question**;
- **contrarian line**.

Key moves:
- **Drop the interviewer's question** unless it is short and countable ("What are the three sales skills…?"). Without it, the guest's answer plays as a bold claim. This is why so many great clips start with "I think…".
- **Enter late.** Start inside the answer, even mid-sentence, if the first clause is a run-up.
- If the best hook line occurs later in the answer, it is fine to **move it to the front** and let the explanation follow. Check that the logic still reads.

### 4. Build the script (the 4 beats)

| Beat | Share | Content |
|---|---|---|
| Hook / claim | first 5–15 % | one sentence |
| Why | next 15–25 % | one "because / so / let's say" sentence: a mechanism or a relatable situation |
| Proof / list | middle 40–55 % | 2–4 parallel items or examples, 1–2 sentences each |
| Turn + payoff | last 15–25 % | a "but / it turns out / the truth is" turn, then a closer under 2 s that echoes the hook |

Keep the speaker's **own transitional statements**, because they are the clip's skeleton. Each one should start a new shot or graphic:
- "Because…", "So the truth is…" right after the hook;
- "And then…", "Then we get into the third…", "It's also clear that…" between items;
- "But really…", "but it turns out…" at the turn, about 55–75 % in;
- "So those are the big ones…", "That is the power of…" before the payoff.

If the speaker gives no transition, **make one with the edit** rather than inventing words:
- a speaker swap (a second guest's line can bridge);
- a host question;
- a structural graphic (number tiles, a list that becomes a chart).

The editor never adds narration.

Stitching is allowed and common:
- two guests finishing each other's thought;
- a host who bookends a compilation;
- separate moments from one guest joined into one argument.

Every join must be grammatical when read aloud, or must sit on a hard visual cut.

### 5. Decide what to cut and what to keep

**Cut:**
- dead air;
- breaths between phrases;
- "um/uh";
- the question;
- the run-up into the answer;
- tangents (including mid-sentence clauses);
- repeated explanations;
- whole list items that don't earn their time. It's fine to keep a recap that names them.

**Keep:**
- one human stumble if it lands a beat ("this will sound like a giant duh");
- natural fillers *inside* phrases ("like", "you know", "kind of"), but never as the first word;
- rhetorical questions mid-clip ("who do you ask?");
- the speaker's signposts.

**Target pacing:**
- No silence over about 0.35 s, except one deliberate beat before the payoff.
- About 3.3–4.3 words/s for explainers and lists.
- About 2.7 words/s only for emotional or romantic topics that need to breathe.
- First word on frame 0, end card within 0.3 s of the last word.

**Length follows the number of beats:**
- one idea, 15–20 s;
- three or four beats, 30–45 s;
- a multi-guest compilation, up to about 60 s.

To produce a tightened rough cut, write the kept ranges to a JSON file and run `python3 scripts/tighten.py <media> <transcript.json> <ranges.json> <out.mp4> [--max-gap 0.25] [--vertical]`. It removes every inter-word gap longer than `--max-gap` inside the kept ranges and joins everything with short audio crossfades. It also prints the resulting words/s, so you can check the pacing target. The format of `ranges.json` is documented at the top of the script.

### 6. Plan the visual layer

Read `references/visual_layer.md` once the script is locked. In short:
- **Captions:** build the sentence word by word at chest height. Small setup words lead into one big hero word per phrase, in one accent colour, landing 0–8 frames *before* the spoken word.
- **Inserts:** alternate the talking head with full-frame graphics or B-roll every 2–5 s. Cut on transitional statements. Draw lists one item per spoken noun.
- **Payoff:** give the closer the biggest type of the clip, then go to the end card.

## Deliverable

Unless the user asks for something else, give one **clip plan** per clip in this format, so an editor can execute it without re-listening to the episode:

```
## Clip N: "<hook line>"  (<duration> s, <hook type>)
Source range(s): 12:04.3–12:41.0 [+ 31:10.2–31:18.9 joined at "…"]
Why it works: <one sentence: the claim, the payoff, the hero idea>

| Beat | Source time | Kept text (cut words in [brackets]) | Transition / visual |
|---|---|---|---|
| Hook | … | "I think it's self-realization." | talking head, hero word SELF-REALIZATION |
| Why  | … | "So I'm constantly aware of my habits…" | cut to icon list, one item per noun |
| …    | … | … | … |
| Payoff | … | "It's a proactive awareness." | biggest type of the clip → end card |

Cut list: <removed question, run-up, tangent X (mm:ss–mm:ss), pauses > 0.25 s>
Pacing check: <words> words / <speech s> s = <wps> words/s
```

Then give the `ranges.json` and rough cut if you rendered one. When the user asks for several clips, rank them and say in one line why the top one leads.

## Quality check before handing over

- Is the hook one sentence, finished within about 5 s, with a clear hero word? Would it make sense to someone who never heard the question?
- Does the last line restate the hook in sharper form? If the clip ends on an event rather than a conclusion, look for a better out-point.
- Read every join aloud. Does it parse? If not, does it sit on a hard cut?
- Is there no list item that's promised but missing, unless the recap deliberately names it?
- Are pause and pace within target?
- Does each transitional statement land on a shot or graphic change?

## Reference files

- `references/hooks_and_structure.md`: the hook shapes, the beat template, explanation and storytelling techniques, the cut/keep rules and the transition placement, each with real examples. Read it when choosing hooks or ordering beats.
- `references/visual_layer.md`: the caption system, hero words, colour, type, inserts, motion library and timing against the script. Read it when planning the edit.
- `references/examples.md`: all 14 reference scripts, annotated with hook type, beats, cut points and pauses. Read it when you need a model clip close to the user's material.
