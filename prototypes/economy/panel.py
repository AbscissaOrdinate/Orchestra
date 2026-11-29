"""WS-03 §3.5 household panel, wealth marginals and the per-household tax engine (M2(a) P1).

Design (spec §3.5, refined in M2(a)):
- Households live on a deterministic rank-1 (Korobov) lattice: dim 0 is the wealth rank, dims 1-4 give
  the labor score, age score, public-employment draw and sector draw. No RNG, nothing saved.
- Oversampling is by wealth group: each of the five WID groups gets a fixed household count, so group
  membership is exact and the top 0.1% is resolved by 512 households. Weights = group pop / count.
- Every household value is the exact integral of its marginal over its rank cell (closed-form
  antiderivatives), so totals, shares and group means are exact (ECO-040, 048, 142).
"""
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq
from params import P, GROUP_POP, GROUP_EDGES

GROUP_COUNTS = np.array([10240, 10240, 6144, 4096, 2048])  # [D] households per wealth group (sum 32768; finding F-4)
N_BINS = 20


def main():
    gens = lattice_generator(int(GROUP_COUNTS.sum()))
    print("lattice generator a =", gens)
    w = start_groups(P)
    hh = build_panel(P, w)
    print("group means (x mean):", np.round(w / (GROUP_POP @ w), 3))
    print("wealth shares:", {k: round(v, 3) for k, v in wealth_shares(hh).items()})
    print("income top10/top1:", np.round(income_shares(hh), 3))
    print("SCF-group wealth by income (x mean):", np.round(scf_groups(hh), 3))


# ---------------- lattice and scores ----------------
def oversample(v, strata):
    """Map a lattice coordinate to a score quantile, giving each (lo, hi, share) range `share` of households; weights."""
    u, wt, start = np.empty_like(v), np.empty_like(v), 0.0
    for lo, hi, share in strata:
        m = (v >= start) & (v < start + share)
        u[m] = lo + (v[m] - start) / share * (hi - lo)
        wt[m] = (hi - lo) / share
        start += share
    return u, wt


def lattice_generator(n, dims=5):
    """Odd Korobov generator a maximizing the worst shortest vector over the 2D projections (1, a^k)."""
    best, best_a = -1.0, 1
    for a in range(3, n, 2):
        worst = min(shortest_vector(pow(a, k, n), n) for k in range(1, dims))
        if worst > best:
            best, best_a = worst, a
    return best_a


def shortest_vector(c, n):
    """Gauss-reduced shortest vector of the 2D lattice spanned by (1, c) and (0, n)."""
    u, v = np.array([1.0, c]), np.array([0.0, n])
    while True:
        if u @ u > v @ v:
            u, v = v, u
        m = round((u @ v) / (u @ u))
        if m == 0:
            return float(np.sqrt(u @ u))
        v = v - m * u


def scores(p, a=None, counts=None):
    """Household scores and weights. Returns dict with group, u_lo/u_hi (wealth cell), z_L, z_A, u_pub, u_sec, wt."""
    counts = GROUP_COUNTS if counts is None else np.asarray(counts)
    n = int(counts.sum())
    a = a or p.get("lattice_a") or LATTICE_A
    i = np.arange(n)
    v = np.stack([((i * pow(a, k, n)) % n + 0.5) / n for k in range(1, 5)], axis=1)
    group = np.repeat(np.arange(5), counts)
    u_lab, w_lab = oversample(v[:, 0], p["labor_strata"])                 # top labor earners oversampled too
    width = GROUP_POP[group] * w_lab / np.bincount(group, w_lab, 5)[group]  # weights sum to each group's pop share
    start = np.concatenate([[0.0], np.cumsum(width)])[:-1]
    u_lo = GROUP_EDGES[group] + start - np.concatenate([[0.0], np.cumsum(width)])[np.searchsorted(group, group)]
    u_hi = u_lo + width
    z_w = norm.ppf(0.5 * (u_lo + u_hi))
    rho, rho_a = p["rho_LW"], p["rho_AW"]
    z_L = rho * z_w + np.sqrt(1 - rho**2) * norm.ppf(u_lab)
    z_A = rho_a * z_w + np.sqrt(1 - rho_a**2) * norm.ppf(v[:, 1])
    return dict(group=group, u_lo=u_lo, u_hi=u_hi, wt=width, z_L=z_L, z_A=z_A, u_pub=v[:, 2], u_sec=v[:, 3])


# ---------------- marginals ----------------
def body_tail_F(u, sigma, alpha, p_t=0.9):
    """Antiderivative ∫_0^u Q(t) dt of the lognormal-body / Pareto-tail quantile (unnormalized, body Q = exp(σΦ⁻¹))."""
    u = np.asarray(u, float)
    body = np.exp(sigma**2 / 2) * norm.cdf(norm.ppf(np.clip(np.minimum(u, p_t), 1e-300, 1)) - sigma)
    y_t = np.exp(sigma * norm.ppf(p_t))
    e = 1 - 1 / alpha
    tail = y_t * (1 - p_t) ** (1 / alpha) * ((1 - p_t) ** e - np.maximum(1 - u, 0) ** e) / e
    return np.where(u <= p_t, body, np.exp(sigma**2 / 2) * norm.cdf(norm.ppf(p_t) - sigma) + tail)


def wealth3_F(u, sigma, alpha, p0, p_t=0.9):
    """Antiderivative of the 3-parameter wealth quantile (zero below p0), used for the 1955 start and calibration."""
    return np.maximum(body_tail_F(u, sigma, alpha, p_t) - body_tail_F(p0, sigma, alpha, p_t), 0) * (np.asarray(u) >= p0)


def start_groups(p):
    """Mean wealth per household of each group (mean = beta_wy x mean labor income = beta_wy) from the 3-param marginal."""
    F = lambda u: wealth3_F(u, p["sigma_w"], p["alpha_w"], p["p0"], p["p_t"])
    total = F(1.0)
    return (F(GROUP_EDGES[1:]) - F(GROUP_EDGES[:-1])) / GROUP_POP / total * p["beta_wy"]


def group_marginal(w, q_min=0.0, p0=0.306):
    """Piecewise wealth quantile rebuilt from five group means (spec §3.5 v0.3, generalized Pareto rebuild).

    [0, p0): linear from q_min to 0 (net debt or zero wealth); [p0, 0.9): lognormal body y50·exp(σΦ⁻¹(u))
    shared by B50 and M40 (two means -> σ and y50); U9, T09: truncated Pareto; T01: Pareto, each chained
    continuously from the previous threshold. If the groups came from the 3-parameter marginal, its σ and α
    are recovered exactly. Every group mean is matched exactly.
    """
    wb, wm, wu, wt9, wt1 = w
    zp, z9 = norm.ppf(p0), norm.ppf(0.9)
    body = lambda a, b, s: np.exp(s * s / 2) * (norm.cdf(b - s) - norm.cdf(a - s))
    lhs = lambda qm: (0.5 * wb - p0 * qm / 2) / (0.4 * wm)
    ratio = lambda s: body(zp, 0.0, s) / body(0.0, z9, s)
    s_hi = 6.0
    if lhs(q_min) < ratio(s_hi):                      # B50 too poor for any body: deepen the negative floor
        q_min = (0.5 * wb - 0.4 * wm * ratio(s_hi)) * 2 / p0
    sigma = brentq(lambda s: ratio(s) - lhs(q_min), 1e-4, s_hi) if lhs(q_min) < ratio(1e-4) else 1e-4
    y50 = 0.4 * wm / body(0.0, z9, sigma)
    y90 = y50 * np.exp(sigma * z9)
    a1 = pareto_alpha(wu, y90, 0.90, 0.99)
    y99 = y90 * (0.10 / 0.01) ** (1 / a1)
    a2 = pareto_alpha(wt9, y99, 0.99, 0.999)
    y999 = y99 * (0.010 / 0.001) ** (1 / a2)
    m = wt1 / y999
    a3 = m / (m - 1) if m > 1.0005 else 2001.0
    return dict(q_min=q_min, p0=p0, sigma=sigma, y50=y50, y90=y90, a1=a1, y99=y99, a2=a2, y999=y999, a3=a3)


def group_F(u, g):
    """Antiderivative ∫_0^u Q(t) dt of the rebuilt piecewise quantile."""
    u = np.clip(np.asarray(u, float), 0, 1)
    p0, qm, y50, s = g["p0"], g["q_min"], g["y50"], g["sigma"]
    zp = norm.ppf(p0)
    F_d = lambda x: qm * x - qm * x**2 / (2 * p0)
    F_body = lambda x: y50 * np.exp(s * s / 2) * (norm.cdf(norm.ppf(np.clip(x, p0, 0.9)) - s) - norm.cdf(zp - s))
    F_par = lambda x, y, p, a: (y * (1 - p) / (1 - 1 / a)) * (1 - ((1 - x) / (1 - p)) ** (1 - 1 / a))
    c1 = F_d(p0)
    c2 = c1 + F_body(0.9)
    c3 = c2 + F_par(0.99, g["y90"], 0.90, g["a1"])
    c4 = c3 + F_par(0.999, g["y99"], 0.99, g["a2"])
    return np.select(
        [u <= p0, u <= 0.9, u <= 0.99, u <= 0.999],
        [F_d(u), c1 + F_body(u), c2 + F_par(np.minimum(u, 0.99), g["y90"], 0.90, g["a1"]),
         c3 + F_par(np.minimum(u, 0.999), g["y99"], 0.99, g["a2"])],
        c4 + F_par(u, g["y999"], 0.999, g["a3"]))


def fit_wealth3(top10, bot50, top1, p_t=0.9):
    """Exact (antiderivative-based) fit of the 3-parameter marginal: alpha from top1/top10, then p0 and sigma."""
    alpha = 1 / (1 - np.log(top1 / top10) / np.log(0.1))
    def shares3(s, p0):
        F = lambda u: wealth3_F(u, s, alpha, p0, p_t)
        tot = F(1.0)
        return 1 - F(0.9) / tot, F(0.5) / tot
    sig = lambda p0: brentq(lambda s: shares3(s, p0)[0] - top10, 0.05, 5.0)
    p0 = brentq(lambda p0: shares3(sig(p0), p0)[1] - bot50, 0.0, 0.45)
    return sig(p0), alpha, p0


# ---------------- panel ----------------
def build_panel(p, w_groups, old_share=0.18, public_share=0.12, sector_emp=None, sector_cap=None,
                pension=None, q_min=0.0, sc=None):
    """Assemble households: wealth, labor income, roles, sectors, income bins. Returns a dict of arrays."""
    sc = sc or scores(p)
    sector_emp = np.array([0.15, 0.30, 0.48, 0.05, 0.02]) if sector_emp is None else sector_emp
    sector_cap = sector_emp if sector_cap is None else sector_cap
    g = group_marginal(w_groups, q_min, p["p0"])
    w = (group_F(sc["u_hi"], g) - group_F(sc["u_lo"], g)) / sc["wt"]
    lab = labor_cells(sc["z_L"], sc["wt"], p["sigma_L"], p["alpha_L"], p["p_t"])
    wt = sc["wt"]
    retired = weighted_top(sc["z_A"], wt, old_share)
    public = ~retired & (sc["u_pub"] < public_share / (1 - old_share))
    pension = 0.4 * (wt @ lab) if pension is None else pension
    lab_or_pen = np.where(retired, pension, lab)
    cap_inc = group_returns(p)[sc["group"]] * w                          # same portfolio returns as the wealth dynamics
    capital = ~retired & ~public & (cap_inc >= p["theta_cap"] * lab)
    role = np.select([retired, public, capital], [2, 3, 1], 0)            # 0 Wage, 1 Capital, 2 Transfer, 3 Public
    cuts_emp, cuts_cap = np.cumsum(sector_emp) / sector_emp.sum(), np.cumsum(sector_cap) / sector_cap.sum()
    sector = np.where(role == 1, np.searchsorted(cuts_cap, sc["u_sec"]), np.searchsorted(cuts_emp, sc["u_sec"]))
    sector = np.where(role >= 2, -1, sector)                               # Transfer and Public keys have no sector
    y = lab_or_pen + cap_inc
    return dict(wt=wt, group=sc["group"], w=w, lab=lab_or_pen, cap=cap_inc, y=y, role=role, sector=sector,
                bin=weighted_bins(y, wt, N_BINS), marg=g)


def labor_cells(z, wt, sigma, alpha, p_t):
    """Exact labor-income cell values: each household's weighted rank cell integrated under the labor marginal."""
    o = np.argsort(z, kind="stable")
    c = np.concatenate([[0.0], np.cumsum(wt[o])])
    c /= c[-1]
    F = body_tail_F(c, sigma, alpha, p_t)
    vals = np.empty(len(z))
    vals[o] = np.diff(F) / np.diff(c)
    return vals / (wt @ vals)                                              # mean labor income = 1


def keys(hh, value, n0=20):
    """Weighted mean of `value` per EconKey (bin, sector, role), shrunk toward the bin mean, totals preserved."""
    k = (hh["bin"] * 10 + (hh["sector"] + 1)) * 4 + hh["role"]
    uk, inv = np.unique(k, return_inverse=True)
    wsum = np.bincount(inv, hh["wt"])
    vsum = np.bincount(inv, hh["wt"] * value)
    cnt = np.bincount(inv)
    bins = uk // 40
    bin_mean = np.bincount(hh["bin"], hh["wt"] * value, N_BINS) / np.bincount(hh["bin"], hh["wt"], N_BINS)
    x = vsum / wsum
    x = (cnt * x + n0 * bin_mean[bins]) / (cnt + n0)
    scale = np.bincount(bins, vsum, N_BINS) / np.bincount(bins, wsum * x, N_BINS)
    return uk, wsum, x * scale[bins]


# ---------------- taxes ----------------
def bracket_tax(z, thresholds, rates):
    """Progressive tax and marginal rate per household. thresholds ascending, starting at 0."""
    t, r = np.asarray(thresholds, float), np.asarray(rates, float)
    upper = np.append(t[1:], np.inf)
    tax = np.sum(np.clip(z[:, None] - t[None, :], 0, upper - t) * r, axis=1)
    marginal = r[np.searchsorted(t, z, side="right") - 1]
    return tax, marginal


def eti_report(z0, mtr, mtr0, eti):
    """Reported income after the behavioral response z = z0 ((1 - τ)/(1 - τ0))^e (one-step, spec §3.5)."""
    return z0 * ((1 - mtr) / (1 - mtr0)) ** eti


# ---------------- summaries ----------------
def wealth_shares(hh):
    o = np.argsort(hh["w"], kind="stable")
    cw, ww = np.cumsum(hh["wt"][o]), hh["wt"][o] * hh["w"][o]
    tot = ww.sum()
    top = lambda f: ww[cw > 1 - f + 1e-12].sum() / tot
    return dict(top10=top(0.1), top1=top(0.01), top01=top(0.001), bot50=ww[cw <= 0.5 + 1e-12].sum() / tot)


def income_shares(hh):
    o = np.argsort(hh["y"], kind="stable")
    cw, yy = np.cumsum(hh["wt"][o]), hh["wt"][o] * hh["y"][o]
    return np.array([yy[cw > 0.9 + 1e-12].sum(), yy[cw > 0.99 + 1e-12].sum()]) / yy.sum()


def scf_groups(hh):
    """Mean wealth by SCF usual-income group (<20, 20-40, 40-60, 60-80, 80-90, 90-100) / overall mean."""
    bw = np.bincount(hh["bin"], hh["wt"] * hh["w"], N_BINS) / np.bincount(hh["bin"], hh["wt"], N_BINS)
    bw /= hh["wt"] @ hh["w"]
    return np.array([bw[a:b].mean() for a, b in [(0, 4), (4, 8), (8, 12), (12, 16), (16, 18), (18, 20)]])


def weighted_bins(y, wt, n):
    o = np.argsort(y, kind="stable")
    mid = np.cumsum(wt[o]) - 0.5 * wt[o]
    b = np.empty(len(y), int)
    b[o] = np.minimum((mid * n).astype(int), n - 1)
    return b


def weighted_top(score, wt, share):
    o = np.argsort(-score, kind="stable")
    sel = np.zeros(len(score), bool)
    sel[o] = np.cumsum(wt[o]) - 0.5 * wt[o] < share
    return sel


def group_returns(p):
    """Net return on net wealth per group from the §3.5 portfolio (housing rent, equity, bonds, minus mortgage interest)."""
    pf = p["portfolio"]
    gross = pf["h"] * p["r_H"] + pf["e"] * p["r_E"] + pf["b"] * p["r_B"] - pf["m"] * p["r_M"]
    return gross / (1 - pf["m"])


def pareto_alpha(mean, y, p, q):
    """Tail exponent of a Pareto segment on [p, q) starting at threshold y with the given segment mean."""
    def seg_mean(a):
        if abs(a - 1) < 1e-9:
            return y * (1 - p) / (q - p) * np.log((1 - p) / (1 - q))
        e = 1 - 1 / a
        return y * (1 - p) ** (1 / a) * ((1 - p) ** e - (1 - q) ** e) / (e * (q - p))
    if mean <= seg_mean(1e3):
        return 1e3                                    # segment flat at its threshold (degenerate; caught by ECO-141)
    if mean >= seg_mean(0.05):
        return 0.05                                   # fatter than any admissible tail (bounded; F-30)
    return brentq(lambda a: seg_mean(a) - mean, 0.05, 1e3, xtol=1e-14)


LATTICE_A = 2207        # found by lattice_generator(32768); re-run it to reproduce


if __name__ == "__main__":
    main()


def lattice_generator_quick(n, tries=4000):
    """Generator search over the first `tries` odd candidates (for large reference panels)."""
    best, best_a = -1.0, 1
    for a in range(3, min(n, 2 * tries), 2):
        worst = min(shortest_vector(pow(a, k, n), n) for k in range(1, 5))
        if worst > best:
            best, best_a = worst, a
    return best_a
