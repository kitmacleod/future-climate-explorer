# Future climate explorer

Pick a town or city, choose a level of global warming, and see which place has that climate today.

**Website: [kitmacleod.github.io/future-climate-explorer](https://kitmacleod.github.io/future-climate-explorer/)**

- [UK and Ireland explorer](https://kitmacleod.github.io/future-climate-explorer/uk/)
- [Europe explorer](https://kitmacleod.github.io/future-climate-explorer/europe/)
- [Methodology](https://kitmacleod.github.io/future-climate-explorer/uk/methodology.html)

## What is here

- `uk/`: 2,566 towns and cities in the UK and 163 in Ireland, matched to 207 UK towns and cities and 766 places in the rest of Europe.
- `europe/`: 58 large European cities, matched to about 1,060 places in Europe, North Africa, Turkey and the Near East.
- `pipeline/`: the scripts that make the data files in the other two folders.
- `tests/`: checks that run before anything is published.
- `visits.js`: counts visits to the website.
- `theme.js`: the light and dark button on every page. Pages follow the visitor's device until they press it.

Both apps are design prototypes. 

## The website

The repository is a [Quarto](https://quarto.org) site. `index.qmd` is the home page, `_quarto.yml` the menu and settings, and `styles.scss` the look. The apps in `uk/` and `europe/` are plain web files that Quarto copies across unchanged.

After every change to `main`, `.github/workflows/publish.yml` runs the tests, builds the site and publishes it to GitHub Pages. If a test fails, nothing is published and the live site stays as it was.

To see it on your own computer, install Quarto and run:

```
quarto preview
```

## Hosting and traffic

Checked on 23 December 2026. Limits and prices can change, so follow the links before relying on them.

**What the site can take:** roughly 100,000 visits a month, or about 3,000 a day.

- Opening the UK and Ireland app downloads about 0.4 MB, and the Europe app about 0.5 MB. The estimate allows 1 MB a visit, for people who look at both.
- GitHub Pages has a [soft limit of 100 GB of downloads a month](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits). Past that, GitHub may be unable to serve the site, or may email with suggestions. The published site can be up to 1 GB, and it is now about 10 MB.
- GitHub Pages is not meant for online shops or other mainly commercial sites.

**Why it copes well:** the matching runs in each visitor's own browser, so there is no server or database to overload. The likeliest problem is a sudden spike, such as a news story.

**Keeping it that way:**

- Keep downloads small. Each visitor should load only the data for their area, as the UK app does with `uk/cells/`. This matters most if many more European towns and cities are added.
- If traffic gets near the limit, the same files can move to another host. On Cloudflare Pages, [requests for files like these are free and unlimited](https://developers.cloudflare.com/pages/functions/pricing/).
- A web address of its own would keep links working after a move. Set it up before sharing the site widely.

## Counting visits

`visits.js` counts visits to the home page and both apps with [GoatCounter](https://www.goatcounter.com). It is free for reasonable public use, uses no cookies, and says it needs no GDPR notice.

The account's code, `future-climate`, is set in `visits.js`. It is not a secret, but never put the account's password in this repository. To stop counting, empty the code.

- The figures are at [future-climate.goatcounter.com](https://future-climate.goatcounter.com), after signing in.
- To leave out your own visits, open the site once in each browser you use with `#toggle-goatcounter` at the end of the address.
- Some ad blockers stop the counting, so the real number of visits is a little higher.
- As a guide to the hosting limit, 100,000 visits a month is the point to act on.

## Tests

| File | What it checks |
|---|---|
| `tests/core.test.js` | The matching calculation, against small examples worked out by hand |
| `tests/data.test.js` | Every town and city has a complete, plausible record, and the numbers quoted in the text match the data |
| `tests/results.test.js` | Known answers, such as La Rochelle for London, and the number of loose matches |
| `tests/site.test.js` | Both apps in Chrome, on a desktop and on phones: search, time, map, methodology, choosing one model, light and dark, and counting visits |

To run them, install Node 22, Quarto and Chrome, then:

```
npm ci
npm test
quarto render
npm run test:site
```

If a change to the data or method is meant to change the answers, check that the new ones make sense, then update `tests/results.test.js` and the methodology.

## Data

| Use | Source | Licence |
|---|---|---|
| UK climate, 1991–2020 and 1961–1990 | Met Office HadUK-Grid v1.3.2, 1 km and 12 km | Open Government Licence v3.0 |
| Climate in Ireland and the rest of Europe, 1991–2020 (and 1961–1990 for Ireland) | E-OBS_EU v34.0e, 0.1° (Copernicus Climate Data Store) | CC BY 4.0 |
| North Africa, Turkey and Near East today | NOAA GHCN-Daily stations | CC0 |
| Future change | UKCP18 Regional, 12 km, 16 versions, RCP8.5 at warming levels | Open Government Licence v3.0 |
| Second opinion | 20 CMIP6 global models | See each model's terms |
| Hot days and frost (UK) | Met Office Climate Data Portal | Open Government Licence v3.0 |
| Place names, coastlines | GeoNames, Natural Earth | CC BY 4.0, public domain |

Use E-OBS_EU, not the original E-OBS. The original is limited to non-commercial research and education.

Credit for E-OBS_EU: we acknowledge the E-OBS dataset and the data providers in the ECA&D project. Cornes, R., van der Schrier, G., van den Besselaar, E.J.M. and Jones, P.D. (2018), An Ensemble Version of the E-OBS Temperature and Precipitation Datasets, *Journal of Geophysical Research: Atmospheres*, 123.

## Method

1. Take 1991–2020 monthly averages of daily high, daily low and rainfall for the town or city.
2. For each UKCP18 version, add its change for the 20 years when the world reaches the chosen warming level.
3. Group the middle of the versions into four seasons, giving 12 numbers.
4. Compare with every other place today. Divide each difference by the normal year-to-year variation there, and take the root mean square.
5. The smallest gap wins. Below 0.6 is a close match, up to 1.0 a fair one, and above 1.0 a loose one.
6. The closest place always leads. If a better-known place is almost level, the app mentions it as almost as close. Almost level means a gap no more than 0.05 larger, in the same band. Better known means at least 200,000 people and at least twice the population of the closest place.

The answer uses all the UKCP18 versions together. People can choose one of the 36 models instead, and the app then says that it is one possible future, no more likely than the others.

The shared matching code is `core.js` in each app folder, and the two copies must stay identical.

## Rebuild the data

The scripts expect to live in `/home/user/work/src`, with downloads in `/home/user/work/dl`, working files in `/home/user/work/data` and the UK app in `/home/user/work/app`. They have not been tidied for other locations yet.

CEDA downloads (`ceda.py`, `regional_eur.py`) need a free CEDA account, and `eobs.py` needs a free Climate Data Store account with the E-OBS licence accepted. The scripts expect something else, such as a proxy, to add the login headers. Never commit a key.

Rough order: `ghcn.py`, `cmip.py`, `cities.py`, `cities.py south`, `ceda.py`, `eobs.py`, `eobs_norm.py` (once per variable, then again with `1961` for 1961–1990), `cmip_eur.py`, `build.py`, `pool_eobs.py`, `map.js`, then for Europe `regional_eur.py`, `map_europe.js` and `europe_build.py`. `methodology.py` writes the methodology page. Run `pops.py` last: it adds the populations used to mention better-known places that are almost as close. Not included: the lists that `ghcn.py`, `cmip.py` and `build.py` read (NOAA station lists, the CMIP6 catalogue and the Climate Data Portal extract).
