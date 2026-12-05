import React from 'react';
import {AbsoluteFill, interpolate, Easing} from 'remotion';

// The yellow light on S01 and S08 (the F5 colour-wash look), animated frame by frame.
// Wash and glow use normal blending, which matches the approved stills; the sweep uses screen so it reads as light.
// f = frame inside the scene, d = scene length in frames. Short scenes (S01 = 8 f) get the same moves, compressed.
const FPS = 30;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export const YellowLight: React.FC<{f: number; d: number}> = ({f, d}) => {
  const K = Math.min(1, d / 33);
  const long = d > 18;
  const t = f / FPS;
  const out = long ? interpolate(f, [d - 7, d - 1], [1, 0], clamp) : 1; // light fades away before the cut to S09

  // 1. Colour wash: floods in with a bright flash, then pulses gently
  const washIn = interpolate(f, [0, 4 * K + 1], [0, 1], {...clamp, easing: Easing.out(Easing.quad)});
  const washFlash = interpolate(f, [0, 2, 8 * K + 2], [1.8, 1.3, 1], clamp);
  const washPulse = long ? 1 - 0.09 * (1 - Math.cos((2 * Math.PI * Math.max(0, t - 0.26)) / 0.76)) : 1;

  // 2. Glow light: switches on like a lamp (flicker), breathes and drifts across the frame
  const fk = [0, 1.2, 2.4, 3.75, 5.1, 6.9].map((x) => x * K);
  const flicker = interpolate(f, fk, [0, 1, 0.25, 1, 0.45, 1], clamp);
  const breathe = long && f > 9 ? 0.8 + 0.2 * Math.cos((2 * Math.PI * (t - 0.3)) / 0.66) : 1;
  const glowBright = interpolate(f, [0, 2, 9 * K + 1], [2.2, 1.6, 1], clamp) + (breathe - 0.8) * 0.6;
  const p = f / Math.max(1, d - 1);
  const ease = Easing.inOut(Easing.sin);
  const gx = interpolate(p, [0, 0.6, 1], [12, 34, 26], {...clamp, easing: ease});
  const gy = interpolate(p, [0, 0.6, 1], [30, 46, 60], {...clamp, easing: ease});

  // 3. Light sweep: a soft diagonal band of light crosses the shot
  const s0 = long ? 10 : 0;
  const sd = long ? 23 : d;
  const sp = interpolate(f, [s0, s0 + sd], [0, 1], {...clamp, easing: Easing.bezier(0.45, 0, 0.25, 1)});
  const sweepOp = interpolate(sp, [0, 0.15, 0.8, 1], [0, 1, 1, 0], clamp);

  return (
    <AbsoluteFill style={{opacity: out}}>
      <AbsoluteFill
        style={{
          background: 'rgba(255,208,0,.62)',
          opacity: washIn * washPulse,
          filter: `brightness(${washFlash})`,
        }}
      />
      <AbsoluteFill
        style={{
          background: `radial-gradient(70% 55% at ${gx}% ${gy}%, rgba(255,232,102,.55), rgba(255,208,0,.18) 60%, rgba(23,10,18,.15))`,
          opacity: flicker * breathe,
          filter: `brightness(${glowBright})`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: -700,
          top: -300,
          width: 520,
          height: 2600,
          rotate: '18deg',
          translate: `${sp * 2300}px 0`,
          opacity: sweepOp,
          background:
            'linear-gradient(90deg, rgba(255,208,0,0), rgba(255,224,90,.55) 35%, rgba(255,250,220,.7) 50%, rgba(255,224,90,.55) 65%, rgba(255,208,0,0))',
          mixBlendMode: 'screen',
          filter: 'blur(28px)',
        }}
      />
    </AbsoluteFill>
  );
};
