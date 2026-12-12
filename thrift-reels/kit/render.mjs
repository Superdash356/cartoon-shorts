#!/usr/bin/env node
// render.mjs — frame-accurate renderer for reel-kit templates.
//
//   node render.mjs --template sequence.html --data result.json --frame phone --bg transparent --fps 30 --out out/screens.mov
//   node render.mjs --template result.html --data result.json --png --t 2.5 --out out/result.png
//   node render.mjs --serve            (browse templates at http://127.0.0.1:4173/)
//
// Output format follows the --out extension:
//   .mov  ProRes 4444 with alpha (yuva444p10le)    — best for Premiere / Final Cut / Resolve / CapCut desktop
//   .webm VP9 with alpha (yuva420p)                — smaller, good for web / After Effects via plugin
//   .mp4  H.264 yuv420p, opaque                    — transparent pixels become black; use --bg default/ink/#hex
//   .png  single frame (same as --png)

import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import { spawn } from 'node:child_process';
import os from 'node:os';
import { fileURLToPath, pathToFileURL } from 'node:url';

const KIT = path.dirname(fileURLToPath(import.meta.url));
const TEMPLATES = path.join(KIT, 'templates');

const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.ttf': 'font/ttf', '.woff2': 'font/woff2',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.txt': 'text/plain',
};

/** Static server rooted at the kit folder, bound to localhost only. */
export const startServer = (port = 0) =>
  new Promise((resolve, reject) => {
    const server = http.createServer((req, res) => {
      const url = new URL(req.url, 'http://x');
      let file = path.normalize(path.join(KIT, decodeURIComponent(url.pathname)));
      if (!file.startsWith(KIT) || file.includes(`${path.sep}node_modules${path.sep}`)) {
        res.writeHead(403).end();
        return;
      }
      if (fs.existsSync(file) && fs.statSync(file).isDirectory()) {
        const entries = fs.readdirSync(file).filter(f => !f.startsWith('.'));
        res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' });
        res.end(`<pre>${entries.map(f => `<a href="${path.posix.join(url.pathname, f)}">${f}</a>`).join('\n')}</pre>`);
        return;
      }
      fs.readFile(file, (err, buf) => {
        if (err) return res.writeHead(404).end('not found');
        res.writeHead(200, { 'content-type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream', 'cache-control': 'no-store' });
        res.end(buf);
      });
    });
    server.on('error', reject);
    server.listen(port, '127.0.0.1', () => resolve({ server, origin: `http://127.0.0.1:${server.address().port}` }));
  });

/** Reads a result JSON and inlines its media as data: URLs so templates work from any folder. */
export const loadDataInline = dataPath => {
  const abs = path.resolve(dataPath);
  const dir = path.dirname(abs);
  const data = JSON.parse(fs.readFileSync(abs, 'utf8'));
  const inline = v => {
    if (typeof v !== 'string' || !v || /^(data:|https?:)/.test(v)) return v;
    const f = path.resolve(dir, v);
    if (!fs.existsSync(f)) {
      console.warn(`render: media not found: ${v}`);
      return v;
    }
    const mime = MIME[path.extname(f).toLowerCase()] || 'application/octet-stream';
    return `data:${mime};base64,${fs.readFileSync(f).toString('base64')}`;
  };
  const cache = new Map();
  const once = v => (cache.has(v) ? cache.get(v) : (cache.set(v, inline(v)), cache.get(v)));
  data.photo = once(data.photo || data.item?.imageUri);
  data.studio_photo = once(data.studio_photo);
  if (data.item) data.item.imageUri = once(data.item.imageUri);
  if (Array.isArray(data.photos)) data.photos = data.photos.map(once);
  return data;
};

/** Opens a template in headless Chromium and returns { page, duration, meta, close }. */
export const openTemplate = async ({ template, data, frame = 'full', bg = 'default', motion = 'reel', taps = true, origin, browser }) => {
  const { chromium } = await import('playwright');
  const ownBrowser = !browser;
  browser ??= await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined, args: ['--font-render-hinting=none', '--disable-lcd-text', '--force-color-profile=srgb'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('console', m => {
    if (m.type() === 'error' || m.type() === 'warning') console.warn(`  [page] ${m.text()}`);
  });
  page.on('pageerror', e => console.error(`  [page error] ${e.message}`));
  await page.addInitScript(d => {
    window.__DATA__ = d;
  }, data);
  const name = template.endsWith('.html') ? path.basename(template) : `${template}.html`;
  const q = new URLSearchParams({ frame, bg, motion, taps: taps ? '1' : '0' });
  await page.goto(`${origin}/templates/${name}?${q}`);
  const meta = await page.evaluate(async () => {
    const m = await window.__ready;
    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
    return m;
  });
  const duration = await page.evaluate(() => window.__duration);
  return {
    page,
    duration,
    meta,
    async frameAt(t, transparent) {
      await page.evaluate(tt => window.seek(tt), t);
      return page.screenshot({ type: 'png', omitBackground: transparent, animations: 'disabled', caret: 'hide' });
    },
    async close() {
      await page.close();
      if (ownBrowser) await browser.close();
    },
  };
};

const ffmpegArgs = (out, fps) => {
  const ext = path.extname(out).toLowerCase();
  const input = ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-'];
  if (ext === '.mov') return [...input, '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-alpha_bits', '16', '-vendor', 'apl0', '-r', String(fps), out];
  if (ext === '.webm') return [...input, '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '18', '-row-mt', '1', '-auto-alt-ref', '0', '-r', String(fps), out];
  if (ext === '.mp4') return [...input, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '15', '-preset', 'medium', '-movflags', '+faststart', '-r', String(fps), out];
  throw new Error(`unsupported output extension ${ext} (use .mov, .webm, .mp4 or .png)`);
};

// ---------------------------------------------------------------------------
// CLI
// ---------------------------------------------------------------------------
const parse = argv => {
  const a = { template: 'sequence.html', frame: 'full', bg: 'default', fps: 30, motion: 'reel', taps: true };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    const v = () => argv[++i];
    if (k === '--template') a.template = v();
    else if (k === '--data') a.data = v();
    else if (k === '--frame') a.frame = v();
    else if (k === '--bg') a.bg = v();
    else if (k === '--fps') a.fps = Number(v());
    else if (k === '--out') a.out = v();
    else if (k === '--png') a.png = true;
    else if (k === '--t') a.t = Number(v());
    else if (k === '--start') a.start = Number(v());
    else if (k === '--duration') a.duration = Number(v());
    else if (k === '--motion') a.motion = v();
    else if (k === '--no-taps') a.taps = false;
    else if (k === '--workers') a.workers = Number(v());
    else if (k === '--serve') a.serve = true;
    else if (k === '--port') a.port = Number(v());
    else if (k === '-h' || k === '--help') a.help = true;
    else throw new Error(`unknown argument ${k}`);
  }
  return a;
};

const HELP = `node render.mjs --template <name>.html --data result.json --out out/file.(mov|webm|mp4|png)
  --frame full|phone|card     framing (default full)
  --bg default|transparent|ink|#rrggbb
  --fps 30                    frames per second
  --png [--t 2.5]             export a single frame at t seconds
  --start S --duration D      render a sub-range of the timeline
  --motion reel|app           reel = count-up/typing/reveals; app = exactly what the app animates
  --no-taps                   hide the touch indicator
  --workers N                 parallel browser pages (default: half the CPU cores, max 6)
  --serve [--port 4173]       serve the kit for browser preview`;

const main = async () => {
  const a = parse(process.argv.slice(2));
  if (a.help) return console.log(HELP);
  if (a.serve) {
    const { origin } = await startServer(a.port ?? 4173);
    console.log(`reel-kit preview server: ${origin}/templates/`);
    console.log(`try: ${origin}/templates/sequence.html?data=../examples/example.json&frame=phone&play=1`);
    return;
  }
  if (!a.data || !a.out) {
    console.log(HELP);
    process.exit(1);
  }
  const out = path.resolve(a.out);
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const png = a.png || path.extname(out).toLowerCase() === '.png';
  const transparent = a.bg === 'transparent';
  if (transparent && path.extname(out).toLowerCase() === '.mp4') console.warn('render: .mp4 has no alpha channel; transparent areas will be black. Use .mov or .webm for alpha.');

  const { server, origin } = await startServer();
  const { chromium } = await import('playwright');
  // One browser per worker: pages in a shared browser serialize on its compositor (~1.3x vs ~3.3x for 4 workers).
  const browsers = [];
  const launch = async () => {
    const br = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined, args: ['--font-render-hinting=none', '--disable-lcd-text', '--force-color-profile=srgb'] });
    browsers.push(br);
    return br;
  };
  const data = loadDataInline(a.data);
  const open = async () => openTemplate({ template: a.template, data, frame: a.frame, bg: a.bg, motion: a.motion, taps: a.taps, origin, browser: await launch() });
  try {
    const tpl = await open();
    if (tpl.meta?.warnings?.length) console.warn(`render: template warnings: ${tpl.meta.warnings.join(' | ')}`);
    if (png) {
      fs.writeFileSync(out, await tpl.frameAt(a.t ?? 0, transparent));
      console.log(`✓ ${path.relative(process.cwd(), out)}`);
      return;
    }
    const start = a.start ?? 0;
    const dur = Math.min(a.duration ?? tpl.duration - start, tpl.duration - start);
    const frames = Math.max(1, Math.round(dur * a.fps));
    const nWorkers = Math.max(1, Math.min(a.workers || Math.min(6, Math.floor(os.cpus().length / 2)), frames));
    const pages = [tpl, ...(await Promise.all(Array.from({ length: nWorkers - 1 }, open)))];

    const ff = spawn('ffmpeg', ffmpegArgs(out, a.fps), { stdio: ['pipe', 'inherit', 'inherit'] });
    const done = new Promise((res, rej) => ff.on('close', c => (c === 0 ? res() : rej(new Error(`ffmpeg exited with ${c}`)))));
    const t0 = Date.now();
    // Frames are pure functions of t, so pages render out of order; a writer flushes them in order.
    const ready = new Map();
    let next = 0, written = 0, wake = null;
    const flush = async () => {
      while (ready.has(written)) {
        const buf = ready.get(written);
        ready.delete(written);
        if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
        written++;
        if (written % a.fps === 0 || written === frames) process.stdout.write(`\r  frame ${written}/${frames}`);
      }
    };
    let flushing = Promise.resolve();
    await Promise.all(
      pages.map(async pg => {
        while (next < frames) {
          const i = next++;
          while (i - written > 4 * nWorkers) await new Promise(r => (wake = r)); // bound memory
          ready.set(i, await pg.frameAt(start + i / a.fps, transparent));
          flushing = flushing.then(flush).then(() => wake && wake());
        }
      }),
    );
    await flushing;
    ff.stdin.end();
    await done;
    console.log(`\n✓ ${path.relative(process.cwd(), out)}  ${frames} frames, ${dur.toFixed(2)}s @ ${a.fps}fps, ${nWorkers} workers, ${((Date.now() - t0) / 1000).toFixed(1)}s`);
  } finally {
    await Promise.all(browsers.map(br => br.close()));
    server.close();
  }
};

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().catch(e => {
    console.error(`render: ${e.message}`);
    process.exit(1);
  });
}
