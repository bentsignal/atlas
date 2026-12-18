# Atlas — agent guide

The product is called **Atlas**. The repository, Pages URL path, pipeline package and dev hooks keep the
old `chronoglobe` name. `index.html` carries the favicon, apple touch icon and Open Graph tags (`public/og.png`,
1200×630 screenshot of the app; the Open Graph URLs are absolute).

Read this before changing anything. Keep it current when architecture or conventions change.

## Vision

A clean, minimal website for seeing how the state of the Earth and its people has changed over time, so people can
settle "was it better or worse back then?" by looking. Two views (3D globe, flat Mercator), metrics drawn as
choropleths, a timeline you scrub, and borders that change with the year. The UI stays out of the way: no chrome
beyond a metric picker, the timeline, a legend, and info for whatever the pointer is on.

Non-negotiables:

- **No data is gray, always.** A missing value must never look like a low value. The metric palette contains no grays.
- **Honesty over coverage.** Never invent values. Weak or disputed claims may be shown only with their certainty grade (see Certainty). Filling a gap from a nearby year is allowed only within the metric's
  `tolerance`, and the tooltip must say which year the value actually comes from.
- **One color language.** Evaluative metrics use the same bad → good ramp, flipped per metric via `higherIsBetter`, so
  "redder = worse" holds everywhere.
- **Static site.** No server, no API keys. Everything the app needs is a static file under `public/data/`.
- **Time range is config, not code.** Year limits live in `src/config.ts`. Cliopatria starts in 1000, CShapes in 1886.
  War coverage starts in 1000.
- Configure timeline year and position breakpoints in `TIMELINE_SCALE` in `src/config.ts`. Each metric uses the full track.

## Layout

```
pipeline/            Python (uv) preprocessing. Downloads raw data, writes public/data/.
  pyproject.toml
  chronoglobe_pipeline/...
data/raw/            Downloaded source files. Gitignored. Re-created by the pipeline.
public/data/         Pipeline output. Committed. Loaded lazily by the app.
src/                 Vite + TypeScript frontend (MapLibre GL JS).
docs/PLAN.md         Milestones and status.
docs/DATA_SOURCES.md Every dataset: source URL, license, citation, how it is used.
```

Commands: `pnpm install`, `pnpm dev`, `pnpm build`, `pnpm typecheck`. Pipeline: `cd pipeline && uv run python -m chronoglobe_pipeline <step>`.
Run `pnpm perf` before pushing UI/perf-sensitive changes. Start `pnpm dev` first (default `http://localhost:5173/`,
or pass its URL to `pnpm perf`). Headless Chrome uses the available GPU. Software rendering can be much slower.
Deploy: every push to `main` builds and publishes to GitHub Pages (`.github/workflows/pages.yml`) at
https://bentsignal.github.io/chronoglobe/. Shawn tests from another machine, so finish each piece of work by pushing
and confirming the Pages run succeeded; that link is how he reviews.
Visual check without a browser session: `node scripts/screenshot.mjs http://localhost:5173/ out.png [waitMs] [w] [h] [js]`
(headless Chrome via CDP; the optional `js` runs before capture, e.g. to set the year or projection).

## Stack

- **MapLibre GL JS** (v6) for both projections (`globe` and `mercator`), toggled at runtime.
- Keep snapshot polygons tiled while scrubbing. Set whole-layer opacity from `borderSource` global state
  to skip inactive snapshots. Feature state controls version visibility and color. Hit tests must skip
  inactive versions. Only active names enter the separate label source so hidden names cannot block placement.
- **Basemap:** OpenFreeMap vector tiles (`https://tiles.openfreemap.org/planet`, OpenMapTiles schema), drawn with our
  own minimal style in `src/map/style.ts`. Fonts from `https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf`.
  The basemap supplies water, land, and city/town/village labels only. **Country borders and country labels come from
  our own border data**, never from the basemap, because they must change with the year.
- **Frontend:** Vite + TypeScript, no UI framework. Plain DOM modules. Keep dependencies few.
- **Pipeline:** Python 3.13 via `uv`, with shapely for geometry. Run `pnpm install` at the root first for mapshaper.
  Run `borders` (Natural Earth), `cshapes` (July 1) and `cliopatria` (inclusive source years). Each updates the
  snapshot index. Both historical steps use the same unsimplified population crosswalk. Through 1885 fit each
  contemporary map to the dissolved Natural Earth 1:50m land mask, then simplify shared edges with Shapely.
  Limit coastal corrections to about 15 km, apart from islands at least 90% covered by a single claimant.
  Use displayed land for Cliopatria areas and labels. Split into files only after computing weights.
  Mapshaper simplifies all CShapes versions together.
  Run `sovereignty` and `conflicts` after all three border steps, then `metrics`.

## Data contract (`public/data/`)

All files are JSON/GeoJSON, UTF-8, WGS84. Round coordinates to 3 decimals in border files and 2 for label points.

### Border snapshots

`public/data/borders/index.json`

```json
{ "snapshots": [
  { "id": "cliopatria-early", "from": 1000, "to": 1401, "file": "cliopatria-early.geojson" },
  { "id": "cliopatria-1402", "from": 1402, "to": 1608, "file": "cliopatria-1402.geojson" },
  { "id": "cliopatria-1609", "from": 1609, "to": 1720, "file": "cliopatria-1609.geojson" },
  { "id": "cliopatria-1721", "from": 1721, "to": 1799, "file": "cliopatria-1721.geojson" },
  { "id": "cliopatria", "from": 1800, "to": 1847, "file": "cliopatria.geojson" },
  { "id": "cliopatria-1848", "from": 1848, "to": 1885, "file": "cliopatria-1848.geojson" },
  { "id": "cshapes", "from": 1886, "to": 2019, "file": "cshapes.geojson" },
  { "id": "ne-modern", "from": 2020, "to": 2100, "file": "ne-modern.geojson" }
] }
```

- Snapshots cover inclusive year ranges and must not overlap. The app picks the snapshot whose range contains the
  current year; a year with no snapshot shows no borders.
- `id` is stable and file-safe.

`public/data/borders/<id>.geojson`: a FeatureCollection of (Multi)Polygons. A snapshot may hold several versions of
the same country over time: features with `from`/`to` are shown only in years inside that range, so one file can cover
decades of border changes without duplicating unchanged geometry. Feature `properties`:

| key | type | meaning |
|---|---|---|
| `id` | string | Unique in the file (MapLibre `promoteId: "id"`, used for feature-state). Prefix says the source: `iso:FRA`, `gw:220:19190628` (CShapes: gwcode + version start date), `hb:<slug>`. |
| `entity` | string, optional | The political entity this polygon version belongs to, shared across its versions (`gw:220`). Defaults to `id`. |
| `name` | string | Display name as of that period (e.g. "Austria-Hungary"). |
| `names` | `[[fromYear, name], ...]`, optional | Renames inside one border version, sorted by year (e.g. `[[1886,"Persia"],[1935,"Iran"]]`). The name shown in year Y is the last entry with `fromYear ≤ Y`; `name` is the fallback. |
| `from`, `to` | number, optional | Inclusive years this polygon version is shown. Omitted = whole snapshot range. |
| `entityFrom`, `entityTo` | number, optional | First/last year the entity exists in the source data (for "existed 1918–1991"). A value equal to the source's coverage edge means "at least since/until". |
| `members` | `[{ "iso3": string, "w": number, "s": number }]` | Crosswalk to modern ISO 3166-1 alpha-3 codes used by metric files. `w`: the estimated share of this polygon's **population** living in the part that is today that country (population-weighted where population data exists, else area share); weights sum to ≤ 1. `s`: the share of that modern country's area that lies inside this polygon. Empty array if nothing maps. |
| `labelLon`, `labelLat` | number | Label anchor inside the polygon (pole of inaccessibility). |
| `areaKm2` | number | For sovereignty shares, label priority and filtering tiny islands at low zoom. Cliopatria uses the final displayed land area. |
| `status` | string, optional | `"independent"`, `"dependency"`, etc., when the source says so. |

### Sovereignty (`public/data/sovereignty.json`)

Run `uv run python -m chronoglobe_pipeline sovereignty` after `borders`, `cshapes` and `cliopatria`.
Use the active border key (`entity ?? id`), Cliopatria source years through 1885 and July 1 thereafter.

```json
{
  "startYear": 1000, "endYear": 2024,
  "states": {
    "gw:200": {"name": "United Kingdom", "color": "#e76c86", "flags": [[1886, "flags/gw200-1886.svg"]]}
  },
  "owners": {"gw:750": [[1886, 1947, "gw:200"]], "iso:GRL": [[2020, 2024, "iso:DNK"]]}
}
```

- Each `owners[key]` entry is `[from, to, controller]` inclusive. Resolve this first, including explicit
  `null` for unknown Cliopatria control even if the key was sovereign in other years. Without a matching
  entry a CShapes dependency is unknown. Otherwise use the feature's own key if present in `states`.
  Missing controllers and years outside coverage are gray. Never infer control from statistical members.
- Use the controller's active border name for that year, with `states[key].name` as fallback. Colors identify
  controllers across linked hb/GW/ISO keys. They carry no value judgment.
- The tooltip follows the hovered polygon's label point through all snapshots. Cache the barcode and controller
  spans per polygon version. Merge adjacent years only when both the displayed name and color match.
- Run `metrics` to register `kind: "sovereignty"`. The legend ranks eight controllers by share of world land and
  tracks the share under foreign control. `landKm2` (modern Natural Earth land, no Antarctica) is the denominator,
  so unknown control and land without a polygon both count as "No data".
- Use the last flag entry at or before the year. Paths are relative to `public/data/`. No entry or a
  `null` path means hide the flag until the next entry. See `flags/ATTRIBUTION.md` for file credits.
- See `pipeline/README.md` for review tables, unassigned territories and dominion treatment.

### Metrics

`public/data/metrics/index.json`

```json
{
  "metrics": [{
    "id": "life-expectancy",
    "kind": "numeric",
    "title": "Life expectancy",
    "unit": "years",
    "decimals": 1,
    "higherIsBetter": true,
    "domain": [20, 85],
    "scale": "linear",
    "tolerance": 5,
    "description": "Period life expectancy at birth.",
    "source": { "name": "Our World in Data", "url": "https://ourworldindata.org/grapher/life-expectancy", "license": "CC BY 4.0", "citation": "..." },
    "startYear": 1900,
    "endYear": 2023,
    "file": "life-expectancy.json"
  }]
}
```

- `src/metric.ts` selects the map, legend and tooltip behavior by `kind`. Older entries default to `numeric`.
- `domain` is the fixed color range across all years (fixed, so colors compare across time). Values outside are clamped.
- `scale` is `"linear"` or `"log"`.
- Optional `defaultYear` opens the metric at the last year with ≥25% of peak country coverage. It defaults to `endYear`, the last stored year.
- `tolerance` is the max number of years the app may borrow a value from the nearest observed year.

`public/data/metrics/<id>.json`

```json
{ "id": "life-expectancy", "startYear": 1900, "endYear": 2023,
  "world": [32.0, null, ...],
  "values": { "FRA": [47.1, null, ...], "IND": [...] },
  "estimated": { "IND": [1900, 1901] } }
```

- `world` and `values` arrays are dense, indexed by `year - startYear`, with `null` for missing data. Keep only
  source values. The pipeline must not interpolate gaps.
- Optional `estimated` maps ISO3 codes to sorted calendar years of source estimates (modeled, interpolated,
  extrapolated or nowcast). Unlisted values count as observed. Show `Estimate` in the numeric tooltip if any
  contributing value is flagged for its actual year after tolerance lookup. Map colors are unchanged.
- Keys of `values` are modern ISO3 codes only. Regional aggregates (OWID codes starting `OWID_`, continents, income
  groups) are dropped, except the world series, which goes in `world`.

### Mapping metric values onto a polygon

For polygon P in year Y: for each `members` entry with a value (after tolerance lookup), take the `w`-weighted mean.
Show a value only when the members that have data cover at least 50% of P's population (sum of their `w` ≥ 0.5); otherwise
P is gray. The tooltip flags values that come from a different year or that are built from several modern countries.

### Conflicts (`public/data/conflicts.json`)

War is not a numeric choropleth: it is a per-year list of which political entities took part in which armed
conflicts. Each year uses the active border keys (`entity ?? id`, e.g. `hb:france`, `gw:220` or `iso:FRA`).
The tooltip barcode joins continuing Cliopatria entities to GW via `gwByHb` from `cliopatria_gw.csv`
and modern entities via `gwByIso3`. Years without a polygon stay gray.

```json
{
  "startYear": 1000, "endYear": 2024,
  "conflicts": [
    { "name": "World War I", "type": "interstate", "from": 1914, "to": 1918, "source": "wikidata" }
  ],
  "years": { "1914": { "gw:255": [[0, 2]], "gw:200": [[0, 2]] } },
  "gwByIso3": { "USA": 2, "FRA": 220 },
  "gwByHb": { "hb:united-states": 2, "hb:france": 220 }
}
```

- `conflicts[i].type`: `interstate`, `civil`, `internationalized-civil`, `extrastate` (colonial/imperial).
- `years[Y][entity]` = list of `[conflictIndex, level]`; level `2` = war (selected war before 1946, ≥ 1,000 battle deaths that year thereafter),
  `1` = minor armed conflict (25–999 battle deaths, UCDP only, so only from 1946). Entities absent from a year were not
  recorded in any conflict that year.
- Published sources are Wikidata (CC0, 1000–1945), reviewed English Wikipedia facts (CC BY-SA, before
  1800) and UCDP/PRIO (1946+). Only local builds may replace the
  Wikidata period with Correlates of War (`CHRONOGLOBE_INCLUDE_COW=1`, starts 1900). Never publish COW without permission.
- Wikidata coverage is selective. Resolve each state QID by year using non-overlapping inclusive intervals
  in `wikidata_states.csv`. Leave gaps unmapped. Apply reviewed participation dates and check active Cliopatria
  years through 1885 and July 1 GW entities from 1886. Min's battles only cross-check participants and years.
  Fold component conflicts into their parent for overlapping years. No minor level or annual death threshold applies.
  Check early omissions against `wikidata_checklist.csv`. Use `wikidata_curated.csv` for sourced belligerents
  and inclusive campaign dates. These replace that party's P710 span before folding. Grade 2 unless a dated
  event corroborates the year. Mark disputed or approximate claims 1. Keep gaps between campaigns.
  See `pipeline/README.md` for the selection rules and review tables.
- In UCDP a country counts when it is a primary warring party at the conflict's intensity. Secondary parties count at the
  conflict's intensity in interstate conflicts, as level 1 in internationalized civil conflicts, and not at all when
  10+ states are secondary on one side (UN missions, large coalitions). Not merely being the location.
- In the app, the conflict layer is a metric with `"kind": "conflict"` in `metrics/index.json`: polygons are colored
  by the highest level that year using the shared ramp (no conflict = good end, minor = orange, war = bad end).
  Outside conflict coverage, polygons are gray and the world series has a gap.

### Certainty

Every claim the map shows carries one of three certainty grades, so weakly documented history can be shown without
passing it off as fact. Grades come only from objective signals in the sources (source flags, date precision,
corroboration), never from our own opinion of a claim.

| grade | name | meaning |
|---|---|---|
| 3 | documented | Observed or directly recorded. The default; never written to files. |
| 2 | estimate | Modeled, interpolated, extrapolated or nowcast by the source, or a claim whose year is inferred from a wider span. |
| 1 | uncertain | The source marks it circa, disputed or possible, dates are coarser than a year, or sources disagree. |

- Metric files: `estimated` lists grade 2 years, optional `uncertain` (same shape) lists grade 1 years.
- Conflicts: an optional third element in `years[Y][entity]` entries, `[conflictIndex, level, grade]`, omitted = 3.
- A polygon's grade is the lowest grade among the values that produce its color (all contributing metric members; for
  conflicts the best-graded conflict at the displayed level).
- The map draws grade 2 with a sparse diagonal hatch and grade 1 with a dense one, over the normal color. Hatching never
  replaces the color and never applies to gray. The legend shows the two hatch swatches ("Estimate", "Uncertain") only
  when the current metric has graded values. The tooltip says "Estimate" or "Uncertain" next to the value or conflict.

## Conventions

- Record every new dataset in `docs/DATA_SOURCES.md` (URL, license, citation, what we use it for) in the same change.
- Never commit `data/raw/`. Pipeline output under `public/data/` is committed and should stay small (aim < 5 MB per file,
  gzip-friendly).
- TypeScript strict mode. No `any` without a comment saying why.
- UI: minimal and quiet. Dark theme. No modal dialogs, no toolbars. Info appears on hover/click and disappears after.

## UI rules (strict — the orchestrator rejects work that breaks these)

This is a tool, not a product page. It shows data and gets out of the way.

- **No marketing copy.** No taglines, headlines, welcome text, onboarding, "Explore how the world has changed…",
  "Discover", "Insights", exclamation marks, or emoji. Text on screen is only data, units, names, years, and terse
  labels ("No data", "World", "Source").
- **No extra chrome.** The only persistent UI is: metric picker + legend (top-left), timeline (bottom), projection
  toggle, attribution. Nothing else unless the orchestrator asks for it. No hero overlays, banners, badges, toasts,
  splash screens, help panels, keyboard-shortcut cards, or decorative gradients/glows.
- **Tooltip shows facts only**: name, value + unit, data year if different, the trend sparkline. No sentences.
- **Styling:** flat, small, low-contrast panels; one font; no drop shadows beyond a faint one, no glassmorphism,
  no animations beyond what is functional (≤150 ms fades). Numbers use tabular figures.
- When unsure whether to add something: don't.
- Commits: small and coherent, imperative subject line.
