"""WS-03 §3.5 wealth calibration (M2(a) P1): exact marginal fits and the joint income-wealth fit.

Run: python calib_wealth.py   (≈ 1 min). Uses the panel code itself, so the numbers are what the game uses.
Data, all [V] (spec §3.5 table): Fed DFA 2026Q2 and WIR2022 Algeria wealth shares; SCF 2022 mean net worth
by percentile of usual income; WIR US income top shares.
v0.2 of this script used a midpoint grid, which under-counts the heavy tail (finding F-2); the v0.2 numbers
quoted in spec v0.2-v0.5 (linear rule 0.61, copula 0.34) came from that version and are kept in git history.
"""
import numpy as np
from scipy.optimize import minimize
import panel
from params import P, SCF_2022, WEALTH_TARGETS

CALIB_COUNTS = panel.GROUP_COUNTS * 4          # 131,072 households: converged reference for fitting (finding F-4)


def main():
    for name in ("US_DFA_2026", "ALGERIA_WIR2022"):
        t = WEALTH_TARGETS[name]
        s, a, p0 = panel.fit_wealth3(t["top10"], t["bot50"], t["top1"])
        print(f"{name}: sigma_w={s:.3f} alpha_w={a:.3f} p0={p0:.3f}")
    sc_a = panel.lattice_generator_quick(int(CALIB_COUNTS.sum()), 3000)
    w = panel.start_groups(P)
    best = min((minimize(loss, x0, args=(w, sc_a), method="Nelder-Mead",
                         options=dict(xatol=2e-3, fatol=1e-7, maxiter=250))
                for x0 in ([0.74, 1.51, 0.30], [0.9, 1.8, 0.2])), key=lambda o: o.fun)
    g, inc = joint(best.x, w, sc_a)
    print(f"joint fit: sigma_L={best.x[0]:.3f} alpha_L={best.x[1]:.3f} rho_LW={best.x[2]:.3f}")
    print("  wealth by income group / mean:", np.round(g, 3), " SCF 2022:", np.round(SCF_2022, 3),
          f" log RMSE {np.sqrt(np.mean(np.log(g / SCF_2022) ** 2)):.3f}")
    print(f"  total-income top10 {inc[0]:.3f}, top1 {inc[1]:.3f}  (US ~0.47, ~0.20)")


# ---------------- helpers ----------------
def joint(x, w, a):
    q = dict(P)
    q.update(sigma_L=x[0], alpha_L=x[1], rho_LW=x[2])
    hh = panel.build_panel(q, w, sc=panel.scores(q, a=a, counts=CALIB_COUNTS))
    return panel.scf_groups(hh), panel.income_shares(hh)


def loss(x, w, a):
    if not (0.3 < x[0] < 1.5 and 1.5 <= x[1] < 4 and -0.5 < x[2] < 0.95):   # alpha_L floor 1.5 (finding F-3)
        return 1e3
    g, inc = joint(x, w, a)
    return np.mean(np.log(g / SCF_2022) ** 2) + 4 * (np.log(inc[0] / 0.47) ** 2 + np.log(inc[1] / 0.20) ** 2)


if __name__ == "__main__":
    main()
