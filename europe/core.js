// Climate matching. Works in the browser and in Node (used by the checks).
// A climate is 36 numbers: monthly mean daily high (degC), mean daily low (degC), rainfall (mm).
// pool record: clim = climate x100. cell record (12 km square): towns[index] = climate x100 at the town,
//   sd (year-to-year spread of the 12 features),
//   d[level][version] = UKCP18 change from 1991-2020 (temperature x10, rainfall fraction x100).
// world record: p[model] = CMIP6 change per 1 degC of global warming (x1000) at a grid point.
const Climate = (() => {
  const NOW = 0.9;                       // global warming in 1991-2020 above 1850-1900, degC
  const LEVELS = [1.5, 2, 3, 4];
  const SEASONS = [[11, 0, 1], [2, 3, 4], [5, 6, 7], [8, 9, 10]];
  const median = a => { const s = [...a].sort((x, y) => x - y), h = s.length / 2; return s.length % 2 ? s[h | 0] : (s[h - 1] + s[h]) / 2; };
  const today = r => r.clim.map(v => v / 100);
  const change = (base, t, p) => base.map((v, i) => i < 24 ? v + t[i] : v * Math.max(1 + p[i], 0.1));
  const ukcp = (home, level) => home.d[LEVELS.indexOf(level)].map(m => change(today(home), m.map(v => v / 10), m.map(v => v / 100)));   // home = cell record + the town's clim
  const world = (grid, cell, lat, lon, level) => {   // bilinear between four grid points
    const la = [...new Set(grid.map(g => g.lat))], lo = [...new Set(grid.map(g => g.lon))];
    const at = (a, x) => { let i = 0; while (i < a.length - 2 && a[i + 1] <= x) i++; return [i, (x - a[i]) / (a[i + 1] - a[i])]; };
    const [i, fy] = at(la, lat), [k, fx] = at(lo, lon), n = lo.length, c = [[i, k, (1 - fy) * (1 - fx)], [i, k + 1, (1 - fy) * fx], [i + 1, k, fy * (1 - fx)], [i + 1, k + 1, fy * fx]];
    return grid[0].p.map((_, m) => { const s = Array.from({ length: 36 }, (_, j) => c.reduce((t, [a, b, w]) => t + w * grid[a * n + b].p[m][j], 0) / 1000 * (level - NOW)); return change(today(cell), s, s); });
  };
  const middle = runs => runs[0].map((_, i) => median(runs.map(r => r[i])));
  const features = c => [0, 1, 2].flatMap(v => SEASONS.map(s => {
    const t = s.reduce((a, m) => a + c[v * 12 + m], 0);
    return v < 2 ? t / 3 : Math.sqrt(Math.max(t, 0));   // rainfall: square root of seasonal total
  }));
  // Typical gap between two climates, in units of the home town's year-to-year spread
  const gap = (f, g, sd) => Math.sqrt(f.reduce((a, x, i) => a + ((x - g[i]) / sd[i]) ** 2, 0) / f.length);
  const nearest = (climate, sd, pool) => {
    const f = features(climate); let best = null;
    for (const s of pool) { const d = gap(f, s.f ??= features(today(s)), sd); if (!best || d < best.d) best = { s, d }; }
    return best;
  };
  // The place to name. If a place of 200,000 people or more, with at least twice the population, is almost level with the closest one
  // (gap no more than LEVEL larger, and the same quality of match), name that instead. first = closest by the numbers.
  const LEVEL = 0.05, KNOWN = 200000, quality = d => d < 0.6 ? 0 : d <= 1 ? 1 : 2;
  const named = (climate, sd, pool, isHome) => {
    const first = nearest(climate, sd, pool); if (isHome(first.s)) return { ...first, first };
    const f = features(climate); let pick = first;
    for (const s of pool) { if (s.pop < KNOWN || s.pop < 2 * first.s.pop || s.pop <= pick.s.pop || isHome(s)) continue; const d = gap(f, s.f, sd); if (d <= first.d + LEVEL && quality(d) === quality(first.d)) pick = { s, d }; }
    return { ...pick, first };
  };
  return { NOW, LEVELS, SEASONS, median, today, ukcp, world, middle, features, gap, nearest, named };
})();
if (typeof module !== 'undefined') module.exports = Climate;
