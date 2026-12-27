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

const byModel = (p, id) => p.selectOption('#md', id);
for (const a of APPS) {
  test(`${a.dir} starts with all models together`, async t => {
    const p = await app(t, a); assert.equal(await p.inputValue('#md'), ''); assert.ok(!await p.isVisible('#only')); assert.ok(!/one model/i.test(await p.textContent('#head'))); assert.equal(await p.locator('.dots .on').count(), 0);
  });
  test(`${a.dir} one chosen model always comes with its caveat, and leaves the count of models alone`, async t => {
    const p = await app(t, a); await choose(p, a); const all = await p.textContent('#head'), count = await p.textContent('#vh'), dots = await p.locator('.dots i').count();
    for (const id of ['29', 'CanESM5']) {
      await byModel(p, id); await headline(p, 'In one model');
      assert.match(await p.textContent('#only'), /one possible future, and no more likely than the others/); assert.match(await p.textContent('#mdp'), /one possible future, and no more likely than the others/);
      assert.equal(await p.textContent('#vh'), count); assert.equal(await p.locator('.dots i').count(), dots); assert.equal(await p.locator('.dots .on').count(), 1);
      assert.equal(await p.locator('.dots .on.uk').count(), id === '29' ? 1 : 0);
    }
    await p.click('label:has(#lv30)'); await headline(p, 'In one model, by 2100 in a 3°C world');                                   // kept when the time changes
    await p.fill('#q1', a.dir === 'uk/' ? 'Cork' : 'Oslo'); await p.click('.opts li'); await headline(p, a.dir === 'uk/' ? 'Cork' : 'Oslo'); assert.match(await p.textContent('#head'), /In one model/);   // and the town
    await p.click('label:has(#lv20)'); await choose(p, a); await p.click('[data-all]'); await p.waitForFunction(h => document.querySelector('#head').textContent === h, all);
    assert.equal(await p.inputValue('#md'), ''); assert.ok(!await p.isVisible('#only'));
  });
  test(`${a.dir} a model without 4°C data gives way to all models, and says so`, async t => {
    const p = await app(t, a); await byModel(p, '27'); await headline(p, 'In one model'); await p.click('label:has(#lv40)'); await headline(p, '4°C');
    assert.ok(!/one model/.test(await p.textContent('#head'))); assert.match(await p.textContent('#only'), /version 27 has no data for a 4°C world, so this shows all models together/); assert.equal(await p.locator('#md option:disabled').count(), 3);
    await p.click('label:has(#lv20)'); await headline(p, 'In one model');
  });
  for (const [w, h] of [[320, 568], [844, 390]]) test(`${a.dir} one model on a ${w} by ${h} phone`, async t => {
    const p = await app(t, a, phone(w, h)); await byModel(p, 'HadGEM3-GC31-LL'); await headline(p, 'In one model');
    assert.deepEqual(await outside(p), []); await p.tap('[data-map]'); await p.waitForFunction(() => { const r = document.querySelector('#head').getBoundingClientRect(); return r.top >= 0 && r.top < innerHeight; });
  });
}

for (const dir of ['', 'uk/', 'europe/', 'uk/index.html']) test(`${dir || 'home'} counts a visit once a GoatCounter code is set, and not before`, async t => {
  const context = await browser.newContext(), page = await context.newPage(), asked = []; t.after(() => context.close());
  let code = ''; const file = fs.readFileSync(path.join(root, '_site/visits.js'), 'utf8');
  await page.route(u => u.origin !== origin, r => { if (r.request().url().includes('gc.zgo.at')) asked.push(r.request().url()); return r.abort(); });
  await page.route('**/visits.js', r => r.fulfill({ contentType: 'text/javascript', body: file.replace(/CODE = '.*?'/, `CODE = '${code}'`) }));
  await page.goto(origin + BASE + dir); assert.deepEqual(asked, []);
  code = 'example'; await page.reload(); await page.waitForSelector('script[data-goatcounter]', { state: 'attached' });
  assert.equal(await page.getAttribute('script[data-goatcounter]', 'data-goatcounter'), 'https://example.goatcounter.com/count');
  assert.equal(await page.evaluate(() => window.goatcounter.path), BASE + dir.replace('index.html', '')); assert.deepEqual(asked, ['https://gc.zgo.at/count.js']);
});

const theme = p => p.evaluate(() => { const c = getComputedStyle(document.body).backgroundColor; return { 'rgb(255, 255, 255)': 'light', 'rgb(11, 42, 48)': 'dark' }[c] || c; });
const PAGES = ['', 'uk/', 'europe/', 'uk/methodology.html', 'europe/methodology.html'], button = p => p.locator('.theme-button:visible');
for (const device of ['light', 'dark']) test(`on a ${device} device, every page starts ${device}, and one choice carries over to them all`, async t => {
  const other = device === 'dark' ? 'light' : 'dark', p = await open(t, '', { ...DESKTOP, colorScheme: device });
  for (const u of PAGES) { await p.goto(origin + BASE + u); assert.equal(await theme(p), device, u); assert.equal(await button(p).count(), 1, `${u}: one button`); assert.equal(await button(p).getAttribute('aria-label'), `Switch to ${other} mode`); }
  await button(p).click(); assert.equal(await theme(p), other);
  for (const u of PAGES) { await p.goto(origin + BASE + u); assert.equal(await theme(p), other, u); }
  await button(p).click(); assert.equal(await theme(p), device);
  await p.emulateMedia({ colorScheme: other }); await p.waitForFunction(o => document.documentElement.dataset.theme === o, other); assert.equal(await theme(p), other);   // and then follows the device again
});
test('the light and dark button is also there when an app shows its methodology', async t => {
  const p = await app(t, APPS[0]); await p.click('.links a[href="#methodology"]'); await p.waitForSelector('#method .theme-button'); assert.equal(await button(p).count(), 1);
  await button(p).click(); assert.equal(await theme(p), 'dark'); await p.goBack(); await p.waitForSelector('#head', { state: 'visible' }); assert.equal(await theme(p), 'dark');
});
for (const [w, h] of [[320, 568], [390, 844], [844, 390]]) test(`the light and dark button fits on a ${w} by ${h} phone`, async t => {
  const p = await open(t, '', phone(w, h));
  for (const u of PAGES) {
    await p.goto(origin + BASE + u); assert.deepEqual(await outside(p), [], u); await p.waitForSelector('.theme-button');
    const r = await button(p).boundingBox(); assert.ok(r.width >= 40 && r.height >= 40 && r.x + r.width <= w, `${u}: ${JSON.stringify(r)}`);
    const was = await theme(p); await button(p).tap(); assert.notEqual(await theme(p), was, u);
  }
});
