// node render.js <page.html[?paint=1]> <outdir> stills "1.5,5,8.5"  |  node render.js <page> <outdir> anim <fps> [from] [to]
// Serves the repo over http (ES modules + fetch of timeline.json / captions.local.json), renders in headless Chromium/WebGL.
// Frames are named by index at the given fps, so several processes can render disjoint ranges in parallel.
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const [page, out, mode = 'stills', a = '1', from, to] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const root = path.resolve(__dirname, '../../..');
const types = { '.html': 'text/html', '.js': 'text/javascript', '.ttf': 'font/ttf', '.json': 'application/json', '.css': 'text/css' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0]));
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); } }); });
srv.listen(0, async () => {
  const port = srv.address().port;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 720, height: 1280 } });
  p.on('console', m => m.type() === 'error' && console.log('page:', m.text())); p.on('pageerror', e => { console.log('pageerror:', e.message); process.exit(1); });
  await p.goto(`http://127.0.0.1:${port}/tools/style_frames/blackbook/${page}`);
  await p.waitForFunction(() => window.ready === true, null, { timeout: 300000 }); await p.evaluate(() => document.fonts.ready);
  const shot = async (t, f) => { await p.evaluate(t => renderAt(t), t); await p.screenshot({ path: path.join(out, f) }); };
  const t0 = Date.now();
  if (mode === 'stills') { for (const t of a.split(',').map(Number)) await shot(t, `t${t}.png`); }
  else { const fps = +a || 12, total = await p.evaluate(() => TOTAL), n0 = Math.round((+from || 0) * fps), n1 = Math.min(Math.round(total * fps), to ? Math.round(+to * fps) : 1e9);
    for (let i = n0; i < n1; i++) { await shot(i / fps, `f${String(i).padStart(4, '0')}.png`); if (i % 24 === 0) console.log('frame', i, ((Date.now() - t0) / 1000).toFixed(0) + 's'); } }
  await b.close(); srv.close();
});
