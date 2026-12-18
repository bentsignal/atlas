"""Fit one contemporary political map to Natural Earth's land, before export."""

from collections import defaultdict
from math import cos, radians

import shapely as sh
from shapely.affinity import scale

from .borders import polygon_parts

# Source coastal segments are often ~10 km apart. Allow a little more
# than one segment of mismatch on either side of the waterline.
REACH = 15 / 111.2
ISLAND_SHARE = 0.90


def divide(gap, candidates):
    """Split a disputed sliver by nearest source boundary, sampled every km."""
    extent = sh.box(*gap.bounds).buffer(REACH, join_style="mitre")
    sites = {}
    for i, geom in candidates.items():
        edge = geom.boundary.intersection(extent)
        for point in sh.get_coordinates(edge.segmentize(1 / 111.2)):
            sites.setdefault(tuple(point.round(5)), i)
    if len(sites) < 2:
        yield min(candidates, key=lambda i: candidates[i].distance(gap)), gap
        return
    cells = sh.voronoi_polygons(sh.multipoints(list(sites)), extend_to=gap, ordered=True)
    for cell, i in zip(cells.geoms, sites.values(), strict=True):
        if cell.intersects(gap):
            yield i, cell.intersection(gap)


class Coast:
    def __init__(self, land):
        # Index parts separately. Most islands never intersect a given version.
        self.land = sh.STRtree(list(polygon_parts(land)))
        self.bands = []
        for south in range(-60, 90, 10):
            # Local equirectangular distances. Include a halo so a strip
            # boundary cannot act as coastline or truncate a neighbour.
            factor = cos(radians(south + 5))
            strip = sh.box(-180, south, 180, south + 10)
            halo = sh.box(-180, south - REACH, 180, south + 10 + REACH)
            edge = land.boundary.intersection(halo)
            if not edge.is_empty:
                coast = scale(edge, xfact=factor, origin=(0, 0)).buffer(REACH, quad_segs=3)
                coast = scale(coast, xfact=1 / factor, origin=(0, 0))
                self.bands.append((factor, halo, coast.intersection(strip).intersection(land)))

    def clip(self, source):
        islands = self.land.geometries.take(self.land.query(source, predicate="intersects"))
        pieces = sh.intersection(islands, source)
        majorities = [island for island, piece in zip(islands, pieces)
                      if ISLAND_SHARE * island.area <= piece.area < island.area - 1e-9]
        return sh.MultiPolygon([p for piece in pieces for p in polygon_parts(piece)]), majorities

    def fit(self, originals):
        clipped = [self.clip(g) for g in originals]
        additions = defaultdict(list)
        tree = sh.STRtree(originals)
        # Never replace an explicit claim on a shared island.
        complete = []
        for i, (_, islands) in enumerate(clipped):
            for island in islands:
                if all(j == i or originals[j].intersection(island).area == 0
                       for j in tree.query(island)):
                    additions[i].append(island)
                    complete.append(island)
        occupied = sh.union_all([*originals, *complete])
        for factor, halo, coast in self.bands:
            ids = sorted(tree.query(halo, predicate="intersects"))
            if not ids:
                continue
            local = [scale(originals[i].intersection(halo), xfact=factor, origin=(0, 0)) for i in ids]
            gaps = list(polygon_parts(scale(coast.difference(occupied), xfact=factor, origin=(0, 0))))
            if not gaps:
                continue
            nearby = defaultdict(dict)
            for k, j in zip(*sh.STRtree(local).query(gaps, predicate="dwithin", distance=REACH)):
                nearby[k][j] = local[j]
            buffers = sh.buffer(local, REACH, quad_segs=4)
            fills = defaultdict(list)
            for k, candidates in nearby.items():
                if len(candidates) == 1:
                    fills[next(iter(candidates))].append(gaps[k])
                else:
                    contested = gaps[k].intersection(sh.union_all([buffers[j] for j in candidates]))
                    for part in polygon_parts(contested):
                        for j, piece in divide(part, candidates):
                            fills[j].append(piece)
            for j, parts in fills.items():
                extra = sh.union_all(parts).intersection(buffers[j])
                additions[ids[j]].append(scale(extra, xfact=1 / factor, origin=(0, 0)))
        result = []
        for i, (base, _) in enumerate(clipped):
            merged = sh.union_all([base, *additions[i]], grid_size=0.001)
            result.append(sh.MultiPolygon(list(polygon_parts(merged))))
        return result


def simplify_map(geometries):
    # Node shared lines on the export grid before thinning them. A long
    # straight edge may have extra vertices on only one side in Cliopatria.
    lines = sh.union_all(sh.boundary(geometries), grid_size=0.001)
    faces = sh.get_parts(sh.polygonize([lines]))
    tree = sh.STRtree(geometries)
    # Grid rounding can create slivers. As in the previous exporter,
    # protect the smaller country wherever two versions claim a face.
    owners = {}
    for j, i in zip(*tree.query(sh.point_on_surface(faces), predicate="within")):
        if j not in owners or geometries[i].area < geometries[owners[j]].area:
            owners[j] = i
    groups = defaultdict(list)
    for j, i in owners.items():
        groups[i].append(faces[j])
    coverage = [sh.coverage_union_all(groups[i]) for i in range(len(geometries))]
    internal = sh.coverage_simplify(coverage, 0.16, simplify_boundary=False)
    return sh.normalize(sh.coverage_simplify(internal, 0.08))
