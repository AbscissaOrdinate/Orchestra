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


# ---------- v0.8 (#291): S1 v0.8 statistics, S11, S12–S16 and the GOV-108 orderings
def s1_v08_table(o):
    rows = ["| Preset | Q_C | M | N_eff | Negative majority (share of months) | No-confidence / yr |", "|---|---|---|---|---|---|"]
    for nm, v in o["v08"].items():
        rows.append(f"| `{nm}` | {v['Q_C']:.2f} | {v['M']:.2f} | {v['N_eff']:.2f} | {v['negmaj']:.3f} | {v['no_conf']:.3f} |")
    b = o["bounded"]
    rows.append(f"\nMean M over the batch {b['M_mean']:.3f} (m₀ = 0.716); largest |ideal| over every run and tick {b['ideal_absmax']:.3f}. "
                "Notifications per polity-year: " + ", ".join(f"`{k}` {v:.3f}" for k, v in o["notes"].items()))
    return "\n".join(rows)


def s11_table(o):
    rows = ["| Federal preset | Coup attempts / yr | Revolutions / yr | Still in preset 2060 |", "|---|---|---|---|"]
    for nm, v in o["base"].items():
        rows.append(f"| `{nm}` | {pct(v['coup_rate'])} | {pct(v['rev_rate'])} | {v['stay']:.2f} |")
    rows.append("\n| Reform (θ_r 0.35, 1 veto) | Unitary ratified | Federal ratified |\n|---|---|---|")
    for key in o["unitary"]:
        rows.append(f"| {key[1]} | {o['unitary'][key]['ratified']:.3f} | {o['federal'][key]['ratified']:.3f} |")
    return "\n".join(rows)


def ms(v):
    v = np.asarray(v, float)
    return float(v.mean()), float(v.std(ddof=1) / np.sqrt(len(v)))


def order(name, a, b, sign=1, required=True, finding=None):
    """Ordering a > b (sign 1) or a < b (sign −1) at > 3 SE; a, b are per-run arrays or (mean, se)."""
    (ma, sa), (mb, sb) = (x if isinstance(x, tuple) else ms(x) for x in (a, b))
    z = sign * (ma - mb) / max(np.hypot(sa, sb), 1e-12)
    return name, dict(a=ma, b=mb, se=float(np.hypot(sa, sb)), z=float(z), pass_=bool(z > 3), required=required, finding=finding)


def v08_orderings():
    """GOV-108 orderings from out/S12–S16 pickles. Variant 'lit' is the approved spec; 'cand' adds the G-36 candidate."""
    res, tables = {}, []
    s12 = load("S12_s12.pkl")
    if s12:
        Qs = sorted({k[1] for k in s12})
        t = ["| Preset | Rate / yr | " + " | ".join(f"Q = {q}" for q in Qs) + " |", "|---|---|" + "---|" * len(Qs)]
        for nm in sorted({k[0] for k in s12}):
            for m in ("departure", "revolution", "no_confidence"):
                t.append(f"| `{nm}` | {m} | " + " | ".join(f"{s12[(nm, q)][m][0]:.4f} ± {s12[(nm, q)][m][1]:.4f}" for q in Qs) + " |")
        tables.append("### S12 cohesion sweep (stub, Q forced)\n\n" + "\n".join(t))
        for nm in ("parliamentary_republic", "oligarchic_republic"):
            res.update([order(f"S12 {nm}: departures fall with Q (Q 0 > Q 1)", s12[(nm, 0.0)]["departure"], s12[(nm, 1.0)]["departure"]),
                        order(f"S12 {nm}: no-confidence rises with Q (Q 1 > Q 0)", s12[(nm, 1.0)]["no_confidence"], s12[(nm, 0.0)]["no_confidence"])])
        res.update([order("S12 single_party: revolutions rise with Q (Q 1 > Q 0)", s12[("single_party", 1.0)]["revolution"],
                          s12[("single_party", 0.0)]["revolution"])])
        for nm, m, sign in (("parliamentary_republic", "departure", -1), ("oligarchic_republic", "departure", -1),
                            ("parliamentary_republic", "no_confidence", 1), ("oligarchic_republic", "no_confidence", 1),
                            ("single_party", "revolution", 1)):
            zs = [-sign * (s12[(nm, b)][m][0] - s12[(nm, a)][m][0]) / max(np.hypot(s12[(nm, a)][m][1], s12[(nm, b)][m][1]), 1e-12)
                  for a, b in zip(Qs[:-1], Qs[1:])]
            res[f"S12 {nm}: {m} monotone over all 5 Q levels (largest adjacent reversal, z)"] = dict(
                a=float(max(zs)), b=3.0, z=float(max(zs)), pass_=bool(max(zs) < 3), required=True, finding=None)
    for var in ("lit", "cand"):
        sfx = "" if var == "lit" else "_cand"
        req = var == "lit"
        s13, s14, s15, s16 = (load(f"S{k}_s{k}{sfx}.pkl") for k in (13, 14, 15, 16))
        if s13:
            c, r = s13["crisis"], s13["recession"]
            tables.append(f"### S13 crisis vs. recession ({var})\n\n| Arm | Outside share (start → rise) | Outside pairs, relative rise | Radicalization, relative rise | Coalition clout change | N_eff change |\n|---|---|---|---|---|---|\n"
                          + "\n".join(f"| {k} | {ms(v['out_start'])[0]:.3f} → {ms(v['rise'])[0]:+.3f} | {ms(v['pairs_rise_rel'])[0]:+.3%} | {ms(v['rad_rise_rel'])[0]:+.3%} ± {ms(v['rad_rise_rel'])[1]:.3%} | {ms(v['coal_change'])[0]:+.4f} | {ms(v['N_eff_change'])[0]:+.3f} ± {ms(v['N_eff_change'])[1]:.3f} |" for k, v in s13.items()))
            res.update([order(f"S13 {var}: crisis radicalizes more than recession", c["rad_rise_rel"], r["rad_rise_rel"], required=req, finding="G-36" if req else None),
                        order(f"S13 {var}: crisis raises N_eff more than recession", c["N_eff_change"], r["N_eff_change"], required=req, finding="G-36" if req else None),
                        order(f"S13 {var}: coalition clout shrinks more in the crisis", c["coal_change"], r["coal_change"], -1, required=False)])
            mc, mr = ms(c["rad_rise_rel"])[0], ms(r["rad_rise_rel"])[0]
            res[f"S13 {var}: recession < ⅓ of the crisis rise"] = dict(a=mr, b=mc / 3, pass_=bool(mc > 0 and mr < mc / 3), required=req,
                                                                      finding="G-36" if req else None)
            res[f"S13 {var}: crisis rise in the 15–60% band"] = dict(a=mc, b=0.15, pass_=bool(0.15 <= mc <= 0.6), required=False, finding="G-37")
        if s14:
            t = [f"### S14 Depression persistence ({var})\n\n| Persistence (yr) | Regime age (yr) | Radicalization (horizon) | Peak | Irregular exit | Ideals at drift_cap | Z at horizon |", "|---|---|---|---|---|---|---|"]
            for (p_, a_), v in s14.items():
                t.append(f"| {p_} | {a_} | {ms(v['rad'])[0]:.4f} ± {ms(v['rad'])[1]:.4f} | {ms(v['peak'])[0]:.4f} | {ms(v['irregular'])[0]:.3f} | {ms(v['capped'])[0]:.4f} | {ms(v['Z_end'])[0]:.3f} |")
            tables.append("\n".join(t))
            for a_ in (5, 50):
                res.update([order(f"S14 {var}: radicalization 6 yr > 2 yr at age {a_}", s14[(6, a_)]["rad"], s14[(2, a_)]["rad"], required=req)])
            for p_ in (2, 6):
                res.update([order(f"S14 {var}: radicalization age 5 > age 50 at {p_} yr", s14[(p_, 5)]["rad"], s14[(p_, 50)]["rad"], required=req)])
            young = np.concatenate([s14[(p_, 5)]["irregular"] for p_ in (2, 6)]); old = np.concatenate([s14[(p_, 50)]["irregular"] for p_ in (2, 6)])
            res.update([order(f"S14 {var}: irregular exits young > old", young, old, required=False, finding="power")])
            res[f"S14 {var}: drift_cap binds (share of ideals at the cap)"] = dict(a=max(ms(v["capped"])[0] for v in s14.values()), b=0.0,
                                                                                pass_=True, required=False, finding=None)
        if s15:
            sh, k0, co = s15["shock"], s15["shock_k2_0"], s15["control"]
            tables.append(f"### S15 trade shock ({var})\n\n| Arm | Labor away | Urban Masses away | Centrist expected vote change | N_eff change |\n|---|---|---|---|---|\n"
                          + "\n".join(f"| {k} | {ms(v['away_labor'])[0]:+.5f} ± {ms(v['away_labor'])[1]:.5f} | {ms(v['away_urban'])[0]:+.5f} ± {ms(v['away_urban'])[1]:.5f} | {ms(v['centrist_vote'])[0]:+.4f} | {ms(v['N_eff_change'])[0]:+.3f} ± {ms(v['N_eff_change'])[1]:.3f} |" for k, v in s15.items()))
            f15 = "G-36" if req else None
            res.update([order(f"S15 {var}: Labor moves away (shock > control)", sh["away_labor"], co["away_labor"], required=req, finding=f15),
                        order(f"S15 {var}: Urban Masses move away (shock > control)", sh["away_urban"], co["away_urban"], required=req, finding=f15 or "G-43"),
                        order(f"S15 {var}: centrist coalition members lose expected vote", sh["centrist_vote"], co["centrist_vote"], -1, required=req, finding=f15),
                        order(f"S15 {var}: N_eff rises (shock > control)", sh["N_eff_change"], co["N_eff_change"], required=req, finding=f15),
                        order(f"S15 {var}: the Labor effect needs k₂ (shock > shock with k₂ = 0)", sh["away_labor"], k0["away_labor"], required=req, finding=f15)])
        if s16:
            b_, c_ = s16["boom"], s16["control"]
            tables.append(f"### S16 boom ({var})\n\n| Arm | Within w (start → change) | N_eff change | Q_C change | Growth at end |\n|---|---|---|---|---|\n"
                          + "\n".join(f"| {k} | {ms(v['within_start'])[0]:.3f} → {ms(v['within_change'])[0]:+.4f} ± {ms(v['within_change'])[1]:.4f} | {ms(v['N_eff_change'])[0]:+.3f} ± {ms(v['N_eff_change'])[1]:.3f} | {ms(v['Q_C_change'])[0]:+.4f} ± {ms(v['Q_C_change'])[1]:.4f} | {ms(v['growth_end'])[0]:.3f} |" for k, v in s16.items()))
            f16 = "G-36" if req else None
            res.update([order(f"S16 {var}: ideals converge (within-w share rises)", b_["within_change"], (0.0, 0.0), required=req, finding=f16),
                        order(f"S16 {var}: N_eff falls", (0.0, 0.0), b_["N_eff_change"], required=req, finding=f16),
                        order(f"S16 {var}: Q_C rises", b_["Q_C_change"], (0.0, 0.0), required=req, finding=f16),
                        order(f"S16 {var}: boom converges more than control", b_["within_change"], c_["within_change"], required=False, finding="G-36")])
    return res, tables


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
    for title, name, fn in (("S1 v0.8 statistics", "S1_s1.pkl", s1_v08_table), ("S11 federal overlay", "S11_s11.pkl", s11_table)):
        o = load(name)
        if o is not None and (fn is not s1_v08_table or "v08" in o):
            print(f"### {title}\n\n{fn(o)}\n")
    res, tables = v08_orderings()
    for t in tables:
        print(t + "\n")
    if res:
        import json
        print("### GOV-108 orderings (> 3 SE)\n\n| Ordering | a | b | z | Pass | Required (approved spec) | Finding |\n|---|---|---|---|---|---|---|")
        for k, v in res.items():
            print(f"| {k} | {v['a']:+.5f} | {v['b']:+.5f} | {v.get('z', float('nan')):+.1f} | {'✓' if v['pass_'] else '✗'} | {'yes' if v['required'] else 'no'} | {v['finding'] or ''} |")
        json.dump(dict(orderings={k: dict(v, **{"pass": v["pass_"]}) for k, v in res.items()}),
                  open(OUT / "v08_batches.json", "w"), indent=1, default=float)
    plots()
