// Act 3: lavender explainer world, beam reveal, M4 photo card (placeholder → comet → develop), ribbon, glint, gold key. f118–187.
import React from 'react';
import {AbsoluteFill, Img, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import {C} from './theme';
import {cl, DrawPath, easeInOut, easeOut, glassPop, prog, zoomDropIn} from './fx';

const A = (s: React.CSSProperties): React.CSSProperties => ({position: 'absolute', ...s});

export const World: React.FC = () => {
  const f = useCurrentFrame();
  const t = f - 118;
  const parts = Array.from({length: 46}, (_, i) => {
    const x = random(`px${i}`) * 1080, y0 = random(`py${i}`) * 1920, s = 3 + Math.floor(random(`ps${i}`) * 4);
    const col = [C.ivory, C.lilac, C.cyan][i % 3];
    const y = ((y0 - t * (1 + random(`pv${i}`) * 2)) % 1920 + 1920) % 1920;
    return <div key={i} style={A({left: x, top: y, width: s, height: s, borderRadius: '50%', background: col, opacity: 0.25 + 0.45 * random(`po${i}`), boxShadow: `0 0 8px ${col}`})} />;
  });
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: `radial-gradient(90% 60% at 50% 40%,#2A2142,${C.ink} 70%)`}} />
      <AbsoluteFill style={{background: `radial-gradient(38% 26% at ${22 + 4 * Math.sin(t / 30)}% ${30 + 3 * Math.cos(t / 40)}%,rgba(185,154,203,.55),transparent 70%),
        radial-gradient(34% 22% at ${82 - 4 * Math.sin(t / 35)}% ${62 + 3 * Math.sin(t / 25)}%,rgba(21,156,194,.45),transparent 70%),
        radial-gradient(40% 20% at 50% 92%,rgba(243,232,184,.18),transparent 70%)`}} />
      <AbsoluteFill style={{backgroundImage: 'linear-gradient(rgba(243,232,184,.06) 1px,transparent 1px),linear-gradient(90deg,rgba(243,232,184,.06) 1px,transparent 1px)',
        backgroundSize: '72px 72px', WebkitMaskImage: 'radial-gradient(60% 45% at 50% 45%,#000,transparent)'}} />
      {parts}
    </AbsoluteFill>
  );
};

const Stars: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <div style={{fontSize: 42, letterSpacing: 8, marginTop: 16}}>
      {[0, 1, 2, 3, 4].map((k) => {
        const at = 160 + k * 2;
        const s = interpolate(f, [at, at + 4, at + 7], [0, 1.3, 1], cl);
        return <span key={k} style={{display: 'inline-block', color: C.amber, textShadow: `0 0 10px ${C.amber}`, transform: `scale(${s})`}}>★</span>;
      })}
    </div>
  );
};

/** The goal card. x=240, y=380, w=600. Placeholder pops f140, develops on "BMW" f154. */
const CARD = {x: 240, y: 380, w: 600};
const GoalCard: React.FC = () => {
  const f = useCurrentFrame();
  if (f < 128) return null;
  const {x, y, w} = CARD;
  const white = interpolate(f, [146, 154, 162], [0, 1, 0], cl);
  const real = interpolate(f, [154, 156], [0, 1], cl);
  const flash = interpolate(f, [154, 155, 162], [0, 1, 0], cl);
  const carS = interpolate(f, [154, 159, 163], [0.6, 1.06, 1], cl);
  const bob = Math.sin((f - 128) / 18) * 4;
  return (
    <div style={A({left: x, top: y + bob, width: w, ...glassPop(f, 128, 12)})}>
      <div style={{height: Math.round(w * 0.62), borderRadius: '56px 56px 0 0', background: `linear-gradient(170deg,${C.ivory},${C.butter} 60%,${C.amber})`,
        border: '2px solid rgba(243,232,184,.8)', borderBottom: 0}} />
      <div style={{background: 'linear-gradient(180deg,#2B2245,#1A1428)', padding: '34px 40px 40px', textAlign: 'center', borderRadius: '0 0 56px 56px',
        border: '2px solid rgba(243,232,184,.8)', borderTop: 0, boxShadow: '0 40px 90px rgba(0,0,0,.6),0 0 40px rgba(21,156,194,.35)'}}>
        <div style={{position: 'relative'}}>
          <div style={{opacity: real}}>
            <div style={{fontWeight: 800, fontStyle: 'italic', fontSize: 96, letterSpacing: -4, color: C.ivory, lineHeight: 1}}>BMW M4</div>
            <div style={{fontSize: 30, color: C.lilac, marginTop: 10}}>Goal car · 28-day plan</div>
          </div>
          {real < 1 ? (
            <div style={{position: 'absolute', inset: 0, opacity: 1 - real, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18, paddingTop: 14}}>
              <div style={{width: 330, height: 64, borderRadius: 18, background: `linear-gradient(90deg,rgba(185,154,203,.25),rgba(243,232,184,${0.25 + 0.2 * Math.abs(Math.sin(f / 5))}),rgba(185,154,203,.25))`, filter: 'blur(2px)'}} />
              <div style={{width: 260, height: 24, borderRadius: 12, background: 'rgba(185,154,203,.25)', filter: 'blur(2px)'}} />
            </div>
          ) : null}
        </div>
        <Stars />
      </div>
      {f >= 154 ? (
        <Img src={staticFile('bmw_m4_cutout.png')} style={A({left: -70, top: Math.round(w * 0.05), width: w + 140, transform: `scale(${carS})`, transformOrigin: '50% 70%',
          filter: 'drop-shadow(0 26px 22px rgba(26,20,40,.55))'})} />
      ) : null}
      <div style={A({left: 0, top: 0, right: 0, bottom: 0, borderRadius: 56, background: '#fff', opacity: white, boxShadow: `0 0 ${80 * (white + flash)}px rgba(255,255,255,${0.8 * Math.max(white, flash)})`})} />
    </div>
  );
};

const GhostCard: React.FC<{x: number; ph: number}> = ({x, ph}) => {
  const f = useCurrentFrame();
  if (f < 150) return null;
  return (
    <div style={A({left: x, top: 560 + Math.sin((f + ph) / 22) * 8, width: 460, height: 560, borderRadius: 56, overflow: 'hidden', filter: 'blur(10px)',
      opacity: 0.45 * interpolate(f, [150, 160], [0, 1], cl), transform: `rotate(${x < 0 ? -6 : 6}deg)`, border: '2px solid rgba(243,232,184,.6)'})}>
      <div style={{height: 285, background: `linear-gradient(170deg,${C.ivory},${C.butter} 60%,${C.amber})`}} />
      <div style={{height: 275, background: C.ink}} />
    </div>
  );
};

/** Comet: white head + lilac tail arcing from bottom-right onto the card's top-right corner, f146–154. */
const Comet: React.FC = () => {
  const f = useCurrentFrame();
  if (f < 146 || f > 158) return null;
  const d = 'M980 1500 Q 1160 900 820 400';
  const p = prog(f, 146, 154, easeInOut);
  return (
    <svg width={1080} height={1920} style={A({inset: 0, overflow: 'visible', opacity: interpolate(f, [154, 158], [1, 0], cl)})}>
      <path d={d} pathLength={1} fill="none" stroke={C.lilac} strokeWidth={7} strokeLinecap="round" strokeDasharray={`0.35 2`} strokeDashoffset={-(p - 0.35)}
        style={{filter: `drop-shadow(0 0 10px ${C.lilac})`}} />
      <path d={d} pathLength={1} fill="none" stroke="#fff" strokeWidth={20} strokeLinecap="round" strokeDasharray={`0.001 2`} strokeDashoffset={-p}
        style={{filter: `drop-shadow(0 0 16px #fff) drop-shadow(0 0 30px ${C.cyan})`}} />
    </svg>
  );
};

/** Headlight glint on "M4" (f166): 2 f up, 10 f down. */
const Glint: React.FC = () => {
  const f = useCurrentFrame();
  if (f < 166 || f > 178) return null;
  const o = interpolate(f, [166, 168, 178], [0, 1, 0], cl);
  return (
    <>
      {[[661, 610], [884, 588]].map(([x, y], i) => (
        <React.Fragment key={i}>
          <div style={A({left: x - 90, top: y - 90, width: 180, height: 180, opacity: o, mixBlendMode: 'screen',
            background: 'radial-gradient(circle,#fff 0,rgba(21,156,194,.8) 12%,transparent 60%)'})} />
          <div style={A({left: x - 160, top: y - 3, width: 320, height: 6, opacity: o, background: 'linear-gradient(90deg,transparent,#fff,transparent)', filter: 'blur(1px)'})} />
        </React.Fragment>
      ))}
    </>
  );
};

const KeySvg: React.FC = () => (
  <svg width={230} height={230} viewBox="0 0 100 100" style={{filter: 'drop-shadow(0 0 14px rgba(244,166,74,.8)) drop-shadow(0 10px 14px rgba(0,0,0,.5))'}}>
    <defs><linearGradient id="kg2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#FFF8DE" /><stop offset=".45" stopColor={C.butter} /><stop offset="1" stopColor={C.amber} /></linearGradient></defs>
    <circle cx={30} cy={30} r={20} fill="url(#kg2)" /><circle cx={30} cy={30} r={8} fill={C.ink} />
    <rect x={42} y={26} width={48} height={9} rx={3} fill="url(#kg2)" /><rect x={72} y={35} width={7} height={12} rx={2} fill="url(#kg2)" /><rect x={83} y={35} width={7} height={9} rx={2} fill="url(#kg2)" />
  </svg>
);

/** Gold key drops in f170 on an orbit arc; floats. */
const GoldKey: React.FC = () => {
  const f = useCurrentFrame();
  if (f < 168) return null;
  const P0 = [690, 1262], P1 = [1130, 1262], P2 = [1040, 985];
  const arc = `M${P0[0]} ${P0[1]} Q ${P1[0]} ${P1[1]} ${P2[0]} ${P2[1]}`;
  const t = prog(f, 172, 186, easeInOut);
  const q = (i: number) => (1 - t) * (1 - t) * P0[i] + 2 * (1 - t) * t * P1[i] + t * t * P2[i];
  return (
    <>
      <DrawPath d={arc} a={170} b={184} w={3} color={C.ivory} opacity={0.7} glow="none" />
      {f >= 172 ? <div style={A({left: q(0) - 8, top: q(1) - 8, width: 16, height: 16, borderRadius: '50%', background: '#fff', boxShadow: `0 0 10px ${C.cyan},0 0 20px ${C.cyan}`})} /> : null}
      <div style={A({left: 770, top: 1000 + Math.sin((f - 170) / 14) * 6, transform: 'rotate(-28deg)'})}>
        <div style={zoomDropIn(f, 170, {dx: 0, dy: -240, rot: 0})}><KeySvg /></div>
      </div>
    </>
  );
};

/** The whole explainer scene with a slow world push. */
export const Explainer: React.FC = () => {
  const f = useCurrentFrame();
  const push = 1 + 0.04 * prog(f, 118, 187, (t) => t);
  return (
    <AbsoluteFill style={{transform: `scale(${push})`, transformOrigin: '540px 820px'}}>
      <World />
      <GhostCard x={-170} ph={0} />
      <GhostCard x={790} ph={40} />
      <GoalCard />
      <Comet />
      <Glint />
      <GoldKey />
    </AbsoluteFill>
  );
};

/** Light-beam cone reveal from a ring pivot at (90,150): 0° → 230° over 20 f; edges glow. */
export const BeamReveal: React.FC<{at: number; children: React.ReactNode}> = ({at, children}) => {
  const f = useCurrentFrame();
  const p = prog(f, at, at + 20, easeOut);
  const a0 = -12, sweep = 4 + 226 * p;
  const pts: string[] = ['90px 150px'];
  for (let k = 0; k <= 24; k++) {
    const a = ((a0 + (sweep * k) / 24) * Math.PI) / 180;
    pts.push(`${(90 + 3200 * Math.cos(a)).toFixed(0)}px ${(150 + 3200 * Math.sin(a)).toFixed(0)}px`);
  }
  const edge = (deg: number) => {
    const a = (deg * Math.PI) / 180;
    return <line x1={90} y1={150} x2={90 + 3200 * Math.cos(a)} y2={150 + 3200 * Math.sin(a)} stroke={C.ivory} strokeWidth={22} opacity={0.9 * (1 - p * 0.6)} style={{filter: 'blur(10px)'}} />;
  };
  const flash = interpolate(f, [at, at + 1, at + 3], [0.8, 0.5, 0], cl);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{clipPath: p >= 1 ? undefined : `polygon(${pts.join(',')})`}}>{children}</AbsoluteFill>
      {p < 1 ? (
        <svg width={1080} height={1920} style={A({inset: 0})}>
          {edge(a0)}{edge(a0 + sweep)}
          <circle cx={90} cy={150} r={22} fill="none" stroke={C.ivory} strokeWidth={5} style={{filter: `drop-shadow(0 0 10px ${C.cyan})`}} />
        </svg>
      ) : null}
      <AbsoluteFill style={{background: '#fff', opacity: flash}} />
    </AbsoluteFill>
  );
};
