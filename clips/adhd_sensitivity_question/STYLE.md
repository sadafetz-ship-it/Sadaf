# Style block: ADHD sensitivity clip (premium-short-form-editor)

```
STYLE  world: warm editorial — beige linen studio (footage)  +  light paper / cloth (graphics)
       accent: amber, one hue in two weights — #F5A73A on footage · #9A5210 deep amber on paper + cloth
       hero: Instrument Serif Italic (alt: Archivo Black caps) | setup: Inter Thin / ExtraLight
       textures: light paper (ground) · rough cloth (overlay on every graphic) · halftone dots 12 px (cut-outs, photos, flash)
       semantic: none
```

## 1. Fonts
| Role | Font | Notes |
|---|---|---|
| Setup words (thin sans) | **Inter Thin 100 / ExtraLight 200** | ExtraLight on footage (Thin breaks up on video at small sizes), Thin on paper cards. White on footage, ink #1D1914 on paper. |
| Hero (serif) — recommended | **Instrument Serif Italic** | Matches the topic: feeling, sensitivity, reflection. Sentence case. |
| Hero (bold sans) — alternative | **Archivo Black**, caps | Use instead of the serif if you want a louder, punchier edit. Pick one for the whole video, never both. |

Files: `assets/fonts/inter-latin-100/200-normal.woff2`, `instrument-serif-latin-400-italic.woff2`, `archivo-black-latin-400-normal.woff2` (all SIL OFL).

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

- **#F5A73A amber**: hero words on footage (9.6:1 on the clothes). It picks up the brass sconces.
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
