# Style block: ADHD sensitivity clip (premium-short-form-editor)

```
STYLE  world: warm editorial — beige linen studio (footage)  +  light paper / cloth (graphics)
       accent: amber, one hue in two weights — #F5A73A on footage · #9A5210 deep amber on paper + cloth
       hero: Inter ExtraBold 800 (bold sans, −4 % tracking, full stop) | setup: Inter Light 300 (thin sans)
       textures: light paper (ground) · rough cloth (overlay on every graphic) · halftone dots 12 px (cut-outs, photos, flash)
       semantic: none
```

## 1. Fonts (from your circled reference: "there's a / weird dynamic.")
| Role | Font | Spec |
|---|---|---|
| Setup words (thin sans) | **Inter Light 300** | 58 px on 1080 wide, −1 % tracking, white, sentence/lower case, sits directly above the hero, left edges aligned |
| Hero (bold sans) | **Inter ExtraBold 800** | 128 px (shrinks to fit 940 px width), **−4 % tracking**, ends with a full stop, **gradient only**: white #FFFFFF on the left to pale amber #F7C480 on the right, across the whole line. No solid-orange words |
| Lockup | n/a | centred block on the chest at about 60 % height (below the nose line at 36 %), soft drop shadow 0 2 12 px at 35 % black |

This matches the reference's heavy, tightly tracked grotesk with a full stop and a white-to-tint gradient (the reference fades white to pale blue; ours fades white to pale amber). It is the skill's V02 "keynote" voice, with the free look-alike Inter. Inter Thin/ExtraLight (100/200) are also in `assets/fonts/` if you want the setup line lighter still.

Files: `assets/fonts/inter-latin-300-normal.woff2`, `inter-latin-800-normal.woff2` (SIL OFL). Preview: `caption_font_preview.jpg`.

**Wide shot note:** the chest area there is the light sofa, so on the wide (22.5–32.6 s) the lockup drops to the navy trousers (about 70 % height) or gets a stronger shadow.

## 2. Colour (analysed from the background)
Background measured from the vertical cut with the speaker masked out (k-means, Lab):

| Colour | Share | What it is |
|---|---|---|
| #987A61 | 26 % | beige linen curtains |
| #866852 | 22 % | curtain folds |
| #AE9279 | 14 % | curtain highlights |
| #110D10 | 18 % | navy / charcoal clothes (sits behind captions at 55–65 % height) |
| #6A4634 / #442A1F | 16 % | wood, hair |
| #D0B082 | 4 % | brass wall sconces |

Everything sits on one warm hue (~28°), so by the skill's temperature rule the accent is **warm**. A single weight can't work in both worlds: bright amber is 9.6:1 on the clothes behind captions but only 1.6:1 on light paper, and a deep tone is the reverse. So the accent is one hue at two weights (the skill's V04 beige-room pattern):

- **On footage the accent appears only as the hero gradient** (white to #F7C480, a pale tint of #F5A73A). Never solid orange text. #F5A73A itself is kept for small graphic marks (underline, dot, chip).
- **#9A5210 deep amber**: hero words, strokes and chips on paper and cloth (4.8:1 on paper).
- Never put an amber hero over the curtain (2.0:1). Keep heroes at 55–65 % height on footage.
- Everything else stays white, ink #1D1914 or paper.

## 3. Textures
| Texture | Role | File |
|---|---|---|
| **Light paper** | the ground of every graphic scene (type cards, lists, composites) | `assets/textures/light_paper.png` (#EFE6DA) |
| **Rough cloth** | linen weave overlaid on every graphic at 35–55 %; mirrors the studio's linen curtains, so footage and graphics feel like one room | `assets/textures/rough_cloth_overlay.png` (neutral grey, use Overlay or Soft Light) · `rough_cloth_linen.png` (coloured) |
| **Halftone dots** | 12 px dot screen for cut-outs and photos, and a 6-frame halftone flash on big transitions | `assets/textures/halftone_dots_fade.png` · built by `make_textures.py` |

On footage, use only a soft bottom vignette (the skill keeps textures in the graphics world).

Preview: `style_board.jpg`
