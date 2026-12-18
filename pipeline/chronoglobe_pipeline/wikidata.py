"""Wikidata wars and state participants before UCDP coverage."""

import csv
import json
import re
from collections import defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from graphlib import TopologicalSorter
from hashlib import sha256
from itertools import batched, chain
from pathlib import Path
from time import sleep
from typing import NamedTuple
from urllib.error import HTTPError
from urllib.parse import urlencode, unquote

from .borders import CLIOPATRIA, CSHAPES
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

# Verify the English sitelink for reviewed items missed by the class/date
# query. Some only have P585, or no machine-readable interval at all.
SUPPLEMENT = """
SELECT DISTINCT ?war ?article ?start ?end WHERE {
  VALUES ?war { WARS }
  ?article schema:about ?war ; schema:isPartOf <https://en.wikipedia.org/> .
  OPTIONAL { ?war wdt:P580 ?start }
  OPTIONAL { ?war wdt:P582 ?end }
}
"""


# Start from the selected wars, including their folded components. Follow
# P361 backwards so WDQS need not scan all dated events on Wikidata.
EVENTS = """
SELECT DISTINCT ?war ?event ?actor ?kind (YEAR(?time) AS ?year) WHERE {
  hint:Query hint:optimizer "None" .
  VALUES ?war { WARS }
  ?event wdt:P361+ ?war . hint:Prior hint:gearing "reverse" .
  FILTER(?event != ?war)
  ?event wdt:P710 ?actor .
  VALUES (?prop ?value ?kind) {
    (p:P585 psv:P585 "point") (p:P580 psv:P580 "start") (p:P582 psv:P582 "end")
  }
  ?event ?prop ?statement .
  ?statement a wikibase:BestRank ; ?value ?date .
  ?date wikibase:timePrecision ?precision ; wikibase:timeValue ?time .
  FILTER(?precision >= 9)
}
"""

SIGNALS = """
SELECT DISTINCT ?war ?actor ?joined ?left ?precision ?circumstance WHERE {
  VALUES ?war { WARS }
  ?war (p:P580|p:P582|p:P710) ?statement .
  ?statement wikibase:rank ?rank .
  FILTER(?rank != wikibase:DeprecatedRank)
  OPTIONAL { ?statement pq:P1480 ?circumstance }
  OPTIONAL {
    ?statement a wikibase:BestRank ; (psv:P580|psv:P582)/wikibase:timePrecision ?precision .
  }
  OPTIONAL {
    ?statement ps:P710 ?actor .
    OPTIONAL { ?statement pq:P580 ?joined }
    OPTIONAL { ?statement pq:P582 ?left }
  }
  FILTER(BOUND(?actor) || BOUND(?precision))
}
"""

# P1480 also has non-uncertainty values (e.g. calendar conventions).
UNCERTAIN = {
    "Q5727902", "Q21818619", "Q60070514", "Q27058", "Q21097017",  # circa, near, approximations
    "Q18912752", "Q104378399", "Q28831311",  # disputed, dubious, unconfirmed
    "Q30230067", "Q56644435", "Q18122778",  # possibly, probably, presumably
    "Q32188232", "Q18603603", "Q59783740",  # allegedly, hypothetically, according to some sources
    "Q13649246", "Q86454040", "Q124058039",  # uncertainty, uncertain existence or identification
    "Q106160493", "Q37113960", "Q70650920",  # undetermined, estimate, dubious role
}

# Reviewed iwdNum matches in wikidata-review.md. Exclude the Roman Republic
# (6), composite sides such as "Allies" and names with no unambiguous state.
MIN_WARS = {
    1: "Q5887690", 2: "Q287942", 3: "Q6683", 4: "Q920894", 5: "Q685683",
    7: "Q3042457", 8: "Q254106", 9: "Q617772", 10: "Q540978", 11: "Q1540737",
    12: "Q140467876", 13: "Q228284", 14: "Q952881", 15: "Q3118971", 16: "Q154981",
    17: "Q58947", 18: "Q742813", 19: "Q153650", 20: "Q46083", 21: "Q124255535",
    22: "Q174205", 23: "Q152004", 24: "Q616939", 25: "Q706183", 26: "Q5918797",
    27: "Q178687", 28: "Q657055", 29: "Q12583",
}
MIN_STATES = {
    "France": "Q142", "Spain": "Q29", "Russia": "Q34266", "Turkey": "Q12560",
    "Mexico": "Q96", "United States": "Q30", "Sardinia": "Q165154", "Austria": "Q131964",
    "Denmark": "Q35", "Prussia": "Q38872", "Argentina": "Q832554", "Brazil": "Q217230",
    "Iran": "Q189326", "United Kingdom": "Q145", "Morocco": "Q12183875",
    "Papal States": "Q170174", "Two Sicilies": "Q180393", "Ecuador": "Q736",
    "Colombia": "Q739", "Paraguay": "Q733", "Honduras": "Q783", "El Salvador": "Q792",
    "Chile": "Q298", "Egypt": "Q127861", "China": "Q8733", "Guatemala": "Q774",
    "Japan": "Q188712", "Greece": "Q209065",
}


def query(sparql: str) -> list[dict[str, str]]:
    key = sha256(sparql.encode()).hexdigest()[:16]
    url = "https://query.wikidata.org/sparql?" + urlencode({"format": "json", "query": sparql})
    # WDQS throttles clients by query time, including other users of the same IP.
    for attempt in range(3):
        try:
            path = download(url, f"wikidata-{key}.json")
            break
        except (HTTPError, TimeoutError) as error:
            if attempt == 2 or isinstance(error, HTTPError) and error.code not in (429, 502, 503, 504):
                raise
            retry = error.headers.get("Retry-After", "") if isinstance(error, HTTPError) else ""
            sleep(int(retry) if retry.isdigit() else 15 * (attempt + 1))
    rows = json.loads(path.read_bytes())["results"]["bindings"]
    return [{k: v["value"].removeprefix("http://www.wikidata.org/entity/")
             for k, v in row.items()} for row in rows]


def batched_query(sparql: str, ids: set[str], size: int = 55) -> list[dict[str, str]]:
    rows = []
    for batch in batched(sorted(ids), size):
        values = " ".join(f"wd:{qid}" for qid in batch)
        rows.extend(query(sparql.replace("WARS", values)))
    return rows


def table(name: str) -> list[dict[str, str]]:
    with Path(__file__).with_name(f"wikidata_{name}.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


type States = dict[str, dict[int, str]]


def state_codes() -> States:
    """Resolve each QID independently in each year, leaving gaps unmapped."""
    states: States = {}
    for row in table("states"):
        actor, code = row["qid"], row["code"]
        first, last = int(row["from"]), int(row["to"])
        if not START <= first <= last < UCDP_START or not code:
            raise ValueError(f"Invalid Wikidata state interval: {row}")
        years = states.setdefault(actor, {})
        for year in range(first, last + 1):
            if year in years:
                raise ValueError(f"Overlapping Wikidata state intervals for {actor} in {year}")
            years[year] = code
    return states


class Claim(NamedTuple):
    """Original war and P710 statement, retained through alliance expansion and folds."""

    war: str
    actor: str
    joined: str
    left: str
    curated: int = 0

    @classmethod
    def from_row(cls, row: dict[str, str]) -> "Claim":
        return cls(row["war"], row["actor"], row.get("joined", ""), row.get("left", ""))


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
    actors: dict[str, dict[int, set[Claim]]] = field(
        default_factory=lambda: defaultdict(lambda: defaultdict(set)))

    def years(self) -> set[int]:
        return set(range(self.start, self.end + 1))


def candidates() -> tuple[dict[str, Candidate], dict[str, str]]:
    wars = {}
    labels = {}
    groups = defaultdict(list)
    for row in query(GROUPS):
        groups[row["group"]].append(row)

    def add(war: Candidate, row: dict, years: set[int], seen: set[str], claim: Claim) -> None:
        actor = row["actor"]
        labels[actor] = row["actorLabel"]
        if "joined" in row:
            years = {y for y in years if y >= int(row["joined"][:4])}
        if "left" in row:
            years = {y for y in years if y <= int(row["left"][:4])}
        for year in years:
            war.actors[actor][year].add(claim)
        # Only explicitly named P527/P710 members of the reviewed alliances.
        if actor not in seen:
            for member in groups.get(actor, []):
                add(war, member, years, seen | {actor}, claim)

    # Keep the original batches stable. Items crossing either boundary share
    # one candidate and one set of participant years across query windows.
    boundary = CLIOPATRIA["from"]
    later = CANDIDATES.replace("PERIOD", f"YEAR(?start) <= {UCDP_START - 1} && YEAR(?end) >= 1900")
    earlier = CANDIDATES.replace("PERIOD", f"YEAR(?start) < 1900 && YEAR(?end) >= {boundary}")
    batches: list[tuple[str, str | None]] = [(later.replace("CLASSES", c), None) for c in CLASSES]
    batches.extend((earlier.replace("CLASSES", c), None) for c in (*CLASSES, EXTRA))
    # Fetch early participants in two requests instead of many small batches.
    period = f"YEAR(?start) < {boundary} && YEAR(?end) >= {START}"
    for classes in CLASSES:
        match = f"""hint:Query hint:optimizer "None" .
  {classes}
  ?war wdt:P31 ?class ; wdt:P580 ?start ; wdt:P582 ?end .
  FILTER({period})
  ?article schema:about ?war ; schema:isPartOf <https://en.wikipedia.org/> ."""
        batches.append((CANDIDATES.replace("PERIOD", period).replace("CLASSES", classes),
                        PARTICIPANTS.replace("VALUES ?war { WARS }", match)))
    for sparql, participants in batches:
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
                # Incorrect or incomplete labels identified during review.
                if war.name == qid or qid in {"Q15542964", "Q122678244", "Q7573336", "Q3427966"}:
                    war.name = unquote(war.article.split("/wiki/")[-1]).replace("_", " ")
        for row in query(participants) if participants else batched_query(PARTICIPANTS, english):
            if row["war"] not in english:
                continue
            war = wars[row["war"]]
            add(war, row, war.years(), set(), Claim.from_row(row))
    # Fetch P710 for these items too. The checklist provides the reviewed
    # article dates when the standard query cannot construct a candidate.
    extra = {row["qid"]: row for row in table("checklist")
             if row["qid"] not in wars and row["result"] == "fixed"}
    if not all(re.fullmatch(r"Q[1-9]\d*", qid) for qid in extra):
        raise ValueError("Invalid supplemental war QID")
    for row in batched_query(SUPPLEMENT, set(extra)):
        qid = row["war"]
        review = extra[qid]
        start, end = int(review["from"]), int(review["to"])
        article = unquote(row["article"].split("/wiki/")[-1]).replace("_", " ")
        if article != review["war"] or not START <= start <= end < boundary:
            raise ValueError(f"Check supplemental Wikidata war {qid}: {article}")
        for prop, year in (("start", start), ("end", end)):
            if prop in row and int(row[prop][:4]) != year:
                print(f"Review {qid} {prop}: Wikidata {row[prop][:4]}, article {year}")
        wars[qid] = Candidate(qid, article, start, end, article=row["article"])
    if missing := extra.keys() - wars.keys():
        raise ValueError(f"Unknown supplemental Wikidata wars: {sorted(missing)}")
    for row in batched_query(PARTICIPANTS, set(extra)):
        war = wars[row["war"]]
        add(war, row, war.years(), set(), Claim.from_row(row))
    return wars, labels


def apply_curated(wars: dict[str, Candidate], states: States) -> set[str]:
    """Use reviewed intervals before selection and folding, without promoting them to grade 3."""
    reviewed: set[tuple[str, str]] = set()
    overrides = {(r["war"], r["qid"]) for r in table("participation")}
    for row in table("curated"):
        qid, actor = row["war"], row["qid"]
        start, end = int(row["from"]), int(row["to"])
        grade = int(row["grade"])
        if (qid not in wars or actor not in states or (qid, actor) in overrides
                or grade not in (1, 2) or not row["note"].strip()
                or not re.fullmatch(r"https://en\.wikipedia\.org/wiki/\S+", row["source"])):
            raise ValueError(f"Invalid curated participation: {row}")
        war = wars[qid]
        if not war.start <= start <= end <= war.end or end >= CLIOPATRIA["from"]:
            raise ValueError(f"Invalid curated dates: {row}")
        # A reviewed span may narrow an unqualified P710 (e.g. a truce).
        if (qid, actor) not in reviewed:
            war.actors.pop(actor, None)
            reviewed.add((qid, actor))
        for year in range(start, end + 1):
            if year in war.actors[actor]:
                raise ValueError(f"Overlapping curated dates: {row}")
            if year not in states[actor]:
                raise ValueError(f"Unmapped curated participant in {year}: {row}")
            war.actors[actor][year].add(Claim(qid, actor, "", "", grade))
    return {qid for qid, _ in reviewed}


def select(wars: dict[str, Candidate], states: States) -> tuple[dict[str, str], dict[str, str], dict[str, str]]:
    review = {row["qid"]: row for row in table("wars")}
    kinds, excluded, fold = {}, {}, {}
    for qid, war in wars.items():
        decision = review.get(qid, {}).get("decision", "")
        # A changing key cannot turn one participant into two. Conversely,
        # several QIDs can describe the same state or a combined polygon.
        mapped = defaultdict(set)
        for actor, years in war.actors.items():
            codes = states.get(actor, {})
            for year in years.keys() & codes.keys():
                mapped[year].add(codes[year])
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
        elif war.deaths >= 1000 or any(len(codes) >= 2 for codes in mapped.values()):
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
        if not war.article or qid in review or "Q104212151" in war.classes:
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
            for year in years.keys() & overlap:
                target.actors[actor][year].update(years[year])
        if qid in kinds and war.start < target.start and war.end >= target.start:
            war.end = target.start - 1
            print(f"Fold {qid} {war.name} into {parent} from {target.start}")
        else:
            kinds.pop(qid, None)
            excluded[qid] = f"part of {target.name} ({parent})"
    return kinds, excluded, fold


def entity_for(code: str, year: int, hb_by_gw: dict[str, str]) -> str | None:
    if year < CSHAPES["from"]:
        return code if code.startswith("hb:") else hb_by_gw.get(code)
    return "gw:" + code


def event_years(rows: Iterable[dict[str, str]]) -> Iterator[tuple[str, str, int]]:
    # Pair endpoints only within the same event. A lone start or end cannot
    # establish an interval, and separate point dates do not fill a gap.
    dates = defaultdict(lambda: defaultdict(set))
    for row in rows:
        key = row["war"], row["event"], row["actor"]
        dates[key][row["kind"]].add(int(row["year"]))
    for (war, _, actor), times in dates.items():
        years = times["point"]
        for start in times["start"]:
            for end in times["end"]:
                years.update(range(max(START, start), min(UCDP_START - 1, end) + 1))
        for year in years:
            yield war, actor, year


def min_years() -> Iterator[tuple[str, str, int]]:
    path = download("https://dataverse.harvard.edu/api/access/datafile/4435240", "min-battles-v1.tsv")
    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file, delimiter="\t"):
            war = MIN_WARS.get(int(row["iwdNum"]))
            if not war:
                continue
            for side in ("attacker", "defender"):
                actor = MIN_STATES.get(row[side])
                if actor:
                    for year in range(int(row["startYear"]), int(row["endYear"]) + 1):
                        yield war, actor, year


@dataclass
class Evidence:
    uncertain_dates: set[str] = field(default_factory=set)
    uncertain_claims: set[Claim] = field(default_factory=set)
    documented: set[tuple[str, str, int]] = field(default_factory=set)

    def grade(self, claim: Claim, target: str, entity: str, year: int, fold: dict[str, str]) -> int:
        # A component retains its own date and statement flags. Dated evidence
        # can corroborate the participation anywhere along its fold path.
        if claim.curated == 1:
            return 1
        war = claim.war
        while True:
            if (war, entity, year) in self.documented:
                return 3
            if war == target:
                break
            war = fold[war]
        return 1 if claim.war in self.uncertain_dates or claim in self.uncertain_claims else 2


def evidence(ids: set[str], wars: dict[str, Candidate], states: States, hb_by_gw: dict[str, str]) -> Evidence:
    # Keep existing query caches reusable. New parents can each have many
    # dated descendants, so request these in smaller groups.
    additions = {r["qid"] for r in table("checklist") if r["result"] in {"fixed", "folded"}}
    if missing := additions - ids:
        raise ValueError(f"Missing reviewed Wikidata wars or components: {sorted(missing)}")
    ids = ids - additions
    early = {qid for qid in ids if wars[qid].end < CLIOPATRIA["from"]}

    def rows(sparql: str) -> Iterator[dict[str, str]]:
        yield from batched_query(sparql, ids - early)
        yield from batched_query(sparql, early)
        yield from batched_query(sparql, additions, 16 if sparql == EVENTS else 55)

    result = Evidence()
    for row in rows(SIGNALS):
        if int(row.get("precision", 9)) < 9 or row.get("circumstance") in UNCERTAIN:
            if "actor" in row:
                result.uncertain_claims.add(Claim.from_row(row))
            else:
                result.uncertain_dates.add(row["war"])

    for war, actor, year in chain(event_years(rows(EVENTS)), min_years()):
        code = states.get(actor, {}).get(year)
        if code:
            entity = entity_for(code, year, hb_by_gw)
            if entity:
                result.documented.add((war, entity, year))
    return result


def wikidata_conflicts(active: dict[int, dict[str, str]], gw_by_hb: dict[str, int]) -> list[Conflict]:
    hb_by_gw = {str(gw): hb for hb, gw in gw_by_hb.items()}
    wars, labels = candidates()
    states = state_codes()
    curated = apply_curated(wars, states)
    kinds, excluded, fold = select(wars, states)
    if missing := curated - kinds.keys() - fold.keys():
        raise ValueError(f"Unselected curated wars: {sorted(missing)}")
    signals = evidence(kinds.keys() | fold.keys(), wars, states, hb_by_gw)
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
        actors = {actor: set(years) for actor, years in war.actors.items()}
        for actor, years in overrides[qid].items():
            for year in sorted((actors.get(actor, set()) & war.years()) - years):
                print(f"Drop {year} {qid} {actor} {labels[actor]} ({reasons[qid, actor]})")
            actors[actor] = years
        for actor in sorted(actors):
            codes = states.get(actor)
            for year in sorted(actors[actor] & war.years()):
                if not codes:
                    reason = "no reviewed state mapping"
                elif year not in codes:
                    reason = "outside state dates"
                else:
                    code = codes[year]
                    entity = entity_for(code, year, hb_by_gw)
                    if entity in active[year]:
                        conflict.years[year][entity] = 2
                        grade = 3 if actor in overrides[qid] else max(
                            signals.grade(claim, qid, entity, year, fold)
                            for claim in war.actors[actor][year])
                        key = year, entity
                        conflict.grades[key] = max(grade, conflict.grades.get(key, 0))
                        continue
                    reason = (f"no active polygon for {entity}" if entity else
                              f"no Cliopatria continuation for GW {code}")
                label = labels.get(actor, actor)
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
