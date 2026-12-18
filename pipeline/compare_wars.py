"""Compare a pre-review conflicts.json with the current build, resolving renumbered indices."""

import json
import sys
from collections import Counter
from pathlib import Path

from chronoglobe_pipeline import wikidata as wd
from chronoglobe_pipeline.borders import CLIOPATRIA
from chronoglobe_pipeline.files import OUTPUT


def later(data: dict) -> Counter:
    return Counter(
        (year, entity, tuple(sorted(data["conflicts"][index].items())), tuple(values))
        for year, entities in data["years"].items() if int(year) >= CLIOPATRIA["from"]
        for entity, entries in entities.items() for index, *values in entries
    )


def early(data: dict, parents: dict) -> dict:
    result = {}
    for date, entities in data["years"].items():
        year = int(date)
        if year >= CLIOPATRIA["from"]:
            continue
        for entity, entries in entities.items():
            for index, _, *grade in entries:
                name = data["conflicts"][index]["name"]
                key = year, entity, parents.get((name, year), name)
                result[key] = max(result.get(key, 0), grade[0] if grade else 3)
    return result


def compare(before: dict, after: dict) -> None:
    a, b = later(before), later(after)
    if a != b or any(before[k] != after[k] for k in ("startYear", "endYear", "gwByHb", "gwByIso3")):
        raise ValueError(f"Later coverage changed: {(a - b).total()} removed, {(b - a).total()} added")
    print(f"{a.total()} later records and both continuity maps match")

    wars, _ = wd.candidates()
    states = wd.state_codes()
    wd.apply_curated(wars, states)
    _, _, folds = wd.select(wars, states)
    # Use the active parent only in years it could absorb the earlier record.
    parents = {(wars[child].name, year): wars[parent].name
               for child, parent in folds.items() for year in wars[parent].years()}
    regions = {(wars[r["qid"]].name, year): r["region"]
               for r in wd.table("checklist") if r["result"] == "fixed"
               for year in wars[r["qid"]].years()}
    old, new = early(before, parents), early(after, {})
    added = new.keys() - old.keys()
    print(f"{len(added)} added, {len(old.keys() - new.keys())} removed after folding")
    print("Added grades", Counter(new[key] for key in added))
    print("Current grades", Counter(new.values()))
    print("Changed grades", Counter((old[k], new[k]) for k in old.keys() & new.keys() if old[k] != new[k]))
    print("New polygon-years", len({(y, h) for y, h, _ in new} - {(y, h) for y, h, _ in old}))
    for century in sorted({y // 100 for y, _, _ in added}):
        counts = Counter(regions[name, y] for y, _, name in added if y // 100 == century)
        print(century * 100, counts.total(), counts)


if __name__ == "__main__":
    compare(json.loads(Path(sys.argv[1]).read_bytes()), json.loads((OUTPUT / "conflicts.json").read_bytes()))
