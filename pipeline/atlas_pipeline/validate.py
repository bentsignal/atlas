import csv
import json
import re
from collections import defaultdict
from itertools import pairwise
from math import fsum, isfinite
from pathlib import Path

from shapely import STRtree
from shapely.geometry import Point, shape

from .files import ISO3, OUTPUT


def name_overrides(features: list[dict]) -> dict[str, list[list[int | str]]]:
    """Clip curated name periods to each displayed CShapes version."""
    periods = defaultdict(list)
    with Path(__file__).with_name("names.csv").open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            entity = f"gw:{row['gwcode']}"
            first, last = int(row["from"]), int(row["to"])
            name = row["name"].strip()
            if not name or any(c in name for c in "()/") or not row["note"].strip() or first > last:
                raise ValueError(f"Invalid names.csv row: {row}")
            periods[entity].append((first, last, name))

    unused = set()
    for entity, rows in periods.items():
        rows.sort()
        for (_, end, _), (start, _, _) in pairwise(rows):
            if start <= end:
                raise ValueError(f"Overlapping names.csv rows for {entity} at {start}")
        unused.update((entity, row) for row in rows)

    overrides = {}
    for feature in features:
        p = feature["properties"]
        entity = p["entity"]
        names = []
        for row in periods.get(entity, []):
            first, last, name = row
            if first > p["to"] or last < p["from"]:
                continue
            unused.discard((entity, row))
            if not names or names[-1][1] != name:
                names.append([max(first, p["from"]), name])
        if len(names) > 1 and names[0][0] != p["from"]:
            raise ValueError(f"Missing initial name for {p['id']}")
        if names:
            overrides[p["id"]] = names
    if unused:
        raise ValueError(f"Unused names.csv rows: {sorted(unused)}")
    return overrides


def check_overlaps(features: list[dict]) -> None:
    # A pair's geometry is constant throughout its shared interval. Test
    # each such pair once, covering every year including one-year versions.
    tree = STRtree([shape(f["geometry"]) for f in features])
    for i, geometry in enumerate(tree.geometries):
        a = features[i]["properties"]
        for j in tree.query(geometry):
            if j <= i:
                continue
            b = features[j]["properties"]
            start = max(a["from"], b["from"])
            if start > min(a["to"], b["to"]):
                continue
            # Ignore numerical dust below ~1.24 square metres at the equator.
            if geometry.intersection(tree.geometries[j]).area > 1e-10:
                raise ValueError(f"Overlap in {start}: {a['id']} and {b['id']}")


def check_versions(snapshot: dict, features: list[dict]) -> None:
    historical = snapshot["id"].startswith("cliopatria")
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
        if historical or snapshot["id"] == "cshapes":
            if not props["name"].strip() or any(c in props["name"] for c in "()/"):
                raise ValueError(f"Invalid name for {version}: {props['name']}")
            if "names" in props:
                names = props["names"]
                if len(names) < 2 or names[0] != [first, props["name"]]:
                    raise ValueError(f"Invalid initial name for {version}")
                previous_year, previous_name = names[0]
                for year, name in names[1:]:
                    if (not isinstance(year, int) or not previous_year < year <= last
                            or not name.strip() or any(c in name for c in "()/") or name == previous_name):
                        raise ValueError(f"Invalid rename for {version}: {year} {name}")
                    previous_year, previous_name = year, name
            if historical:
                if (not re.fullmatch(r"hb:[a-z0-9]+(?:-[a-z0-9]+)*", props["entity"])
                        or version != f"{props['entity']}:{props['from']}"
                        or not props["entityFrom"] <= first <= props["to"] <= props["entityTo"]
                        or "status" in props):
                    raise ValueError(f"Invalid Cliopatria version {version}")
            elif props.get("status") not in ("independent", "dependency"):
                raise ValueError(f"Missing or invalid status for {version}")
            entity = version.rsplit(":", 1)[0]
            if props["entity"] != entity:
                raise ValueError(f"Incorrect entity for {version}")
            for year in range(first, last + 1):
                if entity in active[year]:
                    raise ValueError(f"Duplicate {entity} in {year}")
                active[year][entity] = version
    if historical:
        if len(active) != snapshot["to"] - snapshot["from"] + 1:
            raise ValueError(f"Missing years in {snapshot['id']}")
        check_overlaps(features)
    if active:
        changes = [f"{y} ({len(active[y])})" for y in range(snapshot["from"], snapshot["to"] + 1)
                   if active[y] != active.get(y - 1)]
        print(f"{len(changes)} border configurations, year (count): {', '.join(changes)}")


def validate_metric_grades(data: dict) -> None:
    for field in ("estimated", "uncertain"):
        flags = data.get(field, {})
        if not isinstance(flags, dict):
            raise ValueError(f"Invalid {field} field for {data['id']}")
        for code, years in flags.items():
            if code not in data["values"] or not isinstance(years, list):
                raise ValueError(f"Invalid {field} series for {data['id']} / {code}")
            previous = data["startYear"] - 1
            for year in years:
                if (type(year) is not int or not previous < year <= data["endYear"]
                        or data["values"][code][year - data["startYear"]] is None):
                    raise ValueError(f"Invalid {field} year for {data['id']} / {code}: {year}")
                previous = year
            if field == "uncertain" and set(years).intersection(data.get("estimated", {}).get(code, [])):
                raise ValueError(f"Overlapping metric grades for {data['id']} / {code}")


def validate() -> None:
    from .borders import SNAPSHOTS, total_area

    borders = OUTPUT / "borders"
    previous_end = None
    snapshots = json.loads((borders / "index.json").read_bytes())["snapshots"]
    if snapshots != list(SNAPSHOTS):
        raise ValueError("Missing or incorrect border snapshot. Rebuild all border steps.")
    for snapshot in snapshots:
        historical = snapshot["id"].startswith("cliopatria")
        if historical and (borders / snapshot["file"]).stat().st_size >= 5_000_000:
            raise ValueError(f"{snapshot['id']} exceeds size budget")
        if previous_end is not None and snapshot["from"] <= previous_end:
            raise ValueError(f"Overlapping or unordered snapshot {snapshot['id']}")
        previous_end = snapshot["to"]
        data = json.loads((borders / snapshot["file"]).read_bytes())
        check_versions(snapshot, data["features"])
        overrides = name_overrides(data["features"]) if snapshot["id"] == "cshapes" else {}
        for feature in data["features"]:
            props = feature["properties"]
            entity_id = props["id"]
            if snapshot["id"] == "cshapes":
                names = overrides.get(entity_id, [])
                expected = names if len(names) > 1 else None
                if (names and props["name"] != names[0][1]) or props.get("names") != expected:
                    raise ValueError(f"Expected names {names} for {entity_id}")
            members = props["members"]
            if any(not ISO3.fullmatch(m["iso3"]) for m in members):
                raise ValueError(f"Invalid member code for {entity_id}")
            if (any(not 0 <= m[key] <= 1 for m in members for key in ("w", "s"))
                    or fsum(m["w"] for m in members) > 1):
                raise ValueError(f"Invalid member shares for {entity_id}")
            geometry = shape(feature["geometry"])
            if (geometry.geom_type not in ("Polygon", "MultiPolygon")
                    or geometry.is_empty or not geometry.is_valid):
                raise ValueError(f"Invalid geometry for {entity_id}")
            label = Point(props["labelLon"], props["labelLat"])
            if historical and props["areaKm2"] != round(total_area(geometry)):
                raise ValueError(f"Incorrect displayed land area for {entity_id}")
            if not (geometry.contains(label) if historical else geometry.distance(label) <= 0.05):
                raise ValueError(f"Label outside {entity_id}")
        print(f"Validated {snapshot['id']}: {len(data['features'])} features")

    metrics = OUTPUT / "metrics"
    entries = json.loads((metrics / "index.json").read_bytes())["metrics"]
    expected = [key for key, filename in (("war", "conflicts.json"), ("sovereignty", "sovereignty.json"))
                if (OUTPUT / filename).exists()]
    if expected and [entry["id"] for entry in entries[-len(expected):]] != expected:
        raise ValueError(f"Expected {expected} at the end of the metric index. Run metrics again.")
    for entry in entries:
        data = json.loads((metrics / entry["file"]).read_bytes())
        if any(data[key] != entry[key] for key in ("startYear", "endYear")):
            raise ValueError(f"Index mismatch for {entry['id']}")
        if entry.get("kind") == "conflict":
            if entry["id"] != "war" or entry["file"] != "../conflicts.json":
                raise ValueError("Invalid conflict metric")
            validate_conflicts(data)
            continue
        if entry.get("kind") == "sovereignty":
            from .sovereignty import validate_sovereignty

            if entry["id"] != "sovereignty" or entry["file"] != "../sovereignty.json":
                raise ValueError("Invalid sovereignty metric")
            validate_sovereignty(data)
            continue
        if entry.get("kind", "numeric") != "numeric" or data["id"] != entry["id"]:
            raise ValueError(f"Index mismatch for {entry['id']}")
        if entry["source"]["name"] == "Gapminder":
            from .metrics import METRICS, Gapminder

            source = next(metric.source for metric in METRICS if metric.id == entry["id"])
            if (not isinstance(source, Gapminder) or data["endYear"] != source.through
                    or entry["tolerance"] != 0 or None in data["world"]):
                raise ValueError(f"Invalid Gapminder coverage for {entry['id']}")
        length = data["endYear"] - data["startYear"] + 1
        if any(not ISO3.fullmatch(code) for code in data["values"]):
            raise ValueError(f"Invalid country code for {entry['id']}")
        for code, series in {"world": data["world"], **data["values"]}.items():
            if len(series) != length or any(v is not None and not isfinite(v) for v in series):
                raise ValueError(f"Invalid series for {entry['id']} / {code}")
            if entry["unit"] == "%" and any(v is not None and not 0 <= v <= 100 for v in series):
                raise ValueError(f"Invalid percentage for {entry['id']} / {code}")
        counts = [sum(v is not None for v in column) for column in zip(*data["values"].values())]
        if not counts or not counts[-1]:
            raise ValueError(f"Missing final country data for {entry['id']}")
        peak = max(counts)
        opening = max(year for year, n in enumerate(counts, data["startYear"]) if n >= peak / 4)
        if entry.get("defaultYear", entry["endYear"]) != opening:
            raise ValueError(f"Invalid defaultYear for {entry['id']}")
        validate_metric_grades(data)
        print(f"Validated {entry['id']}: {len(data['values'])} countries, {length} years")


def validate_conflicts(data: dict) -> None:
    from .conflicts import (COW_START, END, ISO_BY_GW, START, UCDP_START, UCDP_TYPES,
                            active_entities, historical_codes)

    active = active_entities()
    if data["gwByHb"] != historical_codes(active):
        raise ValueError("Invalid conflict Cliopatria mapping")
    mapping = data["gwByIso3"]
    if (any(type(code) is not int for code in mapping.values())
            or mapping != {iso: gw for gw, iso in ISO_BY_GW.items()}):
        raise ValueError("Invalid conflict GW mapping")

    wars = data["conflicts"]
    if not wars or wars != sorted(wars, key=lambda w: (w["from"], w["name"])):
        raise ValueError("Missing or unordered conflicts")
    early = wars[0]["source"]
    if early not in {"wikidata", "cow"}:
        raise ValueError("Expected Wikidata or local COW before 1946")
    if early == "wikidata":
        from .borders import CLIOPATRIA
        from .wikidata import state_codes

        for actor, codes in state_codes().items():
            for year, code in codes.items():
                if year < CLIOPATRIA["from"] and code not in active[year]:
                    raise ValueError(f"No active early border for {actor} in {year}: {code}")
    start = COW_START if early == "cow" else START
    if (data["startYear"] != start or data["endYear"] != END
            or set(data["years"]) != {str(y) for y in range(start, END + 1)}):
        raise ValueError("Invalid conflict year coverage")
    for i, war in enumerate(wars):
        if (not war["name"].strip() or len(war["name"]) > 60 or war["type"] not in UCDP_TYPES.values()
                or not start <= war["from"] <= war["to"] <= END
                or war["source"] != (early if war["from"] < UCDP_START else "ucdp")
                or war["from"] < UCDP_START <= war["to"]):
            raise ValueError(f"Invalid conflict {i}: {war}")

    for key, entities in data["years"].items():
        year = int(key)
        if list(entities) != sorted(entities):
            raise ValueError(f"Unordered conflict entities in {year}")
        for entity, pairs in entities.items():
            if entity not in active[year] or (entity.startswith("iso:") and entity[4:] not in mapping):
                raise ValueError(f"No active conflict entity {entity} in {year}")
            seen = set()
            for entry in pairs:
                if not isinstance(entry, list) or len(entry) not in (2, 3):
                    raise ValueError(f"Invalid conflict entry {entry} for {entity} in {year}")
                index, level = entry[:2]
                if type(index) is not int or not 0 <= index < len(wars) or index in seen:
                    raise ValueError(f"Invalid or duplicate conflict {index} for {entity} in {year}")
                seen.add(index)
                if not wars[index]["from"] <= year <= wars[index]["to"]:
                    raise ValueError(f"Conflict {index} outside its range for {entity} in {year}")
                if type(level) is not int or level not in (1, 2) or (year < UCDP_START and level != 2):
                    raise ValueError(f"Invalid conflict level {level} for {entity} in {year}")
                if len(entry) == 3 and (wars[index]["source"] != "wikidata"
                                        or type(entry[2]) is not int or entry[2] not in (1, 2)):
                    raise ValueError(f"Invalid conflict grade {entry[2]} for {entity} in {year}")
            if not pairs or pairs != sorted(pairs, key=lambda p: (-p[1], p[0])):
                raise ValueError(f"Empty or unordered conflicts for {entity} in {year}")
    print(f"Validated {len(wars)} conflicts, {len(data['years'])} years, {len(mapping)} modern GW codes")
