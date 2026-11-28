"""Reproduce every [V: computed] fixture cited in docs/specs/WS-07-combat.md.

Run from the repo root: python prototypes/combat/fixtures.py
"""
import re

import numpy as np
from scipy.spatial import SphericalVoronoi
from scipy.stats import norm

EARTH_R = 6371.0
SEA = ("Ocean", "Littoral", "IceSea")


def main():
    # §3.3 supply coefficient g(y)
    for y in (0.25, 1.0, 1.5, 2.0):
        print(f"g({y}) = {g(y):.6f}")

    # §4.9 Armstrong degenerate config: A 4 ships x 4 missiles, p 0.7; B 3 ships x 3 interceptors, p_z 0.6; staying 2
    n_off, p_off, n_int, p_int, staying, ships = 16, 0.7, 9, 0.6, 2.0, 3
    mean_net = n_off * p_off - n_int * p_int
    var_net = n_off * p_off * (1 - p_off) + n_int * p_int * (1 - p_int)
    killed = clip_normal_mean(mean_net / staying, var_net / staying**2, 0.0, ships)
    print(f"forecast survivors (moments) = {ships - killed:.4f}")
    print(f"naive mean-field survivors   = {ships - min(ships, max(0.0, mean_net / staying)):.4f}")

    rng = np.random.default_rng(1)
    trials = 200_000
    net = np.maximum(0, rng.binomial(n_off, p_off, trials) - rng.binomial(n_int, p_int, trials))
    survivors = ships - np.minimum(ships, net / staying)  # continuous damage, as in the kernel
    print(f"MC survivors mean {survivors.mean():.3f}, SD {survivors.std():.3f}, P(wipe) {(survivors <= 0).mean():.3f}")

    # §4.2.4 detection
    print(f"surface detect (S=2, sig=1, lam=0.5)   = {p_detect(0.5, 2.0, 1.0):.5f}")
    print(f"subsurface detect (S=2, sig=0.25, 0.02) = {p_detect(0.02, 2.0, 0.25):.5f}")

    # §4.10 macro reduced form
    loss_a, loss_b = macro_losses(200.0, 100.0, 2.0, 0.02)
    p_land = 200.0**2 / (200.0**2 + 100.0**2)
    print(f"macro l_A = {loss_a:.6f}, l_B = {loss_b:.6f}, advance p = {0.25 * max(0.0, 2 * p_land - 1):.4f}")

    # §4.4 item 5: region sizes and layer coverage on the WS-08a map
    ids, radius, sea, edge_km = region_sizes("content/maps/earth")
    for name, mask in (("land", ~sea), ("sea", sea)):
        r = radius[mask]
        print(f"{name}: equivalent radius min {r.min():.0f}, median {np.median(r):.0f}, max {r.max():.0f} km")
    for reach in (40, 250, 1200):
        cover = np.minimum(1.0, (reach / radius[~sea]) ** 2)
        print(f"layer reach {reach} km covers {np.median(cover):.3f} of a median land region")
    print("land/strait edges <= 1200 km: %.2f, <= 2500 km: %.2f" % ((edge_km <= 1200).mean(), (edge_km <= 2500).mean()))

    # §4.2.9 operational subgrid: n per region at L_sub = 400 km, and the radar horizon
    side = np.sqrt(np.pi) * radius
    n = np.clip(np.round(side / 400.0), 1, 3).astype(int)
    for k in (1, 2, 3):
        cell = side[n == k] / k
        print(f"n = {k}: {np.sum(n == k)} regions, sub-cell side {cell.min():.0f}-{cell.max():.0f} km")
    print(f"radar horizon, 25 m antenna vs 5 m target: {4.12 * (np.sqrt(25) + np.sqrt(5)):.1f} km")


# ---- helpers ----

def g(y):
    """Lanchester fire-rate coefficient from supply ratio y (WS-11 §3.5)."""
    return min(y, 1.0) + 0.05 * (1 - np.exp(-max(0.0, y - 1) / 0.5))


def clip_normal_mean(mu, var, lo, hi):
    """E[clip(X, lo, hi)] for X ~ N(mu, var)."""
    sd = np.sqrt(var)
    a, b = (lo - mu) / sd, (hi - mu) / sd
    return (lo * norm.cdf(a) + hi * norm.sf(b)
            + mu * (norm.cdf(b) - norm.cdf(a)) + sd * (norm.pdf(a) - norm.pdf(b)))


def p_detect(lam, effort, signature, sig_floor=0.01):
    """Search-draw detection probability (spec §4.2.4)."""
    return 1 - np.exp(-lam * effort / max(signature, sig_floor))


def macro_losses(index_a, index_b, k, lam):
    """Per-tick loss fractions of sides A and B in one domain (spec §4.10)."""
    w_a, w_b = index_a**k, index_b**k
    return lam * w_b / (w_a + w_b), lam * w_a / (w_a + w_b)


def region_sizes(map_dir):
    """Equivalent radius (km) of each region's spherical Voronoi cell, sea mask, and land/strait edge lengths."""
    text = open(f"{map_dir}/regions.ron").read()
    rows = re.findall(r'Region\(id: "([^"]+)", name: "[^"]+", lat: ([-\d.]+), lon: ([-\d.]+), terrain: (\w+)', text)
    lat = np.radians([float(r[1]) for r in rows])
    lon = np.radians([float(r[2]) for r in rows])
    points = np.c_[np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)]
    area = SphericalVoronoi(points, radius=1.0).calculate_areas() * EARTH_R**2
    sea = np.array([r[3] in SEA for r in rows])
    edges = re.findall(r'RegionEdge\(kind: (\w+), cost: (\d+)', open(f"{map_dir}/edges.ron").read())
    edge_km = np.array([int(c) for k, c in edges if k in ("Land", "Strait")])
    return [r[0] for r in rows], np.sqrt(area / np.pi), sea, edge_km


if __name__ == "__main__":
    main()
