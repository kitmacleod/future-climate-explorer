// Climate matching. Works in the browser and in Node (used by the checks).
// A climate is 36 numbers: monthly mean daily high (degC), mean daily low (degC), rainfall (mm).
// pool record: clim = climate x100. cell record (12 km square): towns[index] = climate x100 at the town, old[index] = the same for 1961-1990,
//   sd (year-to-year spread of the 12 features),
//   d[level][version] = UKCP18 change from 1991-2020 (temperature x10, rainfall fraction x100).
// world record: p[model] = CMIP6 change per 1 degC of global warming (x1000) at a grid point.
const Climate = (() => {
  const NOW = 0.9;                       // global warming in 1991-2020 above 1850-1900, degC
  const LEVELS = [2, 3, 4];
  const SEASONS = [[11, 0, 1], [2, 3, 4], [5, 6, 7], [8, 9, 10]];
  // Every model, in the order of the runs: 16 UKCP18 versions (their numbers), then 20 CMIP6 models with the country of the main centre.
  // Three versions have no 4 degC data: 27 never gets that warm, 23 and 29 too late for the data to cover 20 years.
  const UKCP = ['01', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '15', '23', '25', '27', '29'], LATE = ['23', '27', '29'];
  const CMIP = [['ACCESS-CM2', 'Australia'], ['AWI-CM-1-1-MR', 'Germany'], ['BCC-CSM2-MR', 'China'], ['CNRM-CM6-1', 'France'], ['CNRM-ESM2-1', 'France'], ['CanESM5', 'Canada'], ['EC-Earth3', 'Europe'], ['FGOALS-g3', 'China'], ['FIO-ESM-2-0', 'China'], ['GFDL-ESM4', 'US'],
    ['GISS-E2-1-G', 'US'], ['HadGEM3-GC31-LL', 'UK'], ['HadGEM3-GC31-MM', 'UK'], ['INM-CM5-0', 'Russia'], ['IPSL-CM6A-LR', 'France'], ['MIROC-ES2L', 'Japan'], ['MIROC6', 'Japan'], ['MRI-ESM2-0', 'Japan'], ['NESM3', 'China'], ['UKESM1-0-LL', 'UK']];
  const MODELS = [...UKCP.map(v => ({ id: v, name: `Met Office version ${v}`, uk: true, levels: LATE.includes(v) ? [2, 3] : LEVELS })), ...CMIP.map(([id, from]) => ({ id, name: `${id} (${from})`, uk: false, levels: LEVELS }))];
  const models = level => MODELS.filter(m => m.levels.includes(level));   // same order as [...ukcp(level), ...world(level)]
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
  // The closest place, plus a better-known one to mention if it is almost level: 200,000 people or more, at least twice
  // the closest place's population, a gap no more than LEVEL larger, and the same quality of match.
  const LEVEL = 0.05, KNOWN = 200000, quality = d => d < 0.6 ? 0 : d <= 1 ? 1 : 2;
  const closest = (climate, sd, pool, isHome) => {
    const best = nearest(climate, sd, pool), f = features(climate); let known = null;
    if (!isHome(best.s)) for (const s of pool) {
      if (s.pop < KNOWN || s.pop < 2 * best.s.pop || (known && s.pop <= known.pop) || isHome(s)) continue;
      const d = gap(f, s.f, sd); if (d <= best.d + LEVEL && quality(d) === quality(best.d)) known = s;
    }
    return { ...best, known };
  };
  return { NOW, LEVELS, SEASONS, MODELS, models, median, today, ukcp, world, middle, features, gap, nearest, closest };
})();
if (typeof module !== 'undefined') module.exports = Climate;
