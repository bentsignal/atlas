"""Build the annual pre-CShapes snapshots from reviewed Cliopatria polities."""

import csv
import json
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import pairwise
from os import process_cpu_count
from pathlib import Path
from zipfile import ZipFile

from shapely import STRtree, MultiPolygon, Polygon, union_all
from shapely.geometry import mapping, shape

from .borders import (CLIOPATRIA, CSHAPES, EARLY, SNAPSHOTS, border_feature, modern_countries,
                      total_area, write_snapshot)
from .coast import Coast, simplify_map
from .cshapes import Crosswalk
from .files import OUTPUT, download
from .validate import check_overlaps, check_versions

REVISION = "04b4e06bb4cce4f4834a057efbd23d4453619256"
URL = f"https://raw.githubusercontent.com/Seshat-Global-History-Databank/cliopatria/{REVISION}/cliopatria.geojson.zip"
type Polity = tuple[int, dict, Polygon | MultiPolygon]


def read_review(filename: str) -> list[dict]:
    with Path(__file__).with_name(filename).open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    if any(not row["note"].strip() for row in rows):
        raise ValueError(f"Missing review note in {filename}")
    return rows


def selected(features: list[dict], snapshot: dict, rules: dict) -> list[Polity]:
    result = []
    for feature in features:
        p = feature["properties"]
        first = max(snapshot["from"], p["FromYear"])
        last = min(snapshot["to"], p["ToYear"])
        if first > last or p["Type"] != "POLITY":
            continue
        rule = rules[p["Name"]]
        if rule["priority"] == "drop":
            continue
        props = {"entity": rule["entity"], "name": rule["name"], "from": first, "to": last}
        result.append((int(rule["priority"]), props, shape(feature["geometry"])))
    return result


def versions(polities: list[Polity]) -> list[dict]:
    # Children already partition the parent geometries. Clip only actual remaining
    # conflicts, and only while both rows are active. A lower number wins.
    tree = STRtree([g for _, _, g in polities])
    by_entity = defaultdict(list)
    for priority, p, geometry in polities:
        first, last = p["from"], p["to"]
        cuts = []
        boundaries = {first, last + 1}
        if priority > 1:
            for j in sorted(tree.query(geometry)):
                rank, other, candidate = polities[j]
                start, end = max(first, other["from"]), min(last, other["to"])
                if rank >= priority or start > end or not geometry.relate_pattern(candidate, "2********"):
                    continue
                cuts.append((start, end, candidate))
                boundaries.update((start, end + 1))
        for start, stop in pairwise(sorted(boundaries)):
            part = geometry
            for a, b, candidate in cuts:
                if a <= start <= b:
                    part = part.difference(candidate)
            if part.is_empty:
                raise ValueError(f"Clipped away {p['entity']} in {start}")
            by_entity[p["entity"]].append((start, stop - 1, p["name"], part))

    result = []
    for entity, periods in sorted(by_entity.items()):
        periods.sort(key=lambda period: period[0])
        props = None
        previous = None
        for start, end, name, part in periods:
            if (props is not None and props["to"] + 1 == start and props["name"] == name
                    and part.equals(previous)):
                props["to"] = end
                continue
            props = {
                "id": f"{entity}:{start}", "entity": entity, "name": name,
                "from": start, "to": end, "entityFrom": periods[0][0], "entityTo": periods[-1][1],
            }
            result.append({"type": "Feature", "properties": props, "geometry": mapping(part)})
            previous = part
    print(f"{len(by_entity)} entities, {len(result)} versions")
    return result


def transition(features: list[dict]) -> None:
    path = OUTPUT / "borders" / CSHAPES["file"]
    if not path.exists():
        print("Build cshapes first for the transition report")
        return
    before = {p["entity"]: p for f in features if (p := f["properties"])["to"] == CLIOPATRIA["to"]}
    after = {p["entity"]: p for f in json.loads(path.read_bytes())["features"]
             if (p := f["properties"])["from"] == CSHAPES["from"]}
    differences = []
    for row in read_review("cliopatria_gw.csv"):
        a = before.pop(row["entity"])
        b = after.pop("gw:" + row["gwcode"])
        differences.append((b["areaKm2"] - a["areaKm2"], a, b))
    print(f"{len(differences)} continuations. Largest changes in km² (1885, 1886, delta):")
    for delta, a, b in sorted(differences, key=lambda item: -abs(item[0]))[:10]:
        print(f"  {a['entity']} -> {b['entity']}: {a['areaKm2']:,} {b['areaKm2']:,} {delta:+,}")
    for year, remaining in [(1885, before), (1886, after)]:
        print(f"{year}: {len(remaining)} unlinked. Largest by area (km²):")
        for p in sorted(remaining.values(), key=lambda p: -p["areaKm2"])[:5]:
            print(f"  {p['name']} {p['areaKm2']:,}")


def configure_coast(land: MultiPolygon) -> None:
    # Each worker reuses the land index and coastal bands for many dates.
    global coast
    coast = Coast(land)


def display_map(originals):
    return simplify_map(coast.fit(originals))


def display_versions(features: list[dict], pool: ProcessPoolExecutor) -> list[dict]:
    props = [f["properties"] for f in features]
    shapes = [shape(f["geometry"]) for f in features]
    changes = sorted({p["from"] for p in props} | {p["to"] + 1 for p in props})
    active = {y: [i for i, p in enumerate(props) if p["from"] <= y <= p["to"]] for y in changes[:-1]}
    maps = pool.map(display_map, ([shapes[i] for i in indices] for indices in active.values()))
    result = []
    previous = {}
    for (year, indices), parts in zip(active.items(), maps, strict=True):
        for i, part in zip(indices, parts, strict=True):
            if i in previous:
                old, feature = previous[i]
                if part.equals_exact(old, 0):
                    continue
                feature["properties"]["to"] = year - 1
            p = props[i]
            feature = border_feature({**p, "from": year, "id": f"{p['entity']}:{year}"}, part, total_area(part))
            result.append(feature)
            previous[i] = part, feature
    return result


def write_period(snapshot: dict, features: list[dict]) -> None:
    output = []
    for f in features:
        p = f["properties"]
        first, last = max(snapshot["from"], p["from"]), min(snapshot["to"], p["to"])
        if first <= last:
            props = {**p, "id": f"{p['entity']}:{first}", "from": first, "to": last}
            output.append({**f, "properties": props})
    # Keep repeated coastlines close enough for gzip's 32 KiB window.
    output.sort(key=lambda f: (f["properties"]["entity"], f["properties"]["from"]))
    check_versions(snapshot, output)
    write_snapshot(snapshot, output)


def build_window(window: dict, source: list[dict], rules: dict, crosswalk: Crosswalk,
                 pool: ProcessPoolExecutor) -> None:
    features = versions(selected(source, window, rules))
    check_overlaps(features)
    for feature in features:
        props = feature["properties"]
        original = shape(feature["geometry"])
        props["members"] = crosswalk.members(original, total_area(original), props)

    output = display_versions(features, pool)
    if window == CLIOPATRIA:
        transition(output)
    for snapshot in SNAPSHOTS:
        if window["from"] <= snapshot["from"] <= window["to"]:
            write_period(snapshot, output)


def build() -> None:
    with ZipFile(download(URL, f"cliopatria-{REVISION[:12]}.zip")) as archive:
        source = json.loads(archive.read("cliopatria.geojson"))["features"]
    rows = read_review("cliopatria_selection.csv")
    rules = {r["source"]: r for r in rows}
    used = {p["Name"] for f in source if (p := f["properties"])["Type"] == "POLITY"
            and p["FromYear"] <= CLIOPATRIA["to"] and p["ToYear"] >= EARLY["from"]}
    if len(rows) != len(rules) or rules.keys() != used:
        raise ValueError(f"Duplicate, missing or unused selections: {rules.keys() ^ used}")
    crosswalk = Crosswalk()
    land = union_all([g for *_, g in modern_countries()])
    with ProcessPoolExecutor(min(process_cpu_count() or 1, 8), initializer=configure_coast,
                             initargs=(land,)) as pool:
        for window in (CLIOPATRIA, EARLY):
            build_window(window, source, rules, crosswalk, pool)
