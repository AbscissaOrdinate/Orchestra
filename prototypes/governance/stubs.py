"""Stubs for WS-03 (EconOutcomes per EconKey), WS-11 (personnel) and WS-06 (war), vectorized over runs.

The econ stub is deliberately simple: a lognormal + Pareto income marginal, AR(1) growth, a progressive
surcharge, VAT, targeted transfers and the WS-03 leakage rule for rents. It reacts to WS-04 outputs with the
one-tick lag of WS-03 §2.1. Swap it for the M2(a) prototype behind the same fields when that exists.
"""
import numpy as np
import presets as Pr

T_TOTAL = 1260   # 1955–2060


def bin_incomes(sigma=0.7, alpha=2.0, p_t=0.90):
    """Vigintile mean incomes (mean 1) of a lognormal body with a Pareto tail above p_t."""
    from scipy.stats import norm
    p = (np.arange(200_000) + 0.5) / 200_000
    q = np.exp(sigma * norm.ppf(np.minimum(p, p_t)))
    tail = p > p_t
    q[tail] = q[tail] * ((1 - p_t) / (1 - p[tail])) ** (1 / alpha)
    yb = q.reshape(20, -1).mean(1)
    return yb / yb.mean()


YB = bin_incomes()


def pop_shares(t):
    """pop_k (K,) at tick t: role and sector mix per bin; agriculture shrinks over 1955–2060."""
    r = (np.arange(20) + 0.5) / 20
    tr = 0.30 * (1 - r) + 0.05
    pu = np.full(20, 0.08)
    cap = 0.6 * r ** 4
    wage = 1 - tr - pu - cap
    f = t / T_TOTAL
    agri = 0.40 + (0.05 - 0.40) * f
    sec = np.stack([agri * (1.6 - 1.2 * r), np.full(20, 0.30), (0.25 + 0.3 * f) * (0.6 + 0.8 * r),
                    np.full(20, 0.03), np.full(20, 0.002 + 0.008 * f)])
    sec = sec / sec.sum(0)
    pop = np.zeros(Pr.NK)
    for role, share in ((Pr.WAGE, wage), (Pr.CAPITAL, cap)):
        for s in range(Pr.NS):
            m = (Pr.KR == role) & (Pr.KS == s)
            pop[m] = 0.05 * share * sec[s]
    pop[Pr.KR == Pr.TRANSFER] = 0.05 * tr
    pop[Pr.KR == Pr.PUBLIC] = 0.05 * pu
    return pop


ROLE_Y = np.array([1.0, 1.3, 0.4, 1.0])   # gross income multiplier by role
ROLE_W = np.array([0.8, 2.5, 1.0, 0.8])   # wealth multiplier by role


def gross_income(pop):
    g = YB[Pr.KB] * ROLE_Y[Pr.KR]
    return g / (pop * g).sum()


def key_wealth(pop, top10):
    """Wealth per key: bin wealth ∝ YB^γ with γ set to hit the top-10% (bins 18–19) share, × role factor."""
    lo, hi = 0.5, 8.0
    for _ in range(50):
        gam = 0.5 * (lo + hi)
        wb = YB ** gam
        share = wb[18:].sum() / wb.sum()
        lo, hi = (gam, hi) if share < top10 else (lo, gam)
    w = wb[Pr.KB] * ROLE_W[Pr.KR]
    for b in range(20):                       # role factors normalized within each bin
        m = Pr.KB == b
        w[m] *= wb[b] / ((pop[m] * w[m]).sum() / pop[m].sum())
    return w / (pop * w).sum()


class Econ:
    """State over runs. step() returns the WS-03 → WS-04 fields for this tick."""

    def __init__(self, n, rng, P, top10=None):
        self.n, self.rng, self.P = n, rng, P
        self.top10 = top10 or (lambda t: 0.55)
        self.pop = pop_shares(0)
        self.gross = gross_income(self.pop)
        self.wealth = key_wealth(self.pop, self.top10(0))
        self.Y = np.ones(n)
        self.g = np.full(n, P["g_mean"])
        self.infl = np.full(n, P["infl_mean"])
        self.gap = np.zeros(n)            # transient output loss (shocks), decays
        self.extra_g = np.zeros(n)        # scenario-imposed annual growth change
        self.y_hist = None

    def disp_income(self, x):
        """Real disposable income per key (R, K) given instruments x (R, X)."""
        top = x[:, Pr.IX["top_rate"]][:, None] * (Pr.KB >= 15)[None]
        r = (Pr.KB + 0.5) / 20
        tau = 0.10 + 0.5 * x[:, Pr.IX["vat"]][:, None] * (1.2 - 0.4 * r)[None] + top
        target = np.where(Pr.KR == Pr.TRANSFER, 0.7, 0.0) + np.where((Pr.KB <= 4) & (Pr.KR == Pr.WAGE), 0.3, 0.0)
        tw = target / (self.pop * target).sum()
        tr = x[:, Pr.IX["transfers"]][:, None] * tw[None]
        return self.gross[None] * (1 - tau) + tr, tau, tr

    def step(self, t, x, K, gov_out):
        P, n = self.P, self.n
        if t % 12 == 0:
            self.pop = pop_shares(t)
            self.gross = gross_income(self.pop)
            self.wealth = key_wealth(self.pop, self.top10(t))
        # growth with WS-04 feedback (previous tick): investment sentiment, shocks
        eps = self.rng.standard_normal(n)
        self.g = P["g_mean"] + P["g_rho"] * (self.g - P["g_mean"]) + P["g_sd"] * np.sqrt(1 - P["g_rho"] ** 2) * eps
        g_eff = self.g + P["invest_gain"] * gov_out["invest"] + self.extra_g
        self.Y = self.Y * np.exp(g_eff / 12) * (1 - 0.3 * gov_out["capital_loss"])
        self.gap = 0.9 * self.gap + gov_out["output_loss"]
        Yeff = self.Y * (1 - P["unrest_drag"] * gov_out["unrest"]) * (1 - self.gap)
        self.infl = P["infl_mean"] + 0.95 * (self.infl - P["infl_mean"]) + P["infl_sd"] * 0.31 * self.rng.standard_normal(n)
        unemp = np.clip(P["u_mean"] - 0.5 * (g_eff - P["g_mean"]) + 0.05 * gov_out["unrest"], 0.01, 0.4)
        y0, tau, tr = self.disp_income(x)
        y = y0 * Yeff[:, None]
        if self.y_hist is None:
            back = np.exp(-g_eff[:, None, None] * (12 - np.arange(12))[None, None] / 12)
            self.y_hist = y[:, :, None] * back
        g12 = y / self.y_hist[:, :, 0] - 1
        self.y_hist = np.concatenate([self.y_hist[:, :, 1:], y[:, :, None]], axis=2)
        disc = (x * Pr.DISCRETIONARY[None]).sum(1)
        rents = P["c_leak"] * K * disc * Yeff                       # per capita, real
        G_pc = (x * Pr.PUBLIC_W[None]).sum(1) * (1 - P["c_leak"] * K) * Yeff
        return dict(pop=self.pop, y=y, g12=g12, tau=tau, tr=tr * Yeff[:, None], wealth=self.wealth * Yeff[:, None],
                    growth=g_eff, infl=self.infl, unemp=unemp, rents=rents, G_pc=G_pc, Ybar=Yeff,
                    defense=x[:, Pr.IX["defense"]] * Yeff)

    def project(self, x_old, x_new):
        """Linear incidence preview (WS-03 project()): relative change of disposable income per key."""
        a, _, _ = self.disp_income(x_old)
        b, _, _ = self.disp_income(x_new)
        return b / a - 1


def personnel(n, intsec_law=None):
    """WS-11 stub: coercion capacity per coercive faction (R, F) from personnel × readiness × weight.
    Internal-security weight follows the internal-security law (G-8)."""
    k = np.zeros((n, Pr.NF))
    for f, sh in Pr.SERVICE.items():
        k[:, f] = Pr.MIL_SHARE * sh * 0.7 * Pr.COERCION_W[f]
    w = Pr.COERCION_W[Pr.STATE] if intsec_law is None else Pr.INTSEC_W[np.clip(np.rint(intsec_law), 0, 2).astype(int)]
    k[:, Pr.STATE] = Pr.INTSEC_SHARE * 0.7 * w
    return k
