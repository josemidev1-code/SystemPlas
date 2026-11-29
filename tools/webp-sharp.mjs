// Convierte a WebP la lista de rutas (JSON) que le pasa tools/webp.py. Necesita el paquete `sharp`
// accesible (NODE_PATH=<carpeta con node_modules> o instalado junto a este archivo).
import { createRequire } from 'node:module';
import { readFileSync, statSync, unlinkSync } from 'node:fs';
const require = createRequire(import.meta.url);
const sharp = require('sharp');
const jobs = JSON.parse(readFileSync(process.argv[2], 'utf8'));
let made = 0, saved = 0;
for (const { src, dst, png } of jobs) {
  await sharp(src).webp(png ? { quality: 88, alphaQuality: 90, effort: 5 } : { quality: 80, effort: 5 }).toFile(dst);
  const a = statSync(src).size, b = statSync(dst).size;
  if (b >= a) { unlinkSync(dst); continue; }   // si no ahorra, se queda el original
  made++; saved += a - b;
}
console.log(`WebP nuevos: ${made} de ${jobs.length}, ahorro: ${Math.round(saved / 1024)} KB`);
