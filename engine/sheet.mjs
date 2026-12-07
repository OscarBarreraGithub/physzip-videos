// Contact sheets: one frame for every sentence, twelve to a page, each with its sentence underneath.
// This is how an agent that cannot watch the video looks at all of it.
//
//   node engine/sheet.mjs videos/NAME            every sentence -> videos/NAME/out/sheets/*.png
//   node engine/sheet.mjs videos/NAME 14-17      only lines 14 to 17
//   AT=0.5 COLS=3 node engine/sheet.mjs ...      frame taken halfway through each sentence; larger tiles
//   FRAMES=dir node engine/sheet.mjs videos/NAME frames made by another engine (dir/12.3.jpg), as the Manim style does
import { mkdirSync, rmSync, readFileSync, existsSync } from 'node:fs';
import path from 'node:path';
import { loadTimeline, writeIndex, launch, openPage, CLIP, clock, gate } from './page.mjs';

const ROOT = path.resolve(process.argv[2] || '.');
const TL = loadTimeline(ROOT);
const [lo, hi] = process.argv[3] ? process.argv[3].split('-').map(Number) : [0, 1e9];
const FRAMES = process.env.FRAMES, AT = Number(process.env.AT || 0.92), COLS = Number(process.env.COLS || 4), ROWS = COLS === 4 ? 3 : 2;
if (!FRAMES) writeIndex(ROOT);
const ids = Object.keys(TL.cues).filter(id => { const n = Number(id.split('.')[0]); return n >= lo && n <= (hi ?? lo); });
if (!ids.length) { console.error('no sentences in that range'); process.exit(2); }

const dir = path.join(ROOT, 'out', 'sheets');
if (!process.argv[3]) rmSync(dir, { recursive: true, force: true });
mkdirSync(dir, { recursive: true });
const browser = await launch();
const page = FRAMES ? null : await openPage(browser, ROOT);
const sheet = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
const esc = s => s.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
const sectionOf = id => TL.sections.find(s => s.lines.includes(Number(id.split('.')[0])))?.title || '';
let bad = 0;
for (let p = 0; p * COLS * ROWS < ids.length; p++) {
  const group = ids.slice(p * COLS * ROWS, (p + 1) * COLS * ROWS), tiles = [];
  for (const id of group) {
    const c = TL.cues[id], t = c.start + (c.end - c.start) * AT;
    let err = '', jpg = '';
    if (FRAMES) { const f = path.join(FRAMES, id + '.jpg'); if (existsSync(f)) jpg = readFileSync(f).toString('base64'); else err = 'no frame'; }
    else {
      err = await page.evaluate(t => { try { window.renderFrame(t); return ''; } catch (e) { return e.message; } }, t);
      jpg = (await page.screenshot({ type: 'jpeg', quality: 82, clip: CLIP })).toString('base64');
    }
    if (err) bad++;
    tiles.push(`<figure><img src="data:image/jpeg;base64,${jpg}"><figcaption><b>${id}</b> <i>${clock(t)}</i> ${err ? `<span class="e">DRAW ERROR: ${esc(err)}</span> ` : ''}${esc(c.text)}</figcaption></figure>`);
  }
  await sheet.setContent(`<style>
    body { margin: 0; padding: 14px; background: #1b1d21; font: ${COLS === 4 ? 15 : 17}px/1.3 Helvetica, Arial, sans-serif; color: #d8d8d8; }
    h1 { font-size: 15px; font-weight: 600; margin: 0 0 10px; color: #9fd; }
    main { display: grid; grid-template-columns: repeat(${COLS}, 1fr); gap: 12px; }
    figure { margin: 0; } img { width: 100%; display: block; border: 1px solid #444; }
    figcaption { padding: 5px 2px 0; } b { color: #ffb066; } i { color: #888; font-style: normal; } .e { color: #ff6b6b; font-weight: 700; }
  </style><h1>${esc(TL.title || path.basename(ROOT))} &nbsp; sentences ${group[0]} to ${group.at(-1)} &nbsp; (${esc(sectionOf(group[0]))}) &nbsp; each frame is ${Math.round(AT * 100)}% of the way through its sentence</h1><main>${tiles.join('')}</main>`);
  const file = path.join(dir, `sheet_${String(p + 1).padStart(2, '0')}_${group[0]}-${group.at(-1)}.png`);
  await sheet.screenshot({ path: file, fullPage: true });
  console.log(file);
}
await browser.close();
if (!process.argv[3] && !FRAMES) gate(ROOT, 'sheets', bad === 0, `${ids.length} sentences on ${Math.ceil(ids.length / (COLS * ROWS))} sheets in out/sheets` + (bad ? `; ${bad} frames failed to draw` : '; they still have to be looked at'));
process.exit(bad ? 1 : 0);
