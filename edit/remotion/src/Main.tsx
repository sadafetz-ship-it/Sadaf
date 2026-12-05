import React from 'react';
import {GreenIntro, GREEN_LEN} from './GreenIntro';
import {AbsoluteFill, Audio, Img, OffthreadVideo, staticFile, useCurrentFrame} from 'remotion';

export const TOTAL = 917; // 30.57 s at 30 fps
// Scenes rebuilt without the yellow light (removed at the user's request; YellowLight.tsx is kept but unused), by absolute frame (from tools/timeline.json): S01 0.00–0.26 s, S08 10.72–11.84 s
const LIGHT = [
  {s: 1, from: 0, len: 8},
  {s: 8, from: 322, len: 33},
];
const pad = (n: number) => String(n).padStart(3, '0');

// under = footage + speaker cut-out, top = glow blocks, cursor and caption
const LightScene: React.FC<{s: number; f: number; d: number}> = ({s, f, d}) => (
  <AbsoluteFill>
    <Img src={staticFile(`S${s}/under_${pad(f)}.jpg`)} />
    <AbsoluteFill>
      <Img src={staticFile(`S${s}/top_${pad(f)}.png`)} />
    </AbsoluteFill>
  </AbsoluteFill>
);

export const Main: React.FC = () => {
  const frame = useCurrentFrame();
  const sc = LIGHT.find((x) => frame >= x.from && frame < x.from + x.len);
  return (
    <AbsoluteFill style={{background: 'black'}}>
      <OffthreadVideo src={staticFile('base.mp4')} />
      {sc ? <LightScene s={sc.s} f={frame - sc.from} d={sc.len} /> : null}
      {frame < GREEN_LEN ? <GreenIntro f={frame} /> : null}
      <Audio src={staticFile('audio.wav')} />
    </AbsoluteFill>
  );
};
