// Helpers for the demo. The diagrams, the equation and the figure use the functions of engine/lib.js.
// The page that pours and the film strip are drawn on the canvas directly.
STYLE.label = false;
STYLE.sectionCounter = false;
const demoArxiv = 'arXiv:1905.08255';
asset('fig4', 'paper/figures/fig4_left.png');

// ---------- the paper's first page ----------
function demoPage(x, y, w, alpha, im) {
  const h = w * (im.naturalHeight || im.height) / (im.naturalWidth || im.width);
  if (alpha <= 0.002) return h;
  ctx.save(); ctx.globalAlpha *= alpha;
  ctx.shadowColor = 'rgba(0,0,0,0.7)'; ctx.shadowBlur = 50; ctx.shadowOffsetY = 16;
  ctx.fillStyle = '#fff'; ctx.fillRect(x, y, w, h); ctx.shadowColor = 'transparent';
  ctx.drawImage(im, x, y, w, h); ctx.restore();
  return h;
}
// The page pouring into the point (tx, ty). It is cut into columns; the columns nearest the point leave first,
// narrow as they travel and ripple on the way. tau runs from 0 (the whole page) to 1 (all of it has gone in).
function demoPour(x, y, w, tx, ty, tau, t, im) {
  const iw = im.naturalWidth || im.width, ih = im.naturalHeight || im.height, h = w * ih / iw, N = 320, K = 1.15;
  const X = [], Y0 = [], Y1 = [];
  for (let i = 0; i <= N; i++) {
    const f = i / N, p = clamp(tau * (1 + K) - f * K), e = eio(p), ey = eo(clamp(p * 1.7));
    const wob = Math.sin(f * 10 - t * 10) * 26 * (w / 500) * Math.sin(Math.PI * p);
    X.push(lerp(x + f * w, tx, e));
    Y0.push(lerp(y, ty - 9, ey) + wob); Y1.push(lerp(y + h, ty + 9, ey) + wob);
  }
  for (let i = 0; i < N; i++) {
    const dw = X[i + 1] - X[i]; if (dw < 0.04) continue;
    const y0 = (Y0[i] + Y0[i + 1]) / 2, y1 = (Y1[i] + Y1[i + 1]) / 2;
    ctx.drawImage(im, i / N * iw, 0, iw / N, ih, X[i], y0, dw + 0.7, y1 - y0);
  }
}
// a page with bars for its lines, which stands for any paper
const demoSheets = new Map();
function demoSheet(identifier = '') {
  if (demoSheets.has(identifier)) return demoSheets.get(identifier);
  const c = document.createElement('canvas'); c.width = 460; c.height = 650;
  const g = c.getContext('2d'), bar = (x, y, w, h, col) => { g.fillStyle = col; g.fillRect(x, y, w, h); };
  bar(0, 0, 460, 650, '#fff');
  if (identifier) {
    g.fillStyle = '#252525';
    g.font = '34px "JetBrains Mono", monospace';
    g.textAlign = 'center';
    g.fillText(identifier, c.width / 2, 106);
  } else {
    bar(70, 60, 320, 16, '#333'); bar(125, 88, 210, 16, '#333');
    bar(175, 126, 110, 8, '#888');
  }
  for (let i = 0; i < 7; i++) bar(84, 166 + i * 15, i === 6 ? 180 : 292, 6, '#999');           // the abstract
  for (let i = 0; i < 22; i++) bar(48, 298 + i * 15, i % 7 === 6 ? 230 : 364, 6, '#aaa');      // the text
  demoSheets.set(identifier, c);
  return c;
}
// drops that leave the page with the columns and fall into the same point
function demoDrops(x, y, w, h, tx, ty, tau) {
  const rnd = mulberry32(11), q = (a, c, b, v) => (1 - v) * (1 - v) * a + 2 * (1 - v) * v * c + v * v * b;
  for (let i = 0; i < 90; i++) {
    const f = rnd(), g = rnd(), lag = rnd() * 0.3, size = 1.5 + rnd() * 3.5, side = rnd() - 0.5;
    const p = clamp((tau * 1.9 - f * 0.75 - lag) / 0.8);
    if (p <= 0 || p >= 1) continue;
    const sx = x + f * w, sy = y + g * h, e = p * p;
    const px = q(sx, lerp(sx, tx, 0.45), tx, e), py = q(sy, lerp(sy, ty, 0.5) + side * 320, ty, e);
    dot(px, py, size * (1 - 0.5 * p), i % 3 ? COL.ink : COL.cyan, 0.9 * Math.sin(Math.PI * Math.min(1, p * 1.3)), 8);
  }
}

// ---------- the agent with the repository ----------
// charge: how much of the paper it has taken in. kick: a short pulse when something arrives.
function demoOrb(x, y, r, t, alpha, charge, kick) {
  if (alpha <= 0.002) return;
  ctx.save(); ctx.globalAlpha *= alpha;
  glowSpot(x, y, r * 3.6, '120,210,232', 0.07 + 0.2 * charge + 0.3 * kick);
  dot(x, y, r, '#0b0e13', 1);
  circle(x, y, r * (1 + 0.08 * kick), COL.cyan, 0.95, 3);
  ctx.lineWidth = 3; ctx.lineCap = 'round';
  for (const [f, w, sweep, col] of [[0.74, 1.1, 2.3, COL.cyan], [0.54, -1.7, 1.6, COL.orange], [0.34, 2.6, 2.9, COL.ink]]) {
    ctx.beginPath(); ctx.arc(x, y, r * f, t * w, t * w + sweep * (0.35 + 0.65 * charge)); ctx.strokeStyle = col; ctx.stroke();
  }
  dot(x, y, r * (0.12 + 0.07 * kick), COL.ink, 1, 16);
  ctx.restore();
}

// ---------- the film ----------
var FILM = { FW: 800, FH: 450, G: 110, TOP: 36, SND: 30, BOT: 36, L0: 70, SEE: 5600 };
FILM.pitch = FILM.FW + FILM.G;
// The path of the film, starting at the origin and level at first. Its far end hangs `droop` px lower.
function demoPath(droop) {
  const XE = 4700, P = [[0, 0], [XE * 0.3, 0], [XE * 0.62, droop * 0.22], [XE, droop]], N = 140, pts = [], cum = [0];
  for (let i = 0; i <= N; i++) {
    const v = i / N, a = (1 - v) ** 3, b = 3 * (1 - v) ** 2 * v, c = 3 * (1 - v) * v * v, d = v ** 3;
    pts.push([a * P[0][0] + b * P[1][0] + c * P[2][0] + d * P[3][0], a * P[0][1] + b * P[1][1] + c * P[2][1] + d * P[3][1]]);
    if (i) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  }
  const len = cum[N];
  function at(s) {   // [x, y, angle] at distance s along the path
    if (s <= 0) return [s, 0, 0];
    if (s >= len) { const [ax, ay] = pts[N - 1], [bx, by] = pts[N], g = Math.atan2(by - ay, bx - ax); return [bx + Math.cos(g) * (s - len), by + Math.sin(g) * (s - len), g]; }
    let lo = 0, hi = N; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (cum[m] <= s) lo = m; else hi = m; }
    const u = (s - cum[lo]) / (cum[hi] - cum[lo]), [ax, ay] = pts[lo], [bx, by] = pts[hi];
    const g0 = lo ? Math.atan2(ay - pts[lo - 1][1], ax - pts[lo - 1][0]) : 0, g1 = Math.atan2(by - ay, bx - ax);
    return [lerp(ax, bx, u), lerp(ay, by, u), lerp(g0, g1, u)];
  }
  return { len, at };
}
// `out` px of film have left the origin along `path`. content(k) draws frame k in a box of 960 by 540.
// sound: how bright the sound track is (the narration's own loudness, written along the lower edge).
function demoFilm(path, out, content, sound) {
  const { FW, FH, TOP, SND, BOT, L0, SEE, pitch } = FILM, yT = -(FH / 2 + TOP), yB = FH / 2 + SND + BOT;
  if (out <= 0) return;
  const far = Math.min(out, SEE);
  ctx.save(); ctx.beginPath(); ctx.rect(0, -6000, 20000, 12000); ctx.clip();          // nothing shows behind the orb
  const n = Math.max(2, Math.ceil(far / 36)), up = [], dn = [];
  for (let i = 0; i <= n; i++) {
    const [x, y, a] = path.at(far * i / n), nx = -Math.sin(a), ny = Math.cos(a);
    up.push([x + nx * yT, y + ny * yT]); dn.push([x + nx * yB, y + ny * yB]);
  }
  ctx.beginPath(); up.forEach((p, i) => i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])); dn.reverse().forEach(p => ctx.lineTo(p[0], p[1])); ctx.closePath();
  ctx.fillStyle = '#0d1016'; ctx.fill(); ctx.strokeStyle = COL.line; ctx.lineWidth = 2.5; ctx.stroke();
  const hp = pitch / 8;                                                                // the holes, fixed to the film
  for (let j = Math.max(0, Math.floor((out - SEE) / hp)); ; j++) {
    const s = out - (j + 0.5) * hp; if (s < -hp) break;
    const [x, y, a] = path.at(s); ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.fillStyle = COL.bg; ctx.strokeStyle = COL.lineSoft; ctx.lineWidth = 1.5;
    for (const yy of [yT + TOP / 2, yB - BOT / 2]) { rrect(-21, yy - 10, 42, 20, 5); ctx.fill(); ctx.stroke(); }
    ctx.restore();
  }
  if (sound > 0.002) {                                                                 // the sound track
    const step = 12, env = TL.env; ctx.save(); ctx.globalAlpha *= sound; ctx.fillStyle = COL.cyan;
    for (let j = Math.max(0, Math.floor((out - SEE) / step)); ; j++) {
      const s = out - (j + 0.5) * step; if (s < 0) break;
      const [x, y, a] = path.at(s), v = 0.12 + 0.88 * env[(j * 2 + 20) % env.length], hh = v * (SND - 6);
      ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.fillRect(-3, FH / 2 + SND / 2 - hh / 2, 6, hh); ctx.restore();
    }
    ctx.restore();
  }
  for (let k = 0; ; k++) {                                                             // the frames
    const s = out - (L0 + k * pitch + FW / 2); if (s < -FW / 2) break;
    if (s > SEE + FW) continue;
    const [x, y, a] = path.at(s); ctx.save(); ctx.translate(x, y); ctx.rotate(a);
    rrect(-FW / 2, -FH / 2, FW, FH, 10); ctx.fillStyle = COL.bg; ctx.fill();
    ctx.save(); rrect(-FW / 2, -FH / 2, FW, FH, 10); ctx.clip(); ctx.translate(-FW / 2, -FH / 2); ctx.scale(FW / 960, FW / 960); content(k); ctx.restore();
    rrect(-FW / 2, -FH / 2, FW, FH, 10); ctx.strokeStyle = COL.line; ctx.lineWidth = 2; ctx.stroke();
    ctx.restore();
  }
  ctx.restore();
}
// where the centre of frame k is on the path
function demoFrameS(out, k) { return out - (FILM.L0 + k * FILM.pitch + FILM.FW / 2); }

// ---------- the looks of the repository's styles ----------
// A frame of the film can be drawn in the look of a style other than Slate: its ground, its colours, and for the
// whiteboard a line that wavers like a marker. The colours take the place of entries of COL while the frame is drawn.
var LOOKS = {
  whiteboard: { bg: '#f8f6f1', rough: true, col: { ink: '#1b1b1b', dim: '#55585c', orange: '#cc3a2f', cyan: '#2a45b8', card2: '#f8f6f1' } },
  manim: { bg: '#0d0d0d', col: { ink: '#ffffff', dim: '#58c4dd', orange: '#ffd84a', cyan: '#58c4dd' } },
  motion: { bg: '#f1ece2', col: { ink: '#141414', dim: '#4a4a4a', orange: '#f0452a', cyan: '#2a4cf5' } },
};
const fadeHex = (h, a) => `rgba(${parseInt(h.slice(1, 3), 16)},${parseInt(h.slice(3, 5), 16)},${parseInt(h.slice(5, 7), 16)},${a})`;
function inLook(name, fn) {
  const L = LOOKS[name]; if (!L) return fn();
  const keep = { ...COL }, poly0 = poly;
  Object.assign(COL, L.col);
  ctx.fillStyle = L.bg; ctx.fillRect(0, 0, 960, 540);
  if (L.rough) poly = (pts, u, o) => roughPoly(poly0, pts, u, o);
  try { fn(); } finally { Object.assign(COL, keep); poly = poly0; }
}
// a line drawn twice, each pass a little off the true path, the way a marker goes over a line
function roughPoly(draw, pts, u, o = {}) {
  if (pts.length < 2 || o.fill) return draw(pts, u, o);
  const seed = Math.round(pts[0][0] * 3 + pts[0][1] * 7 + pts.length);
  for (const pass of [0, 1]) {
    const r = mulberry32(seed + pass * 101), f1 = 0.018 + r() * 0.012, f2 = 0.05 + r() * 0.02, p1 = r() * 6.28, p2 = r() * 6.28, A = pass ? 3.2 : 2;
    let s = 0;
    const out = pts.map(([x, y], i) => {
      const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      if (i) s += Math.hypot(x - pts[i - 1][0], y - pts[i - 1][1]);
      const d = A * Math.sin(s * f1 + p1) + 0.5 * A * Math.sin(s * f2 + p2);
      return [x - (b[1] - a[1]) / len * d, y + (b[0] - a[0]) / len * d];
    });
    draw(out, u, { ...o, lw: (o.lw || 2) * (pass ? 0.6 : 1), alpha: (o.alpha == null ? 1 : o.alpha) * (pass ? 0.55 : 1) });
  }
}

// ---------- what is in the frames: each is drawn in a box of 960 by 540. w: how strongly the labels show ----------
// the paper's own sections, as the outline of the script
function frameOrder(p, w) {
  kicker("THE SCRIPT, IN THE PAPER'S ORDER", 70, 88, seg(p, 0, 0.15) * w, COL.cyan, 'left', 30);
  const rows = [['Introduction'], ['Entanglement Wedge Reconstruction', 'in an Evaporating Black Hole'], ['State Dependence'], ['Discussion']];
  let y = 172;
  rows.forEach((r, i) => {
    const a = seg(p, 0.12 + i * 0.2, 0.3 + i * 0.2);
    decor(() => text(String(i + 1), 70, y, caps(34, 600), COL.cyan, a));
    r.forEach((line, j) => {
      text(line, 128, y + j * 50, serif(40), COL.ink, a * w);
      lineP(128, y + j * 50 - 12, 128 + line.length * 17, y + j * 50 - 12, a * (1 - w), { color: COL.dim, lw: 8 });   // far away, a bar stands for the line
    });
    y += 82 + (r.length - 1) * 50;
  });
}
// a one-loop vertex correction, drawn line by line. On the whiteboard the photons are in marker colours.
function frameFeynman(p, w, look) { inLook(look, () => {
  const wb = look === 'whiteboard';
  const A = [322, 232], B = [638, 232], V = [480, 372], I = [150, 80], O = [810, 80], E = [480, 512], L = { lw: wb ? 4 : 3, labelSize: 38 };
  propagator('fermion', ...I, ...A, seg(p, 0, 0.16), { ...L, label: w > 0.02 ? 'e' : '', side: -1, labelColor: fadeHex(COL.ink, w) });
  propagator('fermion', ...A, ...V, seg(p, 0.16, 0.32), L);
  propagator('fermion', ...V, ...B, seg(p, 0.32, 0.48), L);
  propagator('fermion', ...B, ...O, seg(p, 0.48, 0.64), L);
  propagator('photon', ...V, ...E, seg(p, 0.4, 0.66), { ...L, color: wb ? COL.cyan : COL.ink, label: w > 0.02 ? 'γ' : '', labelColor: fadeHex(wb ? COL.cyan : COL.ink, w) });
  propagator('photon', ...A, ...B, eio(seg(p, 0.66, 1)), { ...L, lw: L.lw + 0.5, color: COL.orange, label: w > 0.02 ? 'k' : '', side: 1, labelColor: fadeHex(COL.orange, w) });
  [[A, 0.14], [V, 0.3], [B, 0.46]].forEach(([q, t0]) => wb ? blob(...q, 11, { alpha: seg(p, t0, t0 + 0.06), hatch: 5, lw: 3 }) : vertex(...q, { alpha: seg(p, t0, t0 + 0.06), r: 7 }));
}); }
// the Penrose diagram of an evaporating black hole, in null coordinates
function framePenrose(p, w, look) { inLook(look, () => {
  const g = nullGrid(400, 516, 288), C = 1.28, D = 0.36, Wd = { color: COL.ink, lw: 3 }, bold = look === 'manim';
  const im = g(0, 0), i0 = g(0, 1), ip = g(1 - D, 1), s0 = g(C / 2, C / 2), s1 = g((C - D) / 2, (C + D) / 2), h0 = g((C - D) / 2, (C - D) / 2);
  const fill = seg(p, 0.7, 1);
  region([im, i0, ip, s1, h0], fadeHex(COL.cyan, bold ? 0.24 : 0.08), fill);
  region([h0, s1, s0], fadeHex(COL.orange, bold ? 0.36 : 0.2), fill);
  lineP(...im, ...s0, seg(p, 0, 0.18), Wd);
  lineP(...im, ...i0, seg(p, 0.08, 0.28), Wd);
  lineP(...i0, ...ip, seg(p, 0.28, 0.48), Wd);
  wavy(...s0, ...s1, seg(p, 0.42, 0.6), { color: COL.orange, lw: 3.5 });
  lineP(...s1, ...ip, seg(p, 0.58, 0.68), Wd);
  lineP(...h0, ...s1, seg(p, 0.62, 0.8), { color: COL.cyan, lw: 3, dash: [10, 8] });
  for (const [u0, v1, c, a0] of [[0.18, 1, COL.dim, 0.74], [0.34, 1, COL.dim, 0.8], [0.53, 0.75, COL.orange, 0.86]]) {
    const a = g(u0, u0), b = g(u0, v1); arrow(...a, ...b, seg(p, a0, a0 + 0.14), { color: c, lw: 2.5, head: 13 });
  }
  dot(...i0, 6, COL.ink, seg(p, 0.3, 0.4)); dot(...ip, 6, COL.ink, seg(p, 0.5, 0.6)); dot(...im, 6, COL.ink, seg(p, 0, 0.1));
  note('singularity', s0[0] - 24, s0[1] + 2, seg(p, 0.45, 0.58) * w, { align: 'right', color: COL.orange, size: 27 });
  note('horizon', h0[0] - 24, h0[1] + 16, seg(p, 0.62, 0.75) * w, { align: 'right', color: COL.cyan, size: 27 });
  note('future null infinity', (i0[0] + ip[0]) / 2 + 36, (i0[1] + ip[1]) / 2 - 16, seg(p, 0.22, 0.34) * w, { size: 27, color: bold ? COL.ink : COL.dim });
}); }
// Two examples share one frame as the narrator names the drawings.
function frameDiagramPair(feynman, penrose, labels) {
  function half(left, background, foreground, name, meaning, progress, draw, scale, centerX, centerY) {
    ctx.save();
    ctx.beginPath(); ctx.rect(left, 0, 480, 540); ctx.clip();
    ctx.fillStyle = background; ctx.fillRect(left, 0, 480, 540);
    ctx.save();
    ctx.translate(left + 240 - scale * centerX, 278 - scale * centerY);
    ctx.scale(scale, scale);
    draw(progress, 0);
    ctx.restore();
    kicker(name, left + 240, 78, labels, foreground, 'center', 36);
    text(meaning, left + 240, 501, serif(33), foreground, labels, 'center');
    ctx.restore();
  }
  half(0, LOOKS.whiteboard.bg, LOOKS.whiteboard.col.ink, 'FEYNMAN', 'Particle interactions', feynman,
    p => frameFeynman(p, 0, 'whiteboard'), 0.63, 480, 295);
  half(480, LOOKS.manim.bg, LOOKS.manim.col.ink, 'PENROSE', 'Where light can travel', penrose,
    p => framePenrose(p, 0, 'manim'), 0.70, 540, 265);
}
// an equation with its terms lit one after the other (a: the equation, l1 and l2: the two terms)
function frameEquation(a, l1, l2, w) {
  const X = 480, Y = 230, S = 56;
  math('lagr', X, Y, S, COL.dim, a);
  const k = mathPart('lagr', 'kin', X, Y, S, COL.orange, l1), m = mathPart('lagr', 'mat', X, Y, S, COL.cyan, l2);
  lineP(k.x, k.y + k.h + 16, k.x + k.w, k.y + k.h + 16, eio(l1), { color: COL.orange, lw: 3 });
  lineP(m.x, m.y + m.h + 16, m.x + m.w, m.y + m.h + 16, eio(l2), { color: COL.cyan, lw: 3 });
  note('the gauge field', k.cx, k.y + k.h + 72, l1 * w, { align: 'center', color: COL.orange, size: 27 });
  note('the electron', m.cx, m.y + m.h + 72, l2 * w, { align: 'center', color: COL.cyan, size: 27 });
}
// the paper's own figure, wiped in, with a mark on one point. In the motion-graphics look the label is two solid blocks.
function frameFigure(a, wipe, ring, lab, w, look) { inLook(look, () => {
  const mg = look === 'motion';
  const f = figure('fig4', 130, 46, 366, a, { reveal: [0, 0, 1, wipe], pad: 14 });
  if (mg) box(f.x - 14, f.y - 14, f.w + 28, f.h + 28, { r: 10, stroke: COL.ink, alpha: a, lw: 4 });
  const [x, y] = f.at(0.464, 0.26), la = seg(lab, 0.3, 0.8);
  circle(x, y, 22, COL.orange, a * (ring > 0 ? 1 : 0), mg ? 6 : 4, eio(ring));
  arrow(650, y + 64, x + 30, y + 6, eio(lab), { color: mg ? COL.ink : COL.orange, lw: mg ? 4 : 3, head: mg ? 18 : 15 });
  if (!mg) {
    note('quantum extremal', 616, y + 112, la * w, { color: COL.orange, size: 27 });
    note('surface', 616, y + 154, la * w, { color: COL.orange, size: 27 });
    return;
  }
  [['QUANTUM EXTREMAL', 318], ['SURFACE', 162]].forEach(([s, bw], i) => {
    box(600, y + 82 + i * 60, bw, 50, { r: 25, stroke: null, fill: COL.ink, alpha: la * w });
    text(s, 600 + bw / 2, y + 116 + i * 60, caps(26, 700), '#f1ece2', la * w, 'center', 1.5);
  });
}); }
// a picture for a general audience: a black hole and the radiation that leaves it
function framePop(p) {
  const cx = 480, cy = 270;
  glowSpot(cx, cy, 330, '242,149,63', 0.3 * p);
  dot(cx, cy, 118, '#05070a', p);
  circle(cx, cy, 120, COL.orange, p, 6);
  for (let i = 0; i < 6; i++) {
    const q = i * Math.PI / 3 + 0.35;
    wavy(cx + Math.cos(q) * 150, cy + Math.sin(q) * 150, cx + Math.cos(q) * 250, cy + Math.sin(q) * 250, p, { color: COL.cyan, lw: 4, amp: 12, wl: 34 });
  }
}

// ---------- small things for the second half ----------
// a spark that travels from a to b along a bowed path; u from 0 to 1
function demoSpark(ax, ay, bx, by, bend, u, color) {
  if (u <= 0 || u >= 1) return;
  const e = eio(u), mx = (ax + bx) / 2, my = (ay + by) / 2 + bend, q = (a, c, b, v) => (1 - v) * (1 - v) * a + 2 * (1 - v) * v * c + v * v * b;
  for (let i = 0; i < 9; i++) { const v = Math.max(0, e - i * 0.022); dot(q(ax, mx, bx, v), q(ay, my, by, v), 8 - i * 0.7, color, (1 - i / 9) * 0.9, i ? 0 : 18); }
}
// a small tile that stands for one video
function demoTile(x, y, w, h, a, done) {
  box(x, y, w, h, { r: 8, stroke: done > 0 ? COL.cyan : COL.line, fill: COL.card, alpha: a, lw: 2 });
  tick(x + w / 2, y + h / 2 + 2, 26, done, COL.cyan, a);
}
