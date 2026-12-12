import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { Theme } from '../theme';
import { T, clamp, prog } from '../timing';

export type CapWord = { word: string; in_f: number; hero?: boolean };
export type Cue = { in_f: number; out_f: number; words: CapWord[] };

/**
 * Setup -> HERO -> tag lockup. Words before the hero form the small setup line, the hero is big in the accent,
 * words after it form a tiny tag line. Setup words step on at their spoken onset (ghost 30 % -> solid, 3 f);
 * the hero blurs in (20 -> 0 px, 105 -> 100 %, 6 f) at its (already early) in_f. The phrase blurs out at out_f.
 */
export const CaptionLockup: React.FC<{ cue: Cue; theme: Theme; y?: number }> = ({ cue, theme, y }) => {
  const frame = useCurrentFrame(); // absolute frame expected (render inside an un-offset layer)
  const { width, height } = useVideoConfig();
  const k = width / 1080;
  const hi = cue.words.findIndex((w) => w.hero);
  const setup = hi >= 0 ? cue.words.slice(0, hi) : cue.words;
  const hero = hi >= 0 ? cue.words[hi] : null;
  const tag = hi >= 0 ? cue.words.slice(hi + 1) : [];
  const outP = prog(frame, cue.out_f - T.captionOut, T.captionOut);
  const exit = { opacity: 1 - outP, filter: `blur(${outP * 10}px)` };

  const small = (w: CapWord, size: number) => {
    const p = prog(frame, w.in_f, T.setupIn);
    const on = frame >= w.in_f;
    return (
      <span key={w.word + w.in_f} style={{ opacity: on ? 0.3 + 0.7 * p : 0, color: on && p > 0.5 ? theme.setup : '#9a9a9a',
        marginRight: 0.28 * size, transition: 'none' }}>{w.word}</span>
    );
  };
  const heroP = hero ? prog(frame, hero.in_f, T.heroIn) : 0;
  const heroStyle: React.CSSProperties = hero ? {
    fontFamily: theme.heroFont, fontWeight: theme.heroWeight, fontStyle: theme.heroItalic ? 'italic' : 'normal',
    textTransform: theme.heroCase, fontSize: theme.heroSize * k, lineHeight: 0.9, letterSpacing: '-0.02em',
    color: theme.accent, opacity: frame >= hero.in_f ? heroP : 0, filter: `blur(${(1 - heroP) * 20}px)`,
    transform: `scale(${(1.05 - 0.05 * heroP) * (theme.heroScaleX ?? 1)}, ${1.05 - 0.05 * heroP})`,
    textShadow: theme.heroGlow, whiteSpace: 'nowrap', marginTop: (theme.heroCase === 'uppercase' ? -0.02 : -0.18) * theme.heroSize * k,
    backgroundImage: theme.heroGradient ? `linear-gradient(180deg, ${theme.accent}, ${theme.accent2})` : undefined,
    WebkitBackgroundClip: theme.heroGradient ? 'text' : undefined,
    WebkitTextFillColor: theme.heroGradient ? 'transparent' : undefined,
  } : {};
  const setupStyle: React.CSSProperties = { fontFamily: theme.setupFont, fontWeight: theme.setupWeight,
    fontStyle: theme.setupItalic ? 'italic' : 'normal', fontSize: theme.setupSize * k, letterSpacing: '-0.01em',
    textShadow: '0 2px 12px rgba(0,0,0,.35)', whiteSpace: 'nowrap', position: 'relative', zIndex: 2 };
  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'flex-start', top: (y ?? theme.captionY) * height - 0.08 * height, ...exit }}>
      {setup.length > 0 && <div style={setupStyle}>{setup.map((w) => small(w, theme.setupSize * k))}</div>}
      {hero && <div style={heroStyle}>{hero.word}</div>}
      {tag.length > 0 && <div style={{ ...setupStyle, fontSize: theme.setupSize * 0.7 * k, marginTop: 4 * k }}>
        {tag.map((w) => small(w, theme.setupSize * 0.7 * k))}</div>}
    </AbsoluteFill>
  );
};

/** Shows whichever cue is active at the current frame. Cues never stack. */
export const CaptionTrack: React.FC<{ cues: Cue[]; theme: Theme; y?: number; yAt?: (frame: number) => number | undefined }> = ({ cues, theme, y, yAt }) => {
  const frame = useCurrentFrame();
  const cue = cues.find((c) => frame >= c.in_f && frame < c.out_f);
  return cue ? <CaptionLockup cue={cue} theme={theme} y={yAt?.(cue.in_f) ?? y} /> : null;
};
export { clamp, interpolate };
