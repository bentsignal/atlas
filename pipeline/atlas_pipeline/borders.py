import json
from collections import Counter, defaultdict
from itertools import pairwise
from math import fsum, radians, sin

from shapely import LinearRing, MultiPolygon, Polygon, make_valid, set_precision
from shapely.geometry import mapping, shape
from shapely.ops import polylabel

from .files import ISO3, OUTPUT, download, write_json

FILENAME = "ne_50m_admin_0_countries.geojson"
URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
# Breakaway areas Natural Earth draws separately but statistics report inside the parent country.
MEMBER_OVERRIDES = {"SOL": "SOM", "CYN": "CYP"}
# Keep the two source windows intact for crosswalk midpoints. Split only
# finished display versions, at years when the political map already changes.
EARLY = {"id": "cliopatria-early", "from": 1000, "to": 1799}
CLIOPATRIA = {"id": "cliopatria", "from": 1800, "to": 1885}
CSHAPES = {"id": "cshapes", "from": 1886, "to": 2019, "file": "cshapes.geojson"}
MODERN = {"id": "ne-modern", "from": 2020, "to": 2100, "file": "ne-modern.geojson"}


def periods(window: dict, *starts: int):
    for first, stop in pairwise((window["from"], *starts, window["to"] + 1)):
        key = window["id"] if first == window["from"] else f"cliopatria-{first}"
        yield {"id": key, "from": first, "to": stop - 1, "file": f"{key}.geojson"}


SNAPSHOTS = (*periods(EARLY, 1402, 1609, 1721), *periods(CLIOPATRIA, 1848), CSHAPES, MODERN)


def write_snapshot(snapshot: dict, features: list[dict]) -> None:
    folder = OUTPUT / "borders"
    write_json(folder / snapshot["file"], {"type": "FeatureCollection", "features": features})
    snapshots = [s for s in SNAPSHOTS if (folder / s["file"]).is_file()]
    write_json(folder / "index.json", {"snapshots": snapshots})


def country_code(properties: dict) -> str:
    if properties["ADM0_A3"] == "KOS":
        code, field = "XKX", "Kosovo override"
    else:
        for field in ("ISO_A3", "ISO_A3_EH", "ADM0_A3"):
            code = properties[field]
            if ISO3.fullmatch(code):
                break
        else:
            raise ValueError(f"No usable code for {properties['NAME']}")
    if field != "ISO_A3":
        print(f"Fallback: {properties['NAME']} -> {code} ({field})")
    return code


def ring_area(ring: LinearRing) -> float:
    # Integrate sin(latitude) over longitude on a sphere of mean radius 6371 km.
    # Natural Earth splits polygons at the antimeridian.
    integral = fsum(
        radians(x2 - x1) * (sin(radians(y1)) + sin(radians(y2)))
        for (x1, y1), (x2, y2) in pairwise(ring.coords)
    )
    return abs(integral) * 6371.0088**2 / 2


def area_km2(polygon: Polygon) -> float:
    return ring_area(polygon.exterior) - sum(map(ring_area, polygon.interiors))


def polygon_parts(geometry):
    if geometry.is_empty:
        return
    if isinstance(geometry, Polygon):
        yield geometry
    elif geometry.geom_type in ("GeometryCollection", "MultiPolygon"):
        for part in geometry.geoms:
            yield from polygon_parts(part)


def total_area(geometry) -> float:
    return sum(map(area_km2, polygon_parts(geometry)))


def rounded_geometry(geometry):
    rounded = set_precision(geometry, 0.001, mode="pointwise")
    if rounded.is_valid and not rounded.is_empty:
        return rounded
    # Repair may return collapsed lines and intersection points off the grid.
    repaired = make_valid(rounded)
    polygons = MultiPolygon(list(polygon_parts(repaired)))
    result = set_precision(polygons, 0.001)
    if result.is_empty or not result.is_valid:
        raise ValueError("No valid polygon after rounding")
    return result


def border_feature(properties: dict, geometry, area: float) -> dict:
    geometry = rounded_geometry(geometry)
    anchor = polylabel(max(polygon_parts(geometry), key=area_km2), tolerance=0.1)
    return {
        "type": "Feature",
        "properties": {
            **properties,
            "labelLon": round(anchor.x, 2),
            "labelLat": round(anchor.y, 2),
            "areaKm2": round(area),
        },
        "geometry": mapping(geometry),
    }


def modern_countries():
    source = json.loads(download(URL + FILENAME, FILENAME).read_bytes())
    for feature in source["features"]:
        props = feature["properties"]
        if props["ADM0_A3"] != "ATA":
            code = country_code(props)
            yield code, MEMBER_OVERRIDES.get(code, code), props, shape(feature["geometry"])


def build() -> None:
    countries = list(modern_countries())
    counts = Counter(code for code, _, _, _ in countries)
    # Multiple Natural Earth features can report under one statistical code.
    areas = defaultdict(float)
    for _, iso3, _, geometry in countries:
        areas[iso3] += total_area(geometry)
    features = []
    for code, iso3, props, original in countries:
        entity_id = f"iso:{code}"
        if counts[code] > 1:
            if props["ADM0_A3"] != code:
                entity_id += f"-{props['ADM0_A3']}"
            print(f"Shared {code}: {props['NAME']} -> {entity_id}")

        area = total_area(original)
        features.append(border_feature({
            "id": entity_id,
            "name": props["NAME"],
            "members": [{"iso3": iso3, "w": 1, "s": round(area / areas[iso3], 3)}],
        }, original, area))

    write_snapshot(MODERN, features)
