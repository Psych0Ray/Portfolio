/* Measures how wide every picture on the project pages is actually drawn, at a phone, the
   phone layout's widest, a small laptop, a laptop and a desktop, and writes the result to
   tools/img_sizes.json. build_work.py reads it to give each large picture a srcset of sharp,
   pre-shrunk copies and a sizes hint, because a browser shrinking a 2,500px diagram into a
   1,000px column on the fly smears its small text.

   Run it after adding or moving pictures, with the site served locally:
     py tools/serve.py 8093
     NODE_PATH=<npx cache>/node_modules node tools/measure_imgs.js http://localhost:8093
   then rebuild the pages (py tools/build_work.py). */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const base = process.argv[2] || 'http://localhost:8093';
const work = path.join(__dirname, '..', 'work');
const pages = fs.readdirSync(work).filter(f => f.endsWith('.html')).map(f => f.slice(0, -5));
const widths = [390, 900, 1024, 1440, 1920];

(async () => {
  const browser = await chromium.launch();
  const out = {};
  for (const vw of widths) {
    const p = await browser.newPage({ viewport: { width: vw, height: 900 } });
    for (const pg of pages) {
      await p.goto(`${base}/work/${pg}.html`, { waitUntil: 'load' });
      await p.waitForTimeout(800);
      const rows = await p.evaluate(() => [...document.querySelectorAll('.deck img')].map(i =>
        // the laid-out width; transforms (the scaled product stages) are ignored, which only
        // makes the estimate larger, never smaller
        [i.getAttribute('src'), i.offsetWidth]));
      for (const [src, w] of rows) {
        if (!src) continue;
        out[src] = out[src] || {};
        out[src][vw] = Math.max(out[src][vw] || 0, w);
      }
    }
    await p.close();
  }
  await browser.close();
  const sorted = Object.fromEntries(Object.keys(out).sort().map(k => [k, out[k]]));
  fs.writeFileSync(path.join(__dirname, 'img_sizes.json'), JSON.stringify(sorted, null, 1) + '\n');
  console.log('measured', Object.keys(sorted).length, 'pictures on', pages.length, 'pages');
})();
