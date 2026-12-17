# Chronoglobe data pipeline

Run `pnpm install` at the repository root to install mapshaper. From this directory,
run `uv run python -m chronoglobe_pipeline all` to build and validate the datasets.
uv manages Python 3.13 and the Python dependencies.

| Step | Result |
| --- | --- |
| `borders` | Writes Natural Earth countries except Antarctica to `public/data/borders/ne-modern.geojson` for 2020 onward. |
| `cshapes` | Writes July 1 borders for 1900–2019 to `public/data/borders/cshapes.geojson`. Reports border changes, status counts, unmatched GW codes, mixed cases, spot checks, and any area weighting due to missing OWID population data. |
| `metrics` | Writes observed OWID values to `public/data/metrics/<id>.json` and metadata to `public/data/metrics/index.json`. Missing years stay null. |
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

## Conflicts

Run `uv run python -m chronoglobe_pipeline conflicts` after both border steps.
**Check [COW terms](https://correlatesofwar.org/data-sets/) before distributing
the output.** Commercial use is prohibited. Obtain permission before posting
the derived data. See [data sources](../docs/DATA_SOURCES.md) for citations.

- For 1900–1945, COW inter-state and extra-state v4.0 and intra-state v4.1
  supply both participation periods. Each year of state participation counts
  as war. Intra-state wars with `Intnl = 1` are internationalized.
- For 1946–2024, UCDP/PRIO v26.1 supplies primary and secondary state parties
  on both sides. Location alone never counts. Level 1 means 25–999 battle
  deaths and level 2 means at least 1,000 in that conflict-year.
- Each source ID has one label and one type. Labels list up to three opponents
  by number of years present, with ties in source order. A civil conflict with
  any internationalized year is marked internationalized for its whole span.
  Dates span the first and last in-range source years, including any gaps.
  Only annual entries indicate participation.
- COW 345 through 1918 and UCDP 345 from 2006 identify Serbia (GW 340).
  Other state codes match GW directly. Unmatched July 1 participants are
  logged and omitted, even if this leaves a conflict with no mapped parties.
  From 2020, a checked GW-to-ISO3 table identifies Natural Earth features.
  Abkhazia and South Ossetia lack separate modern features.
