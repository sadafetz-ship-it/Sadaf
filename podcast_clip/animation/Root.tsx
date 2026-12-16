import React from 'react';
import { Composition } from 'remotion';
import { Edit, EditProps } from './Edit';
import { Showcase, SHOWCASE_FRAMES } from './Showcase';
import { loadFonts } from './fonts';
import { Story, TOTAL as STORY_TOTAL } from './Story';

loadFonts();

const emptyTimeline: EditProps = { video: 'input.mp4', timeline: { fps: 30, canvas: [1080, 1920], scenes: [], captions: [] } };

export const Root: React.FC = () => (
  <>
    <Composition id="Story" component={Story} width={1080} height={1920} fps={30} durationInFrames={STORY_TOTAL} />
    <Composition id="Showcase" component={Showcase} width={1080} height={1920} fps={30} durationInFrames={SHOWCASE_FRAMES} />
    <Composition id="Edit" component={Edit as any} width={1080} height={1920} fps={30} durationInFrames={300}
      defaultProps={emptyTimeline as any}
      calculateMetadata={({ props }: { props: any }) => {
        const t = (props as EditProps).timeline;
        const end = Math.max(30, ...t.scenes.map((s) => s.out_f), ...t.captions.map((c) => c.out_f));
        return { durationInFrames: end, fps: t.fps ?? 30, width: t.canvas?.[0] ?? 1080, height: t.canvas?.[1] ?? 1920 };
      }} />
  </>
);
