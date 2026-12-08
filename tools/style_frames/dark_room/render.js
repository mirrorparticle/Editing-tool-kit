// node render.js <outdir> stills "1.5,5,8.5"   |   node render.js <outdir> anim [fps=24] [from] [to]
// Serves this folder over http (ES modules don't load from file://), renders with WebGL in headless Chromium.
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const PAGE = process.env.PAGE || 'tools/style_frames/dark_room/room.html';
const [out, mode = 'stills', a = '1.5,5,8.5', from, to] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const root = path.resolve(__dirname, '../../..');           // repo root, so ../../../assets/fonts resolves
const types = { '.html': 'text/html', '.js': 'text/javascript', '.ttf': 'font/ttf' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0]));
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); } }); });
srv.listen(0, async () => {
  const port = srv.address().port;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 720, height: 1280 } });
  p.on('console', m => m.type() === 'error' && console.log('page:', m.text())); p.on('pageerror', e => console.log('pageerror:', e.message));
  await p.goto(`http://127.0.0.1:${port}/${PAGE}`);
  await p.waitForFunction(() => window.ready === true, null, { timeout: 120000 }); await p.evaluate(() => document.fonts.ready);
  const shot = async (t, f) => { await p.evaluate(t => renderAt(t), t); await p.screenshot({ path: path.join(out, f) }); };
  if (mode === 'stills') { for (const t of a.split(',').map(Number)) await shot(t, `t${t}.png`); }
  else { const fps = +a || 24, total = await p.evaluate(() => TOTAL), n0 = Math.round((+from || 0) * fps), n1 = Math.round((to ? +to : total) * fps);
    for (let i = n0; i < n1; i++) { await shot(i / fps, `f${String(i).padStart(4, '0')}.png`); if (i % 24 === 0) console.log('frame', i); } }
  await b.close(); srv.close();
});
