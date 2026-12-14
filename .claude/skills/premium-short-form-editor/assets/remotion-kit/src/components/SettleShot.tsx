import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { T, defocus, settleScale } from '../timing';

/**
 * The house shot wrapper: opens scaled up and soft, settles to 100 % with an ease-out
 * (half the move in ~13 f, 90 % by ~29 f) and defocuses out at its tail.
 * Use for EVERY shot: A-roll (from 1.06) and inserts (DATA/UI/PROP 1.08-1.10).
 */
export const SettleShot: React.FC<{ dur: number; from?: number; blurIn?: number; blurOut?: number;
  punchAt?: number[]; children: React.ReactNode }> = ({ dur, from = T.settleFrom, blurIn = T.blurIn, blurOut = T.blurOut, punchAt = [], children }) => {
  const f = useCurrentFrame();
  let s = settleScale(f, from);
  // zoom punch: +3 % in 2 f on a stressed word, relaxing over 8 f
  for (const p of punchAt) if (f >= p && f < p + 10) s *= f < p + 2 ? 1 + 0.015 * (f - p + 1) : 1 + 0.03 * (1 - (f - p - 2) / 8);
  return (
    <AbsoluteFill style={{ transform: `scale(${s})`, filter: `blur(${defocus(f, dur, blurIn, blurOut)}px)` }}>{children}</AbsoluteFill>
  );
};

/** 2-4 f colour-inverted flicker used on the cut out of the hook (V09, V12). pattern: 1 = inverted. */
export const InvertFlicker: React.FC<{ pattern?: number[]; children: React.ReactNode }> = ({ pattern = [1, 0, 1, 1], children }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ filter: pattern[f] ? 'invert(1) hue-rotate(180deg)' : undefined }}>{children}</AbsoluteFill>;
};
