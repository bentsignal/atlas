"""Build July 1 historical borders and crosswalk them to modern statistical units."""

import json
import shutil
import subprocess
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from shapely import MultiPolygon, STRtree, make_valid, union_all
from shapely.geometry import Point, mapping, shape

from .borders import (
    CSHAPES, border_feature, modern_countries, polygon_parts, total_area, write_snapshot,
)
from .files import ROOT, download
from .metrics import observations_for
from .validate import check_versions, name_overrides

FILENAME = "CShapes-2.0.geojson"
URL = "https://icr.ethz.ch/data/cshapes/" + FILENAME
GW_URL = "http://ksgleditsch.com/data/"
type Intervals = list[tuple[date, date]]


def independence_intervals() -> dict[int, Intervals]:
    intervals = defaultdict(list)
    for filename in ("iisystem.dat", "microstatessystem.dat"):
        path = download(GW_URL + filename, filename)
        for line in path.read_text(encoding="cp1252").splitlines():
            code, _, _, start, end = line.split("\t")
            first = datetime.strptime(start, "%d:%m:%Y").date()
            last = datetime.strptime(end, "%d:%m:%Y").date()
            # The lists stop at the end of 2017. Carry ongoing spells through CShapes.
            if last == date(2017, 12, 31):
                last = date(CSHAPES["to"], 12, 31)
            intervals[int(code)].append((first, last))
    return dict(intervals)


def status_at(intervals: Intervals, year: int) -> str:
    day = date(year, 7, 1)
    return "independent" if any(start <= day <= end for start, end in intervals) else "dependency"


def report_status(features: list[dict], unmatched: dict[int, str]) -> None:
    properties = [feature["properties"] for feature in features]
    counts = Counter(p["status"] for p in properties)
    print(f"Versions: {counts['independent']} independent, {counts['dependency']} dependency")
    print(f"No GW row ({len(unmatched)}): " + ", ".join(
        f"{code} {name}" for code, name in sorted(unmatched.items())
    ))
    for name, years in [
        ("Algeria", [1920, 1970]), ("India", [1940, 1950]), ("Ghana", [1930, 1960]),
        ("Austria-Hungary", [1910]), ("Ireland", [1915, 1925]), ("Egypt", [1910, 1930]),
        ("Haiti", [1920]), ("Cape Colony", [1886, 1899, 1900]), ("Cuba", [1898, 1899]),
    ]:
        for year in years:
            status = next((p["status"] for p in properties
                           if p["name"] == name and p["from"] <= year <= p["to"]), "no separate version")
            print(f"{name} {year}: {status}")


def apply_names(features: list[dict]) -> None:
    overrides = name_overrides(features)
    fallbacks = set()
    for feature in features:
        p = feature["properties"]
        if names := overrides.get(p["id"]):
            p["name"] = names[0][1]
            if len(names) > 1:
                p["names"] = names
        else:
            raw = p["name"]
            p["name"] = raw.partition("(")[0].partition("/")[0].strip()
            fallbacks.add((int(p["entity"][3:]), raw, p["name"]))
    print(f"Name fallbacks ({len(fallbacks)} distinct):")
    for code, raw, name in sorted(fallbacks):
        print(f"  {code} {raw}" + (f" -> {name}" if raw != name else ""))


def versions(features: list[dict]) -> list[dict]:
    intervals = independence_intervals()
    unmatched = {}
    lifetimes = {}
    for feature in features:
        p = feature["properties"]
        first, last = lifetimes.get(p["gwcode"], (p["gwsyear"], p["gweyear"]))
        lifetimes[p["gwcode"]] = min(first, p["gwsyear"]), max(last, p["gweyear"])

    selected = []
    for feature in features:
        p = feature["properties"]
        start = date(p["gwsyear"], p["gwsmonth"], p["gwsday"])
        end = date(p["gweyear"], p["gwemonth"], p["gweday"])
        first = max(CSHAPES["from"], start.year + (start > date(start.year, 7, 1)))
        last = min(CSHAPES["to"], end.year - (end < date(end.year, 7, 1)))
        if first > last:
            continue
        code = p["gwcode"]
        entity = f"gw:{code}"
        entity_start, entity_end = lifetimes[code]
        if code not in intervals:
            unmatched[code] = p["cntry_name"]
        spells = intervals.get(code, [])
        initial_status = status_at(spells, first)
        final_status = status_at(spells, last)
        status = initial_status
        if initial_status != final_status:
            midpoint = (first + last) // 2
            status = status_at(spells, midpoint)
            print(f"Mixed {entity} {p['cntry_name']}: {first} {initial_status}, {last} {final_status}, "
                  f"using {midpoint} {status}")
        selected.append({
            "type": "Feature",
            "properties": {
                "id": f"{entity}:{start:%Y%m%d}",
                "entity": entity,
                "name": p["cntry_name"],
                "status": status,
                "from": first,
                "to": last,
                "entityFrom": entity_start,
                "entityTo": entity_end,
            },
            "geometry": feature["geometry"],
        })
    # The status diagnostics look up countries by their original source names.
    report_status(selected, unmatched)
    apply_names(selected)
    check_versions(CSHAPES, selected)
    return selected


def restore_bougainville(features: list[dict]) -> None:
    """The 1899 convention kept Bougainville and Buka with German New Guinea.

    CShapes drops both islands with the German Solomons and restores them in
    1920. Reuse the original parts before computing areas or simplifying.
    """
    solomons = next(f for f in features if f["properties"]["entity"] == "gw:9401")
    points = (Point(155.5, -6.3), Point(154.62, -5.25))
    islands = [part for part in polygon_parts(shape(solomons["geometry"]))
               if any(part.contains(point) for point in points)]
    if len(islands) != 2:
        raise ValueError("Expected Bougainville and Buka in the German Solomon Islands")
    for feature in features:
        p = feature["properties"]
        if p["entity"] == "gw:912" and 1900 <= p["from"] < 1920:
            parts = polygon_parts(shape(feature["geometry"]))
            feature["geometry"] = mapping(MultiPolygon([*parts, *islands]))


def simplify(features: list[dict], retain: str = "22%") -> dict:
    # Keep each island during simplification. Versions deliberately overlap, so
    # cleaning or dissolving them as a single political map would erase history.
    pnpm = shutil.which("pnpm")
    if not pnpm:
        raise RuntimeError("Install pnpm and run pnpm install at the repository root")
    with TemporaryDirectory() as tmp:
        source = Path(tmp) / "versions.geojson"
        result = Path(tmp) / "simplified.geojson"
        source.write_text(json.dumps({"type": "FeatureCollection", "features": features}), encoding="utf-8")
        subprocess.run([
            pnpm, "exec", "mapshaper", source, "-explode", "-clean", "allow-overlaps",
            "-simplify", "weighted", retain, "keep-shapes",
            "-clean", "allow-overlaps", "-o", "precision=0.001", result,
        ], cwd=ROOT, check=True)
        parts = defaultdict(list)
        for feature in json.loads(result.read_bytes())["features"]:
            if feature["geometry"]:
                parts[feature["properties"]["id"]].extend(polygon_parts(shape(feature["geometry"])))
    return {key: polygons[0] if len(polygons) == 1 else MultiPolygon(polygons)
            for key, polygons in parts.items()}


class Crosswalk:
    def __init__(self):
        groups = defaultdict(list)
        for _, iso3, _, geometry in modern_countries():
            groups[iso3].append(geometry)
        self.codes = list(groups)
        countries = [union_all(parts) if len(parts) > 1 else parts[0] for parts in groups.values()]
        self.tree = STRtree(countries)
        self.areas = [total_area(country) for country in countries]
        self.population = observations_for("population", "population_historical", None, 0)

    def members(self, geometry, area: float, properties: dict) -> list[dict]:
        shares = {}
        for i in sorted(self.tree.query(geometry, predicate="intersects")):
            overlap = total_area(geometry.intersection(self.tree.geometries[i]))
            s = min(1, overlap / self.areas[i])
            if overlap / area >= 0.02 or s >= 0.02:
                shares[self.codes[i]] = (s, overlap / area)
        if not shares:
            return []

        midpoint = (properties["from"] + properties["to"]) / 2
        weights = {}
        for code, (s, fraction) in shares.items():
            series = self.population.get(code)
            if not series and fraction < 0.05:
                # Tiny areas with no population series (Siachen Glacier, Åland) should not
                # force a whole empire onto area weights; they hold almost nobody.
                weights[code] = 0
                continue
            if not series:
                print(f"Area weighting {properties['id']} ({properties['name']}): missing {code}")
                weights = {c: fraction for c, (_, fraction) in shares.items()}
                break
            nearest = min(series, key=lambda y: (abs(y - midpoint), y))
            weights[code] = s * series[nearest]

        total = sum(weights.values())
        exact = {code: 1000 * value / total for code, value in weights.items()}
        rounded = {code: round(value) for code, value in exact.items()}
        # Keep the total at most 1 by correcting the largest rounding errors first.
        while sum(rounded.values()) > 1000:
            code = max(rounded, key=lambda c: rounded[c] - exact[c])
            rounded[code] -= 1
        return [
            {"iso3": code, "w": rounded[code] / 1000, "s": round(shares[code][0], 3)}
            for code in sorted(rounded, key=lambda c: (-rounded[c], c)) if rounded[code]
        ]


def build() -> None:
    features = versions(json.loads(download(URL, FILENAME).read_bytes())["features"])
    restore_bougainville(features)
    simplified = simplify(features)
    crosswalk = Crosswalk()
    output = []
    for feature in features:
        props = feature["properties"]
        original = shape(feature["geometry"])
        if not original.is_valid:
            original = make_valid(original)
        area = total_area(original)
        props["members"] = crosswalk.members(original, area, props)
        output.append(border_feature(props, simplified[props["id"]], area))
    write_snapshot(CSHAPES, output)
