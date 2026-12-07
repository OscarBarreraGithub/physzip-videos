// Shared constants, timing helpers and drawing primitives for every video.
// Every primitive multiplies into the current ctx.globalAlpha, so a scene's
// crossfade alpha carries through everything it draws.
const W = 1920, H = 1080;
// Keep what must be read inside SAFE. The player draws the section label above y0.
const SAFE = { x0: 120, x1: 1800, y0: 150, y1: 1010 };
const cv = document.getElementById('c');
const ctx = cv.getContext('2d');
const DUR = TL.duration;
// `video audit` switches this on and reads back where every piece of text and every equation was drawn.
const AUDIT = { on: false, chrome: false, items: [] };
function auditBox(kind, str, x0, y0, x1, y1, size, color) {
  const m = ctx.getTransform(), xs = [], ys = [];
  for (const [x, y] of [[x0, y0], [x1, y0], [x0, y1], [x1, y1]]) { xs.push(m.a * x + m.c * y + m.e); ys.push(m.b * x + m.d * y + m.f); }
  AUDIT.items.push({ kind, str, x0: Math.min(...xs), y0: Math.min(...ys), x1: Math.max(...xs), y1: Math.max(...ys),
    size: size * Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)), color, alpha: ctx.globalAlpha, chrome: AUDIT.chrome });
}

const COL = {
  bg: '#07080a', ink: '#ebe6dc', dim: 'rgba(235,230,220,0.58)', faint: 'rgba(235,230,220,0.3)',
  ghost: 'rgba(235,230,220,0.12)', line: 'rgba(185,198,215,0.34)', lineSoft: 'rgba(185,198,215,0.16)',
  cyan: '#78d2e8', orange: '#f2953f', card: '#0e1116', card2: '#12161c',
};
// What a style may change (styles/NAME/style.js runs right after this file): the palette in COL, the three font
// stacks, these knobs, and any drawing function, by assigning a new one to its name.
// COL.cyan is the first accent (what is being pointed at); COL.orange is the second (the result, what matters most).
const STYLE = { name: 'slate', glow: 1, vignette: 0.5, noteScale: 1.3, kicker: 24, frameStart: null, overlay: null, label: true };
// The fonts in engine/fonts come first, so a video is laid out the same on every machine.
let SERIF = 'Newsreader, "Iowan Old Style", Georgia, serif';
let SANS = 'Figtree, "Avenir Next", "Helvetica Neue", Helvetica, sans-serif';
let MONO = '"JetBrains Mono", "SF Mono", Menlo, monospace';
const FONT_FACES = ['400 20px Newsreader', '600 20px Newsreader', 'italic 400 20px Newsreader', '400 20px Figtree', '600 20px Figtree', '400 20px "JetBrains Mono"'];
const ital = s => `italic 400 ${s}px ${SERIF}`;
const serif = (s, w = 400) => `${w} ${s}px ${SERIF}`;
const caps = (s, w = 600) => `${w} ${s}px ${SANS}`;
const mono = (s, w = 400) => `${w} ${s}px ${MONO}`;

// ---------- math ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, u) => a + (b - a) * u;
const seg = (t, a, b) => clamp((t - a) / (b - a));
const eio = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
const eo = u => 1 - Math.pow(1 - u, 3);
const ei = u => u * u * u;
const win = (t, a, b, fi = 0.4, fo = 0.4) => seg(t, a, a + fi) * (1 - seg(t, b - fo, b));
function mulberry32(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function hash2(a, b) { let h = Math.imul(a + 7, 73856093) ^ Math.imul(b + 13, 19349663); h ^= h >>> 13; h = Math.imul(h, 0x5bd1e995); h ^= h >>> 15; return h >>> 0; }
const fmt = n => Math.round(n).toLocaleString('en-US');

// ---------- narration cues ----------
function cue(id) { const c = TL.cues[id]; if (!c) throw new Error('missing cue ' + id); return c; }
const cs = id => cue(id).start;
const ce = id => cue(id).end;
const at = (id, f) => { const c = cue(id); return c.start + (c.end - c.start) * f; };
window.cueTime = (id, f = 0) => at(id, f);
// When a word of a sentence is spoken: cw('12.3', 'ladder'), or cw('12.3', 'the', 2) for its second use.
// Measured times come from `video check`; before that runs, the time is estimated from the letter count.
function cw(id, word, nth = 1) {
  const c = cue(id), toks = c.text.match(/[A-Za-z0-9'’]+/g) || [], want = String(word).toLowerCase();
  let idx = -1, k = 0;
  for (let i = 0; i < toks.length; i++) if (toks[i].toLowerCase() === want && ++k === nth) { idx = i; break; }
  if (idx < 0) throw new Error(`sentence ${id} has no word "${word}"${nth > 1 ? ' #' + nth : ''}: ${c.text}`);
  if (c.w && c.w[idx] != null) return c.w[idx];
  let before = 0, total = 0;
  toks.forEach((tk, i) => { if (i < idx) before += tk.length + 1; total += tk.length + 1; });
  return c.start + (c.end - c.start) * before / total;
}

// Draw something that belongs to the picture and is not there to be read: a thumbnail, a film frame in the
// distance. `video audit` leaves the text and equations drawn inside fn out of its measurements.
function decor(fn) { const was = AUDIT.chrome; AUDIT.chrome = true; try { fn(); } finally { AUDIT.chrome = was; } }

// ---------- text ----------
function text(str, x, y, font, color, alpha = 1, align = 'left', ls = 0) {
  if (alpha <= 0.002 || !str) return;
  ctx.save(); ctx.globalAlpha *= alpha; ctx.font = font; ctx.fillStyle = color; ctx.textAlign = align;
  ctx.textBaseline = 'alphabetic'; ctx.letterSpacing = ls + 'px'; ctx.fillText(str, x, y);
  if (AUDIT.on) { const m = ctx.measureText(str); auditBox('text', str, x - m.actualBoundingBoxLeft, y - m.actualBoundingBoxAscent, x + m.actualBoundingBoxRight, y + m.actualBoundingBoxDescent, parseFloat((font.match(/([\d.]+)px/) || [0, 0])[1]), color); }
  ctx.restore();
}
function textW(str, font, ls = 0) { ctx.save(); ctx.font = font; ctx.letterSpacing = ls + 'px'; const w = ctx.measureText(str).width; ctx.restore(); return w; }
function wrapLines(str, font, maxW) {
  const words = str.split(' '), lines = []; let cur = '';
  for (const w of words) { const next = cur ? cur + ' ' + w : w; if (textW(next, font) > maxW && cur) { lines.push(cur); cur = w; } else cur = next; }
  if (cur) lines.push(cur); return lines;
}
function wrap(str, x, y, maxW, lh, font, color, alpha = 1, align = 'left') {
  const lines = wrapLines(str, font, maxW); lines.forEach((l, i) => text(l, x, y + i * lh, font, color, alpha, align)); return lines.length;
}
const typed = (str, u) => str.slice(0, Math.floor(str.length * clamp(u)));

// ---------- shapes ----------
function rrect(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
function box(x, y, w, h, o = {}) {
  const { r = 14, stroke = COL.line, fill = null, alpha = 1, lw = 1.5, glow = 0, glowColor = COL.cyan, dash = null } = o;
  if (alpha <= 0.002) return;
  ctx.save(); ctx.globalAlpha *= alpha; rrect(x, y, w, h, r);
  if (fill) { ctx.fillStyle = fill; ctx.fill(); }
  if (stroke) { if (dash) ctx.setLineDash(dash); if (glow > 0) { ctx.shadowColor = glowColor; ctx.shadowBlur = (glow) * STYLE.glow; } ctx.lineWidth = lw; ctx.strokeStyle = stroke; ctx.stroke(); }
  ctx.restore();
}
function dot(x, y, r, color, alpha = 1, glow = 0) {
  if (alpha <= 0.002) return;
  ctx.save(); ctx.globalAlpha *= alpha; if (glow) { ctx.shadowColor = color; ctx.shadowBlur = (glow) * STYLE.glow; }
  ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fillStyle = color; ctx.fill(); ctx.restore();
}
function circle(x, y, r, color, alpha = 1, lw = 1.5, p = 1) {
  if (alpha <= 0.002 || p <= 0) return;
  ctx.save(); ctx.globalAlpha *= alpha; ctx.beginPath(); ctx.arc(x, y, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * p);
  ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.stroke(); ctx.restore();
}
function glowSpot(x, y, r, rgb, a) {
  if (a <= 0.002) return;
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(1, `rgba(${rgb},0)`);
  ctx.save(); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r); ctx.restore();
}
// partial straight line, u in [0,1]
function lineP(x0, y0, x1, y1, u = 1, o = {}) {
  const { color = COL.line, lw = 1.5, alpha = 1, dash = null, glow = 0 } = o;
  if (u <= 0 || alpha <= 0.002) return;
  ctx.save(); ctx.globalAlpha *= alpha; ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.lineCap = 'round';
  if (dash) ctx.setLineDash(dash); if (glow) { ctx.shadowColor = color; ctx.shadowBlur = (glow) * STYLE.glow; }
  ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(lerp(x0, x1, u), lerp(y0, y1, u)); ctx.stroke(); ctx.restore();
}
// partial quadratic curve bowing sideways by `bend` px; returns the head point
function curveP(ax, ay, bx, by, bend, u = 1, o = {}) {
  const { color = COL.line, lw = 1.5, alpha = 1, glow = 0, dash = null } = o;
  const mx = (ax + bx) / 2, my = (ay + by) / 2, dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy) || 1;
  const qx = mx + (dy / L) * bend, qy = my - (dx / L) * bend;
  const pt = v => [(1 - v) * (1 - v) * ax + 2 * (1 - v) * v * qx + v * v * bx, (1 - v) * (1 - v) * ay + 2 * (1 - v) * v * qy + v * v * by];
  if (u > 0 && alpha > 0.002) {
    ctx.save(); ctx.globalAlpha *= alpha; ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.lineCap = 'round';
    if (dash) ctx.setLineDash(dash); if (glow) { ctx.shadowColor = color; ctx.shadowBlur = (glow) * STYLE.glow; }
    ctx.beginPath(); const N = 80; for (let k = 0; k <= N * u; k++) { const [px, py] = pt(k / N); k ? ctx.lineTo(px, py) : ctx.moveTo(px, py); } ctx.stroke(); ctx.restore();
  }
  return pt(clamp(u));
}
function check(x, y, s, u, color = COL.orange, lw = 3, alpha = 1) {
  if (u <= 0) return; const p = [[x - s * 0.5, y], [x - s * 0.15, y + s * 0.35], [x + s * 0.55, y - s * 0.4]];
  const l1 = Math.hypot(p[1][0] - p[0][0], p[1][1] - p[0][1]), l2 = Math.hypot(p[2][0] - p[1][0], p[2][1] - p[1][1]), d = u * (l1 + l2);
  ctx.save(); ctx.globalAlpha *= alpha; ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.beginPath(); ctx.moveTo(...p[0]);
  if (d <= l1) ctx.lineTo(lerp(p[0][0], p[1][0], d / l1), lerp(p[0][1], p[1][1], d / l1));
  else { ctx.lineTo(...p[1]); const v = (d - l1) / l2; ctx.lineTo(lerp(p[1][0], p[2][0], v), lerp(p[1][1], p[2][1], v)); }
  ctx.stroke(); ctx.restore();
}
function cross(x, y, s, u, color = COL.orange, lw = 3, alpha = 1) {
  lineP(x - s, y - s, x + s, y + s, seg(u, 0, 0.5), { color, lw, alpha });
  lineP(x + s, y - s, x - s, y + s, seg(u, 0.5, 1), { color, lw, alpha });
}

// An input card: small-caps kind over an italic title
function card(cx, cy, o = {}) {
  const { kind = 'PAPER', title = '', alpha = 1, rot = 0, w = 250, h = 66, border = COL.line, scale = 1 } = o;
  if (alpha <= 0.002) return;
  ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(scale, scale);
  rrect(-w / 2, -h / 2, w, h, 10); ctx.fillStyle = COL.card; ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = border; ctx.stroke();
  text(kind, -w / 2 + 18, -h / 2 + 24, caps(12), COL.cyan, 0.75, 'left', 2);
  text(title, -w / 2 + 18, h / 2 - 15, ital(22), COL.ink, 0.92);
  ctx.restore();
}
// A pill label; returns its width
function chip(x, y, label, o = {}) {
  const { font = ital(22), color = COL.ink, stroke = COL.line, fill = COL.card, alpha = 1, align = 'left', h = 42, pad = 18, glow = 0, glowColor = COL.orange } = o;
  const w = textW(label, font) + pad * 2; const x0 = align === 'center' ? x - w / 2 : align === 'right' ? x - w : x;
  if (alpha > 0.002) { box(x0, y - h / 2, w, h, { r: h / 2, stroke, fill, alpha, glow, glowColor }); text(label, x0 + pad, y + h * 0.17, font, color, alpha); }
  return w;
}
// ---------- line icons (centred on x,y; s = size) ----------
function icon(kind, x, y, s, o = {}) {
  const { color = COL.ink, alpha = 1, lw = 2 } = o;
  if (alpha <= 0.002) return;
  ctx.save(); ctx.globalAlpha *= alpha; ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const k = s / 2; ctx.beginPath();
  switch (kind) {
    case 'talk': ctx.roundRect(x - k, y - k * 0.8, 2 * k, k * 1.2, 3); ctx.moveTo(x, y + k * 0.4); ctx.lineTo(x, y + k * 0.85); ctx.moveTo(x - k * 0.45, y + k * 0.85); ctx.lineTo(x + k * 0.45, y + k * 0.85);
      ctx.moveTo(x - k * 0.6, y + k * 0.05); ctx.lineTo(x - k * 0.2, y - k * 0.3); ctx.lineTo(x + k * 0.15, y - k * 0.05); ctx.lineTo(x + k * 0.6, y - k * 0.5); break;
    case 'person': ctx.arc(x, y - k * 0.35, k * 0.38, 0, Math.PI * 2); ctx.moveTo(x - k * 0.75, y + k * 0.85); ctx.quadraticCurveTo(x - k * 0.7, y + k * 0.1, x, y + k * 0.12); ctx.quadraticCurveTo(x + k * 0.7, y + k * 0.1, x + k * 0.75, y + k * 0.85); break;
    case 'coffee': ctx.moveTo(x - k * 0.7, y - k * 0.2); ctx.lineTo(x - k * 0.55, y + k * 0.75); ctx.lineTo(x + k * 0.4, y + k * 0.75); ctx.lineTo(x + k * 0.55, y - k * 0.2); ctx.closePath();
      ctx.moveTo(x + k * 0.5, y); ctx.arc(x + k * 0.62, y + k * 0.22, k * 0.24, -Math.PI / 2, Math.PI / 2);
      ctx.moveTo(x - k * 0.25, y - k * 0.45); ctx.quadraticCurveTo(x - k * 0.4, y - k * 0.7, x - k * 0.2, y - k * 0.95); ctx.moveTo(x + k * 0.1, y - k * 0.45); ctx.quadraticCurveTo(x - k * 0.05, y - k * 0.7, x + k * 0.15, y - k * 0.95); break;
    case 'paper': ctx.moveTo(x - k * 0.6, y - k); ctx.lineTo(x + k * 0.25, y - k); ctx.lineTo(x + k * 0.6, y - k * 0.65); ctx.lineTo(x + k * 0.6, y + k); ctx.lineTo(x - k * 0.6, y + k); ctx.closePath();
      for (let i = 0; i < 3; i++) { ctx.moveTo(x - k * 0.35, y - k * 0.3 + i * k * 0.35); ctx.lineTo(x + k * 0.35, y - k * 0.3 + i * k * 0.35); } break;
    case 'chat': ctx.roundRect(x - k, y - k * 0.75, 2 * k, k * 1.3, k * 0.35); ctx.moveTo(x - k * 0.4, y + k * 0.55); ctx.lineTo(x - k * 0.55, y + k * 0.95); ctx.lineTo(x - k * 0.05, y + k * 0.55); break;
    case 'ai': { const p = (a, r) => [x + Math.cos(a) * r, y + Math.sin(a) * r]; ctx.moveTo(...p(-Math.PI / 2, k)); for (let i = 1; i <= 8; i++) ctx.lineTo(...p(-Math.PI / 2 + i * Math.PI / 4, i % 2 ? k * 0.32 : k)); ctx.closePath(); break; }
    case 'folder': ctx.moveTo(x - k, y - k * 0.55); ctx.lineTo(x - k * 0.35, y - k * 0.55); ctx.lineTo(x - k * 0.2, y - k * 0.35); ctx.lineTo(x + k, y - k * 0.35); ctx.lineTo(x + k, y + k * 0.7); ctx.lineTo(x - k, y + k * 0.7); ctx.closePath(); break;
    case 'server': for (let i = 0; i < 3; i++) { ctx.roundRect(x - k, y - k + i * k * 0.7, 2 * k, k * 0.55, 4); } break;
    case 'laptop': ctx.roundRect(x - k * 0.75, y - k * 0.7, k * 1.5, k * 1.05, 4); ctx.moveTo(x - k, y + k * 0.55); ctx.lineTo(x + k, y + k * 0.55); break;
    case 'cluster': for (let i = 0; i < 3; i++) ctx.roundRect(x - k + i * k * 0.72, y - k, k * 0.55, 2 * k, 3); break;
    case 'browser': ctx.roundRect(x - k, y - k * 0.75, 2 * k, k * 1.5, 5); ctx.moveTo(x - k, y - k * 0.35); ctx.lineTo(x + k, y - k * 0.35); break;
    case 'lock': ctx.roundRect(x - k * 0.6, y - k * 0.1, k * 1.2, k * 0.95, 4); ctx.moveTo(x - k * 0.38, y - k * 0.1); ctx.arc(x, y - k * 0.1, k * 0.38, Math.PI, 0); break;
    case 'box': ctx.moveTo(x - k, y - k * 0.4); ctx.lineTo(x, y - k * 0.85); ctx.lineTo(x + k, y - k * 0.4); ctx.lineTo(x, y + 0.05 * k); ctx.closePath(); ctx.moveTo(x - k, y - k * 0.4); ctx.lineTo(x - k, y + k * 0.5); ctx.lineTo(x, y + k * 0.95); ctx.lineTo(x + k, y + k * 0.5); ctx.lineTo(x + k, y - k * 0.4); ctx.moveTo(x, y + 0.05 * k); ctx.lineTo(x, y + k * 0.95); break;
  }
  ctx.stroke(); ctx.restore();
}

// Shared registry; scene files push into it and player.js draws them
const SCENES = [];
function scene(fromSec, toSec, draw) { SCENES.push({ fromSec, toSec, draw }); }

// ---------- arrows and paths ----------
// straight arrow drawn up to fraction u; the head appears once the shaft is long enough
function arrow(x0, y0, x1, y1, u = 1, o = {}) {
  const { color = COL.ink, lw = 2, alpha = 1, head = 11, dash = null, glow = 0 } = o;
  if (u <= 0 || alpha <= 0.002) return;
  const hx = lerp(x0, x1, u), hy = lerp(y0, y1, u), ang = Math.atan2(y1 - y0, x1 - x0);
  lineP(x0, y0, hx, hy, 1, { color, lw, alpha, dash, glow });
  if (Math.hypot(hx - x0, hy - y0) < head) return;
  ctx.save(); ctx.globalAlpha *= alpha; ctx.fillStyle = color; ctx.beginPath(); ctx.moveTo(hx, hy);
  ctx.lineTo(hx - head * Math.cos(ang - 0.42), hy - head * Math.sin(ang - 0.42)); ctx.lineTo(hx - head * Math.cos(ang + 0.42), hy - head * Math.sin(ang + 0.42));
  ctx.closePath(); ctx.fill(); ctx.restore();
}
// polyline through [x, y] points, drawn up to fraction u
function poly(pts, u = 1, o = {}) {
  const { color = COL.line, lw = 2, alpha = 1, dash = null, glow = 0, fill = null, close = false } = o;
  const n = Math.floor((pts.length - 1) * clamp(u)) + 1;
  if (n < 2 || alpha <= 0.002) return;
  ctx.save(); ctx.globalAlpha *= alpha; ctx.lineWidth = lw; ctx.strokeStyle = color; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  if (dash) ctx.setLineDash(dash); if (glow) { ctx.shadowColor = color; ctx.shadowBlur = (glow) * STYLE.glow; }
  ctx.beginPath(); for (let i = 0; i < n; i++) i ? ctx.lineTo(pts[i][0], pts[i][1]) : ctx.moveTo(pts[i][0], pts[i][1]);
  if (close) ctx.closePath(); if (fill) { ctx.fillStyle = fill; ctx.fill(); } ctx.stroke(); ctx.restore();
}

// ---------- typeset equations (see tex.mjs) ----------
const MATH_IMG = {}, MATH_TINT = new Map(), MATH_BOX = {};
function mathReady() {
  const load = (key, svg) => new Promise(res => {
    const img = new Image(); img.onload = () => { MATH_IMG[key] = img; res(); }; img.onerror = () => res();
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg.replace(/currentColor/g, '#ffffff'));
  });
  // a picture of one named part alone: the same equation with everything outside the part made invisible
  const only = (svg, n) => svg.replace('<g ', `<style>path,rect,line,ellipse,text{opacity:0}#${n} path,#${n} rect,#${n} line,#${n} ellipse,#${n} text{opacity:1}</style><g `);
  return Promise.all(Object.entries(window.MATH || {}).flatMap(([id, m]) =>
    [load(id, m.svg), ...(m.parts || []).map(n => load(id + '#' + n, only(m.svg, n)))]));
}
// size of equation `id` at font size `size`: {w, h, up (above the baseline), down (below it)} in px
function mathSize(id, size) { const m = (window.MATH || {})[id]; if (!m) throw new Error('missing equation ' + id); return { w: m.w * size, h: m.h * size, up: m.a * size, down: (m.h - m.a) * size }; }
function mathTint(key, img, w, h, color, size) {
  const k = key + '|' + color + '|' + Math.round(size);
  let c = MATH_TINT.get(k);
  if (!c) {
    c = document.createElement('canvas'); c.width = Math.ceil(w * 2); c.height = Math.ceil(h * 2);
    const g = c.getContext('2d'); g.drawImage(img, 0, 0, c.width, c.height);
    g.globalCompositeOperation = 'source-in'; g.fillStyle = color; g.fillRect(0, 0, c.width, c.height); MATH_TINT.set(k, c);
  }
  return c;
}
// draw equation `id` with its baseline at y; size is the font size in px; returns its width
function math(id, x, y, size, color = COL.ink, alpha = 1, align = 'center') {
  const m = (window.MATH || {})[id], img = MATH_IMG[id];
  if (!m || !img) throw new Error('missing equation ' + id);
  const w = m.w * size, h = m.h * size;
  if (alpha <= 0.002) return w;
  const x0 = align === 'center' ? x - w / 2 : align === 'right' ? x - w : x;
  ctx.save(); ctx.globalAlpha *= alpha; ctx.drawImage(mathTint(id, img, w, h, color, size), x0, y - m.a * size, w, h);
  if (AUDIT.on) auditBox('math', id, x0, y - m.a * size, x0 + w, y - m.a * size + h, size, color);
  ctx.restore();
  return w;
}
// One named part of equation `id`, written \part{name}{...} in math.json. With the same x, y, size and align as
// math(), the part lies exactly over the whole equation, so drawing it in another colour lights that term up.
// Returns the part's box on screen {x, y, w, h, cx, cy}, for a frame, a brace or an arrow. alpha 0 draws nothing
// and still returns the box.
function mathPart(id, part, x, y, size, color = COL.ink, alpha = 1, align = 'center') {
  const m = (window.MATH || {})[id], key = id + '#' + part, img = MATH_IMG[key];
  if (!m || !img) throw new Error(`missing part "${part}" of equation ${id}: write \\part{${part}}{...} in math.json`);
  const w = m.w * size, h = m.h * size, x0 = align === 'center' ? x - w / 2 : align === 'right' ? x - w : x, y0 = y - m.a * size;
  let b = MATH_BOX[key];
  if (!b) { // where the part lies inside the equation, in fractions of its size, read once from the part's picture
    const c = document.createElement('canvas'); c.width = 800; c.height = Math.max(1, Math.round(800 * m.h / m.w));
    const g = c.getContext('2d'); g.drawImage(img, 0, 0, c.width, c.height);
    const d = g.getImageData(0, 0, c.width, c.height).data; let x1 = c.width, y1 = c.height, x2 = -1, y2 = -1;
    for (let q = 0; q < c.height; q++) for (let r = 0; r < c.width; r++) if (d[(q * c.width + r) * 4 + 3] > 20) { if (r < x1) x1 = r; if (r > x2) x2 = r; if (q < y1) y1 = q; if (q > y2) y2 = q; }
    b = MATH_BOX[key] = x2 < 0 ? [0, 0, 1, 1] : [x1 / c.width, y1 / c.height, (x2 + 1) / c.width, (y2 + 1) / c.height];
  }
  const bx = { x: x0 + b[0] * w, y: y0 + b[1] * h, w: (b[2] - b[0]) * w, h: (b[3] - b[1]) * h };
  bx.cx = bx.x + bx.w / 2; bx.cy = bx.y + bx.h / 2;
  if (alpha > 0.002) { ctx.save(); ctx.globalAlpha *= alpha; ctx.drawImage(mathTint(key, img, w, h, color, size), x0, y0, w, h); ctx.restore(); }
  return bx;
}

// ---------- small helpers used by most scenes ----------
// 0 → 1 once, starting at t0 (ease out); and a single bump that rises and falls
const appear = (t, t0, d = 0.5) => eo(seg(t, t0, t0 + d));
const pulse = (t, t0, d = 0.5) => { const u = seg(t, t0, t0 + d); return u > 0 && u < 1 ? Math.sin(u * Math.PI) : 0; };
// an explanatory note in italics; a small-caps label; a tick mark that draws itself
function note(str, x, y, alpha, o = {}) { const { size = 26, color = COL.dim, align = 'left' } = o; text(str, x, y, ital(size * STYLE.noteScale), color, alpha, align); }
function kicker(str, x, y, alpha, color = COL.cyan, align = 'left', size = STYLE.kicker) { text(str, x, y, caps(size), color, alpha * 0.92, align, 3); }
function tick(x, y, s, u, color = COL.orange, alpha = 1) { check(x, y, s, u, color, 3, alpha); }

// ---------- pictures (a figure from the paper, a photograph) ----------
// Register at the top of a scene file: asset('fig2', 'paper/figures/fig2.png'). The path is relative to the video folder.
const ASSETS = {};
function asset(id, src) { ASSETS[id] = { src, img: null }; }
function assetsReady() {
  return Promise.all(Object.values(ASSETS).map(a => new Promise((res, rej) => {
    const img = new Image(); img.onload = () => { a.img = img; res(); }; img.onerror = () => rej(new Error('cannot load picture ' + a.src)); img.src = a.src;
  })));
}
// draw picture `id` with its top-left corner at (x, y) and width w; returns its height
function image(id, x, y, w, alpha = 1, o = {}) {
  const a = ASSETS[id]; if (!a || !a.img) throw new Error('missing picture ' + id);
  const { align = 'left', invert = false, r = 0 } = o, h = w * a.img.naturalHeight / a.img.naturalWidth;
  if (alpha <= 0.002) return h;
  const x0 = align === 'center' ? x - w / 2 : align === 'right' ? x - w : x;
  ctx.save(); ctx.globalAlpha *= alpha;
  if (r) { rrect(x0, y, w, h, r); ctx.clip(); }
  if (invert) ctx.filter = 'invert(1) hue-rotate(180deg)'; // a figure drawn for white paper, shown on the dark ground
  ctx.drawImage(a.img, x0, y, w, h); ctx.restore();
  return h;
}

// A figure from the paper, shown as the paper's figure. Like image(), with three additions:
//   o.crop   [fx0, fy0, fx1, fy1]  show one part of the picture (one panel), in fractions of its width and height
//   o.reveal [fx0, fy0, fx1, fy1]  draw only that part of what is shown, to wipe a plot in along its axis
//   o.plate  a white ground behind it (on by default: figures are drawn for white paper; null for none); o.credit a line under it
// Returns { x, y, w, h, at(fx, fy) } so that an arrow or a label can be placed in the figure's own fractions.
function figure(id, x, y, w, alpha = 1, o = {}) {
  const a = ASSETS[id]; if (!a || !a.img) throw new Error('missing picture ' + id);
  const { crop = [0, 0, 1, 1], reveal = [0, 0, 1, 1], plate = '#ffffff', pad = 18, invert = false, align = 'left', credit = '' } = o;
  const iw = a.img.naturalWidth, ih = a.img.naturalHeight, cw0 = crop[2] - crop[0], ch0 = crop[3] - crop[1];
  const h = w * (ch0 * ih) / (cw0 * iw), x0 = align === 'center' ? x - w / 2 : align === 'right' ? x - w : x;
  const f = { x: x0, y, w, h, at: (fx, fy) => [x0 + (fx - crop[0]) / cw0 * w, y + (fy - crop[1]) / ch0 * h] };
  if (alpha <= 0.002) return f;
  ctx.save(); ctx.globalAlpha *= alpha;
  if (plate && !invert) { rrect(x0 - pad, y - pad, w + 2 * pad, h + 2 * pad, 10); ctx.fillStyle = plate; ctx.fill(); }
  ctx.beginPath(); ctx.rect(x0 + reveal[0] * w, y + reveal[1] * h, (reveal[2] - reveal[0]) * w, (reveal[3] - reveal[1]) * h); ctx.clip();
  if (invert) ctx.filter = 'invert(1) hue-rotate(180deg)';
  ctx.drawImage(a.img, crop[0] * iw, crop[1] * ih, cw0 * iw, ch0 * ih, x0, y, w, h); ctx.restore();
  if (credit) text(credit, x0 - (plate && !invert ? pad : 0), y + h + (plate && !invert ? pad : 0) + 36, caps(22, 400), COL.dim, alpha);
  return f;
}

// ---------- particle lines and spacetime diagrams ----------
// A path from a to b that bows sideways by `bend` px (0 is straight; half the distance gives a half circle).
// Returns { at(v), normal(v), length } with v in [0, 1].
function pathAB(ax, ay, bx, by, bend = 0) {
  const dx = bx - ax, dy = by - ay, c = Math.hypot(dx, dy) || 1, nx = dy / c, ny = -dx / c;
  if (Math.abs(bend) < 0.5) return { length: c, at: v => [ax + dx * v, ay + dy * v], normal: () => [nx, ny] };
  const R = (c * c / 4 + bend * bend) / (2 * Math.abs(bend)), sg = Math.sign(bend);
  const mx = (ax + bx) / 2 + nx * bend, my = (ay + by) / 2 + ny * bend, ox = mx - nx * sg * R, oy = my - ny * sg * R;
  const ta = Math.atan2(ay - oy, ax - ox); let d = Math.atan2(my - oy, mx - ox) - ta;
  while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
  const th = v => ta + 2 * d * v, s = Math.sign(d) || 1;
  return { length: R * 2 * Math.abs(d), at: v => [ox + R * Math.cos(th(v)), oy + R * Math.sin(th(v))],
           normal: v => [s * Math.cos(th(v)), s * Math.sin(th(v))] };
}
// One line of a Feynman diagram from (ax, ay) to (bx, by), drawn up to fraction u.
//   kind: 'fermion' (solid, with an arrow), 'photon' (wavy), 'gluon' (curly), 'scalar' (dashed), 'ghost' (dotted),
//         'plain' (solid), 'double' (two lines)
//   o: color, lw, alpha, bend (px, for the two halves of a loop), amp and wl (size of the waves or curls),
//      arrow (1, -1 or 0), label (text set in italics beside the middle of the line), side (1 or -1), labelSize
// Returns the path, so that a mark can be put on it: p.at(0.5).
function propagator(kind, ax, ay, bx, by, u = 1, o = {}) {
  const { color = COL.ink, lw = 2.5, alpha = 1, bend = 0, amp = kind === 'gluon' ? 10 : 8, wl = kind === 'gluon' ? 20 : 26,
          arrow: arr = kind === 'fermion' ? 1 : 0, arrowAt = 0.55, head = 13, glow = 0, label = '', side = 1, labelSize = 32, labelColor = color } = o;
  const p = pathAB(ax, ay, bx, by, bend), L = p.length;
  if (u <= 0 || alpha <= 0.002) return p;
  const off = (v, q) => { const [x, y] = p.at(clamp(v)), [nx, ny] = p.normal(clamp(v)); return [x + nx * q, y + ny * q]; };
  let lines = [];
  if (kind === 'photon') {
    const n = Math.max(2, Math.round(L / wl)), N = n * 16, pts = [];
    for (let k = 0; k <= N; k++) pts.push(off(k / N, amp * Math.sin(2 * Math.PI * n * k / N)));
    lines = [pts];
  } else if (kind === 'gluon') {
    const n = Math.max(3, Math.round(L / wl)), N = n * 28, a = 1 / (2 * Math.PI * n), b = amp / L, raw = [];
    for (let k = 0; k <= N; k++) { const th = Math.PI / 2 + 2 * Math.PI * n * k / N; raw.push([a * (th - Math.PI / 2) - b * 1.25 * (Math.sin(th) - 1), amp * Math.cos(th)]); }
    const lo = Math.min(...raw.map(r => r[0])), hi = Math.max(...raw.map(r => r[0])), m = 0.5 * lw / L;
    lines = [[off(0, 0), ...raw.map(([sv, q]) => off(m + (sv - lo) / (hi - lo) * (1 - 2 * m), q)), off(1, 0)]];
  } else if (kind === 'double') {
    const N = Math.max(2, Math.ceil(L / 6));
    lines = [-1, 1].map(sgn => Array.from({ length: N + 1 }, (_, k) => off(k / N, sgn * lw * 1.3)));
  } else {
    const N = Math.max(2, Math.ceil(L / 6)); lines = [Array.from({ length: N + 1 }, (_, k) => off(k / N, 0))];
  }
  const dash = kind === 'scalar' ? [12, 9] : kind === 'ghost' ? [2, 8] : null;
  for (const pts of lines) poly(pts, u, { color, lw, alpha, dash, glow });
  if (arr && u >= arrowAt) {
    const [x, y] = p.at(arrowAt), [x2, y2] = p.at(Math.min(1, arrowAt + 0.01)), ang = Math.atan2(y2 - y, x2 - x) + (arr < 0 ? Math.PI : 0);
    const tx = x + head * 0.5 * Math.cos(ang), ty = y + head * 0.5 * Math.sin(ang);
    ctx.save(); ctx.globalAlpha *= alpha; ctx.fillStyle = color; ctx.beginPath(); ctx.moveTo(tx, ty);
    ctx.lineTo(tx - head * 1.5 * Math.cos(ang - 0.45), ty - head * 1.5 * Math.sin(ang - 0.45)); ctx.lineTo(tx - head * 1.5 * Math.cos(ang + 0.45), ty - head * 1.5 * Math.sin(ang + 0.45));
    ctx.closePath(); ctx.fill(); ctx.restore();
  }
  if (label && u >= 0.5) {
    const [x, y] = off(0.5, side * ((kind === 'photon' || kind === 'gluon' ? amp : 0) + labelSize * 0.75));
    text(label, x, y + labelSize * 0.3, ital(labelSize), labelColor, alpha * seg(u, 0.5, 0.7), 'center');
  }
  return p;
}
// A point where lines meet, and a shaded blob for a vertex or an amplitude that is not resolved.
function vertex(x, y, o = {}) { const { r = 6, color = COL.ink, alpha = 1 } = o; dot(x, y, r, color, alpha); }
function blob(x, y, r, o = {}) {
  const { color = COL.ink, fill = COL.card2, alpha = 1, lw = 2.5, hatch = 9 } = o;
  if (alpha <= 0.002) return;
  ctx.save(); ctx.globalAlpha *= alpha; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fillStyle = fill; ctx.fill();
  ctx.save(); ctx.clip(); ctx.strokeStyle = color; ctx.lineWidth = 1.2; ctx.globalAlpha *= 0.55; ctx.beginPath();
  for (let q = -2 * r; q <= 2 * r; q += hatch) { ctx.moveTo(x + q - r, y + r); ctx.lineTo(x + q + r, y - r); } ctx.stroke(); ctx.restore();
  ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.stroke(); ctx.restore();
}
// Null coordinates for a spacetime diagram: nullGrid(cx, cy, s)(u, v) is the pixel at retarded time u and advanced
// time v, with (0, 0) at (cx, cy) and s px for one unit. Lines of constant u or constant v come out at 45 degrees, time upward.
function nullGrid(cx, cy, s) { return (u, v) => [cx + s * (v - u), cy - s * (v + u)]; }
// A filled region with no outline (a wedge of a Penrose diagram), and a wavy line for a singularity.
function region(pts, fill, alpha = 1) { poly(pts, 1, { color: 'rgba(0,0,0,0)', lw: 0.01, alpha, fill, close: true }); }
function wavy(x0, y0, x1, y1, u = 1, o = {}) { return propagator('photon', x0, y0, x1, y1, u, { amp: 6, wl: 22, ...o }); }

// ---------- graphs ----------
// A plot area: maps data (x, y) to canvas points. g = graph({x, y, w, h, x0, x1, y0, y1}); g.pt(x, y) -> [px, py]
function graph(o) {
  const g = { ...o };
  g.px = x => o.x + (x - o.x0) / (o.x1 - o.x0) * o.w;
  g.py = y => o.y + o.h - (y - o.y0) / (o.y1 - o.y0) * o.h;
  g.pt = (x, y) => [g.px(x), g.py(y)];
  return g;
}
// axes through the data origin (or along the left and bottom edges), drawn up to fraction u, with optional labels
function axes(g, u = 1, o = {}) {
  const { color = COL.line, alpha = 1, xlabel = '', ylabel = '', lw = 2, font = ital(26) } = o;
  const ay = g.y0 <= 0 && g.y1 >= 0 ? g.py(0) : g.y + g.h, ax = g.x0 <= 0 && g.x1 >= 0 ? g.px(0) : g.x;
  arrow(g.x, ay, g.x + g.w, ay, u, { color, lw, alpha }); arrow(ax, g.y + g.h, ax, g.y, u, { color, lw, alpha });
  if (xlabel) text(xlabel, g.x + g.w, ay + 38, font, COL.dim, alpha * seg(u, 0.7, 1), 'right');
  if (ylabel) text(ylabel, ax + 16, g.y + 8, font, COL.dim, alpha * seg(u, 0.7, 1), 'left');
}
// the curve y = fn(x) across the plot area, drawn up to fraction u; points outside the area are clipped
function plot(g, fn, u = 1, o = {}) {
  const { color = COL.ink, lw = 3, alpha = 1, n = 240, glow = 0, dash = null, from = g.x0, to = g.x1 } = o;
  if (u <= 0 || alpha <= 0.002) return;
  ctx.save(); ctx.beginPath(); ctx.rect(g.x - 2, g.y - 2, g.w + 4, g.h + 4); ctx.clip();
  const pts = []; for (let i = 0; i <= n; i++) { const x = lerp(from, to, i / n); pts.push(g.pt(x, fn(x))); }
  poly(pts, u, { color, lw, alpha, glow, dash }); ctx.restore();
}

// ---------- layout help while you build (STILLS with GRID=1 draws this over the frame) ----------
function layoutGrid() {
  ctx.save(); ctx.globalAlpha = 1;
  for (let x = 0; x <= W; x += 120) { lineP(x, 0, x, H, 1, { color: '#ff4fd8', lw: x % 480 ? 0.5 : 1.2, alpha: 0.45 }); text(String(x), x + 4, 16, mono(13), '#ff4fd8', 0.9); }
  for (let y = 0; y <= H; y += 120) { lineP(0, y, W, y, 1, { color: '#ff4fd8', lw: y % 480 ? 0.5 : 1.2, alpha: 0.45 }); text(String(y), 4, y - 4, mono(13), '#ff4fd8', 0.9); }
  box(SAFE.x0, SAFE.y0, SAFE.x1 - SAFE.x0, SAFE.y1 - SAFE.y0, { r: 0, stroke: '#7dff7a', lw: 1.5, dash: [8, 6], alpha: 0.8 });
  ctx.restore();
}

// ---------- title and credit ----------
// The paper's title, authors and source from video.json, centred on the frame. Use it for the opening
// (it should already be on screen in frame 0, which becomes the thumbnail) and again for the closing credit,
// with o.note for the line that says who made the video.
function paperCard(alpha, o = {}) {
  if (alpha <= 0.002) return;
  const { title = TL.title, authors = TL.authors, source = TL.source, y = 470, size = 76, maxW = 1400, kick = '', note: line = '' } = o;
  const font = serif(size, 500), lines = wrapLines(title, font, maxW), lh = size * 1.16, top = y - (lines.length - 1) * lh / 2;
  if (kick) kicker(kick, W / 2, top - size - 26, alpha, COL.cyan, 'center');
  lines.forEach((l, i) => text(l, W / 2, top + i * lh, font, COL.ink, alpha, 'center'));
  const below = top + (lines.length - 1) * lh;
  if (authors) text(authors, W / 2, below + 92, ital(38), COL.dim, alpha, 'center');
  if (source) text(source, W / 2, below + (authors ? 150 : 96), mono(24), COL.cyan, alpha * 0.9, 'center');
  if (line) text(line, W / 2, below + (authors ? 150 : 96) + (source ? 64 : 0), caps(24, 400), COL.dim, alpha, 'center');   // the closing card: who made the video
}
