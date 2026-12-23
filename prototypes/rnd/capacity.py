"""Tooled line capacity and shipyard tonnage (P-05-R11 to R13). Run: python prototypes/rnd/capacity.py
Every number quoted in docs/proposals/P-05-R11-R13_production_capacity.md is printed or asserted here."""
import math

TOOL = 6.0        # tooling cost per unit/month of capacity, in first-unit costs (WS-05 4.7.2)
IDLE = 0.0025     # monthly upkeep of idle capacity, share of its tooling cost [D]
YARD = [10e3, 40e3, 120e3, 300e3, 600e3]   # concurrent tonnes by Shipyard level (WS-11 4.10.1)
MUNITIONS_LEAD = 24  # months (P-05-R13; 155 mm took about four years to go from 14,000 to 36,000 a month)
BUILD_SHARE = 0.6   # share of a ship's lead time spent in the building dock; the rest is long-lead material [D]


def main():
    # C1: with no spare capacity ordered, a new line behaves as WS-05 4.7.2 does today
    out, spend, _ = run(months=30, kappa=0, orders={0: (4, None)}, lead=12)
    assert out[:12] == [0] * 12 and out[12:] == [4] * 18
    close(sum(spend), TOOL * 100 * 4)
    # C2: surge from 10 to 30 a month, cold vs. with spare capacity bought in peacetime
    cold, bill, _ = run(36, 10, {0: (30, None)}, MUNITIONS_LEAD)
    warm = run(36, 30, {0: (30, None)}, MUNITIONS_LEAD)[0]
    print(f"C2 units in 36 months: cold {sum(cold):.0f}, warm {sum(warm):.0f}; cold reaches 30 in month {cold.index(30)}")
    assert (sum(cold), sum(warm), cold.index(30)) == (600, 1080, 24)
    print(f"C2 tooling for +20: {TOOL * 20:.0f} first-unit costs; idle upkeep {IDLE * TOOL * 20 * 12:.1f} a year")
    close(sum(bill), TOOL * 100 * 20)
    # C3: the industrial base (fill rate) and the firm (competence) set the ramp
    for name, fill, comp, months in (("base full, phi 0.5", 0.5, 1, 48), ("weak firm, c 0.5", 1, 0.5, 34), ("strong firm, c 1.5", 1, 1.5, 20)):
        done = run(60, 10, {0: (30, None)}, MUNITIONS_LEAD, fill, comp)[2]
        print(f"C3 {name}: tooled after {done} months (reference {MUNITIONS_LEAD})")
        assert done == months
    # C4: re-ordering a huge target and then cutting it can't beat the delay
    trick = run(36, 10, {0: (300, None), 6: (30, 30)}, MUNITIONS_LEAD)[0]
    assert trick[:MUNITIONS_LEAD] == [10] * MUNITIONS_LEAD
    # C5: two 0.1/month lines of 8,000 t hulls share a level-2 yard
    lines = [(0.1, 8000)] * 2
    share = yard_share(lines, YARD[1])
    assert math.isclose(share, 0.713, abs_tol=1e-3)
    print(f"C5 lead {ship_lead(8000):.1f} months ({BUILD_SHARE * ship_lead(8000):.1f} in the dock), load {load(lines):,.0f} t, share {share:.3f}, {sum(r for r, _ in lines) * share * 12:.2f} ships a year")
    close(load([(r * share, m) for r, m in lines]), YARD[1])
    print(f"C5 one line {load(lines[:1]):,.0f} t, share {yard_share(lines[:1], YARD[1]):.3f}; both at level 3: {yard_share(lines, YARD[2]):.3f}; level 2 at 50% damage: {yard_share(lines, YARD[1] / 2):.3f}")
    # C6: ship lead times, today's formula against the proposed one
    for name, mass in (("frigate", 3000), ("destroyer", 9000), ("SSBN", 20800), ("Forrestal", 82000), ("carrier", 100000)):
        print(f"C6 {name:9} {mass:7,} t: old {36 + 0.004 * mass:5.0f}, new {ship_lead(mass):5.1f} months, {BUILD_SHARE * ship_lead(mass):4.1f} in the dock")
    print(f"C6 carrier every 5 years: old {100e3 * 436 / 60:,.0f} t, new {load([(1 / 60, 100e3)]):,.0f} t; largest yard {YARD[4]:,.0f} t")


def run(months, kappa, orders, lead, fill=1.0, comp=1.0, c1=100.0):
    """orders: {month: (rate, capacity or None)}. Returns output, tooling spend, month the last tranche arrives."""
    rate, tranches, out, spend, done = kappa, [], [], [], None
    for t in range(months):
        if t in orders:
            rate, want = orders[t]
            planned = kappa + sum(size for size, _ in tranches)
            target = max(rate, planned if want is None else want)
            if target > planned:
                tranches.append([target - planned, lead])
            cut = planned - target
            while cut > 0 and tranches:              # cancel the newest tranches first, no refund
                take = min(cut, tranches[-1][0])
                tranches[-1][0] -= take
                cut -= take
                if tranches[-1][0] == 0:
                    tranches.pop()
            kappa -= max(cut, 0)
        out.append(min(rate, kappa) * fill)
        step = fill * math.sqrt(comp)
        spend.append(sum(TOOL * c1 * size * min(step, left) / lead for size, left in tranches))
        tranches = [[size, left - step] for size, left in tranches]
        arrived = sum(size for size, left in tranches if left <= 1e-9)
        if arrived:
            kappa, done = kappa + arrived, t + 1
        tranches = [x for x in tranches if x[1] > 1e-9]
    return out, spend, done


def ship_lead(mass):
    return 45 + 0.15 * math.sqrt(mass)


def load(lines):
    """Tonnes in the building dock: rate x building time x hull tonnes (Little's law)."""
    return sum(rate * BUILD_SHARE * ship_lead(mass) * mass for rate, mass in lines)


def yard_share(lines, capacity):
    return min(1.0, capacity / load(lines))


def close(a, b):
    assert math.isclose(a, b, rel_tol=1e-9), (a, b)


if __name__ == "__main__":
    main()
