// The matching calculation, checked against small examples worked out by hand.
const test = require('node:test'), assert = require('node:assert/strict');
const { Climate, text, uk, europe, km } = require('./helpers');
const flat = (hi, lo, rain) => [...Array(12).fill(hi), ...Array(12).fill(lo), ...Array(12).fill(rain)];
const place = (n, hi, lo, rain, pop = 1) => ({ n, pop, clim: flat(hi, lo, rain).map(v => v * 100) });
const near = (a, b, e = 1e-9) => assert.ok(Math.abs(a - b) <= e, `${a} is not ${b}`);
const ones = Array(12).fill(1), nowhere = () => false;

test('both apps use the same matching code', () => assert.equal(text('uk/core.js'), text('europe/core.js')));

test('median of odd and even lists', () => { assert.equal(Climate.median([3, 1, 2]), 2); assert.equal(Climate.median([4, 1, 3, 2]), 2.5); });

test('features: seasonal means of highs and lows, square root of seasonal rain', () => {
  const c = flat(10, 5, 12); c[11] = 13; c[0] = 16; c[1] = 1;      // December, January, February highs: mean 10
  c[5] = 20; c[6] = 21; c[7] = 25;                                 // June to August highs: mean 22
  const f = Climate.features(c);
  assert.equal(f.length, 12); near(f[0], 10); near(f[1], 10); near(f[2], 22); near(f[4], 5); near(f[8], 6);
});

test('gap is the root mean square of differences divided by yearly variation', () => {
  const f = Array(12).fill(0), g = [...f]; g[0] = 6;
  near(Climate.gap(f, g, ones), Math.sqrt(36 / 12));
  near(Climate.gap(f, g, [2, ...Array(11).fill(1)]), Math.sqrt(9 / 12));
  near(Climate.gap(f, f, ones), 0);
});

test('UKCP18 change: added for temperature, a percentage for rain', () => {
  const change = [...Array(12).fill(15), ...Array(12).fill(-5), ...Array(12).fill(-20)];   // +1.5 degC, -0.5 degC, -20%
  const home = { clim: flat(10, 5, 50).map(v => v * 100), d: Climate.LEVELS.map(() => [change]) };
  const [r] = Climate.ukcp(home, 3); near(r[0], 11.5); near(r[12], 4.5); near(r[24], 40);
});

test('CMIP6 change: scaled from 0.9 degC of warming, blended between grid points', () => {
  const p = v => [[...Array(24).fill(v * 1000), ...Array(12).fill(0)]];
  const grid = [[50, 0, 1], [50, 2, 2], [52, 0, 1], [52, 2, 2]].map(([lat, lon, v]) => ({ lat, lon, p: p(v) }));
  const home = { clim: flat(10, 5, 50).map(v => v * 100) };
  near(Climate.world(grid, home, 51, 0, 2)[0][0], 10 + 1 * 1.1);      // on the western edge
  near(Climate.world(grid, home, 51, 1, 2)[0][0], 10 + 1.5 * 1.1);    // half way
  near(Climate.world(grid, home, 51, 1, 2)[0][24], 50);
});

test('the closest place always leads, and a better-known one is only mentioned', () => {
  const want = flat(10, 5, 50), small = place('Small', 10.1, 5, 50, 1000), big = place('Big', 10.12, 5, 50, 300000);
  const b = Climate.closest(want, ones, [big, small], nowhere);
  assert.equal(b.s.n, 'Small'); assert.equal(b.known.n, 'Big');
});

test('no better-known place is mentioned when it is further off, too small, not much bigger, or the match is home', () => {
  const want = flat(10, 5, 50), small = place('Small', 10.1, 5, 50, 1000), known = (pool, home = nowhere) => Climate.closest(want, ones, pool, home).known;
  assert.equal(known([small, place('Far', 10.3, 5, 50, 9e6)]), null);
  assert.equal(known([small, place('Town', 10.11, 5, 50, 199999)]), null);
  assert.equal(known([place('City', 10.1, 5, 50, 200000), place('Similar', 10.11, 5, 50, 300000)]), null);
  assert.equal(known([small, place('Big', 10.11, 5, 50, 9e6)], s => s.n === 'Small'), null);
});

test('on real data, the fast search agrees with a plain rewrite of the published formula', () => {
  const S = [[11, 0, 1], [2, 3, 4], [5, 6, 7], [8, 9, 10]];
  const twelve = c => { const o = []; for (const v of [0, 1]) for (const s of S) o.push((c[v * 12 + s[0]] + c[v * 12 + s[1]] + c[v * 12 + s[2]]) / 3); for (const s of S) o.push(Math.sqrt(c[24 + s[0]] + c[24 + s[1]] + c[24 + s[2]])); return o; };
  for (const app of [uk, europe]) for (let k = 0; k < app.homes.length; k += Math.ceil(app.homes.length / 25)) {
    const h = app.homes[k], now = h.clim.map(v => v / 100), runs = h.d[1].map(d => now.map((v, i) => i < 24 ? v + d[i] / 10 : v * (1 + d[i] / 100)));
    const mid = now.map((_, i) => { const a = runs.map(r => r[i]).sort((x, y) => x - y), n = a.length; return n % 2 ? a[(n - 1) / 2] : (a[n / 2 - 1] + a[n / 2]) / 2; }), f = twelve(mid);
    let best = [Infinity]; for (const p of app.pool) { const g = twelve(p.clim.map(v => v / 100)); let t = 0; for (let i = 0; i < 12; i++) t += ((f[i] - g[i]) / h.sd[i]) ** 2; t = Math.sqrt(t / 12); if (t < best[0]) best = [t, p]; }
    const b = Climate.closest(Climate.middle(Climate.ukcp(h, 3)), h.sd, app.pool, s => km(s, h) < 12);
    assert.equal(b.s, best[1], h.n); near(b.d, best[0], 1e-9);
  }
});
