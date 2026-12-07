// Draws the active scenes with crossfades, the section label, the vignette and the closing fade.
// Scene files call scene(fromSection, toSection, draw) before this file loads.
const SECS = TL.sections;
function sceneWindow(sc) {
  // a scene crossfades in about 0.3 s before its first section starts and out as the next one starts
  const w0 = sc.fromSec === 0 ? -1 : SECS[sc.fromSec].start - 0.3;
  const w1 = sc.toSec + 1 < SECS.length ? SECS[sc.toSec + 1].start - 0.3 : DUR + 1;
  return [w0, w1];
}
const QUERY = new URLSearchParams(location.search);
function draw(t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
  if (STYLE.frameStart) STYLE.frameStart(t);
  ctx.fillStyle = COL.bg; ctx.fillRect(0, 0, W, H);
  if (STYLE.vignette > 0) {   // under the scenes, so that a white figure stays white
    const vg = ctx.createRadialGradient(W / 2, H / 2, 340, W / 2, H / 2, 1200);
    vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, `rgba(0,0,0,${STYLE.vignette})`);
    ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
  }
  for (const sc of SCENES) {
    const [w0, w1] = sceneWindow(sc);
    const a = seg(t, w0 - 0.3, w0 + 0.3) * (1 - seg(t, w1 - 0.3, w1 + 0.3));
    if (a <= 0.001) continue;
    ctx.save(); ctx.globalAlpha = a; sc.draw(t); ctx.restore();
  }
  AUDIT.chrome = true;
  for (let i = 0; i < SECS.length; i++) { // section label, top left
    const s0 = SECS[i].start, s1 = i + 1 < SECS.length ? SECS[i + 1].start : DUR;
    const a = (i === 0 ? 1 : seg(t, s0 - 0.2, s0 + 0.6)) * (1 - seg(t, s1 - 0.9, s1 - 0.4));
    if (a > 0) {
      if (STYLE.label) {   // a scene file sets STYLE.label = false for a video that shows no section labels
        text(SECS[i].title.toUpperCase(), 120, 96, caps(15), COL.dim, a * 0.85, 'left', 3);
        ctx.save(); ctx.globalAlpha = a * 0.5; ctx.fillStyle = COL.cyan; ctx.fillRect(120, 108, 28, 2); ctx.restore();
      }
      text(String(i + 1).padStart(2, '0') + ' / ' + String(SECS.length).padStart(2, '0'), 1800, 96, caps(13), COL.faint, a * 0.9, 'right', 2);
    }
  }
  AUDIT.chrome = false;
  if (STYLE.overlay) STYLE.overlay(t);   // a style's own layer, for example a presenter in the corner
  // no fade in: frame 0 is the thumbnail, so the first scene should already show something
  const fade = seg(t, DUR - 1.2, DUR);
  if (fade > 0) { ctx.save(); ctx.globalAlpha = fade; ctx.fillStyle = STYLE.vignette > 0 ? '#000' : COL.bg; ctx.fillRect(0, 0, W, H); ctx.restore(); }
  if (QUERY.has('grid')) layoutGrid();
}

const RENDER = QUERY.has('render');
if (RENDER) document.body.classList.add('render');
window.renderFrame = t => { draw(t); return true; };
window.sceneReady = Promise.all([...FONT_FACES.map(f => document.fonts.load(f)), mathReady(), assetsReady()])
  .then(() => document.fonts.ready).then(() => { draw(0); return true; });

// `video audit`: draw one frame, report the text and equations on it and how much of the picture changed
// since the previous call. The picture is compared on a coarse grid so that the report stays small.
const SIG = { c: null, prev: null };
window.auditFrame = t => {
  AUDIT.items = []; AUDIT.on = true;
  try { draw(t); } finally { AUDIT.on = false; }
  if (!SIG.c) { SIG.c = document.createElement('canvas'); SIG.c.width = 96; SIG.c.height = 54; }
  const g = SIG.c.getContext('2d', { willReadFrequently: true });
  g.drawImage(cv, 0, 0, 96, 54);
  const d = g.getImageData(0, 0, 96, 54).data, lum = new Float32Array(96 * 54);
  let ink = 0, changed = 0;
  const bg = d[0] * 0.3 + d[1] * 0.59 + d[2] * 0.11; // the corner pixel is background (darkened by the vignette)
  for (let i = 0; i < lum.length; i++) {
    lum[i] = d[4 * i] * 0.3 + d[4 * i + 1] * 0.59 + d[4 * i + 2] * 0.11;
    if (Math.abs(lum[i] - bg) > 14) ink++;
    if (SIG.prev && Math.abs(lum[i] - SIG.prev[i]) > 2.5) changed++;
  }
  const first = !SIG.prev; SIG.prev = lum;
  return { items: AUDIT.items, ink: ink / lum.length, change: first ? 1 : changed / lum.length, bg: COL.bg };
};

if (!RENDER) { // live preview: play button, scrubber and the narration
  const audio = new Audio('audio/narration.wav');
  const scrub = document.getElementById('scrub'), play = document.getElementById('play'), tl = document.getElementById('time');
  const show = t => { draw(t); tl.textContent = t.toFixed(2) + ' s'; scrub.value = Math.round((t / DUR) * 10000); };
  scrub.oninput = () => { const t = (scrub.value / 10000) * DUR; audio.currentTime = t; show(t); };
  play.onclick = () => { if (audio.paused) { audio.play(); play.textContent = 'Pause'; } else { audio.pause(); play.textContent = 'Play'; } };
  audio.onended = () => { play.textContent = 'Play'; };
  (function loop() { if (!audio.paused) show(audio.currentTime); requestAnimationFrame(loop); })();
  window.sceneReady.then(() => show(0));
}
