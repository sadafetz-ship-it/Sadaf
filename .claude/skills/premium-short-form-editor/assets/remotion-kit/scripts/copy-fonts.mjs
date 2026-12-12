// Copies the look-alike fonts from @fontsource into public/fonts so Remotion can load them with staticFile().
import fs from 'node:fs'; import path from 'node:path';
const files = {
  'Inter-300.woff2': 'inter/files/inter-latin-300-normal.woff2',
  'Inter-300i.woff2': 'inter/files/inter-latin-300-italic.woff2',
  'Inter-500.woff2': 'inter/files/inter-latin-500-normal.woff2',
  'Inter-700.woff2': 'inter/files/inter-latin-700-normal.woff2',
  'Inter-800.woff2': 'inter/files/inter-latin-800-normal.woff2',
  'Playfair-700i.woff2': 'playfair-display/files/playfair-display-latin-700-italic.woff2',
  'Playfair-500i.woff2': 'playfair-display/files/playfair-display-latin-500-italic.woff2',
  'Bodoni-500.woff2': 'bodoni-moda/files/bodoni-moda-latin-500-normal.woff2',
  'Bodoni-600i.woff2': 'bodoni-moda/files/bodoni-moda-latin-600-italic.woff2',
  'InstrumentSerif-i.woff2': 'instrument-serif/files/instrument-serif-latin-400-italic.woff2',
  'Anton.woff2': 'anton/files/anton-latin-400-normal.woff2',
  'Oswald-600.woff2': 'oswald/files/oswald-latin-600-normal.woff2',
  'BebasNeue.woff2': 'bebas-neue/files/bebas-neue-latin-400-normal.woff2',
  'Montserrat-900i.woff2': 'montserrat/files/montserrat-latin-900-italic.woff2',
  'ArchivoBlack.woff2': 'archivo-black/files/archivo-black-latin-400-normal.woff2',
  'PinyonScript.woff2': 'pinyon-script/files/pinyon-script-latin-400-normal.woff2',
  'Quicksand-700.woff2': 'quicksand/files/quicksand-latin-700-normal.woff2',
  'Caveat-500.woff2': 'caveat/files/caveat-latin-500-normal.woff2',
};
const out = path.join('public', 'fonts'); fs.mkdirSync(out, { recursive: true });
for (const [dst, src] of Object.entries(files)) {
  const p = path.join('node_modules', '@fontsource', src);
  if (fs.existsSync(p)) fs.copyFileSync(p, path.join(out, dst)); else console.warn('missing', p);
}
console.log('fonts copied to public/fonts');
