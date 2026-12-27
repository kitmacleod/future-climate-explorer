"""Write methodology.html, one page shared by both apps."""
import sys; sys.path.insert(0,'/home/user/work/src')
from regional import GWL
win=''.join(f'<tr><th scope="row">{m}</th>'+''.join('<td>'+('not used' if y is None else f'{y}–{y+19}')+'</td>' for y in g[1:])+'</tr>\n' for m,g in GWL.items())
body=f'''<p class="back"><a href="#explorer" data-home>Back to the explorer</a><span data-theme-slot></span></p>
<h1>Methodology</h1>
<p>The explorer estimates a town or city’s climate in a warmer world, then finds the place whose climate today is most like it. This is called a climate analogue. This page covers both the UK and Ireland explorer and the Europe explorer. Both are design prototypes.</p>

<h2>Warming levels, not dates</h2>
<p>Results are shown for a world 2°C, 3°C and 4°C warmer than 1850–1900. The dates are a guide to when each level could be reached. They follow the <a href="https://www.theccc.org.uk/wp-content/uploads/2025/10/CCC-letter-to-Minister-Hardy-15-October-2025.pdf">Climate Change Committee’s advice</a> of October 2025: prepare for at least 2°C by 2050, with about 2.5–3°C by 2100 on the current path, and 4°C by 2100 not ruled out.</p>

<h2>Data</h2>
<div class="scroll"><table><thead><tr><th>Use</th><th>Dataset</th><th>Licence</th></tr></thead><tbody>
<tr><th scope="row">UK climate, 1991–2020 and 1961–1990</th><td>Met Office HadUK-Grid v1.3.2, 1 km averages</td><td>Open Government Licence v3.0</td></tr>
<tr><th scope="row">Climate in Ireland and the rest of Europe</th><td><a href="https://cds.climate.copernicus.eu/datasets/insitu-gridded-observations-europe">E-OBS_EU</a> v34.0e, 0.1° grid (about 10 km)</td><td>CC BY 4.0</td></tr>
<tr><th scope="row">Climate in North Africa, Turkey and the Near East (Europe explorer)</th><td>NOAA GHCN-Daily weather stations</td><td>CC0</td></tr>
<tr><th scope="row">Future change</th><td><a href="https://catalogue.ceda.ac.uk/uuid/589211abeb844070a95d061c8cc7f604">UKCP18 Regional</a>, 12 km, 16 versions, RCP8.5</td><td>Open Government Licence v3.0</td></tr>
<tr><th scope="row">Second opinion</th><td>20 global models from CMIP6, SSP5-8.5</td><td>Set by each modelling centre</td></tr>
<tr><th scope="row">Hot days and frost (UK only)</th><td>UKCP18 at 12 km, 12 versions, from the Met Office Climate Data Portal</td><td>Open Government Licence v3.0</td></tr>
</tbody></table></div>
<p>High-emissions runs (RCP8.5 and SSP5-8.5) are used because they reach every warming level. The results describe the climate at that level of warming, not a prediction that emissions will be that high.</p>

<h2>The calculation</h2>
<h3>1. Climate today</h3>
<p>For each town or city: average daily high, average daily low and total rainfall for each month, 1991–2020. UK towns and cities use the 1 km square at their centre. Other places use the nearest E-OBS_EU grid square with data, no more than 12 km away.</p>
<h3>2. Climate at each warming level</h3>
<p>For each version of UKCP18, take the 20 years when the world reaches the warming level in that version, using the Met Office’s published dates. Compare them with 1991–2020 in the same version, month by month, for the 12 km square around the town or city. Temperature changes are added to today’s climate. Rainfall changes are applied as percentages.</p>
<p>The headline uses the median of the versions for each month. Three versions cannot be used at 4°C: one never gets that warm, and two get there too late for the data to cover 20 years. The years run from December to November.</p>
<details><summary>The 20 years used for each version</summary><div class="scroll"><table><thead><tr><th>Version</th><th>2°C</th><th>3°C</th><th>4°C</th></tr></thead><tbody>
{win}</tbody></table></div></details>
<h3>3. Twelve numbers for each climate</h3>
<p>Months are grouped into winter (December to February), spring, summer and autumn. Each season has three numbers: average daily high, average daily low, and the square root of total rainfall. The square root stops very wet places dominating.</p>
<h3>4. The gap between two climates</h3>
<p>Each of the 12 differences is divided by the normal year-to-year variation around the town or city chosen. That variation is the standard deviation of the 30 seasons from 1991 to 2020, after removing the trend. The gap is the root mean square of the 12 results:</p>
<p><code>gap = √( Σ ((future − other place today) ÷ yearly variation)² ÷ 12 )</code></p>
<p>A gap of 1 means the two climates differ by about as much as one year normally differs from the next.</p>
<h3>5. Choosing the match</h3>
<ul><li>The place with the smallest gap is named. The UK and Ireland explorer compares 973 places: 207 UK towns and cities and 766 elsewhere in Europe. The Europe explorer compares 1,057, including 86 in North Africa, Turkey and the Near East.</li>
<li>Below 0.6 is called a close match, 0.6 to 1.0 a fair match, and above 1.0 a loose one. These limits are a design judgement and have not been tested with users or reviewed by a climate scientist.</li>
<li>A better-known place is mentioned as “almost as close” if its gap is no more than 0.05 larger, it falls in the same band, and it has at least 200,000 people and twice the population of the named place.</li>
<li>If the smallest gap is with a place less than 12 km away, the page says the town or city is still closest to its own climate of today.</li></ul>
<h3>6. How far the models agree</h3>
<p>Steps 2 to 5 are repeated for each UKCP18 version and each of the 20 CMIP6 models, which gives one dot per model. For CMIP6, the change per degree of global warming is worked out by regression over 1985–2099, then scaled to the warming level from 0.9°C, the warming already reached in 1991–2020. No model is treated as more likely than another. Some models share code, so they are not fully independent.</p>
<h3>Choosing one model</h3>
<p>The answer uses all the UKCP18 versions together unless you choose one model. The headline, the map and the charts then use that model’s change in place of the median. The ranges and the count of models still use every model. Hot days and frost are not available for single models. One model is one possible future, and no more likely than the others. Choosing the model that gives the answer you expected, or the most dramatic one, would mislead.</p>
<p>Ranges described as “most models” leave out the single lowest and single highest result.</p>

<h2>How much it has already warmed</h2>
<p>The UK and Ireland explorer compares 1961–1990 with 1991–2020.</p>
<ul><li><strong>UK:</strong> both periods come from the same 1 km HadUK-Grid averages.</li>
<li><strong>Ireland:</strong> single E-OBS_EU squares can jump when a weather station opens, closes or moves, so the change is averaged over all squares within 150 km. This gives yearly warming of about 0.7°C, the same as <a href="https://www.gov.ie/en/press-release/5fccc-ireland-has-become-warmer-and-wetter-in-the-last-thirty-years-met-eireann-publishes-irelands-new-climate-averages-for-1991-2020">Met Éireann’s figure</a>. Tested on UK towns and cities, this method was within about 0.1°C of HadUK-Grid on average.</li>
<li><strong>Rest of Europe:</strong> not shown yet, because the same problem affects some countries and has not been checked against a second dataset.</li></ul>
<p>The baseline period of 1961–1990 had already warmed a little since 1850–1900, so these figures do not show all the warming so far.</p>

<h2>Checks</h2>
<ul><li>Average summer warming from the 12 Met Office versions is within 0.2°C of the figures on the Met Office Climate Data Portal at each level.</li>
<li>At UK towns and cities, E-OBS_EU and HadUK-Grid agree within about 0.1°C on average in every season. HadUK-Grid is about 4% wetter.</li>
<li>City-centre nights are the exception. HadUK-Grid is about 1°C warmer at London’s centre, because the coarser grid misses some city warmth.</li></ul>

<h2>Limits</h2>
<ul><li>The match uses seasonal averages. It does not cover heatwaves, cloudbursts, drought, wind, humidity or sea level.</li>
<li>Future change is known only for 12 km squares. Hills, coasts and city centres can differ from the square around them.</li>
<li>The named place is sensitive to the data. Moving from 12 km to 1 km observations, and from 4 to 16 model versions, moved the 2°C match by more than 150 km for 36% of UK towns and cities. Look at the group of places as well as the first.</li>
<li>Good matches run out as the world warms. At 4°C, 15% of UK towns and cities, and 21 of the 58 cities in the Europe explorer, have only a loose match.</li>
<li>Many station records outside Europe cover only 8 to 20 years.</li>
<li>Do not use the results for engineering, insurance or planning decisions. Use UKCP18 directly for those.</li></ul>

<h2>Sources and credits</h2>
<ul><li>Contains Met Office data licensed under the Open Government Licence v3.0. Met Office Hadley Centre (2018): UKCP18 Regional Projections on a 12km grid for 1980–2080, Centre for Environmental Data Analysis.</li>
<li>We acknowledge the E-OBS_EU dataset and the data providers in the ECA&amp;D project. Cornes, R., van der Schrier, G., van den Besselaar, E.J.M. and Jones, P.D. (2018), An Ensemble Version of the E-OBS Temperature and Precipitation Datasets, Journal of Geophysical Research: Atmospheres, 123. Averages were calculated from the original data.</li>
<li>The matching follows the approach of <a href="https://www.nature.com/articles/s41467-019-08540-3">Fitzpatrick and Dunn (2019)</a>, simplified.</li>
<li>Met Office <a href="https://metoffice.gov.uk/binaries/content/assets/metofficegovuk/pdf/research/ukcp/ukcp-factsheet---global-warming-levels.pdf">factsheet on global warming levels</a>.</li>
<li>Place names and populations: GeoNames (CC BY 4.0). Coastlines and borders: Natural Earth.</li></ul>
<p>The code and data are in the <a href="https://github.com/kitmacleod/future-climate-explorer">project repository</a>.</p>
<p><a href="#explorer" data-home>Back to the explorer</a></p>'''
page=f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Methodology: future climate explorer</title>
<meta name="description" content="How the future climate explorer matches towns and cities to places with a similar climate today: the data, the calculations, the climate models and their limits.">
<link rel="canonical" href="https://kitmacleod.github.io/future-climate-explorer/uk/methodology.html">
<meta property="og:title" content="Methodology: future climate explorer">
<meta property="og:description" content="How the future climate explorer matches towns and cities to places with a similar climate today: the data, the calculations, the climate models and their limits.">
<meta property="og:site_name" content="Future climate explorer">
<meta property="og:image" content="https://kitmacleod.github.io/future-climate-explorer/images/social.png">
<meta property="og:image:alt" content="The home page of Future climate explorer, with a map of the UK and Ireland beside a map of western Europe.">
<meta name="twitter:card" content="summary_large_image">
<meta name="viewport" content="width=device-width,initial-scale=1">
<script src="../theme.js"></script>
<style>:root{{color-scheme:light dark}}:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}.back{{display:flex;align-items:center;justify-content:space-between;gap:16px}}body{{margin:0;font:16px/1.55 Figtree,system-ui,sans-serif;background:light-dark(#fff,#0b2a30);color:light-dark(#0c2b31,#eaf4f4)}}article{{max-width:860px;margin:auto;padding:28px 16px 64px}}h1,h2,h3{{line-height:1.2}}h2{{margin-top:40px}}a{{color:inherit}}li{{margin-block:6px}}.scroll{{overflow-x:auto}}table{{border-collapse:collapse;font-size:14px;min-width:560px}}th,td{{text-align:left;padding:6px 8px;border-bottom:1px solid #8886}}code{{overflow-wrap:anywhere}}</style></head><body><article>
{body}
</article><script>for (const a of document.querySelectorAll('[data-home]')) a.href = './';</script></body></html>
'''
for d in('app','europe'): open(f'/home/user/work/{d}/methodology.html','w').write(page)
