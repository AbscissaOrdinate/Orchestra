"""M2(a) P3: structural beliefs, official statistics and the budget projection (§3.11, ECO-100–103).

Six subjects per polity (POAM #46). Multiplicative subjects (mG, kappa, eti, d_lim) are believed in log space;
additive ones (r_star, g_trend) in levels. Each January one observation per subject arrives with
σ_obs = σ0 / stat_capacity, and a conjugate normal update narrows the belief.
`project` sees only `polity_view(st)`, which has no `truth` (ARC-012 is compile-enforced in Rust; here by construction).
"""
import copy
import numpy as np
import model

LOG_SUBJECTS = ("mG", "kappa", "eti", "d_lim")
INFLUENTIAL = ("mG", "d_lim", "g_trend")          # ±1σ cases of the projection [D]


def init(st, rel_sd=None, seed=0):
    """Prior beliefs. Default: archetype values with σ0 = worldgen spread (the polity knows the prior, not its draw).
    rel_sd: centre beliefs on truth with this σ (ECO-102 and S17 test setting)."""
    p, R, truth = st["p"], st["R"], st["truth"]
    sd0 = model.TRUTH_SD
    if rel_sd is None:
        mu = {k: np.full(R, prior_value(p, k)) for k in sd0}
        sd = {k: np.full(R, sd0[k]) for k in sd0}
    else:
        z = np.array([model.worldgen_normals(seed, r, purpose=13, n=len(sd0)) for r in range(R)])
        mu = {k: to_value(k, to_space(k, truth[k]) + rel_sd * scale(k) * z[:, j]) for j, k in enumerate(sd0)}
        sd = {k: np.full(R, max(rel_sd, 1e-12) * scale(k)) for k in sd0}
    st["belief_mu"], st["belief_sd"], st["beliefs"], st["obs_year"] = mu, sd, True, 0


def observe(st, stat_capacity=None):
    """Annual observation and normal update for every subject (skipped inside a projection)."""
    if st.get("projecting"):
        return
    p, R = st["p"], st["R"]
    cap = p.get("stat_capacity", 1.0) if stat_capacity is None else stat_capacity
    st["obs_year"] += 1
    for j, k in enumerate(model.TRUTH_SD):
        s_obs = model.TRUTH_SD[k] / cap
        eps = np.array([model.worldgen_normals(p.get("seed", 0), r, purpose=1000 + st["obs_year"], n=6)[j] for r in range(R)])
        obs = to_space(k, st["truth"][k]) + s_obs * eps
        v, mu = st["belief_sd"][k] ** 2, to_space(k, st["belief_mu"][k])
        post_v = 1 / (1 / v + 1 / s_obs ** 2)
        st["belief_mu"][k] = to_value(k, post_v * (mu / v + obs / s_obs ** 2))
        st["belief_sd"][k] = np.sqrt(post_v)


def official_stats(truth_values, stat_bias=0.0, noise_sd=0.0, rng=None):
    """§3.11 reported = truth × (1 + stat_bias + noise); returns (reported, breakdown with 'statistical discrepancy')."""
    x = np.asarray(truth_values, float)
    noise = 0.0 if noise_sd == 0 or rng is None else noise_sd * rng.standard_normal(x.shape)
    reported = x * (1 + stat_bias + noise)
    return reported, {"truth": x, "statistical discrepancy": reported - x}


def polity_view(st):
    """What a polity may read: the full state without `truth` (ARC-012)."""
    return {k: v for k, v in st.items() if k != "truth"}


def project(view, draft=None, horizon=60, cases=True):
    """Run the same step functions with shocks at their means and regimes frozen, parameters at belief means.
    draft: ctrl overrides (the budget draft). Returns mid paths and, if cases, pessimistic/optimistic ±1σ paths."""
    out = dict(mid=run_case(view, draft, horizon, view["belief_mu"]))
    if cases:
        for name, sign in (("pessimistic", -1), ("optimistic", 1)):
            mu = dict(view["belief_mu"])
            for k in INFLUENTIAL:
                good = -1 if k == "mG" else 1                     # [D] lower multiplier = better for consolidation drafts
                mu[k] = to_value(k, to_space(k, mu[k]) + sign * good * view["belief_sd"][k])
            out[name] = run_case(view, draft, horizon, mu)
    return out


# ============================== helpers ==============================
def run_case(view, draft, horizon, mu):
    s = copy.deepcopy(view)
    s["truth"], s["projecting"] = {k: np.array(v, float) for k, v in mu.items()}, True
    ctrl = dict(shocks=False, regimes=False, **(draft or {}))
    path = {k: [] for k in ("Y", "pi", "d", "gap")}
    for _ in range(horizon):
        model.step(s, ctrl)
        for k in path:
            path[k].append(np.array(s[k], float))
    return {k: np.array(v) for k, v in path.items()}


def prior_value(p, k):
    return dict(mG=1.0, kappa=p["kappa"], eti=p["eti"], d_lim=p["d_lim"], r_star=p["r_star"], g_trend=0.0)[k]


def scale(k):
    """σ unit: relative σ for log subjects; additive subjects scale σ by their worldgen spread / 0.2."""
    return 1.0 if k in LOG_SUBJECTS else model.TRUTH_SD[k] / 0.2


def to_space(k, x):
    return np.log(x) if k in LOG_SUBJECTS else np.asarray(x, float)


def to_value(k, x):
    return np.exp(x) if k in LOG_SUBJECTS else x
