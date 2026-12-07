// Section 1 (line 1): every swing takes the same time, for a narrow swing and a wide one, while the swings are small.
{
  const PY = 190, LEN = 520, P = 2.0;
  scene(0, 0, t => {
    // the title is on screen in frame 0 (the thumbnail) and clears as the narration starts
    paperCard(1 - seg(t, cs('1.1') + 1.3, cs('1.1') + 1.9), { kick: 'A SHORT EXAMPLE', authors: '' });

    const t0 = cs('1.1') + 1.7, a = appear(t, t0, 0.6);
    const split = eio(seg(t, cs('1.3') - 0.2, cs('1.3') + 0.9));       // one pendulum becomes two
    const xL = lerp(960, 600, split), ampL = lerp(0.14, 0.07, split);  // 0.14 radians is eight degrees
    swingArc(xL, PY, LEN, ampL, a * 0.6);
    pendulum(xL, PY, LEN, swing(t - t0, ampL, P), a);
    swingArc(1320, PY, LEN, 0.14, a * split * 0.6);
    pendulum(1320, PY, LEN, swing(t - t0, 0.14, P), a * split);
    kicker('A FEW DEGREES TO EITHER SIDE', 960, 800, appear(t, cw('1.2', 'few') - 0.3) * (1 - split), COL.cyan, 'center');
    kicker('WIDE', 1320, 800, appear(t, cw('1.3', 'wide') - 0.2), COL.cyan, 'center');
    kicker('NARROW', 600, 800, appear(t, cw('1.3', 'narrow') - 0.2), COL.cyan, 'center');

    // one mark for every completed swing: evenly spaced marks are equal times
    const n = Math.floor((t - t0) / P);
    for (let k = 0; k <= Math.min(n, 5); k++) {
      const b = appear(t, t0 + k * P, 0.25) * a;
      lineP(760 + k * 100, 905, 760 + k * 100, 935, 1, { color: COL.orange, lw: 3, alpha: b });
    }
    lineP(760, 920, 1160, 920, seg(t, t0, t0 + 4 * P), { color: COL.line, lw: 1.5, alpha: a });
    note('one mark for each swing', 960, 985, a * seg(t, t0 + 0.3, t0 + 0.9), { align: 'center' });
  });
}
