// "Raw footage vs edit" Instagram showcase: light background with a faint orange starburst, an "Opus 5.5" pill,
// the raw footage (black & white) on a small card behind, the finished edit on a large card in front, and a CTA.
// No platform logo / handle end card (user: "not the Instagram logo").
import React from 'react';
import {AbsoluteFill, Audio, interpolate, OffthreadVideo, spring, staticFile, useCurrentFrame} from 'remotion';

export const SHOWCASE_DURATION = 905;
const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ORANGE = '#E07A3C';

/** Rounded-ray starburst (generic spark mark). */
const Burst: React.FC<{size: number; color: string; rays?: number; style?: React.CSSProperties}> = ({size, color, rays = 12, style}) => (
  <svg width={size} height={size} viewBox="-50 -50 100 100" style={style}>
    {Array.from({length: rays}).map((_, i) => {
      const a = (i / rays) * 360 + (i % 2 ? 7 : 0);
      const len = i % 3 === 0 ? 46 : i % 3 === 1 ? 40 : 43;
      return <rect key={i} x={-4.2} y={-len} width={8.4} height={len - 6} rx={4.2} fill={color} transform={`rotate(${a})`} />;
    })}
  </svg>
);

export const Showcase: React.FC = () => {
  const f = useCurrentFrame();
  const s = (at: number, cfg = {}) => spring({frame: f - at, fps: 30, config: {damping: 15, stiffness: 120, ...cfg}});
  const edit = s(0), raw = s(4), pill = s(8), cta = s(12);
  const fadeOut = interpolate(f, [SHOWCASE_DURATION - 14, SHOWCASE_DURATION - 1], [0, 1], cl);
  const bgSpin = f * 0.03;

  return (
    <AbsoluteFill style={{background: 'radial-gradient(120% 80% at 50% 35%,#FBFAF8 0%,#F1EFEC 60%,#E9E7E3 100%)', fontFamily: 'Inter', overflow: 'hidden'}}>
      {/* faint orange starburst behind everything */}
      <div style={{position: 'absolute', left: 540 - 760, top: 930 - 760, width: 1520, height: 1520, opacity: 0.16, filter: 'blur(3px)', transform: `rotate(${bgSpin}deg)`}}>
        <Burst size={1520} color="#E8955E" />
      </div>
      <AbsoluteFill style={{background: 'radial-gradient(60% 40% at 50% 45%,rgba(255,255,255,0) 40%,rgba(255,255,255,.55) 100%)'}} />

      {/* Raw footage card (behind) */}
      <div style={{position: 'absolute', left: 112, top: 655, width: 300, height: 528, borderRadius: 26, overflow: 'hidden',
        boxShadow: '0 24px 60px rgba(0,0,0,.28)', border: '3px solid #1A1A1A', background: '#111',
        transform: `translateX(${-220 * (1 - raw)}px) scale(${0.9 + 0.1 * raw})`, opacity: interpolate(f, [4, 10], [0, 1], cl)}}>
        <OffthreadVideo src={staticFile('raw.mp4')} muted style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '48% 40%', filter: 'grayscale(1) contrast(1.08) brightness(1.02)'}} />
      </div>
      {/* Raw footage pill */}
      <div style={{position: 'absolute', left: 116, top: 576, height: 66, padding: '0 26px 0 20px', borderRadius: 999, display: 'flex', alignItems: 'center', gap: 14,
        background: 'linear-gradient(180deg,#2A2A2A,#141414)', boxShadow: '0 10px 26px rgba(0,0,0,.25)', color: '#F4F4F4', fontSize: 30, fontWeight: 500, letterSpacing: -0.5,
        transform: `translateY(${-30 * (1 - raw)}px)`, opacity: interpolate(f, [6, 12], [0, 1], cl)}}>
        <span style={{width: 16, height: 16, borderRadius: '50%', background: '#FF3B30', boxShadow: '0 0 10px rgba(255,59,48,.8)', opacity: Math.floor(f / 15) % 2 ? 1 : 0.45}} />
        Raw footage
      </div>

      {/* Edited video card (front) */}
      <div style={{position: 'absolute', left: 382, top: 425, width: 540, height: 960, borderRadius: 40, overflow: 'hidden', background: '#000',
        boxShadow: '0 40px 90px rgba(0,0,0,.35),0 0 0 3px rgba(20,20,20,.9)',
        transform: `scale(${1.12 - 0.12 * edit})`, filter: `blur(${(1 - Math.min(1, edit)) * 18}px)`, opacity: interpolate(f, [0, 5], [0, 1], cl)}}>
        <OffthreadVideo src={staticFile('edit_final_video.mp4')} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </div>

      {/* Opus 5.5 pill */}
      <div style={{position: 'absolute', left: 540 - 158, top: 290, width: 316, height: 116, borderRadius: 999, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 18,
        background: 'linear-gradient(180deg,#2B2B2B 0%,#121212 100%)', boxShadow: '0 16px 36px rgba(0,0,0,.28), inset 0 1px 0 rgba(255,255,255,.12)',
        transform: `translateY(${-40 * (1 - pill)}px) scale(${0.85 + 0.15 * pill})`, opacity: interpolate(f, [8, 13], [0, 1], cl)}}>
        <Burst size={62} color={ORANGE} rays={12} style={{transform: `rotate(${f * 0.6}deg)`}} />
        <span style={{color: '#FFFFFF', fontSize: 42, fontWeight: 500, letterSpacing: -1}}>Opus 5.5</span>
      </div>

      {/* CTA */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 1420, textAlign: 'center', color: '#141414', fontSize: 60, fontWeight: 500, letterSpacing: -2, lineHeight: 1.22,
        transform: `translateY(${40 * (1 - cta)}px)`, opacity: interpolate(f, [12, 20], [0, 1], cl)}}>
        <div>Comment <span style={{color: ORANGE, fontWeight: 700}}>"CLAUDE"</span></div>
        <div>for the full guide</div>
      </div>

      <AbsoluteFill style={{background: '#F1EFEC', opacity: fadeOut}} />
      <Audio src={staticFile('edit_final_audio.wav')} />
    </AbsoluteFill>
  );
};
