"""Multimodal supply allocation on the real Earth map: priority flow vs. the exact LP.

Spike for docs/research/operational-logistics.md. Every constant is [D].
Run: python flow.py [cases] [first seed]
SCARCITY was tuned on seeds 0-29; results quoted in the note use seeds 1000-1199.
"""
import heapq
import re
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

MAP = Path(__file__).resolve().parents[2] / "content/maps/earth"
EDGE_CAP = {"Land": 100.0, "Strait": 40.0, "Coast": 60.0, "SeaLane": 200.0}  # SP/month, WS-11 §4.9
COST_PER_KM = {"Land": 1.0, "Strait": 1.0, "Coast": 0.3, "SeaLane": 0.3, "Air": 3.0}
AIR_HOP_KM = 4000.0     # longest loaded leg of a transport squadron
PORT_CAP = 60.0         # SP/month through one region's ports
AIRFIELD_CAP = 15.0     # SP/month through one region's airfields
SLICES = 1              # equal shares of each demand per pass; 2 or 4 cost more searches for little gain
COMMODITIES = ("sustainment", "munitions", "movement")
SCARCITY = 1e5          # route km added per unit share of a nearly full resource
AIRLIFTABLE = (True, True, False)   # heavy units don't fly in the spike


def main():
    regions, edges = load_map()
    multimodal_case(regions, edges)
    berlin_check()
    n_cases, first = (int(x) for x in (sys.argv[1:] + ["200", "1000"][len(sys.argv) - 1:]))
    for scarcity in (0.0, SCARCITY):
        gap_batch(regions, edges, range(first, first + n_cases), scarcity)


def multimodal_case(regions, edges):
    """One island demand, met by sea and air together, then with the sea lanes cut."""
    names = [r["id"] for r in regions]
    island, home = names.index("region.formosa"), names.index("region.honshu_south")
    neighbors = [names.index("region.luzon_north"), names.index("region.south_china")]   # not friendly
    print("Island demand 30 SP/month, air pool 10 SP at this distance")
    distance = haversine(regions[island], regions[home])
    for label, blocked in (("open sea", 0.0), ("90% interdicted", 0.9), ("sea closed", 1.0)):
        net = build_network(regions, edges, airfields=[island, home],
                            sea_pool=1e9, air_pool=10 * distance, sea_block=blocked, coast_cap=40.0, closed=neighbors)
        supply = np.full((len(names), 3), 0.0)
        supply[home] = 100.0
        demands = [(0, 0, island, 30.0)]
        result = allocate(net, supply, demands)
        by_mode = {m: round(float(sum(x for a, x in result["into"].items() if net["mode"][a[1]] == m)), 2)
                   for m in ("Coast", "Air")}
        print(f"  {label:16s} met {result['met'][0]:5.2f}   by last leg {by_mode}")


def berlin_check():
    """Berlin Airlift as a scale check for the SP unit (1 SP = 5,000 people x 50 kg x 30 days)."""
    sp_tonnes = 5000 * 0.050 * 30
    total_t = 2.3e6 * 0.9072
    print(f"1 SP = {sp_tonnes:.0f} t; Berlin mean {total_t / 15 / sp_tonnes:.1f} SP/month,"
          f" peak day held for a month {12941 * 0.9072 * 30 / sp_tonnes:.1f} SP/month")


def gap_batch(regions, edges, seeds, scarcity):
    """Delivered SP by priority rank, priority flow vs. lexicographic LP, on random contested networks."""
    shares, times_flow, times_lp, split = [], [], [], []
    for seed in seeds:
        rng = np.random.default_rng(seed)
        n = len(regions)
        land = [i for i, r in enumerate(regions) if r["land"]]
        sources = rng.choice(land, 6, replace=False)
        targets = rng.choice([i for i in land if i not in sources], 15, replace=False)
        net = build_network(regions, edges, airfields=list(sources) + list(targets[:8]),
                            sea_pool=rng.uniform(3e5, 1.5e6), air_pool=rng.uniform(1e4, 1e5),
                            sea_block=rng.uniform(0, 0.9), coast_cap=60.0,
                            closed=rng.choice(land, 12, replace=False).tolist(), keep=set(sources) | set(targets))
        supply = np.zeros((n, 3))
        supply[sources] = rng.uniform(10, 60, (6, 3))
        demands = [(rank, k, int(t), rng.uniform(1, 15)) for rank, group in enumerate(np.array_split(targets, 3))
                   for t in group for k in range(3)]
        start = time.perf_counter()
        flow = allocate(net, supply, demands, scarcity)
        times_flow.append(time.perf_counter() - start)
        check(net, supply, demands, flow)
        start = time.perf_counter()
        best = lexicographic_lp(net, supply, demands)
        times_lp.append(time.perf_counter() - start)
        got = np.bincount([d[0] for d in demands], flow["met"], 3)
        shares.append(np.append(got, got.sum()) / np.append(best, best.sum()))
        arcs_in = {}
        for (d, a), x in flow["into"].items():
            if x > 1e-6:
                arcs_in.setdefault(d, set()).add(a)
        split.append(np.mean([len(v) > 1 for v in arcs_in.values()]))
    shares = np.array(shares)
    print(f"{len(seeds)} random contested networks, 45 demands, 3 ranks, scarcity price {scarcity:g}")
    for i, name in enumerate(("rank 1", "rank 2", "rank 3", "total")):
        print(f"  {name}: priority flow / LP optimum  median {np.median(shares[:, i]):.3f}  10th percentile "
              f"{np.percentile(shares[:, i], 10):.3f}  worst {shares[:, i].min():.3f}")
    print(f"  demands fed by more than one last-leg arc: {np.mean(split):.0%}")
    print(f"  LP median {np.median(times_lp) * 1e3:.0f} ms;"
          f" priority flow (pure Python) {np.median(times_flow) * 1e3:.0f} ms")


# --- model -----------------------------------------------------------------------------------

def build_network(regions, edges, airfields, sea_pool, air_pool, sea_block, coast_cap, closed=(), keep=()):
    """Directed arcs, each using shared resources: its edge, the ports, the airfields and pooled lift."""
    n = len(regions)
    closed = set(closed) - set(keep)
    tail, head, mode, cost, use = [], [], [], [], []
    capacity = []
    port = {i: new_resource(capacity, coast_cap) for i, r in enumerate(regions) if r["land"]}
    field = {i: new_resource(capacity, AIRFIELD_CAP) for i in airfields}
    sea, air = new_resource(capacity, sea_pool), new_resource(capacity, air_pool)

    def add(i, j, kind, km, resources):
        tail.append(i); head.append(j); mode.append(kind); cost.append(km * COST_PER_KM[kind]); use.append(resources)

    for i, j, kind, km in edges:
        if i in closed or j in closed:
            continue
        at_sea = kind in ("SeaLane", "Coast")
        edge = new_resource(capacity, EDGE_CAP[kind] * ((1 - sea_block) if at_sea or kind == "Strait" else 1))
        resources = [(edge, 1.0)]
        if at_sea:
            resources.append((sea, km))
        if kind == "Coast":
            resources.append((port[i if regions[i]["land"] else j], 1.0))
        add(i, j, kind, km, resources)
        add(j, i, kind, km, resources)
    for i in airfields:
        for j in airfields:
            km = haversine(regions[i], regions[j])
            if i != j and km <= AIR_HOP_KM:
                add(i, j, "Air", km, [(air, km), (field[i], 1.0), (field[j], 1.0)])
    out = [[] for _ in range(n)]
    for a, i in enumerate(tail):
        out[i].append(a)
    return dict(n=n, tail=tail, head=head, mode=mode, cost=cost, use=use, out=out, capacity=np.array(capacity))


def allocate(net, supply, demands, scarcity=SCARCITY):
    """Serve demands (rank, commodity, node, SP) in rank order along successive cheapest open paths.

    Within a rank, commodities that can't fly go first, since they have fewer routes."""
    left, supply = net["capacity"].copy(), supply.copy()
    met, into = np.zeros(len(demands)), {}
    used = np.zeros((len(net["tail"]), 3))
    for rank in sorted({d[0] for d in demands}):
        group = sorted((q for q, d in enumerate(demands) if d[0] == rank), key=lambda q: AIRLIFTABLE[demands[q][1]])
        for _ in range(SLICES):
            for q in group:
                _, k, node, want = demands[q]
                need = want / SLICES
                while need > 1e-9:
                    path, source = cheapest_path(net, left, supply[:, k], node, AIRLIFTABLE[k], scarcity)
                    if source is None:
                        break
                    total = {}
                    for a in path:
                        for r, u in net["use"][a]:
                            total[r] = total.get(r, 0.0) + u
                    amount = min([need, supply[source, k]] + [left[r] / u for r, u in total.items()])
                    if amount <= 1e-9:
                        break
                    for r, u in total.items():
                        left[r] -= amount * u
                    for a in path:
                        used[a, k] += amount
                    supply[source, k] -= amount
                    met[q] += amount
                    need -= amount
                    if path:
                        into[q, path[-1]] = into.get((q, path[-1]), 0.0) + amount
    return dict(met=met, into=into, used=used)


def cheapest_path(net, left, stock, goal, may_fly, scarcity):
    """Multi-source Dijkstra over open arcs; cost = route km + a price that rises as a shared resource fills."""
    dist = np.where(stock > 1e-9, 0.0, np.inf)
    via = [-1] * net["n"]
    queue = [(0.0, int(i)) for i in np.flatnonzero(dist == 0.0)]
    heapq.heapify(queue)
    while queue:
        d, i = heapq.heappop(queue)
        if d > dist[i]:
            continue
        if i == goal:
            break
        for a in net["out"][i]:
            if net["mode"][a] == "Air" and not may_fly:
                continue
            if any(left[r] / u <= 1e-7 for r, u in net["use"][a]):
                continue
            j = net["head"][a]
            step = d + net["cost"][a] + scarcity * sum(u / left[r] for r, u in net["use"][a])
            if step < dist[j]:
                dist[j], via[j] = step, a
                heapq.heappush(queue, (step, j))
    if not np.isfinite(dist[goal]):
        return [], None
    path, node = [], goal
    while via[node] >= 0:
        path.append(via[node])
        node = net["tail"][via[node]]
    return path[::-1], node


def lexicographic_lp(net, supply, demands):
    """Exact GMCNF-style optimum: maximize rank 1 delivery, then rank 2, then rank 3."""
    n, m, layers = net["n"], len(net["tail"]), 3
    n_flow, n_sup, n_met = m * layers, n * layers, len(demands)
    size = n_flow + n_sup + n_met
    rows, cols, vals = [], [], []
    for k in range(layers):
        for a in range(m):
            rows += [k * n + net["tail"][a], k * n + net["head"][a]]
            cols += [k * m + a] * 2
            vals += [-1.0, 1.0]
        rows += [k * n + i for i in range(n)]
        cols += [n_flow + k * n + i for i in range(n)]
        vals += [1.0] * n
    for q, (_, k, node, _) in enumerate(demands):
        rows.append(k * n + node); cols.append(n_flow + n_sup + q); vals.append(-1.0)
    balance = coo_matrix((vals, (rows, cols)), shape=(n * layers, size)).tocsr()
    rows, cols, vals = [], [], []
    for a in range(m):
        for r, u in net["use"][a]:
            for k in range(layers):
                rows.append(r); cols.append(k * m + a); vals.append(u)
    scale = np.maximum(net["capacity"], 1.0)
    shared = coo_matrix((np.array(vals) / scale[rows], (rows, cols)), shape=(len(scale), size)).tocsr()
    upper = np.concatenate([
        [0.0 if net["mode"][a] == "Air" and not AIRLIFTABLE[k] else np.inf for k in range(layers) for a in range(m)],
        supply.T.ravel(), [d[3] for d in demands]])
    best, extra, floor = [], [], []
    for rank in range(3):
        goal = np.zeros(size)
        goal[[n_flow + n_sup + q for q, d in enumerate(demands) if d[0] == rank]] = -1.0
        limits = coo_matrix(np.vstack([shared.toarray()] + extra)) if extra else shared
        solved = linprog(goal, limits, np.concatenate([net["capacity"] / scale, floor]), balance, np.zeros(n * layers),
                         np.c_[np.zeros(size), upper], method="highs")
        assert solved.status == 0, solved.message
        best.append(-solved.fun)
        extra.append(goal[None, :]); floor.append(solved.fun + 1e-7)
    return np.array(best)


# --- helpers ---------------------------------------------------------------------------------

def check(net, supply, demands, flow):
    """Conservation and capacity hold for the priority flow."""
    used = np.zeros(len(net["capacity"]))
    balance = np.zeros((net["n"], 3))
    for a, x in enumerate(flow["used"]):
        balance[net["tail"][a]] -= x
        balance[net["head"][a]] += x
        for r, u in net["use"][a]:
            used[r] += u * x.sum()
    for (_, k, node, _), x in zip(demands, flow["met"]):
        balance[node, k] -= x
    assert (used <= net["capacity"] * (1 + 1e-9) + 1e-6).all(), "capacity"
    assert (balance <= 1e-6).all() and (-balance <= supply + 1e-6).all(), "conservation"


def new_resource(capacity, amount):
    capacity.append(float(amount))
    return len(capacity) - 1


def haversine(a, b):
    lat1, lon1, lat2, lon2 = np.radians([a["lat"], a["lon"], b["lat"], b["lon"]])
    h = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return float(2 * 6371.0 * np.arcsin(np.sqrt(h)))


def load_map():
    text = (MAP / "regions.ron").read_text(encoding="utf-8")
    found = re.findall(r'Region\(id: "([^"]+)".*?lat: ([-\d.]+), lon: ([-\d.]+)', text)
    regions = [dict(id=i, lat=float(lat), lon=float(lon), land=True)
               for i, lat, lon in found]
    index = {r["id"]: i for i, r in enumerate(regions)}
    text = (MAP / "edges.ron").read_text(encoding="utf-8")
    edges = [(index[a], index[b], kind, float(km)) for a, b, kind, km in
             re.findall(r'\("([^"]+)", "([^"]+)", RegionEdge\(kind: (\w+), cost: (\d+)', text)]
    sea = {i for e in edges if e[2] == "SeaLane" for i in e[:2]}
    for i in sea:
        regions[i]["land"] = False
    return regions, edges


if __name__ == "__main__":
    main()
