// Helpers shared by the pendulum scenes. This file loads first because scene files load in name order.

// A pendulum hanging from (px, py) on a string of length len, at angle th (radians, positive to the right).
// Returns the position of the bob.
function pendulum(px, py, len, th, alpha = 1, o = {}) {
  const { r = 26, color = COL.ink, glow = 0 } = o;
  const bx = px + len * Math.sin(th), by = py + len * Math.cos(th);
  if (alpha <= 0.002) return [bx, by];
  lineP(px - 44, py, px + 44, py, 1, { color: COL.line, lw: 3, alpha });
  lineP(px, py, bx, by, 1, { color: COL.ink, lw: 2, alpha: alpha * 0.75 });
  dot(bx, by, r, color, alpha, glow);
  return [bx, by];
}
// The arc the bob travels, from -amp to +amp.
function swingArc(px, py, len, amp, alpha = 1, color = COL.cyan) {
  const pts = [];
  for (let i = 0; i <= 40; i++) { const a = lerp(-amp, amp, i / 40); pts.push([px + len * Math.sin(a), py + len * Math.cos(a)]); }
  poly(pts, 1, { color, lw: 2, alpha: alpha * 0.7, dash: [6, 8] });
}
// The angle of a pendulum with swing size amp and period p, t seconds after it was let go.
function swing(t, amp, p) { return amp * Math.cos(2 * Math.PI * t / p); }
