"""Offline checks for the pre-1800 participation review."""

import unittest
from unittest.mock import patch

from chronoglobe_pipeline import wikidata as wd


class CuratedParticipation(unittest.TestCase):
    row = {
        "war": "Q1", "qid": "Q2", "from": "1592", "to": "1593", "grade": "2",
        "source": "https://en.wikipedia.org/wiki/Imjin_War", "note": "First expedition",
    }

    def apply(self, *rows, overrides=()):
        war = wd.Candidate("Q1", "Test", 1592, 1598)
        states = {"Q2": {year: "hb:test" for year in war.years()}}
        for year in war.years():
            war.actors["Q2"][year].add(wd.Claim("Q1", "Q2", "", ""))
        tables = {"curated": rows, "participation": overrides}
        with patch.object(wd, "table", side_effect=tables.__getitem__):
            wd.apply_curated({"Q1": war}, states)
        return war.actors["Q2"]

    def test_disjoint_intervals_replace_p710_and_keep_grades(self):
        years = self.apply(self.row, self.row | {"from": "1597", "to": "1598", "grade": "1"})
        self.assertEqual(set(years), {1592, 1593, 1597, 1598})
        evidence = wd.Evidence(documented={("Q3", "hb:test", y) for y in (1593, 1597)})
        grades = [evidence.grade(next(iter(years[y])), "Q3", "hb:test", y, {"Q1": "Q3"})
                  for y in sorted(years)]
        self.assertEqual(grades, [2, 3, 1, 1])

    def test_invalid_review(self):
        for change in ({"war": "Q9"}, {"qid": "Q9"}, {"from": "1591"}, {"to": "1599"},
                       {"to": "1592", "from": "1593"}, {"grade": "3"}, {"source": ""}, {"note": ""}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.apply(self.row | change)
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            self.apply(self.row, self.row | {"from": "1593", "to": "1597"})
        with self.assertRaises(ValueError):
            self.apply(self.row, overrides=[self.row])

    def test_curated_intervals_have_active_polygons(self):
        from chronoglobe_pipeline.conflicts import active_entities

        states = wd.state_codes()
        active = active_entities()
        for row in wd.table("curated"):
            for year in range(int(row["from"]), int(row["to"]) + 1):
                self.assertIn(states[row["qid"]][year], active[year], row)
