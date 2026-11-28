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
