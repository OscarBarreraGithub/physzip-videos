// The whole piece is one scene, because the film that starts in beat 2 is still running at the end.
// Beat 1: the request and the paper. Beat 2: the paper goes into the agent and film comes out.
// Beat 3: one frame for each thing it draws, each in the look of one style. Beat 4: the two checks.
// Beat 5: a fix is contributed and reviewed, and one shared pronunciation reaches every later video.
// Beat 6: the viewer's level is picked and decides what the next frames hold; then the viewer's own paper goes in.
{
  // ----- when things happen, all taken from the narration -----
  const tGive = cs('1.1'), tPaper = cw('1.1', 'paper'), tNarrated = cw('1.1', 'narrated');
  const tReads = cw('2.1', 'reads'), end1 = tReads - 1.05, tWrites = cw('2.1', 'writes'), tNarr = cw('2.1', 'script');
  const tDraws = cw('3.1', 'draws'), tFeynman = cw('3.1', 'Feynman'), tPenrose = cw('3.1', 'Penrose');
  const tLights = cw('3.1', 'lights'), tTerms = cw('3.1', 'term'), tEq = cw('3.1', 'term', 2);
  const tMarks = cw('3.1', 'points'), tFigs = cw('3.1', 'details');
  const tChecks = cw('4.2', 'compares'), tListen = cw('4.2', 'listening'), tPron = cw('4.2', 'pronunciation');
  const tWrong = cw('5.2', 'wrong'), tContrib = cw('5.2', 'send');
  const tSays = cw('5.2', 'correction'), tOpen = tSays, tRev = cw('5.3', 'reviewed'), tAccepted = cw('5.3', 'accepted');
  const tEvery = cw('5.3', 'later'), t6 = cs('6.1'), tTailor = cw('6.1', 'tailor'), tLevel = cw('6.1', 'level');
  const tGen = cw('6.1', 'general'), tBased = cw('6.1', 'based'), tOwn = cw('6.1', 'own');
  const tCommunity = cw('5.4', 'community'), tRepo = cw('5.4', 'repository');
  const tShare = cw('5.4', 'share'), tAnyone = cw('5.4', "anyone's");
  const pour0 = tReads - 0.1, pour1 = pour0 + 1.05;                                              // the page goes in
  const emit = [tWrites - 0.05, tDraws - 0.35, tLights - 0.18, tMarks - 0.25], STEP = 0.55;   // each frame leaves
  const pull0 = cw('4.1', 'who') - 0.3, pull1 = pull0 + 0.9;                                           // the view pulls back
  const land = [tEvery + 0.1, tEvery + 0.5, tEvery + 0.9];                                       // the correction arrives; rollers rise under the film
  const PICK = [[tTailor - 0.1, 2], [tLevel, 1], [tGen, 0]], FLY = 0.6;                          // which row of the list is picked, and when
  const pourB = tOwn + 0.05, endT = pourB + 0.22;                                                 // the viewer's own paper goes in; then the closing card
  const A0 = FILM.L0 + FILM.FW + 90, RUN = 620;
  const ramp = x => x <= 0 ? 0 : x < 1 ? x * x / 2 : x - 0.5;
  const filmOut = t => A0 * eio(seg(t, emit[0], emit[0] + STEP + 0.05)) + RUN * ramp(t - pull0)
    + FILM.pitch * [1, 2, 3].reduce((s, k) => s + eio(seg(t, emit[k], emit[k] + STEP)), 0);
  // The reel keeps the same drawing on a cell throughout its passage along the curved strip.
  // Select the first cell emitted after each audience choice using the measured narration times.
  const firstCell = time => Math.max(4, Math.ceil(3 + ((time - pull0 - 0.8) * RUN + FILM.FW + 90) / FILM.pitch));
  const shelfStarts = PICK.map(([time]) => firstCell(time + FLY));
  function galleryCell(k) {
    if (k >= shelfStarts[2]) return reelPopular[(k - shelfStarts[2]) % reelPopular.length];
    if (k >= shelfStarts[1]) return reelIntermediate[(k - shelfStarts[1]) % reelIntermediate.length];
    if (k >= shelfStarts[0]) return reelAdvanced[(k - shelfStarts[0]) % reelAdvanced.length];
    return reelMain[(k - 4) % reelMain.length];
  }

  // w: how strongly a frame's labels show. A frame that is small or has moved aside is a thumbnail and is not read.
  function frame(k, t, w) {
    const draw = () => {
      if (k === 0) return frameOrder(seg(t, emit[0] + 0.18, emit[0] + 1.15), w);
      if (k === 1) return frameDiagramPair(seg(t, tFeynman - 0.25, tFeynman + 0.40), seg(t, tPenrose - 0.20, tPenrose + 0.40), w);
      if (k === 2) return frameEquation(appear(t, emit[2] + 0.22, 0.25), appear(t, tTerms - 0.10, 0.3), appear(t, tEq - 0.05, 0.3), w);
      if (k === 3) return frameFigure(appear(t, emit[3] + 0.18, 0.22), eio(seg(t, emit[3] + 0.2, emit[3] + 0.72)), seg(t, tFigs - 0.08, tFigs + 0.35), seg(t, tFigs, tFigs + 0.55), w, 'motion');
      drawReelPlate(galleryCell(k));
    };
    if (w < 0.02) decor(draw); else draw();
  }

  scene(0, 4, t => {
    const cam = eio(seg(t, pull0, pull1)), ox = lerp(330, 210, cam), oy = lerp(560, 850, cam), z = lerp(1, 0.42, cam), R = lerp(64, 46, cam);
    const end = appear(t, endT, 0.32);
    const tau = seg(t, pour0, pour1), tau2 = seg(t, pourB, pourB + 0.95);
    const kick = [pour1 - 0.15, tOpen, land[0], ...PICK.map(p => p[0] + FLY), pourB + 0.8].reduce((s, t0) => s + (t > t0 ? Math.exp(-(t - t0) * 4) : 0), 0);
    const yB = FILM.FH / 2 + FILM.SND + FILM.BOT;

    // ----- the film, and the rollers that the corrections put under it -----
    const out = filmOut(t);
    const droop = 640 * eio(seg(t, pull0 + 0.3, pull0 + 2.4)) - 230 * eio(seg(t, land[0], land[0] + 0.7))
                - 210 * eio(seg(t, land[1], land[1] + 0.6)) - 200 * eio(seg(t, land[2], land[2] + 0.6));
    const path = demoPath(droop);
    ctx.save(); ctx.translate(ox, oy); ctx.scale(z, z);
    demoFilm(path, out, k => frame(k, t, seg(z, 0.70, 0.95) * (1 - seg(ox + demoFrameS(out, k) * z, 950, 1250))), appear(t, tNarr - 0.1, 0.5));
    [[1250, land[0]], [2450, land[1]], [3650, land[2]]].forEach(([s, t0]) => {
      const a = eo(seg(t, t0, t0 + 0.45)); if (a <= 0) return;
      const [x, y, g] = path.at(s), rr = 66, cx = x - Math.sin(g) * (yB + rr + 5), cy = y + Math.cos(g) * (yB + rr + 5) + (1 - a) * 160;
      circle(cx, cy, rr, COL.cyan, a, 7); dot(cx, cy, 13, COL.cyan, a);
      for (let i = 0; i < 3; i++) { const q = t * 2.2 + i * 2.094; lineP(cx, cy, cx + Math.cos(q) * rr, cy + Math.sin(q) * rr, 1, { color: COL.cyan, lw: 5, alpha: a * 0.7 }); }
    });
    ctx.restore();
    // Keep the source attached to the borrowed figure as it moves.
    const sourceX = ox + (demoFrameS(out, 3) - FILM.FW / 2) * z + 24;
    const sourceAlpha = appear(t, emit[3] + 0.4, 0.3) * (1 - cam) * (1 - seg(sourceX, 1420, 1520));
    kicker('PENINGTON · FIGURE 4 (LEFT)', sourceX, oy + yB * z + 52, sourceAlpha, COL.dim);

    // ----- beat 1: the title, the request being typed, the paper -----
    const hold = 0.55, a1 = 1 - seg(t, end1 + hold - 0.1, end1 + hold + 0.3);    // the request stays up a moment after it is said
    text('physics.mp4', 146, 344, serif(104, 500), COL.ink, a1);
    const m = eio(seg(t, end1 + hold + 0.05, end1 + hold + 0.55));                // the request becomes the agent
    box(lerp(150, 330 - 64, m), lerp(486, 560 - 64, m), lerp(900, 128, m), lerp(176, 128, m),
        { r: lerp(18, 64, m), stroke: m > 0 ? COL.cyan : COL.line, fill: COL.card, alpha: 1 - seg(t, end1 + hold + 0.35, end1 + hold + 0.6), lw: 2 });
    const ta = 1 - seg(m, 0, 0.25), F = mono(32), cwd = textW('M', F);
    const l1 = 'Use https://phys.zip/video', l2 = 'to make a video about ' + demoArxiv;
    const n1 = Math.floor(l1.length * seg(t, tGive + 0.05, tPaper));
    const n2 = Math.floor(l2.length * seg(t, tPaper, tNarrated));
    const s1 = l1.slice(0, n1);
    text(s1.slice(0, 4), 186, 592, F, COL.ink, ta); text(s1.slice(4), 186 + 4 * cwd, 592, F, COL.cyan, ta);
    text(l2.slice(0, n2), 186, 640, F, COL.ink, ta);
    if (t * 2 % 1 < 0.6 && ta > 0) { ctx.save(); ctx.globalAlpha *= ta; ctx.fillStyle = COL.ink; ctx.fillRect(186 + (n2 > 0 ? n2 : n1) * cwd + 3, (n2 > 0 ? 640 : 592) - 28, 4, 34); ctx.restore(); }

    // ----- beat 2: the page pours into the agent -----
    const PX = 1200, PY = 196, PW = 500, PH = PW * 1170 / 827;
    if (tau <= 0) demoPage(PX, PY, PW, 1, demoSheet(demoArxiv));
    else if (tau < 1) { demoPour(PX, PY, PW, ox + 30, oy, tau, t, demoSheet(demoArxiv)); demoDrops(PX, PY, PW, PH, ox, oy, tau); }
    // beat 6, drawn here so that it goes in under the agent: the viewer's own paper
    const QX = 115, QY = 262, QW = 230, QH = QW * 650 / 460, qA = appear(t, tBased - 0.15, 0.3);   // above the agent, so that it falls straight in
    if (tau2 <= 0) demoPage(QX, QY, QW, qA, demoSheet());
    else if (tau2 < 1) { demoPour(QX, QY, QW, ox, oy, tau2, t, demoSheet()); demoDrops(QX, QY, QW, QH, ox, oy, tau2); }
    const orbA = appear(t, end1 + hold + 0.3, 0.3);
    demoOrb(ox, oy, R, t, orbA, 0.2 + 0.8 * tau, kick);
    // ----- beat 4: the two checks -----
    const d0 = (1 - seg(t, tContrib - 0.45, tContrib - 0.1)) * lerp(1, 0.42, seg(t, tListen - 0.2, tListen + 0.3)), e0 = 1 - seg(t, tCommunity - 0.45, tCommunity - 0.1);
    [['true to the paper', tChecks + 0.05], ["in the paper's order", tChecks + 0.5], ['right for this viewer', tChecks + 0.95]].forEach(([s, t0], i) => {
      const y = 322 + i * 80, a = appear(t, t0 - 0.15, 0.3) * d0;
      text(s, 236, y, serif(46), COL.ink, a); tick(192, y - 15, 30, seg(t, t0, t0 + 0.3), COL.cyan, a);
    });
    const lA = appear(t, tListen - 0.15, 0.4) * e0;
    if (lA > 0.002) {                                                            // the loudness of this narration, as it is spoken
      const n = 64, wd = 700 / n; ctx.save(); ctx.globalAlpha *= lA * 0.85; ctx.fillStyle = COL.cyan;
      for (let i = 0; i < n; i++) {
        const tt = t + (i - n + 1) * (2.6 / n), v = tt > 0 ? TL.env[Math.min(TL.env.length - 1, Math.floor(tt * TL.envHz))] || 0 : 0, hh = 4 + v * 60;
        ctx.fillRect(1040 + i * wd, 300 - hh / 2, wd - 4, hh);
      }
      ctx.restore();
    }
    const fix = seg(t, tAccepted - 0.12, tAccepted + 0.12);
    [['Feynman', 'fˈaɪnmən', tPron - 0.45], ['Penrose', 'pˈɛnɹoʊz', tPron - 0.05], ['Weyl', '', tPron + 0.35]].forEach(([w, ipa, t0], i) => {
      const y = 408 + i * 76, a = appear(t, t0 - 0.1, 0.3) * e0 * (ipa ? lerp(1, 0.42, seg(t, tWrong - 0.2, tWrong + 0.3)) : 1);   // the first two step back
      text(w, 1040, y, serif(46), COL.ink, a);
      if (ipa) { text('/' + ipa + '/', 1270, y, mono(34), COL.dim, a); tick(1700, y - 15, 30, seg(t, t0 + 0.1, t0 + 0.4), COL.cyan, a); return; }
      text('/wɛl/', 1270, y, mono(34), COL.orange, a * (1 - fix)); note('heard as "well"', 1420, y - 2, a * (1 - fix), { size: 22, color: COL.orange });
      cross(1700, y - 15, 13, seg(t, t0 + 0.15, t0 + 0.45), COL.orange, 3.5, a * (1 - fix));
      circle(1700, y - 15, 30, COL.orange, a * (1 - fix), 3, eio(seg(t, tWrong - 0.1, tWrong + 0.35)));              // the mistake
      text('/vaɪl/', 1270, y, mono(34), COL.cyan, a * fix); note('said like "vile"', 1420, y - 2, a * fix, { size: 22, color: COL.cyan });
      tick(1700, y - 15, 30, seg(t, tAccepted, tAccepted + 0.3), COL.cyan, a * fix);
    });

    // ----- beat 5: a fix is contributed and reviewed; then one physicist's fix reaches every later video -----
    const pA = appear(t, tContrib - 0.1, 0.35) * e0, bA = appear(t, tContrib + 0.1, 0.3) * e0, cA = appear(t, tSays - 0.1, 0.3) * e0;
    icon('person', 250, 322, 120, { color: COL.ink, alpha: pA, lw: 3 });
    box(370, 268, 470, 128, { r: 14, stroke: COL.orange, fill: COL.card, alpha: bA, lw: 2 });
    lineP(398, 354, 690, 354, 1, { color: COL.faint, lw: 10, alpha: bA * (1 - cA) });               // a bar stands for the fix until it is named
    text('"weyl": "vaɪl"', 398, 366, mono(36), COL.orange, cA);
    kicker('SHARED PRONUNCIATION LIST', 398, 313, cA, COL.dim, 'left', 22);
    const rA = appear(t, tRev - 0.15, 0.3) * e0, passed = seg(t, tAccepted - 0.06, tAccepted + 0.18);    // the review, under the contribution
    box(500, 412, 210, 48, { r: 24, stroke: passed > 0.5 ? COL.cyan : COL.line, fill: COL.card, alpha: rA, lw: 2 });
    kicker('REVIEW', 528, 444, rA, COL.dim, 'left', 22);
    tick(682, 437, 24, passed, COL.cyan, rA);
    demoSpark(840, 332, 1262, 548, -60, seg(t, tSays + 0.2, tAccepted - 0.05), COL.orange);        // to the row it corrects
    demoSpark(605, 460, ox, oy - R, 150, seg(t, land[0] - 0.6, land[0]), COL.orange);             // reviewed, it goes into the repository
    const vA = appear(t, tEvery - 0.1, 0.35) * e0;
    kicker('LATER VIDEOS', 170, 522, vA, COL.dim, 'left', 22);
    for (let i = 0; i < 5; i++) demoTile(170 + i * 138, 544, 116, 68, vA, seg(t, land[0] + 0.1 + i * 0.2, land[0] + 0.35 + i * 0.2));

    // Show how one accepted fix travels through the shared repository to other videos.
    const communityOut = 1 - seg(t, t6 - 0.45, t6 - 0.1);
    const members = appear(t, tCommunity - 0.12, 0.32) * communityOut;
    const shared = appear(t, tRepo - 0.20, 0.38) * communityOut;
    const videos = appear(t, tShare - 0.10, 0.4) * communityOut;
    const rows = [300, 400, 500];
    for (const y of rows) {
      icon('person', 360, y, 72, { color: COL.ink, alpha: members, lw: 3 });
      lineP(417, y, 770, 400, seg(t, tRepo - 0.18, tRepo + 0.38), { color: COL.dim, alpha: members, lw: 2 });
      lineP(1150, 400, 1470, y, seg(t, tShare - 0.05, tAnyone), { color: COL.cyan, alpha: videos * 0.7, lw: 2 });
      demoTile(1472, y - 31, 108, 62, videos, seg(t, tAnyone - 0.20 + (y - 300) * 0.001, tAnyone + 0.23 + (y - 300) * 0.001));
    }
    box(770, 330, 380, 140, { r: 14, stroke: COL.cyan, fill: COL.card, alpha: shared, lw: 2 });
    kicker('SHARED REPOSITORY', 960, 382, shared, COL.cyan, 'center', 25);
    text('Weyl  /vaɪl/', 960, 438, serif(39), COL.ink, shared, 'center');
    kicker('PHYSICS VIDEOS', 1526, 246, videos, COL.dim, 'center', 25);

    // ----- beat 6: the viewer picks a level, and it decides what the next frames hold -----
    const out6 = 1 - seg(t, endT - 0.4, endT);                                   // this beat has gone before the closing card arrives
    const b6 = appear(t, tTailor - 0.3, 0.4) * out6, ry = i => 322 + i * 76;
    icon('person', 520, 322, 120, { color: COL.ink, alpha: b6, lw: 3 });
    const sel = PICK.slice(1).reduce((v, [t0, row]) => lerp(v, row, eio(seg(t, t0 - 0.05, t0 + 0.3))), PICK[0][1]);
    box(1016, ry(sel) - 50, 660, 70, { r: 12, stroke: COL.cyan, fill: COL.card, alpha: appear(t, PICK[0][0], 0.3) * out6, lw: 2 });
    dot(1048, ry(sel) - 15, 7, COL.cyan, appear(t, PICK[0][0], 0.3) * out6);
    ['a general audience', 'outside the subfield', 'in the subfield', 'a specialist on the topic'].forEach((s, i) =>
      text(s, 1080, ry(i), serif(46), COL.ink, appear(t, tTailor - 0.25 + i * 0.08, 0.3) * out6));
    PICK.forEach(([t0, row]) => demoSpark(1016, ry(row) - 15, ox, oy - R, 70, seg(t, t0 + 0.1, t0 + FLY), COL.cyan));   // the choice goes to the agent

    // ----- the closing card: how to ask, and who made this -----
    text('physics.mp4', 960, 316, serif(100, 500), COL.ink, end, 'center');
    box(960 - 540, 384, 1080, 100, { r: 16, stroke: COL.cyan, fill: COL.card, alpha: end, lw: 2 });
    text('Use phys.zip/video to make a video about...', 960, 446, mono(31), COL.ink, end, 'center');
    text('An AI agent made this video with it. The voice is synthetic.', 960, 560, caps(24, 400), COL.dim, end, 'center');
  });
}
