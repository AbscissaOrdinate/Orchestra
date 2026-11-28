"""Build RESULTS tables and plots from out/*.pkl: python report.py > RESULTS_tables.md"""
import pathlib
import pickle
import numpy as np
import presets as Pr
import scenarios as S

OUT = pathlib.Path(__file__).parent / "out"


def load(name):
    f = OUT / name
    return pickle.load(open(f, "rb")) if f.exists() else None


def pct(x):
    return f"{100 * x:.2f}%"


def s1_table(o):
    ck = S.check_bands(o["stats"])
    rows = ["| Preset | Years | Coup attempts / yr | Success | Revolutions / yr | Mean duration (yr) | Elections lost | Still in start preset 2060 |",
            "|---|---|---|---|---|---|---|---|"]
    for nm, s in o["stats"].items():
        c = ck[nm]
        mark = lambda ok: "✓" if ok else "✗"
        dur = "∞" if not np.isfinite(s["duration"]) else f"{s['duration']:.0f}"
        rows.append(f"| `{nm}` | {s['years']:.0f} | {pct(s['coup_rate'])} {mark(c['coup'])} | {s['success']:.2f} {mark(c['success'])} | "
                    f"{pct(s['rev_rate'])} {mark(c['rev'])} | {dur} {mark(c['dur'])} | "
                    f"{s['lost'] / max(1, s['elections']):.2f} | {o['stay'][nm]:.2f} |")
    b = o["bounded"]
    rows.append(f"\nBoundedness: all finite = {b['finite']}; run-months with R > 0.9 = {b['R_high']:.3f}; "
                f"K pinned at 1 = {b['K_pinned']:.3f}; runs with any faction pinned |A| > 0.99 for > 120 ticks = {b['pin_runs']:.3f}. "
                f"{o['n']} runs per start preset, seed {o['seed']}.")
    return "\n".join(rows)


def s2_table(o):
    rows = ["| Arm | Regime | Turnover (5 yr) | Irregular exit | Coup attempt | Election lost | Peak unrest | Min legitimacy | Budgets blocked / yr |",
            "|---|---|---|---|---|---|---|---|---|"]
    for arm, res in o.items():
        for nm, v in res.items():
            rows.append(f"| {arm} | `{nm}` | {v['turnover']:.3f} ± {v['turnover_se']:.3f} | {v['irregular']:.3f} ± {v['irregular_se']:.3f} | "
                        f"{v['coup_att']:.3f} | {v['elec_loss']:.3f} | {v['R_peak']:.3f} | {v['L_min']:.3f} | {v['blocked']:.3f} |")
    return "\n".join(rows)


def s3_table(o):
    sw = o["sweep"]
    rhos = sorted({r for _, r in sw["grid"]})
    frs = []
    for fr, _ in sw["grid"]:
        if fr not in frs:
            frs.append(fr)
    rows = ["| Franchise (S_share) | " + " | ".join(f"ρ = {r}" for r in rhos) + " |", "|---|" + "---|" * len(rhos)]
    for fr in frs:
        cells = []
        for r in rhos:
            i = sw["grid"].index((fr, r))
            ratio = sw["d_rents"][i] / sw["d_public"][i]
            cells.append(f"{ratio:+.2f}{' R' if ratio > 1 else ''}")
        S_ = sw["S_share"][sw["grid"].index((fr, rhos[0]))]
        rows.append(f"| {fr[0]} ({S_:.3f}) | " + " | ".join(cells) + " |")
    rows.append("\nCells: survival-support gain from +0.1% of GDP as rents ÷ gain from +0.1% of GDP as public spending; R = rents win.\n")
    rows.append("| Preset | Rents ÷ public at K = 0.05 | at preset K | Spec GOV-035 expects |")
    rows.append("|---|---|---|---|")
    exp = dict(military_junta="rents", single_party="rents", personalist="rents", absolute_monarchy="rents",
               oligarchic_republic="rents", parliamentary_republic="public", presidential_republic="public",
               constitutional_monarchy="public")
    for nm in o["gov035_lowK"]:
        a = o["gov035_lowK"][nm]; b = o["gov035_default"][nm]
        rows.append(f"| `{nm}` | {a[0] / a[1]:+.2f} | {b[0] / b[1]:+.2f} | {exp.get(nm, '—')} |")
    return "\n".join(rows)


def s4_table(o):
    rows = ["| Case | Vetoing institutions | Reform | D | Ratified | Vetoed | Stalled | Decree | Median months to ratify | Irregular exit in window |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for case, res in o.items():
        for (k, step), v in res.items():
            t = "—" if not np.isfinite(v["t_ratify"]) else f"{v['t_ratify']:.0f}"
            rows.append(f"| {case} | {k} | {step} | {v['D']:.2f} | {v['ratified']:.3f} | {v['veto']:.3f} | {v['stall']:.3f} | "
                        f"{v['decree']:.3f} | {t} | {v['irregular']:.3f} |")
    return "\n".join(rows)


def s6_table(o):
    rows = ["| Regime | Coup attempt (war → peace) | Coup success | Election lost | Mean legitimacy |", "|---|---|---|---|---|"]
    names = sorted({k[0] for k in o})
    for nm in names:
        w, p = o[(nm, "war")], o[(nm, "peace")]
        rows.append(f"| `{nm}` | {w['coup']:.3f} vs {p['coup']:.3f} | {w['coup_ok']:.3f} vs {p['coup_ok']:.3f} | "
                    f"{w['elec_loss']:.3f} vs {p['elec_loss']:.3f} | {w['L']:.3f} vs {p['L']:.3f} |")
    return "\n".join(rows)


def s7_table(macro, s1):
    rows = ["| Preset | Coup attempts / yr, high fidelity | macro (fit seed) | macro (validation seed) | Revolutions / yr high → macro (val.) |",
            "|---|---|---|---|---|"]
    for nm in Pr.HIGH_FI:
        h = s1["stats"][nm]; f = macro["fit"][nm]; v = macro["val"][nm]
        rows.append(f"| `{nm}` | {pct(h['coup_rate'])} | {pct(f['coup_rate'])} | {pct(v['coup_rate'])} | {pct(h['rev_rate'])} → {pct(v['rev_rate'])} |")
    return "\n".join(rows)


def s9_text(o):
    sec = o["security"]
    lines = [f"- Budget block rate on random ±1%-of-GDP proposals: " + ", ".join(f"`{k}` {v:.3f}" for k, v in o["blocks"].items()),
             f"- GOV-063 acceptance with 0–3 budget-vetoing institutions: " + ", ".join(f"{a:.3f}" for a in o["gov063"]),
             f"- Junta security weight: " + "; ".join(f"{w}: coup attempts {pct(v['coup_rate'])}/yr, coup share of irregular exits {v['coup_share']:.2f} ({v['coup_ok']} coups, {v['rev_ok']} revolutions)" for w, v in sec.items()),
             f"- Spoils ramp: largest monthly fall in K {o['spoils']['max_drop']:.4f} (bound 1/τ_K = {o['spoils']['bound']:.4f}); K at the 20-year peak {o['spoils']['K'][239]:.3f}; 10 years after the target returns to 0: K {o['spoils']['K'][-1]:.3f} vs floor {o['spoils']['floor'][-1]:.3f}",
             "- Unity after 36 months (single party): " + "; ".join(f"press {'free' if p == 0 else 'censored'} intensity {k}: L {v['L']:.3f}, R {v['R']:.3f}" for (p, k), v in o["unity"].items() if k in (0, 3))]
    return "\n".join(lines)


def plots():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    s3 = load("S3_s3.pkl")
    if s3:
        sw = s3["sweep"]
        rhos = sorted({r for _, r in sw["grid"]}); frs = []
        for fr, _ in sw["grid"]:
            if fr not in frs:
                frs.append(fr)
        fig, ax = plt.subplots(figsize=(6.5, 3.2))
        for fr in frs:
            ratio = [sw["d_rents"][sw["grid"].index((fr, r))] / sw["d_public"][sw["grid"].index((fr, r))] for r in rhos]
            S_ = sw["S_share"][sw["grid"].index((fr, rhos[0]))]
            ax.plot(rhos, ratio, marker="o", label=f"{fr[0]} (S = {S_:.3f})")
        ax.axhline(1, color="0.5", lw=0.8, ls="--"); ax.set_xscale("log")
        ax.set_xlabel("coalition share ρ = W/S"); ax.set_ylabel("rents ÷ public goods\n(survival-support gain)")
        ax.legend(frameon=False, fontsize=8); ax.set_title("S3 selectorate sweep: rents win above the dashed line", fontsize=9)
        fig.tight_layout(); fig.savefig(OUT / "s3_selectorate.png", dpi=130)
    s2 = load("S2_s2.pkl")
    if s2:
        fig, ax = plt.subplots(figsize=(6.5, 3.0))
        arms = list(s2); x = np.arange(len(arms))
        for j, nm in enumerate(("oligarchic_republic", "parliamentary_republic")):
            ax.bar(x + 0.2 * (2 * j - 1), [s2[a][nm]["irregular"] for a in arms], 0.4,
                   yerr=[2 * s2[a][nm]["irregular_se"] for a in arms], label=nm)
        ax.set_xticks(x, arms, fontsize=8); ax.set_ylabel("P(coup or revolution\nwithin 5 years)")
        ax.legend(frameon=False, fontsize=8); ax.set_title("S2 fiscal squeeze (1965–70): irregular exits, ±2 SE", fontsize=9)
        fig.tight_layout(); fig.savefig(OUT / "s2_squeeze.png", dpi=130)


if __name__ == "__main__":
    for title, name, fn in (("S1 baseline", "S1_s1.pkl", s1_table), ("S2 fiscal squeeze", "S2_s2.pkl", s2_table),
                            ("S3 selectorate", "S3_s3.pkl", s3_table), ("S4 reform", "S4_s4.pkl", s4_table),
                            ("S6 war", "S6_s6.pkl", s6_table)):
        o = load(name)
        if o is not None:
            print(f"### {title}\n\n{fn(o)}\n")
    m, s1 = load("S7_cal.pkl"), load("S1_s1.pkl")
    if m and s1:
        print(f"### S7 macro tier\n\n{s7_table(m, s1)}\n")
    o = load("S9_s9.pkl")
    if o:
        print(f"### S9 institutions and programs\n\n{s9_text(o)}\n")
    plots()
