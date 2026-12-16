# Timing against the script, and why it works

## How this was measured
- **Words.** Every spoken word has a Whisper timestamp (`medium` model, word level).
- **On-screen text.** Every second frame of all 14 edits was OCR'd: 6,000+ frames, giving 1,081 on-screen words matched to spoken words. 73 % of spoken words appear on screen at some point.
- **Cuts.** 173 cuts were tested against the word timings.

The Whisper timestamps and the 2-frame OCR sampling each carry about ±2–3 f of error, so read every number below as ±0.1 s.

## 1. The voice-to-picture sync rules

| Rule | Measured |
|---|---|
| **Setup words are readable on the spoken onset** | median lead 0.00 s; p25–p75 −0.11 to +0.11 s (about ±3 f) |
| **Hero words are readable on the onset, never late** | median lead +0.02 s; p25–p75 −0.05 to +0.14 s; p90 +0.35 s. The entrance therefore *starts* about 4–6 f early. Editors V01 (+0.20 s) and V03 (+0.35 s) push heroes clearly early. |
| **Words leave fast** | they stay a median 0.20 s after being spoken (p75 0.65 s, p90 1.2 s). Phrases are wiped at the clause end, not held. |
| **Few words at once** | median 2–4 words visible (V03: 1; V06 and V09: 4) |
| **Heroes** | 6–41 % of on-screen words are heroes, depending on the style. Sparse styles (V02, V06, V14 at about 6 %) feel calm; dense ones (V05, V09, V13 at about 40 %) feel punchy. |
| **Cuts land on word onsets** | 83 % of cuts are within 0.15 s of a word onset (median +0.01 s); 48 % sit at a clause boundary. |
| **Inserts begin at the start of the phrase, not on the noun** | the most common words at an insert's first frame are *so, you, they, it, but, I, is*. The image arrives with the phrase's first word, so the noun ("brain", "starches", "6 PM") is said while the image is already up. |
| **First cutaway** | median 2.5 s; 5 of 14 clips cut away on frame 0 with an insert hook (V01, V03, V05, V07, V08) |
| **Shot rhythm** | median shot 2.1 s (p10 0.5 s, p90 4.5 s). 15–47 cuts/min, median about 24. |
| **Diagram holds** | DATA scenes run 2.4–6.2 s because they keep adding one element per clause. B-roll runs 0.65–2.2 s. |

## 2. Script beat → visual beat

| Script beat (from podcast-short-form-editing) | Visual treatment that the references use |
|---|---|
| **Hook (0–3 s)** | Caption on frame 0. Either HEAD-HERO with the hook's hero word, or an insert hook: an AI image (V03 "woman"), a photo-stack with a "1.2M" counter (V08), or a profile chip (V07). The exit from the hook uses the strongest transition in the clip: an invert flicker (V09, V12) or a hard flash (V05). |
| **Why / context** | HEAD and HEAD-HERO, plus the first PROP or BROLL that *names the topic as an object* (brain, bulb, mitochondrion). |
| **Proof / list** | LIST, DATA and chips, one element per spoken item. This is the densest visual section: V07's carousel chain, V09's chart markers, V10's 1-2-3 tiles. |
| **Turn ("but…", "the truth is")** | TYPE-CARD or a hard change of world: white type card (V11 "So the truth is"), black stamp cards (V05 "MY GOAL", "I LITERALLY CAN'T"), a blackout beat (V02). |
| **Payoff** | Back to the face for HEAD-HERO with the payoff word, or the diagram completes (V12's Venn lens fills with "attractive"). It ends on the hero; there is no outro. |

## 3. Why it holds attention

These are the mechanisms behind each pattern. Use them to judge new situations the rules don't cover.

1. **Reading and hearing at the same moment (dual coding).** When a word is readable exactly as it is heard, the viewer processes it through two channels without conflict.
   - If text appears **late**, the viewer hears first and then re-reads, which feels laggy and cheap.
   - If text appears **far early**, it spoils the line.
   - That's why the measured lead sits at about 0. The hero's blur-in starts a few frames early, so the eye is already on it as the word lands.
2. **One hero per phrase gives a visual hierarchy of meaning.** Setup words are small because they are predictable; the hero is big because it is the information. Viewers who watch on mute can follow the argument through the heroes alone ("BIGGEST… COMMUNITY… QUESTION"). That is why heroes are nouns, numbers and emotional adjectives, never function words.
3. **Change at least every ~2 s resets attention.** The median shot is 2.1 s, and something always moves inside a shot (settle, word build, diagram element). This keeps the scroll reflex from firing. Diagrams may hold longer *because* they keep changing.
4. **The settle-out feels expensive.** Every shot opens slightly too close and soft, then *lands* into focus: about half the move in 13 f, and almost still after a second. The motion mimics a camera operator finding focus, so each cut feels deliberate and physical rather than a jump. A linear zoom feels robotic; an ease-out feels expensive.
5. **Defocus transitions hide the cut and keep continuity.** A short blur-out (4 f) followed by a longer blur-in (7 f) means the eye never sees two sharp images collide. This matters when the edit removes words and jumps the speaker's position. 60 % of cuts use it, which is why the edits feel smooth despite 24 cuts/min.
6. **The image arrives with the phrase, so the noun confirms it.** Because inserts start on the phrase's first word, the viewer sees the brain *then* hears "brain". That is a tiny prediction followed by a confirmation, which feels satisfying. If the image arrived after the noun, it would only illustrate; arriving first, it makes a promise the voice keeps.
7. **Concrete objects for abstract ideas.** "Problem-solving brain" → a brain on paper; "energy" → coffee; "glucose" → sugar cubes. An abstract claim becomes a picture the viewer remembers. Diagrams do the same for mechanisms ("two things at once" → a Venn; "timing matters" → a chart with markers).
8. **One accent colour trains the eye.** After two or three heroes the viewer learns that the accent means "this matters", and the accent becomes a reading guide. Two accents would cancel each other out, which is why every reference stays at one, plus at most one semantic red.
9. **Pattern breaks at the turn.** The world changes completely (white type card, black stamp card, blackout) at the "but…" or "the truth is…" of the script. The change of colour and density signals "new information" just as the argument turns.
10. **Social proof early.** Name lower thirds, profile chips with follower counts and "1.2M" counters appear in the first 3 s. They answer "why should I listen to this person?" before the viewer asks it.
11. **Ending on the hero gives closure.** The last frame is the payoff word, or the completed diagram, which closes the loop the hook opened. There is no fade-out or outro, so the loop restarts cleanly and replays count.

## 4. Practical timing recipe (30 fps)

| Moment | When |
|---|---|
| Setup word | in on its spoken onset frame; solid by +3 f |
| Hero | entrance starts 4 f before the onset; sharp by +2 f |
| Phrase out | blur-out over 4 f, ending on the first frame of the next phrase (never overlap phrases) |
| Cut | on the first word of the new phrase, ±2 f |
| Outgoing shot | blur over its last 4 f |
| Incoming shot | blur-in 7 f + settle from 106 % (A-roll) or 108–110 % (graphics) over 45 f |
| List / diagram element | pops on its spoken word (setup timing, no lead) |
| Zoom punch | on the stressed syllable of the hero, at most one per shot |
| Hook exit | invert flicker 4 f or a hard flash |
| End | last hero holds 0.5–1.5 s after it is spoken, then a hard cut to the end card or the loop |
