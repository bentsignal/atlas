import json
from math import isfinite

from shapely.geometry import Point, shape

from .files import ISO3, OUTPUT


def validate() -> None:
    borders = OUTPUT / "borders"
    for snapshot in json.loads((borders / "index.json").read_bytes())["snapshots"]:
        data = json.loads((borders / snapshot["file"]).read_bytes())
        ids = set()
        for feature in data["features"]:
            props = feature["properties"]
            entity_id = props["id"]
            if entity_id in ids:
                raise ValueError(f"Duplicate id {entity_id}")
            ids.add(entity_id)
            if any(not ISO3.fullmatch(m["iso3"]) for m in props["members"]):
                raise ValueError(f"Invalid member code for {entity_id}")
            geometry = shape(feature["geometry"])
            if (geometry.geom_type not in ("Polygon", "MultiPolygon")
                    or geometry.is_empty or not geometry.is_valid):
                raise ValueError(f"Invalid geometry for {entity_id}")
            label = Point(props["labelLon"], props["labelLat"])
            # Rounding both coordinates to 0.01 degrees can shift a point by 0.0071.
            if geometry.distance(label) > 0.0071:
                raise ValueError(f"Label outside {entity_id}")
        print(f"Validated {snapshot['id']}: {len(ids)} features")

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
