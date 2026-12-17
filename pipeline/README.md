# Chronoglobe data pipeline

Run `pnpm install` at the repository root to install mapshaper. From this directory,
run `uv run python -m chronoglobe_pipeline all` to build and validate the datasets.
uv manages Python 3.13 and the Python dependencies.

| Step | Result |
| --- | --- |
| `borders` | Writes Natural Earth countries except Antarctica to `public/data/borders/ne-modern.geojson` for 2020 onward. |
| `cshapes` | Writes July 1 borders for 1900–2019 to `public/data/borders/cshapes.geojson`. Reports border changes, status counts, unmatched GW codes, mixed cases, spot checks, and any area weighting due to missing OWID population data. |
| `metrics` | Writes published Gapminder and OWID series to `public/data/metrics/<id>.json` and metadata to `public/data/metrics/index.json`. Missing years stay null. |
| `conflicts` | Writes annual state participation for 1900–2024 to `public/data/conflicts.json`. Reports code mappings, unmatched parties, war spot checks and distinct participants by decade. |
| `validate` | Checks the generated files offline for duplicate border IDs, overlapping versions, invalid ranges, missing or invalid CShapes status, geometry and label issues, crosswalk weights, country codes, series lengths, conflict indices, levels, sources and active participants. |

Both border steps index all available snapshots in `public/data/borders/index.json`.

For each CShapes version, the pipeline checks July 1 of the first and last displayed
years against the Gleditsch–Ward state and microstate lists. It extends intervals
ending December 31, 2017 through 2019. If the endpoints disagree, July 1 of the
midpoint year (rounded down) determines the status for the entire version.
`independent` means the date falls within a listed interval. `dependency` covers
all other cases, including occupations and codes absent from both lists.

The historical crosswalk estimates each modern country's contribution by multiplying
its population nearest the version midpoint by its overlapping area fraction.
This assumes uniform population density within each modern country. Intersections use
the original boundaries before mapshaper simplifies the geometry for display.

Replace `all` with a step name to run it alone. Downloads are cached under
`data/raw/` at the repository root. Remove a cached file to refresh it on
the next build. Refresh each OWID CSV and its metadata together.

## Metrics

Run `uv run python -m chronoglobe_pipeline metrics` to report exact-year country
counts before any tooltip tolerance. Each numeric metric uses one provider for
all countries and the provider's own world series when available. The pipeline
does no interpolation or averaging across countries.

Four long-run series use [Gapminder Fast Track](https://github.com/open-numbers/ddf--gapminder--fasttrack).
Many early values are modeled or interpolated by Gapminder. Tolerance is zero.
The pipeline reads the country table's ISO3 field, maps `kos` to `XKX`, reports
unmapped codes and reads only `world` from the global CSVs. The country and
world files both include scenarios to 2100. The last included estimates are
set per release in [metrics.py](chronoglobe_pipeline/metrics.py).

| Indicator | Through | Reason for cutoff and processing |
| --- | --- | --- |
| Life expectancy v15 | 2023 | Last year of IHME GBD 2023. Later years include UN projections. |
| Under-five mortality v12 | 2021 | Last estimate year in UN WPP 2022. Divide by 10 before rounding to percent. Treat Monaco's 32 consecutive zeros in 1950–1981 as unreliable and leave them null. Retain isolated zeros. |
| Extreme poverty v1 | 2020 | Income Mountains treats later years as a hypothetical growth scenario. The $2.15/day line uses 2017 PPP. The separate World Bank metric uses $3/day at 2021 PPP. |
| GDP per capita v32 | 2024 | Gapminder's v32 methodology places the start of the IMF scenario in 2025. Values use 2021 international dollars. |

To refresh, update the `FAST_TRACK` commit, review the workbook versions,
definitions and projection cutoffs, and update [source links](../docs/DATA_SOURCES.md#gapminder-estimates).
Cache filenames include the commit prefix. Rerun `metrics` and `validate`.

## Conflicts

Run `uv run python -m chronoglobe_pipeline conflicts` after both border steps.
Then run `uv run python -m chronoglobe_pipeline metrics` to refresh the War index
before running `validate`.

- **1900–1945** uses [Wikidata](https://www.wikidata.org/). See
  [wikidata.py](chronoglobe_pipeline/wikidata.py) for the SPARQL. Queries use a
  generic user agent, deterministic batches and a cache keyed by query text.
  Refresh all `data/raw/wikidata-*.json` together and review the build log.
- Select dated wars and conquests (including subclasses), plus rebellions,
  revolts, armed conflicts, invasions and territorial disputes. Require an
  English Wikipedia article and either at least 1,000 recorded deaths (P1120,
  largest statement, not an annual count), two distinct mapped states, or
  explicit inclusion in [the review](chronoglobe_pipeline/wikidata_wars.csv).
  Its decision column specifies a type, a parent QID, or an exclusion. Omit
  series and merge component wars, battles and campaigns into the parent
  for overlapping years (P361 and reviewed indirect links). The Sino-Japanese
  war appears separately in 1937–1938, then under World War II.
- Use P710 participants and only named P527/P710 members of reviewed alliances.
  [State mappings](chronoglobe_pipeline/wikidata_states.csv) select sovereign
  parties and metropoles. GW lists several dominions separately. A participant
  defaults to the war's date range, narrowed by P580/P582 statement qualifiers.
  [Participation review](chronoglobe_pipeline/wikidata_participation.csv)
  supplies corrections and missing parties, including government forces in
  civil wars and named combatants from component events. Dates are inclusive,
  repeated rows allow gaps and empty dates exclude a party. Never infer
  combat from location, volunteers, aid or alliance affiliation alone.
- All early participation is level 2. Coverage is selective, especially for
  civil and colonial wars with missing dates, parties or English articles.
  The pipeline reports exclusions and each dropped party by year.
- **Local only**. Setting `CHRONOGLOBE_INCLUDE_COW=1` replaces the entire
  early period with COW inter-state and extra-state v4.0 and intra-state v4.1.
  Never publish that output without [permission](https://correlatesofwar.org/data-sets/).
  Clear the variable and rerun both steps before publishing.
- **1946–2024** uses UCDP/PRIO v26.1. Level 1 means 25–999 battle deaths
  and level 2 means at least 1,000 in that conflict-year. Primary and
  interstate secondary parties receive the conflict intensity. Small groups
  of internationalized civil war secondary parties receive level 1, and
  groups of ten or more on one side are omitted.
- COW 345 through 1918 and UCDP 345 from 2006 identify Serbia (GW 340).
  Unmatched July 1 participants are logged and omitted. From 2020 a checked
  GW-to-ISO3 table identifies Natural Earth features.
