# Plan

## Feasibility (checked 2026-12-17)

- **MapLibre GL JS 6.22**: native globe + Mercator in one library, runtime projection switch, feature-state driven
  fill colors. Chosen. Google Earth and a Blender-modeled globe are unnecessary.
- **OpenFreeMap**: free vector tiles, styles, and fonts with no API key. Chosen basemap.
- **Our World in Data**: per-chart CSV + metadata JSON at `https://ourworldindata.org/grapher/<slug>.csv?v=1&csvType=full&useColumnShortNames=true`.
  Long-run series exist, but coverage before 1950 is thin (life expectancy: ~36 countries in 1920, ~259 from 1950).
  That is real; it shows as gray.
- **CShapes 2.0**: 710 polygons, 1886–2019, independent states and colonial dependencies, Gleditsch–Ward codes,
  start/end dates per polygon. Direct GeoJSON download (26 MB). **License CC BY-NC-SA 4.0 (non-commercial).**
- **aourednik/historical-basemaps**: world snapshots from 123,000 BCE to 2010 (e.g. 1000, 1100, 1200, 1279, 1300, 1400, 1492, 1500, ... 1880, 1900, 1914, 1920, 1930, 1938, 1945, 1960, 1994). GPL-3.0. For the deep-history extension.

## Milestones

### M1: the core loop

- Vite + TS + MapLibre app, dark minimal style, globe ⇄ Mercator toggle.
- Modern borders from Natural Earth (admin 0, 1:50m) as a single border snapshot, with our own country labels and
  basemap city/town labels by zoom.
- One metric (life expectancy, OWID) as a choropleth, gray for no data, fixed color domain.
- Timeline scrubber (1900 → latest), play button, keyboard arrows.
- Hover tooltip (name, value, data year), legend with a small world-trend sparkline.

### M2: historical borders

- CShapes 2.0 → one snapshot per distinct border configuration (1900–2019), with crosswalk weights to modern ISO3
  computed by area overlap against Natural Earth. Natural Earth snapshot covers 2020+.
- Tooltip shows countries that no longer exist ("Austria-Hungary, 1867–1918") and colonial status.

### M3: more metrics

Extreme poverty (long-run, cost-of-basic-needs), undernourishment / famine deaths, child mortality, literacy,
democracy (V-Dem electoral democracy index), happiness (WHR, 2005+), GDP per capita (Maddison), conflict (UCDP/PRIO
armed conflict deaths and Correlates of War). War gets a distinct "at war" overlay, not just a choropleth.

### M4: deep history (→ 1000 CE)

Cliopatria borders before 1886 (see docs/research/deep-history.md), sparse long-run series (Maddison, OWID long-run), config range extended,
timeline with non-linear scale (more room for recent centuries).

## Status

- [x] M1 — globe/flat toggle, life expectancy choropleth, timeline, tooltip, legend
- [x] M2 — CShapes borders by year, dependency status, lifespans, period-correct names and renames
- [x] M3 — 9 metrics (OWID, Gapminder, V-Dem, WHR) + War (Wikidata 1900–1945, UCDP/PRIO 1946+)
- [x] Feedback round 1 — larger timeline, instant scrubbing (`pnpm perf`), playback speed and loop range, stars
- [x] Sovereignty view — controller per territory and year, ranked legend with flags
- [x] Feedback round 2 — place ruler history, tooltip source line, estimate flags, PIP lineup poverty, WDI literacy
- [x] M4 — 1000 CE–present: Cliopatria 1000–1885, CShapes 1886–2019, sovereignty 1000+, wars 1800+,
  Maddison long-run GDP, piecewise timeline and chart scale. Open: sparse metrics before 1800
- [x] Certainty grades (estimate/uncertain hatching) for metrics and wars; wars from Wikidata and reviewed Wikipedia facts back to 1000. Open: 111 checklist wars still unresolved (see pipeline/wikidata-review.md)
