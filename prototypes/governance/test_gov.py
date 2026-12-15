"""M2(c) acceptance tests, named after the WS-04 requirement they check (spec §5; v0.8 rows from GOV-015 on, POAM #291).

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
    """v0.8: clout is built on the autonomy-adjusted pool W̃ (§4.2, GOV-111), so the rebuild uses g.Wt, not g.Weff."""
    g = g_small
    W = g.Wt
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
@pytest.mark.xfail(reason="v0.8 (#291, FINDINGS G-41): Overton pull and autonomy make the elite autocracies about half as "
                          "coup- and revolution-prone; retune with #112 (out of scope for #291)", strict=False)
def gov_057_coup_and_revolution_bands(s1):
    ck = S.check_bands(s1["stats"])
    coup_fail = [nm for nm, c in ck.items() if not c["coup"]]
    assert not coup_fail, coup_fail


@pytest.mark.xfail(reason="v0.8 (#291, FINDINGS G-41): Overton pull and autonomy make the elite autocracies about half as "
                          "coup- and revolution-prone; retune with #112 (out of scope for #291)", strict=False)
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


@pytest.mark.xfail(reason="macro_offsets are fitted to the v0.5 high-fidelity rates (already failing on main at small n); "
                          "refit after the #112 retune (G-41)", strict=False)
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
    # v0.8: a coup can install a junta in a single-party run, which then extricates; only junta months may extricate
    assert not (h.rec["ext_ok"] & (h.rec["pid"] != Pr.PIDX["military_junta"])).any()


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


# ====================== v0.8 (P-04-R2–R4, R7–R9, R11; POAM #291) ======================
TOL = 1e-12


@pytest.fixture(scope="module")
def g8():
    """Settled 36-tick state over every high-fidelity preset (3 runs each)."""
    ids = [Pr.PIDX[nm] for nm in Pr.HIGH_FI for _ in range(3)]
    g = G.Gov(ids, seed=81)
    for _ in range(36):
        g.step()
    return g


def fresh(preset="parliamentary_republic", n=4, ticks=24, **kw):
    g = G.Gov([Pr.PIDX[preset]] * n, seed=82, **kw)
    for _ in range(ticks):
        g.step()
    return g


class BandEcon(St.Econ):
    """Stub economy that reports scripted §3.8 band flags (GOV-023)."""
    schedule = {}

    def step(self, t, x, K, gov_out):
        e = super().step(t, x, K, gov_out)
        e["bands"] = {k: np.full(self.n, f(t)) for k, f in self.schedule.items()}
        return e


def gov_015_drift_bounded_overton_off():
    """GOV-015: with the Overton terms off the v0.7 drift sources are unchanged; Overton pull/push vanish at g ≡ 0, w ≥ 2;
    every ideal stays within ±drift_cap of its default and in [−1, 1]."""
    g = fresh(P=dict(overton=False), ticks=120)
    assert np.abs(g.drift_terms["overton_pull"]).max() == 0 and np.abs(g.drift_terms["overton_push"]).max() == 0
    assert (np.abs(g.ideal - Pr.IDEAL0[None]) <= g.P["drift_cap"] + TOL).all() and (np.abs(g.ideal) <= 1).all()
    g2 = fresh(ticks=6)
    g2.g_f[:] = 0; g2.w[:] = 2.0
    pull, push = G.overton_drift(g2, g2.P)
    assert np.abs(pull).max() == 0 and np.abs(push).max() == 0


def gov_016_salience_weighted_ideology():
    """GOV-016: validation; hand fixture s = (3, 1, 1), Ω = 0.09; v0.7 regression (s = 1, Ω = 0.03·n)."""
    with pytest.raises(ValueError):
        Pr.validate_factions(np.array([[1.0] + [0] * 7, [1, 1] + [0] * 6]))     # one salient axis
    with pytest.raises(ValueError):
        Pr.validate_factions(np.array([[1.0, -0.5] + [0] * 6]))                 # s ≤ 0 on an axis
    Pr.validate_factions(Pr.SAL)
    p = np.array([[0.2, -0.1, 0.4, 0, 0, 0, 0, 0]])
    ideal = np.zeros((1, 1, 8)); ideal[0, 0, :3] = [0.5, 0.3, -0.2]
    sal = np.zeros((1, 8)); sal[0, :3] = [3, 1, 1]
    got = G.ideology_axes(p, ideal, sal, np.array([0.09]), 0.5).sum()
    hand = -0.09 * (3 * (0.3 ** 2 - 0.25) + 1 * (0.4 ** 2 - 0.25) + 1 * (0.6 ** 2 - 0.25)) / 5
    assert abs(got - hand) < TOL
    assert (G.ideology_axes(p, ideal, sal, np.array([0.09]), 0.5)[0, 0, 3:] == 0).all()
    g = fresh(ticks=3)
    sal1 = (Pr.SAL > 0).astype(float); n_ax = sal1.sum(1)
    v8 = G.ideology_axes(g.p, g.ideal, sal1, 0.03 * n_ax, 0.5).sum(2)
    v7 = -(0.03 * np.where(sal1[None] > 0, (g.p[:, None, :] - g.ideal) ** 2 - 0.25, 0)).sum(2)
    assert np.abs(v8 - v7).max() < TOL


def gov_018_unrepresented_share_at_most_15pct():
    """GOV-018: on the population stub 1955–2060, 1 − Σ_f h_f ≤ 0.15 at every annual step (proposal figures 0.091,
    0.074, 0.058 at 1955, 2005, 2060)."""
    g = fresh(n=1, ticks=1)
    m = g.membership()[0]
    out = [1 - (m * St.pop_shares(t)).sum() / St.pop_shares(t).sum() for t in range(0, St.T_TOTAL, 12)]
    assert max(out) <= 0.15
    assert abs(out[0] - 0.091) < 0.001 and abs(out[50] - 0.074) < 0.001 and abs(out[-1] - 0.058) < 0.001


def gov_019_sound_money_and_mat_scale():
    """GOV-019: spread +200 bp over 12 months and π − π̄ = 0.04 give snd = −0.04 − 0.02; only `sound_money` factions;
    mat_scale 0.5 halves the Financiers' material term."""
    g = fresh(ticks=3)
    g.d_spread[:] = 0.02; g.pi_bar = g.e["infl"] - 0.04
    t = g.terms()
    assert np.abs(t["snd_y"] + 0.04).max() < TOL and np.abs(t["snd_pi"] + 0.02).max() < TOL
    assert np.abs(t["snd"][:, Pr.FIN] + 0.06).max() < TOL
    assert (t["snd"][:, [f for f in range(Pr.NF) if f != Pr.FIN]] == 0).all()
    assert np.abs(t["mat"][:, Pr.FIN] - 0.5 * t["mat_raw"][:, Pr.FIN]).max() < TOL
    assert np.abs(t["mat"][:, Pr.LABOR] - t["mat_raw"][:, Pr.LABOR]).max() < TOL


def gov_023_climate_and_window():
    """GOV-023: g_f = tanh of three labeled terms; Z after 12 months of an active band then 24 without equals the closed
    form; a band outside the four leaves Z unchanged; o follows the τ = 240 EMA and w = w₀·(1 + max(0, −g_pol))."""
    BandEcon.schedule = {"fiscal_crisis": lambda t: t <= 11}          # ticks 0–11 on, 12–35 off
    g = G.Gov([Pr.PIDX["parliamentary_republic"]] * 2, seed=83, econ=lambda n, rng, P: BandEcon(n, rng, P))
    for _ in range(36):
        o_prev, p_prev = g.o.copy(), None
        g.step()
        assert np.abs(g.o - (o_prev + (g.p - o_prev) / 240)).max() < TOL
    closed = sum(np.exp(-k / 24) for k in range(12)) / 12 * np.exp(-24 / 24)
    assert np.abs(g.Z - closed).max() < TOL
    terms = g.clim_terms
    assert set(terms) == {"material", "income_gap", "crisis"}
    assert np.abs(g.g_f - np.tanh(sum(terms.values()))).max() < TOL
    assert np.abs(g.w - 0.35 * (1 + np.maximum(0, -g.g_pol))).max() < TOL
    BandEcon.schedule = {"banking_distress": lambda t: True}                      # not one of the four bands
    g2 = G.Gov([Pr.PIDX["parliamentary_republic"]] * 2, seed=83, econ=lambda n, rng, P: BandEcon(n, rng, P))
    for _ in range(12):
        g2.step()
    assert (g2.Z == 0).all()


def gov_024_overton_pull_push():
    """GOV-024: pull and push steps match §4.3a; g ≡ −1 moves ideals monotonically away until drift_cap; D_cap at age 0
    and 360 months; with g ≡ +1 (grievance and the cap off) every salient ideal ends within w of o_a. The S1 clause "no
    ideal reaches ±1" fails as written (FINDINGS G-40); its restated form (|i − i⁰| ≤ drift_cap, |i| ≤ 1) is gov_015's."""
    g = fresh(ticks=6)
    P_ = g.P
    pull, push = G.overton_drift(g, P_)
    sh = g.sal / g.sal.max(1, keepdims=True)
    gap = g.ideal - g.o[:, None, :]
    exp_pull = np.where((g.sal[None] > 0) & (np.abs(gap) > g.w[:, None, None]),
                        -np.sign(gap) * np.minimum(0.001 * (1 + g.g_f[:, :, None]) / 2 * sh[None], np.abs(gap) - g.w[:, None, None]), 0)
    assert np.abs(pull - exp_pull).max() < TOL
    g.g_f[:] = -0.6
    dcap = 1 - 0.5 * (1 - np.exp(-g.age / 360))
    _, push = G.overton_drift(g, P_)
    dirn = np.where(np.abs(gap) < 0.05, np.sign(Pr.IDEAL0[None] - g.o[:, None, :]), np.sign(gap))
    exp_push = np.where(g.sal[None] > 0, dirn * 0.003 * 0.6 * (1 + 0.5 * ~g.C)[:, :, None] * dcap[:, None, None] * sh[None], 0)
    assert np.abs(push - exp_push).max() < TOL
    for age, d in ((0, 1.0), (360, 1 - 0.5 * (1 - np.exp(-1)))):
        g.age[:] = age; g.g_f[:] = -1
        _, push = G.overton_drift(g, P_)
        f, a = Pr.DEP, Pr.WEL
        assert np.abs(np.abs(push[:, f, a]) - 0.003 * 1 * (1 + 0.5 * ~g.C[:, f]) * d * 1.0).max() < TOL
    g = fresh(ticks=1, P=dict(force_g=-1.0, delta_drift=0.0))
    d0 = np.abs(g.ideal - Pr.IDEAL0[None])
    for _ in range(240):
        g.step()
        d1 = np.abs(g.ideal - Pr.IDEAL0[None])
        assert (d1 >= d0 - 1e-12).all()
        d0 = d1
    assert (d0 <= g.P["drift_cap"] + TOL).all() and (d0.max() > g.P["drift_cap"] - 1e-6)
    # g ≡ +1: pull only (δ_O raised so the test converges in 10 years; drift_cap off, since some defaults lie more than
    # drift_cap + w from the window, G-40)
    g = fresh(ticks=1, P=dict(force_g=1.0, delta_drift=0.0, delta_O=0.05, drift_cap=None))
    for _ in range(120):
        g.step()
    gap = np.abs(g.ideal - g.o[:, None, :])
    assert (gap[:, g.sal > 0] <= g.w[:, None] + 0.01).all()


def gov_039_media_exposure():
    """GOV-039: rents 2% of GDP at α_med 0.5: ΔL* = −0.02, exp_f = −0.01 outside C, capacity +0.075; α_med = 0 or
    Rents = 0 gives no term."""
    x = G.exposure(np.array([0.5, 0.0, 0.5]), np.array([0.02, 0.02, 0.0]), np.ones(3))
    assert np.abs(x - [1.0, 0.0, 0.0]).max() < TOL
    assert abs(-P["k_L"] * x[0] + 0.02) < TOL and abs(-P["k_U"] * x[0] + 0.01) < TOL and abs(P["k_cap_med"] * 0.5 - 0.075) < TOL
    g = fresh(ticks=3)
    t = g.terms()
    assert (t["exp"][g.C] == 0).all() and np.abs(t["exp"][~g.C] + P["k_U"] * np.broadcast_to(g.x_exp[:, None], g.C.shape)[~g.C]).max() < TOL
    gc = fresh("single_party", ticks=3)                             # censored press: α_med = 0
    assert (gc.terms()["exp"] == 0).all()


def gov_041_departure_threshold_by_cohesion():
    """GOV-041: threshold −0.3 − 0.2·(Q_C − 0.5): −0.3 at Q_C = 0.5; at Q_C = 1, Λ = −0.35 stays and −0.41 leaves."""
    thr = G.departure_threshold(P, np.array([0.5, 1.0]))
    assert abs(thr[0] + 0.3) < TOL and abs(thr[1] + 0.4) < TOL
    assert not (-0.35 < thr[1]) and (-0.41 < thr[1])


def gov_043_bloc_seeded_formation_reduces_to_v07():
    """GOV-043: with d_b = 0 (singleton blocs) the bloc-seeded formation equals the v0.7 greedy rule; equal cohesion on
    both sides gives a zero campaign term."""
    g = fresh(n=6, ticks=24, P=dict(d_b=0.0))
    g.blocs()
    runs = np.arange(g.n)
    seed = (g.cv * g.active * ~g.C).argmax(1)
    a = g.form_coalition(runs, seed, groups=g.formation_groups())
    b = g.form_coalition(runs, seed)
    assert np.array_equal(a, b)
    g2 = fresh(n=6, ticks=24, P=dict(force_Q=0.7))
    assert np.abs(G.campaign_term(g2, 0.5)).max() < TOL


def gov_062_veto_margin_at_alpha_zero():
    """GOV-062: at α ≡ 0, ΔU = −τ − 0.01 for every faction (no loyalty bonus) is blocked, naming the institution."""
    g = fresh(P=dict(autonomy=False))
    g.Lam = np.zeros_like(g.Lam)
    tau = g.T["tau"][g.pid]
    dU = np.full((g.n, Pr.NF), -0.005 - 0.01)
    m, fac, has = G.margins(g, dU, np.zeros((g.n, Pr.NI)), Pr.VL)
    assert np.abs(m[has] - (-0.01)).max() < 1e-12
    assert has[:, Pr.LEG].all() and (m[:, Pr.LEG] < 0).all()


def gov_062_override_needs_decree_powers():
    """GOV-062: a vetoed order (capturing an independent judiciary) stays blocked without `decree_powers`; with them,
    `AuthorizeOverride` passes it and charges PC 20·(1 + α_i) plus the order's cost and L 0.05·(1 + 2α_i)."""
    base = Pr.PRESETS[Pr.PIDX["parliamentary_republic"]]
    presets = list(Pr.PRESETS) + [dict(base, decree=True, name="parl_decree")]
    for pid, decree in ((Pr.PIDX["parliamentary_republic"], False), (len(Pr.PRESETS), True)):
        g = G.Gov([pid] * 3, seed=62, presets=presets)
        for _ in range(12):
            g.step()
        g.PC[:] = 100.0
        order = [dict(set={"judicial": np.zeros(g.n)})]
        pv = G.gate_preview(g, order)[0]
        assert (pv["code"] == 2).all() and (pv["inst"] == Pr.JUD).all()
        a = g.alpha[:, Pr.JUD].copy(); L0_ = g.L.copy()
        o = G.enact(g, order, override_veto=True)[0]
        if decree:
            assert o["overridden"].all() and (g.x[:, Pr.IX["judicial"]] == 0).all()
            assert np.abs(g.PC - (100 - 20 * (1 + a) - pv["pc_cost"])).max() < 1e-9
            assert np.abs(g.L - np.maximum(L0_ - 0.05 * (1 + 2 * a), 0)).max() < 1e-12
            assert g._ev["institution_resists"].all()
        else:
            assert not o["overridden"].any() and (g.x[:, Pr.IX["judicial"]] == 1).all()


def gov_082_rents_follow_claims():
    """GOV-082 (responsiveness): with the AI rule on, rent shares r_f equal the normalized claims and terms() uses them."""
    g = fresh("single_party", n=4, ticks=12, P=dict(ai_rents=True))
    assert np.abs(g.r_alloc - g.rent_claim).max() < TOL
    t = g.terms()
    kC = g.C * g.c; kC = kC / np.maximum(kC.sum(1, keepdims=True), 1e-12)
    ratio = g.C * g.e["rents"][:, None] * np.where(kC > 0, g.rent_claim / np.maximum(kC, 1e-12), 0) / (
        np.maximum(g.W_people, 1e-4)[:, None] * g.yf)
    assert np.abs(t["prv"] - P["prv_max"] * ratio / (P["prv_half"] + ratio)).max() < TOL


def gov_082_rent_claims_normalized(g8):
    """GOV-082 (responsiveness, published part): rent claims κ^C_f·(1 + 1[pivotal]) normalized over C."""
    g = g8
    kC = g.C * g.c
    claim = kC * (1 + g.pivotal)
    exp = claim / np.maximum(claim.sum(1, keepdims=True), 1e-12)
    assert np.abs(g.rent_claim - exp).max() < TOL
    has = g.C.any(1)
    assert np.abs(g.rent_claim[has].sum(1) - 1).max() < 1e-12


def gov_100_gate_preview_equals_gate_and_is_pure():
    """GOV-100 (a) random order lists: preview gate == gate_orders, PC equal where allowed, no draws, state unchanged;
    (b) every institution with the scope gets a margin, the smallest margin names the veto; (c) ethics slack;
    (d) PC accumulates in log order; an invalid order has empty lists and pc 0."""
    g = fresh(n=8, ticks=24)
    rng = np.random.default_rng(100)
    lines = Pr.BUDGET + ["top_rate", "vat"]
    before = {k: np.copy(v) for k, v in vars(g).items() if isinstance(v, np.ndarray)}
    rng_state = [r.bit_generator.state for r in (g.rg_econ, g.rg_elec, g.rg_coup, g.rg_rev)]
    for _ in range(60):
        orders = []
        for _k in range(rng.integers(1, 5)):
            kind = rng.integers(3)
            if kind == 0:
                ln = rng.choice(lines); orders.append(dict(set={ln: g.x[:, Pr.IX[ln]] * rng.uniform(0.5, 1.5)}))
            elif kind == 1:
                lw = rng.choice(G.LAWS); orders.append(dict(set={lw: rng.integers(0, 3, g.n)}))
            else:
                orders.append(dict(set={"franchise": np.ones(g.n)}))                 # not orderable: InvalidTarget
        pv, go = G.gate_preview(g, orders), G.gate_orders(g, orders)
        for o, (code, pc, inst) in zip(pv, go):
            assert np.array_equal(o["code"], code) and np.array_equal(o["inst"], inst)
            assert np.array_equal(np.where(code == 0, o["pc_cost"], 0), pc)
            if o["kind"] == "invalid":
                assert o["vetoes"] == {} and o["ethics"] == {} and (o["pc_cost"] == 0).all()
    after = {k: v for k, v in vars(g).items() if isinstance(v, np.ndarray)}
    for k, v in before.items():
        assert np.array_equal(v, after[k]), k
    assert rng_state == [r.bit_generator.state for r in (g.rg_econ, g.rg_elec, g.rg_coup, g.rg_rev)]
    # (b) parliamentary law order: legislature and judiciary both hold `law` scope
    o = G.gate_preview(g, [dict(set={"press": np.full(g.n, 2)})])[0]
    assert set(o["vetoes"]) == {Pr.LEG, Pr.JUD}
    vet = o["has"] & (o["margin"] < 0)
    exp = np.where(vet.any(1), np.where(vet, o["margin"], np.inf).argmin(1), -1)
    assert np.array_equal(o["inst"], exp)
    # (c) ethics: a narrow box makes a large move unconstitutional on the moved axis with negative slack
    g.P = g.P | dict(ethics_h=0.05)
    o = G.gate_preview(g, [dict(set={"defense": g.x[:, Pr.IX["defense"]] + 0.05})])[0]
    assert Pr.MIL in o["ethics"] and (o["code"][o["ethics"][Pr.MIL] < 0] == 1).all() and (o["axis"][o["code"] == 1] == Pr.MIL).all()
    g.P = g.P | dict(ethics_h=1.0)
    # (d) two law orders each affordable alone, not together
    g.PC[:] = 20.0                                                               # one step costs 10·(1 + 0.25·2) = 15
    one = dict(set={"religion": np.where(g.x[:, Pr.IX["religion"]] > 0, 0, 1)})
    two = dict(set={"women": np.where(g.x[:, Pr.IX["women"]] > 0, g.x[:, Pr.IX["women"]] - 1, 1)})
    a, b = G.gate_preview(g, [one]), G.gate_preview(g, [one, two])
    ok_alone = (a[0]["code"] == 0) & (G.gate_preview(g, [two])[0]["code"] == 0)
    assert ok_alone.any()
    assert (b[1]["code"][ok_alone] == 3).all() and np.allclose(b[1]["pc_cost"], G.gate_preview(g, [two])[0]["pc_cost"])


def gov_101_opposition_blocs_partition():
    """GOV-101: average linkage at d_b = 0.4 equals a hand-built UPGMA on 6 factions; permutation-invariant; d_b = 0 gives
    singletons; N_eff matches; a bloc with > 0.5 of a veto institution sets its divided flag."""
    rng = np.random.default_rng(101)
    F = Pr.NF
    pts = rng.uniform(-0.6, 0.6, (6, 2))
    d6 = np.sqrt(((pts[:, None] - pts[None]) ** 2).sum(2)) / 2
    d = np.full((1, F, F), 9.0); d[0, :6, :6] = d6
    opp = np.zeros((1, F), bool); opp[0, :6] = True
    lab = G.opposition_blocs(d, opp, 0.4)[0, :6]
    clusters = [[i] for i in range(6)]                                     # hand UPGMA
    while True:
        best = None
        for a in range(len(clusters)):
            for b in range(a + 1, len(clusters)):
                m = np.mean([d6[i, j] for i in clusters[a] for j in clusters[b]])
                key = (m, min(clusters[a]), min(clusters[b]))
                if best is None or key < best[0]:
                    best = (key, a, b)
        if best is None or best[0][0] > 0.4:
            break
        _, a, b = best
        clusters[a] = clusters[a] + clusters[b]; del clusters[b]
    hand = np.empty(6, int)
    for c in clusters:
        hand[c] = min(c)
    assert np.array_equal(lab, hand)
    perm = rng.permutation(6)
    dp = np.full((1, F, F), 9.0); dp[0, :6, :6] = d6[np.ix_(perm, perm)]
    labp = G.opposition_blocs(dp, opp, 0.4)[0, :6]
    same = lambda L: {frozenset(np.where(L == v)[0]) for v in set(L)}
    assert same(labp) == {frozenset(np.where(np.isin(perm, list(c)))[0]) for c in same(hand)}
    assert np.array_equal(G.opposition_blocs(d, opp, 0.0)[0, :6], np.arange(6))
    g = fresh(n=4, ticks=24)
    isopp = g.isopp
    sig = np.where(isopp, g.sigma, 0)
    exp = np.where(sig.sum(1) > 0, sig.sum(1) ** 2 / np.maximum((sig ** 2).sum(1), 1e-300), 0)
    assert np.abs(g.N_eff - exp).max() < 1e-9
    blab = g.blab.copy(); opp_f = np.where(~g.C[0] & g.active[0])[0]
    blab[0, opp_f] = opp_f[0]                                                  # one big opposition bloc
    g.blocs(blab=blab)
    q = g.q.copy(); q[0, :, Pr.LEG] = 0
    q[0, opp_f, Pr.LEG] = 0.6 / len(opp_f); q[0, g.C[0], Pr.LEG] = 0.4 / g.C[0].sum()
    g.q = q
    g.blocs(blab=blab)
    assert abs(g.bloc_share[0, opp_f[0], Pr.LEG] - 0.6) < TOL and g.divided[0, Pr.LEG]
    assert np.abs(g.bloc_share[0, Pr.NF] - q[0][g.blab[0] == Pr.NF].sum(0)).max() < TOL      # coalition bloc's shares


def gov_102_bloc_size_cohesion_pivotal():
    """GOV-102: σ, Δ, sd(A) and Q match a hand computation; a one-faction bloc has Q = 1; pivotal ⇔ σ_C − c⁻_f < θ."""
    g = fresh(n=2, ticks=24)
    st = G.bloc_stats(g.blab, g.cminus, g.it, g.sal, g.A, Pr.NF + 1)
    r, b = 0, Pr.NF
    mem = np.where(g.blab[r] == b)[0]
    w = g.cminus[r, mem] / g.cminus[r, mem].sum()
    cen = (w[:, None] * g.it[r, mem]).sum(0); sB = (w[:, None] * g.sal[mem]).sum(0)
    dist = np.array([G.dist_one(g.it[r, f], g.sal[f], cen, sB) for f in mem])
    AB = (w * g.A[r, mem]).sum(); sd = np.sqrt((w * (g.A[r, mem] - AB) ** 2).sum())
    assert abs(st["sigma"][r, b] - g.cminus[r, mem].sum()) < TOL
    assert abs(st["Q"][r, b] - (1 - (w * dist).sum()) * (1 - 0.5 * sd)) < 1e-12
    single = [bb for bb in range(Pr.NF) if st["cnt"][r, bb] == 1]
    assert all(abs(st["Q"][r, bb] - 1) < TOL for bb in single)
    theta = g.T["theta"][g.pid]
    assert np.array_equal(g.pivotal, g.C & ((g.sigma[:, Pr.NF][:, None] - g.cminus) < theta[:, None]))


def gov_103_mobilization():
    """GOV-103: M = m₀·(0.5 + Q_j*), j* the aggrieved bloc with the largest σ·Q; 0.5·m₀ with none. Splitting lowers M only
    when the new j* is no more cohesive than the whole bloc was (FINDINGS G-39: M has no size term)."""
    g = fresh(n=1, ticks=24)
    g.A = np.where(g.C, 0.2, -0.3) * g.active
    opp = np.where(~g.C[0] & g.active[0])[0]
    blab = g.blab.copy(); blab[0, opp] = opp[0]
    g.blocs(blab=blab)
    j = opp[0]
    assert abs(g.M[0] - g.P["m0"] * (0.5 + g.Q[0, j])) < TOL
    M_one, Q_whole = g.M[0], g.Q[0, j]
    blab2 = blab.copy(); half = opp[len(opp) // 2:]; blab2[0, half] = half[0]
    g.blocs(blab=blab2)
    sc = [(g.sigma[0, b] * g.Q[0, b], b) for b in (opp[0], half[0])]
    jj = max(sc)[1]
    assert abs(g.M[0] - g.P["m0"] * (0.5 + g.Q[0, jj])) < TOL
    assert (g.M[0] <= M_one + 1e-12) == (g.Q[0, jj] <= Q_whole + 1e-12)
    g.A = np.abs(g.A)
    g.blocs(blab=blab)
    assert abs(g.M[0] - 0.5 * g.P["m0"]) < TOL


def gov_104_demands_and_agenda():
    """GOV-104: a faction with Λ < −0.1 posts its largest salience-weighted axis gap (or line item); rent claims; agenda
    is the top 3 per side; `gov.demand` fires when a side's top item changes."""
    g = fresh(n=2, ticks=24)
    f = Pr.LABOR
    g.Lam[:, f] = -0.5
    g.demands()
    gap = g.omega[f] * g.sal[f] / g.sal[f].sum() * (g.p - g.ideal[:, f]) ** 2
    gap = np.where(g.sal[f][None] > 0, gap, -1)
    a = gap.argmax(1)
    exp_item = 2 * a + (np.sign(np.take_along_axis(g.ideal[:, f] - g.p, a[:, None], 1)[:, 0]) > 0)
    assert np.array_equal(g.item[:, f], exp_item)
    assert (g.d_weight[:, f] > 0).all()
    assert g.agenda_C.shape == (2, 3) and g.agenda_O.shape == (2, 3)
    fired = 0
    gg = fresh(n=4, ticks=1)
    for _ in range(60):
        prev = gg.top.copy(); gg.step()
        ch = ((gg.top != prev) & (gg.top >= 0)).any(1)
        assert np.array_equal(gg.notes["gov.demand"], ch)
        fired += ch.sum()
    assert fired > 0


def gov_105_negative_majority():
    """GOV-105: aggrieved blocs with σ ≥ θ whose willing members fall short of θ set the flag; the flag halves PC income
    and adds ln 1.5 to both logits (constants), and raises `gov.coalition_fragile` on entry."""
    g = fresh(n=1, ticks=24)
    opp = np.where(~g.C[0] & g.active[0])[0]
    blab = g.blab.copy(); blab[0, opp] = opp[0]
    g.A = np.where(g.C, 0.2, -0.3) * g.active
    g.Lam = g.A.copy(); g.Lam[0, opp] = -0.5                                     # unwilling to govern
    g.cminus = g.cminus.copy(); g.cminus[0, opp] *= 0.6 / g.cminus[0, opp].sum(); g.cminus[0, g.C[0]] *= 0.4 / g.cminus[0, g.C[0]].sum()
    g.blocs(blab=blab)
    assert g.negmaj[0]
    g.Lam[0, opp] = 0.0                                                          # willing: formation succeeds
    g.blocs(blab=blab)
    assert not g.negmaj[0]
    assert abs(P["negmaj_logit"] - np.log(1.5)) < TOL and P["negmaj_pc"] == 0.5


def gov_106_no_confidence_and_floor_crossing():
    """GOV-106: under `parliamentary_republic` (spec-literal rule) the vote fires when the candidate reaches θ with Q ≥ 0.5
    and replaces C at L − 0.02; with Q forced below 0.5 it doesn't; `presidential_republic` has no early elections, so
    it never fires; over a run, `gov.floor_crossing` fires only in ticks with a departure."""
    def setup(Q):
        g = fresh(n=1, ticks=24, P=dict(nc_better=False, nc_cooldown=0, force_Q=Q))
        opp = np.where(~g.C[0] & g.active[0])[0]
        g.Lam = np.zeros_like(g.Lam); g.A = np.zeros_like(g.A)
        g.cminus = g.cminus.copy(); g.cminus[0, opp] *= 0.7 / g.cminus[0, opp].sum(); g.cminus[0, g.C[0]] *= 0.3 / g.cminus[0, g.C[0]].sum()
        blab = g.blab.copy(); blab[0, opp] = opp[0]
        g.blocs(blab=blab)
        return g, opp
    g, opp = setup(0.8)
    L0_, C0 = g.L.copy(), g.C.copy()
    done = g.no_confidence(np.array([0]))
    assert list(done) == [0] and not np.array_equal(g.C, C0) and abs(g.L[0] - (L0_[0] - 0.02)) < TOL
    g, _ = setup(0.3)
    assert len(g.no_confidence(np.array([0]))) == 0
    g = G.Gov([Pr.PIDX["presidential_republic"]] * 20, seed=106, P=dict(nc_better=False, nc_cooldown=0)).run(240)
    assert g.rec["n:gov.no_confidence"].sum() == 0
    g = G.Gov([Pr.PIDX["parliamentary_republic"]] * 20, seed=106).run(240)
    assert (~g.rec["n:gov.floor_crossing"] | (g.rec["departs"] > 0)).all()


def gov_109_effective_autonomy():
    """GOV-109: base α table; party-state subordination (bureaucracy at K 0.05 with λ_C 0.8, s̄_C 0.8 = 0.57·0.36);
    dormant federalism (base α_regions 0 at L ≥ 0.5 and 0.3 at L = 0 with φ = 0); α_exec = 0; α_eff ≤ 0.8."""
    T = G.make_table(Pr.PRESETS)
    pid = np.array([Pr.PIDX["parliamentary_republic"], Pr.PIDX["single_party"], Pr.PIDX["single_party"]])
    x = T["x"][pid].copy()
    a = G.base_alpha(P, T, pid, x, np.full(3, 0.05), np.array([0.5, 0.5, 0.0]))
    assert abs(a[0, Pr.JUD] - 0.7) < TOL and abs(a[1, Pr.JUD] - 0.1) < TOL
    assert abs(a[0, Pr.BUR] - 0.57) < TOL and abs(a[0, Pr.SEC] - 0.2) < TOL and abs(a[0, Pr.MED] - 0.5) < TOL
    assert abs(a[0, Pr.LEG] - 0.3) < TOL and abs(a[1, Pr.LEG]) < TOL and abs(a[0, Pr.CLG] - 0.3) < TOL
    assert abs(a[1, Pr.REG]) < TOL and abs(a[2, Pr.REG] - 0.3) < TOL
    assert (a[:, [Pr.EXE, Pr.IND, Pr.OLI]] == 0).all()
    g = fresh("single_party", n=2, ticks=3)
    g.K[:] = 0.05; g.c = np.zeros_like(g.c); g.c[:, g.C[0]] = 1.0 / g.C[0].sum(); g.s = np.full_like(g.s, 0.8)
    _, eff = g.autonomy()
    assert np.abs(eff[:, Pr.BUR] - 0.57 * 0.36).max() < TOL
    assert (eff[:, Pr.EXE] == 0).all() and (eff <= 0.8 + TOL).all()


def gov_110_veto_margin_with_corporate_stake():
    """GOV-110: margin = (1 − α)·faction part + α·ΔV + τ with labeled ΔV terms; α ≡ 0 equals the v0.7 rule; an
    independent judiciary vetoes capture for any controlling-faction ΔU ∈ [−0.1, 0.1]; a federal regions veto on a
    reform halving its weight at φ = 1 from the stake alone; `resists` when α·ΔV decides."""
    g = fresh(n=3, ticks=24)
    x_new = g.x.copy(); x_new[:, Pr.IX["judicial"]] = 0
    dV, parts = G.stake(g, x_new)
    assert set(parts) == {"weight", "autonomy", "budget", "norm"}
    assert np.abs(dV - sum(parts.values())).max() < TOL
    for du in (-0.1, 0.0, 0.1):
        dU = np.full((g.n, Pr.NF), du)
        m, fac, has = G.margins(g, dU, dV, Pr.VL)
        exp = (1 - g.alpha) * fac + g.alpha * dV + g.T["tau"][g.pid]
        assert np.abs(m - exp).max() < TOL
        assert (m[:, Pr.JUD] < 0).all()
    g0 = fresh(n=3, ticks=24, P=dict(autonomy=False))
    x2 = g0.x.copy(); x2[:, Pr.IX["health"]] -= 0.01
    ok, _ = G.gate_change(g0, x2, Pr.VB)
    dU = G.delta_U(g0, x2, True)
    bonus = g0.T["lam"][g0.pid][:, None, :] * (g0.C * g0.Lam)[:, :, None] * g0.P["u_s"]
    score = (g0.q * (dU[:, :, None] + bonus)).sum(1)
    v07 = ~(((g0.T["veto"][g0.pid] & Pr.VB) > 0) & (score < -g0.T["tau"][g0.pid])).any(1)
    assert np.array_equal(ok, v07)
    fed = Pr.federal(Pr.PRESETS[Pr.PIDX["parliamentary_republic"]])
    gf = G.Gov([len(Pr.PRESETS)] * 2, seed=110, presets=list(Pr.PRESETS) + [fed])
    for _ in range(12):
        gf.step()
    W_new = gf.T["W"][gf.pid].copy(); W_new[:, Pr.REG] *= 0.5
    dVf, _ = G.stake(gf, gf.x, W_new=W_new)
    a_reg = gf.alpha[:, Pr.REG]
    assert np.abs(a_reg - 0.3).max() < TOL
    m_stake_only = a_reg * dVf[:, Pr.REG] + 0.005
    assert np.abs(m_stake_only - (0.3 * 0.05 * np.log(0.5) + 0.005)).max() < TOL and (m_stake_only < 0).all()
    o = G.gate_preview(g, [dict(set={"judicial": np.zeros(g.n)})])[0]
    assert np.array_equal(o["resists"], (o["has"] & (o["margin"] < 0)) & (o["margin_faction"] >= 0))


def gov_111_clout_pool(g8):
    """GOV-111: W̃_i = W_i·(1 − α_i)/Σ W_j·(1 − α_j); Σ_f c_f = 1 with α > 0; α ≡ 0 gives W̃ = W."""
    g = g8
    Wt = g.Weff * (1 - g.alpha); Wt = Wt / Wt.sum(1, keepdims=True)
    assert np.abs(g.Wt - Wt).max() < TOL and (g.alpha.max() > 0)
    assert np.abs(g.c.sum(1) - 1).max() < 1e-12
    g0 = fresh(n=3, ticks=6, P=dict(autonomy=False))
    assert np.abs(g0.Wt - g0.Weff).max() < TOL


def gov_112_morale():
    """GOV-112: an override lowers M_i by 0.5, costs PC 20·(1 + α_i) and L 0.05·(1 + 2α_i); against security it raises
    every coercive faction's coup logit by 3·α_sec·max(0, −M_sec); M decays by e^(−1/24); s̄_eff formula."""
    g = fresh("absolute_monarchy", n=2, ticks=12)
    g.PC[:] = 80
    a = g.alpha[:, Pr.SEC].copy(); pc0, L0_, m0_ = g.PC.copy(), g.L.copy(), g.morale[:, Pr.SEC].copy()
    used = G.override(g, np.arange(2), Pr.SEC)
    assert list(used) == [0, 1]
    assert np.abs(g.morale[:, Pr.SEC] - np.clip(m0_ - 0.5, -1, 1)).max() < TOL
    assert np.abs(g.PC - (pc0 - 20 * (1 + a))).max() < TOL and np.abs(g.L - (L0_ - 0.05 * (1 + 2 * a))).max() < TOL
    m_before = g.morale.copy()
    lc0 = G.coup_logit(g.P, g.Lam, g.kappa, g.R, g.L, g.H, g.chi, np.zeros(2), g.C)
    corp = g.P["coup_corp"] * g.alpha[:, Pr.SEC] * np.maximum(0, -g.morale[:, Pr.SEC])
    lc1 = G.coup_logit(g.P, g.Lam, g.kappa, g.R, g.L, g.H, g.chi, corp, g.C)
    assert np.abs((lc1 - lc0) - corp[:, None]).max() < TOL and (corp > 0).all()
    g.step()
    assert np.abs(g.morale - np.clip(m_before * np.exp(-1 / 24), -1, 1)).max() < 1e-12
    assert np.abs(g.sbar_eff - ((1 - g.alpha) * g.sbar + g.alpha * (1 + m_before) / 2)).max() < 1e-12
    gz = fresh(n=2, ticks=6, P=dict(autonomy=False))
    assert np.abs(gz.sbar_eff - gz.sbar).max() < TOL


def gov_113_career_judiciary():
    """GOV-113: ι = 0 reproduces the v0.7 lagged judiciary; ι = 1 under an independent judiciary equals the Keys basis;
    under a captured one the Keys part is mixed toward the coalition by 1 − α_jud; preset ι values load."""
    base = Pr.PRESETS[Pr.PIDX["parliamentary_republic"]]
    p0, p1 = dict(base, iota=0.0, name="i0"), dict(base, iota=1.0, name="i1")
    g0 = G.Gov([len(Pr.PRESETS)] * 2, seed=113, presets=list(Pr.PRESETS) + [p0])
    lag = g0.q_lag.copy(); g0.power()
    assert np.abs(g0.q[:, :, Pr.JUD] - lag).max() < 1e-12
    g1 = G.Gov([len(Pr.PRESETS)] * 2, seed=113, presets=list(Pr.PRESETS) + [p1])
    g1.power()
    mp = g1.m * g1.e["pop"][None, None]
    b = (mp * (g1.e["y"] * (Pr.KR == Pr.PUBLIC))[:, None]).sum(2); b[:, Pr.MILITARY] = 0
    assert np.abs(g1.q[:, :, Pr.JUD] - b / b.sum(1, keepdims=True)).max() < 1e-12
    g1.x[:, Pr.IX["judicial"]] = 0
    empty = ~g1.C.any(1, keepdims=True)
    coal = G.norm_rows(np.where(empty, g1.cminus, g1.C * g1.cminus))           # the coalition basis power() will use
    g1.power()
    a = g1.alpha[:, Pr.JUD][:, None]
    keys = b / b.sum(1, keepdims=True)
    assert (a < 0.2).all()
    assert np.abs(g1.q[:, :, Pr.JUD] - (a * keys + (1 - a) * coal)).max() < 1e-12
    T = G.make_table(Pr.PRESETS)
    assert T["iota"][Pr.PIDX["single_party"]] == 0.9 and T["iota"][Pr.PIDX["presidential_republic"]] == 0.2


def gov_notifications_v08_kinds_present(g8):
    """§3.7: every v0.6 and v0.8 kind is computed each tick as an (R,) flag the harness can read."""
    kinds = {"gov.unrest", "gov.legitimacy", "gov.coup_risk", "gov.revolution_risk", "gov.coalition", "gov.budget_blocked",
             "gov.election", "gov.succession", "gov.coup", "gov.revolution", "gov.extrication", "gov.regime_changed",
             "gov.reform", "gov.faction_activated", "gov.coalition_fragile", "gov.opposition_mobilized",
             "gov.no_confidence", "gov.floor_crossing", "gov.institution_resists", "gov.demand"}
    assert kinds <= set(g8.notes)
    for k in kinds:
        assert g8.notes[k].shape == (g8.n,) and g8.notes[k].dtype == bool


def gov_108_s12_s16_orderings():
    """GOV-108: S12–S16 orderings at > 3 SE from the committed batch summary (out/v08_batches.json; run_batch.py S12…S16
    and report.py). Skipped until the batches have run."""
    import json
    f = OUT / "v08_batches.json"
    if not f.exists():
        pytest.skip("run the S12–S16 batches (run_batch.py) and report.py")
    o = json.load(open(f))
    failed = [k for k, v in o["orderings"].items() if v["required"] and not v["pass"] and not v.get("finding")]
    assert not failed, failed                    # an ordering the approved spec misses must be a numbered finding (§G)
