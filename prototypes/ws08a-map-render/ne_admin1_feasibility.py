"""Feasibility test (P-08a-U1(a)): merge Natural Earth 1:10m admin-1 units onto the 110 WS-08a land regions.

Sweeps the hybrid rule: a unit goes whole to the region whose current nearest-centroid cell covers at least tau of it,
otherwise it stays on the cells. Reports land moved, regional area shifts and Land-edge gaps for each tau.

Usage: python ne_admin1_feasibility.py <repo> <admin1_10m.geojson> <land50.geojson> [n_points]
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import shape
from shapely.ops import unary_union
from shapely.validation import make_valid

repo = Path(sys.argv[1])
sys.path.insert(0, str(repo / "prototypes/ws08a-map-render"))
import region_areas as ra  # noqa: E402


def main():
    admin_path, land_path = sys.argv[2], sys.argv[3]
    n = int(sys.argv[4]) if len(sys.argv) > 4 else 1_500_000
    map_dir = repo / "content/maps/earth"
    regions = ra.read_regions(map_dir / "regions.ron")
    text = (map_dir / "regions.ron").read_text()
    area0 = {m[0]: float(m[1]) for m in re.findall(r'id: "([^"]+)".*?area_km2: (\d+)', text)}
    island = {m for m in re.findall(r'id: "([^"]+)".*?island: true', text)}
    ids = list(regions)
    sea = np.array([regions[r]["terrain"] in ra.SEA for r in ids])
    xyz_c = ra.unit_vectors(*np.array([[regions[r]["lat"], regions[r]["lon"]] for r in ids]).T)
    land_idx = np.where(~sea)[0]

    # Baseline: existing Voronoi-on-land rule
    masses = ra.land_polygons(land_path)
    lat, lon = ra.fibonacci_sphere(n)
    mass_of = ra.landmass_of_points(masses, lon, lat)
    allowed = ra.candidate_table(masses, regions, ids, sea)
    vor = ra.nearest_region(ra.unit_vectors(lat, lon), xyz_c, mass_of, allowed, sea)
    is_land = (mass_of >= 0) & (lat > -60)
    cell = 4 * np.pi * ra.EARTH_R**2 / n

    # Admin-1 units
    units, meta = load_units(admin_path)
    tree = shapely.STRtree(units)
    pts = shapely.points(lon[is_land], lat[is_land])
    p_i, u_i = tree.query(pts, predicate="intersects")
    unit_of = np.full(is_land.sum(), -1)
    unit_of[p_i[::-1]] = u_i[::-1]
    covered = unit_of >= 0
    print(f"land points {is_land.sum():,}; inside an admin-1 unit {covered.mean():.4f} "
          f"(gap {(~covered).sum() * cell / 1e3:,.0f}k km²)")

    # Plurality assignment: unit -> region
    vor_l = vor[is_land]
    nu, nr = len(units), len(ids)
    counts = np.zeros((nu, nr), dtype=np.int64)
    np.add.at(counts, (unit_of[covered], vor_l[covered]), 1)
    tot = counts.sum(1)
    owner_u = counts.argmax(1)
    share = np.where(tot > 0, counts.max(1) / np.maximum(tot, 1), 1.0)
    new_l = np.where(covered, owner_u[np.maximum(unit_of, 0)], vor_l)


    a_old = np.bincount(vor_l, minlength=nr) * cell
    xyz = ra.unit_vectors(lat[is_land], lon[is_land])
    edges = re.findall(r'\("([^"]+)", "([^"]+)", RegionEdge\(kind: Land', (map_dir / "edges.ron").read_text())
    from scipy.spatial import cKDTree
    def gaps(assign):
        out = []
        for a, b in edges:
            ka, kb = ids.index(a), ids.index(b)
            pa, pb = xyz[assign == ka], xyz[assign == kb]
            if len(pa) == 0 or len(pb) == 0:
                out.append((a, b, None)); continue
            d = cKDTree(pb).query(pa[:: max(1, len(pa) // 4000)])[0].min() * ra.EARTH_R
            out.append((a, b, d))
        return out
    base_gaps = {(a, b): d for a, b, d in gaps(vor_l)}
    print("Land edges with a >60 km gap, baseline Voronoi samples:", sum(1 for d in base_gaps.values() if d is None or d > 60))
    print(f"{'tau':>5} {'snapped':>8} {'split':>6} {'split km2 (M)':>13} {'moved km2 (M)':>13} {'moved %':>8} {'>5%':>4} {'>10%':>5} {'>25%':>5}")
    for tau in (0.5, 0.6, 0.7, 0.8, 0.9, 0.95):
        snap = (share >= tau) & (tot > 0)
        split = (share < tau) & (tot > 0)
        un = np.where(covered, unit_of, 0)
        new = np.where(covered & snap[un], owner_u[un], vor_l)       # split units keep Voronoi cell
        moved = (new != vor_l)
        a_new = np.bincount(new, minlength=nr) * cell
        sh = np.array([abs(a_new[k] - a_old[k]) / max(a_old[k], 1) for k in land_idx if ids[k] != "region.antarctica"])
        print(f"{tau:>5} {snap.sum():>8} {split.sum():>6} {(tot[split]).sum() * cell / 1e6:>13.1f} "
              f"{moved.sum() * cell / 1e6:>13.2f} {moved.mean() * 100:>7.2f}% {int((sh > .05).sum()):>4} {int((sh > .10).sum()):>5} {int((sh > .25).sum()):>5}")
        if tau == 0.8:
            keep = new
    print("\ntau=0.8 hybrid: largest shifts")
    a_new = np.bincount(keep, minlength=nr) * cell
    rows = sorted(((abs(a_new[k] - a_old[k]) / max(a_old[k], 1), ids[k], a_old[k], a_new[k]) for k in land_idx if ids[k] != "region.antarctica"), reverse=True)
    for d, r, o, nw in rows[:10]:
        print(f"  {r:34s} {o:>11,.0f} {nw:>11,.0f} {(nw - o) / o:+.0%}")
    hy = {(a, b): d for a, b, d in gaps(keep)}
    bad_h = [(k, round(d)) for k, d in hy.items() if d is None or d > 60]
    bad_b = [k for k, d in base_gaps.items() if d is None or d > 60]
    print("\nLand edges with >60 km gap: baseline", len(bad_b), "| hybrid", len(bad_h))
    print("new in hybrid:", [x for x in bad_h if x[0] not in bad_b])
    print("baseline-only (pre-existing):", bad_b)
    # snapped units > 100k km2 whose minority area moves region (visible shifts)
    print("\nlargest snapped units that move >30k km2 at tau=0.8:")
    mv = []
    for u in range(nu):
        if tot[u] and share[u] >= 0.8 and share[u] < 1:
            mv.append(((1 - share[u]) * tot[u] * cell, meta[u], tot[u] * cell, share[u], ids[owner_u[u]]))
    mv.sort(reverse=True)
    for m, name, a, s_, r in mv[:12]:
        print(f"  {name:32s} {a:>10,.0f} km2 share {s_:.0%} -> {r.split('.')[1]} (moves {m:,.0f})")


def load_units(path):
    d = json.load(open(path))
    units, meta = [], []
    for f in d["features"]:
        g = shape(f["geometry"])
        if not g.is_valid:
            g = make_valid(g)
        units.append(g)
        p = f["properties"]
        meta.append(f"{p.get('adm0_a3')}:{p.get('name')}")
    return units, meta


if __name__ == "__main__":
    main()
