import React from 'react';
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, staticFile, useVideoConfig } from 'remotion';
import { CaptionTrack, Cue } from './components/Caption';
import { SettleShot, InvertFlicker } from './components/SettleShot';
import { Chip, Counter, LowerThird, NumberTiles, TypeCard, Carousel } from './components/Motion';
import { Bars, LineChart, Ring, Venn } from './components/Diagrams';
import { ThemeBackground, Vignette } from './textures/Textures';
import { getTheme, Theme } from './theme';
import { T } from './timing';

export type Scene = { i: number; type: string; in_f: number; out_f: number; hero?: string | null; note?: string;
  camera?: { scale_from?: number }; asset?: string; props?: Record<string, any> };
export type Timeline = { fps: number; canvas: [number, number]; scenes: Scene[]; captions: Cue[]; style?: { theme?: string } };
export type EditProps = { timeline: Timeline; video: string; theme?: string };

const src = (s: string) => (/^https?:|^\//.test(s) ? s : staticFile(s));
const isHead = (t: string) => t.startsWith('HEAD');

/** Insert content per scene type. Times inside props are absolute seconds; converted to frames local to the scene. */
const Insert: React.FC<{ s: Scene; theme: Theme }> = ({ s, theme }) => {
  const { fps, width } = useVideoConfig(); const p = s.props ?? {};
  const loc = (sec: number) => Math.round(sec * fps) - s.in_f;
  if (s.asset) {
    const a = src(s.asset);
    return /\.(mp4|mov|webm)$/i.test(s.asset) ? <OffthreadVideo src={a} muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
      : <Img src={a} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />;
  }
  const bg = <ThemeBackground theme={theme} />;
  switch (p.kind ?? s.type) {
    case 'venn': return <>{bg}<Venn theme={theme} aAt={loc(p.aAt)} bAt={loc(p.bAt)} lensAt={loc(p.lensAt)} aLabel={p.aLabel} bLabel={p.bLabel} lens={p.lens} /></>;
    case 'line': return <>{bg}<LineChart theme={theme} values={p.values} at={loc(p.at ?? s.in_f / fps)} dur={p.dur ?? 40} ticks={p.ticks}
      markers={(p.markers ?? []).map((m: any) => ({ ...m, at: loc(m.at) }))} /></>;
    case 'ring': return <>{bg}<Ring theme={theme} value={p.value} at={loc(p.at ?? s.in_f / fps)} segments={p.segments} label={p.label} /></>;
    case 'bars': return <>{bg}<Bars theme={theme} values={p.values} ats={p.ats.map(loc)} /></>;
    case 'tiles': return <>{bg}<AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}><NumberTiles theme={theme}
      items={p.items.map((it: any) => ({ label: it.label, at: loc(it.at) }))} /></AbsoluteFill></>;
    case 'counter': return <>{bg}<AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}><Counter theme={theme} to={p.to}
      from={p.from} prefix={p.prefix} suffix={p.suffix} at={loc(p.at ?? s.in_f / fps)} /></AbsoluteFill></>;
    case 'carousel': return <Carousel theme={theme} items={p.items.map((it: any) => ({ ...it, at: loc(it.at) }))} />;
    case 'TYPE-CARD': case 'typecard':
      return <TypeCard theme={theme} variant={p.variant ?? 'highlight'} words={(p.words ?? []).map((w: any) => ({ ...w, at: loc(w.at) }))} />;
    default: // placeholder that still shows the layout: type label + hero in the hero face
      return <>{bg}<AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 20 }}>
        <div style={{ fontFamily: 'Inter', fontWeight: 600, letterSpacing: '0.3em', fontSize: width * 0.022, color: theme.ink, opacity: 0.6 }}>{s.type}</div>
        {s.hero && <div style={{ fontFamily: theme.heroFont, fontStyle: theme.heroItalic ? 'italic' : 'normal', fontWeight: theme.heroWeight,
          textTransform: theme.heroCase, fontSize: width * 0.12, color: theme.accent }}>{s.hero}</div>}
        {s.note && <div style={{ fontFamily: 'Inter', fontSize: width * 0.026, color: theme.ink, opacity: 0.7, maxWidth: '70%', textAlign: 'center' }}>{s.note}</div>}
      </AbsoluteFill></>;
  }
};

export const Edit: React.FC<EditProps> = ({ timeline, video, theme: themeName }) => {
  const theme = getTheme(themeName ?? timeline.style?.theme ?? 'tealVenn');
  const scenes = timeline.scenes;
  const typeCardFrames = scenes.filter((s) => s.type === 'TYPE-CARD' && s.props?.words);
  const cues = timeline.captions.filter((c) => !typeCardFrames.some((s) => c.in_f >= s.in_f && c.in_f < s.out_f));
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <Audio src={src(video)} />
      {scenes.map((s, k) => {
        const dur = Math.max(1, s.out_f - s.in_f);
        const shot = isHead(s.type)
          ? <><OffthreadVideo src={src(video)} muted startFrom={s.in_f} style={{ width: '100%', height: '100%', objectFit: 'cover' }} /><Vignette /></>
          : <Insert s={s} theme={theme} />;
        const from = s.camera?.scale_from ?? (isHead(s.type) ? T.settleFrom : 1.08);
        const body = <SettleShot dur={dur} from={from} blurIn={k === 0 ? 0 : T.blurIn} blurOut={k === scenes.length - 1 ? 0 : T.blurOut}
          punchAt={(s.props?.punchAt ?? []).map((t: number) => Math.round(t * timeline.fps) - s.in_f)}>{shot}</SettleShot>;
        return (
          <Sequence key={k} from={s.in_f} durationInFrames={dur}>
            {s.props?.flicker ? <InvertFlicker>{body}</InvertFlicker> : body}
            {s.type === 'HEAD-ID' && s.props?.name && <LowerThird name={s.props.name} role={s.props.role ?? ''} at={T.blurIn} out={dur} theme={theme} />}
            {(s.props?.chips ?? []).map((c: any, j: number) => (
              <div key={j} style={{ position: 'absolute', left: 70, top: `${(c.y ?? 0.66) * 100 + j * 4.2}%` }}>
                <Chip text={c.text} icon={c.icon} dark={c.dark} at={Math.round(c.at * timeline.fps) - s.in_f} theme={theme} /></div>))}
          </Sequence>
        );
      })}
      {/* captions sit at chest height on the speaker, and drop to the lower third under diagrams / UI / props */}
      <CaptionTrack cues={cues} theme={theme} yAt={(f) => {
        const sc = scenes.find((s) => f >= s.in_f && f < s.out_f);
        if (!sc) return undefined;
        if (sc.props?.captionY) return sc.props.captionY;
        return ['DATA', 'UI', 'PROP', 'LIST', 'COMPOSITE'].includes(sc.type) ? 0.8 : undefined;
      }} />
    </AbsoluteFill>
  );
};
