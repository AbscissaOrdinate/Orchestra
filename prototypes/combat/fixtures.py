"""Reproduce every [V: computed] fixture cited in docs/specs/WS-07-combat.md.

Run: python fixtures.py
"""
import numpy as np
from scipy.stats import norm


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


if __name__ == "__main__":
    main()
