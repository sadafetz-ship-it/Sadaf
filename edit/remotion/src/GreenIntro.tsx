import React from 'react';
import {AbsoluteFill, interpolate, Easing, random} from 'remotion';

// Green intro (from the user's reference VID_20261204_201425_053, first 1.3 s), measured at 30 fps:
//  f0-2   picture fades up from dim
//  f2-10  lime corner brackets lock onto the face, closing in (no fill over the face)
//  f10-12 brackets collapse to four points that flash into white glints
//  f13-40 glints streak down the sides of the frame as lime comets (stretched to land on "one", 1.38 s)
//  f41-46 lime glow burst behind the big word ONE THING
//  f42-64 lime pixel blocks scatter around the edges, flicker and dissolve before the cut to S03 (f61)
// Yellow palette, matching the rest of the reel (the intro was recoloured from the reference's lime to yellow at the user's request)
const LIME = '#FFD000';
const LIME_L = '#FFE866';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const FACE = {x0: 290, y0: 410, x1: 690, y1: 1000};
const WORD = {cx: 540, cy: 1335, w: 880, h: 210};
export const GREEN_LEN = 66;

const Bracket: React.FC<{x: number; y: number; sx: number; sy: number; arm: number; op: number}> = ({x, y, sx, sy, arm, op}) => (
  <>
    <div style={{position: 'absolute', left: sx > 0 ? x : x - arm, top: y - 4, width: arm, height: 8, background: LIME, opacity: op, boxShadow: `0 0 18px ${LIME}`}} />
    <div style={{position: 'absolute', left: x - 4, top: sy > 0 ? y : y - arm, width: 8, height: arm, background: LIME, opacity: op, boxShadow: `0 0 18px ${LIME}`}} />
  </>
);

const Glint: React.FC<{x: number; y: number; r: number; op: number; white?: number}> = ({x, y, r, op, white = 1}) => (
  <div
    style={{
      position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: '50%', opacity: op,
      background: `radial-gradient(circle, rgba(255,255,255,${white}) 0%, ${LIME_L} 35%, rgba(255,208,0,0) 70%)`,
      boxShadow: `0 0 ${r}px ${LIME}`,
    }}
  />
);

// quadratic bezier point
const qb = (p0: number[], p1: number[], p2: number[], t: number) => [0, 1].map((i) => (1 - t) ** 2 * p0[i] + 2 * (1 - t) * t * p1[i] + t * t * p2[i]);
const COMETS = [
  {p0: [FACE.x0, FACE.y0], p1: [40, 700], p2: [150, 1560]},
  {p0: [FACE.x1, FACE.y0], p1: [1040, 700], p2: [930, 1560]},
  {p0: [FACE.x0, FACE.y1], p1: [120, 1150], p2: [260, 1700]},
  {p0: [FACE.x1, FACE.y1], p1: [960, 1150], p2: [820, 1700]},
];

// pixel blocks: edges, top and bottom only (never over the face)
const BLOCKS = new Array(70).fill(0).map((_, i) => {
  const zone = random(`z${i}`);
  const size = [28, 40, 56, 70][Math.floor(random(`s${i}`) * 4)];
  let x: number, y: number;
  // left-side pixel blocks removed at the user's request: blocks live on the bottom, the right edge and the top only
  if (zone < 0.55) { x = 250 + random(`x${i}`) * 830; y = 1450 + random(`y${i}`) * 470; }
  else if (zone < 0.9) { x = 850 + random(`x${i}`) * 230; y = 250 + random(`y${i}`) * 1250; }
  else { x = 300 + random(`x${i}`) * 780; y = random(`y${i}`) * 240; }
  // snap to a 14 px grid so they read as pixels
  x = Math.round(x / 14) * 14; y = Math.round(y / 14) * 14;
  const start = 42 + Math.floor(random(`a${i}`) * 7);
  const end = 52 + Math.floor(random(`b${i}`) * 9); // gone by the cut to S03 (f61)
  const col = [LIME, LIME_L, '#FFC400'][Math.floor(random(`c${i}`) * 3)];
  return {x, y, size, start, end: Math.min(60, Math.max(end, start + 6)), col, op: 0.55 + random(`o${i}`) * 0.4, i};
});

export const GreenIntro: React.FC<{f: number}> = ({f}) => {
  const ease = Easing.bezier(0.2, 0.8, 0.2, 1);
  // 1. dim fade-up
  const dim = interpolate(f, [0, 3], [0.55, 0], clamp);
  // 2. brackets closing in, then collapsing to points
  const close = interpolate(f, [2, 10], [0, 1], {...clamp, easing: ease});
  const inflate = (1 - close) * 120;
  const bx0 = FACE.x0 - inflate, bx1 = FACE.x1 + inflate, by0 = FACE.y0 - inflate, by1 = FACE.y1 + inflate;
  const arm = interpolate(f, [2, 4, 10, 12], [30, 80, 80, 6], clamp);
  const bOp = interpolate(f, [2, 3, 11, 12], [0, 1, 1, 0], clamp);
  // 3. flash: points become white glints
  const flash = interpolate(f, [11, 12, 15], [0, 0.22, 0], clamp);
  const gl = interpolate(f, [11, 12, 14], [0, 1, 0.6], clamp);
  // 4. comets
  const cometT = (ff: number) => interpolate(ff, [13, 40], [0, 1], {...clamp, easing: Easing.inOut(Easing.sin)});
  const cometOp = interpolate(f, [12, 14, 37, 41], [0, 1, 1, 0], clamp);
  // 5. glow burst behind ONE THING (screen blend so the word stays readable)
  const burst = interpolate(f, [40, 41, 43, 48], [0, 1, 0.8, 0], clamp);
  const burstScale = interpolate(f, [40, 48], [0.8, 1.15], clamp);

  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {dim > 0 ? <AbsoluteFill style={{background: 'black', opacity: dim}} /> : null}
      {bOp > 0 ? (
        <>
          <Bracket x={bx0} y={by0} sx={1} sy={1} arm={arm} op={bOp} />
          <Bracket x={bx1} y={by0} sx={-1} sy={1} arm={arm} op={bOp} />
          <Bracket x={bx0} y={by1} sx={1} sy={-1} arm={arm} op={bOp} />
          <Bracket x={bx1} y={by1} sx={-1} sy={-1} arm={arm} op={bOp} />
        </>
      ) : null}
      {flash > 0 ? <AbsoluteFill style={{background: 'white', opacity: flash, mixBlendMode: 'screen'}} /> : null}
      {gl > 0 && f < 15
        ? [[FACE.x0, FACE.y0], [FACE.x1, FACE.y0], [FACE.x0, FACE.y1], [FACE.x1, FACE.y1]].map(([x, y], i) => <Glint key={i} x={x} y={y} r={34} op={gl} />)
        : null}
      {cometOp > 0
        ? COMETS.map((c, ci) =>
            new Array(24).fill(0).map((_, k) => {
              const t = cometT(f - k * 0.25);
              if (f - k * 0.25 < 13) return null;
              const [x, y] = qb(c.p0, c.p1, c.p2, t);
              return <Glint key={`${ci}-${k}`} x={x} y={y} r={k === 0 ? 24 : 16 - k * 0.55} op={cometOp * (1 - k / 24) * (k === 0 ? 1 : 0.55)} white={k < 2 ? 1 : 0.15} />;
            })
          )
        : null}
      {burst > 0 ? (
        <div
          style={{
            position: 'absolute', left: WORD.cx - WORD.w / 2, top: WORD.cy - WORD.h / 2, width: WORD.w, height: WORD.h, borderRadius: 30,
            background: `radial-gradient(60% 70% at 50% 50%, rgba(255,240,150,.95), rgba(255,208,0,.75) 45%, rgba(255,208,0,0) 100%)`,
            boxShadow: `0 0 120px 40px rgba(255,208,0,.6)`, filter: 'blur(10px)', opacity: burst, scale: String(burstScale), mixBlendMode: 'screen',
          }}
        />
      ) : null}
      {BLOCKS.map((b) => {
        if (f < b.start || f > b.end) return null;
        const flick = random(`f${b.i}-${Math.floor(f / 2)}`) > 0.25 ? 1 : 0.3;
        const fade = interpolate(f, [b.start, b.start + 1, b.end - 3, b.end], [0, 1, 1, 0], clamp);
        return (
          <div key={b.i} style={{position: 'absolute', left: b.x, top: b.y, width: b.size, height: b.size, background: b.col, opacity: b.op * flick * fade, boxShadow: `0 0 22px ${b.col}`}} />
        );
      })}
    </AbsoluteFill>
  );
};
