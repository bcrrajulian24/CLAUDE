// Renderiza las slides del carrusel (feed 1080x1350 y historias 1080x1920) a PNG
// y escribe rects.json con la posición de las tarjetas de video.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const ROOT = process.argv[2];           // carpeta con img/ y slides.json
const OUT = process.argv[3];
const data = JSON.parse(fs.readFileSync(path.join(ROOT, 'build/slides.json'), 'utf8'));
const IMG = 'file://' + path.join(ROOT, 'img') + '/';

const UL = `url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 10' preserveAspectRatio='none'><path d='M1 6.5 C 40 3.5, 120 3, 199 5.5' stroke='%23E0242B' stroke-width='2.6' fill='none' stroke-linecap='round'/></svg>")`;

function fmt(t) { return t.replace(/\[\[(.+?)\]\]/g, '<span class="u">$1</span>'); }

function css(story) {
  const fs_ = story ? 56 : 52;
  return `
  *{margin:0;padding:0;box-sizing:border-box}
  body{width:1080px;height:${story ? 1920 : 1350}px;overflow:hidden;font-family:'Inter Display','Inter';font-weight:500;color:#111;
    background:#FAFAFA radial-gradient(circle,#cfcfcf 1.5px,transparent 1.9px) 0 0/24px 24px;}
  .wrap{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;padding:${story ? 270 : 100}px 70px ${story ? 210 : 50}px}
  .txt{text-align:center;font-size:${fs_}px;line-height:1.2;letter-spacing:-0.035em}
  .txt p+p{margin-top:${story ? 34 : 28}px}
  .u{background:${UL} left bottom/100% 11px no-repeat;padding-bottom:9px}
  .media{flex:1;display:flex;align-items:flex-end;justify-content:center;gap:22px;width:100%}
  .card{border-radius:26px;overflow:hidden;position:relative;background:#ddd;box-shadow:0 14px 34px rgba(0,0,0,.16),0 2px 6px rgba(0,0,0,.08)}
  .card img{width:100%;height:100%;object-fit:cover;display:block}
  .card.video{background:#000}
  .badge{position:absolute;left:50%;bottom:22px;transform:translateX(-50%);white-space:nowrap;background:rgba(20,20,20,.72);color:#fff;
    font-weight:600;font-size:${story ? 28 : 25}px;letter-spacing:-0.02em;padding:9px 20px;border-radius:40px}
  .r{color:#FF3B3B}
  .g{background:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 10' preserveAspectRatio='none'><path d='M1 6.5 C 40 3.5, 120 3, 199 5.5' stroke='%232F6BFF' stroke-width='3' fill='none' stroke-linecap='round'/></svg>") left bottom/100% 8px no-repeat;padding-bottom:5px}
  /* portada */
  .cover{position:absolute;inset:0;display:flex;background:#000}
  .cover .half{flex:1;position:relative;overflow:hidden}
  .cover .half+.half{border-left:3px solid #000}
  .cover img{width:100%;height:100%;object-fit:cover}
  .kg{position:absolute;top:${story ? 140 : 26}px;background:rgba(30,30,30,.78);color:#fff;font-weight:600;font-size:30px;letter-spacing:-0.02em;padding:8px 18px;border-radius:40px}
  .grad{position:absolute;left:0;right:0;bottom:0;height:${story ? 62 : 58}%;background:linear-gradient(to bottom,rgba(0,0,0,0),rgba(0,0,0,.55) 38%,#000 72%)}
  .ctitle{position:absolute;left:0;right:0;bottom:${story ? 330 : 150}px;text-align:center;color:#fff;font-size:${story ? 68 : 66}px;line-height:1.16;letter-spacing:-0.035em}
  .ctitle mark{background:#2F6BFF;color:#fff;padding:0 12px;border-radius:4px}
  .ctitle b{font-weight:800;letter-spacing:-0.02em}
  /* cta */
  .cta{position:absolute;left:80px;right:80px;top:${story ? 52 : 56}%;transform:translateY(-50%);text-align:center;font-size:${story ? 80 : 76}px;line-height:1.18;letter-spacing:-0.04em}
  .cta b{font-weight:800}
  .cta .u{background-size:100% 13px;padding-bottom:12px}
  /* chart */
  .chart{width:960px;background:#fff;border-radius:28px;box-shadow:0 14px 34px rgba(0,0,0,.14),0 2px 6px rgba(0,0,0,.06);padding:30px 30px 26px;margin-bottom:${story ? 120 : 90}px}
  .chart h3{font-size:30px;font-weight:600;letter-spacing:-0.02em}
  .chart .sub{font-size:21px;color:#8a8a8a;margin-top:4px;font-family:Inter;font-weight:400}
  .row{display:flex;justify-content:space-between;align-items:flex-end;margin-top:34px}
  .stat .l{font-size:21px;color:#8a8a8a;font-family:Inter;font-weight:400}
  .stat .v{font-size:64px;font-weight:600;letter-spacing:-0.04em;line-height:1.05}
  .stat.end .v{color:#1F9D55}
  .pill{background:#E8F7EE;color:#1F9D55;font-weight:700;font-size:30px;padding:10px 22px;border-radius:40px;margin-bottom:12px}
  `;
}

function photo(m, w, h) {
  return `<div class="card" style="width:${w}px;height:${h}px"><img src="${IMG}${m.img}.jpg" style="object-position:${m.pos || '50% 50%'}">${m.badge ? `<div class="badge">${m.badge}</div>` : ''}</div>`;
}

function chartSVG() {
  // Solo los dos datos reales: inicio (80 kg) y semana 12 (86,5 kg).
  const W = 872, H = 300, x0 = 40, x1 = W - 40, y0 = 250, y1 = 50;
  let grid = '';
  for (let i = 0; i < 4; i++) { const y = 50 + i * 66.7; grid += `<line x1="0" x2="${W}" y1="${y}" y2="${y}" stroke="#eee" stroke-width="2"/>`; }
  return `<svg width="${W}" height="${H + 40}" viewBox="0 0 ${W} ${H + 40}" style="margin-top:26px;display:block">
    <defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1F9D55" stop-opacity=".22"/><stop offset="1" stop-color="#1F9D55" stop-opacity="0"/></linearGradient></defs>
    ${grid}
    <path d="M${x0} ${y0} L${x1} ${y1} L${x1} ${H} L${x0} ${H} Z" fill="url(#g)"/>
    <line x1="${x0}" y1="${y0}" x2="${x1}" y2="${y1}" stroke="#1F9D55" stroke-width="6" stroke-linecap="round"/>
    <circle cx="${x0}" cy="${y0}" r="11" fill="#fff" stroke="#1F9D55" stroke-width="6"/>
    <circle cx="${x1}" cy="${y1}" r="11" fill="#fff" stroke="#1F9D55" stroke-width="6"/>
    <text x="${x0}" y="${H + 34}" font-family="Inter" font-size="21" fill="#8a8a8a">Inicio</text>
    <text x="${x1}" y="${H + 34}" font-family="Inter" font-size="21" fill="#8a8a8a" text-anchor="end">Mes 3</text>
  </svg>`;
}

function slideHTML(s, story) {
  let body = '';
  if (s.type === 'cover') {
    const half = (m, side) => `<div class="half">${m.fitw ? `<img src="${IMG}${m.img}.jpg" style="position:absolute;inset:0;object-position:50% 0%;filter:blur(28px);transform:scale(1.15)"><img src="${IMG}${m.img}.jpg" style="position:absolute;width:${m.fitw[story ? 1 : 0]}%;height:auto;left:${(100 - m.fitw[story ? 1 : 0]) / 2}%;top:${m.top[story ? 1 : 0]}%;-webkit-mask-image:linear-gradient(to bottom,transparent 0,#000 12%,#000 85%,transparent 100%)">` : `<img src="${IMG}${m.img}.jpg" style="object-position:${m.pos}">`}<div class="kg" style="${side}:26px">${m.kg}</div></div>`;
    body = `<div class="cover">${half(s.left, 'left')}${half(s.right, 'right')}<div class="grad"></div><div class="ctitle">${s.title}</div></div>`;
  } else if (s.type === 'cta') {
    body = `<div class="cta">${fmt(s.html)}</div>`;
  } else {
    const txt = `<div class="txt">${s.text.map(t => `<p>${fmt(t)}</p>`).join('')}</div>`;
    let media = '';
    if (s.type === 'chart') {
      media = `<div class="card" style="width:${story ? 1000 : 960}px;margin-bottom:${story ? 120 : 90}px"><img src="${IMG}captura_loom.jpg" style="width:100%;height:auto;display:block"></div>`;
    } else {
      const sz = { single: story ? [540, 950] : [460, 740], pair: story ? [440, 780] : [400, 650], pair2: story ? [450, 800] : [420, 640] }[s.size];
      media = s.media.map(m => m.video ? `<div class="card video" data-video="1" style="width:${sz[0]}px;height:${sz[1]}px"></div>` : photo(m, sz[0], sz[1])).join('');
    }
    body = `<div class="wrap">${txt}<div class="media">${media}</div></div>`;
  }
  return `<!doctype html><html><head><meta charset="utf-8"><style>${css(story)}</style></head><body>${body}</body></html>`;
}

(async () => {
  const browser = await chromium.launch();
  const rects = {};
  for (const story of [false, true]) {
    const page = await browser.newPage({ viewport: { width: 1080, height: story ? 1920 : 1350 } });
    for (const s of data.slides) {
      const html = slideHTML(s, story);
      const f = path.join(OUT, `tmp_${s.id}.html`);
      fs.writeFileSync(f, html);
      await page.goto('file://' + f);
      await page.evaluate(() => document.fonts.ready);
      await page.waitForTimeout(150);
      const name = `${s.id}${story ? '_9x16' : ''}`;
      await page.screenshot({ path: path.join(OUT, name + '.png') });
      const r = await page.$$eval('[data-video]', els => els.map(e => { const b = e.getBoundingClientRect(); return [b.x, b.y, b.width, b.height]; }));
      if (r.length) rects[name] = r;
      fs.unlinkSync(f);
    }
    await page.close();
  }
  fs.writeFileSync(path.join(OUT, 'rects.json'), JSON.stringify(rects, null, 1));
  await browser.close();
})();
