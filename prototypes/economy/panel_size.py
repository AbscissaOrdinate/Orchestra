"""WS-03 §3.5 household-panel size study (M2(a) P1 design: group-stratified wealth, labor-tail strata, exact cells).

Compares panels of 8,192 to 131,072 households against a 524,288-household reference. Run: python panel_size.py
The v0.3 study (Sobol, score oversampling) is superseded; see finding F-4.
"""
import numpy as np
import panel
from params import P


def main():
    w = panel.start_groups(P)
    ref = build(w, 64)
    print(" H        | worst bin-wealth err | top-1% income share err | top-bracket base err")
    for mult in (1, 4, 16):
        h = build(w, mult)
        n = int(panel.GROUP_COUNTS.sum() * mult / 4)
        print(f"{n:8d}  | {np.max(np.abs(bin_wealth(h) / bin_wealth(ref) - 1)):19.1%} | "
              f"{abs(panel.income_shares(h)[1] - panel.income_shares(ref)[1]):23.4f} | {abs(base(h) / base(ref) - 1):19.1%}")


# ---------------- helpers ----------------
def build(w, mult):
    """mult = 1 is 8,192 households (a quarter of the game panel); 4 is the game panel; 64 the reference."""
    counts = (panel.GROUP_COUNTS * mult) // 4
    n = int(counts.sum())
    a = panel.LATTICE_A if mult == 4 else panel.lattice_generator_quick(n, 3000)
    return panel.build_panel(P, w, sc=panel.scores(P, a=a, counts=counts))


def bin_wealth(h):
    return np.bincount(h["bin"], h["wt"] * h["w"], 20) / np.bincount(h["bin"], h["wt"], 20)


def base(h):
    o = np.argsort(h["y"], kind="stable")
    cw = np.cumsum(h["wt"][o])
    thr = h["y"][o][np.argmax(cw > 0.99)]
    return h["wt"] @ np.maximum(h["y"] - thr, 0) / (h["wt"] @ h["y"])


if __name__ == "__main__":
    main()
