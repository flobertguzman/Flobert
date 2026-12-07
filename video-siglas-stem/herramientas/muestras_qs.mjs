// Fotogramas sueltos de «¿Qué son las carreras STEM?» para revisar el diseño. Uso: node herramientas/muestras_qs.mjs 14 80 200 …
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import { existsSync, mkdirSync } from 'node:fs';
import path from 'node:path';

const frames = process.argv.slice(2).map(Number);
const CHROME_NUBE = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const browserExecutable = process.env.NAVEGADOR || (existsSync(CHROME_NUBE) ? CHROME_NUBE : null); // en local Remotion usa su propio navegador
mkdirSync('out/qs', { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts') });
const composition = await selectComposition({ serveUrl, id: 'Que-son-STEM-16x9', browserExecutable });
for (const frame of frames) {
  const output = `out/qs/f_${frame}.png`;
  await renderStill({ serveUrl, composition, frame, output, browserExecutable, scale: 0.5 });
  console.log('ok', output);
}
