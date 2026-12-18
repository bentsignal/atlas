"""July 1 sovereignty, reviewed flag periods and licensed Commons images."""

import csv
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from hashlib import sha1, sha256
from html import escape, unescape
from io import BytesIO
from itertools import batched
from pathlib import Path
from time import sleep
from urllib.error import HTTPError
from urllib.parse import unquote, urlencode
from urllib.request import Request, urlopen

from .borders import CLIOPATRIA, CSHAPES, EARLY, MODERN, SNAPSHOTS
from .cliopatria import read_review
from .conflicts import ISO_BY_GW
from .files import OUTPUT, RAW, ROOT, write_json

START, END = EARLY["from"], 2024
FLAGS = OUTPUT / "flags"


def table(name):
    path = Path(__file__).with_name(f"sovereignty_{name}.csv")
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def flag_candidates():
    """Refresh source statements for manual review without changing the table."""
    from .wikidata import query, table as wikidata_table

    sparql = """
    SELECT ?item ?flag ?start ?end WHERE {
      VALUES ?item { ITEMS }
      { ?item p:P41 ?statement . ?statement ps:P41 ?flag }
      UNION {
        # North Korea's country item now gives only a post-coverage design.
        VALUES ?item { wd:Q103064 }
        ?item p:P18 ?statement . ?statement ps:P18 ?flag
      }
      ?statement wikibase:rank ?rank .
      FILTER(?rank != wikibase:DeprecatedRank)
      OPTIONAL { ?statement pq:P580 ?start }
      OPTIONAL { ?statement pq:P582 ?end }
    }
    """
    items = {r["qid"] for r in table("flags")} | {r["qid"] for r in wikidata_table("states")}
    found = set()
    for group in batched(sorted(items), 60):
        for r in query(sparql.replace("ITEMS", " ".join("wd:" + q for q in group))):
            name = unquote(r["flag"].split("FilePath/")[-1])
            found.add((r["item"], name))
            print(r["item"], r.get("start", "")[:10], r.get("end", "")[:10], name)
    for r in table("flags"):
        if (r["qid"], r["file"]) not in found:
            print(f"Review changed statement: {r}")


def cached(url):
    path = RAW / ("flag-" + sha256(url.encode()).hexdigest())
    if not path.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        request = Request(url, headers={
            "User-Agent": "Chronoglobe/0.1 (https://github.com/bentsignal/chronoglobe)",
        })
        for attempt in range(4):
            try:
                with urlopen(request, timeout=60) as response:
                    content = response.read()
                path.write_bytes(content)
                break
            except HTTPError as exc:
                if attempt == 3 or exc.code not in (429, 502, 503, 504):
                    raise
                delay = exc.headers.get("Retry-After", "")
                sleep(int(delay) if delay.isdigit() else 15 * (attempt + 1))
    return path.read_bytes()


def metadata(names):
    result = {}
    for group in batched(sorted(set(names)), 25):
        url = "https://commons.wikimedia.org/w/api.php?" + urlencode({
            "action": "query", "format": "json", "prop": "imageinfo", "redirects": 1,
            "iiprop": "extmetadata|url|size|sha1", "iiurlwidth": 64,
            "iiextmetadatafilter": "LicenseShortName|LicenseUrl|Artist|Copyrighted|License",
            "titles": "|".join("File:" + name for name in group),
        })
        data = json.loads(cached(url))["query"]
        pages = {p["title"]: p for p in data["pages"].values()}
        redirects = {r["from"]: r["to"] for key in ("normalized", "redirects") for r in data.get(key, [])}
        for name in group:
            title = "File:" + name
            for _ in range(3):
                title = redirects.get(title, title)
            result[name] = pages[title].get("imageinfo", [{}])[0]
    return result


def field(info, key):
    return info.get("extmetadata", {}).get(key, {}).get("value", "")


def allowed(info):
    license = field(info, "LicenseShortName")
    return license in ("Public domain", "CC0") or bool(re.fullmatch(r"CC BY (?:[1-4]\.0|2\.5)", license))


def image(info):
    svg = info["size"] < 20_000
    url = info["url" if svg else "thumburl"].partition("?")[0]
    content = cached(url)
    if svg:
        if sha1(content).hexdigest() != info["sha1"]:
            raise ValueError(f"Commons revision changed since license review: {url}")
        if re.search(rb"""<(?:script|foreignObject)|\son[a-z]+\s*=|(?:href|src)\s*=\s*["'](?!#)|<!ENTITY""",
                     content, re.I):
            raise ValueError(f"Unexpected active or external content: {url}")
        return "svg", content
    if not content.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError(f"Expected a PNG thumbnail for {url}")
    return "png", content


# Natural Earth ADM0 sovereignty groups. Free association (NIU, COK) does not
# imply administration by NZ. Keep separate de facto units separate.
MODERN_GROUPS = {
    "USA": "MNP VIR GUM ASM PRI",
    "GBR": "SGS IOT SHN PCN AIA FLK CYM BMU VGB TCA MSR JEY GGY IMN",
    "NLD": "ABW CUW SXM",
    "FRA": "SPM WLF MAF BLM PYF NCL ATF",
    "FIN": "ALA",
    "DNK": "GRL FRO",
    "CHN": "MAC HKG",
    "AUS": "AUS-IOA HMD NFK AUS-ATC",
}
UNASSIGNED = {"iso:ESH": "Western Sahara disputed", "iso:KAS": "Siachen Glacier disputed"}
GW = {"iso:" + iso: str(code) for code, iso in ISO_BY_GW.items()}
GW.update({r["entity"]: r["gwcode"] for r in read_review("cliopatria_gw.csv")})


def code(key):
    """Share colors across snapshots without changing active controller keys."""
    return GW.get(key, key if key.startswith("hb:") else key.split(":")[1])


def borders():
    active = {year: {} for year in range(START, END + 1)}
    features = []
    for snapshot in SNAPSHOTS:
        path = OUTPUT / "borders" / snapshot["file"]
        for f in json.loads(path.read_bytes())["features"]:
            p = f["properties"]
            key = p.get("entity", p["id"])
            first = p.get("from", snapshot["from"])
            last = min(END, p.get("to", snapshot["to"]))
            features.append((key, first, last, f["geometry"]))
            for year in range(first, last + 1):
                active[year][key] = p
    return active, features


# GW keeps the Boer republics independent until union, even after the 1902 peace.
# London also held the dominions' foreign policy until the end of 1931.
DOMINIONS = {"gw:20", "gw:900", "gw:920", "gw:560"}
BOER_REPUBLICS = {"gw:563", "gw:564"}


def ownership(active, report=False):
    owners = defaultdict(list)
    reviewed = {}
    unknown = []
    # Cliopatria has no status. Require a decision even for self-rule and gaps.
    for row in read_review("cliopatria_owners.csv"):
        key, owner = row["entity"], row["owner"] or None
        first, last = int(row["from"]), int(row["to"])
        if not START <= first <= last <= CLIOPATRIA["to"]:
            raise ValueError(f"Invalid Cliopatria review {row}")
        for y in range(first, last + 1):
            if key not in active[y] or (y, key) in reviewed:
                raise ValueError(f"Overlapping or inactive polity {key} in {y}")
            reviewed[y, key] = owner
        if not owner:
            unknown.append(f"{key} {first}-{last} {row['note']}")

    for row in table("owners"):
        key = "gw:" + row["gwcode"]
        owner = "gw:" + row["owner_gwcode"] if row["owner_gwcode"] else None
        first, last = int(row["from"]), int(row["to"])
        if not row["note"].strip() or not CSHAPES["from"] <= first <= last <= CSHAPES["to"]:
            raise ValueError(f"Invalid owner review {row}")
        for y in range(first, last + 1):
            status = active[y].get(key, {}).get("status")
            british = owner == "gw:200" and (
                (key in DOMINIONS and y <= 1931) or (key in BOER_REPUBLICS and 1902 <= y <= 1909)
            )
            if (y, key) in reviewed or not (status == "dependency" or (british and status)):
                raise ValueError(f"Overlapping or inactive dependency {key} in {y}")
            reviewed[y, key] = owner
        if not owner:
            unknown.append(f"{key} {first}-{last} {row['note']}")

    # Includes Papua under Australia and Swaziland under Transvaal in July 1902.
    for (y, key), owner in reviewed.items():
        if (owner in DOMINIONS or owner in BOER_REPUBLICS) and (y, owner) in reviewed:
            reviewed[y, key] = reviewed[y, owner]
    for (y, key), owner in sorted(reviewed.items(), key=lambda item: (item[0][1], item[0][0])):
        # An explicit null overrides the self-rule fallback for mixed histories.
        if owner == key:
            continue
        spans = owners[key]
        if not owner and not key.startswith("hb:"):
            continue
        if spans and spans[-1][1] == y - 1 and spans[-1][2] == owner:
            spans[-1][1] = y
        else:
            spans.append([y, y, owner])

    for owner, group in MODERN_GROUPS.items():
        for territory in group.split():
            key = "iso:" + territory
            owners[key].append([MODERN["from"], END, "iso:" + owner])
            for y in range(MODERN["from"], END + 1):
                if key not in active[y] or (y, key) in reviewed:
                    raise ValueError(f"Invalid modern dependency {key}")
                reviewed[y, key] = "iso:" + owner
    unknown.extend(f"{key} {MODERN['from']}-{END} {note}" for key, note in UNASSIGNED.items())

    states, controllers = {}, {}
    versions = set()
    for y, entities in active.items():
        for key, p in entities.items():
            if y <= CLIOPATRIA["to"] or p.get("status") == "dependency":
                versions.add(p["id"])
                if (y, key) not in reviewed:
                    raise ValueError(f"Missing ownership review {key} in {y}")
            owner = reviewed.get((y, key), None if key in UNASSIGNED else key)
            if owner and (owner not in entities or reviewed.get((y, owner), owner) != owner or owner in UNASSIGNED):
                raise ValueError(f"Invalid sovereign {owner} for {key} in {y}")
            controllers[y, key] = owner
            if key == owner:
                states[key] = p.get("names", [[y, p["name"]]])[-1][1]
    if report:
        print(f"{len(versions)} Cliopatria and dependency versions reviewed. Unknown:")
        print("\n".join(unknown))
    return {k: sorted(v) for k, v in sorted(owners.items())}, controllers, states


# Fixed major powers. Germany's separate GW codes retain a common color.
MAJOR = {
    "200": "#e76c86", "220": "#548ee8", "230": "#f0c448", "235": "#31ada4",
    "210": "#f28a3c", "211": "#ab81dc", "325": "#98c555", "255": "#65cadf",
    "260": "#65cadf", "740": "#df96d6", "2": "#7570c8", "365": "#b24d37",
    "640": "#478964", "710": "#c99a51",
}
PALETTE = (
    "#658bce", "#be6d65", "#cda75d", "#86ad77", "#a478c2", "#59b0ab",
    "#bd7398", "#7d75ae", "#6e9cae", "#d19269", "#95afce", "#a6aa62",
    "#ca9bb6", "#64b786", "#b88860", "#52857b", "#7d93bd", "#8a6991",
)


def colors(features, controllers, states):
    from shapely import STRtree, prepare
    from shapely.geometry import shape

    # A pair is adjacent if its polygons touch in at least one shared year.
    # Include overseas territories and retain the assignment across years.
    later = {code(k): set() for k in states if not k.startswith("hb:")}
    nineteenth = {code(k): set() for (y, k), owner in controllers.items()
                  if k == owner and CLIOPATRIA["from"] <= y <= CLIOPATRIA["to"]}
    earlier = {code(k): set() for k in states if k.startswith("hb:")}
    tree = STRtree([shape(g) for _, _, _, g in features])
    for i, (a, start, end, _) in enumerate(features):
        if end < CLIOPATRIA["from"]:
            neighbors = earlier
        elif end <= CLIOPATRIA["to"]:
            neighbors = nineteenth
        else:
            neighbors = later
        # Most historical versions overlap spatially but never coexist.
        geom = tree.geometries[i]
        prepare(geom)
        for j in tree.query(geom):
            if j >= i:
                continue
            b, first, last, _ = features[j]
            if first > end or last < start or not geom.intersects(tree.geometries[j]):
                continue
            for y in range(max(first, start), min(last, end) + 1):
                x, z = controllers[y, a], controllers[y, b]
                if x and z and x != z:
                    neighbors[code(x)].add(code(z))
                    neighbors[code(z)].add(code(x))

    # Preserve the published GW/ISO colors, then color the earlier states
    # around their already assigned neighbors, including linked continuations.
    result = dict(MAJOR)
    used = Counter()
    for neighbors in (later, nineteenth, earlier):
        assign_colors(neighbors, result, used)
    return result


def assign_colors(neighbors, result, used):
    rgb = {c: bytes.fromhex(c[1:]) for c in (*PALETTE, *MAJOR.values())}
    for k in sorted(neighbors, key=lambda key: (-len(neighbors[key]), key)):
        if k in result:
            continue
        nearby = [rgb[result[n]] for n in neighbors[k] if n in result]

        def score(c):
            distances = [sum((x - y) ** 2 for x, y in zip(rgb[c], other)) for other in nearby]
            return min(distances, default=0), -used[c]

        result[k] = max(PALETTE, key=score)
        used[result[k]] += 1


def resize_thumbnails():
    """Commons rounds 64px requests up to 120px. Area-average in premultiplied RGBA."""
    import numpy as np
    import png

    def weights(src, dst):
        edges = np.linspace(0, src, dst + 1)[:, None]
        starts = np.arange(src)
        ends = np.minimum(edges[1:], starts + 1)
        return np.maximum(0, ends - np.maximum(edges[:-1], starts)) * dst / src

    for name in json.load(sys.stdin):
        path = FLAGS / name
        width, height, pixels, _ = png.Reader(bytes=path.read_bytes()).asRGBA8()
        rgba = np.array(list(pixels), dtype=float).reshape(height, width, 4)
        rgba[:, :, :3] *= rgba[:, :, 3:]
        h = round(64 * height / width)
        reduced = np.einsum("ij,jkc,lk->ilc", weights(height, h), rgba, weights(width, 64), optimize=True)
        reduced[:, :, :3] /= np.maximum(1e-9, reduced[:, :, 3:])
        out = BytesIO()
        png.Writer(64, h, alpha=True, greyscale=False).write(out, reduced.round().astype("uint8").reshape(h, -1))
        path.write_bytes(out.getvalue())


def flag_stem(row):
    k = row["code"]
    if k.startswith("hb:"):
        return f"hb-{k[3:]}-{row['from']}"
    prefix = "gw" if k.isdigit() else "iso"
    return f"{prefix}{k}-{row['from']}"


def flag_files(rows):
    FLAGS.mkdir(parents=True, exist_ok=True)
    # Keep the existing Commons review batches cached when adding earlier flags.
    files = metadata(r["file"] for r in rows if not r["code"].startswith("hb:"))
    files.update(metadata({r["file"] for r in rows if int(r["from"]) >= CLIOPATRIA["from"]} - files.keys()))
    files.update(metadata({r["file"] for r in rows} - files.keys()))
    paths, skipped, thumbnails = {}, Counter(), []
    credits = [
        "# Sovereign flags", "",
        "Wikimedia Commons contributors. SVG originals and PNG thumbnails resized to 64 pixels wide.",
        "Dates and file selection come from Wikidata (CC0) and the pipeline review table.", "",
        "| Local file | Commons source | Author | License |", "|---|---|---|---|",
    ]
    for r in rows:
        name = r["file"]
        if name in paths:
            continue
        info = files[name]
        license = field(info, "LicenseShortName") or "missing license"
        if not allowed(info):
            skipped[license] += 1
            print(f"Skip {name} ({license})")
            paths[name] = None
            continue
        ext, content = image(info)
        filename = f"{flag_stem(r)}.{ext}"
        paths[name] = "flags/" + filename
        (FLAGS / filename).write_bytes(content)
        if ext == "png":
            thumbnails.append(filename)
        artist = unescape(re.sub("<[^>]+>", "", field(info, "Artist")))
        author = escape(" ".join(artist.split())).replace("|", "&#124;") or "Unspecified"
        link = field(info, "LicenseUrl")
        if link:
            license = f"[{license}]({link})"
        source = f"[{name}](<{info['descriptionurl']}>)"
        credits.append(f"| {filename} | {source} | {author} | {license} |")
    if thumbnails:
        # Keep the pure Python PNG codec local to this optional build step.
        subprocess.run(["uv", "run", "--with", "pypng==0.20220715.0",
                        "python", "-m", "chronoglobe_pipeline.sovereignty"],
                       input=json.dumps(thumbnails).encode(), check=True, cwd=ROOT / "pipeline")
    (FLAGS / "ATTRIBUTION.md").write_text("\n".join(credits) + "\n", encoding="utf-8")
    print(f"Flags: {len(files) - skipped.total()} files ({len(thumbnails)} PNG), skipped {dict(skipped)}")
    return paths


def flag_history(rows, paths, controllers, states):
    by_year = {}
    for r in rows:
        first, last = int(r["from"]), int(r["to"])
        k = r["code"]
        if not START <= first <= last <= END or not re.fullmatch(r"Q\d+", r["qid"]):
            raise ValueError(f"Invalid flag period {r}")
        for y in range(first, last + 1):
            if y <= CLIOPATRIA["to"]:
                entity = k
            elif y < MODERN["from"]:
                entity = "gw:" + k
            else:
                entity = "iso:" + (ISO_BY_GW[int(k)] if k.isdigit() else k)
            if entity in DOMINIONS and controllers.get((y, entity)) != entity:
                continue  # Flag rows also cover dominion years, shown under the owner's flag.
            if controllers.get((y, entity)) != entity or (y, entity) in by_year:
                raise ValueError(f"Overlapping or inactive flag {r} in {y}")
            by_year[y, entity] = paths[r["file"]]

    history = {key: [] for key in states}
    # End the flag even if the polity itself disappears for the gap.
    for (year, key), path in sorted(by_year.items()):
        if not path:
            continue
        periods = history[key]
        if by_year.get((year - 1, key)) != path:
            periods.append([year, path])
        if year < END and not by_year.get((year + 1, key)):
            periods.append([year + 1, None])
    return history


def report_areas(active, controllers):
    for year in (START, 1100, 1300, 1500, 1650, 1750, 1800, 1850, CLIOPATRIA["to"],
                 CSHAPES["from"], 1899, 1900, 1920, 1938, 1950, 1960, 1970):
        area = Counter()
        foreign = 0
        for key, p in active[year].items():
            owner = controllers[year, key]
            area[owner] += p["areaKm2"]
            if owner and owner != key:
                foreign += p["areaKm2"]
        total = area.total()
        print(f"{year} mapped {total:,} km², foreign {foreign/total:.3%}, unknown {area[None]/total:.3%}")
        if year <= CSHAPES["from"] or year in (1899, 1920, 1960):
            for k, size in [(k, v) for k, v in area.most_common() if k][:8]:
                p = active[year][k]
                name = next((n for y, n in reversed(p.get("names", [])) if y <= year), p["name"])
                print(f"  {name} {size:,} km² ({size/total:.3%})")


def validate_sovereignty(data):
    active, features = borders()
    owners, controllers, states = ownership(active)
    if (data["startYear"], data["endYear"]) != (START, END) or data["owners"] != owners:
        raise ValueError("Sovereignty dates or owners disagree with the review")
    if data["states"].keys() != states.keys():
        raise ValueError("Missing or unexpected sovereign states")
    palette = colors(features, controllers, states)
    credits = (FLAGS / "ATTRIBUTION.md").read_text(encoding="utf-8")
    rows = table("flags")
    paths = {}
    for r in rows:
        name = r["file"]
        if name in paths:
            continue
        paths[name] = None
        for ext in ("svg", "png"):
            file = FLAGS / f"{flag_stem(r)}.{ext}"
            if not file.is_file():
                continue
            if paths[name] or f"| {file.name} | [{name}]" not in credits:
                raise ValueError(f"Duplicate or unattributed flag {file.name}")
            if ext == "png" and int.from_bytes(file.read_bytes()[16:20]) != 64:
                raise ValueError(f"Expected 64px thumbnail {file.name}")
            if ext == "svg" and file.stat().st_size >= 20_000:
                raise ValueError(f"Oversized SVG {file.name}")
            paths[name] = "flags/" + file.name
    flags = flag_history(rows, paths, controllers, states)
    for k, state in data["states"].items():
        if state["name"] != states[k] or state["color"] != palette[code(k)]:
            raise ValueError(f"Invalid sovereign {k}")
        if state["flags"] != flags[k]:
            raise ValueError(f"Missing flag or incorrect flag history for {k}")
    assets = {path for path in paths.values() if path}
    if assets != {"flags/" + p.name for p in FLAGS.iterdir() if p.suffix in (".svg", ".png")}:
        raise ValueError("Unreferenced flag files. Review obsolete assets before publishing.")
    size = sum((OUTPUT / path).stat().st_size for path in assets)
    if not assets or size >= 3_000_000:
        raise ValueError(f"Unexpected flag size {size}")
    print(f"Validated sovereignty: {len(states)} state keys, {len(assets)} flags ({size:,} bytes)")


def land_km2() -> int:
    # Modern Natural Earth countries (no Antarctica) give a fixed denominator, so
    # land the historical sources leave unmapped counts as unknown.
    modern = json.loads((OUTPUT / "borders" / MODERN["file"]).read_bytes())
    return round(sum(f["properties"]["areaKm2"] for f in modern["features"]))


def build():
    active, features = borders()
    owners, controllers, states = ownership(active, report=True)
    report_areas(active, controllers)
    palette = colors(features, controllers, states)
    rows = table("flags")
    flags = flag_history(rows, flag_files(rows), controllers, states)
    data = {
        "startYear": START, "endYear": END,
        # Dependency review before 1800 is too sparse to support a foreign-control share.
        "foreignFrom": 1800,
        "landKm2": land_km2(),
        "states": {k: {"name": states[k], "color": palette[code(k)], "flags": flags[k]} for k in sorted(states)},
        "owners": owners,
    }
    validate_sovereignty(data)
    write_json(OUTPUT / "sovereignty.json", data)


if __name__ == "__main__":
    resize_thumbnails()
