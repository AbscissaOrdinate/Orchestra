"""Markdown tables for the coupled reruns: python coupled_report.py >> RESULTS.md (reads out/coupled_*.pkl)."""
import pathlib
import pickle
import numpy as np
import scenarios as S

OUT = pathlib.Path(__file__).parent / "out"
REG = ("oligarchic_republic", "parliamentary_republic")


def main():
    res = pickle.load(open(OUT / "coupled_s2.pkl", "rb"))
    big = OUT / "coupled_s2_n600_s12.pkl"
    big = pickle.load(open(big, "rb")) if big.exists() else {}
    print("### S2 fiscal squeeze, coupled (seed 2, 200 runs per regime" + (" + seed 12, 600 runs" if big else "") + ")\n")
    print("| Arm | Regime | Turnover (5 yr) | Irregular exit | Coup attempt | Election lost | Peak unrest | Min legitimacy | Budgets blocked / yr |")
    print("|---|---|---|---|---|---|---|---|---|")
    for arm in list(S.ARMS) + ["none"]:
        for nm in REG:
            r = pool(res[f"S2:{arm}"][nm], big.get(arm, {}).get(nm), 200, 600)
            print(f"| {arm} | `{nm}` | {r['turnover']:.3f} ± {r['turnover_se']:.3f} | {r['irregular']:.3f} ± {r['irregular_se']:.3f} | "
                  f"{r['coup_att']:.3f} | {r['elec_loss']:.3f} | {r['R_peak']:.3f} | {r['L_min']:.3f} | {r['blocked']:.3f} |")
    print("\n| Arm | Irregular-exit gap (oligarchy − democracy) / SE | Turnover gap (democracy − oligarchy) / SE |\n|---|---|---|")
    for arm in S.ARMS:
        o, d = (pool(res[f"S2:{arm}"][nm], big.get(arm, {}).get(nm), 200, 600) for nm in REG)
        zi = (o["irregular"] - d["irregular"]) / np.hypot(o["irregular_se"], d["irregular_se"])
        zt = (d["turnover"] - o["turnover"]) / np.hypot(o["turnover_se"], d["turnover_se"])
        print(f"| {arm} | {zi:+.1f} | {zt:+.1f} |")
    print("\n### S5 inequality drift, coupled (seed 5, 100 runs per regime, 1955–2005)\n")
    print("| Regime | Run | Top-10% income share 2005 | Top-10% wealth share 2005 | Gini (disposable) | Top/bottom-half income | "
          "Top-faction clout 1955 → 2005 | Labor A | Rural A | Revolutions / yr | Irregular exit (50 yr) |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for nm in REG:
        for lab in ("drift", "flat"):
            r = res["S5"][(nm, lab)]
            print(f"| `{nm}` | {lab} | {r['y_top10_end']:.3f} | {r['w_top10_end']:.3f} | {r['gini_post_end']:.3f} | "
                  f"{r['top_bot_ratio_start']:.1f} → {r['top_bot_ratio_end']:.1f} | {r['clout_top_start']:.3f} → {r['clout_top_end']:.3f} | "
                  f"{r['A_labor']:+.2f} | {r['A_rural']:+.2f} | {100 * r['rev_rate']:.2f}% | {r['irregular']:.2f} |")
    print("\n### G-24 recheck: inflation incidence (seed 55, 100 runs per regime, cost push 1970–79)\n")
    print("| Regime | Run | Mean inflation | Creditor A (Industrialists, Landowners) | Debtor A (Labor, Rural) | Mean unrest | "
          "Coup attempts / yr | Incumbent lost an election |")
    print("|---|---|---|---|---|---|---|---|")
    for nm in REG:
        for lab in ("incidence", "no_incidence", "no_shock"):
            r = res["S5_inflation"][(nm, lab)]
            print(f"| `{nm}` | {lab} | {100 * r['infl']:.1f}% | {r['A_creditor']:+.3f} | {r['A_debtor']:+.3f} | {r['R_mean']:.3f} | "
                  f"{100 * r['coup']:.2f}% | {r['elec_lost']:.2f} |")
    print("\n### 1955–2060 boundedness, coupled (seed 101, 50 runs per preset)\n")
    print("| Preset | Finite | Coup attempts / yr | Revolutions / yr | Run-months R > 0.9 | Runs pinned > 120 ticks | Still in start preset 2060 |")
    print("|---|---|---|---|---|---|---|")
    for nm in REG:
        r = res["S1_long"][nm]
        print(f"| `{nm}` | {r['finite']} | {100 * r['coup']:.2f}% | {100 * r['rev']:.2f}% | {r['R_high']:.3f} | {r['pin']:.2f} | {r['still']:.2f} |")


def pool(a, b, na, nb):
    """Pool two independent batches (run-weighted means; binomial SE on the pooled share)."""
    if b is None:
        return a
    out = {k: (na * a[k] + nb * b[k]) / (na + nb) for k in a if not k.endswith("_se")}
    for k in ("turnover", "irregular"):
        out[k + "_se"] = np.sqrt(out[k] * (1 - out[k]) / (na + nb))
    return out


if __name__ == "__main__":
    main()
