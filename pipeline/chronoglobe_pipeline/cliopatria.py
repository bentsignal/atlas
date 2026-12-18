"""Build the annual pre-CShapes snapshots from reviewed Cliopatria polities."""

import csv
import json
from collections import defaultdict
from itertools import pairwise
from pathlib import Path
from zipfile import ZipFile

from shapely import STRtree, MultiPolygon, Polygon, coverage_simplify
from shapely.geometry import mapping, shape

from .borders import (CLIOPATRIA, CSHAPES, EARLY, border_feature, polygon_parts,
                      rounded_geometry, total_area, write_snapshot)
from .cshapes import Crosswalk, simplify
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


def display_geometries(features: list[dict]) -> dict:
    # Keep shared edges and islands across 1,300+ versions within 5 MB.
    simplified = simplify(features, "6%")
    # Mapshaper closes a hole around a Habsburg exclave. Rounding also
    # introduces two slivers along the Trucial coast. Use the contemporary
    # neighbour's edges at export precision without altering the crosswalk.
    neighbours = {
        "hb:minor-states-of-the-holy-roman-empire": "hb:austria",
        "hb:emirate-of-nejd": "hb:trucial-states",
        "hb:muscat-and-oman": "hb:trucial-states",
    }
    props = [f["properties"] for f in features]
    for p in props:
        if p["entity"] not in neighbours:
            continue
        part = shape(mapping(rounded_geometry(simplified[p["id"]])))
        for q in props:
            if q["entity"] == neighbours[p["entity"]] and q["from"] <= p["from"] <= q["to"]:
                other = shape(mapping(rounded_geometry(simplified[q["id"]])))
                if part.relate_pattern(other, "2********"):
                    simplified[p["id"]] = part.difference(other)
    return simplified


def clip(part, other):
    remaining = part.difference(other, grid_size=0.001)
    if remaining.geom_type == "GeometryCollection":
        remaining = MultiPolygon(list(polygon_parts(remaining)))
    return remaining


def early_display(features: list[dict], tolerance: float) -> list[dict]:
    # Simplify each contemporary coverage together. Combining eight centuries
    # would constrain edges at every crossing with extinct and future borders.
    props = [f["properties"] for f in features]
    shapes = []
    for f in features:
        parts = list(polygon_parts(shape(f["geometry"])))
        cutoff = min(tolerance ** 2, 0.08 * sum(g.area for g in parts), max(g.area for g in parts))
        shapes.append(MultiPolygon([g for g in parts if g.area >= cutoff]))

    result = []
    previous = {}
    for year in sorted({p["from"] for p in props} | {p["to"] + 1 for p in props}):
        active = [i for i, p in enumerate(props) if p["from"] <= year <= p["to"]]
        if not active:
            continue
        simple = coverage_simplify([shapes[i] for i in active], tolerance)
        # Restore detail if the coarse coverage reduces a small territory
        # to a sliver. Reconcile the resulting edges below.
        for j, i in enumerate(active):
            if simple[j].area < 0.5 * shapes[i].area:
                simple[j] = shapes[i].simplify(min(0.1, shapes[i].area ** 0.5 / 10))
        tree = STRtree([shape(mapping(rounded_geometry(g))) for g in simple])
        # The source isn't fully noded. Protect the smaller territory if
        # independent edge simplification or rounding introduces a sliver.
        placed = {}
        for j in sorted(range(len(active)), key=lambda j: tree.geometries[j].area):
            i = active[j]
            part = tree.geometries[j]
            for k in sorted(tree.query(part)):
                if k in placed and part.relate_pattern(placed[k], "2********"):
                    part = clip(part, placed[k])
            # Snap rounding at a triple junction can push an edge across
            # another neighbour. Leave a small margin at those junctions.
            for attempt in range(8):
                conflicts = [placed[k] for k in sorted(tree.query(part))
                             if k in placed and part.relate_pattern(placed[k], "2********")]
                if not conflicts:
                    break
                for other in conflicts:
                    part = clip(part, other.buffer(0.002 * (attempt + 1), join_style="mitre"))
            placed[j] = part
            if i in previous:
                old, feature = previous[i]
                if part.equals_exact(old, 0):
                    continue
                feature["properties"]["to"] = year - 1
            p = props[i]
            feature = border_feature({**p, "from": year, "id": f"{p['entity']}:{year}"}, part, p["areaKm2"])
            result.append(feature)
            previous[i] = (part, feature)
    return result


def build_snapshot(snapshot: dict, source: list[dict], rules: dict, crosswalk: Crosswalk) -> None:
    features = versions(selected(source, snapshot, rules))
    check_overlaps(features)
    simplified = display_geometries(features) if snapshot == CLIOPATRIA else None
    output = []
    for feature in features:
        props = feature["properties"]
        original = shape(feature["geometry"])
        area = total_area(original)
        props["members"] = crosswalk.members(original, area, props)
        if simplified is None:
            props["areaKm2"] = round(area)
        else:
            output.append(border_feature(props, simplified[props["id"]], area))

    if simplified is None:
        output = early_display(features, 0.65)

    check_versions(snapshot, output)
    if snapshot == CLIOPATRIA:
        transition(output)
    write_snapshot(snapshot, output)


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
    for snapshot in (CLIOPATRIA, EARLY):
        build_snapshot(snapshot, source, rules, crosswalk)
