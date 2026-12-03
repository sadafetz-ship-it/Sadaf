import React from 'react';
import {
  AbsoluteFill, OffthreadVideo, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig, interpolate, Easing,
} from 'remotion';

// ---------------------------------------------------------------------------
// First edited minute — "If I Started an AI Marketing Agency In 2026" (Clay Lawrence)
// Style follows the two "Overall style for layouts and edit" references in the editing notes:
//  - light graphics on a soft gradient with blurred brand-colour glows (ref 1)
//  - dark graphics with brand-colour sweeping curves, diagrams with dashed connectors (ref 2)
//  - cards fade in empty, then words pop in one by one; proof numbers count up in place
//  - "LATER IN THIS VIDEO" over a blurred montage of real screen footage, face-cam bottom right
//  - talking-head shots stay clean (no captions); cuts hidden by crop-ins at sentence breaks
// Times are seconds on the edited timeline (from the transcript of the cut).
// ---------------------------------------------------------------------------

export const DURATION = Math.round(64.43 * 30);
const FPS = 30;
const G = '#0F782B';        // Clay's brand green (only hex supplied)
const G2 = '#22b357';       // brighter tint of the brand green for dark backgrounds
const INK = '#141414';
const F = (s: number) => Math.round(s * FPS);
const ease = Easing.bezier(0.22, 1, 0.36, 1);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const fontCss = `
@font-face{font-family:P;src:url(${staticFile('fonts/poppins-latin-400-normal.woff2')});font-weight:400}
@font-face{font-family:P;src:url(${staticFile('fonts/poppins-latin-500-normal.woff2')});font-weight:500}
@font-face{font-family:P;src:url(${staticFile('fonts/poppins-latin-600-normal.woff2')});font-weight:600}
@font-face{font-family:P;src:url(${staticFile('fonts/poppins-latin-700-normal.woff2')});font-weight:700}
@font-face{font-family:P;src:url(${staticFile('fonts/poppins-latin-500-italic.woff2')});font-weight:500;font-style:italic}
@font-face{font-family:A;src:url(${staticFile('fonts/anton-latin-400-normal.woff2')})}
@font-face{font-family:S;src:url(${staticFile('fonts/playfair-display-latin-700-italic.woff2')});font-weight:700;font-style:italic}
`;

// Absolute-timeline frame inside a Sequence
const useT = (base: number) => useCurrentFrame() + base;
const fade = (f: number, at: number, len = 6) => interpolate(f, [F(at), F(at) + len], [0, 1], {...clamp, easing: ease});

// ---- word pop (fade + small rise), as in both references --------------------
type W = {t: string; at: number; c?: string};
const Word: React.FC<{w: W; base: number}> = ({w, base}) => {
  const p = fade(useT(base), w.at, 5);
  return <span style={{display: 'inline-block', opacity: p, transform: `translateY(${(1 - p) * 12}px)`, color: w.c, whiteSpace: 'pre'}}>{w.t}</span>;
};
const Words: React.FC<{ws: W[]; base: number}> = ({ws, base}) => (
  <>{ws.map((w, i) => <React.Fragment key={i}><Word w={w} base={base} />{i < ws.length - 1 ? ' ' : ''}</React.Fragment>)}</>
);
// quick stagger helper: words of a phrase popping 0.12 s apart from `at`
const pop = (text: string, at: number, c?: string, step = 0.12): W[] => text.split(' ').map((t, i) => ({t, at: at + i * step, c}));

// ---- backgrounds -------------------------------------------------------------
const LightBg: React.FC<{base: number}> = ({base}) => {
  const f = useT(base);
  const d = Math.sin(f / 90) * 40;            // very slow drift of the glows
  return (
    <AbsoluteFill style={{background: '#f4f6f4'}}>
      <AbsoluteFill style={{background: `radial-gradient(circle at ${12 + d / 20}% ${85 - d / 30}%, rgba(34,179,87,.45), transparent 38%)`, filter: 'blur(30px)'}} />
      <AbsoluteFill style={{background: `radial-gradient(circle at ${88 - d / 25}% ${14 + d / 30}%, rgba(15,120,43,.30), transparent 36%)`, filter: 'blur(30px)'}} />
      <AbsoluteFill style={{background: `radial-gradient(circle at 92% 88%, rgba(180,235,200,.70), transparent 30%)`, filter: 'blur(30px)'}} />
    </AbsoluteFill>
  );
};

const DarkBg: React.FC<{base: number}> = ({base}) => {
  const f = useT(base);
  const s = interpolate(f - base, [0, 120], [1, 1.04], clamp);
  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, #1a1c1a, #070807 75%)'}}>
      {/* soft green haze, slowly drifting (same glows as the light theme, on black) */}
      <AbsoluteFill style={{background: `radial-gradient(circle at ${12 + Math.sin(f / 90) * 2}% ${86 - Math.sin(f / 90) * 1.5}%, rgba(34,179,87,.16), transparent 34%)`, filter: 'blur(40px)'}} />
      <AbsoluteFill style={{background: `radial-gradient(circle at ${88 - Math.sin(f / 90) * 1.6}% ${14 + Math.sin(f / 90) * 1.3}%, rgba(34,179,87,.11), transparent 32%)`, filter: 'blur(40px)'}} />
      <AbsoluteFill style={{background: 'radial-gradient(circle at 92% 90%, rgba(127,227,155,.06), transparent 26%)', filter: 'blur(40px)'}} />
      <svg width={1920} height={1080} style={{position: 'absolute', transform: `scale(${s})`, transformOrigin: '50% 50%'}}>
        <defs><filter id="glow"><feGaussianBlur stdDeviation="6" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter></defs>
        {[
          'M -80 330 C 260 300, 380 60, 640 -40',
          'M 1480 1140 C 1560 900, 1760 820, 2000 600',
          'M 1640 1140 C 1700 980, 1840 940, 2000 860',
        ].map((d, i) => <path key={i} d={d} stroke={G2} strokeWidth={i === 2 ? 6 : 10} fill="none" opacity={0.85} filter="url(#glow)" strokeLinecap="round" />)}
      </svg>
    </AbsoluteFill>
  );
};

// ---- footage -----------------------------------------------------------------
const Footage: React.FC<{base: number; scale?: number}> = ({base, scale = 1}) => (
  <AbsoluteFill style={{transform: `scale(${scale})`, transformOrigin: '950px 120px'}}>
    <OffthreadVideo src={staticFile('base.mp4')} startFrom={base} muted style={{width: 1920, height: 1080}} />
  </AbsoluteFill>
);
// Face-cam: rounded square, even white border, bottom-right like ref 2
const FaceCam: React.FC<{base: number; x?: number; y?: number; w?: number; h?: number}> = ({base, x = 1550, y = 680, w = 300, h = 330}) => {
  const s = w / 560, fx = 950, fy = 470;
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, height: h, borderRadius: 30, border: '6px solid #fff', overflow: 'hidden', boxShadow: '0 18px 50px rgba(0,0,0,.4)', background: '#222'}}>
      <div style={{position: 'absolute', left: w / 2 - 6 - fx * s, top: h / 2 - 6 - fy * s, width: 1920 * s, height: 1080 * s}}>
        <OffthreadVideo src={staticFile('base.mp4')} startFrom={base} muted style={{width: '100%', height: '100%'}} />
      </div>
    </div>
  );
};

// Card that fades in empty first, then its content pops (both references)
const Card: React.FC<{base: number; at: number; style: React.CSSProperties; dark?: boolean; glass?: boolean; children: React.ReactNode}> = ({base, at, style, dark, glass, children}) => {
  const p = fade(useT(base), at, 6);
  return (
    <div style={{position: 'absolute', ...(glass ? glassStyle(40) : {borderRadius: 30, background: 'rgba(30,32,30,.94)', border: '1px solid rgba(255,255,255,.08)', boxShadow: '0 24px 70px rgba(0,0,0,.6)'}), opacity: p, transform: `scale(${0.96 + 0.04 * p})`, ...style}}>
      {children}
    </div>
  );
};

// ---- liquid glass (user's reference): refracted + frosted backdrop, bright rim, edge highlights ----
const GlassDefs: React.FC = () => (
  <svg width={0} height={0} style={{position: 'absolute'}}>
    <filter id="liquid" x="-10%" y="-10%" width="120%" height="120%">
      <feTurbulence type="fractalNoise" baseFrequency="0.006 0.009" numOctaves={2} seed={4} result="n" />
      <feGaussianBlur in="n" stdDeviation={3} result="nb" />
      <feDisplacementMap in="SourceGraphic" in2="nb" scale={46} xChannelSelector="R" yChannelSelector="G" />
    </filter>
  </svg>
);
const glassStyle = (r: number, tint = 'rgba(255,255,255,.10)'): React.CSSProperties => ({
  borderRadius: r,
  background: `linear-gradient(160deg, rgba(255,255,255,.22) 0%, ${tint} 38%, rgba(255,255,255,.03) 100%)`,
  backdropFilter: 'url(#liquid) blur(16px) saturate(170%) brightness(1.12)',
  WebkitBackdropFilter: 'blur(16px) saturate(170%) brightness(1.12)',
  border: '1.5px solid rgba(255,255,255,.38)',
  boxShadow: ['inset 0 2px 0 rgba(255,255,255,.65)', 'inset 0 -2px 0 rgba(255,255,255,.12)', 'inset 2px 0 18px rgba(255,255,255,.14)', 'inset -2px 0 18px rgba(255,255,255,.10)', 'inset 0 -18px 40px rgba(0,0,0,.18)', '0 30px 80px rgba(0,0,0,.45)'].join(','),
});
// black theme behind the glass: the usual dark background plus green light shapes that pass behind the panels,
// so the glass has something to bend and frost (on pure black it would be invisible)
const GlassBg: React.FC<{base: number}> = ({base}) => {
  const f = useT(base);
  const d = Math.sin((f - base) / 45) * 30;      // slow drift so the refraction moves
  return (
    <AbsoluteFill>
      <DarkBg base={base} />
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <defs><filter id="gl2"><feGaussianBlur stdDeviation="5" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter></defs>
        <path d={`M -100 ${640 + d} C 400 ${380 + d}, 900 ${820 - d}, 2050 ${420 + d}`} stroke={G2} strokeWidth={14} fill="none" filter="url(#gl2)" opacity={0.9} />
        <path d={`M -100 ${300 - d} C 600 ${520 - d}, 1300 ${120 + d}, 2050 ${360 - d}`} stroke="#7fe39b" strokeWidth={6} fill="none" filter="url(#gl2)" opacity={0.7} />
        <path d={`M 300 1150 C 700 ${700 + d}, 1200 ${900 - d}, 1650 -50`} stroke={G2} strokeWidth={9} fill="none" filter="url(#gl2)" opacity={0.6} />
      </svg>
      <AbsoluteFill style={{background: `radial-gradient(circle at ${30 + d / 10}% 45%, rgba(34,179,87,.30), transparent 22%), radial-gradient(circle at ${72 - d / 10}% 62%, rgba(127,227,155,.22), transparent 20%)`}} />
    </AbsoluteFill>
  );
};

// ---- from the motion study in the user's skill (study/STUDY.md) ----
// Scramble / decode: random glyphs cycle every ~2 f, resolving L→R into the word (~0.5 s)
const Scramble: React.FC<{text: string; at: number; base: number; dur?: number}> = ({text, at, base, dur = 0.5}) => {
  const f = useT(base);
  const t = (f - F(at)) / (dur * FPS);
  if (t < 0) return <span style={{opacity: 0}}>{text}</span>;
  const G_ = 'ABCDEFGHJKLMNPQRSTUVWXYZ#$%&*0123456789';
  const step = Math.floor(f / 2);
  const out = text.split('').map((ch, i) => {
    if (ch === ' ' || t >= (i + 1) / text.length) return ch;
    return G_[(step * 7 + i * 13) % G_.length];
  }).join('');
  return <span style={{opacity: Math.min(1, t * 4)}}>{out}</span>;
};
// Typewriter with a glowing caret block
const TypeOn: React.FC<{text: string; at: number; base: number; cps?: number}> = ({text, at, base, cps = 30}) => {
  const f = useT(base);
  const n = Math.max(0, Math.min(text.length, Math.floor((f - F(at)) * cps / FPS)));
  const done = n >= text.length;
  const blink = done ? (Math.floor(f / 8) % 2 === 0 ? 1 : 0) : 1;
  return <span>{text.slice(0, n)}<span style={{display: 'inline-block', width: 4, height: '1em', marginLeft: 3, verticalAlign: '-0.12em', background: G2, boxShadow: '0 0 12px rgba(34,179,87,.95)', opacity: f >= F(at) ? blink : 0}} /></span>;
};
// B-roll insert: graded stock clip with a small label chip
const BRoll: React.FC<{src: string; label?: string; labelAt?: number; base: number}> = ({src, label, labelAt = 0, base}) => {
  const f = useT(base);
  const lo = label ? fade(f, labelAt, 6) : 0;
  const push = interpolate(useCurrentFrame(), [0, 60], [1.0, 1.04], clamp);   // slow push-in (idle motion)
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{transform: `scale(${push})`}}><OffthreadVideo src={staticFile(src)} muted style={{width: 1920, height: 1080}} /></AbsoluteFill>
      {label && <div style={{position: 'absolute', left: 90, bottom: 100, opacity: lo, transform: `translateY(${(1 - lo) * 14}px)`, background: 'rgba(20,22,20,.88)', border: `2px solid ${G2}`, color: '#fff', fontSize: 40, fontWeight: 600, padding: '12px 30px', borderRadius: 999, boxShadow: '0 12px 34px rgba(0,0,0,.45)'}}>{label}</div>}
    </AbsoluteFill>
  );
};

// ---- beats -------------------------------------------------------------------

const TH: React.FC<{base: number}> = ({base}) => <Footage base={base} />;
const THCrop: React.FC<{base: number}> = ({base}) => <Footage base={base} scale={1.12} />;

// 02 · "I wouldn't start by building some AI tool or some custom software."
const Window: React.FC<{x: number; title: string; at: number; dimAt: number; base: number; children: React.ReactNode}> = ({x, title, at, dimAt, base, children}) => {
  const f = useT(base);
  const o = fade(f, at, 6);
  const dim = interpolate(f, [F(dimAt), F(dimAt) + 6], [1, 0.45], clamp);
  return (
    <div style={{position: 'absolute', left: x, top: 380, width: 620, height: 420, opacity: o * dim, transform: `translateY(${(1 - o) * 20}px) scale(${0.96 + 0.04 * o})`, background: '#fff', borderRadius: 22, overflow: 'hidden', boxShadow: '0 30px 70px rgba(0,0,0,.6)'}}>
      <div style={{height: 52, background: '#f1f1f1', display: 'flex', alignItems: 'center', gap: 10, padding: '0 22px'}}>
        {['#ff5f57', '#febc2e', '#28c840'].map((c) => <i key={c} style={{width: 14, height: 14, borderRadius: 7, background: c, display: 'inline-block'}} />)}
        <span style={{marginLeft: 14, fontSize: 24, fontWeight: 600, color: '#444'}}>{title}</span>
      </div>
      <div style={{padding: '26px 30px'}}>{children}</div>
    </div>
  );
};
const B02: React.FC<{base: number}> = ({base}) => {
  const f = useT(base);
  const strike = interpolate(f, [F(7.28), F(7.28) + 6], [0, 1], {...clamp, easing: ease});
  return (
    <AbsoluteFill>
      <DarkBg base={base} />
      {/* 'Make better Scripts' (user's reference): setup words split left/right, hero blurs in sharp on the spoken word,
          accent pixel blocks pop around it, small square handles on both sides */}
      {(() => {
        const h = interpolate(f, [F(5.30), F(5.30) + 7], [0, 1], {...clamp, easing: ease});
        const hd = fade(f, 5.20, 4);
        const px = [[500, 150, 0], [536, 150, 1], [536, 186, 2], [1380, 130, 1], [1416, 166, 2], [1380, 166, 3], [620, 272, 2], [1290, 262, 3]];
        return <>
          <div style={{position: 'absolute', left: 600, top: 70, fontSize: 40, fontWeight: 500, color: 'rgba(255,255,255,.85)'}}><Words base={base} ws={pop("I wouldn't start", 4.40)} /></div>
          <div style={{position: 'absolute', right: 560, top: 70, fontSize: 40, fontWeight: 500, color: 'rgba(255,255,255,.85)'}}><Words base={base} ws={pop('by', 5.08)} /></div>
          <div style={{position: 'absolute', left: 0, right: 0, top: 110, textAlign: 'center', fontSize: 150, fontWeight: 700, letterSpacing: -3, color: G2,
            opacity: h, filter: `blur(${(1 - h) * 18}px)`, transform: `scale(${1.12 - 0.12 * h})`, textShadow: '0 0 40px rgba(34,179,87,.45)'}}>building</div>
          {[560, 1340].map((x) => <div key={x} style={{position: 'absolute', left: x, top: 182, width: 22, height: 22, border: '3px solid rgba(255,255,255,.8)', borderRadius: 5, opacity: hd}} />)}
          {px.map(([x, y, k], i) => {
            const t0 = F(5.30) - 4 + k * 2;
            const v = interpolate(f, [t0, t0 + 2, t0 + 14, t0 + 20], [0, 1, 1, 0.35], clamp);
            return <div key={i} style={{position: 'absolute', left: x, top: y, width: 34, height: 34, background: i % 2 ? G2 : '#7fe39b', opacity: v * 0.9, transform: `scale(${v})`}} />;
          })}
        </>;
      })()}
      <Window x={290} title="AI Tool" at={5.72} dimAt={7.28} base={base}>
        <div style={{display: 'flex', flexDirection: 'column', gap: 18, fontSize: 26}}>
          <div style={{alignSelf: 'flex-end', background: G, color: '#fff', borderRadius: 18, padding: '14px 20px'}}>Write 5 review replies for my client</div>
          <div style={{background: '#eef0f2', borderRadius: 18, padding: '14px 20px', width: '80%'}}>Sure! Here are five replies…</div>
          <div style={{background: '#eef0f2', borderRadius: 18, height: 52, width: '60%'}} />
        </div>
      </Window>
      <Window x={1010} title="custom-software.js" at={6.86} dimAt={7.28} base={base}>
        <pre style={{fontFamily: 'monospace', fontSize: 26, lineHeight: 1.6, color: '#333', margin: 0}}>{`const app = createApp({
  reviews: true,
  crm: true,
  billing: 'stripe',
});
// 6 months of building…`}</pre>
      </Window>
      <div style={{position: 'absolute', left: 240, top: 595, width: 1440 * strike, height: 10, background: '#ff4d4d', borderRadius: 6, transform: 'rotate(-5deg)', transformOrigin: 'left center', boxShadow: '0 0 30px rgba(255,77,77,.6)'}} />
    </AbsoluteFill>
  );
};

// 04 · "which is more customers from Google." (illustrative local search)
const Listing: React.FC<{name: string; rating: string; rev: string; hi?: number}> = ({name, rating, rev, hi = 0}) => (
  <div style={{display: 'flex', alignItems: 'center', gap: 26, padding: '22px 30px', borderRadius: 20, outline: `5px solid rgba(34,179,87,${hi})`, background: `rgba(34,179,87,${hi * 0.12})`, color: '#fff'}}>
    <div style={{width: 90, height: 90, borderRadius: 16, background: 'linear-gradient(135deg,#2c3a30,#1d2a22)'}} />
    <div style={{flex: 1}}>
      <div style={{fontSize: 32, fontWeight: 600}}>{name}</div>
      <div style={{fontSize: 25, color: '#aaa'}}>{rating} <span style={{color: '#f5a623'}}>★★★★★</span> ({rev}) · House cleaning · Open now</div>
    </div>
    <div style={{border: `3px solid ${G2}`, color: G2, fontSize: 25, padding: '9px 28px', borderRadius: 999, fontWeight: 700}}>Call</div>
  </div>
);
// stacked tilted cards (user's reference 'they care what it fixes.'): a '?' card and a photo card fly in with 3D tilt
// and motion blur, wobble-settle at ±10°, a chip and a check badge pop on top (skill study: fly-in with 3D tilt)
const FlyCard: React.FC<{base: number; at: number; from: number; rot: number; x: number; y: number; w: number; h: number; children: React.ReactNode; style?: React.CSSProperties}> = ({base, at, from, rot, x, y, w, h, children, style}) => {
  const f = useT(base);
  const q = interpolate(f, [F(at), F(at) + 9], [0, 1], {...clamp, easing: Easing.out(Easing.back(1.4))});
  const wob = f > F(at) + 9 ? Math.sin((f - F(at)) / 10) * 1.2 : 0;
  return <div style={{position: 'absolute', left: x + (1 - q) * from, top: y, width: w, height: h, borderRadius: 44, overflow: 'hidden',
    transform: `perspective(1400px) rotateY(${(1 - q) * (from > 0 ? -35 : 35)}deg) rotate(${rot * q + (1 - q) * rot * 2.4 + wob}deg)`, opacity: Math.min(1, q * 1.6),
    filter: q < 0.85 ? `blur(${(1 - q) * 10}px)` : undefined, boxShadow: '0 40px 90px rgba(0,0,0,.6)', ...style}}>{children}</div>;
};
const B04: React.FC<{base: number}> = ({base}) => {
  const f = useT(base);
  const chip = fade(f, 11.90, 5), badge = fade(f, 12.56, 5);
  return (
    <AbsoluteFill>
      <DarkBg base={base} />
      <FlyCard base={base} at={11.05} from={-700} rot={-9} x={470} y={250} w={460} h={520} style={{background: `linear-gradient(150deg, #22b357, ${G} 70%)`}}>
        <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 330, fontWeight: 700, color: '#fff', textShadow: '0 12px 40px rgba(0,0,0,.35)'}}>?</div>
        <div style={{position: 'absolute', left: 34, bottom: 34, background: 'rgba(255,255,255,.92)', color: G, fontSize: 26, fontWeight: 700, padding: '6px 18px', borderRadius: 999}}>AI tool?</div>
      </FlyCard>
      <FlyCard base={base} at={11.32} from={700} rot={6} x={820} y={190} w={600} h={680}>
        <Img src={staticFile('card_photo.jpg')} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'brightness(.62)'}} />
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,.05) 25%, rgba(6,45,20,.85) 100%)'}} />
        <div style={{position: 'absolute', left: 46, right: 30, bottom: 70, color: '#fff', lineHeight: 1.0, textShadow: '0 4px 20px rgba(0,0,0,.5)'}}>
          <div style={{fontSize: 44, fontWeight: 500}}><Words base={base} ws={pop('they pay for', 11.38)} /></div>
          <div style={{fontSize: 92, fontWeight: 700, letterSpacing: -2}}><Words base={base} ws={[{t: 'more', at: 11.38}, {t: 'customers', at: 11.68}]} /></div>
          <div style={{fontSize: 70, fontWeight: 700, marginTop: 6}}><Words base={base} ws={[{t: 'from', at: 12.16}, {t: 'Google.', at: 12.50, c: '#7fe39b'}]} /></div>
        </div>
      </FlyCard>
      <div style={{position: 'absolute', left: 760, top: 170, transform: `rotate(-10deg) scale(${0.6 + 0.4 * chip})`, opacity: chip, background: G2, color: '#fff', fontSize: 30, fontWeight: 700, padding: '10px 24px', borderRadius: 999, boxShadow: '0 10px 30px rgba(0,0,0,.5)'}}>Review Harvest</div>
      <div style={{position: 'absolute', left: 1360, top: 260, width: 96, height: 96, borderRadius: 26, background: G2, transform: `rotate(8deg) scale(${0.5 + 0.5 * badge})`, opacity: badge, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 14px 34px rgba(0,0,0,.5)'}}>
        <svg width={52} height={52} viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="#fff" strokeWidth={3.2} strokeLinecap="round" strokeLinejoin="round" /></svg>
      </div>
    </AbsoluteFill>
  );
};

// 06 · flow diagram with dashed connectors (ref 2)
const Box: React.FC<{base: number; at: number; x: number; y: number; w: number; children: React.ReactNode; accent?: boolean}> = ({base, at, x, y, w, children, accent}) => {
  const p = fade(useT(base), at, 6);
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, height: 150, ...glassStyle(34, accent ? 'rgba(34,179,87,.22)' : undefined), ...(accent ? {border: `2px solid ${G2}`, boxShadow: glassStyle(34).boxShadow + `, 0 0 50px rgba(34,179,87,.45)`} : {}), textShadow: '0 2px 10px rgba(0,0,0,.35)', display: 'flex', alignItems: 'center', justifyContent: 'center', textAlign: 'center', color: '#fff', fontSize: 44, fontWeight: 600, lineHeight: 1.15, opacity: p, transform: `scale(${0.94 + 0.06 * p})`}}>
      {children}
    </div>
  );
};
const Dash: React.FC<{base: number; at: number; x1: number; x2: number; y: number}> = ({base, at, x1, x2, y}) => {
  const p = interpolate(useT(base), [F(at), F(at) + 8], [0, 1], {...clamp, easing: ease});
  return (
    <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
      <line x1={x1} y1={y} x2={x1 + (x2 - x1) * p} y2={y} stroke="#fff" strokeOpacity={0.85} strokeWidth={6} strokeDasharray="18 16" strokeLinecap="round" />
      {p > 0.98 && <path d={`M ${x2 - 16} ${y - 14} L ${x2} ${y} L ${x2 - 16} ${y + 14}`} stroke="#fff" strokeWidth={6} fill="none" strokeLinecap="round" strokeLinejoin="round" />}
    </svg>
  );
};
const B06: React.FC<{base: number}> = ({base}) => {
  const lab = fade(useT(base), 18.2, 6);
  return (
    <AbsoluteFill>
      <GlassBg base={base} />
      <Box base={base} at={15.10} x={160} y={420} w={360}>AI</Box>
      <Dash base={base} at={15.32} x1={545} x2={705} y={495} />
      <Box base={base} at={15.50} x={730} y={420} w={460}>Does the work<br />faster</Box>
      <Dash base={base} at={15.80} x1={1215} x2={1375} y={495} />
      <Box base={base} at={16.12} x={1400} y={420} w={360} accent>More<br />customers</Box>
      {(() => {
        const f = useT(base);
        const mv = interpolate(f, [F(16.6), F(17.3)], [0, 1], {...clamp, easing: ease});
        const click = interpolate(f, [F(17.3), F(17.3) + 3, F(17.3) + 8], [0, 1, 0], clamp);
        const lit = fade(f, 17.3, 4);
        const x = 1250 + (1600 - 1250) * mv, y = 780 + (520 - 780) * mv;
        return <>
          <div style={{position: 'absolute', left: 1400, top: 420, width: 360, height: 150, borderRadius: 26, background: `rgba(34,179,87,${0.28 * lit})`, boxShadow: `0 0 ${60 * lit}px rgba(34,179,87,${0.6 * lit})`}} />
          <div style={{position: 'absolute', left: x - 40, top: y - 40, width: 80, height: 80, borderRadius: 40, border: `3px solid ${G2}`, opacity: click, transform: `scale(${0.5 + click})`}} />
          <svg width={46} height={56} viewBox="0 0 23 28" style={{position: 'absolute', left: x, top: y, opacity: fade(f, 16.5, 4), transform: `scale(${1 - 0.15 * click})`, filter: 'drop-shadow(0 4px 8px rgba(0,0,0,.6))'}}>
            <path d="M1 1 L1 22 L7 17 L11 26 L15 24 L11 16 L19 16 Z" fill="#fff" stroke="#111" strokeWidth={1.5} strokeLinejoin="round" />
          </svg>
        </>;
      })()}
      <div style={{position: 'absolute', left: 1400, width: 360, top: 600, textAlign: 'center', fontSize: 40, fontWeight: 700, color: G2, opacity: lab, transform: `translateY(${(1 - lab) * 12}px)`}}>= what you sell</div>
    </AbsoluteFill>
  );
};

const B07: React.FC<{base: number}> = ({base}) => {
  const f = useT(base);
  const o = fade(f, 19.58, 6);
  const ring = fade(f, 18.95, 8);
  const cx = 950, cy = 560, rx = 600, ry = 120;              // tilted orbit around the chest, in source coords
  const chips = ['Reviews', 'Websites', 'Google Profile'];
  const items = chips.map((t, i) => {
    const ang = (f - base) * 0.022 + i * (2 * Math.PI / 3) + 0.6;
    const x = cx + rx * Math.cos(ang), y = cy + ry * Math.sin(ang);
    const front = Math.sin(ang) > 0;
    const sc = 0.82 + 0.18 * (Math.sin(ang) + 1) / 2;
    const app = fade(f, 19.1 + i * 0.1, 6);                  // staggered cascade, 3 f apart
    return {front, el: <div key={t} style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) scale(${sc * (0.7 + 0.3 * app)})`, opacity: app * (front ? 1 : 0.75),
      background: 'rgba(20,22,20,.92)', border: `2px solid ${G2}`, color: '#fff', fontSize: 30, fontWeight: 600, padding: '10px 22px', borderRadius: 999, whiteSpace: 'nowrap', boxShadow: '0 10px 30px rgba(0,0,0,.45)'}}>{t}</div>};
  });
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{transform: 'scale(1.12)', transformOrigin: '950px 120px'}}>
        <OffthreadVideo src={staticFile('base.mp4')} startFrom={base} muted style={{width: 1920, height: 1080}} />
        <svg width={1920} height={1080} style={{position: 'absolute'}}>
          <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill="none" stroke={G2} strokeWidth={3} opacity={0.7 * ring} strokeDasharray={`${2 * Math.PI * rx * ring} 9999`} style={{filter: 'drop-shadow(0 0 8px rgba(34,179,87,.8))'}} />
        </svg>
        {items.filter((c) => !c.front).map((c) => c.el)}
        <OffthreadVideo src={staticFile('cut_b07.webm')} transparent muted style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080}} />
        {items.filter((c) => c.front).map((c) => c.el)}
      </AbsoluteFill>
      <div style={{position: 'absolute', left: 90, bottom: 110, background: 'rgba(20,22,20,.92)', borderRadius: 18, padding: '20px 34px', boxShadow: '0 14px 40px rgba(0,0,0,.45)', display: 'flex', gap: 18, alignItems: 'center', opacity: o, transform: `translateY(${(1 - o) * 14}px)`}}>
        <div style={{width: 10, height: 56, background: G2, borderRadius: 6}} />
        <div><div style={{fontSize: 40, fontWeight: 700, color: '#fff'}}>Review Harvest</div><div style={{fontSize: 26, color: '#aaa', fontStyle: 'italic'}}>my agency</div></div>
      </div>
    </AbsoluteFill>
  );
};

const Tile: React.FC<{value: number; prefix?: string; suffix?: string; label: string; at: number; base: number; green?: boolean; select?: number}> = ({value, prefix = '', suffix = '', label, at, base, green, select}) => {
  const f = useT(base);
  const o = fade(f, at, 5);
  const n = Math.round(interpolate(f, [F(at), F(at) + 16], [0, value], {...clamp, easing: Easing.out(Easing.cubic)}));
  return (
    <div style={{position: 'relative', flex: 1, ...glassStyle(28, green ? 'rgba(34,179,87,.18)' : 'rgba(255,255,255,.06)'), padding: '34px 32px', borderBottom: `6px solid ${G2}`, opacity: o, transform: `translateY(${(1 - o) * 16}px)`}}>
      <div style={{fontSize: 96, fontWeight: 700, lineHeight: 1, color: green ? '#7fe39b' : '#fff', textShadow: '0 2px 12px rgba(0,0,0,.35)'}}>{prefix}{n}{suffix}</div>
      <div style={{fontSize: 29, color: 'rgba(255,255,255,.8)', marginTop: 14, fontWeight: 500}}>{label}</div>
    {select !== undefined && (() => {
        const q = interpolate(f, [F(select), F(select) + 3], [0, 1], {...clamp, easing: ease});
        const hd = (l: string, t: string) => <div style={{position: 'absolute', [l]: -18, [t]: -18, width: 14, height: 14, background: G2, opacity: q}} />;
        return <div style={{position: 'absolute', inset: -12, border: `3px dashed ${G2}`, borderRadius: 30, opacity: q, clipPath: `inset(0 ${100 - 100 * q}% 0 0)`}}>{hd('left', 'top')}{hd('right', 'top')}{hd('left', 'bottom')}{hd('right', 'bottom')}</div>;
      })()}
    </div>
  );
};
const B08: React.FC<{base: number}> = ({base}) => (
  <AbsoluteFill>
    <GlassBg base={base} />
    <Card base={base} at={23.40} glass style={{left: 150, top: 140, width: 1500, height: 720, padding: '58px 66px 0'}}>
      <div style={{fontSize: 28, fontWeight: 600, color: 'rgba(255,255,255,.75)', letterSpacing: 2}}><Words base={base} ws={pop('CLIENT RESULT', 23.44)} /></div>
      <div style={{fontSize: 72, fontWeight: 700, marginBottom: 44, color: '#fff'}}>
        <Scramble text="MaidMe" at={23.48} base={base} dur={0.45} /> <span style={{fontSize: 40, color: 'rgba(255,255,255,.75)', fontWeight: 500}}><Words base={base} ws={pop('· first 90 days', 23.58)} /></span>
      </div>
      <div style={{display: 'flex', gap: 28}}>
        <Tile base={base} value={50} suffix="+" label="organic calls" at={23.66} />
        <Tile base={base} value={74} label="high-intent form submissions" at={26.22} />
        <Tile base={base} value={90} label="days" at={30.12} />
        <Tile base={base} value={0} prefix="$" label="paid ads" at={31.26} green select={31.70} />
      </div>
      <div style={{fontSize: 24, color: 'rgba(255,255,255,.75)', marginTop: 42}}>One client's result. Results vary and are not guaranteed.</div>
    </Card>
    <Sequence from={F(23.40) - F(21.34)}><FaceCam base={base} x={1560} y={700} w={290} h={320} /></Sequence>
    <Sequence durationInFrames={F(23.40) - F(21.34)}><BRoll src="br_clean.mp4" base={base} label="MaidMe · home cleaning" labelAt={22.40} /></Sequence>
  </AbsoluteFill>
);

// 09 / 11 · roadmap — white card on soft gradient (ref 1), items pop as spoken
const ROAD: W[][] = [
  [{t: '1', at: 34.00}, {t: 'The', at: 34.00}, {t: 'exact', at: 34.12}, {t: 'offer', at: 34.48, c: G2}],
  [{t: '2', at: 35.78}, {t: 'What', at: 35.78}, {t: 'to', at: 36.00}, {t: 'charge', at: 36.32, c: G2}],
  [{t: '3', at: 37.08}, {t: 'Finding', at: 37.38}, {t: 'your', at: 37.58}, {t: 'first', at: 37.92, c: G2}, {t: 'clients', at: 38.14, c: G2}],
  [{t: '4', at: 39.85}, {t: 'Doing', at: 39.89}, {t: 'the', at: 39.97}, {t: 'work', at: 40.05, c: G2}],
  [{t: '5', at: 40.93}, {t: 'Turning', at: 40.93}, {t: 'results', at: 41.71}, {t: 'into', at: 42.17}, {t: 'a', at: 42.59}, {t: 'client', at: 42.81, c: G2}, {t: 'system', at: 42.91, c: G2}],
];
const Road: React.FC<{base: number; n: number; cardAt: number}> = ({base, n, cardAt}) => {
  const f = useT(base);
  return (
    <AbsoluteFill>
      <DarkBg base={base} />
      <Card base={base} at={cardAt} style={{left: 330, top: 150, width: 1160, height: 780, padding: '64px 86px'}}>
        <div style={{fontSize: 52, fontStyle: 'italic', fontWeight: 500, color: '#fff', marginBottom: 18}}><Words base={base} ws={[{t: 'In', at: 32.92}, {t: 'this', at: 33.06}, {t: 'video', at: 33.22}]} /></div>
        {ROAD.slice(0, n).map((ws, i) => (
          <div key={i} style={{display: 'flex', gap: 24, alignItems: 'baseline', marginTop: 30, fontSize: 48, fontWeight: 700, color: '#fff'}}>
            <span style={{fontSize: 30, color: G2, opacity: fade(f, ws[0].at, 4)}}>●</span>
            <span><Words ws={ws.slice(1)} base={base} /></span>
          </div>
        ))}
      </Card>
      <FaceCam base={base} x={1560} y={700} w={290} h={320} />
    </AbsoluteFill>
  );
};
const B09: React.FC<{base: number}> = ({base}) => <Road base={base} n={3} cardAt={32.65} />;
const B11: React.FC<{base: number}> = ({base}) => <Road base={base} n={5} cardAt={-1} />;

// 10 · LATER IN THIS VIDEO — blurred montage of Clay's real Section 4 screen recording
const B10: React.FC<{base: number}> = ({base}) => {
  const f = useT(base);
  const pill = fade(f, 38.66, 6);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{filter: 'blur(7px)', transform: 'scale(1.05)'}}>
        <OffthreadVideo src={staticFile('teaser.mp4')} muted style={{width: 1920, height: 1080}} />
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'rgba(0,0,0,.45)'}} />
      <div style={{position: 'absolute', left: '50%', bottom: 90, transform: `translateX(-50%) scale(${0.9 + 0.1 * pill})`, opacity: pill, background: G, color: '#fff', fontSize: 64, fontWeight: 700, padding: '16px 48px', borderRadius: 18, boxShadow: '0 16px 44px rgba(15,120,43,.45)', whiteSpace: 'nowrap'}}>LATER IN THIS VIDEO</div>
      <FaceCam base={base} x={1560} y={700} w={290} h={320} />
    </AbsoluteFill>
  );
};

// 13 · dark title card, words pop (ref 2)
// quest card (user's reference 'Trial edit / Reward / Deny–Accept'): glass card on black, shape-morphs from a pill,
// rows build per spoken phrase, 'Hard' tag lands on 'easy', cursor clicks Accept
const B13: React.FC<{base: number}> = ({base}) => {
  const f = useT(base);
  const m = interpolate(f, [F(47.70), F(47.70) + 8], [0, 1], {...clamp, easing: ease});         // pill → card
  const row = fade(f, 48.50, 6), tag = fade(f, 49.73, 5), btn = fade(f, 49.10, 6);
  const mv = interpolate(f, [F(49.35), F(49.85)], [0, 1], {...clamp, easing: ease});
  const click = interpolate(f, [F(49.90), F(49.90) + 3, F(49.90) + 9], [0, 1, 0], clamp);
  const acc = fade(f, 49.90, 3);
  const W = 420 + 520 * m, H = 90 + 560 * m;
  const cx = 960 + (1 - mv) * 260 + mv * 175, cy = 900 - mv * 130;
  return (
    <AbsoluteFill>
      <GlassBg base={base} />
      <div style={{position: 'absolute', left: 960 - W / 2, top: 540 - H / 2, width: W, height: H, ...glassStyle(46 - 10 * m, 'rgba(34,179,87,.12)'), overflow: 'hidden'}}>
        <div style={{opacity: Math.max(0, m * 1.4 - 0.4), padding: '34px 46px', color: '#fff'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 18}}>
            <div style={{width: 76, height: 76, borderRadius: 20, background: `linear-gradient(150deg,#22b357,${G})`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 38, fontWeight: 700, boxShadow: '0 0 30px rgba(34,179,87,.6)'}}>RH</div>
            <div style={{background: '#c8f06a', color: '#0b2a14', fontSize: 20, fontWeight: 700, padding: '4px 14px', borderRadius: 8, letterSpacing: 1}}>QUEST</div>
          </div>
          <div style={{fontSize: 64, fontWeight: 700, marginTop: 18}}><Words base={base} ws={[{t: 'Build', at: 48.19}, {t: 'your', at: 48.27}, {t: 'agency', at: 48.35}]} /></div>
          <div style={{fontFamily: 'S, serif', fontStyle: 'italic', fontWeight: 700, fontSize: 46, color: '#7fe39b', marginTop: 2}}><Words base={base} ws={[{t: "It's", at: 48.83}, {t: 'just', at: 49.09}, {t: 'not', at: 49.21}, {t: 'easy.', at: 49.73}]} /></div>
          <div style={{display: 'flex', alignItems: 'center', gap: 20, marginTop: 26, padding: '18px 22px', borderRadius: 22, background: 'rgba(255,255,255,.07)', border: '1px solid rgba(255,255,255,.14)', opacity: row, transform: `translateY(${(1 - row) * 12}px)`}}>
            <div style={{width: 56, height: 56, borderRadius: 14, background: 'rgba(34,179,87,.25)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 30}}>★</div>
            <div style={{flex: 1}}><div style={{fontSize: 30, fontWeight: 600}}>Reward</div><div style={{fontSize: 24, color: 'rgba(255,255,255,.72)'}}>Recurring clients from a simple service</div></div>
            <div style={{background: '#f5b942', color: '#2a1a00', fontSize: 22, fontWeight: 700, padding: '6px 16px', borderRadius: 8, opacity: tag, transform: `scale(${0.6 + 0.4 * tag})`}}>Hard</div>
          </div>
          <div style={{display: 'flex', gap: 22, marginTop: 30, opacity: btn}}>
            <div style={{flex: 1, textAlign: 'center', padding: '18px 0', borderRadius: 18, background: 'rgba(0,0,0,.45)', fontSize: 30, fontWeight: 600, color: 'rgba(255,255,255,.75)'}}>Deny</div>
            <div style={{flex: 1, textAlign: 'center', padding: '18px 0', borderRadius: 18, background: acc > 0 ? '#22b357' : '#1d8c43', boxShadow: `0 0 ${20 + 40 * acc}px rgba(34,179,87,${0.4 + 0.4 * acc})`, fontSize: 30, fontWeight: 700, color: '#fff'}}>{acc > 0.5 ? 'Accepted ✓' : 'Accept'}</div>
          </div>
        </div>
      </div>
      <div style={{position: 'absolute', left: cx - 40, top: cy - 40, width: 80, height: 80, borderRadius: 40, border: `3px solid ${G2}`, opacity: click, transform: `scale(${0.5 + click})`}} />
      <svg width={46} height={56} viewBox="0 0 23 28" style={{position: 'absolute', left: cx, top: cy, opacity: fade(f, 49.30, 4), transform: `scale(${1 - 0.15 * click})`, filter: 'drop-shadow(0 4px 8px rgba(0,0,0,.6))'}}>
        <path d="M1 1 L1 22 L7 17 L11 26 L15 24 L11 16 L19 16 Z" fill="#fff" stroke="#111" strokeWidth={1.5} strokeLinejoin="round" />
      </svg>
    </AbsoluteFill>
  );
};

const B14: React.FC<{base: number}> = ({base}) => {
  const f = useT(base);
  const o = fade(f, 51.49, 6) * interpolate(f, [F(53.29), F(53.59)], [1, 0], clamp);
  return (
    <AbsoluteFill>
      <Footage base={base} />
      <div style={{position: 'absolute', left: 110, bottom: 120, background: 'rgba(20,22,20,.92)', borderRadius: 20, padding: '24px 40px 24px 30px', boxShadow: '0 14px 40px rgba(0,0,0,.45)', display: 'flex', gap: 22, alignItems: 'center', opacity: o, transform: `translateY(${(1 - o) * 14}px)`}}>
        <div style={{width: 12, height: 84, background: G2, borderRadius: 6}} />
        <div><div style={{fontSize: 52, fontWeight: 700, lineHeight: 1.1, color: '#fff'}}>Clay Lawrence</div><div style={{fontSize: 30, color: '#aaa'}}>Founder, Review Harvest</div></div>
      </div>
    </AbsoluteFill>
  );
};

// 15 / 16 · Real Stripe dashboard (ref 1): slow push-in with depth of field; the real
// Gross volume figure counts up in place, then a green marker sweeps in behind it (ref 2).
const money = (v: number) => '$' + v.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2});
const Stripe: React.FC<{base: number; img: string; value: number; countAt: number; patch: [number, number, number, number]; chip: string; pill?: {t: string; at: number}; end: number}> = ({base, img, value, countAt, patch, chip, pill, end}) => {
  const f = useT(base);
  const [px, py, pw, ph] = patch;                     // number box in screenshot pixels
  const fx = px + 260, fy = py + 10;                  // focus point (a little right of the number)
  const S = interpolate(f, [base, F(end)], [1.28, 1.42], clamp);
  const CX = 150, CY = 140, CW = 1620, CH = 820;
  const sx = 600, sy = 470;                           // where the focus point sits on screen
  const n = interpolate(f, [F(countAt), F(countAt) + 30], [value * 0.82, value], {...clamp, easing: Easing.out(Easing.cubic)});
  const mark = interpolate(f, [F(countAt) + 32, F(countAt) + 40], [0, 1], {...clamp, easing: ease});
  const chipO = fade(f, base / FPS + 0.05, 6);
  const po = pill ? fade(f, pill.at, 6) : 0;
  const layer = (blur: boolean) => (
    <div style={{position: 'absolute', left: sx - fx * S, top: sy - fy * S, width: 2772 * S, height: 1150 * S, filter: blur ? 'blur(7px)' : undefined}}>
      <Img src={staticFile(img)} style={{width: '100%', height: '100%', display: 'block'}} />
      {/* live counter painted over the real figure; green marker sweeps in behind it */}
      <div style={{position: 'absolute', left: (px - 6) * S, top: (py - 6) * S, width: (pw + 10) * S, height: (ph + 12) * S, background: '#fff'}} />
      <div style={{position: 'absolute', left: (px - 6) * S, top: (py - 8) * S, display: 'inline-block', padding: `0 ${6 * S}px`, borderRadius: 8 * S, fontFamily: 'Inter, sans-serif', fontWeight: 600, fontSize: 47 * S, lineHeight: `${(ph + 16) * S}px`, letterSpacing: -0.6 * S, whiteSpace: 'nowrap', color: mark >= 1 ? '#fff' : '#3c4150', background: `linear-gradient(90deg, ${G} ${mark * 100}%, transparent ${mark * 100}%)`}}>{money(n)}</div>
    </div>
  );
  return (
    <AbsoluteFill>
      <DarkBg base={base} />
      {/* the dashboard sits in a rounded window on the dark background */}
      <div style={{position: 'absolute', left: CX, top: CY, width: CW, height: CH, borderRadius: 28, overflow: 'hidden', background: '#fff', boxShadow: '0 30px 90px rgba(0,0,0,.65)', border: '1px solid rgba(255,255,255,.12)'}}>
        {layer(true)}
        <AbsoluteFill style={{WebkitMaskImage: `radial-gradient(ellipse 55% 52% at ${sx}px ${sy}px, black 58%, transparent 100%)`, maskImage: `radial-gradient(ellipse 55% 52% at ${sx}px ${sy}px, black 58%, transparent 100%)`}}>
          {layer(false)}
        </AbsoluteFill>
        <AbsoluteFill style={{background: `radial-gradient(ellipse 70% 68% at ${sx}px ${sy}px, transparent 62%, rgba(255,255,255,.8) 100%)`}} />
      </div>
      <div style={{position: 'absolute', left: CX, top: CY - 74, opacity: chipO, background: G, color: '#fff', borderRadius: 14, padding: '10px 24px', fontSize: 32, fontWeight: 600}}>{chip}</div>
      {pill && <div style={{position: 'absolute', left: CX + 420, top: CY + 640, opacity: po, transform: `scale(${0.9 + 0.1 * po})`, background: 'rgba(20,22,20,.95)', color: G2, border: `4px solid ${G2}`, fontSize: 50, fontWeight: 700, padding: '14px 38px', borderRadius: 999, boxShadow: '0 14px 40px rgba(0,0,0,.45)'}}>{pill.t}</div>}
      {pill && (() => {
        const q = interpolate(f, [F(pill.at) + 8, F(pill.at) + 18], [0, 1], {...clamp, easing: ease});
        const x = CX + 400, y = CY + 625;   // hand-drawn loop around the pill
        const d = `M ${x + 20} ${y + 5} C ${x + 200} ${y - 45}, ${x + 560} ${y - 40}, ${x + 615} ${y + 45} C ${x + 660} ${y + 130}, ${x + 240} ${y + 150}, ${x + 20} ${y + 115} C ${x - 80} ${y + 95}, ${x - 50} ${y + 5}, ${x + 130} ${y - 18}`;
        return <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}><path d={d} fill="none" stroke={G2} strokeWidth={7} strokeLinecap="round" pathLength={1} strokeDasharray={`${q} 1`} style={{filter: 'drop-shadow(0 0 8px rgba(34,179,87,.8))'}} /></svg>;
      })()}
      <div style={{position: 'absolute', left: CX, top: CY + CH + 18, fontSize: 22, color: '#a0a0a0', fontWeight: 500}}>Results not typical or guaranteed.</div>
    </AbsoluteFill>
  );
};
const B15: React.FC<{base: number}> = ({base}) => <Stripe base={base} img="stripe_aug.png" value={60498.87} countAt={54.65} patch={[66, 860, 250, 44]} chip="Last month · Stripe, August 2026" end={59.31} />;
const B16: React.FC<{base: number}> = ({base}) => <Stripe base={base} img="stripe_oct.png" value={40184.90} countAt={59.59} patch={[66, 870, 246, 44]} chip="This month · Oct 1 – 13" pill={{t: 'On pace for $75K+', at: 62.97}} end={64.43} />;


// ---- captions on talking-head shots (key phrases, green accent) ---------------
const LG = '#7fe39b';
const shadow = '0 4px 18px rgba(0,0,0,.55), 0 1px 3px rgba(0,0,0,.5)';
const Caption: React.FC<{ws: W[]; base: number}> = ({ws, base}) => (
  <div style={{position: 'absolute', left: 0, right: 0, bottom: 95, textAlign: 'center', color: '#fff', fontSize: 62, fontWeight: 700, textShadow: shadow}}>
    <Words ws={ws} base={base} />
  </div>
);
// ---- big word behind the speaker (new reel references): footage, word, cut-out speaker, lead-in on top ----
const Behind: React.FC<{base: number; cut: string; scale?: number; word: string; wordAt: number; size: number; top: number; gap?: number; lead: W[]; leadTop?: number; pill?: {t: string; at: number; x: number; y: number}; brackets?: boolean | number}> = ({base, cut, scale = 1, word, wordAt, size, top, gap = 330, lead, leadTop = 40, pill, brackets}) => {
  const f = useT(base);
  const po = pill ? fade(f, pill.at, 6) : 0;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{transform: `scale(${scale})`, transformOrigin: '950px 120px'}}>
        <OffthreadVideo src={staticFile('base.mp4')} startFrom={base} muted style={{width: 1920, height: 1080}} />
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,.35), transparent 55%)'}} />
        {/* word split around the speaker's head so every letter stays readable */}
        {[word.slice(0, Math.ceil(word.length / 2)), word.slice(Math.ceil(word.length / 2))].map((part, i) => (
          <div key={i} style={{position: 'absolute', top, ...(i === 0 ? {right: 1920 - (950 - gap / 2), textAlign: 'right'} : {left: 950 + gap / 2, textAlign: 'left'}),
            fontFamily: 'A, sans-serif', fontSize: size, lineHeight: 1, letterSpacing: 6, whiteSpace: 'nowrap', filter: 'drop-shadow(0 10px 30px rgba(0,0,0,.45))'}}>
            {part.split('').map((ch, j) => {
              // per-letter stretch-rise: 1.5 f stagger, ~3 f per glyph, from the baseline (study §2.1); ghost-to-solid on the first frame
              const k = (i === 0 ? 0 : Math.ceil(word.length / 2)) + j;
              const t0 = F(wordAt) + k * 1.5;
              const q = interpolate(f, [t0, t0 + 3], [0, 1], {...clamp, easing: ease});
              return <span key={j} style={{display: 'inline-block', transformOrigin: '50% 100%', transform: `scaleY(${0.05 + 0.95 * q})`, opacity: q > 0 ? 0.4 + 0.6 * q : 0,
                backgroundImage: 'linear-gradient(180deg,#ffffff 35%,#7fe39b 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'}}>{ch}</span>;
            })}
          </div>
        ))}
        {[[0, 1], [1, 1], [1, 0], [2, 1], [2, 2], [3, 2]].map(([cx, cy], n) => {
          // green pixel cascade: blocks pop 1 f apart just before the hero, then dissolve (study: V05 'DENIED', 6 f)
          const t0 = F(wordAt) - 5 + n;
          const v = interpolate(f, [t0, t0 + 2, t0 + 7, t0 + 10], [0, 1, 1, 0], clamp);
          const bx = 950 - gap / 2 - size * 1.05 + cx * 46, by = top + size * 0.72 + cy * 46;
          return <div key={n} style={{position: 'absolute', left: bx, top: by, width: 42, height: 42, background: G2, opacity: v * 0.9, transform: `scale(${v})`, boxShadow: '0 0 18px rgba(34,179,87,.8)'}} />;
        })}
        <OffthreadVideo src={staticFile(cut)} transparent muted style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080}} />
        {brackets && (() => {
          // viewfinder corners around the face (study: V05 "HELP"), drawn on in 3 f just before the hero lands
          const b = interpolate(f, [F(wordAt) - 6, F(wordAt) - 3], [0, 1], {...clamp, easing: ease});
          const dx = typeof brackets === 'number' ? brackets : 0;
          const [x0, y0, x1, y1, L] = [770 + dx, 150, 1140 + dx, 560, 50 * b];
          const st = {position: 'absolute' as const, width: L, height: L, borderColor: '#ffffff', borderStyle: 'solid', opacity: b * 0.9};
          return <>
            <div style={{...st, left: x0, top: y0, borderWidth: '5px 0 0 5px'}} />
            <div style={{...st, left: x1 - L, top: y0, borderWidth: '5px 5px 0 0'}} />
            <div style={{...st, left: x0, top: y1 - L, borderWidth: '0 0 5px 5px'}} />
            <div style={{...st, left: x1 - L, top: y1 - L, borderWidth: '0 5px 5px 0'}} />
          </>;
        })()}
      </AbsoluteFill>
      <div style={{position: 'absolute', left: 0, right: 0, top: leadTop, textAlign: 'center', color: '#fff', fontSize: 46, fontWeight: 600, textShadow: shadow}}><Words ws={lead} base={base} /></div>
      {pill && (() => {
        const w = interpolate(f, [F(pill.at), F(pill.at) + 6], [0, 100], {...clamp, easing: ease});
        const n = Math.round(interpolate(f, [F(pill.at) + 2, F(pill.at) + 10], [0, pill.t.length], clamp));
        return <div style={{position: 'absolute', left: pill.x, top: pill.y, background: G, color: '#fff', fontSize: 44, fontWeight: 700, padding: '10px 30px', borderRadius: 14, boxShadow: '0 12px 34px rgba(0,0,0,.4)', clipPath: `inset(0 ${100 - w}% 0 0 round 14px)`, opacity: po > 0 ? 1 : 0, whiteSpace: 'nowrap'}}>
          <span style={{visibility: 'hidden'}}>{pill.t}</span><span style={{position: 'absolute', left: 30, top: 10}}>{pill.t.slice(0, n)}</span>
        </div>;
      })()}
    </AbsoluteFill>
  );
};
const B01: React.FC<{base: number}> = ({base}) => (
  <Behind base={base} cut="cut_b01.webm" word="ZERO" wordAt={2.42} size={430} top={110} gap={330}
    lead={[{t: 'If', at: 0.0}, {t: 'I', at: 0.24}, {t: 'started', at: 0.38}, {t: 'an', at: 0.70}, {t: 'AI', at: 0.92}, {t: 'marketing', at: 1.18}, {t: 'agency', at: 1.46}, {t: 'from', at: 2.04}]}
    pill={{t: 'IN 2026', at: 3.14, x: 1200, y: 560}} />
);
const B05: React.FC<{base: number}> = ({base}) => (
  <Behind base={base} cut="cut_b05.webm" word="FASTER" wordAt={14.50} size={360} top={115} gap={340} brackets={-100}
    lead={[{t: 'AI', at: 13.32}, {t: 'helps', at: 13.48}, {t: 'you', at: 13.72}, {t: 'do', at: 14.06}, {t: 'the', at: 14.18}, {t: 'work', at: 14.30}]} />
);
const B12: React.FC<{base: number}> = ({base}) => (
  <Behind base={base} cut="cut_b12.webm" scale={1.12} word="TIMELINE" wordAt={46.93} size={300} top={120} gap={420} brackets
    lead={[{t: "I'll", at: 45.77}, {t: 'be', at: 46.07}, {t: 'honest', at: 46.17}, {t: 'about', at: 46.51}, {t: 'the', at: 46.77}]} />
);
// mixed type caption (bold sans + italic serif accent), from reel 2
// brand panel behind the speaker (reel 2 'Money can buy / Happiness'): green band + glowing dial behind the head, speaker cut out in front,
// small setup line + big italic serif hero on the band, both sliding in from the left inside a mask
const B03: React.FC<{base: number}> = ({base}) => {
  const f = useT(base);
  const band = interpolate(f, [F(9.40), F(9.40) + 8], [0, 1], {...clamp, easing: ease});
  const dial = fade(f, 9.45, 8);
  const spin = (f - base) * 0.25;
  const slide = (at: number) => { const q = interpolate(f, [F(at), F(at) + 7], [0, 1], {...clamp, easing: ease}); return {opacity: q, transform: `translateX(${(1 - q) * -60}px)`}; };
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{transform: 'scale(1.12)', transformOrigin: '950px 120px'}}>
        <OffthreadVideo src={staticFile('base.mp4')} startFrom={base} muted style={{width: 1920, height: 1080}} />
        {/* green band, wipes in from the left */}
        <div style={{position: 'absolute', left: -40, top: 270, width: 1360, height: 420, borderRadius: '0 36px 36px 0', clipPath: `inset(0 ${100 - 100 * band}% 0 0)`,
          background: 'linear-gradient(100deg, #062d14 0%, #0b5a22 55%, #0F782B 100%)', boxShadow: '0 30px 80px rgba(0,0,0,.45)'}}>
          <div style={{position: 'absolute', inset: 0, borderRadius: 'inherit', backgroundImage: 'linear-gradient(rgba(255,255,255,.06) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.06) 1px, transparent 1px)', backgroundSize: '34px 34px'}} />
        </div>
        {/* glowing dial behind the head */}
        <svg width={1920} height={1080} style={{position: 'absolute', opacity: dial}}>
          <defs><radialGradient id="dialg"><stop offset="0" stopColor="#7fe39b" stopOpacity=".55" /><stop offset="1" stopColor="#22b357" stopOpacity="0" /></radialGradient></defs>
          <circle cx={1000} cy={470} r={300} fill="url(#dialg)" />
          <g transform={`rotate(${spin} 1000 470)`} style={{filter: 'drop-shadow(0 0 10px rgba(127,227,155,.9))'}}>
            <circle cx={1000} cy={470} r={235} fill="none" stroke="#7fe39b" strokeWidth={6} opacity={0.9} />
            <circle cx={1000} cy={470} r={200} fill="none" stroke="#7fe39b" strokeWidth={2} strokeDasharray="4 10" opacity={0.8} />
            {Array.from({length: 48}).map((_, i) => {
              const a = (i / 48) * 2 * Math.PI, r1 = 240, r2 = i % 4 === 0 ? 276 : 260;
              return <line key={i} x1={1000 + r1 * Math.cos(a)} y1={470 + r1 * Math.sin(a)} x2={1000 + r2 * Math.cos(a)} y2={470 + r2 * Math.sin(a)} stroke="#7fe39b" strokeWidth={i % 4 === 0 ? 5 : 3} />;
            })}
          </g>
        </svg>
        <OffthreadVideo src={staticFile('cut_b03.webm')} transparent muted style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080}} />
      </AbsoluteFill>
      {/* text on the band, in front so it stays readable */}
      <div style={{position: 'absolute', left: 70, top: 300, color: '#fff', textShadow: '0 3px 14px rgba(0,0,0,.45)'}}>
        <div style={{fontSize: 56, fontWeight: 500, ...slide(9.44)}}>something they</div>
        <div style={{fontFamily: 'S, serif', fontStyle: 'italic', fontWeight: 700, fontSize: 118, lineHeight: 1.0, marginTop: 4}}>
          <span style={{display: 'inline-block', ...slide(9.90)}}>already</span><br />
          <span style={{display: 'inline-block', color: '#c9f5d6', ...slide(10.24)}}>pay for</span>
        </div>
      </div>
      <Sequence durationInFrames={F(9.40) - F(7.92)}><BRoll src="br_local.mp4" base={base} label="local business owners" labelAt={8.62} /></Sequence>
    </AbsoluteFill>
  );
};
// intro badge: speaker in a glowing ring with orbiting chips (reel 5), on the black theme
const IntroBadge: React.FC<{base: number}> = ({base}) => {
  const f = useT(base);
  const ring = interpolate(f, [base, base + 14], [0, 1], {...clamp, easing: ease});
  const spin = (f - base) * 0.4;
  const D = 470, cx = 960, cy = 430;
  const s = D / 520, fx = 950, fy = 420;
  const chip = (t: string, at: number, x: number, y: number) => {
    const o = fade(f, at, 6);
    const drift = Math.sin((f - base) / 40 + x) * 6;
    return <div style={{position: 'absolute', left: x, top: y + drift, opacity: o, transform: `scale(${0.9 + 0.1 * o})`, background: 'rgba(30,32,30,.94)', border: `2px solid ${G2}`, color: '#fff', fontSize: 30, fontWeight: 600, padding: '12px 24px', borderRadius: 999, boxShadow: '0 12px 34px rgba(0,0,0,.5)', whiteSpace: 'nowrap'}}>{t}</div>;
  };
  return (
    <AbsoluteFill>
      <DarkBg base={base} />
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <circle cx={cx} cy={cy} r={D / 2 + 26} fill="none" stroke={G2} strokeWidth={6} strokeDasharray={`${Math.PI * (D + 52) * ring} 9999`} transform={`rotate(-90 ${cx} ${cy})`} style={{filter: 'drop-shadow(0 0 14px rgba(34,179,87,.8))'}} />
        <circle cx={cx} cy={cy} r={D / 2 + 60} fill="none" stroke="rgba(255,255,255,.25)" strokeWidth={2} strokeDasharray="6 14" transform={`rotate(${spin} ${cx} ${cy})`} />
      </svg>
      <div style={{position: 'absolute', left: cx - D / 2, top: cy - D / 2, width: D, height: D, borderRadius: '50%', overflow: 'hidden', border: '6px solid #fff', boxShadow: '0 24px 70px rgba(0,0,0,.6)'}}>
        <div style={{position: 'absolute', left: D / 2 - 6 - fx * s, top: D / 2 - 6 - fy * s, width: 1920 * s, height: 1080 * s}}>
          <OffthreadVideo src={staticFile('base.mp4')} startFrom={base} muted style={{width: '100%', height: '100%'}} />
        </div>
      </div>
      {chip('Founder · Review Harvest', 51.75, 300, 300)}
      {chip('Reviews · Websites · Google Profiles', 52.10, 1250, 560)}
      <div style={{position: 'absolute', left: 0, right: 0, top: cy + D / 2 + 60, textAlign: 'center', color: '#fff', fontSize: 72, fontWeight: 700}}>
        <Words base={base} ws={[{t: 'Clay', at: 51.45}, {t: 'Lawrence', at: 51.60}]} />
      </div>
    </AbsoluteFill>
  );
};

// [start, end, component] on the edited timeline
const BEATS: [number, number, React.FC<{base: number}>][] = [
  [0.00, 4.34, B01], [4.34, 7.92, B02], [7.92, 11.02, B03], [11.02, 13.00, B04],
  [13.00, 15.06, B05], [15.06, 18.90, B06], [18.90, 21.34, B07], [21.34, 32.63, B08],
  [32.63, 38.60, B09], [38.60, 39.83, B10], [39.83, 44.85, B11], [44.85, 47.69, B12],
  [47.69, 50.20, B13], [50.20, 53.61, IntroBadge], [53.61, 59.31, B15], [59.31, 64.43, B16],
];

const DefocusIn: React.FC<{children: React.ReactNode}> = ({children}) => {
  const fr = useCurrentFrame();
  const q = interpolate(fr, [0, 5], [0, 1], {...clamp, easing: ease});
  return <AbsoluteFill style={{filter: q < 1 ? `blur(${12 * (1 - q)}px)` : undefined, transform: `scale(${1.06 - 0.06 * q})`}}>{children}</AbsoluteFill>;
};
const GFX = new Set<React.FC<{base: number}>>([B02, B04, B06, B08, B09, B10, B11, B13, B15, B16, IntroBadge]);

export const Edit: React.FC = () => {
  const {durationInFrames} = useVideoConfig();
  return (
    <AbsoluteFill style={{fontFamily: 'P, sans-serif', background: '#000'}}>
      <style>{fontCss}</style>
      <GlassDefs />
      {BEATS.map(([s, e, C], i) => {
        const from = F(s);
        const to = i === BEATS.length - 1 ? durationInFrames : F(e);
        return <Sequence key={i} from={from} durationInFrames={to - from}>{GFX.has(C) ? <DefocusIn><C base={from} /></DefocusIn> : <C base={from} />}</Sequence>;
      })}
    </AbsoluteFill>
  );
};
