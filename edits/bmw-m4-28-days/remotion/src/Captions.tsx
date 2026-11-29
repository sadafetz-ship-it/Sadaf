// Lower-third caption lockup (9:16): L1 setup (Inter Light, cyan karaoke → ivory) / L2 lilac Allura pill / L3 heavy (low glow, amber dot, bar, 3D swing).
import React from 'react';
import {interpolate, interpolateColors, useCurrentFrame} from 'remotion';
import {WORDS} from './words';
import {C, HEAVY_FILL, HEAVY_FILTER} from './theme';
import {back, bloomIn, cl, InkLine, prog, ScriptPixels, wordIn} from './fx';

type Group = {start: number; end: number; l1: number[]; pill?: number[]; heavy?: number[]; bar?: 'all' | 'last'; swing?: boolean; dot?: boolean};
const SHADOW = '0 2px 3px rgba(26,20,40,.95),0 0 10px rgba(26,20,40,.85),0 0 26px rgba(26,20,40,.7)';
const R = (a: number, b: number) => Array.from({length: b - a + 1}, (_, i) => a + i);

export const GROUPS: Group[] = [
  {start: 0, end: 67, l1: [0, 1], pill: [2, 3]},
  {start: 67, end: 118, l1: R(8, 11), pill: [12, 13], heavy: [14], bar: 'all', dot: true},
  {start: 118, end: 187, l1: R(15, 18), pill: [19, 20]},
  {start: 187, end: 233, l1: R(23, 25), heavy: [26, 27], dot: false},
  {start: 233, end: 999, l1: [28, 29], pill: [30], heavy: R(31, 34), bar: 'last', swing: true, dot: true},
];

const L1Word: React.FC<{i: number}> = ({i}) => {
  const f = useCurrentFrame();
  const [w, s] = WORDS[i];
  if (f < s) return <span style={{display: 'inline-block', opacity: 0}}>{w}&nbsp;</span>;
  const color = interpolateColors(f, [s, s + 6, s + 18], [C.cyan, C.cyan, C.ivory]);
  return <span style={{...wordIn(f, s), color}}>{w}&nbsp;</span>;
};

const Pill: React.FC<{idx: number[]}> = ({idx}) => {
  const f = useCurrentFrame();
  const at = WORDS[idx[0]][1];
  const endW = Math.max(WORDS[idx[idx.length - 1]][2], at + 16);
  if (f < at - 2) return null;
  const sc = interpolate(f, [at - 2, at + 8, at + 13], [0.6, 1.06, 1], cl);
  const reveal = interpolate(f, [at + 1, endW], [0, 100], cl);
  const text = idx.map((i) => WORDS[i][0]).join(' ');
  return (
    <div style={{display: 'inline-block', marginTop: 6, borderRadius: 999, padding: '0 44px 10px', transform: `scale(${sc})`,
      opacity: interpolate(f, [at - 2, at + 3], [0, 1], cl),
      background: `linear-gradient(180deg,#E3D4EE,${C.lilac} 55%,${C.lav})`,
      boxShadow: 'inset 0 0 0 2px rgba(243,232,184,.7),0 0 22px rgba(185,154,203,.7),0 0 50px rgba(21,156,194,.35)'}}>
      <span style={{fontFamily: 'Allura', color: C.ink, fontSize: 104, lineHeight: 1.05, display: 'inline-block',
        padding: '0 80px', margin: '0 -80px', clipPath: `inset(-80px ${100 - reveal}% -80px 0)`}}>{text}</span>
    </div>
  );
};

const Heavy: React.FC<{g: Group}> = ({g}) => {
  const f = useCurrentFrame();
  const idx = g.heavy!;
  const at = WORDS[idx[0]][1];
  if (f < at - 6) return null;
  const words = idx.map((i) => WORDS[i][0].replace(/[.,?!]+$/, ''));
  const text = words.join(' ');
  const size = Math.min(156, Math.floor(1872 / (text.length + 1)));
  const wEst = text.length * size * 0.5;
  const b = bloomIn(f, at);
  const sw = g.swing
    ? {transform: `perspective(900px) rotateY(${interpolate(f, [at, at + 13, at + 22], [75, -18, -10], {...cl, easing: back})}deg) rotateZ(${interpolate(f, [at, at + 18], [-12, -3], cl)}deg)`}
    : {};
  const lastAt = WORDS[idx[idx.length - 1]][1];
  const barAt = g.bar === 'last' ? lastAt : at + 6;
  const barP = prog(f, barAt, barAt + 14);
  const dotAt = g.bar === 'last' ? lastAt : at + 10;
  const bar = (
    <span style={{position: 'absolute', left: '-0.04em', right: '-0.04em', bottom: '0.08em', height: '0.26em', borderRadius: '0.06em', zIndex: -1,
      transformOrigin: 'left', transform: `scaleX(${barP})`, background: `linear-gradient(90deg,${C.lav},${C.cyan} 55%,${C.ivory})`,
      boxShadow: '0 0 18px rgba(21,156,194,.7)'}} />
  );
  return (
    <div style={{position: 'relative', fontWeight: 620, fontSize: size, letterSpacing: -7, lineHeight: 1.02, whiteSpace: 'nowrap', isolation: 'isolate', marginTop: -2, ...sw}}>
      <InkLine x={wEst / 2} y={10} at={at} h={140} />
      <span style={{display: 'inline-block', ...b}}>
        {words.map((w, k) => (
          <span key={k} style={{position: 'relative', display: 'inline-block', isolation: 'isolate'}}>
            {g.bar === 'all' || (g.bar === 'last' && k === words.length - 1) ? bar : null}
            <span style={{background: HEAVY_FILL, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', filter: HEAVY_FILTER,
              opacity: g.swing ? interpolate(f, [WORDS[idx[k]][1] - 6, WORDS[idx[k]][1]], [0.35, 1], cl) : 1}}>{w}</span>
            {k < words.length - 1 ? <span>&nbsp;</span> : null}
          </span>
        ))}
        {g.dot === false ? <span style={{background: HEAVY_FILL, WebkitBackgroundClip: 'text', color: 'transparent', filter: HEAVY_FILTER}}>,</span> : null}
      </span>
      {g.dot ? (
        <span style={{display: 'inline-block', width: '0.15em', height: '0.15em', borderRadius: '50%', background: C.amber, marginLeft: '0.05em',
          boxShadow: `0 0 14px ${C.amber}`, transform: `scale(${interpolate(f, [dotAt, dotAt + 6, dotAt + 11], [0, 1.4, 1], cl)})`}} />
      ) : null}
      <ScriptPixels at={at} x={0} y={0} w={wEst} h={size} seed={`hv${at}`} size={Math.round(size * 0.18)} glow
        anchors={[[-0.14, 0.15], [-0.1, 0.7], [1.04, 0.05], [1.06, 0.62], [0.15, 1.0], [0.8, 1.02]]} />
    </div>
  );
};

export const Captions: React.FC = () => {
  const f = useCurrentFrame();
  const g = GROUPS.find((x) => f >= x.start && f < x.end);
  if (!g) return null;
  const ex = interpolate(f, [g.end - 7, g.end], [0, 1], cl);
  return (
    <>
    <div style={{position: 'absolute', left: -100, right: -100, bottom: 120, height: 680, pointerEvents: 'none',
      background: 'radial-gradient(60% 50% at 42% 62%,rgba(26,20,40,.62),rgba(26,20,40,.35) 55%,transparent 80%)'}} />
    <div style={{position: 'absolute', left: 0, right: 200, bottom: 270, display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center',
      opacity: 1 - ex, filter: ex > 0 ? `blur(${10 * ex}px)` : undefined}}>
      <div style={{maxWidth: 900, fontWeight: 520, fontSize: 62, letterSpacing: -1.5, color: C.ivory, lineHeight: 1.1, textShadow: SHADOW}}>
        {g.l1.map((i) => <L1Word key={i} i={i} />)}
      </div>
      {g.pill ? <Pill idx={g.pill} /> : null}
      {g.heavy ? <Heavy g={g} /> : null}
    </div>
    </>
  );
};
