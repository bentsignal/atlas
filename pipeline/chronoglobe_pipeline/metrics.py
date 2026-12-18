import csv
import json
from collections import defaultdict
from collections.abc import Iterator
from contextlib import closing
from dataclasses import dataclass
from functools import cache
from io import TextIOWrapper
from math import isclose
from pathlib import Path
from typing import Literal
from zipfile import ZipFile

from openpyxl import load_workbook

from .files import ISO3, OUTPUT, download, write_json

QUERY = "?v=1&csvType=full&useColumnShortNames=true"
FAST_TRACK = "1f82fd693b2cf3cdba4e55c1a3770350d01b6c30"
WDI_LITERACY = "SE.ADT.LITR.ZS"
Grades = dict[tuple[str, int], int]

# Reviewed against UIS LR.AG15T99 footnotes, November 2026. See README for exceptions.
LITERACY_EXCLUSIONS = {
    ("ARM", 2024), ("CYM", 2021), ("CYM", 2025), ("CZE", 2016),
    ("HUN", 2001), ("HUN", 2022), ("ZAF", 2022),  # Schooling proxies
    ("KIR", 2010), ("PAK", 2025), ("SLE", 2025),  # Restricted language or reading only
}
# Names in the v7 mortality workbooks that differ from Fast Track.
V7_CODES = {
    "Central African Rep.": "CAF", "Czech Rep.": "CZE", "Dominican Rep.": "DOM",
    "Korea, Dem. Rep.": "PRK", "Korea, Rep.": "KOR", "Kyrgyzstan": "KGZ", "Laos": "LAO",
    "Macedonia, FYR": "MKD", "Saint Lucia": "LCA", "Saint Vincent and the Grenadines": "VCT",
    "Swaziland": "SWZ", "United Arab Emirates": "ARE", "United Kingdom": "GBR",
    "United States": "USA", "West Bank and Gaza": "PSE", "Yemen, Rep.": "YEM",
}


@dataclass(frozen=True)
class Gapminder:
    workbook: str
    citation: str
    description: str
    through: int  # Last historical estimate. The same CSV includes scenarios to 2100.
    per_thousand: bool = False


@dataclass(frozen=True)
class Maddison:
    workbook: str
    filename: str


@dataclass(frozen=True)
class Pip:
    release: str
    ppp_version: int
    poverty_line: int


@dataclass(frozen=True)
class Metric:
    id: str
    source: str | Gapminder | Maddison | Pip  # Strings are OWID Grapher slugs.
    column: str
    title: str
    unit: str
    decimals: int
    higher_is_better: bool
    domain: tuple[float, float]
    scale: Literal["linear", "log"]
    tolerance: int
    start_year: int = 1800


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
        source=Pip(release="20260922", ppp_version=2021, poverty_line=3),
        column="headcount",
        title="Extreme poverty ($3/day)",
        unit="%",
        decimals=1,
        higher_is_better=False,
        domain=(0, 100),
        scale="linear",
        tolerance=1,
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
        id="gdp-per-capita-long-run",
        source=Maddison(
            workbook="https://dataverse.nl/api/access/datafile/421302",
            filename="mpd2023_web.xlsx",
        ),
        column="gdppc",
        title="GDP per capita (long-run)",
        unit="2011 int-$",
        decimals=0,
        higher_is_better=True,
        domain=(400, 60000),
        scale="log",
        tolerance=25,
        start_year=1000,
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


def observations_for(slug: str, column: str, start_year: int | None, decimals: int | None = None) -> dict:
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
                value = float(row[column])
                observations[code][year] = value if decimals is None else round(value, decimals)
    return observations


def fill_literacy(metric: Metric, observations: dict[str, dict[int, float]]) -> None:
    url = f"https://api.worldbank.org/v2/en/indicator/{WDI_LITERACY}?downloadformat=csv"
    path = download(url, f"wdi-{WDI_LITERACY}.zip")
    added = 0
    with ZipFile(path) as archive:
        def table(prefix: str) -> TextIOWrapper:
            name, = (n for n in archive.namelist() if n.startswith(prefix) and n.endswith(".csv"))
            return TextIOWrapper(archive.open(name), encoding="utf-8-sig", newline="")

        # WDI regions and income groups also have three-letter codes but no Region.
        with table("Metadata_Country_") as file:
            countries = {row["Country Code"] for row in csv.DictReader(file) if row["Region"]}
        with table("API_") as file:
            for _ in range(4):  # Source, update date and blank lines
                next(file)
            for row in csv.DictReader(file):
                if row["Indicator Code"] != WDI_LITERACY:
                    raise ValueError(f"Unexpected literacy indicator: {row['Indicator Code']}")
                code = row["Country Code"]
                if code not in countries:
                    continue
                for field, value in row.items():
                    if not value or not field.isdigit():
                        continue
                    year = int(field)
                    if year < metric.start_year or (code, year) in LITERACY_EXCLUSIONS:
                        continue
                    series = observations.setdefault(code, {})
                    if year in series:
                        continue
                    series[year] = float(value)
                    added += 1
    print(f"literacy: filled {added} country-years from WDI")


def literacy_grades(observations: dict) -> Grades:
    # OWID converts UNESCO's mid-century ranges to single points.
    grades = {(code, 1950): 2 for code, series in observations.items() if 1950 in series}
    path = download("https://api.uis.unesco.org/api/public/data/indicators?"
                    "indicator=LR.AG15T99&footnotes=true&indicatorMetadata=true", "uis-LR.AG15T99.json")
    for row in json.loads(path.read_bytes())["records"]:
        code, year = row["geoUnit"], row["year"]
        value = observations.get(code, {}).get(year)
        # UIS exports float32 values. Compare at the source's hundredth of a percent.
        if row["value"] is None or value is None or round(value, 2) != round(row["value"], 2):
            continue
        if row["qualifier"] in ("UIS_EST", "NAT_EST") or any(
            note["type"] == "Source" and "estimat" in note["value"].lower()
            for note in row["footnotes"] or []
        ):
            grades[code, year] = 2
    return grades


def democracy_grades(observations: dict) -> Grades:
    grades: Grades = {}
    with Path(__file__).with_name("democracy_imputed.csv").open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            code = row["iso3"]
            for year in range(int(row["from"]), int(row["to"]) + 1):
                if year in observations.get(code, {}):
                    grades[code, year] = 2

    # Join by OWID entity and year, never by row position across indicator files.
    def indicator(number: int, variant: str) -> dict:
        url = f"https://api.ourworldindata.org/v1/indicators/{number}"
        meta = json.loads(download(url + ".metadata.json", f"owid-{number}.json").read_bytes())
        if meta["datasetVersion"] != "2026-03-17" or meta["shortName"] != f"electdem_vdem__estimate_{variant}":
            raise ValueError(f"Unexpected V-Dem indicator {number}")
        codes = {e["id"]: e.get("code") for e in meta["dimensions"]["entities"]["values"]}
        data = json.loads(download(url + ".data.json", f"owid-{number}.data.json").read_bytes())
        return {("XKX" if codes[e] == "OWID_KOS" else codes[e], year): value
                for e, year, value in zip(data["entities"], data["years"], data["values"], strict=True)}

    high, best, low = indicator(1209752, "high"), indicator(1209753, "best"), indicator(1209754, "low")
    for code, series in observations.items():
        for year, value in series.items():
            key = code, year
            if best[key] != value or low[key] > high[key]:
                raise ValueError(f"V-Dem series mismatch for {key}")
            # Strictly above the v16 95th percentile. Source precision is 0.001.
            if round(high[key] - low[key], 3) > 0.122:
                grades[key] = 1
    return grades


def fast_track_file(path: str) -> Path:
    url = f"https://raw.githubusercontent.com/open-numbers/ddf--gapminder--fasttrack/{FAST_TRACK}/{path}"
    return download(url, f"gapminder-{FAST_TRACK[:12]}-{Path(path).name}")


def country_rows() -> Iterator[dict[str, str]]:
    path = fast_track_file("ddf--entities--geo--country.csv")
    with path.open(encoding="utf-8-sig", newline="") as file:
        yield from csv.DictReader(file)


def undernourishment_grades(observations: dict) -> Grades:
    path = download("https://bulks-faostat.fao.org/production/SDG_BulkDownloads_E_All_Data_(Normalized).zip",
                    "fao-sdg.zip")
    codes = {r["iso3166_1_numeric"].zfill(3): r["iso3166_1_alpha3"]
             for r in country_rows() if r["iso3166_1_numeric"]}
    grades: Grades = {}
    with ZipFile(path) as archive, archive.open("SDG_BulkDownloads_E_All_Data_(Normalized).csv") as raw:
        for row in csv.DictReader(TextIOWrapper(raw, encoding="utf-8-sig", newline="")):
            if row["Item Code"] != "24000" or row["Element Code"] != "6121" or not row["Value"]:
                continue
            code, year = codes.get(row["Area Code (M49)"].lstrip("'")), int(row["Year"])
            if not code or observations.get(code, {}).get(year) != float(row["Value"].lstrip("<")):
                continue
            # "<2.5" is a bound at the best end of the color domain, so the
            # color is exact. Leave it ungraded.
            if "based on projected values" in row["Note"]:
                grades[code, year] = 2
    return grades


@cache
def gapminder_codes() -> dict[str, str]:
    codes = {row["country"]: row["iso3166_1_alpha3"] for row in country_rows()}
    codes["kos"] = "XKX"  # Same convention as OWID_KOS in observations_for.
    return codes


def mortality_grades(life: bool, published: dict) -> Grades:
    number = "004" if life else "005"
    path = download(f"https://www.gapminder.org/documentation/documentation/gapdata{number}%20v7.xlsx",
                    f"gapdata{number}-v7.xlsx")
    codes = {r["name"]: gapminder_codes()[r["country"]] for r in country_rows()} | V7_CODES
    grades: Grades = {}
    with closing(load_workbook(path, read_only=True, data_only=True)) as workbook:
        sheet = workbook["Data & meta data" if life else "Data & sources by observation"]
        for row in sheet.iter_rows(min_row=2, max_col=5, values_only=True):
            name, year = row[:2]
            key = codes.get(name), year
            if key not in published or year >= 1950:
                continue
            # Fast Track rounds both series to 0.01 before the app's unit conversion.
            if life:
                value, quality = row[3:5]
                if value is None:
                    continue
                # v15 blends the v7 history towards IHME. A v7 guess remains a guess.
                if quality in ("3. Yearly, guesstimate", "4. Trend, guesstimate"):
                    grades[key] = 1
                elif year > 1850 and not isclose(value, published[key], abs_tol=0.005001):
                    grades[key] = 2
            else:
                value, source = row[2:4]
                # v12 switches to UN data at different dates. Only transfer matching models.
                if (source in ("Model based on Life Expectancy", "Gap model based on IMR.")
                        and value is not None and isclose(value, published[key], abs_tol=0.005001)):
                    grades[key] = 2
    if not life:
        grades.update({key: 2 for key in published if key[1] > 2019})
    return grades


def gapminder_gdp_grades(published: dict) -> Grades:
    path = download("https://docs.google.com/spreadsheets/d/1Pf5oYIrmDDD3lkTiR_cEE-3950l2BbsIYkiDh5ioNS8/"
                    "export?format=xlsx", "gdp-hist.xlsx")
    # Between the endpoints, v32 blends historical and rewound modern income.
    grades = {key: 2 for key in published if 1940 < key[1] < 2010}
    with closing(load_workbook(path, read_only=True, data_only=True)) as workbook:
        codes = gapminder_codes()

        def historical(sheet: str, header: int, geo: int) -> dict:
            rows = workbook[sheet].iter_rows(min_row=header, values_only=True)
            columns = next(rows)
            years = range(1800, 1941)
            start = geo + 2
            if columns[geo] != "geo" or columns[start:start + len(years)] != tuple(years):
                raise ValueError(f"Unexpected historical GDP layout in {sheet}")
            return {(codes[row[geo]], year): value
                    for row in rows if len(row) > geo and row[geo] in codes
                    for year, value in zip(years, row[start:]) if value is not None}

        output = historical("output", 3, 1)
        raw = historical("MAD_raw", 2, 0)
        extended = historical("MADetxrap", 3, 8)
        manual = historical("manual_estimates", 3, 8)
    for key, value in output.items():
        if key not in published:
            continue
        # The PPP conversion changes levels by a constant factor through 1940.
        base = key[0], 1800
        if not isclose(published[key] / value, published[base] / output[base], rel_tol=1e-7):
            raise ValueError(f"Historical GDP series mismatch for {key}")
        if raw.get(key) == value:
            continue
        if manual.get(key) == value or (key not in raw and isclose(extended.get(key, 0), value, rel_tol=1e-8)):
            grades[key] = 2
    return grades


def gapminder_series(metric: Metric, source: Gapminder) -> tuple[dict, dict, Grades]:
    codes = gapminder_codes()
    unmapped = set()
    countries: dict[str, dict[int, float]] = defaultdict(dict)
    published = {}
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
                    published[code, year] = value
                    series = countries[code]
                if source.per_thousand:
                    value /= 10  # Per 1,000 live births to percent, including the world series.
                if year in series:
                    raise ValueError(f"Duplicate {metric.id} for {geo} in {year}")
                series[year] = round(value, metric.decimals)
    print(f"{metric.id} unmapped Gapminder codes: {sorted(unmapped)}")
    if metric.id in ("life-expectancy", "child-mortality"):
        grades = mortality_grades(metric.id == "life-expectancy", published)
    elif metric.id == "gdp-per-capita":
        grades = gapminder_gdp_grades(published)
    elif metric.id == "extreme-poverty":
        # Income Mountains reconstructs distributions before PovcalNet coverage.
        grades = {key: 2 for key in published if key[1] < 1981}
    else:
        grades = {}
    return countries, world, grades


def maddison_grades(observations: dict) -> Grades:
    # MPD 2023 Sources sheet and Bolt & van Zanden (2024), section on new estimates.
    # Restrict indirect reconstructions to the periods identified in both sources.
    models = {
        "ESP": (1270, 1799), "FRA": (1276, 1799), "POL": (1409, 1799),
        "MEX": (1550, 1799), "PER": (1600, 1799), "CHN": (1952, 2008),
    }
    grades = {(code, year): 2 for code, (start, end) in models.items()
              for year in observations[code] if start <= year <= end}
    # Krantz calls this reconstruction tentative. 1560 also starts another source.
    grades.update({("SWE", year): 1 for year in observations["SWE"] if 1300 <= year < 1560})
    return grades


def maddison_series(metric: Metric, source: Maddison) -> tuple[dict, dict]:
    path = download(source.workbook, source.filename)
    countries: dict[str, dict[int, float]] = defaultdict(dict)
    world: dict[int, float] = {}
    with closing(load_workbook(path, read_only=True, data_only=True)) as workbook:
        # Full data and the Stata release agree on 1150 where the GDPpc sheet says 1120.
        rows = workbook["Full data"].values
        header = next(rows)
        code_col = header.index("countrycode")
        year_col = header.index("year")
        value_col = header.index(metric.column)
        for row in rows:
            code, year, value = row[code_col], row[year_col], row[value_col]
            if value is None or year < metric.start_year:
                continue
            if code in {"CSK", "SUN", "YUG"}:  # Former states without a single modern ISO3.
                continue
            if not ISO3.fullmatch(code) or year in countries[code]:
                raise ValueError(f"Invalid or duplicate MPD country-year: {code} {year}")
            countries[code][year] = value

        regions = workbook["Regional data"].values
        world_col = next(regions).index("World GDP pc")
        next(regions)  # Regional headings
        for row in regions:
            year, value = row[0], row[world_col]
            if value is not None and year >= metric.start_year:
                world[year] = value
    if not world:
        raise ValueError("Missing MPD world aggregate")
    return countries, world


def pip_rows(source: Pip, endpoint: str, option: str) -> Iterator[dict[str, str]]:
    url = (f"https://api.worldbank.org/pip/v1/{endpoint}?country=all&year=all&povline={source.poverty_line}"
           f"&ppp_version={source.ppp_version}&release_version={source.release}&{option}&format=csv")
    name = "pip-surveys" if option == "fill_gaps=false" else endpoint
    path = download(url, f"{name}-{source.release}-{source.ppp_version}-{source.poverty_line}.csv")
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            if float(row["poverty_line"]) != source.poverty_line:
                raise ValueError(f"Unexpected PIP poverty line: {row['poverty_line']}")
            if row["headcount"]:
                yield row


def pip_series(metric: Metric, source: Pip) -> tuple[dict, dict, Grades]:
    # The lineup omits survey_year and can project even in a survey's reporting
    # year when fieldwork spans two years. Keep the direct survey in that case.
    surveys = {}
    for row in pip_rows(source, "pip", "fill_gaps=false"):
        if row["reporting_level"] == "national" and row["estimation_type"] == "survey":
            key = row["country_code"], int(row["reporting_year"]), row["welfare_type"]
            if key in surveys:
                raise ValueError(f"Duplicate PIP survey for {key}")
            surveys[key] = float(row[metric.column])

    countries: dict[str, dict[int, float]] = defaultdict(dict)
    grades: Grades = {}
    subnational = set()
    for row in pip_rows(source, "pip", "fill_gaps=true"):
        code, year = row["country_code"], int(row["reporting_year"])
        if row["reporting_level"] != "national":
            subnational.add(code)
            continue
        if code == "CHI" or year < metric.start_year:  # Channel Islands has no single ISO3.
            continue
        if year in countries[code]:
            raise ValueError(f"Duplicate PIP lineup for {code} in {year}")
        # When both income and consumption are available, follow PIP's lineup choice.
        value = surveys.get((code, year, row["welfare_type"]))
        if value is None:
            if row["estimate_type"] not in ("projection", "nowcast") or row["estimation_type"] == "survey":
                raise ValueError(f"Missing PIP survey for {code} in {year}")
            value = float(row[metric.column])
            grades[code, year] = 2
        countries[code][year] = round(100 * value, metric.decimals)
    print(f"{metric.id} PIP subnational only: {sorted(subnational - countries.keys())}")

    world = {}
    for row in pip_rows(source, "pip-grp", "group_by=wb"):
        if row["region_code"] == "WLD":
            year = int(row["reporting_year"])
            world[year] = round(100 * float(row[metric.column]), metric.decimals)
    if not world:
        raise ValueError("Missing PIP world aggregate")
    return countries, world, grades


def build_metric(metric: Metric) -> dict:
    grades: Grades = {}
    if isinstance(metric.source, Gapminder):
        observations, world, grades = gapminder_series(metric, metric.source)
        description = metric.source.description
        source = {
            "name": "Gapminder",
            "url": f"https://docs.google.com/spreadsheets/d/{metric.source.workbook}/edit",
            "license": "CC BY 4.0",
            "citation": metric.source.citation + ". Free data from Gapminder.org.",
        }
    elif isinstance(metric.source, Maddison):
        observations, world = maddison_series(metric, metric.source)
        grades = maddison_grades(observations)
        description = ("Real GDP per capita in constant 2011 international dollars. "
                       "Early estimates are sparse and uncertain. Territorial definitions vary.")
        source = {
            "name": "Maddison Project Database 2023",
            "url": "https://doi.org/10.34894/INZBF2",
            "license": "CC BY 4.0",
            "citation": 'Bolt, Jutta and Jan Luiten van Zanden (2024), “Maddison style estimates of the evolution '
                        'of the world economy: A new 2023 update”, Journal of Economic Surveys, 1–41. '
                        'Original papers listed in the workbook’s Sources and Maddison original sources sheets.',
        }
    elif isinstance(metric.source, Pip):
        pip = metric.source
        observations, world, grades = pip_series(metric, pip)
        description = (f"Share living below ${pip.poverty_line}/day ({pip.ppp_version} PPP). "
                       "National surveys and World Bank estimates, including nowcasts.")
        source = {
            "name": "World Bank Poverty and Inequality Platform",
            "url": "https://pip.worldbank.org/",
            "license": "CC BY 4.0",
            "citation": f"World Bank ({pip.release[:4]}), Poverty and Inequality Platform "
                        f"(version {pip.release}_{pip.ppp_version}) [data set]. World Bank Group.",
        }
    else:
        slug = metric.source
        url = f"https://ourworldindata.org/grapher/{slug}"
        observations = observations_for(slug, metric.column, metric.start_year)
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
        if metric.id == "democracy":
            grades = democracy_grades(observations)
            source["license"] = "CC BY-SA 4.0"
            source["citation"] = "Coppedge et al. (2026), V-Dem v16, via Our World in Data."
        elif metric.id == "undernourishment":
            grades = undernourishment_grades(observations)
        elif metric.id == "literacy":
            fill_literacy(metric, observations)
            grades = literacy_grades(observations)
            source["name"] = "Our World in Data and World Bank"
            source["citation"] += (
                " via Our World in Data. Gaps filled from World Bank, World Development Indicators "
                f"({WDI_LITERACY}), UNESCO Institute for Statistics (2026)."
            )
        # Grade against provider precision before rounding for display.
        for series in [world, *observations.values()]:
            for year, value in series.items():
                series[year] = round(value, metric.decimals)
    # Sparse releases remain available on the timeline even when we open on an earlier year.
    counts = defaultdict(int)
    for series in observations.values():
        for year in series:
            counts[year] += 1
    peak = max(counts.values())
    default_year = max(year for year, count in counts.items() if count >= peak / 4)
    start_year, end_year = min(counts), max(counts)
    years = range(start_year, end_year + 1)
    values = {
        code: [series.get(year) for year in years]
        for code, series in sorted(observations.items())
    }
    for year in sorted({start_year, 1900, 1920, 1940, 1950, 2000, default_year, end_year}):
        print(f"{metric.id} in {year}: {counts[year]} countries")

    filename = f"{metric.id}.json"
    fields = {"id": metric.id, "startYear": start_year, "endYear": end_year}
    data = {
        **fields,
        "world": [world.get(year) for year in years],
        "values": values,
    }
    fields_by_grade = {2: "estimated", 1: "uncertain"}
    for (code, year), grade in sorted(grades.items()):
        data.setdefault(fields_by_grade[grade], {}).setdefault(code, []).append(year)
    write_json(OUTPUT / "metrics" / filename, data)
    return {
        **fields,
        **({"defaultYear": default_year} if default_year != end_year else {}),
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
        supplement = "" if local else " English Wikipedia contributors (selected pre-1800 belligerents and dates)."
        entries.append({
            "id": "war",
            "kind": "conflict",
            "title": "War",
            "file": "../conflicts.json",
            "startYear": conflicts["startYear"],
            "endYear": conflicts["endYear"],
            "description": f"State participation in selected wars from {conflicts['startYear']} through 1945. From 1946, "
                           "armed conflicts with at least 25 battle deaths per year, wars with 1,000 or more.",
            "source": {
                "name": f"{early} and UCDP/PRIO" if local else "Wikidata, Wikipedia and UCDP/PRIO",
                "url": "https://ucdp.uu.se/downloads/",
                "license": ("COW restrictions" if local else "CC0 1.0, CC BY-SA 4.0") + " and CC BY 4.0",
                "citation": f"{early} ({conflicts['startYear']}–1945).{supplement} Davies, Pettersson & Öberg (2026), “Organized violence 1989–2025, "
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
            "description": "State controlling each territory by source year before 1886, then on July 1. "
                           "Colonies, protectorates and mandates "
                           "take their controlling state's color; Canada, Australia, New Zealand and South Africa "
                           "count as British until 1931.",
            "source": {
                "name": "Cliopatria, CShapes 2.0 and COLDAT v3",
                "url": "https://icr.ethz.ch/data/cshapes/",
                "license": "CC BY 4.0, CC BY-NC-SA 4.0 and CC0 1.0",
                "citation": 'Bennett et al. (2025), Cliopatria, Scientific Data 12, 247. '
                            'Schvitz et al. (2022), "Mapping the International System, 1886-2019: The CShapes 2.0 '
                            'Dataset", Journal of Conflict Resolution. Becker (2019), Introducing COLDAT, '
                            'SOCIUM/SFB 1342 Working Paper 02/2019.',
            },
        })
    write_json(OUTPUT / "metrics" / "index.json", {"metrics": entries})
