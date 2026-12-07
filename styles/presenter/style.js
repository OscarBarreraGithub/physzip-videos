// Presenter: the Slate look with a drawn presenter in the lower left corner. The mouth opens with the loudness of
// the narration (TL.env, written by `video voice`), the eyes blink, and the head moves a little while speaking.
Object.assign(STYLE, { name: 'presenter' });
SAFE.keepClear = { x0: 60, y0: 760, x1: 330, y1: 1030 };   // scenes leave this corner empty
{
  const CX = 195, CY = 895, R = 118, rnd = mulberry32(7);
  const SKIN = '#e9c9a8', SHADE = '#d2ab87', HAIR = '#2b2622', JACKET = '#3d6a8c', SHIRT = '#eef1f5', MOUTH = '#5a1f24', INK = '#1c1a19';
  const blinks = []; for (let t = 1.5; t < DUR + 5; t += 2.2 + rnd() * 3.2) blinks.push(t);
  const loud = t => { // loudness 0..1 at time t
    const e = TL.env || [], hz = TL.envHz || 15, x = Math.max(0, t) * hz, i = Math.floor(x);
    return lerp(e[i] || 0, e[i + 1] || 0, x - i);
  };
  STYLE.overlay = t => {
    const talk = clamp(loud(t) * 1.7), busy = clamp(loud(t - 0.15) * 3);
    const dx = Math.sin(t * 0.9) * 2.5 * busy, dy = Math.sin(t * 2.3) * 2 * busy, tilt = Math.sin(t * 0.7) * 0.035 * busy;
    const blink = blinks.some(b => t > b && t < b + 0.13);
    ctx.save();
    ctx.beginPath(); ctx.arc(CX, CY, R, 0, Math.PI * 2); ctx.fillStyle = '#1b2530'; ctx.fill();
    ctx.save(); ctx.clip();
    // jacket and shirt
    ctx.fillStyle = JACKET; ctx.beginPath(); ctx.moveTo(CX - 125, CY + 130); ctx.quadraticCurveTo(CX - 108, CY + 58, CX - 34, CY + 50);
    ctx.lineTo(CX + 34, CY + 50); ctx.quadraticCurveTo(CX + 108, CY + 58, CX + 125, CY + 130); ctx.closePath(); ctx.fill();
    ctx.fillStyle = SHIRT; ctx.beginPath(); ctx.moveTo(CX - 20, CY + 49); ctx.lineTo(CX, CY + 84); ctx.lineTo(CX + 20, CY + 49); ctx.closePath(); ctx.fill();
    // neck
    ctx.fillStyle = SHADE; ctx.beginPath(); ctx.moveTo(CX - 17, CY + 18); ctx.lineTo(CX - 19, CY + 52); ctx.quadraticCurveTo(CX, CY + 64, CX + 19, CY + 52); ctx.lineTo(CX + 17, CY + 18); ctx.closePath(); ctx.fill();
    // head, turned a little while speaking
    ctx.translate(CX + dx, CY - 14 + dy); ctx.rotate(tilt);
    ctx.fillStyle = SKIN; ctx.beginPath(); ctx.ellipse(0, 0, 46, 56, 0, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(-46, 4, 6, 10, 0, 0, Math.PI * 2); ctx.ellipse(46, 4, 6, 10, 0, 0, Math.PI * 2); ctx.fill();
    // hair
    ctx.fillStyle = HAIR; ctx.beginPath(); ctx.moveTo(-48, -6); ctx.bezierCurveTo(-56, -62, -18, -72, 6, -66); ctx.bezierCurveTo(40, -68, 56, -40, 48, -6);
    ctx.bezierCurveTo(42, -30, 26, -40, 2, -38); ctx.bezierCurveTo(-18, -36, -40, -30, -48, -6); ctx.closePath(); ctx.fill();
    // eyes and brows
    ctx.strokeStyle = INK; ctx.fillStyle = INK; ctx.lineCap = 'round';
    for (const s of [-1, 1]) {
      const ex = s * 18, ey = -6;
      if (blink) { ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(ex - 6, ey + 1); ctx.lineTo(ex + 6, ey + 1); ctx.stroke(); }
      else { ctx.beginPath(); ctx.ellipse(ex, ey, 4, 5, 0, 0, Math.PI * 2); ctx.fill(); }
      ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(ex - 9, ey - 13 - talk * 2.5 + s * 1); ctx.quadraticCurveTo(ex, ey - 17 - talk * 2.5, ex + 9, ey - 13 - talk * 2.5 - s * 1); ctx.stroke();
    }
    // nose
    ctx.strokeStyle = SHADE; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(-1, 2); ctx.quadraticCurveTo(-6, 14, 2, 15); ctx.stroke();
    // mouth: a small smile when silent, an opening that grows with loudness
    const mw = 13 - talk * 2.5, mh = talk * 11;
    if (mh < 1.6) { ctx.strokeStyle = MOUTH; ctx.lineWidth = 3.2; ctx.beginPath(); ctx.moveTo(-12, 28); ctx.quadraticCurveTo(0, 35, 12, 28); ctx.stroke(); }
    else {
      ctx.fillStyle = MOUTH; ctx.beginPath(); ctx.ellipse(0, 30, mw, mh, 0, 0, Math.PI * 2); ctx.fill();
      if (mh > 5) { ctx.save(); ctx.clip(); ctx.fillStyle = '#f4f1ea'; ctx.fillRect(-mw, 30 - mh, mw * 2, 4.5); ctx.restore(); }
    }
    ctx.restore();
    ctx.beginPath(); ctx.arc(CX, CY, R, 0, Math.PI * 2); ctx.lineWidth = 3; ctx.strokeStyle = COL.cyan; ctx.globalAlpha = 0.55 + 0.45 * talk; ctx.stroke();
    ctx.restore();
  };
}
