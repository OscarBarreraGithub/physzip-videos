// Section 3 (line 3): a narrow swing and one twice as wide. Twice the distance, twice the force, twice the speed, the same time.
{
  const PY = 190, LEN = 520, P = 2.0, A = 0.11;
  scene(2, 2, t => {
    const a = appear(t, cs('3.1') - 0.4, 0.6), t0 = cs('3.1');
    const force = appear(t, cw('3.2', 'force') - 0.2);
    for (const [px, amp, name, at] of [[520, A, 'NARROW', cw('3.1', 'narrow')], [1400, 2 * A, 'TWICE AS WIDE', cw('3.1', 'twice')]]) {
      lineP(px, PY, px, PY + LEN + 50, 1, { color: COL.cyan, lw: 1.5, alpha: a * 0.5, dash: [8, 8] });
      swingArc(px, PY, LEN, amp, a * 0.6);
      const [bx, by] = pendulum(px, PY, LEN, swing(t - t0, amp, P), a);
      const d = bx - px, s = Math.sign(d);
      if (Math.abs(d) > 8) arrow(bx - s * 34, by, bx - s * 34 - d * 1.1, by, force, { color: COL.orange, lw: 4, alpha: a, head: 14 });
      kicker(name, px, 850, appear(t, at - 0.2) * a, COL.cyan, 'center');
    }
    note('twice the distance', 960, 380, appear(t, cw('3.2', 'distance') - 0.4), { align: 'center' });
    note('twice the force', 960, 450, appear(t, cw('3.2', 'strong') - 0.6), { align: 'center' });
    note('twice the speed', 960, 520, appear(t, cw('3.2', 'fast') - 0.6), { align: 'center' });
    note('the same time', 960, 620, appear(t, cw('3.3', 'time') - 0.4), { align: 'center', color: COL.orange });
  });
}
