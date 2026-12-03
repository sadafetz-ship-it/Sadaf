#!/usr/bin/env python3
"""Liquid glass v3 — closer to the user's “Liquid Glass in 15 seconds” reference.
Real edge refraction: an SVG feDisplacementMap driven by a map built from the panel's rounded-rect shape.
 - near the rim the background is sampled from OUTSIDE the panel (bent around the thick edge, like a lens)
 - the middle is magnified ~8 %
 - R/G/B are displaced by slightly different amounts → thin chromatic fringe at the rim
 - thin specular rim highlights (top bright, bottom softer), no dark tint, soft drop shadow."""
import base64, io, numpy as np
from PIL import Image

CSS = """
.lg3{position:absolute;overflow:hidden;box-shadow:0 22px 44px rgba(0,0,0,.38),0 2px 6px rgba(0,0,0,.25)}
.lg3 .rim{position:absolute;inset:0;border-radius:inherit;pointer-events:none;
  box-shadow:inset 0 2.5px 1px -0.5px rgba(255,255,255,1),inset 2px 0 1px -0.5px rgba(255,255,255,.55),inset 0 -2px 1px rgba(255,255,255,.7),inset -2px 0 1px -0.5px rgba(255,255,255,.4),
             inset 0 0 0 3px rgba(255,255,255,.16),inset 0 0 26px rgba(255,255,255,.20);
  background:linear-gradient(180deg,rgba(255,255,255,.20) 0%,rgba(255,255,255,0) 16%,rgba(255,255,255,0) 84%,rgba(255,255,255,.10) 100%)}
.lg3 .sheen{position:absolute;left:4%;top:3px;width:92%;height:38%;border-radius:999px;pointer-events:none;
  background:linear-gradient(180deg,rgba(255,255,255,.16),rgba(255,255,255,0));filter:blur(2px)}
.lg3 .t,.lg3 .t *{color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.35)}
"""

def _map(w, h, r, band, edge_px, mag, scale):
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    cx, cy = w / 2, h / 2
    px, py = xs - cx, ys - cy
    hx, hy = w / 2 - r, h / 2 - r
    qx, qy = np.abs(px) - hx, np.abs(py) - hy
    outside = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))
    sdf = outside + np.minimum(np.maximum(qx, qy), 0) - r          # <0 inside
    gy, gx = np.gradient(sdf)
    n = np.hypot(gx, gy) + 1e-6; nx, ny = gx / n, gy / n              # outward normal
    t = np.clip(1 + sdf / band, 0, 1) ** 2.4                          # 1 at the rim → 0 deep inside
    sx = nx * edge_px * t - px * mag
    sy = ny * edge_px * t - py * mag
    R = np.clip(0.5 + sx / scale, 0, 1); G = np.clip(0.5 + sy / scale, 0, 1)
    img = np.dstack([R * 255, G * 255, np.full_like(R, 128), np.full_like(R, 255)]).astype(np.uint8)
    buf = io.BytesIO(); Image.fromarray(img, 'RGBA').save(buf, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

_n = [0]
def layers(src, L, T, w, h, r, edge_px=None, mag=0.13, chroma=0.09):
    """Glass layers for a panel at (L,T,w,h) with corner radius r, refracting `src` (a 1080×1920 image of what is behind)."""
    _n[0] += 1; fid = f'lg3f{_n[0]}'
    band = min(80, 0.30 * min(w, h)); edge_px = edge_px or min(130, 0.48 * min(w, h))
    scale = 2 * (edge_px + mag * max(w, h) / 2) + 4
    m = _map(int(w), int(h), r, band, edge_px, mag, scale)
    def disp(k, ch):
        return (f'<feDisplacementMap in="SourceGraphic" in2="m" scale="{scale*k:.1f}" xChannelSelector="R" yChannelSelector="G" result="d{ch}"/>'
                f'<feColorMatrix in="d{ch}" type="matrix" values="{" ".join("1 0 0 0 0" if (ch=="r" and i==0) or (ch=="g" and i==1) or (ch=="b" and i==2) else "0 0 0 0 0" for i in range(3))} 0 0 0 1 0" result="c{ch}"/>')
    svg = (f'<svg width="0" height="0" style="position:absolute"><filter id="{fid}" filterUnits="userSpaceOnUse" primitiveUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920" color-interpolation-filters="sRGB">'
           f'<feImage href="{m}" x="{L}" y="{T}" width="{w}" height="{h}" preserveAspectRatio="none" result="m"/>'
           + disp(1 - chroma, 'r') + disp(1.0, 'g') + disp(1 + chroma, 'b') +
           '<feComposite in="cr" in2="cg" operator="arithmetic" k2="1" k3="1" result="rg"/>'
           '<feComposite in="rg" in2="cb" operator="arithmetic" k2="1" k3="1"/></filter></svg>')
    img = (f'<img src="{src}" style="position:absolute;left:{-L}px;top:{-T}px;width:1080px;height:1920px;max-width:none;'
           f'filter:url(#{fid}) saturate(1.3) brightness(1.22) contrast(1.06)">')
    return svg + img + '<div class="rim"></div><div class="sheen"></div>'

def opening(L, T, w, h, r, extra=''):
    return f'<div class="lg3" style="left:{L}px;top:{T}px;width:{w}px;height:{h}px;border-radius:{r}px;{extra}">'
