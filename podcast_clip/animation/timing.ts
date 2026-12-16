// House timing constants, measured on the 14 reference edits (30 fps).
import { Easing, interpolate } from 'remotion';

export const T = {
  heroLead: 4,        // hero entrance starts ~4 f early so it is readable ON the spoken onset (measured median lead +0.02 s)
  heroIn: 6,          // hero blur 20->0 px, scale 105->100 %
  setupIn: 3,         // setup word ghost (30 %) -> solid
  captionOut: 4,      // phrase blurs out at clause end
  blurIn: 7,          // incoming shot defocus-in (median 7 f, p25-p75 5-10)
  blurOut: 4,         // outgoing shot defocus-out (median 4 f, p25-p75 2-7)
  settleFrames: 45,   // settle-out: 50 % done at ~13 f, 90 % at ~29 f -> ease-out quad over ~45 f
  settleFrom: 1.06,   // A-roll opens ~104-108 %; DATA/UI/PROP use 1.08-1.10
  chipPop: 6,         // scale 0 -> 110 -> 100 %
  lowerThirdIn: 8,
};

export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const easeOutQuad = (t: number) => 1 - (1 - t) * (1 - t);
export const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

/** 0->1 progress of a move that starts at `start` and lasts `dur` frames, eased out. */
export const prog = (frame: number, start: number, dur: number, ease = easeOut) =>
  ease(interpolate(frame, [start, start + Math.max(1, dur)], [0, 1], clamp));

/** Settle-out camera: scale from `from` to 1 with an ease-out quad over T.settleFrames. */
export const settleScale = (frame: number, from = T.settleFrom, frames = T.settleFrames) =>
  1 + (from - 1) * (1 - easeOutQuad(Math.min(1, Math.max(0, frame / frames))));

/** Defocus in at the head of a shot and out at its tail (px of gaussian blur). */
export const defocus = (frame: number, dur: number, inF = T.blurIn, outF = T.blurOut, maxIn = 24, maxOut = 16) => {
  if (frame < inF) return interpolate(frame, [0, inF], [maxIn, 0], { ...clamp, easing: Easing.out(Easing.quad) });
  if (outF > 0 && frame > dur - outF) return interpolate(frame, [dur - outF, dur], [0, maxOut], { ...clamp, easing: Easing.in(Easing.quad) });
  return 0;
};
