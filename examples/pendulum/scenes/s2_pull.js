// Section 2 (line 2): gravity pulls the weight back toward the middle, in proportion to the distance while the swing is small.
{
  const PX = 560, PY = 190, LEN = 560;
  scene(1, 1, t => {
    const a = appear(t, cs('2.1') - 0.4, 0.6);
    const th = 0.12 + 0.1 * Math.sin((t - cs('2.1')) * 1.1);          // the weight drifts in and out so the arrow can be seen to change
    lineP(PX, PY, PX, 800, 1, { color: COL.cyan, lw: 1.5, alpha: a * 0.7, dash: [8, 8] });
    kicker('THE MIDDLE', PX, 850, a, COL.cyan, 'center');
    const [bx, by] = pendulum(PX, PY, LEN, th, a);
    const d = bx - PX;                                                 // distance from the middle

    // 2.1: the force, an arrow from the weight toward the middle
    const pull = appear(t, cw('2.1', 'pulls') - 0.2);
    arrow(bx - 34, by, bx - 34 - d * 1.3, by, pull, { color: COL.orange, lw: 4, alpha: a, head: 16 });
    kicker('FORCE', bx + 44, by - 44, pull * a, COL.orange, 'left');

    // 2.2: force against distance is a straight line
    const g = graph({ x: 1120, y: 330, w: 560, h: 380, x0: 0, x1: 1, y0: 0, y1: 1 });
    const ga = appear(t, cs('2.2') - 0.2);
    kicker('WHILE THE SWING IS SMALL', 1400, 262, ga, COL.cyan, 'center');
    axes(g, ga, { xlabel: 'distance from the middle', ylabel: 'force' });
    plot(g, x => 0.85 * x, seg(t, cw('2.2', 'proportion') - 0.4, cw('2.2', 'proportion') + 0.7), { color: COL.orange, lw: 3 });
    const u = clamp(d / 135);
    dot(g.px(u), g.py(0.85 * u), 9, COL.ink, ga * seg(t, cw('2.2', 'proportion') + 0.5, cw('2.2', 'proportion') + 0.9), 12);
  });
}
