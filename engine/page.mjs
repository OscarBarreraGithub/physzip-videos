// Shared by render.mjs, audit.mjs and sheet.mjs: the video's page, a headless browser, and the gate record.
import { createRequire } from 'node:module';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync, readdirSync, existsSync, mkdirSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

export const ENGINE = path.dirname(fileURLToPath(import.meta.url));
export const REPO = path.dirname(ENGINE);

// The style of a video: "style" in its video.json, or STYLE=name on the command line. A style is a folder in styles/.
export function loadStyle(dir) {
  const cfg = existsSync(path.join(dir, 'video.json')) ? JSON.parse(readFileSync(path.join(dir, 'video.json'), 'utf8')) : {};
  const id = process.env.STYLE || cfg.style || 'slate', home = path.join(REPO, 'styles', id);
  if (!existsSync(path.join(home, 'style.json'))) { console.error(`no style "${id}": the styles are the folders in styles/ (${readdirSync(path.join(REPO, 'styles')).filter(f => existsSync(path.join(REPO, 'styles', f, 'style.json'))).join(', ')})`); process.exit(2); }
  return { id, home, ...JSON.parse(readFileSync(path.join(home, 'style.json'), 'utf8')) };
}
export const W = 1920, H = 1080, CLIP = { x: 0, y: 0, width: W, height: H };

export function loadTimeline(dir) {
  const file = path.join(dir, 'timeline.js');
  if (!existsSync(file)) { console.error(`no timeline.js in ${dir}: run "video voice" first`); process.exit(2); }
  const src = readFileSync(file, 'utf8');
  return JSON.parse(src.slice(src.indexOf('{'), src.lastIndexOf('}') + 1));
}

export const sceneFiles = dir => existsSync(path.join(dir, 'scenes')) ? readdirSync(path.join(dir, 'scenes')).filter(f => f.endsWith('.js')).sort() : [];

// index.html is written fresh each time from the files in scenes/, in name order. Do not edit it by hand.
export function writeIndex(dir) {
  const rel = p => path.relative(dir, p).split(path.sep).join('/');
  const eng = rel(ENGINE), style = loadStyle(dir);
  const styleFaces = (style.fonts || []).map(f => `@font-face { font-family: "${f.family}"; src: url("${rel(path.join(style.home, f.file))}"); font-weight: ${f.weight || 400}; font-style: ${f.style || 'normal'}; }`).join('\n  ');
  const styleScripts = [...(style.scripts || []).map(f => rel(path.join(REPO, f))), ...(existsSync(path.join(style.home, 'style.js')) ? [rel(path.join(style.home, 'style.js'))] : [])];
  const title = (loadTimeline(dir).title || path.basename(dir)).replace(/[<&]/g, '');
  const face = (family, file, weight, style = 'normal') => `@font-face { font-family: "${family}"; src: url("${eng}/fonts/${file}"); font-weight: ${weight}; font-style: ${style}; }`;
  const html = `<!doctype html>
<!-- Written by the engine from the files in scenes/. Do not edit: your changes would be overwritten. -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title}</title>
<style>
  ${face('Newsreader', 'Newsreader.ttf', '200 800')}
  ${face('Newsreader', 'Newsreader-Italic.ttf', '200 800', 'italic')}
  ${face('Figtree', 'Figtree.ttf', '300 900')}
  ${face('JetBrains Mono', 'JetBrainsMono-Regular.ttf', '400')}
  ${styleFaces}
  html, body { margin: 0; background: #000; color: #ddd; font: 14px -apple-system, sans-serif; }
  body:not(.render) { display: flex; flex-direction: column; align-items: center; gap: 10px; padding: 12px; }
  body:not(.render) #stage { width: min(96vw, 160vh); aspect-ratio: 16 / 9; }
  body.render #stage { width: ${W}px; height: ${H}px; }
  canvas { width: 100%; height: 100%; display: block; }
  #ui { display: flex; gap: 10px; align-items: center; width: min(96vw, 160vh); }
  #ui input { flex: 1; }
  #ui button { background: #222; color: #eee; border: 1px solid #444; border-radius: 6px; padding: 6px 14px; cursor: pointer; }
  #time { font-variant-numeric: tabular-nums; min-width: 6em; text-align: right; }
  body.render #ui { display: none; }
</style>
</head>
<body>
<div id="stage"><canvas id="c" width="${W}" height="${H}"></canvas></div>
<div id="ui"><button id="play">Play</button><input id="scrub" type="range" min="0" max="10000" value="0"><span id="time">0.00 s</span></div>
<script src="timeline.js"></script>
${existsSync(path.join(dir, 'math.js')) ? '<script src="math.js"></script>\n' : ''}<script src="${eng}/lib.js"></script>
${styleScripts.map(f => `<script src="${f}"></script>`).join('\n')}
${sceneFiles(dir).map(f => `<script src="scenes/${f}"></script>`).join('\n')}
<script src="${eng}/player.js"></script>
</body>
</html>
`;
  writeFileSync(path.join(dir, 'index.html'), html);
}

const { chromium } = createRequire(import.meta.url)('playwright'); // this repo's node_modules, or a global install on NODE_PATH
// Playwright's own Chromium, so frames look the same everywhere; Google Chrome if that is all the machine has
// A picture loaded from the video folder (a figure of the paper) would otherwise count as another origin,
// and the audit could not read the canvas back.
const ARGS = { args: ['--allow-file-access-from-files'] };
export const launch = () => chromium.launch(ARGS).catch(() => chromium.launch({ channel: 'chrome', ...ARGS }));

// Open the video's page ready to draw frames. Problems on the page are collected in page.problems.
export async function openPage(browser, dir, query = 'render=1') {
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  page.problems = [];
  page.on('pageerror', e => { page.problems.push(e.message); });
  page.on('console', m => { if (m.type() === 'error') page.problems.push(m.text()); });
  await page.goto(pathToFileURL(path.join(dir, 'index.html')).href + '?' + query);
  const ready = await page.evaluate(() => typeof window.sceneReady === 'object' ? window.sceneReady.then(() => 'ok', e => String(e.message || e)) : 'the page did not load');
  if (ready !== 'ok' || page.problems.length) {
    console.error('The page failed to start:\n  ' + [...new Set([...page.problems, ready === 'ok' ? '' : ready])].filter(Boolean).join('\n  '));
    console.error('A SyntaxError usually names a scene file. "already been declared" means two scene files share a top-level name: wrap each scene file in { ... }.');
    process.exit(1);
  }
  return page;
}

export const clock = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
export function cueAt(TL, t) { // the sentence being spoken (or last spoken) at time t
  let id = Object.keys(TL.cues)[0];
  for (const [k, c] of Object.entries(TL.cues)) { if (c.start <= t + 1e-6) id = k; else break; }
  return id;
}

// ---- gates: each check records its result in out/gates.json with a fingerprint of what it looked at ----
const sha = files => { const h = createHash('sha256'); for (const f of files) if (existsSync(f)) h.update(readFileSync(f)); return h.digest('hex').slice(0, 16); };
export const pictureHash = dir => sha([path.join(dir, 'timeline.js'), path.join(dir, 'math.js'), ...sceneFiles(dir).map(f => path.join(dir, 'scenes', f)), path.join(ENGINE, 'lib.js'), path.join(ENGINE, 'player.js'), path.join(loadStyle(dir).home, 'style.js'),
  ...[['manim', '.py'], ['hyperframes', '.html'], ['whiteboard', '.py']].flatMap(([sub, ext]) => existsSync(path.join(dir, sub)) ? readdirSync(path.join(dir, sub)).filter(f => f.endsWith(ext)).sort().map(f => path.join(dir, sub, f)) : [])]);
export function gate(dir, name, ok, summary, extra = {}) {
  const file = path.join(dir, 'out', 'gates.json');
  mkdirSync(path.dirname(file), { recursive: true });
  const all = existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : {};
  all[name] = { ok, summary, when: new Date().toISOString().slice(0, 19) + 'Z', of: 'picture', hash: pictureHash(dir), ...extra };
  writeFileSync(file, JSON.stringify(all, null, 1) + '\n');
}
