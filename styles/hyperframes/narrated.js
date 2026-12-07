// The narration's clock for a HyperFrames composition. Load after lib/timeline.js (and lib/math.js when
// the video has equations). cs("3.1") is the start of a sentence, ce("3.1") its end, cw("3.2", "word")
// the moment a word is spoken. DURATION is the length of the narration.
const TL = window.TL;
const DURATION = TL.duration;
function cue(id) { const c = TL.cues[id]; if (!c) throw new Error("missing cue " + id); return c; }
const cs = id => cue(id).start;
const ce = id => cue(id).end;
function cw(id, word, nth = 1) {
  const c = cue(id), toks = c.text.match(/[A-Za-z0-9'’]+/g) || [], want = String(word).toLowerCase();
  let idx = -1, k = 0;
  for (let i = 0; i < toks.length; i++) if (toks[i].toLowerCase() === want && ++k === nth) { idx = i; break; }
  if (idx < 0) throw new Error(`sentence ${id} has no word "${word}"${nth > 1 ? " #" + nth : ""}: ${c.text}`);
  if (c.w && c.w[idx] != null) return c.w[idx];
  let before = 0, total = 0;
  toks.forEach((tk, i) => { if (i < idx) before += tk.length + 1; total += tk.length + 1; });
  return c.start + (c.end - c.start) * before / total;
}
// The root composition lasts as long as the narration.
document.querySelectorAll("[data-composition-id], audio#voice").forEach(el => { if (!el.dataset.duration) el.dataset.duration = DURATION; });
// Put a typeset equation from math.json into an element: <span data-math="period"></span>
document.querySelectorAll("[data-math]").forEach(el => {
  const m = (window.MATH || {})[el.dataset.math];
  if (!m) throw new Error("no equation called " + el.dataset.math + " in math.json");
  el.innerHTML = m.svg;
});
