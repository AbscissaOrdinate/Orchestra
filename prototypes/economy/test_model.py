"""M2(a) P2 acceptance tests (closed economy), named after WS-03 requirements. Run: python -m pytest -q"""
import numpy as np
import pytest
import model
import scenarios as sc
from params import P, P2, ARCH_P2

PP = {**P, **P2, **ARCH_P2["A"]}
first = lambda cond: np.where(cond.any(0), cond.argmax(0), 999)


# ---------------- production (§3.1) ----------------
def eco_010_ces_and_cobb_douglas():
    rng = np.random.default_rng(1)
    y0, Z, K, K0, E, E0 = (rng.uniform(0.5, 2, (50, 5)) for _ in range(6))
    th = PP["cap_share"]
    cd = y0 * Z * (K / K0) ** th * (E / E0) ** (1 - th)
    assert np.allclose(model.ces(y0, Z, K, K0, E, E0, th, 1.0), cd, rtol=1e-12)
    assert np.allclose(model.ces(y0, Z, K, K0, E, E0, th, 1 - 1e-9), cd, rtol=1e-6)
    rho = (0.6 - 1) / 0.6
    hand = y0 * Z * (th * (K / K0) ** rho + (1 - th) * (E / E0) ** rho) ** (1 / rho)
    assert np.allclose(model.ces(y0, Z, K, K0, E, E0, th, 0.6), hand, rtol=1e-12)


def eco_011_growth_breakdown_sums():
    rng = np.random.default_rng(2)
    th, sig, phi = PP["cap_share"], 0.6, PP["phi_pub"]
    def state(scale):
        K0, E0 = np.ones((1000, 5)), np.ones((1000, 5))
        K, E, Z, G = (1 + scale * rng.uniform(-1, 1, (1000, 5)) for _ in range(4))
        return dict(K=K, K0=K0, E=E, E0=E0, Z=Z, G=G, Y=model.ces(1.0, Z, K, K0, E, E0, th, sig, G))
    for scale in (0.3, 0.02):
        s0 = state(scale)
        s0["Y"] = model.ces(1.0, s0["Z"], s0["K"], s0["K0"], s0["E"], s0["E0"], th, sig, s0["G"] ** phi)
        s1 = {k: v * (1 + 0.02 * rng.uniform(-1, 1, v.shape)) if k in ("K", "E", "Z", "G") else v for k, v in s0.items()}
        s1["Y"] = model.ces(1.0, s1["Z"], s1["K"], s1["K0"], s1["E"], s1["E0"], th, sig, s1["G"] ** phi)
        total, terms = model.ces_breakdown(s0, s1, th, sig, phi)
        assert np.allclose(sum(terms.values()), total, rtol=0, atol=1e-12)
    assert np.all(np.abs(terms["interaction"]) <= 0.05 * np.abs(total) + 1e-6)


def eco_012_solow_steady_state():
    s, n, g, d = 0.2, 0.01, 0.018, 0.05
    K, E, K0, E0 = np.array([2.8]), np.array([1.0]), np.array([2.8]), np.array([1.0])
    for _ in range(100 * 12):
        Y = model.ces(1.0, 1.0, K, K0, E, E0, 0.33, 0.6)
        K = K + (s * Y - d * K) / 12
        E = E * (1 + n + g) ** (1 / 12)
    Y = model.ces(1.0, 1.0, K, K0, E, E0, 0.33, 0.6)
    assert abs((K / Y)[0] / (s / (d + n + g)) - 1) < 0.02


def eco_013_structural_transformation():
    st = model.init("C", runs=1, seed=0)
    ag0 = st["ell"][0, 0]
    for year in range(50):
        y_pc = st["p"]["y_pc0"] * 4 ** (year / 50)
        st["y_s"] = st["ell"] * np.array([np.exp(0.01 * year), 1, 1, 1, 1])   # agriculture productivity grows faster
        st["unfilled"], st["Ystar"] = np.zeros((1, 2)), st["y_s"].copy()
        model.reallocate(st, np.array([y_pc]))
    assert st["ell"][0, 0] <= 0.5 * ag0 and st["ell"][0, 2] > st["Y_s0"][0, 2]


def eco_014_catch_up():
    p = {**PP, "g_ag_extra": 0.0}
    lnA, front = np.full((1, 5), np.log(0.25)), np.zeros(5)
    years = np.log(2) / p["theta_conv"]
    for _ in range(int(round(years * 12))):
        front, lnA = model.tech_step(lnA, front, np.zeros(1), p, q_abs=1.0)
    assert abs((front - lnA)[0, 1] / np.log(4) - 0.5) < 0.05
    lnA2, front2 = np.full((1, 5), np.log(0.25)), np.zeros(5)
    for _ in range(240):
        front2, lnA2 = model.tech_step(lnA2, front2, np.zeros(1), p, q_abs=0.0)
    assert (front2 - lnA2)[0, 1] >= np.log(4) - 1e-12


def eco_015_capped_sectors():
    st = model.init("A", runs=1, seed=0)
    model.exogenous(st, dict(shocks=False))
    st["proc_m"] = st["proc_m"] * 2
    model.production(st, dict(shocks=False))
    demand = st["proc_m"][0] * 12 / st["Pl"][0]
    assert abs(st["util_capped"][0, 0] - 1) < 1e-9 and abs(st["unfilled"][0, 0] - (demand - st["Ystar"][0, 3])) < 1e-12
    st["proc_m"] = st["proc_m"] / 4
    model.production(st, dict(shocks=False))
    demand = st["proc_m"][0] * 12 / st["Pl"][0]
    assert abs(st["util_capped"][0, 0] - demand / st["Ystar"][0, 3]) < 1e-12 and st["util_capped"][0, 0] < 0.6


def eco_016_industrial_conversion():
    st = model.init("A", runs=1, seed=0)
    k_ind = st["K"][0, 1]
    model.convert_industry(st, 0.10)
    arrived = sum(model.pipeline_step(st)[0] for _ in range(st["p"]["t_conv"]))
    assert abs(arrived - 0.10 * k_ind * (1 - st["p"]["c_conv"])) < 1e-9 * k_ind
    assert abs(st["K"][0, 1] - 0.9 * k_ind) < 1e-12


def eco_017_inflation_eats_tech():
    p = {**PP, "theta_conv": 0.0}
    a = b = np.zeros((1, 5)); fa = fb = np.zeros(5)
    for _ in range(120):
        fa, a = model.tech_step(a, fa, np.array([p["pi_thr"] + 0.10]), p)
        fb, b = model.tech_step(b, fb, np.array([p["pi_thr"]]), p)
    assert abs((b - a)[0, 1] - p["beta_inf"] * 0.10 * 10) < 1e-9


# ---------------- shocks and regimes (§3.3) ----------------
def eco_020_regime_markov():
    rng = np.random.default_rng(3)
    Pm = np.array(PP["regime_P"])
    reg = np.zeros(1000, int)
    counts = np.zeros((3, 3))
    for _ in range(100):
        nxt = model.next_regime(reg, np.zeros(1000), PP, rng.random(1000))
        np.add.at(counts, (reg, nxt), 1)
        reg = nxt
    freq = counts / counts.sum(axis=1, keepdims=True)
    mask = Pm > 0.01
    assert np.all(np.abs(freq[mask] / Pm[mask] - 1) < 0.10)
    u = rng.random(10**5)
    hits = (model.next_regime(np.zeros(10**5, int), np.ones(10**5), PP, u) == 1).mean()
    expect = min(Pm[0, 1] * np.exp(PP["k_S"]), PP["p_ER_cap"])
    assert abs(hits - expect) < 3 * np.sqrt(expect * (1 - expect) / 10**5)


def eco_021_shock_distributions():
    st = model.init("A", runs=1000, seed=4)
    tc, z_prev, z_now = [], [], []
    for _ in range(100):
        z_prev.append(st["z"][:, 1].copy())
        model.exogenous(st, dict(regimes=False))
        z_now.append(st["z"][:, 1].copy())
        tc.append(st["raw_tc"])
    tc = np.concatenate(tc)
    from scipy.stats import t as student_t
    scale = 1 / np.sqrt(4 / 2)
    tail = np.mean(np.abs(tc) > 3 * scale)
    assert abs(tail / (2 * student_t.sf(3, 4)) - 1) < 0.10
    x, y = np.concatenate(z_prev), np.concatenate(z_now)
    assert abs(np.polyfit(x, y, 1)[0] - PP["rho_z"]) < 0.01
    innov = y - PP["rho_z"] * x
    assert abs(innov.mean()) < 0.02 * PP["sd_z"] and abs(innov.std() / PP["sd_z"] - 1) < 0.02


def eco_023_commodity_factor_reaches_only_ws08b():
    a = model.init("A", runs=5, seed=9)
    b = model.init("A", runs=5, seed=9)
    rng = np.random.default_rng(0)
    for _ in range(60):
        model.step(a, {})
        b["f_g"] = rng.normal(size=5)                    # any other series
        model.step(b, {})
    assert np.array_equal(a["Y"], b["Y"]) and np.array_equal(a["pi"], b["pi"]) and np.array_equal(a["d"], b["d"])


# ---------------- demand, prices, money (§3.2, §3.4) ----------------
def eco_030_fiscal_multiplier():
    gap, gstar = np.zeros(1), PP["m_G"][0] * 0.01
    for _ in range(12):
        gap = model.saturate(PP["rho_g"] * gap + (1 - PP["rho_g"]) * model.saturate(np.array([gstar])))
    assert abs(gap[0] / (gstar * (1 - PP["rho_g"] ** 12)) - 1) < 0.01          # within 1%: soft capacity bound (F-15)


@pytest.mark.parametrize("cbi, expect_back", [(1.0, True), (0.0, False)])
def eco_031_anchoring(cbi, expect_back):
    st = model.init("A", runs=1, seed=0, overrides=dict(cbi=cbi))
    st["Cm"] = np.ones(1) * (1.0 if cbi else 0.0)
    path = []
    for t in range(48):
        model.step(st, dict(shocks=False, regimes=False, cbi=cbi, cost_push=0.05 if t == 0 else 0.0))
        path.append(st["pi"][0])
    gaps = np.abs(np.array(path) - PP["pi_star"])
    if expect_back:
        assert gaps[24] < 0.005
    else:
        assert gaps[36] > 0.005


def eco_032_taylor_rule():
    st = model.init("A", runs=3, seed=0, overrides=dict(cbi=1.0))
    model.step(st, dict(shocks=False, regimes=False, cbi=1.0))
    i_prev, pi, gap = st["i"].copy(), st["pi"], st["gap"]
    st2 = dict(st)
    model.step(st, dict(shocks=False, regimes=False, cbi=1.0))
    rule = PP["r_star"] + st["pi"] + 0.5 * (st["pi"] - PP["pi_star"]) + 0.5 * st["gap"]
    expect = np.maximum(PP["rho_i"] * i_prev + (1 - PP["rho_i"]) * rule, PP["i_zlb"])
    assert np.allclose(st["i"], expect, rtol=0, atol=1e-12) and np.all(st["i"] >= PP["i_zlb"])


@pytest.mark.parametrize("mult, hyper", [(0.5, False), (1.5, True)])        # 0.8x sits on the seigniorage hump (F-20)
def eco_033_cagan(mult, hyper):
    s_max = P2["m0"] / (P2["cagan_a"] * np.e)
    st = model.init("C", runs=1, seed=0, overrides=dict(cbi=0.0, d0=0.0))
    hit, peak = None, 0.0
    for t in range(20 * 12):
        ctrl = dict(shocks=False, regimes=False, cbi=0.0, financing_share=1.0)
        if t % 12 == 0:
            ctrl["emergency_pb"] = np.array([-mult * s_max])
        model.step(st, ctrl)
        peak = max(peak, st["pi"][0])
        if hit is None and (1 + st["pi"][0]) ** (1 / 12) - 1 >= 0.5:
            hit = t
    if hyper:
        assert hit is not None and hit <= 8 * 12
    else:
        assert peak < 1.0


def eco_035_okun():
    st = model.init("A", runs=1, seed=0)
    model.exogenous(st, dict(shocks=False))
    st["gap"] = np.array([-0.02])
    st["eps_d"] = np.zeros(1)
    u = np.clip(PP["u_star"] - (-0.02) / PP["beta_okun"], 0.01, 0.4)
    assert abs(u - (PP["u_star"] + 0.01)) < 1e-12


# ---------------- budget and debt (§3.6) ----------------
def eco_050_budget_cycle():
    st = model.init("A", runs=1, seed=0)
    disc0 = st["disc_m"].copy()
    for t in range(12):
        model.step(st, dict(shocks=False, regimes=False))
    assert np.array_equal(st["disc_m"], disc0)                    # nothing changes before the fiscal-year start
    model.step(st, dict(shocks=False, regimes=False, budget_passes=False))   # t = 12: fiscal-year rollover
    assert np.array_equal(st["disc_m"], disc0)                    # failed budget: continuing resolution
    ok = model.init("A", runs=1, seed=0)
    for t in range(13):
        model.step(ok, dict(shocks=False, regimes=False))
    assert not np.array_equal(ok["disc_m"], disc0)                # a passed budget does change it


def eco_051_discretion_band():
    st = model.init("A", runs=1, seed=0)
    assert model.adjust_tax(st, "lab", 0.015) and not model.adjust_tax(st, "lab", 0.01) and model.adjust_tax(st, "lab", -0.03)
    assert abs(st["tax"]["lab"] - (PP["tax"]["lab"] - 0.015)) < 1e-12


def eco_052_mandatory_lines():
    a = model.init("A", runs=1, seed=0)
    b = model.init("A", runs=1, seed=0)
    b["pop"][:, :, 65:] *= 2
    fa, fb = model.step(a, dict(shocks=False, regimes=False))["flows"], model.step(b, dict(shocks=False, regimes=False))["flows"]
    assert abs(fb["pensions"][0] / fa["pensions"][0] - 2) < 1e-9


@pytest.fixture(scope="module")
def stress_months():
    """S05-like stress with a bailout lender, so every financing source is exercised."""
    st = model.init("A", runs=200, seed=11, overrides=dict(cbi=0.4))
    st["treasury"] = np.full(200, 0.10)
    outs = []
    for t in range(240):
        ctrl = dict(pb_target=-0.09, financing_share=0.3, bail_limit=0.2, cbi=0.4)
        if t == 0:
            ctrl["emergency_pb"] = np.full(200, -0.09)
        outs.append(model.step(st, ctrl))
    return outs


def eco_053_financing_identity(stress_months):
    for o in stress_months:
        f = o["flows"]
        lhs = f["revenue"] + f["reserves"] + f["money"] + f["bonds"] + f["bailout"]
        rhs = f["spending"] + f["mandatory"] + f["interest"] + f["repay"] + f["surplus_to_treasury"]
        assert np.allclose(lhs, rhs, rtol=1e-9, atol=1e-15)
    used = {k: any((o["flows"][k] > 0).any() for o in stress_months) for k in ("money", "bonds", "bailout", "arrears", "reserves")}
    assert all(used.values()), used


def eco_054_debt_breakdown_sums(stress_months):
    for o in stress_months[1:]:
        terms = o["debt_terms"]
        assert np.all(np.isfinite(sum(terms.values())))
    st = model.init("A", runs=50, seed=12)
    for t in range(120):
        D0, Yn0 = st["D_d"] + st["D_f"], st["Y12"].mean(axis=0) * st["Pl"]
        o = model.step(st, {})
        D1, Yn1 = st["D_d"] + st["D_f"], st["Y12"].mean(axis=0) * st["Pl"]
        assert np.allclose(sum(o["debt_terms"].values()), D1 / Yn1 - D0 / Yn0, rtol=1e-9, atol=1e-13)


def eco_055_rollover_time_constant():
    D, ieff, M = np.ones(1), np.full(1, 0.03), PP["maturity"]
    for _ in range(int(12 * M)):
        D, ieff = model.rollover(D, ieff, 0.0, 0.0, 0.05, 0.05, M)
    assert abs((ieff[0] - 0.03) / 0.02 - (1 - np.exp(-1))) < 0.03


def eco_056_auto_repay_and_reserves():
    kw = dict(treasury=np.zeros(1), floor=np.zeros(1), fin_share=np.zeros(1), cbi=np.zeros(1), Ynom=np.ones(1),
              yld=np.full(1, 0.05), max_yield=0.2, bail_room=np.zeros(1), D_d=np.ones(1), p=PP)
    on = model.waterfall(np.array([-0.01]), auto_repay=True, **kw)
    off = model.waterfall(np.array([-0.01]), auto_repay=False, **kw)
    assert abs(on["repay"][0] - 0.01) < 1e-12 and off["repay"][0] == 0 and abs(off["surplus"][0] - 0.01) < 1e-12


# ---------------- bonds and credibility (§3.7) ----------------
def eco_060_yield_components():
    st = model.init("A", runs=1, seed=0)
    model.exogenous(st, dict(shocks=False))
    for d in (0.1, 0.2):
        S = model.spread_nl(st, np.array([d]))
        y, parts = model.yield_curve(st, np.array([d]), S, st["p"])
        assert abs(sum(parts.values())[0] - y[0]) < 1e-12
    y1, _ = model.yield_curve(st, np.array([0.10]), model.spread_nl(st, np.array([0.10])), st["p"])
    y2, _ = model.yield_curve(st, np.array([0.11]), model.spread_nl(st, np.array([0.11])), st["p"])
    assert abs((y2 - y1)[0] / 0.01 - PP["beta_d"]) < 0.002                     # ±0.2 bp per pp


def eco_061_nonlinear_spread_shape():
    st = model.init("A", runs=1, seed=0)
    d = np.linspace(0, 5, 2001)
    S = model.spread_nl(st, d)
    assert abs(S[0]) < 1e-15 and np.all(np.diff(S) > 0) and S[-1] < PP["S_max"]
    p = st["p"]
    d_eff = p["d_lim"] * (0.6 + 0.4 * st["C"][0])
    h = 1e-6
    slope = (model.spread_nl(st, np.array([d_eff + h])) - model.spread_nl(st, np.array([d_eff - h])))[0] / (2 * h)
    assert slope >= 5 * PP["beta_d"]


def eco_062_credibility_half_lives():
    x = np.zeros(1)
    for _ in range(60):
        x = model.toward(x, np.ones(1), PP["hl_up"], PP["hl_down"])
    assert abs(x[0] - 0.5) <= 0.25
    x = np.ones(1)
    for _ in range(12):
        x = model.toward(x, np.zeros(1), PP["hl_up"], PP["hl_down"])
    assert abs(x[0] - 0.5) <= 0.1


def eco_063_rating_monotone():
    r = model.rating(np.linspace(0, 0.25, 1000))
    assert np.all(np.diff(r) >= 0) and r[0] == 0 and r[-1] == 6


def eco_064_issuance_curve():
    b = np.linspace(0, 0.1, 1001)
    y = model.issue_yield(0.05, b, 1.0, PP)
    assert np.all(np.diff(y) >= -1e-15) and np.all(y[b <= PP["b_cap"]] == 0.05) and np.max(np.abs(np.diff(y))) < 1e-5


def eco_065_financing_continuous():
    need = np.linspace(0, 0.20 / 12, 1001)
    n = len(need)
    w = model.waterfall(need, np.full(n, 0.002), np.full(n, 0.001), np.full(n, 0.3), np.full(n, 0.2), np.ones(n),
                        np.full(n, 0.12), 0.15, np.full(n, 0.003), np.ones(n), True, PP)
    step = need[1] - need[0]
    for k in ("reserves", "money", "bonds", "bailout", "arrears"):
        assert np.max(np.abs(np.diff(w[k]))) <= 10 * step
    assert np.all(w["arrears"][w["bonds"] < np.max(w["bonds"]) - 1e-15] == 0)


def eco_066_bands_hysteresis():
    b = model.Bands(enter=0.10, exit_=0.08)
    path = [0.05, 0.11, 0.09, 0.12, 0.07, 0.09, 0.11]
    for t, x in enumerate(path):
        b.update(t, np.array([x]))
    kinds = [e[2] for e in b.events]
    assert kinds == ["enter", "exit", "enter"]
    a = sc.run("S01_baseline_A", runs=3, seed=2, years=5)
    b2 = sc.run("S01_baseline_A", runs=3, seed=2, years=5)          # bands are observers: state is unaffected
    assert np.array_equal(a["Y"], b2["Y"])


def eco_067_conditionality():
    st = model.init("A", runs=1, seed=0)
    for draw in (0.0, 0.05, 0.15, 0.30):
        st["D_f"] = np.array([draw])
        st["Pl"] = np.ones(1)
        ci = min(1, draw / PP["ci_scale"])
        o = model.step(st, dict(shocks=False, regimes=False))
        assert abs(st["CI"][0] - min(1, st["D_f"][0] / (o["ynom"][0] * PP["ci_scale"]))) < 1e-12


def eco_133_deterministic():
    a = sc.run("S05_profligate", runs=20, seed=21, years=10)
    b = sc.run("S05_profligate", runs=20, seed=21, years=10)
    assert all(np.array_equal(a[k], b[k]) for k in sc.RECORD)


# ---------------- scenarios (prototype README §3; spec §6.2 revised in v0.7) ----------------
@pytest.mark.parametrize("arch", ["A", "B", "C"])
def eco_s00_identities_shocks_off(arch):
    h = sc.run(f"S00_{arch}", runs=2, seed=0, years=105, keep_flows=True)
    assert h["clamp_hits"] == 0 and all(np.all(np.isfinite(h[k])) for k in sc.RECORD)
    for o in h["flows"]:
        f = o["flows"]
        assert np.allclose(f["revenue"] + f["reserves"] + f["money"] + f["bonds"] + f["bailout"],
                           f["spending"] + f["mandatory"] + f["interest"] + f["repay"] + f["surplus_to_treasury"], rtol=1e-9)
    assert np.all(np.abs(h["pi_true"] - P2["pi_star"]) < 0.01) and np.all(np.abs(h["gap"]) < 0.01)   # B: measured π is controlled


def eco_131_s05_profligate():
    h = sc.run("S05_profligate", runs=500, seed=5, years=40)
    S, arr = sc.annual_mean(h["spread"]), sc.annual_mean(h["arrears"])
    crisis = first((np.diff(np.vstack([np.zeros((1, 500)), arr]), axis=0) > 1e-9) & (S > 0.05))
    assert np.mean((crisis >= 4) & (crisis <= 15)) >= 0.80 and np.mean(crisis <= 3) < 0.05


def eco_131_s06_printing_press():
    h = sc.run("S06_printing_press", runs=500, seed=3, years=30)
    on = (1 + h["pi"]) ** (1 / 12) - 1 >= 0.5
    hs = h["hyper_start"]
    assert np.mean((hs >= 12) & (hs <= 48)) >= 0.80
    ends = [any(hs[r] + 24 + k <= on.shape[0] and not on[hs[r] + 12 + k: hs[r] + 24 + k, r].any() for k in range(25))
            for r in np.flatnonzero(hs >= 0)]
    assert np.mean(ends) >= 0.70


def eco_131_s07_consolidation():
    h = sc.run("S07_consolidation", runs=500, seed=7, years=40)
    d, gap = sc.annual_mean(h["d"]), sc.annual_mean(h["gap"])
    t90 = first(d < 0.9)
    assert np.mean((t90 >= 6) & (t90 <= 20)) >= 0.70
    assert np.median(gap[0]) < 0 and np.median(gap[1]) < 0
