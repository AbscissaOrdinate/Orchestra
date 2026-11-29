"""Every WS-03 default used by the M2(a) prototype, in one place (spec §3; tags in comments).

Scenarios copy P (or an archetype) and override keys. Values marked "tuned M2(a)" were changed
by the prototype and must be written back to the spec.
"""
import numpy as np

GROUPS = ("B50", "M40", "U9", "T09", "T01")
GROUP_POP = np.array([0.50, 0.40, 0.09, 0.009, 0.001])        # fixed population shares (WID cuts)
GROUP_EDGES = np.array([0.0, 0.5, 0.9, 0.99, 0.999, 1.0])

P = dict(
    # ---- household panel (§3.5) ----
    H=32768,                                  # [D, tuned M2(a)] panel size (finding F-4)
    lattice_a=None,                           # Korobov generator; None = search at import (panel.lattice_generator)
    labor_strata=((0.0, 0.9, 0.6), (0.9, 0.99, 0.25), (0.99, 1.0, 0.15)),  # [D] within-group oversampling of the labor noise
    sub_cells=8,                              # quadrature points per rank cell
    p_t=0.90,                                 # body/tail junction
    rho_LW=0.304,                             # [V-fit, tuned M2(a)] SCF 2022 joint profile, converged 131k panel (retirees, group returns)
    rho_AW=0.35,                              # [D] age score vs. wealth score
    theta_cap=1.0,                            # [D] Capital role if r*W >= theta*L
    n0_shrink=20,                             # [D] key shrinkage prior count
    # ---- labor income and wealth marginals (US 2020s calibration, §3.5 table) ----
    sigma_L=0.739, alpha_L=1.50,              # [V-fit, tuned M2(a)]; alpha_L held at its plausibility floor 1.5 [R] (finding F-3)
    sigma_w=1.891, alpha_w=1.484, p0=0.332,   # [V-fit, tuned M2(a)] Fed DFA 2026Q2, exact integrals (finding F-2)
    beta_wy=5.0,                              # [V] W/Y ~ 500% (Piketty-Zucman 2010s)
    # ---- tax engine (§3.5) ----
    eti=0.25, eti_top=0.40,                   # [V] SSG midpoint; [R] top vigintile
    # ---- wealth dynamics (§3.5 v0.3) ----
    s0=np.array([0.00, 0.06, 0.15, 0.25, 0.35]),      # [V/R] base saving rates; top 1% ~35%, bottom 90% ~0 (Saez-Zucman)
    beta_p=0.06,                              # [D] pension crowd-out on B50/M40 saving per unit pens_gen
    beta_lev=0.06,                            # [D] high-LTV / interest-only norms displace B50/M40 equity-building saving
    portfolio=dict(                           # [R] gross-asset shares: housing h, equity e, bonds b; mortgage m (of gross)
        h=np.array([0.70, 0.55, 0.30, 0.15, 0.08]),
        e=np.array([0.05, 0.15, 0.40, 0.65, 0.80]),
        b=np.array([0.25, 0.30, 0.30, 0.20, 0.12]),
        m=np.array([0.45, 0.20, 0.08, 0.03, 0.01]),
    ),
    r_H=0.03, r_E=0.09, r_B=0.01, r_M=0.04,   # [R] real returns: rent yield, equity incl. retained earnings (DINA-style; tuned M2(a)), bonds, mortgage
    mu=np.array([0.0, 0.003, 0.01, 0.05, 0.10]),       # [D, tuned M2(a) P1 for ECO-147 speed; levels in P5] boundary exchange rates
    mortality=np.array([0.008, 0.010, 0.013, 0.016, 0.018]),   # [D] annual deaths share by group (older at top)
    # ---- demographics (§3.9) ----
    ages=101,                                 # 0..100+
    sex_ratio=1.05,                           # [R] male births per female birth
    e0_min=30.0, e0_max=82.0, k_e=0.9, y_ref=1.0,     # [D] Preston curve (y_pc relative to 1955 world mean)
    tfr_min=1.6, tfr_max=7.5, y_mid=2.0, s_f=0.45,    # [D] TFR logistic; s_f set so x4 income takes TFR 6 -> <2.5 (ECO-083)
    tfr_bounds=(1.0, 7.5),
    fert_shape_5y=np.array([0.08, 0.25, 0.30, 0.20, 0.11, 0.05, 0.01]),   # [R] ages 15-19 ... 45-49
)

# Archetype overrides (§5, prototype README §3). D is reserved for WS-08b M2(d).
ARCHETYPES = dict(
    A=dict(),                                                     # advanced market (US-like calibration)
    B=dict(state_own=0.8, price_controls=0.6, corruption=0.4),   # planned
    C=dict(sigma_w=1.240, alpha_w=1.566, p0=0.314, beta_wy=3.0),  # developing (WIR2022 Algeria wealth fit, exact)
)

# Wealth-share calibration points (§3.5 table, all [V])
WEALTH_TARGETS = dict(
    US_DFA_2026=dict(top10=0.689, top1=0.325, top01=0.150, bot50=0.023),
    ALGERIA_WIR2022=dict(top10=0.570, top1=0.248, bot50=0.059),
    NL_OECD2015=dict(top10=0.60, top1=0.24),
    BE_HFCS2014=dict(top10=0.435, top1=0.12),
)
SCF_2022 = np.array([129.7, 218.7, 385.4, 636.8, 1264.7, 6629.6]) / 1063.7

# ======================= P2: single-polity closed economy (§3.1–3.8) =======================
SECTORS = ("ag", "ind", "svc", "def", "space")
CAPPED = np.array([False, False, False, True, True])          # demand-capped sectors (§3.1)

P2 = dict(
    # production (§3.1)
    cap_share=np.array([0.30, 0.35, 0.30, 0.35, 0.40]),       # [R/D] start capital shares (normalized CES)
    sigma_ces=0.6,                                            # [D] (§3.1 decision 1)
    delta=np.array([0.05, 0.05, 0.05, 0.07, 0.07]),           # [R/D] annual depreciation
    phi_pub=0.08,                                             # [R] public-capital elasticity
    k_y0=2.8,                                                 # [R] start K/Y
    g_front=0.018,                                            # [R] frontier labor-augmenting growth
    g_ag_extra=0.01,                                          # [R] faster agricultural productivity growth
    theta_conv=0.02,                                          # [R] conditional convergence rate
    beta_inf=0.10, pi_thr=0.08,                               # [D] inflation drag on tech growth (§3.1)
    i0=0.20, beta_r=0.5, chi_crowd=0.3,                       # [D] investment rate
    engel=0.5,                                                # [R] food expenditure share elasticity −0.5
    lam_L=0.10,                                               # [D] annual sector reallocation
    c_conv=0.30, t_conv=12,                                   # [D] industrial conversion loss and months
    # demand (§3.2)
    rho_g=0.95, psi=0.5, mpc=0.6,                             # [D]; aggregate MPC until the P3 panel coupling
    m_G=np.array([0.8, 1.5, 1.5]),                            # [R] multiplier by regime (E, R, C)
    mu_d=np.array([0.003, -0.025, -0.06]),                    # [D] regime shift of the gap target
    beta_okun=2.0, u_star=0.05,                               # [R]
    # shocks (§3.3)
    rho_z=0.98, sd_z=0.003,                                   # [R/D] monthly TFP AR(1); stationary sd ≈ 1.5%
    sd_d=0.0047,                                              # [D] monthly demand innovation; stationary gap sd ≈ 1.5%
    rho_c=0.85, sd_c=0.0053, nu_c=4,                          # [D] cost-push AR(1), Student-t innovations; stationary sd ≈ 1 pp
    lam_w=0.3, rho_gw=0.3, rho_f=0.9,                         # [D] world factor loading (v0.4), commodity correlation, AR
    regime_P=np.array([[0.988, 0.012, 0.000],                 # [D] monthly E/R/C transitions (§3.3)
                       [0.080, 0.890, 0.030],
                       [0.000, 0.120, 0.880]]),
    k_S=1.0, p_ER_cap=0.10,                                   # [D] stress raises E→R
    # prices and money (§3.4)
    kappa=0.15, pi_star=0.02, lam_e=1 / 12,                   # [R/D] Phillips slope; expectation memory ≈ 1 year
    lam_e_hi=0.5, lam_e_slope=0.5,                            # [D, tuned M2(a)] memory shortens under high inflation (indexation)
    cagan_a=0.5, m0=0.08,                                     # [R] Cagan semi-elasticity in YEARS (spec's 4 was wrong units, F-10); base money/GDP
    r_star=0.02, taylor_pi=0.5, taylor_y=0.5, rho_i=0.93, i_zlb=0.0,   # [R] Taylor 1993; smoothing
    # bonds and credibility (§3.7)
    tp0=0.01, beta_d=0.03, beta_def=0.25, S_max=0.25, k_spread=4.0,   # k tuned M2(a) (F-13); beta_d acts on d − d_ref (F-12)
    gamma_f=0.4, beta_v=0.5, omega=0.3,
    y_floor=0.0, sd_rp=0.0015, recovery=0.4,
    maturity=6.0, b_cap=0.01, gamma_s=0.05,                   # [R/D] average maturity (yr); market absorption
    hl_up=5.0, hl_down=1.0, hl_stab=0.5,                      # [D] credibility half-lives; fast rise during a credible stabilization (F-11)
    rating_pd=np.array([0.0005, 0.0015, 0.004, 0.01, 0.03, 0.08]),   # [D] AAA..B upper default-probability bounds; above = CCC
    # budget (§3.6); shares of GDP at enactment
    lab_share=0.65, cons_share=0.60,
    c_leak=0.4, overhang_leak=0.05, overhang_release=1 / 3, pc_release=0.2,   # §3.6, §3.12 [D] (F-28)
    shadow_coef=dict(sh0=0.02, beta_T=0.2, beta_R=0.1, beta_c=0.5, beta_E=0.03),   # §3.5 [D]; P3 (F-26)
    pension_repl=0.40, benefit_rate=0.40, participation=0.65,
    bohn_rho=0.03, d_ref=0.60,                                # [R] AI fiscal reaction
    reserve_floor_months=1.0, max_yield=0.20,
    bail_rate=0.05, ci_scale=0.15,
)

# Archetype starting conditions and policy (WS-04 owns CBI; these are stub values)
ARCH_P2 = dict(
    A=dict(y_shares=np.array([0.06, 0.36, 0.50, 0.075, 0.005]), d0=0.60, i_eff0=0.025, cbi=0.8, d_lim=2.2, y_pc0=2.0,
           tax=dict(lab=0.18, payroll=0.04, corp=0.20, vat=0.05), disc=dict(defense=0.10, other=0.08),
           pop0=165.0, tfr0=3.5, A0_gap=0.0, corruption=0.1, state_own=0.1, regulation=0.3, price_controls=0.0),
    B=dict(y_shares=np.array([0.25, 0.42, 0.20, 0.12, 0.01]), d0=0.20, i_eff0=0.03, cbi=0.0, d_lim=0.6, y_pc0=0.8,
           tax=dict(lab=0.10, payroll=0.02, corp=0.60, vat=0.10), disc=dict(defense=0.12, other=0.14),
           pop0=195.0, tfr0=2.8, A0_gap=-0.8, corruption=0.4, state_own=0.8, regulation=0.8, price_controls=0.6,
           invest_directive=0.28),
    C=dict(y_shares=np.array([0.45, 0.20, 0.33, 0.02, 0.0]), d0=0.30, i_eff0=0.04, cbi=0.3, d_lim=0.9, y_pc0=0.3,
           tax=dict(lab=0.06, payroll=0.01, corp=0.15, vat=0.06), disc=dict(defense=0.03, other=0.07),
           pop0=400.0, tfr0=5.9, A0_gap=-1.8, corruption=0.3, state_own=0.3, regulation=0.5, price_controls=0.0),
)
