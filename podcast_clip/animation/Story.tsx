import React from 'react';
import { getInputProps, AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame } from 'remotion';
import { Cue } from './components/Caption';
import { clamp, prog } from './timing';
import cuesJson from './cues.json';

const cues = cuesJson as unknown as Cue[];
export const TOTAL = 940;
const GREEN = ((getInputProps() as any).accent as string) || '#2F5BFF';
const shade = (hex: string, k: number) => '#' + [1, 3, 5].map((i) => Math.round(parseInt(hex.slice(i, i + 2), 16) * k).toString(16).padStart(2, '0')).join('');
const DEEP = shade(GREEN, 0.38);
const RED = '#E8382E';

// ---------------- shared props ----------------
const pad = (n: number) => String(n).padStart(4, '0');
const Footage: React.FC<{ at: number; style?: React.CSSProperties }> = ({ at, style }) => (
  <OffthreadVideo src={staticFile('input.mp4')} startFrom={at} muted style={{ width: '100%', height: '100%', objectFit: 'cover', ...style }} />
);
/** Speaker cut-out: per-frame RGBA matte rendered by tools/matte.py */
const Cutout: React.FC<{ at: number; style?: React.CSSProperties; hold?: number }> = ({ at, style, hold }) => {
  const f = useCurrentFrame();
  return <Img src={staticFile(`matte/m${pad(hold ?? at + f)}.png`)} style={{ position: 'absolute', width: 1080, height: 1920,
    WebkitMaskImage: 'linear-gradient(180deg,#000 78%,transparent 96%)', filter: 'drop-shadow(0 30px 40px rgba(0,0,0,.35))', ...style }} />;
};
const Grain: React.FC<{ o?: number }> = ({ o = 0.09 }) => {
  const f = useCurrentFrame(); const s = Math.floor(random(`g${f}`) * 999);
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
  const p = prog(f, at, 10);
  const d = `M8 30 C ${w * 0.2} 8, ${w * 0.4} 44, ${w * 0.6} 22 S ${w * 0.85} 10, ${w - 8} 28 M ${w * 0.1} 44 C ${w * 0.35} 30, ${w * 0.6} 52, ${w * 0.92} 38`;
  return <svg width={w} height={60} style={{ position: 'absolute', overflow: 'visible', ...style }}>
    <path d={d} fill="none" stroke={color} strokeWidth={11} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} /></svg>;
};
const pop = (f: number, at: number, d = 7) => ({ opacity: prog(f, at, 3), transform: `scale(${interpolate(f, [at, at + d * 0.6, at + d], [0.6, 1.06, 1], clamp)})` });
const blurIn = (f: number, at: number, d = 7) => { const p = prog(f, at, d); return { opacity: p, filter: `blur(${(1 - p) * 18}px)`, transform: `scale(${1.08 - 0.08 * p})` }; };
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
const Plate: React.FC<{ src: string; style?: React.CSSProperties }> = ({ src, style }) => <Img src={A(src)} style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, ...style }} />;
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
  const push = interpolate(f, [0, 56], [1.0, 1.04]);
  return <AbsoluteFill style={{ background: '#061018' }}>
    <AbsoluteFill style={{ transform: `scale(${push})` }}>
      <Plate src="meadow.jpg" style={{ filter: 'saturate(.7) brightness(.5) contrast(1.15) hue-rotate(-10deg)' }} />
      <AbsoluteFill style={{ background: 'linear-gradient(180deg,rgba(2,10,20,.92) 0%,rgba(4,20,35,.55) 22%,transparent 45%,transparent 75%,rgba(0,0,0,.6) 100%)' }} />
      <Cutout at={at} style={{ top: 560, left: 60, transform: 'scale(.92)', transformOrigin: '50% 100%' }} />
    </AbsoluteFill>
    <div style={{ position: 'absolute', left: 80, right: 80, top: 470, background: '#C3C3C3', border: '4px solid', borderColor: '#fff #404040 #404040 #fff', boxShadow: '0 30px 60px rgba(0,0,0,.6)', ...pop(f, 0, 8) }}>
      <div style={{ background: 'linear-gradient(90deg,#000A7A,#1084D0)', color: '#fff', fontFamily: 'Inter', fontWeight: 700, fontSize: 30, padding: '8px 14px', display: 'flex', justifyContent: 'space-between' }}>
        <span>question.exe</span><span style={{ background: '#C3C3C3', color: '#000', padding: '0 12px', border: '3px solid', borderColor: '#fff #404040 #404040 #fff' }}>✕</span></div>
      <div style={{ padding: '30px 34px 10px', fontFamily: 'Anton', fontSize: 70, lineHeight: 1.02, color: '#000', textTransform: 'uppercase', minHeight: 230 }}>{text.slice(0, n)}<span style={{ opacity: f % 16 < 8 ? 1 : 0 }}>▌</span></div>
      <div style={{ display: 'flex', justifyContent: 'center', padding: '6px 0 26px' }}>
        <div style={{ fontFamily: 'Inter', fontWeight: 700, fontSize: 32, padding: '8px 70px', border: '3px solid #000', outline: '2px dotted #000', outlineOffset: -8 }}>Done</div></div>
    </div>
    <Grain o={0.14} /><Vig a={0.6} />
  </AbsoluteFill>;
};

// 2 · retro computer exactly like the $60M reference: selected word on the white CRT
const S2: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame();
  const sel = prog(f, 6, 6);
  return <AbsoluteFill style={{ background: GREEN }}>
    <div style={{ position: 'absolute', left: 282, top: 466, width: 516, height: 399, background: 'radial-gradient(90% 90% at 50% 45%,#FAFAF7,#E4E4DE)', display: 'grid', placeItems: 'center' }}>
      <div style={{ textAlign: 'center' }}>
        <div style={{ ...serif(40, DEEP), ...blurIn(f, 0, 6) }}>social</div>
        <div style={{ position: 'relative', display: 'inline-block', padding: '4px 18px', marginTop: 4, ...blurIn(f, 0, 6) }}>
          <div style={{ ...anton(104, GREEN) }}>SHOPPING</div>
          <div style={{ position: 'absolute', inset: 0, border: '1.5px solid #333', opacity: sel }} />
          {[[0, 0], [1, 0], [0, 1], [1, 1]].map(([x, y], i) => <div key={i} style={{ position: 'absolute', left: `calc(${x * 100}% - 6px)`, top: `calc(${y * 100}% - 6px)`, width: 12, height: 12, background: '#111', opacity: sel }} />)}
          <svg width={26} height={34} viewBox="0 0 13 17" style={{ position: 'absolute', left: -14, bottom: -30, opacity: sel }}><path d="M1 1 L1 14 L4.5 10.5 L7 16 L9 15 L6.5 9.5 L11 9.5 Z" fill="#fff" stroke="#111" strokeWidth={1.1} /></svg>
        </div>
        <div style={{ ...serif(30, '#444'), marginTop: 14 }}>today?</div>
        <div style={{ width: 300, height: 1, background: 'rgba(0,0,0,.08)', margin: '16px auto 0' }} /><div style={{ width: 300, height: 1, background: 'rgba(0,0,0,.08)', margin: '30px auto 0' }} />
      </div>
    </div>
    <Plate src="computer2.png" />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 210, textAlign: 'center', ...blurIn(f, 0) }}><span style={{ ...serif(86, '#fff'), textShadow: '0 4px 20px rgba(0,0,0,.35)' }}>if you had your eye on</span></div>
    <Grain o={0.12} /><Vig a={0.5} />
  </AbsoluteFill>;
};

// 3 · guest laughs: NOW with green scribble
const S3: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const h = 123 - at;
  return <AbsoluteFill><Footage at={at} /><Vig />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 1150, textAlign: 'center', ...blurIn(f, h) }}>
      <span style={{ ...anton(260), textShadow: '0 10px 40px rgba(0,0,0,.5)' }}>NOW</span>
    </div>
    <Scribble w={440} at={h + 4} f={f} style={{ left: 320, top: 1385 }} />
    <Grain />
  </AbsoluteFill>;
};

// 4 · red beam with app tiles: social / Whatnot / TikTok Shop
const S4: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame();
  const tile = (at2: number, bg: string, fg: string, label: string, sub: string, x: number, y: number, r: number) => (
    <div style={{ position: 'absolute', left: x, top: y, width: 420, height: 420, borderRadius: 96, background: bg, transform: `rotate(${r}deg)`, display: 'grid', placeItems: 'center',
      boxShadow: '0 40px 70px rgba(0,0,0,.45), inset 0 -12px 0 rgba(0,0,0,.15)', ...pop(f, at2, 8), rotate: `${r}deg` }}>
      <div style={{ textAlign: 'center' }}><div style={{ ...anton(label.length > 7 ? 96 : 110, fg) }}>{label}</div><div style={{ fontFamily: 'Inter', fontWeight: 800, fontSize: 30, color: fg, opacity: 0.75, marginTop: 10 }}>{sub}</div></div>
    </div>);
  const swapT = prog(f, 186 - at, 6);
  return <AbsoluteFill style={{ background: '#2A0505' }}>
    <Plate src="redbeam.jpg" />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 1240, textAlign: 'center', ...blurIn(f, 9) }}><div style={serif(84, '#FFD9D2')}>in the age of</div><div style={{ ...anton(190, '#fff') }}>SOCIAL</div></div>
    <div style={{ opacity: 1 - swapT, transform: `translateY(${-swapT * 40}px)` }}>{tile(160 - at, '#FFE33B', '#111', 'whatnot', 'LIVE AUCTIONS', 330, 640, 0)}</div>
    {tile(186 - at, '#0B0B0B', '#fff', 'TikTok Shop', 'SHOP IN-APP', 330, 640, 0)}
    <Grain o={0.12} /><Vig />
  </AbsoluteFill>;
};

// 5 · guest: "Oh my god" on a torn paper strip
const S5: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const h = 233 - at;
  return <AbsoluteFill><Footage at={at} /><Vig />
    <div style={{ ...pop(f, h, 8), position: 'absolute', left: 0, right: 0, top: 0, bottom: 0 }}>
      <div style={{ position: 'absolute', left: -60, top: 980, width: 1200, height: 800, transform: 'rotate(-4deg)' }}>
        <Img src={A('strip.png')} style={{ width: 1200, height: 800, filter: 'drop-shadow(0 14px 18px rgba(0,0,0,.5))' }} />
        <div style={{ position: 'absolute', left: 0, right: 0, top: 300, textAlign: 'center', ...anton(170, '#141414') }}>OH MY GOD</div></div>
    </div>
    <Grain />
  </AbsoluteFill>;
};

// 6 · guest cut out on the sky: ANOTHER LEVEL (TikTok Shop now)
const S6: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const h = 329 - at; const t = 271 - at;
  return <AbsoluteFill><Plate src="meadow.jpg" />
    <AbsoluteFill style={{ background: 'linear-gradient(180deg,rgba(5,20,50,.7) 0%,rgba(5,20,50,.35) 18%,transparent 34%)' }} />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 150, textAlign: 'center' }}>
      <div style={{ ...blurIn(f, t), ...serif(104, '#fff'), textShadow: '0 3px 0 rgba(0,0,0,.35), 0 0 30px rgba(0,15,45,.9), 0 0 60px rgba(0,15,45,.6)' }}>if I had TikTok Shop now…</div>
      <div style={{ ...blurIn(f, h), marginTop: 30 }}>
        <div style={{ ...anton(230, '#fff'), textShadow: extrude(18, '#1B3E8A') }}>ANOTHER</div>
        <div style={{ ...anton(230, GREEN), textShadow: extrude(18, DEEP) }}>LEVEL</div>
      </div>
    </div>
    <Cutout at={at} style={{ top: 520, left: 40, transform: 'scale(1.0)' }} />
    <Grain /><Vig a={0.3} />
  </AbsoluteFill>;
};

// 7 · note taped on blue lockers: why don't we just START?
const S7: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const st = 403 - at;
  const push = interpolate(f, [0, 87], [1.0, 1.08]);
  return <AbsoluteFill style={{ background: '#0B2730' }}>
    <AbsoluteFill style={{ transform: `scale(${push})`, transformOrigin: '50% 45%' }}>
      <Plate src="lockers.jpg" />
      <div style={{ position: 'absolute', left: 325, top: 600, width: 420, textAlign: 'center', transform: 'rotate(-1deg)', mixBlendMode: 'multiply' }}>
        <div style={{ ...serif(40, '#444'), ...blurIn(f, 0) }}>somebody the other day…</div>
        <div style={{ ...serif(52, '#333'), marginTop: 36, ...blurIn(f, 391 - at) }}>why don't we just</div>
        <div style={{ ...anton(150, '#1d1d1d'), ...blurIn(f, st) }}>START?</div>
        <div style={{ ...serif(40, '#555'), marginTop: 18, ...blurIn(f, 421 - at) }}>doing this TikTok thing</div>
      </div>
    </AbsoluteFill>
    <Grain o={0.12} /><Vig a={0.6} />
  </AbsoluteFill>;
};

// 8 · "I don't know, I mean…" small motion-blur type, speaker visible
const S8: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const h = 470 - at;
  const x = interpolate(f, [h, h + 30], [-14, 14], clamp);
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
  const f = useCurrentFrame(); const y = 524 - at;
  const n = Math.round(interpolate(f, [y, y + 16], [0, 20], clamp));
  const g = (i: number) => staticFile(`grid/g${i}.jpg`);
  // AI newspaper (assets/newspaper.png, 1536x1024) with keyed photo holes; photos sit behind it
  const K = 0.74, NX = -36, NY = 700;
  const hole = (x: number, y0: number, w: number, h: number, child: React.ReactNode) =>
    <div style={{ position: 'absolute', left: x - 6, top: y0 - 6, width: w + 12, height: h + 12, overflow: 'hidden', background: '#222' }}>{child}</div>;
  return <AbsoluteFill style={{ background: '#1a0f08' }}>
    <Plate src="study.jpg" style={{ filter: 'blur(4px) brightness(.72) sepia(.15)' }} />
    {/* AI picture of the speaker (FLUX Kontext), same placement as the reference woman */}
    <Img src={A('spk_study.jpg')} style={{ position: 'absolute', left: 130, top: 150, width: 830, height: 1152, filter: 'blur(0.8px) brightness(.9)',
      WebkitMaskImage: 'radial-gradient(48% 52% at 50% 45%,#000 62%,transparent 100%)' }} />
    <div style={{ position: 'absolute', left: NX, top: NY, width: 1536, height: 1024, transform: `scale(${K}) rotate(-0.6deg)`, transformOrigin: '0 0', filter: 'drop-shadow(0 18px 30px rgba(0,0,0,.5))', opacity: prog(f, 0, 4) }}>
      {hole(799, 222, 594, 365, <Img src={A('spk_news1.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'sepia(.35) contrast(1.05)' }} />)}
      {hole(401, 451, 327, 190, <Img src={A('spk_tv.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'sepia(.35) contrast(1.05)' }} />)}
      {hole(399, 679, 326, 191, <Img src={A('spk_portrait.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'sepia(.35) contrast(1.05)' }} />)}
      <Img src={A('newspaper.png')} style={{ position: 'absolute', left: 0, top: 0, width: 1536, height: 1024 }} />
    </div>
    {/* desk in front of the paper */}
    <div style={{ position: 'absolute', left: 0, top: 1420, width: 1080, height: 500, overflow: 'hidden' }}>
      <Img src={A('study.jpg')} style={{ position: 'absolute', left: 0, top: -1225, width: 1080, height: 1920, filter: 'blur(4px) brightness(.8) sepia(.15)' }} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: 40, background: 'linear-gradient(180deg,rgba(0,0,0,.45),transparent)' }} />
    </div>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 110, textAlign: 'center', ...blurIn(f, 0) }}><span style={{ ...serif(70, '#F4ECDA'), textShadow: '0 4px 18px rgba(0,0,0,.6)' }}>I've been a presenter for</span></div>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 195, textAlign: 'center', opacity: f >= y ? 1 : 0 }}><span style={cream(200)}>{n} YEARS</span></div>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 1560, textAlign: 'center', ...blurIn(f, 546 - at) }}><span style={cream(230)}>ON TV.</span></div>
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
    transform: `translateX(${(i % 2 ? 1 : -1) * (f * 1.6 + 40)}px)`, opacity: prog(f, r + i * 2, 6) * (0.38 - (i % 3) * 0.08), filter: `blur(${7 + (i % 3) * 3}px)`,
    fontFamily: 'Inter', fontWeight: 800, fontSize: 200, letterSpacing: '-0.05em', color: '#bdbdbd' }}>OVER AND OVER AND OVER</div>;
  const second = f >= o;
  return <AbsoluteFill style={{ background: 'radial-gradient(70% 50% at 50% 50%,#141414,#070707)' }}>
    {[0, 1, 2, 3, 4, 5].map(word)}
    <div style={{ position: 'absolute', left: 0, right: 0, top: 900, textAlign: 'center', fontFamily: 'Inter', fontWeight: 500, fontSize: 60, letterSpacing: '-0.045em', color: '#f2f2f2', ...blurIn(f, second ? o : b, 6) }}>
      {second ? '< over and over again >' : '< the features and benefits >'}</div>
    <Scribble w={430} at={(second ? o : b) + 6} f={f} color="#4D7BFF" style={{ left: 470, top: 975, filter: 'drop-shadow(0 0 6px #2F5BFF) drop-shadow(0 0 18px #2F5BFF)' }} />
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
    <div style={{ position: 'absolute', left: 70, top: 220, width: 940, height: 1260, background: '#fff', padding: 28, paddingBottom: 140, transform: 'rotate(-2deg)', boxShadow: '0 30px 60px rgba(0,0,0,.3)', ...pop(f, 0, 9) }}>
      <div style={{ width: '100%', height: '100%', overflow: 'hidden' }}><Footage at={at} /></div>
      <div style={{ ...serif(70, '#222'), marginTop: 26, textAlign: 'center' }}>in a different capacity…</div>
    </div>
    <Tape x={420} y={190} r={3} w={220} />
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
    <Plate src="mat.jpg" style={{ filter: 'blur(2px) brightness(.8)' }} />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 190, textAlign: 'center', ...blurIn(f, p) }}><span style={{ ...anton(180, '#fff'), textShadow: extrude(12, '#0B3324'), whiteSpace: 'nowrap' }}>PICK & CHOOSE</span></div>
    <div style={{ position: 'absolute', left: 290, top: 520, width: 500, height: 640, background: '#fff', padding: 18, transform: 'rotate(-2deg)', boxShadow: '0 20px 40px rgba(0,0,0,.45)', ...pop(f, 0) }}>
      <div style={{ width: '100%', height: '100%', overflow: 'hidden' }}><Footage at={at} style={{ objectPosition: '50% 25%' }} /></div></div>
    {notes.map(([t, x, y, r, c, m], i) => { const a = 738 - at + i * 5; return (
      <div key={t} style={{ position: 'absolute', left: x, top: y, width: 250, height: 250, background: `linear-gradient(170deg,${c},${c} 80%,rgba(0,0,0,.12))`, boxShadow: '0 12px 22px rgba(0,0,0,.4)', display: 'grid', placeItems: 'center', ...pop(f, a), transform: `rotate(${r}deg) ${pop(f, a).transform}`, overflow: 'visible' }}>
        <svg style={{ position: 'absolute', inset: 0, mixBlendMode: 'multiply', opacity: 0.55 }} width={250} height={250}>
          <filter id={`pp${i}`}><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={3} seed={i + 3} /><feColorMatrix type="matrix" values="0 0 0 0 .55  0 0 0 0 .52  0 0 0 0 .48  0 0 0 -1.6 1.25" /></filter>
          <filter id={`pf${i}`}><feTurbulence type="fractalNoise" baseFrequency="0.012 0.25" numOctaves={2} seed={i + 9} /><feColorMatrix type="matrix" values="0 0 0 0 .6  0 0 0 0 .58  0 0 0 0 .55  0 0 0 -1.2 .95" /></filter>
          <rect width={250} height={250} filter={`url(#pp${i})`} /><rect width={250} height={250} filter={`url(#pf${i})`} opacity={0.6} />
        </svg>
        <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(180deg,rgba(0,0,0,.10) 0,rgba(0,0,0,0) 18%),linear-gradient(135deg,rgba(255,255,255,.22),rgba(255,255,255,0) 45%,rgba(0,0,0,.10) 100%)' }} />
        <div style={{ position: 'absolute', right: 0, bottom: 0, width: 46, height: 46, background: 'linear-gradient(135deg,rgba(0,0,0,0) 50%,rgba(0,0,0,.22) 50%,rgba(0,0,0,.05) 100%)' }} />
        <div style={{ fontFamily: 'Caveat', fontSize: 84, lineHeight: 0.9, color: '#2a2a2a', position: 'relative', textAlign: 'center' }}>{t}
          {m === 'x' ? <div style={{ position: 'absolute', left: -14, right: -14, top: '50%', height: 9, background: RED, borderRadius: 5, transform: `rotate(-8deg) scaleX(${prog(f, a + 10, 6)})`, transformOrigin: 'left' }} />
            : m === 'o' ? <svg style={{ position: 'absolute', left: '50%', top: '50%', overflow: 'visible' }} width={1} height={1}><ellipse cx={0} cy={0} rx={120} ry={62} fill="none" stroke={GREEN} strokeWidth={7} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - prog(f, a + 10, 8)} /></svg> : null}
        </div></div>); })}
    <Grain o={0.12} /><Vig a={0.5} />
  </AbsoluteFill>;
};

// 13 · grid of camera angles, one boxed: different ANGLES
const S13: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const a = 818 - at;
  return <AbsoluteFill style={{ background: '#111' }}>
    <div style={{ position: 'absolute', left: 30, top: 250, width: 1020, display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: 14 }}>
      {Array.from({ length: 9 }, (_, i) => { const hl = i === 4; return (
        <div key={i} style={{ height: 520, overflow: 'hidden', position: 'relative', opacity: prog(f, i * 2, 4), outline: hl && f >= a ? `8px solid ${RED}` : 'none', outlineOffset: 4 }}>
          {hl ? <Footage at={at} /> : <Img src={staticFile(`grid/g${i + 1 - (i > 4 ? 1 : 0)}.jpg`)} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'grayscale(1) brightness(.75)' }} />}
        </div>); })}
    </div>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 1880 - 1880 + 90, textAlign: 'center', ...blurIn(f, 787 - at) }}><span style={serif(90)}>hit it from different</span></div>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 1880 - 90 - 220, textAlign: 'center', ...blurIn(f, a) }}><span style={{ ...anton(230, '#fff'), textShadow: extrude(12, RED) }}>ANGLES</span></div>
    <Grain o={0.12} />
  </AbsoluteFill>;
};

// 14 · "Paid Ads" reference: blurred background, clipped torn note in the middle, no speaker
const S14: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const r = 899 - at;
  const sway = Math.sin(f / 18) * 0.8;
  return <AbsoluteFill style={{ background: '#1b2416' }}>
    <Plate src="clipnote.jpg" style={{ filter: 'blur(22px) brightness(.7) saturate(.9)', transform: 'scale(1.15)' }} />
    <AbsoluteFill style={{ background: 'radial-gradient(70% 55% at 50% 48%,transparent 40%,rgba(0,0,0,.55) 100%)' }} />
    <div style={{ position: 'absolute', left: 0, top: 460, width: 1080, height: 1920, transform: `scale(1.3) rotate(${sway}deg)`, transformOrigin: '536px 500px', WebkitMaskImage: 'linear-gradient(180deg,transparent 0px,#000 160px)', opacity: prog(f, 0, 4) }}>
      <Img src={staticFile('assets/clipnote_cut.png')} style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, filter: 'drop-shadow(0 18px 24px rgba(0,0,0,.45))' }} />
      <div style={{ position: 'absolute', left: 236, top: 330, width: 600, height: 370, display: 'grid', placeItems: 'center', textAlign: 'center', mixBlendMode: 'multiply' }}>
        <div><div style={{ ...serif(62, '#333'), ...blurIn(f, 0) }}>and that's what I carry</div>
          <div style={{ ...serif(50, '#444'), marginTop: 4, ...blurIn(f, r - 6) }}>now into</div>
          <div style={{ ...anton(116, '#1a1a1a'), whiteSpace: 'nowrap', ...blurIn(f, r) }}>REAL ESTATE</div></div>
      </div>
    </div>
    <Grain o={0.14} />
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

export const Story: React.FC = () => {
  const f = useCurrentFrame();
  const sc = STORY.find((s) => f >= s.in_f && f < s.out_f);
  return <AbsoluteFill style={{ background: '#000' }}>
    <Audio src={staticFile('input.mp4')} />
    {STORY.map((s) => <Sequence key={s.id} from={s.in_f} durationInFrames={s.out_f - s.in_f}><s.C at={s.in_f} dur={s.out_f - s.in_f} /></Sequence>)}
    {sc && sc.caption !== 'hide' && <Caption hideHero={sc.caption === 'nohero'} dark={sc.caption === 'dark'} y={sc.capY ?? 1560} />}
  </AbsoluteFill>;
};
