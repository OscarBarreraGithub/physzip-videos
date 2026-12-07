// Section 5 (line 7): the result, with a narrow swing and a wide one side by side again.
{
  scene(4, 4, t => {
    const a = appear(t, cs('7.1') - 0.4, 0.6);
    kicker('FOR SMALL SWINGS', 960, 540 - mathSize('period', 130).up - 44, a, COL.cyan, 'center');
    math('period', 960, 540, 130, COL.ink, a);
    note('set by the length and by gravity', 960, 800, appear(t, cw('7.1', 'length') - 0.3), { align: 'center' });
    note('the width of the swing does not change it', 960, 862, appear(t, cs('7.2') - 0.1), { align: 'center', color: COL.orange });
    const t0 = cs('7.1');
    swingArc(300, 190, 500, 0.08, a * 0.6); pendulum(300, 190, 500, swing(t - t0, 0.08, 2.0), a);
    swingArc(1620, 190, 500, 0.16, a * 0.6); pendulum(1620, 190, 500, swing(t - t0, 0.16, 2.0), a);
  });
}
