// Sound cue sheet (storyboard v3) with the user's SFX library. Peak-aligned: start = cue − peak.
// Captions and screen changes are silent. Name hits (riser → whoosh → impact) on PART-TIME (f43) and BMW (f154).
import React from 'react';
import {Audio, Sequence, staticFile} from 'remotion';
import {FPS} from './theme';

export const SFX_GAIN = 0.62;
const PEAK: Record<string, number> = {
  ref2_g_drop: 0.22, ref2_g_comet: 0.27, ref_riser: 1.06, ref_ding: 0.13, ref_click: 0.08, whoosh_air: 0.72, impact: 0.28,
  pop_media: 0.12, dissolve: 0.11, paper_slide: 0.35, pop_ui: 0.28, gears: 0.1, game_over: 0.11,
};
type Cue = {file: string; f: number; vol: number; peak?: number; len?: number};
const nameHit = (f: number): Cue[] => [
  {file: 'ref_riser', f, peak: 1.06, len: 1.06, vol: 0.8},
  {file: 'whoosh_air', f, vol: 0.85},
  {file: 'impact', f, peak: 0.04, len: 0.6, vol: 0.8},
];
export const CUES = (fold: boolean): Cue[] => [
  {file: 'ref2_g_drop', f: 2, vol: 0.45},
  ...nameHit(43),
  {file: 'ref2_g_drop', f: 47, vol: 0.3},
  {file: 'game_over', f: 67, vol: 0.5},
  {file: 'impact', f: 69, peak: 0.04, len: 0.3, vol: 0.35},
  ...[96, 102, 108].map((f) => ({file: 'pop_ui', f, vol: 0.45})),
  {file: "pop_media", f: 128, vol: 0.4},
  {file: "ref2_g_comet", f: 146, vol: 0.3},
  ...nameHit(154),
  {file: 'ref2_g_drop', f: 170, vol: 0.5},
  {file: 'gears', f: 196, vol: 0.25},
  {file: 'ref_ding', f: 202, vol: 0.5},
  {file: 'paper_slide', f: 236, vol: 0.4},
  ...[243, 264, 272].map((f) => ({file: 'ref_click', f, vol: 0.4})),
  {file: 'paper_slide', f: 261, vol: 0.5},
  ...(fold ? [{file: 'dissolve', f: 278, vol: 0.4}] : []),
];

export const Sfx: React.FC<{fold: boolean}> = ({fold}) => (
  <>
    {CUES(fold).map((c, i) => {
      const start = c.f / FPS - (c.peak ?? PEAK[c.file] ?? 0);
      const from = Math.max(0, Math.round(start * FPS));
      const trim = start < 0 ? Math.round(-start * FPS) : 0;
      return (
        <Sequence key={i} from={from} durationInFrames={c.len ? Math.round(c.len * FPS) : undefined} layout="none">
          <Audio src={staticFile(`sfx/${c.file}.wav`)} volume={c.vol * SFX_GAIN} startFrom={trim} />
        </Sequence>
      );
    })}
  </>
);
