"""Wikidata wars and state participants before UCDP coverage."""

import csv
import json
from collections import defaultdict
from dataclasses import dataclass, field
from graphlib import TopologicalSorter
from hashlib import sha256
from itertools import batched
from pathlib import Path
from time import sleep
from urllib.error import HTTPError
from urllib.parse import urlencode, unquote

from .borders import CSHAPES
from .conflicts import START, UCDP_START, Conflict
from .files import download

# Q198 includes civil, world and colonial wars (Q8465, Q103495, Q2659056).
# Q1361229 is conquest. Run a second query for direct instances of rebellion,
# revolt, armed conflict, invasion and territorial dispute (e.g. Boxer Rebellion).
CANDIDATES = """
SELECT DISTINCT ?war ?warLabel ?class ?start ?end ?article ?deaths ?parent WHERE {
  hint:Query hint:optimizer "None" .
  CLASSES
  ?war wdt:P31 ?class ; wdt:P580 ?start ; wdt:P582 ?end .
  FILTER(PERIOD)
  OPTIONAL { ?war wdt:P1120 ?deaths }
  OPTIONAL { ?war wdt:P361 ?parent }
  OPTIONAL { ?article schema:about ?war ; schema:isPartOf <https://en.wikipedia.org/> }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
"""


CLASSES = (
    "VALUES ?root { wd:Q198 wd:Q1361229 }\n  ?class wdt:P279* ?root .",
    "VALUES ?class { wd:Q124734 wd:Q6107280 wd:Q350604 wd:Q467011 wd:Q1078001 }",
)

# Dated interventions, campaigns and revolutions outside the class hierarchy.
EXTRA = """VALUES ?war {
    wd:Q199955 wd:Q228284 wd:Q689128 wd:Q952881 wd:Q223933 wd:Q133132
    wd:Q385820 wd:Q2935371 wd:Q942561 wd:Q4127978
  }"""

GROUPS = """SELECT DISTINCT ?group ?actor ?actorLabel ?joined ?left WHERE {
  VALUES ?group { wd:Q215669 wd:Q152283 wd:Q329888 wd:Q43056 wd:Q177859 wd:Q239225 wd:Q320404 }
  ?group (p:P527|p:P710) ?statement .
  ?statement (ps:P527|ps:P710) ?actor ; wikibase:rank ?rank .
  FILTER(?rank != wikibase:DeprecatedRank)
  OPTIONAL { ?statement pq:P580 ?joined }
  OPTIONAL { ?statement pq:P582 ?left }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}"""


PARTICIPANTS = """
SELECT DISTINCT ?war ?actor ?actorLabel ?joined ?left WHERE {
  VALUES ?war { WARS }
  ?war p:P710 ?statement .
  ?statement ps:P710 ?actor ; wikibase:rank ?rank .
  FILTER(?rank != wikibase:DeprecatedRank)
  OPTIONAL { ?statement pq:P580 ?joined }
  OPTIONAL { ?statement pq:P582 ?left }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
"""


def query(sparql: str) -> list[dict[str, str]]:
    key = sha256(sparql.encode()).hexdigest()[:16]
    url = "https://query.wikidata.org/sparql?" + urlencode({"format": "json", "query": sparql})
    # WDQS throttles clients by query time, including other users of the same IP.
    for attempt in range(3):
        try:
            path = download(url, f"wikidata-{key}.json")
            break
        except HTTPError as error:
            if attempt == 2 or error.code not in (429, 502, 503, 504):
                raise
            retry = error.headers.get("Retry-After", "")
            sleep(int(retry) if retry.isdigit() else 15 * (attempt + 1))
    rows = json.loads(path.read_bytes())["results"]["bindings"]
    return [{k: v["value"].removeprefix("http://www.wikidata.org/entity/")
             for k, v in row.items()} for row in rows]


def participants(ids: set[str]) -> list[dict[str, str]]:
    rows = []
    for batch in batched(sorted(ids), 55):
        values = " ".join(f"wd:{qid}" for qid in batch)
        rows.extend(query(PARTICIPANTS.replace("WARS", values)))
    return rows


def table(name: str) -> list[dict[str, str]]:
    with Path(__file__).with_name(f"wikidata_{name}.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@dataclass
class Candidate:
    qid: str
    name: str
    start: int
    end: int
    deaths: int = 0
    article: str = ""
    classes: set[str] = field(default_factory=set)
    parents: set[str] = field(default_factory=set)
    actors: dict[str, set[int]] = field(default_factory=lambda: defaultdict(set))

    def years(self) -> set[int]:
        return set(range(self.start, self.end + 1))


def candidates() -> tuple[dict[str, Candidate], dict[str, str]]:
    wars = {}
    labels = {}
    groups = defaultdict(list)
    for row in query(GROUPS):
        groups[row["group"]].append(row)

    def add(war: Candidate, row: dict, years: set[int], seen: set[str]) -> None:
        actor = row["actor"]
        labels[actor] = row["actorLabel"]
        if "joined" in row:
            years = {y for y in years if y >= int(row["joined"][:4])}
        if "left" in row:
            years = {y for y in years if y <= int(row["left"][:4])}
        war.actors[actor].update(years)
        # Only explicitly named P527/P710 members of the reviewed alliances.
        if actor not in seen:
            for member in groups.get(actor, []):
                add(war, member, years, seen | {actor})

    # Keep the original query batches stable. Items crossing 1900 share one
    # candidate and one set of participant years across both windows.
    later = CANDIDATES.replace("PERIOD", f"YEAR(?start) <= {UCDP_START - 1} && YEAR(?end) >= 1900")
    earlier = CANDIDATES.replace("PERIOD", f"YEAR(?start) < 1900 && YEAR(?end) >= {START}")
    batches = [later.replace("CLASSES", c) for c in CLASSES]
    batches.extend(earlier.replace("CLASSES", c) for c in (*CLASSES, EXTRA))
    for sparql in batches:
        english = set()
        for row in query(sparql):
            qid = row["war"]
            start = max(START, int(row["start"][:4]))
            end = min(UCDP_START - 1, int(row["end"][:4]))
            war = wars.setdefault(qid, Candidate(qid, row["warLabel"], start, end))
            war.start, war.end = min(war.start, start), max(war.end, end)
            war.classes.add(row["class"])
            # Some P1120 claims explicitly say the number is unknown.
            if row.get("deaths", "").isdigit():
                war.deaths = max(war.deaths, int(row["deaths"]))
            if "parent" in row:
                war.parents.add(row["parent"])
            if "article" in row:
                english.add(qid)
                war.article = row["article"]
                if war.name == qid:
                    war.name = unquote(war.article.split("/wiki/")[-1]).replace("_", " ")
        for row in participants(english):
            war = wars[row["war"]]
            add(war, row, war.years(), set())
    return wars, labels


def select(wars: dict[str, Candidate], states: dict) -> tuple[dict[str, str], dict[str, str]]:
    review = {row["qid"]: row for row in table("wars")}
    kinds, excluded, fold = {}, {}, {}
    for qid, war in wars.items():
        decision = review.get(qid, {}).get("decision", "")
        codes = {states[a]["code"] for a, years in war.actors.items() if a in states
                 and any(int(states[a]["from"]) <= y <= int(states[a]["to"]) for y in years)}
        if not war.article:
            excluded[qid] = "no English article"
        elif decision == "exclude":
            excluded[qid] = review[qid]["note"]
        elif decision.startswith("Q"):
            fold[qid] = decision
        elif decision:
            kinds[qid] = decision
        elif "Q104212151" in war.classes:
            excluded[qid] = "series of wars"
        elif war.deaths >= 1000 or len(codes) >= 2:
            if war.classes & {"Q8465", "Q124734", "Q6107280", "Q2908804"}:
                kinds[qid] = "civil"
            elif "Q2659056" in war.classes:
                kinds[qid] = "extrastate"
            else:
                kinds[qid] = "interstate"
        else:
            excluded[qid] = "below threshold or missing deaths and fewer than two mapped states"

    # Fold even an otherwise ineligible component when it identifies an extra
    # combatant. Preserve years before the parent began (China/Japan in 1937).
    for qid, war in wars.items():
        # Explicit decisions also distinguish independent wars linked by P361
        # (the Spanish–American War has a wider scope than the Cuban revolt).
        if not war.article or qid in review:
            continue
        for parent in sorted(war.parents & kinds.keys()):
            if war.years() & wars[parent].years():
                fold[qid] = parent
                break
    order = TopologicalSorter()
    for qid, parent in fold.items():
        order.add(parent, qid)
    for qid in order.static_order():
        if qid not in fold:
            continue
        parent = fold[qid]
        if parent not in kinds:
            raise ValueError(f"Missing Wikidata parent {parent} of {qid}")
        war, target = wars[qid], wars[parent]
        overlap = war.years() & target.years()
        if not overlap:
            raise ValueError(f"Disjoint Wikidata parent {parent} of {qid}")
        for actor, years in war.actors.items():
            target.actors[actor].update(years & overlap)
        if qid in kinds and war.start < target.start and war.end >= target.start:
            war.end = target.start - 1
            print(f"Fold {qid} {war.name} into {parent} from {target.start}")
        else:
            kinds.pop(qid, None)
            excluded[qid] = f"part of {target.name} ({parent})"
    return kinds, excluded


def wikidata_conflicts(active: dict[int, dict[str, str]], gw_by_hb: dict[str, int]) -> list[Conflict]:
    hb_by_gw = {str(gw): hb for hb, gw in gw_by_hb.items()}
    wars, labels = candidates()
    states = {r["qid"]: r for r in table("states")}
    kinds, excluded = select(wars, states)
    overrides = defaultdict(dict)
    reasons = {}
    for row in table("participation"):
        qid, actor = row["war"], row["qid"]
        if qid not in kinds or actor not in states or not row["note"]:
            raise ValueError(f"Invalid participation review: {row}")
        years = overrides[qid].setdefault(actor, set())
        reasons[qid, actor] = row["note"]
        if row["from"] or row["to"]:
            span = set(range(int(row["from"]), int(row["to"]) + 1))
            if not span or not span <= wars[qid].years():
                raise ValueError(f"Invalid participation dates: {row}")
            years.update(span)

    result = []
    for qid in sorted(kinds):
        war = wars[qid]
        conflict = Conflict("wikidata", int(qid[1:]), war.name, kinds[qid])
        actors = war.actors
        for actor, years in overrides[qid].items():
            for year in sorted((actors[actor] & war.years()) - years):
                print(f"Drop {year} {qid} {actor} {labels[actor]} ({reasons[qid, actor]})")
            actors[actor] = years
        for actor in sorted(actors):
            state = states.get(actor)
            for year in sorted(actors[actor] & war.years()):
                if not state:
                    reason = "no reviewed state mapping"
                elif not int(state["from"]) <= year <= int(state["to"]):
                    reason = "outside state dates"
                else:
                    code = state["code"]
                    if year < CSHAPES["from"]:
                        entity = code if code.startswith("hb:") else hb_by_gw.get(code)
                    else:
                        entity = "gw:" + code
                    if entity in active[year]:
                        conflict.years[year][entity] = 2
                        continue
                    reason = (f"no active polygon for {entity}" if entity else
                              f"no Cliopatria continuation for GW {code}")
                label = state["label"] if state else labels[actor]
                print(f"Drop {year} {qid} {actor} {label} ({reason})")
        if conflict.years:
            result.append(conflict)
        else:
            excluded[qid] = "no participants with active borders"
    for qid in sorted(excluded, key=lambda q: (-wars[q].deaths, q)):
        war = wars[qid]
        print(f"Exclude {qid} {war.name} ({war.deaths or 'unknown'} deaths): {excluded[qid]}")
    print(f"Wikidata: {len(wars)} candidates, {len(excluded)} excluded, {len(result)} published")
    return result
