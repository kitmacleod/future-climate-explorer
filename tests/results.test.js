// Known answers. A change here means visitors would see a different result.
// If the data or the method changed on purpose, check the new answers make sense, then update this file and the methodology.
const test = require('node:test'), assert = require('node:assert/strict');
const { uk, europe, match, find, text } = require('./helpers');

const ANSWERS = [   // app, town, warming level, closest place, better-known place mentioned
  [uk, 'London', 2, 'La Rochelle', 'Paris'], [uk, 'London', 3, 'La Rochelle', null], [uk, 'London', 4, 'Bastia', 'Marseille'],
  [uk, 'Edinburgh', 2, 'Newcastle upon Tyne', null], [uk, 'Edinburgh', 3, 'Folkestone', 'Sheffield'], [uk, 'Belfast', 2, 'Bristol', null],
  [uk, 'Cork', 2, 'Plymouth', null], [uk, 'Galway', 2, 'St Austell', 'Cardiff'], [uk, 'Lerwick', 2, 'Lerwick', null],
  [europe, 'Paris', 2, 'Toulouse', null], [europe, 'Cologne', 3, 'Carcassonne', 'Toulouse'], [europe, 'Madrid', 3, 'Ksar Chellala', null]];
for (const [app, town, level, place, known] of ANSWERS) test(`${town} at ${level}°C matches ${place}`, () => {
  const b = match(app, find(app, town), level); assert.equal(b.s.n, place); assert.equal(b.known?.n ?? null, known);
});

test('the number of loose matches is unchanged', () => {
  const loose = (app, homes) => [2, 3, 4].map(l => homes.filter(h => match(app, h, l).d > 1).length), ie = h => h.r === 'Ireland', gb = uk.homes.filter(h => !ie(h));
  const n = loose(uk, gb); assert.deepEqual(n, [12, 102, 385]); assert.deepEqual(loose(uk, uk.homes.filter(ie)), [0, 0, 7]);
  const e = loose(europe, europe.homes); assert.deepEqual(e, [4, 9, 21]);
  assert.ok(text('uk/methodology.html').includes(`At 4°C, ${Math.round(100 * n[2] / gb.length)}% of UK towns and cities, and ${e[2]} of the ${europe.homes.length} cities in the Europe explorer, have only a loose match`));
});
