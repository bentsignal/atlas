import csv
import json
from collections import defaultdict
from dataclasses import dataclass
from typing import Literal

from .files import ISO3, OUTPUT, download, write_json

QUERY = "?v=1&csvType=full&useColumnShortNames=true"


@dataclass(frozen=True)
class Metric:
    id: str
    slug: str
    column: str
    title: str
    unit: str
    decimals: int
    higher_is_better: bool
    domain: tuple[float, float]
    scale: Literal["linear", "log"]
    tolerance: int
    license: str = "CC BY 4.0; original source terms apply"
    start_year: int = 1900
    # By default, take both texts from the matching Grapher metadata.
    description: str | None = None
    citation: str | None = None


METRICS = [
    Metric(
        id="life-expectancy",
        slug="life-expectancy",
        column="life_expectancy_0",
        title="Life expectancy",
        unit="years",
        decimals=1,
        higher_is_better=True,
        domain=(20, 85),
        scale="linear",
        tolerance=5,
        license="CC BY 4.0",
    ),
    Metric(
        id="child-mortality",
        slug="child-mortality",
        column="child_mortality_rate",
        title="Child mortality",
        unit="%",
        decimals=1,
        higher_is_better=False,
        domain=(0.2, 50),
        scale="log",
        tolerance=5,
    ),
    Metric(
        id="extreme-poverty",
        slug="share-of-population-living-in-extreme-poverty-lines-cbn",
        column="headcount_ratio_cbn",
        title="Extreme poverty (long-run)",
        unit="%",
        decimals=1,
        higher_is_better=False,
        domain=(0, 100),
        scale="linear",
        tolerance=5,
    ),
    Metric(
        id="extreme-poverty-3",
        slug="share-of-population-in-extreme-poverty",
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
        slug="prevalence-of-undernourishment",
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
        slug="gdp-per-capita-maddison-project-database",
        column="gdp_per_capita",
        title="GDP per capita",
        unit="int-$",
        decimals=0,
        higher_is_better=True,
        domain=(500, 60000),
        scale="log",
        tolerance=5,
    ),
    Metric(
        id="literacy",
        slug="cross-country-literacy-rates",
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
        slug="electoral-democracy-index",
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
        slug="happiness-cantril-ladder",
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


def build_metric(metric: Metric) -> dict:
    url = f"https://ourworldindata.org/grapher/{metric.slug}"
    observations = observations_for(metric.slug, metric.column, metric.start_year, metric.decimals)
    meta_path = download(url + ".metadata.json" + QUERY, metric.slug + ".metadata.json")
    metadata = json.loads(meta_path.read_bytes())
    column = metadata["columns"][metric.column]
    # The 1950 Netherlands Antilles literacy estimate has no single modern ISO3.
    observations.pop("ANT", None)
    world = observations.pop("OWID_WRL", {})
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
    for year in sorted({1900, 1920, 1950, 2000, end_year}):
        if year in years:
            count = sum(year in series for series in observations.values())
            print(f"{metric.id} in {year}: {count} countries")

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
        "description": metric.description or column["descriptionShort"],
        "source": {
            "name": "Our World in Data",
            "url": url,
            "license": metric.license,
            "citation": metric.citation or metadata["chart"]["citation"],
        },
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
    write_json(OUTPUT / "metrics" / "index.json", {"metrics": entries})
