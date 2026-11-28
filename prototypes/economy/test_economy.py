"""M2(a) P1 acceptance tests, named after WS-03 requirements. Run: python -m pytest -q"""
import numpy as np
import pytest
import panel
import wealth_groups as wg
import demography as dm
from params import P, GROUP_POP, SCF_2022, WEALTH_TARGETS

US = WEALTH_TARGETS["US_DFA_2026"]


@pytest.fixture(scope="module")
def hh():
    return panel.build_panel(P, panel.start_groups(P))


# ---------------- distribution, panel, taxes ----------------
def eco_040_marginals_bins_and_shares(hh):
    max_w = hh["wt"].max()
    bin_pop = np.bincount(hh["bin"], hh["wt"], 20)
    assert np.all(np.abs(bin_pop - 0.05) <= max_w + 1e-12)
    assert abs(hh["wt"] @ hh["y"] - np.sum(hh["wt"] * hh["y"])) < 1e-12
    F = lambda u: panel.wealth3_F(u, P["sigma_w"], P["alpha_w"], P["p0"])
    grid = np.linspace(0, 1, 10**6 + 1)
    q = np.diff(F(grid)) / np.diff(grid)
    assert abs(1 - F(0.99) / F(1.0) - q[grid[:-1] >= 0.99].sum() / q.sum()) < 1e-4
    sh = panel.wealth_shares(hh)
    assert abs(sh["top10"] - US["top10"]) < 0.002 and abs(sh["bot50"] - US["bot50"]) < 0.002
    assert abs(sh["top1"] - US["top1"]) < 0.002                  # single Pareto tail: top1 follows from top1/top10


def eco_142_group_means_exact(hh):
    w = panel.start_groups(P)
    got = np.bincount(hh["group"], hh["wt"] * hh["w"], 5) / np.bincount(hh["group"], hh["wt"], 5)
    assert np.allclose(got, w, rtol=1e-9, atol=0)
    g = hh["marg"]
    assert abs(g["a1"] - P["alpha_w"]) < 1e-6 and abs(g["a3"] - P["alpha_w"]) < 1e-6    # source shape recovered
    u = np.linspace(0, 1 - 1e-9, 200001)
    Fu = panel.group_F(u, g)
    assert np.all(np.diff(Fu, 2) >= -1e-9)                      # convex antiderivative: quantile non-decreasing


def eco_048_panel_deterministic_and_accurate(hh):
    hh2 = panel.build_panel(P, panel.start_groups(P))
    assert all(np.array_equal(hh[k], hh2[k]) for k in ("w", "lab", "y", "bin", "role", "sector"))
    assert abs(hh["wt"].sum() - 1) < 1e-12
    assert abs(hh["wt"] @ hh["w"] - P["beta_wy"]) < 1e-9 * P["beta_wy"]
    ref_counts = panel.GROUP_COUNTS * 16                           # 524,288-household converged reference
    ref = panel.build_panel(P, panel.start_groups(P), sc=panel.scores(P, a=panel.lattice_generator_quick(524288, 3000), counts=ref_counts))
    bw = lambda h: np.bincount(h["bin"], h["wt"] * h["w"], 20) / np.bincount(h["bin"], h["wt"], 20)
    assert np.max(np.abs(bw(hh) / bw(ref) - 1)) <= 0.05
    assert abs(panel.income_shares(hh)[1] - panel.income_shares(ref)[1]) <= 0.005
    assert abs(top_bracket_base(hh) / top_bracket_base(ref) - 1) <= 0.03


def eco_049_joint_profile(hh):
    g = panel.scf_groups(hh)
    assert np.sqrt(np.mean(np.log(g / SCF_2022) ** 2)) <= 0.25
    top10, top1 = panel.income_shares(hh)
    assert 0.43 <= top10 <= 0.50 and 0.17 <= top1 <= 0.23
    _, wsum, wk = panel.keys(hh, hh["w"])
    assert abs(wsum @ wk - hh["wt"] @ hh["w"]) <= 1e-9 * (hh["wt"] @ hh["w"])


def eco_042_tax_engine_continuous_in_threshold(hh):
    z = hh["y"]
    rev = lambda t2: hh["wt"] @ panel.bracket_tax(z, [0, 1.0, t2], [0.1, 0.3, 0.5])[0]
    t2 = np.quantile(z, 0.97)
    assert abs(rev(t2 + 1e-6) - rev(t2)) < 1e-6 * rev(t2)
    tax, _ = panel.bracket_tax(z, [0, 1.0, t2], [0.1, 0.3, 0.5])
    by_bin = np.bincount(hh["bin"], hh["wt"] * tax, 20)
    assert abs(by_bin.sum() - hh["wt"] @ tax) < 1e-9 * (hh["wt"] @ tax)


def eco_043_laffer_rate():
    a, e, zmin, T = 2.0, 0.25, 1.0, 10.0
    u = (np.arange(200000) + 0.5) / 200000
    z0 = zmin * (1 - u) ** (-1 / a)
    taus = np.arange(0.0, 0.951, 0.005)
    rev = [t * np.sum(np.maximum(panel.eti_report(z0, t, 0.0, e) - T, 0)) for t in taus]
    assert abs(taus[int(np.argmax(rev))] - 1 / (1 + a * e)) <= 0.01


def eco_044_bracket_creep(hh):
    z, r = hh["y"], [0.1, 0.3, 0.5]
    b10 = hh["bin"] == 10
    th = np.array([0, 0.9 * np.median(z[b10]), 3 * np.median(z[b10])])     # bin 10 straddles a bracket
    eff = lambda zz, tt: (hh["wt"][b10] @ panel.bracket_tax(zz[b10], tt, r)[0]) / (hh["wt"][b10] @ zz[b10])
    assert eff(1.1 * z, th) > eff(z, th)                        # non-indexed
    assert abs(eff(1.1 * z, 1.1 * th) - eff(z, th)) < 1e-12     # indexed


def eco_045_progressive_tax_lowers_gini(hh):
    z = hh["y"]
    tax, _ = panel.bracket_tax(z, [0, 1.0, 3.0], [0.1, 0.3, 0.5])
    transfer = 0.05 * (hh["wt"] @ z) * (hh["bin"] < 4)
    post = z - tax + transfer
    assert gini(post, hh["wt"]) <= gini(z, hh["wt"])
    eff = tax / np.maximum(z, 1e-12)
    assert np.all((eff >= 0) & (eff <= 1))


# ---------------- wealth dynamics ----------------
def eco_140_stock_flow_identity():
    rng = np.random.default_rng(1)
    w, lab = wg.start_state(P, runs=200)
    for _ in range(20):
        inp = random_policy(rng, w, lab)
        w_next, flows, _ = wg.step(w, inp, P)
        assert np.allclose(w_next - w, sum(flows.values()), rtol=1e-9, atol=1e-12)
        assert np.allclose(w_next @ GROUP_POP, inp["W_hh_next"], rtol=1e-9)
        assert np.allclose(flows["mobility"] @ GROUP_POP, 0, atol=1e-12)
        w = w_next


def eco_141_ordered_and_bounded():
    rng = np.random.default_rng(2)
    w, lab = wg.start_state(P, runs=1000)
    hits = 0
    for _ in range(105):
        w, _, h = wg.step(w, random_policy(rng, w, lab), P)
        hits += h
        s = wg.shares(w)
        top10 = s[:, 2:].sum(axis=1)
        assert np.all((top10 >= 0.30) & (top10 <= 0.90))
    assert hits == 0


@pytest.mark.parametrize("policy, metric, sign", [
    (dict(tau_e=0.2), "T01", -1),
    (dict(pens_gen=1.0), "B50+M40", -1),
    (dict(lev_mult=1.375, deductibility=1.0), "B50", -1),
    (dict(own_mult=0.7), "B50", -1),
    (dict(r_B_shift=-0.03), "M40", -1),
    (dict(dlnqE_once=np.log(1.5)), "top1", +1),
])
def eco_143_channel_signs(policy, metric, sign):
    w0, lab = wg.start_state(P, runs=1)
    w0 = wg.run_years(w0, lab, P, years=150, top_rate=0.5)
    base = metric_of(wg.shares(simulate(w0, lab, {}, 20)), metric)
    alt = metric_of(wg.shares(simulate(w0, lab, policy, 20)), metric)
    assert sign * (alt - base) > 0


def eco_147_transition_speed():
    w0, lab = wg.start_state(P, runs=1)
    w55 = wg.run_years(w0, lab, P, years=200, top_rate=0.70)
    path = wg.run_years(w55, lab, P, years=200, top_rate=0.28, keep_path=True)
    hl = wg.half_life(wg.shares(path)[:, 0, 4])
    assert 15 <= hl <= 35, hl


# ---------------- demographics ----------------
def eco_080_cohort_identity():
    rng = np.random.default_rng(3)
    pop = rng.uniform(0.5, 1.5, (4, 2, P["ages"]))
    war = 0.01 * pop
    mig = rng.normal(0, 0.001, pop.shape)
    nxt, f = dm.step(pop, np.full(4, 3.0), np.full(4, 60.0), P, war_deaths=war, net_mig=mig)
    lhs = nxt.sum(axis=(1, 2))
    rhs = pop.sum(axis=(1, 2)) + f["births"] - f["deaths"] - f["war"] + f["mig"]
    assert np.allclose(lhs, rhs, rtol=1e-9)
    assert np.all(nxt + 1e-12 >= np.minimum(mig, 0))


def eco_081_band_interfaces():
    f = dm.fertility_schedule(P)
    bands = f[15:50].reshape(7, 5).sum(axis=1)
    assert np.allclose(bands, P["fert_shape_5y"] / P["fert_shape_5y"].sum(), rtol=1e-9)
    x = np.random.default_rng(4).uniform(size=(3, 2, P["ages"]))
    assert np.allclose(dm.band_totals(x).sum(axis=-1), x.sum(axis=-1), rtol=1e-12)


def eco_082_life_table_hits_e0():
    rng = np.random.default_rng(5)
    for y, h in zip(rng.uniform(0.1, 10, 100), rng.uniform(0, 1, 100)):
        e0 = dm.e0_target(y, P, health=h)
        q = dm.life_table_q(e0)
        lx = np.concatenate([[1.0], np.cumprod(1 - q[:-1])])
        assert abs(dm.e0_of(lx) - e0) < 0.1


def eco_083_fertility_bounds_and_transition():
    y = np.random.default_rng(6).lognormal(0, 2, 10**4)
    t = dm.tfr(y, P)
    assert np.all((t >= 1.0) & (t <= 7.5))
    from scipy.optimize import brentq
    y0 = brentq(lambda v: dm.tfr(v, P) - 6.0, 1e-3, 1e3)
    assert dm.tfr(4 * y0, P) < 2.5


# ---------------- helpers ----------------
def simulate(w, lab, policy, years):
    p = dict(P)
    if "r_B_shift" in policy:
        p["r_B"] = P["r_B"] + policy["r_B_shift"]
    pol = {k: v for k, v in policy.items() if k not in ("r_B_shift", "dlnqE_once")}
    if "dlnqE_once" in policy:
        w = wg.run_years(w, lab, p, years=1, top_rate=0.5, dlnqE=policy["dlnqE_once"], **pol)
        years -= 1
    return wg.run_years(w, lab, p, years=years, top_rate=0.5, **pol)


def metric_of(s, metric):
    s = s[0]
    return dict(T01=s[4], B50=s[0], M40=s[1], U9=s[2], top1=s[3] + s[4])[metric] if metric != "B50+M40" else s[0] + s[1]


def random_policy(rng, w, lab):
    runs = w.shape[0]
    r = wg.group_net_returns(P)
    y = lab * (w @ GROUP_POP / P["beta_wy"])[:, None] + r * w
    tau = rng.uniform(0.1, 0.8, (runs, 1)) * np.array([0.3, 0.5, 0.8, 1.0, 1.0])
    return dict(Yd=(1 - tau) * y, tau_k=0.8 * tau, tau_w=rng.uniform(0, 0.01, (runs, 1)) * np.array([0, 0, 0.5, 1, 1]),
                tau_e=rng.uniform(0, 0.6, (runs, 1)), pens_gen=rng.uniform(0, 1, runs),
                lev_mult=rng.uniform(0.8, 1.4, runs), own_mult=rng.uniform(0.6, 1.2, runs),
                deductibility=rng.uniform(0, 1, runs), dlnqE=rng.normal(0, 0.15, runs), dlnqH=rng.normal(0, 0.08, runs),
                W_hh_next=(w @ GROUP_POP) * (1 + rng.normal(0.02, 0.02, runs)))


def top_bracket_base(h):
    o = np.argsort(h["y"], kind="stable")
    cw = np.cumsum(h["wt"][o])
    thr = h["y"][o][np.argmax(cw > 0.99)]
    return h["wt"] @ np.maximum(h["y"] - thr, 0) / (h["wt"] @ h["y"])


def gini(x, wt):
    o = np.argsort(x, kind="stable")
    x, wt = x[o], wt[o] / wt.sum()
    cx = np.cumsum(wt * x) / (wt @ x)
    cp = np.cumsum(wt)
    return 1 - np.sum(wt * (cx + np.concatenate([[0], cx[:-1]])))
