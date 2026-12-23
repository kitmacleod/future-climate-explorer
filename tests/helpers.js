// Loads both apps' data the way the pages do, so the tests can ask the same questions a visitor would.
const fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..');
const text = f => fs.readFileSync(path.join(root, f), 'utf8');
const json = f => JSON.parse(text(f));
const Climate = require('../uk/core.js');

const km = (a, b) => { const r = Math.PI / 180, h = Math.sin((a.lat - b.lat) * r / 2) ** 2 + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin((a.lon - b.lon) * r / 2) ** 2; return 12742 * Math.asin(Math.sqrt(h)); };

const uk = { pool: json('uk/pool.json'), world: json('uk/world.json'), cells: new Map() };
for (let s = 0; s < 48; s++) for (const c of json(`uk/cells/${s}.json`)) uk.cells.set(c.i, { ...c, shard: s });
uk.homes = json('uk/places.json').map(([n, r, lat, lon, cell], k) => { const c = uk.cells.get(cell); return { ...c, n, r, lat, lon, cell, k, clim: c?.towns[k], old: c?.old[k] }; });
const europe = { pool: json('europe/pool.json'), homes: json('europe/cities.json') };

const match = (app, home, level) => Climate.closest(Climate.middle(Climate.ukcp(home, level)), home.sd, app.pool, s => km(s, home) < 12);
const find = (app, n, r) => { const h = app.homes.find(h => h.n === n && (!r || h.r === r)); if (!h) throw Error(`no home called ${n}`); return h; };
module.exports = { root, text, json, Climate, km, uk, europe, match, find };
