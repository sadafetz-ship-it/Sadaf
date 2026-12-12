import React from 'react';
import { AbsoluteFill, Sequence, useVideoConfig } from 'remotion';
import { CaptionTrack, Cue } from './components/Caption';
import { SettleShot } from './components/SettleShot';
import { Chip, Counter, LowerThird, NumberTiles, TypeCard, Carousel } from './components/Motion';
import { Bars, LineChart, Ring, Venn } from './components/Diagrams';
import { ThemeBackground, Vignette, Glow } from './textures/Textures';
import { themes, Theme } from './theme';

export const SEG = 75;
const cue = (words: [string, number, boolean?][], out: number): Cue => ({ in_f: Math.min(...words.map((w) => w[1])), out_f: out,
  words: words.map(([word, in_f, hero]) => ({ word, in_f, hero: !!hero })) });

/** Stand-in for a speaker: graded gradient + soft head/shoulders silhouette, so the demo needs no footage. */
const Speaker: React.FC<{ theme: Theme }> = ({ theme }) => {
  const { width, height } = useVideoConfig();
  return (<AbsoluteFill style={{ background: `linear-gradient(180deg, ${theme.surface} 0%, ${theme.base} 100%)` }}>
    <div style={{ position: 'absolute', left: width * 0.3, top: height * 0.12, width: width * 0.4, height: width * 0.48, borderRadius: '50%', background: 'rgba(0,0,0,.35)', filter: 'blur(6px)' }} />
    <div style={{ position: 'absolute', left: width * 0.12, top: height * 0.36, width: width * 0.76, height: height * 0.7, borderRadius: '45% 45% 0 0', background: 'rgba(0,0,0,.45)', filter: 'blur(6px)' }} />
    <Vignette /></AbsoluteFill>);
};

type Demo = { theme: string; title: string; render: (t: Theme) => React.ReactNode };
const demos: Demo[] = [
  { theme: 'tealVenn', title: 'HEAD-HERO', render: (t) => <><SettleShot dur={SEG}><Speaker theme={t} /></SettleShot>
    <CaptionTrack theme={t} cues={[cue([['what', 0], ['makes', 6], ['someone', 12], ['really', 20], ['attractive', 26, true]], SEG)]} /></> },
  { theme: 'amberData', title: 'HEAD-HERO caps', render: (t) => <><SettleShot dur={SEG}><Speaker theme={t} /></SettleShot>
    <CaptionTrack theme={t} cues={[cue([["what's", 4], ['the', 10], ['30,000 FT', 16, true], ['view', 34]], SEG)]} /></> },
  { theme: 'neonPurple', title: 'HEAD-ID', render: (t) => <><SettleShot dur={SEG} from={1.1}><Speaker theme={t} /><Glow color={t.accent2!} /></SettleShot>
    <LowerThird name="Alex Rivera" role="Founder & Coach" at={8} out={SEG} theme={t} />
    <CaptionTrack theme={t} cues={[cue([["it's", 2], ['a', 8], ['PROACTIVE', 12, true], ['awareness', 30]], SEG)]} y={0.5} /></> },
  { theme: 'violetWhite', title: 'TYPE-CARD highlight', render: (t) => <SettleShot dur={SEG} from={1.04}><TypeCard theme={t} variant="highlight"
    words={[{ text: 'So', at: 2 }, { text: 'the', at: 10 }, { text: 'truth is', at: 18, hero: true }]} /></SettleShot> },
  { theme: 'limeCreator', title: 'TYPE-CARD stamp', render: (t) => <SettleShot dur={SEG} from={1.04}><TypeCard theme={t} variant="stamp"
    bg="#0b0b0b" words={[{ text: 'I', at: 2 }, { text: 'literally', at: 8 }, { text: "can't", at: 18, hero: true }]} /></SettleShot> },
  { theme: 'tealVenn', title: 'DATA venn', render: (t) => <SettleShot dur={SEG} from={1.08}><ThemeBackground theme={t} />
    <Venn theme={t} aAt={2} bAt={20} lensAt={42} aLabel="strength" bLabel="softness" lens="attractive" /></SettleShot> },
  { theme: 'amberData', title: 'DATA line chart', render: (t) => <SettleShot dur={SEG} from={1.08}><ThemeBackground theme={t} />
    <LineChart theme={t} values={[62, 66, 61, 70, 64, 68, 63, 60, 57, 55, 52, 53]} at={2} dur={36} ticks={['6 PM', '8', '9 PM', '10 PM']}
      markers={[{ x: 0.12, label: 'MEAL', at: 30 }, { x: 0.92, label: 'bed', at: 44, dark: true }]} /></SettleShot> },
  { theme: 'navySky', title: 'DATA ring', render: (t) => <SettleShot dur={SEG} from={1.1}><ThemeBackground theme={t} />
    <Ring theme={t} value={0.74} at={4} segments={6} label="remember" /></SettleShot> },
  { theme: 'navySky', title: 'DATA bars', render: (t) => <SettleShot dur={SEG} from={1.08}><ThemeBackground theme={t} />
    <Bars theme={t} values={[5, 7, 4, 3]} ats={[4, 12, 20, 28]} /></SettleShot> },
  { theme: 'terracottaTiles', title: 'DATA tiles + chips', render: (t) => <SettleShot dur={SEG} from={1.08}><ThemeBackground theme={t} />
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 60 }}>
      <NumberTiles theme={t} items={[{ label: '1', at: 4 }, { label: '2', at: 12 }, { label: '3', at: 20 }]} />
      <div style={{ display: 'flex', gap: 16 }}><Chip text="Leverage" at={30} theme={t} /><Chip text="Value" at={38} theme={t} /><Chip text="Ask" at={46} theme={t} /></div>
    </AbsoluteFill></SettleShot> },
  { theme: 'limeCreator', title: 'Counter', render: (t) => <SettleShot dur={SEG} from={1.06}><AbsoluteFill style={{ background: '#16140A' }} />
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}><Counter theme={t} to={120000} prefix="$" at={4} dur={20} font="Archivo Black" size={150} /></AbsoluteFill></SettleShot> },
  { theme: 'creamFood', title: 'LIST carousel', render: (t) => <SettleShot dur={SEG} from={1.04}><Carousel theme={t} items={[
    { title: 'Bread', at: 0, color: '#C9A27A' }, { title: 'Pasta', at: 16, color: '#E8C77A' }, { title: 'Rice', at: 32, color: '#D9D2C2' }, { title: 'Potatoes', at: 48, color: '#BFA06A' }]} /></SettleShot> },
  { theme: 'butterMagazine', title: 'HEAD-TAG', render: (t) => <><SettleShot dur={SEG}><Speaker theme={t} /></SettleShot>
    <div style={{ position: 'absolute', left: 70, top: '58%' }}><Chip text="Comparison" icon="!" dark at={10} theme={t} /></div>
    <CaptionTrack theme={t} cues={[cue([['outsourcing', 2], ['Confirmation', 14, true], ['of', 36], ['my', 40], ['existence', 44]], SEG)]} y={0.72} /></> },
  { theme: 'paperOrange', title: 'PROP world', render: (t) => <SettleShot dur={SEG} from={1.1}><ThemeBackground theme={t} />
    <CaptionTrack theme={{ ...t, setup: t.ink, captionY: 0.2 }} cues={[cue([['to', 2], ['give', 6], ['it', 9], ['good', 12], ['Problem', 18, true]], SEG)]} />
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}><div style={{ width: 380, height: 380, borderRadius: '42% 58% 48% 52%',
      background: `radial-gradient(circle at 35% 30%, #fff6, ${t.accent})`, boxShadow: '60px 80px 90px rgba(0,0,0,.25)' }} /></AbsoluteFill></SettleShot> },
];
export const SHOWCASE_FRAMES = demos.length * SEG;

export const Showcase: React.FC = () => (
  <AbsoluteFill style={{ background: '#000' }}>
    {demos.map((d, i) => (
      <Sequence key={i} from={i * SEG} durationInFrames={SEG}>
        {d.render(themes[d.theme])}
        <div style={{ position: 'absolute', top: 40, left: 40, fontFamily: 'Inter', fontWeight: 600, fontSize: 26, color: 'rgba(255,255,255,.85)',
          background: 'rgba(0,0,0,.45)', padding: '6px 14px', borderRadius: 8 }}>{d.title} · {themes[d.theme].name}</div>
      </Sequence>
    ))}
  </AbsoluteFill>
);
