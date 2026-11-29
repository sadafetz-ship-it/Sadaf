// BMW M4 edit — main composition: camera, layering (title behind the head), grade, explainer, captions, grain, progress bar, SFX.
import React from 'react';
import {AbsoluteFill, continueRender, delayRender, interpolate, OffthreadVideo, staticFile, useCurrentFrame} from 'remotion';
import {Captions} from './Captions';
import {BeamReveal, Explainer} from './Explainer';
import {cl, easeInOut, prog} from './fx';
import {Calendar, EdgeFlash, HotTake, JobCard, Orders, PlanCard, Slash, Sparkles, ThoughtBubble, TitleBehind} from './Overlays';
import {Sfx} from './Sfx';
import {C, CUT, DURATION} from './theme';

const fontHandle = delayRender('fonts');
const faces = [
  new FontFace('Inter', `url(${staticFile('fonts/Inter.woff2')})`, {weight: '100 900'}),
  new FontFace('Allura', `url(${staticFile('fonts/Allura.woff2')})`),
  new FontFace('Antonio', `url(${staticFile('fonts/Antonio-700.woff2')})`, {weight: '700'}),
];
Promise.all(faces.map((ff) => ff.load())).then((ls) => { ls.forEach((l) => document.fonts.add(l)); continueRender(fontHandle); });

/** Camera track from the storyboard. */
const camera = (f: number): React.CSSProperties => {
  let s = 1, ox = 420, oy = 640, blur = 0, tx = 0, ty = 0;
  if (f < CUT.explain) {
    if (f < 8) s = 1 + 0.08 * prog(f, 0, 8);
    else if (f < 30) s = 1.08 - 0.05 * prog(f, 8, 30, easeInOut);
    else if (f < 88) s = 1.03 + 0.01 * prog(f, 30, 88, (t) => t);
    else s = 1.04 + 0.02 * prog(f, 88, 103, easeInOut);
    const o = prog(f, 88, 103, easeInOut);
    ox = 420 + (850 - 420) * o; oy = 640 + (760 - 640) * o;
    if (f >= 69 && f <= 71) { tx = [6, -6, 3][f - 69]; ty = [-4, 4, -2][f - 69]; }
  } else {
    oy = 620;
    if (f < 196) { const p = prog(f, CUT.back, 196); s = 1.12 - 0.12 * p; blur = 28 * (1 - p); }
    else if (f < 243) s = 1 + 0.03 * prog(f, 196, 243, (t) => t);
    else s = 1.03 + 0.05 * prog(f, 243, 251);
    if (f >= 251) { tx = Math.sin(f / 9) * 2; ty = Math.cos(f / 11) * 2; }
  }
  return {transform: `translate(${tx}px, ${ty}px) scale(${s})`, transformOrigin: `${ox}px ${oy}px`, filter: blur ? `blur(${blur}px)` : undefined};
};

const Grain: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', inset: 0, opacity: 0.07, mixBlendMode: 'overlay', pointerEvents: 'none'}}>
      <filter id="gn"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={Math.floor(f / 2)} stitchTiles="stitch" /></filter>
      <rect width={1080} height={1920} filter="url(#gn)" />
    </svg>
  );
};

const Progress: React.FC = () => {
  const f = useCurrentFrame();
  const w = ((f + 1) / DURATION) * 1080;
  return (
    <>
      <div style={{position: 'absolute', left: 0, top: 0, height: 8, width: w, background: `linear-gradient(90deg,${C.lav},${C.cyan})`, boxShadow: `0 0 12px ${C.cyan}`}} />
      <div style={{position: 'absolute', left: w - 7, top: -3, width: 14, height: 14, borderRadius: '50%', background: '#fff', boxShadow: `0 0 12px ${C.cyan}`}} />
    </>
  );
};

const Leak: React.FC<{at: number; side: 'left' | 'right'; c2: string}> = ({at, side, c2}) => {
  const f = useCurrentFrame();
  if (f < at || f > at + 16) return null;
  const o = interpolate(f, [at, at + 2, at + 16], [0, 0.55, 0], cl);
  const x = side === 'left' ? '0%' : '100%';
  return <AbsoluteFill style={{opacity: o, mixBlendMode: 'screen',
    background: `radial-gradient(60% 45% at ${x} 20%,${C.ivory},transparent 70%),radial-gradient(50% 40% at ${x} 70%,${c2},transparent 70%)`}} />;
};

/** Flash back to the speaker: 1 f white flash at 70 %, overexposed fade 3 f. */
const FlashBack: React.FC = () => {
  const f = useCurrentFrame();
  if (f < CUT.back || f > CUT.back + 4) return null;
  return <AbsoluteFill style={{background: '#fff', opacity: interpolate(f, [CUT.back, CUT.back + 1, CUT.back + 4], [0.7, 0.45, 0], cl)}} />;
};

export const Main: React.FC<{ending: 'step' | 'fade'}> = ({ending}) => {
  const f = useCurrentFrame();
  const fold = ending === 'step';
  const talkVisible = f < CUT.explain + 21 || f >= CUT.back;
  const fade = ending === 'fade' ? interpolate(f, [DURATION - 7, DURATION - 1], [0, 1], cl) : 0;
  return (
    <AbsoluteFill style={{background: '#000', fontFamily: 'Inter', fontVariationSettings: "'opsz' 32", overflow: 'hidden'}}>
      <AbsoluteFill style={{...camera(f), visibility: talkVisible ? 'visible' : 'hidden'}}>
        <OffthreadVideo src={staticFile('raw.mp4')} volume={0.88} />
        <TitleBehind />
        {f >= 28 && f <= 92 ? <OffthreadVideo src={staticFile('speaker_cutout.webm')} transparent muted /> : null}
        <AbsoluteFill style={{background: 'radial-gradient(120% 70% at 50% 35%,transparent 55%,rgba(26,20,40,.45) 100%),linear-gradient(180deg,rgba(243,232,184,.06),transparent 30%,transparent 62%,rgba(26,20,40,.55) 100%)'}} />
      </AbsoluteFill>
      {talkVisible ? (
        <>
          <EdgeFlash at={0} />
          <HotTake />
          <ThoughtBubble />
          <Slash />
          <JobCard />
          <Orders />
          <Sparkles />
          <Calendar />
          <PlanCard fold={fold} />
        </>
      ) : null}
      {f >= CUT.explain && f < CUT.back ? <BeamReveal at={CUT.explain}><Explainer /></BeamReveal> : null}
      <Leak at={CUT.explain} side="left" c2={C.cyan} />
      <FlashBack />
      <Leak at={CUT.back} side="right" c2={C.lilac} />
      <Captions />
      <Grain />
      <Progress />
      <AbsoluteFill style={{background: C.ink, opacity: fade}} />
      <Sfx fold={fold} />
    </AbsoluteFill>
  );
};
