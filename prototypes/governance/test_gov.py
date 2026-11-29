"""M2(c) acceptance tests, named after the WS-04 requirement they check (spec v0.4 §5, as revised in FINDINGS.md).

Batch sizes are reduced for CI; report.py runs the full counts. Run: pytest -q (≈ 10 min on 2 cores).
"""
import pickle
import pathlib
import numpy as np
import pytest
import gov as G
import presets as Pr
import scenarios as S
import stubs as St
from params import P

OUT = pathlib.Path(__file__).parent / "out"


@pytest.fixture(scope="session")
def s1():
    f = OUT / "S1_s1.pkl"
    if f.exists():
        return pickle.load(open(f, "rb"))
    return S.s1_baseline(n=40, seed=1)


@pytest.fixture(scope="session")
def g_small():
    ids = [Pr.PIDX[nm] for nm in Pr.HIGH_FI for _ in range(5)]
    g = G.Gov(ids, seed=21)
    for _ in range(36):
        g.step()
    return g


# ---------- unit-level identities
def gov_003_random_constitutions_playable():
    o = S.s8_random(n=300, T=120)
    assert o["finite"].all()
    assert o["clout_err"] < 1e-9 and o["q_err"] < 1e-9


def gov_007_clout_two_pass(g_small):
    g = g_small
    W = g.Weff
    c_rebuilt = (1 - W[:, Pr.EXE])[:, None] * g.cminus + W[:, Pr.EXE][:, None] * g.q[:, :, Pr.EXE]
    assert np.abs(c_rebuilt - g.c).max() < 1e-12
    assert np.abs(g.q[:, :, Pr.EXE].sum(1) - 1).max() < 1e-12


def gov_011_membership_conserves_headcount(g_small):
    g = g_small
    m = g.m
    assert (m >= 0).all() and (m.sum(1) <= 1 + 1e-12).all()
    apolitical = (g.e["pop"][None] * (1 - m.sum(1))).sum(1)
    assert np.abs(g.h.sum(1) + apolitical - g.e["pop"].sum()).max() < 1e-12


def gov_033_rents_dilute_with_W():
    """Linear form (spec): doubling ρ halves prv for coalition factions; outsiders get 0."""
    base = Pr.PRESETS[Pr.PIDX["single_party"]]
    p2 = dict(base); p2["rho"] = 2 * base["rho"]; p2["name"] = "sp2"
    presets = list(Pr.PRESETS) + [p2]
    out = []
    for pid in (Pr.PIDX["single_party"], len(Pr.PRESETS)):
        g = G.Gov([pid] * 4, seed=33, P=dict(prv_form="linear"), presets=presets)
        g.C = np.broadcast_to(g.C[0], g.C.shape).copy()
        g.power(); g.axes()
        out.append(g.terms()["prv"])
    a, b = out
    inC = a > 0
    assert inC.any() and np.allclose(b[inC], a[inC] / 2, rtol=1e-9)
    assert (b[~inC] == 0).all()


def gov_034_loyalty_secures_one_minus_rho(g_small):
    g = g_small
    rho = g.T["rho"][g.pid][:, None]
    lhs = np.arctanh(np.clip(g.Lam, -1 + 1e-15, 1 - 1e-15)) * P["u_s"]
    rhs = g.U - rho * g.prvA
    mask = g.C_at_lam & g.active & (np.abs(g.Lam) < 0.999)
    assert np.abs(lhs - rhs)[mask].max() < 1e-9


def gov_053_coup_logit_formula():
    """Analytic fixture: ℓ = c0 + cL(−Λ) + cK κ + cR R + cLg(1−L) + cH H − cX χ + shifts."""
    Lam = np.array([[-0.5, 0.2]]); kap = np.array([[0.6, 0.4]]); C = np.array([[True, False]])
    R, L, H, chi, sh = np.array([0.3]), np.array([0.4]), np.array([2.0]), np.array([0.5]), np.array([np.log(3)])
    got = G.coup_logit(P, Lam, kap, R, L, H, chi, sh, C)
    want = (P["c0"] + P["cL"] * 0.5 + P["cK"] * 0.6 + P["cR"] * 0.3 + P["cLg"] * 0.6 + P["cH"] * 2 - P["cX"] * 0.5 + np.log(3),
            P["c0"] - P["cL"] * 0.2 + P["cK"] * 0.4 + P["cR"] * 0.3 + P["cLg"] * 0.6 + P["cH"] * 2 - P["cX"] * 0.5 + np.log(3))
    assert np.abs(got[0] - np.array(want)).max() < 1e-12


def gov_053_hazard_frequency_matches_probability():
    """Coup attempts in a batch match the summed per-tick hazards (Σp ≈ attempts, small-p regime) within 3 SE + 3%."""
    g = G.Gov([Pr.PIDX["military_junta"]] * 200, seed=53).run(240)
    expected, got = g.rec["pcoup"].sum(), g.rec["coup_att"].sum()
    assert abs(got - expected) < 3 * np.sqrt(expected) + 0.03 * expected


def gov_056_coup_trap_one_logit_per_two_coups():
    assert abs(P["cH"] * 2 - 1.0) < 1e-12


def gov_059_one_irregular_change_per_tick():
    g = G.Gov([Pr.PIDX["military_junta"]] * 50, seed=59, P=dict(c0=10.0, r0=10.0, purge_blocks=False))
    g.run(24)
    changes = g.rec["coup_ok"].astype(int) + g.rec["rev_ok"].astype(int)
    assert changes.max() <= 1
    assert (g.rec["coup_att"] & g.rec["rev_att"]).sum() == 0     # coups first; no revolution in a coup tick


# ---------- selectorate (GOV-035 as revised by G-15)
def gov_035_selectorate_tradeoff_small_W():
    o = S.gov035(n=20, K_level=0.05)
    for nm in ("single_party", "personalist", "military_junta"):
        dr, dp = o[nm]
        assert dr > dp, nm
    for nm in S.BAND_OF:
        if S.BAND_OF[nm] == "democracy":
            dr, dp = o[nm]
            assert dp > dr, nm


# ---------- elections
def gov_044_unhappier_electorates_remove_incumbents():
    rates = []
    for shift in (-0.10, 0.0, 0.10):
        g = G.Gov([Pr.PIDX["parliamentary_republic"]] * 300, seed=44)
        g.b = g.b + shift
        g.run(48 * 4)
        e, lost = g.rec["elec"], g.rec["elec_lost"]
        rates.append((lost.sum() / e.sum(), np.sqrt(0.25 / e.sum())))
    (r0, s0), (r1, s1_), (r2, s2) = rates
    assert r0 > r1 > r2
    assert (r0 - r1) > 3 * np.hypot(s0, s1_) and (r1 - r2) > 3 * np.hypot(s1_, s2)


# ---------- calibration and boundedness (S1)
def gov_057_coup_and_revolution_bands(s1):
    ck = S.check_bands(s1["stats"])
    coup_fail = [nm for nm, c in ck.items() if not c["coup"]]
    assert not coup_fail, coup_fail


def gov_057_duration_bands(s1):
    """v0.5: Kaplan–Meier median spell of the start regime (G-13)."""
    ck = S.check_bands(s1["stats"])
    bad = [nm for nm, c in ck.items() if not c["dur"]]
    assert not bad, [(nm, s1["stats"][nm]["median"]) for nm in bad]


def gov_057_coup_success_share(s1):
    st = s1["stats"]
    att = sum(s["coup_att"] for s in st.values()); ok = sum(s["coup_ok"] for s in st.values())
    assert 0.35 <= ok / att <= 0.65


def gov_058_bounded(s1):
    b = s1["bounded"]
    assert b["finite"] and b["R_high"] < 0.05 and b["K_pinned"] < 0.05 and b["pin_runs"] < 0.05


# ---------- gating
def gov_063_more_vetoes_fewer_accepted():
    acc = S.gov063(n=60, trials=30)
    assert all(a >= b - 1e-12 for a, b in zip(acc, acc[1:]))
    assert acc[0] > acc[-1]


def gov_052_corruption_floor_pace():
    r = S.s9_spoils_ramp(n=40)
    assert r["max_drop"] <= r["bound"] + 1e-12


def gov_067_unity_media_amplifies():
    u = S.s9_unity(n=40)
    free = u[(0, 3)]["L"] - u[(0, 0)]["L"]; cens = u[(2, 3)]["L"] - u[(2, 0)]["L"]
    assert cens > 2.0 * free > 0


# ---------- reform
def gov_076_reform_success_falls_with_vetoes_and_distance():
    o = S.s4_reform(n=80, theta_r=0.35, steps=("power",))
    acc = [o[(k, "power")]["ratified"] for k in range(4)]
    assert all(a >= b for a, b in zip(acc, acc[1:])) and acc[0] > acc[-1]
    d = S.s4_reform(n=80, theta_r=0.35, n_vetoes=(1,), steps=("bins14", "universal"))
    assert d[(1, "bins14")]["ratified"] >= d[(1, "universal")]["ratified"]


# ---------- macro tier
def gov_091_promotion_shift_conserves_sigma():
    ids = [Pr.PIDX[nm] for nm in Pr.HIGH_FI for _ in range(5)]
    assert S.tier_roundtrip(ids, sigma_target=np.linspace(-0.5, 0.5, len(ids))) < 1e-6


def gov_092_macro_matches_high_fidelity(s1):
    import macro_cal
    cal = macro_cal.load()
    st = S.s7_macro(n=200, seed=7_002, P=dict(macro_offsets=cal))
    bad = []
    for nm in Pr.HIGH_FI:
        hi, lo = s1["stats"][nm]["coup_rate"], st[nm]["coup_rate"]
        if hi > 0.002 and not (hi / 1.5 <= lo <= hi * 1.5):
            bad.append((nm, round(hi, 4), round(lo, 4)))
    assert not bad, bad


# ---------- S2 headline
def s2_oligarchy_has_more_irregular_exits_under_squeeze():
    o = S.s2_squeeze(n=200, arm="a_cut_spending")
    olig, demo = o["oligarchic_republic"], o["parliamentary_republic"]
    assert olig["irregular"] - demo["irregular"] > 3 * np.hypot(olig["irregular_se"], demo["irregular_se"])


# ---------- v0.5 additions
def gov_009_federal_overlay():
    for p in Pr.PRESETS:
        f = Pr.federal(p)
        assert abs(f["W"].sum() - 1) < 1e-12 and abs(f["W"][Pr.REG] - 0.15) < 1e-12
        assert f["veto"][Pr.REG] & Pr.VR and p["W"][Pr.REG] == 0
        take = p["W"][[Pr.EXE, Pr.LEG]] - f["W"][[Pr.EXE, Pr.LEG]]
        assert abs(take.sum() - 0.15) < 1e-12 and np.allclose(take * p["W"][[Pr.EXE, Pr.LEG]].sum(), 0.15 * p["W"][[Pr.EXE, Pr.LEG]])
    presets = list(Pr.PRESETS) + [Pr.federal(Pr.PRESETS[Pr.PIDX["parliamentary_republic"]])]
    g = G.Gov([len(Pr.PRESETS)] * 4, seed=9, presets=presets).run(12)
    mp = g.m * g.e["pop"][None, None]
    b = (mp * (1 + Pr.RURAL_OVERWEIGHT * (Pr.KS == 0))[None, None]).sum(2)
    assert np.abs(g.q[:, :, Pr.REG] - b / b.sum(1, keepdims=True)).max() < 1e-12     # φ = 1: pure Territorial
    assert np.abs(g.c.sum(1) - 1).max() < 1e-9


def gov_046_extrication():
    P = G.P_DEFAULT
    g = G.Gov([Pr.PIDX["military_junta"]] * 200, seed=46, P=dict(ext_0=20.0)).run(1)    # certain exit (test override)
    assert (g.pid == Pr.PIDX["presidential_republic"])[g.ext_ok].all() and g.ext_ok.sum() > 150
    assert not (g.ext_ok & (g.rec["coup_ok"][:, 0] | g.rec["rev_ok"][:, 0])).any()
    assert (g.trans[g.ext_ok] > 0).all() and (g.prev_pid[g.ext_ok] == Pr.PIDX["military_junta"]).all()
    h = G.Gov([Pr.PIDX["single_party"]] * 50, seed=46, P=dict(ext_0=20.0)).run(12)
    assert h.rec["ext_ok"].sum() == 0


def gov_073_convex_transition_and_consolidation():
    P = G.P_DEFAULT
    g = G.Gov([Pr.PIDX["parliamentary_republic"]] * 2, seed=73)
    g.consD[:] = [0.3, 0.9]; g.trans[:] = 5; g.cons_t[:] = np.inf
    g.step()
    lc0 = G.coup_logit(P, g.Lam, g.kappa, g.R, g.L, g.H, g.chi, np.log(1 + (g.consD / P["D_g"]) ** 2) + g.fat, g.C)
    assert np.abs(np.where(g.p_coup > 0, g.lc - lc0, 0)).max() < 1e-9
    assert np.log(1 + (0.9 / P["D_g"]) ** 2) > 3 * np.log(1 + (0.3 / P["D_g"]) ** 2)   # one step of 3D costs more than 3 steps


def gov_077_strength_raises_reform_support():
    hi = S.s10_concession(n=120, band="High", horizon=24)["support"]
    md = S.s10_concession(n=120, band="Medium", horizon=24)["support"]
    nod = S.s10_concession(n=120, band="High", horizon=24, P=dict(expected_exec=False, k_surv=0.0))["support"]
    assert hi > md
    assert hi != nod


def gov_078_gradual_safer_than_rapid():
    one = S.s10_concession(n=200, force=True)
    three = S.s10_concession(n=200, force=True, steps=3)
    se = np.hypot(np.sqrt(one["restored"] * (1 - one["restored"]) / 200), np.sqrt(three["restored"] * (1 - three["restored"]) / 200))
    assert one["restored"] - three["restored"] > 3 * se


# ---------- coupled to the M2(a) P3 economy (POAM #63/#84)
@pytest.fixture
def m2a_pair():
    import econ_m2a as E
    z = dict(invest=np.zeros(2), unrest=np.zeros(2), capital_loss=np.zeros(2), output_loss=np.zeros(2))
    x = np.tile(Pr.X0, (2, 1))
    stub = St.Econ(2, np.random.default_rng(0), P).step(0, x, np.full(2, 0.2), z)
    econ = E.EconM2a(2, None, P, seed=3)
    return stub, econ, econ.step(0, x, np.full(2, 0.2), z), x, z


def m2a_adapter_matches_stub_interface(m2a_pair):
    """WS-03 §2.4 → WS-04 contract: the M2(a) adapter returns every field the stub does, with the same shapes; keys map one-to-one."""
    import econ_m2a as E
    stub, _, e, _, _ = m2a_pair
    assert set(stub) <= set(e)
    for k in stub:
        assert np.shape(e[k]) == np.shape(stub[k]), k
    assert abs(e["pop"].sum() - 1) < 1e-9 and (e["pop"] >= 0).all()
    gk = E.gov_index()
    assert sorted(gk[gk >= 0]) == list(range(Pr.NK))
    assert np.isfinite(e["y"]).all() and (e["y"] > 0).all()


def g24_inflation_incidence_reaches_keys(m2a_pair):
    """G-24 channel (F-32): under inflation, net-nominal-asset losses fall on the top bins, not the bottom half;
    switching the channel off removes them."""
    _, econ, _, x, z = m2a_pair
    econ.cost_push = 0.015
    for t in range(1, 13):
        e = econ.step(t, x, np.full(2, 0.2), z)
    pop = e["pop"]
    share = lambda m: (pop * e["infl_loss"] * m).sum(1) / (pop * e["y"] * m).sum(1)
    assert (e["infl"] > 0.05).all()
    assert (share(Pr.KB >= 18) > 0.02).all() and (share(Pr.KB < 10) < share(Pr.KB >= 18) / 3).all()
    econ.infl_channel = False
    assert np.abs(econ.step(13, x, np.full(2, 0.2), z)["infl_loss"]).max() == 0


def gov_095_coupled_run_deterministic():
    """GOV-095 on the coupled path: same seed, 120 ticks, every recorded array identical."""
    a = G.Gov([Pr.PIDX["oligarchic_republic"]] * 2, seed=4, econ=S.m2a(4)).run(120)
    b = G.Gov([Pr.PIDX["oligarchic_republic"]] * 2, seed=4, econ=S.m2a(4)).run(120)
    assert a.rec.keys() == b.rec.keys()
    for k in a.rec:
        assert np.array_equal(a.rec[k], b.rec[k]), k


def s2_coupled_oligarchy_has_more_irregular_exits():
    """S2 headline on the M2(a) economy, 800 runs per regime (G-30): out/coupled_s2.pkl (200 runs) pooled with
    out/coupled_s2_n600_s12.pkl (600 runs); see run_coupled.py."""
    import coupled_report as CR
    f, f2 = OUT / "coupled_s2.pkl", OUT / "coupled_s2_n600_s12.pkl"
    if not (f.exists() and f2.exists()):
        pytest.skip("run python run_coupled.py --seed 2 and --s2-only --runs 600 --seed 12")
    res, big = pickle.load(open(f, "rb")), pickle.load(open(f2, "rb"))
    for arm in S.ARMS:
        o, d = (CR.pool(res[f"S2:{arm}"][nm], big[arm][nm], 200, 600) for nm in ("oligarchic_republic", "parliamentary_republic"))
        assert o["irregular"] - d["irregular"] > 3 * np.hypot(o["irregular_se"], d["irregular_se"]), arm
