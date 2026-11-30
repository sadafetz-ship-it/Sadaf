// Object elements (Figma AI 3D objects, cut out to transparent PNG) placed into the talking-head edit.
// Each object springs in with a 3D turn, floats and tilts gently, and carries a soft shadow + accent rim glow.
import React from 'react';
import {Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {cl, prog, sp} from './fx';

type Obj = {file: string; at: number; out: number; x: number; y: number; w: number; rot?: number; from?: 'left' | 'right' | 'up' | 'down';
  layer: 'front' | 'A' | 'B' | 'C'};

export const OBJECTS: Obj[] = [
  {file: '01_cash_stack', at: 47, out: 112, x: 8, y: 640, w: 270, rot: -8, from: 'left', layer: 'front'}, // "$30,000 business" — left of the head
  {file: '02_tablet_ebook', at: 120, out: 156, x: 30, y: 600, w: 230, rot: -10, from: 'left', layer: 'front'}, // "digital products"
  {file: '03_battery_low', at: 196, out: 247, x: 640, y: 560, w: 410, rot: -12, from: 'right', layer: 'A'}, // "burnout"
  {file: '04_alarm_clock', at: 300, out: 345, x: 770, y: 170, w: 270, rot: 8, from: 'right', layer: 'front'}, // "10 to 12 hours"
  {file: '05_calendar_x', at: 383, out: 425, x: 770, y: 170, w: 270, rot: -6, from: 'right', layer: 'front'}, // "no weekends"
  {file: '06_phone_missed_call', at: 451, out: 482, x: 400, y: 940, w: 290, rot: -6, from: 'up', layer: 'B'}, // "family or friends"
  {file: '07_dumbbell_plate', at: 528, out: 640, x: 745, y: 200, w: 320, rot: 4, from: 'right', layer: 'front'}, // "gym… meals"
  {file: '08_toggle_on', at: 662, out: 700, x: 745, y: 230, w: 320, rot: -6, from: 'right', layer: 'front'}, // "switch"
  {file: '09_audience_avatars', at: 830, out: 862, x: 390, y: 50, w: 300, rot: 0, from: 'down', layer: 'C'}, // "audience"
  {file: '10_hand_pointer', at: 872, out: 905, x: 790, y: 230, w: 240, rot: 14, from: 'right', layer: 'front'}, // "link in bio"
];

const OFF = {left: [-260, 40], right: [260, 40], up: [0, 220], down: [0, -220]} as const;

const One: React.FC<{o: Obj}> = ({o}) => {
  const f = useCurrentFrame();
  if (f < o.at - 1 || f > o.out + 14) return null;
  const s = sp(f, o.at, {damping: 11, stiffness: 120});
  const inv = 1 - Math.min(1, s);
  const ex = o.out >= 905 ? 0 : prog(f, o.out, o.out + 12);
  const [dx, dy] = OFF[o.from ?? 'up'];
  const t = f - o.at;
  const floatY = Math.sin(t / 20) * 8, tilt = Math.sin(t / 34) * 3;
  const glow = interpolate(f, [o.at, o.at + 5, o.at + 18], [26, 20, 14], cl);
  return (
    <div style={{position: 'absolute', left: o.x, top: o.y, width: o.w, pointerEvents: 'none',
      opacity: interpolate(f, [o.at, o.at + 4], [0, 1], cl) * (1 - ex),
      transform: `perspective(1100px) translate3d(${dx * inv + 60 * ex}px, ${dy * inv + floatY - 40 * ex}px, ${-300 * inv}px) rotateY(${(o.from === 'left' ? 40 : -40) * inv}deg) rotateZ(${(o.rot ?? 0) * (0.4 + 0.6 * Math.min(1, s)) + tilt}deg) scale(${0.7 + 0.3 * Math.min(1.06, s) + 0.08 * ex})`,
      filter: `blur(${Math.max(0, 12 * inv) + 12 * ex}px)`}}>
      {/* soft contact shadow */}
      <div style={{position: 'absolute', left: '15%', right: '15%', bottom: -18, height: 26, borderRadius: '50%', background: 'rgba(0,0,0,.55)', filter: 'blur(14px)'}} />
      <Img src={staticFile(`objects/${o.file}.png`)} style={{width: '100%', display: 'block',
        filter: `drop-shadow(0 0 ${glow}px rgba(101,126,252,.55)) drop-shadow(0 0 ${glow * 2}px rgba(192,82,233,.3)) drop-shadow(0 18px 24px rgba(0,0,0,.55))`}} />
    </div>
  );
};

export const Pictures: React.FC<{layer: Obj['layer'] | 'behind'}> = ({layer}) => <>{OBJECTS.filter((o) => o.layer === layer).map((o) => <One key={o.file} o={o} />)}</>;
