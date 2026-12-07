// Typeset a video's equations once, ahead of rendering.
//   node engine/tex.mjs videos/NAME     reads math.json {id: "TeX"}, writes math.js (window.MATH)
// Each entry becomes an SVG with its size in em, so lib.js can draw it at any size and colour.
// An entry named "_preamble" holds \newcommand definitions (the paper's own macros) used by the others.
// \part{name}{...} inside an entry names a part of the equation, so that a scene can colour or box that part.
import { createRequire } from 'node:module';
import { readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
const require = createRequire(import.meta.url);
const { mathjax } = require('mathjax-full/js/mathjax.js');
const { TeX } = require('mathjax-full/js/input/tex.js');
const { SVG } = require('mathjax-full/js/output/svg.js');
const { liteAdaptor } = require('mathjax-full/js/adaptors/liteAdaptor.js');
const { RegisterHTMLHandler } = require('mathjax-full/js/handlers/html.js');
const { AllPackages } = require('mathjax-full/js/input/tex/AllPackages.js');

const dir = path.resolve(process.argv[2]);
const src = JSON.parse(readFileSync(path.join(dir, 'math.json'), 'utf8'));
const adaptor = liteAdaptor(); RegisterHTMLHandler(adaptor);
const doc = mathjax.document('', { InputJax: new TeX({ packages: AllPackages }), OutputJax: new SVG({ fontCache: 'none' }) });
const out = {}, PX = 200; // intrinsic pixels per em
const preamble = '\\newcommand{\\part}[2]{\\cssId{#1}{#2}}' + (src._preamble || '');
let failed = 0;
for (const [id, tex] of Object.entries(src)) {
  if (id.startsWith('_')) continue;
  let svg = adaptor.innerHTML(doc.convert(preamble + tex, { display: true }));
  const err = svg.match(/data-mjx-error="([^"]*)"/);
  if (err) { console.error(`TeX error in "${id}": ${err[1]}\n   ${tex}`); failed++; continue; }
  const [, , minY, w, h] = svg.match(/viewBox="(\S+) (\S+) (\S+) (\S+)"/).map(Number);
  svg = svg.replace(/ width="[^"]*"/, ` width="${(w / 1000 * PX).toFixed(1)}"`).replace(/ height="[^"]*"/, ` height="${(h / 1000 * PX).toFixed(1)}"`).replace(/ style="[^"]*"/, '');
  const parts = [...new Set([...svg.matchAll(/ id="([^"]+)"/g)].map(m => m[1]))];
  const bad = parts.find(n => !/^[A-Za-z][\w-]*$/.test(n));
  if (bad) { console.error(`in "${id}": the part name "${bad}" has to be letters, digits, - or _, starting with a letter`); failed++; continue; }
  out[id] = { w: w / 1000, h: h / 1000, a: -minY / 1000, svg, ...(parts.length ? { parts } : {}) };
}
if (failed) process.exit(1);
writeFileSync(path.join(dir, 'math.js'), 'window.MATH = ' + JSON.stringify(out) + ';\n');
console.log(`typeset ${Object.keys(out).length} equations -> ${path.join(dir, 'math.js')}`);
