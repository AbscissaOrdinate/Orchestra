"""Every [D] constant of WS-04 §4 (v0.4, plus the v0.8 block at the end) in one dict. Scenarios override keys with P | {...}.

Values marked 'tuned M2(c)' differ from the spec; FINDINGS.md says why.
"""

P = dict(
    # §4.4 utility
    tau_E=36.0,          # EMA months for adapted levels
    kappa_adapt=0.7,     # share of a level that adapts away
    u_s=0.15,            # approval scale: A = tanh(U / u_s); tuned M2(c) from 0.10 (G-12)
    beta_public=2.0,     # β_f default
    omega=0.03,          # ideology weight per salient axis
    r_ind=0.5,           # ideology indifference radius
    lam_line=0.05,       # service factions' line interest on defense spend
    w_war=0.01,          # war burden weight (military factions ×2)
    prv_form="saturating",  # 'linear' (spec v0.4) | 'saturating' (tuned M2(c), G-1)
    prv_max=0.5,         # saturation level for prv_form='saturating' (tuned M2(c), G-1)
    prv_half=10.0,       # half-saturation of rents/(W·y) (tuned M2(c), G-1)
    # §4.2 drift
    delta_drift=0.002,
    drift_opposition_only=True,   # G-5
    drift_cap=0.5,                # G-11
    # §4.5 coalition, elections, succession
    lam_join=-0.1, lam_leave=-0.3, leave_ticks=3,
    k_e=3.0, b_e=0.5, sigma_e=0.04,
    mu_hereditary=300.0,
    # §4.6 legitimacy, unrest, corruption
    tau_L=24.0, tau_R=6.0, tau_K=36.0, tau_perf=60.0,
    psi_cap=0.6, c_leak=0.4,
    # coup logit ℓ = c0 + cL·(−Λ) + cK·κ + cR·R + cLg·(1−L) + cH·H − cX·χ + crisis
    c0=-10.0, cL=3.0, cK=6.0, cR=2.0, cLg=2.0, cH=0.5, cX=4.0,   # tuned M2(c): c0 −8.5→−10, cK 2→6, cX 2→4 (G-14)
    oli_scale=False,     # G-24 candidate (off in the tuned baseline)
    freeze_seats=True,   # legislature control frozen between elections (G-4)
    c_praetorian=0.0,    # extra logit for coercive coalition members under a praetorian law (G-2 candidate)
    honeymoon=0.3,       # grievance bonus for successful plotters/revolutionaries, decays τ=24 (G-6)
    purge_blocks=True,   # purged factions cannot plot for 24 ticks; purge grievance does not stack (G-10)
    tau_H=120.0, coup_gamma=1.5, coup_civil=0.8,   # coup_civil tuned M2(c) 0.3→0.8 (G-14)
    # revolution logit
    r0=-9.2, rR=6.0, rLg=2.0, rK=3.0,   # r0 tuned M2(c) −9.0→−9.2
    # §4.7 political capital
    pc_base=4.0, pc_cap=100.0,
    # §4.9 reform
    v0_reform=0.08, k_reform=3.0, w_clout_reform=0.1, reform_eps=0.01,   # reform_eps: G-17
    # v0.5 G-13: junta fatigue (officer-corps factionalization) and negotiated extrication
    fat_c=0.0, tau_fat=60.0,                   # coup logit + fat_c·(1 − exp(−age/τ)) for presets with fatigue
    ext_0=-8.5, ext_age=2.0, ext_perf=1.5, ext_L=1.0,   # extrication logit; target = preset's extrication
    # v0.5 G-16: concession (survival) term, expected-executive term, convex transition risk, counterswing
    k_surv=0.5,          # ΔU^ref += k_surv·1[f∈C]·(annual irregular-exit hazard now − under the target)
    sigma_win=0.10,      # uncertainty of the incumbent's expected vote under the target rules
    D_g=0.7,             # transition shift ln(1 + (D/D_g)²): convex in D, so gradual steps are cheaper
    tau_cons=60.0,       # consolidation window after a transition: shift decays exp(−t/τ); coups restore the old rules
    # §4.8 Unity
    unity_L=0.05, unity_R=0.1, unity_pull=0.001,
    # §4.12 macro tier
    macro_sigma=0.02, macro_tau=12.0, macro_s0=0.2, macro_coup_k=0.0, macro_success=0.5,
    # stub economy
    g_mean=0.03, g_sd=0.02, g_rho=0.98, infl_mean=0.04, infl_sd=0.02,
    u_mean=0.06, invest_gain=0.01, unrest_drag=0.10,
    # M2(a) adapter (econ_m2a.py), all [D]: investment-rate change per unit of sentiment, demand loss per unit of
    # unrest, pension/benefit cover at the preset's transfer line, capital-loss pass-through, and the cap on the
    # inflation loss as a share of disposable income (binds above ≈ 17% inflation for the most nominal-heavy key)
    m2a_invest_gain=0.02, m2a_unrest_drag=0.10, m2a_pension_cover=0.5, m2a_benefit_cover=0.3,
    m2a_capital_loss=0.3, m2a_loss_cap=0.9,
    # ---------------- v0.8 (P-04-R2–R4, R7–R9, R11; POAM #291) ----------------
    # §4.4 ideology (Ω per faction is content: presets.OMEGA), sound money, media exposure
    kappa_y=0.02, kappa_pi=0.5,          # snd_f = −κ_y·Δ12(spread)/100 bp − κ_π·max(0, π − π̄)
    k_U=0.01, k_L=0.02, k_cap_med=0.15,  # exposure: outrage, legitimacy, corruption capacity per α_med
    # §4.3a window, climate, drift
    tau_O=240.0, w0=0.35, k1=2.0, k2=3.0, k3=0.5, tau_Z=24.0, delta_O=0.001, delta_P=0.003, age_dcap=360.0,
    overton=True,                        # False: v0.7 drift only (regression)
    gap_trend=False, tau_trend=240.0, trend0=0.03,   # G-36 candidate (off = spec-literal): subtract the expected trend
                                         # growth over the EMA lag from ln Y − ln Ē120[Y]; trend0 seeds the growth EMA
    # §4.14 blocs and agency
    d_b=0.4, m0=0.716,                   # m0 calibrated so mean M over S1 is 1 (#291: 1/1.396 at m0 = 1, seed 1, 50 runs)
    leave_q=0.2,                         # departure threshold −0.3 − leave_q·(Q_C − 0.5)
    campaign=0.5,                        # cmp_f coefficient
    nc_Q=0.5, nc_L=0.02,                 # constructive no-confidence: cohesion floor, legitimacy cost
    nc_better=True, nc_cooldown=12,      # G-35 candidate stabilizer (spec-literal: False, 0): the alternative must be
                                         # more cohesive than C, and no motion within 12 months of a government forming
    negmaj_logit=0.4054651081081644,     # ln 1.5
    negmaj_pc=0.5,                       # PC income × 0.5 under a negative majority
    demand_lam=-0.1,                     # factions with Λ < −0.1 post a demand
    ai_rents=False,                      # §3.6 responsiveness: rent shares = normalized claims (AI/Advisor; GOV-082)
    force_Q=None,                        # S12: force every bloc's cohesion (test override)
    # §4.15 autonomy, corporate stake, morale
    autonomy=True,                       # False: α ≡ 0 (v0.7 regression)
    alpha_cap=0.8, alpha_clergy=0.3, alpha_leg=0.3, alpha_reg=0.3,
    kappa_W=0.05, kappa_A=0.05, kappa_B=0.02, nu_jud=-0.05, tau_M=24.0, coup_corp=3.0,
    budget_cut_morale=0.05,              # a budget moves morale only if it cuts B_i by more than 5%
    # §3.4 gate: ethics half-width h for every axis (§6.1 gives no values: prototype default [D]); discretion band
    ethics_h=1.0, pc_per_gdp_supp=5.0, pc_law_step=10.0,
    # §3.7 notification bands
    nb_unrest=(0.3, 0.6), nb_unrest_rearm=0.05, nb_legit=(0.4, 0.25), nb_legit_rearm=0.05,
    nb_coup=(0.05, 0.20), nb_rev=(0.02, 0.10), nb_rearm_mult=0.8,
    nb_fragile_Q=0.35, nb_fragile_rearm=0.40, nb_mob=1.2, nb_mob_rearm=1.1,
)
