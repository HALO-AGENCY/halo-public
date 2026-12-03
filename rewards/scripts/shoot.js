const { chromium } = require(process.env.PWC);
const dir = process.argv[2];
(async () => {
  const b = await chromium.launch({ channel: 'chrome', headless: true });
  const url = 'file://' + dir + '/rewards/index.html';
  const shots = [
    { name: 'phone-390.png', w: 390, h: 844, full: true, dpr: 2 },
    { name: 'laptop-1280.png', w: 1280, h: 800, full: true, dpr: 1 },
    { name: 'og.png', w: 1200, h: 630, full: false, dpr: 1, og: true },
  ];
  for (const s of shots) {
    const p = await b.newPage({ viewport: { width: s.w, height: s.h }, deviceScaleFactor: s.dpr });
    await p.goto(url, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    if (s.og) await p.addStyleTag({ content: '.draft,.section,.timeline,footer{display:none!important} main{padding:0 60px!important} .hero{min-height:630px!important;padding:0!important}' });
    await p.waitForTimeout(1500);
    const o = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
      wide: [...document.querySelectorAll('body *')].filter(e => { const r = e.getBoundingClientRect(); return r.right > document.documentElement.clientWidth + 1 && r.width > 0; }).map(e => e.className || e.tagName).slice(0,5) }));
    console.log(s.name, JSON.stringify(o));
    await p.screenshot({ path: dir + '/out/' + s.name, fullPage: s.full });
    await p.close();
  }
  await b.close();
})();
