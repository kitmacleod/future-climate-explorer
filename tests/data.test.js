// The data files are complete and plausible, and the numbers quoted in the text match them.
const test = require('node:test'), assert = require('node:assert/strict');
const { Climate, text, json, uk, europe } = require('./helpers');
const VERSIONS = [16, 16, 13];                       // UKCP18 versions usable at 2, 3 and 4 degC

const climate = (c, who) => {
  assert.equal(c?.length, 36, `${who}: 36 numbers`); assert.ok(c.every(Number.isFinite), `${who}: a value is missing`);
  for (let m = 0; m < 12; m++) {
    const [hi, lo, rain] = [c[m], c[12 + m], c[24 + m]].map(v => v / 100);
    assert.ok(hi > lo && hi < 46 && lo > -30, `${who}: month ${m + 1} high ${hi}, low ${lo}`); assert.ok(rain >= 0 && rain < 700, `${who}: month ${m + 1} rain ${rain}`);
  }
};

for (const [name, app, box] of [['UK and Ireland', uk, [49, 61, -11, 2.5]], ['Europe', europe, [30, 72, -25, 46]]]) {
  test(`${name}: every town has a full record`, () => {
    for (const h of app.homes) {
      assert.ok(h.lat > box[0] && h.lat < box[1] && h.lon > box[2] && h.lon < box[3], `${h.n}: off the map`);
      climate(h.clim, h.n);
      assert.equal(h.sd.length, 12, h.n); assert.ok(h.sd.every(v => v > 0.05 && v < 10), `${h.n}: yearly variation ${h.sd}`);
      assert.deepEqual(h.d.map(l => l.length), VERSIONS, `${h.n}: model versions`);
      for (const l of h.d) for (const m of l) { assert.equal(m.length, 36, h.n); assert.ok(m.every((v, i) => i < 24 ? Math.abs(v) < 200 : v >= -100 && v < 400), `${h.n}: change out of range`); }
    }
  });
  test(`${name}: every place to match against has a full record and its own name`, () => {
    const seen = new Set();
    for (const p of app.pool) { climate(p.clim, p.n); assert.ok(p.pop > 0, `${p.n}: no population`); const k = `${p.n}, ${p.c}`; assert.ok(!seen.has(k), `${k} appears twice`); seen.add(k); }
  });
}

test('UK and Ireland: town names are unique within each country', () => { const s = uk.homes.map(h => `${h.n}, ${h.r}, ${h.lat.toFixed(1)}`); assert.equal(new Set(s).size, s.length); });
test('UK and Ireland: each map square is in the file the page looks in', () => { for (const [i, c] of uk.cells) assert.equal(i % 48, c.shard); });
test('UK and Ireland: 1961-1990 is complete, and cooler than 1991-2020', () => {
  for (const h of uk.homes) { climate(h.old, h.n); const t = c => c.slice(0, 24).reduce((a, b) => a + b) / 2400; const w = t(h.clim) - t(h.old); assert.ok(w > 0.2 && w < 1.6, `${h.n}: warmed by ${w}`); }
});
test('UK and Ireland: hot days and frost for every UK town, none for Ireland', () => {
  for (const h of uk.homes) for (const k of ['hot', 'frost', 'top']) h.r === 'Ireland' ? assert.equal(h[k], null, h.n) : assert.equal(h[k]?.length, 12, `${h.n}: ${k}`);
});
test('20 CMIP6 models everywhere, and the UK grid covers every town', () => {
  for (const g of uk.world) { assert.equal(g.p.length, 20); assert.ok(g.p.every(m => m.length === 36 && m.every(Number.isFinite))); }
  for (const h of europe.homes) { assert.equal(h.w.length, 20, h.n); assert.ok(h.w.every(m => m.length === 36 && m.every(Number.isFinite)), h.n); }
  const la = uk.world.map(g => g.lat), lo = uk.world.map(g => g.lon);
  for (const h of uk.homes) assert.ok(h.lat >= Math.min(...la) && h.lat <= Math.max(...la) && h.lon >= Math.min(...lo) && h.lon <= Math.max(...lo), h.n);
});
test('Orkney and Shetland are included', () => { for (const n of ['Kirkwall', 'Stromness', 'Lerwick', 'Scalloway']) assert.ok(uk.homes.some(h => h.n === n), n); });

test('numbers quoted on the pages match the data', () => {
  const n = x => x.toLocaleString('en-GB'), has = (f, s) => assert.ok(text(f).includes(s), `${f} should say "${s}"`);
  const home = uk.pool.filter(p => p.c === 'UK').length, ie = uk.homes.filter(h => h.r === 'Ireland').length;
  const south = europe.pool.filter(p => ['Morocco', 'Algeria', 'Tunisia', 'Libya', 'Egypt', 'Turkey', 'Israel', 'Lebanon', 'Syria', 'Jordan'].includes(p.c)).length;
  for (const f of ['uk/methodology.html', 'europe/methodology.html']) { has(f, `compares ${n(uk.pool.length)} places: ${home} UK towns and cities and ${uk.pool.length - home} elsewhere in Europe`); has(f, `compares ${n(europe.pool.length)}, including ${south} in North Africa`); }
  has('index.qmd', `${n(uk.homes.length)} towns and cities`); has('index.qmd', `${europe.homes.length} large cities`); has('europe/index.html', `${europe.homes.length} large cities`);
  has('README.md', `${n(uk.homes.length - ie)} towns and cities in the UK and ${ie} in Ireland`);
});
test('both apps carry the same methodology', () => assert.equal(text('uk/methodology.html'), text('europe/methodology.html')));

test('the list of models lines up with the data at every level', () => {
  const h = uk.homes[0], e = europe.homes[0];
  Climate.LEVELS.forEach((level, k) => { const m = Climate.models(level); assert.equal(m.filter(x => x.uk).length, h.d[k].length); assert.equal(m.filter(x => !x.uk).length, uk.world[0].p.length); assert.equal(m.filter(x => !x.uk).length, e.w.length); assert.deepEqual(m, [...m.filter(x => x.uk), ...m.filter(x => !x.uk)]); });
  assert.equal(new Set(Climate.MODELS.map(m => m.id)).size, 36); assert.deepEqual(Climate.MODELS.filter(m => !m.levels.includes(4)).map(m => m.id), ['23', '27', '29']);
});
