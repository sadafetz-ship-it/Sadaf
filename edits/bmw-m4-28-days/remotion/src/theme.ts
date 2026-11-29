// BMW M4 edit — the user's circled palette (+ one derived ink)
export const C = {
  ivory: '#F3E8B8', butter: '#E8D98B', lilac: '#B99ACB', lav: '#8E78B5', amber: '#F4A64A', cyan: '#159CC2',
  ink: '#1A1428', // derived near-black lavender
  // aliases used by the shared fx helpers
  cream: '#F3E8B8', ember: '#F4A64A',
};
export const FPS = 30;
export const W = 1080;
export const H = 1920;
export const DURATION = 286;
export const CUT = {explain: 118, back: 187};
export const HEAVY_FILL = `linear-gradient(180deg,#FFFFFF 30%,${C.ivory} 70%,${C.butter} 100%)`;
export const HEAVY_FILTER = 'drop-shadow(0 3px 2px rgba(26,20,40,.9)) drop-shadow(0 0 14px rgba(26,20,40,.75)) drop-shadow(0 0 8px rgba(232,217,139,.3))';
export const GLASS: React.CSSProperties = {
  position: 'absolute', borderRadius: 52,
  background: 'linear-gradient(165deg,rgba(52,40,82,.92),rgba(26,20,40,.95) 60%)',
  border: '2px solid rgba(185,154,203,.8)', overflow: 'hidden',
  boxShadow: '0 30px 80px rgba(0,0,0,.55),0 0 30px rgba(21,156,194,.25),inset 0 -3px 0 rgba(21,156,194,.9),inset 0 -70px 80px -40px rgba(21,156,194,.45)',
};
import type React from 'react';
