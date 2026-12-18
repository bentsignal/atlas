# Chronoglobe data pipeline

Run `pnpm install` at the repository root to install mapshaper. From this directory,
run `uv run python -m chronoglobe_pipeline all` to build and validate the datasets.
uv manages Python 3.13 and the Python dependencies.

| Step | Result |
| --- | --- |
| `borders` | Writes Natural Earth countries except Antarctica to `public/data/borders/ne-modern.geojson` for 2020 onward. |
| `sovereignty` | After all three border steps, writes `public/data/sovereignty.json` for 1000–2024, licensed flag files and attribution. Reports unknown periods, mapped land shares and skipped licenses. |
| `cliopatria` | Writes six consecutive `cliopatria*.geojson` snapshots for 1000–1885 under `public/data/borders/`. Run after `cshapes` for the 1885/1886 area comparison. |
| `cshapes` | Writes July 1 borders for 1886–2019 to `public/data/borders/cshapes.geojson`. Reports border changes, status counts, unmatched GW codes, mixed cases, spot checks, and any area weighting due to missing OWID population data. |
| `metrics` | Writes published Gapminder, Maddison, World Bank PIP and OWID series to `public/data/metrics/<id>.json` and metadata to `public/data/metrics/index.json`. Missing years stay null. |
| `conflicts` | Writes annual state participation for 1000–2024 to `public/data/conflicts.json`. Reports code mappings, unmatched parties, war spot checks, distinct participants and Wikidata certainty shares by decade. |
| `validate` | Checks the generated files offline for duplicate border IDs, overlapping versions, invalid ranges, missing or invalid CShapes status, geometry and label issues, crosswalk weights, country codes, series lengths, conflict indices, levels, grades, sources and active participants. |

Each border step indexes all available snapshots in `public/data/borders/index.json`.

### Cliopatria

The [selection table](chronoglobe_pipeline/cliopatria_selection.csv) covers every
in-range POLITY name. Ignore RELATION rows. Drop duplicate parents whose components
cover their territory. Retain grouped holdings where the source has no finer rows.
Use inclusive years clipped to the 1000–1799 and 1800–1885 source windows. Smaller priority numbers win overlaps
only during shared years. Merge adjacent identical versions of the same name and entity.
Check simultaneous polygons both before and after simplification and rounding.
Weight unsimplified geometry with the same OWID population series as CShapes.
The same selection row supplies the entity on both sides of 1800. Omit status.

For display, [coast.py](chronoglobe_pipeline/coast.py) dissolves the modern
Natural Earth 1:50m countries excluding Antarctica. This keeps the same islands
and shoreline detail as the modern map without importing modern political lines.
Use the modern coast as a cartographic approximation throughout. For each
simultaneous political map, clip to land and complete an island when one source
polygon covers at least 90% and no other active polygon claims any of it.
For example, the original 1801 Spanish polygon covers about 99% of Cuba.
Keep explicit divisions such as Hispaniola.

Fill only otherwise unclaimed land within about 15 km of both the shore and
a source polygon. The limit accommodates the roughly 10 km mismatch at
Cuba’s coast while keeping unclaimed interiors open. Scale longitude by
the cosine of the midpoint latitude in 10° bands with overlapping search
margins. Split competing fills by nearest boundary using Voronoi cells of
points spaced at most 1 km apart. These corrections infer no new controller
records. Modern land and the original maps can both omit small islands.

Node the linework at 0.001°, giving rounding overlaps to the smaller polygon.
Simplify the shared edges at 0.16° and the whole coverage at 0.08°. Recompute
labels and spherical land areas on the exported polygons. A new neighbour
can split a display version. File boundaries at 1402, 1609, 1721, 1800 and
1848 keep each file under 5 MB. IDs use the clipped start year. Display splits
retain the original source version’s midpoint and statistical weights.

The [1885 to 1886 links](chronoglobe_pipeline/cliopatria_gw.csv) identify continuing
units for review. The report compares displayed Cliopatria land with original CShapes areas, with no adjustment for separate
colonies or differences in mapped territory. Links imply no controller assignment.

### CShapes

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
Keep versions spanning 1900 intact. For 1900–1919, restore the missing Buka and
Bougainville parts from GW 9401 to GW 912 before computing areas and weights.
Both reappear in GW 912 in 1920. See the [date checks](../docs/DATA_SOURCES.md).

Replace `all` with a step name to run it alone. Downloads are cached under
`data/raw/` at the repository root. Remove a cached file to refresh it on
the next build. Refresh each OWID CSV and its metadata together.

## Sovereignty

Run `uv run python -m chronoglobe_pipeline sovereignty` after `borders`, `cshapes` and `cliopatria`.
Rerun `metrics` when coverage changes to refresh the metric index.
Run `uv run python -m chronoglobe_pipeline validate` for an offline check.

[Cliopatria review](chronoglobe_pipeline/cliopatria_owners.csv) covers every mapped
entity-year in 1000–1885. Use the active `hb:` key for self-rule or another active
sovereign for dependencies. A blank emits an explicit null for uncertain control.
Review names, `MemberOf`, `Components`, COLDAT v3 and Wikidata dates together.
Count a separately governing territorial ruler as local, including imperial estates.
Leave uncertain vassals, grouped communities and contested holdings unassigned.
Use the Iberian Union for joint crown possessions while mapped as one polity.
Count British East India Company lands under Britain as chartered possessions.
Tributary ties alone do not establish control. Use July 1 for dated transfers within source intervals.
Composite territories and unmapped areas limit comparisons with 1886.

[Owner review](chronoglobe_pipeline/sovereignty_owners.csv) covers every July 1
that the displayed CShapes polygons mark as a dependency. The matching
[CShapes R archive](https://icr.ethz.ch/data/cshapes/cshapes_2.0.tar.gz) includes
`inst/extdata/cshapes_2_gw.topojson.xz`. Join its `gwcode` and inclusive
`start`/`end` dates to those polygons and inspect `owner` and `status`. The
GeoJSON distribution omits these fields. COLDAT v3 dyads in the notes corroborate
the colonial power for at least part of an interval. Its national units and
year-only dates cannot distinguish every occupation, partition or mandate.
See [sources](../docs/DATA_SOURCES.md) for date corrections.

- One power per polygon, including the mandatory power for mandates. Joint
  occupations use the CShapes proxy in the notes. Britain represents the
  Anglo-Egyptian condominium. New Hebrides has no historical polygon here.
- Canada, Australia, New Zealand and South Africa count as British through
  July 1931 (Statute of Westminster). The six Australian colonies precede
  federation in 1901. Cape Colony and Natal are British throughout. The Boer
  republics keep their GW keys until union but pass to Britain in 1902 under
  the Treaty of Vereeniging. Dependencies follow their controller.
- Shares divide the controller's summed `areaKm2` by all mapped area that
  year, including unassigned polygons.
  Coverage varies and excludes Antarctica. Front lines, every temporary occupation
  and legal recognition are outside the scope of this series.
- A blank owner is deliberate. Danzig (1919–1938) has no single sovereign,
  Morocco (1904–1911) has no identified external power, and the Mali Federation
  (1960) lacks a matching sovereign polygon. Never infer an owner for these years.
- For 2020–2024 the reviewed Natural Earth groups use separate feature IDs.
  Western Sahara and Siachen Glacier remain unassigned. Cook Islands and Niue
  are self-governing in free association. Separately drawn Palestine, Somaliland
  and Northern Cyprus retain their own keys.
- Major powers have fixed colors. Assign GW/ISO colors first, then 1800–1885 and finally
  earlier states whose polygons touch during overlapping years, including dependencies.
  In descending degree order maximize distance to the nearest assigned neighbor
  in RGB, preferring less-used colors on ties. [GW links](chronoglobe_pipeline/cliopatria_gw.csv)
  share colors across snapshots while keeping local names and distinct keys.

[Flag review](chronoglobe_pipeline/sovereignty_flags.csv) lists inclusive July
years, Wikidata item and Commons filename. Use the `hb:` key before 1886 and
the same filename for continuing designs. Modern state items use Natural Earth's
`WIKIDATAID` and the GW/ISO crosswalk. Historical items reuse the reviewed
Wikidata state table and add predecessor or successor items where necessary.
To check P41 statements and P580/P582 dates, run
`uv run python -c "from chronoglobe_pipeline.sovereignty import flag_candidates; flag_candidates()"`.
Review conflicting variants and undated statements against flag inception
(P163/P571) and the displayed polity's dates. The 1948–2026 North Korean
design uses P18 on the flag item because the country item only gives a later
design. For GW 815 through 1892, the flag represents the administration at
Huế (Annam and Tonkin). GW treats the combined polygon as independent despite
French protectorates and colonial rule in Cochinchina. Unknown periods stay
blank, including Austria-Hungary without a single reviewed P41 flag. A null
transition stops an earlier flag carrying forward.

The build checks Commons `imageinfo` metadata in batches. Only public domain,
CC0 and CC BY are eligible. SVGs under 20,000 bytes retain their original
content. For larger files Commons rounds a 64-pixel thumbnail request up to
120 pixels. A separate `uv run --with pypng` step resizes those PNGs to 64
pixels wide. Repeated designs share one file. Refresh the `data/raw/flag-*`
cache together and review skipped licenses and [attribution](../public/data/flags/ATTRIBUTION.md)
before publishing. The app makes no requests to Wikimedia.

## Metrics

Run `uv run python -m chronoglobe_pipeline metrics` to report exact-year country
counts before any tooltip tolerance. Numeric series keep every eligible year
through the last country value (`endYear`). When coverage falls below a quarter
of its peak, the index sets `defaultYear` to the last year meeting that threshold.
An explicit year in the URL takes priority. World series come from the provider.
The pipeline does no interpolation or averaging across countries.

Four long-run series use [Gapminder Fast Track](https://github.com/open-numbers/ddf--gapminder--fasttrack)
from 1800. V-Dem via OWID also starts in 1800 here.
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

### Metric certainty

Grade only stored country-years, before display rounding or tolerance lookup.
`estimated` (2) and `uncertain` (1) contain disjoint lists of calendar years by
ISO3. Grade 1 takes precedence. An unlisted value has no qualifying signal in
the reviewed sources. The world series has no grade field. The validator checks
both lists for existing values, integer years, strict ordering and overlap.
See [source files and credits](../docs/DATA_SOURCES.md#metric-certainty-sources).

- **Life expectancy.** The [historical input](https://www.gapminder.org/data/documentation/gd004/)
  is Gapminder v7 through 1949. Join its `Data & meta data` by name and year,
  using `V7_CODES` for renamed countries. Both source quality classes labelled
  “guesstimate” (3 and 4) get grade 1. This includes automatic interpolations
  explicitly placed in class 4 by the authors. For direct yearly or trend
  data, mark grade 2 only where the 1851–1949 adjustment towards IHME changes
  the v7 value by more than half a hundredth of a year, the Fast Track rounding
  margin. Leave modern IHME and UN values ungraded.
- **Child mortality.** In v7's `Data & sources by observation`, mark the two
  models based on life expectancy or infant mortality as grade 2 only through
  1949 and only if the v12 rate matches within half a hundredth per thousand.
  Country-specific switches to UN data prevent carrying tags across mismatches.
  The v12 `ABOUT` sheet describes extending the series with expected UN changes
  after 2019, so 2020–2021 get grade 2. Leave direct rates and unidentified
  historical fills ungraded.
- **Extreme poverty ($2.15).** [Income Mountains](https://www.gapminder.org/data/documentation/income-mountains-dataset/)
  estimates curves outside PovcalNet coverage. The Gapminder input starts
  in 1981. Earlier years get grade 2. The v1 release has no country-year
  flag separating survey curves from later fills, and the available input
  archive postdates v1. The $3 series uses its own survey rule below.
- **GDP per capita.** Through 1940 check the v32 series against the HIST
  workbook's `output` after allowing for a constant PPP conversion. Preserve
  `MAD_raw` benchmarks. Mark matching `manual_estimates` and gaps filled by
  `MADetxrap` (interpolated Maddison series extended using historical growth)
  as grade 2. The [v32 method](https://www.gapminder.org/data/documentation/gd001/)
  blends the historical and modern series over 1940–2010. Mark the interior
  years 1941–2009 as grade 2. Leave other historical inputs and later
  source substitutions ungraded where the method gives no specific flag.
- **Undernourishment.** Match FAOSTAT SDG item 24000, element 6121 to OWID
  by numeric country code, year and value. Grade 2 requires a note identifying
  projected inputs. FAO's `<2.5` bound (stored as 2.5 by OWID) stays
  ungraded: it lies at the best end of the color domain, so the color is
  exact. FAO's general model flag and three-year averaging are common
  to the indicator.
- **Literacy.** OWID's 1950 country values are UNESCO mid-century range
  midpoints (grade 2). For contemporary OWID and WDI rows, match UIS by ISO3,
  year and value to 0.01 percentage points. Mark `UIS_EST`, `NAT_EST` and
  explicit estimate source notes as grade 2. Other historical differences in
  age or definition alone give no grade.
- **Democracy.** The [review table](chronoglobe_pipeline/democracy_imputed.csv)
  gives grade 2 to scores inherited from another polity. To refresh, filter
  OWID's V-Dem garden `metadata.parquet` to `regime_imputed = true`, map
  country names through the Grapher CSV and group consecutive years by ISO3
  and `regime_imputed_country`. This preserves gaps and excludes overlaps with
  original V-Dem records. Only existing scores receive a grade.
  Join v16 high, central and low indicators by entity and year and verify the
  central score. The [V-Dem intervals](https://www.v-dem.net/documents/71/methodology_v16.pdf)
  capture 68% posterior probability. For the 28,997 included country-years
  the median width is 0.034 and the 95th percentile is 0.122. Grade 1 flags
  the widest tail, strictly above 0.122 at source precision (0.001), leaving
  ties together. This cutoff is a Chronoglobe choice. Recheck the distribution
  and imputation table together on a version change.
- **Happiness.** Gallup survey responses are averaged over a three-year
  window ending in the displayed year. OWID provides no country-year flag
  for a modeled replacement. Leave these survey averages ungraded.

### Long-run GDP per capita

The [Maddison Project Database 2023](https://doi.org/10.34894/INZBF2) supplies
`gdp-per-capita-long-run` in constant 2011 international dollars. Keep this series
separate from Gapminder's 2021 dollars. Read `gdppc` from the workbook's `Full data`
sheet from 1000 through 2022. That sheet and the official Stata file date five
benchmarks to 1150 (CHN, EGY, IRQ, JPN, TUR). The wide `GDPpc` sheet says 1120.
Exclude CSK, SUN and YUG because each covers multiple modern countries. This
leaves 166 ISO3 codes. Use only `World GDP pc` from `Regional data` for the world
series, which has 21 values starting in 1820. Preserve source precision and
round to whole dollars for display.

The [2023 update](https://doi.org/10.1111/joes.12618) describes both direct
benchmarks and indirect models before 1820. Use the workbook's `Sources` and
the paper's discussion of new estimates to identify grade 2 series. Through
1799 these include Spain from 1270, France from 1276, Poland from 1409,
Mexico from 1550 and Peru from 1600. Wu's model covers China in 1952–2008.
Krantz explicitly calls the Swedish series tentative, so mark 1300–1559 as
grade 1. Another Swedish source begins in 1560. Leave other benchmarks ungraded
where no source-specific signal was identified. Territorial definitions vary.

A ±25-year tolerance lets
nearby years show a dated benchmark while leaving 49 years uncovered between
isolated benchmarks a century apart. This also applies to later gaps and the
world series. The fixed logarithmic range of 400–60,000 gives equal color
steps to equal ratios and covers over 99% of country values. Values beyond
the color range remain intact in the data. See the [original sources](../docs/MADDISON_SOURCES.md)
when updating the release.

### World Bank poverty estimates

The $3/day series uses [PIP](https://pip.worldbank.org/) at 2021 PPP. The annual
lineup (`fill_gaps=true`) covers 1981–2026 without gaps, so tolerance is one
year. Use national rows and the World Bank's `WLD` aggregate from `pip-grp`.
For each lineup year, prefer the direct survey (`fill_gaps=false`,
`estimation_type=survey`) matching PIP's reporting year and welfare type.
This handles fractional survey dates and years with both income and consumption
surveys. Each country's `estimated` list marks the remaining projections and
nowcasts, including model estimates for countries without surveys. To refresh,
update the PIP release in [metrics.py](chronoglobe_pipeline/metrics.py) and
the [source links](../docs/DATA_SOURCES.md), then rerun `metrics` and `validate`.

### Literacy

Keep every OWID value and its world series. Fill only empty country-years with
World Bank WDI `SE.ADT.LITR.ZS` (adult literacy, both sexes, ages 15+, percent).
The WDI country metadata's Region field excludes aggregates. The app applies
the same ±10-year tolerance after the merge.

The 2026-12-16 [WDI archive](https://api.worldbank.org/v2/en/indicator/SE.ADT.LITR.ZS?downloadformat=csv)
added 65 candidates against the full OWID CSV. All matched the November 2026
[UIS adult series](https://api.uis.unesco.org/api/public/data/indicators?indicator=LR.AG15T99&footnotes=true&indicatorMetadata=true).
Of the ten potential gains around 2022, BRN, HKG, KAZ, PRT and TJK are census
figures. LCA and GNQ are household surveys. LCA asked the question from age
three, but UIS tabulates the adult rate for ages 15+. CRI is a UIS estimate.

Exclude CZE 2016, HUN 2001 and 2022, ARM 2024, ZAF 2022 and CYM 2021 because
they use schooling as a proxy. Also omit the identical CYM 2025 estimate,
whose basis is unclear. KIR 2010 covers Kiribati language only. PAK and SLE
2025 document reading alone. Preserve all existing OWID rows.

The 55 WDI additions are listed below. An asterisk marks a UIS estimate,
including surveys where UIS modeled older ages.

| Year | ISO3 |
| --- | --- |
| 2000 | TUR |
| 2006 | LBY |
| 2007 | SWZ |
| 2008 | LBR MWI |
| 2009 | MLI |
| 2010 | TJK |
| 2011 | HRV |
| 2016 | HKG LCA |
| 2019 | TUV\* UGA |
| 2020 | PAK TJK |
| 2021 | BRN HKG KAZ MAC NPL PRT RWA TON |
| 2022 | MUS |
| 2023 | EGY GNQ PAK RWA |
| 2024 | CHL COM EGY ETH\* IRN MWI\* OMN PAK |
| 2025 | ARE ARG\* BOL BRA COL CRI\* DOM ECU GMB GTM IND IRQ\* JOR MEX PAN PRY PSE RWA\* SLV THA |

To refresh, replace `data/raw/wdi-SE.ADT.LITR.ZS.zip` and the OWID CSV and
metadata together. The reviewed WDI data CSV has SHA-256
`889a249445e143fc84c4630a4e1aab4f867b10dc67e6997d0e38dded6b69accc`.
Compare new country-years with UIS footnotes and WDI's `footnote=y` API.
Refresh `uis-LR.AG15T99.json` too. Update `LITERACY_EXCLUSIONS` and the table above.

## Conflicts

Run `uv run python -m chronoglobe_pipeline conflicts` after `borders`, `cshapes` and `cliopatria`.
Then run `uv run python -m chronoglobe_pipeline metrics` to refresh the War index
before running `validate`.

- **1000–1945** uses [Wikidata](https://www.wikidata.org/) with reviewed
  English Wikipedia dates and belligerents before 1800. See
  [wikidata.py](chronoglobe_pipeline/wikidata.py) for the SPARQL. Queries use a
  generic user agent, deterministic batches and a cache keyed by query text.
  Refresh all `data/raw/wikidata-*.json` together and review the build log.
- Select dated wars and conquests (including subclasses), plus rebellions,
  revolts, armed conflicts, invasions and territorial disputes. Require an
  English Wikipedia article and either at least 1,000 recorded deaths (P1120,
  largest statement, not an annual count), two distinct mapped states in the same year, or
  explicit inclusion in [the review](chronoglobe_pipeline/wikidata_wars.csv).
  Its decision column specifies a type, a parent QID, or an exclusion. Explicit
  decisions take precedence over P361 and series classification. Two reviewed
  series group overlapping Napoleonic and Spanish American campaigns. Include
  dated items outside the normal classes via `EXTRA`. Otherwise omit series
  and merge component wars, battles and campaigns into the parent
  for overlapping years (P361 and reviewed indirect links). The Sino-Japanese
  war appears separately in 1937–1938, then under World War II.
- Use P710 participants and only named P527/P710 members of reviewed alliances.
  [State mappings](chronoglobe_pipeline/wikidata_states.csv) select sovereign
  parties, metropoles and separately drawn belligerents. The `code` field holds
  a GW number or a Cliopatria-only `hb:` key. Resolve the QID in each year
  for selection, dated evidence and published participation. A QID may
  change keys, but its inclusive intervals cannot overlap. Gaps stay
  unmapped. Multiple QIDs on one combined polygon count as one state.
  Through 1799 use direct keys in the early Cliopatria snapshots. Before 1886 resolve numbers
  through [reviewed continuations](chronoglobe_pipeline/cliopatria_gw.csv).
  Require an active polygon every year. GW lists several dominions separately. A participant
  defaults to the war's date range, narrowed by P580/P582 statement qualifiers.
  [Participation review](chronoglobe_pipeline/wikidata_participation.csv)
  supplies corrections and missing parties, including government forces in
  civil wars and named combatants from component events. Dates are inclusive,
  repeated rows allow gaps and empty dates exclude a party. Never infer
  combat from location, volunteers, aid or alliance affiliation alone.
- All early participation is level 2. Coverage is selective, especially for
  civil and colonial wars with missing dates, parties or English articles.
  The pipeline reports exclusions and each dropped party by year.
- The [early review](wikidata-review.md#extension-to-1000) covers long
  series, shared polygons, campaign dates and sparse early coverage.
  The [coverage audit](wikidata-review.md#early-war-coverage-audit) describes
  the list selection, area ranking, known gaps and comparison with the previous build.
  The [Min cross-check](wikidata-review.md#min-cross-check) checks 1823–1899 participants and years
  against Eric Min's battles. No annual intensity is derived from battles.
- **Local only**. Setting `CHRONOGLOBE_INCLUDE_COW=1` starts the file at 1900
  and uses COW inter-state and extra-state v4.0 and intra-state v4.1 through 1945.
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

### Reviewing missing early wars

Start with the [checklist](chronoglobe_pipeline/wikidata_checklist.csv).
Check the English sitelink, classes, dates, P710 qualifiers and parent before
adding a decision. Verify active polygon keys in every proposed year, including
any changes of dynasty or shared map. Record a war once by QID. Leave the QID
empty for list entries without an identified war item. Never substitute a
ruler, state or unlinked battle for the war.

For a `fixed` item missed by the original queries the pipeline verifies its
QID against the English sitelink, uses the reviewed checklist title and
inclusive article dates, logs any disagreement with P580/P582 and requests
P710. Existing candidates retain their Wikidata bounds. Explicit decisions
in [the war table](chronoglobe_pipeline/wikidata_wars.csv) allow a single
mapped government, or dated campaigns within a series. Keep separate wars
distinct. The `folded` checklist rows track extra P361 components for
evidence only in overlapping years. Both groups use separate query batches.

Use [curated participation](chronoglobe_pipeline/wikidata_curated.csv) for
English Wikipedia infobox belligerents and dates. Check the article for
later entry, withdrawals, truces, uncertainty and disputed parties. Record
only facts, a source URL and a short original note. Each row is one inclusive
interval for a war and state QID. Repeated rows replace that pair’s P710 span
with the union of their intervals before selection and folding. A gap removes
that claim. Other parties and independently dated components still count.
The build rejects unknown wars and participants, overlapping intervals,
unmapped years, dates outside the war or after 1799, missing sources or notes,
and collisions with the explicit participation review. Keep the JSON source
as `wikidata` for this QID-based series. Article provenance stays in the CSV.

### War participation certainty

Grade each selected Wikidata conflict, entity and year once. Keep the best
grade across mapped actors and folded components in overlapping years.
Grading never adds participants or changes intensity. Each entry is
`[conflictIndex, level, grade]` with grade 3 omitted. UCDP and local COW
always use the two-element form. The decade report counts each conflict
separately and ends the Wikidata series in 1945.

- **Documented (3)** takes precedence. Accept explicit inclusive dates in
  [the participation review](chronoglobe_pipeline/wikidata_participation.csv)
  or a matching dated event. Follow one or more P361 links from the event
  to the war. Require a P710 participant that maps to the same border entity
  in that year under the reviewed state dates. Use P585 or the inclusive
  P580–P582 interval, with precision ≥9 (year or finer) on each date used.
  A lone endpoint does not establish an interval.
- **Uncertain (1)** applies if either war date has precision below 9 or
  the war's P580, P582 or relevant P710 statement carries an uncertainty
  qualifier (P1480). See `UNCERTAIN` in [wikidata.py](chronoglobe_pipeline/wikidata.py)
  for the QIDs, including circa, disputed, possibly and presumably.
  A folded claim retains the originating war's date and participant flags.
- **Estimate (2)** covers all other years inferred from war or participant spans.

Curated rows start at 2, including single-year expeditions. Only matching
dated Wikidata events can promote these claims to 3. Explicitly approximate,
disputed or conflicting article claims use 1 even when an event matches.
An independent stronger claim for the same mapped entity can still win.

Eric Min's [reviewed battles](wikidata-review.md#min-cross-check) also
corroborate grade 3 for 1823–1899. Match `iwdNum` to a war and an individual
attacker or defender to a reviewed state using `MIN_WARS` and `MIN_STATES`.
Use inclusive battle years only. Skip composite labels such as “Allies”,
unmatched sides and years outside selected participation. Cache the TSV as
`data/raw/min-battles-v1.tsv`.
