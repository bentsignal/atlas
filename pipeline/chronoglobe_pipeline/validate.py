import csv
import json
from collections import defaultdict
from math import fsum, isfinite
from pathlib import Path

from shapely.geometry import Point, shape

from .files import ISO3, OUTPUT


def name_overrides(features: list[dict]) -> dict[str, str]:
    """Match curated names to the midpoint of each displayed CShapes version."""
    versions = defaultdict(list)
    for feature in features:
        p = feature["properties"]
        versions[p["entity"]].append(((p["from"] + p["to"]) // 2, p["id"]))

    overrides = {}
    unused = []
    with Path(__file__).with_name("names.csv").open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            entity = f"gw:{row['gwcode']}"
            first, last = int(row["from"]), int(row["to"])
            name = row["name"].strip()
            if not name or not row["note"].strip() or first > last:
                raise ValueError(f"Invalid names.csv row: {row}")
            matches = [version for year, version in versions[entity] if first <= year <= last]
            if not matches:
                unused.append(f"{entity} {first}-{last} {name}")
            for version in matches:
                if version in overrides:
                    raise ValueError(f"Multiple names.csv matches for {version}")
                overrides[version] = name
    if unused:
        raise ValueError("Unused names.csv rows:\n" + "\n".join(unused))
    return overrides


def check_versions(snapshot: dict, features: list[dict]) -> None:
    ids = set()
    active = defaultdict(dict)
    for feature in features:
        props = feature["properties"]
        version = props["id"]
        if version in ids:
            raise ValueError(f"Duplicate id {version}")
        ids.add(version)
        first = props.get("from", snapshot["from"])
        last = props.get("to", snapshot["to"])
        if not snapshot["from"] <= first <= last <= snapshot["to"]:
            raise ValueError(f"Invalid years for {version}: {first}-{last}")
        if snapshot["id"] == "cshapes":
            if not props["name"].strip() or any(c in props["name"] for c in "()/"):
                raise ValueError(f"Invalid name for {version}: {props['name']}")
            if props.get("status") not in ("independent", "dependency"):
                raise ValueError(f"Missing or invalid status for {version}")
            entity = version.rsplit(":", 1)[0]
            if props["entity"] != entity:
                raise ValueError(f"Incorrect entity for {version}")
            for year in range(first, last + 1):
                if entity in active[year]:
                    raise ValueError(f"Duplicate {entity} in {year}")
                active[year][entity] = version
    if active:
        changes = [f"{y} ({len(active[y])})" for y in range(snapshot["from"], snapshot["to"] + 1)
                   if active[y] != active.get(y - 1)]
        print(f"{len(changes)} border configurations, year (count): {', '.join(changes)}")


def validate() -> None:
    borders = OUTPUT / "borders"
    previous_end = None
    for snapshot in json.loads((borders / "index.json").read_bytes())["snapshots"]:
        if previous_end is not None and snapshot["from"] <= previous_end:
            raise ValueError(f"Overlapping or unordered snapshot {snapshot['id']}")
        previous_end = snapshot["to"]
        data = json.loads((borders / snapshot["file"]).read_bytes())
        check_versions(snapshot, data["features"])
        overrides = name_overrides(data["features"]) if snapshot["id"] == "cshapes" else {}
        for feature in data["features"]:
            props = feature["properties"]
            entity_id = props["id"]
            if entity_id in overrides and props["name"] != overrides[entity_id]:
                raise ValueError(f"Expected {overrides[entity_id]} for {entity_id}")
            members = props["members"]
            if any(not ISO3.fullmatch(m["iso3"]) for m in members):
                raise ValueError(f"Invalid member code for {entity_id}")
            if (any(not 0 <= m[key] <= 1 for m in members for key in ("w", "s"))
                    or fsum(m["w"] for m in members) > 1.001):
                raise ValueError(f"Invalid member shares for {entity_id}")
            geometry = shape(feature["geometry"])
            if (geometry.geom_type not in ("Polygon", "MultiPolygon")
                    or geometry.is_empty or not geometry.is_valid):
                raise ValueError(f"Invalid geometry for {entity_id}")
            label = Point(props["labelLon"], props["labelLat"])
            if not geometry.distance(label) <= 0.05:
                raise ValueError(f"Label outside {entity_id}")
        print(f"Validated {snapshot['id']}: {len(data['features'])} features")

    metrics = OUTPUT / "metrics"
    for entry in json.loads((metrics / "index.json").read_bytes())["metrics"]:
        data = json.loads((metrics / entry["file"]).read_bytes())
        if any(data[key] != entry[key] for key in ("id", "startYear", "endYear")):
            raise ValueError(f"Index mismatch for {entry['id']}")
        length = data["endYear"] - data["startYear"] + 1
        if any(not ISO3.fullmatch(code) for code in data["values"]):
            raise ValueError(f"Invalid country code for {entry['id']}")
        for code, series in {"world": data["world"], **data["values"]}.items():
            if len(series) != length or any(v is not None and not isfinite(v) for v in series):
                raise ValueError(f"Invalid series for {entry['id']} / {code}")
        print(f"Validated {entry['id']}: {len(data['values'])} countries, {length} years")
