# Script analysis: how the 14 edits are written and cut

What was analysed: the edited versions only, the files in `cleaned/all_14/`. For the 9 reels that show raw and edit side by side, only the edited panel was used; the raw footage was ignored. Three sources were combined:
- the word-level Whisper transcripts in `transcripts/`;
- the frame breakdowns in `per_clip_breakdown.md`;
- a cut scan of every edited file (ffmpeg scene detection, threshold 10).

The full source podcasts are not available, so "how it was selected" is worked out from evidence inside the clips:
- sentences that start mid-thought;
- joins that break grammar;
- recaps of items that never appear;
- speaker changes;
- speech rate;
- pause length.

Where something is an inference, it is marked as one.

## 1. The numbers first

| Clip | Length | Words | Words/s | Hook ends at | Longest pause | Speakers |
|---|---|---|---|---|---|---|
| V01 | 19.0 s | 68 | 3.6 | 3.3 s | 0.58 s | 2 (two creators, one argument) |
| V02 | 20.0 s | 60 | 3.3 | one sentence, 18.3 s | 0.36 s | 1 |
| V03 | 17.8 s | 61 | 3.4 | 4.2 s | 0.36 s | 1 |
| V04 | 56.0 s | 209 | 3.8 | 6.8 s | 0.30 s | 4 (host + 3 guests, compilation) |
| V05 | 34.4 s | 127 | 3.7 | 4.5 s | 0.16 s | 1 |
| V06 | 29.4 s | 125 | 4.3 | 1.8 s | 0.20 s | 1, apparently (3 camera angles) |
| V07 | 33.0 s | 109 | 3.3 | 2.5 s | 0.32 s | 2 (one sets the problem, expert answers) |
| V08 | 47.2 s | 164 | 3.5 | 9.0 s | 0.34 s | 2 (two guests, alternating) |
| V09 | 32.0 s | 127 | 4.0 | 2.8 s | 0.54 s | 2 (host question → guest) |
| V10 | 21.1 s | 75 | 3.6 | 5.1 s | 0.32 s | 2 (host question → guest) |
| V11 | 40.5 s | 151 | 3.7 | 2.6 s | 0.46 s | 1 |
| V12 | 19.1 s | 50 | 2.7 | 5.5 s | 0.42 s | 1 |
| V13 | 15.4 s | 50 | 3.3 | 1.4 s | 0.38 s | 1 |
| V14 | 43.6 s | 163 | 3.8 | 2.3 s | 0.24 s | 1 |

What the table says:
- **Speech starts on frame 0 in all 14.** There is no intro, logo, breath or "so…".
- **Speech ends within 0.3 s of the content ending.** The only thing after the last word is the end card.
- **No pause anywhere is longer than 0.6 s, and most clips have none over 0.35 s.**
  - Speaking rate is 3.3–4.3 words/s, against about 2.5–3 words/s for relaxed podcast talk.
  - So the silences, "um"s and breaths between phrases were cut out. Whisper's timings tighten gaps a little, so treat the exact values as approximate; the pattern is clear.
- **V12 (2.7 words/s) is the one deliberately slow edit.** It is an emotional or romantic topic and lets the words breathe. Every list or explainer clip runs at 3.6–4.3.
- **Length follows how many items the point has:**
  - one idea, 15–20 s (V02, V03, V12, V13);
  - 3–4 beats, 30–45 s;
  - a compilation, about 56 s (V04).

## 2. What the hook looks like

The hook is always the very first sentence, spoken on frame 0, and it lasts **1.4–5.5 s**. In 12 of 14 clips it is finished inside 5 s. There are five recurring shapes.

### A. The verdict, stated before any context ("answer-first")
The clip opens on the guest's conclusion as if it were a headline.
- V13 "I think it's self-realization." (1.4 s)
- V14 "I'm a big advocate for boring breaks." (2.3 s)
- V06 "I've got a mind that likes to solve problems." (1.8 s)
- V12 "What makes someone really attractive is not one dimension of something."
- V02, the whole clip being one long verdict sentence.

V13's "I think it's…" is an answer to a question that was cut. You never hear the question, so the answer plays as a bold claim.

### B. A "biggest / only / one thing" superlative
- V01 "I think the biggest challenge for Aussie creators is finding community."
- V04 "If someone said to me what is the one thing that would impact your skin the most — for me it is not enough sleep."
- V14's later pivot, "the biggest lever is to self-test."

Superlatives promise a single takeaway, which suits a short reel.

### C. A big number or result first, story after
- V05 "…posted that first video and did $120,000 in pre-sales in three days."

The clip starts mid-sentence: the first word, "We", is missing or clipped. It jumps straight to the result.
- V08 "I have over 1.2 million followers and when I deleted it… people thought I was spiraling."

Both lead with scale and stakes, then explain.

### D. A question the viewer wants answered (host-voice hook)
- V09 "What's the 30,000 foot view on how to get perfect sleep?"
- V10 "What are the three sales skills that we can use everywhere in our life to get everything we want?"

These are the only clips where the host's question is kept. It works as an on-screen promise ("three skills…"), and the guest's answer is the payoff. The question is short, concrete and numbered where possible.

### E. A counter-intuitive or contrarian line
- V11 "Perfectionism often feels very productive for a lot of us," which is immediately flipped by "So the truth is, perfectionism is often just procrastination."
- V07 "The word glucose to me is overwhelming," a confusion voiced by one person and resolved by the expert.
- V03 "I think as a woman… we are not equal to men," a strong stance.

### Common hook rules
1. **Only one sentence.** The hook is never more than about 2 lines of caption.
2. **It always contains a "hero word"** that the edit blows up on screen: community, sleep, $120,000, boring, self-realization, attractive, productive, glucose, followers.
3. **If the question isn't punchy it is cut, and the answer becomes the hook** (V01, V03, V13, V14). If the question is punchy and numbered, it is kept (V09, V10).
4. **"I think…" or "If someone said to me…" openers are kept.** They signal opinion, which makes the claim feel personal rather than lecture-like.

## 3. How the clip was chosen out of the full podcast (inferred)

The clips show the selection logic clearly, even without the source.

1. **Pick a self-contained answer that has its own conclusion.**
   - Every clip ends on a closing line that restates the hook in a sharper form:
     - V11 "Done is so much better than perfect";
     - V14 "all learning is anti-forgetting";
     - V12 "…intensely vulnerable and sensitive", which closes the "two qualities" idea;
     - V13 "It's a proactive awareness";
     - V02 "…the only thing that it takes to get there is work";
     - V04 "That is the power of red light… because it is for everybody."
   - The editor looks for a stretch that **opens with a claim and closes with a quotable line about the same claim**, and cuts exactly on those two lines.
2. **Throw away the question unless it sells.** The interviewer's long or vague question is removed in most clips. The kept questions (V09, V10) are short and countable.
3. **Start late, inside the guest's answer.** V05 enters mid-sentence ("…posted that first video"). V13 and V01 begin "I think…", which is the first words of an answer. The run-up the guest uses to warm into the point is dropped.
4. **Stitch from more than one moment, or more than one guest, when one answer isn't enough:**
   - **V04** is a compilation: a host plus 3 guests on one topic (skin and red light). The host bookends it, opening with the question framed as a statement and closing with the verdict.
   - **V08** alternates two guests on social media and identity, as if they were finishing each other's thoughts.
   - **V01** uses two creators: one states the problem and the other voices the frustration.
   - **V07** has one woman voice the confusion ("glucose is overwhelming") and the expert explain.
   - **V05** jumps topics: results → mindset → working with AI → "being a creator is the most unfair advantage". At least 4 separate moments are joined (see section 5).
5. **Prefer answers that are already a list or an analogy.**
   - Lists: V09's sleep levers, V10's 3 skills, V11's behaviours plus the 80% rule, V14's study methods vs self-test, V07's starches vs sugars.
   - Analogies and metaphors: V11 "procrastination wearing a very expensive disguise", V08 "on the shelf for everybody else to shop for", V05 "strike oil", V14 "anti-forgetting".

   Lists and metaphors give the motion designer something to draw.

## 4. How the story plays out (the common shape)

Almost every clip follows the same 4-beat arc. The timings are typical for a 20–45 s clip.

| Beat | Share of clip | What is said | Examples |
|---|---|---|---|
| 1. Hook / claim | first 5–15 % (1.5–5 s) | the verdict, superlative, number or question | see section 2 |
| 2. Why / context | next 15–25 % | one "because" or "so" sentence that grounds the claim in a mechanism or a relatable situation | V01 "Because if you think about it, you and I have been doing this for four or five years…"; V14 "neuroplasticity requires alertness, requires focus…"; V07 "glucose is your body's energy"; V04 "by the time we hit our 30s we lose 8% of mitochondrial function…" |
| 3. Proof / examples / list | middle 40–55 % | concrete items, each 1–2 sentences, delivered in parallel grammar | V09 food → screens → wind-down → caffeine; V10 leverage → value → ask; V11 "They seek… they ask… they make the call…"; V13 "I'm constantly aware of my habits… my thoughts… people I hang out with"; V08's emotions comparison and guilt |
| 4. Turn + payoff | last 15–25 % | a "but / it turns out / the truth is" turn, then a short quotable closer that echoes the hook | V14 "It's all fine, but it turns out the biggest lever is to self-test… all learning is anti-forgetting"; V11 "Done is so much better than perfect"; V06 "…a situation that's outside of their control"; V08 "I don't want to be somebody just on the shelf…" |

How the speakers explain their point:
- **Claim → mechanism → everyday example.** The speakers never stay abstract for more than one sentence:
  - V04: mitochondria → "you can't remember someone's name… brain fog" → "power nap under the red light".
  - V07: glucose → "your brain uses it to think, muscles to move" → bread, pasta, rice.
  - V14: neuroplasticity → smartphones → "how much can I remember about that conversation? What was tricky?"
- **Parallel repetition (anaphora).** This makes a list feel like a build:
  - V13 "I'm constantly aware of…" ×3;
  - V09 "you want to have…" ×3;
  - V11 "They seek… they ask… they make… they know…";
  - V14 "requires alertness, requires focus";
  - V05 "My goal is not… My goal is…", "Show me my blind spots, show me my assumptions."
- **Contrast pairs.** Nearly every closer is an X-vs-Y:
  - V11 clarity vs perfection, progress vs perfection, done vs perfect;
  - V13 intuitive vs proactive awareness;
  - V12 resilient/strong vs vulnerable/sensitive;
  - V08 curated vs whole;
  - V02 your conditions vs worse conditions;
  - V06 problem-solving brain vs good problems.
- **Second person ("you").** After the hook, the speaker switches from "I" to "you":
  - V01 "where do you go… who do you ask?";
  - V09 "you want to have your final meal…";
  - V08 "You're literally curating your online persona…".

  The viewer becomes the subject.

How the stories are told (the narrative clips V05, V08, V01, V03):
- **They start at the climax, then go back.** V05 opens with the $120k result, then gives the lesson ("assume it's gonna work") and the method. V08 opens with "1.2 million followers… deleted it… people thought I was spiraling", then explains why.
- **There is no setup about who the speaker is.** That job goes to a lower-third name pill (V05, V08), not the script.
- **They end on identity or values, not events.** V08 ends "I don't want to be somebody just on the shelf…", V03 "I hope it just helps other women", V05 "being a creator is the most unfair advantage".

## 5. What is cut out, and what is left

### Cut
- **All dead air and most breaths.** No gap is over 0.6 s, and speech runs at 3.3–4.3 words/s, end to end.
- **The interviewer's questions**, unless they're short and countable (kept only in V09 and V10).
- **The run-up into an answer.** Clips enter on "I think…" or mid-sentence (V05 starts on "posted").
- **Explanations of individual list items, sometimes entirely.** The clearest evidence is **V09**:
  - the guest's recap says "Food, **light**, wind-down routine, screens off — those are the real big ones";
  - but light never gets its own explanation in the clip (only "screens off" touches on it);
  - so the light section was most likely cut and the recap kept, because the recap is the payoff.
  - **V10** likewise compresses "knowing somebody's leverage" to a single follow-up sentence.
- **Tangents, inside a single sentence.** These joins show where words or clauses were removed:
  - V05 "You're asking it to expose‖ being a creator is the most unfair advantage…": two separate answers joined mid-clause;
  - V08 "…jacking ourselves with so many emotions from the‖ big ones for me are comparison and guilt";
  - V04 "…we can trigger the fibroblast cell, for example,‖ the opportunity to be able to produce collagen…" and "…a mitochondrial dysfunction and‖ it targets something called the mitochondria";
  - V14 "…away from the material‖ We should think, you know…";
  - V11 "you're just stalling, actually having‖ got it done".
- **Swearing.** V06 censors "porn" in its on-screen captions (the audio keeps it).

### Kept on purpose
- **Verbal emphasis and stumbles that add personality:**
  - V05 "sometimes you you will strike oil";
  - V14 "all learning is — and this will sound like a giant duh — but all learning is anti-forgetting" (a false start kept because it lands the closer);
  - V07 "I won't say it" (a laugh beat).
- **Filler words that make speech sound natural:** "like" (V01, V03), "you know" (V14), "kind of" (V04, V13). They are kept inside phrases but never at the start of the clip.
- **The speaker's own signposts** (see section 6). They are the skeleton of the edit.
- **Rhetorical questions:** V01 "who do you ask?", V05 "what are the odds?", V07 "how do you give your body this energy?", V14 "What was tricky?". These create micro-hooks mid-clip.

## 6. Where the transitional statements are, and what they do

All the transitions are **spoken by the speakers**. None was recorded or voiced over by the editor. The editor's job is to **choose cuts that land on these words**, then reinforce them on screen:
- number tiles: V10's "1 2 3" and "3 The Third";
- a hard cut to a graphic: V14 cuts to the navy graphics card on "Let's say…" and "It's also clear that…";
- a highlight box: V11 "So the truth is", V14 "reflection".

They show up in four fixed places:

| Position | Typical phrasing | Examples (time) |
|---|---|---|
| **Right after the hook** (≈2–5 s): claim → reason | "Because…", "So…", "Let's say…", "If you think about it…" | V01 "Because if you think about it" (3.9 s); V14 "Let's say you're trying to learn something" (2.5 s); V07 "So glucose is…" (2.6 s); V11 "So the truth is" (2.6 s); V09 the guest's answer directly after the host's question |
| **Between list items**: item → item | "And then…", "Then we get into the third…", "And also…", "So…", "It's also clear that…" | V10 "And then building value" (≈8 s), "Then we get into the third, which is just ask" (≈15 s); V01 "And also when you have questions" (16.6 s); V14 "It's also clear that reflection…" (11.2 s); V09 "Timing of food…", "Caffeine. So…" |
| **The turn** (≈55–75 % in): reframe | "But…", "But really…", "but it turns out…", "And this is something that we've given up…", "That problem-solving brain thing is interesting because…" | V14 "And this is something that we've given up largely because of our smartphones" (18.8 s), "but it turns out the biggest lever…" (27.3 s); V11 "But really, a lot of the time" (9.7 s); V04 "But if I'm feeling tired" (47.8 s); V06 "That problem-solving brain thing is interesting because" (12.7 s) |
| **Before the closer**: recap → payoff | "So like those are the big ones…", "That is the power of…", "They know that…", "I love the 80% rule…", "all learning is…" | V09 "So like those are the big ones…" (28 s); V04 "That is the power of red light" (51.9 s); V11 "They know that progress beats perfection" → "Done is so much better than perfect"; V14 "all learning is… anti-forgetting" (39 s) |

Rules visible across the set:
1. **A transition always starts a new shot or a new graphic.**
   - Cut points are placed on clause starts, so every "And then / But / So / It's also clear" gets a visual change.
   - Mid-clause cuts exist only for B-roll swaps inside a list (V11's 0.3 s montage, V07's starches list).
2. **When the speaker doesn't give a transition, the edit makes one:**
   - a speaker swap (V01, V08, V04 use another guest's line as the bridge);
   - a hard cut to a graphic that restates the structure (V10's number tiles, V14's list → bar-chart morph, V12's Venn diagram that adds a second circle on "two different qualities").
3. **The closer is always under 2 s of speech and gets the biggest type of the clip:**
   - V11 "Done is… better than perfect";
   - V14 "anti-forgetting";
   - V12 "vulnerable" plus the filled Venn overlap;
   - V13 "PROACTIVE".

   The end card follows within about 0.3 s, so the payoff is the last thing heard.

## 7. Script template distilled from the 14 clips

```
[0.0–3 s]   HOOK      One sentence. Verdict / superlative / number / countable question. Contains the hero word.
[3–8 s]     WHY       "Because / So / Let's say…" + one mechanism or relatable situation.
[8–25 s]    BODY      2–4 parallel items or examples, each 1–2 sentences, same grammar each time
                      ("I'm constantly aware of… / you want to have… / they seek…"). Signpost each item.
[≈60–75 %]  TURN      "But / it turns out / the truth is / and this is something we've given up…"
[last 2–4 s] PAYOFF   Short contrast or coined phrase that restates the hook: "Done is better than perfect",
                      "all learning is anti-forgetting", "proactive, not intuitive awareness".
Cutting:    first word on frame 0; no pause > 0.4 s; drop the interviewer's question unless it is countable;
            enter late (inside the answer); keep one human stumble if it lands a beat; end on the payoff word.
```

## Appendix: scripts with cut and pause markers

`‖t` = a hard visual cut at t seconds in the edited file. `(x.x)` = a pause of x.x s or more (0.35 s+). The text is the Whisper transcript, clipped to the edited length.

### V01
I think the biggest challenge for Aussie creators is finding community. ‖3.9 (0.6) Because if you think about it, ‖5.1 like you and I have been doing this for four or five years. ‖7.3 (0.5) And so far, there's been no spaces for us to connect with anyone. ‖11.7 It's really frustrating because like, where do you go to collaborate with other creators? (0.4) And also ‖16.8 when you have questions, like, who do you ask? ‖18.9

### V02
Whatever reasons that we usually give ourselves in the beginning for why we can't achieve something, you can almost always find not ‖6.2 ‖6.3 only just someone, (0.4) but someone who's achieved world -class levels of ‖9.8 success with worse conditions than you currently have, which then means it's absolutely possible, and then the only thing that it takes to get there is work. ‖19.1 ‖19.9

### V03
I think as a woman, especially as ‖1.5 we've seen in the world, ‖2.8 (0.4) we are not equal to men. We don't have ‖5.0 autonomy over ‖5.6 our bodies. And so ‖7.0 it for me using ‖8.2 my platform right now to be like, let me be the boldest I can be. ‖12.6 Even if people are a little taken aback, I ‖15.3 hope it just helps other women. ‖17.8

### V04
If someone said to me what is the one thing ‖2.4 that would impact your skin the most, ‖5.3 for me it is not enough sleep. ‖6.8 But by the time we hit our 30s we ‖9.0 lose 8 % of that mitochondrial function every ‖12.7 decade. So everything is slower, we heal slower. ‖17.2 Now when you wake up and ‖18.6 you don't, the skin doesn't kind of go back the way it did. You ‖21.5 can't remember someone's name in the middle of the day and you get that brain fog. ‖25.5 You just don't feel yourself anymore. All ‖27.7 of this is because we ‖28.7 now have a mitochondrial dysfunction and ‖30.9 it targets something called the mitochondria. If we want to stimulate collagen and elastin, ‖34.8 we can trigger the fibroblast cell, for ‖37.1 example, the opportunity to be able to produce collagen and elastin. So we can create that trigger with light. ‖42.3 UV light, we know, does damage because ‖43.9 you can get skin cancer and signs of aging, etc. It can also have a beneficial effect. ‖47.8 But if I'm feeling tired, ‖48.9 I have a quick power nap under the red light and I'm like, ‖51.1 ready to go. ‖51.9 That is the power of red light and why everyone's talking about it at the moment. Because it is for everybody.

### V05
posted ‖0.0 that first video and did ‖2.1 $120 ,000 in pre -sales in three days. ‖4.5 And sometimes you have to assume it's gonna work, and if it works ‖7.7 you need to be prepared for what that looks like. It's ‖10.0 easy to go into and be like, what are the odds? But sometimes ‖12.1 you you will strike oil. ‖13.7 In those questions you ‖14.7 learn what you don't even know. ‖17.1 My goal is not to get you to produce something that I already know how to do. ‖21.6 My goal is ‖22.3 to get you to produce something that ‖23.5 I literally can't do. ‖25.2 Show me my blind spots, show me my assumptions. ‖27.5 You're asking it to expose being ‖29.6 a creator is the most unfair advantage that you can possibly have as an entrepreneur.

### V06
I've got a mind that likes to solve problems. ‖1.9 I'm just trying to give it good problems to solve. I think lots of people have a problem -solving brain, but ‖6.1 only some people have great problems that they're going to solve with it. It's ‖9.3 very difficult ‖9.6 to worry about the future when you feel like you're moving yourself toward it. That problem -solving brain thing is interesting because I wonder how many people churning themselves up inside because ‖17.5 they have a brain that likes to solve problems, but they don't have any good problems to solve. So ‖21.6 they pay attention to politics or porn or their ex or a situation that's outside of their control in some foreign country that they can't get access to.

### V07
The word glucose to me is overwhelming. ‖2.6 So glucose is your body's energy. ‖4.4 All of our brains are ‖5.3 using glucose to think. ‖6.6 Hand muscles are using glucose to move. So it's the energy your body uses to do everything. And how do you give your body this energy? ‖12.9 By eating foods that contain it. ‖14.7 Carbs basically contain glucose. And you have two categories. ‖17.6 Starches, ‖18.3 ‖18.4 bread, pasta, rice, potatoes, ‖20.3 and then sugars. ‖21.9 So anything sweet. ‖22.9 So when you eat either starches or sugars, ‖25.1 the glucose molecules go from the food, your stomach, to your, I won't say it, And that's ‖29.8 where the glucose gets brought to all of your cells.

### V08
I have over 1 .2 million followers and when ‖2.3 I deleted it, I know a lot of ‖4.7 people were texting me because they're ‖5.9 like, I can't use or not found ‖7.4 and people thought I was spiraling. ‖9.0 We tell ourselves we're switching off, but in reality we're literally ‖11.7 jacking ourselves with so many emotions from the ‖14.6 big ones for me are comparison and guilt. ‖16.7 I think I've been outsourcing confirmation of my existence from everybody else. ‖21.9 And if people witnessed it, then I felt validated. ‖24.5 You're literally curating your ‖26.1 online persona based ‖27.7 on what other people are telling you working rather ‖29.7 than saying hang on ‖30.6 a minute do I like posting this. ‖32.8 Every platform wants you to show up in a different way and it makes you ‖36.0 completely put on a mask. ‖37.9 We're not meant to be curated right we were meant to be whole versions of just ourselves. I don't want to be ‖43.9 somebody just on the shelf for everybody else to shop for.

### V09
What's ‖0.1 the 30 ,000 foot view on how to get perfect sleep? ‖2.9 Lower your resting heart rate before bed. ‖5.3 (0.4) It's the highest value biomarker you can track on a daily basis. Timing ‖9.2 of food is really important. So ‖10.3 if your bedtime is 10pm, you want to have your final meal the day at 6pm. (0.4) 60 minutes before bed, screens off. So ‖16.2 that's very hard because we're all addicted to our phones. ‖18.6 (0.4) You want to have a 60 minute wind down so when screens are off, you ‖22.2 just need to kind of be with yourself. ‖24.4 (0.5) Caffeine. So you want to have your final caffeine around noon each day. So like those are the big ones. Food, (0.5) light, wind down routine, screens off, ‖31.0 those are the real big ones.

### V10
What are the three sales skills that we can use everywhere in our life to get everything we want? ‖5.1 Knowing somebody's leverage. You can sell the same thing 10 different ways. And then building ‖9.0 value. ‖9.7 So if you can provide value, you ‖11.4 will never be broke again because you can build value with people. Then we get into the third, ‖16.0 which is just ask. You ‖17.3 never get anything done if you don't ask for it.

### V11
Perfectionism often feels very productive for a lot of us. ‖2.6 So the truth is, ‖3.5 ‖3.6 ‖3.6 perfectionism is often just procrastination, ‖5.9 but it's wearing a ‖6.5 very expensive ‖7.1 disguise. ‖7.9 I'll just tweak this deck for the sixth time. But really, a lot of the time, ‖10.7 you're just stalling, actually having got it done. ‖12.9 The most successful women that I've met do ‖15.0 not sit around waiting for the planets to align before ‖17.5 they make a decision or before they finish a task. ‖19.9 They seek clarity, not perfection, and ‖21.7 they ‖21.7 ‖21.8 seek ‖21.9 getting it ‖22.2 done ‖22.7 rather ‖23.1 than doing ‖23.4 it ‖23.7 perfect. ‖24.2 They ask ‖24.6 the so -called stupid questions, they make the call, and then they figure it out along the way. They ‖28.7 know that progress beats perfection every single time. ‖32.3 (0.5) I love the 80 % rule, which basically means that if ‖35.7 something meets 80 % of your criteria, (0.5) act on it. ‖38.9 Done is so much better than perfect.

### V12
What ‖0.0 ‖0.1 makes someone really attractive is not one dimension of something. (0.4) It's when you see two different qualities in the same person, you have someone who knows how to be resilient, (0.4) knows how to be strong, can lead, but who at the same time can be intensely vulnerable and sensitive.

### V13
I think it's self -realization. ‖1.5 So I'm constantly aware of my habits. I'm constantly aware of my mental thoughts. I'm constantly aware of people that I hang out with. ‖8.5 And in that, you kind of develop ‖9.8 an awareness for the world. It's ‖11.3 not an intuitive awareness. (0.4) It's a proactive awareness.

### V14
I'm a big advocate for boring breaks. Let's say you're trying to learn something or read a book or you want to create this habit. It's very clear that neuroplasticity requires alertness, requires focus. You need sleep later that night. It's also clear that reflection on what you were doing strongly reinforces the memories and the ability to work with the memories of new information. And this is something that we've given up largely because of our smartphones. I did an episode on how to best study and learn reading, rereading, note taking, highlighting. It's all fine, but it turns out the biggest lever is to self -test at some point away from the material We should think you know yeah, how much can I remember about that conversation? What was tricky? Okay? I don't remember that piece I'm gonna go back and look it up all learning is and this will sound like a giant duh But all learning is anti -forgetting


V14 shows no cuts at threshold 10 because its graphic and talking-head scenes are both very dark; its mode switches are listed in per_clip_breakdown.md (V14 timeline).
