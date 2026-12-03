"""Storyboard for the black-theme edit (v4/v5). Frames are stills rendered from the actual edit."""
import html, pathlib, subprocess

ROOT = pathlib.Path(__file__).parent

# (time range, shot, script line, on screen, motion, sound) — times on the 1:04.4 edited timeline
BEATS = [
 ("00:00.0 – 00:04.3",
  "TALKING HEAD · BIG WORD BEHIND CLAY",
  "If I started an AI marketing agency from zero in 2026,",
  "<b>'Make better Scripts' style</b> (user's reference): the setup line sits as one line centred above the hero — <i>If I started an AI</i> … <i>marketing agency from</i> — then a huge bright-green <b>ZE | RO</b> behind Clay (cut-out), small white square handles at both ends, green pixel blocks around it. Green highlighter bar <b class=g>IN 2026</b>.",
  "Setup words pop with the voice; on 'zero' the hero blurs in sharp (18 px → 0, 112 % → 100 %, 7 frames) as the pixel blocks pop 2 frames apart and the handles appear; 'IN 2026' wipes in on a highlighter bar with the text typing on.",
  "Music starts under the voice."),
 ("00:04.3 – 00:07.9", "BLACK GRAPHIC · CROSSED-OUT TOOLS",
  "I wouldn't start by building some AI tool or some custom software.",
  "Black background with green sweeping curves and a faint green haze. Dark title card <b>What I wouldn't <span class=g>start with</span></b>. Two app windows, <b>AI Tool</b> and <b>custom software</b>, are struck through in red.",
  "Cuts in with a 5-frame zoom/defocus entry. The card fades in empty, then the words pop. Each window appears on its words; the red strike draws across on 'software' and the windows dim.",
  "Soft swipe in, a pop per window, a short swish on the strike."),
 ("00:07.9 – 00:11.0", "B-ROLL → BRAND PANEL",
  "I'd sell local business owners something they already pay for,",
  "<b>B-roll first (0:07.9–0:09.4):</b> a quick montage of real local businesses — a grocer stocking fruit, a plumber at work, a bakery counter (graded to match Clay, slow push-in) with a label chip <b>local business owners</b>. <b>Then</b> a crop-in where a green band (dark → brand green, faint grid) wipes in behind Clay and a glowing green dial with tick marks turns slowly behind his head; Clay stays in front (cut-out). On the band: <b>something they</b> (light sans) over a big italic serif <i>already / pay for</i> (from reel 2's 'Money can buy / Happiness').",
  "Montage cuts every ~0.5 s; the label pops on 'local business owners'. Back on Clay, the band wipes in left→right in 8 frames; the dial fades up and rotates slowly; the setup line and each serif word slide in from the left on their spoken words (7 frames each).",
  "Soft swipe on the band."),
 ("00:11.0 – 00:13.0",
  "STACKED TILTED CARDS",
  "which is more customers from Google.",
  "Laid out like the user's red-card reference ('they care / what it / <b>fixes.</b>'), in Clay's green: a small square green <b>?</b> card tagged <i>AI tool?</i> sits lower behind, tilted left; a tall photo card in front (a real local shop owner, heavily green-tinted and darkened, glowing rim), tilted right, reads <i>they pay for</i> / <i>more</i> / <b>customers.</b> with the last line huge; a dark pill at the bottom says <b>from <span class=g>Google</span></b>; a <b>Review Harvest</b> chip sits across the seam and a seal badge on the card's right edge.",
  "Cards fly in from opposite sides with 3D tilt and motion blur, overshoot, then a gentle wobble; words pop on the spoken words; the pill pops on 'from', the chip just before it, the badge on 'Google'.",
  "Two whooshes for the cards, pop for the chip, click for the check."),
 ("00:13.0 – 00:15.1",
  "TALKING HEAD · BIG WORD BEHIND CLAY",
  "AI would help me do the work faster,",
  "<b>'Make better Scripts' style</b> (user's reference): the setup line sits as one line centred above the hero — <i>AI helps you</i> … <i>do the work</i> — then <b>FAS | TER</b> in bright green behind Clay, square handles at both ends, pixel blocks around it.",
  "Setup words pop with the voice; 'faster' blurs in sharp on the spoken word with the pixel blocks and handles.",
  "Soft swipe on the word."),
 ("00:15.1 – 00:18.9", "LIQUID GLASS · FLOW DIAGRAM",
  "but the additional customers they're getting from Google is what I would sell.",
  "Black background with green light lines running behind the panels; glass boxes styled like the user's 'Trial-edit glass v4' reference in <b>lime green</b> — lime rim that glows only at two hot spots (near the top-right and bottom-left corners), fading to a faint outline elsewhere, a spotlight glow from the top centre, dark see-through body with light frosting; <b>More customers</b> is the solid glowing button (like 'Watch') ( bright rim highlights) joined by dashed arrows: <b>AI</b> → <b>Does the work faster</b> → <b class=g>More customers</b> (green border and glow), with <b class=g>= what you sell</b> underneath.",
  "Cuts in with a 5-frame zoom/defocus entry. Boxes appear one by one; each dashed arrow draws across before the next box; the label lands on 'what I would sell'. A cursor glides in and clicks <b>More customers</b>; the box lights up green with a click ripple (reels 1, 5).",
  "Soft swipe in, a pop per box, a click on the label."),
 ("00:18.9 – 00:21.3", "TALKING HEAD · ORBITING SERVICE CHIPS",
  "That's what my agency sells right now.",
  "Crop-in on the cut. Three service chips — <b>Reviews · Websites · Google Profile</b> — orbit Clay on a tilted green ring, passing behind him and in front of him (cut-out). Dark label at lower left: <b>Review Harvest</b> · <i>my agency</i>.",
  "The ring draws on in 8 frames; the chips cascade in 3 frames apart and keep orbiting slowly (reel 4); the label fades up on 'my agency'.", "Pop."),
 ("00:21.3 – 00:32.6", "B-ROLL → LIQUID GLASS RESULT",
  "For one of our clients, MaidMe, it brought in 50 more organic calls plus 74 high-intent form submissions from their site in the first 90 days without any paid ads.",
  "<b>B-roll first (0:21.3–0:23.4):</b> professional home-cleaning footage with the chip <b>MaidMe · home cleaning</b>, so the result has its industry context (brief: Value and Context). <b>Then</b> the black background with green light lines running behind; a large glass card in the 'Trial-edit glass v4' style (lime rim that glows only at two hot spots (near the top-right and bottom-left corners), fading to a faint outline elsewhere, top spotlight glow, dark see-through body), with the four tiles as plain dark inset boxes (like 'Later') and <b>$0</b> lit lime, with four glass tiles: <b>CLIENT RESULT · MaidMe · first 90 days</b>. Tiles: <b>50+</b> organic calls · <b>74</b> high-intent form submissions · <b>90</b> days · <b class=g>$0</b> paid ads. Face-cam bottom right. Compliance line: <i>One client's result. Results vary and are not guaranteed.</i>",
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
 ("00:44.9 – 00:47.7",
  "TALKING HEAD · CROP-IN + BIG WORD",
  "and throughout the process, I'll be honest about the timeline",
  "Crop-in on the cut. <b>'Make better Scripts' style</b> (user's reference): the setup line sits as one line centred above the hero — <i>I'll be honest</i> … <i>about the</i> — then <b>TIME | LINE</b> in bright green behind Clay, square handles, pixel blocks.",
  "Setup words pop with the voice; 'timeline' blurs in sharp on the spoken word with the pixel blocks and handles.",
  "Music dips slightly."),
 ("00:47.7 – 00:50.2", "BLACK GRAPHIC · TEXT CARD",
  "because you can build this, it's just not going to be easy.",
  "Dark rounded card: <b>You can build this.</b> / <i class=g>It's just not easy.</i> — the second line in the green italic serif (the 'third voice' from V02/V04).",
  "Card fades in empty, then the words pop one by one with the voice.",
  "Soft swipe in."),
 ("00:50.2 – 00:53.6", "INTRO BADGE · CLAY IN A RING",
  "If you don't know who I am, my name is Clay Lawrence, founder of Review Harvest here.",
  "Black background with green curves. Clay (live video) in a white-rimmed circle with a glowing green ring and a slowly turning dashed outer ring. Name <b>Clay Lawrence</b> under it; two floating chips: <b>Founder · Review Harvest</b> and <b>Reviews · Websites · Google Profiles</b>.",
  "The green ring draws around the circle as the beat starts; the name pops on 'Clay Lawrence'; the chips pop in and drift gently.", "Pop per chip."),
 ("00:53.6 – 00:59.3", "REAL PROOF · STRIPE (AUGUST)",
  "You can see last month we did over $60,000 just helping local business owners get more customers from Google.",
  "Clay's real Stripe dashboard (Aug 1–31, 2026), shown in a <b>dark-mode</b> version (colours inverted, figures unchanged) in a rounded window with a soft green rim on the black background; cropped so no account ID, URL or tabs show. Chip: <b>Last month · Stripe, August 2026</b>. Compliance line under the window.",
  "Cuts in with a 5-frame zoom/defocus entry, then a slow push-in with the edges softly blurred; the real Gross volume figure counts up to <b>$60,498.87</b>, then a green marker sweeps in behind it.",
  "Soft swipe in, fast ticks while counting, click when the marker lands."),
 ("00:59.3 – 01:04.4", "REAL PROOF · STRIPE (THIS MONTH)",
  "And this month, not even two weeks in, we're already on pace to do over $75,000.",
  "Stripe month-to-date (Oct 1–13), also in the dark-mode version. Chip: <b>This month · Oct 1 – 13</b>. Count-up to <b>$40,184.90</b> with the green marker; pill on '$75,000': <b class=g>On pace for $75K+</b> (his words).",
  "Same moves as beat 15; the pill pops in last and a hand-drawn green circle <b>draws on</b> around it in 10 frames (skill study: draw-on stroke). Music fades out at the end.",
  "Ticks, marker click, pop on the pill."),
]

STYLE = """
<b>Style (the two 'Overall style for layouts and edit' references, plus the 5 reel references)</b>
<ul>
<li><b>Palette (user's 'Fresh Green' reference):</b> lime <b>#B5FF02</b>, mint <b>#1EED98</b>, pale lime <b>#D3FF6B</b> on black. Hero words use a lime → pale-lime → mint gradient with a neon glow; pills, buttons and markers are lime or mint with dark text; curves, rims and glows are lime. (Clay's supplied hex #0F782B was marked [verify] in the notes; this palette stays in the green family.)</li><li><b>Colour blend:</b> on the stacked cards (beat 04), the 'LATER IN THIS VIDEO' pill (beat 10) and the Stripe chips, marker, 'On pace' pill and drawn circle (beats 15–16), fills and strokes use a blend of all three colours — #B5FF02 → #D3FF6B → #1EED98 — with dark text.</li><li><b>Theme:</b> black backgrounds with Clay's green (<b class=g>#0F782B</b>, brighter tint on black) as the only accent: sweeping green curves and a faint green haze in the corners. Dark rounded cards, white text, key words in green.</li>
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
 <img class=frame src="frames_v9/{i:02d}.jpg">
 <div class=d><b>On screen:</b> {vis}</div>
 <div class=d><b>Motion:</b> {mot}</div>
 <div class=d><b>Sound:</b> {snd}</div>
</section>""")

page = f"""<!doctype html><html><head><meta charset=utf-8><title>Storyboard – First Minute (Black)</title>
<style>
body{{font-family:Poppins,Inter,Arial,sans-serif;margin:0;padding:28px;color:#151515;background:#fff;font-size:13px;line-height:1.45}}
h1{{font-size:24px;margin:0 0 4px}} .sub{{color:#555;margin-bottom:16px}}
.g{{color:#3f8f00}}
.style{{background:#f3f7f4;border-left:4px solid #B5FF02;padding:10px 16px;margin-bottom:18px}}
.style ul{{margin:6px 0 0 18px;padding:0}}
.beat{{border:1px solid #e3e3e3;border-radius:12px;padding:14px 16px;margin-bottom:16px;break-inside:avoid}}
.hd{{display:flex;gap:12px;align-items:center;margin-bottom:6px}}
.n{{background:#B5FF02;color:#0b1600;border-radius:6px;padding:2px 8px;font-weight:700}}
.t{{font-weight:700}} .s{{color:#3f8f00;font-weight:700;font-size:12px;letter-spacing:.04em}}
.line{{font-style:italic;color:#333;margin-bottom:8px}}
.frame{{width:100%;border-radius:10px;display:block;margin-bottom:8px;border:1px solid #ddd}}
.d{{margin-top:4px}}
</style></head><body>
<h1>Storyboard · First Minute (Hook + Intro) · v9 · Fresh Green palette</h1>
<div class=sub>Every frame is a still from the actual edit. “If I Started an AI Marketing Agency In 2026, I'd Do This” · Clay Lawrence · 1:04.4 · 16 beats · 1920×1080 · 30 fps</div>
<div class=style>{STYLE}</div>
{''.join(rows)}
</body></html>"""
(ROOT / "storyboard_v9.html").write_text(page)
js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://%s');await p.waitForTimeout(800);
await p.pdf({path:'%s',format:'A4',printBackground:true,margin:{top:'10mm',bottom:'10mm',left:'8mm',right:'8mm'}});await b.close()})()""" % (
    (ROOT / "storyboard_v9.html").resolve(), (ROOT / "Storyboard_First_Minute_v9.pdf").resolve())
subprocess.run(["node", "-e", js], check=True)
print("ok", len(BEATS), "beats")
