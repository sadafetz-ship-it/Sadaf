import React from 'react';
import { AbsoluteFill, Audio, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame } from 'remotion';
import { SettleShot } from '../components/SettleShot';
import { DrawPath } from '../components/Diagrams';
import { Grain, Vignette, DotGrid } from '../textures/Textures';
import { clamp, easeOut, prog } from '../timing';
import { DATA } from './data';

/* Palette A · Concepts red */
const C = { black: '#0A080B', char: '#2E2A2D', red: '#9B1D28', redHi: '#C3242F', cream: '#F1D5C8', white: '#FFFFFF', shirt: '#DED3CF' };
const SERIF = "'Instrument Serif', Georgia, serif";
const HEAVY = "Anton, 'Bebas Neue', Impact, sans-serif";
const HAND = "Caveat, cursive";
const FPS = DATA.fps;
const fr = (t: number) => Math.round(t * FPS);
const VIDEO = staticFile('raw.mp4');

type Block = { kind: string; t0: number; t1: number; f0: number; f1: number; props: any };

/* ---------- shared pieces ---------- */
const pop = (f: number, at: number, d = 6) => {             // 0 -> 110 -> 100 %
  const p = interpolate(f, [at, at + d * 0.6, at + d], [0, 1.1, 1], clamp);
  return p;
};
const blurIn = (f: number, at: number, d = 6) => {
  const p = prog(f, at, d);
  return { opacity: f >= at ? p : 0, filter: `blur(${(1 - p) * 18}px)`, transform: `scale(${1.06 - 0.06 * p})` };
};
const Footage: React.FC<{ from: number; gray?: number; blur?: number; style?: React.CSSProperties }> = ({ from, gray = 0, blur = 0, style }) => (
  <OffthreadVideo src={VIDEO} muted startFrom={from} style={{ width: '100%', height: '100%', objectFit: 'cover',
    filter: `grayscale(${gray}) contrast(${1 + gray * 0.15}) blur(${blur}px)`, ...style }} />
);
const Halftone: React.FC<{ opacity?: number; size?: number }> = ({ opacity = 0.35, size = 7 }) => (
  <AbsoluteFill style={{ backgroundImage: `radial-gradient(circle, rgba(0,0,0,.9) 32%, transparent 36%)`, backgroundSize: `${size}px ${size}px`, opacity, mixBlendMode: 'multiply' }} />
);
const PaperTex: React.FC<{ color?: string }> = ({ color = C.cream }) => (
  <AbsoluteFill style={{ background: `radial-gradient(120% 90% at 30% 20%, ${color} 0%, #e4c4b6 100%)` }}>
    <AbsoluteFill style={{ backgroundImage: 'repeating-linear-gradient(17deg, rgba(0,0,0,.025) 0 2px, transparent 2px 6px)' }} />
  </AbsoluteFill>
);
const Tape: React.FC<{ x: number | string; y: number | string; rot?: number; w?: number }> = ({ x, y, rot = -8, w = 170 }) => (
  <div style={{ position: 'absolute', left: x, top: y, width: w, height: 46, background: 'rgba(238,228,205,.82)', transform: `rotate(${rot}deg)`,
    boxShadow: '0 2px 6px rgba(0,0,0,.25)', clipPath: 'polygon(0 6%,4% 0,9% 8%,15% 0,100% 4%,96% 50%,100% 94%,90% 100%,85% 92%,78% 100%,0 96%,3% 50%)' }} />
);
/* red stage spotlight (from the user's caption reference) */
const Spotlight: React.FC<{ intensity?: number }> = ({ intensity = 1 }) => (
  <AbsoluteFill style={{ background: '#1a0306' }}>
    <AbsoluteFill style={{ background: `radial-gradient(70% 55% at 50% 52%, rgba(155,29,40,${0.95 * intensity}) 0%, rgba(110,14,22,.9) 45%, #160204 100%)` }} />
    <AbsoluteFill style={{ background: `conic-gradient(from 180deg at 50% -2%, transparent 160deg, rgba(255,70,70,${0.42 * intensity}) 172deg, rgba(255,120,110,${0.55 * intensity}) 180deg, rgba(255,70,70,${0.42 * intensity}) 188deg, transparent 200deg)`, filter: 'blur(18px)' }} />
    <AbsoluteFill style={{ background: 'radial-gradient(110% 70% at 50% 45%, transparent 55%, rgba(0,0,0,.7) 100%)' }} />
    <Grain opacity={0.08} />
  </AbsoluteFill>
);
/* the caption lockup: italic serif setup over heavy condensed caps (user's reference) */
const Lockup: React.FC<{ setup?: string; hero?: string; at: number; heroAt: number; size?: number; color?: string; setupColor?: string }> =
  ({ setup, hero, at, heroAt, size = 200, color = C.white, setupColor = C.white }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ textAlign: 'center', lineHeight: 0.92 }}>
      {setup && <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: size * 0.36, color: setupColor, ...blurIn(f, at, 5), marginBottom: size * 0.02 }}>{setup}</div>}
      {hero && <div style={{ fontFamily: HEAVY, fontSize: size, color, textTransform: 'uppercase', letterSpacing: '-0.01em', ...blurIn(f, heroAt, 6) }}>{hero}</div>}
    </div>
  );
};

/* ---------- captions on footage ---------- */
type Cue = { in_f: number; out_f: number; words: readonly { word: string; hero: boolean; in_f: number }[] };
const CaptionTrack: React.FC = () => {
  const f = useCurrentFrame();
  const cue = (DATA.cues as readonly Cue[]).find((c) => f >= c.in_f && f < c.out_f);
  if (!cue) return null;
  const hi = cue.words.findIndex((w) => w.hero);
  const setup = hi >= 0 ? cue.words.slice(0, hi) : cue.words;
  const hero = hi >= 0 ? cue.words[hi] : null;
  const tail = hi >= 0 ? cue.words.slice(hi + 1) : [];
  const out = prog(f, cue.out_f - 4, 4);
  const word = (w: Cue['words'][number], size: number) => {
    const p = prog(f, w.in_f, 3);
    return <span key={w.in_f + w.word} style={{ opacity: f >= w.in_f ? 0.35 + 0.65 * p : 0, marginRight: size * 0.24 }}>{w.word}</span>;
  };
  const shadow = '0 3px 10px rgba(0,0,0,.75), 0 0 34px rgba(0,0,0,.55)';
  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'flex-start', top: '56%', opacity: 1 - out, filter: `blur(${out * 8}px)` }}>
      <div style={{ position: 'absolute', top: -110, width: 1300, height: 520, background: 'radial-gradient(ellipse at center, rgba(0,0,0,.55) 0%, rgba(0,0,0,.25) 42%, transparent 70%)' }} />
      {setup.length > 0 && <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 72, color: C.white, textShadow: shadow, whiteSpace: 'nowrap', position: 'relative' }}>
        {setup.map((w) => word(w, 72))}</div>}
      {hero && <div style={{ fontFamily: HEAVY, fontSize: 176, lineHeight: 0.95, color: C.white, textTransform: 'uppercase', textShadow: shadow, WebkitTextStroke: '7px rgba(10,8,11,.55)', paintOrder: 'stroke fill',
        whiteSpace: 'nowrap', position: 'relative', ...blurIn(f, hero.in_f, 6) }}>{hero.word}</div>}
      {tail.length > 0 && <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 58, color: C.white, textShadow: shadow, position: 'relative', marginTop: 6 }}>
        {tail.map((w) => word(w, 58))}</div>}
    </AbsoluteFill>
  );
};

/* ---------- inserts (frame 0 = insert start) ---------- */
const PathScene: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame(); const g = fr(3.12) - b.f0;
  const d = 'M 540 1500 C 380 1350 760 1230 560 1080 S 330 820 560 690 S 720 470 540 360';
  return (<AbsoluteFill style={{ background: C.black }}>
    <AbsoluteFill style={{ background: `radial-gradient(90% 60% at 50% 40%, ${C.char} 0%, ${C.black} 100%)` }} />
    <DotGrid color={C.cream} opacity={0.1} spacing={28} size={2} />
    <svg width={1080} height={1920} style={{ position: 'absolute' }}>
      <g strokeDasharray="2 26" strokeLinecap="round"><DrawPath d={d} at={2} dur={34} stroke={C.redHi} width={12} /></g>
      <circle cx={540} cy={1500} r={22 * pop(f, 0)} fill={C.cream} />
      <circle cx={540} cy={360} r={34 * pop(f, g)} fill={C.red} stroke={C.cream} strokeWidth={6} />
    </svg>
    <div style={{ position: 'absolute', top: 1545, width: '100%', textAlign: 'center', fontFamily: SERIF, fontStyle: 'italic', fontSize: 64, color: C.cream, ...blurIn(f, 2, 6) }}>you</div>
    <div style={{ position: 'absolute', top: 210, width: '100%', textAlign: 'center', fontFamily: HEAVY, fontSize: 110, color: C.cream, transform: `scale(${pop(f, g)})` }}>MENTOR</div>
    <Grain opacity={0.07} />
  </AbsoluteFill>);
};
const NameTag: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame(); const at = fr(b.props.at) - b.f0;
  const drop = interpolate(f, [at, at + 7, at + 11], [-900, 30, 0], { ...clamp, easing: easeOut });
  return (<AbsoluteFill style={{ background: C.black }}>
    <Footage from={b.f0} gray={1} blur={7} style={{ opacity: 0.55, transform: 'scale(1.08)' }} />
    <Vignette corner={0.8} bottom={0.6} />
    <div style={{ position: 'absolute', left: 150, top: 760, width: 780, height: 360, transform: `translateY(${drop}px) rotate(-4deg)`, boxShadow: '0 30px 60px rgba(0,0,0,.55)' }}>
      <PaperTex /><Tape x={300} y={-22} rot={-3} w={190} />
      <div style={{ position: 'absolute', inset: 0, display: 'grid', placeContent: 'center', textAlign: 'center' }}>
        <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 56, color: C.char }}>{b.props.sub}</div>
        <div style={{ fontFamily: HEAVY, fontSize: 150, color: C.red, lineHeight: 1 }}>{b.props.name}</div>
      </div>
    </div>
    <Grain opacity={0.07} />
  </AbsoluteFill>);
};
const Poster: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame(); const at = fr(b.props.at) - b.f0; const s = interpolate(f, [0, 8], [1.25, 1], { ...clamp, easing: easeOut });
  const holes = Array.from({ length: 16 }, (_, i) => i);
  return (<AbsoluteFill><Spotlight />
    <div style={{ position: 'absolute', left: 150, top: 300, width: 780, height: 1160, background: '#0d0b0c', transform: `scale(${s}) rotate(2deg)`, boxShadow: '0 40px 80px rgba(0,0,0,.6)' }}>
      {[24, 724].map((x) => holes.map((i) => <div key={x + '-' + i} style={{ position: 'absolute', left: x, top: 30 + i * 70, width: 32, height: 40, borderRadius: 6, background: C.cream, opacity: 0.85 }} />))}
      <div style={{ position: 'absolute', left: 80, right: 80, top: 40, bottom: 40, overflow: 'hidden' }}>
        <Footage from={b.f0} gray={1} style={{ transform: 'scale(1.15)' }} /><Halftone opacity={0.3} />
        <AbsoluteFill style={{ background: 'linear-gradient(180deg, transparent 50%, rgba(0,0,0,.85) 100%)' }} />
        <div style={{ position: 'absolute', bottom: 60, width: '100%', textAlign: 'center' }}>
          <Lockup setup="it kind of seemed" hero={b.props.title} at={0} heroAt={at} size={118} />
          <div style={{ color: C.cream, fontSize: 44, letterSpacing: 10, marginTop: 14, opacity: prog(f, at + 6, 8) }}>★★★★★</div>
        </div>
      </div>
    </div>
  </AbsoluteFill>);
};
const Stamp: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame(); const at = fr(b.props.at) - b.f0;
  const s = interpolate(f, [at, at + 4], [1.6, 1], { ...clamp, easing: easeOut }); const shake = f >= at && f < at + 6 ? (random(`s${f}`) - 0.5) * 18 : 0;
  return (<AbsoluteFill style={{ transform: `translate(${shake}px, ${shake * 0.6}px)` }}>
    <Footage from={b.f0} gray={1} /><Halftone opacity={0.18} /><Vignette />
    {f >= at && <div style={{ position: 'absolute', top: 1060, width: '100%', display: 'grid', placeItems: 'center' }}>
      <div style={{ transform: `scale(${s}) rotate(-7deg)`, border: `10px solid ${C.redHi}`, padding: '8px 30px', fontFamily: HEAVY, fontSize: 118, color: C.redHi, whiteSpace: 'nowrap',
        background: 'rgba(10,8,11,.35)', opacity: 0.95, maskImage: 'radial-gradient(circle at 30% 40%, #000 60%, rgba(0,0,0,.7) 100%)' }}>{b.props.text}</div></div>}
  </AbsoluteFill>);
};
const TypeCardScene: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame(); const at = fr(b.props.at) - b.f0;
  return (<AbsoluteFill style={{ background: C.black }}>
    <div style={{ position: 'absolute', left: 90, top: 520, width: 900, height: 880, transform: 'rotate(-2deg)', boxShadow: '0 40px 90px rgba(0,0,0,.6)' }}>
      <PaperTex /><Tape x={-30} y={-16} rot={-24} /><Tape x={760} y={830} rot={-20} />
      <div style={{ position: 'absolute', inset: 70, display: 'grid', placeContent: 'center', textAlign: 'center' }}>
        <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 64, color: C.char, lineHeight: 1.1, ...blurIn(f, 0, 6) }}>{b.props.setup}</div>
        <div style={{ fontFamily: HEAVY, fontSize: 250, color: C.red, lineHeight: 1, marginTop: 20, ...blurIn(f, at, 6) }}>{b.props.hero}</div>
      </div>
    </div>
    <Grain opacity={0.07} />
  </AbsoluteFill>);
};
const Notes: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame();
  const spots = [[110, 640, -6], [420, 930, 4], [150, 1230, -3]];
  return (<AbsoluteFill style={{ background: C.char }}>
    <AbsoluteFill style={{ background: `radial-gradient(90% 70% at 50% 35%, #3a3538 0%, ${C.black} 100%)` }} />
    <DotGrid color={C.cream} opacity={0.08} spacing={30} size={2} />
    <div style={{ position: 'absolute', top: 330, width: '100%' }}><Lockup setup="blessed me with" hero="NOT ONLY" at={0} heroAt={fr(28.12) - b.f0} size={150} /></div>
    {b.props.items.map(([t, s]: [string, number], i: number) => {
      const at = fr(s) - b.f0 - 3; const p = pop(f, at, 7); const [x, y, r] = spots[i];
      return <div key={t} style={{ position: 'absolute', left: x, top: y, width: 560, height: 230, transform: `scale(${p}) rotate(${r}deg)`, opacity: f >= at ? 1 : 0, boxShadow: '0 24px 40px rgba(0,0,0,.5)' }}>
        <PaperTex /><div style={{ position: 'absolute', left: 250, top: -16, width: 34, height: 34, borderRadius: '50%', background: C.redHi, boxShadow: '0 4px 6px rgba(0,0,0,.4)' }} />
        <div style={{ position: 'absolute', inset: 0, display: 'grid', placeItems: 'center', fontFamily: HAND, fontSize: 92, color: C.black }}>{t}</div></div>;
    })}
    <Grain opacity={0.07} />
  </AbsoluteFill>);
};
const Polaroid: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame(); const at = fr(b.props.at) - b.f0;
  const drop = interpolate(f, [0, 9], [0, 1], { ...clamp, easing: easeOut });
  const write = interpolate(f, [at, at + 14], [0, 100], clamp);
  return (<AbsoluteFill style={{ background: C.black }}>
    <AbsoluteFill style={{ background: `radial-gradient(80% 60% at 50% 42%, #3a2a26 0%, ${C.black} 100%)` }} />
    <div style={{ position: 'absolute', left: 210, top: 420, width: 640, height: 780, background: '#efe7dc', transform: 'rotate(9deg)', filter: 'blur(3px) brightness(.6)' }} />
    <div style={{ position: 'absolute', left: 150, top: 360, width: 780, height: 980, background: '#f3ece2', padding: '40px 40px 220px', boxShadow: '0 40px 90px rgba(0,0,0,.65)',
      transform: `translateY(${(1 - drop) * -260}px) rotate(${-5 + drop * 2}deg) scale(${1.1 - 0.1 * drop})` }}>
      <div style={{ width: '100%', height: '100%', overflow: 'hidden' }}><Footage from={b.f0} gray={0.85} style={{ transform: 'scale(1.2) translateY(6%)', filter: 'grayscale(.85) sepia(.35) contrast(1.1)' }} /></div>
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 50, textAlign: 'center', fontFamily: HAND, fontSize: 110, color: C.red, clipPath: `inset(0 ${100 - write}% 0 0)` }}>{b.props.text}</div>
      <Tape x={300} y={-22} rot={2} />
    </div>
    <Grain opacity={0.07} />
  </AbsoluteFill>);
};
const RedCard: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame(); const [a1, a2, a3] = b.props.ats.map((t: number) => fr(t) - b.f0 - 2);
  return (<AbsoluteFill><Spotlight />
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 92, color: C.white, ...blurIn(f, a1, 5) }}>{b.props.setup}</div>
      <div style={{ fontFamily: HEAVY, fontSize: 230, lineHeight: 0.92, color: C.white, textAlign: 'center', ...blurIn(f, a2, 6) }}>GOOD<br />PEOPLE</div>
      <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 80, color: C.cream, marginTop: 14, ...blurIn(f, a3, 5) }}>{b.props.tag}</div>
    </AbsoluteFill>
  </AbsoluteFill>);
};
const EndCard: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame();
  return (<AbsoluteFill style={{ background: C.black }}>
    <Footage from={b.f0} gray={1} style={{ opacity: 0.55 }} /><Halftone opacity={0.35} />
    <AbsoluteFill style={{ background: C.red, mixBlendMode: 'multiply', opacity: 0.85 }} />
    <AbsoluteFill style={{ background: 'conic-gradient(from 180deg at 50% -2%, transparent 165deg, rgba(255,90,90,.35) 180deg, transparent 195deg)', filter: 'blur(16px)' }} />
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 84, color: C.cream, ...blurIn(f, 0, 5) }}>and</div>
      {b.props.words.map(([w, t]: [string, number]) => {
        const at = fr(t) - b.f0 - 2; const s = interpolate(f, [at, at + 4], [1.5, 1], { ...clamp, easing: easeOut });
        const last = w === 'FORWARD';
        return <div key={w} style={{ fontFamily: HEAVY, fontSize: last ? 250 : 200, lineHeight: 0.95, color: last ? C.red : C.white, background: last ? C.cream : 'transparent',
          padding: last ? '0 26px' : 0, opacity: f >= at ? 1 : 0, transform: `scale(${s}) rotate(${last ? -2 : 0}deg)` }}>{w}</div>;
      })}
    </AbsoluteFill>
    <Grain opacity={0.09} />
  </AbsoluteFill>);
};
const INSERTS: Partial<Record<string, React.FC<{ b: Block }>>> = { path: PathScene, nametag: NameTag, poster: Poster, stamp: Stamp, typecard: TypeCardScene, notes: Notes, polaroid: Polaroid, redcard: RedCard, endcard: EndCard };

/* ---------- footage block with treatments ---------- */
const FootageBlock: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame(); const abs = b.f0 + f;
  let gray = 0; for (const [a, z] of DATA.treat.gray) if (abs >= fr(a) - 6 && abs < fr(z)) gray = Math.max(gray, interpolate(abs, [fr(a) - 6, fr(a)], [0, 1], clamp));
  const [fa, fz] = DATA.treat.focus; const blur = abs >= fr(fa) && abs < fr(fz) + 4 ? interpolate(abs, [fr(fa), fr(fz), fr(fz) + 4], [10, 2, 0], clamp) : 0;
  return <><Footage from={b.f0} gray={gray} blur={blur} /><Vignette corner={0.45} bottom={0.5} /><Grain opacity={0.05} /></>;
};

export const MentorEdit: React.FC = () => {
  const blocks = DATA.blocks as unknown as Block[];
  return (
    <AbsoluteFill style={{ background: C.black }}>
      <Audio src={VIDEO} />
      {blocks.map((b, k) => {
        const dur = b.f1 - b.f0; const Ins = INSERTS[b.kind];
        const punch = DATA.treat.punch.map((t) => fr(t) - b.f0).filter((p) => p >= 0 && p < dur);
        return (
          <Sequence key={k} from={b.f0} durationInFrames={dur}>
            <SettleShot dur={dur} from={Ins ? 1.08 : 1.06} blurIn={k === 0 ? 0 : 7} blurOut={k === blocks.length - 1 ? 0 : 4} punchAt={punch}>
              {Ins ? <Ins b={b} /> : <FootageBlock b={b} />}
            </SettleShot>
          </Sequence>
        );
      })}
      <CaptionTrack />
    </AbsoluteFill>
  );
};
