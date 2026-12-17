"""Build July 1 historical borders and crosswalk them to modern statistical units."""

import json
import shutil
import subprocess
from collections import defaultdict
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from shapely import MultiPolygon, STRtree, make_valid, union_all
from shapely.geometry import shape

from .borders import (
    CSHAPES, border_feature, modern_countries, polygon_parts, total_area, write_snapshot,
)
from .files import ROOT, download
from .metrics import observations_for
from .validate import check_versions

FILENAME = "CShapes-2.0.geojson"
URL = "https://icr.ethz.ch/data/cshapes/" + FILENAME


def versions(features: list[dict]) -> list[dict]:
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
        entity = f"gw:{p['gwcode']}"
        entity_start, entity_end = lifetimes[p["gwcode"]]
        selected.append({
            "type": "Feature",
            "properties": {
                "id": f"{entity}:{start:%Y%m%d}",
                "entity": entity,
                "name": p["cntry_name"],
                "from": first,
                "to": last,
                "entityFrom": entity_start,
                "entityTo": entity_end,
            },
            "geometry": feature["geometry"],
        })
    check_versions(CSHAPES, selected)
    return selected


def simplify(features: list[dict]) -> dict:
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
            "-simplify", "weighted", "22%", "keep-shapes",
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
