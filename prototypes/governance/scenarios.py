"""M2(c) scenarios S1–S9 (PLAN.md §4). Each returns a dict of summary arrays."""
import numpy as np
import gov as G
import presets as Pr
import stubs as St

BANDS = {  # spec §7.2 [D]: coup attempts / polity-year, revolutions / polity-year, mean regime duration (years)
    "democracy": ((0, 0.003), (0, 0.001), (60, np.inf)),
    "party": ((0.005, 0.03), (0.001, 0.005), (20, 50)),
    "elite": ((0.01, 0.05), (0.002, 0.01), (10, 40)),
    "junta": ((0.04, 0.12), (0.003, 0.015), (5, 15)),
}
BAND_OF = dict(parliamentary_republic="democracy", presidential_republic="democracy",
               constitutional_monarchy="democracy", single_party="party", hegemonic_party="party",
               absolute_monarchy="elite", oligarchic_republic="elite", theocracy="elite", personalist="elite",
               military_junta="junta")


def exposure_stats(rec, names=Pr.HIGH_FI):
    """Per preset: years spent in it, coup attempts, successes, revolutions, irregular exits, rates."""
    pid, out = rec["pid"], {}
    for nm in names:
        i = Pr.PIDX[nm]
        inp = pid == i
        yrs = inp.sum() / 12
        att, ok = (rec["coup_att"] & inp).sum(), (rec["coup_ok"] & inp).sum()
        rev, rok = (rec["rev_att"] & inp).sum(), (rec["rev_ok"] & inp).sum()
        exits = ok + rok
        out[nm] = dict(years=yrs, coup_rate=att / max(yrs, 1e-9), coup_ok=ok, coup_att=att,
                       success=ok / max(att, 1), rev_rate=rev / max(yrs, 1e-9), rev_ok=rok,
                       duration=yrs / max(exits, 1e-9) if exits else np.inf, exits=exits,
                       elections=(rec["elec"] & inp).sum(), lost=(rec["elec_lost"] & inp).sum())
    return out


def s1_baseline(n=200, seed=1, P=None, T=St.T_TOTAL, names=Pr.HIGH_FI):
    ids = [Pr.PIDX[nm] for nm in names for _ in range(n)]
    g = G.Gov(ids, seed=seed, P=P).run(T)
    st = exposure_stats(g.rec, names)
    r = g.rec
    bounded = dict(finite=all(np.isfinite(v).all() for v in r.values() if v.dtype.kind == "f"),
                   R_high=(r["R"] > 0.9).mean(), K_pinned=(r["K"] > 0.99).mean(),
                   pin_runs=(g.pin_max > 120).any(1).mean())
    # start-preset view: share of runs still in their start preset at the end
    start = np.repeat(np.arange(len(names)), n)
    stay = {nm: (r["pid"][start == i, -1] == Pr.PIDX[nm]).mean() for i, nm in enumerate(names)}
    return dict(stats=st, bounded=bounded, stay=stay, n=n, seed=seed)


def check_bands(stats):
    """Pass/fail per preset against §7.2."""
    rows = {}
    for nm, s in stats.items():
        (c_lo, c_hi), (r_lo, r_hi), (d_lo, d_hi) = BANDS[BAND_OF[nm]]
        rows[nm] = dict(coup=c_lo <= s["coup_rate"] <= c_hi, rev=r_lo <= s["rev_rate"] <= r_hi,
                        dur=d_lo <= s["duration"] <= d_hi, success=0.35 <= s["success"] <= 0.65 or s["coup_att"] < 10)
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
               t_shock=120, years=5, squeeze=True):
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

    g = G.Gov(ids, seed=seed, P=P, policy=policy).run(t_shock + 12 * years + 12)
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
              fallback_decree=False, theta_r=None):
    out = {}
    base = Pr.PRESETS[Pr.PIDX["oligarchic_republic"]]
    for k in n_vetoes:
        for step in steps:
            src = dict(base); veto = np.zeros(Pr.NI, int); lam = base["lam"].copy()
            for i in [Pr.LEG, Pr.OLI, Pr.JUD][:k]:
                veto[i] = base["veto"][i] | Pr.VR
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
