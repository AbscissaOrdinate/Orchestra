"""M2(b) acceptance tests, named after the WS-05 requirement they check (spec v0.3 §5)."""
from types import SimpleNamespace
import numpy as np
import pytest
import belief as B
import projects as PR
import scenarios as S
import truth as T
from content_gen import make_content
from params import P, immaturity, rep_bound


@pytest.fixture(scope="session")
def b1():
    return S.b1_truth(n_worlds=4000, seed=11)


@pytest.fixture(scope="session")
def b2():
    """Spec v0.3: per-line Beta counts (§4.2.5) and gate events as viability evidence (§0)."""
    o = S.b2_beliefs(200, seed=12, cross_gen="counts", gate_evidence=True)
    return o, S.b2_summary(o)


@pytest.fixture(scope="session")
def b3():
    return S.b3_growth(10_000, seed=13)


def rnd_004_truth_follows_priors(b1):
    assert np.nanmax(np.abs(b1["share"] - b1["exp_share"])) < 0.015
    assert abs(b1["own_hard"][2] - (1 - b1["pbar"][2])) < 0.015              # basis members' own outcome vs class
    assert abs(b1["requires_share"] - P["p_requires"]) < 0.015
    assert abs(b1["two_share"] - P["p_two_enablers"]) < 0.015
    assert np.abs(b1["perf_modes"] - P["perf_w"]).max() < 0.015
    assert abs(b1["ln_kappa_mean"]) < 0.01 and abs(b1["ln_kappa_sd"] - P["sigma_kappa"]) < 0.01


def rnd_004_longshot_kinds_within_3se(b1):
    """Longshot: Requires 0.7, three enablers 0.5. Few gated Longshots exist, so tolerance is 3 SE (v0.4.1)."""
    n = b1["n_worlds"] * 2 * (1 / 15) * 0.9 * 0.8                          # ~ gated Longshots (rough lower bound)
    assert abs(b1["requires_share_long"] - 0.7) < 3 * np.sqrt(0.21 / n)
    assert abs(b1["three_share_long"] - 0.5) < 3 * np.sqrt(0.25 / n)


def rnd_009_bases_and_gating_schedules(b1):
    assert np.abs(b1["basis_freq"] - b1["content"].basis_p).max() < 0.015
    assert b1["false_basis_works"] == 0
    assert np.abs(b1["sched_rate"] - b1["sched_target"]).max() < 0.015


def rnd_009_adding_a_basis_changes_no_other_truth():
    c = make_content(1)
    c2 = SimpleNamespace(**vars(c))
    c2.basis_id = np.append(c.basis_id, "basis.new")
    c2.basis_p = np.append(c.basis_p, 0.5)
    a, b = T.sample_truth(c, 4, np.arange(50)), T.sample_truth(c2, 4, np.arange(50))
    for k in ("works", "own", "gated", "enabler", "ln_perf", "ln_kappa"):
        assert (getattr(a, k) == getattr(b, k)).all(), k
    assert (a.basis_true == b.basis_true[:, :2]).all()


def rnd_005_boost_edges():
    c = make_content(1)
    worlds = np.arange(1000)
    e = T.sample_edges(c, 5, worlds)
    counts = np.bincount(e.world, minlength=len(worlds))
    same = c.domain[:, None] == c.domain[None, :]
    first_d = c.line_D[:, 0]
    valid = np.array([[np.mean(first_d[a] <= c.line_D[b, :c.ngen[b]]) for b in range(c.n_lines)] for a in range(c.n_lines)])
    expected = P["p_edge"] * (valid * ~same).sum()
    assert abs(counts.mean() - expected) < 3 * counts.std() / np.sqrt(len(worlds))
    assert (c.tech_D[e.src] <= c.tech_D[e.dst]).all()
    ids = list(c.line_id)
    h_small, h_big = T.pair_hashes(ids[:10]), T.pair_hashes(ids + ["line99"])
    assert (h_small == h_big[:10, :10]).all()            # a pair's draws never depend on which other lines exist


def rnd_006_dead_end_frequency(b1):
    for key, exp in (("hard", b1["exp_hard"]), ("soft", b1["exp_soft"])):
        x = b1[key]
        assert abs(x.mean() - exp) < 3 * x.std() / np.sqrt(len(x))
    assert 2 <= b1["soft"].mean() / b1["hard"].mean() <= 3                   # OQ-R6 band


def rnd_007_gates_from_candidates_only():
    c, seed = make_content(1), 3
    t = T.sample_truth(c, seed, np.arange(300))
    line_of = np.where(t.enabler >= 0, c.tech_line[np.maximum(t.enabler, 0)], -1)
    allowed = np.broadcast_to(c.cands[c.tech_line][None, :, None, :], line_of.shape + (c.cands.shape[1],))
    assert ((line_of[..., None] == allowed).any(-1) | (line_of < 0)).all()
    sub = T.sample_truth(c, seed, np.array([5, 6]))       # world-keyed: a world's truth is independent of the batch
    assert (sub.gated == t.gated[[5, 6]]).all() and (sub.enabler == t.enabler[[5, 6]]).all()
    cand_rank = c.rank[np.where(c.cands >= 0, c.cands, 0)]
    assert ((c.cands < 0) | (cand_rank < c.rank[:, None])).all()      # candidates only from lower rank: no cycles


def rnd_008_repeatable_gain_bound():
    g = T.sample_repeatable(5, np.arange(100_000))
    assert g.sum(-1).max() <= rep_bound()
    assert abs((g / (P["rep_g0"] * P["rep_d"] ** np.arange(P["rep_levels"]))).mean() - 0.999) < 0.002   # clip leaves the mean ~1


def rnd_010_priors_equal_sampling_distributions():
    p = np.array([0.99, 0.92])
    w, mu, sd = B.prior_viability(p)
    assert np.allclose(w[:, :2], np.stack([p, 1 - p], -1), atol=1e-12) and (mu[:, :2] == [1, -1]).all() and (sd[:, :2] == P["sigma_c"]).all()
    w, mu, sd = B.prior_perf()
    assert np.allclose(w, P["perf_w"], atol=1e-12) and np.allclose(mu, np.log(P["perf_median"]), atol=1e-12) and (sd == P["perf_sigma"]).all()
    w, mu, sd = B.prior_cost()
    assert w[0] == 1 and mu[0] == 0 and abs(sd[0] - P["sigma_kappa"]) < 1e-12


@pytest.mark.parametrize("p", (0.1, 0.4, 0.8))
@pytest.mark.parametrize("lr", (1 / 20, 1 / 3, 3, 13.6, 50))
def rnd_011_binary_evidence_is_exact_bayes(p, lr):
    post = B.p_works(B.observe_binary(B.prior_viability(np.array(p)), np.log(lr)))
    assert abs(post - p * lr / (p * lr + 1 - p)) < 1e-6


def rnd_012_interval_coverage(b2):
    _, r = b2
    for st, d in r["stage"].items():
        for k in ("cov_perf", "cov_cost"):
            assert abs(d[k] - 0.80) < 0.03, (st, k)


def rnd_012_p_works_reliability(b2):
    _, r = b2
    for st in ("prior", "after dev"):
        rel = r["reliability"][st]
        assert np.abs(rel[:, 0] - rel[:, 1]).max() < 0.05, st


def rnd_016_counts_prior_and_late_update():
    a, b = 23.0, 2.0                                              # Promising
    p_full = (a + 1) / (a + b + 2)                                # g1 proven, g2 dead -> 24/27
    assert abs(p_full - 24 / 27) < 1e-12
    p_old = a / (a + b + 1)                                       # g3 known with only g2 counted: 23/26
    odds = lambda p: p / (1 - p)
    bv = B.observe_binary(B.prior_viability(np.array(p_old)), np.log(odds(p_full) / odds(p_old)))
    assert abs(B.p_works(bv) - 24 / 27) < 1e-12 and abs(odds(p_full) / odds(p_old) - 24 / 23) < 1e-12


def rnd_028_basis_update_fixture():
    lr_pass, lr_fail = 13.6, 0.1 / (1 - 0.9 / 13.6)
    bv = B.prior_viability(np.array([[0.8, 0.6]]))
    bb = B.prior_viability(np.array([[0.2]]))
    tb = np.array([0, 0])
    for lr in (lr_pass, lr_fail, lr_pass):
        ln = np.log(np.array([[lr, 1.0]])) + 1e-12
        bb = S.basis_push(bb, bv, ln, tb)
        bv = B.observe_binary(bv, ln)
    p = B.p_works(bv) * B.p_works(bb)[:, 0]
    assert np.abs(p - [0.7905, 0.4803]).max() < 1e-4
    ln = np.log(np.array([[1e4, 1.0]])) + 1e-12
    assert B.p_works(S.basis_push(bb, bv, ln, tb))[0, 0] > 0.999


def rnd_028_basis_members_calibrated(b2):
    excess = S.member_calibration(b2[0])
    assert max(excess.values()) <= 0, excess


def rnd_029_maturity_label():
    assert list(B.label([0.99, 0.92, 0.80, 0.60, 0.067])) == ["Established", "Promising", "Speculative", "Fringe", "Longshot"]
    assert list(B.label([0.9549, 0.9551, 0.3332, 0.3334])) == ["Promising", "Established", "Longshot", "Fringe"]


def rnd_023_gate_event_proves_viability():
    for p in (0.08, 0.6, 0.92):
        post = B.p_works(B.observe_binary(B.prior_viability(np.array(p)), np.log(1e4)))
        assert abs(post - p * 1e4 / (p * 1e4 + 1 - p)) < 1e-9
    assert B.p_works(B.observe_binary(B.prior_viability(np.array(0.6)), np.log(1e4))) > 0.9999


def rnd_012_gate_evidence_closes_mid_bin_gap():
    gap_on, n_on = S.mid_gap(S.b2_beliefs(200, seed=12))
    gap_off, n_off = S.mid_gap(S.b2_beliefs(200, seed=12, gate_evidence=False))
    assert gap_off > 20 and n_off >= 30                            # v0.2 behaviour: techs that work stuck at p ~ 0.72
    assert n_on < 30 or gap_on < 5                                 # v0.3: the bin empties or is calibrated
def rnd_013_convergence(b2):
    _, r = b2
    st = r["stage"]
    assert st["sci 100%"]["sig_perf"] <= 0.80 and st["after dev"]["sig_perf"] <= 0.45
    errs = [st[s]["err_perf"] for s in S.STAGES]
    assert all(a >= b - 1e-3 for a, b in zip(errs, errs[1:]))
    errs = [st[s]["err_cost"] for s in S.STAGES]
    assert all(a >= b - 1e-3 for a, b in zip(errs, errs[1:]))


def rnd_013_dead_end_recognition_design_intent(b2):
    r = b2[1]
    assert r["dead_below_010_all"][3] >= 0.80                     # after 4 failed tests
    assert r["dead_below_010"][1][3] >= 0.70                      # Fringe after 2


def rnd_033_growth_calibrated(b3):
    s = S.b3_summary(b3)
    assert abs(s["mean_u0"] - 1.03) < 0.03 and abs(s["mean_imm"] - 1.35) < 0.05
    assert abs(s["cv_all"] - 0.80) < 0.10 and 1.25 <= s["mean_all"] <= 1.40
    assert 1.10 <= s["sched_mean"] <= 1.30


def rnd_038_estimate_calibrated(b3):
    s = S.b3_summary(b3)
    assert abs(s["exceed_p80"] - 0.20) < 0.04 and abs(s["exceed_p50"] - 0.50) < 0.05
    u, trl = b3["u"][:50], b3["trl"][:50]
    rng = np.random.default_rng(0)
    b = PR.start_belief(trl, 0.35 * rng.standard_normal(50), rng)
    a, c = PR.estimate(b, u), PR.estimate(b, u)
    assert all((x == y).all() for x, y in zip(a[0] + a[1], c[0] + c[1]))


@pytest.mark.parametrize("stream", ("committed", "sobol"))
def rnd_038_estimate_s1_candidates_pass_20_seeds(stream):
    """§4.5.7: the committed point set, and 20 alternative scrambles (robustness to regenerating it)."""
    n = 10_000
    rng = np.random.default_rng(5)
    trl = np.where(rng.random(n) < 0.16, 6.0, rng.uniform(3, 5.5, n))
    u = immaturity(trl)
    lk = 0.35 * rng.standard_normal(n)
    b = PR.start_belief(trl, lk, rng)
    ratio = np.exp(lk) / B.mean(b, log=True) * PR.growth(u, rng.standard_normal((n, 2)))[0]
    for seed in range(20):
        (c50, c80), _ = PR.estimate(b, u, seed=seed, stream=stream)
        assert abs((ratio > c50).mean() - 0.5) < 0.05 and abs((ratio > c80).mean() - 0.2) < 0.04


# ------------------------------------------------------------------ B2 full time loop (1955-2060), M2b-1

@pytest.fixture(scope="session")
def b2f():
    """B2 full at the RND-012 batch size: 200 worlds x 6 polities x 1,260 months, AI defaults from params."""
    return S.b2_full_summary(S.b2_full(200, seed=14))


@pytest.fixture(scope="session")
def b2f_rec(b2f):
    """Dead-end recognition is read from an arm with theta_kill <= 0.10, so kills never censor the 0.10 crossing."""
    return b2f if P["theta_kill"] <= 0.10 else S.b2_full_summary(S.b2_full(200, seed=14, theta_kill=0.10))


def rnd_012_full_loop_interval_coverage(b2f):
    assert abs(b2f["cov_perf"] - 0.80) < 0.03 and abs(b2f["cov_cost"] - 0.80) < 0.03
    by_decade = b2f["cov_by_decade"][:-1]                         # last decade (2060s) has no samples
    assert np.abs(by_decade - 0.80).max() < 0.03


def rnd_012_full_loop_p_works_deciles(b2f):
    assert b2f["rel_dev"] < 5 and b2f["rel_open_dev"] < 5          # all samples, and samples not yet Proven


def rnd_012_full_loop_basis_members(b2f):
    """Clustered-SE member check at 200 worlds; report.py runs the spec's 2,000-world batch (RND_FULL=1 runs it here)."""
    assert b2f["member_worst"] <= 0


@pytest.mark.skipif(not __import__("os").environ.get("RND_FULL"), reason="2,000 worlds x 3 polities (~30 min); set RND_FULL=1")
def rnd_012_full_loop_basis_members_2000_worlds():
    assert S.b2_full_summary(S.b2_full(2000, seed=15, archetypes=(0, 1, 2)))["member_worst"] <= 0


def rnd_012_full_loop_gate_events_are_calibrated(b2f):
    """Gate-evidence row: samples after a Blocked / FeasibilityFinding event are calibrated (they all work)."""
    g = b2f["gate"]
    assert g[:, 2].sum() >= 30 and np.abs(g[:, 0] - g[:, 1]).max() < 0.05
    assert b2f["gate_now"][1] >= 30 and b2f["gate_now"][0] < 5


def rnd_012_full_loop_gate_evidence_at_event():
    """Right after a Blocked / FeasibilityFinding the tech is calibrated, and ignoring the event (v0.2) is never better.
    In the full loop science has already pushed p_works near 1 before progress 0.4, so the v0.2 gap is small (FINDINGS
    S-14); the exact push is checked by rnd_012_full_loop_gate_event_pushes_proof and the B2-lite gap by
    rnd_012_gate_evidence_closes_mid_bin_gap."""
    on = S.b2_full_summary(S.b2_full(20, seed=16, ticks=480))["gate_now"]
    off = S.b2_full_summary(S.b2_full(20, seed=16, ticks=480, gate_evidence=False))["gate_now"]
    assert on[1] >= 30 and off[1] >= 30
    assert on[0] < 5 and off[0] >= on[0], (on, off)


def rnd_012_full_loop_gate_event_pushes_proof():
    """project_step raises FeasibilityFinding at 0.4 (Penalty) and Blocked at 0.7 (Requires), each pushing ln LR = ln 1e4 once."""
    import science as SC
    c = make_content(1)
    tr = T.sample_truth(c, 1, np.arange(50))
    tr.v_own = np.where(np.where(c.tech_basis >= 0, tr.own, tr.works), 1.0, -1.0)
    s = SC.new_state(c, tr, 50, 1)
    PR.alloc_projects(s)
    s.gate_evidence = 1.0
    pen = np.broadcast_to((tr.gated & ~tr.requires)[:, None, :], s.status.shape)
    req = np.broadcast_to((tr.gated & tr.requires)[:, None, :], s.status.shape)
    for mask, stage, prog in ((pen, 0, 0.4), (req, 1, 0.7)):
        s.status[mask] = SC.DEV
        s.p_stage[mask], s.p_prog[mask] = stage, prog - 1e-9
        s.p_e_base[mask], s.p_t_true[mask], s.p_f_req[mask], s.p_g[mask], s.p_bac[mask] = 1.0, 48.0, 1.0, 1.0, 48.0
    stats = SimpleNamespace(spend_dev=np.zeros(s.status.shape), spend_penalty=np.zeros(s.status.shape), pause_penalty=np.zeros(s.status.shape, int))
    draws = SC.Draws(1, np.arange(50), 1, c)
    sat = np.zeros(s.status.shape, bool)
    p0 = SC.p_works(s, c)
    ev, *_ = PR.project_step(s, c, tr, sat, np.full((50, 1), 1e6), 0, draws, np.inf, stats)
    hit = (pen | req) & (s.status != SC.UNKNOWN) & (s.status != SC.PROVEN)
    assert hit.any() and np.all(ev[hit] == np.log(1e4)) and np.all(ev[~hit] == 0)
    assert np.all(s.gate_event[hit]) and np.all(s.status[req & hit] == SC.PAUSED)
    plain = hit & (c.tech_basis < 0)[None, None]
    bv0 = tuple(x[plain] for x in s.bv)
    SC.push_viability(s, c, ev)
    p = B.p_works(bv0)
    assert np.abs(SC.p_works(s, c)[plain] - p * 1e4 / (p * 1e4 + 1 - p)).max() < 1e-9
    ev2, *_ = PR.project_step(s, c, tr, sat, np.full((50, 1), 1e6), 1, draws, np.inf, stats)
    assert np.all(ev2[req & hit] == 0)                              # blocked project is paused: no repeat evidence


def rnd_013_full_loop_sigma_after_science_and_proof(b2f):
    assert b2f["sig_sci1"] <= 0.80 and b2f["sig_proof"] <= 0.45


def rnd_013_full_loop_error_falls_with_effort(b2f):
    for k in ("eff_perf", "eff_cost"):
        assert np.all(np.diff(b2f[k]) <= 1e-9), (k, b2f[k])


def rnd_013_full_loop_dead_end_recognition(b2f_rec):
    rec = b2f_rec["recognized"]
    assert rec["u~2/3"][3] >= 0.80 and rec["Fringe"][1] >= 0.70, rec


def rnd_014_emission_pooled_per_quarter():
    """Accrual 5, 7, 11 over a quarter is emitted once with noise 1/sqrt(23) (pooling, §4.2.2)."""
    import science as SC
    c = make_content(1)
    tr = T.sample_truth(c, 1, np.arange(1))
    tr.v_own = np.where(tr.works, 1.0, -1.0)
    s = SC.new_state(c, tr, 1, 1)
    t = int(np.flatnonzero(s.status[0, 0] == SC.KNOWN)[0])
    s.acc[0, 0, t, 1] = 5 + 7 + 11
    b0 = tuple(x[0, 0, t].copy() for x in s.bp)
    mask = np.zeros(s.status.shape, bool); mask[0, 0, t] = True
    draws = SC.Draws(1, np.arange(1), 1, c)
    SC.emit(s, tr, mask, draws, 0, 0)
    from scipy.special import ndtri
    y = tr.ln_perf[0, t] + ndtri(draws.u(1, 0, (np.array([0]), np.array([0]), np.array([t])))) / np.sqrt(23)
    ref = B.observe(b0, y[0], 1 / np.sqrt(23))
    assert all(np.allclose(x[0, 0, t], r, atol=1e-12) for x, r in zip(s.bp, ref)) and s.acc[0, 0, t].max() == 0
