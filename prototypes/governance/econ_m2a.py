"""WS-03 adapter: the M2(a) P3 economy (`prototypes/economy`, panel coupled) behind the `stubs.Econ` interface.

Same fields as the stub (WS-03 §2.4 `EconOutcomes` per EconKey, budget aggregates, stress indicators, `project()`),
so `gov.Gov(..., econ=scenarios.m2a(seed))` swaps it in without touching the governance model (PLAN §3, POAM #63/#84).

What comes from M2(a): macro state (output, growth, measured and true inflation, unemployment, debt), leakage rents
(ECO-047), and, per EconKey, the household panel's population, disposable income, wealth and net nominal assets
(F-32), rebuilt every fiscal year from the five-group wealth dynamics (32,768 households, P1 defaults; POAM #57).
WS-04 → WS-03 inputs: corruption = K, discretionary budget share from the instrument lines, transfer cover,
investment sentiment, unrest drag.

Prototype simplifications [D]:
  * The key distribution is annual (the panel is rebuilt each January); monthly incomes scale it by real output
    Y_t/Y_0, and the inflation loss uses that month's true inflation: y = (yd − NNA·max(π, 0)) · Y_t/Y_0 / ȳ_0.
  * Per-run top-rate changes (S2 arm b) act on key incomes as Δrate × E[max(labor − top threshold, 0)] per key;
    the economy's shared tax schedule changes only through `top_rate_path` (S5). VAT is not wired (not used by the
    scenarios that call this adapter).
  * `extra_g` (scenario growth change, %/yr) shifts TFP: A ← A·exp(extra_g/12) each month.
  * The inflation loss is capped at `m2a_loss_cap` (0.9) of disposable income, so a key never reaches the 1e-6 income
    floor (which would blow up g12). It binds above ≈ 17% inflation for the most nominal-heavy key (NNA/yd ≈ 5.2); it
    doesn't bind in the 12% G-33 runs.
  * Units: per-household values divided by the start mean gross income ȳ_0, so the start mean is 1 as in the stub.
  * v0.8 (#291): the returned dict adds the WS-04 stress inputs `spread` (S_nl, a fraction) and `bands` (the four
    WS-03 §3.8 flags WS-04's climate reads, with WS-03's enter/exit rules; hyperinflation uses annual π ≥ 50%·12 as
    a proxy for monthly ≥ 50%). Scenario inputs, read by WS-04 only (they do not feed back into the economy):
    `spread_add` (added to the reported spread), `force_bands` ((R,) bool: fiscal crisis and critical debt on),
    `u_add` (added to reported unemployment), `key_mult` (relative income per key, S15). Output shocks use `extra_g`.
"""
import pathlib
import sys

import numpy as np
import presets as Pr

ECON_DIR = pathlib.Path(__file__).resolve().parent.parent / "economy"


def load_economy():
    """Import the M2(a) modules with the economy's own `params` (both prototypes have a `params.py`), then restore
    the governance `params` so later imports are unaffected. The economy modules keep their bound references."""
    names = ("params", "demography", "panel", "wealth_groups", "distribution", "model")
    saved = {k: sys.modules.pop(k) for k in names if k in sys.modules}
    sys.path.insert(0, str(ECON_DIR))
    try:
        import model, distribution, panel, wealth_groups, params   # noqa: E401
        mods = (model, distribution, panel, wealth_groups, params.P)
    finally:
        sys.path.remove(str(ECON_DIR))
        econ_params = sys.modules.pop("params")
        sys.modules.update({k: v for k, v in saved.items() if k == "params"})
        sys.modules["econ_params"] = econ_params
    return mods


M, D, PN, WG, EP = load_economy()

GOV_KEY = None         # econ key id -> governance key index, built on first use


class EconM2a:
    """State over runs, one M2(a) polity per run. step() returns the WS-03 → WS-04 fields for this tick."""

    def __init__(self, n, rng, P, arch="A", seed=0, top_rate_path=None, skill_bias_path=None, infl_channel=True):
        self.n, self.P, self.infl_channel = n, P, infl_channel
        self.cost_push = 0.0                                   # scenario input (S5 inflation arm)
        self.spread_add, self.force_bands, self.u_add = 0.0, None, 0.0    # v0.8 scenario inputs (S13–S14)
        self.key_mult = None                                   # (K,) or (R, K) relative income multiplier (S15)
        self.band_on = {k: np.zeros(n, bool) for k in ("fiscal_crisis", "debt_critical", "hyperinflation", "shortages")}
        self.fc_quiet = np.zeros(n)
        self.pi_log = []
        self.st = M.init(arch, runs=n, seed=seed, overrides=dict(couple_panel=True))
        self.top_path, self.skill_path = top_rate_path, skill_bias_path
        sched = self.st["dist"]["schedule"]
        self.thr_top, self.top0 = sched["thresholds"][-1], sched["rates"][-1]
        self.disc0 = self.st["p"]["disc"]["defense"] + self.st["p"]["disc"]["other"]
        self.extra_g = np.zeros(n)
        self.Y0 = self.st["Y"].copy()
        self.y_hist = None
        self.refresh()
        self.ybar0 = (self.keyed["pop"] * self.keyed["gross"]).sum(1)          # start mean gross income per run

    # ---------- annual distribution cache
    def refresh(self):
        """Per-run, per-key panel values in mean-labor units: pop, gross, disposable, wealth, NNA, pensions,
        labor above the top threshold. Called at start and after each fiscal-year rollover."""
        st, n = self.st, self.n
        pf = WG.portfolio(EP)
        vals = {k: np.zeros((n, Pr.NK)) for k in ("pop", "gross", "yd", "wealth", "nna", "pens", "above")}
        for r in range(n):
            hh = D.build(st, r)
            D.evaluate(st, hh, st["dist"]["schedule"])
            gross_w = hh["w"] / (1 - pf["m"][hh["group"]])
            per_hh = dict(gross=hh["y"], yd=hh["yd"], wealth=hh["w"],
                          nna=(pf["b"][hh["group"]] - pf["m"][hh["group"]]) * gross_w,
                          pens=hh["lab"] * (hh["role"] == 2),
                          above=np.maximum(hh["lab"] * (hh["role"] != 2) - self.thr_top, 0.0))
            for name, v in per_hh.items():
                with np.errstate(invalid="ignore", divide="ignore"):   # bins with an all-zero value (e.g. `above`)
                    key, pop, x = PN.keys(hh, v)
                vals[name][r] = fill_keys(key, np.nan_to_num(x), pop)
            vals["pop"][r] = fill_keys(key, pop, pop, empty=0.0)
        self.keyed = vals

    # ---------- WS-04 → WS-03 inputs
    def ctrl(self, t, x, K, gov_out):
        dx = x - Pr.X0[None]
        disc_lines = [Pr.IX[k] for k in Pr.BUDGET if k != "transfers"]
        tr_ratio = x[:, Pr.IX["transfers"]] / Pr.X0[Pr.IX["transfers"]]
        P = self.P
        c = dict(corruption=K, pension_cover=P["m2a_pension_cover"] * tr_ratio, benefit_cover=P["m2a_benefit_cover"] * tr_ratio,
                 invest_mod=P["m2a_invest_gain"] * gov_out["invest"],
                 output_loss=P["m2a_unrest_drag"] * gov_out["unrest"] + gov_out["output_loss"],
                 capital_loss=P["m2a_capital_loss"] * gov_out["capital_loss"], cost_push=self.cost_push)
        if t % 12 == 0:
            c["disc_share"] = np.maximum(self.disc0 + dx[:, disc_lines].sum(1), 0.02)
            if self.top_path is not None:
                sched = self.st["dist"]["schedule"]
                c["schedule"] = dict(thresholds=list(sched["thresholds"]), rates=list(sched["rates"][:-1]) + [self.top_path(t)])
        if self.skill_path is not None:
            c["skill_bias"] = self.skill_path(t)
        return c

    # ---------- one month
    def step(self, t, x, K, gov_out):
        st = self.st
        st["A"] = st["A"] * np.exp(self.extra_g / 12)[:, None]
        fin = M.step(st, self.ctrl(t, x, K, gov_out))
        if st["t"] > 1 and (st["t"] - 1) % 12 == 0:          # this step began with the fiscal-year rollover
            self.refresh()
        kv = self.keyed
        Ybar = st["Y"] / self.Y0
        pi = np.maximum(st.get("pi_true", st["pi"]), 0.0)
        dtop = x[:, Pr.IX["top_rate"]] - Pr.X0[Pr.IX["top_rate"]]
        tr_ratio = x[:, Pr.IX["transfers"]] / Pr.X0[Pr.IX["transfers"]]
        yd = kv["yd"] - dtop[:, None] * kv["above"] + (tr_ratio - 1)[:, None] * kv["pens"]
        infl_loss = np.minimum(kv["nna"] * pi[:, None] * self.infl_channel, self.P["m2a_loss_cap"] * np.maximum(yd, 0.0))
        self.pi_log.append(st["pi_true"].copy())
        scale = (Ybar / self.ybar0)[:, None]
        y = np.maximum(yd - infl_loss, 1e-6) * scale
        if self.key_mult is not None:
            y = y * self.key_mult
        g12 = self.growth12(y)
        disc_real = st["disc_m"] * 12 / st["Pl"] / st["Y"]
        rents = st["rents"]["leakage"] / st["Y"] * Ybar
        G_pc = (x * Pr.PUBLIC_W[None]).sum(1) * (1 - st["p"]["c_leak"] * K) * Ybar
        spread = fin["spread"] + self.spread_add
        self.update_bands(fin, spread)
        return dict(pop=kv["pop"].mean(0), y=y, g12=g12, tau=1 - yd / np.maximum(kv["gross"], 1e-9),
                    tr=kv["pens"] * scale, wealth=kv["wealth"] * scale, infl_loss=infl_loss * scale,
                    growth=st["Y"] / st["Y12"][0] - 1, infl=st["pi"], unemp=st["u"] + self.u_add, rents=rents, G_pc=G_pc,
                    Ybar=Ybar, defense=x[:, Pr.IX["defense"]] * Ybar, disc=disc_real, debt=st.get("d", st["D_d"]),
                    spread=spread, bands={k: v.copy() for k, v in self.band_on.items()})

    def update_bands(self, fin, spread):
        """WS-03 §3.8 bands WS-04 reads (enter/exit with hysteresis), plus the scenario's forced flags."""
        b, st = self.band_on, self.st
        fl = fin["flows"]
        hit = (fl["arrears"] > 0) | (fl["bailout"] > 0)
        self.fc_quiet = np.where(hit, 0, self.fc_quiet + 1)
        b["fiscal_crisis"] = hit | (b["fiscal_crisis"] & (self.fc_quiet < 6))
        b["debt_critical"] = (spread > 0.05) | (b["debt_critical"] & (spread >= 0.04))
        b["hyperinflation"] = (st["pi"] >= 6.0) | (b["hyperinflation"] & (st["pi"] >= 6.0))
        b["shortages"] = (st["overhang"] > 0.10) | (b["shortages"] & (st["overhang"] >= 0.07))
        if self.force_bands is not None:
            b["fiscal_crisis"] = b["fiscal_crisis"] | self.force_bands
            b["debt_critical"] = b["debt_critical"] | self.force_bands

    def growth12(self, y):
        if self.y_hist is None:
            self.y_hist = np.repeat(y[:, :, None], 12, axis=2)
        g12 = y / self.y_hist[:, :, 0] - 1
        self.y_hist = np.concatenate([self.y_hist[:, :, 1:], y[:, :, None]], axis=2)
        return g12

    def project(self, x_old, x_new):
        """Linear incidence preview: relative change of disposable income per key (top rate and transfers)."""
        kv = self.keyed
        d_top = (x_new - x_old)[:, Pr.IX["top_rate"]]
        d_tr = (x_new - x_old)[:, Pr.IX["transfers"]] / Pr.X0[Pr.IX["transfers"]]
        return (-d_top[:, None] * kv["above"] + d_tr[:, None] * kv["pens"]) / np.maximum(kv["yd"], 1e-9)


# ============================== helpers ==============================
def fill_keys(econ_key, values, pop, empty=None):
    """Econ-layout keys (bin·40 + (sector+1)·4 + role) to the governance key order (presets.py). Keys the panel
    leaves empty get the bin's population-weighted mean (or `empty`)."""
    gk = gov_index()[econ_key]
    out = np.zeros(Pr.NK)
    out[gk] = values
    if empty is not None:
        return np.where(np.isin(np.arange(Pr.NK), gk), out, empty)
    bins = econ_key // 40
    bin_mean = np.bincount(bins, pop * values, Pr.NB) / np.maximum(np.bincount(bins, pop, Pr.NB), 1e-300)
    have = np.zeros(Pr.NK, bool); have[gk] = True
    return np.where(have, out, bin_mean[Pr.KB])


def gov_index():
    """Lookup econ key id (0..799) -> governance key index (0..239)."""
    global GOV_KEY
    if GOV_KEY is None:
        GOV_KEY = np.full(Pr.NB * 40, -1)
        sec = np.where(Pr.KR >= 2, -1, Pr.KS)
        GOV_KEY[(Pr.KB * 10 + sec + 1) * 4 + Pr.KR] = np.arange(Pr.NK)
    return GOV_KEY
