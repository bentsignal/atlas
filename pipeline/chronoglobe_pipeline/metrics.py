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
    license: str
    start_year: int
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
        start_year=1900,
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
    end_year = max(max(series) for series in observations.values())
    years = range(metric.start_year, end_year + 1)
    world = observations.pop("OWID_WRL", {})
    values = {
        code: [series.get(year) for year in years]
        for code, series in sorted(observations.items())
    }
    for year in sorted({1900, 1920, 1950, 2000, end_year}):
        if year in years:
            count = sum(year in series for series in observations.values())
            print(f"{metric.id} in {year}: {count} countries")

    filename = f"{metric.id}.json"
    fields = {"id": metric.id, "startYear": metric.start_year, "endYear": end_year}
    write_json(OUTPUT / "metrics" / filename, {
        **fields,
        "world": [world.get(year) for year in years],
        "values": values,
    })
    return {
        **fields,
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
    write_json(OUTPUT / "metrics" / "index.json", {"metrics": entries})
