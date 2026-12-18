"""Build the annual pre-CShapes snapshot from reviewed Cliopatria polities."""

import csv
import json
from collections import defaultdict
from itertools import pairwise
from pathlib import Path
from zipfile import ZipFile

from shapely import STRtree, MultiPolygon, Polygon
from shapely.geometry import mapping, shape

from .borders import CLIOPATRIA, CSHAPES, border_feature, rounded_geometry, total_area, write_snapshot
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


def selected(features: list[dict]) -> list[Polity]:
    rows = read_review("cliopatria_selection.csv")
    rules = {r["source"]: r for r in rows}
    used = set()
    result = []
    for feature in features:
        p = feature["properties"]
        first = max(CLIOPATRIA["from"], p["FromYear"])
        last = min(CLIOPATRIA["to"], p["ToYear"])
        if first > last or p["Type"] != "POLITY":
            continue
        rule = rules[p["Name"]]
        used.add(p["Name"])
        if rule["priority"] == "drop":
            continue
        props = {"entity": rule["entity"], "name": rule["name"], "from": first, "to": last}
        result.append((int(rule["priority"]), props, shape(feature["geometry"])))
    if len(rows) != len(used):
        raise ValueError(f"Duplicate or unused selections: {rules.keys() - used}")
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


def build() -> None:
    with ZipFile(download(URL, f"cliopatria-{REVISION[:12]}.zip")) as archive:
        polities = selected(json.loads(archive.read("cliopatria.geojson"))["features"])
    features = versions(polities)
    check_overlaps(features)
    simplified = display_geometries(features)
    crosswalk = Crosswalk()
    output = []
    for feature in features:
        props = feature["properties"]
        original = shape(feature["geometry"])
        area = total_area(original)
        props["members"] = crosswalk.members(original, area, props)
        output.append(border_feature(props, simplified[props["id"]], area))
    check_versions(CLIOPATRIA, output)
    transition(output)
    write_snapshot(CLIOPATRIA, output)
