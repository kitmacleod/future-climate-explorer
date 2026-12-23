// Opens the built website (_site) in Chrome and uses it as a visitor would, on a desktop and on a phone.
const test = require('node:test'), assert = require('node:assert/strict');
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright-core');
const { root } = require('./helpers');

const BASE = '/future-climate-explorer/', TYPES = { html: 'text/html', js: 'text/javascript', json: 'application/json', css: 'text/css', png: 'image/png', svg: 'image/svg+xml' };
const DESKTOP = { viewport: { width: 1280, height: 900 } }, phone = (width, height) => ({ viewport: { width, height }, hasTouch: true, isMobile: true });
const APPS = [{ dir: 'uk/', type: 'galw', town: 'Galway', match: 'St Austell' }, { dir: 'europe/', type: 'hels', town: 'Helsinki', match: 'Riga' }];
let server, browser, origin;

test.before(async () => {
  assert.ok(fs.existsSync(path.join(root, '_site/index.html')), 'Build the site first: quarto render');
  server = http.createServer((q, r) => {
    let f = decodeURIComponent(new URL(q.url, 'http://x').pathname); if (f.endsWith('/')) f += 'index.html';
    const file = path.join(root, '_site', f.slice(BASE.length));
    if (!f.startsWith(BASE) || !fs.existsSync(file)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'content-type': TYPES[file.split('.').pop()] || 'application/octet-stream' }); r.end(fs.readFileSync(file));
  });
  await new Promise(ok => server.listen(0, '127.0.0.1', ok)); origin = `http://127.0.0.1:${server.address().port}`;
  browser = await chromium.launch({ channel: 'chrome', args: ['--no-sandbox'] });
});
test.after(async () => { await browser?.close(); server?.close(); });

// Opens a page, and fails if anything on it breaks or a file of ours is missing. Outside requests (fonts) are blocked.
async function open(t, url, options = DESKTOP) {
  const context = await browser.newContext({ reducedMotion: 'reduce', ...options }), page = await context.newPage(), problems = []; page.setDefaultTimeout(8000);
  await page.route(u => u.origin !== origin, r => r.abort());
  page.on('pageerror', e => problems.push(e.message));
  page.on('response', r => { if (r.status() >= 400 && !r.url().includes('favicon')) problems.push(`${r.status()} ${r.url()}`); });
  t.after(async () => { await context.close(); assert.deepEqual(problems, []); });
  await page.goto(origin + BASE + url); return page;
}
const app = async (t, a, options) => { const p = await open(t, a.dir, options); await p.waitForSelector('#votes div'); return p; };
const headline = (p, words) => p.waitForFunction(w => document.querySelector('#head').textContent.includes(w), words, { timeout: 10000 });
const choose = async (p, a) => { await p.click('#q1'); await p.keyboard.type(a.type); await p.click('.opts li'); await headline(p, a.town); };
// Elements that stick out past the side of the screen, unless they are inside something that scrolls
const outside = p => p.evaluate(() => [...document.querySelectorAll('body *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && !e.closest('svg,.scroll') && (r.right > innerWidth + 1 || r.left < -1); }).map(e => `${e.tagName} ${e.id || e.className} ${e.textContent.trim().slice(0, 30)}`));

test('the home page links to both apps', async t => {
  const p = await open(t, '');
  for (const a of APPS) assert.ok(await p.locator(`a[href*="${a.dir}"]`).count(), a.dir);
});

for (const a of APPS) {
  test(`${a.dir} search, time and map`, async t => {
    const p = await app(t, a); await choose(p, a);
    assert.equal(await p.inputValue('#q1'), a.town); assert.match(await p.textContent('#head'), new RegExp(`Around 2050.*${a.town}.*${a.match}`));
    const labels = await p.locator('#marks text').allTextContents(); assert.ok(labels.includes(a.town) && labels.some(l => l.startsWith(a.match)), `map labels: ${labels}`);
    await p.click('label:has(#lv40)'); await headline(p, '4°C');
    assert.match(await p.textContent('#vh'), /of 33 climate models/); assert.match(await p.textContent('#vp'), /4°C world/);
    assert.ok(!/NaN|undefined|null/.test(await p.innerText('body')), 'a value is missing on the page');
  });
  test(`${a.dir} methodology opens and closes, and Home goes back to the site`, async t => {
    const p = await app(t, a); await p.click('.links a[href="#methodology"]'); await p.waitForSelector('#method h1'); assert.ok(!await p.isVisible('header'));
    await p.goBack(); await p.waitForSelector('#head', { state: 'visible' }); await p.click('#up'); assert.equal(new URL(p.url()).pathname, `${BASE}index.html`);
  });
  for (const [w, h] of [[320, 568], [390, 844], [844, 390]]) test(`${a.dir} on a ${w} by ${h} phone`, async t => {
    const p = await app(t, a, phone(w, h)); await choose(p, a);
    assert.deepEqual(await outside(p), []); assert.equal(await p.evaluate(() => document.documentElement.scrollWidth - innerWidth), 0);
    await p.locator('#tp').scrollIntoViewIfNeeded(); await p.tap('#tp'); assert.ok(await p.isVisible('.tip'), 'tapping the chart shows its numbers');
  });
}
