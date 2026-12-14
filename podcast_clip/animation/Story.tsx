import React from 'react';
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame } from 'remotion';
import { Cue } from './components/Caption';
import { clamp, prog } from './timing';
import cuesJson from './cues.json';

const cues = cuesJson as unknown as Cue[];
export const TOTAL = 940;
const GREEN = '#8BFF3D';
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

// ---------------- word-by-word caption ----------------
const Caption: React.FC<{ y?: number; dark?: boolean; hideHero?: boolean }> = ({ y = 1430, dark, hideHero }) => {
  const f = useCurrentFrame();
  const cue = cues.find((c) => f >= c.in_f && f < c.out_f);
  if (!cue) return null;
  const ws = cue.words.filter((w) => !(hideHero && w.hero));
  if (!ws.length) return null;
  const out = prog(f, cue.out_f - 3, 3);
  return (
    <div style={{ position: 'absolute', left: 60, right: 60, top: y, textAlign: 'center', opacity: 1 - out }}>
      {ws.map((w) => {
        const p = prog(f, w.in_f, 4); const on = f >= w.in_f;
        return <span key={w.word + w.in_f} style={{ display: 'inline-block', marginRight: 16, opacity: on ? p : 0, transform: `translateY(${(1 - p) * 10}px)`,
          fontFamily: w.hero ? 'Anton' : 'Inter', fontWeight: w.hero ? 400 : 800, fontSize: w.hero ? 74 : 56, textTransform: w.hero ? 'uppercase' : 'none',
          color: w.hero ? GREEN : dark ? '#111' : '#fff', letterSpacing: '-0.01em',
          textShadow: dark ? 'none' : '0 3px 0 rgba(0,0,0,.55), 0 0 24px rgba(0,0,0,.45)' }}>{w.word}</span>;
      })}
    </div>
  );
};

// ---------------- scenes (all frames local to the scene) ----------------
type SP = { at: number; dur: number };

// 1 · Win95 dialog over the host asking
const S1: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame();
  const text = 'What do you think if you had your eye on…';
  const n = Math.round(interpolate(f, [2, 54], [0, text.length], clamp));
  return <AbsoluteFill>
    <Footage at={at} style={{ filter: 'contrast(1.05) saturate(.9)' }} /><Vig />
    <div style={{ position: 'absolute', left: 60, right: 60, top: 930, background: '#C3C3C3', border: '4px solid', borderColor: '#fff #404040 #404040 #fff', boxShadow: '0 30px 60px rgba(0,0,0,.5)', ...pop(f, 0, 8) }}>
      <div style={{ background: 'linear-gradient(90deg,#000A7A,#1084D0)', color: '#fff', fontFamily: 'Inter', fontWeight: 700, fontSize: 34, padding: '10px 16px', display: 'flex', justifyContent: 'space-between' }}>
        <span>question.exe</span><span style={{ background: '#C3C3C3', color: '#000', padding: '0 14px', border: '3px solid', borderColor: '#fff #404040 #404040 #fff' }}>✕</span></div>
      <div style={{ display: 'flex', gap: 30, padding: '40px 40px 20px' }}>
        <div style={{ width: 90, height: 90, borderRadius: 45, background: '#1E5BD8', color: '#fff', fontFamily: 'Anton', fontSize: 64, display: 'grid', placeItems: 'center', flexShrink: 0 }}>?</div>
        <div style={{ fontFamily: 'Inter', fontWeight: 800, fontSize: 66, color: '#000', lineHeight: 1.1, minHeight: 230 }}>{text.slice(0, n)}<span style={{ opacity: f % 16 < 8 ? 1 : 0 }}>▌</span></div>
      </div>
      <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 24, padding: '10px 40px 34px' }}>
        {['Tell me', 'Yes'].map((b) => <div key={b} style={{ fontFamily: 'Inter', fontWeight: 700, fontSize: 34, padding: '12px 40px', border: '4px solid', borderColor: '#fff #404040 #404040 #fff', outline: b === 'Yes' ? '2px dotted #000' : 'none', outlineOffset: -10 }}>{b}</div>)}
      </div>
    </div>
  </AbsoluteFill>;
};

// 2 · retro computer on a sky/grass desktop: SOCIAL SHOPPING
const S2: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill><Sky />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 210, textAlign: 'center', ...blurIn(f, 0) }}>
      <div style={{ ...anton(190, '#fff'), textShadow: extrude(14, '#1B5E12') }}>SOCIAL</div>
      <div style={{ ...anton(190, '#FFE14A'), textShadow: extrude(14, '#8A5A00') }}>SHOPPING</div>
    </div>
    <div style={{ position: 'absolute', left: 170, top: 760, width: 740, ...pop(f, 2, 9) }}>
      <div style={{ background: 'linear-gradient(180deg,#E9E2CF,#CFC6AE)', borderRadius: 34, padding: 46, boxShadow: '0 40px 60px rgba(0,0,0,.35), inset 0 -8px 0 rgba(0,0,0,.08)' }}>
        <div style={{ height: 520, borderRadius: 22, overflow: 'hidden', border: '10px solid #3B3A36', position: 'relative' }}>
          <Footage at={at} style={{ objectPosition: '50% 30%' }} />
          <AbsoluteFill style={{ background: 'repeating-linear-gradient(0deg,rgba(0,0,0,.18) 0 2px,transparent 2px 5px)' }} />
          <div style={{ position: 'absolute', left: 18, top: 18, background: RED, color: '#fff', fontFamily: 'Inter', fontWeight: 800, fontSize: 28, padding: '6px 16px', borderRadius: 8 }}>● LIVE</div>
          <div style={{ position: 'absolute', right: 18, bottom: 18, background: '#fff', fontFamily: 'Inter', fontWeight: 800, fontSize: 30, padding: '8px 18px', borderRadius: 40 }}>🛒 Buy now</div>
        </div>
        <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: 26 }}><div style={{ width: 160, height: 14, borderRadius: 7, background: '#B5AC93' }} /><div style={{ width: 30, height: 30, borderRadius: 15, background: '#7BC043' }} /></div>
      </div>
      <div style={{ margin: '0 auto', width: 300, height: 70, background: 'linear-gradient(180deg,#CFC6AE,#ABA28A)', clipPath: 'polygon(15% 0,85% 0,100% 100%,0 100%)' }} />
    </div>
    <Grain /><Vig a={0.35} />
  </AbsoluteFill>;
};

// 3 · guest laughs: NOW with green scribble
const S3: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const h = 123 - at;
  return <AbsoluteFill><Footage at={at} /><Vig />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 1090, textAlign: 'center', ...blurIn(f, h) }}>
      <span style={{ ...anton(300), textShadow: '0 10px 40px rgba(0,0,0,.5)' }}>NOW</span>
    </div>
    <Scribble w={520} at={h + 4} f={f} style={{ left: 280, top: 1370 }} />
    <Grain />
  </AbsoluteFill>;
};

// 4 · red beam with app tiles: social / Whatnot / TikTok Shop
const S4: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame();
  const tile = (at2: number, bg: string, fg: string, label: string, sub: string, x: number, y: number, r: number) => (
    <div style={{ position: 'absolute', left: x, top: y, width: 420, height: 420, borderRadius: 90, background: bg, transform: `rotate(${r}deg)`, display: 'grid', placeItems: 'center',
      boxShadow: '0 40px 70px rgba(0,0,0,.45), inset 0 -12px 0 rgba(0,0,0,.15)', ...pop(f, at2, 8), rotate: `${r}deg` }}>
      <div style={{ textAlign: 'center' }}><div style={{ ...anton(label.length > 7 ? 96 : 110, fg) }}>{label}</div><div style={{ fontFamily: 'Inter', fontWeight: 800, fontSize: 30, color: fg, opacity: 0.75, marginTop: 10 }}>{sub}</div></div>
    </div>);
  return <AbsoluteFill style={{ background: '#9E1410' }}>
    <AbsoluteFill style={{ background: 'linear-gradient(115deg,transparent 30%,#E8382E 30%,#FF5A3C 52%,#E8382E 70%,transparent 70%)', opacity: 0.95 }} />
    <AbsoluteFill style={{ background: 'repeating-linear-gradient(115deg,rgba(0,0,0,.08) 0 4px,transparent 4px 18px)' }} />
    <div style={{ position: 'absolute', left: 80, top: 230, ...blurIn(f, 9) }}><div style={serif(90)}>in the age of</div><div style={{ ...anton(220), textShadow: extrude(10, '#5A0A06') }}>SOCIAL</div></div>
    {tile(160 - at, '#FFE33B', '#111', 'whatnot', 'LIVE AUCTIONS', 110, 780, -8)}
    {tile(186 - at, '#0B0B0B', '#fff', 'TikTok Shop', 'SHOP IN-APP', 540, 1050, 7)}
    <Grain o={0.12} /><Vig />
  </AbsoluteFill>;
};

// 5 · guest: "Oh my god" on a torn paper strip
const S5: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const h = 233 - at;
  return <AbsoluteFill><Footage at={at} /><Vig />
    <div style={{ ...pop(f, h, 8), position: 'absolute', left: 0, right: 0, top: 0, bottom: 0 }}>
      <Paper style={{ left: 140, top: 1150, transform: 'rotate(-4deg)' }}><div style={anton(150, '#111')}>OH MY GOD</div></Paper>
      <Tape x={130} y={1130} r={-28} w={150} /><Tape x={820} y={1300} r={-20} w={150} />
    </div>
    <Grain />
  </AbsoluteFill>;
};

// 6 · guest cut out on the sky: ANOTHER LEVEL (TikTok Shop now)
const S6: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const h = 329 - at; const t = 271 - at;
  return <AbsoluteFill><Sky />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 170, textAlign: 'center' }}>
      <div style={{ ...blurIn(f, t), ...serif(96, '#fff'), textShadow: '0 4px 20px rgba(0,0,80,.35)' }}>if I had TikTok Shop now…</div>
      <div style={{ ...blurIn(f, h), marginTop: 30 }}>
        <div style={{ ...anton(230, '#fff'), textShadow: extrude(18, '#1B3E8A') }}>ANOTHER</div>
        <div style={{ ...anton(230, '#FFE14A'), textShadow: extrude(18, '#8A5A00') }}>LEVEL</div>
      </div>
    </div>
    <Cutout at={at} style={{ top: 520, left: 40, transform: 'scale(1.0)' }} />
    <Grain /><Vig a={0.3} />
  </AbsoluteFill>;
};

// 7 · taped note on blue lockers: why don't we just START?
const S7: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const s = 403 - at;
  return <AbsoluteFill style={{ background: '#2156A8' }}>
    <AbsoluteFill style={{ background: 'repeating-linear-gradient(90deg,#2A63BD 0 250px,#173F80 250px 262px)' }} />
    <AbsoluteFill style={{ background: 'repeating-linear-gradient(0deg,transparent 0 18px,rgba(0,0,0,.25) 18px 26px)', WebkitMaskImage: 'linear-gradient(180deg,transparent 6%,#000 6%,#000 16%,transparent 16%,transparent 80%,#000 80%,#000 90%,transparent 90%)' }} />
    <div style={{ position: 'absolute', left: 110, top: 240, width: 560, height: 700, background: '#fff', padding: 24, transform: 'rotate(5deg)', boxShadow: '0 30px 50px rgba(0,0,0,.4)', ...pop(f, 0, 8) }}>
      <div style={{ width: '100%', height: 560, overflow: 'hidden' }}><Footage at={at} /></div>
      <div style={{ fontFamily: 'Caveat', fontSize: 58, color: '#222', textAlign: 'center', marginTop: 8 }}>somebody the other day…</div>
    </div>
    <Tape x={300} y={210} r={-6} />
    <div style={{ position: 'absolute', left: 250, top: 1020, width: 740, background: '#FFF27A', padding: '50px 54px', transform: 'rotate(-3deg)', boxShadow: '0 20px 40px rgba(0,0,0,.35)', ...pop(f, 391 - at, 8) }}>
      <div style={{ fontFamily: 'Caveat', fontSize: 92, color: '#1a1a1a', lineHeight: 1 }}>why don't we just</div>
      <div style={{ ...anton(220, '#111'), position: 'relative', display: 'inline-block', ...blurIn(f, s) }}>START?</div>
      <Scribble w={460} at={s + 5} f={f} color={RED} style={{ left: 60, top: 400 }} />
    </div>
    <Tape x={520} y={990} r={4} />
    <Grain /><Vig />
  </AbsoluteFill>;
};

// 8 · "I don't know, I mean…" motion-blur type
const S8: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const h = 470 - at;
  const x = interpolate(f, [h, h + 30], [-30, 30], clamp);
  return <AbsoluteFill><Footage at={at} style={{ filter: 'brightness(.55) blur(2px)' }} />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 620, textAlign: 'center', opacity: prog(f, h, 4) }}>
      <div style={{ position: 'relative', height: 440 }}>
      {[-70, -35, 0].map((o, i) => <div key={i} style={{ position: 'absolute', left: 0, right: 0, top: 0, transform: `translateX(${x + o}px)`, opacity: i < 2 ? 0.22 : 1, filter: i < 2 ? 'blur(7px)' : 'none' }}>
        <div style={anton(230)}>I DON'T</div><div style={anton(230)}>KNOW</div></div>)}</div>
      <div style={{ ...serif(100), marginTop: 30, opacity: prog(f, 490 - at, 5) }}>I mean…</div>
    </div>
    <Grain o={0.12} /><Vig />
  </AbsoluteFill>;
};

// 9 · guest inside a CRT: presenter · 20 YEARS · on TV
const S9: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const y = 524 - at;
  const n = Math.round(interpolate(f, [y, y + 16], [0, 20], clamp));
  return <AbsoluteFill style={{ background: 'radial-gradient(90% 60% at 50% 40%,#5B3A26,#24150D 80%)' }}>
    <AbsoluteFill style={{ background: 'repeating-linear-gradient(90deg,rgba(0,0,0,.12) 0 3px,transparent 3px 40px)' }} />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 170, textAlign: 'center', ...blurIn(f, 0) }}><div style={serif(92, '#F5E6C8')}>I've been a presenter for</div></div>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 290, textAlign: 'center', opacity: f >= y ? 1 : 0 }}>
      <span style={{ ...anton(300, '#FFD23F'), textShadow: extrude(14, '#7A4A00') }}>{n} YEARS</span></div>
    <div style={{ position: 'absolute', left: 80, top: 720, width: 920, ...pop(f, 0, 9) }}>
      <div style={{ background: 'linear-gradient(180deg,#8A5A35,#5E3B20)', borderRadius: 40, padding: 50, boxShadow: '0 40px 70px rgba(0,0,0,.6)', display: 'flex', gap: 34 }}>
        <div style={{ flex: 1, height: 560, borderRadius: '46px / 60px', overflow: 'hidden', border: '14px solid #1B1B1B', position: 'relative', background: '#000' }}>
          <Footage at={at} style={{ filter: 'saturate(.85) contrast(1.1)' }} />
          <AbsoluteFill style={{ background: 'repeating-linear-gradient(0deg,rgba(0,0,0,.25) 0 2px,transparent 2px 4px), radial-gradient(80% 80% at 50% 50%,transparent 60%,rgba(0,0,0,.6))' }} />
          <div style={{ position: 'absolute', left: 20, top: 18, fontFamily: 'Inter', fontWeight: 800, fontSize: 26, color: '#fff', background: RED, padding: '4px 14px', borderRadius: 6, opacity: f % 30 < 20 ? 1 : 0.4 }}>● ON AIR</div>
        </div>
        <div style={{ width: 120, display: 'flex', flexDirection: 'column', gap: 30, alignItems: 'center', paddingTop: 20 }}>
          {[0, 1].map((k) => <div key={k} style={{ width: 90, height: 90, borderRadius: 45, background: 'radial-gradient(circle at 35% 35%,#E8D9B8,#8C7A55)', boxShadow: '0 6px 0 #3A2614' }} />)}
          <div style={{ width: 90, height: 220, background: 'repeating-linear-gradient(0deg,#3A2614 0 6px,#6E4A2A 6px 12px)', borderRadius: 10 }} />
        </div>
      </div>
      <div style={{ display: 'flex', justifyContent: 'space-between', padding: '0 120px' }}>{[0, 1].map((k) => <div key={k} style={{ width: 40, height: 80, background: '#2A1A0E' }} />)}</div>
    </div>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 1560, textAlign: 'center', ...blurIn(f, 546 - at) }}><span style={serif(110, '#F5E6C8')}>on TV.</span></div>
    <Grain o={0.12} /><Vig a={0.6} />
  </AbsoluteFill>;
};

// 10 · repeated type on paper: OVER AND OVER, guest cut out in front
const S10: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const r = 564 - at; const o = 618 - at;
  const rows = ['REPEATING', 'REPEATING', 'OVER & OVER', 'REPEATING', 'REPEATING'];
  return <AbsoluteFill style={{ background: '#F1EDE4' }}>
    {rows.map((t, i) => <div key={i} style={{ position: 'absolute', left: 0, right: 0, top: 120 + i * 230, textAlign: 'center', opacity: prog(f, (i === 2 ? o : r) + i * 3, 4) * (i === 2 ? 1 : 0.9),
      ...anton(210, i === 2 ? '#111' : 'rgba(17,17,17,.14)') }}>{t}</div>)}
    <Scribble w={760} at={o + 5} f={f} style={{ left: 160, top: 760 }} />
    <div style={{ position: 'absolute', left: 70, top: 1010, background: '#111', color: '#fff', fontFamily: 'Inter', fontWeight: 800, fontSize: 40, padding: '14px 26px', transform: 'rotate(-3deg)', ...pop(f, 589 - at) }}>features + benefits</div>
    <Cutout at={at} style={{ top: 560, left: 120 }} />
    <Grain o={0.1} />
  </AbsoluteFill>;
};

// 11 · wide shot as a printed photo: in a different way
const S11: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ background: '#E9E4D8' }}>
    <div style={{ position: 'absolute', left: 70, top: 220, width: 940, height: 1260, background: '#fff', padding: 28, paddingBottom: 140, transform: 'rotate(-2deg)', boxShadow: '0 30px 60px rgba(0,0,0,.3)', ...pop(f, 0, 9) }}>
      <div style={{ width: '100%', height: '100%', overflow: 'hidden' }}><Footage at={at} /></div>
      <div style={{ ...serif(70, '#222'), marginTop: 26, textAlign: 'center' }}>in a different capacity…</div>
    </div>
    <Tape x={420} y={190} r={3} w={220} />
    <Grain o={0.1} />
  </AbsoluteFill>;
};

// 12 · cutting mat with sticky notes: PICK & CHOOSE
const S12: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const p = 719 - at;
  const notes: [string, number, number, number, string, 'x' | 'o'][] = [
    ['price', 90, 1000, -6, '#FFE873', 'x'], ['story', 560, 980, 5, '#FF9EC4', 'o'], ['features', 110, 1330, 4, '#9EE7FF', 'o'], ['specs', 590, 1360, -5, '#B8F28A', 'x']];
  return <AbsoluteFill style={{ background: '#1F6B4B' }}>
    <AbsoluteFill style={{ backgroundImage: 'linear-gradient(rgba(255,255,255,.18) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.18) 2px,transparent 2px)', backgroundSize: '90px 90px' }} />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 170, textAlign: 'center', ...blurIn(f, p) }}><span style={{ ...anton(180, '#fff'), textShadow: extrude(12, '#0B3324'), whiteSpace: 'nowrap' }}>PICK & CHOOSE</span></div>
    <div style={{ position: 'absolute', left: 300, top: 480, width: 480, height: 440, background: '#fff', padding: 18, transform: 'rotate(-3deg)', boxShadow: '0 20px 40px rgba(0,0,0,.4)', ...pop(f, 0) }}>
      <div style={{ width: '100%', height: '100%', overflow: 'hidden' }}><Footage at={at} style={{ objectPosition: '50% 25%' }} /></div></div>
    <Tape x={450} y={455} r={-4} />
    {notes.map(([t, x, y, r, c, m], i) => { const a = 738 - at + i * 8; return (
      <div key={t} style={{ position: 'absolute', left: x, top: y, width: 400, height: 280, background: c, transform: `rotate(${r}deg)`, boxShadow: '0 14px 26px rgba(0,0,0,.35)', display: 'grid', placeItems: 'center', ...pop(f, a) }}>
        <div style={{ fontFamily: 'Caveat', fontSize: 100, color: '#222', position: 'relative' }}>{t}
          {m === 'x' ? <div style={{ position: 'absolute', left: -20, right: -20, top: '52%', height: 10, background: RED, borderRadius: 5, transform: `rotate(-6deg) scaleX(${prog(f, a + 8, 6)})`, transformOrigin: 'left' }} />
            : <svg style={{ position: 'absolute', left: -50, top: -30, overflow: 'visible' }} width={10} height={10}><ellipse cx={170} cy={90} rx={200} ry={85} fill="none" stroke="#0E8A3A" strokeWidth={8} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - prog(f, a + 8, 8)} /></svg>}
        </div></div>); })}
    <Grain o={0.1} /><Vig a={0.45} />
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

// 14 · payoff: guest cut out + clipped note REAL ESTATE
const S14: React.FC<SP> = ({ at }) => {
  const f = useCurrentFrame(); const r = 899 - at;
  return <AbsoluteFill style={{ background: '#F4F1EA' }}>
    <AbsoluteFill style={{ backgroundImage: 'linear-gradient(rgba(0,0,0,.05) 2px,transparent 2px)', backgroundSize: '100% 70px' }} />
    <div style={{ position: 'absolute', left: 70, top: 200, ...blurIn(f, 0) }}><span style={serif(100, '#222')}>and that's what I carry</span></div>
    <div style={{ position: 'absolute', left: 110, top: 400, transform: 'rotate(-4deg)', ...pop(f, r, 9) }}>
      <Paper style={{ position: 'relative', padding: '60px 70px' }}>
        <div style={serif(80, '#444')}>now into</div>
        <div style={{ ...anton(170, '#111'), whiteSpace: 'nowrap' }}>REAL ESTATE</div>
        <svg width={150} height={130} viewBox="0 0 150 130" style={{ position: 'absolute', right: 70, top: 40 }}>
          <path d="M15 65 L75 15 L135 65 M30 55 V120 H120 V55 M62 120 V85 H88 V120" fill="none" stroke={GREEN} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - prog(f, r + 6, 12)} />
        </svg>
      </Paper>
      <div style={{ position: 'absolute', left: 300, top: -40, width: 160, height: 80, background: '#151515', borderRadius: '10px 10px 4px 4px', boxShadow: '0 6px 10px rgba(0,0,0,.3)' }}>
        <div style={{ position: 'absolute', left: 30, top: -50, width: 100, height: 70, border: '8px solid #9A9A9A', borderBottom: 'none', borderRadius: '30px 30px 0 0' }} /></div>
    </div>
    <Cutout at={at} style={{ top: 640, left: 140 }} />
    <Grain o={0.08} />
  </AbsoluteFill>;
};

export const STORY: { id: number; in_f: number; out_f: number; C: React.FC<SP>; hold: number; title: string; caption?: 'hide' | 'nohero' | 'dark' }[] = [
  { id: 1, in_f: 0, out_f: 56, C: S1, hold: 50, title: 'Host asks: Win95 "question.exe" dialog types the question', caption: 'hide' },
  { id: 2, in_f: 56, out_f: 77, C: S2, hold: 74, title: 'SOCIAL SHOPPING: retro computer on a sky desktop, LIVE footage on screen', caption: 'hide' },
  { id: 3, in_f: 77, out_f: 133, C: S3, hold: 129, title: 'Guest laughs: "today?… looks like NOW" + green scribble', caption: 'nohero' },
  { id: 4, in_f: 133, out_f: 210, C: S4, hold: 200, title: 'Red beam: "in the age of SOCIAL", Whatnot + TikTok Shop tiles pop', caption: 'hide' },
  { id: 5, in_f: 210, out_f: 261, C: S5, hold: 255, title: 'Guest: "Have you seen this?" → torn paper "OH MY GOD"' },
  { id: 6, in_f: 261, out_f: 364, C: S6, hold: 355, title: 'Guest cut out on the sky: "ANOTHER LEVEL" extruded', caption: 'hide' },
  { id: 7, in_f: 364, out_f: 451, C: S7, hold: 440, title: 'Blue lockers: polaroid + sticky note "why don\'t we just START?"', caption: 'nohero' },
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
    {sc && sc.caption !== 'hide' && <Caption hideHero={sc.caption === 'nohero'} dark={sc.caption === 'dark'} y={sc.caption === 'dark' ? 1560 : 1560} />}
  </AbsoluteFill>;
};
