"""Small synthetic maps for Cliopatria's display-only coastal corrections."""

import unittest

from shapely import Point, box, union_all

from chronoglobe_pipeline.coast import Coast, simplify_map


class CoastTest(unittest.TestCase):
    def test_overhang_nearby_island_and_interior(self):
        land = union_all([box(0, 0, 4, 4), box(-0.1, 1, -0.05, 1.1), box(-1, 1, -0.9, 1.1)])
        result, = Coast(land).fit([box(-0.02, 0.06, 2, 2)])
        self.assertTrue(land.covers(result))
        self.assertTrue(result.contains(Point(1, 0.03)))
        self.assertTrue(result.contains(Point(-0.07, 1.05)))
        self.assertFalse(result.contains(Point(-0.95, 1.05)))
        self.assertFalse(result.contains(Point(2.05, 1)))

    def test_complete_island_only_without_competing_claim(self):
        island = box(0, 0, 5, 1)
        coast = Coast(island)
        large, small = box(0, 0, 4.6, 1), box(4.6, 0, 5, 1)
        complete, = coast.fit([large])
        self.assertTrue(complete.equals(island))
        west, east = coast.fit([large, small])
        self.assertTrue(west.equals(large))
        self.assertTrue(east.equals(small))

    def test_split_coastal_gap_between_nearest_active_neighbours(self):
        land = box(0, 0, 2, 1)
        coast = Coast(land)
        west, east = simplify_map(coast.fit([box(0, 0, 0.92, 1), box(1.08, 0, 2, 1)]))
        self.assertTrue(west.contains(Point(0.96, 0.03)))
        self.assertTrue(east.contains(Point(1.04, 0.03)))
        self.assertEqual(west.intersection(east).area, 0)
        self.assertFalse(west.union(east).contains(Point(1, 0.5)))
