// Object elements (Figma AI 3D objects, cut out to transparent PNG) placed into the talking-head edit.
// Each object springs in with a 3D turn, floats and tilts gently, and carries a soft shadow + accent rim glow.
import React from 'react';
import {Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {cl, prog, sp} from './fx';

type Obj = {file: string; at: number; out: number; x: number; y: number; w: number; rot?: number; from?: 'left' | 'right' | 'up' | 'down';
  layer: 'front' | 'A' | 'B' | 'C'};

// User: "Remove the assets" — no object elements in the video for now.
export const OBJECTS: Obj[] = [];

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
