import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { Theme } from '../theme';
import { T, clamp, easeOut, prog } from '../timing';

/** Black or white, whichever reads better on a hex background. */
export const onColor = (hex: string) => {
  const h = hex.replace('#', ''); const [r, g, b] = [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
  return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.6 ? '#141414' : '#FFFFFF';
};

const px = (k: number, v: number) => v * k;

/** Accent box wipes L->R, then the word is revealed inside it (V11 "truth is", V04 "enough sleep"). */
export const HighlightWord: React.FC<{ text: string; at: number; theme: Theme; size?: number; color?: string }> = ({ text, at, theme, size = 96, color = '#fff' }) => {
  const f = useCurrentFrame(); const { width } = useVideoConfig(); const k = width / 1080;
  const box = prog(f, at, 6); const txt = prog(f, at + 2, 6);
  return (
    <div style={{ position: 'relative', display: 'inline-block', padding: `${px(k, 4)}px ${px(k, 18)}px` }}>
      <div style={{ position: 'absolute', inset: 0, background: theme.accent, transformOrigin: 'left center', transform: `scaleX(${box})` }} />
      <span style={{ position: 'relative', fontFamily: theme.setupFont, fontWeight: 700, fontSize: px(k, size), color, letterSpacing: '-0.03em',
        clipPath: `inset(0 ${(1 - txt) * 100}% 0 0)`, display: 'inline-block' }}>{text}</span>
    </div>
  );
};

/** Pill / chip that pops (scale 0 -> 110 -> 100 % in 6 f). Optional "!" icon dot. */
export const Chip: React.FC<{ text: string; at: number; theme: Theme; icon?: string; dark?: boolean; size?: number }> = ({ text, at, theme, icon, dark, size = 34 }) => {
  const f = useCurrentFrame(); const { width } = useVideoConfig(); const k = width / 1080;
  const s = interpolate(f, [at, at + 4, at + T.chipPop], [0, 1.1, 1], clamp);
  return (
    <div style={{ display: 'inline-flex', alignItems: 'center', gap: px(k, 10), transform: `scale(${s})`, transformOrigin: 'left center',
      background: dark ? '#141414' : theme.accent, color: dark ? '#fff' : onColor(theme.accent), borderRadius: px(k, 999),
      padding: `${px(k, 10)}px ${px(k, 22)}px`, fontFamily: theme.setupFont, fontWeight: 600, fontSize: px(k, size),
      boxShadow: '0 10px 30px rgba(0,0,0,.25)' }}>
      {icon && <span style={{ width: px(k, size), height: px(k, size), borderRadius: 999, background: theme.semantic ?? '#E5484D', color: '#fff',
        display: 'grid', placeItems: 'center', fontSize: px(k, size * 0.7), fontWeight: 800 }}>{icon}</span>}
      {text}
    </div>
  );
};

/** Name + role lower third: slides in from the left over 8 f, holds, fades out. */
export const LowerThird: React.FC<{ name: string; role: string; at: number; out: number; theme: Theme }> = ({ name, role, at, out, theme }) => {
  const f = useCurrentFrame(); const { width, height } = useVideoConfig(); const k = width / 1080;
  const p = prog(f, at, T.lowerThirdIn); const o = 1 - prog(f, out - 6, 6);
  return (
    <div style={{ position: 'absolute', left: px(k, 70), top: height * 0.66, opacity: p * o, transform: `translateX(${(1 - p) * -60 * k}px)` }}>
      <div style={{ fontFamily: theme.setupFont, fontWeight: 600, fontSize: px(k, 52), color: '#fff', letterSpacing: '-0.02em' }}>{name}</div>
      <div style={{ display: 'inline-block', marginTop: px(k, 6), padding: `${px(k, 4)}px ${px(k, 14)}px`, borderRadius: 999,
        border: '1.5px solid rgba(255,255,255,.6)', fontFamily: theme.setupFont, fontSize: px(k, 24), color: 'rgba(255,255,255,.9)' }}>{role}</div>
    </div>
  );
};

/** Words-only card: each word stamps in (blur 10 -> 0, scale 1.15 -> 1, 4 f) on its spoken frame. */
export const TypeCard: React.FC<{ words: { text: string; at: number; hero?: boolean }[]; theme: Theme; bg?: string;
  variant?: 'clean' | 'stamp' | 'highlight'; size?: number }> = ({ words, theme, bg, variant = 'clean', size = 120 }) => {
  const f = useCurrentFrame(); const { width } = useVideoConfig(); const k = width / 1080;
  return (
    <AbsoluteFill style={{ background: bg ?? theme.base, alignItems: 'center', alignContent: 'center', justifyContent: 'center', flexWrap: 'wrap', flexDirection: 'row',
      gap: px(k, 22), padding: px(k, 90) }}>
      {words.map((w) => {
        if (variant === 'highlight' && w.hero) return <HighlightWord key={w.text + w.at} text={w.text} at={w.at} theme={theme} size={size} />;
        const p = prog(f, w.at, 4);
        const stamp = variant === 'stamp' ? `${4 * k}px ${4 * k}px 0 ${theme.accent2 ?? '#2F5A3A'}, ${8 * k}px ${8 * k}px 0 rgba(0,0,0,.35)` : undefined;
        return <span key={w.text + w.at} style={{ opacity: f >= w.at ? p : 0, filter: `blur(${(1 - p) * 10}px)`, transform: `scale(${1.15 - 0.15 * p})`,
          fontFamily: variant === 'stamp' ? 'Archivo Black' : theme.setupFont, fontWeight: 800, fontSize: px(k, w.hero ? size * 1.1 : size * 0.8),
          color: w.hero ? (theme.semantic && variant === 'stamp' ? theme.semantic : theme.accent) : theme.ink, textShadow: stamp,
          textTransform: variant === 'stamp' ? 'uppercase' : 'none', letterSpacing: '-0.03em', display: 'inline-block' }}>{w.text}</span>;
      })}
    </AbsoluteFill>
  );
};

/** Odometer counter with a motion-blur kick while it runs (V05 $120,000, V11 74 %). */
export const Counter: React.FC<{ from?: number; to: number; at: number; dur?: number; prefix?: string; suffix?: string;
  theme: Theme; size?: number; font?: string }> = ({ from = 0, to, at, dur = 18, prefix = '', suffix = '', theme, size = 200, font }) => {
  const f = useCurrentFrame(); const { width } = useVideoConfig(); const k = width / 1080;
  const p = prog(f, at, dur); const v = Math.round(from + (to - from) * p);
  const blur = p > 0 && p < 1 ? 4 * (1 - p) : 0;
  return <div style={{ fontFamily: font ?? theme.heroFont, fontWeight: 700, fontSize: px(k, size), color: theme.accent, filter: `blur(${blur}px)`,
    letterSpacing: '-0.03em', opacity: f >= at ? 1 : 0, fontVariantNumeric: 'tabular-nums' }}>{prefix}{v.toLocaleString('en-US')}{suffix}</div>;
};

/** Rounded number tiles that pop one per spoken word (V10 "1 2 3"). */
export const NumberTiles: React.FC<{ items: { label: string; at: number }[]; theme: Theme; size?: number }> = ({ items, theme, size = 150 }) => {
  const f = useCurrentFrame(); const { width } = useVideoConfig(); const k = width / 1080;
  return (
    <div style={{ display: 'flex', gap: px(k, 28) }}>
      {items.map((it) => {
        const s = interpolate(f, [it.at, it.at + 4, it.at + 7], [0, 1.1, 1], clamp);
        return <div key={it.label} style={{ width: px(k, size), height: px(k, size), borderRadius: px(k, 28), transform: `scale(${s})`,
          background: `linear-gradient(160deg, ${theme.accent}, ${theme.accent2 ?? theme.accent})`, color: '#fff', display: 'grid', placeItems: 'center',
          fontFamily: theme.setupFont, fontWeight: 700, fontSize: px(k, size * 0.55), boxShadow: `0 ${px(k, 18)}px ${px(k, 40)}px rgba(0,0,0,.18),
          inset 0 0 0 ${px(k, 6)}px rgba(255,255,255,.25)` }}>{it.label}</div>;
      })}
    </div>
  );
};

/** Carousel: one card per spoken item, sliding R->L (V07 bread/pasta/rice/potatoes). */
export const Carousel: React.FC<{ items: { title: string; at: number; color?: string; img?: string }[]; theme: Theme }> = ({ items, theme }) => {
  const f = useCurrentFrame(); const { width, height } = useVideoConfig(); const k = width / 1080;
  const idx = Math.max(0, items.filter((i) => f >= i.at).length - 1);
  const cur = items[idx]; const p = prog(f, cur.at, 8, easeOut);
  const cardW = 460 * k; const x = width / 2 - cardW / 2 - (idx - 1 + p) * (cardW + 30 * k);
  return (
    <AbsoluteFill style={{ background: theme.base }}>
      <div style={{ position: 'absolute', top: height * 0.3, left: x, display: 'flex', gap: 30 * k }}>
        {items.map((it, i) => (
          <div key={it.title} style={{ width: cardW, opacity: f >= it.at - 8 ? 1 : 0 }}>
            <div style={{ fontFamily: theme.heroFont, fontStyle: theme.heroItalic ? 'italic' : 'normal', fontWeight: theme.heroWeight,
              textTransform: theme.heroCase, fontSize: 90 * k, color: theme.accent2 ?? theme.accent, textAlign: 'center' }}>{it.title}</div>
            <div style={{ height: 620 * k, borderRadius: 26 * k, background: it.img ? `url(${it.img}) center/cover` : it.color ?? theme.surface,
              boxShadow: '0 30px 60px rgba(0,0,0,.18)', transform: i === idx ? 'scale(1)' : 'scale(.94)' }} />
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
