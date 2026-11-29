"""M2(a) P3 tests: panel coupling, shadow economy, corruption, planned settings, beliefs, projection, P-03o.
Named after WS-03 v0.7 requirement IDs; criteria quoted from spec §5 unless marked (P3 prototype check)."""
import copy
import numpy as np
import pytest
import model
import beliefs as B
import demography as dm
import distribution as D
import panel
import scenarios as sc


@pytest.fixture(scope="module")
def coupled():
    st = model.init("A", runs=2, seed=4, overrides=dict(couple_panel=True))
    for _ in range(24):
        model.step(st, {})
    return st


# ---------------- ECO-034 planned settings ----------------
def eco_034_price_controls_overhang_release():
    h = sc.run("S10_price_release", runs=100, seed=34, years=40)
    yr = sc.START_YEAR + np.arange(h["pi"].shape[0]) // 12
    w = (yr >= 1970) & (yr < 1990)
    ratio = h["pi"][w].mean(0) <= 0.2 * h["pi_true"][w].mean(0) + 1e-9
    overhang = h["overhang"][yr == 1989][-1] >= 0.10
    burst = h["pi"][(yr >= 1990) & (yr < 1991)].max(0) >= 0.5
    assert np.mean(ratio & overhang & burst) >= 0.90


def eco_034_directive_slippage():
    st = model.init("B", runs=1, seed=0)
    model.step(st, dict(shocks=False, regimes=False, invest_directive=0.30, corruption=0.4))
    assert abs(st["i_rate"][0] - 0.30 * (1 - 0.5 * 0.4)) < 1e-12


# ---------------- ECO-041 laws of motion ----------------
def eco_041_partial_adjustment_and_bounds():
    x = D.adjust(np.array([0.7]), np.array([0.9]), D.LAMBDA_D, D.SIGMA_L_BOUNDS)
    assert abs(x[0] - (0.7 + D.LAMBDA_D * 0.2)) < 1e-9
    rng = np.random.default_rng(41)
    a = np.full(10_000, 2.0)
    for _ in range(50):
        a = D.adjust(a, rng.uniform(-5, 10, a.size), D.LAMBDA_D, D.ALPHA_L_BOUNDS)
        assert np.all((a >= D.ALPHA_L_BOUNDS[0]) & (a <= D.ALPHA_L_BOUNDS[1]))


def eco_041_coupled_target_moves_shape(coupled):
    st = copy.deepcopy(coupled)
    s0 = st["dist"]["sigma_L"].copy()
    D.update_wealth(st, dict(sigma_L_target=0.9))
    assert np.allclose(st["dist"]["sigma_L"], s0 + D.LAMBDA_D * (0.9 - s0), atol=1e-12)


# ---------------- ECO-042 / 045 per-household taxes and incidence ----------------
def eco_042_new_bracket_from_content(coupled):
    hh = D.build(coupled, 0)
    base = coupled["dist"]["schedule"]
    more = dict(thresholds=base["thresholds"] + [20.0], rates=base["rates"] + [0.9])   # data only, no code change
    r0, r1 = (D.evaluate(coupled, hh, s)["lab_rate"] for s in (base, more))
    assert r1 > r0
    lab = hh["lab"] * (hh["role"] != 2)
    rev = lambda t: hh["wt"] @ panel.bracket_tax(lab, [0.0, t], [0.1, 0.3])[0]
    assert abs(rev(2.0 + 1e-6) - rev(2.0)) < 1e-6 * rev(2.0)


def eco_045_incidence_consistent(coupled):
    hh = D.build(coupled, 0)
    res = D.evaluate(coupled, hh, coupled["dist"]["schedule"])
    assert res["out"]["gini_post"] <= res["out"]["gini_pre"]
    eff = (hh["y"] - hh["yd"]) / hh["y"]
    assert np.all((eff >= -1e-12) & (eff <= 1))


def eco_045_bottom_transfer_raises_mpc_more_than_top_cut(coupled):
    hh = D.build(coupled, 0)
    base = D.evaluate(coupled, hh, coupled["dist"]["schedule"])["mpc_raw"]
    yd, wt = hh["yd"].copy(), hh["wt"]
    gift = 0.01 * (wt @ yd)
    mpc = lambda y: (wt @ (D.MPC_BIN[hh["bin"]] * y)) / (wt @ y)
    bottom, top = hh["bin"] <= 3, hh["bin"] >= 16
    to_bottom = yd + bottom * gift / (wt @ bottom)
    to_top = yd + top * gift / (wt @ top)
    assert mpc(to_bottom) > base > mpc(to_top)


def eco_045_mpc_by_bin_normalized():
    st = model.init("A", runs=1, seed=0, overrides=dict(couple_panel=True))
    assert np.all(np.diff(D.MPC_BIN) < 0) and D.MPC_BIN[0] == 0.9 and abs(D.MPC_BIN[-1] - 0.3) < 1e-12
    assert st["mpc_eff"][0] == st["p"]["mpc"] and abs(st["tax_lab_eff"][0] - st["p"]["tax"]["lab"]) < 1e-12


# ---------------- ECO-046 shadow economy ----------------
def eco_046_shadow_formula_bounds_base():
    st = model.init("A", runs=1, seed=0)
    c, p = st["p"]["shadow_coef"], st["p"]
    ctrl = dict(regulation=0.4, corruption=0.2, enforcement=1.5)
    want = c["sh0"] + c["beta_T"] * model.revenue_share(st, ctrl) + c["beta_R"] * 0.4 + c["beta_c"] * 0.2 - c["beta_E"] * 1.5
    assert abs(model.shadow_share(st, ctrl)[0] - want) < 1e-12
    rng = np.random.default_rng(46)
    for _ in range(10_000 // 100):
        r = dict(regulation=rng.uniform(0, 5, 100), corruption=rng.uniform(0, 5, 100), enforcement=rng.uniform(0, 5, 100),
                 compliance_mod=rng.uniform(-1, 1, 100))
        s = model.shadow_share(dict(st, R=100), r)
        assert np.all((s >= 0.05) & (s <= 0.65))
    official = 1.0
    revs = []
    for sh in (0.1, 0.3):
        st["shadow"] = np.array([sh])
        revs.append(model.revenue_rate(st, {}) * official / (1 - sh))      # revenue_rate × total GDP
    assert abs(revs[0] - revs[1]) < 1e-12 * revs[0]


# ---------------- ECO-047 corruption leakage ----------------
def eco_047_leakage_rents():
    st = model.init("A", runs=1, seed=0)
    o = model.step(st, dict(shocks=False, regimes=False, corruption=0.5))       # runtime input, not the archetype
    appropriation = st["disc_m"] * 12 / st["Pl"]
    assert abs(st["leak"][0] - 0.2) < 1e-12
    rents = st["rents"]["leakage"]
    assert np.allclose(rents, 0.2 * o["flows"]["spending"] * 12 / st["Pl"], rtol=1e-9)


# ---------------- ECO-100–103 beliefs, projection, statistics ----------------
def eco_100_truth_keyed_and_beliefs_narrow():
    a = model.init("A", runs=5, seed=9, overrides=dict(sample_truth=True))["truth"]
    b = model.init("A", runs=2, seed=9, overrides=dict(sample_truth=True))["truth"]
    assert all(np.array_equal(a[k][:2], b[k]) for k in a)
    st = model.init("A", runs=3, seed=9, overrides=dict(sample_truth=True, beliefs=True))
    sd0 = {k: v.copy() for k, v in st["belief_sd"].items()}
    for _ in range(20):
        B.observe(st)
    assert all(np.all(st["belief_sd"][k] < 0.5 * sd0[k]) for k in sd0)


def eco_101_projection_reads_view_only():
    st = model.init("A", runs=2, seed=1, overrides=dict(sample_truth=True, beliefs=True))
    view = B.polity_view(st)
    assert "truth" not in view
    out = B.project(view, horizon=12)
    assert set(out) == {"mid", "pessimistic", "optimistic"} and out["mid"]["Y"].shape == (12, 2)


def eco_102_projection_exact_then_degrades():
    st = model.init("A", runs=3, seed=5, overrides=dict(sample_truth=True, beliefs=True, belief_rel_sd=0.0))
    proj = B.project(B.polity_view(st), horizon=60, cases=False)["mid"]["Y"]
    sim = []
    for _ in range(60):
        model.step(st, dict(shocks=False, regimes=False))
        sim.append(st["Y"].copy())
    assert np.max(np.abs(proj / np.array(sim) - 1)) <= 1e-9                   # full 60-month path
    assert np.median(sc.s17_projection(0.30, runs=200)) > np.median(sc.s17_projection(0.05, runs=200))


def eco_103_official_stats_bias():
    reported, parts = B.official_stats(np.array([2.0, 3.0]), stat_bias=0.2, noise_sd=0.0)
    assert np.allclose(reported, [2.4, 3.6], rtol=1e-12)
    assert np.allclose(parts["statistical discrepancy"], [0.4, 0.6], rtol=1e-12)


# ---------------- P-03o attainment by sex and band (P3 prototype check, pending write-back) ----------------
def eco_p03o_attainment_bands():
    st = model.init("C", runs=2, seed=0)
    b0 = dm.attainment_bands(st["att"], st["pop"])
    for _ in range(12 * 30):
        model.step(st, {})
    b1 = dm.attainment_bands(st["att"], st["pop"])
    assert b1.shape == (2, 2, 21, 2)
    assert np.all((b1 >= 0) & (b1 <= 1)) and np.all(b1[..., 1] <= b1[..., 0] + 1e-12)
    assert np.all(b1[:, 1, 5, 0] <= b1[:, 0, 5, 0]) and np.all(b1[:, :, 5, 0] > b0[:, :, 5, 0])
    assert np.all(b1[:, :, :3, :] == 0)                                    # under-15 bands hold no completions


# ---------------- coupling integrity ----------------
def eco_133_coupled_deterministic():
    a = sc.run("P3_coupled_A", runs=2, seed=7, years=6)
    b = sc.run("P3_coupled_A", runs=2, seed=7, years=6)
    assert all(np.array_equal(a[k], b[k]) for k in sc.RECORD) and all(np.array_equal(a["dist"][k], b["dist"][k]) for k in a["dist"])


def eco_p3_coupled_identities_and_keys(coupled):
    h = sc.run("P3_coupled_B", runs=2, seed=0, years=8, keep_flows=True)
    assert h["clamp_hits"] == 0
    for o in h["flows"]:
        f = o["flows"]
        assert np.allclose(f["revenue"] + f["reserves"] + f["money"] + f["bonds"] + f["bailout"],
                           f["spending"] + f["mandatory"] + f["interest"] + f["repay"] + f["surplus_to_treasury"], rtol=1e-9)
    k = D.econ_outcomes(coupled, 0)
    assert abs(k["pop"].sum() - 1) < 1e-12 and np.all(k["role"] >= 0) and np.all(k["bin"] < 20)
