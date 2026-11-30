// Figma AI pictures (glass objects on black) placed into the talking-head edit.
// Screen blend drops the black background, a radial mask hides the square edges, so only the glowing object floats in the scene.
import React from 'react';
import {Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {cl, prog, sp} from './fx';

type Pic = {file: string; at: number; out: number; x: number; y: number; size: number; rot?: number; layer: 'behind' | 'front' | 'A' | 'B' | 'C'};

export const PICS: Pic[] = [
  {file: '01_hook_shattered_dollar', at: 47, out: 150, x: -10, y: 600, size: 330, rot: -6, layer: 'front'}, // on the $30K slash, left of the head
  {file: '02_digital_products_stack', at: 119, out: 156, x: -10, y: 620, size: 320, rot: -5, layer: 'front'}, // "digital"
  {file: '03_burnout_battery', at: 196, out: 247, x: 570, y: 390, size: 540, layer: 'A'}, // beside the energy widget
  {file: '04_hourglass_clock_12h', at: 300, out: 345, x: 730, y: 200, size: 350, rot: -4, layer: 'front'}, // "working 10"
  {file: '05_calendar_no_weekends', at: 383, out: 425, x: 730, y: 200, size: 350, rot: 4, layer: 'front'}, // "clients" → "no weekends"
  {file: '06_phone_family_friends', at: 451, out: 482, x: 350, y: 930, size: 380, layer: 'B'}, // "family"
  {file: '07_plate_dumbbell_skipped', at: 528, out: 640, x: 730, y: 200, size: 350, rot: -5, layer: 'front'}, // "gym" → "meals"
  {file: '08_switch_toggle', at: 662, out: 700, x: 730, y: 190, size: 360, layer: 'front'}, // "switch"
  {file: '09_audience_ring', at: 830, out: 862, x: 360, y: 50, size: 360, layer: 'C'}, // "audience"
  {file: '10_cta_cursor_click', at: 872, out: 905, x: 730, y: 250, size: 350, rot: 4, layer: 'front'}, // CTA
];

const One: React.FC<{p: Pic}> = ({p}) => {
  const f = useCurrentFrame();
  if (f < p.at - 1 || f > p.out + 12) return null;
  const s = Math.min(1.04, sp(f, p.at, {damping: 12, stiffness: 120}));
  const ex = p.out >= 905 ? 0 : prog(f, p.out, p.out + 12);
  const t = f - p.at;
  const float = Math.sin(t / 22) * 6;
  const glow = interpolate(f, [p.at, p.at + 4, p.at + 16], [1.8, 1.4, 1], cl);
  return (
    <div style={{position: 'absolute', left: p.x, top: p.y + float, width: p.size, height: p.size, mixBlendMode: 'screen', pointerEvents: 'none',
      opacity: interpolate(f, [p.at, p.at + 4], [0, 1], cl) * (1 - ex),
      transform: `perspective(1000px) rotateY(${(1 - s) * -30}deg) rotateZ(${(p.rot ?? 0) + Math.sin(t / 40) * 1.5}deg) scale(${0.6 + 0.4 * s + 0.06 * ex})`,
      filter: `blur(${Math.max(0, (1 - s) * 14) + 14 * ex}px) brightness(${glow})`}}>
      <Img src={staticFile(`pictures/${p.file}.jpg`)} style={{width: '100%', height: '100%',
        WebkitMaskImage: 'radial-gradient(closest-side,#000 62%,transparent 100%)', maskImage: 'radial-gradient(closest-side,#000 62%,transparent 100%)'}} />
    </div>
  );
};

export const Pictures: React.FC<{layer: Pic['layer']}> = ({layer}) => <>{PICS.filter((p) => p.layer === layer).map((p) => <One key={p.file} p={p} />)}</>;
