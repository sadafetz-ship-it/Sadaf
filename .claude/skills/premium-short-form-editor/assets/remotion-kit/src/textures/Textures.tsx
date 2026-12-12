import React from 'react';
import { AbsoluteFill, random, useCurrentFrame, useVideoConfig } from 'remotion';
import { Texture, Theme } from '../theme';

/** 12 px dot grid (measured period ~12 px on 1080 in V09/V12; ~21-24 px in V10/V01 UI). */
export const DotGrid: React.FC<{ color?: string; spacing?: number; size?: number; opacity?: number }> = ({ color = '#fff', spacing = 12, size = 1.3, opacity = 0.18 }) => {
  const { width } = useVideoConfig(); const s = spacing * width / 1080;
  return <AbsoluteFill style={{ opacity, backgroundImage: `radial-gradient(${color} ${size}px, transparent ${size + 0.4}px)`, backgroundSize: `${s}px ${s}px` }} />;
};

/** Window-light gobo: soft diagonal bars of light, as in V09's paper world and V07's cream sets. */
export const Gobo: React.FC<{ strength?: number; angle?: number }> = ({ strength = 0.22, angle = -32 }) => {
  const f = useCurrentFrame(); const drift = f * 0.15;
  return (
    <AbsoluteFill style={{ mixBlendMode: 'soft-light', opacity: strength * 2, filter: 'blur(38px)', transform: `rotate(${angle}deg) scale(1.6) translateX(${drift}px)` }}>
      {[0, 1, 2, 3].map((i) => <div key={i} style={{ position: 'absolute', left: `${10 + i * 22}%`, top: 0, width: '9%', height: '100%', background: '#fff' }} />)}
      <div style={{ position: 'absolute', top: '45%', width: '100%', height: '5%', background: '#000', opacity: 0.6 }} />
    </AbsoluteFill>
  );
};

/** Corner + bottom vignette. Measured corner/centre luma 0.2-0.5 on dark A-roll; bottom quarter darkened under captions. */
export const Vignette: React.FC<{ corner?: number; bottom?: number }> = ({ corner = 0.55, bottom = 0.55 }) => (
  <AbsoluteFill style={{ pointerEvents: 'none', background: `radial-gradient(120% 75% at 50% 38%, transparent 55%, rgba(0,0,0,${corner}) 100%),
    linear-gradient(180deg, transparent 62%, rgba(0,0,0,${bottom}) 100%)` }} />
);

/** Very light animated grain (references measure ~0.3-0.7 noise std: keep it subtle). */
export const Grain: React.FC<{ opacity?: number }> = ({ opacity = 0.06 }) => {
  const f = useCurrentFrame(); const seed = Math.floor(random(`g${f}`) * 1000);
  return (
    <AbsoluteFill style={{ opacity, mixBlendMode: 'overlay', pointerEvents: 'none' }}>
      <svg width="100%" height="100%"><filter id={`n${seed}`}><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={seed} />
        <feColorMatrix type="saturate" values="0" /></filter><rect width="100%" height="100%" filter={`url(#n${seed})`} /></svg>
    </AbsoluteFill>
  );
};

/** Paper / fabric seamless: warm base with a soft off-centre light pool and a low-frequency fold shadow (V06). */
export const Paper: React.FC<{ base: string }> = ({ base }) => (
  <AbsoluteFill style={{ background: `radial-gradient(90% 60% at 40% 35%, rgba(255,255,255,.55), transparent 70%),
    radial-gradient(70% 50% at 80% 90%, rgba(0,0,0,.18), transparent 70%), ${base}` }} />
);

/** Big soft accent glow behind subjects (V13 neon purple, V06 gold). */
export const Glow: React.FC<{ color: string; x?: string; y?: string; size?: string; opacity?: number }> = ({ color, x = '60%', y = '30%', size = '70%', opacity = 0.75 }) => (
  <AbsoluteFill style={{ background: `radial-gradient(${size} ${size} at ${x} ${y}, ${color}, transparent 70%)`, opacity, mixBlendMode: 'screen' }} />
);

/** RGB-split fringe for type in motion (V06 "to solve"). Apply as a style to a text element. */
export const chromatic = (px = 2, a = 0.55): React.CSSProperties => ({ textShadow: `${-px}px 0 rgba(255,40,40,${a}), ${px}px 0 rgba(40,220,255,${a})` });

/** A graphics background built from the theme's texture list. */
export const ThemeBackground: React.FC<{ theme: Theme; textures?: Texture[] }> = ({ theme, textures }) => {
  const t = textures ?? theme.textures;
  return (
    <AbsoluteFill style={{ background: theme.base }}>
      {t.includes('paper') && <Paper base={theme.base} />}
      {t.includes('glow') && <Glow color={theme.accent2 ?? theme.accent} />}
      {t.includes('dotGrid') && <DotGrid color={theme.ink} opacity={0.14} />}
      {t.includes('gobo') && <Gobo />}
      {t.includes('grain') && <Grain />}
    </AbsoluteFill>
  );
};
