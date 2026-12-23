"""Monthly campaign loop on top of flow.py: base stocks, railheads, movement, fuel and pledged lift.

One polity per World. Every constant is [D]. Scenarios are in cases.py.
"""
import copy
from dataclasses import dataclass, field

import numpy as np

import flow

PORT_CAP = (5.0, 10.0, 25.0, 60.0, 120.0, 200.0)     # SP/month by port level; level 0 is an open beach
AIRFIELD_CAP = (0.0, 2.0, 5.0, 10.0, 15.0, 20.0)     # level 5 is about the Berlin Airlift's average
RAIL_MONTHS = 6         # months to rebuild rail in a captured region
SUPPLY_TAU = 2.0        # months, WS-11 §4.9
MOVE_SP = 2.5           # one-off tonnage of a heavy brigade
FUEL_MILITARY = 0.3     # forces run short only when national fuel supply falls below this share of need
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
    stock: float = 0.0          # SP
    stock_target: float = 0.0   # SP
    damage: float = 0.0
    rank: int = 0
    lots: float = 0.0           # SP/month of lighterage committed here (landing ships, craft, causeways)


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
    net = network(world)
    home = np.zeros((net["n"], 3))
    for region, amount in world.home.items():
        home[region] = amount
    wants = [(2 * f.rank, 0, f.region, f.need) for f in world.forces]
    wants += [(2 * rank + 1, 2, region, amount) for rank, region, amount in world.moves]
    first = flow.allocate(net, home, wants)
    flow.check(net, home, wants, first)
    got = first["met"].copy()

    stock = np.zeros_like(home)
    for b in world.bases:
        stock[b.region, 0] += b.stock
    n = len(world.forces)
    gaps = [(2 * f.rank, 0, f.region, f.need - got[i]) for i, f in enumerate(world.forces)]
    rest = net | dict(capacity=first["left"])
    second = flow.allocate(rest, stock, gaps)
    flow.check(rest, stock, gaps, second)
    got[:n] += second["met"]
    for b in world.bases:       # bases that share a region are drawn down in proportion
        if b.stock > 0:
            b.stock *= second["supply"][b.region, 0] / stock[b.region, 0]

    refill = [(b.rank, 0, b.region, max(0.0, b.stock_target - b.stock)) for b in world.bases]
    rest = net | dict(capacity=second["left"])
    third = flow.allocate(rest, first["supply"], refill)
    flow.check(rest, first["supply"], refill, third)
    for b, amount in zip(world.bases, third["met"]):
        b.stock += amount

    for i, f in enumerate(world.forces):
        f.supply += (supplied(got[i], f.need, world.fuel) - f.supply) / SUPPLY_TAU
    for m, amount in zip(world.moves, got[n:]):
        m[2] -= amount
    for region in world.held:
        world.held[region] += 1
    return dict(got=got[:n], moved=got[n:], limit={q: first["limit"].get(q) for q in range(n) if got[q] < wants[q][3] - 1e-6})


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
        b.stock = 0.0
    result = step(trial)
    return supplied(result["got"][index], moved.need, trial.fuel), result["limit"].get(index)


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


def supplied(got, need, fuel):
    return (got / need if need > 0 else 1.0) * min(1.0, fuel / FUEL_MILITARY)
