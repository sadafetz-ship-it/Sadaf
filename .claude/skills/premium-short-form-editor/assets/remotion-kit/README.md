# Premium short-form Remotion kit

This kit builds the house style in code:
- **Captions:** setup/hero lockups.
- **Shots:** every shot settles out and defocuses at the cut.
- **Inserts:** type cards, Venn diagrams, line charts, rings, bars, number tiles, counters, carousels, chips and lower thirds.
- **Textures:** dot grid, window-light gobo, vignette, grain, paper and glow.
- **Themes:** one preset per reference world.

Every timing constant is in `src/timing.ts` and comes from the measurements.

## Setup
```
npm install            # postinstall copies the look-alike fonts into public/fonts
```
On machines without Remotion's own Chrome download, set a local headless shell:
```
export REMOTION_CHROME=/path/to/chrome-headless-shell   # or pass --browser-executable
```

## Render the component showcase (no footage needed)
```
npx remotion render src/index.ts Showcase out/showcase.mp4
```

## Render an edit from a planned timeline
1. Put the talking-head video in `public/input.mp4`, and any insert assets (images or clips) in `public/`.
2. Make a timeline with the skill's planner. Give each scene in the plan an `asset` (a file in public/) or `props`, as in the example below.
   ```
   python3 ../../scripts/plan_timeline.py transcript.json --plan scene_plan.json --theme tealVenn --out timeline.json
   ```
3. Wrap the timeline in props and render:
   ```
   python3 -c "import json;json.dump({'timeline':json.load(open('timeline.json')),'video':'input.mp4'},open('props.json','w'))"
   npx remotion render src/index.ts Edit out/edit.mp4 --props=props.json
   ```

### Scene `props` the Edit composition understands
Times are absolute seconds in the source video.

| props | Renders |
|---|---|
| `{"kind":"venn","aAt":4.0,"bAt":6.3,"lensAt":8.2,"aLabel":"strength","bLabel":"softness","lens":"attractive"}` | Two-set Venn diagram that builds |
| `{"kind":"line","values":[..],"at":5.3,"dur":40,"ticks":["6 PM","10 PM"],"markers":[{"x":0.1,"label":"MEAL","at":11.0}]}` | Line chart with event markers |
| `{"kind":"ring","value":0.74,"at":35.7,"segments":1,"label":"criteria"}` | Progress ring or donut |
| `{"kind":"bars","values":[5,7,4,3],"ats":[25,25.5,26,26.5]}` | Rising bars |
| `{"kind":"tiles","items":[{"label":"1","at":1.2},{"label":"2","at":1.5}]}` | Number tiles |
| `{"kind":"counter","to":120000,"prefix":"$","at":2.2}` | Odometer counter |
| `{"kind":"carousel","items":[{"title":"Bread","at":18.4,"img":"bread.jpg"}]}` | Carousel |
| `{"kind":"typecard","variant":"highlight"\|"stamp"\|"clean","words":[{"text":"So","at":2.6},{"text":"truth is","at":3.1,"hero":true}]}` | Type card |
| `{"name":"…","role":"…"}` on a HEAD-ID scene | Lower third |
| `{"chips":[{"text":"Comparison","icon":"!","dark":true,"at":15.0}]}` | Chips on any scene |
| `{"flicker":true}` | Inverted-frame flicker in |
| `{"punchAt":[12.4]}` | Zoom punch on a stressed word |
| `{"captionY":0.8}` | Caption height override |

Any scene without an `asset` or a known `kind` renders a themed placeholder with its type, hero and note. This lets you check the layout and rhythm before the assets exist.

## Themes (`src/theme.ts`)

| Preset | Reference | Notes |
|---|---|---|
| `creatorViolet` | V01 | violet gradient hero |
| `monoDark` | V02 | white on black-green |
| `boldYellow` | V03 | |
| `warmEditorial` | V04 | Bodoni + terracotta |
| `limeCreator` | V05 | |
| `paperOrange` | V06 | rounded sans on paper + gold glow |
| `creamFood` | V07 | |
| `butterMagazine` | V08 | |
| `amberData` | V09 | Anton caps + hand-lettered setup |
| `terracottaTiles` | V10 | |
| `violetWhite` | V11 | highlight boxes |
| `tealVenn` | V12 | condensed italic Didone in sand |
| `neonPurple` | V13 | Bebas + glow |
| `navySky` | V14 | |

Copy a preset and change only `accent`, the fonts and the texture list. Keep one accent per video.
