import React from 'react';
import { getInputProps, AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame } from 'remotion';
import { Cue } from './components/Caption';
import { T, clamp, prog, easeOut } from './timing';
import { SettleShot } from './components/SettleShot';
import { chromatic } from './textures/Textures';
import { Easing } from 'remotion';
import { CameraMotionBlur } from '@remotion/motion-blur';
import peaksJson from '../public/sfx/ref/peaks.json';
import cuesJson from './cues.json';

const cues = cuesJson as unknown as Cue[];
export const TOTAL = 940;
const GREEN = ((getInputProps() as any).accent as string) || '#2F5BFF';
const shade = (hex: string, k: number) => '#' + [1, 3, 5].map((i) => Math.round(parseInt(hex.slice(i, i + 2), 16) * k).toString(16).padStart(2, '0')).join('');
const DEEP = shade(GREEN, 0.38);
const RED = '#E8382E';

// ---------------- camera: always moving, with parallax ----------------
/** current shot camera: s = scale, x/y = pan in px (the whole shot layer moves by this) */
const Cam = React.createContext({ s: 1, x: 0, y: 0 });
/** a layer at depth d (0 = infinitely far, 1 = moves with the camera, >1 = closer): cancels part of the camera move */
const Depth: React.FC<{ d: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ d, children, style }) => {
  const c = React.useContext(Cam);
  const k = (1 + d * (c.s - 1)) / c.s;
  return <AbsoluteFill style={{ transform: `translate(${(d - 1) * c.x}px, ${(d - 1) * c.y}px) scale(${k})`, ...style }}>{children}</AbsoluteFill>;
};
/** damped spring 0 -> 1 (zeta < 1 overshoots a little): organic entrances instead of plain ease-out */
const spr = (f: number, at: number, zeta = 0.72, hz = 2.0) => {
  const t = (f - at) / 30; if (t <= 0) return 0;
  const w = 2 * Math.PI * hz, wd = w * Math.sqrt(1 - zeta * zeta);
  return 1 - Math.exp(-zeta * w * t) * (Math.cos(wd * t) + (zeta * w / wd) * Math.sin(wd * t));
};

// ---------------- shared props ----------------
const pad = (n: number) => String(n).padStart(4, '0');
const Footage: React.FC<{ at: number; style?: React.CSSProperties }> = ({ at, style }) => (
  <OffthreadVideo src={staticFile('input.mp4')} startFrom={at} muted style={{ width: '100%', height: '100%', objectFit: 'cover', ...style }} />
);
/** Speaker cut-out: per-frame RGBA matte rendered by tools/matte.py */
const Cutout: React.FC<{ at: number; style?: React.CSSProperties; hold?: number }> = ({ at, style, hold }) => {
  const f = useCurrentFrame();
  return <Img src={staticFile(`matte/m${pad(Math.floor(hold ?? at + f))}.png`)} style={{ position: 'absolute', width: 1080, height: 1920,
    WebkitMaskImage: 'linear-gradient(180deg,#000 78%,transparent 96%)', filter: 'drop-shadow(0 30px 40px rgba(0,0,0,.35))', ...style }} />;
};
const Grain: React.FC<{ o?: number }> = ({ o = 0.09 }) => {
  const f = Math.floor(useCurrentFrame()); const s = Math.floor(random(`g${f}`) * 999);
  return <AbsoluteFill style={{ opacity: o, mixBlendMode: 'overlay', pointerEvents: 'none' }}>
    <svg width="100%" height="100%"><filter id={`n${s}`}><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={s} />
      <feColorMatrix type="saturate" values="0" /></filter><rect width="100%" height="100%" filter={`url(#n${s})`} /></svg></AbsoluteFill>;
};
const Vig: React.FC<{ a?: number }> = ({ a = 0.55 }) => <AbsoluteFill style={{ background: `radial-gradient(120% 90% at 50% 45%, transparent 55%, rgba(0,0,0,${a}) 100%)`, pointerEvents: 'none' }} />;
const Tape: React.FC<{ x: number; y: number; r?: number; w?: number }> = ({ x, y, r = -8, w = 170 }) => (
  <div style={{ position: 'absolute', left: x, top: y, width: w, height: 52, transform: `rotate(${r}deg)`, background: 'rgba(236,228,205,.82)',
    boxShadow: '0 2px 6px rgba(0,0,0,.18)', clipPath: 'polygon(2% 0,98% 6%,100% 92%,96% 100%,0 96%,3% 50%)' }} />
);
const torn = 'polygon(0 4%,6% 0,14% 3%,22% 0,31% 4%,40% 1%,49% 4%,58% 0,67% 3%,76% 0,85% 4%,93% 1%,100% 5%,98% 50%,100% 95%,93% 100%,84% 96%,75% 100%,66% 97%,57% 100%,48% 96%,39% 100%,30% 97%,21% 100%,12% 96%,4% 100%,0 94%,2% 50%)';
const Paper: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div style={{ position: 'absolute', background: '#F6F2E8', clipPath: torn, padding: '40px 56px', boxShadow: '0 10px 30px rgba(0,0,0,.3)',
    backgroundImage: 'radial-gradient(120% 80% at 30% 20%, rgba(255,255,255,.7), transparent 60%)', ...style }}>{children}</div>
);
const Scribble: React.FC<{ w: number; at: number; f: number; color?: string; style?: React.CSSProperties }> = ({ w, at, f, color = GREEN, style }) => {
  const p = prog(f, at, 12, Easing.inOut(Easing.cubic)); // draw-on: ease-in-out cubic
  const d = `M8 30 C ${w * 0.2} 8, ${w * 0.4} 44, ${w * 0.6} 22 S ${w * 0.85} 10, ${w - 8} 28 M ${w * 0.1} 44 C ${w * 0.35} 30, ${w * 0.6} 52, ${w * 0.92} 38`;
  return <svg width={w} height={60} style={{ position: 'absolute', overflow: 'visible', ...style }}>
    <path d={d} fill="none" stroke={color} strokeWidth={11} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} /></svg>;
};
/** neon underline (user ref "10th grade"): white-hot core + blue glow, thin echo line below; draws on left->right with a bright tip, then the glow breathes */
const NeonLine: React.FC<{ w: number; at: number; f: number; style?: React.CSSProperties }> = ({ w, at, f, style }) => {
  if (f < at) return null;
  const draw = (t0: number, d: number) => interpolate(f, [at + t0, at + t0 + d], [0, 1], { ...clamp, easing: Easing.bezier(0.22, 0.8, 0.3, 1) });
  const p1 = draw(0, 11), p2 = draw(3, 13);
  const breathe = 1 + 0.12 * Math.sin((f - at) / 7);
  const main = `M 0 16 C ${w * 0.3} 20, ${w * 0.62} 19, ${w * 0.86} 13 S ${w * 0.98} 4, ${w} 3`;
  const echo = `M ${-w * 0.16} 40 C ${w * 0.2} 38, ${w * 0.55} 36, ${w * 0.95} 26`;
  // tip position along the main curve (approx: cubic in x, y from the same curve shape)
  const tx = w * p1, ty = 16 + 4 * Math.sin(Math.PI * p1) - 13 * Math.pow(p1, 6);
  const S = (d: string, p: number, width: number, color: string, blur: number, op: number) =>
    <path d={d} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p}
      style={{ filter: blur ? `blur(${blur}px)` : undefined, opacity: op }} />;
  return <svg width={w} height={60} style={{ position: 'absolute', overflow: 'visible', ...style }}>
    {S(echo, p2, 2, '#9DB8FF', 1.5, 0.45 * breathe)}
    {S(echo, p2, 1.2, '#E6EEFF', 0, 0.55)}
    {S(main, p1, 30, '#2F5BFF', 16, 0.75 * breathe)}
    {S(main, p1, 12, '#4D7BFF', 4, 0.9)}
    {S(main, p1, 5, '#BFD2FF', 1, 1)}
    {S(main, p1, 2.4, '#FFFFFF', 0, 1)}
    {p1 < 1 && <circle cx={tx} cy={ty} r={9} fill="#fff" style={{ filter: 'blur(5px)', opacity: 0.95 }} />}
  </svg>;
};
const pop = (f: number, at: number, _d = T.chipPop) => ({ opacity: f >= at ? 1 : 0, transform: `scale(${spr(f, at, 0.5, 2.6)})` });
const blurIn = (f: number, at: number, d = T.heroIn) => { const p = prog(f, at, d); return { opacity: p, filter: `blur(${(1 - p) * 20}px)`, transform: `scale(${1.05 - 0.05 * p})` }; };
/** stamp: heavy word lands from 120 % and blurred, 4 f (ref R3 "NO") */
const stamp = (f: number, at: number, d = 4) => { const p = prog(f, at, d); return { opacity: f >= at ? p : 0, filter: `blur(${(1 - p) * 10}px)`, transform: `scale(${1.15 - 0.15 * p})` }; };
/** 2 px red/cyan fringe on type only while it is moving in (skill: chromatic fringe) */
const fringe = (f: number, at: number, d = 4): React.CSSProperties => (f >= at && f < at + d ? chromatic(2) : {});
/** idle: objects bob +-6 px over ~2 s, nothing is fully still for more than ~1 s */
const bob = (f: number, ph = 0, amp = 6) => Math.sin((f / 60) * Math.PI * 2 + ph) * amp;
/** rise from the bottom while defocused, 14 f ease-out (ref R5 speaker rise) */
const rise = (f: number, at: number, _d = 8, dist = 90) => { const p = spr(f, at, 0.78, 1.8); const b = prog(f, at, T.blurIn); return { transform: `translateY(${(1 - p) * dist}px)`, filter: `blur(${(1 - b) * 18}px)`, opacity: f >= at ? Math.min(1, b * 2) : 0 }; };
/** slide in from a side with motion blur, 7 f ease-out (ref R4 hands) */
const slideX = (f: number, at: number, from: number, _d = 8) => { const p = spr(f, at, 0.74, 1.9); return { transform: `translateX(${(1 - p) * from}px)`, opacity: f >= at ? 1 : 0 }; };
/** zoom punch +amt in 2 f, relax over 8 f */
const punch = (f: number, at: number, amt = 0.04) => f < at ? 1 : 1 + amt * (f < at + 2 ? (f - at) / 2 : Math.max(0, 1 - (f - at - 2) / 8));
/** setup word step-on: ghost 30 % grey -> white in 3 f (premium skill + ref R14) */
const stepOn = (f: number, at: number) => { const p = prog(f, at, 3); return { opacity: f >= at ? 0.3 + 0.7 * p : 0, filter: `blur(${(1 - p) * 4}px)`, color: p < 1 ? `rgb(${150 + 92 * p},${150 + 92 * p},${150 + 92 * p})` : undefined }; };
const Sparkle: React.FC<{ f: number; at: number; x: number; y: number; size?: number; color?: string }> = ({ f, at, x, y, size = 90, color = '#FFD23F' }) => {
  const p = prog(f, at, 3); const s2 = f < at ? 0 : interpolate(f, [at, at + 4, at + T.chipPop], [0, 1.1, 1], clamp);
  return <svg width={size} height={size} viewBox="-50 -50 100 100" style={{ position: 'absolute', left: x - size / 2, top: y - size / 2, overflow: 'visible', opacity: p,
    transform: `scale(${s2}) rotate(${(f - at) * 0.8}deg)`, filter: `drop-shadow(0 0 10px ${color})` }}><path d="M0 -50 C6 -8 8 -6 50 0 C8 6 6 8 0 50 C-6 8 -8 6 -50 0 C-8 -6 -6 -8 0 -50Z" fill={color} /></svg>;
};
/** 3D card: swings in from an angle on a spring, then keeps a slow floating tilt (perspective, not flat) */
const card3d = (f: number, at: number, o: { fromX?: number; fromY?: number; fromRY?: number; fromRX?: number; rz?: number; ph?: number; amp?: number } = {}) => {
  const p = spr(f, at, 0.7, 1.7); const q = 1 - p; const ph = o.ph ?? 0; const a = o.amp ?? 1;
  const ry = q * (o.fromRY ?? 0) + Math.sin(f / 26 + ph) * 5 * a, rx = q * (o.fromRX ?? 0) + Math.sin(f / 33 + ph * 2) * 3 * a;
  return { opacity: f >= at ? 1 : 0, transform: `perspective(1600px) translate3d(${q * (o.fromX ?? 0)}px, ${q * (o.fromY ?? 0) + bob(f, ph, 5 * a)}px, 0) rotateY(${ry}deg) rotateX(${rx}deg) rotate(${(o.rz ?? 0) + Math.sin(f / 40 + ph) * 0.8 * a}deg)` };
};
const anton = (size: number, color = '#fff'): React.CSSProperties => ({ fontFamily: 'Anton', fontSize: size, lineHeight: 0.92, color, textTransform: 'uppercase', letterSpacing: '-0.01em' });
const serif = (size: number, color = '#fff'): React.CSSProperties => ({ fontFamily: 'Instrument Serif', fontStyle: 'italic', fontSize: size, color, lineHeight: 1 });
const extrude = (depth: number, c: string) => Array.from({ length: depth }, (_, i) => `${i + 1}px ${i + 1}px 0 ${c}`).join(',') + ', 0 30px 40px rgba(0,0,0,.35)';
const Sky: React.FC = () => (
  <AbsoluteFill style={{ background: 'linear-gradient(180deg,#2F7BE0 0%,#6FB1F5 45%,#BFE2FF 70%)' }}>
    {[[120, 260, 1.2], [640, 180, 1], [380, 520, 0.8], [820, 620, 1.1]].map(([x, y, s], i) => (
      <div key={i} style={{ position: 'absolute', left: x, top: y, width: 300 * s, height: 90 * s, borderRadius: 90, background: '#fff', opacity: 0.85, filter: 'blur(14px)',
        boxShadow: `${60 * s}px -${30 * s}px 0 10px #fff, ${140 * s}px 0 0 0 #fff` }} />))}
    <div style={{ position: 'absolute', left: -200, right: -200, top: 1280, height: 900, borderRadius: '50% 50% 0 0', background: 'linear-gradient(180deg,#6CC33A,#2F8A1E 60%)' }} />
  </AbsoluteFill>
);

const A = (n: string) => staticFile('assets/' + n);
const Plate: React.FC<{ src: string; style?: React.CSSProperties; d?: number }> = ({ src, style, d = 0.45 }) =>
  <Depth d={d}><Img src={A(src)} style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, transform: d < 1 ? 'scale(1.04)' : undefined, ...style }} /></Depth>;
/** footage behind a keyed screen hole */
const InHole: React.FC<{ at: number; box: [number, number, number, number]; pos?: string; style?: React.CSSProperties }> = ({ at, box, pos = '50% 30%', style }) => (
  <div style={{ position: 'absolute', left: box[0] - 6, top: box[1] - 6, width: box[2] - box[0] + 12, height: box[3] - box[1] + 12, overflow: 'hidden', ...style }}><Footage at={at} style={{ objectPosition: pos }} /></div>);

// ---------------- word-by-word caption ----------------
const Caption: React.FC<{ y?: number; dark?: boolean; hideHero?: boolean }> = ({ y = 1430, dark, hideHero }) => {
  const f = useCurrentFrame();
  const cue = cues.find((c) => f >= c.in_f && f < c.out_f);
  if (!cue) return null;
  const ws = cue.words.filter((w) => !(hideHero && w.hero));
  if (!ws.length) return null;
  const out = prog(f, cue.out_f - 3, 3);
  const hi = ws.findIndex((w) => w.hero);
  const before = hi >= 0 ? ws.slice(0, hi) : ws, hero = hi >= 0 ? ws[hi] : null, after = hi >= 0 ? ws.slice(hi + 1) : [];
  const ink = dark ? '#111' : '#fff';
  const sh = dark ? 'none' : '0 4px 24px rgba(0,0,0,.6)';
  const word = (w: typeof ws[number]) => { const p = prog(f, w.in_f, 4); const on = f >= w.in_f;
    return <span key={w.word + w.in_f} style={{ display: 'inline-block', marginRight: 18, opacity: on ? p : 0, filter: `blur(${(1 - p) * 6}px)` }}>{w.word}</span>; };
  const hp = hero ? prog(f, hero.in_f, 6) : 0;
  return (
    <div style={{ position: 'absolute', left: 40, right: 40, top: y, textAlign: 'center', opacity: 1 - out, filter: `blur(${out * 8}px)` }}>
      {before.length > 0 && <div style={{ ...serif(84, ink), textShadow: sh }}>{before.map(word)}</div>}
      {hero && <div style={{ ...anton(170, dark ? DEEP : GREEN), textShadow: sh, whiteSpace: 'nowrap', opacity: f >= hero.in_f ? hp : 0, filter: `blur(${(1 - hp) * 18}px)`, transform: `scale(${1.06 - 0.06 * hp})`, marginTop: 6 }}>{hero.word}</div>}
      {after.length > 0 && <div style={{ ...serif(70, ink), textShadow: sh, marginTop: 6 }}>{after.map(word)}</div>}
    </div>
  );
};

// ---------------- scenes (all frames local to the scene) ----------------
type SP = { at: number; dur: number };

// 1 · moody landscape (ref: sky/mountain field), host cut-out, Win95 dialog
const S1: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame();
  const text = 'What do you think if you had your eye on…';
  const n = Math.round(interpolate(f, [2, 54], [0, text.length], clamp));
  return <AbsoluteFill style={{ background: '#061018' }}>
    <AbsoluteFill>
      <Plate src="meadow.jpg" style={{ filter: 'saturate(.7) brightness(.5) contrast(1.15) hue-rotate(-10deg)' }} />
      <AbsoluteFill style={{ background: 'linear-gradient(180deg,rgba(2,10,20,.92) 0%,rgba(4,20,35,.55) 22%,transparent 45%,transparent 75%,rgba(0,0,0,.6) 100%)' }} />
      <Depth d={1.1}><div style={{ position: 'absolute', inset: 0, ...rise(f, 0) }}><Cutout at={at} style={{ top: 560, left: 60, transform: 'scale(.92)', transformOrigin: '50% 100%' }} /></div></Depth>
    </AbsoluteFill>
    <Depth d={1.35}><AbsoluteFill style={{ transform: `perspective(1800px) rotateX(${Math.sin(f / 22) * 3}deg) rotateY(${Math.sin(f / 29) * 4}deg)` }}>
    <div style={{ position: 'absolute', left: 80, right: 80, top: 470, background: '#C3C3C3', border: '4px solid', borderColor: '#fff #404040 #404040 #fff', boxShadow: '0 30px 60px rgba(0,0,0,.6)', ...pop(f, 1), translate: `0 ${bob(f)}px` }}>
      <div style={{ background: 'linear-gradient(90deg,#000A7A,#1084D0)', color: '#fff', fontFamily: 'Inter', fontWeight: 700, fontSize: 30, padding: '8px 14px', display: 'flex', justifyContent: 'space-between' }}>
        <span>question.exe</span><span style={{ background: '#C3C3C3', color: '#000', padding: '0 12px', border: '3px solid', borderColor: '#fff #404040 #404040 #fff' }}>✕</span></div>
      <div style={{ padding: '30px 34px 10px', fontFamily: 'Anton', fontSize: 70, lineHeight: 1.02, color: '#000', textTransform: 'uppercase', minHeight: 230 }}>{text.slice(0, n)}<span style={{ opacity: f % 16 < 8 ? 1 : 0 }}>▌</span></div>
      <div style={{ display: 'flex', justifyContent: 'center', padding: '6px 0 26px' }}>
        <div style={{ fontFamily: 'Inter', fontWeight: 700, fontSize: 32, padding: '8px 70px', border: '3px solid #000', outline: '2px dotted #000', outlineOffset: -8 }}>Done</div></div>
    </div></AbsoluteFill></Depth>
    <Grain o={0.14} /><Vig a={0.6} />
  </AbsoluteFill>;
};

// 2 · retro computer exactly like the $60M reference: selected word on the white CRT
const S2: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame();
  const sel = prog(f, 9, 4);
  const fy = (1 - spr(f, 0, 0.72, 1.8)) * 120 + bob(f, 1);
  return <AbsoluteFill style={{ background: GREEN }}>
    <AbsoluteFill style={{ backgroundImage: 'radial-gradient(rgba(0,0,0,.16) 2px, transparent 2.6px)', backgroundSize: '18px 18px', opacity: 0.5 }} />
    <AbsoluteFill style={{ transform: `perspective(2200px) translateY(${fy}px) rotateY(${Math.sin(f / 18) * 4}deg) rotateX(${(1 - spr(f, 0, 0.72, 1.8)) * 18}deg)` }}>
    <div style={{ position: 'absolute', left: 282, top: 466, width: 516, height: 399, background: 'radial-gradient(90% 90% at 50% 45%,#FAFAF7,#E4E4DE)', display: 'grid', placeItems: 'center' }}>
      <div style={{ textAlign: 'center' }}>
        <div style={{ ...serif(40, DEEP), ...blurIn(f, 0) }}>social</div>
        <div style={{ position: 'relative', display: 'inline-block', padding: '4px 18px', marginTop: 4, ...blurIn(f, 0) }}>
          <div style={{ ...anton(104, GREEN) }}>SHOPPING</div>
          <div style={{ position: 'absolute', inset: 0, border: '1.5px solid #333', opacity: sel }} />
          {[[0, 0], [1, 0], [0, 1], [1, 1]].map(([x, y], i) => <div key={i} style={{ position: 'absolute', left: `calc(${x * 100}% - 6px)`, top: `calc(${y * 100}% - 6px)`, width: 12, height: 12, background: '#111', opacity: sel }} />)}
          <svg width={26} height={34} viewBox="0 0 13 17" style={{ position: 'absolute', left: -14, bottom: -30, opacity: sel }}><path d="M1 1 L1 14 L4.5 10.5 L7 16 L9 15 L6.5 9.5 L11 9.5 Z" fill="#fff" stroke="#111" strokeWidth={1.1} /></svg>
        </div>
        <div style={{ ...serif(30, '#444'), marginTop: 14 }}>today?</div>
        <div style={{ width: 300, height: 1, background: 'rgba(0,0,0,.08)', margin: '16px auto 0' }} /><div style={{ width: 300, height: 1, background: 'rgba(0,0,0,.08)', margin: '30px auto 0' }} />
      </div>
    </div>
    <Plate src="computer2.png" d={1} />
    </AbsoluteFill>
    <Sparkle f={f} at={6} x={850} y={430} size={110} color="#FFE45C" />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 210, textAlign: 'center', ...blurIn(f, 0) }}><span style={{ ...serif(86, '#fff'), textShadow: '0 4px 20px rgba(0,0,0,.35)' }}>if you had your eye on</span></div>
    <Grain o={0.12} /><Vig a={0.5} />
  </AbsoluteFill>;
};

// 3 · guest laughs: NOW with green scribble
const S3: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const h = 123 - at;
  return <AbsoluteFill><Footage at={at} /><Vig />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 1150, textAlign: 'center', ...stamp(f, h - T.heroLead) }}>
      <span style={{ ...anton(260), textShadow: '0 10px 40px rgba(0,0,0,.5)', ...fringe(f, h - T.heroLead) }}>NOW</span>
    </div>
    <Scribble w={440} at={h + 2} f={f} style={{ left: 320, top: 1385 }} />
    <Grain />
  </AbsoluteFill>;
};

// 4 · red beam with app tiles: social / Whatnot / TikTok Shop
const S4: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame();
  const tile = (at2: number, bg: string, fg: string, label: string, sub: string, x: number, y: number, r: number, from: number) => (
    <div style={{ position: 'absolute', left: x, top: y, width: 420, height: 420, borderRadius: 96, background: bg, display: 'grid', placeItems: 'center',
      boxShadow: '0 40px 70px rgba(0,0,0,.45), inset 0 -12px 0 rgba(0,0,0,.15)', ...card3d(f, at2, { fromX: from, fromRY: from > 0 ? -70 : 70, rz: r, ph: at2 }) }}>
      <div style={{ textAlign: 'center' }}><div style={{ ...anton(label.length > 7 ? 96 : 110, fg) }}>{label}</div><div style={{ fontFamily: 'Inter', fontWeight: 800, fontSize: 30, color: fg, opacity: 0.75, marginTop: 10 }}>{sub}</div></div>
    </div>);
  const swapT = prog(f, 186 - at - T.heroLead, 8);
  const lt = Math.max(0, f - (194 - at)); const beamX = Math.sin(lt / 14) * 320; const beamO = prog(f, 194 - at, 6) * 0.55;
  return <AbsoluteFill style={{ background: '#2A0505' }}>
    <Plate src="redbeam.jpg" />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 1240, textAlign: 'center', ...blurIn(f, 142 - at - T.heroLead) }}><div style={serif(84, '#FFD9D2')}>in the age of</div><div style={{ ...anton(190, '#fff') }}>SOCIAL</div></div>
    <div style={{ transform: `perspective(1600px) translateX(${-swapT * 900}px) rotateY(${swapT * 60}deg)`, opacity: 1 - swapT * swapT }}>{tile(160 - at - T.heroLead, '#FFE33B', '#111', 'whatnot', 'LIVE AUCTIONS', 330, 640, -4, -600)}</div>
    {tile(186 - at - T.heroLead, '#0B0B0B', '#fff', 'TikTok Shop', 'SHOP IN-APP', 330, 640, 3, 600)}
    <AbsoluteFill style={{ background: `linear-gradient(100deg, transparent 30%, rgba(255,120,110,.0) 38%, rgba(255,190,180,.9) 50%, rgba(255,120,110,0) 62%, transparent 70%)`,
      transform: `translateX(${beamX}px)`, mixBlendMode: 'screen', opacity: beamO }} />
    <Grain o={0.12} /><Vig />
  </AbsoluteFill>;
};

// 5 · guest: "Oh my god" on a torn paper strip
const S5: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const h = 231 - at; // camera cuts to the guest on 231; the strip opens on the cut, words stamp 2 f later (on 'Oh' at 233)
  return <AbsoluteFill><Footage at={at} /><Vig />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 0, bottom: 0, opacity: f >= h ? 1 : 0 }}>
      <div style={{ position: 'absolute', left: -60, top: 980, width: 1200, height: 800, transform: `rotate(-4deg) scaleY(${interpolate(f, [h, h + 6], [0.02, 1], { ...clamp, easing: easeOut })}) translateY(${bob(f, 0, 4)}px)`, transformOrigin: '50% 50%' }}>
        <Img src={A('strip.png')} style={{ width: 1200, height: 800, filter: 'drop-shadow(0 14px 18px rgba(0,0,0,.5))' }} />
        <div style={{ position: 'absolute', left: 0, right: 0, top: 300, textAlign: 'center', ...anton(170, '#141414'), ...stamp(f, h + 2), ...fringe(f, h + 2) }}>OH MY GOD</div></div>
    </div>
    <Grain />
  </AbsoluteFill>;
};

// 6 · guest cut out on the sky: ANOTHER LEVEL (TikTok Shop now)
const S6: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const h = 329 - at; const t = 271 - at;
  return <AbsoluteFill><Plate src="meadow.jpg" d={0.35} style={{ transform: `scale(1.08) translateX(${-12 + f * 0.25}px)` }} />
    <AbsoluteFill style={{ background: 'linear-gradient(180deg,rgba(5,20,50,.7) 0%,rgba(5,20,50,.35) 18%,transparent 34%)' }} />
    <Depth d={1.3}><div style={{ position: 'absolute', left: 0, right: 0, top: 150, textAlign: 'center', transform: `perspective(1800px) rotateX(${Math.sin(f / 30) * 4}deg) rotateY(${Math.sin(f / 41) * 5}deg)` }}>
      <div style={{ ...blurIn(f, t - T.heroLead), ...serif(104, '#fff'), textShadow: '0 3px 0 rgba(0,0,0,.35), 0 0 30px rgba(0,15,45,.9), 0 0 60px rgba(0,15,45,.6)' }}>if I had TikTok Shop now…</div>
      <div style={{ marginTop: 30 }}>
        <div style={{ ...anton(230, '#fff'), textShadow: extrude(18, '#1B3E8A'), ...blurIn(f, h - T.heroLead) }}>ANOTHER</div>
        <div style={{ ...anton(230, GREEN), textShadow: extrude(18, DEEP), ...stamp(f, h) }}>LEVEL</div>
      </div>
    </div></Depth>
    <Depth d={1.1}><div style={{ position: 'absolute', inset: 0, ...rise(f, 0) }}><Cutout at={at} style={{ top: 520, left: 40, transform: 'scale(1.0)' }} /></div></Depth>
    <Grain /><Vig a={0.3} />
  </AbsoluteFill>;
};

// 7 · note taped on blue lockers: why don't we just START?
const S7: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const st = 403 - at;
  const push = 1 + 0.06 * Math.sin((Math.PI / 2) * Math.min(1, f / 87));  // slow continuous push across the whole shot
  const pl = prog(f, 6, 7);
  const tp = f < 40 ? 0 : interpolate(f, [40, 43, 45], [0, 1.1, 1], clamp);  // tape slaps on once the paper lands (f40)
  return <AbsoluteFill style={{ background: '#0B2730' }}>
    <AbsoluteFill style={{ transform: `scale(${push})`, transformOrigin: '50% 45%' }}>
      <Plate src="lockers_clean.jpg" d={1} />
      <Img src={staticFile(`bl/locker5/f${pad(Math.min(86, Math.max(0, Math.floor(f))))}.png`)} style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, filter: 'drop-shadow(0 14px 18px rgba(0,0,0,.4))' }} />
    </AbsoluteFill>
    <Grain o={0.12} /><Vig a={0.6} />
  </AbsoluteFill>;
};

/** S7 paper face, rendered as a PNG sequence and wrapped onto Blender paper (tools/paper3d.py) */
export const PaperS7: React.FC = () => {
  const f = useCurrentFrame(); const at = 364;
  return <AbsoluteFill>
    <Img src={A('locker_paper.png')} style={{ position: 'absolute', left: 0, top: 0, width: 459, height: 648 }} />
    <div style={{ position: 'absolute', left: 18, top: 113, width: 420, textAlign: 'center', transform: 'rotate(-1deg)', mixBlendMode: 'multiply' }}>
      <div style={{ ...serif(40, '#444'), ...blurIn(f, 14) }}>somebody the other day…</div>
      <div style={{ ...serif(52, '#333'), marginTop: 36, ...blurIn(f, 391 - at) }}>why don't we just</div>
      <div style={{ ...anton(150, '#1d1d1d'), ...stamp(f, 412 - at - T.heroLead) }}>START?</div>
      <div style={{ ...serif(40, '#555'), marginTop: 18, ...blurIn(f, 421 - at) }}>doing this TikTok thing</div>
    </div>
    <Img src={A('locker_tape.png')} style={{ position: 'absolute', left: 132, top: 8, width: 178, height: 74, opacity: f >= 34 ? 1 : 0, transform: `scale(${f < 34 ? 0 : interpolate(f, [34, 37, 39], [1.25, 0.97, 1], clamp)}) rotate(-1deg)` }} />
  </AbsoluteFill>;
};

// 8 · "I don't know, I mean…" small motion-blur type, speaker visible
const S8: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const h = 470 - at;
  const x = interpolate(f, [h, h + 30], [-14, 14], { ...clamp, easing: easeOut });
  return <AbsoluteFill><Footage at={at} style={{ filter: 'brightness(.9)' }} />
    <AbsoluteFill style={{ background: 'linear-gradient(180deg,transparent 55%,rgba(0,0,0,.55) 85%)' }} />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 1330, textAlign: 'center', opacity: prog(f, h, 4) }}>
      <div style={{ position: 'relative', height: 120 }}>
      {[-34, -17, 0].map((o, i) => <div key={i} style={{ position: 'absolute', left: 0, right: 0, top: 0, transform: `translateX(${x + o}px)`, opacity: i < 2 ? 0.22 : 1, filter: i < 2 ? 'blur(5px)' : 'none' }}>
        <div style={{ ...anton(120), textShadow: '0 4px 20px rgba(0,0,0,.5)' }}>I DON'T KNOW</div></div>)}</div>
      <div style={{ ...serif(70), marginTop: 10, opacity: prog(f, 490 - at, 5), textShadow: '0 4px 20px rgba(0,0,0,.6)' }}>I mean…</div>
    </div>
    <Grain o={0.1} /><Vig a={0.4} />
  </AbsoluteFill>;
};

// 9 · newspaper reference: guest behind a newspaper in a warm study, big cream 3D type
const cream = (size: number): React.CSSProperties => ({ fontFamily: 'Archivo Black', fontSize: size, lineHeight: 0.95, color: '#F4ECDA', textTransform: 'uppercase', letterSpacing: '-0.02em',
  textShadow: Array.from({ length: 12 }, (_, i) => `${i * 0.6}px ${i + 1}px 0 #4A2E18`).join(',') + ', 0 24px 40px rgba(0,0,0,.6)' });
const S9: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const y = 527 - at - T.heroLead;
  const cp = prog(f, y, 18); const n = Math.round(20 * cp); const kick = cp > 0 && cp < 1 ? 4 * (1 - cp) : 0;
  const g = (i: number) => staticFile(`grid/g${i}.jpg`);
  // AI newspaper (assets/newspaper.png, 1536x1024) with keyed photo holes; photos sit behind it
  const K = 0.74, NX = -36, NY = 700;
  const np = prog(f, 0, 8);
  const ph = (a: number) => ({ filter: 'sepia(.35) contrast(1.05)', opacity: f >= a ? 1 : 0, transform: `scale(${interpolate(f, [a, a + 4, a + 6], [1.1, 1.0, 1.0], clamp)})` });
  const hole = (x: number, y0: number, w: number, h: number, child: React.ReactNode) =>
    <div style={{ position: 'absolute', left: x - 6, top: y0 - 6, width: w + 12, height: h + 12, overflow: 'hidden', background: '#D9CFBA' }}>{child}</div>;
  return <AbsoluteFill style={{ background: '#1a0f08' }}>
    <Plate src="study.jpg" style={{ filter: 'blur(4px) brightness(.72) sepia(.15)' }} />
    {/* AI picture of the speaker (FLUX Kontext), same placement as the reference woman */}
<Depth d={0.75}><Img src={A('spk_study.jpg')} style={{ position: 'absolute', left: 130, top: 150, width: 830, height: 1152, filter: 'blur(0.8px) brightness(.9)',
      WebkitMaskImage: 'radial-gradient(48% 52% at 50% 45%,#000 62%,transparent 100%)' }} /></Depth>
    {/* Blender: 3D newspaper (bends, rises from behind the desk, keeps floating), RGBA sequence from tools/paper3d.py */}
    <Img src={staticFile(`bl/news/f${pad(Math.min(63, Math.max(0, Math.floor(f))))}.png`)} style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, filter: 'drop-shadow(0 22px 30px rgba(0,0,0,.5))' }} />
    {/* desk in front of the paper */}
    <Depth d={0.45}><div style={{ position: 'absolute', left: 0, top: 1420, width: 1080, height: 500, overflow: 'hidden', transform: 'scale(1.04)', transformOrigin: '540px -460px' }}>
      <Img src={A('study.jpg')} style={{ position: 'absolute', left: 0, top: -1225, width: 1080, height: 1920, filter: 'blur(4px) brightness(.8) sepia(.15)' }} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: 40, background: 'linear-gradient(180deg,rgba(0,0,0,.45),transparent)' }} />
    </div></Depth>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 110, textAlign: 'center', ...blurIn(f, 0) }}><span style={{ ...serif(70, '#F4ECDA'), textShadow: '0 4px 18px rgba(0,0,0,.6)' }}>I've been a presenter for</span></div>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 195, textAlign: 'center', opacity: f >= y ? 1 : 0, filter: `blur(${kick}px)` }}><span style={cream(200)}>{n} YEARS</span></div>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 1560, textAlign: 'center', ...stamp(f, 551 - at - T.heroLead) }}><span style={{ ...cream(230), ...fringe(f, 551 - at - T.heroLead) }}>ON TV.</span></div>
    {/* reference texture: warm faded film, haze, heavy grain */}
    <AbsoluteFill style={{ background: '#C8823A', mixBlendMode: 'soft-light', opacity: 0.45 }} />
    <AbsoluteFill style={{ background: 'radial-gradient(60% 45% at 50% 40%,rgba(255,214,160,.16),rgba(0,0,0,0) 70%)', mixBlendMode: 'screen' }} />
    <AbsoluteFill style={{ background: 'rgba(40,24,12,.10)', mixBlendMode: 'lighten' }} />
    <Grain o={0.26} /><Vig a={0.7} />
  </AbsoluteFill>;
};

// 10 · "nobody says" reference: dark wall of blurred repeating type, bracketed line, blue glowing scribble
const S10: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const r = 564 - at; const b = 589 - at; const o = 618 - at;
  const rowsTop = [60, 260, 460], rowsBot = [1300, 1500, 1700];
  const word = (i: number) => <div key={i} style={{ position: 'absolute', left: -300, right: -300, top: [...rowsTop, ...rowsBot][i], whiteSpace: 'nowrap', textAlign: 'center',
    transform: `translateX(${(i % 2 ? 1 : -1) * (f * 1.2 + 40)}px)`, opacity: prog(f, r + i * 2, 6) * (0.38 - (i % 3) * 0.08), filter: `blur(${7 + (i % 3) * 3}px)`,
    fontFamily: 'Inter', fontWeight: 800, fontSize: 200, letterSpacing: '-0.05em', color: '#bdbdbd' }}>OVER AND OVER AND OVER</div>;
  const second = f >= o;
  return <AbsoluteFill style={{ background: 'radial-gradient(70% 50% at 50% 50%,#141414,#070707)' }}>
    <Depth d={0.6}>{[0, 1, 2, 3, 4, 5].map(word)}</Depth>
    <Depth d={1.15}>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 900, textAlign: 'center', fontFamily: 'Inter', fontWeight: 500, fontSize: 60, letterSpacing: '-0.045em', color: '#f2f2f2' }}>
      {(second ? [['<', o], ['over', o], ['and', o + 6], ['over', o + 11], ['again', o + 17], ['>', o + 17]] : [['<', b], ['the', b], ['features', 594 - at], ['and', 601 - at], ['benefits', 606 - at], ['>', 606 - at]])
        .map(([w, t], i) => <span key={`${second}${i}`} style={{ display: 'inline-block', marginRight: 16, ...stepOn(f, t as number) }}>{w}</span>)}</div>
    <NeonLine key={second ? 'b' : 'a'} w={430} at={second ? o + 17 : 606 - at} f={f} style={{ left: 470, top: 968 }} /></Depth>
    <AbsoluteFill style={{ background: 'radial-gradient(30% 12% at 62% 52%,rgba(47,91,255,.18),transparent 70%)' }} />
    <Grain o={0.1} />
  </AbsoluteFill>;
};

// 11 · wide shot as a printed photo: in a different way
const S11: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ background: 'radial-gradient(75% 60% at 50% 45%,#ECECEA 0%,#C9C9C6 55%,#7E7E7B 100%)' }}>
    <AbsoluteFill style={{ opacity: 0.55, mixBlendMode: 'multiply' }}><svg width="100%" height="100%"><filter id="rp"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves={4} seed={7} /><feColorMatrix type="saturate" values="0" /><feComponentTransfer><feFuncA type="linear" slope="0.6" /></feComponentTransfer></filter><rect width="100%" height="100%" filter="url(#rp)" /></svg></AbsoluteFill>
    <AbsoluteFill style={{ backgroundImage: 'radial-gradient(rgba(0,0,0,.18) 1px, transparent 1.4px)', backgroundSize: '5px 5px', opacity: 0.5 }} />
    <div style={{ position: 'absolute', left: 70, top: 220, width: 940, height: 1260, background: '#fff', padding: 28, paddingBottom: 140, boxShadow: '0 30px 60px rgba(0,0,0,.3)', ...card3d(f, 0, { fromX: 700, fromRY: -60, fromRX: 10, rz: -2, amp: 0.6 }) }}>
      <div style={{ width: '100%', height: '100%', overflow: 'hidden' }}><Footage at={at} /></div>
      <div style={{ ...serif(70, '#222'), marginTop: 26, textAlign: 'center' }}>in a different capacity…</div>
    </div>
    <div style={{ opacity: f >= 10 ? 1 : 0, transform: `translateY(${bob(f, 0, 3)}px) scale(${spr(f, 10, 0.5, 2.6)})`, transformOrigin: '530px 210px' }}><Tape x={420} y={190} r={3} w={220} /></div>
    <Grain o={0.1} />
  </AbsoluteFill>;
};

// 12 · sticky notes like the "YOU NEED TO BE PREPARED" reference, around the footage
const S12: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const p = 719 - at;
  const notes: [string, number, number, number, string, '' | 'x' | 'o'][] = [
    ['Features', 230, 1230, -5, '#F6E33A', 'o'], ['Benefits', 580, 1215, 4, '#5DD3EA', 'o'],
    ['Price', 240, 1540, 3, '#5DD3EA', 'x'], ['Story', 590, 1530, -4, '#FF4FA3', '']];
  return <AbsoluteFill style={{ background: '#1F6B4B' }}>
    <Plate src="mat.jpg" d={0.85} style={{ filter: 'blur(2px) brightness(.8)' }} />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 190, textAlign: 'center', ...blurIn(f, p - T.heroLead) }}><span style={{ ...anton(180, '#fff'), textShadow: extrude(12, '#0B3324'), whiteSpace: 'nowrap' }}>PICK & CHOOSE</span></div>
    <div style={{ position: 'absolute', left: 290, top: 520, width: 500, height: 640, background: '#fff', padding: 18, boxShadow: '0 20px 40px rgba(0,0,0,.45)', ...card3d(f, 0, { fromY: 160, fromRX: 45, rz: -2, ph: 2, amp: 0.6 }) }}>
      <div style={{ width: '100%', height: '100%', overflow: 'hidden' }}><Footage at={at} style={{ objectPosition: '50% 25%' }} /></div></div>
    {notes.map(([t, x, y, r, c, m], i) => { const a = [751, 765, 772, 776][i] - at - T.heroLead; const d = prog(f, a, 8); return (
      <div key={t} style={{ position: 'absolute', left: x, top: y, width: 250, height: 250, background: `linear-gradient(170deg,${c},${c} 80%,rgba(0,0,0,.12))`, boxShadow: '0 12px 22px rgba(0,0,0,.4)', display: 'grid', placeItems: 'center', opacity: f >= a ? 1 : 0, filter: `blur(${(1 - d) * 10}px)`,
        transform: `perspective(1200px) translateY(${(1 - spr(f, a, 0.6, 2.2)) * -120 + bob(f, i * 1.3, 3)}px) rotateX(${(1 - spr(f, a, 0.55, 2.0)) * -70 + Math.sin(f / 21 + i) * 4}deg) rotate(${r + Math.sin(f / 31 + i) * 1.2}deg) scale(${0.6 + 0.4 * spr(f, a, 0.5, 2.6)})`, overflow: 'visible' }}>
        <svg style={{ position: 'absolute', inset: 0, mixBlendMode: 'multiply', opacity: 0.55 }} width={250} height={250}>
          <filter id={`pp${i}`}><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={3} seed={i + 3} /><feColorMatrix type="matrix" values="0 0 0 0 .55  0 0 0 0 .52  0 0 0 0 .48  0 0 0 -1.6 1.25" /></filter>
          <filter id={`pf${i}`}><feTurbulence type="fractalNoise" baseFrequency="0.012 0.25" numOctaves={2} seed={i + 9} /><feColorMatrix type="matrix" values="0 0 0 0 .6  0 0 0 0 .58  0 0 0 0 .55  0 0 0 -1.2 .95" /></filter>
          <rect width={250} height={250} filter={`url(#pp${i})`} /><rect width={250} height={250} filter={`url(#pf${i})`} opacity={0.6} />
        </svg>
        <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(180deg,rgba(0,0,0,.10) 0,rgba(0,0,0,0) 18%),linear-gradient(135deg,rgba(255,255,255,.22),rgba(255,255,255,0) 45%,rgba(0,0,0,.10) 100%)' }} />
        <div style={{ position: 'absolute', right: 0, bottom: 0, width: 46, height: 46, background: 'linear-gradient(135deg,rgba(0,0,0,0) 50%,rgba(0,0,0,.22) 50%,rgba(0,0,0,.05) 100%)' }} />
        <div style={{ fontFamily: 'Caveat', fontSize: 84, lineHeight: 0.9, color: '#2a2a2a', position: 'relative', textAlign: 'center' }}>{t}
          {m === 'x' ? <div style={{ position: 'absolute', left: -14, right: -14, top: '50%', height: 9, background: RED, borderRadius: 5, transform: `rotate(-8deg) scaleX(${prog(f, a + 8, 6)})`, transformOrigin: 'left' }} />
            : m === 'o' ? <svg style={{ position: 'absolute', left: '50%', top: '50%', overflow: 'visible' }} width={1} height={1}><ellipse cx={0} cy={0} rx={120} ry={62} fill="none" stroke={GREEN} strokeWidth={7} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - prog(f, a + 8, 12, Easing.inOut(Easing.cubic))} /></svg> : null}
        </div></div>); })}
    <Grain o={0.12} /><Vig a={0.5} />
  </AbsoluteFill>;
};

// 13 · grid of camera angles, one boxed: different ANGLES
const S13: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const a = 818 - at;
  return <AbsoluteFill style={{ background: '#111' }}>
    <div style={{ position: 'absolute', left: 30, top: 250, width: 1020,  display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: 14 }}>
      {Array.from({ length: 9 }, (_, i) => { const hl = i === 4; return (
        <div key={i} style={{ height: 520, overflow: 'hidden', position: 'relative', opacity: f >= i * 2 ? 1 : 0, transform: `perspective(1200px) rotateY(${(1 - spr(f, i * 2, 0.62, 2.2)) * 90}deg) scale(${0.85 + 0.15 * spr(f, i * 2, 0.62, 2.2)})`, outline: hl && f >= a ? `8px solid ${RED}` : 'none', outlineOffset: 4 }}>
          {hl ? <Footage at={at} /> : <Img src={staticFile(`grid/g${i + 1 - (i > 4 ? 1 : 0)}.jpg`)} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'grayscale(1) brightness(.75)' }} />}
        </div>); })}
    </div>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 1880 - 1880 + 90, textAlign: 'center', ...blurIn(f, 787 - at) }}><span style={serif(90)}>hit it from different</span></div>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 1880 - 90 - 220, textAlign: 'center', ...stamp(f, 834 - at - T.heroLead) }}><span style={{ ...anton(230, '#fff'), textShadow: extrude(12, RED), ...fringe(f, 834 - at - T.heroLead) }}>ANGLES</span></div>
    <Grain o={0.12} />
  </AbsoluteFill>;
};

// 14 · "Paid Ads" reference: blurred background, clipped torn note in the middle, no speaker
const S14: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const r = 899 - at;
  const sway = Math.sin((f / 60) * Math.PI * 2) * 0.8;
  const drop = (1 - prog(f, 0, 8)) * -20 + bob(f, 0, 4);
  return <AbsoluteFill style={{ background: '#1b2416' }}>
    <Plate src="clipnote.jpg" style={{ filter: 'blur(22px) brightness(.7) saturate(.9)', transform: 'scale(1.15)' }} />
    <AbsoluteFill style={{ background: 'radial-gradient(70% 55% at 50% 48%,transparent 40%,rgba(0,0,0,.55) 100%)' }} />
    <Img src={staticFile(`bl/note/f${pad(Math.min(84, Math.max(0, Math.floor(f))))}.png`)} style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, filter: `blur(${(1 - prog(f, 0, T.blurIn)) * 24}px) drop-shadow(0 18px 24px rgba(0,0,0,.45))` }} />
    <Grain o={0.14} />
  </AbsoluteFill>;
};

/** S14 note face (layer in 1080x1920 local coords), wrapped onto Blender paper */
export const NoteS14: React.FC = () => {
  const f = useCurrentFrame(); const at = 855; const r = 899 - at;
  return <AbsoluteFill style={{ WebkitMaskImage: 'linear-gradient(180deg,transparent 0px,#000 160px)' }}>
    <Img src={staticFile('assets/clipnote_cut.png')} style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 1920 }} />
    <div style={{ position: 'absolute', left: 236, top: 330, width: 600, height: 370, display: 'grid', placeItems: 'center', textAlign: 'center', mixBlendMode: 'multiply' }}>
      <div><div style={{ ...serif(62, '#333'), ...blurIn(f, 0) }}>and that's what I carry</div>
        <div style={{ ...serif(50, '#444'), marginTop: 4, opacity: f >= r ? 0.3 + 0.7 * prog(f, r, 3) : 0 }}>now into</div>
        <div style={{ ...anton(116, '#1a1a1a'), whiteSpace: 'nowrap', ...stamp(f, 912 - at - T.heroLead) }}>REAL ESTATE</div></div>
    </div>
  </AbsoluteFill>;
};

export const STORY: { id: number; in_f: number; out_f: number; C: React.FC<SP>; hold: number; title: string; caption?: 'hide' | 'nohero' | 'dark'; capY?: number }[] = [
  { id: 1, in_f: 0, out_f: 56, C: S1, hold: 50, title: 'Host inside a moody mirror, Win95 dialog types the question', caption: 'hide' },
  { id: 2, in_f: 56, out_f: 77, C: S2, hold: 74, title: 'SOCIAL SHOPPING: retro computer on a sky desktop, LIVE footage on screen', caption: 'hide' },
  { id: 3, in_f: 77, out_f: 133, C: S3, hold: 129, title: 'Host: "today?… looks like NOW" + blue scribble', caption: 'nohero', capY: 1450 },
  { id: 4, in_f: 133, out_f: 210, C: S4, hold: 200, title: 'Red beam: "in the age of SOCIAL", Whatnot + TikTok Shop tiles pop', caption: 'hide' },
  { id: 5, in_f: 210, out_f: 261, C: S5, hold: 255, title: 'Guest: "Have you seen this?" → torn paper "OH MY GOD"' },
  { id: 6, in_f: 261, out_f: 364, C: S6, hold: 355, title: 'Guest cut out on the sky: "ANOTHER LEVEL" extruded', caption: 'hide' },
  { id: 7, in_f: 364, out_f: 451, C: S7, hold: 440, title: 'Blue lockers: polaroid + sticky note "why don\'t we just START?"', caption: 'hide' },
  { id: 8, in_f: 451, out_f: 500, C: S8, hold: 495, title: '"and I\'m like… I DON\'T KNOW, I mean…" motion-blur type', caption: 'hide' },
  { id: 9, in_f: 500, out_f: 564, C: S9, hold: 558, title: 'Guest inside a retro TV: "20 YEARS on TV" counter', caption: 'hide' },
  { id: 10, in_f: 564, out_f: 648, C: S10, hold: 640, title: 'Paper wall of "REPEATING" / "OVER & OVER", guest cut out', caption: 'hide' },
  { id: 11, in_f: 648, out_f: 712, C: S11, hold: 700, title: 'Wide angle as a taped print: "in a different way"', caption: 'dark' },
  { id: 12, in_f: 712, out_f: 787, C: S12, hold: 780, title: 'Cutting mat: "PICK & CHOOSE", sticky notes crossed / circled', caption: 'hide' },
  { id: 13, in_f: 787, out_f: 855, C: S13, hold: 845, title: 'Grid of camera angles, live one boxed red: "different ANGLES"', caption: 'hide' },
  { id: 14, in_f: 855, out_f: 940, C: S14, hold: 930, title: 'Payoff: guest cut out + clipped note "now into REAL ESTATE"', caption: 'hide' },
];

/** skill shot settings: settle size (A-roll 1.06, inserts 1.08-1.10; push-in shot 7 handles its own), zoom punches on stressed words */
const SHOT: Record<number, { from: number; punch?: number[]; blurOut?: number }> = {
  1: { from: 1.06 }, 2: { from: 1.10 }, 3: { from: 1.06, punch: [123] }, 4: { from: 1.10 }, 5: { from: 1.06, punch: [233] },
  6: { from: 1.08, punch: [329] }, 7: { from: 1.0, punch: [412] }, 8: { from: 1.06 }, 9: { from: 1.10, punch: [551] }, 10: { from: 1.08 },
  11: { from: 1.10, punch: [658] }, 12: { from: 1.10, punch: [719] }, 13: { from: 1.10, punch: [834] }, 14: { from: 1.08, punch: [912], blurOut: 0 },
};
/** continuous camera for a whole shot: odd shots push in, even shots pull out, with a slow pan; never stops */
const CamShot: React.FC<{ id: number; dur: number; children: React.ReactNode }> = ({ id, dur, children }) => {
  const f = useCurrentFrame(); const t = Math.min(1, Math.max(0, f / dur));
  const io = 0.5 - 0.5 * Math.cos(Math.PI * t);
  const sc = id % 2 ? 1.02 + 0.06 * Math.sin((Math.PI / 2) * t) : 1.08 - 0.06 * (1 - (1 - t) * (1 - t));
  const dir = id % 3 === 0 ? -1 : 1;
  const x = dir * (-12 + 24 * io), y = 6 * Math.sin(Math.PI * t * 1.2 + id);
  return <Cam.Provider value={{ s: sc, x, y }}>
    <AbsoluteFill style={{ transform: `translate(${x}px, ${y}px) scale(${sc})` }}>{children}</AbsoluteFill>
  </Cam.Provider>;
};

/** zoom-ramp out (skill transition): outgoing shot scales +6 % in its last 4 f, used once, 13 -> 14 */
const ZoomRampOut: React.FC<{ dur: number; children: React.ReactNode }> = ({ dur, children }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ transform: `scale(${1 + 0.06 * prog(f, dur - 4, 4, Easing.in(Easing.quad))})` }}>{children}</AbsoluteFill>;
};

const peaks = peaksJson as Record<string, number>;
/** motion-blur samples per frame (render with --props '{"mb":1}' for quick previews) */
const MB = Number((getInputProps() as any).mb ?? 6);
// [file, frame where the hit lands, volume, max frames]. Effects cut from the user's 4 reference videos (public/sfx/ref, normalised to -1 dBFS).
const SFX: [string, number, number, number?][] = [
  ['whoosh_soft', 3, 0.16], ['typing', 4, 0.07, 50],
  ['whoosh', 56, 0.2], ['pop', 57, 0.22], ['sparkle', 62, 0.14], ['click', 65, 0.2],
  ['riser', 119, 0.16], ['impact', 119, 0.28], ['scribble', 125, 0.12],
  ['whoosh_soft', 133, 0.14], ['pop', 138, 0.18], ['whip', 156, 0.18], ['whip', 182, 0.2], ['riser', 210, 0.1],
  ['glitch', 210, 0.16], ['paper', 231, 0.3], ['impact_big', 233, 0.32],
  ['whoosh_soft', 261, 0.16], ['pop', 267, 0.18], ['riser', 325, 0.16], ['impact_big', 329, 0.34],
  ['whoosh_soft', 364, 0.18], ['whoosh', 367, 0.16], ['paper', 394, 0.26], ['tape', 398, 0.22], ['impact', 408, 0.3],
  ['whoosh_soft', 451, 0.12],
  ['newspaper', 501, 0.3], ['pop', 508, 0.16], ['pop', 512, 0.16], ['pop', 516, 0.16],
  ...[523, 527, 531, 535, 539].map((t) => ['tick', t, 0.22] as [string, number, number]), ['impact_big', 547, 0.32],
  ['whoosh_soft', 564, 0.14], ['whoosh_soft', 606, 0.1], ['whoosh_soft', 635, 0.1],
  ['whip', 648, 0.16], ['pop_long', 658, 0.16],
  ['whoosh_soft', 712, 0.14], ['impact', 715, 0.24], ['pop', 747, 0.2], ['scribble', 755, 0.1], ['pop', 761, 0.2], ['scribble', 769, 0.1], ['pop', 768, 0.18], ['pop', 772, 0.18],
  ['pop', 787, 0.12], ['pop', 791, 0.1], ['pop', 795, 0.1], ['impact_big', 830, 0.32], ['whoosh', 855, 0.2],
  ['riser', 908, 0.16], ['boom_ring', 908, 0.4],
];

export const Story: React.FC = () => {
  const f = useCurrentFrame();
  const sc = STORY.find((s) => f >= s.in_f && f < s.out_f);
  return <AbsoluteFill style={{ background: '#000' }}>
    <Audio src={staticFile('voice_clean.wav')} />
    {/* low ambient bed under the voice; drops out just before the final hit */}
    <Audio src={staticFile('sfx/real/bed.wav')} volume={(fr) => 0.09 * interpolate(fr, [0, 15, 895, 906], [0, 1, 1, 0], clamp)} />
    {SFX.map(([n, cue, v, max], i) => { const st = cue - Math.round((peaks[n] ?? 0) * 30); return (
      <Sequence key={i} from={Math.max(0, st)} durationInFrames={max ?? 90} layout="none">
        <Audio src={staticFile(`sfx/ref/${n}.wav`)} volume={v} startFrom={st < 0 ? -st : 0} /></Sequence>); })}
    {STORY.map((s) => { const d = s.out_f - s.in_f; const k = SHOT[s.id]; const body = <SettleShot dur={d} from={1} blurOut={k.blurOut ?? T.blurOut} punchAt={(k.punch ?? []).map((p) => p - s.in_f)}>
        <CamShot id={s.id} dur={d}><CameraMotionBlur shutterAngle={180} samples={MB}><s.C at={s.in_f} dur={d} /></CameraMotionBlur></CamShot></SettleShot>;
      return <Sequence key={s.id} from={s.in_f} durationInFrames={d}>{s.id === 13 ? <ZoomRampOut dur={d}>{body}</ZoomRampOut> : body}</Sequence>; })}
    {/* skill accent: inverted flicker (inv, normal, inv, inv) on the cut into shot 5, once */}
    {[1, 0, 1, 1][f - 210] === 1 && <AbsoluteFill style={{ backdropFilter: 'invert(1) hue-rotate(180deg)' }} />}
    {sc && sc.caption !== 'hide' && <Caption hideHero={sc.caption === 'nohero'} dark={sc.caption === 'dark'} y={sc.capY ?? 1560} />}
  </AbsoluteFill>;
};
