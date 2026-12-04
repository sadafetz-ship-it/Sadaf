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
const G = '#1EED98';        // 'Fresh Green' palette (user's reference): mint
const LIME = '#B5FF02';     // lime
const PALE = '#D3FF6B';     // pale lime
const INKD = '#0b1600';     // dark text on lime/mint fills
const FRESH = (deg = 90) => `linear-gradient(${deg}deg, #B5FF02 0%, #D3FF6B 50%, #1EED98 100%)`;   // blend of the three palette colours
const G2 = '#B5FF02';       // lime — main accent on black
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
@font-face{font-family:M;src:url(${staticFile('fonts/permanent-marker-latin-400-normal.woff2')})}
@font-face{font-family:S;src:url(${staticFile('fonts/playfair-display-latin-700-italic.woff2')});font-weight:700;font-style:italic}
`;

// Absolute-timeline frame inside a Sequence
const useT = (base: number) => useCurrentFrame() + base;
const fade = (f: number, at: number, len = 6) => interpolate(f, [F(at), F(at) + len], [0, 1], {...clamp, easing: ease});

// ---- word pop (fade + small rise), as in both references --------------------
type W = {t: string; at: number; c?: string; b?: boolean};
const Word: React.FC<{w: W; base: number}> = ({w, base}) => {
  const p = fade(useT(base), w.at, 5);
  return <span style={{display: 'inline-block', opacity: p, transform: `translateY(${(1 - p) * 12}px)`, color: w.c, whiteSpace: 'pre', ...(w.b ? {fontWeight: 800, color: w.c ?? '#ffffff'} : {})}}>{w.t}</span>;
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
      <AbsoluteFill style={{background: `radial-gradient(circle at ${12 + d / 20}% ${85 - d / 30}%, rgba(181,255,2,.45), transparent 38%)`, filter: 'blur(30px)'}} />
      <AbsoluteFill style={{background: `radial-gradient(circle at ${88 - d / 25}% ${14 + d / 30}%, rgba(30,237,152,.30), transparent 36%)`, filter: 'blur(30px)'}} />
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
      <AbsoluteFill style={{background: `radial-gradient(circle at ${12 + Math.sin(f / 90) * 2}% ${86 - Math.sin(f / 90) * 1.5}%, rgba(181,255,2,.16), transparent 34%)`, filter: 'blur(40px)'}} />
      <AbsoluteFill style={{background: `radial-gradient(circle at ${88 - Math.sin(f / 90) * 1.6}% ${14 + Math.sin(f / 90) * 1.3}%, rgba(181,255,2,.11), transparent 32%)`, filter: 'blur(40px)'}} />
      <AbsoluteFill style={{background: 'radial-gradient(circle at 92% 90%, rgba(211,255,107,.06), transparent 26%)', filter: 'blur(40px)'}} />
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
      {glass && <Rim r={40} />}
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
const glassStyle = (r: number, _tint?: string): React.CSSProperties => ({
  // matches the user's 'Trial-edit glass v4' reference in Clay's green: thick glowing accent rim, spotlight glow from the
  // top centre, dark see-through tint with light frosting
  borderRadius: r,
  background: 'radial-gradient(ellipse 55% 42% at 50% 0%, rgba(211,255,107,.30), transparent 72%), linear-gradient(180deg, rgba(36,44,18,.60) 0%, rgba(16,20,8,.72) 100%)',
  backdropFilter: 'blur(10px) saturate(120%)',
  WebkitBackdropFilter: 'blur(10px) saturate(120%)',
  border: '1.5px solid rgba(181,255,2,.18)',          // faint full outline; the bright edge is drawn only at hot spots by <Rim>
  boxShadow: ['inset 0 0 18px rgba(181,255,2,.10)', '0 30px 80px rgba(0,0,0,.55)'].join(','),
});
// Bright rim only at a couple of hot spots (top-left and bottom-right), fading out along the edges; a blurred copy gives
// the glow in the same places only
const RIM_GRAD = 'conic-gradient(from 225deg, #B5FF02 0deg, rgba(181,255,2,0) 55deg, rgba(181,255,2,0) 150deg, #D3FF6B 180deg, rgba(181,255,2,0) 215deg, rgba(181,255,2,0) 320deg, #B5FF02 360deg)';
const Rim: React.FC<{r: number; w?: number}> = ({r, w = 3}) => {
  const ring: React.CSSProperties = {position: 'absolute', inset: -1.5, borderRadius: r, padding: w, background: RIM_GRAD,
    WebkitMask: 'linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0)', WebkitMaskComposite: 'xor', maskComposite: 'exclude', pointerEvents: 'none'};
  return <>
    <div style={{...ring, filter: 'blur(9px)', opacity: 0.9, padding: w + 3}} />
    <div style={ring} />
  </>;
};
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
        <path d={`M -100 ${300 - d} C 600 ${520 - d}, 1300 ${120 + d}, 2050 ${360 - d}`} stroke="#D3FF6B" strokeWidth={6} fill="none" filter="url(#gl2)" opacity={0.7} />
        <path d={`M 300 1150 C 700 ${700 + d}, 1200 ${900 - d}, 1650 -50`} stroke={G2} strokeWidth={9} fill="none" filter="url(#gl2)" opacity={0.6} />
      </svg>
      <AbsoluteFill style={{background: `radial-gradient(circle at ${30 + d / 10}% 45%, rgba(181,255,2,.30), transparent 22%), radial-gradient(circle at ${72 - d / 10}% 62%, rgba(211,255,107,.22), transparent 20%)`}} />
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
  return <span>{text.slice(0, n)}<span style={{display: 'inline-block', width: 4, height: '1em', marginLeft: 3, verticalAlign: '-0.12em', background: G2, boxShadow: '0 0 12px rgba(181,255,2,.95)', opacity: f >= F(at) ? blink : 0}} /></span>;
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


// ======== glow + pixel kit (user's 'CLIENTS / 2026 / WELL' reference) ========
// Soft glowing pixels: blurred squares in small tetris stacks that twinkle and drift for the whole shot
type Cluster = [number, number, number];   // x, y, shape (0 = vertical 3, 1 = L, 2 = pair, 3 = single)
const SHAPES: [number, number][][] = [[[0, 0], [0, 1], [0, 2]], [[0, 0], [0, 1], [1, 1]], [[0, 0], [1, 0]], [[0, 0]]];
const SoftPixels: React.FC<{base: number; at: number; clusters: Cluster[]; size?: number; until?: number}> = ({base, at, clusters, size = 26, until}) => {
  const f = useT(base);
  const out = until !== undefined ? interpolate(f, [F(until) - 6, F(until)], [1, 0], clamp) : 1;
  return <>{clusters.map(([x, y, k], ci) => SHAPES[k].map(([dx, dy], si) => {
    const t0 = F(at) + ci * 2 + si;                                    // cascade in, 1–2 f apart
    const inn = interpolate(f, [t0, t0 + 3], [0, 1], clamp);
    const tw = 0.45 + 0.55 * Math.abs(Math.sin((f + ci * 11 + si * 5) / 7));   // twinkle
    const drift = Math.sin((f + ci * 17) / 40) * 6;
    const c = (ci + si) % 3 === 0 ? '#D3FF6B' : (ci + si) % 3 === 1 ? '#B5FF02' : '#1EED98';
    return <div key={ci + '-' + si} style={{position: 'absolute', left: x + dx * (size + 3), top: y + dy * (size + 3) + drift, width: size, height: size, background: c,
      opacity: inn * tw * out * 0.85, filter: 'blur(2.2px)', boxShadow: `0 0 18px ${c}`, transform: `scale(${0.6 + 0.4 * inn})`}} />;
  }))}</>;
};
// Light arc: a thin glowing stroke sweeps along an elliptical arc (head bright, tail fading), then trims off
const LightArc: React.FC<{base: number; at: number; cx: number; cy: number; rx: number; ry: number; from?: number; to?: number; dur?: number}> = ({base, at, cx, cy, rx, ry, from = 200, to = 340, dur = 0.7}) => {
  const f = useT(base);
  const t = (f - F(at)) / (dur * FPS);
  if (t < 0 || t > 1.2) return null;
  const head = Math.min(1, t * 1.25), tail = Math.max(0, t * 1.25 - 0.45);
  const pt = (u: number) => { const a = ((from + (to - from) * u) * Math.PI) / 180; return [cx + rx * Math.cos(a), cy + ry * Math.sin(a)]; };
  const pts = Array.from({length: 40}, (_, i) => pt(tail + (head - tail) * (i / 39)));
  const d = 'M ' + pts.map((q) => q.join(' ')).join(' L ');
  const [hx, hy] = pt(head);
  return <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
    <defs><linearGradient id={`arc${at}`} gradientUnits="userSpaceOnUse" x1={pts[0][0]} y1={pts[0][1]} x2={hx} y2={hy}><stop offset="0" stopColor="#1EED98" stopOpacity="0" /><stop offset=".6" stopColor="#B5FF02" stopOpacity=".8" /><stop offset="1" stopColor="#F4FFD6" /></linearGradient></defs>
    <path d={d} fill="none" stroke={`url(#arc${at})`} strokeWidth={6} strokeLinecap="round" style={{filter: 'drop-shadow(0 0 8px #B5FF02) drop-shadow(0 0 20px rgba(181,255,2,.7))'}} />
    <circle cx={hx} cy={hy} r={7} fill="#F4FFD6" style={{filter: 'drop-shadow(0 0 12px #B5FF02)'}} opacity={t < 1 ? 1 : 0} />
  </svg>;
};
// Light flare: a bright soft bloom that streaks across into a target
const Flare: React.FC<{base: number; at: number; x0: number; x1: number; y: number}> = ({base, at, x0, x1, y}) => {
  const f = useT(base);
  const t = interpolate(f, [F(at), F(at) + 7], [0, 1], {...clamp, easing: ease});
  const o = interpolate(f, [F(at), F(at) + 2, F(at) + 7, F(at) + 11], [0, 1, 0.9, 0], clamp);
  return <div style={{position: 'absolute', left: x0 + (x1 - x0) * t - 60, top: y - 45, width: 120, height: 90, borderRadius: 18, background: 'radial-gradient(circle, #ffffff 0%, #F4FFD6 30%, rgba(181,255,2,.6) 55%, transparent 75%)', filter: 'blur(4px)', opacity: o, mixBlendMode: 'screen'}} />;
};
// Neon glow stack for big text (white-hot edge, tight lime glow, wide bloom, mint halo)
const NEON = (h: number) => `blur(${(1 - h) * 18}px) drop-shadow(0 0 2px rgba(255,255,255,.75)) drop-shadow(0 0 10px rgba(181,255,2,.95)) drop-shadow(0 0 34px rgba(181,255,2,.65)) drop-shadow(0 0 80px rgba(30,237,152,.45))`;
const HALO = '0 0 0 1px rgba(255,255,255,.35) inset, 0 2px 0 rgba(255,255,255,.7) inset, 0 0 22px rgba(181,255,2,.85), 0 0 60px rgba(181,255,2,.45), 0 12px 34px rgba(0,0,0,.45)';


// ======== reference kit, part 2 (user's 'CLIENTS / 2026 / WELL' reference) ========
// Pixel-assembled neon number (like '2026'): revealed column by column with glowing blocks riding the edge; small label beside
const PixelNumber: React.FC<{base: number; at: number; text: string; label: string; x: number; y: number; size: number}> = ({base, at, text, label, x, y, size}) => {
  const f = useT(base);
  const W_ = text.length * size * 0.62, H_ = size * 1.05, B = Math.round(size / 6);
  const cols = Math.ceil(W_ / B);
  const rev = Math.floor(interpolate(f, [F(at), F(at) + 10], [0, cols], clamp));   // columns revealed (stepped)
  const lab = fade(f, at - 0.05, 5);
  const blocks = [];
  for (let c = Math.max(0, rev - 2); c < Math.min(cols, rev + 2); c++) for (let r = 0; r < Math.ceil(H_ / B); r++) {
    if (((c * 7 + r * 3 + f) % 5) > 1) continue;                     // sparse, flickering
    const col = (c + r) % 3 === 0 ? '#F4FFD6' : (c + r) % 3 === 1 ? '#B5FF02' : '#1EED98';
    blocks.push(<div key={c + '-' + r} style={{position: 'absolute', left: c * B, top: r * B, width: B - 2, height: B - 2, background: col, opacity: rev >= cols ? 0 : 0.85, filter: 'blur(1.2px)', boxShadow: `0 0 12px ${col}`}} />);
  }
  return <div style={{position: 'absolute', left: x, top: y}}>
    <div style={{position: 'absolute', left: -size * 0.42, top: H_ * 0.52, fontSize: size * 0.26, fontWeight: 800, color: '#F4FFD6', opacity: lab, filter: 'drop-shadow(0 0 8px rgba(181,255,2,.9))'}}>{label}</div>
    <div style={{position: 'relative', width: W_, height: H_, fontSize: size, fontWeight: 700, lineHeight: 1.05, letterSpacing: -2, whiteSpace: 'nowrap',
      color: 'transparent', backgroundImage: 'linear-gradient(180deg,#F6FFE2 0%, #D3FF6B 35%, #B5FF02 65%, #1EED98 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text',
      clipPath: `inset(-40px ${100 - (rev / cols) * 100}% -40px -40px)`, filter: NEON(1)}}>{text}</div>
    <div style={{position: 'absolute', left: 0, top: 0}}>{blocks}</div>
  </div>;
};
// Fanned thumbnail cards behind the speaker, each with a light glint sweeping across (reference frames 70–97)
const FanCards: React.FC<{base: number; at: number; cards: {src: string; x: number; y: number; r: number; blur?: boolean}[]}> = ({base, at, cards}) => {
  const f = useT(base);
  return <>{cards.map((c, i) => {
    const t0 = F(at) + i * 3;
    const q = interpolate(f, [t0, t0 + 7], [0, 1], {...clamp, easing: Easing.out(Easing.back(1.3))});
    const glint = interpolate(f, [t0 + 6, t0 + 20], [-60, 160], clamp);
    return <div key={i} style={{position: 'absolute', left: c.x, top: c.y, width: 210, height: 280, borderRadius: 24, overflow: 'hidden', opacity: Math.min(1, q * 1.5),
      transform: `translateY(${(1 - q) * 60}px) rotate(${c.r * q}deg) scale(${0.85 + 0.15 * q})`, boxShadow: '0 20px 50px rgba(0,0,0,.55), 0 0 0 2px rgba(211,255,107,.35)', background: '#111'}}>
      <Img src={staticFile(c.src)} style={{width: '100%', height: '100%', objectFit: 'cover', filter: c.blur ? 'blur(3px)' : undefined}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0) 50%, rgba(0,0,0,.45))'}} />
      <AbsoluteFill style={{background: `linear-gradient(115deg, transparent ${glint - 18}%, rgba(255,255,255,.55) ${glint}%, transparent ${glint + 18}%)`, mixBlendMode: 'screen'}} />
    </div>;
  })}</>;
};
// Glowing brush-script capsule (reference 'as a Video Editors' / 'Editors')
const BrushPill: React.FC<{base: number; at: number; text: string; x: number; y: number; size?: number}> = ({base, at, text, x, y, size = 64}) => {
  const f = useT(base);
  const q = interpolate(f, [F(at), F(at) + 7], [0, 1], {...clamp, easing: ease});
  return <div style={{position: 'absolute', left: x, top: y, transform: `scale(${1.1 - 0.1 * q})`, transformOrigin: '0 50%', opacity: q, filter: `blur(${(1 - q) * 10}px)`}}>
    <div style={{display: 'inline-block', padding: `${size * 0.1}px ${size * 0.45}px ${size * 0.16}px`, borderRadius: 999, background: 'linear-gradient(180deg, #F4FFD6 0%, #D3FF6B 55%, #B5FF02 100%)', boxShadow: HALO,
      fontFamily: 'M, cursive', fontSize: size, lineHeight: 1.1, color: '#0b1600', whiteSpace: 'nowrap', textTransform: 'none'}}>{text}</div>
  </div>;
};
// Short zoom-blur on talking-head cuts (reference frames 66/136/166), kept to 4 frames
const ZoomIn: React.FC<{children: React.ReactNode}> = ({children}) => {
  const fr = useCurrentFrame();
  const q = interpolate(fr, [0, 4], [0, 1], {...clamp, easing: ease});
  return <AbsoluteFill style={{filter: q < 1 ? `blur(${8 * (1 - q)}px)` : undefined, transform: `scale(${1.05 - 0.05 * q})`}}>{children}</AbsoluteFill>;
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
    <div style={{position: 'absolute', left: x, top: 330, width: 620, height: 420, opacity: o * dim, transform: `translateY(${(1 - o) * 20}px) scale(${0.96 + 0.04 * o})`, background: '#fff', borderRadius: 22, overflow: 'hidden', boxShadow: '0 30px 70px rgba(0,0,0,.6)'}}>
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
      <Card base={base} at={4.36} dark style={{left: 560, top: 120, width: 800, height: 130, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <div style={{fontSize: 56, fontWeight: 600, color: '#fff'}}><Words base={base} ws={[...pop("What I wouldn't", 4.46), ...pop('start with', 4.76, G2)]} /></div>
      </Card>
      <Window x={290} title="AI Tool" at={5.72} dimAt={7.28} base={base}>
        <div style={{display: 'flex', flexDirection: 'column', gap: 18, fontSize: 26}}>
          <div style={{alignSelf: 'flex-end', background: G, color: INKD, borderRadius: 18, padding: '14px 20px'}}>Write 5 review replies for my client</div>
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
      <div style={{position: 'absolute', left: 240, top: 545, width: 1440 * strike, height: 10, background: '#ff4d4d', borderRadius: 6, transform: 'rotate(-5deg)', transformOrigin: 'left center', boxShadow: '0 0 30px rgba(255,77,77,.6)'}} />
    </AbsoluteFill>
  );
};

// 04 · "which is more customers from Google." (illustrative local search)
const Listing: React.FC<{name: string; rating: string; rev: string; hi?: number}> = ({name, rating, rev, hi = 0}) => (
  <div style={{display: 'flex', alignItems: 'center', gap: 26, padding: '22px 30px', borderRadius: 20, outline: `5px solid rgba(181,255,2,${hi})`, background: `rgba(181,255,2,${hi * 0.12})`, color: '#fff'}}>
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
  // matches the user's red-card reference ('they care / what it / fixes.') in Clay's green:
  // small square '?' card behind (tilted left, lower), tall tinted photo card in front (tilted right) with right-aligned
  // three-line text whose last line is huge, a dark pill at the bottom, a chip across the seam and a badge on the right edge
  const f = useT(base);
  const chip = fade(f, 11.90, 5), badge = fade(f, 12.56, 5), pillO = fade(f, 12.16, 5);
  return (
    <AbsoluteFill>
      <DarkBg base={base} />
      <FlyCard base={base} at={11.05} from={-700} rot={-10} x={600} y={390} w={400} h={400} style={{background: FRESH(150), border: '3px solid rgba(255,255,255,.35)'}}>
        <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 300, fontWeight: 700, color: INKD, textShadow: '0 10px 30px rgba(255,255,255,.25)', paddingBottom: 30}}>?</div>
        <div style={{position: 'absolute', left: 30, bottom: 28, background: 'rgba(255,255,255,.95)', color: INKD, fontSize: 24, fontWeight: 700, padding: '6px 18px', borderRadius: 999}}>AI tool?</div>
      </FlyCard>
      <FlyCard base={base} at={11.32} from={700} rot={5} x={890} y={170} w={560} h={640} style={{border: '3px solid rgba(190,255,170,.35)', boxShadow: '0 0 40px rgba(181,255,2,.25), 0 40px 90px rgba(0,0,0,.6)'}}>
        <Img src={staticFile('card_photo.jpg')} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'grayscale(.35) brightness(.55) contrast(1.1)'}} />
        <AbsoluteFill style={{background: 'linear-gradient(160deg, rgba(181,255,2,.38) 0%, rgba(30,237,152,.30) 40%, rgba(4,30,18,.80) 70%, rgba(2,14,8,.94) 100%)', mixBlendMode: 'normal'}} />
        <div style={{position: 'absolute', left: 44, top: 160, textAlign: 'left', color: '#fff', lineHeight: 1.02, textShadow: '0 4px 20px rgba(0,0,0,.45)'}}>
          <div style={{fontSize: 56, fontWeight: 600}}><Words base={base} ws={pop('they pay for', 11.38, undefined, 0.1)} /></div>
          <div style={{fontSize: 56, fontWeight: 600}}><Words base={base} ws={[{t: 'more', at: 11.40}]} /></div>
          <div style={{fontSize: 84, fontWeight: 700, letterSpacing: -2, marginTop: 6}}><Words base={base} ws={[{t: 'customers.', at: 11.68}]} /></div>
        </div>
        <div style={{position: 'absolute', left: '50%', bottom: 46, transform: `translateX(-50%) scale(${0.85 + 0.15 * pillO})`, opacity: pillO, background: 'rgba(0,0,0,.55)', border: '1px solid rgba(255,255,255,.18)', color: '#fff', fontSize: 30, fontWeight: 600, padding: '10px 30px', borderRadius: 999, whiteSpace: 'nowrap'}}>from <span style={{color: '#D3FF6B'}}>Google</span></div>
      </FlyCard>
      <div style={{position: 'absolute', left: 840, top: 205, transform: `rotate(-14deg) scale(${0.6 + 0.4 * chip})`, opacity: chip, background: FRESH(), color: INKD, fontSize: 30, fontWeight: 700, padding: '10px 24px', borderRadius: 999, boxShadow: HALO, border: '2px solid rgba(255,255,255,.3)'}}>Review Harvest</div>
      <div style={{position: 'absolute', left: 1418, top: 250, width: 92, height: 92, borderRadius: 26, background: FRESH(135), border: '3px solid rgba(255,255,255,.3)', transform: `rotate(6deg) scale(${0.5 + 0.5 * badge})`, opacity: badge, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 14px 34px rgba(0,0,0,.5)'}}>
        <svg width={56} height={56} viewBox="0 0 24 24"><path d="M12 2.5l2.2 1.6 2.7-.2.9 2.6 2.3 1.4-.7 2.6.7 2.6-2.3 1.4-.9 2.6-2.7-.2L12 18.9l-2.2-1.6-2.7.2-.9-2.6-2.3-1.4.7-2.6-.7-2.6 2.3-1.4.9-2.6 2.7.2z" fill="rgba(255,255,255,.18)" /><path d="M8 10.8l2.7 2.7L16.2 8" fill="none" stroke="#0b1600" strokeWidth={2.4} strokeLinecap="round" strokeLinejoin="round" /></svg>
      </div>
    </AbsoluteFill>
  );
};

// 06 · flow diagram with dashed connectors (ref 2)
const Box: React.FC<{base: number; at: number; x: number; y: number; w: number; children: React.ReactNode; accent?: boolean}> = ({base, at, x, y, w, children, accent}) => {
  const p = fade(useT(base), at, 6);
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, height: 150, ...(accent ? {borderRadius: 34, background: '#B5FF02', color: '#0b1600', boxShadow: '0 0 34px rgba(181,255,2,.75), 0 20px 50px rgba(0,0,0,.5)'} : glassStyle(34)), textShadow: accent ? 'none' : '0 2px 10px rgba(0,0,0,.35)', display: 'flex', alignItems: 'center', justifyContent: 'center', textAlign: 'center', color: accent ? '#0b1600' : '#fff', fontSize: 44, fontWeight: 600, lineHeight: 1.15, opacity: p, transform: `scale(${0.94 + 0.06 * p})`}}>
      {!accent && <Rim r={34} />}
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
          <div style={{position: 'absolute', left: 1400, top: 420, width: 360, height: 150, borderRadius: 26, background: `rgba(255,255,255,${0.18 * lit})`, boxShadow: `0 0 ${70 * lit}px rgba(181,255,2,${0.7 * lit})`}} />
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
          <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill="none" stroke={G2} strokeWidth={3} opacity={0.7 * ring} strokeDasharray={`${2 * Math.PI * rx * ring} 9999`} style={{filter: 'drop-shadow(0 0 8px rgba(181,255,2,.8))'}} />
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
    <div style={{position: 'relative', flex: 1, borderRadius: 26, background: green ? 'rgba(181,255,2,.16)' : 'rgba(0,0,0,.42)', border: green ? '2px solid rgba(181,255,2,.75)' : '1px solid rgba(255,255,255,.10)', padding: '34px 32px', opacity: o, transform: `translateY(${(1 - o) * 16}px)`}}>
      <div style={{fontSize: 96, fontWeight: 700, lineHeight: 1, color: green ? '#B5FF02' : '#fff', textShadow: '0 2px 12px rgba(0,0,0,.35)'}}>{prefix}{n}{suffix}</div>
      <div style={{fontSize: 29, color: 'rgba(255,255,255,.8)', marginTop: 14, fontWeight: 500}}>{label}</div>
    {select !== undefined && (() => {
        const q = interpolate(f, [F(select), F(select) + 3], [0, 1], {...clamp, easing: ease});
        const hd = (l: string, t: string) => <div style={{position: 'absolute', [l]: -18, [t]: -18, width: 14, height: 14, background: '#B5FF02', opacity: q}} />;
        return <div style={{position: 'absolute', inset: -12, border: `3px dashed #B5FF02`, borderRadius: 30, opacity: q, clipPath: `inset(0 ${100 - 100 * q}% 0 0)`}}>{hd('left', 'top')}{hd('right', 'top')}{hd('left', 'bottom')}{hd('right', 'bottom')}</div>;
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
      <div style={{position: 'absolute', left: '50%', bottom: 90, transform: `translateX(-50%) scale(${0.9 + 0.1 * pill})`, opacity: pill, background: FRESH(), color: INKD, fontSize: 64, fontWeight: 700, padding: '16px 48px', borderRadius: 999, boxShadow: HALO, whiteSpace: 'nowrap'}}>LATER IN THIS VIDEO</div>
      <SoftPixels base={base} at={38.70} clusters={[[640, 900, 0], [1250, 930, 1], [700, 1000, 3]]} />
      <LightArc base={base} at={38.75} cx={960} cy={960} rx={330} ry={70} from={200} to={340} dur={0.6} />
      <FaceCam base={base} x={1560} y={700} w={290} h={320} />
    </AbsoluteFill>
  );
};

// 13 · dark title card, words pop (ref 2)
const B13: React.FC<{base: number}> = ({base}) => (
  <AbsoluteFill>
    <DarkBg base={base} />
    <Card base={base} at={47.71} dark style={{left: 410, top: 330, width: 1100, height: 400, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
      <div style={{fontSize: 80, fontWeight: 600, color: '#fff', lineHeight: 1.3, textAlign: 'center'}}>
        <Words base={base} ws={[{t: 'You', at: 47.75}, {t: 'can', at: 47.91}, {t: 'build', at: 48.19}, {t: 'this.', at: 48.53}]} /><br />
        <span style={{fontFamily: 'S, serif', fontStyle: 'italic', fontWeight: 700, fontSize: 92}}><Words base={base} ws={[{t: "It's", at: 48.83, c: G2}, {t: 'just', at: 49.09, c: G2}, {t: 'not', at: 49.21, c: G2}, {t: 'easy.', at: 49.73, c: G2}]} /></span>
      </div>
    </Card>
    <SoftPixels base={base} at={47.75} clusters={[[360, 300, 0], [1500, 640, 1], [1540, 300, 3], [400, 700, 2]]} />
  </AbsoluteFill>
);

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
      <Img src={staticFile(img)} style={{width: '100%', height: '100%', display: 'block', filter: 'invert(1) hue-rotate(180deg) brightness(.92) contrast(.95)'}} />
      {/* live counter painted over the real figure; green marker sweeps in behind it */}
      <div style={{position: 'absolute', left: (px - 6) * S, top: (py - 6) * S, width: (pw + 10) * S, height: (ph + 12) * S, background: '#000'}} />
      <div style={{position: 'absolute', left: (px - 6) * S, top: (py - 8) * S, display: 'inline-block', padding: `0 ${6 * S}px`, borderRadius: 8 * S, fontFamily: 'Inter, sans-serif', fontWeight: 600, fontSize: 47 * S, lineHeight: `${(ph + 16) * S}px`, letterSpacing: -0.6 * S, whiteSpace: 'nowrap', color: mark >= 1 ? INKD : '#e4e7ee', backgroundImage: FRESH(), backgroundSize: `${mark * 100}% 100%`, backgroundRepeat: 'no-repeat'}}>{money(n)}</div>
    </div>
  );
  return (
    <AbsoluteFill>
      <DarkBg base={base} />
      {/* the dashboard sits in a rounded window on the dark background */}
      <div style={{position: 'absolute', left: CX, top: CY, width: CW, height: CH, borderRadius: 28, overflow: 'hidden', background: '#000', boxShadow: '0 30px 90px rgba(0,0,0,.65), 0 0 30px rgba(181,255,2,.18)', border: '1.5px solid rgba(170,255,140,.30)'}}>
        {layer(true)}
        <AbsoluteFill style={{WebkitMaskImage: `radial-gradient(ellipse 55% 52% at ${sx}px ${sy}px, black 58%, transparent 100%)`, maskImage: `radial-gradient(ellipse 55% 52% at ${sx}px ${sy}px, black 58%, transparent 100%)`}}>
          {layer(false)}
        </AbsoluteFill>
        <AbsoluteFill style={{background: `radial-gradient(ellipse 70% 68% at ${sx}px ${sy}px, transparent 62%, rgba(0,0,0,.85) 100%)`}} />
      </div>
      <div style={{position: 'absolute', left: CX, top: CY - 74, opacity: chipO, background: FRESH(), color: INKD, boxShadow: HALO, borderRadius: 14, padding: '10px 24px', fontSize: 32, fontWeight: 600}}>{chip}</div>
      {pill && <div style={{position: 'absolute', left: CX + 420, top: CY + 640, opacity: po, transform: `scale(${0.9 + 0.1 * po})`, background: FRESH(), color: INKD, border: '3px solid rgba(255,255,255,.35)', fontSize: 50, fontWeight: 700, padding: '14px 38px', borderRadius: 999, boxShadow: HALO}}>{pill.t}</div>}
      {pill && (() => {
        const q = interpolate(f, [F(pill.at) + 8, F(pill.at) + 18], [0, 1], {...clamp, easing: ease});
        const x = CX + 400, y = CY + 625;   // hand-drawn loop around the pill
        const d = `M ${x + 20} ${y + 5} C ${x + 200} ${y - 45}, ${x + 560} ${y - 40}, ${x + 615} ${y + 45} C ${x + 660} ${y + 130}, ${x + 240} ${y + 150}, ${x + 20} ${y + 115} C ${x - 80} ${y + 95}, ${x - 50} ${y + 5}, ${x + 130} ${y - 18}`;
        return <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}><defs><linearGradient id="freshStroke" x1="0" x2="1"><stop offset="0" stopColor="#B5FF02" /><stop offset=".5" stopColor="#D3FF6B" /><stop offset="1" stopColor="#1EED98" /></linearGradient></defs><path d={d} fill="none" stroke="url(#freshStroke)" strokeWidth={7} strokeLinecap="round" pathLength={1} strokeDasharray={`${q} 1`} style={{filter: 'drop-shadow(0 0 8px rgba(181,255,2,.8))'}} /></svg>;
      })()}
      <div style={{position: 'absolute', left: CX, top: CY + CH + 18, fontSize: 22, color: '#a0a0a0', fontWeight: 500}}>Results not typical or guaranteed.</div>
    </AbsoluteFill>
  );
};
const B15: React.FC<{base: number}> = ({base}) => <Stripe base={base} img="stripe_aug.png" value={60498.87} countAt={54.65} patch={[66, 860, 250, 44]} chip="Last month · Stripe, August 2026" end={59.31} />;
const B16: React.FC<{base: number}> = ({base}) => <Stripe base={base} img="stripe_oct.png" value={40184.90} countAt={59.59} patch={[66, 870, 246, 44]} chip="This month · Oct 1 – 13" pill={{t: 'On pace for $75K+', at: 62.97}} end={64.43} />;


// ---- captions on talking-head shots (key phrases, green accent) ---------------
const LG = '#D3FF6B';
const shadow = '0 4px 18px rgba(0,0,0,.55), 0 1px 3px rgba(0,0,0,.5)';
const Caption: React.FC<{ws: W[]; base: number}> = ({ws, base}) => (
  <div style={{position: 'absolute', left: 0, right: 0, bottom: 95, textAlign: 'center', color: '#fff', fontSize: 62, fontWeight: 700, textShadow: shadow}}>
    <Words ws={ws} base={base} />
  </div>
);
// ---- big word behind the speaker (new reel references): footage, word, cut-out speaker, lead-in on top ----
const Behind: React.FC<{base: number; cut: string; scale?: number; word: string; wordAt: number; size: number; top: number; gap?: number; lead: W[]; split?: number; cx?: number; leadTop?: number; pill?: {t: string; at: number; x: number; y: number}; year?: {at: number; text: string; label: string; x: number; y: number; size: number}; cards?: {at: number; list: {src: string; x: number; y: number; r: number; blur?: boolean}[]}}> = ({base, cut, scale = 1, word, wordAt, size, top, gap = 330, lead, split, cx = 950, leadTop = 40, pill, year, cards}) => {
  // 'Make better Scripts' (user's reference): setup words split left/right above the hero, hero blurs in sharp on the spoken word
  // in the accent colour with a glow, small square handles at both ends, accent pixel blocks pop around it; speaker cut out in front
  const f = useT(base);
  const po = pill ? fade(f, pill.at, 6) : 0;
  const h = interpolate(f, [F(wordAt), F(wordAt) + 7], [0, 1], {...clamp, easing: ease});
  const half = Math.ceil(word.length / 2);
  const parts = [word.slice(0, half), word.slice(half)];
  const wL = parts[0].length * size * 0.47, wR = parts[1].length * size * 0.47;   // approx. Anton advance width
  const xL = cx - gap / 2 - wL, xR = cx + gap / 2 + wR;   // split centred on the speaker's measured head                          // outer ends of the hero
  const mid = top + size * 0.5;
  const sp = split ?? Math.ceil(lead.length / 2);
  const hd = fade(f, wordAt - 0.12, 4);
  const blocks: [number, number, number][] = [[xL - 70, top - 10, 0], [xL - 34, top - 10, 1], [xL - 34, top + 26, 2], [xR + 10, top + size * 0.62, 1], [xR + 46, top + size * 0.62, 2], [xR + 10, top + size * 0.62 + 36, 3], [xL + 40, top + size * 0.98, 2], [xR - 90, top - 30, 3]];
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{transform: `scale(${scale})`, transformOrigin: '950px 120px'}}>
        <OffthreadVideo src={staticFile('base.mp4')} startFrom={base} muted style={{width: 1920, height: 1080}} />
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,.40), transparent 55%)'}} />
        {parts.map((part, i) => (
          <div key={i} style={{position: 'absolute', top, ...(i === 0 ? {right: 1920 - (cx - gap / 2), textAlign: 'right'} : {left: cx + gap / 2, textAlign: 'left'}),
            fontFamily: 'A, sans-serif', fontSize: size, lineHeight: 1, letterSpacing: 6, whiteSpace: 'nowrap', color: 'transparent', backgroundImage: `linear-gradient(180deg, #F6FFE2 0%, ${PALE} 30%, ${LIME} 62%, ${G} 100%)`, WebkitBackgroundClip: 'text', backgroundClip: 'text',
            opacity: h, filter: NEON(h), transform: `scale(${1.12 - 0.12 * h})`, transformOrigin: i === 0 ? '100% 50%' : '0% 50%',
            textShadow: 'none'}}>{part}</div>
        ))}
        <SoftPixels base={base} at={wordAt - 0.1} clusters={[[xL - 90, top - 20, 0], [xL + 30, top + size * 0.95, 2], [xR + 20, top + size * 0.55, 1], [xR - 120, top - 50, 3], [xL - 40, top + size * 0.6, 3]]} />
        {cards && <FanCards base={base} at={cards.at} cards={cards.list} />}
        <OffthreadVideo src={staticFile(cut)} transparent muted style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080}} />
        <AbsoluteFill style={{background: `radial-gradient(ellipse 520px 260px at ${cx}px ${mid + size * 0.35}px, rgba(181,255,2,${0.22 * h}), transparent 70%)`, mixBlendMode: 'screen'}} />
        <LightArc base={base} at={wordAt + 0.35} cx={cx} cy={mid + size * 0.05} rx={gap / 2 + Math.max(wL, wR) * 0.95} ry={size * 0.62} from={160} to={20} dur={0.8} />
      </AbsoluteFill>
      {[xL - 46, xR + 22].map((x, i) => <div key={i} style={{position: 'absolute', left: (x - 950) * scale + 950, top: (mid - 120) * scale + 120 - 12, width: 24, height: 24, border: '3px solid rgba(255,255,255,.85)', borderRadius: 5, opacity: hd}} />)}
      <div style={{position: 'absolute', left: 0, right: 0, top: leadTop, textAlign: 'center', color: 'rgba(255,255,255,.88)', fontSize: 46, fontWeight: 400, textShadow: shadow}}><Words ws={lead} base={base} /></div>
      {year && <PixelNumber base={base} at={year.at} text={year.text} label={year.label} x={year.x} y={year.y} size={year.size} />}
      {year && <SoftPixels base={base} at={year.at + 0.35} clusters={[[year.x - 120, year.y - 20, 0], [year.x + year.text.length * year.size * 0.62 + 20, year.y + 30, 1]]} />}
      {pill && (() => {
        const PW = 300, PH = 78, B = 26;                                  // pill size, block size
        const done = fade(f, pill.at + 0.30, 5);
        const blocksIn = Array.from({length: Math.ceil(PW / B) * Math.ceil(PH / B)}, (_, i) => {
          const bx = (i % Math.ceil(PW / B)) * B, by = Math.floor(i / Math.ceil(PW / B)) * B;
          const t0 = F(pill.at) - 3 + ((i * 7) % 11);                   // pseudo-random assembly order over ~11 f
          const v = interpolate(f, [t0, t0 + 2], [0, 1], clamp) * (1 - done);
          const c = i % 3 === 0 ? '#D3FF6B' : i % 3 === 1 ? '#B5FF02' : '#1EED98';
          return <div key={i} style={{position: 'absolute', left: bx, top: by, width: B - 2, height: B - 2, background: c, opacity: v * 0.9, boxShadow: `0 0 12px ${c}`, filter: 'blur(1px)'}} />;
        });
        return <>
          <Flare base={base} at={pill.at - 0.2} x0={pill.x - 420} x1={pill.x + PW / 2} y={pill.y + PH / 2} />
          <div style={{position: 'absolute', left: pill.x, top: pill.y, width: PW, height: PH}}>{blocksIn}</div>
          <div style={{position: 'absolute', left: pill.x, top: pill.y, width: PW, height: PH, display: 'flex', alignItems: 'center', justifyContent: 'center', background: FRESH(), color: INKD, fontSize: 46, fontWeight: 700, borderRadius: 999, boxShadow: HALO, opacity: done, transform: `scale(${0.9 + 0.1 * done})`, whiteSpace: 'nowrap'}}>{pill.t}</div>
          <SoftPixels base={base} at={pill.at + 0.3} clusters={[[pill.x - 50, pill.y - 10, 0], [pill.x + PW + 18, pill.y + 20, 1]]} />
        </>;
      })()}
    </AbsoluteFill>
  );
};
const B01: React.FC<{base: number}> = ({base}) => (
  <Behind base={base} cut="cut_b01.webm" word="ZERO" wordAt={2.42} size={430} top={110} gap={225} cx={976} split={5}
    lead={[{t: 'If', at: 0.0}, {t: 'I', at: 0.24}, {t: 'started', at: 0.38}, {t: 'an', at: 0.70}, {t: 'AI', at: 0.92, b: true}, {t: 'marketing', at: 1.18, b: true}, {t: 'agency', at: 1.46, b: true}, {t: 'from', at: 2.04}]}
    year={{at: 3.10, text: '2026', label: 'IN', x: 780, y: 690, size: 190}}
    cards={{at: 3.30, list: [{src: 'cards/hs_2800.jpg', x: 330, y: 560, r: -12}, {src: 'cards/br_49023.jpg', x: 530, y: 610, r: -5}, {src: 'cards/hs_2925.jpg', x: 1170, y: 600, r: 6}, {src: 'cards/br_21927.jpg', x: 1370, y: 560, r: 12}]}} />
);
const B05: React.FC<{base: number}> = ({base}) => (
  <Behind base={base} cut="cut_b05.webm" word="FASTER" wordAt={14.50} size={360} top={115} gap={276} cx={880} split={3}
    lead={[{t: 'AI', at: 13.32, b: true}, {t: 'helps', at: 13.48}, {t: 'you', at: 13.72}, {t: 'do', at: 14.06}, {t: 'the', at: 14.18}, {t: 'work', at: 14.30}]} />
);
const B12: React.FC<{base: number}> = ({base}) => (
  <Behind base={base} cut="cut_b12.webm" scale={1.12} word="TIMELINE" wordAt={46.93} size={300} top={120} gap={225} cx={962} split={3}
    lead={[{t: "I'll", at: 45.77}, {t: 'be', at: 46.07}, {t: 'honest', at: 46.17, b: true}, {t: 'about', at: 46.51}, {t: 'the', at: 46.77}]} />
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
          background: 'linear-gradient(100deg, #061402 0%, #183a00 55%, #2f6a00 100%)', boxShadow: '0 30px 80px rgba(0,0,0,.45)'}}>
          <div style={{position: 'absolute', inset: 0, borderRadius: 'inherit', backgroundImage: 'linear-gradient(rgba(255,255,255,.06) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.06) 1px, transparent 1px)', backgroundSize: '34px 34px'}} />
        </div>
        {/* glowing dial behind the head */}
        <svg width={1920} height={1080} style={{position: 'absolute', opacity: dial}}>
          <defs><radialGradient id="dialg"><stop offset="0" stopColor="#D3FF6B" stopOpacity=".55" /><stop offset="1" stopColor="#B5FF02" stopOpacity="0" /></radialGradient></defs>
          <circle cx={1000} cy={470} r={300} fill="url(#dialg)" />
          <g transform={`rotate(${spin} 1000 470)`} style={{filter: 'drop-shadow(0 0 10px rgba(211,255,107,.9))'}}>
            <circle cx={1000} cy={470} r={235} fill="none" stroke="#D3FF6B" strokeWidth={6} opacity={0.9} />
            <circle cx={1000} cy={470} r={200} fill="none" stroke="#D3FF6B" strokeWidth={2} strokeDasharray="4 10" opacity={0.8} />
            {Array.from({length: 48}).map((_, i) => {
              const a = (i / 48) * 2 * Math.PI, r1 = 240, r2 = i % 4 === 0 ? 276 : 260;
              return <line key={i} x1={1000 + r1 * Math.cos(a)} y1={470 + r1 * Math.sin(a)} x2={1000 + r2 * Math.cos(a)} y2={470 + r2 * Math.sin(a)} stroke="#D3FF6B" strokeWidth={i % 4 === 0 ? 5 : 3} />;
            })}
          </g>
        </svg>
        <OffthreadVideo src={staticFile('cut_b03.webm')} transparent muted style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080}} />
      </AbsoluteFill>
      {/* text on the band, in front so it stays readable */}
      <div style={{position: 'absolute', left: 70, top: 300, color: '#fff', textShadow: '0 3px 14px rgba(0,0,0,.45)'}}>
        <div style={{fontSize: 56, fontWeight: 500, ...slide(9.44)}}>something they</div>
        <div style={{position: 'relative', height: 140}}><BrushPill base={base} at={9.90} text="already pay for" x={-6} y={12} size={72} /></div>
      </div>
      <SoftPixels base={base} at={9.95} clusters={[[40, 380, 0], [600, 470, 1], [560, 330, 3]]} until={11.0} />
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
        <circle cx={cx} cy={cy} r={D / 2 + 26} fill="none" stroke={G2} strokeWidth={6} strokeDasharray={`${Math.PI * (D + 52) * ring} 9999`} transform={`rotate(-90 ${cx} ${cy})`} style={{filter: 'drop-shadow(0 0 14px rgba(181,255,2,.8))'}} />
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
        return <Sequence key={i} from={from} durationInFrames={to - from}>{GFX.has(C) ? <DefocusIn><C base={from} /></DefocusIn> : i === 0 ? <C base={from} /> : <ZoomIn><C base={from} /></ZoomIn>}</Sequence>;
      })}
    </AbsoluteFill>
  );
};
