"""Baseline: do the current generated cells touch exactly where edges.ron says they should? Usage: adjacency_baseline.py <repo> <land.geojson>"""
import json, sys
from pathlib import Path
from collections import Counter
sys.path.insert(0, sys.argv[1] + "/prototypes/ws08a-map-render")
import render_map as rm
from shapely.geometry import box
from shapely.ops import unary_union

MIN_BORDER = 0.5  # degrees; shorter contacts count as corner touches

def main(repo, land_path):
    c = rm.load_content(Path(repo) / "content")
    land = unary_union([rm.unwrap_ring_polygon(r) for r in rm.raw_polygons(json.load(open(land_path)))])
    frame = box(-180, rm.LAT_BOT, 180, rm.LAT_TOP)
    land = land.intersection(frame).simplify(0.04)
    sea = frame.difference(land)
    R = c["regions"]
    land_ids = [r for r in R if not R[r]["sea"] and R[r]["lat"] > rm.LAT_BOT]
    sea_ids = [r for r in R if R[r]["sea"]]
    cells = {**rm.landmass_cells(R, land_ids, land), **rm.voronoi_cells(R, sea_ids, sea)}
    touch = touching_pairs(cells)
    graph = {frozenset((a, b)): e["kind"] for a, b, e in c["edges"]}
    sea_set = set(sea_ids)
    def kind(p):
        a, b = tuple(p); return "LL" if a not in sea_set and b not in sea_set else ("SS" if a in sea_set and b in sea_set else "LS")
    t = {p for p, L in touch.items() if L >= MIN_BORDER}
    # a touching pair is expected when the graph has Land (LL), Coast (LS) or SeaLane (SS) between them
    expected = {p for p, k in graph.items() if k in ("Land", "Coast", "SeaLane")}
    extra, missing = t - expected, expected - t
    print(f"cells {len(cells)}; touching pairs (border >= {MIN_BORDER} deg) {len(t)}; graph Land/Coast/SeaLane edges {len(expected)}; Strait edges {sum(k=='Strait' for k in graph.values())}")
    print("touching but no edge:", Counter(kind(p) for p in extra))
    print("edge but not touching:", Counter(graph[p] for p in missing))
    print("strait edges whose cells touch:", sum(1 for p, k in graph.items() if k == "Strait" and p in t))
    for name, s in (("extra LL", [p for p in extra if kind(p) == "LL"]), ("missing Land", [p for p in missing if graph[p] == "Land"])):
        print(name, len(s), sorted(" - ".join(x.replace("region.", "") for x in sorted(p)) for p in s)[:40])

def touching_pairs(cells):
    ids = list(cells); out = {}
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if cells[a].bounds[2] < cells[b].bounds[0] - 1e-9 or cells[b].bounds[2] < cells[a].bounds[0] - 1e-9: continue
            L = cells[a].intersection(cells[b]).length
            if L > 0: out[frozenset((a, b))] = L
    return out

main(sys.argv[1], sys.argv[2])
