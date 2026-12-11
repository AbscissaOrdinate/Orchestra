"""PT-0.1 H-16: `why` for every headline figure. Each breakdown is `breakdown(sess, var)` -> dict(title, unit, headline, terms, notes)
with sum(terms) == headline (SYS-004; tests check every one). Terms use the economy's and governance model's own quantities;
where the model does not keep a quantity the term is a labelled residual, never a hidden one.
Figures are the model's truth (no official-statistics layer, WS-03 §3.11, is modelled in the harness)."""
import numpy as np

import fiscal as F
import presets as Pr

VARS = ["growth", "inflation", "unemployment", "revenue", "spending", "deficit", "debt", "spread", "support", "legitimacy", "unrest", "coup", "deterrence"]
ALIAS = dict(gdp="growth", g="growth", infl="inflation", pi="inflation", u="unemployment", unemp="unemployment", rev="revenue", taxes="revenue",
             spend="spending", budget="deficit", flows="deficit", d="debt", yield_="spread", **{"yield": "spread"}, sigma="support",
             approval="support", legit="legitimacy", L="legitimacy", r="unrest", coups="coup", odds="deterrence", forces="deterrence",
             v="deterrence", q="deterrence", threat="deterrence", i="deterrence")
pp = lambda x: f"{100 * x:+.3f} pp"


def breakdown(sess, var):
    """The terms behind `var`, or None when the variable is not a headline figure (a tech id is handled by the caller)."""
    var = ALIAS.get(var, var)
    fn = globals().get("b_" + var)
    return fn(sess) if var in VARS and fn else None


def render(b):
    """Text for a breakdown: one row per term, then the headline the terms sum to."""
    fmt = (lambda x: f"{100 * x:+9.3f} pp") if b["unit"] == "pct" else (lambda x: f"{x:+10.4f}")
    lines = [b["title"]] + [f"  {name:<58}{fmt(v)}" for name, v in b["terms"]]
    lines.append(f"  {'= ' + b['head_label']}")
    return "\n".join(lines + [f"  {n}" for n in b.get("notes", [])])


def check(b, tol=1e-9):
    return abs(sum(v for _, v in b["terms"]) - b["headline"]) <= tol * max(1.0, abs(b["headline"]))


# ------------------------------------------------------------------------------------------------ economy
def b_growth(sess):
    """12-month real growth = exp(ln Y_now / Y_ref) - 1: sector productivity, capital, labor, public capital, mix, demand gap."""
    st = sess.g.econ.st
    hist = sess.prod_hist
    new, old = hist[-1], hist[0]
    p = st["p"]
    s0 = dict(K=old["K"], K0=old["K0"], E=old["E"], E0=old["E0"], Z=old["Z"], G=old["G"], Y=old["Ystar"])
    s1 = dict(K=new["K"], K0=new["K0"], E=new["E"], E0=new["E0"], Z=new["Z"], G=new["G"], Y=new["Ystar"])
    _, t = F.M.ces_breakdown(s0, s1, new["theta"], new["sigma"], 1.0)        # G already holds (Kpub/Kpub0)^phi: phi = 1
    w = 0.5 * (old["Ystar"] / old["Ystar"].sum(1, keepdims=True) + new["Ystar"] / new["Ystar"].sum(1, keepdims=True))
    agg = {k: float((w * np.broadcast_to(v, w.shape)).sum()) for k, v in t.items()}
    pot = float(np.log(new["Ystar"].sum() / old["Ystar"].sum()))
    mix = pot - sum(agg.values())
    gap = float(np.log(new["Y"] / new["Ystar"].sum()) - np.log(old["Y"] / old["Ystar"].sum()))
    ref = float(st["Y12"][0][0])
    startup = float(np.log(old["Y"] / ref))
    total = float(np.log(new["Y"] / ref))
    growth = new["Y"] / ref - 1
    terms = [("sector productivity (shocks, R&D multipliers)", agg["tfp"]), ("capital", agg["capital"]),
             ("labor (employment, labor-augmenting technology)", agg["labor"]), ("public capital", agg["public"]),
             ("CES interaction", agg["interaction"]), ("sector mix", mix), ("demand gap (output vs potential)", gap),
             ("model's start-up window (first year only)", startup), ("compounding (log points to %)", growth - total)]
    return dict(title="Real GDP growth, last 12 months (percentage points; the terms are log points):", unit="pct", headline=growth,
                head_label=f"growth {100 * growth:.2f}%", terms=terms,
                notes=["Capital moves with investment less depreciation; labor with employment and technology; the demand gap with the budget, "
                       "real interest rate and shocks (`why unemployment` shows the gap's drivers)."])


def b_inflation(sess):
    st, pre = sess.g.econ.st, sess.pre
    pi, pi_true = float(st["pi"][0]), float(st["pi_true"][0])
    kg = float(st["truth"]["kappa"][0] * st["gap"][0]) if np.ndim(st["truth"]["kappa"]) else float(st["truth"]["kappa"] * st["gap"][0])
    c = float(st["c"][0])
    money = pi_true - pre["pie"] - kg - c
    terms = [("expected inflation (what people last month expected)", pre["pie"]), ("output gap (kappa x gap)", kg),
             ("cost push (persistent + this month's shock + scripted)", c), ("money financing and limits (residual)", money),
             ("price controls (measured minus underlying)", pi - pi_true)]
    return dict(title="Inflation this month, annualised:", unit="pct", headline=pi, head_label=f"inflation {100 * pi:.2f}%", terms=terms,
                notes=["Expectations follow past inflation and the central bank's credibility; money financing is the monetary push when the deficit is paid by printing."])


def b_unemployment(sess):
    st, pre, p = sess.g.econ.st, sess.pre, sess.g.econ.st["p"]
    u, gap = float(st["u"][0]), float(st["gap"][0])
    raw = p["u_star"] - gap / p["beta_okun"]
    terms = [("natural rate u*", p["u_star"]), ("output gap (-gap / Okun)", -gap / p["beta_okun"]), ("bounds (clip to 1%-40%)", u - raw)]
    persist = p["rho_g"] * pre["gap"]
    shock = float(st["eps_d"][0])
    return dict(title="Unemployment rate:", unit="pct", headline=u, head_label=f"unemployment {100 * u:.2f}%", terms=terms,
                notes=[f"The output gap is {100 * gap:+.2f}%: persistence {100 * persist:+.2f} pp (rho {p['rho_g']} x last month), demand shock {100 * shock:+.2f} pp, "
                       f"the rest ({100 * (gap - persist - shock):+.2f} pp) is this month's demand pressure after saturation: the fiscal impulse against last year's base, "
                       "household income, the real interest rate and the regime. Indicative split, not an exact one."])


# ------------------------------------------------------------------------------------------------ public finances
def revenue_now(sess):
    """Annual revenue by source at the enacted rates and the current GDP (shares of GDP); sums to the model's revenue_rate."""
    return F.revenue_parts(sess)


def b_revenue(sess):
    parts = revenue_now(sess)
    tot = sum(parts.values())
    return dict(title="Revenue at today's enacted rates and GDP (annual rate, % of GDP):", unit="pct", headline=tot, head_label=f"revenue {100 * tot:.2f}%",
                terms=list(parts.items()),
                notes=[f"Shadow economy takes {100 * float(sess.g.econ.st['shadow'][0]):.0f}% of the base out of every tax (raised by regulation and corruption). "
                       f"Last 12 months actual: {100 * sess.trailing('revenue'):.2f}% of GDP."])


def flow_shares(sess):
    f = sess.last_flows()
    y = f["ynom"]
    return {k: v * 12 / y for k, v in f.items() if k != "ynom"}


def spending_terms(sess):
    f = flow_shares(sess)
    lines = F.spending_lines(sess)
    tot = sum(lines.values())
    terms = [(k + (" (executed share)" if False else ""), v / tot * f["spending"]) for k, v in lines.items()]
    terms += [("pensions", f["pensions"]), ("unemployment benefits", f["benefits"]),
              ("mandatory arrears (unpaid)", f["mandatory"] - f["pensions"] - f["benefits"]), ("interest", f["interest"])]
    return terms, f


def b_spending(sess):
    terms, f = spending_terms(sess)
    tot = f["spending"] + f["mandatory"] + f["interest"]
    return dict(title="Spending including interest (annual rate of the latest month, % of GDP):", unit="pct", headline=tot, head_label=f"spending {100 * tot:.2f}%",
                terms=terms, notes=["Discretionary lines are shown at their share of what was actually executed (appropriations are fixed in money for the fiscal year, so they drift against GDP)."])


def b_deficit(sess):
    f = flow_shares(sess)
    parts = revenue_now(sess)
    rev = sum(parts.values())
    terms = [("discretionary spending (executed)", f["spending"]), ("pensions", f["pensions"]), ("unemployment benefits", f["benefits"]),
             ("mandatory arrears (unpaid)", f["mandatory"] - f["pensions"] - f["benefits"]), ("interest on the debt", f["interest"])]
    terms += [(f"minus {k}", -v) for k, v in parts.items()]
    head = f["spending"] + f["mandatory"] + f["interest"] - rev
    monthly = f["spending"] + f["mandatory"] + f["interest"] - f["revenue"]
    return dict(title="Overall deficit (annual rate of the latest month, % of GDP; positive = borrowing):", unit="pct", headline=head,
                head_label=f"deficit {100 * head:.2f}%", terms=terms,
                notes=[f"Primary deficit (before interest) {100 * (head - f['interest']):.2f}%. Last 12 months actual: {100 * sess.trailing('deficit'):.2f}%. "
                       f"Month vs formula differ by {100 * (monthly - head):+.3f} pp (this month's shadow-economy movement)."])


def safe_terms(g):
    """gov.terms() overwrites g.h and g.yf: restore them so that looking never changes the run."""
    h, yf = g.h.copy(), g.yf.copy()
    tm = g.terms()
    g.h, g.yf = h, yf
    return tm


def b_debt(sess):
    now, then = float(sess.g.econ.st["d"][0]), sess.d_hist[0]
    n = len(sess.d_hist) - 1
    used = sess.debt_terms[-n:] if n > 0 else []
    terms = {k: sum(m[k] for m in used) for k in sess.debt_terms[0]}
    resid = (now - then) - sum(terms.values())
    rows = [(f"debt/GDP {len(sess.d_hist) - 1} months ago", then)] + [(k.replace("_", " "), v) for k, v in terms.items()]
    rows.append(("other (GDP base smoothing)", resid))
    return dict(title=f"Public debt / GDP, change over the last {len(sess.d_hist) - 1} months by source (pp of GDP):", unit="pct", headline=now,
                head_label=f"debt/GDP {100 * now:.1f}%", terms=rows,
                notes=["Real growth and inflation lower the ratio; deficits, interest and any money financing raise it (ECO-054)."])


def b_spread(sess):
    st = sess.g.econ.st
    parts = {k: float(v[0]) for k, v in sess.last_finance()["yield_parts"].items()}
    raw = sum(parts.values())
    y = float(st["yld"][0])
    terms = list(parts.items()) + [("floor / cap (yield bounded to [floor, 100%])", y - raw)]
    debt_part = parts["debt_linear"] + parts["deficit"] + parts["nonlinear"]
    return dict(title="Bond yield by component (the whole yield, not only the spread):", unit="pct", headline=y, head_label=f"bond yield {100 * y:.2f}%",
                terms=[(k.replace("_", " "), v) for k, v in terms],
                notes=[f"Debt-driven part (debt, deficit and the high-debt spread): {100 * debt_part:+.2f} pp; the stress spread alone is {100 * float(sess.last_finance()['spread'][0]):.2f}%.",
                       "policy = bank rate blended with the real rate plus expected inflation; term = fixed term premium; inflation risk = volatility of recent inflation; shock = random premium."])


# ------------------------------------------------------------------------------------------------ politics
def b_support(sess):
    g = sess.g
    contrib = (g.c * g.A)[0]
    order = np.argsort(-np.abs(contrib))
    top, rest = order[:6], order[6:]
    terms = [(f"{Pr.FACTIONS[f]}{' (coalition)' if g.C[0, f] else ''}  clout {g.c[0, f]:.3f} x approval {g.A[0, f]:+.2f}", float(contrib[f])) for f in top]
    terms.append((f"other {len(rest)} factions", float(contrib[rest].sum())))
    head = float(contrib.sum())
    tm = safe_terms(g)
    k = g.P["kappa_adapt"]
    parts = dict(material=tm["mat"][0], public=tm["pub"][0] - k * g.ema_pub[0], private=tm["prv"][0] - k * g.ema_prv[0], ideology=tm["ide"][0],
                 defense_line=tm["lin"][0], war=tm["war"][0], grievance=g.grv[0], baseline=g.b[0])
    note = ["Approval A = tanh(U / u_s); U is the sum of the parts below. Net support = sum of clout x approval.",
            "faction            " + "  ".join(f"{n[:9]:>9}" for n in parts) + "        U"]
    for f in top:
        vals = [float(v[f]) for v in parts.values()]
        note.append(f"{Pr.FACTIONS[f]:<18} " + "  ".join(f"{v:+9.3f}" for v in vals) + f"  {sum(vals):+8.3f}")
    return dict(title="Net support Σ = sum over factions of clout x approval:", unit="plain", headline=head, head_label=f"Σ {head:+.4f}", terms=terms, notes=note)


def b_legitimacy(sess):
    g = sess.g
    if not hasattr(g, "D"):
        return dict(title="Legitimacy: computed once the first month has run.", unit="plain", headline=float(g.L[0]), head_label="L", terms=[("L", float(g.L[0]))])
    D, w = g.D[0], g.T["legit"][g.pid[0]]
    names = ["elections", "performance (growth, inflation, unemployment vs the 5-year trend)", "tradition (age and clergy)", "ideology fit (clout-weighted distance from the ethics)"]
    terms = [(f"{n}: weight {wi:.2f} x {d:.3f}", float(wi * d)) for n, wi, d in zip(names, w, D)]
    terms += [("media exposure (outrage)", float(g.L_exposure[0])), ("unity program", float(g.P["unity_L"] * g.unity[0]))]
    star = sum(v for _, v in terms)
    Lstar = float(np.clip(star, 0, 1))
    terms.append(("bounds (clip L* to [0, 1])", Lstar - star))
    L = float(g.L[0])
    terms.append((f"still to close: L moves 1/{g.P['tau_L']:.0f} of the way to L* each month", L - Lstar))
    return dict(title="Legitimacy L = target L* (sum of sources) less the part not yet reached:", unit="plain", headline=L, head_label=f"L {L:.4f}", terms=terms)


def b_unrest(sess):
    g = sess.g
    P = g.P
    A = g.A
    ilaw, intsec = g.x[0, Pr.IX["intsec_law"]], g.x[0, Pr.IX["int_security"]]
    psi = min(P["psi_cap"], 0.2 * ilaw + 0.1 * intsec / 0.01) * g.sbar_eff[0, Pr.SEC]
    fac = (g.h * Pr.MOBIL * np.maximum(0, -A))[0]
    scale = (1 - psi) * (1 - 0.5 * g.L[0]) * g.M[0]
    contrib = scale * fac
    order = np.argsort(-contrib)
    top, rest = order[:5], order[5:]
    terms = [(f"grievance of {Pr.FACTIONS[f]} (approval {A[0, f]:+.2f})", float(contrib[f])) for f in top]
    terms.append((f"grievance of the other {len(rest)} factions", float(contrib[rest].sum())))
    raw = float(contrib.sum())
    Rstar = min(max(raw, 0.0), 1.0) * (1 - P["unity_R"] * g.unity[0] * (0.3 + 0.7 * (g.C * g.q[:, :, Pr.MED]).sum(1)[0]))
    terms.append(("bounds and unity program", Rstar - raw))
    R = float(g.R[0])
    terms.append((f"still to close: R moves 1/{P['tau_R']:.0f} of the way to R* each month", R - Rstar))
    return dict(title="Unrest R = target R* (factions' grievances x damping) less the part not yet reached:", unit="plain", headline=R, head_label=f"R {R:.4f}", terms=terms,
                notes=[f"Damping: repression psi {psi:.2f} (internal-security spending and law), legitimacy factor {1 - 0.5 * float(g.L[0]):.2f}, mobilisation M {float(g.M[0]):.2f}."])


def b_coup(sess):
    g = sess.g
    pm = g.p_coup[0]
    ann = 1 - (1 - pm) ** 12
    head = float(1 - np.prod((1 - pm) ** 12))
    coercive = [f for f in range(Pr.NF) if pm[f] > 0]
    terms = [(f"{Pr.FACTIONS[f]}: annual coup odds", float(ann[f])) for f in coercive]
    terms.append(("overlap of the factions' odds", head - float(ann.sum())))
    P = g.P
    notes = []
    if coercive:
        f = max(coercive, key=lambda i: pm[i])
        lam, chi = g.Lam[0, f], g.chi[0]
        rows = [("c0 (baseline)", P["c0"]), (f"cL x (-approval {lam:+.2f})", P["cL"] * -lam), (f"cK x corruption {g.kappa[0, f]:.2f}", P["cK"] * g.kappa[0, f]),
                (f"cR x unrest {g.R[0]:.3f}", P["cR"] * g.R[0]), (f"cLg x (1 - L {g.L[0]:.2f})", P["cLg"] * (1 - g.L[0])), (f"cH x history {g.H[0]:.2f}", P["cH"] * g.H[0]),
                (f"-cX x civilian control {chi:.2f}", -P["cX"] * chi)]
        rest = float(g.lc[0, f]) - sum(v for _, v in rows)
        rows.append(("crisis, window, corporate and other shifts", rest))
        notes = [f"Logit of {Pr.FACTIONS[f]} (monthly odds {100 * float(pm[f]):.3f}%): " + "; ".join(f"{n} {v:+.2f}" for n, v in rows) + f" = {float(g.lc[0, f]):+.2f}"]
    return dict(title="Coup odds over the next 12 months, by coercive faction:", unit="pct", headline=head, head_label=f"coup odds {100 * head:.2f}%/yr", terms=terms, notes=notes)


def b_deterrence(sess):
    f = sess.forces
    k = f.P["k_match"]
    lnI_T = np.log(max(f.threat(sess.year), 1e-12))
    terms = [("k x ln V (procurement stock)", k * np.log(max(f.V, 1e-12))), ("k x ln r (O&S readiness)", k * np.log(max(f.r, 1e-12))),
             ("k x ln q (quality)", k * np.log(max(f.q, 1e-12))), ("-k x ln I_T (the threat)", -k * lnI_T)]
    head = float(np.log(f.odds(sess.year) / (1 - f.odds(sess.year))))
    return dict(title="Deterrence, as log-odds (odds = 1 / (1 + (I_T / I)^k), I = V x r x q):", unit="plain", headline=head,
                head_label=f"log-odds {head:+.3f} = odds {100 * f.odds(sess.year):.1f}%", terms=terms)
