// node render.js <outdir> stills            -> wide.png close.png cliff.png
// node render.js <outdir> anim              -> frames for the 9-s test (12 fps stop-motion, held to 24 fps by ffmpeg)
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const [out, mode = 'stills', scale = '1'] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: +scale });
  await p.goto('file://' + path.join(__dirname, 'stage.html'));
  await p.evaluate(() => document.fonts.ready);
  const shot = async (s, t, f) => { await p.evaluate(([s, t]) => render(s, t), [s, t]); await p.screenshot({ path: path.join(out, f) }); };
  if (mode === 'stills') {
    await shot('wide', 3.0, 'A_wide.png'); await shot('close', 1.5, 'B_close.png'); await shot('cliff', 1.0, 'C_cliff.png');
  } else {
    // shot list: wide 0-4.6 s, close 4.6-7 s, cliffhanger 7-9.5 s; 12 fps
    const shots = [['wide', 4.6], ['close', 2.4], ['cliff', 2.5]]; let n = 0;
    for (const [s, d] of shots) for (let i = 0; i < Math.round(d * 12); i++) await shot(s, i / 12, `f${String(n++).padStart(4, '0')}.png`);
  }
  await b.close();
})();
