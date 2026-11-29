// Talking-head graphics (Acts 1, 2, 4). All frames are absolute composition frames.
import React from 'react';
import {Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {C, GLASS} from './theme';
import {back, cl, DrawPath, easeInOut, easeOut, glassPop, InkLine, pop, prog, ScriptPixels, wordIn, zoomDropIn} from './fx';

const A = (s: React.CSSProperties): React.CSSProperties => ({position: 'absolute', ...s});

/* ---------------- Act 1 ---------------- */

/** ⚠ HOT TAKE chip: zoom drop-in f2, leaves f14–20. */
export const HotTake: React.FC = () => {
  const f = useCurrentFrame();
  if (f > 21) return null;
  const out = prog(f, 14, 20, (t) => t * t);
  return (
    <div style={A({left: 40, top: 70, transformOrigin: '20% 50%', transform: `scale(${1 - out})`})}>
      <div style={{...zoomDropIn(f, 2, {dx: -60, dy: -90, rot: -4}), padding: '12px 26px', borderRadius: 999, background: C.amber, color: C.ink,
        fontWeight: 800, fontSize: 34, letterSpacing: 1, boxShadow: '0 0 26px rgba(244,166,74,.7)', whiteSpace: 'nowrap'}}>⚠ HOT TAKE</div>
    </div>
  );
};

/** Lilac glass thought bubble on "think" (f18), dots pulse, pops out f40–46. */
export const ThoughtBubble: React.FC = () => {
  const f = useCurrentFrame();
  const at = 18;
  if (f < at || f > 46) return null;
  const outS = interpolate(f, [40, 43, 46], [1, 1.15, 0], cl);
  const dot = (k: number, c: string) => {
    const ph = ((f - at - k * 8) % 24 + 24) % 24;
    const o = ph < 8 ? 1 : 0.4;
    return <i key={k} style={{display: 'inline-block', width: 22, height: 22, borderRadius: '50%', margin: '0 7px', background: c, boxShadow: `0 0 10px ${c}`,
      opacity: o, transform: `translateY(${ph < 8 ? -4 : 0}px)`}} />;
  };
  return (
    <div style={A({left: 0, top: 0, transform: `scale(${outS})`, transformOrigin: '200px 150px'})}>
      <div style={{...GLASS, left: 70, top: 70, width: 290, height: 150, borderRadius: 75, display: 'flex', alignItems: 'center', justifyContent: 'center', ...glassPop(f, at, 12)}}>
        {dot(0, C.ivory)}{dot(1, C.ivory)}{dot(2, C.cyan)}
      </div>
      <div style={{...GLASS, left: 300, top: 226, width: 46, height: 46, borderRadius: '50%', ...pop(f, at + 3, 10)}} />
      <div style={{...GLASS, left: 350, top: 276, width: 24, height: 24, borderRadius: '50%', ...pop(f, at + 6, 10)}} />
    </div>
  );
};

/** One Scripts-style title word: ink line, slide from −90 px with blur, motion ghost collapsing, pixel clusters. */
const TitleWord: React.FC<{text: string; at: number; x: number; y: number; size: number}> = ({text, at, x, y, size}) => {
  const f = useCurrentFrame();
  if (f < at - 6) return null;
  const p = prog(f, at, at + 15);
  const g = prog(f, at, at + 26);
  const drift = Math.sin((f - at) / 18) * 3;
  const base: React.CSSProperties = {position: 'absolute', left: x, top: y, fontWeight: 780, fontSize: size, letterSpacing: -14, lineHeight: 0.86, color: C.cyan, whiteSpace: 'nowrap'};
  return (
    <>
      <InkLine x={x + size * 0.3} y={y} at={at} h={160} />
      {f >= at ? (
        <>
          <div style={{...base, transform: `translateX(${-90 * (1 - p) + 60 - 42 * g}px)`, opacity: (0.55 - 0.3 * g) * interpolate(f, [at + 20, at + 30], [1, 0], cl),
            filter: 'blur(6px)'}}>{text}</div>
          <div style={{...base, transform: `translate(${-90 * (1 - p)}px, ${drift}px)`, filter: `blur(${16 * (1 - p)}px)`, opacity: interpolate(f, [at, at + 3], [0, 1], cl),
            textShadow: '0 4px 0 rgba(26,20,40,.35),0 8px 26px rgba(26,20,40,.45)'}}>{text}</div>
        </>
      ) : null}
      <ScriptPixels at={at} x={x} y={y} w={text.length * size * 0.56} h={size * 0.8} seed={`t${at}`} size={Math.round(size * 0.13)} life={30} glow
        anchors={[[-0.05, 0.9], [0.02, 1.05], [0.96, -0.12], [1.0, 0.1]]} />
    </>
  );
};

/** PART-TIME / JOB title — behind the head (mounted under the speaker cut-out). Slashed f67, drains, drops away f78–90. */
export const TitleBehind: React.FC = () => {
  const f = useCurrentFrame();
  if (f < 28 || f > 92) return null;
  const drain = prog(f, 67, 75);
  const fall = prog(f, 78, 90, (t) => t * t);
  return (
    <div style={A({inset: 0, filter: `saturate(${1 - 0.7 * drain}) brightness(${1 - 0.15 * drain}) blur(${10 * fall}px)`,
      transform: `translateY(${60 * fall}px) rotate(${4 * fall}deg)`, transformOrigin: '300px 300px', opacity: 1 - fall})}>
      <div style={A({left: 130, top: 22, fontSize: 44, fontWeight: 650, color: C.ink, textShadow: '0 0 10px rgba(243,232,184,.9),0 0 22px rgba(243,232,184,.7)', ...wordIn(f, 30)})}>getting</div>
      <div style={A({left: 850, top: 22, fontSize: 44, fontWeight: 650, color: C.ink, textShadow: '0 0 10px rgba(243,232,184,.9),0 0 22px rgba(243,232,184,.7)', ...wordIn(f, 37)})}>that</div>
      <div style={A({left: 74, top: 108, width: 26, height: 26, border: `3px solid ${C.ivory}`, ...pop(f, 46, 8)})} />
      <TitleWord text="PART-TIME" at={43} x={112} y={64} size={160} />
      <TitleWord text="JOB" at={57} x={370} y={174} size={240} />
    </div>
  );
};

/** Amber slash through the title on "when" (f67). Drawn in front of the head. */
export const Slash: React.FC = () => {
  const f = useCurrentFrame();
  if (f < 67 || f > 92) return null;
  const fall = prog(f, 78, 90, (t) => t * t);
  return (
    <div style={A({inset: 0, opacity: 1 - fall, transform: `translateY(${60 * fall}px)`})}>
      <DrawPath d="M60 274 L 1010 94" a={67} b={75} w={22} color={C.amber} glow={`drop-shadow(0 0 10px ${C.amber}) drop-shadow(0 0 26px rgba(244,166,74,.7))`} />
    </div>
  );
};

const Clock = () => (
  <svg width={64} height={64} viewBox="0 0 64 64"><circle cx={32} cy={32} r={26} fill="none" stroke={C.ivory} strokeWidth={5} />
    <path d="M32 16v17l11 7" stroke={C.amber} strokeWidth={5} fill="none" strokeLinecap="round" /></svg>
);
const Chip: React.FC<{t: string; c?: string}> = ({t, c = C.lav}) => (
  <span style={{display: 'inline-block', padding: '6px 16px', borderRadius: 999, background: 'rgba(26,20,40,.85)', border: `1.5px solid ${c}`, color: C.ivory,
    fontSize: 22, fontWeight: 600, marginRight: 8}}>{t}</span>
);

/** "Part-time job" listing card: drops f47, slow bar crawls, NOPE stamp f69, drains + falls f78–90. */
export const JobCard: React.FC = () => {
  const f = useCurrentFrame();
  if (f < 47 || f > 92) return null;
  const drain = prog(f, 69, 78);
  const fall = prog(f, 78, 90, (t) => t * t);
  const bar = 12 * prog(f, 52, 90, (t) => t);
  const st = interpolate(f, [69, 73, 75], [1.6, 0.95, 1], cl);
  return (
    <div style={A({left: 40, top: 1090, width: 430, height: 250, transform: `translateY(${90 * fall}px) rotate(${-8 * fall}deg)`, opacity: 1 - fall * 0.8,
      filter: `saturate(${1 - 0.8 * drain}) brightness(${1 - 0.3 * drain})`})}>
      <div style={{...GLASS, left: 0, top: 0, width: 430, height: 250, borderRadius: 44, overflow: 'visible', ...zoomDropIn(f, 47, {dx: -80, dy: -120, rot: 0})}}>
        <div style={A({left: 26, top: 26, width: 84, height: 84, borderRadius: 24, background: 'rgba(185,154,203,.25)', display: 'flex', alignItems: 'center', justifyContent: 'center'})}><Clock /></div>
        <div style={A({left: 126, top: 30, fontWeight: 700, fontSize: 34, color: C.ivory})}>Part-time job</div>
        <div style={A({left: 126, top: 74, fontSize: 22, color: C.lilac})}>Hiring now · apply today</div>
        <div style={A({left: 26, top: 132})}><Chip t="Nights" /><Chip t="Weekends" /></div>
        <div style={A({left: 26, top: 198, width: 378, height: 12, borderRadius: 6, background: 'rgba(185,154,203,.2)'})}>
          <div style={{width: `${bar}%`, height: '100%', borderRadius: 6, background: C.lav}} />
        </div>
        <div style={A({left: 26, top: 216, fontSize: 18, color: C.lav})}>slow progress…</div>
        {f >= 69 ? (
          <div style={A({right: -18, top: 44, transform: `rotate(-12deg) scale(${st})`, opacity: interpolate(f, [69, 71], [0, 1], cl), padding: '6px 22px',
            border: `5px solid ${C.amber}`, color: C.amber, fontWeight: 900, fontSize: 46, letterSpacing: 4, borderRadius: 14,
            boxShadow: '0 0 18px rgba(244,166,74,.6)', textShadow: '0 0 10px rgba(244,166,74,.6)'})}>NOPE</div>
        ) : null}
      </div>
    </div>
  );
};

/* ---------------- Act 2 ---------------- */

const ORDERS = [
  {born: 96, t: 'Sold out — restock?', ago: '5 min ago'},
  {born: 102, t: 'New order', ago: '2 min ago'},
  {born: 108, t: 'New order', ago: 'just now'},
];

/** "New order" notifications stacking on the chest (newest on top). */
export const Orders: React.FC = () => {
  const f = useCurrentFrame();
  if (f < 96 || f > 128) return null;
  const out = prog(f, 114, 124, (t) => t * t);
  return (
    <div style={A({inset: 0, transform: `translateX(${-520 * out}px)`, opacity: 1 - out})}>
      {ORDERS.map((o, i) => {
        if (f < o.born) return null;
        const slot = ORDERS.slice(i + 1).reduce((s, n) => s + prog(f, n.born, n.born + 8), 0);
        const inP = prog(f, o.born, o.born + 12);
        const sc = (1 - 0.04 * slot) * 0.82;
        return (
          <div key={i} style={{...GLASS, left: 40 + slot * 10, top: 1046 + slot * 84, width: 400, height: 88, borderRadius: 30, transformOrigin: 'left top',
            transform: `translateX(${-460 * (1 - inP)}px) scale(${sc})`, opacity: (1 - 0.18 * slot) * interpolate(f, [o.born, o.born + 4], [0, 1], cl),
            display: 'flex', alignItems: 'center', gap: 16, padding: '0 20px', zIndex: 10 - Math.round(slot)}}>
            <div style={{width: 52, height: 52, borderRadius: 16, background: `linear-gradient(160deg,${C.cyan},#0D6E8A)`, boxShadow: `0 0 14px ${C.cyan}`,
              display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 30}}>🛒</div>
            <div><div style={{fontWeight: 700, fontSize: 28, color: C.ivory}}>{o.t}</div><div style={{fontSize: 20, color: C.lilac}}>Slime shop · {o.ago}</div></div>
          </div>
        );
      })}
    </div>
  );
};

const Spark: React.FC<{x: number; y: number; s: number; at: number}> = ({x, y, s, at}) => {
  const f = useCurrentFrame();
  if (f < at || f > at + 30) return null;
  const sc = interpolate(f, [at, at + 5, at + 12, at + 30], [0, 1, 0.6, 0], cl);
  return (
    <svg width={2 * s} height={2 * s} viewBox="-10 -10 20 20" style={A({left: x - s, top: y - s, transform: `scale(${sc}) rotate(${(f - at) * 2}deg)`,
      filter: `drop-shadow(0 0 8px ${C.cyan}) drop-shadow(0 0 3px #fff)`})}>
      <path d="M0-10C1-2 2-1 10 0 2 1 1 2 0 10-1 2-2 1-10 0-2-1-1-2 0-10Z" fill={C.ivory} />
    </svg>
  );
};
export const Sparkles: React.FC = () => (
  <>
    <Spark x={1000} y={300} s={26} at={106} /><Spark x={690} y={520} s={18} at={109} />
    <Spark x={1020} y={900} s={22} at={112} /><Spark x={720} y={1180} s={16} at={115} />
  </>
);

/* ---------------- Act 4 ---------------- */

/** 28-day calendar + M4 fund bar + Day 28 circle + tiny M4 parking. f190–233. */
export const Calendar: React.FC = () => {
  const f = useCurrentFrame();
  if (f < 190 || f > 234) return null;
  const fund = prog(f, 192, 202, easeInOut);
  const out = prog(f, 223, 233, (t) => t * t);
  const car = prog(f, 204, 216);
  const cells = Array.from({length: 28}, (_, i) => {
    const n = i + 1;
    const r = Math.floor(i / 7), c = i % 7;
    const x = 26 + c * 58, y = 128 + r * 58;
    const at = 192 + i * 0.8;
    const sc = interpolate(f, [at, at + 4, at + 7], [0, 1.1, 1], cl);
    const lit = f >= at + 3;
    if (n === 28 && f >= 202) {
      const s28 = interpolate(f, [202, 206, 210], [1, 1.22, 1.12], cl);
      return <div key={n} style={A({left: x - 4, top: y - 4, width: 56, height: 56, borderRadius: 16, background: C.amber, color: C.ink, fontWeight: 800, fontSize: 26,
        display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: `0 0 22px ${C.amber}`, transform: `scale(${s28})`})}>28</div>;
    }
    return <div key={n} style={A({left: x, top: y, width: 48, height: 48, borderRadius: 13, transform: `scale(${sc})`,
      background: lit ? `linear-gradient(160deg,${C.lilac},${C.lav})` : 'rgba(185,154,203,.12)', color: lit ? C.ink : 'rgba(243,232,184,.35)',
      fontSize: 20, fontWeight: 600, display: 'flex', alignItems: 'center', justifyContent: 'center'})}>{n}</div>;
  });
  const cx = 26 + 6 * 58 - 18, cy = 128 + 3 * 58 - 18;
  return (
    <div style={A({left: 40, top: 1098, transformOrigin: '0 0', transform: `scale(${0.86 * (1 - 0.1 * out)})`, opacity: 1 - out, filter: out ? `blur(${10 * out}px)` : undefined})}>
      <div style={{...GLASS, left: 0, top: 0, width: 460, height: 380, overflow: 'visible', ...glassPop(f, 190, 12)}}>
        <div style={A({left: 28, top: 30, fontWeight: 700, fontSize: 40, color: C.ivory, letterSpacing: -1})}>Day 1 → 28</div>
        <div style={A({left: 28, top: 80, width: 400})}>
          <div style={{display: 'flex', justifyContent: 'space-between', fontSize: 18, fontWeight: 700, letterSpacing: 1}}>
            <span style={{color: C.cyan}}>● M4 FUND</span><span style={{color: C.amber}}>{Math.round(fund * 100)}%</span>
          </div>
          <div style={{marginTop: 4, height: 10, borderRadius: 5, background: 'rgba(185,154,203,.25)'}}>
            <div style={{width: `${fund * 100}%`, height: '100%', borderRadius: 5, background: `linear-gradient(90deg,${C.lav},${C.cyan},${C.amber})`, boxShadow: `0 0 10px ${C.cyan}`}} />
          </div>
        </div>
        {cells}
        <svg width={84} height={84} style={A({left: cx, top: cy, overflow: 'visible'})}>
          <path d="M42 4 C 76 2, 84 40, 74 62 C 62 84, 18 84, 8 58 C 0 34, 14 8, 50 6" pathLength={1} fill="none" stroke={C.ivory} strokeWidth={5} strokeLinecap="round"
            strokeDasharray={`${prog(f, 203, 213, easeInOut)} 2`} style={{filter: `drop-shadow(0 0 6px ${C.cyan})`}} />
        </svg>
        {f >= 204 ? (
          <Img src={staticFile('bmw_m4_cutout.png')} style={A({left: 420 + 320 * (1 - car), top: 228, width: 200, opacity: interpolate(f, [204, 207], [0, 1], cl),
            transform: `rotate(${-6 * (1 - car)}deg)`, filter: 'drop-shadow(0 10px 14px rgba(0,0,0,.6))'})} />
        ) : null}
      </div>
    </div>
  );
};

/** Locked "28-day plan" checklist: slides down f236, ticks f243/264/272, folds into a STEP 1 pill f278–286 (or stays, for the fade ending). */
export const PlanCard: React.FC<{fold: boolean}> = ({fold}) => {
  const f = useCurrentFrame();
  if (f < 236) return null;
  const inP = prog(f, 236, 252);
  const over = interpolate(f, [248, 254, 263], [0, 1, 0], cl);
  const m = fold ? prog(f, 278, 286, easeInOut) : 0;
  const ticks = [243, 264, 272];
  const rows = [0, 1, 2].map((i) => {
    const ok = f >= ticks[i];
    const tp = interpolate(f, [ticks[i], ticks[i] + 3, ticks[i] + 6], [0.6, 1.2, 1], cl);
    return (
      <div key={i} style={{display: 'flex', alignItems: 'center', gap: 18, marginTop: 16}}>
        <div style={{width: 40, height: 40, borderRadius: 12, background: ok ? C.cyan : 'rgba(185,154,203,.2)', display: 'flex', alignItems: 'center', justifyContent: 'center',
          color: '#fff', fontWeight: 900, fontSize: 26, boxShadow: ok ? `0 0 12px ${C.cyan}` : 'none', transform: ok ? `scale(${tp})` : undefined}}>{ok ? '✓' : '🔒'}</div>
        <div style={{fontSize: 22, color: C.lilac, width: 72}}>Step {i + 1}</div>
        <div style={{height: 18, borderRadius: 9, width: [230, 190, 250][i], background: 'linear-gradient(90deg,rgba(243,232,184,.55),rgba(185,154,203,.35))', filter: 'blur(3px)'}} />
      </div>
    );
  });
  const tagO = 0.55 + 0.45 * Math.abs(Math.sin(f / 6));
  // morph: card 470×248 → pill 250×92 at the same top-left
  const w = 470 + (250 - 470) * m, h = 248 + (92 - 248) * m, r = 44 + (46 - 44) * m;
  return (
    <div style={A({left: 40, top: 40, transform: `translateY(${-320 * (1 - inP) + 14 * over}px)`, opacity: interpolate(f, [236, 240], [0, 1], cl)})}>
      <div style={{...GLASS, left: 0, top: 0, width: w, height: h, borderRadius: r, padding: m < 1 ? '24px 28px' : 0,
        background: m > 0 ? `linear-gradient(165deg,rgba(52,40,82,${0.92 * (1 - m)}),${C.ink})` : GLASS.background, border: `2px solid ${m > 0.5 ? C.cyan : 'rgba(185,154,203,.8)'}`,
        boxShadow: m > 0.5 ? '0 0 24px rgba(21,156,194,.5)' : GLASS.boxShadow}}>
        <div style={{opacity: 1 - prog(f, 278, 282) * (fold ? 1 : 0)}}>
          <div style={{fontWeight: 700, fontSize: 30, color: C.ivory, whiteSpace: 'nowrap'}}>The 28-day plan
            <span style={{fontSize: 20, color: C.cyan, fontWeight: 600, marginLeft: 8, opacity: tagO}}>● revealing next</span></div>
          {rows}
        </div>
        {fold && f >= 281 ? (
          <div style={A({inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 800, fontSize: 52, color: C.ivory, letterSpacing: 2,
            opacity: interpolate(f, [281, 284], [0, 1], cl)})}>
            {'STEP 1'.slice(0, Math.min(6, Math.max(1, Math.round((f - 280) * 1.5))))}
            <i style={{display: 'inline-block', width: 4, height: 40, background: '#fff', marginLeft: 8, boxShadow: `0 0 10px #fff,0 0 20px ${C.cyan}`, opacity: f % 10 < 6 ? 1 : 0.2}} />
          </div>
        ) : null}
      </div>
    </div>
  );
};

/** Inset edge flash (2 f up, 12 f down). */
export const EdgeFlash: React.FC<{at: number; color?: string}> = ({at, color = 'rgba(244,166,74,.5)'}) => {
  const f = useCurrentFrame();
  if (f < at || f > at + 14) return null;
  const o = interpolate(f, [at, at + 2, at + 14], [0, 1, 0], cl);
  return <div style={A({inset: 0, boxShadow: `inset 0 0 160px 40px ${color}`, opacity: o})} />;
};

export {back, easeOut};
