"""Storyboard for the black-theme edit (v4/v5). Frames are stills rendered from the actual edit."""
import html, pathlib, subprocess

ROOT = pathlib.Path(__file__).parent

# (time range, shot, script line, on screen, motion, sound) — times on the 1:04.4 edited timeline
BEATS = [
 ("00:00.0 – 00:04.3", "TALKING HEAD · BIG WORD BEHIND CLAY",
  "If I started an AI marketing agency from zero in 2026,",
  "Lead-in line at the top: <i>If I started an AI marketing agency from</i>. Then a huge condensed <b>ZE | RO</b> (white fading to green) sits <b>behind</b> Clay, split around his head so every letter reads; he stays in front of it (cut-out). Green highlighter bar <b class=g>IN 2026</b>.",
  "Lead-in words pop with the voice; ZE | RO builds letter by letter — each letter stretches up from its baseline in 3 frames, 1.5 frames apart, starting as a faint ghost, led by a cascade of green pixel blocks that pop and dissolve (study: V01 'OVERTRADING', V05 'DENIED'). 'IN 2026' arrives as a green highlighter bar that wipes left→right in 6 frames with the text typing on it (V01, V05).",
  "Music starts under the voice."),
 ("00:04.3 –  00:07.9", "BLACK GRAPHIC · 'MAKE BETTER SCRIPTS' HERO",
  "I wouldn't start by building some AI tool or some custom software.",
  "Setup words split left/right — <i>I wouldn't start</i> … <i>by</i> — over a big green hero <b>building</b>, with small square handles either side and green pixel blocks around it (user's 'Make better Scripts' reference). Below: the <b>AI Tool</b> and <b>custom software</b> windows get struck through in red.",
  "Hero blurs in sharp (18 px → 0) with a slight scale-down on the spoken word 'building'; pixel blocks pop 2 frames apart then settle; handles fade in just before. Windows appear on their words and the red strike draws across on 'software'.",
  "Soft swipe, pop per window, short swish on the strike."),
 ("00:07.9 – 00:11.0", "B-ROLL → BRAND PANEL",
  "I'd sell local business owners something they already pay for,",
  "<b>B-roll first (0:07.9–0:09.4):</b> a quick montage of real local businesses — a grocer stocking fruit, a plumber at work, a bakery counter (graded to match Clay, slow push-in) with a label chip <b>local business owners</b>. <b>Then</b> a crop-in where a green band (dark → brand green, faint grid) wipes in behind Clay and a glowing green dial with tick marks turns slowly behind his head; Clay stays in front (cut-out). On the band: <b>something they</b> (light sans) over a big italic serif <i>already / pay for</i> (from reel 2's 'Money can buy / Happiness').",
  "Montage cuts every ~0.5 s; the label pops on 'local business owners'. Back on Clay, the band wipes in left→right in 8 frames; the dial fades up and rotates slowly; the setup line and each serif word slide in from the left on their spoken words (7 frames each).",
  "Soft swipe on the band."),
 ("00:11.0 –  00:13.0", "STACKED TILTED CARDS",
  "which is more customers from Google.",
  "Two tilted cards (user's red-card reference, in Clay's green): a green <b>?</b> card tagged <i>AI tool?</i> behind, and a photo card in front — a real local shop owner — reading <i>they pay for</i> / <b>more customers</b> / <b>from <span class=g>Google.</span></b> A <b>Review Harvest</b> chip and a green check badge pop on top.",
  "Cards fly in from opposite sides with 3D tilt and motion blur, overshoot, then a gentle wobble (skill study: 3D-tilt fly-in); words pop on the spoken words; chip at 'from', check on 'Google'.",
  "Two whooshes for the cards, pop for the chip, click for the check."),
 ("00:13.0 – 00:15.1", "TALKING HEAD · BIG WORD BEHIND CLAY",
  "AI would help me do the work faster,",
  "Wide frame (the framing change hides the join). Lead-in <i>AI helps you do the work</i>, then <b>FAS | TER</b> behind Clay, split around his head.",
  "Lead-in pops word by word; white viewfinder corners draw round Clay's face 3 frames before the word (V05 'HELP'); FAS | TER rises letter by letter on 'faster' (1.5 f stagger), led by a short cascade of green pixel blocks.", "Soft swipe on the word."),
 ("00:15.1 – 00:18.9", "LIQUID GLASS · FLOW DIAGRAM",
  "but the additional customers they're getting from Google is what I would sell.",
  "Black background with green light lines running behind the panels; three <b>liquid-glass</b> boxes (they bend and frost the lines behind them; bright rim highlights) joined by dashed arrows: <b>AI</b> → <b>Does the work faster</b> → <b class=g>More customers</b> (green border and glow), with <b class=g>= what you sell</b> underneath.",
  "Cuts in with a 5-frame zoom/defocus entry. Boxes appear one by one; each dashed arrow draws across before the next box; the label lands on 'what I would sell'. A cursor glides in and clicks <b>More customers</b>; the box lights up green with a click ripple (reels 1, 5).",
  "Soft swipe in, a pop per box, a click on the label."),
 ("00:18.9 – 00:21.3", "TALKING HEAD · ORBITING SERVICE CHIPS",
  "That's what my agency sells right now.",
  "Crop-in on the cut. Three service chips — <b>Reviews · Websites · Google Profile</b> — orbit Clay on a tilted green ring, passing behind him and in front of him (cut-out). Dark label at lower left: <b>Review Harvest</b> · <i>my agency</i>.",
  "The ring draws on in 8 frames; the chips cascade in 3 frames apart and keep orbiting slowly (reel 4); the label fades up on 'my agency'.", "Pop."),
 ("00:21.3 – 00:32.6", "B-ROLL → LIQUID GLASS RESULT",
  "For one of our clients, MaidMe, it brought in 50 more organic calls plus 74 high-intent form submissions from their site in the first 90 days without any paid ads.",
  "<b>B-roll first (0:21.3–0:23.4):</b> professional home-cleaning footage with the chip <b>MaidMe · home cleaning</b>, so the result has its industry context (brief: Value and Context). <b>Then</b> the black background with green light lines running behind; a large <b>liquid-glass</b> card that bends and frosts the lines, with four glass tiles: <b>CLIENT RESULT · MaidMe · first 90 days</b>. Tiles: <b>50+</b> organic calls · <b>74</b> high-intent form submissions · <b>90</b> days · <b class=g>$0</b> paid ads. Face-cam bottom right. Compliance line: <i>One client's result. Results vary and are not guaranteed.</i>",
  "Cuts in with a 5-frame zoom/defocus entry. Cuts from the b-roll with the 5-frame defocus entry; card fades in, 'MaidMe' <b>decodes</b> from scrambled letters in 0.45 s (skill study: scramble/decode), then each tile appears on its number and counts up. On '$0 paid ads' a dashed green selection box with corner handles draws round the tile in 3 frames (reel 5). The join at 00:25.9 is hidden under the card.",
  "Soft swipe in, fast ticks while numbers count, short ping on '$0 paid ads'."),
 ("00:32.6 – 00:38.6", "BLACK GRAPHIC · ROADMAP",
  "In this video, I'll show you the exact offer I'd start with, what I'd charge, how I'd find my first clients,",
  "Dark card titled <i>In this video</i>: The exact <b class=g>offer</b> · What to <b class=g>charge</b> · Finding your <b class=g>first clients</b>. Face-cam bottom right.",
  "One item per spoken point; words pop in. The join at 00:37.1 is hidden under the card.",
  "Soft swipe in, click per item."),
 ("00:38.6 – 00:39.8", "TEASER · LATER IN THIS VIDEO",
  "and how I do the work.",
  "Fast montage of five clips from Clay's real HeySegment walkthrough (Section 4), blurred and darkened so no email, phone or address is readable. Green label <b>LATER IN THIS VIDEO</b>; face-cam bottom right.",
  "Clips change every ~0.4 s; the label pops in.",
  "Soft swipe in, pop on the label."),
 ("00:39.8 – 00:44.9", "BLACK GRAPHIC · ROADMAP (CONTINUES)",
  "Then I'll show you how I turn those first results into a system that brings you new clients.",
  "Back to the roadmap: <b class=g>Doing the work</b> · Turning results into a <b class=g>client system</b>.",
  "Items 4 and 5 pop in on their words.",
  "Soft swipe, click per item."),
 ("00:44.9 – 00:47.7", "TALKING HEAD · CROP-IN + BIG WORD",
  "and throughout the process, I'll be honest about the timeline",
  "Crop-in on the cut. Lead-in <i>I'll be honest about the</i>, then <b>TIME | LINE</b> behind Clay, split around his head.",
  "Lead-in pops with the voice; viewfinder corners frame the face; TIME | LINE rises letter by letter on 'timeline'.", "Music dips slightly."),
 ("00:47.7 –  00:50.2", "QUEST CARD (LIQUID GLASS)",
  "because you can build this, it's just not going to be easy.",
  "A liquid-glass quest card on black (user's 'Trial edit' reference): <b>RH</b> app tile + <b>QUEST</b> tag, title <b>Build your agency</b>, green italic serif <i>It's just not easy.</i>, a <b>Reward</b> row (Recurring clients from a simple service) with a <b>Hard</b> tag, and <b>Deny / Accept</b> buttons.",
  "Card shape-morphs from a pill (8 frames); title pops on 'build this'; reward row slides up; the Hard tag lands on 'easy'; a cursor glides to Accept and clicks — it lights up and reads <b>Accepted ✓</b>.",
  "Pop on the card, click on Accept."),
 ("00:50.2 – 00:53.6", "INTRO BADGE · CLAY IN A RING",
  "If you don't know who I am, my name is Clay Lawrence, founder of Review Harvest here.",
  "Black background with green curves. Clay (live video) in a white-rimmed circle with a glowing green ring and a slowly turning dashed outer ring. Name <b>Clay Lawrence</b> under it; two floating chips: <b>Founder · Review Harvest</b> and <b>Reviews · Websites · Google Profiles</b>.",
  "The green ring draws around the circle as the beat starts; the name pops on 'Clay Lawrence'; the chips pop in and drift gently.", "Pop per chip."),
 ("00:53.6 – 00:59.3", "REAL PROOF · STRIPE (AUGUST)",
  "You can see last month we did over $60,000 just helping local business owners get more customers from Google.",
  "Clay's real Stripe dashboard (Aug 1–31, 2026) in a rounded window on the black background; cropped so no account ID, URL or tabs show. Chip: <b>Last month · Stripe, August 2026</b>. Compliance line under the window.",
  "Cuts in with a 5-frame zoom/defocus entry, then a slow push-in with the edges softly blurred; the real Gross volume figure counts up to <b>$60,498.87</b>, then a green marker sweeps in behind it.",
  "Soft swipe in, fast ticks while counting, click when the marker lands."),
 ("00:59.3 – 01:04.4", "REAL PROOF · STRIPE (THIS MONTH)",
  "And this month, not even two weeks in, we're already on pace to do over $75,000.",
  "Stripe month-to-date (Oct 1–13). Chip: <b>This month · Oct 1 – 13</b>. Count-up to <b>$40,184.90</b> with the green marker; pill on '$75,000': <b class=g>On pace for $75K+</b> (his words).",
  "Same moves as beat 15; the pill pops in last and a hand-drawn green circle <b>draws on</b> around it in 10 frames (skill study: draw-on stroke). Music fades out at the end.",
  "Ticks, marker click, pop on the pill."),
]

STYLE = """
<b>Style (the two 'Overall style for layouts and edit' references, plus the 5 reel references)</b>
<ul>
<li><b>Theme:</b> black backgrounds with Clay's green (<b class=g>#0F782B</b>, brighter tint on black) as the only accent: sweeping green curves and a faint green haze in the corners. Dark rounded cards, white text, key words in green.</li>
<li><b>Type:</b> Poppins everywhere, consistent sizes, italic card titles. No text strokes, only soft shadows (editing notes).</li>
<li><b>Animation:</b> cards fade in empty, then words pop in one by one with the voice. Diagrams build box by box with dashed arrows drawing in. Numbers count up in place.</li>
<li><b>Big words behind Clay (reels 1 and 5):</b> ZERO, FASTER, TIMELINE in a tall condensed type, split around his head, with Clay cut out in front. A small lead-in line above each.</li><li><b>Captions:</b> key phrases only; mixed bold sans + green italic serif (reel 2).</li><li><b>Motion study (5 reels, frame-measured):</b> hero letters stretch-rise with a 1.5-frame stagger; tags arrive on a 6-frame highlighter bar; every graphic cuts in with a 5-frame zoom/defocus entry (blur 12→0, 106→100 %); viewfinder corners frame the face before a big word. Flash/light-leak transitions from the reels are left out on purpose (client brief).</li><li><b>Intro badge (reel 5):</b> Clay in a glowing ring with orbiting chips.</li>
<li><b>Proof:</b> Clay's real Stripe dashboard with a slow push-in, soft blurred edges, a live count-up and a green marker. 'Results not typical or guaranteed' on every result claim; no invented numbers.</li>
<li><b>Teaser:</b> 'LATER IN THIS VIDEO' over a blurred montage of his real screen recording; face-cam bottom right.</li>
<li><b>Cut:</b> best take of every line, natural breaths kept, short fades on every audio cut. Jump cuts hidden by crop-ins at sentence breaks or by cutting to a graphic. No light leaks or flashy transitions.</li>
<li><b>Sound:</b> dedicated mic only, cleaned gently, -14 LUFS with no volume jumps. Music ('Inspired', Kevin MacLeod, CC BY 4.0) under the voice with ducking. Real CC0 sound effects, kept subtle.</li>
</ul>
"""

rows = []
for i, (t, shot, line, vis, mot, snd) in enumerate(BEATS, 1):
    rows.append(f"""
<section class=beat>
 <div class=hd><span class=n>{i:02d}</span><span class=t>{t}</span><span class=s>{shot}</span></div>
 <div class=line>“{html.escape(line)}”</div>
 <img class=frame src="frames_v8/{i:02d}.jpg">
 <div class=d><b>On screen:</b> {vis}</div>
 <div class=d><b>Motion:</b> {mot}</div>
 <div class=d><b>Sound:</b> {snd}</div>
</section>""")

page = f"""<!doctype html><html><head><meta charset=utf-8><title>Storyboard – First Minute (Black)</title>
<style>
body{{font-family:Poppins,Inter,Arial,sans-serif;margin:0;padding:28px;color:#151515;background:#fff;font-size:13px;line-height:1.45}}
h1{{font-size:24px;margin:0 0 4px}} .sub{{color:#555;margin-bottom:16px}}
.g{{color:#0F782B}}
.style{{background:#f3f7f4;border-left:4px solid #0F782B;padding:10px 16px;margin-bottom:18px}}
.style ul{{margin:6px 0 0 18px;padding:0}}
.beat{{border:1px solid #e3e3e3;border-radius:12px;padding:14px 16px;margin-bottom:16px;break-inside:avoid}}
.hd{{display:flex;gap:12px;align-items:center;margin-bottom:6px}}
.n{{background:#0F782B;color:#fff;border-radius:6px;padding:2px 8px;font-weight:700}}
.t{{font-weight:700}} .s{{color:#0F782B;font-weight:700;font-size:12px;letter-spacing:.04em}}
.line{{font-style:italic;color:#333;margin-bottom:8px}}
.frame{{width:100%;border-radius:10px;display:block;margin-bottom:8px;border:1px solid #ddd}}
.d{{margin-top:4px}}
</style></head><body>
<h1>Storyboard · First Minute (Hook + Intro) · v8</h1>
<div class=sub>Every frame is a still from the actual edit. “If I Started an AI Marketing Agency In 2026, I'd Do This” · Clay Lawrence · 1:04.4 · 16 beats · 1920×1080 · 30 fps</div>
<div class=style>{STYLE}</div>
{''.join(rows)}
</body></html>"""
(ROOT / "storyboard_v8.html").write_text(page)
js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://%s');await p.waitForTimeout(800);
await p.pdf({path:'%s',format:'A4',printBackground:true,margin:{top:'10mm',bottom:'10mm',left:'8mm',right:'8mm'}});await b.close()})()""" % (
    (ROOT / "storyboard_v8.html").resolve(), (ROOT / "Storyboard_First_Minute_v8.pdf").resolve())
subprocess.run(["node", "-e", js], check=True)
print("ok", len(BEATS), "beats")
