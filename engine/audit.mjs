// Look at the whole picture before rendering: draw four frames a second and report layout problems.
//
//   node engine/audit.mjs videos/NAME        exits 1 when something has to be fixed
//
// What it finds:
//   error  a scene fails to draw (missing sentence id, missing equation, a mistake in the code)
//   error  text or an equation runs off the frame
//   error  two pieces of text overlap for a second or more
//   warn   text close to the edge, briefly overlapping, too small, too faint, or gone before it can be read
//   warn   nothing moves for 5 s or more while the narration goes on; an empty screen; an empty first frame
// A warning you decide to keep goes under "audit_allow" in video.json as a piece of its message.
// It only knows about text() and math(). It cannot see a label sitting on top of a drawing: look at the sheets for that.
import { readFileSync, writeFileSync, existsSync, mkdirSync } from 'node:fs';
import path from 'node:path';
import { loadTimeline, writeIndex, launch, openPage, gate, clock, cueAt, W, H } from './page.mjs';

const ROOT = path.resolve(process.argv[2] || '.');
const TL = loadTimeline(ROOT);
const cfg = existsSync(path.join(ROOT, 'video.json')) ? JSON.parse(readFileSync(path.join(ROOT, 'video.json'), 'utf8')) : {};
const allow = cfg.audit_allow || [];
const STEP = 0.25, EDGE = 40;
let BG = [7, 8, 10];
writeIndex(ROOT);

const words = s => (s.match(/[A-Za-z0-9'’]+/g) || []).length;
function rgba(c) {
  let m = /^#([0-9a-f]{6})$/i.exec(c); if (m) return [parseInt(m[1].slice(0, 2), 16), parseInt(m[1].slice(2, 4), 16), parseInt(m[1].slice(4, 6), 16), 1];
  m = /^rgba?\(([^)]+)\)$/.exec(c); if (m) { const p = m[1].split(',').map(Number); return [p[0], p[1], p[2], p[3] ?? 1]; }
  return [235, 230, 220, 1];
}
const lum = ([r, g, b]) => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
function contrast(color, alpha) { // against the background, with the text's transparency applied
  const [r, g, b, a] = rgba(color), k = a * alpha, mix = [r, g, b].map((v, i) => v * k + BG[i] * (1 - k));
  const a2 = lum(mix) + 0.05, b2 = lum(BG) + 0.05;
  return Math.max(a2, b2) / Math.min(a2, b2);
}
const show = it => it.kind === 'math' ? `equation ${it.str}` : `"${it.str.length > 60 ? it.str.slice(0, 57) + '...' : it.str}"`;

const browser = await launch();
const page = await openPage(browser, ROOT);
const found = new Map();   // message -> {level, n (samples), t (first time)}
const hit = (key, t) => { const f = found.get(key) || { n: 0, t }; f.n++; found.set(key, f); };
const seen = new Map();    // text -> {n, visible, best contrast, size, words}
const samples = [];        // {t, change, ink, count}
const drawErrors = new Map();

const firstSpeech = Math.min(...Object.values(TL.cues).map(c => c.start)), lastSpeech = Math.max(...Object.values(TL.cues).map(c => c.end));
for (let t = 0; t < TL.duration; t += STEP) {
  const r = await page.evaluate(t => { try { return window.auditFrame(t); } catch (e) { return { error: e.message }; } }, t);
  if (r.error) { if (!drawErrors.has(r.error)) drawErrors.set(r.error, t); continue; }
  BG = rgba(r.bg).slice(0, 3);
  const items = r.items.filter(i => !i.chrome), vis = items.filter(i => i.alpha >= 0.5);
  samples.push({ t, change: r.change, ink: r.ink, count: vis.length });
  for (const it of items) {
    if (it.alpha < 0.03) continue;
    const s = seen.get(it.kind + '|' + it.str) || { n: 0, visible: 0, best: 0, size: it.size, words: it.kind === 'math' ? 0 : words(it.str), it, t };
    s.n++; if (it.alpha >= 0.5) s.visible++; s.best = Math.max(s.best, contrast(it.color, it.alpha)); s.size = Math.min(s.size, it.size);
    seen.set(it.kind + '|' + it.str, s);
  }
  for (const it of vis) {
    const side = it.x0 < 0 ? 'left' : it.x1 > W ? 'right' : it.y0 < 0 ? 'top' : it.y1 > H ? 'bottom' : '';
    if (side) hit(`off|${show(it)} runs off the ${side} of the frame`, t);
    else if (it.x0 < EDGE || it.x1 > W - EDGE || it.y0 < EDGE || it.y1 > H - EDGE) hit(`edge|${show(it)} is within ${EDGE} px of the edge of the frame`, t);
  }
  const solid = vis.filter(i => i.alpha >= 0.6);
  for (let a = 0; a < solid.length; a++) for (let b = a + 1; b < solid.length; b++) {
    const A = solid[a], B = solid[b];
    if (A.str === B.str && Math.abs(A.x0 - B.x0) < 4 && Math.abs(A.y0 - B.y0) < 4) continue; // the same thing drawn twice
    const ox = Math.min(A.x1, B.x1) - Math.max(A.x0, B.x0) - 2, oy = Math.min(A.y1, B.y1) - Math.max(A.y0, B.y0) - 2;
    if (ox <= 0 || oy <= 0) continue;
    const small = Math.min((A.x1 - A.x0) * (A.y1 - A.y0), (B.x1 - B.x0) * (B.y1 - B.y0));
    if (ox * oy > 0.15 * small) hit(`overlap|${[show(A), show(B)].sort().join(' overlaps ')}`, t);
  }
}
await browser.close();

const out = [];  // {level, t, msg}
const add = (level, t, msg) => out.push({ level, t, msg });
for (const [msg, t] of drawErrors) add('error', t, `the scene fails to draw: ${msg}`);
for (const [key, f] of found) {
  const [kind, msg] = [key.slice(0, key.indexOf('|')), key.slice(key.indexOf('|') + 1)];
  if (f.n < 2) continue; // seen in a single frame: something passing through
  if (kind === 'off') add('error', f.t, msg);
  else if (kind === 'edge') add('warn', f.t, msg);
  else add(f.n * STEP >= 1 ? 'error' : 'warn', f.t, `${msg} (for ${(f.n * STEP).toFixed(1)} s)`);
}
for (const s of seen.values()) {
  if (s.it.kind === 'math' && s.n >= 2 && s.size < 28)
    add('warn', s.t, `${show(s.it)} is drawn at size ${s.size.toFixed(0)}: too small to read (44 or more for an equation that is read, 28 for a label). Split it or show the part that matters; do not shrink it to fit`);
  if (s.it.kind !== 'text' || s.n < 2) continue; // text that changes every frame (typing, counters) is not judged
  const capsOnly = s.it.str === s.it.str.toUpperCase(), floor = s.words >= 4 ? (capsOnly ? 20 : 24) : 16;
  if (s.size < floor) add('warn', s.t, `${show(s.it)} is ${s.size.toFixed(0)} px tall: too small to read on a phone (sentences 24 px or more, labels in capitals 20, short labels 16)`);
  if (s.words >= 3 && s.n >= 4 && s.best < 3) add('warn', s.t, `${show(s.it)} is too faint to read (contrast ${s.best.toFixed(1)} to 1; use 3 or more)`);
  const need = 0.75 * (0.5 + 0.3 * s.words), had = s.visible * STEP;
  if (s.words >= 3 && s.visible >= 1 && had < need) add('warn', s.t, `${show(s.it)} is readable for ${had.toFixed(1)} s; ${s.words} words need about ${need.toFixed(1)} s`);
}
const runs = (test, min) => { // stretches of consecutive samples that pass `test`, at least `min` seconds long
  const res = []; let a = null;
  for (const s of [...samples, null]) {
    if (s && test(s)) { if (a === null) a = s.t; } else if (a !== null) { const b = s ? s.t : TL.duration; if (b - a >= min) res.push([a, b]); a = null; }
  }
  return res;
};
for (const [a, b] of runs(s => s.change < 0.001 && s.t > firstSpeech && s.t < lastSpeech, 5))
  add('warn', a, `nothing moves for ${(b - a).toFixed(0)} s (to ${clock(b)}, sentences ${cueAt(TL, a)} to ${cueAt(TL, b)}). That is right while an equation is being read. Otherwise each thing the sentences name can arrive on its word`);
for (const [a, b] of runs(s => s.ink < 0.004 && s.t > 0.5 && s.t < lastSpeech, 1.5))
  add('warn', a, `the screen is empty for ${(b - a).toFixed(1)} s (to ${clock(b)})`);
if (samples.length && samples[0].ink < 0.004) add('warn', 0, 'the first frame is empty; it is the thumbnail, so start with the title or the first picture already showing');
const busiest = samples.reduce((m, s) => s.count > m.count ? s : m, { count: 0, t: 0 });
if (busiest.count > 12) add('warn', busiest.t, `${busiest.count} pieces of text and equations on screen at once: clear what is no longer needed`);

out.sort((a, b) => a.t - b.t);
const allowed = o => allow.find(a => o.msg.includes(a));
const kept = out.filter(o => !allowed(o)), errors = kept.filter(o => o.level === 'error'), warns = kept.filter(o => o.level === 'warn');
for (const o of kept) console.log(`${o.level === 'error' ? 'ERROR' : 'warn '}  ${clock(o.t).padStart(5)}  (${cueAt(TL, o.t)})  ${o.msg}`);
for (const o of out.filter(allowed)) console.log(`allowed ${clock(o.t).padStart(5)}  (${cueAt(TL, o.t)})  ${o.msg}`);
const summary = `${errors.length} errors, ${warns.length} warnings, ${out.length - kept.length} allowed; ${samples.length} frames looked at; busiest frame has ${busiest.count} pieces of text at ${clock(busiest.t)}`;
console.log(summary);
if (errors.length || warns.length) console.log('Fix every error. Fix each warning, or add a piece of its message to "audit_allow" in video.json if it is intended.');
mkdirSync(path.join(ROOT, 'out'), { recursive: true });
writeFileSync(path.join(ROOT, 'out', 'audit.json'), JSON.stringify({ summary, findings: out }, null, 1));
gate(ROOT, 'audit', errors.length + warns.length === 0, summary);
process.exit(errors.length + warns.length ? 1 : 0);
