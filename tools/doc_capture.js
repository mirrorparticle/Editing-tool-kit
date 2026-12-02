#!/usr/bin/env node
/*  doc_capture.js - record a real web page as "evidence" footage.
    Opens a URL in a clean browser, scrolls to a passage, highlights it (yellow marker sweep),
    holds, and saves an MP4 you can drop into Premiere / an AE "11 Document Highlight" template.

    Usage:
      node tools/doc_capture.js --url <URL> --find "exact text to highlight" \
           [--out out.mp4] [--format 9x16|16x9] [--zoom 1.6] [--hold 3] [--dark]

    Needs: Playwright with Chromium (pre-installed in the cloud box), ffmpeg.
    Rights: recording a public web page to cite it is normal practice; still credit the source
    on screen (the Document Highlight template has a Source line).
*/
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');

function arg(name, def) {
  const i = process.argv.indexOf('--' + name);
  if (i === -1) return def;
  const v = process.argv[i + 1];
  return v === undefined || v.startsWith('--') ? true : v;
}

(async () => {
  const url = arg('url');
  if (!url) { console.error('need --url'); process.exit(1); }
  const find = arg('find', '');
  const fmt = arg('format', '9x16');
  const zoom = parseFloat(arg('zoom', fmt === '9x16' ? '1.7' : '1.3'));
  const hold = parseFloat(arg('hold', '3'));
  const out = path.resolve(arg('out', 'capture.mp4'));
  const OUT = fmt === '9x16' ? { width: 1080, height: 1920 } : { width: 1920, height: 1080 };
  // zoom = how much bigger the page looks: a smaller CSS viewport recorded at full output size
  const size = { width: Math.round(OUT.width / zoom), height: Math.round(OUT.height / zoom) };
  const tmp = fs.mkdtempSync(path.join(require('os').tmpdir(), 'cap-'));

  const fps = 30;
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: size, deviceScaleFactor: zoom, colorScheme: arg('dark') ? 'dark' : 'light' });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: 'networkidle', timeout: 60000 }).catch(() => {});
  await page.addStyleTag({ content: `::-webkit-scrollbar{display:none} html{scroll-behavior:auto!important}` });
  // remove pop-ups, donation/cookie banners and anything pinned over the page
  const declutter = () => page.evaluate(() => {
    document.querySelectorAll('[class*="banner" i],[id*="banner" i],[class*="cookie" i],[class*="consent" i],#siteNotice,.frb,[role="dialog"],[aria-modal="true"]').forEach(e => e.remove());
    document.querySelectorAll('body *').forEach(e => { const p = getComputedStyle(e).position; if (p === 'fixed' || p === 'sticky') e.remove(); });
  });
  await page.waitForTimeout(1500);
  await declutter();

  // find + wrap the passage
  let target = 0;
  if (find) {
    target = await page.evaluate((needle) => {
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      let node;
      while ((node = walker.nextNode())) {
        const i = node.textContent.indexOf(needle);
        if (i >= 0) {
          const r = document.createRange();
          r.setStart(node, i); r.setEnd(node, i + needle.length);
          const mark = document.createElement('mark');
          mark.id = '__cap';
          mark.style.cssText = 'background:linear-gradient(90deg,#FFC83D,#FFC83D) no-repeat;background-size:0% 100%;color:inherit;padding:0 2px;border-radius:3px';
          r.surroundContents(mark);
          return Math.max(0, mark.getBoundingClientRect().top + window.scrollY - window.innerHeight * 0.45);
        }
      }
      return -1;
    }, find);
    if (target < 0) { console.warn('text not found on page:', find); target = 0; }
  }
  const startY = Math.max(0, target - size.height * 0.8);
  const ease = (t) => 1 - Math.pow(1 - Math.min(1, Math.max(0, t)), 3);
  const scrollF = Math.round(1.4 * fps), markF = find ? Math.round(1.0 * fps) : 0, holdF = Math.round(hold * fps);
  const total = Math.round(0.4 * fps) + scrollF + markF + holdF;
  let n = 0;
  for (let f = 0; f < total; f++) {
    const t0 = Math.round(0.4 * fps);
    const y = f < t0 ? startY : startY + (target - startY) * ease((f - t0) / scrollF);
    const m = f < t0 + scrollF ? 0 : ease((f - t0 - scrollF) / Math.max(1, markF));
    await page.evaluate(([yy, mm]) => {
      window.scrollTo(0, yy);
      const k = document.getElementById('__cap');
      if (k) k.style.backgroundSize = (mm * 100).toFixed(1) + '% 100%';
    }, [y, m]);
    await page.screenshot({ path: path.join(tmp, 'f' + String(n++).padStart(5, '0') + '.png') });
  }
  await browser.close();
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(fps), '-i', path.join(tmp, 'f%05d.png'),
    '-vf', `scale=${OUT.width}:${OUT.height}:flags=lanczos`, '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', out]);
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log('saved', out, `(${(total / fps).toFixed(1)} s)`);
})();
