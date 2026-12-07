// Section 4 (lines 4-6): the period, the two things it depends on, and the square root: four times the length doubles it.
{
  const PY = 170, P = 2.2;
  scene(3, 3, t => {
    const a = appear(t, cs('4.1') - 0.4, 0.6), t0 = cs('4.1') - 0.2;
    const two = eio(seg(t, cs('6.1') - 0.5, cs('6.1') + 0.5));        // line 6: a short pendulum and one four times as long
    const off = 1 - two;
    const len = lerp(430, 190, two), px = lerp(480, 330, two);
    const [bx, by] = pendulum(px, PY, len, swing(t - t0, 0.2, lerp(P, 1.5, two)), a, { r: lerp(26, 20, two) });
    pendulum(640, PY, 760, swing(t - cs('6.1'), 0.2, 3.0), a * two);

    // 4.1: one period is over and back. Each word appears as the weight gets there.
    const beat4 = 1 - seg(t, cs('5.1') - 0.4, cs('5.1'));
    swingArc(480, PY, 430, 0.2, a * beat4 * 0.6);
    kicker('OVER', 370, 690, appear(t, t0 + P / 2 - 0.15) * beat4, COL.orange, 'center');
    kicker('AND BACK', 600, 690, appear(t, t0 + P - 0.15) * beat4, COL.orange, 'center');
    const name = appear(t, cw('4.1', 'period') - 0.4);
    kicker('THE PERIOD', 1300, lerp(190, 300 - mathSize('period', 70).up - 34, two), name, COL.cyan, 'center');
    note('the time to swing over and come back', 1300, 245, name * off, { align: 'center', size: 24 });

    // 5.1: the formula, shown and not read aloud, and the two things named on their words. 5.2: gravity.
    const eq = appear(t, cw('5.1', 'depends') - 0.2);
    const ey = lerp(505, 300, two), es = lerp(104, 70, two);
    math('period', 1300, ey, es, COL.ink, eq);
    note('L is the length, g is the strength of gravity', 1300, 690, eq * off, { align: 'center', size: 24 });
    const la = appear(t, cw('5.1', 'length') - 0.2) * off, gr = appear(t, cw('5.1', 'gravity') - 0.2) * off;
    lineP(px - 150, PY, px - 150, PY + len, la, { color: COL.cyan, lw: 2 });
    kicker('LENGTH', px - 170, PY + len / 2, la, COL.cyan, 'right');
    arrow(bx + 60, by - 30, bx + 60, by + 90, gr, { color: COL.orange, lw: 4, head: 16 });
    kicker('GRAVITY', bx + 84, by + 40, gr, COL.orange);
    note('weaker gravity gives a slower swing, as on the Moon', 1300, 800, appear(t, cw('5.2', 'Weaker') - 0.2) * off, { align: 'center' });

    // 6.2 and 6.3: the square root, as a curve
    const g = graph({ x: 1020, y: 480, w: 560, h: 400, x0: 0, x1: 4.6, y0: 0, y1: 2.5 });
    axes(g, two, { xlabel: 'length', ylabel: 'period' });
    plot(g, x => Math.sqrt(x), seg(t, cw('6.2', 'square') - 0.4, cw('6.2', 'square') + 0.9), { color: COL.ink, lw: 3 });
    const m1 = appear(t, cs('6.3') - 0.1) * two, m4 = appear(t, cw('6.3', 'four') - 0.2) * two, m2 = appear(t, cw('6.3', 'twice') - 0.2) * two;
    lineP(g.px(1), g.py(0), g.px(1), g.py(1), m1, { color: COL.cyan, lw: 1.5, dash: [6, 6] });
    lineP(g.px(1), g.py(1), g.px(0), g.py(1), m1, { color: COL.cyan, lw: 1.5, dash: [6, 6] });
    dot(g.px(1), g.py(1), 8, COL.cyan, m1);
    lineP(g.px(4), g.py(0), g.px(4), g.py(2), m4, { color: COL.orange, lw: 1.5, dash: [6, 6] });
    lineP(g.px(4), g.py(2), g.px(0), g.py(2), m2, { color: COL.orange, lw: 1.5, dash: [6, 6] });
    dot(g.px(4), g.py(2), 8, COL.orange, m2, 14);
    note('four times as long', g.px(4), g.py(0) + 78, m4, { align: 'center', color: COL.orange });
    note('twice the time', g.px(0) - 24, g.py(2) + 10, m2, { align: 'right', color: COL.orange });
  });
}
