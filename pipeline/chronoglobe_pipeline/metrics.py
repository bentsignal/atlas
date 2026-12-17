import csv
import json
from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Literal

from .files import ISO3, OUTPUT, download, write_json

QUERY = "?v=1&csvType=full&useColumnShortNames=true"
FAST_TRACK = "1f82fd693b2cf3cdba4e55c1a3770350d01b6c30"


@dataclass(frozen=True)
class Gapminder:
    workbook: str
    citation: str
    description: str
    through: int  # Last historical estimate. The same CSV includes scenarios to 2100.
    per_thousand: bool = False


@dataclass(frozen=True)
class Metric:
    id: str
    source: str | Gapminder  # A Grapher slug or a Gapminder Fast Track series
    column: str
    title: str
    unit: str
    decimals: int
    higher_is_better: bool
    domain: tuple[float, float]
    scale: Literal["linear", "log"]
    tolerance: int
    start_year: int = 1900


METRICS = [
    Metric(
        id="life-expectancy",
        source=Gapminder(
            workbook="17mwUSQPfwxnGxM0irRhWflFf-meaSoa9JE6iFJadazc",
            citation="Gapminder (2026), Life expectancy at birth v15",
            description="Gapminder modeled or interpolated many pre-1950 estimates of life expectancy at birth.",
            through=2023,
        ),
        column="lex",
        title="Life expectancy",
        unit="years",
        decimals=1,
        higher_is_better=True,
        domain=(20, 85),
        scale="linear",
        tolerance=0,
    ),
    Metric(
        id="child-mortality",
        source=Gapminder(
            workbook="1QJVuAYKNWy33MAWJRwXQn-967ZkkgmaacIZfyfWjf5s",
            citation="Gapminder (2022), Under-five mortality v12",
            description="Gapminder modeled many pre-1950 estimates of deaths before age five from infant mortality.",
            through=2021,
            per_thousand=True,
        ),
        column="child_mortality_0_5_year_olds_dying_per_1000_born",
        title="Child mortality",
        unit="%",
        decimals=1,
        higher_is_better=False,
        domain=(0.2, 50),
        scale="log",
        tolerance=0,
    ),
    Metric(
        id="extreme-poverty",
        source=Gapminder(
            workbook="1Vz-W9i2cn35UCVDah4CJkB-9lyiwNywc5pHn5AYHQ2U",
            citation="Gapminder (2024), Extreme poverty rate v1",
            description="Gapminder modeled the share below $2.15/day (2017 PPP) from income distributions, "
                        "with sparse evidence before 1950.",
            through=2020,
        ),
        column="gm_epov_rate",
        title="Extreme poverty ($2.15/day)",
        unit="%",
        decimals=1,
        higher_is_better=False,
        domain=(0, 100),
        scale="linear",
        tolerance=0,
    ),
    Metric(
        id="extreme-poverty-3",
        source="share-of-population-in-extreme-poverty",
        column="headcount_ratio__ppp_version_2021__poverty_line_300__welfare_type_income_or_consumption__table_income_or_consumption_consolidated__survey_comparability_no_spells",
        title="Extreme poverty ($3/day)",
        unit="%",
        decimals=1,
        higher_is_better=False,
        domain=(0, 100),
        scale="linear",
        tolerance=3,
    ),
    Metric(
        id="undernourishment",
        source="prevalence-of-undernourishment",
        column="_2_1_1_prevalence_of_undernourishment__000000000024000__value__006121__percent",
        title="Undernourishment",
        unit="%",
        decimals=1,
        higher_is_better=False,
        domain=(2.5, 50),
        scale="linear",
        tolerance=3,
    ),
    Metric(
        id="gdp-per-capita",
        source=Gapminder(
            workbook="1QCO--GBHfyAkDqCxpTW8dnpOrpXGBI3kmMIGgtmZCzA",
            citation="Gapminder (2025), GDP per capita v32",
            description="Gapminder modeled many pre-1950 GDP estimates in constant 2021 international dollars "
                        "from sparse historical records.",
            through=2024,
        ),
        column="gdp_pcap",
        title="GDP per capita",
        unit="int-$",
        decimals=0,
        higher_is_better=True,
        domain=(500, 60000),
        scale="log",
        tolerance=0,
    ),
    Metric(
        id="literacy",
        source="cross-country-literacy-rates",
        column="literacy_rate",
        title="Literacy",
        unit="%",
        decimals=1,
        higher_is_better=True,
        domain=(5, 100),
        scale="linear",
        tolerance=10,
    ),
    Metric(
        id="democracy",
        source="electoral-democracy-index",
        column="electdem_vdem__estimate_best",
        title="Democracy (0–1)",
        unit="",
        decimals=2,
        higher_is_better=True,
        domain=(0, 1),
        scale="linear",
        tolerance=2,
    ),
    Metric(
        id="happiness",
        source="happiness-cantril-ladder",
        column="cantril_ladder_score",
        title="Happiness (0–10)",
        unit="",
        decimals=2,
        higher_is_better=True,
        domain=(3, 8),
        scale="linear",
        tolerance=2,
    ),
]


def observations_for(slug: str, column: str, start_year: int | None, decimals: int) -> dict:
    csv_path = download(f"https://ourworldindata.org/grapher/{slug}.csv" + QUERY, slug + ".csv")
    observations: dict[str, dict[int, float]] = defaultdict(dict)
    with csv_path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            code = row["code"]
            if code == "OWID_KOS":
                code = "XKX"
            elif code != "OWID_WRL" and not ISO3.fullmatch(code):
                continue
            year = int(row["year"])
            if (start_year is None or year >= start_year) and row[column]:
                observations[code][year] = round(float(row[column]), decimals)
    return observations


def fast_track_file(path: str) -> Path:
    url = f"https://raw.githubusercontent.com/open-numbers/ddf--gapminder--fasttrack/{FAST_TRACK}/{path}"
    return download(url, f"gapminder-{FAST_TRACK[:12]}-{Path(path).name}")


@cache
def gapminder_codes() -> dict[str, str]:
    path = fast_track_file("ddf--entities--geo--country.csv")
    with path.open(encoding="utf-8-sig", newline="") as file:
        codes = {row["country"]: row["iso3166_1_alpha3"] for row in csv.DictReader(file)}
    codes["kos"] = "XKX"  # Same convention as OWID_KOS in observations_for.
    return codes


def gapminder_series(metric: Metric, source: Gapminder) -> tuple[dict, dict]:
    codes = gapminder_codes()
    unmapped = set()
    countries: dict[str, dict[int, float]] = defaultdict(dict)
    world: dict[int, float] = {}
    for folder, dimension in (("countries_etc", "country"), ("global_regions", "global")):
        path = fast_track_file(f"{folder}_datapoints/ddf--datapoints--{metric.column}--by--{dimension}--time.csv")
        with path.open(encoding="utf-8-sig", newline="") as file:
            for row in csv.DictReader(file):
                year = int(row["time"])
                if not metric.start_year <= year <= source.through or not row[metric.column]:
                    continue
                geo = row[dimension]
                value = float(row[metric.column])
                if source.per_thousand:
                    value /= 10  # Per 1,000 live births to percent, including the world series.
                if dimension == "global":
                    if geo != "world":
                        continue
                    series = world
                else:
                    code = codes.get(geo, "")
                    if not ISO3.fullmatch(code):
                        unmapped.add(geo)
                        continue
                    # Exclude a suspect run of 32 consecutive zeros, preserving isolated zeros.
                    if metric.id == "child-mortality" and code == "MCO" and 1950 <= year <= 1981 and value == 0:
                        continue
                    series = countries[code]
                if year in series:
                    raise ValueError(f"Duplicate {metric.id} for {geo} in {year}")
                series[year] = round(value, metric.decimals)
    print(f"{metric.id} unmapped Gapminder codes: {sorted(unmapped)}")
    return countries, world


def build_metric(metric: Metric) -> dict:
    if isinstance(metric.source, Gapminder):
        observations, world = gapminder_series(metric, metric.source)
        description = metric.source.description
        source = {
            "name": "Gapminder",
            "url": f"https://docs.google.com/spreadsheets/d/{metric.source.workbook}/edit",
            "license": "CC BY 4.0",
            "citation": metric.source.citation + ". Free data from Gapminder.org.",
        }
    else:
        slug = metric.source
        url = f"https://ourworldindata.org/grapher/{slug}"
        observations = observations_for(slug, metric.column, metric.start_year, metric.decimals)
        # The 1950 Netherlands Antilles literacy estimate has no single modern ISO3.
        observations.pop("ANT", None)
        world = observations.pop("OWID_WRL", {})
        meta_path = download(url + ".metadata.json" + QUERY, slug + ".metadata.json")
        metadata = json.loads(meta_path.read_bytes())
        description = metadata["columns"][metric.column]["descriptionShort"]
        source = {
            "name": "Our World in Data",
            "url": url,
            "license": "CC BY 4.0; original source terms apply",
            "citation": metadata["chart"]["citation"],
        }
    # The app opens on endYear, so end where country coverage is still substantial. Trailing
    # years with only a handful of countries (nowcasts, partial releases) would open on a gray map.
    counts = defaultdict(int)
    for series in observations.values():
        for year in series:
            counts[year] += 1
    peak = max(counts.values())
    end_year = max(year for year, count in counts.items() if count >= peak / 4)
    start_year = min(min(series) for series in observations.values())
    years = range(start_year, end_year + 1)
    values = {
        code: [series.get(year) for year in years]
        for code, series in sorted(observations.items())
    }
    for year in sorted({1900, 1920, 1940, 1950, 2000, end_year}):
        print(f"{metric.id} in {year}: {counts[year]} countries")

    filename = f"{metric.id}.json"
    fields = {"id": metric.id, "startYear": start_year, "endYear": end_year}
    write_json(OUTPUT / "metrics" / filename, {
        **fields,
        "world": [world.get(year) for year in years],
        "values": values,
    })
    return {
        **fields,
        "kind": "numeric",
        "title": metric.title,
        "unit": metric.unit,
        "decimals": metric.decimals,
        "higherIsBetter": metric.higher_is_better,
        "domain": metric.domain,
        "scale": metric.scale,
        "tolerance": metric.tolerance,
        "description": description,
        "source": source,
        "file": filename,
    }


def build() -> None:
    entries = [build_metric(metric) for metric in METRICS]
    path = OUTPUT / "conflicts.json"
    if path.exists():
        conflicts = json.loads(path.read_bytes())
        local = conflicts["conflicts"][0]["source"] == "cow"
        early = "Correlates of War (local only)" if local else "Wikidata"
        entries.append({
            "id": "war",
            "kind": "conflict",
            "title": "War",
            "file": "../conflicts.json",
            "startYear": conflicts["startYear"],
            "endYear": conflicts["endYear"],
            "description": "State participation in selected wars through 1945. From 1946, "
                           "armed conflicts with at least 25 battle deaths per year, wars with 1,000 or more.",
            "source": {
                "name": f"{early} and UCDP/PRIO",
                "url": "https://ucdp.uu.se/downloads/",
                "license": ("COW restrictions" if local else "CC0 1.0") + " and CC BY 4.0",
                "citation": f"{early} (1900–1945). Davies, Pettersson & Öberg (2026), “Organized violence 1989–2025, "
                            "and violent political protests” and Gleditsch, Wallensteen, Eriksson, "
                            "Sollenberg & Strand (2002), “Armed Conflict 1946–2001: A New Dataset”, "
                            "Journal of Peace Research",
            },
        })
    path = OUTPUT / "sovereignty.json"
    if path.exists():
        sovereignty = json.loads(path.read_bytes())
        entries.append({
            "id": "sovereignty",
            "kind": "sovereignty",
            "title": "Sovereignty",
            "file": "../sovereignty.json",
            "startYear": sovereignty["startYear"],
            "endYear": sovereignty["endYear"],
            "description": "State controlling each territory on July 1. Colonies, protectorates and mandates "
                           "take their controlling state's color; Canada, Australia, New Zealand and South Africa "
                           "count as British until 1931.",
            "source": {
                "name": "CShapes 2.0 and COLDAT v3",
                "url": "https://icr.ethz.ch/data/cshapes/",
                "license": "CC BY-NC-SA 4.0 and CC0 1.0",
                "citation": 'Schvitz et al. (2022), "Mapping the International System, 1886-2019: The CShapes 2.0 '
                            'Dataset", Journal of Conflict Resolution. Becker (2019), Introducing COLDAT, '
                            'SOCIUM/SFB 1342 Working Paper 02/2019.',
            },
        })
    write_json(OUTPUT / "metrics" / "index.json", {"metrics": entries})
