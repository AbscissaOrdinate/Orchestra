"""Engineering projects, spec §4.5: execution growth, schedule growth, estimate(), phase cost split."""
import numpy as np
from scipy.special import ndtri
from scipy.stats import qmc
import belief as B
from params import P, immaturity

LN_PROOF = np.log(1e4)                             # gate events and acceptance passes prove viability (§0, S-3)


def lognormal(mean, cv, z):
    s2 = np.log1p(cv ** 2)
    return np.exp(np.log(mean) - s2 / 2 + np.sqrt(s2) * z)


def growth(u, z, p=P):
    """(G, S) from standard normals z[..., 0:2] given immaturity u; corr(ln G, ln S) = rho (§4.5.3)."""
    g = lognormal(p["g_mean"][0] + p["g_mean"][1] * u, p["g_cv"][0] + p["g_cv"][1] * u, z[..., 0])
    zs = p["rho"] * z[..., 0] + np.sqrt(1 - p["rho"] ** 2) * z[..., 1]
    return g, lognormal(p["s_mean"][0] + p["s_mean"][1] * u, p["s_cv"][0] + p["s_cv"][1] * u, zs)


def start_belief(trl, ln_kappa, rng):
    """Cost belief of a project's critical tech at start: prior + science to TRL, tests above TRL 5.4,
    proof observation for a mature tech (§4.3, §4.5.5). Returns the belief tuple."""
    m_sci = np.clip((trl - 1) / 3, 0, 1)
    tests = np.where(trl >= 6, 2, (trl >= 5.4).astype(int))
    sd = 1 / np.sqrt(P["info"]["cost"] * m_sci + P["test_prec"]["cost"] * tests)
    b1 = B.observe(B.prior_cost(trl.shape), ln_kappa + sd * rng.standard_normal(trl.shape), sd)
    sd_p = P["cost_obs_on_proof"]
    b2 = B.observe(b1, ln_kappa + sd_p * rng.standard_normal(trl.shape), sd_p)
    return tuple(np.where((trl >= 6)[..., None], x2, x1) for x1, x2 in zip(b1, b2))


def estimate(b_cost, u, qs=(0.5, 0.8), seed=0, stream="committed"):
    """P-quantile budget multipliers (cost, schedule) relative to the engineering point estimate (§4.5.7).
    Same 256 standard normals for every call, so the result is a pure function of (belief, u)."""
    if stream == "committed":                                                          # spec v0.3 §4.5.7
        z = committed_points()
    elif stream == "sobol":
        z = ndtri(qmc.Sobol(3, scramble=True, seed=seed).random(P["n_estimate"]))   # fixed low-discrepancy stream
    elif stream == "lhs":                                                              # Latin hypercube on a fixed key (Rust-portable)
        z = ndtri(qmc.LatinHypercube(3, seed=seed).random(P["n_estimate"]))
    else:                                                                              # spec v0.2 form, kept for the S-1 comparison
        z = np.random.default_rng(seed).standard_normal((P["n_estimate"], 3))
    g, s = growth(np.asarray(u)[..., None], z)                                   # (..., n)
    w, mu, sd = b_cost
    ln_k = mu[..., 0:1] + sd[..., 0:1] * z[:, 2]                                 # cost belief is single-component
    cost = np.exp(ln_k) / B.mean(b_cost, log=True)[..., None] * g
    return [np.quantile(cost, q, axis=-1) for q in qs], [np.quantile(s, q, axis=-1) for q in qs]


def phase_multipliers(g):
    """Cost-rate multiplier per phase when the excess growth (G - 1) is allocated by variance share (§4.5.4)."""
    return 1 + (g[..., None] - 1) * P["phase_var_share"] / P["phase_w"]


# ------------------------------------------------------------------ time loop (§4.5.1-4.5.5), state on the (worlds, polities, techs) grid

def n_slots(budget_dev):
    """N_slots = clamp(round(sqrt(B / B_slot)), 1, 20), B = 12-month paid project budget (§4.5.1)."""
    return np.clip(np.round(np.sqrt(12 * budget_dev / P["b_slot"])), 1, 20).astype(int)


def work_rate(f, r_star):
    """Productive work per month from funding f at efficient rate R* (§4.5.2)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        x = np.where(r_star > 0, f / r_star, 0.0)
    w = np.where(x <= 1, f - P["overhead"] * r_star * (1 - x), r_star * (1 + P["crash_beta"] * np.log(np.minimum(np.maximum(x, 1), P["x_cap"]))))
    return np.maximum(w, 0.0)


def start_projects(s, c, tr, start, year, tick, draws):
    """New development projects at `start` (W, Pol, T): u from TRL = 1 + 3 m_sci, G and S, baseline (§4.5.3)."""
    if not start.any():
        return
    idx = np.nonzero(start)
    w, t = idx[0], idx[2]
    u = immaturity(1 + 3 * s.m[idx])
    prem = np.exp(np.maximum(0.0, c.tech_D[t] - year) / P["tau_p"])
    z0, z1 = ndtri(draws.u(8, tick, idx)), ndtri(draws.u(9, tick, idx))
    g, sch = growth(u, np.stack([z0, z1], -1))
    bac = c.tech_base_dev[t] * B.mean(tuple(x[idx] for x in s.bk), log=True) * prem
    for name, val in (("u", u), ("g", g), ("z0", z0), ("bac", bac), ("e_base", c.tech_base_dev[t] * np.exp(tr.ln_kappa[w, t]) * prem),
                      ("t_true", P["t_nominal"] * sch), ("f_req", bac / P["t_nominal"]), ("prog", 0.0), ("stage", 0),
                      ("rework", 0.0), ("hold", 0), ("first_int", True), ("start_tick", tick)):
        getattr(s, "p_" + name)[idx] = val
    s.status[idx] = 2


def alloc_projects(s):
    """Project fields on the (W, Pol, T) grid: one development project per polity per tech."""
    for name, dt in (("u", float), ("g", float), ("z0", float), ("bac", float), ("e_base", float), ("t_true", float),
                     ("f_req", float), ("prog", float), ("stage", np.int8), ("rework", float), ("hold", np.int16),
                     ("first_int", bool), ("start_tick", np.int32)):
        setattr(s, "p_" + name, np.zeros(s.status.shape, dt))
    s.n_fail = np.zeros(s.status.shape, np.int16)


MS = np.array([0.4, 0.7, 0.7, 1.0, 1.0])          # milestone per stage: 0 design, 1 build, 2 integration test, 3 test phase, 4 acceptance


def project_step(s, c, tr, sat, budget_dev, tick, draws, m_pause, stats):
    """One month of every running project: funding response, Penalty/Requires gates, tests (§4.4, §4.5.2, §4.5.5).
    Returns (ln LR viability evidence per tech, mask of techs tested this month, mask of techs proven this month)."""
    dev = s.status == 2
    f = np.where(dev, s.p_f_req, 0.0)
    scale = np.minimum(1.0, budget_dev / np.maximum(f.sum(-1), 1e-12))[..., None]
    f = f * scale
    phase = np.searchsorted([0.4, 0.7], s.p_prog, side="right")
    m_phase = np.take_along_axis(phase_multipliers(s.p_g), phase[..., None], -1)[..., 0]
    r_star = m_phase * s.p_e_base / np.maximum(s.p_t_true, 1e-9)
    w = np.where(dev, work_rate(f, r_star), 0.0)
    rw = np.minimum(w, s.p_rework)
    s.p_rework -= rw
    w -= rw
    s.p_hold = np.where(dev, np.maximum(s.p_hold - 1, 0), s.p_hold)
    busy = (s.p_rework > 0) | (s.p_hold > 0)
    penalty = tr.gated[:, None] & ~tr.requires[:, None] & ~sat
    pen = np.where(penalty, tr.cost_mult[:, None], 1.0)
    stats.spend_dev += f
    s.cum_effort += f / c.tech_base_dev
    stats.spend_penalty += f * (1 - 1 / pen)
    working = dev & ~busy & np.isin(s.p_stage, (0, 1, 3))
    ms = MS[s.p_stage]
    s.p_prog = np.where(working, np.minimum(s.p_prog + w / np.maximum(m_phase * s.p_e_base * pen, 1e-12), ms), s.p_prog)
    reached = working & (s.p_prog >= ms - 1e-12)
    st0 = s.p_stage.copy()
    ev = np.zeros(s.status.shape)
    # design review at 0.4: a Penalty gate's FeasibilityFinding proves viability (§4.4, S-3); AI pauses iff cost_mult > M_pause
    rev = reached & (st0 == 0)
    find = rev & penalty
    ev += np.where(find & ~s.gate_event, s.gate_evidence * LN_PROOF, 0.0)    # first event per (polity, tech) only: a repeat is no new evidence
    s.gate_event |= find
    s.factor |= find
    pause = find & (tr.cost_mult[:, None] > m_pause)
    s.p_stage = np.where(rev, 1, s.p_stage)
    # integration milestone 0.7: an unsatisfied Requires gate blocks (Blocked event proves viability) and the AI pauses
    integ = reached & (st0 == 1)
    blocked = integ & tr.requires[:, None] & ~sat
    ev += np.where(blocked & ~s.gate_event, s.gate_evidence * LN_PROOF, 0.0)
    s.gate_event |= blocked
    s.p_stage = np.where(integ & ~blocked, 2, s.p_stage)
    s.status[pause | blocked] = 3
    stats.pause_penalty += pause
    # tests: integration (stage 2) and acceptance (stage 4), each tech the project matures (here: one)
    works = tr.works[:, None]
    pf = P["p_fail_base"] + P["p_fail_u"] * s.p_u
    thr = ndtri(1 - pf)
    t_int = dev & ~busy & (st0 == 2)
    t_acc = dev & ~busy & (st0 == 4)
    di = np.nonzero(t_int | t_acc)
    eps, u_t = np.zeros(dev.shape), np.ones(dev.shape)
    eps[di], u_t[di] = ndtri(draws.u(10, tick, di)), draws.u(11, tick, di)
    # the first integration attempt shares the project's test-phase growth draw (failure and overrun are one event);
    # retests are fresh draws, so repeated outcomes stay independent given `works` and the binary LRs stay exact
    z_test = np.where(s.p_first_int, np.sqrt(P["phase_var_share"][2]) * s.p_z0 + np.sqrt(1 - P["phase_var_share"][2]) * eps, eps)
    ok_int = np.where(works, z_test <= thr, u_t < P["p_false_pass"])
    ok_acc = works & (u_t < P["q_accept"])
    lr_int = np.where(ok_int, np.log((1 - pf) / P["p_false_pass"]), np.log(pf / (1 - P["p_false_pass"])))
    lr_acc = np.where(ok_acc, LN_PROOF, np.log(1 - P["q_accept"]))
    ev += np.where(t_int, lr_int, 0.0) + np.where(t_acc, lr_acc, 0.0)
    tested = t_int | t_acc
    passed = np.where(t_int, ok_int, ok_acc) & tested
    failed = tested & ~passed
    s.p_first_int = np.where(t_int, False, s.p_first_int)
    s.acc[..., 1] += np.where(tested, P["test_prec"]["perf"], 0.0)
    s.acc[..., 2] += np.where(tested, P["test_prec"]["cost"], 0.0) + np.where(t_acc & ok_acc, P["cost_obs_on_proof"] ** -2, 0.0)
    s.p_rework = np.where(failed, P["rework_frac"] * s.p_bac, s.p_rework)
    s.p_hold = np.where(failed, P["rework_months"], s.p_hold)
    s.n_fail += failed
    s.p_stage = np.where(t_int & ok_int, 3, s.p_stage)
    s.p_stage = np.where(reached & (st0 == 3), 4, s.p_stage)
    proven = t_acc & ok_acc
    return ev, tested, proven, failed


def committed_points():
    """The 256 x 3 point set in content/core/rnd/estimate_points.ron (generated by make_estimate_points.py)."""
    import ast, pathlib
    path = pathlib.Path(__file__).resolve().parents[2] / "content/core/rnd/estimate_points.ron"
    body = "\n".join(l for l in path.read_text().splitlines() if not l.lstrip().startswith("//"))
    return np.array(ast.literal_eval(body))
