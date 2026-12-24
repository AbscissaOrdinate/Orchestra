"""Multimodal supply allocation on the real Earth map: priority flow vs. the exact LP.

Model for docs/research/operational-logistics.md. Every constant is [D].
Run: python flow.py [cases] [first seed]     L0 and L4, plus the Berlin scale check
Constants were tuned on seeds 0-399; the note quotes seeds 2000-2199, used once.
"""
import heapq
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, vstack

MAP = Path(__file__).resolve().parents[2] / "content/maps/earth"
EDGE_CAP = {"Land": 100.0, "Strait": 40.0, "Coast": 60.0, "SeaLane": 200.0}  # SP/month, WS-11 §4.9
MODE_WEIGHT = {"Land": 1.0, "Strait": 1.0, "Coast": 0.3, "SeaLane": 0.3, "Air": 3.0}  # cost per km
TRUCK_REACH_KM = 500.0  # full supply this far past the railhead at tempo 1; divide by tempo (312 km attacking)
AIR_HOP_KM = 4000.0     # longest loaded leg of a transport squadron
SCARCITY = 3e5          # km added per unit share of a nearly full resource
RETRIES = 2             # passes that serve the short demands of a rank first
MIN_YIELD = 0.5         # convoys don't sail if less than this share would arrive
COMMODITIES = ("sustainment", "munitions", "movement", "fuel")
AIRLIFTABLE = (True, True, False, True)   # heavy units don't fly
SP_TONNES = 5000 * 0.050 * 30       # 5,000 people x 50 kg/day x 30 days


@dataclass
class Setup:
    """What one polity can use this month. Regions are indices; lists of (region, value) as dicts."""
    port: dict                              # land region -> SP/month handled
    airfield: dict                          # land region -> SP/month handled
    sea_pool: float = 1e9                   # sealift, SP km/month
    air_pool: float = 0.0                   # airlift, SP km/month
    truck_pool: float = 0.0                 # field transport beyond the railhead, SP km/month
    loss: dict = field(default_factory=dict)        # (region, "sea" | "air" | "land") -> share lost on entry
    truck_share: dict = field(default_factory=dict)  # land region -> share of its road legs run by truck
    closed: frozenset = frozenset()         # regions this polity can't cross


def main():
    regions, edges = load_map()
    island_case(regions, edges)
    mean = 2.3e6 * 0.9072 / 15 / SP_TONNES
    print(f"1 SP = {SP_TONNES:.0f} t; Berlin Airlift mean {mean:.1f} SP/month")
    cases, first = (int(x) for x in (sys.argv[1:] + ["200", "2000"][len(sys.argv) - 1:]))
    for load in (1 / 3, 1.0):
        gap_batch(regions, edges, range(first, first + cases), load)


def island_case(regions, edges):
    """L0: one island demand served by several modes as losses at sea rise."""
    at = {r["id"]: i for i, r in enumerate(regions)}
    island, home = at["region.formosa"], at["region.honshu_south"]
    sea = [at[f"region.{s}"] for s in ("east_china_sea", "philippine_sea", "south_china_sea")]
    unfriendly = frozenset(at[f"region.{s}"] for s in ("luzon_north", "south_china"))
    print("L0  demand 30 SP/month; sealift for 33 SP, airlift for 10 SP at this distance")
    arrivals = []
    leg = 2 * 1000.0   # home port to island by sea, km (about two Coast edges)
    for lost in (0.0, 0.2, 0.4, 0.6):
        setup = Setup(port={island: 60, home: 200}, airfield={island: 20, home: 20}, sea_pool=33 * leg,
                      air_pool=10 * haversine(regions[island], regions[home]),
                      loss={(s, "sea"): lost for s in sea}, closed=unfriendly)
        net = build_network(regions, edges, setup)
        supply = np.zeros((len(regions), 3))
        supply[home] = 100.0
        flow = allocate(net, supply, [(0, 0, island, 30.0)])
        check(net, supply, [(0, 0, island, 30.0)], flow)
        arrivals.append((by_mode(net, flow, "Coast"), by_mode(net, flow, "Air")))
        print(f"  {lost:.0%} lost at sea: {flow['met'][0]:5.1f} arrive, {arrivals[-1][0]:5.1f} by sea, {arrivals[-1][1]:5.1f} by air;"
              f" limit: {flow['limit'].get(0, '-')}")
    passed = min(arrivals[2]) > 0 and arrivals[3][0] == 0 < arrivals[3][1]
    print(f"L0 {'PASS' if passed else 'FAIL'}")


def gap_batch(regions, edges, seeds, load):
    """L4: delivered SP by rank, priority flow over the lexicographic optimum."""
    shares, total, seconds = [], [], {"flow": [], "LP": []}
    for seed in seeds:
        net, supply, demands = random_case(regions, edges, seed, load)
        total.append(sum(d[3] for d in demands))
        start = time.perf_counter()
        flow = allocate(net, supply, demands)
        seconds["flow"].append(time.perf_counter() - start)
        check(net, supply, demands, flow)
        start = time.perf_counter()
        best = lexicographic_lp(net, supply, demands)
        seconds["LP"].append(time.perf_counter() - start)
        got = np.bincount([d[0] for d in demands], flow["met"], 3)
        shares.append(np.append(got, got.sum()) / np.append(best, best.sum()))
    shares = np.array(shares)
    print(f"L4  {len(seeds)} random contested networks, 3 ranks, {np.mean(total):.0f} SP/month wanted: flow / LP optimum")
    for i, name in enumerate(("rank 1", "rank 2", "rank 3", "total")):
        s = shares[:, i]
        print(f"  {name}: median {np.median(s):.3f}  10th percentile {np.percentile(s, 10):.3f}  worst {s.min():.3f}")
    tenth = np.percentile(shares, 10, axis=0)
    print(f"L4 {'PASS' if (tenth[:3] >= (0.95, 0.9, 0.7)).all() and shares[:, 0].min() >= 0.9 else 'FAIL'}")
    print("  median ms (Python): " + ", ".join(f"{k} {np.median(v) * 1e3:.0f}" for k, v in seconds.items()))


def random_case(regions, edges, seed, load=1.0):
    rng = np.random.default_rng(seed)
    land = [i for i, r in enumerate(regions) if r["land"]]
    sources = rng.choice(land, 6, replace=False)
    targets = rng.choice([i for i in land if i not in sources], 15, replace=False)
    keep = set(sources) | set(targets)
    closed = frozenset(int(i) for i in rng.choice(land, 12, replace=False) if i not in keep)
    loss = {(i, "sea"): rng.uniform(0, 0.6) for i, r in enumerate(regions) if not r["land"] and rng.random() < 0.4}
    loss |= {(int(i), "air"): rng.uniform(0, 0.5) for i in targets if rng.random() < 0.4}
    demands = [(rank, k, int(t), load * rng.uniform(1, 15)) for rank, group in enumerate(np.array_split(targets, 3))
               for t in group for k in range(3)]
    by_truck = {int(i): 1.0 for i in targets if rng.random() < 0.5}
    trucks = TRUCK_REACH_KM * sum(d[3] for d in demands if d[2] in by_truck) * rng.uniform(0.5, 1.5)
    setup = Setup(port={i: 60.0 for i in land}, airfield={int(i): 15.0 for i in [*sources, *targets[:8]]},
                  sea_pool=rng.uniform(3e5, 1.5e6), air_pool=rng.uniform(1e4, 1e5), truck_pool=trucks,
                  loss=loss, truck_share=by_truck, closed=closed)
    supply = np.zeros((len(regions), 3))
    supply[sources] = rng.uniform(10, 60, (6, 3))
    return build_network(regions, edges, setup), supply, demands


# --- model -----------------------------------------------------------------------------------

def build_network(regions, edges, setup):
    """Directed arcs. Each draws on shared resources (edge, ports, airfields, pooled lift) and may lose cargo."""
    net = dict(n=len(regions), tail=[], head=[], mode=[], km=[], use=[], keep=[], capacity=[], name=[])

    def resource(name, amount):
        net["name"].append(name)
        net["capacity"].append(float(amount))
        return len(net["name"]) - 1

    def arc(i, j, kind, km, use, medium):
        for key, value in (("tail", i), ("head", j), ("mode", kind), ("km", km * MODE_WEIGHT[kind]), ("use", use),
                           ("keep", 1.0 - setup.loss.get((j, medium), 0.0))):
            net[key].append(value)

    sea, air, truck = (resource(n, p) for n, p in (("sealift", setup.sea_pool), ("airlift", setup.air_pool),
                                                   ("trucks", setup.truck_pool)))
    port = {i: resource(f"port of {regions[i]['id']}", c) for i, c in setup.port.items()}
    airfield = {i: resource(f"airfield of {regions[i]['id']}", c) for i, c in setup.airfield.items()}
    for i, j, kind, km in edges:
        shore = i if regions[i]["land"] else j
        if i in setup.closed or j in setup.closed or (kind == "Coast" and shore not in port):
            continue
        use = [(resource(f"{kind} {regions[i]['id']} - {regions[j]['id']}", EDGE_CAP[kind]), 1.0)]
        medium = "land"
        if kind in ("Coast", "SeaLane"):
            use.append((sea, km))
            medium = "sea"
        if kind == "Coast":
            use.append((port[shore], 1.0))
        by_truck = (setup.truck_share.get(i, 0.0) + setup.truck_share.get(j, 0.0)) / 2 if medium == "land" else 0.0
        if by_truck > 0:
            use.append((truck, km * by_truck))
        arc(i, j, kind, km, use, medium)
        arc(j, i, kind, km, use, medium)
    for i in setup.airfield:
        for j in setup.airfield:
            km = haversine(regions[i], regions[j])
            if i != j and km <= AIR_HOP_KM:
                arc(i, j, "Air", km, [(air, km), (airfield[i], 1.0), (airfield[j], 1.0)], "air")
    net["out"] = [[] for _ in range(net["n"])]
    for a, i in enumerate(net["tail"]):
        net["out"][i].append(a)
    net["capacity"] = np.array(net["capacity"])
    return net


def allocate(net, supply, demands):
    """Serve demands (rank, commodity, region, SP) in rank order.

    Within a rank, commodities that can't fly go first. If a rank falls short, it is served again with its
    short demands first, and the better result stands."""
    state = net["capacity"].copy(), supply.copy()
    out = dict(met=np.zeros(len(demands)), into={}, sent=np.zeros((len(net["tail"]), supply.shape[1])), limit={})
    for rank in sorted({d[0] for d in demands}):
        order = sorted((q for q, d in enumerate(demands) if d[0] == rank), key=lambda q: AIRLIFTABLE[demands[q][1]])
        wanted, best = sum(demands[q][3] for q in order), None
        for _ in range(1 + RETRIES):
            trial = serve(net, *state, demands, order)
            if best is None or trial["met"].sum() > best["met"].sum() + 1e-9:
                best = trial
            if best["met"].sum() >= wanted - 1e-6:
                break
            order.sort(key=lambda q: trial["met"][q] >= demands[q][3] - 1e-6)
        state = best["left"], best["supply"]
        out["met"] += best["met"]
        out["sent"] += best["sent"]
        out["into"] |= best["into"]
        out["limit"] |= best["limit"]
    return out | dict(left=state[0], supply=state[1])


def serve(net, left, supply, demands, order):
    """One pass: each demand fills its cheapest open path, then the next, until met or nothing is open."""
    left, supply = left.copy(), supply.copy()
    met, into, limit = np.zeros(len(demands)), {}, {}
    sent = np.zeros((len(net["tail"]), supply.shape[1]))
    for q in order:
        _, k, region, need = demands[q]
        while need > 1e-9:
            path, source = cheapest_path(net, left, supply[:, k], region, AIRLIFTABLE[k])
            if source is None:
                limit[q] = limit.get(q, "no open route")
                break
            gross, draw, shipped = 1.0, {}, []      # per SP delivered, walking back from the demand
            for a in reversed(path):
                gross /= net["keep"][a]
                shipped.append((a, gross))
                for r, u in net["use"][a]:
                    draw[r] = draw.get(r, 0.0) + u * gross
            room = [(left[r] / u, net["name"][r]) for r, u in draw.items()] + [(supply[source, k] / gross, "stock")]
            tightest, name = min(room)
            amount = min(need, tightest)
            if amount <= 1e-9:
                limit[q] = name
                break
            if tightest < need:
                limit[q] = name
            for r, u in draw.items():
                left[r] -= amount * u
            for a, g in shipped:
                sent[a, k] += amount * g
            supply[source, k] -= amount * gross
            met[q] += amount
            need -= amount
            if path:
                into[q, path[-1]] = into.get((q, path[-1]), 0.0) + amount
    return dict(left=left, supply=supply, met=met, into=into, sent=sent, limit=limit)


def cheapest_path(net, left, stock, goal, may_fly):
    """Multi-source Dijkstra on cost per SP that arrives: route km + a price that rises as resources fill."""
    cost, share, via = np.full(net["n"], np.inf), np.ones(net["n"]), [-1] * net["n"]
    cost[stock > 1e-9] = 0.0
    queue = [(0.0, int(i)) for i in np.flatnonzero(cost == 0.0)]
    while queue:
        c, i = heapq.heappop(queue)
        if c > cost[i]:
            continue
        if i == goal:
            break
        for a in net["out"][i]:
            arrives = share[i] * net["keep"][a]
            if arrives < MIN_YIELD or (net["mode"][a] == "Air" and not may_fly):
                continue
            if any(left[r] <= 1e-7 * u for r, u in net["use"][a]):
                continue
            j = net["head"][a]
            price = SCARCITY * sum(u / left[r] for r, u in net["use"][a])
            step = (c + net["km"][a] + price) / net["keep"][a]
            if step < cost[j]:
                cost[j], share[j], via[j] = step, arrives, a
                heapq.heappush(queue, (step, j))
    if not np.isfinite(cost[goal]):
        return [], None
    path, region = [], goal
    while via[region] >= 0:
        path.append(via[region])
        region = net["tail"][via[region]]
    return path[::-1], region


def lexicographic_lp(net, supply, demands):
    """Exact generalized-flow optimum: maximize rank 1, then rank 2, and so on.

    It drops arcs below MIN_YIELD but not whole routes, so it is an upper bound for the priority flow."""
    n, m, layers = net["n"], len(net["tail"]), supply.shape[1]
    first_supply, first_met = m * layers, m * layers + n * layers
    size = first_met + len(demands)
    tail, head, keep = (np.array(net[k]) for k in ("tail", "head", "keep"))
    k, a = np.repeat(np.arange(layers), m), np.tile(np.arange(m), layers)
    rows = np.concatenate([k * n + tail[a], k * n + head[a], np.arange(n * layers), [d[1] * n + d[2] for d in demands]])
    cols = np.concatenate([k * m + a, k * m + a, first_supply + np.arange(n * layers), first_met + np.arange(len(demands))])
    vals = np.concatenate([-np.ones(m * layers), keep[a], np.ones(n * layers), -np.ones(len(demands))])
    balance = coo_matrix((vals, (rows, cols)), shape=(n * layers, size)).tocsr()
    scale = np.maximum(net["capacity"], 1.0)
    use = [(r, layer * m + arc, u / scale[r]) for arc in range(m) for r, u in net["use"][arc] for layer in range(layers)]
    limits = coo_matrix(([u for *_, u in use], ([r for r, *_ in use], [c for _, c, _ in use])), shape=(len(scale), size))
    usable = [np.inf if keep[x] >= MIN_YIELD and (AIRLIFTABLE[layer] or net["mode"][x] != "Air") else 0.0
              for layer in range(layers) for x in range(m)]
    upper = np.concatenate([usable, supply.T.ravel(), [d[3] for d in demands]])
    ceiling, best = net["capacity"] / scale, []
    for rank in sorted({d[0] for d in demands}):
        goal = np.zeros(size)
        goal[[first_met + q for q, d in enumerate(demands) if d[0] == rank]] = -1.0
        solved = linprog(goal, limits, ceiling, balance, np.zeros(n * layers), np.c_[np.zeros(size), upper], method="highs")
        assert solved.status == 0, solved.message
        best.append(-solved.fun)
        limits, ceiling = vstack([limits, goal[None, :]]), np.append(ceiling, solved.fun + 1e-5)
    return np.array(best)


# --- helpers ---------------------------------------------------------------------------------

def by_mode(net, flow, mode):
    return sum(x for (_, a), x in flow["into"].items() if net["mode"][a] == mode)


def check(net, supply, demands, flow):
    """Conservation (with losses) and every shared capacity hold."""
    used, balance = np.zeros(len(net["capacity"])), supply.copy()
    for a, x in enumerate(flow["sent"]):
        balance[net["tail"][a]] -= x
        balance[net["head"][a]] += x * net["keep"][a]
        for r, u in net["use"][a]:
            used[r] += u * x.sum()
    for (_, k, region, _), x in zip(demands, flow["met"]):
        balance[region, k] -= x
    assert np.allclose(balance, flow["supply"], atol=1e-6), "conservation"
    assert (used <= net["capacity"] * (1 + 1e-9) + 1e-6).all(), "capacity"


def haversine(a, b):
    lat1, lon1, lat2, lon2 = np.radians([a["lat"], a["lon"], b["lat"], b["lon"]])
    h = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return float(2 * 6371.0 * np.arcsin(np.sqrt(h)))


def load_map():
    text = (MAP / "regions.ron").read_text(encoding="utf-8")
    regions = [dict(id=i, lat=float(lat), lon=float(lon), land=True) for i, lat, lon in
               re.findall(r'Region\(id: "([^"]+)".*?lat: ([-\d.]+), lon: ([-\d.]+)', text)]
    at = {r["id"]: i for i, r in enumerate(regions)}
    text = (MAP / "edges.ron").read_text(encoding="utf-8")
    edges = [(at[a], at[b], kind, float(km)) for a, b, kind, km in
             re.findall(r'\("([^"]+)", "([^"]+)", RegionEdge\(kind: (\w+), cost: (\d+)', text)]
    for i, j, kind, _ in edges:
        if kind == "SeaLane":
            regions[i]["land"] = regions[j]["land"] = False
    return regions, edges


if __name__ == "__main__":
    main()
