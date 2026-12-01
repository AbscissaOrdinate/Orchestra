"""Demo of P-08a-U1(a): the January 1955 map with Natural Earth 1:10m admin-1 geometry merged to regions.

Rule (hybrid): an admin-1 unit goes whole to a region if that region's current cell covers at least TAU of the
unit; otherwise the unit is left to the current nearest-centroid cells. So only well-contained units move.
Only the geometry changes: ownership, subjects, claims and status still come from the RON content.

Usage (repo root):
    python prototypes/ws08a-map-render/ne_admin1_hybrid.py content <land50.geojson> <admin1_10m.geojson> <out.svg> [tau=0.8]

land50.geojson: Natural Earth 1:50m land. admin1_10m.geojson: ne_10m_admin_1_states_provinces (both public domain).
"""
import json
import sys
from pathlib import Path

from shapely.geometry import box, shape
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely.validation import make_valid

import render_map as rm

NOTE = "Region cells: Natural Earth 1:10m admin-1 units merged to regions where one cell covers at least {tau:.0%} of the unit, nearest-centroid cells elsewhere (P-08a-U1(a) demo)"


def main(content_dir, land_path, admin_path, out_svg, tau=0.8):
    c = rm.load_content(Path(content_dir))
    land = unary_union([rm.unwrap_ring_polygon(r) for r in rm.raw_polygons(json.load(open(land_path)))])
    frame = box(-180, rm.LAT_BOT, 180, rm.LAT_TOP)
    land = land.intersection(frame).simplify(0.04)
    sea = frame.difference(land)
    land_ids = [r for r, d in c["regions"].items() if not d["sea"] and d["lat"] > rm.LAT_BOT]
    sea_ids = [r for r, d in c["regions"].items() if d["sea"]]
    old = rm.landmass_cells(c["regions"], land_ids, land)
    cells = {**merge_admin1(old, land, load_units(admin_path, frame), tau), **rm.voronoi_cells(c["regions"], sea_ids, sea)}
    pre, _ = rm.states(c)
    svg = rm.draw_svg(c, cells, rm.polity_colors(c), land, pre, "pre")
    svg = svg.replace("Region cells are approximate (nearest-centroid on Natural Earth land)", NOTE.format(tau=tau))
    Path(out_svg).write_text(svg)
    print(f"{len(land_ids)} land cells -> {out_svg}")


# ---- helpers ----

def load_units(path, frame):
    units = [make_valid(shape(f["geometry"])).intersection(frame).simplify(0.02) for f in json.load(open(path))["features"]]
    return [u for u in units if not u.is_empty]


def merge_admin1(old, land, units, tau):
    """New land cells: whole snapped units per region, plus the old cell minus every snapped unit."""
    ids = list(old)
    tree = STRtree([old[r] for r in ids])
    snapped = {r: [] for r in ids}
    for u in units:
        near = tree.query(u, predicate="intersects")
        if len(near) == 0:
            continue
        share = [u.intersection(old[ids[i]]).area / u.area for i in near]
        if max(share) >= tau:
            snapped[ids[near[share.index(max(share))]]].append(u)
    all_snapped = unary_union([u for v in snapped.values() for u in v])
    return {r: unary_union([old[r].difference(all_snapped), *snapped[r]]).intersection(land) for r in ids}


if __name__ == "__main__":
    a = sys.argv
    main(a[1], a[2], a[3], a[4], float(a[5]) if len(a) > 5 else 0.8)
