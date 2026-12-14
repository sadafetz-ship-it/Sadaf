// One theme per video: base world, ONE accent, a setup/hero type pair and a texture set.
// Presets are the 14 reference worlds (hex values sampled from the references; fonts are free look-alikes).
export type Texture = 'dotGrid' | 'gobo' | 'vignette' | 'grain' | 'paper' | 'glow';
export type Theme = {
  name: string;
  base: string;          // graphics background
  surface: string;       // cards, chips
  ink: string;           // text on base
  setup: string;         // setup words on footage
  accent: string;        // hero words, highlights, strokes
  accent2?: string;      // gradient partner for the accent (optional)
  semantic?: string;     // ONE meaning colour, e.g. red for negatives (optional)
  heroFont: string; heroWeight: number; heroItalic: boolean; heroCase: 'none' | 'uppercase';
  heroScaleX?: number;   // horizontal squeeze for condensed Didone looks
  heroSize: number;      // px on a 1080-wide canvas
  setupFont: string; setupWeight: number; setupItalic: boolean; setupSize: number;
  heroGlow?: string;     // css text-shadow for glowing heroes
  heroGradient?: boolean; // fill hero with accent -> accent2 gradient (V01 violet)
  textures: Texture[];
  captionY: number;      // vertical centre of the caption lockup, share of height
};

const base = { setupFont: 'Inter', setupWeight: 400, setupItalic: false, setupSize: 46, captionY: 0.6, heroScaleX: 1 };

export const themes: Record<string, Theme> = {
  creatorViolet: { ...base, name: 'creatorViolet (V01)', base: '#4B3686', surface: '#967CD9', ink: '#FFFFFF', setup: '#FFFFFF',
    accent: '#8F6FE0', accent2: '#3B1A8A', heroGradient: true, heroFont: 'Montserrat', heroWeight: 900, heroItalic: true, heroCase: 'uppercase', heroSize: 120,
    setupWeight: 300, textures: ['vignette'] },
  monoDark: { ...base, name: 'monoDark (V02)', base: '#020D05', surface: '#122315', ink: '#FFFFFF', setup: '#FFFFFF', accent: '#FFFFFF',
    heroFont: 'Inter', heroWeight: 800, heroItalic: false, heroCase: 'none', heroSize: 110, textures: ['vignette'] },
  boldYellow: { ...base, name: 'boldYellow (V03)', base: '#121412', surface: '#D8E021', ink: '#FFFFFF', setup: '#FFFFFF', accent: '#D8E021',
    heroFont: 'Inter', heroWeight: 800, heroItalic: false, heroCase: 'uppercase', heroSize: 130, textures: ['vignette', 'grain'] },
  warmEditorial: { ...base, name: 'warmEditorial (V04)', base: '#B29D8E', surface: '#F3E6D8', ink: '#3D2E23', setup: '#FFFFFF',
    accent: '#E8B79A', accent2: '#7A3E2E', heroFont: 'Bodoni Moda', heroWeight: 500, heroItalic: false, heroCase: 'none', heroSize: 120,
    textures: ['vignette', 'gobo'] },
  limeCreator: { ...base, name: 'limeCreator (V05)', base: '#120D0A', surface: '#E2F08A', ink: '#FFFFFF', setup: '#FFFFFF', accent: '#E2F08A',
    semantic: '#D33A2C', heroFont: 'Inter', heroWeight: 700, heroItalic: false, heroCase: 'none', heroSize: 110, textures: ['vignette', 'grain'] },
  paperOrange: { ...base, name: 'paperOrange (V06)', base: '#CCC2B8', surface: '#E6DDD3', ink: '#3A3532', setup: '#FFFFFF', accent: '#C77C33',
    accent2: '#F2B24A', heroFont: 'Quicksand', heroWeight: 700, heroItalic: false, heroCase: 'none', heroSize: 130,
    heroGlow: '0 0 18px rgba(242,178,74,.55), 0 0 42px rgba(217,116,30,.35)', textures: ['paper', 'vignette'] },
  creamFood: { ...base, name: 'creamFood (V07)', base: '#E5DECF', surface: '#F3EED9', ink: '#503221', setup: '#FFFFFF', accent: '#F29A1E',
    accent2: '#FFC24A', heroGradient: true, heroFont: 'Playfair Display', heroWeight: 700, heroItalic: true, heroCase: 'none', heroSize: 120, textures: ['gobo'] },
  butterMagazine: { ...base, name: 'butterMagazine (V08)', base: '#E6E6C9', surface: '#F4EBA0', ink: '#131212', setup: '#FFFFFF',
    accent: '#F4EBA0', heroFont: 'Playfair Display', heroWeight: 500, heroItalic: true, heroCase: 'none', heroSize: 120, textures: ['vignette'] },
  amberData: { ...base, name: 'amberData (V09)', base: '#ECE7DC', surface: '#D5D1C8', ink: '#1D1914', setup: '#FFFFFF', accent: '#F5A73A',
    semantic: '#D4633F', heroFont: 'Anton', heroWeight: 400, heroItalic: false, heroCase: 'uppercase', heroSize: 140,
    setupFont: 'Caveat', setupWeight: 500, setupSize: 52, textures: ['gobo', 'dotGrid', 'vignette'] },
  terracottaTiles: { ...base, name: 'terracottaTiles (V10)', base: '#EEE6DE', surface: '#CAAB9A', ink: '#7F5943', setup: '#FFFFFF',
    accent: '#B5654A', heroFont: 'Inter', heroWeight: 700, heroItalic: false, heroCase: 'none', heroSize: 100, textures: ['dotGrid'] },
  violetWhite: { ...base, name: 'violetWhite (V11)', base: '#EEF1F6', surface: '#E6DDFF', ink: '#171818', setup: '#FFFFFF', accent: '#7B5CFF',
    accent2: '#A58FF6', heroFont: 'Inter', heroWeight: 700, heroItalic: false, heroCase: 'none', heroSize: 100, textures: ['vignette'] },
  tealVenn: { ...base, name: 'tealVenn (V12)', base: '#00171A', surface: '#2B3631', ink: '#E2E6E7', setup: '#FFFFFF', accent: '#D6AD7A',
    accent2: '#2F7F6E', heroFont: 'Instrument Serif', heroWeight: 400, heroItalic: true, heroCase: 'none', heroScaleX: 0.82, heroSize: 170,
    setupWeight: 300, setupItalic: true, textures: ['dotGrid', 'vignette'] },
  neonPurple: { ...base, name: 'neonPurple (V13)', base: '#040110', surface: '#31154E', ink: '#FFFFFF', setup: '#FFFFFF', accent: '#D6C0E2',
    accent2: '#8A2BE2', heroFont: 'Bebas Neue', heroWeight: 400, heroItalic: false, heroCase: 'uppercase', heroSize: 150,
    heroGlow: '0 0 24px rgba(160,60,255,.6)', textures: ['glow', 'vignette'] },
  navySky: { ...base, name: 'navySky (V14)', base: '#000A13', surface: '#162A3A', ink: '#CDCDC9', setup: '#FFFFFF', accent: '#3EABF4',
    heroFont: 'Instrument Serif', heroWeight: 400, heroItalic: true, heroCase: 'none', heroScaleX: 0.85, heroSize: 160,
    setupWeight: 300, setupItalic: true, textures: ['vignette'] },
};
export const getTheme = (n: string): Theme => themes[n] ?? themes.tealVenn;
