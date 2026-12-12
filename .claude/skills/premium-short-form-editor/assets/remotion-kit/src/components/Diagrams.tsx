import React from 'react';
import { interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { Theme } from '../theme';
import { clamp, prog } from '../timing';
import { Easing } from 'remotion';

const inout = Easing.inOut(Easing.cubic);

/** Trim-path draw-on for any SVG path (6-40 f in the references). Uses pathLength=1. */
export const DrawPath: React.FC<{ d: string; at: number; dur?: number; stroke: string; width?: number; fill?: string }> = ({ d, at, dur = 18, stroke, width = 3, fill = 'none' }) => {
  const f = useCurrentFrame(); const p = prog(f, at, dur, inout);
  return <path d={d} pathLength={1} stroke={stroke} strokeWidth={width} fill={fill} strokeLinecap="round" strokeLinejoin="round"
    strokeDasharray="1 1" strokeDashoffset={1 - p} opacity={f >= at ? 1 : 0} />;
};

const circlePath = (cx: number, cy: number, r: number) => `M ${cx} ${cy - r} a ${r} ${r} 0 1 1 0 ${2 * r} a ${r} ${r} 0 1 1 0 ${-2 * r}`;

/**
 * Two-set Venn that builds with the explanation (V12): circle A draws at aAt, B at bAt,
 * each gets a dot-hatch fill, then the overlap lens fills solid accent at lensAt with the hero word in it.
 */
export const Venn: React.FC<{ theme: Theme; aAt: number; bAt: number; lensAt: number; aLabel?: string; bLabel?: string; lens?: string }> = ({ theme, aAt, bAt, lensAt, aLabel, bLabel, lens }) => {
  const f = useCurrentFrame(); const { width, height } = useVideoConfig();
  const r = width * 0.26, cy = height * 0.5, ax = width * 0.38, bx = width * 0.62;
  const lensP = prog(f, lensAt, 10);
  const fillA = prog(f, aAt + 10, 12), fillB = prog(f, bAt + 10, 12);
  return (
    <svg width={width} height={height} style={{ position: 'absolute' }}>
      <defs>
        <pattern id="dots" width={12} height={12} patternUnits="userSpaceOnUse"><circle cx={6} cy={6} r={1.6} fill={theme.ink} opacity={0.45} /></pattern>
        <clipPath id="ca"><circle cx={ax} cy={cy} r={r} /></clipPath>
      </defs>
      <circle cx={ax} cy={cy} r={r} fill="url(#dots)" opacity={fillA} />
      <circle cx={bx} cy={cy} r={r} fill="url(#dots)" opacity={fillB} />
      <circle cx={bx} cy={cy} r={r} fill={theme.accent} clipPath="url(#ca)" opacity={lensP} />
      <DrawPath d={circlePath(ax, cy, r)} at={aAt} dur={12} stroke={theme.accent} width={4} />
      <DrawPath d={circlePath(bx, cy, r)} at={bAt} dur={12} stroke={theme.ink} width={4} />
      {aLabel && <text x={ax - r * 0.55} y={cy} fill={theme.ink} fontFamily="Instrument Serif" fontStyle="italic" fontSize={width * 0.04} opacity={fillA}>{aLabel}</text>}
      {bLabel && <text x={bx + r * 0.15} y={cy} fill={theme.ink} fontFamily="Instrument Serif" fontStyle="italic" fontSize={width * 0.04} opacity={fillB}>{bLabel}</text>}
      {lens && <text x={width / 2} y={cy + width * 0.02} textAnchor="middle" fill={theme.base} fontFamily="Instrument Serif" fontStyle="italic"
        fontSize={width * 0.06} opacity={lensP}>{lens}</text>}
    </svg>
  );
};

/**
 * Line chart that draws on over `dur`, with event markers that drop in on their spoken frame
 * and a pulsing end dot (V09 resting heart rate with MEAL / CAFFEINE / bed).
 */
export const LineChart: React.FC<{ theme: Theme; values: number[]; at: number; dur?: number;
  markers?: { x: number; label: string; at: number; dark?: boolean }[]; ticks?: string[] }> = ({ theme, values, at, dur = 40, markers = [], ticks = [] }) => {
  const f = useCurrentFrame(); const { width, height } = useVideoConfig();
  const x0 = width * 0.1, x1 = width * 0.9, y0 = height * 0.42, y1 = height * 0.6;
  const mn = Math.min(...values), mx = Math.max(...values);
  const pts = values.map((v, i) => [x0 + (x1 - x0) * i / (values.length - 1), y1 - (y1 - y0) * (v - mn) / Math.max(1e-6, mx - mn)]);
  const d = pts.map((p, i) => `${i ? 'L' : 'M'} ${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ');
  const done = prog(f, at, dur, inout); const end = pts[pts.length - 1];
  const pulse = 1 + 0.35 * Math.max(0, Math.sin((f - at - dur) / 6));
  return (
    <svg width={width} height={height} style={{ position: 'absolute' }}>
      <defs><pattern id="dfill" width={10} height={10} patternUnits="userSpaceOnUse"><circle cx={5} cy={5} r={1.3} fill={theme.ink} opacity={0.25} /></pattern></defs>
      <path d={`${d} L ${x1} ${y1 + 60} L ${x0} ${y1 + 60} Z`} fill="url(#dfill)" opacity={done} />
      <DrawPath d={d} at={at} dur={dur} stroke={theme.ink} width={4} />
      <line x1={x0} x2={x1} y1={y1 + 80} y2={y1 + 80} stroke={theme.ink} strokeWidth={2} opacity={done} />
      {ticks.map((t, i) => <text key={t} x={x0 + (x1 - x0) * i / Math.max(1, ticks.length - 1)} y={y1 + 120} textAnchor="middle" fontFamily="Inter"
        fontWeight={600} fontSize={width * 0.022} fill={theme.ink} opacity={done}>{t}</text>)}
      {markers.map((m) => {
        const p = prog(f, m.at, 8); const mx_ = x0 + (x1 - x0) * m.x;
        return (<g key={m.label} opacity={f >= m.at ? 1 : 0}>
          <line x1={mx_} x2={mx_} y1={y0 - 40} y2={y0 - 40 + (y1 + 80 - y0 + 40) * p} stroke={m.dark ? theme.ink : theme.semantic ?? theme.accent} strokeWidth={4} />
          <rect x={mx_ - 70} y={y0 - 100} width={140} height={50} rx={4} fill={m.dark ? theme.ink : theme.semantic ?? theme.accent}
            transform={`translate(0 ${(1 - p) * -20})`} />
          <text x={mx_} y={y0 - 66} textAnchor="middle" fontFamily="Inter" fontWeight={700} fontSize={26} fill="#fff"
            transform={`translate(0 ${(1 - p) * -20})`}>{m.label}</text></g>);
      })}
      <circle cx={end[0]} cy={end[1]} r={12 * pulse} fill={theme.semantic ?? theme.accent} opacity={done >= 0.99 ? 1 : 0} />
    </svg>
  );
};

/** Progress ring / donut (V11 74 %, V14 rings). Segments > 1 draws a dashed segmented ring. */
export const Ring: React.FC<{ theme: Theme; value: number; at: number; dur?: number; r?: number; width?: number; segments?: number; label?: string }> = ({ theme, value, at, dur = 24, r, width: sw = 22, segments = 1, label }) => {
  const f = useCurrentFrame(); const { width, height } = useVideoConfig(); const R = r ?? width * 0.28;
  const p = prog(f, at, dur) * value; const cx = width / 2, cy = height / 2; const C = 2 * Math.PI * R;
  const dash = segments > 1 ? `${C / segments - 18} 18` : `${C}`;
  return (
    <svg width={width} height={height} style={{ position: 'absolute' }}>
      <circle cx={cx} cy={cy} r={R} stroke={theme.surface} strokeWidth={sw} fill="none" opacity={0.5} strokeDasharray={dash} />
      <circle cx={cx} cy={cy} r={R} stroke={theme.accent} strokeWidth={sw} fill="none" strokeLinecap={segments > 1 ? 'butt' : 'round'}
        strokeDasharray={`${C * p} ${C}`} transform={`rotate(-90 ${cx} ${cy})`} />
      <circle cx={cx} cy={cy} r={10} fill={theme.accent} opacity={interpolate(f, [at, at + 6], [0, 1], clamp)} />
      {label && <text x={cx} y={cy + R + 110} textAnchor="middle" fontFamily="Instrument Serif" fontStyle="italic" fontSize={width * 0.05} fill={theme.accent}>{label}</text>}
    </svg>
  );
};

/** Bar chart where bars rise one per spoken item. */
export const Bars: React.FC<{ theme: Theme; values: number[]; ats: number[] }> = ({ theme, values, ats }) => {
  const f = useCurrentFrame(); const { width, height } = useVideoConfig();
  const bw = width * 0.12, gap = width * 0.05, base = height * 0.58, mx = Math.max(...values);
  const x0 = width / 2 - (values.length * bw + (values.length - 1) * gap) / 2;
  return (
    <svg width={width} height={height} style={{ position: 'absolute' }}>
      <line x1={width * 0.12} x2={width * 0.88} y1={base} y2={base} stroke={theme.ink} strokeWidth={2} opacity={0.6} />
      {values.map((v, i) => { const p = prog(f, ats[i] ?? 0, 10); const h = (height * 0.2) * v / mx * p;
        return <rect key={i} x={x0 + i * (bw + gap)} y={base - h} width={bw} height={h} fill={theme.accent} opacity={0.35 + 0.65 * (i === values.length - 1 ? 1 : 0.6)} />; })}
    </svg>
  );
};
