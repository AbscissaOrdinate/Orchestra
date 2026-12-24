"""Monthly campaign loop on top of flow.py: base stocks, railheads, movement, fuel and pledged lift.

Fuel is its own commodity: a force needs FUEL_SHARE of its supply as fuel and the rest as sustainment,
and its supply y is the lower of the two ratios. A force short on shared capacity gets both at the same share.

One polity per World. Every constant is [D]. Scenarios are in cases.py.
"""
import copy
from dataclasses import dataclass, field

import numpy as np

import flow

SUSTAIN, FUEL = flow.COMMODITIES.index("sustainment"), flow.COMMODITIES.index("fuel")
CLASSES = [SUSTAIN, FUEL]    # what a force consumes each month
PORT_CAP = (5.0, 10.0, 25.0, 60.0, 120.0, 200.0)     # SP/month by port level; level 0 is an open beach
AIRFIELD_CAP = (0.0, 2.0, 5.0, 10.0, 15.0, 20.0)     # level 5 is about the Berlin Airlift's average
RAIL_MONTHS = 6         # months to rebuild rail in a captured region
SUPPLY_TAU = 2.0        # months, WS-11 §4.9
MOVE_SP = 2.5           # one-off tonnage of a heavy brigade
FUEL_MILITARY = 0.3     # forces run short only when national fuel supply falls below this share of need
FUEL_SHARE = 0.5        # fuel share of a force's supply tonnage (a Marine landing force plans 46%)
LOTS_MAX = 50.0         # SP/month of over-the-shore handling lighterage can add at one region (Omaha, late June 1944: about 54)
LOTS_POOL_KM = 1000.0   # sealift (SP km/month) tied up per SP/month of lighterage committed


@dataclass
class Force:
    region: int
    brigades: float
    tempo: float = 1.0      # WS-11 §4.6: 1.0 Defend, 1.6 Attack
    rank: int = 0           # theater priority set by the player
    supply: float = 1.0     # WS-11 y

    @property
    def need(self):
        return self.brigades * self.tempo


@dataclass
class Base:
    region: int
    port: int = 0
    airfield: int = 0
    stock: float = 0.0          # SP, split into sustainment and fuel by FUEL_SHARE
    stock_target: float = 0.0   # SP, split the same way
    damage: float = 0.0
    rank: int = 0
    lots: float = 0.0           # SP/month of lighterage committed here (landing ships, craft, causeways)

    def __post_init__(self):
        self.stock, self.stock_target = split(self.stock), split(self.stock_target)


@dataclass
class World:
    regions: list
    edges: list
    home: dict                  # region -> SP/month of each commodity available there
    forces: list
    bases: list
    sealift: float = 1e9        # SP km/month
    airlift: float = 0.0
    loss: dict = field(default_factory=dict)    # as flow.Setup.loss
    held: dict = field(default_factory=dict)    # captured region -> months held
    moves: list = field(default_factory=list)   # [rank, region, SP still to move]
    closed: frozenset = frozenset()
    fuel: float = 1.0           # WS-08c self-sufficiency for the fuel tag, one month old


def step(world):
    """Advance one month. Order of claims: needs and moves by theater, then stocks cover gaps, then stocks refill."""
    net, n = network(world), len(world.forces)
    needs = np.array([split(f.need) for f in world.forces]).reshape(n, len(flow.COMMODITIES))
    home = np.zeros((net["n"], len(flow.COMMODITIES)))
    for region, amount in world.home.items():
        home[region] = amount
    ratio = min(1.0, world.fuel / FUEL_MILITARY)   # forces have first call on national fuel
    regions, extra = list(world.home), np.zeros(0)
    if ratio < 1.0 and regions:   # below the threshold, forces get ratio x their fuel need; refills get ratio x their gaps
        gaps = sum(max(0.0, b.stock_target[FUEL] - b.stock[FUEL]) for b in world.bases)
        before = home[regions, FUEL].copy()
        home[regions, FUEL] = np.minimum(before, ratio * needs[:, FUEL].sum() / len(regions))
        extra = np.minimum(ratio * gaps / len(regions), before - home[regions, FUEL])
    slots = [(i, c) for i in range(n) for c in range(len(CLASSES))]
    wants = [(2 * world.forces[i].rank, CLASSES[c], world.forces[i].region, needs[i, CLASSES[c]]) for i, c in slots]
    moves = [(2 * rank + 1, 2, region, amount) for rank, region, amount in world.moves]
    claims = len(slots)
    first = flow.allocate(net, home, wants + moves)
    flow.check(net, home, wants + moves, first)
    limits, met = first["limit"], first["met"].copy()
    sourced = [limits.get(q) == "stock" for q in range(claims)]     # short because its source ran dry, not transport
    shares = np.ones(n)
    for i in range(n):
        free = [q for q in (2 * i, 2 * i + 1) if not sourced[q]]
        if free:
            shares[i] = met[free].sum() / max(sum(wants[q][3] for q in free), 1e-12)
    if any(not sourced[q] and abs(met[q] - wants[q][3] * shares[slots[q][0]]) > 1e-6 for q in range(claims)):
        # one class went first and took the shared capacity: claim both at the force's overall share instead,
        # leaving a class that its own source limits at what it got
        even = [(rank, k, region, met[q] if sourced[q] else need * shares[slots[q][0]])
                for q, (rank, k, region, need) in enumerate(wants)]
        first = flow.allocate(net, home, even + moves)
        flow.check(net, home, even + moves, first)
    got = first["met"].copy()

    stock = np.zeros_like(home)
    for b in world.bases:
        stock[b.region] += b.stock
    gaps = [(rank, k, region, need - met) for (rank, k, region, need), met in zip(wants[:claims], got)]
    rest = net | dict(capacity=first["left"])
    second = flow.allocate(rest, stock, gaps)
    flow.check(rest, stock, gaps, second)
    got[:claims] += second["met"]
    for b in world.bases:       # bases that share a region are drawn down in proportion
        held = stock[b.region] > 0
        b.stock[held] *= second["supply"][b.region, held] / stock[b.region, held]

    refill = [(b.rank, k, b.region, max(0.0, b.stock_target[k] - b.stock[k])) for b in world.bases for k in CLASSES]
    rest, source = net | dict(capacity=second["left"]), first["supply"].copy()
    if extra.size:
        source[regions, FUEL] += extra
    third = flow.allocate(rest, source, refill)
    flow.check(rest, source, refill, third)
    for (_, k, _, _), b, amount in zip(refill, [b for b in world.bases for _ in CLASSES], third["met"]):
        b.stock[k] += amount

    by_class = np.zeros((n, len(CLASSES)))     # rows: forces; columns: sustainment, fuel
    for (i, c), amount in zip(slots, got):
        by_class[i, c] += amount
    for i, f in enumerate(world.forces):
        f.supply += (supplied(by_class[i], needs[i, CLASSES]) - f.supply) / SUPPLY_TAU
    for m, amount in zip(world.moves, got[claims:]):
        m[2] -= amount
    for region in world.held:
        world.held[region] += 1
    short = {}      # per force, the resource that ran out in the first claim
    for q in range(claims):
        if got[q] < wants[q][3] - 1e-6 and q in limits:
            i, why = slots[q][0], limits[q]
            if why == "stock" and wants[q][1] == FUEL and ratio < 1.0:
                why = "national fuel"
            if short.get(i) in (None, "no open route"):
                short[i] = why
    return dict(got=by_class, moved=got[claims:], limit=short)


def forecast(world, force, region):
    """Supply a force would settle at in `region`, from one flow with today's map, without its stocks.

    Shown before an attack order. It can't foresee losses or rebuilt rail."""
    index = next(i for i, f in enumerate(world.forces) if f is force)
    trial = copy.deepcopy(world)
    if region not in trial.held and region not in trial.home:
        trial.held[region] = 0
    moved = trial.forces[index]
    moved.region = region
    for b in trial.bases:
        b.stock[:] = 0.0
    result = step(trial)
    return supplied(result["got"][index], split(moved.need)[CLASSES]), result["limit"].get(index)


def pledge_lift(worlds, pledges):
    """Settle all pledges (donor, partner, share) at once from start-of-month pools, so their order can't matter."""
    for pool in ("sealift", "airlift"):
        before = [getattr(w, pool) for w in worlds]
        after = list(before)
        for donor, partner, share in pledges:
            after[donor] -= share * before[donor]
            after[partner] += share * before[donor]
        for w, amount in zip(worlds, after):
            setattr(w, pool, amount)


# --- helpers ---------------------------------------------------------------------------------

def network(world):
    """Capacities this month from bases, captured regions and lift pools."""
    port = {i: PORT_CAP[0] for i, r in enumerate(world.regions) if r["land"]}
    airfield = {}
    for b in world.bases:
        port[b.region] = max(port[b.region], PORT_CAP[b.port] * (1 - b.damage)) + min(b.lots, LOTS_MAX)
        if b.airfield:
            airfield[b.region] = max(airfield.get(b.region, 0.0), AIRFIELD_CAP[b.airfield] * (1 - b.damage))
    truck_share = {r: max(0.0, 1 - months / RAIL_MONTHS) for r, months in world.held.items()}
    trucks = flow.TRUCK_REACH_KM * sum(f.brigades for f in world.forces if f.region in world.held)
    return flow.build_network(world.regions, world.edges, flow.Setup(
        port=port, airfield=airfield, sea_pool=max(0.0, world.sealift - LOTS_POOL_KM * sum(min(b.lots, LOTS_MAX) for b in world.bases)), air_pool=world.airlift, truck_pool=trucks,
        loss=world.loss, truck_share=truck_share, closed=world.closed))


def supplied(got, need):
    """y: the lower of the sustainment and fuel ratios, since a force short of either can't fight."""
    return min(g / x if x > 0 else 1.0 for g, x in zip(got, need))


def split(sp):
    """SP into the flow's commodity columns: sustainment and fuel by FUEL_SHARE, nothing else."""
    out = np.zeros(len(flow.COMMODITIES))
    out[SUSTAIN], out[FUEL] = (1 - FUEL_SHARE) * sp, FUEL_SHARE * sp
    return out
