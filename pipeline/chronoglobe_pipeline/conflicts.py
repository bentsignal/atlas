"""Join Wikidata (or local-only COW) and UCDP to the borders displayed each year."""

import csv
import os
import json
import re
from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import dataclass, field
from io import TextIOWrapper
from zipfile import ZipFile

from .borders import CLIOPATRIA, CSHAPES, EARLY, MODERN
from .cliopatria import read_review
from .cshapes import GW_URL
from .files import OUTPUT, download, write_json

START, COW_START, UCDP_START, END = EARLY["from"], 1900, 1946, 2024
COW_URL = "https://correlatesofwar.org/wp-content/uploads/"
COW_FILES = {
    "Inter-StateWarData_v4.0.csv": ("interstate", (("ccode", "StateName"),)),
    "Intra-StateWarData_v4.1.csv": ("civil", (("CcodeA", "SideA"), ("CcodeB", "SideB"))),
    "Extra-StateWarData_v4.0.csv": ("extrastate", (("ccode1", "SideA"), ("ccode2", "SideB"))),
}
# COW backdates Yugoslavia to Serbia. July 1, 1918 is still Serbia in CShapes.
# Other observed codes match, including Germany (255, gone by July 1945),
# Russia/USSR (365) and North Yemen (678).
COW_TO_GW = {345: 340}  # through 1918 only
UCDP_FILE = "ucdp-prio-acd-261-csv.zip"
UCDP_URL = "https://ucdp.uu.se/downloads/ucdpprio/" + UCDP_FILE
UCDP_TYPES = {1: "extrastate", 2: "interstate", 3: "civil", 4: "internationalized-civil"}
PARTIES = ("gwno_a", "gwno_a_2nd", "gwno_b", "gwno_b_2nd")

# GW abbreviations are not ISO3 (e.g. AUS is Austria). Checked against the
# 2019 CShapes members and Natural Earth, plus the GW microstate list.
ISO_BY_GW = {
    2: "USA", 20: "CAN", 31: "BHS", 40: "CUB", 41: "HTI", 42: "DOM", 51: "JAM", 52: "TTO",
    53: "BRB", 54: "DMA", 55: "GRD", 56: "LCA", 57: "VCT", 58: "ATG", 60: "KNA", 70: "MEX",
    80: "BLZ", 90: "GTM", 91: "HND", 92: "SLV", 93: "NIC", 94: "CRI", 95: "PAN", 100: "COL",
    101: "VEN", 110: "GUY", 115: "SUR", 130: "ECU", 135: "PER", 140: "BRA", 145: "BOL", 150: "PRY",
    155: "CHL", 160: "ARG", 165: "URY", 200: "GBR", 205: "IRL", 210: "NLD", 211: "BEL", 212: "LUX",
    220: "FRA", 221: "MCO", 223: "LIE", 225: "CHE", 230: "ESP", 232: "AND", 235: "PRT", 260: "DEU",
    290: "POL", 305: "AUT", 310: "HUN", 316: "CZE", 317: "SVK", 325: "ITA", 331: "SMR", 338: "MLT",
    339: "ALB", 340: "SRB", 341: "MNE", 343: "MKD", 344: "HRV", 346: "BIH", 347: "XKX", 349: "SVN",
    350: "GRC", 352: "CYP", 355: "BGR", 359: "MDA", 360: "ROU", 365: "RUS", 366: "EST", 367: "LVA",
    368: "LTU", 369: "UKR", 370: "BLR", 371: "ARM", 372: "GEO", 373: "AZE", 375: "FIN", 380: "SWE",
    385: "NOR", 390: "DNK", 395: "ISL", 402: "CPV", 403: "STP", 404: "GNB", 411: "GNQ", 420: "GMB",
    432: "MLI", 433: "SEN", 434: "BEN", 435: "MRT", 436: "NER", 437: "CIV", 438: "GIN", 439: "BFA",
    450: "LBR", 451: "SLE", 452: "GHA", 461: "TGO", 471: "CMR", 475: "NGA", 481: "GAB", 482: "CAF",
    483: "TCD", 484: "COG", 490: "COD", 500: "UGA", 501: "KEN", 510: "TZA", 516: "BDI", 517: "RWA",
    520: "SOM", 522: "DJI", 530: "ETH", 531: "ERI", 540: "AGO", 541: "MOZ", 551: "ZMB", 552: "ZWE",
    553: "MWI", 560: "ZAF", 565: "NAM", 570: "LSO", 571: "BWA", 572: "SWZ", 580: "MDG", 581: "COM",
    590: "MUS", 591: "SYC", 600: "MAR", 615: "DZA", 616: "TUN", 620: "LBY", 625: "SDN", 626: "SSD",
    630: "IRN", 640: "TUR", 645: "IRQ", 651: "EGY", 652: "SYR", 660: "LBN", 663: "JOR", 666: "ISR",
    670: "SAU", 678: "YEM", 690: "KWT", 692: "BHR", 694: "QAT", 696: "ARE", 698: "OMN", 700: "AFG",
    701: "TKM", 702: "TJK", 703: "KGZ", 704: "UZB", 705: "KAZ", 710: "CHN", 712: "MNG", 713: "TWN",
    731: "PRK", 732: "KOR", 740: "JPN", 750: "IND", 760: "BTN", 770: "PAK", 771: "BGD", 775: "MMR",
    780: "LKA", 781: "MDV", 790: "NPL", 800: "THA", 811: "KHM", 812: "LAO", 816: "VNM", 820: "MYS",
    830: "SGP", 835: "BRN", 840: "PHL", 850: "IDN", 860: "TLS", 900: "AUS", 910: "PNG", 920: "NZL",
    935: "VUT", 940: "SLB", 950: "FJI", 970: "KIR", 971: "NRU", 972: "TON", 973: "TUV", 983: "MHL",
    986: "PLW", 987: "FSM", 990: "WSM",
}


def modern_codes(active: dict[str, str]) -> dict[str, int]:
    result = {}
    for filename in ("iisystem.dat", "microstatessystem.dat"):
        path = download(GW_URL + filename, filename)
        for line in path.read_text(encoding="cp1252").splitlines():
            code, _, name, _, end = line.split("\t")
            if end != "31:12:2017":
                continue
            iso = ISO_BY_GW.get(int(code))
            if not iso or f"iso:{iso}" not in active:
                print(f"No modern border for GW {code} {name}")
                continue
            result[iso] = int(code)
    if len(result) != len(ISO_BY_GW):
        raise ValueError("Modern GW table disagrees with GW lists or Natural Earth")
    print(f"Mapped {len(result)} modern GW states and microstates")
    return dict(sorted(result.items()))


def historical_codes(active: dict[int, dict[str, str]]) -> dict[str, int]:
    links = read_review("cliopatria_gw.csv")
    result = {r["entity"]: int(r["gwcode"]) for r in links}
    if (len(result) != len(links) or len(set(result.values())) != len(links)
            or any(hb not in active[CLIOPATRIA["to"]] or f"gw:{gw}" not in active[CSHAPES["from"]]
                   for hb, gw in result.items())):
        raise ValueError("Invalid Cliopatria to GW continuation")
    return result


def active_entities() -> dict[int, dict[str, str]]:
    borders = OUTPUT / "borders"
    active = {y: {} for y in range(START, END + 1)}
    for snapshot in json.loads((borders / "index.json").read_bytes())["snapshots"]:
        data = json.loads((borders / snapshot["file"]).read_bytes())
        for feature in data["features"]:
            p = feature["properties"]
            first = max(START, snapshot["from"], p.get("from", START))
            last = min(END, snapshot["to"], p.get("to", END))
            for year in range(first, last + 1):
                name = next((n for y, n in reversed(p.get("names", [])) if y <= year), p["name"])
                active[year][p.get("entity", p["id"])] = name
    if not all(active.values()):
        raise ValueError("Missing borders for conflicts. Run borders, cshapes and cliopatria first.")
    return active


@dataclass
class Conflict:
    source: str
    number: int
    name: str
    kind: str
    # Preserve source dates even if a participant has no active July 1 polygon.
    # Wikidata resolves border keys directly. COW and UCDP supply numeric GW codes.
    years: dict[int, dict[int | str, int]] = field(default_factory=lambda: defaultdict(dict))
    grades: dict[tuple[int, str], int] = field(default_factory=dict)

    def metadata(self) -> dict:
        return {"name": self.name, "type": self.kind, "from": min(self.years),
                "to": max(self.years), "source": self.source}


def cow_periods(row: dict) -> Iterator[tuple[int, int]]:
    for period in (1, 2):
        first = int(row[f"StartYear{period}"])
        if first <= 0 or first >= UCDP_START:
            continue
        # Intra-state v4.1 puts the end year in EndDay1 for the 1919
        # Sparticist Rising (682). Neither side has a state code.
        end = row[f"EndYear{period}"]
        if not end and row["WarNum"] == "682":
            end = row["EndDay1"]
        if end and int(end) >= COW_START:
            yield max(first, COW_START), min(int(end), UCDP_START - 1)


def cow_conflicts() -> list[Conflict]:
    wars = {}
    mappings = defaultdict(set)
    for filename, (kind, sides) in COW_FILES.items():
        with download(COW_URL + filename, filename).open(encoding="cp1252", newline="") as file:
            for row in csv.DictReader(file):
                number = int(row["WarNum"])
                for first, last in cow_periods(row):
                    name = " ".join(row["WarName"].split())
                    if number == 636:
                        name = "War of the 1000 Days"  # Alternate title in parentheses.
                    war_type = "internationalized-civil" if row.get("Intnl") == "1" else kind
                    war = wars.setdefault(number, Conflict("cow", number, name, war_type))
                    states = []
                    for column, label in sides:
                        code = int(row[column] or -8)
                        if code > 0:
                            states.append(code)
                        elif row[label] not in ("", "-8", "-9"):
                            print(f"Skip non-state COW {number} {first}-{last}: {row[label]}")
                    for year in range(first, last + 1):
                        participants = war.years[year]
                        for code in states:
                            gw = COW_TO_GW.get(code, code) if year <= 1918 else code
                            mappings[code].add(gw)
                            participants[gw] = 2
    print("COW -> GW: " + ", ".join(
        f"{code}->{gw}" for code in sorted(mappings) for gw in sorted(mappings[code])
    ))
    print("345 -> 340 through 1918 (Serbia), 345 thereafter (Yugoslavia)")
    return list(wars.values())


def ucdp_name(rows: list[dict], kind: int) -> str:
    # One label per conflict ID. Rank opponents by years present across the
    # conflict, keeping commas inside parenthesized actor names intact.
    opponents = Counter()
    for row in rows:
        opponents.update(re.split(r"\s*,\s*(?![^()]*\))", row["side_b"].strip()))
    side_b = ", ".join(actor for actor, _ in opponents.most_common(3))
    if len(opponents) > 3:
        side_b += ", …"
    if kind in (1, 2):
        name = f"{rows[0]['side_a']} – {side_b}".replace("Government of ", "")
    else:
        # Civil conflicts: "<country>: <territory>" for territorial ones, else the opponent
        # present in most years. Long actor lists read as noise in a tooltip.
        location = re.sub(r"\s*\([^)]*\)", "", rows[-1]["location"].split(",")[0]).strip()
        territory = next((r["territory_name"].strip() for r in reversed(rows) if r["territory_name"].strip()), "")
        main = opponents.most_common(1)[0][0]
        name = f"{location}: {territory or main}"
    name = name.replace("United States of America", "United States")
    if name.startswith("South Vietnam – "):
        name = name.replace("Vietnam (North Vietnam)", "North Vietnam")
    if int(rows[-1]["year"]) <= 1991:
        name = name.replace("Russia (Soviet Union)", "Soviet Union")
        name = name.replace("South Yemen – Yemen (North Yemen)", "South Yemen – North Yemen")
    elif int(rows[0]["year"]) > 1991:
        name = name.replace("Russia (Soviet Union)", "Russia").replace("Yemen (North Yemen)", "Yemen")
    if len(name) <= 60:
        return name
    # Prefer whole actor names when the next one would exceed the limit.
    prefix, separator, _ = name[:59].rpartition(", ")
    return prefix + ", …" if separator and "(" not in prefix and len(prefix) <= 57 else name[:59].rstrip() + "…"


def ucdp_conflicts() -> list[Conflict]:
    grouped = defaultdict(list)
    with ZipFile(download(UCDP_URL, UCDP_FILE)) as archive:
        with TextIOWrapper(archive.open("UcdpPrioConflict_v26_1.csv"), encoding="utf-8-sig", newline="") as file:
            for row in csv.DictReader(file):
                if UCDP_START <= int(row["year"]) <= END:
                    grouped[int(row["conflict_id"])].append(row)

    conflicts = []
    for number, rows in grouped.items():
        rows.sort(key=lambda r: int(r["year"]))
        # Civil conflicts can switch between 3 and 4. Mark any with foreign
        # intervention as internationalized, retaining exact annual parties.
        kind = max(int(row["type_of_conflict"]) for row in rows)
        # Name each year from that year's parties, so a decades-long conflict ID (Yemen's
        # government conflict spans royalists in the 1960s and AQAP today) shows the opponent
        # of the selected year. Years sharing a name form one conflict entry.
        wars = {}
        for row in rows:
            name = ucdp_name([row], kind)
            war = wars.setdefault(name, Conflict("ucdp", number, name, UCDP_TYPES[kind]))
            year = int(row["year"])
            intensity = int(row["intensity_level"])
            for key in PARTIES:
                # Secondary parties in internationalized civil conflicts include every troop
                # contributor to UN missions and large coalitions (57 states in Mali, 2022).
                # Contributors to such missions (10+ states on one side) are left out; smaller
                # interventions count as minor involvement. Interstate secondaries (US in
                # Vietnam, the 1991 Gulf War coalition) keep the conflict's intensity.
                secondary = key.endswith("_2nd") and row["type_of_conflict"] == "4"
                if secondary and len([v for v in row[key].split(",") if v.strip()]) >= 10:
                    continue
                level = 1 if secondary else intensity
                for value in row[key].split(","):
                    if value.strip():
                        code = int(value)
                        # UCDP retains 345 for Serbia after the union dissolved.
                        gw = 340 if code == 345 and year >= 2006 else code
                        war.years[year][gw] = max(level, war.years[year].get(gw, 0))
        conflicts.extend(wars.values())
    print("UCDP 345 -> GW 340 from 2006 (Serbia)")
    return conflicts


def report(years: dict, active: dict, wars: list[Conflict]) -> None:
    early = wars[0].source
    wwi, wwii = (106, 139) if early == "cow" else (361, 362)
    for year, number in [(1914, wwi), (1917, wwi), (1943, wwii), (1950, 235),
                         (1968, 293), (1991, 371), (2003, 420), (2022, 13243)]:
        source = early if year < UCDP_START else "ucdp"
        index = next(i for i, war in enumerate(wars) if war.source == source and war.number == number)
        at_war = {k: pairs for k, pairs in years[str(year)].items() if pairs[0][1] == 2}
        names = sorted(active[year][k] for k, entries in at_war.items()
                       if any(entry[:2] == [index, 2] for entry in entries))
        print(f"{year}: {len(at_war)} at war, {len(names)} in {wars[index].name}: {', '.join(names)}")
    for first in range(min(map(int, years)), END + 1, 10):
        last = min(first + 9, END)
        entities = {k for y in range(first, last + 1) for k in years[str(y)]}
        print(f"{first}-{last}: {len(entities)} distinct entities at level 1 or 2")
    if early == "wikidata":
        print("Wikidata participation-years by certainty (1 uncertain, 2 estimate, 3 documented)")
        for first in range(START, UCDP_START, 10):
            last = min(first + 9, UCDP_START - 1)
            counts = Counter(entry[2] if len(entry) == 3 else 3
                             for y in range(first, last + 1)
                             for entries in years[str(y)].values() for entry in entries)
            total = counts.total()
            if total:
                shares = ", ".join(f"{grade}: {counts[grade] / total:.1%}" for grade in (1, 2, 3))
                print(f"{first}-{last} ({total}): {shares}")


def build() -> None:
    from .wikidata import wikidata_conflicts

    # Never mix restricted COW participants into the published Wikidata series.
    include_cow = os.environ.get("CHRONOGLOBE_INCLUDE_COW") == "1"
    active = active_entities()
    mapping = modern_codes(active[MODERN["from"]])
    historical = historical_codes(active)
    start = COW_START if include_cow else START
    wars = (cow_conflicts() if include_cow else wikidata_conflicts(active, historical)) + ucdp_conflicts()
    wars.sort(key=lambda w: (min(w.years), w.name, w.number))
    years = {str(y): defaultdict(list) for y in range(start, END + 1)}
    dropped = 0
    for index, war in enumerate(wars):
        for year, participants in sorted(war.years.items()):
            for code, level in participants.items():
                if isinstance(code, str):
                    entity = code
                else:
                    entity = f"gw:{code}" if year < MODERN["from"] else f"iso:{ISO_BY_GW.get(code)}"
                if entity not in active[year]:
                    print(f"Drop {year} GW {code}: {war.source} {war.number} {war.name} (no active border)")
                    dropped += 1
                    continue
                grade = war.grades.get((year, entity), 3)
                years[str(year)][entity].append([index, level] if grade == 3 else [index, level, grade])
    for year, entities in years.items():
        years[year] = {k: sorted(pairs, key=lambda p: (-p[1], p[0])) for k, pairs in sorted(entities.items())}
    print(f"{len(wars)} conflicts, {dropped} participant records without borders")
    report(years, active, wars)
    write_json(OUTPUT / "conflicts.json", {
        "startYear": start, "endYear": END, "conflicts": [w.metadata() for w in wars],
        "years": years, "gwByIso3": mapping, "gwByHb": historical,
    })
