"""Scenarios L1-L3, L5, L6, L8 and L9 for the campaign loop. Fixtures only, never setting content (ADR-0003).

Run: python cases.py
"""
import campaign
import flow
from campaign import Base, Force, World, forecast, pledge_lift, step

REGIONS, EDGES = flow.load_map()
AT = {r["id"].removeprefix("region."): i for i, r in enumerate(REGIONS)}
HOME, ISLAND = AT["honshu_south"], AT["formosa"]
SEAS = [AT[s] for s in ("east_china_sea", "philippine_sea", "south_china_sea", "sea_of_japan")]
NOT_FRIENDLY = frozenset(AT[r] for r in ("luzon_north", "south_china", "korean_peninsula"))
SEA_KM = 1915.0     # home port to the island over two Coast edges
TIGHT_SEALIFT = 60.0  # SP/month of sealift in L3's second run, where lighterage competes with supply for ships


def main():
    for name, case in (("L1 island blockade", l1), ("L2 overland offensive", l2), ("L3 port capture", l3),
                       ("L5 deployment vs. sustainment", l5), ("L6 fuel cut-off", l6), ("L9 allied lift", l9)):
        passed, lines = case()
        print(f"{name}: {'PASS' if passed else 'FAIL'}")
        for line in lines:
            print("  " + line)
    l8()


def l1():
    """Four brigades with 3 months of stock; the lanes are cut in months 3-10, then reopened."""
    world = island_world(brigades=4, stock=12)
    supply = []
    for month in range(18):
        world.loss = {(s, "sea"): 0.9 if 3 <= month < 11 else 0.0 for s in SEAS}
        step(world)
        supply.append(world.forces[0].supply)
    holds = min(supply[:6]) >= 0.9
    starves = min(supply[6:9]) < 0.5
    recovers = max(supply[11:15]) >= 0.9
    return holds and starves and recovers, [
        "y by month: " + " ".join(f"{y:.2f}" for y in supply),
        f"holds while stock lasts {holds}; below 0.5 within 3 months {starves}; back to 0.9 within 4 {recovers}"]


def l2():
    """Ten brigades attack along three regions. One run advances only when forecast supply is at least 0.6;
    the other ignores the forecast and advances every month. Only the first is judged: the second is reported to show
    what overreach costs, which is little until combat is coupled in."""
    careful, reckless = offensive(0.6), offensive(0.0)
    passed = len(careful["entered"]) == 3 and careful["waited"] > 0 and careful["limits"] == {"trucks"}
    return passed, [f"{name}: enters regions in months {run['entered']}, waits {run['waited']}"
                    f" ({', '.join(run['limits']) or 'none'}); lowest y {run['lowest']:.2f}"
                    for name, run in (("heeds forecast", careful), ("ignores it", reckless))]


def l3():
    """Largest attacking force that can be held at y >= 0.9 on the island: bare beach, beach with full lighterage,
    level-3 port, bombed port."""
    held = {name: largest_force(port, damage, lots) for name, port, damage, lots in
            (("beach", 0, 0.0, 0.0), ("beach with lighterage", 0, 0.0, campaign.LOTS_MAX),
             ("port", 3, 0.0, 0.0), ("bombed port", 3, 0.7, 0.0))}
    tight = {name: largest_force(port, 0.0, lots, sealift=TIGHT_SEALIFT * SEA_KM) for name, port, lots in
             (("beach with lighterage", 0, campaign.LOTS_MAX), ("port", 3, 0.0))}
    passed = (held["port"] >= 2 * held["beach"] and held["bombed port"] <= 0.5 * held["port"]
              and held["beach with lighterage"] >= 5 * held["beach"]
              and tight["beach with lighterage"] < tight["port"])
    return passed, [", ".join(f"{k} {v} brigades" for k, v in held.items()),
                    f"sealift for {TIGHT_SEALIFT:.0f} SP: " + ", ".join(f"{k} {v} brigades" for k, v in tight.items())]


def l5():
    """Move 6 heavy brigades to a theater that already sustains 6, for three sizes of sealift pool.

    Supply of the units ashore is protected by the claim order, so only the closure time is a test."""
    closure = {}
    for sp in (8, 12, 24):
        world = island_world(brigades=6, stock=0, sealift=sp * SEA_KM)
        world.moves = [[0, ISLAND, 6 * campaign.MOVE_SP]]
        months = 0
        while world.moves[0][2] > 1e-6 and months < 36:
            step(world)
            months += 1
        closure[sp] = months
    return closure[8] > closure[12] > closure[24], [f"sealift for {sp} SP: closed in {closure[sp]} months" for sp in closure]


def l6():
    """An importer with 10% of its own fuel loses its imports, with and without a 6-month stockpile."""
    broke = {}
    for months_stored in (0, 6):
        world, stored = island_world(brigades=4, stock=0), float(months_stored)
        for month in range(1, 25):
            draw = min(stored, 0.9)
            stored, world.fuel = stored - draw, 0.1 + draw
            step(world)
            if world.forces[0].supply < 0.5:
                break
        broke[months_stored] = month
    delay = broke[6] - broke[0]
    need_s, need_f = 4 * (1 - campaign.FUEL_SHARE), 4 * campaign.FUEL_SHARE
    cap = need_f * 0.1 / campaign.FUEL_MILITARY + 1e-6
    # only fuel runs short: sustainment arrives in full while y falls
    world = island_world(brigades=4, stock=0)
    world.fuel = 0.1
    got = step(world)["got"][0]
    fuel_only = got[0] >= need_s - 1e-6 and got[1] <= cap
    # a base waiting to refill can't pull more fuel to the force than the national cap allows
    world = island_world(brigades=4, stock=12)
    world.fuel, world.bases[0].stock[:] = 0.1, 0.0
    got, expected = step(world)["got"][0], forecast(world, world.forces[0], ISLAND)[0]
    capped = got[1] <= cap and expected <= 0.1 / campaign.FUEL_MILITARY + 1e-6
    # the other way round: fuel in full, sustainment short
    world = island_world(brigades=4, stock=0)
    world.home = {HOME: [need_s / 2, 200.0, 200.0, 200.0]}
    got = step(world)["got"][0]
    sustain_only = got[0] <= need_s / 2 + 1e-6 and got[1] >= need_f - 1e-6
    passed = 5 <= delay <= 7 and broke[0] <= 3 and fuel_only and capped and sustain_only
    return passed, [f"y below 0.5 in month {broke[0]} without a stockpile, {broke[6]} with; delay {delay} months",
                    f"fuel short alone {fuel_only}; cap holds with a base refilling {capped}; sustainment short alone {sustain_only}"]


def l9():
    """An ally with too little sealift fights on the island; a partner pledges a share of its lift."""
    lines, ally_supply, partner_supply = [], [], []
    for share in (0.0, 0.25, 0.5):
        ally = island_world(brigades=8, stock=0, sealift=4 * SEA_KM)
        partner = island_world(brigades=8, stock=0, sealift=12 * SEA_KM)
        pledge_lift([partner, ally], [(0, 1, share)])
        for _ in range(12):
            step(ally)
            step(partner)
        ally_supply.append(ally.forces[0].supply)
        partner_supply.append(partner.forces[0].supply)
        lines.append(f"pledge {share:.0%}: ally y {ally_supply[-1]:.2f}, partner's own y {partner_supply[-1]:.2f}")
    chain, pools = [(0, 1, 0.5), (1, 2, 0.5), (2, 0, 0.25)], []
    for order in (chain, chain[::-1]):
        trio = [island_world(1, 0, sealift=x) for x in (100.0, 40.0, 10.0)]
        pledge_lift(trio, order)
        pools.append([w.sealift for w in trio])
    lines.append(f"chained pledges give pools {pools[0]} in either order")
    settled = pools[0] == pools[1] and abs(sum(pools[0]) - 150.0) < 1e-9
    passed = settled and ally_supply[0] < ally_supply[1] < ally_supply[2] and partner_supply[1] > 0.95 > partner_supply[2]
    return passed, lines


def l8():
    """Which scenario results flip, and which constants do nothing here, when one moves by half?"""
    knobs = [(flow, n) for n in ("SCARCITY", "TRUCK_REACH_KM", "MIN_YIELD")]
    knobs += [(campaign, n) for n in ("RAIL_MONTHS", "PORT_CAP", "SUPPLY_TAU", "MOVE_SP", "FUEL_MILITARY",
                                         "LOTS_MAX", "LOTS_POOL_KM", "FUEL_SHARE")]
    knobs += [(table, m) for table in (flow.MODE_WEIGHT, flow.EDGE_CAP) for m in table]
    cases = (l1, l2, l3, l5, l6, l9)
    usual, flips, inert = [c() for c in cases], [], []
    for owner, name in knobs:
        table = isinstance(owner, dict)
        value = owner[name] if table else getattr(owner, name)
        label = f"{'weight' if owner is flow.MODE_WEIGHT else 'cap'} {name}" if table else name
        same = True
        for factor in (0.5, 1.5):
            changed = tuple(x * factor for x in value) if isinstance(value, tuple) else value * factor
            owner.__setitem__(name, changed) if table else setattr(owner, name, changed)
            results = [c() for c in cases]
            same &= results == usual
            flips += [f"{label} x{factor}: {c.__name__.upper()}" for c, (ok, _) in zip(cases, results) if not ok]
        owner.__setitem__(name, value) if table else setattr(owner, name, value)
        if same:
            inert.append(label)
    print(f"L8 sensitivity, {2 * len(knobs)} one-at-a-time changes: {'FAIL' if flips else 'PASS'}")
    print(f"  flips: {', '.join(flips) or 'none'}")
    print(f"  no effect in these cases, so untested: {', '.join(inert) or 'none'}")


# --- helpers ---------------------------------------------------------------------------------

def island_world(brigades, stock, port=3, damage=0.0, tempo=1.0, sealift=1e9, lots=0.0):
    return World(REGIONS, EDGES, home={HOME: 200.0}, forces=[Force(ISLAND, brigades, tempo)], closed=NOT_FRIENDLY,
                 bases=[Base(ISLAND, port=port, stock=stock, stock_target=stock, damage=damage, lots=lots),
                        Base(HOME, port=5)],
                 sealift=sealift)


def offensive(halt_below):
    route = [AT[r] for r in ("vistula", "upper_dnieper", "oka_volga", "volga_urals")]
    world = World(REGIONS, EDGES, home={route[0]: 200.0}, forces=[Force(route[0], 10, tempo=1.6)], bases=[])
    force, entered, limits, waited, lowest = world.forces[0], [], set(), 0, 1.0
    for month in range(36):
        if len(entered) < 3:
            goal = route[len(entered) + 1]
            expected, why = forecast(world, force, goal)
            if expected >= halt_below:
                entered.append(month)
                force.region, world.held[goal] = goal, 0
            else:
                waited += 1
                limits.add(why)
        step(world)
        lowest = min(lowest, force.supply)
    return dict(entered=entered, waited=waited, limits=limits, lowest=lowest)


def largest_force(port, damage, lots=0.0, sealift=1e9):
    held = 0
    while held < 200:
        world = island_world(held + 1, stock=0, port=port, damage=damage, tempo=1.6, lots=lots, sealift=sealift)
        for _ in range(8):
            step(world)
        if world.forces[0].supply < 0.9:
            break
        held += 1
    return held


if __name__ == "__main__":
    main()
