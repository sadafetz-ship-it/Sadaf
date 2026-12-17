import React from 'react';
import { AbsoluteFill, Audio, Freeze, Img, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame } from 'remotion';
import { CameraMotionBlur } from '@remotion/motion-blur';
import { MATTE } from './matte';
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
const TEX = (n: string) => staticFile('assets/tex_' + n + (['smooth', 'crumple', 'olive'].includes(n) ? '.jpg' : '.png'));
const PaperTex: React.FC<{ color?: string; kind?: 'smooth' | 'crumple' }> = ({ color = C.cream, kind = 'smooth' }) => (
  <AbsoluteFill style={{ backgroundImage: `url(${TEX(kind)})`, backgroundSize: kind === 'crumple' ? '900px 1600px' : '540px 960px', backgroundPosition: 'center', filter: 'contrast(1.35) brightness(1.05)' }}>
    <AbsoluteFill style={{ background: color, mixBlendMode: 'multiply', opacity: 0.08 }} />
    <AbsoluteFill style={{ background: 'radial-gradient(120% 90% at 30% 20%, transparent 55%, rgba(90,60,50,.18) 100%)' }} />
  </AbsoluteFill>
);
/* rough cloth texture, multiplied over a surface */
const Cloth: React.FC<{ opacity?: number }> = ({ opacity = 0.5 }) => (
  <AbsoluteFill style={{ backgroundImage: `url(${TEX('cloth')})`, backgroundSize: 'cover', mixBlendMode: 'multiply', opacity }} />
);
/* halftone dot screen */
const Dots: React.FC<{ opacity?: number; size?: number }> = ({ opacity = 0.12, size = 12 }) => (
  <AbsoluteFill style={{ backgroundImage: `url(${TEX('halftone')})`, backgroundSize: `${size * 8}px ${size * 8}px`, opacity, mixBlendMode: 'multiply' }} />
);
const Tape: React.FC<{ x: number | string; y: number | string; rot?: number; w?: number }> = ({ x, y, rot = -8, w = 170 }) => (
  <div style={{ position: 'absolute', left: x, top: y, width: w, height: 46, background: 'rgba(238,228,205,.82)', transform: `rotate(${rot}deg)`,
    boxShadow: '0 2px 6px rgba(0,0,0,.25)', clipPath: 'polygon(0 6%,4% 0,9% 8%,15% 0,100% 4%,96% 50%,100% 94%,90% 100%,85% 92%,78% 100%,0 96%,3% 50%)' }} />
);
/* torn paper strip with tape on both ends (user's reference: "OH MY GOD") */
const tornEdge = (seed: string, n = 46) => {
  const top: string[] = [], bot: string[] = [];
  for (let i = 0; i <= n; i++) { const x = (i / n) * 100;
    top.push(`${x.toFixed(2)}% ${(2 + random(seed + 't' + i) * 9).toFixed(2)}%`);
    bot.unshift(`${x.toFixed(2)}% ${(89 + random(seed + 'b' + i) * 9).toFixed(2)}%`); }
  return `polygon(${[...top, ...bot].join(',')})`;
};
const PaperStrip: React.FC<{ w: number; h: number; rot?: number; seed?: string; style?: React.CSSProperties; children: React.ReactNode }> = ({ w, h, rot = -1.5, seed = 's', style, children }) => (
  <div style={{ position: 'relative', width: w, height: h, transform: `rotate(${rot}deg)`, ...style }}>
    <div style={{ position: 'absolute', inset: 0, filter: 'drop-shadow(0 10px 14px rgba(0,0,0,.45))' }}>
      <div style={{ position: 'absolute', inset: 0, clipPath: tornEdge(seed), background: '#FAFAF7' }}>
        <AbsoluteFill style={{ backgroundImage: `url(${TEX('crumple')})`, backgroundSize: `${w * 1.3}px ${w * 2.3}px`, backgroundPosition: 'center', opacity: 0.4, mixBlendMode: 'multiply', filter: 'grayscale(1) contrast(1.15) brightness(1.25)' }} />
        {/* fibrous torn rim */}
        <AbsoluteFill style={{ boxShadow: 'inset 0 6px 6px -4px rgba(120,110,95,.35), inset 0 -6px 6px -4px rgba(120,110,95,.35)' }} />
      </div>
    </div>
    {[-1, 1].map((sd) => <div key={sd} style={{ position: 'absolute', top: -h * 0.06, [sd < 0 ? 'left' : 'right']: -w * 0.04, width: Math.max(70, w * 0.11), height: h * 1.12,
      background: 'linear-gradient(90deg, rgba(222,206,160,.78), rgba(236,224,186,.62))', transform: `rotate(${sd * 4}deg)`, mixBlendMode: 'multiply',
      clipPath: 'polygon(6% 0, 94% 2%, 100% 8%, 92% 16%, 100% 26%, 93% 38%, 100% 50%, 92% 62%, 100% 74%, 93% 86%, 100% 96%, 4% 100%, 0 90%, 7% 78%, 0 66%, 8% 54%, 0 42%, 7% 30%, 0 18%, 6% 8%)' } as React.CSSProperties} />)}
    <div style={{ position: 'absolute', inset: 0, display: 'grid', placeItems: 'center', textAlign: 'center' }}>{children}</div>
  </div>
);
/* red stage spotlight (from the user's caption reference) */
const Spotlight: React.FC<{ intensity?: number }> = ({ intensity = 1 }) => (
  <AbsoluteFill style={{ background: '#1a0306' }}>
    <AbsoluteFill style={{ background: `radial-gradient(70% 55% at 50% 52%, rgba(155,29,40,${0.95 * intensity}) 0%, rgba(110,14,22,.9) 45%, #160204 100%)` }} />
    <AbsoluteFill style={{ background: `conic-gradient(from 180deg at 50% -2%, transparent 160deg, rgba(255,70,70,${0.42 * intensity}) 172deg, rgba(255,120,110,${0.55 * intensity}) 180deg, rgba(255,70,70,${0.42 * intensity}) 188deg, transparent 200deg)`, filter: 'blur(18px)' }} />
    <Cloth opacity={0.55} /><Dots opacity={0.14} />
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

/* generated image plate with slow push-in */
const Plate: React.FC<{ src: string; b: Block; from?: number; to?: number; origin?: string; style?: React.CSSProperties }> = ({ src, b, from = 1.0, to = 1.07, origin = '50% 50%', style }) => {
  const f = useCurrentFrame(); const k = interpolate(f, [0, b.f1 - b.f0], [from, to], clamp);
  return <Img src={staticFile('assets/g_' + src)} style={{ position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${k})`, transformOrigin: origin, ...style }} />;
};
type FlyFrom = 'bottom' | 'top' | 'left' | 'right';
const OBJ_AT: Record<string, number> = { gift: 2, chess: 3, computer: 1, hands: 2 };
const flyStyle = (f: number, at: number, from: FlyFrom, dur: number): React.CSSProperties => {
  const t = f - at;
  if (t < 0) return { opacity: 0 };
  const d = from === 'bottom' || from === 'right' ? 1 : -1; const axis = from === 'left' || from === 'right' ? 'X' : 'Y';
  const dist = axis === 'X' ? 1300 : 2000;
  const off = interpolate(t, [0, 4, 6, 8], [dist * d, -0.07 * 260 * d, 0.02 * 260 * d, 0], { ...clamp, easing: (x) => x });
  const sc = interpolate(t, [0, 4, 8], [1.08, 0.97, 1], clamp);
  const drift = interpolate(t, [8, dur], [0, 1], clamp);            // keeps moving after it lands
  return { transform: `translate${axis}(${off}px) translateY(${-drift * 24}px) scale(${sc * (1 + drift * 0.03)})`, transformOrigin: '50% 60%' };
};
const FlyObj: React.FC<{ src: string; at: number; from: FlyFrom; dur: number; shadow?: boolean }> = ({ src, at, from, dur, shadow = true }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={flyStyle(f, at, from, dur)}>
    <Img src={staticFile('assets/obj_' + src)} style={{ position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: shadow ? 'drop-shadow(0 30px 30px rgba(0,0,0,.35))' : undefined }} />
  </AbsoluteFill>;
};
const TSHADOW = '0 4px 14px rgba(0,0,0,.6), 0 0 40px rgba(0,0,0,.45)';
const TopLockup: React.FC<{ setup: string; hero: string; heroAt: number; top: number; size?: number; color?: string }> = ({ setup, hero, heroAt, top, size = 170, color = C.white }) => (
  <div style={{ position: 'absolute', top, width: '100%', textShadow: TSHADOW }}><Lockup setup={setup} hero={hero} at={0} heroAt={heroAt} size={size} color={color} /></div>
);
/* retro OS window (from the user's .exe reference) */
const RetroWindow: React.FC<{ title: string; x: number; y: number; w: number; h: number; scale?: number; children?: React.ReactNode }> = ({ title, x, y, w, h, scale = 1, children }) => (
  <div style={{ position: 'absolute', left: x, top: y, width: w, height: h, background: '#C9C6C0', border: '3px solid #F4F2EE', borderRightColor: '#55524D', borderBottomColor: '#55524D',
    boxShadow: '0 14px 30px rgba(0,0,0,.45)', transform: `scale(${scale})`, fontFamily: "'Courier New', monospace" }}>
    <div style={{ height: 34, background: 'linear-gradient(90deg, #8E1A24, #C3242F)', color: '#fff', fontSize: 22, fontWeight: 700, display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 8px' }}>
      <span>{title}</span><span style={{ display: 'flex', gap: 4 }}>{['_', '□', '×'].map((c) => <span key={c} style={{ width: 22, height: 20, background: '#C9C6C0', color: '#111', fontSize: 16, display: 'grid', placeItems: 'center', border: '2px solid #F4F2EE', borderRightColor: '#55524D', borderBottomColor: '#55524D' }}>{c}</span>)}</span>
    </div>
    <div style={{ position: 'absolute', top: 34, left: 0, right: 0, bottom: 0, display: 'grid', placeItems: 'center' }}>{children}</div>
  </div>
);

/* ---------- captions on footage ---------- */
type Cue = { in_f: number; out_f: number; words: readonly { word: string; hero: boolean; in_f: number }[] };
const cueAt = (f: number) => (DATA.cues as readonly Cue[]).find((c) => f >= c.in_f && f < c.out_f);
const isBehind = (_f: number) => false && MATTE.size > 0;   // captions now live in the lower third
const heroSize = (w: string) => Math.min(400, Math.round(1010 / (0.47 * Math.max(3, w.length))));
/* big hero word placed behind the speaker's head (rendered inside the footage block, under the cut-out) */
const HeroBehind: React.FC<{ abs: number }> = ({ abs }) => {
  const cue = cueAt(abs); if (!cue || !isBehind(abs)) return null;
  const hero = cue.words.find((w) => w.hero); if (!hero) return null;
  const out = prog(abs, cue.out_f - 4, 4); const k = prog(abs, hero.in_f - 4, 7);
  const word = hero.word.replace(/[?.,!]/g, '').toUpperCase();
  return <div style={{ position: 'absolute', top: 250, width: '100%', textAlign: 'center', fontFamily: HEAVY, fontSize: heroSize(word), lineHeight: 0.9, color: C.white,
    letterSpacing: '-0.01em', textShadow: '0 10px 40px rgba(0,0,0,.35)', opacity: (abs >= hero.in_f - 4 ? k : 0) * (1 - out),
    filter: `blur(${(1 - k) * 22 + out * 10}px)`, transform: `translateY(${(1 - k) * 60}px) scale(${1.12 - 0.12 * k})` }}>{word}</div>;
};
/* lower-third captions: each word slides up into place one by one (grey -> white, 4 f), phrase lifts out */
const CAP_Y = 1370;                                    // top of the caption block (lower third, clear of the UI safe zone)
const CaptionTrack: React.FC = () => {
  const f = useCurrentFrame();
  const cue = cueAt(f);
  if (!cue) return null;
  const hi = cue.words.findIndex((w) => w.hero);
  const setup = hi >= 0 ? cue.words.slice(0, hi) : cue.words;
  const hero = hi >= 0 ? cue.words[hi] : null;
  const tail = hi >= 0 ? cue.words.slice(hi + 1) : [];
  const out = 0; /* reference: phrase hard-cuts out */
  const shadow = '0 3px 10px rgba(0,0,0,.75), 0 0 34px rgba(0,0,0,.55)';
  const slide = (onset: number, d: number, dist: number, bl: number, sc: number): React.CSSProperties => {
    const st = onset - 2; const p = prog(f, st, d); const ghost = f - st < 3;
    return { display: 'inline-block', opacity: f >= st ? p : 0, transform: `translateY(${(1 - p) * dist}px) scale(${sc - (sc - 1) * p})`, transformOrigin: '50% 100%',
      filter: p < 1 ? `blur(${(1 - p) * bl}px)` : undefined, color: ghost ? '#A5A5A5' : C.white };
  };
  /* ADHD setup word: appears in place at ~70 % size on the baseline, grey, and grows to full size / white in 3 f */
  const grow = (onset: number, size: number): React.CSSProperties => {
    /* reference (VID_20261213): word appears in place ~0.55 em low, grey + soft, slides up to the baseline in 5 f (ease-out) and turns white */
    const st = onset - 1; const t = f - st;
    if (t < 0) return { display: 'inline-block', opacity: 0 };
    const y = interpolate(t, [0, 1, 2, 3, 5], [0.55, 0.36, 0.2, 0.09, 0], clamp) * size;
    const g = interpolate(t, [0, 4], [0, 1], { ...clamp, easing: easeOut }); const c = Math.round(140 + 115 * g);
    return { display: 'inline-block', transform: `translateY(${y}px) scale(${0.94 + 0.06 * g})`, transformOrigin: '50% 100%',
      opacity: interpolate(t, [0, 2], [0.45, 1], clamp), filter: t < 2 ? `blur(${(2 - t) * 1.2}px)` : undefined, color: `rgb(${c},${c},${c})` };
  };
  const line = (ws: readonly Cue['words'][number][], size: number) => ws.map((w) =>
    <span key={w.in_f + w.word} style={{ ...grow(w.in_f, size), whiteSpace: 'nowrap', margin: `0 ${size * 0.12}px` }}>{w.word}</span>);
  /* ADHD hero: the word sits in a label box that fades from dark to full colour over 4 f, dashed outline around it */
  const label = (onset: number, word: string) => {
    const st = onset - 2; const t = f - st; if (t < 0) return null;
    const card = /^mentor/i.test(word);   /* red card only for MENTOR (user) */
    const p = interpolate(t, [0, 4], [0, 1], { ...clamp, easing: easeOut });
    return <div style={{ position: 'relative', display: 'inline-block', marginTop: 14, opacity: interpolate(t, [0, 2], [0.5, 1], clamp), transform: `translateY(${interpolate(t, [0, 1, 2, 3, 5], [80, 52, 29, 13, 0], clamp)}px) scale(${0.94 + 0.06 * p})` }}>
      {card && <div style={{ position: 'absolute', inset: -10, border: '3px dashed rgba(255,255,255,.85)', borderRadius: 6, opacity: interpolate(t, [1, 4], [0, 1], clamp) }} />}
      <div style={card ? { background: C.redHi, filter: `brightness(${0.3 + 0.7 * p})`, opacity: 0.35 + 0.65 * p, borderRadius: 4, padding: '4px 34px 0', boxShadow: '0 10px 30px rgba(0,0,0,.35)' }
        : { padding: '4px 0 0', textShadow: '0 4px 14px rgba(0,0,0,.8), 0 0 40px rgba(0,0,0,.5)' }}>
        <span style={{ fontFamily: HEAVY, fontSize: 150, lineHeight: 1.05, color: C.white, opacity: 0.4 + 0.6 * p, textTransform: 'uppercase', whiteSpace: 'nowrap' }}>{word}</span>
      </div></div>;
  };
  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'flex-start', top: CAP_Y, opacity: 1 - out, filter: out > 0 ? `blur(${out * 8}px)` : undefined, transform: `translateY(${-out * 30}px)` }}>
      <div style={{ position: 'absolute', top: -130, width: 1400, height: 560, background: 'radial-gradient(ellipse at center, rgba(0,0,0,.6) 0%, rgba(0,0,0,.28) 45%, transparent 72%)' }} />
      {setup.length > 0 && <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 70, textShadow: shadow, maxWidth: 960, textAlign: 'center', lineHeight: 1.12, position: 'relative', overflow: 'visible' }}>{line(setup, 70)}</div>}
      {hero && <div style={{ position: 'relative' }}>{label(hero.in_f, hero.word)}</div>}
      {tail.length > 0 && <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 58, textShadow: shadow, maxWidth: 960, textAlign: 'center', lineHeight: 1.12, position: 'relative', marginTop: 6 }}>{line(tail, 58)}</div>}
    </AbsoluteFill>
  );
};

/* ---------- inserts (frame 0 = insert start) ---------- */
/* real sticky note: square, glue strip on top, bottom-right corner curling up */
const POSTIT = { yellow: '#EBD55E', blue: '#86C6DA', pink: '#EC8DB0' };
const slap = (f: number, at: number) => {
  if (f < at) return { s: 0, dr: 0, bl: 0, o: 0 };
  const t = f - at;
  return { s: interpolate(t, [0, 3, 5, 8], [1.55, 0.94, 1.02, 1], clamp), dr: interpolate(t, [0, 3, 8], [14, -2, 0], clamp), bl: interpolate(t, [0, 2], [6, 0], clamp), o: interpolate(t, [0, 1], [0.4, 1], clamp) };
};
const Sticky: React.FC<{ x: number; y: number; w: number; h: number; rot: number; at: number; color?: string; children: React.ReactNode }> = ({ x, y, w, h, rot, at, color, children }) => {
  const f = useCurrentFrame(); const k = slap(f, at);
  if (k.s === 0) return null;
  return (
  <div style={{ position: 'absolute', left: x, top: y, width: w, height: h, transform: `rotate(${rot + k.dr}deg) scale(${k.s})`, transformOrigin: '50% 40%', filter: k.bl > 0.5 ? `blur(${k.bl}px)` : undefined, opacity: k.o }}>
    {/* shadow under the lifted corner */}
    <div style={{ position: 'absolute', left: '8%', right: '2%', bottom: -6, height: '40%', background: 'rgba(0,0,0,.55)', filter: 'blur(14px)', transform: 'skewX(-8deg) rotate(2deg)', transformOrigin: '0 100%' }} />
    <div style={{ position: 'absolute', inset: 0, clipPath: 'polygon(0 0, 100% 0, 100% 84%, 86% 100%, 0 100%)', boxShadow: '0 4px 8px rgba(0,0,0,.35)' }}>
      <AbsoluteFill style={{ backgroundImage: `url(${TEX('crumple')})`, backgroundSize: `${Math.max(w, h) * 1.6}px ${Math.max(w, h) * 2.84}px`, backgroundPosition: `${(x * 7) % 100}% ${(y * 3) % 100}%`, filter: 'contrast(1.35) brightness(1.06)' }} />
      {color && <AbsoluteFill style={{ background: color, mixBlendMode: 'multiply', opacity: 0.9 }} />}
      {/* glue strip */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: '17%', background: 'linear-gradient(180deg, rgba(0,0,0,.10), rgba(0,0,0,.04))', borderBottom: '1px solid rgba(0,0,0,.06)' }} />
      {/* curl shading toward the bottom-right */}
      <AbsoluteFill style={{ background: 'linear-gradient(160deg, transparent 55%, rgba(0,0,0,.10) 80%, rgba(255,255,255,.18) 100%)' }} />
      <div style={{ position: 'absolute', inset: 0, display: 'grid', placeItems: 'center', textAlign: 'center', padding: '14% 8% 8%' }}>{children}</div>
    </div>
    {/* the folded-up corner */}
    <div style={{ position: 'absolute', right: 0, bottom: 0, width: '14%', height: '16%', background: `linear-gradient(135deg, rgba(0,0,0,.0) 0 49%, ${color ?? '#DCD6CC'} 50%)`, filter: 'brightness(.82)', clipPath: 'polygon(0 100%, 100% 0, 0 0)', boxShadow: '-3px -3px 6px rgba(0,0,0,.3)' }} />
  </div>
  );
};
const PathScene: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame(); const g = fr(3.12) - b.f0;
  const d = 'M 540 1400 C 380 1300 760 1200 560 1060 S 330 900 560 800 S 680 740 560 700';
  return (<AbsoluteFill style={{ background: C.black }}>
    <AbsoluteFill style={{ background: `radial-gradient(90% 60% at 50% 40%, ${C.char} 0%, ${C.black} 100%)` }} />
    <DotGrid color={C.cream} opacity={0.1} spacing={28} size={2} />
    <svg width={1080} height={1920} style={{ position: 'absolute' }}>
      <g strokeDasharray="2 26" strokeLinecap="round"><DrawPath d={d} at={2} dur={30} stroke={C.redHi} width={12} /></g>
    </svg>
    <div style={{ position: 'absolute', top: 150, width: '100%', textAlign: 'center', fontFamily: SERIF, fontStyle: 'italic', fontSize: 70, color: C.cream, ...blurIn(f, 0, 6) }}>along the way</div>
    <Sticky x={380} y={1390} w={320} h={310} rot={-5} at={2} color={POSTIT.blue}><div style={{ fontFamily: HAND, fontSize: 140, color: C.black }}>you</div></Sticky>
    <Sticky x={290} y={240} w={500} h={460} rot={3} at={g} color={POSTIT.yellow}><div style={{ fontFamily: HEAVY, fontSize: 132, color: C.red, lineHeight: 1 }}>MENTOR</div></Sticky>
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
  const ry = interpolate(f, [0, 9, 12, 15], [-540, 8, -2, 0], { ...clamp, easing: easeOut }); const tz = interpolate(f, [0, 9], [-900, 0], { ...clamp, easing: easeOut });
  const holes = Array.from({ length: 16 }, (_, i) => i);
  return (<AbsoluteFill style={{ background: C.black }}><Spotlight intensity={0.55} /><AbsoluteFill style={{ background: 'rgba(10,8,11,.45)' }} />
    <div style={{ position: 'absolute', left: 150, top: 300, width: 780, height: 1160, background: '#0d0b0c', transform: `perspective(1600px) translateY(140px) translateZ(${tz}px) rotateY(${ry}deg) scale(${s * 0.86}) rotate(3deg)`, transformOrigin: '50% 50%', boxShadow: '0 40px 80px rgba(0,0,0,.6)', backfaceVisibility: 'visible' }}>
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
    <Footage from={b.f0} style={{ filter: 'brightness(1.08) contrast(1.05)' }} />
    {f >= at && <div style={{ position: 'absolute', top: 1480, width: '100%', display: 'grid', placeItems: 'center' }}>
      <div style={{ transform: `scale(${s}) rotate(-7deg)`, border: `10px solid ${C.redHi}`, padding: '8px 30px', fontFamily: HEAVY, fontSize: 118, color: C.redHi, whiteSpace: 'nowrap',
        background: 'rgba(10,8,11,.35)', opacity: 0.95, maskImage: 'radial-gradient(circle at 30% 40%, #000 60%, rgba(0,0,0,.7) 100%)' }}>{b.props.text}</div></div>}
  </AbsoluteFill>);
};
const TypeCardScene: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame(); const at = fr(b.props.at) - b.f0;
  return (<AbsoluteFill style={{ background: C.black }}>
    <Plate src="dinner.png" b={b} from={1.08} to={1.0} style={{ filter: 'brightness(.8)' }} />
    <div style={{ position: 'absolute', left: 130, top: 600, width: 820, height: 720, transform: 'rotate(-2deg)', boxShadow: '0 40px 90px rgba(0,0,0,.6)' }}>
      <PaperTex kind="crumple" /><Tape x={-30} y={-16} rot={-24} /><Tape x={680} y={670} rot={-20} />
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
  const spots = [[110, 560, -6], [560, 820, 5], [170, 1200, -3]];
  return (<AbsoluteFill style={{ background: C.char }}>
    <Plate src="desk.png" b={b} from={1.0} to={1.06} style={{ filter: 'brightness(.7)' }} />
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(10,8,11,.7) 0%, transparent 35%)' }} />
    <div style={{ position: 'absolute', top: 330, width: '100%' }}><Lockup setup="blessed me with" hero="NOT ONLY" at={0} heroAt={fr(28.12) - b.f0} size={150} /></div>
    <svg width={1080} height={1920} style={{ position: 'absolute' }}><g strokeDasharray="1 22"><DrawPath d="M 820 520 C 900 600 880 700 760 760" at={fr(28.9) - b.f0 - 8} dur={8} stroke={C.cream} width={10} /></g>
      <DrawPath d="M 790 730 L 752 764 L 800 778" at={fr(28.9) - b.f0} dur={3} stroke={C.cream} width={10} /></svg>
    {b.props.items.map(([t, s]: [string, number], i: number) => {
      const at = fr(s) - b.f0 - 3; const [x, y, r] = spots[i];
      return <Sticky key={t} x={x} y={y} w={400} h={380} rot={r} at={at} color={[POSTIT.yellow, POSTIT.pink, POSTIT.blue][i]}><div style={{ fontFamily: HAND, fontSize: t.length > 11 && !t.includes(' ') ? 74 : 96, color: C.black, lineHeight: 1.05 }}>{t}</div></Sticky>;
    })}
    <Grain opacity={0.07} />
  </AbsoluteFill>);
};
const Polaroid: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame(); const at = fr(b.props.at) - b.f0;
  const dy = interpolate(f, [0, 5, 8, 11], [-1500, 40, -10, 0], clamp); const dbl = interpolate(f, [0, 5], [3, 0], clamp);
  const write = interpolate(f, [at, at + 14], [0, 100], clamp);
  return (<AbsoluteFill style={{ background: C.black }}>
    <AbsoluteFill style={{ backgroundImage: `url(${TEX('olive')})`, backgroundSize: 'cover', filter: 'brightness(.62) saturate(.8)' }} />
    <AbsoluteFill style={{ background: 'radial-gradient(90% 70% at 50% 45%, transparent 40%, rgba(0,0,0,.55) 100%)' }} />
    <div style={{ position: 'absolute', left: 210, top: 420, width: 640, height: 780, background: `#efe7dc url(${TEX('crumple')}) center / 760px 1350px`, transform: 'rotate(9deg)', filter: 'blur(3px) brightness(.6)' }} />
    <div style={{ position: 'absolute', left: 150, top: 360, width: 780, height: 980, background: `#f3ece2 url(${TEX('crumple')}) center / 760px 1350px`, padding: '40px 40px 220px', boxShadow: '0 40px 90px rgba(0,0,0,.65)',
      transform: `perspective(1800px) translateY(${dy}px) rotateX(${interpolate(f, [0, 6, 9, 12], [65, -6, 2, 0], clamp)}deg) rotate(${interpolate(f, [0, 8], [-14, -3], clamp)}deg)`, transformOrigin: '50% 0%' }}>
      <div style={{ position: 'relative', width: '100%', height: '100%', overflow: 'hidden' }}>{/* face (61 %, 27 % of source) centred in the 700x720 photo window (user) */}<Footage from={b.f0} gray={0.85} style={{ position: 'absolute', width: 920, height: 1636, left: 350 - 0.61 * 920, top: 345 - 0.27 * 1636, filter: 'grayscale(.85) sepia(.35) contrast(1.1)' }} /></div>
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
    <svg width={1080} height={1920} style={{ position: 'absolute' }}><DrawPath d="M 238 1186 C 420 1172 640 1198 852 1178" at={a2 + 7} dur={8} stroke={C.cream} width={13} /></svg>
  </AbsoluteFill>);
};
const EndCard: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame();
  let sh = 0; for (const [, t] of b.props.words as [string, number][]) { const a = fr(t) - b.f0 - 2; if (f >= a && f < a + 5) sh = (random(`e${f}`) - 0.5) * 22 * (1 - (f - a) / 5); }
  return (<AbsoluteFill style={{ background: C.black, transform: `translate(${sh}px, ${sh * 0.5}px)` }}>
    <Footage from={b.f0} gray={1} style={{ opacity: 0.55 }} /><Halftone opacity={0.35} />
    <AbsoluteFill style={{ background: C.red, mixBlendMode: 'multiply', opacity: 0.85 }} />
    <AbsoluteFill style={{ background: 'conic-gradient(from 180deg at 50% -2%, transparent 165deg, rgba(255,90,90,.35) 180deg, transparent 195deg)', filter: 'blur(16px)' }} />
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 84, color: C.cream, ...blurIn(f, 0, 5) }}>and</div>
      {b.props.words.map(([w, t]: [string, number]) => {
        const at = fr(t) - b.f0 - 2; const s = interpolate(f, [at, at + 4], [1.5, 1], { ...clamp, easing: easeOut });
        const last = w === 'FORWARD';
        if (last) return <div key={w} style={{ opacity: f >= at ? 1 : 0, transform: `scale(${s})`, marginTop: 18 }}>
          <PaperStrip w={900} h={300} rot={-2} seed="fwd"><div style={{ fontFamily: HEAVY, fontSize: 230, lineHeight: 1, color: '#111', paddingTop: 8 }}>{w}</div></PaperStrip></div>;
        return <div key={w} style={{ fontFamily: HEAVY, fontSize: 200, lineHeight: 0.95, color: C.white, opacity: f >= at ? 1 : 0, transform: `scale(${s})` }}>{w}</div>;
      })}
    </AbsoluteFill>
    <Grain opacity={0.09} />
  </AbsoluteFill>);
};
const ChessScene: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame(); const at = fr(b.props.at) - b.f0;
  const bub = pop(f, at - 2, 7);
  return (<AbsoluteFill style={{ background: '#111' }}>
    <Plate src="bg_chessboard2.png" b={b} from={1.06} to={1.0} origin="50% 45%" />
    <FlyObj src="chessboard2.png" at={OBJ_AT.chess} from="bottom" dur={b.f1 - b.f0} />
    <svg width={1080} height={1920} style={{ position: 'absolute' }}><g strokeDasharray="1 24"><DrawPath d="M 930 1400 C 1010 1180 900 980 720 930" at={OBJ_AT.chess + 8} dur={9} stroke={C.redHi} width={12} /></g>
      <DrawPath d="M 760 900 L 712 930 L 765 958" at={OBJ_AT.chess + 16} dur={3} stroke={C.redHi} width={12} /></svg>
    <AbsoluteFill style={{ boxShadow: 'inset 0 0 140px 40px rgba(255,255,255,.25)', backdropFilter: 'none' }} />
    {/* speech bubble pointing at the red king */}
    {f >= at - 2 && <div style={{ position: 'absolute', left: 250, top: 120, width: 580, transform: `scale(${bub})`, transformOrigin: '50% 100%' }}>
      <div style={{ position: 'relative', background: C.redHi, border: `6px solid ${C.black}`, padding: '14px 0 6px', textAlign: 'center', fontFamily: HEAVY, fontSize: 150, lineHeight: 1, color: C.cream, boxShadow: '0 16px 30px rgba(0,0,0,.45)' }}>
        THE ONE<Dots opacity={0.12} />
      </div>
      <div style={{ position: 'absolute', left: 250, bottom: -66, width: 0, height: 0, borderLeft: '34px solid transparent', borderRight: '34px solid transparent', borderTop: `70px solid ${C.black}` }} />
      <div style={{ position: 'absolute', left: 260, bottom: -52, width: 0, height: 0, borderLeft: '24px solid transparent', borderRight: '24px solid transparent', borderTop: `52px solid ${C.redHi}` }} />
    </div>}
    {/* torn paper strip under the king */}
    <div style={{ position: 'absolute', left: 110, top: 1430, transform: `scale(${pop(f, 1, 7)})`, transformOrigin: '50% 50%' }}>
      <PaperStrip w={860} h={210} rot={-1.5} seed="chess"><div style={{ fontFamily: HEAVY, fontSize: 96, color: '#111', lineHeight: 0.95 }}>I HAD A FEW, BUT…</div></PaperStrip>
    </div>
    <Grain opacity={0.08} />
  </AbsoluteFill>);
};
const ComputerScene: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame(); const at = fr(b.props.at) - b.f0;
  const name: string = b.props.name; const n = Math.floor(interpolate(f, [at + 4, at + 4 + name.length * 1.2], [0, name.length], clamp));
  const cursor = Math.floor(f / 8) % 2 === 0;
  return (<AbsoluteFill style={{ background: '#0F3825' }}>
    <Plate src="bg_computer.png" b={b} from={1.03} to={1.0} origin="50% 45%" />
    <FlyObj src="computer.png" at={OBJ_AT.computer} from="bottom" dur={b.f1 - b.f0} />
    <Cloth opacity={0.4} />
    <div style={{ position: 'absolute', top: 300, width: '100%', textAlign: 'center', fontFamily: SERIF, fontStyle: 'italic', fontSize: 70, color: C.cream, textShadow: TSHADOW, ...blurIn(f, 0, 6) }}>the one that sticks out the most</div>
    {f >= at && <RetroWindow title="mentor.exe" x={318} y={700} w={442} h={322} scale={pop(f, at, 6)}>
      <div style={{ textAlign: 'center' }}>
        <div style={{ fontSize: 22, color: '#333', marginBottom: 8 }}>{"C:\\MENTORS> open"}</div>
        <div style={{ fontFamily: HEAVY, fontSize: 78, color: C.red, lineHeight: 1 }}>{name.slice(0, n)}<span style={{ opacity: cursor ? 1 : 0, color: C.black }}>_</span></div>
      </div>
    </RetroWindow>}
    <Grain opacity={0.08} />
  </AbsoluteFill>);
};
const GiftScene: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame(); const at = fr(b.props.at) - b.f0;
  return (<AbsoluteFill style={{ background: C.black }}>
    <Plate src="bg_gift_hill.png" b={b} from={1.0} to={1.05} origin="50% 60%" />
    <FlyObj src="gift_hill.png" at={OBJ_AT.gift} from="top" dur={b.f1 - b.f0} />
    <TopLockup setup="he blessed me in" hero="TREMENDOUS" heroAt={at} top={300} size={175} />
    <div style={{ position: 'absolute', top: 300 + 175 * 1.32, width: '100%', textAlign: 'center', fontFamily: HEAVY, fontSize: 175, lineHeight: 0.92, color: C.cream, textShadow: TSHADOW, ...blurIn(f, fr(12.6) - b.f0, 6) }}>WAYS</div>
    <Grain opacity={0.07} />
  </AbsoluteFill>);
};
const HandsScene: React.FC<{ b: Block }> = ({ b }) => {
  const at = fr(b.props.at) - b.f0;
  return (<AbsoluteFill style={{ background: '#d8d6d2' }}>
    <Plate src="bg_hand_chess.png" b={b} from={1.02} to={1.06} origin="45% 25%" />
    <FlyObj src="hand_chess.png" at={OBJ_AT.hands} from="top" dur={b.f1 - b.f0} shadow={false} />
    <div style={{ position: 'absolute', top: 1360, width: '100%' }}><Lockup setup="realize when you're being" hero="HELPED" at={0} heroAt={at} size={210} color={C.red} setupColor={C.black} /></div>
    <Grain opacity={0.09} />
  </AbsoluteFill>);
};
const STICKY_COLS = [POSTIT.yellow, POSTIT.blue, POSTIT.yellow, POSTIT.pink];
const STICKY_SPOTS = [[90, 260, -6, 400, 380], [560, 470, 5, 400, 380], [150, 860, -3, 560, 520], [610, 1330, 7, 340, 330]];
const StickyScene: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame();
  return (<AbsoluteFill style={{ background: C.black }}>
    <Plate src="desk_dark.png" b={b} from={1.0} to={1.05} />
    {(() => { const n = b.props.notes.findIndex((x: any) => x[2] === 'heavy'); if (n < 0) return null; const [x, y, , w, h] = STICKY_SPOTS[n]; const a = fr(b.props.notes[n][1]) - b.f0 + 4;
      const cx = x + w / 2, cy = y + h / 2, rx = w * 0.66, ry = h * 0.62;
      return <svg width={1080} height={1920} style={{ position: 'absolute', zIndex: 5 }}><DrawPath d={`M ${cx + rx * 0.2} ${cy - ry} C ${cx + rx * 1.15} ${cy - ry * 0.9} ${cx + rx * 1.1} ${cy + ry} ${cx} ${cy + ry} S ${cx - rx * 1.1} ${cy + ry * 0.2} ${cx - rx * 0.8} ${cy - ry * 0.6} S ${cx + rx * 0.1} ${cy - ry * 1.15} ${cx + rx * 0.5} ${cy - ry * 0.85}`} at={a} dur={9} stroke={C.redHi} width={14} /></svg>; })()}
    {b.props.notes.map(([t, at, kind]: [string, number, string], i: number) => {
      const a = fr(at) - b.f0 - 2; const [x, y, r, w, h] = STICKY_SPOTS[i]; const heavy = kind === 'heavy';
      return <Sticky key={t} x={x} y={y} w={w} h={h} rot={r} at={a} color={STICKY_COLS[i]}>
        <div style={heavy ? { fontFamily: HEAVY, fontSize: 140, color: C.red, lineHeight: 1 } : { fontFamily: HAND, fontSize: 96, color: C.black, lineHeight: 1.05 }}>{t}</div>
      </Sticky>;
    })}
    <Grain opacity={0.07} />
  </AbsoluteFill>);
};
const INSERTS: Partial<Record<string, React.FC<{ b: Block }>>> = { path: PathScene, stickies: StickyScene, nametag: NameTag, chess: ChessScene, computer: ComputerScene, gift: GiftScene, hands: HandsScene, poster: Poster, stamp: Stamp, typecard: TypeCardScene, notes: Notes, polaroid: Polaroid, redcard: RedCard, endcard: EndCard };

/* ---------- reference-style entrances (fly in with motion blur, overshoot, settle) ---------- */
type Move = 'whip' | 'rise' | 'spin' | 'slide' | 'zoom' | 'drop';
const ENTRY: Partial<Record<string, Move>> = { path: 'rise', chess: 'whip', poster: 'zoom', stickies: 'whip', typecard: 'slide', notes: 'rise', redcard: 'zoom' };
const MB = [0, 1, 2, 3, 4, 5, 6, 7, 8];                          // motion-blur strengths (x 12 px)
const BlurDefs: React.FC = () => (
  <svg width={0} height={0} style={{ position: 'absolute' }}><defs>
    {MB.slice(1).map((k) => <filter key={'x' + k} id={'mbx' + k} x="-30%" y="-5%" width="160%" height="110%"><feGaussianBlur stdDeviation={`${k * 12} 0`} /></filter>)}
    {MB.slice(1).map((k) => <filter key={'y' + k} id={'mby' + k} x="-5%" y="-30%" width="110%" height="160%"><feGaussianBlur stdDeviation={`0 ${k * 12}`} /></filter>)}
  </defs></svg>
);
const mb = (_axis: 'x' | 'y', _v: number): string | undefined => undefined;   // real motion blur now comes from CameraMotionBlur
const moveStyle = (m: Move, f: number): React.CSSProperties => {
  const t = f; if (t > 6) return {};
  const path = (a: number[]) => interpolate(t, [0, 2, 4, 6], a, clamp);
  const vel = (fn: (x: number) => number) => fn(t + 1) - fn(t);
  switch (m) {
    case 'whip': { const fx = (x: number) => interpolate(x, [0, 2, 4, 6], [1080, -50, 12, 0], clamp); return { transform: `translateX(${fx(t)}px)`, filter: mb('x', vel(fx)) }; }
    case 'slide': { const fx = (x: number) => interpolate(x, [0, 2, 4, 6], [-1080, 50, -12, 0], clamp); return { transform: `translateX(${fx(t)}px) rotate(${path([-6, 1, 0, 0])}deg)`, filter: mb('x', vel(fx)) }; }
    case 'rise': { const fy = (x: number) => interpolate(x, [0, 2, 4, 6], [1700, -70, 14, 0], clamp); return { transform: `translateY(${fy(t)}px)`, filter: mb('y', vel(fy)) }; }
    case 'drop': { const fy = (x: number) => interpolate(x, [0, 2, 4, 6], [-1700, 70, -14, 0], clamp); return { transform: `translateY(${fy(t)}px)`, filter: mb('y', vel(fy)) }; }
    case 'spin': return { transform: `rotate(${path([-40, 5, -1, 0])}deg) scale(${path([1.7, 0.96, 1.01, 1])})`, filter: `blur(${path([26, 4, 0, 0])}px)` };
    case 'zoom': return { transform: `scale(${path([1.55, 0.96, 1.01, 1])})`, filter: `blur(${path([22, 3, 0, 0])}px)` };
  }
};
/* outgoing shot leaves in the direction the next one arrives from (3 f) */
const exitStyle = (m: Move | undefined, f: number, dur: number): React.CSSProperties => {
  const t = f - (dur - 3); if (!m || t < 0) return {};
  const k = (t + 1) / 3;
  if (m === 'whip') return { transform: `translateX(${-900 * k * k}px)`, filter: mb('x', 300 * k) };
  if (m === 'slide') return { transform: `translateX(${900 * k * k}px)`, filter: mb('x', 300 * k) };
  if (m === 'rise') return { transform: `translateY(${-1100 * k * k}px)`, filter: mb('y', 360 * k) };
  return {};
};
const MoveInner: React.FC<{ entry?: Move; exit?: Move; dur: number; children: React.ReactNode }> = ({ entry, exit, dur, children }) => {
  const f = useCurrentFrame();
  const a = entry ? moveStyle(entry, f) : {}; const z = exitStyle(exit, f, dur);
  const tr = [a.transform, z.transform].filter(Boolean).join(' '); const fl = [a.filter, z.filter].filter(Boolean).join(' ');
  return <AbsoluteFill style={{ transform: tr || undefined, filter: fl || undefined }}>{children}</AbsoluteFill>;
};
/* frames (relative to the block) where something moves fast enough to need real motion blur */
const motionWindows = (b: Block, entry?: Move, exit?: Move): number[][] => {
  const d = b.f1 - b.f0; const w: number[][] = [];
  if (entry) w.push([0, 7]); if (exit) w.push([d - 4, d]);
  if (OBJ_AT[b.kind] !== undefined) w.push([OBJ_AT[b.kind], OBJ_AT[b.kind] + 9]);
  if (b.f0 === RISE_F0) w.push([0, 13]);
  const rel = (t: number) => fr(t) - b.f0;
  if (b.kind === 'stickies') for (const n of b.props.notes) w.push([rel(n[1]) - 2, rel(n[1]) + 7]);
  if (b.kind === 'notes') for (const n of b.props.items) w.push([rel(n[1]) - 3, rel(n[1]) + 6]);
  if (b.kind === 'path') w.push([0, 9], [rel(3.12), rel(3.12) + 8]);
  if (b.kind === 'polaroid' || b.kind === 'poster') w.push([0, 15]);
  if (b.kind === 'endcard') for (const n of b.props.words) w.push([rel(n[1]) - 2, rel(n[1]) + 4]);
  if (b.kind === 'stamp') w.push([rel(b.props.at), rel(b.props.at) + 6]);
  return w;
};
const Move: React.FC<{ b: Block; entry?: Move; exit?: Move; dur: number; children: React.ReactNode }> = ({ b, entry, exit, dur, children }) => {
  const f = useCurrentFrame();
  const inner = <MoveInner entry={entry} exit={exit} dur={dur}>{children}</MoveInner>;
  const moving = motionWindows(b, entry, exit).some(([a, z]) => f >= a && f < z);
  return moving ? <CameraMotionBlur samples={14} shutterAngle={250}>{inner}</CameraMotionBlur> : inner;
};
/* frame-level accents: white flash, negative flash, blackout beat */
const fx = (t: number) => fr(t);
const WHITE = [[fx(10.87), 2], [fx(44.30), 2], [fx(1.70), 1]];
const NEG = [[fx(19.85), 2], [fx(16.95), 1]];
const BLACK = [[fx(46.85) - 3, 3]];
const inAny = (f: number, list: number[][]) => list.find(([a, d]) => f >= a && f < a + d);
const FlashLayer: React.FC = () => {
  const f = useCurrentFrame(); const w = inAny(f, WHITE); const k = inAny(f, BLACK);
  if (k) return <AbsoluteFill style={{ background: '#000' }} />;
  if (w) return <AbsoluteFill style={{ background: '#FFF8F0', opacity: f === w[0] ? 0.95 : 0.55 }} />;
  return null;
};

/* ---------- footage block with treatments ---------- */
const MORPH = [fr(4.333), fr(38.667)];
const RISE_F0 = 736;
const FootageBlock: React.FC<{ b: Block }> = ({ b }) => {
  const f = useCurrentFrame(); const abs = b.f0 + f;
  let gray = 0; for (const [a, z] of DATA.treat.gray) if (abs >= fr(a) - 6 && abs < fr(z)) gray = Math.max(gray, interpolate(abs, [fr(a) - 6, fr(a)], [0, 1], clamp));
  let dull = false; for (const [a, z] of DATA.treat.dull) if (abs >= fr(a) && abs < fr(z)) dull = true;
  const [fa, fz] = DATA.treat.focus; const blur = abs >= fr(fa) && abs < fr(fz) + 4 ? interpolate(abs, [fr(fa), fr(fz), fr(fz) + 4], [10, 2, 0], clamp) : 0;
  const fstyle = dull ? { filter: 'saturate(.3) brightness(.82) contrast(.9)' } : undefined;
  const behind = isBehind(abs);
  const morph = MORPH.includes(b.f0) && f < 5;
  const rise = b.f0 === RISE_F0 && f < 18;
  return <>
    <Footage from={b.f0} gray={gray} blur={blur} style={fstyle} />
    {rise && <><AbsoluteFill style={{ opacity: interpolate(f, [10, 17], [1, 0], clamp) }}><Spotlight intensity={0.9} /></AbsoluteFill>
      <AbsoluteFill style={{ opacity: interpolate(f, [10, 17], [1, 0], clamp), transform: `translateY(${interpolate(f, [0, 6, 9, 12], [1900, -40, 10, 0], clamp)}px)`,
        WebkitMaskImage: `url(${staticFile(`matte2/m${Math.round(abs)}.png`)})`, maskImage: `url(${staticFile(`matte2/m${Math.round(abs)}.png`)})`, WebkitMaskSize: '100% 100%', maskSize: '100% 100%' }}>
        <Footage from={b.f0} gray={0.6} style={{ filter: 'grayscale(.6) contrast(1.1)' }} /></AbsoluteFill></>}
    {behind && <><HeroBehind abs={abs} />
      <AbsoluteFill style={{ WebkitMaskImage: `url(${staticFile(`matte/m${Math.round(abs)}.png`)})`, maskImage: `url(${staticFile(`matte/m${Math.round(abs)}.png`)})`, WebkitMaskSize: '100% 100%', maskSize: '100% 100%' }}>
        <Footage from={b.f0} gray={gray} blur={blur} style={fstyle} /></AbsoluteFill></>}
    {morph && <Freeze frame={0}><AbsoluteFill style={{ opacity: interpolate(f, [0, 4], [1, 0], { ...clamp, easing: easeOut }), transform: `scale(${1 + 0.06 * prog(f, 0, 4)})`, filter: `blur(${prog(f, 0, 4) * 10}px)` }}>
      <Footage from={b.f0 - 1} /></AbsoluteFill></Freeze>}
    <Vignette corner={0.45} bottom={0.5} /><Grain opacity={dull ? 0.08 : 0.05} /></>;
};

export const MentorEdit: React.FC = () => {
  const blocks = DATA.blocks as unknown as Block[];
  const f = useCurrentFrame(); const neg = inAny(f, NEG);
  return (
    <AbsoluteFill style={{ background: C.black, filter: neg ? 'invert(1) contrast(1.2)' : undefined }}>
      <BlurDefs />
      <Audio src={VIDEO} />
      {blocks.map((b, k) => {
        const dur = b.f1 - b.f0; const Ins = INSERTS[b.kind];
        const punch = DATA.treat.punch.map((t) => fr(t) - b.f0).filter((p) => p >= 0 && p < dur);
        const entry = ENTRY[b.kind]; const next = blocks[k + 1] ? ENTRY[blocks[k + 1].kind] : undefined;
        const exit = next && ['whip', 'slide', 'rise'].includes(next) ? next : undefined;
        return (
          <Sequence key={k} from={b.f0} durationInFrames={dur}>
            <Move b={b} entry={entry} exit={exit} dur={dur}>
              <SettleShot dur={dur} from={Ins ? 1.08 : 1.06} blurIn={k === 0 ? 0 : entry ? 2 : 7} blurOut={k === blocks.length - 1 || exit ? 0 : 4} punchAt={punch}>
                {Ins ? <Ins b={b} /> : <FootageBlock b={b} />}
              </SettleShot>
            </Move>
          </Sequence>
        );
      })}
      <CaptionTrack />
      <FlashLayer />
    </AbsoluteFill>
  );
};
