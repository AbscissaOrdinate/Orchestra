"""M2(a) P3: couple the household panel and the five-group wealth dynamics to the macro model (§3.5).

Once per fiscal year, per run:
  1. ECO-041 laws of motion move the labor-marginal shape (σ_L, α_L) toward bounded targets.
  2. The panel is rebuilt from the group wealth means (P1 `build_panel`).
  3. Taxes are computed per household from a content schedule (ECO-042); the panel's effective labor-tax rate
     replaces the aggregate rate in the model's revenue.
  4. MPC by income bin (0.9 → 0.3, §3.3) sets the model's effective MPC, normalized to P2's aggregate at start.
  5. Group disposable incomes drive `wealth_groups.step`.
Units: incomes and wealth in units of mean labor income (scale-free; W_hh held at its start ratio, F-27).
"""
import numpy as np
import panel
import wealth_groups as wg
from params import P, GROUP_POP

N_BINS = 20
MPC_BIN = np.linspace(0.9, 0.3, N_BINS)            # [R] §3.3: bottom vigintile 0.9 → top 0.3
SIGMA_L_BOUNDS, ALPHA_L_BOUNDS = (0.4, 1.2), (1.3, 3.5)   # α_L bounds from §3.5; σ_L bounds [D]
LAMBDA_D = 0.1                                      # §3.5 partial adjustment per year [D]
SCHEDULE_SHAPE = dict(thresholds=[0.0, 0.5, 1.5, 5.0], rates=[0.0, 0.6, 1.0, 1.6])   # [D] relative rates; scaled at start
_SCORES = None


def init(st):
    """Start panel, schedule scaled so the panel's effective labor rate equals the archetype's aggregate rate."""
    p, R = st["p"], st["R"]
    w0 = panel.start_groups(P)
    d = dict(w=np.tile(w0, (R, 1)), sigma_L=np.full(R, P["sigma_L"]), alpha_L=np.full(R, P["alpha_L"]),
             top_rate0=None, mpc_norm=None, out=None, mpk0=st["mpk"].copy())
    st["dist"] = d
    hh = build(st, 0)
    sched = SCHEDULE_SHAPE
    earn = hh["lab"] * (hh["role"] != 2)                               # pensions are not in the labor-tax base
    unit_tax, _ = panel.bracket_tax(earn, sched["thresholds"], sched["rates"])
    scale = p["tax"]["lab"] * (hh["wt"] @ earn) / (hh["wt"] @ unit_tax)
    d["schedule"] = dict(thresholds=list(sched["thresholds"]), rates=list(np.array(sched["rates"]) * scale))
    d["top_rate0"] = d["schedule"]["rates"][-1]
    res = evaluate(st, hh, d["schedule"])
    d["mpc_norm"] = res["mpc_raw"]
    st["tax_lab_eff"] = np.full(R, res["lab_rate"])
    st["mpc_eff"] = np.full(R, p["mpc"])
    d["out"] = {k: np.full(R, v) for k, v in res["out"].items()}


def update_wealth(st, ctrl):
    """Annual coupling step (called from model.annual)."""
    p, d, R = st["p"], st["dist"], st["R"]
    tgt = labor_targets(st, ctrl)
    d["sigma_L"] = adjust(d["sigma_L"], tgt["sigma_L"], LAMBDA_D, SIGMA_L_BOUNDS)
    d["alpha_L"] = adjust(d["alpha_L"], tgt["alpha_L"], LAMBDA_D, ALPHA_L_BOUNDS)
    yd = np.zeros((R, 5))
    for r in range(R):
        hh = build(st, r)
        res = evaluate(st, hh, d["schedule"])
        st["tax_lab_eff"][r] = res["lab_rate"]
        st["mpc_eff"][r] = p["mpc"] * res["mpc_raw"] / d["mpc_norm"]
        for k, v in res["out"].items():
            d["out"][k][r] = v
        yd[r] = res["yd_group"]
    tau_k = st["tax"]["corp"]
    w_hh = d["w"] @ GROUP_POP
    inp = dict(Yd=yd, tau_k=np.broadcast_to(tau_k, (R,))[:, None] * np.ones((1, 5)), W_hh_next=w_hh,
               pens_gen=ctrl.get("pens_gen", 0.0), dlnqH=0.0, dlnqE=0.0)
    d["w"], d["flows"], hits = wg.step(d["w"], inp, P)
    st["clamp_hits"] += hits


def apply_schedule(st, ctrl):
    """Recompute the effective labor rate right after a budget enacts a new schedule (same fiscal year)."""
    if ctrl.get("schedule") is None:
        return
    for r in range(st["R"]):
        st["tax_lab_eff"][r] = evaluate(st, build(st, r), st["dist"]["schedule"])["lab_rate"]


def outputs(st):
    """Distribution outputs per run (§3.16): wealth and income shares, pre- and post-tax Gini."""
    return st["dist"]["out"]


# ============================== helpers ==============================
def econ_outcomes(st, r):
    """WS-03 → WS-04 fields per EconKey for run r (POAM #84, G-24): population, disposable income, wealth and the
    inflation loss on net nominal assets (bonds − mortgages), all per household in mean-labor units."""
    hh = build(st, r)
    evaluate(st, hh, st["dist"]["schedule"])
    pf = wg.portfolio(P)
    gross = hh["w"] / (1 - pf["m"][hh["group"]])
    loss = (pf["b"][hh["group"]] - pf["m"][hh["group"]]) * gross * max(float(st["pi_true"][r]), 0.0)
    out = {}
    for name, v in (("y", hh["yd"]), ("wealth", hh["w"]), ("infl_loss", loss)):
        key, pop, out[name] = panel.keys(hh, v)
    return dict(key=key, bin=key // 40, sector=(key // 4) % 10 - 1, role=key % 4, pop=pop, **out)


def build(st, r):
    """Panel for run r from the current group wealth and labor shape, scaled by the run's macro state:
    capital income by the profit rate relative to start, wage income by employment relative to u*."""
    global _SCORES
    if _SCORES is None:
        _SCORES = panel.scores(P)
    d = st["dist"]
    pr = dict(P, sigma_L=float(d["sigma_L"][r]), alpha_L=float(d["alpha_L"][r]))
    old = st["pop"][r, :, 65:].sum() / st["pop"][r, :, 20:].sum()
    pension = st["p"]["pension_repl"]
    hh = panel.build_panel(pr, d["w"][r], old_share=float(old), pension=pension, sc=_SCORES)
    k_mult = max(float(st["mpk"][r] + 0.05) / float(d["mpk0"][r] + 0.05), 0.2)          # gross profit rate ratio [D]
    e_mult = (1 - float(st["u"][r])) / (1 - st["p"]["u_star"])
    hh["cap"] = hh["cap"] * k_mult * (1 - st["p"].get("state_own", 0.0))   # §3.12: SOE profits leave capital-key incomes
    hh["lab"] = np.where(hh["role"] == 0, hh["lab"] * e_mult, hh["lab"])
    hh["y"] = hh["lab"] + hh["cap"]
    return hh


def evaluate(st, hh, schedule):
    """Per-household taxes, disposable income, MPC by bin and distribution outputs for one panel."""
    p, wt = st["p"], hh["wt"]
    lab_tax, _ = panel.bracket_tax(hh["lab"] * (hh["role"] != 2), schedule["thresholds"], schedule["rates"])
    cap_tax = st["tax"]["corp"] * hh["cap"]                            # private capital income only (SOE profits go to the budget)
    yd = hh["y"] - lab_tax - cap_tax
    hh["yd"] = yd
    lab_base = wt @ (hh["lab"] * (hh["role"] != 2))
    mpc_raw = (wt @ (MPC_BIN[hh["bin"]] * yd)) / (wt @ yd)
    yd_group = np.bincount(hh["group"], wt * yd, 5) / np.bincount(hh["group"], wt, 5)
    ws = panel.wealth_shares(hh)
    inc = panel.income_shares(hh)
    out = dict(w_top10=ws["top10"], w_top1=ws["top1"], w_bot50=ws["bot50"], y_top10=inc[0], y_top1=inc[1],
               gini_pre=gini(hh["y"], wt), gini_post=gini(yd, wt))
    return dict(lab_rate=(wt @ lab_tax) / lab_base, mpc_raw=mpc_raw, yd_group=yd_group, out=out)


def labor_targets(st, ctrl):
    """ECO-041 targets [D]: skill-biased tech widens σ_L; militancy and minimum wages narrow it; a higher top rate
    thins the tail (α_L up). With no inputs the targets equal the start values."""
    d = st["dist"]
    sig = P["sigma_L"] * (1 + 0.5 * ctrl.get("skill_bias", 0.0) - 0.2 * ctrl.get("militancy", 0.0) - 0.1 * ctrl.get("min_wage", 0.0))
    top = d["schedule"]["rates"][-1]
    alpha = P["alpha_L"] + 1.5 * (top - d["top_rate0"])
    return dict(sigma_L=ctrl.get("sigma_L_target", sig), alpha_L=ctrl.get("alpha_L_target", alpha))


def adjust(x, target, lam, bounds):
    """ECO-041 partial adjustment toward a bounded target."""
    return np.clip(x + lam * (np.clip(target, *bounds) - x), *bounds)


def gini(y, wt):
    """Weighted Gini (trapezoid Lorenz curve)."""
    o = np.argsort(y, kind="stable")
    w, v = wt[o] / wt.sum(), y[o] * wt[o]
    L = np.concatenate([[0], np.cumsum(v) / v.sum()])
    return 1 - np.sum(w * (L[1:] + L[:-1]))
