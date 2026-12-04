#!/usr/bin/env node
/*  doc_capture.js  -  "a human is researching this" footage from REAL sources.

    Renders frame-by-frame (sharp + smooth): optional search-box typing, a visible mouse cursor that
    travels to the passage, clicks, and drags a highlighter across it, then holds.
    Works on web pages AND on PDF pages (rendered from the real PDF with poppler).
    Writes <out>.json with the highlight boxes in output pixels (for AE annotations).

    Web page:
      node tools/doc_capture.js --url <URL> --find "text one||text two" [--within "table.wikitable"]
           [--scope text|row|cell|block] [--search "query typed first"] [--size 960x1080] [--zoom 1.5]
           [--hold 1.5] [--out clip.mp4] [--start-top]
    PDF page:
      node tools/doc_capture.js --pdf report.pdf --page 3 --find "331 (61%) winners" --out adr.mp4
    --find with "||" = several highlights in order (cursor moves between them).
    --search types the query into Wikipedia's search page first (human-research intro).
*/
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

function arg(name, def) {
  const i = process.argv.indexOf('--' + name);
  if (i === -1) return def;
  const v = process.argv[i + 1];
  return v === undefined || v.startsWith('--') ? true : v;
}
const ease = (t) => { t = Math.min(1, Math.max(0, t)); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
const HL = '#FFC83D';
const CURSOR_SVG = `<svg xmlns="http://www.w3.org/2000/svg" width="28" height="40" viewBox="0 0 28 40"><path d="M2 2 L2 32 L10 25 L15 37 L20 35 L15 23 L25 23 Z" fill="#fff" stroke="#000" stroke-width="2" stroke-linejoin="round"/></svg>`;

(async () => {
  const url = arg('url'), pdf = arg('pdf');
  if (!url && !pdf) { console.error('need --url or --pdf'); process.exit(1); }
  const finds = String(arg('find', '') || '').split('||').map(s => s.trim()).filter(Boolean);
  const within = arg('within', 'body');
  const scope = arg('scope', 'text');
  const search = arg('search', '');
  const [OW, OH] = String(arg('size', '1080x1920')).split('x').map(Number);
  const zoom = parseFloat(arg('zoom', '1.5'));
  const hold = parseFloat(arg('hold', '1.5'));
  const out = path.resolve(arg('out', 'capture.mp4'));
  const fps = 30;
  const vp = { width: Math.round(OW / zoom), height: Math.round(OH / zoom) };
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'cap-'));

  const browser = await chromium.launch();
  // honest UA: sites (e.g. Wikipedia) ask automated clients to identify themselves; keep captures few
  const ctx = await browser.newContext({ viewport: vp, deviceScaleFactor: zoom, bypassCSP: true,  // some govt sites (ECI) block injected cursor styles
    userAgent: 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36 story-studio-capture/1.0 (occasional research-footage tool)' });
  const page = await ctx.newPage();
  let n = 0;
  const shot = async () => page.screenshot({ path: path.join(tmp, 'f' + String(n++).padStart(5, '0') + '.png') });
  const cursorJS = (svg) => {
    if (document.getElementById('__cur')) return;
    const c = document.createElement('div');
    c.id = '__cur';
    c.innerHTML = svg;
    c.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;filter:drop-shadow(0 2px 3px rgba(0,0,0,.5));transform-origin:2px 2px';
    document.documentElement.appendChild(c);
    const r = document.createElement('div');
    r.id = '__ripple';
    r.style.cssText = 'position:fixed;z-index:2147483646;width:40px;height:40px;margin:-20px 0 0 -20px;border-radius:50%;border:3px solid ' + '#FFC83D' + ';opacity:0;pointer-events:none';
    document.documentElement.appendChild(r);
  };
  const setCursor = (x, y, click) => page.evaluate(([x, y, click]) => {
    const c = document.getElementById('__cur'); if (!c) return;
    c.style.transform = `translate(${x}px,${y}px) scale(${click > 0 ? 0.85 : 1})`;
    const r = document.getElementById('__ripple');
    r.style.left = x + 'px'; r.style.top = y + 'px';
    r.style.opacity = click > 0 ? String(1 - click) : '0';
    r.style.transform = `scale(${1 + click * 1.5})`;
  }, [x, y, click]);

  // ---------- optional search-typing intro (Wikipedia) ----------
  let cur = { x: vp.width * 0.75, y: vp.height * 0.8 };
  if (search) {
    // real search engine (no login, simple HTML): type -> real results -> click first result -> source
    await page.goto(arg('search-url', 'https://html.duckduckgo.com/html/'), { waitUntil: 'networkidle', timeout: 60000 }).catch(() => {});
    await page.waitForTimeout(500);
    await page.evaluate(() => {
      const small = (e) => !e.querySelector('table, p, h2, h3, input[name="search"]') && (e.innerText || '').length < 1500;
      document.querySelectorAll('[class*="banner" i],[id*="banner" i],[class*="cookie" i],[class*="consent" i],[class*="donat" i],[role="dialog"],[aria-modal="true"]').forEach(e => { if (small(e)) e.remove(); });
    });
    await page.evaluate(cursorJS, CURSOR_SVG);
    const box = await page.evaluate(() => {
      const all = [...document.querySelectorAll('#searchInput, #searchText input, input[name="search"], input[type="search"], input[name="q"]')];
      const i = all.find(e => { const r = e.getBoundingClientRect(); return r.width > 50 && r.height > 10 && getComputedStyle(e).visibility !== 'hidden'; });
      if (!i) return null; i.id = '__q'; i.value = ''; i.focus(); const r = i.getBoundingClientRect();
      return { x: r.left + 30, y: r.top + r.height / 2 };
    });
    if (!box) console.warn('search box not found');
    if (box) {
      for (let f = 0; f < 18; f++) { const t = ease(f / 17); await setCursor(cur.x + (box.x - cur.x) * t, cur.y + (box.y - cur.y) * t, 0); await shot(); }
      for (let f = 0; f < 6; f++) { await setCursor(box.x, box.y, f / 6); await shot(); }
      for (let k = 1; k <= search.length; k++) {
        await page.evaluate((v) => { document.getElementById('__q').value = v; }, search.slice(0, k));
        await setCursor(box.x, box.y + 30, 0); await shot();
        if (k % 3 === 0) await shot();
      }
      for (let f = 0; f < 8; f++) await shot();
      cur = { x: box.x, y: box.y + 30 };
      // submit -> real results page -> cursor goes to the first result -> click
      await Promise.all([page.waitForLoadState('domcontentloaded').catch(() => {}), page.evaluate(() => { const i = document.getElementById('__q'); if (i && i.form) i.form.submit(); })]);
      await page.waitForTimeout(1500);
      await page.evaluate(cursorJS, CURSOR_SVG);
      const res = await page.evaluate(() => { const a = document.querySelector('a.result__a, h2 a, #links a'); if (!a) return null; const r = a.getBoundingClientRect(); return { x: r.left + Math.min(60, r.width / 3), y: r.top + r.height / 2 }; });
      if (res) {
        for (let f = 0; f < 10; f++) { await setCursor(cur.x, cur.y, 0); await shot(); }
        for (let f = 0; f < 20; f++) { const t = ease(f / 19); await setCursor(cur.x + (res.x - cur.x) * t, cur.y + (res.y - cur.y) * t, 0); await shot(); }
        for (let f = 0; f < 6; f++) { await setCursor(res.x, res.y, f / 6); await shot(); }
        cur = res;
      }
    }
  }

  // ---------- load the source ----------
  if (pdf) {
    const pg = parseInt(arg('page', '1'), 10);
    const pre = path.join(tmp, 'pdfpage');
    execFileSync('pdftoppm', ['-f', String(pg), '-l', String(pg), '-r', '200', '-png', '-singlefile', path.resolve(pdf), pre]);
    const bboxHtml = execFileSync('pdftotext', ['-f', String(pg), '-l', String(pg), '-bbox', path.resolve(pdf), '-']).toString();
    const pw = parseFloat((bboxHtml.match(/<page width="([\d.]+)"/) || [])[1] || 595);
    const words = [...bboxHtml.matchAll(/<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)<\/word>/g)]
      .map(m => ({ x0: +m[1], y0: +m[2], x1: +m[3], y1: +m[4], w: m[5].replace(/&amp;/g, '&') }));
    const boxes = [];
    for (const f of finds) {
      const want = f.split(/\s+/);
      for (let i = 0; i < words.length; i++) {
        let ok = true;
        for (let j = 0; j < want.length; j++) if (!words[i + j] || words[i + j].w !== want[j]) { ok = false; break; }
        if (ok) {
          const seg = words.slice(i, i + want.length);
          // group by line (a phrase may wrap): keep the first line's words for one clean bar
          const line0 = seg.filter(w => Math.abs(w.y0 - seg[0].y0) < 3);
          boxes.push({ x0: Math.min(...line0.map(w => w.x0)), y0: Math.min(...line0.map(w => w.y0)), x1: Math.max(...line0.map(w => w.x1)), y1: Math.max(...line0.map(w => w.y1)) });
          break;
        }
      }
    }
    if (boxes.length < finds.length) console.warn('some text not found in PDF page');
    const img = fs.readFileSync(pre + '.png').toString('base64');
    const W = vp.width * parseFloat(arg('pdf-scale', '0.94'));
    const k = W / pw;
    const hl = boxes.map((b, i) => `<div class="__hlbox" data-i="${i}" style="position:absolute;left:${b.x0 * k - 3}px;top:${b.y0 * k - 2}px;width:${(b.x1 - b.x0) * k + 6}px;height:${(b.y1 - b.y0) * k + 4}px"></div>`).join('');
    await page.setContent(`<html><body style="margin:0;background:#2B2F36"><div style="position:relative;width:${W}px;margin:40px auto 400px;box-shadow:0 10px 40px rgba(0,0,0,.6)"><img src="data:image/png;base64,${img}" style="width:100%;display:block">${hl}</div></body></html>`);
  } else {
    await page.goto(url, { waitUntil: 'networkidle', timeout: 60000 }).catch(() => {});
    await page.evaluate(() => document.querySelectorAll('img[loading="lazy"]').forEach(i => { i.loading = 'eager'; }));
    await page.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); } window.scrollTo(0, 0); });
    await page.waitForLoadState('networkidle').catch(() => {});
    await page.waitForTimeout(800);
    await page.evaluate(() => {
      // only remove SMALL overlays (banners, pop-ups, sticky bars) - never containers of article content
      const small = (e) => !e.querySelector('table, p, h2, h3') && (e.innerText || '').length < 1500 && !e.closest('table');
      document.querySelectorAll('[class*="banner" i],[id*="banner" i],[class*="cookie" i],[class*="consent" i],#siteNotice,.frb,[role="dialog"],[aria-modal="true"]').forEach(e => { if (small(e)) e.remove(); });
      document.querySelectorAll('body *').forEach(e => { const p = getComputedStyle(e).position; if ((p === 'fixed' || p === 'sticky') && small(e)) e.remove(); });
    });
    const found = await page.evaluate(([finds, within, scope]) => {
      const root = document.querySelector(within) ? document.querySelectorAll(within) : [document.body];
      let i = 0, res = 0;
      for (const needle of finds) {
        let done = false;
        for (const r of root) {
          const tw = document.createTreeWalker(r, NodeFilter.SHOW_TEXT);
          let node;
          while ((node = tw.nextNode())) {
            const at = node.textContent.indexOf(needle);
            if (at < 0) continue;
            let el;
            if (scope === 'text') {
              const rg = document.createRange(); rg.setStart(node, at); rg.setEnd(node, at + needle.length);
              el = document.createElement('span'); rg.surroundContents(el);
            } else {
              const sel = scope === 'row' ? 'tr' : scope === 'cell' ? 'td,th' : 'p,li,tr,blockquote,div';
              el = node.parentElement.closest(sel) || node.parentElement;
            }
            if (!el || el.getBoundingClientRect().width === 0) continue;
            el.setAttribute('data-hl', String(i));
            const d = document.createElement('div');
            d.className = '__hlbox'; d.dataset.i = String(i);
            d.style.position = 'absolute';
            document.documentElement.appendChild(d);
            done = true; res++; break;
          }
          if (done) break;
        }
        i++;
      }
      return res;
    }, [finds, within, scope]);
    if (found < finds.length) console.warn(`found ${found}/${finds.length} passages`);
  }
  await page.addStyleTag({ content: `::-webkit-scrollbar{display:none} html{scroll-behavior:auto!important}
    .mwe-popups,.mwe-popups-container,.vector-popup,.cdx-popover{display:none!important}  /* Wikipedia hover previews: never cover the evidence */
    #siteNotice,#centralNotice,.cn-fundraising,.frb,[class*="frb-"],[id^="frb"],.banner-container,.cdx-dialog-backdrop{display:none!important}  /* fundraising banners/modals */
    .__hlbox{background:linear-gradient(90deg,${HL},${HL}) no-repeat;background-size:0% 100%;mix-blend-mode:multiply;border-radius:4px;pointer-events:none;z-index:2147483640}` });
  await page.evaluate(cursorJS, CURSOR_SVG);
  const sync = () => page.evaluate(() => {
    document.querySelectorAll('.__hlbox').forEach(d => {
      const t = document.querySelector('[data-hl="' + d.dataset.i + '"]'); if (!t) return;
      const r = t.getBoundingClientRect();
      d.style.left = (r.left + scrollX - 3) + 'px'; d.style.top = (r.top + scrollY - 2) + 'px';
      d.style.width = (r.width + 6) + 'px'; d.style.height = (r.height + 4) + 'px';
    });
  });
  if (!pdf) await sync();

  // ---------- scroll, move, highlight ----------
  const boxes = await page.evaluate(() => [...document.querySelectorAll('.__hlbox')].sort((a, b) => a.dataset.i - b.dataset.i)
    .map(d => { const r = d.getBoundingClientRect(); return { x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height }; }));
  const first = boxes[0] || { x: vp.width / 2, y: 0, w: 0, h: 0 };
  const target = Math.max(0, first.y - vp.height * 0.42);
  const startY = arg('start-top') ? 0 : Math.max(0, target - vp.height * 0.7);
  const targetX = Math.max(0, first.x + first.w / 2 - vp.width / 2);
  const sc = async (y, t) => { await page.evaluate(([y, x]) => window.scrollTo(x, y), [y, targetX * (t === undefined ? 1 : t)]); if (!pdf) await sync(); };
  await sc(startY, 0);
  for (let f = 0; f < 8; f++) { await setCursor(cur.x, cur.y, 0); await shot(); }
  const scrollF = 40;
  for (let f = 0; f <= scrollF; f++) {
    const t = ease(f / scrollF), y = startY + (target - startY) * t;
    await sc(y, t);
    const tx = first.x - targetX * t - 4, ty = first.y - y + first.h * 0.6;
    await setCursor(cur.x + (tx - cur.x) * t, cur.y + (ty - cur.y) * t, 0);
    await shot();
  }
  const report = [];
  let cy = target;
  for (let b = 0; b < boxes.length; b++) {
    const B = boxes[b];
    let from = { x: B.x - targetX - 4, y: B.y - cy + B.h * 0.6 };
    if (b > 0) {
      const prev = boxes[b - 1];
      const need = Math.max(cy, Math.max(0, B.y - vp.height * 0.42));
      const pc = { x: prev.x - targetX + prev.w, y: prev.y - cy + prev.h * 0.6 };
      for (let f = 0; f <= 18; f++) {
        const t = ease(f / 18); const yy = cy + (need - cy) * t; await sc(yy);
        const tx = B.x - targetX - 4, ty = B.y - yy + B.h * 0.6;
        await setCursor(pc.x + (tx - pc.x) * t, pc.y + (ty - pc.y) * t, 0); await shot();
      }
      cy = need; from = { x: B.x - targetX - 4, y: B.y - cy + B.h * 0.6 };
    }
    for (let f = 0; f < 5; f++) { await setCursor(from.x, from.y, f / 5); await shot(); }
    const sweepF = Math.round(Math.min(40, Math.max(18, B.w / 14)));
    for (let f = 0; f <= sweepF; f++) {
      const t = ease(f / sweepF);
      await page.evaluate(([i, t]) => { const d = document.querySelectorAll('.__hlbox')[i]; if (d) d.style.backgroundSize = (t * 100).toFixed(1) + '% 100%'; }, [b, t]);
      await setCursor(from.x + B.w * t, from.y, 0); await shot();
    }
    report.push({ x: (B.x - targetX) * zoom, y: (B.y - cy) * zoom, w: B.w * zoom, h: B.h * zoom, at: +(n / fps).toFixed(2) });
    for (let f = 0; f < 8; f++) await shot();
  }
  for (let f = 0; f < Math.round(hold * fps); f++) await shot();
  await browser.close();
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(fps), '-i', path.join(tmp, 'f%05d.png'),
    '-vf', `scale=${OW}:${OH}:flags=lanczos`, '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', out]);
  fs.rmSync(tmp, { recursive: true, force: true });
  const meta = { source: url || ('PDF: ' + path.basename(pdf) + ' p.' + arg('page', '1')), size: [OW, OH], duration: +(n / fps).toFixed(2), highlights: report };
  fs.writeFileSync(out.replace(/\.mp4$/, '.json'), JSON.stringify(meta, null, 1));
  console.log('saved', out, `${meta.duration}s`, `${report.length} highlight(s)`);
})();
