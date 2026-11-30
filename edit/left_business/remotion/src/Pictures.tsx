// Photo cards (Figma AI photos) placed into the talking-head edit, in the style of the user's references:
// rounded photo with a glowing accent border, dark label strip with a bold italic title + small subtitle.
import React from 'react';
import {Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {C, GRAD} from './theme';
import {cl, Shine, spring3D} from './fx';

type Card = {file: string; at: number; out: number; x: number; y: number; w: number; title: string; sub: string; rot?: number; dir?: 'up' | 'down' | 'right' | 'left';
  layer: 'front' | 'A' | 'B' | 'C'};

export const CARDS: Card[] = [
  {file: '01_agency_desk_night', at: 47, out: 112, x: 22, y: 640, w: 250, title: 'My agency', sub: '$30K business · client work', rot: -4, dir: 'left', layer: 'front'},
  {file: '02_digital_product_laptop', at: 120, out: 156, x: 22, y: 640, w: 250, title: 'Digital products', sub: 'low-ticket · sell once', rot: -4, dir: 'left', layer: 'front'},
  {file: '03_burnout_desk', at: 196, out: 247, x: 640, y: 450, w: 400, title: 'Burnout', sub: 'every night, for years', rot: 3, dir: 'right', layer: 'A'},
  {file: '04_clock_2am', at: 300, out: 345, x: 732, y: 170, w: 320, title: '12-hour days', sub: '9 AM → 9 PM, every day', rot: 3, dir: 'right', layer: 'front'},
  {file: '05_calendar_weekends', at: 383, out: 425, x: 732, y: 170, w: 320, title: 'No weekends', sub: '7 days on client work', rot: -3, dir: 'right', layer: 'front'},
  {file: '06_family_dinner_missed', at: 451, out: 482, x: 360, y: 925, w: 360, title: 'Missed again', sub: 'family dinner · friends night', rot: -2, dir: 'up', layer: 'B'},
  {file: '07_gym_bag_cold_meal', at: 528, out: 640, x: 732, y: 170, w: 320, title: 'Skipped', sub: 'gym · meals · me-time', rot: 3, dir: 'right', layer: 'front'},
  {file: '08_phone_new_sales', at: 662, out: 700, x: 732, y: 160, w: 330, title: 'New sale', sub: 'digital products · live', rot: -3, dir: 'right', layer: 'front'},
  {file: '09_audience_crowd', at: 830, out: 862, x: 360, y: 24, w: 360, title: 'Your audience', sub: 'they buy · you create', rot: -2, dir: 'down', layer: 'C'},
  {file: '10_starter_pack_flatlay', at: 872, out: 905, x: 732, y: 220, w: 320, title: 'Starter pack', sub: 'link in bio', rot: 3, dir: 'right', layer: 'front'},
];

const PhotoCard: React.FC<{c: Card}> = ({c}) => {
  const f = useCurrentFrame();
  if (f < c.at - 1 || f > c.out + 16) return null;
  const e = spring3D(f, c.at, c.out >= 905 ? undefined : c.out, c.dir ?? 'up');
  const photoH = Math.round((c.w - 16) * 0.68);
  const flash = interpolate(f, [c.at, c.at + 3, c.at + 11], [0.9, 0.8, 0], cl);
  const big = c.w >= 400;
  return (
    <div style={{position: 'absolute', left: c.x, top: c.y, width: c.w, ...e,
      transform: `${e.transform} rotate(${c.rot ?? 0}deg)`}}>
      {/* gradient border + glow */}
      <div style={{position: 'absolute', inset: -2, borderRadius: 32, background: GRAD, opacity: 0.9,
        boxShadow: `0 0 34px rgba(101,126,252,.55),0 0 70px rgba(192,82,233,.35),0 30px 60px rgba(0,0,0,.6)`}} />
      <div style={{position: 'relative', borderRadius: 30, padding: 8, overflow: 'hidden', background: 'linear-gradient(180deg,#0D1236 0%,#070A1F 100%)'}}>
        <div style={{position: 'relative', height: photoH, borderRadius: 22, overflow: 'hidden'}}>
          <Img src={staticFile(`photos/${c.file}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${1.08 - 0.08 * interpolate(f, [c.at, c.out + 16], [0, 1], cl)})`}} />
          <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg,transparent 55%,rgba(7,10,31,.7) 100%)'}} />
          {flash > 0 ? <div style={{position: 'absolute', inset: 0, background: '#F4F6FF', opacity: flash}} /> : null}
        </div>
        <div style={{padding: big ? '14px 14px 10px' : '10px 10px 6px', fontFamily: 'Inter'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
            <span style={{width: big ? 12 : 10, height: big ? 12 : 10, borderRadius: '50%', background: C.magenta, boxShadow: `0 0 10px ${C.magenta}`}} />
            <span style={{fontSize: big ? 38 : 28, fontWeight: 800, fontStyle: 'italic', letterSpacing: -1, color: '#fff', whiteSpace: 'nowrap'}}>{c.title}</span>
          </div>
          <div style={{fontSize: big ? 20 : 16, color: 'rgba(214,222,255,.7)', marginTop: 4, whiteSpace: 'nowrap'}}>{c.sub}</div>
        </div>
        <Shine at={c.at + 8} />
      </div>
    </div>
  );
};

export const Pictures: React.FC<{layer: Card['layer'] | 'behind'}> = ({layer}) => <>{CARDS.filter((c) => c.layer === layer).map((c) => <PhotoCard key={c.file} c={c} />)}</>;
