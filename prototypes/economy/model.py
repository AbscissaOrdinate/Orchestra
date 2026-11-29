"""WS-03 single-polity closed economy (M2(a) P2): production, demand gap, prices and money, budget, bonds.

State arrays carry a leading `runs` axis. One call of `step` is one month and runs the WS-02 stages in order:
R2 `exogenous` (shocks, regimes) -> R3 `production` (potential, gap, output, capital) -> R4 `finance`
(prices, policy rate, revenue, spending, financing, debt, yields, credibility). Fiscal-year rollover
(January) runs `annual` first: demography, sector reallocation, budget enactment.
Simplifications vs. the spec, by design for P2: taxes use aggregate effective rates on aggregate bases (the
household panel couples in P3); no trade, FX or resources (P4/M2(d)); WS-04/05/11 are scenario inputs.
"""
import numpy as np
from scipy.stats import t as student_t
from params import P, P2, ARCH_P2, CAPPED
import demography as dm

MONTHS_PER_YEAR = 12
E_GRID = np.round(np.arange(20.0, 95.01, 0.1), 1)
Q_GRID = None                                    # life-table q by e0, built on first use (speed)


def main():
    from scenarios import run
    h = run("S01_baseline_A", runs=50, seed=1, years=30)
    print("median 30-yr real growth/yr:", np.round(np.median(np.log(h["Y"][-1] / h["Y"][0])) / 30, 4))
    print("median inflation:", np.round(np.median(h["pi"]), 4), " debt/GDP end:", np.round(np.median(h["d"][-1]), 3))


# ============================== initialization ==============================
def init(arch="A", runs=100, seed=0, p=None, overrides=None):
    p = {**P, **P2, **ARCH_P2[arch], **(p or {}), **(overrides or {}), "seed": seed}
    R = runs
    y_sh = np.maximum(np.array(p["y_shares"], float), 1e-4)            # every sector exists (normalized CES needs Y0 > 0)
    y_sh = y_sh / y_sh.sum()
    y0 = np.tile(y_sh, (R, 1))                                   # real output by sector, total 1 (annual rate)
    theta = p["cap_share"]
    k0 = p["k_y0"] * y0 * theta / (theta @ y_sh)                 # capital in proportion to capital income
    pop = initial_pyramid(p["pop0"], p["tfr0"], R)
    lf = labor_force(pop, p)
    st = dict(
        p=p, R=R, t=0, rng=rngs(seed),
        Y_s0=y0.copy(), K0=k0.copy(), K=k0.copy(), E0=np.exp(p["A0_gap"]) * (lf * (1 - p["u_star"]))[:, None] * y_sh,
        A=np.ones((R, 5)) * np.exp(p["A0_gap"]),
        lnA_front=np.zeros(5), ell=np.tile(y_sh, (R, 1)), z=np.zeros((R, 5)), M=np.ones((R, 5)),
        Kpub=np.ones(R), Kpub0=1.0, conv_pipe=np.zeros((R, p["t_conv"])),
        gap=np.zeros(R), regime=np.zeros(R, int), f_w=np.zeros(R), f_g=np.zeros(R), c=np.zeros(R),
        pi=np.full(R, p["pi_star"]), pibar=np.full(R, p["pi_star"]), pie=np.full(R, p["pi_star"]),
        i=np.full(R, p["r_star"] + p["pi_star"]), Pl=np.ones(R), Y=np.ones(R), Y_prev=np.ones(R),
        Y12=np.ones((12, R)), pi12=np.full((12, R), p["pi_star"]), def12=np.zeros((12, R)),
        pop=pop, lf=lf, lf_prev=lf.copy(), u=np.full(R, p["u_star"]),
        D_d=np.full(R, p["d0"]), D_f=np.zeros(R), ieff_d=np.full(R, p["i_eff0"]), ieff_f=np.zeros(R),
        treasury=np.full(R, 0.02), arrears=np.zeros(R), C=np.full(R, 0.8), Cm=np.full(R, 0.8 * p["cbi"] + 0.2),
        yld=np.full(R, p["i_eff0"]), rp=np.zeros(R), clamp_hits=0,
        cbi=np.full(R, p["cbi"]), mf_share=np.zeros(R), stabilizing=np.zeros(R, bool),
    )
    st["G_base"] = np.zeros(R)
    st["disp_base"] = np.zeros(R)
    st["att"] = dm.attainment_start(np.full(R, p["y_pc0"]))           # P-03o cohort attainment (R, sex, age, level)
    st["truth"] = sample_truth(p, R, seed)                            # §3.11 per-polity structural truth (P-1)
    st["overhang"], st["pc_prev"] = np.zeros(R), np.zeros(R)
    st["rents"] = dict(leakage=np.zeros(R), resource_diversion=np.zeros(R))
    dsh = p["disc"]["defense"] + p["disc"]["other"]
    st["proc_frac"] = y_sh[3] / p["disc"]["defense"] if p["disc"]["defense"] > 0 else 0.0   # 1955 demand = capacity
    st["space_frac"] = y_sh[4] / dsh
    st["tax"] = {k: np.full(R, float(v)) for k, v in p["tax"].items()}
    st["shadow"] = shadow_share(st, {})                                # budget is enacted on the expected shadow share
    tx = p["tax"]                                                      # P2 calibration: aggregate rates net of a 10% shadow
    rev_p2 = ((tx["lab"] + tx["payroll"]) * p["lab_share"] + tx["corp"] * (1 - p["lab_share"]) + tx["vat"] * p["cons_share"]) * 0.9
    st["rev_cal"] = 1.0
    st["rev_cal"] = rev_p2 / revenue_rate(st, {})                     # normalize at start: only changes from 1955 move revenue (F-26)
    enact_budget(st, first=True)
    infra0 = st["infra_m"] * 12 * (1 - st["leak"])                   # public capital starts at its steady state
    st["kpub_coef"] = 0.04 / np.maximum(infra0, 1e-9)
    st["mpk"] = (p["cap_share"] @ st["Y_s0"].T) / st["K"].sum(axis=1) - p["delta"].mean()
    if p.get("couple_panel"):
        import distribution
        distribution.init(st)
    if p.get("beliefs"):
        import beliefs
        beliefs.init(st, rel_sd=p.get("belief_rel_sd"), seed=seed)
    return st


TRUTH_SD = dict(mG=0.25, kappa=0.30, eti=0.30, d_lim=0.20, r_star=0.005, g_trend=0.003)   # [D] worldgen spread (§3.11)


def sample_truth(p, R, seed):
    """Six structural subjects per polity (§3.11; POAM #46). Multiplicative lognormal for mG, kappa, eti, d_lim;
    additive normal for r_star and g_trend. With p['sample_truth'] False, truth = archetype defaults exactly."""
    base = dict(mG=np.ones(R), kappa=np.full(R, p["kappa"]), eti=np.full(R, p["eti"]), d_lim=np.full(R, p["d_lim"]),
                r_star=np.full(R, p["r_star"]), g_trend=np.zeros(R))
    if not p.get("sample_truth"):
        return base
    z = np.array([worldgen_normals(seed, r, purpose=7, n=len(TRUTH_SD)) for r in range(R)])   # keyed by polity (ECO-100)
    for j, (k, sd) in enumerate(TRUTH_SD.items()):
        base[k] = base[k] * np.exp(sd * z[:, j] - sd ** 2 / 2) if k in ("mG", "kappa", "eti", "d_lim") else base[k] + sd * z[:, j]
    return base


def worldgen_normals(seed, polity, purpose, n):
    """worldgen_stream(seed, polity_id, purpose) analogue: draws depend only on the key, not on polity count or order."""
    return np.random.default_rng(np.random.SeedSequence([seed, polity, purpose])).standard_normal(n)


def initial_pyramid(pop0, tfr0, R):
    """Stable-ish 1955 pyramid: geometric decline with age set by the starting TFR [D]."""
    decay = 1 - 0.006 * tfr0
    shape = decay ** dm.AGES * (dm.AGES < 90)
    shape = shape / shape.sum() * pop0 / 2
    return np.tile(np.stack([shape, shape])[None], (R, 1, 1))


def labor_force(pop, p):
    return p["participation"] * pop[:, :, 15:65].sum(axis=(1, 2))


def rngs(seed):
    """One generator per shock purpose (WS-02 keyed-stream analogue)."""
    ss = np.random.SeedSequence(seed)
    return dict(zip(("z", "d", "c", "f", "rp", "reg"), (np.random.default_rng(s) for s in ss.spawn(6))))


# ============================== monthly step ==============================
def step(st, ctrl):
    """Advance one month. ctrl: dict of scenario inputs for this month (see scenarios.py)."""
    if st["t"] % MONTHS_PER_YEAR == 0 and st["t"] > 0:
        annual(st, ctrl)
    if "emergency_pb" in ctrl:                                        # mid-year budget for selected runs (NaN = none)
        m = np.isfinite(ctrl["emergency_pb"])
        if m.any():
            enact_budget(st, pb_target=np.nan_to_num(ctrl["emergency_pb"]), mask=m)
    exogenous(st, ctrl)
    production(st, ctrl)
    out = finance(st, ctrl)
    st["t"] += 1
    return out


# ---------- R2 ----------
def exogenous(st, ctrl):
    p, R, g = st["p"], st["R"], st["rng"]
    shocks_on = ctrl.get("shocks", True)
    k = 1.0 if shocks_on else 0.0
    e_w = g["f"].standard_normal(R)
    e_g = p["rho_gw"] * e_w + np.sqrt(1 - p["rho_gw"] ** 2) * g["f"].standard_normal(R)
    st["f_w"] = p["rho_f"] * st["f_w"] + k * np.sqrt(1 - p["rho_f"] ** 2) * e_w
    st["f_g"] = p["rho_f"] * st["f_g"] + k * np.sqrt(1 - p["rho_f"] ** 2) * e_g     # read by WS-08b only (ECO-023)
    st["z"] = p["rho_z"] * st["z"] + k * p["sd_z"] * g["z"].standard_normal((R, 5))
    tc = student_t.rvs(p["nu_c"], size=R, random_state=g["c"]) / np.sqrt(p["nu_c"] / (p["nu_c"] - 2))
    st["raw_tc"] = tc
    st["eps_pi"] = k * p["sd_c"] * (p["lam_w"] * st["f_w"] + np.sqrt(1 - p["lam_w"] ** 2) * tc)
    st["eps_d"] = k * p["sd_d"] * (p["lam_w"] * st["f_w"] + np.sqrt(1 - p["lam_w"] ** 2) * g["d"].standard_normal(R))
    st["eps_rp"] = k * p["sd_rp"] * (1 + spread_nl(st) / 0.05) * g["rp"].standard_normal(R)
    st["regime"] = next_regime(st["regime"], stress(st), p, g["reg"].random(R)) if shocks_on and ctrl.get("regimes", True) else st["regime"]
    k_loss = ctrl.get("capital_loss", 0.0)
    if np.any(k_loss):
        st["K"] = st["K"] * (1 - np.asarray(k_loss)[..., None] if np.ndim(k_loss) else 1 - k_loss)


def next_regime(reg, S, p, u):
    P_ = np.array(p["regime_P"])[reg].copy()
    p_er = np.minimum(P_[:, 1] * np.exp(p["k_S"] * np.minimum(S, 10)), p["p_ER_cap"])
    expansion = reg == 0
    P_[expansion, 1] = p_er[expansion]
    P_[expansion, 0] = 1 - P_[expansion, 1] - P_[expansion, 2]
    return (u[:, None] > np.cumsum(P_, axis=1)).sum(axis=1)


def stress(st):
    """§3.3 stress index (dimensionless): spread above 300 bp, inflation above 10%, negative real growth."""
    g12 = st["Y"] / st["Y12"][0] - 1
    return (np.maximum(0, spread_nl(st) - 0.03) / 0.01 + np.maximum(0, st["pi"] - 0.10) / 0.10
            + np.maximum(0, -g12) / 0.01) / 3


# ---------- R3 ----------
def production(st, ctrl):
    p = st["p"]
    st["M"] = np.broadcast_to(ctrl.get("M_s", 1.0), (st["R"], 5)).astype(float)
    emp = st["lf"] * (1 - st["u"]) - ctrl.get("military", 0.0)
    E = st["A"] * emp[:, None] * st["ell"]
    x = ctrl.get("x_ineff", 0.15)                                      # SOE inefficiency relative to the calibrated start (§3.12)
    Z = st["M"] * np.exp(st["z"]) * (1 - x * ctrl.get("state_own", p.get("state_own", 0.0))) / (1 - x * p.get("state_own", 0.0))
    st["Ystar"] = ces(st["Y_s0"], Z, st["K"], st["K0"], E, st["E0"], p["cap_share"], p["sigma_ces"], (st["Kpub"] / st["Kpub0"]) ** p["phi_pub"])
    # demand gap (§3.2): fiscal impulse vs. last fiscal year's base, real-rate gap, regime, shocks
    reg = st["regime"]
    st["leak"] = np.full(st["R"], p["c_leak"] * ctrl.get("corruption", p.get("corruption", 0.1)))   # runtime corruption (ECO-047)
    disc_real = st["disc_m"] * MONTHS_PER_YEAR * (1 - st["leak"]) / st["Pl"]
    r_real = st["i"] - st["pie"]
    st["fy_G"] = st.get("fy_G", 0.0) + disc_real / st["Y"]
    st["fy_disp"] = st.get("fy_disp", 0.0) + st["disp"] / st["Y"]
    st["fy_n"] = st.get("fy_n", 0) + 1
    gap_star = p["m_G"][reg] * st["truth"]["mG"] * (disc_real / st["Y"] - st["G_base"]) \
        + st.get("mpc_eff", p["mpc"]) * (st["disp"] / st["Y"] - st["disp_base"]) \
        - p["psi"] * (r_real - st["truth"]["r_star"]) + p["mu_d"][reg] * (ctrl.get("regimes", True) and ctrl.get("shocks", True)) \
        - ctrl.get("output_loss", 0.0)
    st["gap"] = saturate(p["rho_g"] * st["gap"] + (1 - p["rho_g"]) * saturate(gap_star) + st["eps_d"])
    demand_capped = np.stack([st["proc_m"] * MONTHS_PER_YEAR / st["Pl"], st["space_m"] * MONTHS_PER_YEAR / st["Pl"]], axis=1)
    y_s = st["Ystar"] * (1 + st["gap"][:, None])
    y_s[:, CAPPED] = np.minimum(st["Ystar"][:, CAPPED], demand_capped)
    st["util_capped"] = y_s[:, CAPPED] / st["Ystar"][:, CAPPED]
    st["unfilled"] = np.maximum(demand_capped - st["Ystar"][:, CAPPED], 0)
    st["Y_prev"], st["y_s"], st["Y"] = st["Y"], y_s, y_s.sum(axis=1)
    st["u"] = np.clip(p["u_star"] - st["gap"] / p["beta_okun"], 0.01, 0.40)
    # technology (§3.1): frontier drift, catch-up, agriculture extra, inflation drag (ECO-017)
    st["lnA_front"], lnA = tech_step(np.log(st["A"]), st["lnA_front"], st["pi"], p, ctrl.get("q_abs", 1.0), st["truth"]["g_trend"])
    st["A"] = np.exp(lnA)
    # capital (§3.1): investment rate from the net return gap, crowding-out, regime
    mpk = (p["cap_share"] @ st["y_s"].T) / st["K"].sum(axis=1) - p["delta"].mean()
    i_rate = np.clip(p["i0"] + p["beta_r"] * (mpk - r_real) - p["chi_crowd"] * np.maximum(st["def12"].mean(axis=0), 0)
                     + np.array([0, -0.02, -0.05])[reg] * ctrl.get("shocks", True) + ctrl.get("invest_mod", 0.0), 0.05, 0.45)
    directive = ctrl.get("invest_directive", p.get("invest_directive"))
    if directive is not None:                                          # planned investment rate, achieved with slippage (§3.12)
        i_rate = np.full(st["R"], directive * (1 - 0.5 * ctrl.get("corruption", p.get("corruption", 0.1))))
    inv = i_rate * st["Y"]
    alloc = st["ell"] * st["K"].sum(axis=1, keepdims=True) / st["K"].sum(axis=1, keepdims=True)
    alloc = alloc / alloc.sum(axis=1, keepdims=True)
    st["K"] = st["K"] + (inv[:, None] * alloc - p["delta"] * st["K"]) / 12
    st["K"][:, 3] += pipeline_step(st)
    st["Kpub"] = st["Kpub"] + (st["kpub_coef"] * st["infra_m"] * MONTHS_PER_YEAR * (1 - st["leak"]) / st["Pl"] - 0.04 * st["Kpub"]) / 12
    st["i_rate"], st["mpk"] = i_rate, mpk


def tech_step(lnA, lnA_front, pi, p, q_abs=1.0, g_extra=0.0):
    """One month of labor-augmenting tech (§3.1): frontier drift, catch-up, faster agriculture, inflation drag (ECO-014, 017)."""
    g = p["g_front"] + np.array([p["g_ag_extra"], 0, 0, 0, 0])
    drag = p["beta_inf"] * np.clip(pi - p["pi_thr"], 0, 1.0)                     # bounded: at most 10%/yr (F-14)
    lnA_front = lnA_front + g / 12
    lnA = lnA + (g + np.asarray(g_extra)[..., None] + p["theta_conv"] * q_abs * (lnA_front - lnA) - np.asarray(drag)[..., None]) / 12
    return lnA_front, lnA


def pipeline_step(st):
    """Industrial-conversion pipeline: returns capital arriving in defense this month (ECO-016)."""
    arrive = st["conv_pipe"][:, 0].copy()
    st["conv_pipe"] = np.roll(st["conv_pipe"], -1, axis=1)
    st["conv_pipe"][:, -1] = 0
    return arrive


def saturate(x, hi=0.12, lo=0.35):
    """Soft capacity bounds on the output gap (F-15): ≈ x near 0, → +hi / −lo asymptotically."""
    return np.where(x >= 0, hi * np.tanh(x / hi), lo * np.tanh(x / lo))


def ces(y0, Z, K, K0, E, E0, theta, sigma, G=1.0):
    """Normalized CES (Klump–de La Grandville): Y = Y0·Z·[θ(K/K0)^ρ + (1−θ)(E/E0)^ρ]^(1/ρ)·G. σ = 1 is Cobb-Douglas."""
    G = np.asarray(G)[..., None] if np.ndim(G) == 1 else G
    if abs(sigma - 1) < 1e-12:
        return y0 * Z * (K / K0) ** theta * (E / E0) ** (1 - theta) * G
    rho = (sigma - 1) / sigma
    return y0 * Z * (theta * (K / K0) ** rho + (1 - theta) * (E / E0) ** rho) ** (1 / rho) * G


def ces_breakdown(st0, st1, theta, sigma, phi):
    """Törnqvist breakdown of Δln Y* per sector into TFP, capital, labor, public capital and interaction (ECO-011)."""
    def share_k(K, K0, E, E0):
        if abs(sigma - 1) < 1e-12:
            return np.broadcast_to(theta, K.shape)
        rho = (sigma - 1) / sigma
        a, b = theta * (K / K0) ** rho, (1 - theta) * (E / E0) ** rho
        return a / (a + b)
    sk = 0.5 * (share_k(st0["K"], st0["K0"], st0["E"], st0["E0"]) + share_k(st1["K"], st1["K0"], st1["E"], st1["E0"]))
    terms = dict(tfp=np.log(st1["Z"] / st0["Z"]), capital=sk * np.log(st1["K"] / st0["K"]),
                 labor=(1 - sk) * np.log(st1["E"] / st0["E"]), public=phi * np.log(st1["G"] / st0["G"]))
    total = np.log(st1["Y"] / st0["Y"])
    terms["interaction"] = total - sum(terms.values())
    return total, terms


# ---------- R4 ----------
def price_controls(st, ctrl, pi_true):
    """§3.12: measured π = (1 − pc)·π_true + release. Suppressed inflation accumulates an overhang (share of GDP)
    (shortage index), leaking 5%/yr; lifting controls (pc < 0.2) releases it with a 3-month e-folding time [D]. Returns (π annual, π monthly)."""
    p = st["p"]
    pc = np.broadcast_to(ctrl.get("price_controls", p.get("price_controls", 0.0)), (st["R"],)).astype(float)
    pi_true_m = (1 + pi_true) ** (1 / 12) - 1
    pi_meas_m = (1 - pc) * pi_true_m
    st["overhang"] = st["overhang"] * (1 - p["overhang_leak"] / 12) + pc * np.maximum(pi_true_m, 0)   # O += pc·π·Y (§3.12); 5%/yr leak to queues and black markets (F-28)
    release = st["overhang"] * p["overhang_release"] * (1 - np.minimum(1, pc / p["pc_release"]))      # e-folding 3 months: burst over 6–12 months [D]
    st["overhang"] = st["overhang"] - release
    pi_m = (1 + pi_meas_m) * (1 + release) - 1
    st["pc_prev"] = pc
    return (1 + pi_m) ** 12 - 1, pi_m


def shadow_share(st, ctrl):
    """§3.5 shadow economy (ECO-046) [D coefficients]: rises with tax burden, regulation and corruption, falls with enforcement."""
    p = st["p"]
    burden = revenue_share(st, ctrl)
    c = p["shadow_coef"]
    x = (c["sh0"] + c["beta_T"] * burden + c["beta_R"] * ctrl.get("regulation", p.get("regulation", 0.3))
         + c["beta_c"] * ctrl.get("corruption", p.get("corruption", 0.1)) - c["beta_E"] * ctrl.get("enforcement", 1.0)
         - ctrl.get("compliance_mod", 0.0))
    return np.broadcast_to(np.clip(x, 0.05, 0.65), (st["R"],)).astype(float)


def revenue_share(st, ctrl):
    """Revenue as a share of GDP before shadow-economy losses: panel incidence (P3) or aggregate effective rates (P2)."""
    p, tx = st["p"], st["tax"]
    priv = 1 - ctrl.get("state_own", p.get("state_own", 0.0))
    lab = st.get("tax_lab_eff", tx["lab"])                           # P3: per-household panel rate (ECO-042)
    return (lab + tx["payroll"]) * p["lab_share"] + tx["corp"] * (1 - p["lab_share"]) * priv + tx["vat"] * p["cons_share"]


def revenue_rate(st, ctrl):
    """Collected revenue / GDP: legal-base revenue plus SOE profits, on the official (non-shadow) base, times the start calibration."""
    return (revenue_share(st, ctrl) + soe_take(st, ctrl)) * (1 - st["shadow"]) * st["rev_cal"]   # official base only (ECO-046)


def soe_take(st, ctrl):
    """SOE profits paid to the budget (§3.12): state share of capital income × payout [D 0.7]."""
    p = st["p"]
    return ctrl.get("state_own", p.get("state_own", 0.0)) * (1 - p["lab_share"]) * p.get("soe_payout", 0.7)


def redenominate(st, threshold=1e12):
    """Currency reform when the price level explodes: divide P and every nominal stock and flow (no real effect)."""
    big = st["Pl"] > threshold
    if np.any(big):
        f = np.where(big, st["Pl"], 1.0)
        for k in ("Pl", "D_d", "D_f", "treasury", "arrears", "disc_m", "proc_m", "space_m", "infra_m"):
            st[k] = st[k] / f


def finance(st, ctrl):
    p, R = st["p"], st["R"]
    redenominate(st)
    Y, Pl = st["Y"], st["Pl"]
    st["cbi"] = np.broadcast_to(ctrl.get("cbi", st["cbi"]), (R,)).astype(float)
    # ---- prices and money (§3.4) ----
    g12 = np.log(st["Y"] / st["Y12"][0])
    st["mu"] = st["mf_share"] / (p["m0"] * np.exp(-p["cagan_a"] * np.minimum(st["pie"], 50 / p["cagan_a"])))
    money_push = np.maximum(0.0, st["mu"] - g12 - st["pie"])
    st["c"] = p["rho_c"] * st["c"] + st["eps_pi"] + ctrl.get("cost_push", 0.0)
    pi_true = st["pie"] + st["truth"]["kappa"] * st["gap"] + st["c"] + money_push
    pi_true = clamp(st, pi_true, -0.5, 1e4)                          # last-resort clamp (monthly ≈ 115%)
    pi, pi_m = price_controls(st, ctrl, pi_true)                    # measured inflation (§3.12, ECO-034)
    st["pi_true"], st["pi"] = pi_true, pi
    pi_true_m = (1 + pi_true) ** (1 / 12) - 1                         # expectations follow underlying (shadow-price) inflation
    lam = np.minimum(p["lam_e_hi"], p["lam_e"] + p["lam_e_slope"] * np.maximum(pi_true_m, 0))   # indexation shortens memory
    anchor = np.where(st["stabilizing"], p["pi_star"], pi_true)                           # credible stabilization resets memory (F-11)
    st["pibar"] = st["pibar"] + np.where(st["stabilizing"], p["lam_e_hi"], lam) * (anchor - st["pibar"])
    A = np.maximum(st["cbi"] * st["Cm"], st["pc_prev"])              # controls anchor expectations to the plan (F-28)
    st["pie"] = A * p["pi_star"] + (1 - A) * st["pibar"]
    Pl_prev = Pl
    st["Pl"] = Pl = Pl * (1 + pi_m)
    idx = np.where(pi > 0.5, 1 + pi_m, 1.0)                           # monthly indexation of appropriations above 50%/yr (F-15)
    for k in ("disc_m", "proc_m", "space_m", "infra_m"):
        st[k] = st[k] * idx
    r_star_cb = st["belief_mu"]["r_star"] if "belief_mu" in st else st["truth"]["r_star"]   # the bank acts on its belief
    i_rule = r_star_cb + pi_true + p["taylor_pi"] * (pi_true - p["pi_star"]) + p["taylor_y"] * st["gap"]   # reduced form on underlying π
    i_target = st["cbi"] * i_rule + (1 - st["cbi"]) * ctrl.get("i_gov_pref", r_star_cb + pi_true)   # dovish default: real rate at r* (F-18)
    rho_i = np.where(np.abs(i_target - st["i"]) > 0.5, 0.0, p["rho_i"])          # no smoothing across regime-size jumps (F-16)
    st["i"] = np.maximum(rho_i * st["i"] + (1 - rho_i) * i_target, p["i_zlb"])
    # ---- revenue and spending (§3.5 aggregate stub, §3.6) ----
    Ynom = Y * Pl
    tx = st["tax"]
    st["shadow"] = shadow_share(st, ctrl)
    revenue = revenue_rate(st, ctrl) * Ynom / 12
    emp = st["lf"] * (1 - st["u"])
    wage = p["lab_share"] * Ynom / np.maximum(emp, 1e-9)
    retirees = st["pop"][:, :, ctrl.get("pension_age", 65):].sum(axis=(1, 2))
    pensions = retirees * p["pension_repl"] * wage * ctrl.get("pension_cover", 0.5) / 12
    benefits = st["u"] * st["lf"] * p["benefit_rate"] * wage * ctrl.get("benefit_cover", 0.3) / 12
    interest = (st["ieff_d"] * st["D_d"] + st["ieff_f"] * st["D_f"]) / 12
    disc_plan = st["disc_m"].copy()
    need = disc_plan + pensions + benefits + interest - revenue
    # ---- financing waterfall (continuous, §3.6) ----
    S = spread_nl(st)
    d = (st["D_d"] + st["D_f"]) / (st["Y12"].mean(axis=0) * Pl)
    yld, yparts = yield_curve(st, d, S, p)
    st["yld"] = yld
    floor = p["reserve_floor_months"] * (disc_plan + pensions + benefits)
    bail_room = np.maximum(ctrl.get("bail_limit", 0.0) * Ynom - st["D_f"], 0)
    w = waterfall(need, st["treasury"], floor, np.broadcast_to(ctrl.get("financing_share", 0.0), (R,)), st["cbi"], Ynom, yld,
                  ctrl.get("max_yield", p["max_yield"]), bail_room, st["D_d"], ctrl.get("auto_repay", True), p)
    surplus, repay, from_res, mf, bonds, bail, cut, y_issue = (w[k] for k in ("surplus", "repay", "reserves", "money", "bonds", "bailout", "arrears", "y_issue"))
    cut_disc = np.minimum(cut, disc_plan)
    st["arrears"] = st["arrears"] + cut
    st["treasury"] = st["treasury"] + surplus - repay - from_res
    st["mf_share"] = mf * 12 / Ynom
    # ---- debt stocks and effective rates (§3.6 maturity) ----
    D_d_prev, D_f_prev = st["D_d"], st["D_f"]
    st["D_d"], st["ieff_d"] = rollover(st["D_d"], st["ieff_d"], repay, bonds, yld, y_issue, p["maturity"])
    st["ieff_f"] = np.where(st["D_f"] + bail > 1e-12, (st["ieff_f"] * st["D_f"] + p["bail_rate"] * bail) / np.maximum(st["D_f"] + bail, 1e-12), 0)
    st["D_f"] = st["D_f"] + bail
    spend_exec = disc_plan - cut_disc
    st["rents"]["leakage"] = spend_exec * st["leak"] * 12 / Pl                  # real annual rate to the coalition (ECO-047)
    mand_paid = pensions + benefits - (cut - cut_disc)
    primary = revenue - (spend_exec + mand_paid)
    st["disp"] = (Ynom / 12 * 12 - revenue * 12 + (pensions + benefits) * 12) / Pl
    if st["t"] == 0:
        st["disp_base"] = st["disp"] / st["Y"]
    st["mand_share"] = (pensions + benefits) * 12 / Ynom
    Yn_prev = st["Y12"].mean(axis=0) * Pl_prev
    # ---- credibility (§3.7) and rolling windows ----
    deficit_share = -(primary - interest) * 12 / Ynom
    st["def12"] = np.roll(st["def12"], -1, axis=0); st["def12"][-1] = deficit_share
    st["pi12"] = np.roll(st["pi12"], -1, axis=0); st["pi12"][-1] = pi
    st["Y12"] = np.roll(st["Y12"], -1, axis=0); st["Y12"][-1] = st["Y"]
    update_credibility(st, p, ctrl, primary * 12 / Ynom, cut)
    st["CI"] = np.minimum(1, st["D_f"] / (Ynom * p["ci_scale"]))
    d_new = (st["D_d"] + st["D_f"]) / (st["Y12"].mean(axis=0) * Pl)
    st["d"] = clamp(st, d_new, 0, 10)
    flows = dict(revenue=revenue, reserves=from_res, money=mf, bonds=bonds, bailout=bail, arrears=cut,
                 spending=spend_exec, mandatory=mand_paid, interest=interest, repay=repay, surplus_to_treasury=surplus - repay,
                 pensions=pensions, benefits=benefits)
    Yn_now = st["Y12"].mean(axis=0) * Pl
    debt_terms = debt_ratio_terms(D_d_prev + D_f_prev, Yn_prev, Yn_now, Pl_prev, Pl, primary, interest, mf, from_res, surplus - repay)
    return dict(flows=flows, yield_parts=yparts, debt_terms=debt_terms, deficit_share=deficit_share,
                spread=S, d=st["d"], ynom=Ynom, y_issue=y_issue, need=need)


def waterfall(need, treasury, floor, fin_share, cbi, Ynom, yld, max_yield, bail_room, D_d, auto_repay, p):
    """Monthly financing (§3.6): surplus -> repay or reserves; deficit -> reserves above floor -> money
    (fin_share × (1 − CBI)) -> bonds up to the market's capacity at max_yield -> bailout -> arrears.
    Continuous in every input (ECO-065). Ynom is the annual nominal GDP rate."""
    surplus = np.maximum(-need, 0)
    repay = np.where(auto_repay, np.minimum(surplus, D_d), 0)
    rem = np.maximum(need, 0)
    from_res = np.minimum(rem, np.maximum(treasury - floor, 0))
    rem = rem - from_res
    mf = rem * fin_share * (1 - cbi)
    rem = rem - mf
    b_max = Ynom * np.maximum(0, p["b_cap"] + (max_yield - yld) / p["gamma_s"])
    bonds = np.minimum(rem, b_max)
    rem = rem - bonds
    bail = np.minimum(rem, bail_room)
    rem = rem - bail
    return dict(surplus=surplus, repay=repay, reserves=from_res, money=mf, bonds=bonds, bailout=bail, arrears=rem,
                y_issue=issue_yield(yld, bonds, Ynom, p))


def issue_yield(yld, bonds, Ynom, p):
    """Marginal yield on this month's issuance: rises beyond the market's capacity b_cap (ECO-064)."""
    return yld + p["gamma_s"] * np.maximum(0, bonds / Ynom - p["b_cap"])


def rollover(D, ieff, repay, bonds, yld, y_issue, maturity):
    """1/(12M) of the stock rolls at the market yield each month; new issuance at y_issue (§3.6, ECO-055)."""
    roll = D / (12 * maturity)
    stay = D - repay - roll
    D_new = D - repay + bonds
    ieff_new = np.where(D_new > 1e-12, (ieff * stay + yld * roll + y_issue * bonds) / np.maximum(D_new, 1e-12), yld)
    return D_new, ieff_new


def yield_curve(st, d, S, p):
    """§3.7 yield with its components (sum exact above the floor, ECO-060)."""
    pie = st["pie"]
    parts = dict(policy=p["omega"] * st["i"] + (1 - p["omega"]) * (p["r_star"] + pie), term=np.full_like(d, p["tp0"]),
                 debt_linear=p["beta_d"] * (d - p["d_ref"]), deficit=p["beta_def"] * np.maximum(st["def12"].mean(axis=0), 0),
                 nonlinear=S, inflation_risk=p["beta_v"] * st["pi12"].std(axis=0), shock=st["eps_rp"])
    raw = sum(parts.values())
    return np.minimum(np.maximum(raw, p["y_floor"]), 1.0), parts


def spread_nl(st, d=None):
    """Nonlinear high-debt spread S_nl(d): 0 at d = 0, monotone, saturating at S_max (ECO-061)."""
    p = st["p"]
    d = st.get("d", st["D_d"]) if d is None else d
    d_eff = st["truth"]["d_lim"] * (0.6 + 0.4 * st["C"]) * (1 - p["gamma_f"] * share_fx(st)) if "truth" in st else p["d_lim"] * (0.6 + 0.4 * st["C"]) * (1 - p["gamma_f"] * share_fx(st))
    L = lambda x: 1 / (1 + np.exp(-x))
    return p["S_max"] * (L(p["k_spread"] * (d - d_eff)) - L(-p["k_spread"] * d_eff))


def share_fx(st):
    tot = st["D_d"] + st["D_f"]
    return np.where(tot > 0, st["D_f"] / np.maximum(tot, 1e-12), 0)


def update_credibility(st, p, ctrl, pb_share, cut):
    """Asymmetric partial adjustment toward track-record targets (§3.7; ECO-062). Fast rise in a credible stabilization."""
    d = st.get("d", st["D_d"])
    responsive = np.clip((pb_share - (p["bohn_rho"] * (d - p["d_ref"]) - 0.01)) / 0.02 + 0.5, 0, 1)
    C_star = np.clip(0.4 + 0.6 * responsive - 0.5 * np.minimum(1, st["mf_share"] / 0.02) - 0.5 * (cut > 0)
                     - 0.3 * np.minimum(1, np.maximum(0, -pb_share - 0.03) / 0.05) - 0.2 * ctrl.get("budget_failed", 0.0), 0, 1)
    Cm_star = np.clip(st["cbi"] - 0.6 * np.minimum(1, st["mf_share"] / 0.02) - 0.4 * np.minimum(1, np.abs(st["pi"] - p["pi_star"]) / 0.20), 0, 1)
    st["stabilizing"] = (st["mf_share"] == 0) & (st["cbi"] >= 0.8) & (pb_share >= 0)
    st["C"] = toward(st["C"], C_star, p["hl_up"], p["hl_down"])
    st["Cm"] = toward(st["Cm"], Cm_star, np.where(st["stabilizing"], p["hl_stab"], p["hl_up"]), p["hl_down"])


def toward(x, target, hl_up, hl_down):
    """Monthly partial adjustment with half-lives in years: up and down rates differ."""
    k = np.where(target > x, 1 - 0.5 ** (1 / (12 * np.asarray(hl_up, float))), 1 - 0.5 ** (1 / (12 * hl_down)))
    return x + k * (target - x)


def debt_ratio_terms(D0, Yn0, Yn1, P0, P1, primary, interest, money, reserves, to_treasury):
    """Exact breakdown of Δd (d = D / annual nominal GDP) by source (ECO-054). Sums to Δd when the
    financing identity holds: ΔD = −primary + interest − money − reserves + to_treasury (arrears are not borrowing)."""
    real0, real1 = Yn0 / P0, Yn1 / P1
    terms = dict(primary_deficit=-primary / Yn1, interest=interest / Yn1, money=-money / Yn1, reserves=-reserves / Yn1,
                 treasury=to_treasury / Yn1,
                 real_growth=D0 * (1 / (real1 * P0) - 1 / Yn0), inflation=D0 * (1 / Yn1 - 1 / (real1 * P0)))
    return terms


def rating(S, p=None):
    """Display rating from the implied annual default probability p = S/(1 − R) (ECO-063). 0 = AAA ... 6 = CCC."""
    p = p or P2
    pd = S / (1 - p["recovery"])
    return np.searchsorted(p["rating_pd"], pd, side="left")


# ============================== annual (fiscal-year rollover) ==============================
def annual(st, ctrl):
    p = st["p"]
    y_pc = st["Y12"].mean(axis=0) / st["pop"].sum(axis=(1, 2)) * p["pop0"] * p["y_pc0"]
    e0 = dm.e0_target(y_pc, p, health=ctrl.get("health", 0.0))
    st["pop"], _ = step_demography(st["pop"], dm.tfr(y_pc, p), e0, p, war=ctrl.get("war_deaths"))
    st["lf_prev"], st["lf"] = st["lf"], labor_force(st["pop"], p)
    st["att"] = dm.attainment_step(st["att"], y_pc)
    reallocate(st, y_pc)
    if "dist" in st:
        import distribution
        distribution.update_wealth(st, ctrl)
    if "beliefs" in st:
        import beliefs
        beliefs.observe(st)
    st["G_base"] = st["fy_G"] / st["fy_n"]                          # last fiscal year's AVERAGE shares of GDP (F-19)
    st["disp_base"] = st["fy_disp"] / st["fy_n"]
    st["fy_G"], st["fy_disp"], st["fy_n"] = 0.0, 0.0, 0
    enact_budget(st, passed=ctrl.get("budget_passes", True), pb_target=ctrl.get("pb_target"), disc_share=ctrl.get("disc_share"),
                 schedule=ctrl.get("schedule"))
    st["tax_adj"] = {k: 0.0 for k in st["tax"]}
    if "dist" in st:
        distribution.apply_schedule(st, ctrl)


def step_demography(pop, tfr_now, e0_now, p, war=None):
    """Vectorized annual cohort step using a precomputed life-table grid (ECO-080/082 tested on demography.step)."""
    global Q_GRID
    if Q_GRID is None:
        Q_GRID = np.stack([dm.life_table_q(e) for e in E_GRID])
    idx = lambda e: np.clip(np.round((e - 20.0) * 10).astype(int), 0, len(E_GRID) - 1)
    q = np.stack([Q_GRID[idx(e0_now + dm.SEX_GAP)], Q_GRID[idx(e0_now - dm.SEX_GAP)]], axis=1)
    deaths = pop * q
    surv = pop - deaths - (0 if war is None else np.minimum(war, pop - deaths))
    births = np.asarray(tfr_now) * (surv[:, 0, :] @ dm.fertility_schedule(p))
    nxt = np.zeros_like(pop)
    nxt[:, :, 1:] = surv[:, :, :-1]
    nxt[:, :, -1] += surv[:, :, -1]
    nxt[:, 0, 0] = births / (1 + p["sex_ratio"])
    nxt[:, 1, 0] = births * p["sex_ratio"] / (1 + p["sex_ratio"])
    return nxt, deaths.sum(axis=(1, 2))


def reallocate(st, y_pc):
    """Annual partial adjustment of sector labor shares toward Engel-curve demand over relative productivity (ECO-013)."""
    p = st["p"]
    y_s, ell = st["y_s"], st["ell"]
    mkt0 = st["Y_s0"][:, :3] / st["Y_s0"][:, :3].sum(axis=1, keepdims=True)
    x = y_pc / (p["y_pc0"])
    dem = mkt0 * np.stack([x ** -p["engel"], np.ones_like(x), np.ones_like(x)], axis=1)
    dem[:, 2] = np.maximum(1 - dem[:, 0] - dem[:, 1], 0.05)
    dem = dem / dem.sum(axis=1, keepdims=True)
    prod = y_s[:, :3] / np.maximum(ell[:, :3], 1e-9)
    tgt_mkt = dem / prod
    tgt_mkt = tgt_mkt / tgt_mkt.sum(axis=1, keepdims=True) * ell[:, :3].sum(axis=1, keepdims=True)
    tgt = ell.copy()
    tgt[:, :3] = tgt_mkt
    tgt[:, 3:] = ell[:, 3:] * np.sqrt(np.clip((st["unfilled"] + y_s[:, 3:]) / np.maximum(st["Ystar"][:, 3:], 1e-12), 0.25, 4))
    tgt = tgt / tgt.sum(axis=1, keepdims=True)
    st["ell"] = ell + p["lam_L"] * (tgt - ell)


def enact_budget(st, first=False, passed=True, pb_target=None, disc_share=None, mask=None, schedule=None):
    """Annual budget (§3.6, ECO-050). Discretionary appropriations are fixed in nominal terms for the year.
    AI rule: Bohn primary-balance target; scenario overrides: pb_target or disc_share. Failed: continuing resolution."""
    p, R = st["p"], st["R"]
    if not first and not passed:
        return
    tax = dict(p["tax"]) if first else st["tax"]
    pi_f = np.clip(st["pi"], -0.1, 10.0)
    Ynom_f = st["Y12"].mean(axis=0) * st["Pl"] * np.where(pi_f > 0.5, 1.0, np.sqrt(1 + pi_f))   # year-average price; indexed above 50% (F-15)
    if schedule is not None and "dist" in st:
        st["dist"]["schedule"] = schedule
    st["tax"] = tax
    rev_share = revenue_rate(st, {})
    mand_share = 0.03 if first else st.get("mand_share", np.full(R, 0.03))
    d = st.get("d", st["D_d"])
    if disc_share is not None:
        disc = np.broadcast_to(disc_share, (R,)).astype(float)
    else:
        tgt = np.clip(p["bohn_rho"] * (d - p["d_ref"]), -0.05, 0.06) if pb_target is None else np.broadcast_to(pb_target, (R,))
        disc = np.maximum(rev_share - mand_share - tgt, 0.02)
        if first and pb_target is None:
            disc = np.full(R, p["disc"]["defense"] + p["disc"]["other"])
    defense_frac = p["disc"]["defense"] / (p["disc"]["defense"] + p["disc"]["other"])
    st["tax"] = tax
    m = np.ones(R, bool) if mask is None else mask
    new_disc = disc * Ynom_f / 12
    st["disc_m"] = np.where(m, new_disc, st["disc_m"]) if "disc_m" in st else new_disc
    st["proc_m"] = st["disc_m"] * defense_frac * st["proc_frac"]       # defense-sector purchases (1955 demand = capacity)
    st["space_m"] = st["disc_m"] * st["space_frac"]
    st["infra_m"] = st["disc_m"] * (1 - defense_frac) * 0.3            # [D] infrastructure = 30% of civil discretionary
    st["leak"] = np.full(R, p["c_leak"] * p.get("corruption", 0.1))        # §3.6
    st["disp"] = st["Y"] * (1 - rev_share) if first else st["disp"]
    if first:
        st["G_base"] = st["disc_m"] * 12 * (1 - st["leak"]) / st["Pl"] / st["Y"]
        st["disp_base"] = st["disp"] / st["Y"]
        st["tax_adj"] = {k: 0.0 for k in tax}


def adjust_tax(st, tax, delta, band=0.02):
    """Monthly discretionary tax change within the cumulative fiscal-year band (ECO-051). Returns accepted."""
    if abs(st["tax_adj"][tax] + delta) > band + 1e-12:
        return False
    st["tax_adj"][tax] += delta
    st["tax"] = {**st["tax"], tax: st["tax"][tax] + delta}
    return True


def convert_industry(st, share):
    """Industrial conversion industry -> defense (§3.1, ECO-016): (1 − c_conv) of the moved capital arrives after T_conv months."""
    p = st["p"]
    moved = st["K"][:, 1] * share
    st["K"][:, 1] -= moved
    st["conv_pipe"][:, -1] += moved * (1 - p["c_conv"])


def clamp(st, x, lo, hi):
    hit = (x < lo) | (x > hi) | ~np.isfinite(x)
    st["clamp_hits"] += int(hit.sum())
    return np.clip(np.nan_to_num(x, nan=hi, posinf=hi, neginf=lo), lo, hi)


class Bands:
    """Warning bands with hysteresis (§3.8, ECO-066): emit enter/exit events, never change state."""
    def __init__(self, enter, exit_, above=True):
        self.enter, self.exit, self.above, self.on, self.events = enter, exit_, above, None, []

    def update(self, t, x):
        x = np.asarray(x, float)
        on = (x > self.enter) if self.above else (x < self.enter)
        off = (x < self.exit) if self.above else (x > self.exit)
        if self.on is None:
            self.on = np.zeros_like(x, bool)
        new_on, new_off = ~self.on & on, self.on & off
        self.events += [(t, int(i), "enter") for i in np.flatnonzero(new_on)] + [(t, int(i), "exit") for i in np.flatnonzero(new_off)]
        self.on = (self.on | new_on) & ~new_off
        return self.on


if __name__ == "__main__":
    main()
