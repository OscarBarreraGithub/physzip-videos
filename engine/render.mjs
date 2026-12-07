// Render a video to mp4 with several headless browser workers in parallel, or write single frames.
//
//   node engine/render.mjs videos/NAME [out.mp4]       -> videos/NAME/out/NAME.mp4
//   WORKERS=4 FPS=30 node engine/render.mjs videos/NAME
//   STILLS="2.4@0,5.2@0.5,120" node engine/render.mjs videos/NAME   -> videos/NAME/out/stills/*.png
//     a still is a sentence id with @fraction into it, or a plain time in seconds; GRID=1 adds a layout grid
//   CLIP="30.5-33.5" node engine/render.mjs videos/NAME out.mp4     a silent half-size clip of that time window
import { spawn, spawnSync } from 'node:child_process';
import { mkdirSync, writeFileSync, rmSync, existsSync, statSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { loadTimeline, writeIndex, launch, openPage, CLIP, gate, clock } from './page.mjs';

const ROOT = path.resolve(process.argv[2] || '.');
const NAME = path.basename(ROOT);
const TL = loadTimeline(ROOT);
const FPS = Number(process.env.FPS || 30);
const WORKERS = Number(process.env.WORKERS || Math.max(1, Math.min(4, os.availableParallelism())));
writeIndex(ROOT);
const run = (cmd, args) => new Promise((res, rej) => { const p = spawn(cmd, args, { stdio: 'inherit' }); p.on('close', c => c === 0 ? res() : rej(new Error(`${cmd} exited ${c}`))); });

if (process.env.STILLS) {
  const dir = path.join(ROOT, 'out', 'stills');
  rmSync(dir, { recursive: true, force: true }); mkdirSync(dir, { recursive: true });
  const browser = await launch();
  const page = await openPage(browser, ROOT, 'render=1' + (process.env.GRID ? '&grid=1' : ''));
  for (const tok of process.env.STILLS.split(',').map(s => s.trim()).filter(Boolean)) {
    const [id, f] = tok.split('@');
    let t;
    if (TL.cues[id]) t = TL.cues[id].start + (TL.cues[id].end - TL.cues[id].start) * Number(f || 0);
    else if (!tok.includes('@') && isFinite(Number(tok))) t = Number(tok);
    else { console.error(`no sentence "${id}" in the timeline (ids look like 12.3)`); process.exitCode = 1; continue; }
    const err = await page.evaluate(t => { try { window.renderFrame(t); return ''; } catch (e) { return e.message; } }, t);
    if (err) { console.error(`${tok} (${clock(t)}): ${err}`); process.exitCode = 1; continue; }
    const name = `${String(Math.round(t * 100)).padStart(6, '0')}_${tok.replace(/[^\w.@]/g, '')}.png`;
    await page.screenshot({ path: path.join(dir, name), clip: CLIP });
    console.log(path.join(dir, name));
  }
  await browser.close();
} else if (process.env.CLIP) {
  const [a, b] = process.env.CLIP.split('-').map(Number), out = path.resolve(process.argv[3] || path.join(ROOT, 'out', 'clip.mp4'));
  mkdirSync(path.dirname(out), { recursive: true });
  const browser = await launch(), page = await openPage(browser, ROOT);
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-vf', 'scale=960:540:flags=lanczos',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = Math.round(a * FPS); i < Math.round(b * FPS); i++) {
    await page.evaluate(t => window.renderFrame(t), i / FPS);
    const buf = await page.screenshot({ type: 'png', clip: CLIP });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await browser.close();
  console.log(`wrote ${out} (${(statSync(out).size / 1024).toFixed(0)} KB)`);
} else {
  if (!existsSync(path.join(ROOT, 'audio', 'narration.wav'))) { console.error('no audio/narration.wav: run "video voice" first'); process.exit(2); }
  const out = path.resolve(process.argv[3] || path.join(ROOT, 'out', `${NAME}.mp4`));
  const parts = path.join(ROOT, 'out', 'parts');
  rmSync(parts, { recursive: true, force: true }); mkdirSync(parts, { recursive: true });
  const n = Math.round(TL.duration * FPS), per = Math.ceil(n / WORKERS), t0 = Date.now();
  const done = new Array(WORKERS).fill(0);
  console.log(`rendering ${n} frames (${clock(TL.duration)}) with ${WORKERS} workers`);
  const progress = setInterval(() => { const d = done.reduce((a, b) => a + b, 0); console.log(`${d}/${n} frames, ${((Date.now() - t0) / 1000).toFixed(0)}s`); }, 30000);
  await Promise.all([...Array(WORKERS).keys()].map(async w => {
    const a = w * per, b = Math.min(n, a + per); if (a >= b) return;
    const browser = await launch();
    const page = await openPage(browser, ROOT);
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', path.join(parts, `p${w}.mp4`)], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = a; i < b; i++) {
      await page.evaluate(t => window.renderFrame(t), i / FPS);
      const buf = await page.screenshot({ type: 'png', clip: CLIP });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      done[w]++;
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r)); await browser.close();
  }));
  clearInterval(progress);
  const used = [...Array(WORKERS).keys()].filter(w => existsSync(path.join(parts, `p${w}.mp4`)));
  writeFileSync(path.join(parts, 'list.txt'), used.map(w => `file 'p${w}.mp4'`).join('\n'));
  await run('ffmpeg', ['-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(parts, 'list.txt'),
    '-i', path.join(ROOT, 'audio', 'narration.wav'), '-i', path.join(ROOT, 'out', 'captions.srt'),
    '-map', '0:v', '-map', '1:a', '-map', '2:s', '-c:v', 'copy',
    '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k',
    '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng', '-metadata', `title=${TL.title || NAME}`, '-movflags', '+faststart', out]);
  rmSync(parts, { recursive: true, force: true });
  console.log(`wrote ${out} (${n} frames in ${((Date.now() - t0) / 1000).toFixed(0)}s)`);

  // Look at the finished file: streams, length, black stretches, silent stretches.
  const probe = JSON.parse(spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration:stream=codec_type,codec_name,width,height', '-of', 'json', out], { encoding: 'utf8' }).stdout || '{}');
  const kinds = (probe.streams || []).map(s => s.codec_type), dur = Number(probe.format?.duration || 0), problems = [];
  for (const k of ['video', 'audio', 'subtitle']) if (!kinds.includes(k)) problems.push(`no ${k} stream`);
  if (Math.abs(dur - TL.duration) > 0.5) problems.push(`the file is ${dur.toFixed(1)} s long but the timeline is ${TL.duration.toFixed(1)} s`);
  const det = spawnSync('ffmpeg', ['-v', 'info', '-i', out, '-vf', 'blackdetect=d=1.5:pix_th=0.06:pic_th=0.9995', '-af', 'silencedetect=n=-50dB:d=3.5', '-f', 'null', '-'], { encoding: 'utf8' }).stderr || '';
  for (const m of det.matchAll(/black_start:([\d.]+) black_end:([\d.]+)/g)) if (Number(m[1]) < TL.duration - 2) problems.push(`black picture from ${clock(Number(m[1]))} to ${clock(Number(m[2]))}`);
  for (const m of det.matchAll(/silence_start: ([\d.]+)/g)) if (Number(m[1]) > 1 && Number(m[1]) < TL.duration - 4) problems.push(`silence longer than 3.5 s starting at ${clock(Number(m[1]))}`);
  const mb = (statSync(out).size / 1e6).toFixed(1);
  const v = (probe.streams || []).find(s => s.codec_type === 'video') || {};
  const summary = `${path.basename(out)}: ${clock(dur)}, ${v.width}x${v.height}, ${mb} MB` + (problems.length ? '; ' + problems.join('; ') : '; streams, length, black and silence checks passed');
  console.log(summary);
  gate(ROOT, 'render', problems.length === 0, summary, { file: out });
  if (problems.length) process.exitCode = 1;
}
process.exit(process.exitCode || 0); // leftover browser handles can otherwise keep node alive
