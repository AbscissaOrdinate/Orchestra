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
    """Ten brigades attack along three regions; they advance when forecast supply is at least 0.6.

    The forecast is then tested against a surprise: air interdiction takes 10% of supplies entering each region."""
    calm, raided = offensive(0.0), offensive(0.1)
    stalls = calm["waited"] > 0 and calm["limits"] == {"trucks"}
    reaches = len(calm["entered"]) == 3
    slower = raided["entered"][-1] >= calm["entered"][-1] if len(raided["entered"]) == 3 else True
    return stalls and reaches and slower and raided["error"] <= 0.15, [
        f"{name}: enters regions in months {run['entered']}, waits {run['waited']} months for {', '.join(run['limits'])};"
        f" forecast error {run['error']:.0%}" for name, run in (("undisturbed", calm), ("raided", raided))]


def l3():
    """Largest attacking force that can be held at y >= 0.9 on the island: beach, level-3 port, bombed port."""
    held = {name: largest_force(port, damage) for name, port, damage in
            (("beach", 0, 0.0), ("port", 3, 0.0), ("bombed port", 3, 0.7))}
    passed = held["port"] >= 2 * held["beach"] and held["bombed port"] <= 0.5 * held["port"]
    return passed, [", ".join(f"{k} {v} brigades" for k, v in held.items())]


def l5():
    """Move 6 heavy brigades to a theater that already sustains 6, for three sizes of sealift pool."""
    closure, floor = {}, {}
    for sp in (8, 12, 24):
        world = island_world(brigades=6, stock=0, sealift=sp * SEA_KM)
        world.moves = [[0, ISLAND, 6 * campaign.MOVE_SP]]
        months, lowest = 0, 1.0
        while world.moves[0][2] > 1e-6 and months < 36:
            step(world)
            months, lowest = months + 1, min(lowest, world.forces[0].supply)
        closure[sp], floor[sp] = months, lowest
    passed = closure[8] > closure[12] > closure[24] and min(floor.values()) >= 0.9
    return passed, [f"sealift for {sp} SP: closed in {closure[sp]} months, lowest y of the first 6 {floor[sp]:.2f}"
                    for sp in closure]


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
    return 5 <= delay <= 7, [f"y below 0.5 in month {broke[0]} without a stockpile, {broke[6]} with; delay {delay} months"]


def l9():
    """An ally with too little sealift fights on the island; a partner pledges a share of its lift."""
    lines, ally_supply, partner_supply = [], [], []
    for share in (0.0, 0.25, 0.5):
        ally = island_world(brigades=8, stock=0, sealift=4 * SEA_KM)
        partner = island_world(brigades=8, stock=0, sealift=12 * SEA_KM)
        total = ally.sealift + partner.sealift
        pledge_lift(partner, ally, share)
        assert abs(ally.sealift + partner.sealift - total) < 1e-6
        for _ in range(12):
            step(ally)
            step(partner)
        ally_supply.append(ally.forces[0].supply)
        partner_supply.append(partner.forces[0].supply)
        lines.append(f"pledge {share:.0%}: ally y {ally_supply[-1]:.2f}, partner's own y {partner_supply[-1]:.2f}")
    passed = ally_supply[0] < ally_supply[1] < ally_supply[2] and partner_supply[1] > 0.95 > partner_supply[2]
    return passed, lines


def l8():
    """Does any L1-L3 result flip when one constant moves by half?"""
    knobs = [(flow, "SCARCITY"), (flow, "TRUCK_REACH_KM"), (flow, "MIN_YIELD"), (campaign, "RAIL_MONTHS"),
             (campaign, "PORT_CAP"), (campaign, "SUPPLY_TAU")]
    knobs += [(flow.MODE_WEIGHT, m) for m in ("Land", "SeaLane", "Air")]
    flips = []
    for owner, name in knobs:
        table = isinstance(owner, dict)
        value = owner[name] if table else getattr(owner, name)
        for factor in (0.5, 1.5):
            changed = tuple(x * factor for x in value) if isinstance(value, tuple) else value * factor
            owner.__setitem__(name, changed) if table else setattr(owner, name, changed)
            flips += [f"{name} x{factor}: {c.__name__.upper()}" for c in (l1, l2, l3) if not c()[0]]
        owner.__setitem__(name, value) if table else setattr(owner, name, value)
    print(f"L8 sensitivity: {2 * len(knobs)} one-at-a-time changes; flips: {', '.join(flips) or 'none'}")


# --- helpers ---------------------------------------------------------------------------------

def island_world(brigades, stock, port=3, damage=0.0, tempo=1.0, sealift=1e9):
    return World(REGIONS, EDGES, home={HOME: 200.0}, forces=[Force(ISLAND, brigades, tempo)], closed=NOT_FRIENDLY,
                 bases=[Base(ISLAND, port=port, stock=stock, stock_target=stock, damage=damage), Base(HOME, port=5)],
                 sealift=sealift)


def offensive(raid_loss):
    route = [AT[r] for r in ("vistula", "upper_dnieper", "oka_volga", "volga_urals")]
    world = World(REGIONS, EDGES, home={route[0]: 200.0}, forces=[Force(route[0], 10, tempo=1.6)], bases=[])
    force, entered, limits, error, waited = world.forces[0], [], set(), 0.0, 0
    for month in range(36):
        if len(entered) < 3:
            goal = route[len(entered) + 1]
            expected, why = forecast(world, force, goal)
            if expected >= 0.6:
                entered.append(month)
                force.region, world.held[goal] = goal, 0
                world.loss[goal, "land"] = raid_loss
                got = step(world)["got"][0] / force.need
                error = max(error, abs(got - expected) / expected)
                continue
            waited += 1
            limits.add(why)
        step(world)
    return dict(entered=entered, waited=waited, limits=limits, error=error)


def largest_force(port, damage):
    held = 0
    while held < 200:
        world = island_world(held + 1, stock=0, port=port, damage=damage, tempo=1.6)
        for _ in range(8):
            step(world)
        if world.forces[0].supply < 0.9:
            break
        held += 1
    return held


if __name__ == "__main__":
    main()
