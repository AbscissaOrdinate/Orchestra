"""M2(c) scenarios S1–S9 (PLAN.md §4). Each returns a dict of summary arrays."""
import numpy as np
import gov as G
import presets as Pr
import stubs as St

BANDS = {  # spec v0.5 §7.2 [D]: coup attempts / yr, revolutions / yr, median start-regime spell (years, Kaplan–Meier)
    "democracy": ((0, 0.003), (0, 0.001), (100, np.inf)),
    "party": ((0.005, 0.03), (0.001, 0.005), (35, 230)),
    "elite": ((0.01, 0.05), (0.002, 0.01), (25, 120)),
    "junta": ((0.04, 0.12), (0.003, 0.015), (5, 15)),
}
BAND_OF = dict(parliamentary_republic="democracy", presidential_republic="democracy",
               constitutional_monarchy="democracy", single_party="party", hegemonic_party="party",
               absolute_monarchy="elite", oligarchic_republic="elite", theocracy="elite", personalist="elite",
               military_junta="junta", semi_presidential="democracy")


def exposure_stats(rec, names=Pr.HIGH_FI):
    """Per preset: years spent in it, coup attempts, successes, revolutions, irregular exits, rates."""
    pid, out = rec["pid"], {}
    for nm in names:
        i = Pr.PIDX[nm]
        inp = (pid == i) & ~rec.get("in_cons", np.zeros_like(pid, bool))   # v0.5: transition/consolidation months reported apart
        yrs = inp.sum() / 12
        att, ok = (rec["coup_att"] & inp).sum(), (rec["coup_ok"] & inp).sum()
        rev, rok = (rec["rev_att"] & inp).sum(), (rec["rev_ok"] & inp).sum()
        ext = (rec["ext_ok"] & inp).sum() if "ext_ok" in rec else 0
        exits = ok + rok + ext
        out[nm] = dict(years=yrs, coup_rate=att / max(yrs, 1e-9), coup_ok=ok, coup_att=att,
                       success=ok / max(att, 1), rev_rate=rev / max(yrs, 1e-9), rev_ok=rok,
                       duration=yrs / max(exits, 1e-9) if exits else np.inf, exits=exits, ext_ok=ext,
                       elections=(rec["elec"] & inp).sum(), lost=(rec["elec_lost"] & inp).sum())
    return out


def s1_baseline(n=200, seed=1, P=None, T=St.T_TOTAL, names=Pr.HIGH_FI):
    ids = [Pr.PIDX[nm] for nm in names for _ in range(n)]
    g = G.Gov(ids, seed=seed, P=P).run(T)
    st = exposure_stats(g.rec, names)
    r = g.rec
    bounded = dict(finite=all(np.isfinite(v).all() for v in r.values() if v.dtype.kind == "f"),
                   R_high=(r["R"] > 0.9).mean(), K_pinned=(r["K"] > 0.99).mean(),
                   pin_runs=(g.pin_max > 120).any(1).mean(), ideal_absmax=float(g.ideal_absmax.max()),
                   M_mean=float(r["M"].mean()), negmaj=float(r["negmaj"].mean()),
                   no_confidence=float(r["n:gov.no_confidence"].sum() / (r["pid"].size / 12)))
    notes = {k[2:]: float(v.sum() / (v.size / 12)) for k, v in r.items() if k.startswith("n:")}   # per polity-year
    # start-preset view: share of runs still in their start preset at the end
    start = np.repeat(np.arange(len(names)), n)
    stay = {nm: (r["pid"][start == i, -1] == Pr.PIDX[nm]).mean() for i, nm in enumerate(names)}
    ic = r["in_cons"]
    cons = dict(years=ic.sum() / 12, coup_rate=(r["coup_att"] & ic).sum() / max(ic.sum() / 12, 1e-9),
                restored=r["restored"].sum(), ext=r["ext_ok"].sum())
    for i, nm in enumerate(names):
        st[nm]["median"] = km_median(r["pid"][start == i], Pr.PIDX[nm])
        sub = {k: v[start == i] for k, v in r.items() if v.ndim == 2}
        st[nm]["start"] = exposure_stats(sub, [nm])[nm]          # exposure only in runs that started in this preset
    v08 = {nm: dict(Q_C=float(r["Q_C"][start == i].mean()), M=float(r["M"][start == i].mean()),
                    N_eff=float(r["N_eff"][start == i].mean()), negmaj=float(r["negmaj"][start == i].mean()),
                    no_conf=float(r["n:gov.no_confidence"][start == i].sum() / (n * T / 12)))
           for i, nm in enumerate(names)}
    return dict(stats=st, bounded=bounded, stay=stay, cons=cons, n=n, seed=seed, notes=notes, v08=v08)


def km_median(pid, p0):
    """Median spell of the start regime in years (no censoring before T except at the horizon); inf if > half survive."""
    out = pid != p0
    first = np.where(out.any(1), out.argmax(1), np.inf) / 12
    t = np.sort(first)
    k = len(t) // 2
    return float(t[k]) if np.isfinite(t[k]) else np.inf


def check_bands(stats):
    """Pass/fail per preset against §7.2."""
    rows = {}
    for nm, s in stats.items():
        (c_lo, c_hi), (r_lo, r_hi), (d_lo, d_hi) = BANDS[BAND_OF[nm]]
        if BAND_OF[nm] == "democracy" and "start" in s:     # v0.5 (G-29): consolidated democracies = runs that start in them
            s = s | {k: s["start"][k] for k in ("coup_rate", "rev_rate")}
        rows[nm] = dict(coup=c_lo <= s["coup_rate"] <= c_hi, rev=r_lo <= s["rev_rate"] <= r_hi,
                        dur=d_lo <= s.get("median", s["duration"]) <= d_hi, success=0.35 <= s["success"] <= 0.65 or s["coup_att"] < 10)
    return rows


def s8_random(n=1000, seed=8, T=120, P=None):
    """GOV-003: random valid institution sets."""
    rng = np.random.default_rng(seed)
    base = Pr.PRESETS
    rand = []
    for k in range(n):
        p = dict(base[rng.integers(len(Pr.HIGH_FI))])
        W = rng.dirichlet(np.ones(Pr.NI)); p["W"] = W
        p["rho"] = rng.uniform(0.01, 1.0); p["theta"] = rng.uniform(0.3, 0.8)
        p["legit"] = rng.dirichlet(np.ones(4))
        p["franchise"] = [("universal",), ("bins", int(rng.integers(10, 20))), ("public",), ("officers",)][rng.integers(4)]
        kind = rng.integers(3)
        p["succ"] = [("elected", int(rng.integers(24, 85)), float(rng.uniform(0, 1))), ("hereditary",),
                     ("appointed", float(rng.uniform(48, 300)), float(rng.uniform(1, 6)))][kind]
        p["veto"] = rng.integers(0, 8, Pr.NI) * (rng.uniform(size=Pr.NI) < 0.3)
        p["lam"] = rng.uniform(0, 1, Pr.NI)
        p["x"] = Pr.X0 + (rng.uniform(-1, 1, Pr.NX) * Pr.XSCALE)
        p["x"] = np.clip(p["x"], 0, None); p["x"][[Pr.IX[k] for k in ("press", "assembly", "intsec_law", "civmil",
                                                                      "religion", "conscription", "nuclear_law", "women")]] = rng.integers(0, 3, 8)
        p["name"] = f"random_{k}"
        rand.append(p)
    presets = Pr.PRESETS + rand
    ids = np.arange(len(Pr.PRESETS), len(presets))
    g = G.Gov(ids, seed=seed, P=P, presets=presets).run(T)
    finite = np.ones(n, bool)
    for v in g.rec.values():
        if v.dtype.kind == "f":
            finite &= np.isfinite(v).all(axis=tuple(range(1, v.ndim)))
    csum = np.abs(g.c.sum(1) - 1).max()
    qsum = np.abs(np.where(g.q.sum(1) > 0, g.q.sum(1) - 1, 0)).max()
    return dict(finite=finite, clout_err=csum, q_err=qsum, R_high=(g.rec["R"] > 0.9).mean(1), n=n)


# ---------- S2 fiscal squeeze
ARMS = {
    "a_cut_spending": {"transfers": -0.005, "health": -0.0015, "education": -0.0015},
    "b_progressive_tax": {"top_rate": +0.015},
    "c_cut_rents": {"spoils": -0.05},
}


def s2_squeeze(n=200, seed=2, P=None, arm="a_cut_spending", regimes=("oligarchic_republic", "parliamentary_republic"),
               t_shock=120, years=5, squeeze=True, econ=None):
    """Debt shock at 1965: growth −1 pp for 5 years; a 5-step annual consolidation through EnactBudget.
    A blocked budget triggers a market panic (−2 pp growth for 12 months) [D stub]."""
    ids = [Pr.PIDX[nm] for nm in regimes for _ in range(n)]
    log = dict(blocked=np.zeros(len(ids)), panic=np.zeros(len(ids)))

    def policy(t, g):
        if not squeeze:
            return
        in_win = (t >= t_shock) & (t < t_shock + 12 * years)
        g.econ.extra_g = np.where(in_win, -0.01, 0.0) + np.where(getattr(g, "panic_until", np.zeros(g.n)) > t, -0.02, 0.0)
        if in_win and (t - t_shock) % 12 == 0:
            x_new = g.x.copy()
            for k, dv in ARMS[arm].items():
                x_new[:, Pr.IX[k]] = np.maximum(x_new[:, Pr.IX[k]] + dv, 0)
            ok, _ = gate_budget(g, x_new)
            g.x[ok] = x_new[ok]
            log["blocked"] += ~ok
            pu = getattr(g, "panic_until", np.zeros(g.n)); g.panic_until = np.where(~ok, t + 12, pu)
            log["panic"] += ~ok

    g = G.Gov(ids, seed=seed, P=P, policy=policy, econ=econ).run(t_shock + 12 * years + 12)
    r = g.rec
    w = slice(t_shock, t_shock + 12 * years)
    out = {}
    for i, nm in enumerate(regimes):
        sl = slice(i * n, (i + 1) * n)
        coal = r["elec_lost"][sl, w].any(1) | r["coup_ok"][sl, w].any(1) | r["rev_ok"][sl, w].any(1)
        out[nm] = dict(turnover=coal.mean(), turnover_se=se(coal),
                       irregular=(r["coup_ok"][sl, w].any(1) | r["rev_ok"][sl, w].any(1)).mean(),
                       irregular_se=se(r["coup_ok"][sl, w].any(1) | r["rev_ok"][sl, w].any(1)),
                       coup_att=r["coup_att"][sl, w].any(1).mean(), rev=r["rev_att"][sl, w].any(1).mean(),
                       elec_loss=r["elec_lost"][sl, w].any(1).mean(),
                       R_peak=r["R"][sl, w].max(1).mean(), L_min=r["L"][sl, w].min(1).mean(),
                       blocked=log["blocked"][sl].mean() / years)
    return out


def gate_budget(g, x_new):
    return G.gate_change(g, x_new, Pr.VB, project_material=True)


def se(b):
    b = np.asarray(b, float)
    return np.sqrt(b.mean() * (1 - b.mean()) / len(b))


# ---------- S3 selectorate sweep and GOV-035
def marginal_support(pids, presets=None, seed=3, P=None, settle=24, dgdp=0.001, K_level=None):
    """Survival-support gain from +dgdp of GDP as rents (via K) vs. as public spending (health).
    Non-electoral: Σ_C c_f s_f; electoral: expected incumbent vote share. Same draws for all three copies."""
    out = {}
    for label, mod in (("base", None), ("rents", "K"), ("public", "health")):
        g = G.Gov(pids, seed=seed, P=P, presets=presets)
        if K_level is not None:
            g.K[:] = K_level; g.x[:, Pr.IX["spoils"]] = K_level
        for _ in range(settle):
            g.step()
        if mod == "K":
            disc = (g.x * Pr.DISCRETIONARY[None]).sum(1)
            g.K = g.K + dgdp / (g.P["c_leak"] * disc)
            g.x[:, Pr.IX["spoils"]] = g.K
        elif mod == "health":
            g.x[:, Pr.IX["health"]] += dgdp
        g.step()
        elected = g.T["succ"][g.pid] == 0
        pi_f = 1 / (1 + np.exp(-(g.P["k_e"] * g.A + g.P["b_e"] * (2 * g.C - 1))))
        V = (g.cv * pi_f * g.active).sum(1)
        surv = (g.C * g.c * g.s).sum(1)
        out[label] = np.where(elected, V, surv)
    return out["rents"] - out["base"], out["public"] - out["base"]


def s3_sweep(rhos=(0.01, 0.02, 0.05, 0.1, 0.2, 0.35, 0.5, 0.7), franchises=(("officers",), ("bins", 18), ("universal",)),
             n=20, seed=3, P=None):
    """Grid over ρ × S_share on a non-electoral base (single_party institutions, succession appointed)."""
    base = Pr.PRESETS[Pr.PIDX["single_party"]]
    presets = list(Pr.PRESETS)
    grid = []
    for fr in franchises:
        for rho in rhos:
            p = dict(base); p["rho"] = rho; p["franchise"] = fr; p["name"] = f"s3_{fr[0]}_{rho}"
            presets.append(p); grid.append((fr, rho))
    pids = [len(Pr.PRESETS) + i for i in range(len(grid)) for _ in range(n)]
    dr, dp = marginal_support(pids, presets=presets, seed=seed, P=P)
    dr, dp = dr.reshape(len(grid), n).mean(1), dp.reshape(len(grid), n).mean(1)
    S = np.array([(St.pop_shares(24) * Pr.franchise_v(fr)).sum() for fr, _ in grid])
    return dict(grid=grid, d_rents=dr, d_public=dp, S_share=S)


def gov035(n=40, seed=35, P=None, K_level=None):
    names = [nm for nm in Pr.HIGH_FI]
    pids = [Pr.PIDX[nm] for nm in names for _ in range(n)]
    dr, dp = marginal_support(pids, seed=seed, P=P, K_level=K_level)
    return {nm: (dr[i * n:(i + 1) * n].mean(), dp[i * n:(i + 1) * n].mean()) for i, nm in enumerate(names)}


# ---------- S4 democratization under vetoes (GOV-076)
def s4_reform(n=200, seed=4, P=None, n_vetoes=(0, 1, 2, 3), steps=("bins14", "power", "universal", "both"), t0=60, horizon=180,
              fallback_decree=False, theta_r=None, federal=False):
    out = {}
    base = Pr.PRESETS[Pr.PIDX["oligarchic_republic"]]
    if federal:                                   # v0.5 S11: the federal overlay adds the regions' reform veto
        base = Pr.federal(base)
    for k in n_vetoes:
        for step in steps:
            src = dict(base); veto = np.zeros(Pr.NI, int); lam = base["lam"].copy()
            for i in [Pr.LEG, Pr.OLI, Pr.JUD][:k]:
                veto[i] = base["veto"][i] | Pr.VR
            veto[Pr.REG] |= base["veto"][Pr.REG]
            src["veto"] = veto; src["name"] = f"olig_v{k}"
            if theta_r is not None:
                src["theta_r"] = theta_r
            tgt = dict(src); tgt["name"] = f"olig_{step}"
            if step in ("universal", "bins14", "both"):
                tgt["franchise"] = ("bins", 14) if step == "bins14" else ("universal",)
            if step in ("power", "both"):           # shift weight from oligarchs and industry to the legislature
                W = src["W"].copy(); W[Pr.LEG] += W[Pr.OLI] + W[Pr.IND] - 0.05; W[Pr.OLI] = 0; W[Pr.IND] = 0.05
                tgt["W"] = W
            presets = list(Pr.PRESETS) + [src, tgt]
            s_id, t_id = len(Pr.PRESETS), len(Pr.PRESETS) + 1
            dS = (St.pop_shares(0) * (Pr.franchise_v(tgt["franchise"]) - Pr.franchise_v(src["franchise"]))).sum()
            D = float(dS + np.abs(tgt["W"] - src["W"]).sum() / 2)

            def policy(t, g, t_id=t_id, D=D):
                if t == t0:
                    g.reform = G.Reform(g, np.arange(g.n), t_id, D, fallback_decree)

            g = G.Gov([s_id] * n, seed=seed, P=P, presets=presets, policy=policy).run(t0 + horizon)
            res = g.reform.result
            r = g.rec
            trans = slice(t0, t0 + horizon)
            out[(k, step)] = dict(D=D, ratified=(res == "ratified").mean(), decree=(res == "decree").mean(),
                                  veto=(res == "veto").mean(), stall=(res == "stall").mean(), open=(res == "").mean(),
                                  t_ratify=np.median(g.reform.t_done[res == "ratified"] - t0) if (res == "ratified").any() else np.nan,
                                  irregular=(r["coup_ok"][:, trans].any(1) | r["rev_ok"][:, trans].any(1)).mean(),
                                  support=float(np.mean(g.reform.sup_log)) if g.reform.sup_log else np.nan)
    return out


# ---------- S6 military defeat
def s6_war(n=200, seed=6, P=None, regimes=("military_junta", "single_party", "parliamentary_republic"), t_war=180,
           war_len=24, peak=5.0):
    def war(t):
        if t_war <= t < t_war + war_len:
            return peak * min(1.0, (t - t_war + 1) / 12)
        return 0.0
    res = {}
    for label, wfun in (("war", war), ("peace", lambda t: 0.0)):
        ids = [Pr.PIDX[nm] for nm in regimes for _ in range(n)]
        g = G.Gov(ids, seed=seed, P=P, war=wfun).run(t_war + war_len + 24)
        r = g.rec
        w = slice(t_war, t_war + war_len + 24)
        for i, nm in enumerate(regimes):
            sl = slice(i * n, (i + 1) * n)
            res[(nm, label)] = dict(coup=r["coup_att"][sl, w].any(1).mean(), coup_ok=r["coup_ok"][sl, w].any(1).mean(),
                                    elec_loss=r["elec_lost"][sl, w].any(1).mean(), L=r["L"][sl, w].mean(),
                                    pcoup=r["pcoup"][sl, w].mean())
    return res


# ---------- S7 macro vs high fidelity (GOV-091, GOV-092)
def s7_macro(n=200, seed=7, P=None, T=St.T_TOTAL, names=Pr.HIGH_FI):
    ids = [Pr.PIDX[nm] for nm in names for _ in range(n)]
    m = G.Macro(ids, seed=seed, P=P).run(T)
    return exposure_stats(m.rec, names)


def tier_roundtrip(pids, seed=71, P=None, sigma_target=None):
    """Promotion shift solve: build a high-fidelity state whose Σ equals a macro Σ (§4.12)."""
    g = G.Gov(pids, seed=seed, P=P)
    for _ in range(12):
        g.step()
    sig = (g.c * g.A).sum(1) if sigma_target is None else np.asarray(sigma_target, float)
    U = g.U
    d = G.shift_to_sigma(U, g.c * g.active, sig, g.P["u_s"])
    got = (g.c * g.active * np.tanh((U + d[:, None]) / g.P["u_s"])).sum(1)
    return np.abs(got - sig).max()


# ---------- S9 institutions and programs
def s9_budget_blocks(n=200, seed=9, P=None, names=("parliamentary_republic", "presidential_republic"), trials=50, sd=0.01):
    """Random budget proposals (±sd of GDP on each line): block rate per preset (also GOV-063)."""
    out = {}
    rng = np.random.default_rng(seed)
    for nm in names:
        g = G.Gov([Pr.PIDX[nm]] * n, seed=seed, P=P)
        for _ in range(60):
            g.step()
        blocked = 0.0
        for _ in range(trials):
            x_new = g.x.copy()
            for k in Pr.BUDGET:
                x_new[:, Pr.IX[k]] = np.maximum(x_new[:, Pr.IX[k]] + rng.normal(0, sd, g.n), 0)
            ok, _ = gate_budget(g, x_new)
            blocked += (~ok).mean()
        out[nm] = blocked / trials
    return out


def gov063(n=100, seed=63, P=None, trials=100, sd=0.01):
    """Acceptance of random budget proposals vs. number of budget-vetoing institutions (0–3)."""
    base = Pr.PRESETS[Pr.PIDX["parliamentary_republic"]]
    out = []
    rng = np.random.default_rng(seed)
    for k in range(4):
        p = dict(base); veto = np.zeros(Pr.NI, int)
        for i in [Pr.LEG, Pr.OLI, Pr.IND][:k]:
            veto[i] = Pr.VB
        p["veto"] = veto; p["lam"] = np.zeros(Pr.NI); p["name"] = f"v{k}"
        presets = list(Pr.PRESETS) + [p]
        g = G.Gov([len(Pr.PRESETS)] * n, seed=seed, P=P, presets=presets)
        for _ in range(24):
            g.step()
        acc = 0.0
        r2 = np.random.default_rng(seed)
        for _ in range(trials):
            x_new = g.x.copy()
            for kk in Pr.BUDGET:
                x_new[:, Pr.IX[kk]] = np.maximum(x_new[:, Pr.IX[kk]] + r2.normal(0, sd, g.n), 0)
            ok, _ = gate_budget(g, x_new)
            acc += ok.mean()
        out.append(acc / trials)
    return out


def s9_security_weight(n=200, seed=91, P=None, weights=(0.25, 0.45), T=St.T_TOTAL):
    """Junta security weight 0.25 vs 0.45 (rest rescaled): coup share of irregular exits."""
    base = Pr.PRESETS[Pr.PIDX["military_junta"]]
    presets = list(Pr.PRESETS); ids = []
    for k, w in enumerate(weights):
        p = dict(base); W = base["W"].copy(); rest = 1 - W[Pr.SEC]
        W = W * (1 - w) / rest; W[Pr.SEC] = w; p["W"] = W; p["name"] = f"junta_sec{w}"
        p["coup"] = f"junta_sec{w}"
        presets.append(p)
    ids = [len(Pr.PRESETS) + k for k in range(len(weights)) for _ in range(n)]
    g = G.Gov(ids, seed=seed, P=P, presets=presets).run(T)
    r = g.rec
    out = {}
    for k, w in enumerate(weights):
        sl = slice(k * n, (k + 1) * n)
        c, rv = r["coup_ok"][sl].sum(), r["rev_ok"][sl].sum()
        out[w] = dict(coup_ok=int(c), rev_ok=int(rv), coup_share=c / max(c + rv, 1),
                      coup_rate=r["coup_att"][sl].sum() / (n * T / 12))
    return out


def s9_spoils_ramp(n=100, seed=92, P=None, T=360):
    """single_party: Spoils target 0 → 0.8 over 20 years then back to 0 (GOV-052: K never below floor's pace)."""
    def policy(t, g):
        tgt = min(0.8, 0.8 * t / 240) if t < 240 else 0.0
        g.x[:, Pr.IX["spoils"]] = tgt
    g = G.Gov([Pr.PIDX["single_party"]] * n, seed=seed, P=P, policy=policy)
    K, floor = [], []
    for _ in range(T):
        g.step(); K.append(g.K.copy()); floor.append(g.K_floor.copy())
    K, floor = np.array(K).T, np.array(floor).T
    dK = np.diff(K, axis=1)
    max_drop = (-dK).max()
    return dict(K=K.mean(0), floor=floor.mean(0), max_drop=max_drop, bound=1 / g.P["tau_K"], min_gap=(K - floor).min())


def s9_unity(n=100, seed=93, P=None, T=36):
    """Unity intensity 0–3 with free vs censored press: ΔL* and the R* multiplier."""
    out = {}
    for press in (0, 2):
        for k in range(4):
            def policy(t, g, k=k, press=press):
                g.x[:, Pr.IX["press"]] = press; g.unity = np.full(g.n, float(k))
            g = G.Gov([Pr.PIDX["single_party"]] * n, seed=seed, P=P, policy=policy)
            for _ in range(T):
                g.step()
            m = 0.3 + 0.7 * (g.C * g.q[:, :, Pr.MED]).sum(1)
            out[(press, k)] = dict(m_eff=m.mean(), L=g.L.mean(), R=g.R.mean())
    return out


# ---------- S5 inequality drift
def s5_inequality(n=200, seed=5, P=None, regimes=("oligarchic_republic", "parliamentary_republic"), T=600):
    res = {}
    for label, top in (("drift", lambda t: 0.30 + 0.25 * min(1, t / 540)), ("flat", lambda t: 0.30)):
        ids = [Pr.PIDX[nm] for nm in regimes for _ in range(n)]
        g = G.Gov(ids, seed=seed, P=P, top10=top)
        clout_top = []
        for _ in range(T):
            g.step(); clout_top.append(g.c[:, [Pr.INDU, Pr.LAND]].sum(1).copy())
        g.rec = {k: np.stack(v, 1) for k, v in g.rec.items()}
        ct = np.array(clout_top).T
        for i, nm in enumerate(regimes):
            sl = slice(i * n, (i + 1) * n)
            inp = g.rec["pid"][sl] == Pr.PIDX[nm]
            res[(nm, label)] = dict(clout_top_start=ct[sl, :12].mean(), clout_top_end=ct[sl, -12:][inp[:, -12:]].mean() if inp[:, -12:].any() else np.nan,
                                    rev_rate=g.rec["rev_att"][sl].sum() / (n * T / 12),
                                    A_labor=g.A[sl, Pr.LABOR].mean(), A_rural=g.A[sl, Pr.RURAL].mean())
    return res


# ---------- S2/S5 coupled to the M2(a) P3 economy (POAM #63, #84; G-24 recheck)
def m2a(seed, **kw):
    """Factory for gov.Gov(econ=...): one M2(a) archetype-A polity per run, panel coupled."""
    import econ_m2a as E
    return lambda n, rng, P: E.EconM2a(n, rng, P, seed=seed, **kw)


TOP_CUT = lambda t: 0.547 + (0.20 - 0.547) * min(1.0, t / 540)   # [D] top bracket 54.7% → 20% over 1955–2000
SKILL_UP = lambda t: min(1.0, t / 540)                             # [D] ECO-041 skill bias 0 → 1 over 1955–2000


def s5_coupled(n=100, seed=5, P=None, regimes=("oligarchic_republic", "parliamentary_republic"), T=600):
    """S5 with the M2(a) economy: inequality is driven by a falling top rate and skill-biased technology through the
    ECO-041 laws and the five-group wealth dynamics, not scripted. Reports the achieved top shares and the
    income-incidence channel (bottom-half vs. top-decile real disposable income growth)."""
    res = {}
    for label, kw in (("drift", dict(top_rate_path=TOP_CUT, skill_bias_path=SKILL_UP)), ("flat", {})):
        ids = [Pr.PIDX[nm] for nm in regimes for _ in range(n)]
        g = G.Gov(ids, seed=seed, P=P, econ=m2a(seed, **kw))
        clout_top, ytop, ybot, wtop = [], [], [], []
        for _ in range(T):
            g.step()
            clout_top.append(g.c[:, [Pr.INDU, Pr.LAND]].sum(1).copy())
            e, pop = g.e, g.e["pop"]
            ytop.append((pop * e["y"] * (Pr.KB >= 18)).sum(1) / (pop * (Pr.KB >= 18)).sum())
            ybot.append((pop * e["y"] * (Pr.KB < 10)).sum(1) / (pop * (Pr.KB < 10)).sum())
        g.rec = {k: np.stack(v, 1) for k, v in g.rec.items()}
        ct, yt, yb = (np.array(v).T for v in (clout_top, ytop, ybot))
        dout = g.econ.st["dist"]["out"]
        for i, nm in enumerate(regimes):
            sl = slice(i * n, (i + 1) * n)
            inp = g.rec["pid"][sl] == Pr.PIDX[nm]
            res[(nm, label)] = dict(
                clout_top_start=ct[sl, :12].mean(),
                clout_top_end=ct[sl, -12:][inp[:, -12:]].mean() if inp[:, -12:].any() else np.nan,
                rev_rate=g.rec["rev_att"][sl].sum() / (n * T / 12), coup_rate=g.rec["coup_att"][sl].sum() / (n * T / 12),
                irregular=(g.rec["coup_ok"][sl] | g.rec["rev_ok"][sl]).any(1).mean(),
                R_mean=g.rec["R"][sl, -120:].mean(), L_end=g.rec["L"][sl, -12:].mean(),
                A_labor=g.A[sl, Pr.LABOR].mean(), A_rural=g.A[sl, Pr.RURAL].mean(),
                A_indu=g.A[sl, Pr.INDU].mean(), A_land=g.A[sl, Pr.LAND].mean(),
                top_bot_ratio_start=(yt[sl, :12] / yb[sl, :12]).mean(), top_bot_ratio_end=(yt[sl, -12:] / yb[sl, -12:]).mean(),
                w_top10_end=float(np.mean(dout["w_top10"][sl])), y_top10_end=float(np.mean(dout["y_top10"][sl])),
                gini_post_end=float(np.mean(dout["gini_post"][sl])))
    return res


def s5_inflation(n=100, seed=55, P=None, regimes=("oligarchic_republic", "parliamentary_republic"), t0=180, months=120,
                 push=0.015):
    """G-24 recheck: a 10-year cost-push episode (1970–79) with and without the net-nominal-asset loss (F-32).
    Compares creditor (Industrialists, Landowners) vs. debtor (Labor, Rural) approval and the regimes' unrest."""
    import econ_m2a as E
    res = {}
    for label, channel in (("incidence", True), ("no_incidence", False), ("no_shock", True)):
        shock = label != "no_shock"
        ids = [Pr.PIDX[nm] for nm in regimes for _ in range(n)]

        def policy(t, g, shock=shock):
            g.econ.cost_push = push if (shock and t0 <= t < t0 + months) else 0.0

        g = G.Gov(ids, seed=seed, P=P, policy=policy, econ=m2a(seed, infl_channel=channel), record_A=True)
        g.run(t0 + months)
        A = np.stack(g.rec["A"], 1) if isinstance(g.rec["A"], list) else g.rec["A"]
        w = slice(t0, t0 + months)
        for i, nm in enumerate(regimes):
            sl = slice(i * n, (i + 1) * n)
            res[(nm, label)] = dict(
                infl=float(np.mean(np.array(g.econ.pi_log).T[sl, w])),
                A_creditor=A[sl, w][:, :, [Pr.INDU, Pr.LAND]].mean(), A_debtor=A[sl, w][:, :, [Pr.LABOR, Pr.RURAL]].mean(),
                R_mean=g.rec["R"][sl, w].mean(), coup=g.rec["coup_att"][sl, w].sum() / (n * months / 12),
                rev=g.rec["rev_att"][sl, w].sum() / (n * months / 12), elec_lost=g.rec["elec_lost"][sl, w].any(1).mean())
    return res


# ---------- S10 concession and gradualism (v0.5 G-16; Taiwan check)
def blend(a, b, w, name):
    """Preset a fraction w of the way from a to b (weights, ρ, fairness, cbi, laws; b's franchise and vetoes at w ≥ 0.5)."""
    p = dict(a if w < 0.5 else b); p["name"] = name
    p["W"] = (1 - w) * a["W"] + w * b["W"]
    p["rho"] = (1 - w) * a["rho"] + w * b["rho"]
    p["x"] = (1 - w) * a["x"] + w * b["x"]
    p["cbi"] = (1 - w) * a["cbi"] + w * b["cbi"]
    phi = lambda q: q["succ"][2] if q["succ"][0] == "elected" else 0.0
    if a["succ"][0] == "elected" and b["succ"][0] == "elected":
        p["succ"] = ("elected", b["succ"][1], (1 - w) * phi(a) + w * phi(b))
    p["legit"] = (1 - w) * a["legit"] + w * b["legit"]
    return p


def s10_concession(n=300, seed=10, P=None, src="hegemonic_party", dst="parliamentary_republic", t0=60, horizon=240,
                   steps=1, band="Medium", L_shock=None, theta_r=None, gap=36, force=False):
    """Reform src → dst in `steps` equal stages proposed `gap` months apart (each after the previous ratifies).
    L_shock: legitimacy set to this value 12 months before t0 (external derecognition, Taiwan 1971/1979)."""
    a, b = Pr.PRESETS[Pr.PIDX[src]], Pr.PRESETS[Pr.PIDX[dst]]
    stages = [blend(a, b, (k + 1) / steps, f"stage{k + 1}") for k in range(steps - 1)] + [dict(b)]
    if theta_r is not None:
        a = dict(a, theta_r=theta_r); stages = [dict(s, theta_r=theta_r) for s in stages]
    presets = list(Pr.PRESETS) + [dict(a, name=src + "_src")] + [dict(s, name=f"{dst}_s{k}") for k, s in enumerate(stages)]
    base = len(Pr.PRESETS)
    ids = [base + k for k in range(steps + 1)]
    Ds = [G.preset_distance(presets[ids[k]], presets[ids[k + 1]]) for k in range(steps)]
    state = dict(k=np.zeros(n, int), t_next=np.full(n, t0), done=np.full(n, -1), sup=[], ref=[])

    def policy(t, g):
        if L_shock is not None and t >= t0 - 12:                 # persistent: lost recognition does not decay
            g.L[:] = np.minimum(g.L, L_shock)
        if g.reform is not None and g.reform.active.any():
            return
        if g.reform is not None:                       # collect the finished reform
            r = g.reform
            ok = (r.result == "ratified") & r.active_runs
            state["k"][ok] += 1; state["t_next"][ok] = t + gap
            state["done"][ok & (state["k"] == steps)] = t
            state["sup"].append(r.sup_log); g.reform = None
        k = state["k"]
        go = (k < steps) & (t >= state["t_next"]) & (g.pid == np.array(ids)[np.minimum(k, steps)]) & (state["done"] < 0)
        go &= np.array([t - state["t_next"][r] < 1 for r in range(n)])        # one attempt per stage
        if go.any():
            kk = int(np.bincount(k[go]).argmax()); runs = np.where(go & (k == kk))[0]
            g.reform = G.Reform(g, runs, ids[kk + 1], Ds[kk], force=force); g.reform.active_runs = g.reform.active.copy()

    g = G.Gov([ids[0]] * n, seed=seed, P=P, presets=presets, band=band, policy=policy).run(t0 + horizon)
    if g.reform is not None:                            # a reform still open at the horizon
        state["sup"].append(g.reform.sup_log)
    r = g.rec
    win = slice(t0, t0 + horizon)
    final = ids[-1]
    res = [np.unique(rr, return_counts=True) for rr in state.get("results", [])]
    return dict(D=Ds, stages=np.bincount(state["k"], minlength=steps + 1) / n, completed=(state["done"] >= 0).mean(), in_dst_end=(r["pid"][:, -1] == final).mean(),
                restored=r["restored"][:, win].any(1).mean(), irregular=(r["coup_ok"][:, win] | r["rev_ok"][:, win]).any(1).mean(),
                support=float(np.mean([np.mean(s) for s in state["sup"] if len(s)])) if state["sup"] else np.nan, n=n)


# ---------- S11 federal overlay (v0.5)
def s11_federal(n=200, seed=11, P=None):
    """Baseline rates of the federal democracies, and reform success with vs. without the regions' veto."""
    fed = [Pr.federal(Pr.PRESETS[Pr.PIDX[nm]]) for nm in ("parliamentary_republic", "presidential_republic")]
    presets = list(Pr.PRESETS) + fed
    ids = [len(Pr.PRESETS) + k for k in range(len(fed)) for _ in range(n)]
    g = G.Gov(ids, seed=seed, P=P, presets=presets).run(St.T_TOTAL)
    r = g.rec
    base = {}
    for k, p in enumerate(fed):
        rows = slice(k * n, (k + 1) * n); inp = r["pid"][rows] == len(Pr.PRESETS) + k; yrs = inp.sum() / 12
        base[p["name"]] = dict(coup_rate=(r["coup_att"][rows] & inp).sum() / yrs, rev_rate=(r["rev_att"][rows] & inp).sum() / yrs,
                               stay=(r["pid"][rows, -1] == len(Pr.PRESETS) + k).mean())
    unit = s4_reform(n=n, seed=seed, P=P, n_vetoes=(1,), steps=("power", "universal"), theta_r=0.35)
    fedr = s4_reform(n=n, seed=seed, P=P, n_vetoes=(1,), steps=("power", "universal"), theta_r=0.35, federal=True)
    return dict(base=base, unitary=unit, federal=fedr)


# ---------- v0.8 S12–S16 (GOV-108; P-04-R10; POAM #291)
def s12_cohesion(n=200, seed=12, P=None, Qs=(0.0, 0.25, 0.5, 0.75, 1.0),
                 regimes=("parliamentary_republic", "oligarchic_republic", "single_party"), T=480):
    """Cohesion forced over [0, 1] on the stub: departure, revolution and no-confidence rates per polity-year.
    The G-35 'more cohesive alternative' rule is off here (forced Q makes the candidate and C equally cohesive)."""
    out = {}
    for Q in Qs:
        ids = [Pr.PIDX[nm] for nm in regimes for _ in range(n)]
        g = G.Gov(ids, seed=seed, P=(P or {}) | dict(force_Q=Q, nc_better=False)).run(T)
        r = g.rec
        for i, nm in enumerate(regimes):
            sl = slice(i * n, (i + 1) * n)
            yrs = T / 12
            out[(nm, Q)] = {k: per_run(r[key][sl], yrs) for k, key in
                            (("departure", "departs"), ("revolution", "rev_att"), ("no_confidence", "n:gov.no_confidence"))}
    return out


def s13_crisis(n=400, seed=13, P=None, preset="parliamentary_republic", t_s=60, shock=24, horizon=60):
    """Fiscal crisis (bands on, spread +550 bp) with output −8% over 2 years vs. the same output loss with no band."""
    out = {}
    for arm in ("crisis", "recession"):
        def policy(t, g, arm=arm):
            on = t_s <= t < t_s + shock
            g.econ.extra_g = np.full(g.n, -0.04 if on else 0.0)
            if arm == "crisis":
                g.econ.force_bands = np.full(g.n, on); g.econ.spread_add = 0.055 if on else 0.0
        g = G.Gov([Pr.PIDX[preset]] * n, seed=seed, P=P, policy=policy, econ=m2a(seed))
        snap = {}
        while g.t < t_s + horizon:
            g.step()
            if g.t == t_s:
                o0, w0 = g.o.copy(), g.w.copy()
            if g.t in (t_s, t_s + horizon):
                snap[g.t] = dict(out=outside_share(g, o0, w0), pairs=outside_pairs(g, o0, w0), rad=radical_clout(g, o0),
                                 coal=(g.C * g.c).sum(1), N_eff=g.N_eff.copy())
        a, b = snap[t_s], snap[t_s + horizon]
        out[arm] = dict(out_start=a["out"], out_end=b["out"], rise=b["out"] - a["out"],
                        pairs_start=a["pairs"], pairs_rise_rel=b["pairs"] / a["pairs"] - 1,
                        rad_start=a["rad"], rad_rise_rel=b["rad"] / a["rad"] - 1,
                        coal_change=b["coal"] - a["coal"], N_eff_change=b["N_eff"] - a["N_eff"])
    return out


def s14_depression(n=400, seed=14, P=None, preset="parliamentary_republic", persist=(2, 6), ages=(5, 50), t_s=60,
                   fall=36, recover=36, hold_max=6):
    """Output −25% and unemployment 25% over 3 years (fiscal-crisis bands on), held 2 or 6 years, then recovery over 3;
    regime age 5 or 50 years at the shock. Radicalization = mean salience-weighted distance of active factions' ideals from
    the pre-shock window center, change from the shock to a common horizon."""
    out = {}
    end = t_s + fall + 12 * hold_max + recover
    for pers in persist:
        for age in ages:
            hold = 12 * pers

            def policy(t, g, hold=hold):
                k = t - t_s
                eg, ua, on = 0.0, 0.0, False
                if 0 <= k < fall:
                    eg, ua, on = np.log(0.75) / 3, 0.19 * (k + 1) / fall, True
                elif fall <= k < fall + hold:
                    ua, on = 0.19, True
                elif fall + hold <= k < fall + hold + recover:
                    eg, ua = -np.log(0.75) / 3, 0.19 * (1 - (k - fall - hold + 1) / recover)
                g.econ.extra_g = np.full(g.n, eg); g.econ.u_add = ua; g.econ.force_bands = np.full(g.n, on)
            g = G.Gov([Pr.PIDX[preset]] * n, seed=seed, P=P, policy=policy, econ=m2a(seed))
            g.age[:] = max(0, 12 * age - t_s)
            peak = np.zeros(n)
            while g.t < end:
                g.step()
                if g.t == t_s:
                    o0 = g.o.copy(); r0 = radical(g, o0)
                if g.t > t_s:
                    peak = np.maximum(peak, radical(g, o0) - r0)
            r = g.rec
            w = slice(t_s, end)
            capped = (np.abs(g.ideal - Pr.IDEAL0[None]) >= g.P["drift_cap"] - 1e-9) & (g.sal[None] > 0)
            out[(pers, age)] = dict(rad=radical(g, o0) - r0, peak=peak,
                                    irregular=(np.stack(r["coup_ok"], 1)[:, w] | np.stack(r["rev_ok"], 1)[:, w]).any(1),
                                    capped=capped.sum((1, 2)) / (g.sal > 0).sum(), Z_end=g.Z.copy())
    return out


def s15_trade(n=400, seed=15, P=None, preset="parliamentary_republic", t_s=60, years=10, growth_off=None):
    """Industry wage keys lose 10% relative over 10 years with ≈ 0 aggregate growth and no band, vs. no shock; the shock
    is rerun with k₂ = 0 (the 10-year income gap off). Exposed factions: Organized Labor and Urban Masses."""
    exposed = (Pr.KR == Pr.WAGE) & (Pr.KS == 1)
    off = trend_growth(seed) if growth_off is None else growth_off
    out = {}
    for arm, k2, shock in (("shock", None, True), ("shock_k2_0", 0.0, True), ("control", None, False)):
        PP = (P or {}) | ({} if k2 is None else dict(k2=k2))

        def policy(t, g, shock=shock):
            k = t - t_s
            on = shock and 0 <= k < 12 * years
            g.econ.extra_g = np.full(g.n, -off if on else 0.0)
            if shock and k >= 0:
                g.econ.key_mult = 1 - 0.10 * min(1.0, (k + 1) / (12 * years)) * exposed
        g = G.Gov([Pr.PIDX[preset]] * n, seed=seed, P=PP, policy=policy, econ=m2a(seed))
        while g.t < t_s + 12 * years:
            g.step()
            if g.t == t_s:
                o0, i0 = g.o.copy(), g.ideal.copy(); C0 = g.C.copy(); ev0 = expected_vote(g); N0 = g.N_eff.copy()
                dC = sal_dist(i0, o0, g.sal)
                centrist = C0 & (dC <= np.nanmedian(np.where(C0, dC, np.nan), 1, keepdims=True))
        away = {f: signed_away(g.ideal[:, f], i0[:, f], o0, g.sal[f]) for f in (Pr.LABOR, Pr.URB)}
        out[arm] = dict(away_labor=away[Pr.LABOR], away_urban=away[Pr.URB],
                        centrist_vote=((expected_vote(g) - ev0) * centrist).sum(1), N_eff_change=g.N_eff - N0)
    return out


def s16_boom(n=400, seed=16, P=None, preset="parliamentary_republic", t_s=60, years=20, target=0.04):
    """4%/yr growth, no band, vs. the economy's own path: convergence to the window, N_eff and Q_C."""
    lift = target - trend_growth(seed)
    out = {}
    for arm in ("boom", "control"):
        def policy(t, g, arm=arm):
            g.econ.extra_g = np.full(g.n, lift if (arm == "boom" and t >= t_s) else 0.0)
        g = G.Gov([Pr.PIDX[preset]] * n, seed=seed, P=P, policy=policy, econ=m2a(seed))
        snap = {}
        while g.t < t_s + 12 * years:
            g.step()
            if g.t in (t_s, t_s + 12 * years):
                snap[g.t] = dict(within=within_window(g), N_eff=g.N_eff.copy(), Q_C=g.Q_C.copy(),
                                 growth=g.e["growth"].copy())
        a, b = snap[t_s], snap[t_s + 12 * years]
        out[arm] = dict(within_start=a["within"], within_end=b["within"], within_change=b["within"] - a["within"],
                        N_eff_change=b["N_eff"] - a["N_eff"], Q_C_change=b["Q_C"] - a["Q_C"], growth_end=b["growth"])
    return out


def trend_growth(seed, n=40, T=120):
    """Mean annual real growth of the coupled economy under neutral policy (used to set S15's stagnation and S16's boom)."""
    import econ_m2a as E
    e = E.EconM2a(n, np.random.default_rng(seed), dict(G.P_DEFAULT), seed=seed)
    x = np.tile(Pr.PRESETS[Pr.PIDX["parliamentary_republic"]]["x"], (n, 1)); K = x[:, Pr.IX["spoils"]]
    out = dict(invest=np.zeros(n), unrest=np.zeros(n), capital_loss=np.zeros(n), output_loss=np.zeros(n))
    Y = []
    for t in range(T):
        Y.append(e.step(t, x, K, out)["Ybar"])
    Y = np.array(Y)
    return float(np.mean(np.log(Y[-1] / Y[12]) / ((T - 13) / 12)))


def per_run(events, years):
    """Events per polity-year: mean and SE over runs."""
    v = np.asarray(events, float).reshape(events.shape[0], -1).sum(1) / years
    return (float(v.mean()), float(v.std(ddof=1) / np.sqrt(len(v))))


def sal_dist(ideal, o, sal):
    """Salience-weighted RMS distance of each faction's ideal from the window center o (R, F)."""
    return np.sqrt((sal[None] * (ideal - o[:, None, :]) ** 2).sum(2) / sal.sum(1)[None])


def outside_share(g, o0, w0):
    """Clout share of active factions whose ideal lies outside the (fixed) window (o0, w0)."""
    out = sal_dist(g.ideal, o0, g.sal) > w0[:, None]
    c = g.c * g.active
    return (c * out).sum(1) / np.maximum(c.sum(1), 1e-12)


def outside_pairs(g, o0, w0):
    """Clout-weighted share of salient (faction, axis) ideals outside [o0 − w0, o0 + w0] (G-37 per-axis reading)."""
    out = (np.abs(g.ideal - o0[:, None, :]) > w0[:, None, None]) & (g.sal[None] > 0)
    wt = (g.c * g.active)[:, :, None] * g.sal[None]
    return (wt * out).sum((1, 2)) / np.maximum(wt.sum((1, 2)), 1e-12)


def radical_clout(g, o0):
    """Clout-weighted mean salience-weighted distance of active ideals from o0 (continuous radicalization, R,)."""
    c = g.c * g.active
    return (c * sal_dist(g.ideal, o0, g.sal)).sum(1) / np.maximum(c.sum(1), 1e-12)


def expected_vote(g):
    """Expected vote per faction c^v_f·π_f (R, F) with the campaign term (G-38: c^v alone is a population share)."""
    cmp = G.campaign_term(g, g.P["campaign"])
    pi_f = G.sigmoid(g.P["k_e"] * g.A + g.P["b_e"] * (2 * g.C - 1) + cmp)
    return g.cv * pi_f * g.active


def within_window(g):
    """Share of salient (faction, axis) ideals within w of the current window center."""
    ins = (np.abs(g.ideal - g.o[:, None, :]) <= g.w[:, None, None]) & (g.sal[None] > 0) & g.active[:, :, None]
    return ins.sum((1, 2)) / np.maximum(((g.sal[None] > 0) & g.active[:, :, None]).sum((1, 2)), 1)


def radical(g, o0):
    """Mean salience-weighted distance of active factions' ideals from o0 (R,)."""
    d = sal_dist(g.ideal, o0, g.sal) * g.active
    return d.sum(1) / np.maximum(g.active.sum(1), 1)


def signed_away(i1, i0, o0, s):
    """Salience-weighted mean move of one faction's ideal away from o0 (positive = further out in its own direction)."""
    sh = s / s.max()
    dirn = np.sign(i0 - o0)
    return ((i1 - i0) * dirn * sh[None]).sum(1) / sh.sum()
