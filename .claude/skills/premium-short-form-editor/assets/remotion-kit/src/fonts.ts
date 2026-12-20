import { continueRender, delayRender, staticFile } from 'remotion';

const FACES: [string, string, string, string][] = [
  ['Inter', 'Inter-300.woff2', '300', 'normal'], ['Inter', 'Inter-300i.woff2', '300', 'italic'],
  ['Inter', 'Inter-500.woff2', '400', 'normal'], ['Inter', 'Inter-500.woff2', '500', 'normal'],
  ['Inter', 'Inter-700.woff2', '700', 'normal'], ['Inter', 'Inter-800.woff2', '800', 'normal'],
  ['Playfair Display', 'Playfair-700i.woff2', '700', 'italic'], ['Playfair Display', 'Playfair-500i.woff2', '500', 'italic'],
  ['Bodoni Moda', 'Bodoni-500.woff2', '500', 'normal'], ['Bodoni Moda', 'Bodoni-600i.woff2', '600', 'italic'],
  ['Instrument Serif', 'InstrumentSerif-i.woff2', '400', 'italic'], ['Anton', 'Anton.woff2', '400', 'normal'],
  ['Oswald', 'Oswald-600.woff2', '600', 'normal'], ['Bebas Neue', 'BebasNeue.woff2', '400', 'normal'],
  ['Montserrat', 'Montserrat-900i.woff2', '900', 'italic'], ['Archivo Black', 'ArchivoBlack.woff2', '400', 'normal'],
  ['Pinyon Script', 'PinyonScript.woff2', '400', 'normal'], ['Quicksand', 'Quicksand-700.woff2', '700', 'normal'],
  ['Caveat', 'Caveat-500.woff2', '500', 'normal'],
];

let started = false;
/** Call once at module level of the root; blocks rendering until all faces are loaded. */
export const loadFonts = () => {
  if (started || typeof document === 'undefined') return; started = true;
  const h = delayRender('fonts');
  Promise.all(FACES.map(([fam, file, weight, style]) => {
    const f = new FontFace(fam, `url(${staticFile('fonts/' + file)}) format('woff2')`, { weight, style });
    return f.load().then((ff) => { document.fonts.add(ff); }).catch(() => undefined);
  })).then(() => continueRender(h));
};
