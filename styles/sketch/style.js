// Sketch: a whiteboard. Straight lines, polylines, circles and boxes are redrawn with rough.js so they wobble like
// marker strokes; text is handwritten. Credit: rough.js (MIT) by Preet Shihn, https://github.com/rough-stuff/rough
Object.assign(COL, {
  bg: '#fbfaf6', ink: '#1e1e1e', dim: 'rgba(30,30,30,0.78)', faint: 'rgba(30,30,30,0.45)', ghost: 'rgba(30,30,30,0.12)',
  line: 'rgba(30,30,30,0.7)', lineSoft: 'rgba(30,30,30,0.3)', cyan: '#1971c2', orange: '#e03131', card: '#f1efe8', card2: '#e9e6dc',
});
Object.assign(STYLE, { name: 'sketch', glow: 0, vignette: 0, noteScale: 1.55, kicker: 30 });
SERIF = 'Caveat, Newsreader, serif'; SANS = 'Caveat, Figtree, sans-serif';
FONT_FACES.push('400 20px Caveat', '600 20px Caveat', '700 20px Caveat');

{
  const rc = rough.canvas(cv);
  // Each stroke gets a seed from its order in the frame, re-drawn six times a second: lines stay put and shimmer a little.
  let count = 0, boil = 0;
  STYLE.frameStart = t => { count = 0; boil = Math.floor(t * 6) % 3; };
  const opts = (color, lw, extra = {}) => ({ stroke: color, strokeWidth: Math.max(1.6, lw * 1.25), roughness: 1.3, bowing: 1.2, seed: 1 + (++count) * 7 + boil, ...extra });
  const begin = alpha => { ctx.save(); ctx.globalAlpha *= alpha; };

  lineP = function (x0, y0, x1, y1, u = 1, o = {}) {
    const { color = COL.line, lw = 1.5, alpha = 1, dash = null } = o, op = opts(color, lw, dash ? { strokeLineDash: dash } : {});
    if (u <= 0 || alpha <= 0.002) return;
    begin(alpha); rc.line(x0, y0, lerp(x0, x1, u), lerp(y0, y1, u), op); ctx.restore();
  };
  poly = function (pts, u = 1, o = {}) {
    const { color = COL.line, lw = 2, alpha = 1, dash = null, close = false, fill = null } = o;
    const n = Math.floor((pts.length - 1) * clamp(u)) + 1, op = opts(color, lw, { roughness: 0.8, ...(dash ? { strokeLineDash: dash } : {}), ...(fill ? { fill, fillStyle: 'hachure' } : {}) });
    if (n < 2 || alpha <= 0.002) return;
    begin(alpha); close || fill ? rc.polygon(pts.slice(0, n), op) : rc.linearPath(pts.slice(0, n), op); ctx.restore();
  };
  circle = function (x, y, r, color, alpha = 1, lw = 1.5, p = 1) {
    const op = opts(color, lw);
    if (alpha <= 0.002 || p <= 0) return;
    begin(alpha); p >= 1 ? rc.circle(x, y, 2 * r, op) : rc.arc(x, y, 2 * r, 2 * r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * p, false, op); ctx.restore();
  };
  dot = function (x, y, r, color, alpha = 1) {
    const op = opts(color, 1.5, { fill: color, fillStyle: r > 12 ? 'cross-hatch' : 'solid', hachureGap: 5, roughness: 0.9 });
    if (alpha <= 0.002) return;
    begin(alpha); rc.circle(x, y, 2 * r, op); ctx.restore();
  };
  box = function (x, y, w, h, o = {}) {
    const { stroke = COL.line, fill = null, alpha = 1, lw = 1.5, dash = null } = o;
    const op = opts(stroke || 'transparent', lw, { ...(dash ? { strokeLineDash: dash } : {}), ...(fill ? { fill, fillStyle: 'solid' } : {}) });
    if (alpha <= 0.002) return;
    begin(alpha); rc.rectangle(x, y, w, h, op); ctx.restore();
  };
}
