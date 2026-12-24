"""PT-0.1 fiscal layer (H-01 to H-09): money units, revenue and spending accounts, the tax schedule, incidence,
static previews, and the wrappers that make annual budgets and the full tax schedule reach the economy.

Everything here wraps the economy; `prototypes/economy` and `prototypes/governance/econ_m2a.py` are not edited
(a seam is only used where listed under README "Harness gaps"). Formulas are the economy's own: `model.revenue_rate`,
`distribution.evaluate`, `panel.bracket_tax`.

Units. Model shares of GDP -> money: `GDP_1955_BN` x GDP index (real, 1955 prices) and x the price level for current prices.
Household values live in panel units where the mean labor income of an adult is 1.
"""
import numpy as np

import econ_m2a as E
import presets as Pr

M, D, PN = E.M, E.D, E.PN
CAPTURE = {}                       # the last CES call of the model (sector Z, K, E, G and output), for `why growth`
INCOME_GROUPS = [("bottom 20%", 0, 4), ("20-40%", 4, 8), ("40-60%", 8, 12), ("60-80%", 12, 16), ("top 20%", 16, 20), ("top 5%", 19, 20)]
WEALTH_GROUPS = ["bottom 50%", "middle 40% (M40)", "top 10-1% (U9)", "top 1-0.1%", "top 0.1%"]   # the five wealth groups (ECO-140)
TAX_BASE = dict(corp="profits (capital income)", vat="consumption", payroll="wages", lab="wages and pensions above the brackets")

if not getattr(M.ces, "_pt", False):
    _ces = M.ces

    def _ces_capture(y0, Z, K, K0, E_, E0, theta, sigma, G=1.0):
        out = _ces(y0, Z, K, K0, E_, E0, theta, sigma, G)
        CAPTURE.update(Z=np.array(Z, float), K=np.array(K, float), E=np.array(E_, float), K0=np.array(K0, float), E0=np.array(E0, float),
                       G=np.array(G, float), Ystar=np.array(out, float), theta=np.array(theta, float), sigma=float(sigma))
        return out
    _ces_capture._pt = True
    M.ces = _ces_capture


# =====================================================================================================================
# Money (H-01)
# =====================================================================================================================
def ledger(sess):
    """Scale numbers for money: GDP in $bn (1955 prices and current) and the price level."""
    st, e = sess.g.econ.st, sess.g.e
    ybar, pl = float(e["Ybar"][0]), float(st["Pl"][0])
    bn = sess.P["gdp_1955_bn"] * ybar
    return dict(ybar=ybar, pl=pl, gdp_bn=bn, gdp_cur_bn=bn * pl, adults_m=float(st["pop"][0, :, 20:].sum()), pop_m=float(st["pop"][0].sum()))


def usd(share, L, cur=False):
    """Money per year ($bn) of a share of annual GDP."""
    return share * (L["gdp_cur_bn"] if cur else L["gdp_bn"])


def money(share, L, both=False, signed=False):
    v, c = usd(share, L), usd(share, L, True)
    f = "{:+,.1f}" if signed else "{:,.1f}"
    s = "$" + f.format(v) + "bn"
    return s + f" (${f.format(c)}bn now)" if both else s


def pct(x, signed=False):
    return f"{100 * x:+.1f}%" if signed else f"{100 * x:.1f}%"


def rate(st, k):
    """A statutory tax rate of the economy as a float (its `tax` dict holds floats after the first budget, arrays in some paths)."""
    return float(np.atleast_1d(st["tax"][k])[0])


def unit_usd(L, st):
    """$ per year of one panel unit (the mean labor income of an adult, 1955 prices) [D]: labor share of GDP over adults."""
    return st["p"]["lab_share"] * L["gdp_bn"] * 1e9 / (L["adults_m"] * 1e6)


# =====================================================================================================================
# The household panel at the enacted schedule, and what a tax change does to it (H-08, H-10)
# =====================================================================================================================
def household(econ):
    """Run 0's panel with taxes at the enacted schedule: gross y, disposable yd, labor lab, capital cap, role, group, bin, wt."""
    st = econ.st
    hh = D.build(st, 0)
    D.evaluate(st, hh, st["dist"]["schedule"])
    return hh


def earnings(hh):
    return hh["lab"] * (hh["role"] != 2)


def bracket_rates(hh, sched):
    """Labor-tax rate contributed by each bracket (they sum to the schedule's effective rate on this panel)."""
    t, r = np.asarray(sched["thresholds"], float), np.asarray(sched["rates"], float)
    upper = np.append(t[1:], np.inf)
    le = earnings(hh)
    band = np.clip(le[:, None] - t[None, :], 0, upper - t)
    return (hh["wt"][:, None] * band * r).sum(0) / (hh["wt"] @ le), band


def tax_delta(sess, tax, sched, hh=None):
    """Static change in each household's taxes if `tax` (corp, vat, payroll) and `sched` replaced the enacted ones.
    Returns {component: per-household change (panel units)}; VAT is scaled to the model's VAT base (cons_share of GDP)."""
    st = sess.g.econ.st
    p = st["p"]
    hh = household(sess.g.econ) if hh is None else hh
    wt, le = hh["wt"], earnings(hh)
    old_s = st["dist"]["schedule"]
    t_new, r_new = np.asarray(sched["thresholds"], float), np.asarray(sched["rates"], float)
    d_lab = PN.bracket_tax(le, t_new, r_new)[0] - PN.bracket_tax(le, old_s["thresholds"], old_s["rates"])[0]
    pgdp = (wt @ le) / p["lab_share"]                         # GDP per adult in panel units
    cons = D.MPC_BIN[hh["bin"]] * hh["yd"]
    cons = cons * (p["cons_share"] * pgdp / (wt @ cons))
    d = dict(income=d_lab, corp=(tax["corp"] - rate(st, "corp")) * hh["cap"],
             vat=(tax["vat"] - rate(st, "vat")) * cons, payroll=(tax["payroll"] - rate(st, "payroll")) * le)
    return d


def group_rows(hh, per_hh, L, st, base=None):
    """Weighted mean of a per-household panel value by income group: ($ per adult per year, % of the group's gross income)."""
    wt, u = hh["wt"], unit_usd(L, st)
    rows = []
    for name, lo, hi in INCOME_GROUPS:
        m = (hh["bin"] >= lo) & (hh["bin"] < hi)
        v = (wt[m] @ per_hh[m]) / wt[m].sum()
        y = (wt[m] @ (hh["y"] if base is None else base)[m]) / wt[m].sum()
        rows.append((name, v * u, v / y if y else 0.0))
    return rows


def wealth_group_rows(hh, per_hh, L, st):
    wt, u = hh["wt"], unit_usd(L, st)
    out = []
    for g, name in enumerate(WEALTH_GROUPS):
        m = hh["group"] == g
        v = (wt[m] @ per_hh[m]) / wt[m].sum()
        y = (wt[m] @ hh["y"][m]) / wt[m].sum()
        out.append((name, v * u, v / y if y else 0.0))
    return out


# =====================================================================================================================
# Revenue and spending accounts (H-04)
# =====================================================================================================================
def revenue_parts(sess, tax=None, sched=None):
    """Annual revenue by source, as shares of GDP, from the economy's own formula (`model.revenue_rate`).
    Sources: income tax by bracket, payroll, corporate, VAT, SOE profits. With `tax`/`sched` it is the static estimate under them."""
    econ = sess.g.econ
    st, p = econ.st, econ.st["p"]
    hh = household(econ)
    cur, _ = bracket_rates(hh, st["dist"]["schedule"])
    sched = st["dist"]["schedule"] if sched is None else sched
    new, _ = bracket_rates(hh, sched)
    lab_eff = float(st["tax_lab_eff"][0]) + new.sum() - cur.sum()          # the model's effective rate, moved by the panel's change
    split = new / new.sum() * lab_eff if new.sum() > 0 else np.zeros_like(new)
    tx = {k: rate(st, k) for k in ("payroll", "corp", "vat")}
    tx.update(tax or {})
    k = float((1 - st["shadow"][0]) * np.atleast_1d(st["rev_cal"])[0])
    priv = 1 - p.get("state_own", 0.0)
    parts = {f"income tax, bracket {b + 1}": p["lab_share"] * float(split[b]) * k for b in range(len(split))}
    parts["payroll tax"] = tx["payroll"] * p["lab_share"] * k
    parts["corporate tax"] = tx["corp"] * (1 - p["lab_share"]) * priv * k
    parts["VAT"] = tx["vat"] * p["cons_share"] * k
    parts["SOE profits"] = float(M.soe_take(st, {})) * k
    return parts


def mandatory_share(sess):
    """Pensions + benefits as a share of GDP at the latest month (annualised)."""
    f = sess.last_flows()
    return (f["pensions"] + f["benefits"]) * 12 / f["ynom"] if f else 0.0


def spending_lines(sess, x=None):
    """Enacted annual spending by line, shares of GDP. Discretionary lines are the lever values; `other` is the part of the
    economy's discretionary base that no lever controls (disc0 minus the 1955 reference lines); transfers are the actual
    pensions + benefits (the line is an index: cover = line / 1955 reference)."""
    g = sess.g
    x = g.x[0] if x is None else x
    out = {k: float(x[Pr.IX[k]]) for k in Pr.BUDGET if k != "transfers"}
    out["other discretionary (no lever)"] = float(g.econ.disc0 - sum(sess.defaults[Pr.IX[k]] for k in Pr.BUDGET if k != "transfers"))
    return out


# =====================================================================================================================
# Pending changes: what takes effect at the next fiscal-year rollover (H-05, H-06)
# =====================================================================================================================
def months_to_budget(sess):
    """Gov months until the step in which the economy's own fiscal year rolls over (gap 3: its clock runs one month ahead)."""
    return (-int(sess.g.econ.st["t"])) % 12


def budget_date(sess):
    return sess.y0 + (sess.g.t + months_to_budget(sess)) / 12


MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def date_label(year):
    """A model year (1955.917) as a month and year ('Dec 1955')."""
    total = int(round(year * 12))
    return f"{MONTHS[total % 12]} {total // 12}"


def budget_label(sess):
    """The next budget as 'Dec 1955 (FY 1956)': it enacts at that month's rollover and runs for the next 12 months."""
    d = budget_date(sess)
    return f"{date_label(d)} (FY {int(d + 1 / 12 + 1e-9)})"


def pending_x(sess):
    """The instrument row if every pending budget line, tax and the supplemental-free base were enacted."""
    x = sess.enacted.copy()
    for k, v in sess.pending.items():
        x[Pr.IX[k]] = v
    top, vat = sess.tax_instruments(sess.pending_tax(), sess.pending_schedule())
    x[Pr.IX["top_rate"]], x[Pr.IX["vat"]] = top, vat
    return x


def estimate(sess):
    """Static estimate over a full fiscal year at current GDP, pending vs enacted: no behavioural response, no interest on the
    extra debt (labelled so in every display). Returns shares of GDP: revenue by source, spending by line, deficit."""
    L = ledger(sess)
    old_rev = revenue_parts(sess)
    tax_p, sched_p = sess.pending_tax(), sess.pending_schedule()
    new_rev = revenue_parts(sess, tax_p, sched_p)
    d_rev = {k: new_rev[k] - old_rev[k] for k in old_rev}
    d_sp = {}
    for k, v in sess.pending.items():
        if k == "strategic":                                               # a share of defense, political only: no spending effect
            continue
        if k == "transfers":
            ratio = v / max(float(sess.enacted[Pr.IX[k]]), 1e-9)
            d_sp[k] = (ratio - 1) * mandatory_share(sess)
        else:
            d_sp[k] = v - float(sess.enacted[Pr.IX[k]])
    rev, sp = sum(d_rev.values()), sum(d_sp.values())
    return dict(L=L, d_rev=d_rev, d_sp=d_sp, revenue=rev, spending=sp, deficit=sp - rev)


def line_deficit_effects(sess):
    """Per spending line and tax: pending change in the deficit, share of GDP (None when nothing is pending)."""
    est = estimate(sess)
    out = {k: v for k, v in est["d_sp"].items() if abs(v) > 1e-12}
    for src, v in est["d_rev"].items():
        if abs(v) > 1e-12:
            out["tax:" + src] = -v
    return out, est


# =====================================================================================================================
# Wiring: annual budgets, full tax schedule, VAT and payroll incidence (H-06, H-07, H-09)
# =====================================================================================================================
def install(sess):
    """Wrap the economy of `sess` so that (1) the fiscal year, discretionary share and tax schedule come from the enacted budget,
    (2) corp / payroll / VAT rates and the full bracket schedule take effect at the rollover, (3) VAT and payroll change household
    incomes, (4) regulation moves the shadow economy, (5) `project` previews every tax change. The enacted state lives in `sess`."""
    econ, P = sess.g.econ, sess.P
    disc = [Pr.IX[k] for k in Pr.BUDGET if k != "transfers"]
    ctrl0, step0, refresh0, project0 = econ.ctrl, econ.step, econ.refresh, econ.project
    st = econ.st
    start_tax = sess.start_tax
    reg0 = float(st["p"].get("regulation", 0.3))

    def ctrl(t, x, K, gov_out):
        xm = x.copy()
        xm[:, disc] = x[:, disc] - sess.defaults[disc] + Pr.X0[disc]
        c = ctrl0(int(st["t"]), xm, K, gov_out)
        if "disc_share" in c and sess.plan is not None and sess.plan.get("schedule") is not None:
            c["schedule"] = sess.plan["schedule"]
        if P["wire_fiscal"]:
            ix = Pr.IX["regulation"]
            c["regulation"] = float(np.clip(reg0 + (x[0, ix] - sess.defaults[ix]), 0.0, 1.0))   # H-09: regulation -> shadow economy
        return c

    def step(t, x, K, gov_out):
        if sess.plan is not None and sess.plan.get("tax") is not None and int(st["t"]) % 12 == 0 and st["t"] > 0:
            st["tax"] = {**st["tax"], **{k: float(v) for k, v in sess.plan["tax"].items()}}
        xs = x.copy()
        xs[:, Pr.IX["top_rate"]] = sess.defaults[Pr.IX["top_rate"]]       # the schedule carries the top rate; do not count it twice
        return step0(t, xs, K, gov_out)

    def refresh():
        refresh0()
        d_vat, d_pay = rate(st, "vat") - start_tax["vat"], rate(st, "payroll") - start_tax["payroll"]
        if abs(d_vat) < 1e-12 and abs(d_pay) < 1e-12:
            return
        hh = household(econ)
        le, wt, p = earnings(hh), hh["wt"], st["p"]
        cons = D.MPC_BIN[hh["bin"]] * hh["yd"]
        cons = cons * (p["cons_share"] * ((wt @ le) / p["lab_share"]) / (wt @ cons))
        burden = d_vat * cons + d_pay * le
        with np.errstate(invalid="ignore", divide="ignore"):
            key, pop, x = PN.keys(hh, burden)
        econ.keyed["yd"][0] = econ.keyed["yd"][0] - E.fill_keys(key, np.nan_to_num(x), pop)

    def project(x_old, x_new):
        """Linear incidence preview (WS-03 `project`): transfers from the instruments, and when `sess.preview_pending` is set every
        pending tax change (corp, payroll, VAT, the whole schedule) from the household panel."""
        xo, xn = x_old.copy(), x_new.copy()
        xo[:, Pr.IX["top_rate"]] = xn[:, Pr.IX["top_rate"]]               # taxes come from the schedule below, not the instrument
        rel = project0(xo, xn)
        if sess.preview_pending:
            hh = household(econ)
            d = tax_delta(sess, sess.pending_tax(), sess.pending_schedule(), hh)
            tot = d["income"] + d["corp"] + d["vat"] + d["payroll"]
            with np.errstate(invalid="ignore", divide="ignore"):
                key, pop, x = PN.keys(hh, tot)
            dtax = E.fill_keys(key, np.nan_to_num(x), pop)
            rel = rel - dtax[None] / np.maximum(econ.keyed["yd"], 1e-9)
        return rel

    econ.ctrl, econ.step, econ.refresh, econ.project = ctrl, step, refresh, project
