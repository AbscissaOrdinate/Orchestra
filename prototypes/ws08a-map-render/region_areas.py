"""Generate `area_km2` for every region of a map (WS-08a P-08a-C1, WLD-039).

Method: sample the sphere with N equal-area (Fibonacci) points. Each point belongs to one region:
  - land point (inside a Natural Earth land polygon): the nearest land-region centroid among the centroids
    on that landmass (or the nearest overall if the landmass has none), so a cell never jumps a strait;
  - sea point: the nearest sea-region centroid.
Distances are great-circle, so this is a spherical Voronoi clipped to land / sea. Regions then tile the
sphere (sum = 510.1M km²). Hand corrections are signed transfers between regions in `area_overrides.csv`
(from, to, km2, reason), so the sum stays 510.1M km². Antarctica counts grounded land only (ice shelves are sea).

Usage (from the repo root):
    python prototypes/ws08a-map-render/region_areas.py <map_dir> <land.geojson>           # print table + checks
    python prototypes/ws08a-map-render/region_areas.py <map_dir> <land.geojson> --write   # update regions.ron

land.geojson: Natural Earth 1:50m land (public domain), same file render_map.py uses.
"""
import csv
import json
import re
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import Polygon
from shapely.validation import make_valid

from render_map import raw_polygons, unwrap_ring_polygon

EARTH_R = 6371.0
SEA = {"Ocean", "Littoral", "IceSea"}
ROUND_TO = 1000          # km²: finer than the method's accuracy
REGION = re.compile(r'(Region\(id: "([^"]+)", name: "[^"]+", lat: ([-\d.]+), lon: ([-\d.]+), terrain: (\w+))')


def main(map_dir, land_path, write=None, n_points=3_000_000):
    map_dir = Path(map_dir)
    regions = read_regions(map_dir / "regions.ron")
    ids = list(regions)
    sea = np.array([regions[r]["terrain"] in SEA for r in ids])
    xyz_c = unit_vectors(*np.array([[regions[r]["lat"], regions[r]["lon"]] for r in ids]).T)

    masses = land_polygons(land_path)
    lat, lon = fibonacci_sphere(n_points)
    mass_of = landmass_of_points(masses, lon, lat)                      # -1 = sea
    allowed = candidate_table(masses, regions, ids, sea)                # [landmass, region] bool
    owner = nearest_region(unit_vectors(lat, lon), xyz_c, mass_of, allowed, sea)

    cell = 4 * np.pi * EARTH_R**2 / n_points
    area = np.bincount(owner, minlength=len(ids)) * cell
    area = apply_overrides(dict(zip(ids, area)), Path(__file__).with_name("area_overrides.csv"))
    area = {r: max(ROUND_TO, round(a / ROUND_TO) * ROUND_TO) for r, a in area.items()}

    print_report(regions, area, sea)
    if write:
        write_areas(map_dir / "regions.ron", area)
        print(f"wrote area_km2 for {len(area)} regions to {map_dir / 'regions.ron'}")


# ---- helpers ----

def read_regions(path):
    return {m[1]: {"lat": float(m[2]), "lon": float(m[3]), "terrain": m[4]} for m in REGION.findall(path.read_text())}


def land_polygons(path):
    """Every land polygon, antimeridian-unwrapped. A ring that encircles the pole (Antarctica) is kept as drawn."""
    out = []
    for rings in raw_polygons(json.load(open(path))):
        geom = unwrap_ring_polygon(rings)
        if geom.is_empty:
            geom = make_valid(Polygon(rings[0], rings[1:]))
        out.extend(getattr(geom, "geoms", [geom]))
    return out


def fibonacci_sphere(n):
    """n equal-area points: (lat, lon) in degrees."""
    i = np.arange(n) + 0.5
    lat = np.degrees(np.arcsin(1 - 2 * i / n))
    lon = (np.degrees(i * np.pi * (3 - np.sqrt(5))) + 180) % 360 - 180
    return lat, lon


def unit_vectors(lat, lon):
    lat, lon = np.radians(lat), np.radians(lon)
    return np.c_[np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)]


def landmass_of_points(masses, lon, lat):
    """Index of the land polygon containing each point, or -1 for sea."""
    tree = shapely.STRtree(masses)
    pt_idx, mass_idx = tree.query(shapely.points(lon, lat), predicate="intersects")
    out = np.full(len(lon), -1)
    out[pt_idx[::-1]] = mass_idx[::-1]          # first hit wins on shared edges
    return out


def candidate_table(masses, regions, ids, sea):
    """allowed[m, r]: land-region r has its centroid within 0.3° of landmass m; a landmass with none may use any."""
    lon = np.array([regions[r]["lon"] for r in ids])
    lat = np.array([regions[r]["lat"] for r in ids])
    allowed = np.array([shapely.contains_xy(m.buffer(0.3), lon, lat) for m in masses]) & ~sea
    allowed[~allowed.any(axis=1)] = ~sea
    return allowed


def nearest_region(xyz, xyz_c, mass_of, allowed, sea, chunk=200_000):
    owner = np.empty(len(xyz), dtype=int)
    for s in range(0, len(xyz), chunk):
        sl = slice(s, s + chunk)
        m = mass_of[sl]
        ok = np.where((m >= 0)[:, None], allowed[np.maximum(m, 0)], sea[None, :])
        owner[sl] = np.argmax(np.where(ok, xyz[sl] @ xyz_c.T, -2.0), axis=1)
    return owner


def apply_overrides(area, path):
    for row in csv.DictReader(l for l in open(path) if not l.startswith("#")):
        area[row["from"]] -= float(row["km2"])
        area[row["to"]] += float(row["km2"])
    return area


def print_report(regions, area, sea):
    total, land = sum(area.values()), sum(a for (r, a), s in zip(area.items(), sea) if not s)
    earth = 4 * np.pi * EARTH_R**2
    assert abs(total / earth - 1) < 0.01, f"areas sum to {total:.0f} km², Earth is {earth:.0f}"      # WLD-039
    print(f"total {total / 1e6:.1f}M km² (Earth {earth / 1e6:.1f}M, within 1%: checks passed), "
          f"land {land / 1e6:.1f}M, sea {(total - land) / 1e6:.1f}M")
    for r, a in sorted(area.items(), key=lambda kv: kv[1]):
        print(f"{a:>12,.0f}  {r}  ({regions[r]['terrain']})")


def write_areas(path, area):
    """Set `area_km2: N` as the last field of each Region line (idempotent)."""
    def put(m):
        line = re.sub(r", area_km2: \d+", "", m.group(0))
        return line[:-2] + f", area_km2: {int(area[m.group(1)])}),"
    text = re.sub(r'^\s*Region\(id: "([^"]+)".*\),$', put, path.read_text(), flags=re.M)
    path.write_text(text)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], write="--write" in sys.argv)
