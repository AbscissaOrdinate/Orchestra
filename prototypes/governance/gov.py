"""WS-04 v0.8 §4 as a NumPy model, vectorized over runs (leading axis R).

Gov(...).run(T) advances econ stub + governance one month per tick and records per-tick metrics.
Equation references are to docs/specs/WS-04-governance.md (v0.8). Prototype-only simplifications:
  * lobbies (§4.11) and foreign terms are off (no WS-06 stub beyond war burden);
  * one polity per run; coalition-based control mixes use the previous tick's c⁻ (FINDINGS G-3);
  * the neutral player script keeps the coalition and re-forms it greedily only when it falls below θ;
  * "Λ as if joined" in every formation check is the current Λ (A for non-members), as in v0.5–v0.7;
  * `labor_militancy` is computed and recorded but no economy consumes it.
v0.8 (POAM #291): 15 factions with salience, climate-driven Overton drift, autonomy and the clout pool, career
judiciary, morale, media exposure, sound money, opposition blocs and faction agency, `gate_orders`/`gate_preview`
(GOV-100) and the `gov.*` notification kinds as per-tick flags (`g.notes`).
"""
import numpy as np
import presets as Pr
import stubs as St
from params import P as P_DEFAULT

SIG0 = {"VeryLow": -0.4, "Low": -0.2, "Medium": 0.0, "High": 0.2, "VeryHigh": 0.4}
L0 = {"VeryLow": 0.20, "Low": 0.35, "Medium": 0.50, "High": 0.65, "VeryHigh": 0.80}
BANDS_ECO = ("fiscal_crisis", "debt_critical", "hyperinflation", "shortages")   # §3.2 item 7: the bands Z reads
LAWS = ["judicial", "press", "assembly", "intsec_law", "civmil", "religion", "conscription", "nuclear_law", "women"]
TAXES = ["top_rate", "vat"]
SCOPE = dict(budget=Pr.VB, law=Pr.VL, regulation=Pr.VL, supplemental=0, spoils=0)
GATE_CODES = ["Allowed", "Unconstitutional", "Veto", "NoPoliticalCapital", "OutOfBand", "InvalidTarget"]
NCODE = 2 * (Pr.NA + 1)        # demand items: (axis 0..7 or the defense line 8) × direction


def make_table(presets):
    """Stack preset dicts into arrays indexed by preset id."""
    T = dict(names=[p["name"] for p in presets])
    T["W"] = np.stack([p["W"] for p in presets]); T["veto"] = np.stack([p["veto"] for p in presets])
    T["lam"] = np.stack([p["lam"] for p in presets]); T["tau"] = np.stack([p["tau"] for p in presets])
    T["rho"] = np.array([p["rho"] for p in presets]); T["theta"] = np.array([p["theta"] for p in presets])
    T["theta_r"] = np.array([p["theta_r"] for p in presets])
    T["v"] = np.stack([Pr.franchise_v(p["franchise"]) for p in presets])
    kind = {"elected": 0, "hereditary": 1, "appointed": 2}
    T["succ"] = np.array([kind[p["succ"][0]] for p in presets])
    T["period"] = np.array([p["succ"][1] if p["succ"][0] == "elected" else 0 for p in presets], float)
    T["phi"] = np.array([p["succ"][2] if p["succ"][0] == "elected" else 0.0 for p in presets])
    T["mu"] = np.array([p["succ"][1] if p["succ"][0] == "appointed" else 300.0 for p in presets], float)
    T["wm"] = np.array([p["succ"][2] if p["succ"][0] == "appointed" else 3.0 for p in presets])
    T["legit"] = np.stack([p["legit"] for p in presets]); T["cbi"] = np.array([p["cbi"] for p in presets])
    T["decree"] = np.array([p["decree"] for p in presets]); T["x"] = np.stack([p["x"] for p in presets])
    T["coup"] = np.array([Pr.PIDX.get(p["coup"], 0) for p in presets])
    T["early"] = np.array([p.get("early", True) for p in presets])
    T["disc"] = np.array([p.get("discipline", 0.0) for p in presets])
    T["fatigue"] = np.array([p.get("fatigue", False) for p in presets], float)
    T["extr"] = np.array([Pr.PIDX.get(p.get("extrication") or "", -1) for p in presets])
    T["iota"] = np.array([p.get("iota", 0.0) for p in presets])                       # v0.8 career judiciary
    return T


class Gov:
    def __init__(self, preset_ids, seed=1, P=None, presets=None, band="Medium", top10=None,
                 policy=None, war=None, record_A=False, econ=None):
        self.P = P_DEFAULT | (P or {})
        self.presets = presets or Pr.PRESETS
        self.T = make_table(self.presets)
        self.n = n = len(preset_ids)
        ss = np.random.SeedSequence(seed).spawn(10)          # spawn(10)[:9] == spawn(9): v0.4 streams unchanged
        (self.rg_econ, self.rg_elec, self.rg_succ, self.rg_coup, self.rg_coupres, self.rg_rev, self.rg_revres,
         self.rg_ref, self.rg_macro, self.rg_ext) = (np.random.Generator(np.random.PCG64(s)) for s in ss)
        # econ: None = stub; a callable (n, rng, P) -> object with the stub's interface (e.g. econ_m2a.EconM2a)
        self.econ = St.Econ(n, self.rg_econ, self.P, top10) if econ is None else econ(n, self.rg_econ, self.P)
        self.policy, self.war = policy, war
        self.record_A = record_A
        # content views (tests may override: v0.7 regression uses s = 1 and Ω = 0.03·n)
        self.sal, self.omega = Pr.SAL.copy(), Pr.OMEGA.copy()
        self.pid = np.array(preset_ids, int)
        self.x = self.T["x"][self.pid].copy()
        self.K = self.x[:, Pr.IX["spoils"]].copy()
        self.active = np.ones((n, Pr.NF), bool); self.active[:, Pr.DISARM] = False
        self.C = np.zeros((n, Pr.NF), bool)
        self.leave = np.zeros((n, Pr.NF), int)
        self.ideal = np.broadcast_to(Pr.IDEAL0, (n, Pr.NF, Pr.NA)).copy()
        self.grv = np.zeros((n, Pr.NF)); self.purge = np.zeros((n, Pr.NF))
        self.L = np.full(n, L0[band]); self.R = np.zeros(n); self.H = np.zeros(n); self.age = np.full(n, 240.0)
        self.PC = np.full(n, 50.0)
        self.crisis = np.zeros(n, bool); self.window = np.zeros(n); self.trans = np.zeros(n); self.transD = np.zeros(n)
        self.decree_t = np.zeros(n); self.decreeD = np.zeros(n)
        self.cons_t = np.full(n, np.inf); self.consD = np.zeros(n); self.prev_pid = self.pid.copy()   # G-16 counterswing
        self.unity = np.zeros(n); self.war_months = np.zeros(n)
        self.elec_timer = np.ceil(self.rg_elec.uniform(0, 1, n) * np.maximum(self.T["period"][self.pid], 1))
        self.on_schedule = np.ones(n, bool)
        self.reform = None
        self.out = dict(invest=np.zeros(n), unrest=np.zeros(n), capital_loss=np.zeros(n), output_loss=np.zeros(n))
        self.morale = np.zeros((n, Pr.NI))                   # v0.8 §4.15 institutional morale M_i
        self.d_spread = np.zeros(n); self.spread_hist = None; self.Z = np.zeros(n)
        self.negmaj = np.zeros(n, bool); self.M = np.full(n, 0.5 * self.P["m0"])
        self.gov_age = np.full(n, 240.0)                     # months since the government formed (G-35 cool-down)
        self._ev = {}
        self.t = 0
        # first econ tick and settle the start state (§4.12): coalition, EMAs, baseline shift to Σ0
        self.e = self.econ.step(0, self.x, self.K, self.out)
        self.cminus = np.full((n, Pr.NF), 1.0 / Pr.NF)
        self.q_lag = None
        for _ in range(3):
            self.power()
            if not self.C.any():
                self.C = self.form_coalition(np.arange(n), seed_f=self.cminus.argmax(1))
        act = self.active.copy(); self.active[:] = True
        self.power()
        self.axes()
        t0 = self.terms()
        self.active = act
        self.ema_pub, self.ema_prv = t0["pub"].copy(), t0["prv"].copy()
        self.ema_def = self.e["defense"].copy()
        self.g_bar, self.pi_bar, self.u_bar = self.e["growth"].copy(), self.e["infl"].copy(), self.e["unemp"].copy()
        self.b0 = -(1 - self.P["kappa_adapt"]) * t0["pub"]
        for _ in range(2):                                   # v0.8: α_eff reads coalition support, so settle twice
            self.power()
            self.b = self.b0
            U0 = self.utility(t0, adapt=False)
            self.b = self.b0 + shift_to_sigma(U0, self.c * self.active, SIG0[band], self.P["u_s"])[:, None]
            self.A = np.tanh(self.utility(t0, adapt=False) / self.P["u_s"]); self.Lam = self.A.copy()
            self.s = (1 + self.Lam) / 2
        # v0.8 state that needs the settled start: window, climate EMAs, blocs, agenda
        self.axes()
        self.o = self.p.copy(); self.w = np.full(n, self.P["w0"])
        self.ema_mat12 = t0["mat_raw"].copy(); self.ema_Y120 = self.yf.copy()
        self.ema_dlnY = np.full_like(self.yf, self.P["trend0"] / 12); self.yf_prev = self.yf.copy()
        if self.P["gap_trend"]:                              # start on the trend path: Ē120 lags Y by the trend
            self.ema_Y120 = self.yf / (1 + self.ema_dlnY * 119)
        self.g_f = np.zeros((n, Pr.NF)); self.g_pol = np.zeros(n)
        self.blocs()
        self.demands(); self.top_prev = self.top.copy()
        self._armed = {}
        self.notes = {}
        self.rec = {}

    # ---------- §4.15 autonomy (P-04-R7)
    def autonomy(self, x=None, pid=None):
        """(base α, effective α) per institution (R, I) from laws, K, φ and L; party-state subordination."""
        x = self.x if x is None else x
        pid = self.pid if pid is None else pid
        a = base_alpha(self.P, self.T, pid, x, self.K, self.L)
        if not self.P["autonomy"]:
            return a * 0, a * 0
        c, s = getattr(self, "c", None), getattr(self, "s", None)
        if c is None or s is None:
            sC = np.zeros(self.n)
        else:
            w = self.C * c
            sC = (w * s).sum(1) / np.maximum(w.sum(1), 1e-12)
        eff = a * (1 - self.T["disc"][pid] * sC)[:, None]
        eff[:, Pr.EXE] = 0
        return a, np.minimum(eff, self.P["alpha_cap"])

    # ---------- §4.2 membership, control, clout
    def membership(self):
        a = Pr.AFF[None] * self.active[:, :, None]
        for f in (Pr.NAVY, Pr.AERO):               # inactive services fold into Military
            a[:, Pr.ARMY] += Pr.AFF[f][None] * (~self.active[:, f])[:, None]
        return a / np.maximum(1.0, a.sum(1, keepdims=True))

    def power(self):
        T, e, pid = self.T, self.e, self.pid
        self.alpha_base, self.alpha = self.autonomy()
        m = self.m = self.membership()
        mp = m * e["pop"][None, None]                       # (R, F, K)
        y, wl = e["y"], e["wealth"]
        v = T["v"][pid]
        basis = np.zeros((self.n, Pr.NF, Pr.NI))
        votes = (mp * v[:, None]).sum(2)
        if self.P.get("freeze_seats", True):
            if getattr(self, "seats", None) is None:
                self.seats = votes.copy()
            el = T["succ"][pid] == 0
            basis[:, :, Pr.LEG] = np.where(el[:, None], self.seats, votes)
        else:
            basis[:, :, Pr.LEG] = votes
        self.votes = votes
        pub = (Pr.KR == Pr.PUBLIC)
        b_bur = (mp * (y * pub)[:, None]).sum(2); b_bur[:, Pr.MILITARY] = 0
        b_med = (mp * (y * ((Pr.KB >= 10) & (Pr.KS == 2)))[:, None]).sum(2)
        b_ind = (mp * (y * ((Pr.KR == Pr.CAPITAL) & np.isin(Pr.KS, [1, 3, 4])))[:, None]).sum(2)
        b_oli = (mp * (wl * (Pr.KB >= 18))[:, None]).sum(2)
        il = self.x[:, Pr.IX["intsec_law"]] if self.P.get("intsec_coercion", True) else None
        coer = St.personnel(self.n, il) * self.active * np.where(self.purge > 0, 0.5, 1.0)
        for f in (Pr.NAVY, Pr.AERO):
            coer[:, Pr.ARMY] += St.personnel(self.n)[:, f] * (~self.active[:, f])
        b_clg = np.zeros((self.n, Pr.NF)); b_clg[:, Pr.TRAD] = self.active[:, Pr.TRAD]
        b_reg = (mp * (1 + Pr.RURAL_OVERWEIGHT * (Pr.KS == 0))[None, None]).sum(2)   # Territorial rule (v0.5)
        empty = ~self.C.any(1, keepdims=True)
        coal_n = norm_rows(np.where(empty, self.cminus, self.C * self.cminus))   # caretaker basis when there is no government
        phi = T["phi"][pid][:, None]
        q = np.zeros_like(basis)
        q[:, :, Pr.LEG] = phi * norm_rows(basis[:, :, Pr.LEG]) + (1 - phi) * coal_n
        q[:, :, Pr.BUR] = (1 - self.K[:, None]) * norm_rows(b_bur) + self.K[:, None] * coal_n
        press = self.x[:, Pr.IX["press"]][:, None]
        q[:, :, Pr.MED] = np.where(press < 0.5, norm_rows(b_med), np.where(press < 1.5, 0.5 * norm_rows(b_med) + 0.5 * coal_n, coal_n))
        q[:, :, Pr.IND] = norm_rows(b_ind); q[:, :, Pr.OLI] = norm_rows(b_oli)
        q[:, :, Pr.SEC] = norm_rows(coer); q[:, :, Pr.CLG] = norm_rows(b_clg)
        q[:, :, Pr.REG] = phi * norm_rows(b_reg) + (1 - phi) * coal_n            # unfair elections: regional posts by patronage
        # judiciary (v0.8 P-04-R8): (1 − ι)·Lagged{exec} + ι·J, J = Keys{Public non-military, by income}; captured → J mixed
        # toward the coalition by (1 − α_jud)
        lag = self.q_lag if self.q_lag is not None else coal_n
        J = norm_rows(b_bur)
        a_j = self.alpha[:, Pr.JUD][:, None]
        J = np.where((self.x[:, Pr.IX["judicial"]] < 0.5)[:, None], a_j * J + (1 - a_j) * coal_n, J)
        iota = T["iota"][pid][:, None]
        q[:, :, Pr.JUD] = (1 - iota) * lag + iota * J
        qs = q.sum(1, keepdims=True)                          # a mix can lose mass when one basis is empty: renormalize
        q = q / np.where(qs > 1e-12, qs, 1.0)
        W = T["W"][pid].copy()
        if self.P.get("oli_scale", False):                     # G-24 candidate: oligarchs' weight follows wealth concentration
            top = (e["pop"] * wl * (Pr.KB >= 18)).sum(1) / np.maximum((e["pop"] * wl).sum(1), 1e-12)
            W[:, Pr.OLI] *= top / 0.5
            W = W / W.sum(1, keepdims=True)
        has = q.sum(1) > 1e-12                                # (R, I): institutions with controllers
        has[:, Pr.EXE] = True
        W = W * has; W = W / W.sum(1, keepdims=True)
        Wt = W * (1 - self.alpha); Wt = Wt / Wt.sum(1, keepdims=True)   # v0.8 clout pool W̃ (§4.2, GOV-111)
        wne = Wt.copy(); wne[:, Pr.EXE] = 0
        cminus = (q * wne[:, None]).sum(2) / np.maximum(wne.sum(1, keepdims=True), 1e-12)
        q[:, :, Pr.EXE] = norm_rows(np.where(empty, cminus, self.C * cminus))   # caretaker executive when C is empty (G-23)
        self.cminus, self.q, self.Weff, self.Wt = cminus, q, W, Wt
        self.c = (q * Wt[:, None]).sum(2)
        self.kappa = q[:, :, Pr.SEC]
        self.cv = norm_rows(votes)
        jud_tau = np.where(self.x[:, Pr.IX["judicial"]] >= 0.5, 120.0, 12.0)[:, None]
        self.q_lag = norm_rows(lag + (q[:, :, Pr.EXE] - lag) / jud_tau)
        self.S_share = (e["pop"][None] * v).sum(1)
        self.W_people = T["rho"][pid] * self.S_share

    # ---------- §4.3 axes
    def axes(self):
        self.p = axes_of(self, self.x)

    # ---------- §4.4 utility terms
    def terms(self):
        P, e = self.P, self.e
        mp = self.m * e["pop"][None, None]
        core = mp * e["y"][:, None]
        wcore = core / np.maximum(core.sum(2, keepdims=True), 1e-300)
        self.wcore = wcore
        self.h = mp.sum(2)
        self.yf = np.where(self.h > 1e-12, np.maximum((wcore * e["y"][:, None]).sum(2), 1e-9), 1.0)
        mat_raw = (wcore * e["g12"][:, None]).sum(2)
        mat = mat_raw * Pr.MAT_SCALE[None]                             # v0.8 `mat_scale` (GOV-019)
        pub = P["beta_public"] * e["G_pc"][:, None] / self.yf
        kC = self.C * self.c
        kC = kC / np.maximum(kC.sum(1, keepdims=True), 1e-12)
        r_alloc = getattr(self, "r_alloc", None)
        share = kC if r_alloc is None else r_alloc
        ratio = self.C * e["rents"][:, None] * np.where(kC > 0, share / np.maximum(kC, 1e-12), 0) / (
            np.maximum(self.W_people, 1e-4)[:, None] * self.yf)
        prv = ratio if P["prv_form"] == "linear" else P["prv_max"] * ratio / (P["prv_half"] + ratio)
        self.ide_axis = ideology_axes(self.p, self.ideal, self.sal, self.omega, P["r_ind"])   # (R, F, A) labeled terms
        ide = self.ide_axis.sum(2)
        lin = np.zeros_like(mat)
        if hasattr(self, "ema_def"):
            lin[:, Pr.MILITARY] = P["lam_line"] * np.log(np.maximum(e["defense"], 1e-9) / self.ema_def)[:, None]
        war = np.zeros_like(mat)
        if self.war is not None:
            burden = self.war(self.t)
            at_war = burden > 0
            self.war_months = np.where(at_war, self.war_months + 1, 0)
            mult = np.ones(Pr.NF); mult[Pr.MILITARY] = 2.0
            war = (-P["w_war"] * burden * mult)[None] + (0.05 * np.exp(-self.war_months / 6) * at_war)[:, None]
            war = np.broadcast_to(war, mat.shape)
        # v0.8 sound money (GOV-019): two labeled terms for `sound_money` factions
        pi_bar = getattr(self, "pi_bar", e["infl"])
        snd_y = -P["kappa_y"] * self.d_spread / 0.01
        snd_pi = -P["kappa_pi"] * np.maximum(0, e["infl"] - pi_bar)
        snd = Pr.SOUND_MONEY[None] * (snd_y + snd_pi)[:, None]
        # v0.8 media exposure (GOV-039): outrage for non-coalition factions
        self.x_exp = exposure(self.alpha[:, Pr.MED], e["rents"], e["Ybar"])
        expo = -P["k_U"] * self.x_exp[:, None] * ~self.C
        return dict(mat=mat, mat_raw=mat_raw, pub=pub, prv=prv, ide=ide, lin=lin, war=war, snd=snd, exp=expo,
                    snd_y=snd_y, snd_pi=snd_pi)

    def utility(self, t, adapt=True):
        k = self.P["kappa_adapt"]
        pubA = t["pub"] - k * (self.ema_pub if adapt else t["pub"])
        prvA = t["prv"] - k * (self.ema_prv if adapt else t["prv"])
        self.prvA = prvA
        return (t["mat"] + pubA + prvA + t["ide"] + t["lin"] + t["war"] + t["snd"] + t["exp"] + self.grv
                + getattr(self, "b", 0.0))

    # ---------- §4.14 blocs and agency (v0.8)
    def tilde(self):
        """ĩ_fa: the ideal on f's salient axes, current policy elsewhere (R, F, A)."""
        return np.where(self.sal[None] > 0, self.ideal, self.p[:, None, :])

    def blocs(self, blab=None):
        """Partition (C one bloc, the opposition by average linkage), bloc statistics, pivotal members, mobilization,
        N_eff, divided government and the negative majority (§4.14). blab: a partition to evaluate instead."""
        P, T, F = self.P, self.T, Pr.NF
        it = self.tilde()
        self.it = it
        if blab is None:
            d = pair_dist(it, self.sal)
            opp = self.active & ~self.C
            lab = opposition_blocs(d, opp, P["d_b"])
            blab = np.where(self.C & self.active, F, lab)
        self.blab = blab
        st = bloc_stats(blab, self.cminus, it, self.sal, self.A, F + 1)
        sigma, Q, AB, cnt = st["sigma"], st["Q"], st["A"], st["cnt"]
        if P.get("force_Q") is not None:                      # S12: cohesion forced over [0, 1]
            Q = np.where(cnt > 0, P["force_Q"], 0.0)
        hasC = cnt[:, F] > 0
        Q[:, F] = np.where(hasC, Q[:, F], 0.0)                  # caretaker: Q_C = 0
        self.sigma, self.Q, self.A_B, self.cnt, self.cent, self.salB = sigma, Q, AB, cnt, st["cent"], st["salB"]
        self.Q_C = Q[:, F]
        theta = T["theta"][self.pid]
        self.pivotal = self.C & ((sigma[:, F][:, None] - self.cminus) < theta[:, None])
        isopp = (cnt > 0) & (np.arange(F + 1) < F)[None]
        self.isopp = isopp
        aggr = isopp & (AB < 0)
        score = np.where(aggr, sigma * Q, -np.inf)
        j = score.argmax(1)
        anyag = aggr.any(1)
        Qj = np.where(anyag, Q[np.arange(self.n), j], 0.0)
        self.jstar = np.where(anyag, j, -1)
        self.sigma_jstar = np.where(anyag, sigma[np.arange(self.n), j], 0.0)
        self.M = P["m0"] * (0.5 + Qj)                          # GOV-103
        sO = np.where(isopp, sigma, 0).sum(1)
        self.N_eff = np.where(sO > 1e-12, 1 / np.maximum((np.where(isopp, sigma, 0) ** 2).sum(1) / np.maximum(sO, 1e-12) ** 2, 1e-12), 0.0)
        oh = (blab[:, :, None] == np.arange(F + 1)).astype(float)
        self.bloc_share = np.einsum("rfb,rfi->rbi", oh, self.q)                # (R, B, I): each bloc's share of i
        has_veto = T["veto"][self.pid] > 0
        self.divided = has_veto & (np.where(isopp[:, :, None], self.bloc_share, 0) > 0.5).any(1)   # GOV-101
        # negative majority (GOV-105): aggrieved blocs reach θ but the bloc-seeded formation over them fails
        lab_aggr = np.take_along_axis(aggr, np.clip(blab, 0, F), 1) & (blab >= 0)
        willing = lab_aggr & (self.Lam >= P["lam_join"])
        self.negmaj = (np.where(aggr, sigma, 0).sum(1) >= theta - 1e-12) & ((self.cminus * willing).sum(1) < theta - 1e-12)

    def demands(self):
        """Demand items, rent claims and the agenda (§4.14 item 3, GOV-104)."""
        P, F = self.P, Pr.NF
        gap = self.omega[None, :, None] * self.sal[None] / self.sal.sum(1)[None, :, None] * (self.p[:, None, :] - self.ideal) ** 2
        gap = np.where(self.sal[None] > 0, gap, -1.0)
        a_best = gap.argmax(2); v_axis = gap.max(2)
        d_axis = np.sign(np.take_along_axis(self.ideal - self.p[:, None, :], a_best[:, :, None], 2)[:, :, 0])
        v_line = np.zeros((self.n, F))
        if hasattr(self, "ema_def"):
            v_line[:, Pr.MILITARY] = P["lam_line"] * np.maximum(0, -np.log(np.maximum(self.e["defense"], 1e-9) / self.ema_def))[:, None]
        use_axis = v_axis >= v_line
        code = np.where(use_axis, a_best, Pr.NA)
        dirn = np.where(use_axis, d_axis, 1.0)
        self.item = 2 * code + (dirn > 0)
        post = self.active & (self.Lam < P["demand_lam"])
        self.d_weight = self.c * (-self.Lam) * post
        ohi = (self.item[:, :, None] == np.arange(NCODE)) * self.d_weight[:, :, None]   # (R, F, NCODE)
        Wc = (ohi * self.C[:, :, None]).sum(1)
        ohb = (self.blab[:, :, None] == np.arange(F + 1)).astype(float)
        Wb = np.einsum("rfb,rfk->rbk", ohb[:, :, :F], ohi)                               # opposition blocs (B < F)
        best = Wb.argmax(2); wbest = Wb.max(2)
        Wo = np.einsum("rb,rbk->rk", wbest, (best[:, :, None] == np.arange(NCODE)).astype(float))
        self.agenda_C = np.argsort(-Wc, 1, kind="stable")[:, :3]; self.agenda_O = np.argsort(-Wo, 1, kind="stable")[:, :3]
        self.top = np.stack([np.where(Wc.max(1) > 0, Wc.argmax(1), -1), np.where(Wo.max(1) > 0, Wo.argmax(1), -1)], 1)
        kC = self.C * self.c
        claim = kC * (1 + self.pivotal)
        self.rent_claim = claim / np.maximum(claim.sum(1, keepdims=True), 1e-12)

    # ---------- coalition formation (§4.5; v0.8 bloc-seeded)
    def form_coalition(self, runs, seed_f, require=None, groups=None):
        """Greedy: seed (with its whole group), then add groups by ideal distance to the coalition ideal until Σ c⁻ ≥ θ.
        groups (R, F): group label per faction (v0.8 blocs); None = every faction its own group (the v0.7 rule).
        Members of an added group failing `require` are skipped; the seed group joins whole."""
        C = np.zeros((self.n, Pr.NF), bool)
        theta = self.T["theta"][self.pid]
        pol = getattr(self, "p", np.zeros((self.n, Pr.NA)))
        sal = self.sal > 0
        if require is None and hasattr(self, "Lam") and self.P.get("join_rule_all", True):
            require = self.Lam >= self.P["lam_join"]          # G-9: every formation path uses Λ_join
        for r, s0 in zip(runs, np.broadcast_to(seed_f, len(runs))):
            grp = np.arange(Pr.NF) if groups is None else groups[r]
            ok = self.active[r] if require is None else (self.active[r] & require[r])
            if require is not None and self.cminus[r, ok].sum() + self.cminus[r, s0] < theta[r]:
                ok = self.active[r]                                # cannot reach θ with willing factions: relax
            ok = ok.copy()
            seedg = [f for f in range(Pr.NF) if grp[f] == grp[s0] and self.active[r, f]] if groups is not None else [s0]
            if s0 not in seedg:
                seedg = [s0] + seedg
            ok[seedg] = True
            members = list(seedg)
            while self.cminus[r, members].sum() < theta[r] - 1e-12:
                cand = [f for f in range(Pr.NF) if ok[f] and f not in members]
                if not cand:
                    break
                w = self.cminus[r, members] / max(self.cminus[r, members].sum(), 1e-12)
                ideal_C = (w[:, None] * np.where(sal[members], self.ideal[r, members], pol[r])).sum(0)
                gids = sorted({grp[f] for f in cand}, key=lambda g_: min(f for f in cand if grp[f] == g_))
                dist = []
                for g_ in gids:
                    fs = [f for f in cand if grp[f] == g_]
                    wg = self.cminus[r, fs]; wg = wg / wg.sum() if wg.sum() > 1e-12 else np.full(len(fs), 1 / len(fs))
                    ig = (wg[:, None] * np.where(sal[fs], self.ideal[r, fs], pol[r])).sum(0)
                    mask = sal[fs].any(0) | sal[members].any(0)
                    dist.append(np.abs(ig - ideal_C)[mask].mean())
                g_add = gids[int(np.argmin(dist))]
                members += [f for f in cand if grp[f] == g_add]
            C[r, members] = True
        return C[runs] if len(runs) < self.n else C

    def set_coalition(self, runs, Cnew):
        self.C[runs] = Cnew if Cnew.shape[0] == len(runs) else Cnew[runs]
        self.leave[runs] = 0

    def formation_groups(self):
        """Groups for bloc-seeded formation: opposition blocs as found, coalition members (and the inactive) alone."""
        F = Pr.NF
        return np.where(self.blab < F, np.where(self.blab >= 0, self.blab, F + np.arange(F)), F + np.arange(F))

    def no_confidence(self, runs):
        """Constructive no-confidence check (§4.14 item 6, GOV-106) for the given runs. Returns runs where C was replaced."""
        P, F = self.P, Pr.NF
        theta = self.T["theta"][self.pid]
        done = []
        for r in runs:
            opp = [b for b in range(F) if self.cnt[r, b] > 0]
            if not opp or not self.C[r].any():
                continue
            seed = max(opp, key=lambda b: (self.sigma[r, b], -b))
            order = [seed] + sorted([b for b in opp if b != seed],
                                    key=lambda b: (dist_one(self.cent[r, seed], self.salB[r, seed], self.cent[r, b], self.salB[r, b]), b))
            cand = np.zeros(F, bool)
            for b in order:
                cand |= (self.blab[r] == b) & (self.Lam[r] >= P["lam_join"])
                if self.cminus[r, cand].sum() >= theta[r] - 1e-12:
                    break
            if self.cminus[r, cand].sum() < theta[r] - 1e-12:
                defect = [f for f in np.argsort(self.Lam[r], kind="stable") if self.C[r, f] and P["lam_join"] <= self.Lam[r, f] < 0]
                for f in defect:
                    cand[f] = True
                    if self.cminus[r, cand].sum() >= theta[r] - 1e-12:
                        break
            if self.cminus[r, cand].sum() < theta[r] - 1e-12:
                continue
            Qc = cohesion_one(self.it[r], self.sal, self.cminus[r], self.A[r], cand)
            if P.get("force_Q") is not None:
                Qc = P["force_Q"]
            if Qc < P["nc_Q"]:
                continue
            if P["nc_better"] and Qc <= self.Q_C[r] + 1e-12:      # G-35 candidate: the alternative must be more cohesive
                continue
            self.C[r] = cand; self.leave[r] = 0; self.L[r] = max(0.0, self.L[r] - P["nc_L"])
            done.append(r)
        return np.array(done, int)

    # ---------- regime change (§4.6 outcomes, §4.9 forced reform)
    def regime_change(self, runs, new_pid, L_new, H_inc, coalition):
        if len(runs) == 0:
            return
        self.pid[runs] = new_pid
        self.x[runs] = self.T["x"][new_pid]
        self.L[runs] = L_new; self.H[runs] += H_inc; self.age[runs] = 0
        self.elec_timer[runs] = np.maximum(self.T["period"][new_pid], 1)
        self.crisis[runs] = False
        self.C[runs] = coalition; self.leave[runs] = 0
        self.trans[runs] = 0; self.cons_t[runs] = np.inf; self.consD[runs] = 0; self.prev_pid[runs] = new_pid

    def transition(self, runs, new_pid, D):
        """Constitutional change with a transition (§4.9 step 3; extrication). Elections re-seat everyone."""
        if len(runs) == 0:
            return
        old = self.pid[runs].copy()
        self.pid[runs] = new_pid; self.x[runs] = self.T["x"][new_pid]
        self.seats = None; self.power()
        self.seats[runs] = self.votes[runs]
        el = self.T["succ"][new_pid] == 0
        if el:                                                     # founding election forms the government
            seed = (self.cv[runs] * self.active[runs]).argmax(1)
            self.set_coalition(runs, self.form_coalition(runs, seed))
        self.L[runs] = np.maximum(self.L[runs] - 0.15 * D, 0)
        self.trans[runs] = np.ceil(6 + 12 * D); self.consD[runs] = D; self.cons_t[runs] = np.inf
        self.prev_pid[runs] = old; self.age[runs] *= 1 - min(1, D)
        self.elec_timer[runs] = np.maximum(self.T["period"][new_pid], 1); self.crisis[runs] = False

    # ---------- one tick
    def step(self):
        P, T = self.P, self.T
        n, t = self.n, self.t
        F = Pr.NF
        self._ev = {k: np.zeros(n, bool) for k in ("budget_blocked", "institution_resists", "reform")}
        if self.policy is not None:
            self.policy(t, self)
        self.pid_start = self.pid.copy()
        active0 = self.active.copy()
        self.e = e = self.econ.step(t, self.x, self.K, self.out)
        if t >= Pr.DISARM_START:
            self.active[:, Pr.DISARM] = True
        # stress inputs (§3.2 item 7): spread ring and the four bands
        spread = e.get("spread", np.zeros(n))
        if self.spread_hist is None:
            self.spread_hist = np.repeat(spread[:, None], 12, 1)
        self.d_spread = spread - self.spread_hist[:, 0]
        self.spread_hist = np.concatenate([self.spread_hist[:, 1:], spread[:, None]], 1)
        bands = e.get("bands", {})
        band_on = np.zeros(n, bool)
        for k in BANDS_ECO:
            band_on |= np.asarray(bands.get(k, np.zeros(n, bool)), bool)
        self.power(); self.axes()
        tm = self.terms()
        self.tm = tm
        U = self.utility(tm)
        a_ = 1 / P["tau_E"]
        self.ema_pub = np.where(self.active, self.ema_pub + (tm["pub"] - self.ema_pub) * a_, tm["pub"])
        self.ema_prv = np.where(self.active, self.ema_prv + (tm["prv"] - self.ema_prv) * a_, tm["prv"])
        self.ema_def += (e["defense"] - self.ema_def) * a_
        rho = T["rho"][self.pid]
        A = np.tanh(U / P["u_s"])
        Lam = np.where(self.C, np.tanh((U - rho[:, None] * self.prvA) / P["u_s"]), A)
        A *= self.active; Lam *= self.active
        self.A, self.Lam, self.U = A, Lam, U
        self.C_at_lam = self.C.copy()
        s = (1 + Lam) / 2
        self.s = s
        sbar = (self.q * s[:, :, None]).sum(1)              # (R, I)
        sbar_eff = (1 - self.alpha) * sbar + self.alpha * (1 + self.morale) / 2   # v0.8 §4.15 (GOV-112)
        self.sbar, self.sbar_eff = sbar, sbar_eff
        # -- blocs and agency (§4.14), after approvals
        self.blocs()
        theta = T["theta"][self.pid]
        elected = T["succ"][self.pid] == 0
        # -- coalition departure (v0.8: Q-dependent threshold) and floor-crossing
        thr = departure_threshold(P, self.Q_C)
        self.leave = np.where(self.C & (Lam < thr[:, None]), self.leave + 1, 0)
        left = self.C & (self.leave >= P["leave_ticks"])
        self.C &= ~left
        floor = np.zeros(n, bool)
        if left.any():
            blab = self.blab.copy()
            for r in np.where(left.any(1))[0]:
                opp = [b for b in range(F) if self.cnt[r, b] > 0]
                for f in np.where(left[r])[0]:
                    if opp:
                        b = min(opp, key=lambda b: (dist_one(self.it[r, f], self.sal[f], self.cent[r, b], self.salB[r, b]), b))
                        blab[r, f] = b
                        floor[r] |= (self.cminus[r, blab[r] == b].sum() >= theta[r] - 1e-12)
                    else:
                        blab[r, f] = f
            self.blocs(blab=blab)                       # departing members join their nearest bloc this tick
        # -- constructive no-confidence (Elected + early_elections, monthly; also right after a floor-crossing)
        nc = np.zeros(n, bool)
        elig = elected & T["early"][self.pid] & self.C.any(1) & (self.gov_age >= P["nc_cooldown"])   # G-35 cool-down
        if elig.any():
            opp_w = (self.cminus * (~self.C & self.active & (Lam >= P["lam_join"]))).sum(1)
            dfc = (self.cminus * (self.C & (Lam < 0) & (Lam >= P["lam_join"]))).sum(1)
            pre = elig & (opp_w + dfc >= theta - 1e-12)         # cheap necessary condition before the per-run check
            done = self.no_confidence(np.where(pre)[0])
            nc[done] = True
        self.gov_age = np.where(nc, 0, self.gov_age + 1)
        minority = (self.C * self.cminus).sum(1) < theta - 1e-12
        early = minority & elected & T["early"][self.pid]       # presidential: no early elections (G-7)
        self.elec_timer = np.where(early, np.minimum(self.elec_timer, 3), self.elec_timer)
        self.on_schedule &= ~early
        self.crisis = minority & ~elected
        # neutral player script: re-form when in minority and PC allows (non-electoral only)
        fix = np.where(self.crisis & (self.PC >= 15))[0]
        if len(fix):
            req = Lam >= P["lam_join"]
            seeds = np.where(req, self.cminus, -1).argmax(1)[fix]
            Cn = self.form_coalition(fix, seeds, require=req)
            ok = (Cn * self.cminus[fix]).sum(1) >= theta[fix] - 1e-12
            self.set_coalition(fix[ok], Cn[ok]); self.PC[fix[ok]] -= 15
        # -- elections (v0.8: campaign term; bloc-seeded opposition formation)
        self.elec_timer -= elected
        due = elected & (self.elec_timer <= 0)
        eps = self.rg_elec.normal(0, P["sigma_e"], n)
        cmp = campaign_term(self, P["campaign"])
        pi_f = 1 / (1 + np.exp(-(P["k_e"] * A + P["b_e"] * (2 * self.C - 1) + cmp)))
        V = (self.cv * pi_f * self.active).sum(1) + eps
        phi = T["phi"][self.pid]
        Vrep = phi * V + (1 - phi) * np.maximum(V, theta + 0.1)
        lost = due & (Vrep < theta)
        if lost.any():
            runs = np.where(lost)[0]
            ev = self.cv * (1 - pi_f) * self.active                        # expected opposition vote per faction
            ohb = (self.blab[:, :, None] == np.arange(F)).astype(float)
            evb = np.einsum("rf,rfb->rb", ev * ~self.C, ohb)
            bseed = evb.argmax(1)                                           # ties: lowest rep (content ID)
            seed = np.where(evb.max(1) > 0, bseed, ev.argmax(1))[runs]
            self.set_coalition(runs, self.form_coalition(runs, seed, groups=self.formation_groups()))
        # the winner forms a government: re-form if the retained coalition is still short of θ
        short = due & ~lost & ((self.C * self.cminus).sum(1) < theta - 1e-12)
        if short.any():
            runs = np.where(short)[0]
            seed = (self.C * self.cminus).argmax(1)[runs]
            self.set_coalition(runs, self.form_coalition(runs, seed))
        self.seats = np.where(due[:, None], self.votes, self.seats)
        self.gov_age = np.where(due, 0, self.gov_age)
        self.elec_timer = np.where(due, T["period"][self.pid], self.elec_timer)
        self.on_schedule = np.where(due, True, self.on_schedule)
        # -- succession (non-electoral)
        u_s = self.rg_succ.uniform(size=n)
        mu = np.where(T["succ"][self.pid] == 1, P["mu_hereditary"], T["mu"][self.pid])
        succ = ~elected & (u_s < 1 / mu)
        self.window = np.where(succ, 3, np.maximum(self.window - 1, 0))
        self.C &= ~(succ[:, None] & (Lam < 0))
        # -- legitimacy (§4.6; v0.8 exposure term, s̄_eff)
        a60 = 1 / P["tau_perf"]
        self.g_bar += (e["growth"] - self.g_bar) * a60; self.pi_bar += (e["infl"] - self.pi_bar) * a60
        self.u_bar += (e["unemp"] - self.u_bar) * a60
        D = np.zeros((n, 4))
        D[:, 0] = np.where(elected & self.on_schedule, phi * np.sqrt(self.S_share), 0)
        D[:, 1] = sigmoid(4 * (e["growth"] - self.g_bar) - 3 * (e["infl"] - self.pi_bar) - 2 * (e["unemp"] - self.u_bar))
        D[:, 2] = (1 - np.exp(-self.age / 240)) * (0.5 + 0.5 * sbar_eff[:, Pr.CLG])
        ethics = T_ethics(self)
        dist = np.sqrt((np.where(self.sal[None] > 0, self.ideal - ethics[:, None], 0) ** 2).sum(2))
        n_sal = (self.sal > 0).sum(1)[None]
        D[:, 3] = 1 - (self.c * dist / (2 * np.sqrt(n_sal))).sum(1)
        med = self.q[:, :, Pr.MED]; m_eff = 0.3 + 0.7 * (self.C * med).sum(1)
        self.L_exposure = -P["k_L"] * self.x_exp
        Lstar = np.clip((T["legit"][self.pid] * D).sum(1) + self.L_exposure + P["unity_L"] * self.unity * m_eff, 0, 1)
        self.L = np.clip(self.L + (Lstar - self.L) / P["tau_L"], 0, 1)
        self.D = D
        # -- unrest (v0.8: × mobilization M)
        ilaw = self.x[:, Pr.IX["intsec_law"]]
        psi = np.minimum(P["psi_cap"], 0.2 * ilaw + 0.1 * self.x[:, Pr.IX["int_security"]] / 0.01) * sbar_eff[:, Pr.SEC]
        Rstar = np.clip((1 - psi) * (1 - 0.5 * self.L) * self.M * (self.h * Pr.MOBIL * np.maximum(0, -A)).sum(1), 0, 1)
        Rstar *= 1 - P["unity_R"] * self.unity * m_eff
        self.R += (Rstar - self.R) / P["tau_R"]
        # -- corruption (v0.8: + 0.15·α_med capacity)
        jud = (self.x[:, Pr.IX["judicial"]] >= 0.5).astype(float)
        cap = np.clip(0.4 * self.x[:, Pr.IX["admin"]] / 0.01 + 0.3 * jud
                      + 0.3 * sbar_eff[:, Pr.BUR] * (1 - (self.C * self.q[:, :, Pr.BUR]).sum(1))
                      + P["k_cap_med"] * self.alpha[:, Pr.MED], 0, 1)
        self.K_floor = 0.6 * (1 - cap)
        self.K += (np.maximum(self.x[:, Pr.IX["spoils"]], self.K_floor) - self.K) / P["tau_K"]
        # -- hazards (§4.6; v0.8 negative majority, corporate coup motive, B_rev, M on success)
        self.H *= np.exp(-1 / P["tau_H"])
        cons = np.log(1 + (self.consD / P["D_g"]) ** 2) * np.exp(-np.where(np.isfinite(self.cons_t), self.cons_t, 0) / P["tau_cons"])
        in_cons = (self.trans > 0) | (self.cons_t < 3 * P["tau_cons"])
        crisis = (np.log(3) * self.crisis + np.where(in_cons, cons, 0)                      # G-16: convex in D
                  + np.log(1 + 2 * self.decreeD) * (self.decree_t > 0) + P["negmaj_logit"] * self.negmaj)
        self.in_cons = in_cons.copy()
        self.fat = P["fat_c"] * T["fatigue"][self.pid] * (1 - np.exp(-self.age / P["tau_fat"]))   # G-13
        corp = P["coup_corp"] * self.alpha[:, Pr.SEC] * np.maximum(0, -self.morale[:, Pr.SEC])
        chi = (2 - self.x[:, Pr.IX["civmil"]]) / 2
        coercive = (self.kappa > 1e-9) & self.active
        can_plot = coercive & ((self.purge == 0) | (not self.P.get("purge_blocks", True)))   # G-10
        lc = coup_logit(P, Lam, self.kappa, self.R, self.L, self.H, chi,
                        crisis + self.fat + corp + np.log(T["wm"][self.pid]) * (self.window > 0), self.C)
        self.lc, self.chi = lc, chi
        p_coup = np.where(can_plot, sigmoid(lc), 0)
        self.p_coup = p_coup
        u = self.rg_coup.uniform(size=(n, F))
        hit = u < p_coup
        attempt = hit.any(1)
        initiator = hit.argmax(1)
        f_rev = (self.h * Pr.MOBIL * np.maximum(0, -A)).argmax(1)
        brev = np.where(self.C[np.arange(n), f_rev], -1, self.blab[np.arange(n), f_rev])
        excl = (self.blab == brev[:, None]) & (brev >= 0)[:, None]
        kloyal = (self.kappa * (Lam >= 0) * ~excl).sum(1)
        lr = P["r0"] + P["rR"] * self.R + P["rLg"] * (1 - self.L) - P["rK"] * kloyal + crisis
        self.p_rev = sigmoid(lr)
        u_res, u_rev, u_rres = self.rg_coupres.uniform(size=n), self.rg_rev.uniform(size=n), self.rg_revres.uniform(size=n)
        coup_ok = np.zeros(n, bool); self.restored = np.zeros(n, bool)
        for r in np.where(attempt)[0]:
            f0 = initiator[r]
            plot = coercive[r] & (Lam[r] < 0); plot[f0] = True
            Kp, Kl = self.kappa[r, plot].sum(), self.kappa[r, coercive[r] & ~plot].sum()
            ps = Kp ** P["coup_gamma"] / (Kp ** P["coup_gamma"] + (Kl + P["coup_civil"] * self.L[r]) ** P["coup_gamma"])
            if u_res[r] < ps:
                coup_ok[r] = True
                newp = Pr.PIDX[Pr.COUP_CONST[f0]] if f0 in Pr.COUP_CONST else T["coup"][self.pid[r]]
                if in_cons[r] and self.prev_pid[r] != self.pid[r]:
                    newp = self.prev_pid[r]; self.restored[r] = True             # counterswing: restore the old rules
                coal = plot | (Lam[r] > 0)
                self.regime_change(np.array([r]), newp, 0.25, 1, coal)
                self.grv[r, plot] += P["honeymoon"]
                self.out["output_loss"][r] = 0.02
            else:
                self.grv[r, plot] = np.minimum(self.grv[r, plot], -0.3) if self.P.get("purge_blocks", True) else self.grv[r, plot] - 0.3
                self.purge[r, plot] = 24; self.H[r] += 1; self.L[r] = min(1, self.L[r] + 0.02)
        rev_try = ~attempt & (u_rev < self.p_rev)
        rev_ok = np.zeros(n, bool)
        groups = self.formation_groups()
        for r in np.where(rev_try)[0]:
            if u_rres[r] < min(1.0, self.M[r] * self.R[r] / (self.R[r] + kloyal[r] + 0.1)):
                rev_ok[r] = True
                f0 = int(f_rev[r])
                newp = Pr.PIDX[Pr.REV_CONST[f0]]
                self.regime_change(np.array([r]), newp, 0.4, 0, np.zeros(F, bool))
                self.C[r] = self.form_coalition(np.array([r]), np.array([f0]), groups=groups)[0]   # its bloc first (v0.8)
                self.grv[r, self.C[r]] += P["honeymoon"]
                self.out["capital_loss"][r] = 0.10; self.out["output_loss"][r] = 0.08
            else:
                self.R[r] *= 0.5; self.L[r] = max(0, self.L[r] - 0.1); self.grv[r, A[r] < 0] -= 0.2
        # -- negotiated extrication (G-13): officers return to the barracks
        ext_ok = np.zeros(n, bool)
        tgt = T["extr"][self.pid]
        can = (tgt >= 0) & ~coup_ok & ~rev_ok
        if can.any():
            ramp = 1 - np.exp(-self.age / P["tau_fat"])
            le = P["ext_0"] + P["ext_age"] * ramp + P["ext_perf"] * (1 - self.D[:, 1]) + P["ext_L"] * (1 - self.L)
            ext_ok = can & (self.rg_ext.uniform(size=n) < sigmoid(le))
            for r in np.where(ext_ok)[0]:
                Dx = preset_distance(self.presets[self.pid[r]], self.presets[tgt[r]])
                self.transition(np.array([r]), tgt[r], Dx)
        self.ext_ok = ext_ok
        # -- climate and window (§4.3a)
        self.Z = self.Z * np.exp(-1 / P["tau_Z"]) + band_on / 12
        self.ema_mat12 += (tm["mat_raw"] - self.ema_mat12) / 12
        self.ema_Y120 += (self.yf - self.ema_Y120) / 120
        self.ema_dlnY += (np.log(self.yf / self.yf_prev) - self.ema_dlnY) / P["tau_trend"]
        self.yf_prev = self.yf.copy()
        gap = np.log(self.yf) - np.log(self.ema_Y120)
        if P["gap_trend"]:                                  # G-36 candidate: the 10-year expectation includes trend growth
            gap = gap - np.log(np.maximum(1 + self.ema_dlnY * 119, 0.1))
        self.clim_terms = dict(material=P["k1"] * self.ema_mat12,
                               income_gap=P["k2"] * gap,
                               crisis=-P["k3"] * np.broadcast_to(self.Z[:, None], self.yf.shape))
        g_f = np.tanh(sum(self.clim_terms.values()))
        if P.get("force_g") is not None:
            g_f = np.full_like(g_f, P["force_g"])
        self.g_f = g_f
        hw = self.h * self.active
        self.g_pol = (hw * g_f).sum(1) / np.maximum(hw.sum(1), 1e-12)
        self.o += (self.p - self.o) / P["tau_O"]
        self.w = P["w0"] * (1 + np.maximum(0, -self.g_pol))
        # -- drift (§4.2, §4.3a) and Unity pull (§4.8)
        salb = self.sal[None] > 0
        dpol = np.sign(self.ideal - self.p[:, None, :])
        drift_ok = ~self.C if self.P.get("drift_opposition_only", True) else np.ones_like(self.C)
        away = ((A < 0) & drift_ok)[:, :, None] * salb * P["delta_drift"] * (-A)[:, :, None] * dpol
        back = (A > 0.3)[:, :, None] * salb * (P["delta_drift"] / 2) * np.sign(Pr.IDEAL0[None] - self.ideal)
        cw = self.C * self.c; cw = cw / np.maximum(cw.sum(1, keepdims=True), 1e-12)
        ideal_C = (cw[:, :, None] * self.ideal).sum(1)
        pull = (P["unity_pull"] * self.unity * m_eff)[:, None, None] * salb * np.sign(ideal_C[:, None] - self.ideal)
        o_pull, o_push = overton_drift(self, P)
        self.drift_terms = dict(grievance=away, relax=back, unity=pull, overton_pull=o_pull, overton_push=o_push)
        new = self.ideal + away + back + pull + o_pull + o_push
        cap = P.get("drift_cap", None)                       # G-11: stay within ±cap of the content default
        if cap is not None:
            new = np.clip(new, Pr.IDEAL0[None] - cap, Pr.IDEAL0[None] + cap)
        self.ideal = np.clip(new, -1, 1)
        # -- political capital (v0.8: × 0.5 under a negative majority), timers, grievance and morale decay
        W_exec = self.Weff[:, Pr.EXE]
        inc = P["pc_base"] * ((self.C * self.c * s).sum(1) / theta) * (0.5 + self.L) * (0.5 + W_exec / 0.4)
        inc = inc * np.where(self.negmaj, P["negmaj_pc"], 1.0)
        self.PC = np.clip(self.PC + np.where(self.crisis, 0, inc) - 2 * self.unity, 0, P["pc_cap"])
        self.grv *= np.exp(-1 / 24); self.purge = np.maximum(self.purge - 1, 0)
        self.morale = np.clip(self.morale * np.exp(-1 / P["tau_M"]), -1, 1)
        self.age += 1; self.decree_t = np.maximum(self.decree_t - 1, 0)
        self.cons_t = np.where(self.trans == 1, 0, self.cons_t + (self.trans == 0))   # consolidation clock starts as T ends
        self.trans = np.maximum(self.trans - 1, 0)
        if self.reform is not None:
            self.reform.step(self)
        # -- demands and agenda (published), after the coalition settled this tick
        self.demands()
        if P["ai_rents"]:                                    # §3.6 responsiveness: SetRentAllocation by claim (GOV-082)
            self.r_alloc = self.rent_claim.copy()
        # -- outputs to the econ stub (§4.10), read next tick
        capw = (self.m * e["pop"][None, None] * e["y"][:, None] * (Pr.KR == Pr.CAPITAL)).sum(2)
        capw = capw / np.maximum(capw.sum(1, keepdims=True), 1e-12)
        self.out["invest"] = (capw * np.clip(A - 0.5 * self.R[:, None], -1, 1)).sum(1)
        self.out["unrest"] = self.R.copy()
        u_law = np.array([1.0, 0.6, 0.2])[np.clip(np.rint(self.x[:, Pr.IX["assembly"]]), 0, 2).astype(int)]
        self.militancy = np.maximum(0, -A) * Pr.MOBIL[None] * (u_law * self.M)[:, None]
        self.departs = left.sum(1)
        self.notify(dict(left=left, minority=minority, due=due, lost=lost, succ=succ, attempt=attempt, coup_ok=coup_ok,
                         rev_try=rev_try, rev_ok=rev_ok, ext_ok=ext_ok, nc=nc, floor=floor, active0=active0))
        self.record(attempt, coup_ok, rev_try, rev_ok, due, lost)
        self.out["capital_loss"] = np.zeros(n); self.out["output_loss"] = np.zeros(n)
        self.t += 1

    # ---------- §3.7 notifications as per-tick flags (edge-triggered bands, events)
    def notify(self, ev):
        P, n = self.P, self.n
        N = {}
        N["gov.unrest"] = self.band("unrest", self.R, P["nb_unrest"], up=True, rearm=lambda v, th: v < th - P["nb_unrest_rearm"])
        N["gov.legitimacy"] = self.band("legit", self.L, P["nb_legit"], up=False, rearm=lambda v, th: v > th + P["nb_legit_rearm"])
        pc_year = 1 - np.prod((1 - self.p_coup) ** 12, axis=1)
        pr_year = 1 - (1 - self.p_rev) ** 12
        N["gov.coup_risk"] = self.band("coup", pc_year, P["nb_coup"], up=True, rearm=lambda v, th: v < P["nb_rearm_mult"] * th)
        N["gov.revolution_risk"] = self.band("rev", pr_year, P["nb_rev"], up=True, rearm=lambda v, th: v < P["nb_rearm_mult"] * th)
        prev_min = getattr(self, "_minority", np.zeros(n, bool))
        N["gov.coalition"] = ev["left"].any(1) | (ev["minority"] & ~prev_min)
        self._minority = ev["minority"]
        N["gov.budget_blocked"] = self._ev["budget_blocked"]
        N["gov.election"] = ev["due"]
        N["gov.succession"] = ev["succ"]
        N["gov.coup"] = ev["attempt"]
        N["gov.revolution"] = ev["rev_try"]
        N["gov.extrication"] = ev["ext_ok"]
        N["gov.regime_changed"] = self.pid != self.pid_start
        N["gov.reform"] = self._ev["reform"]
        N["gov.faction_activated"] = (self.active != ev["active0"]).any(1)
        # v0.8 kinds
        piv_neg = (self.pivotal & (self.Lam < 0)).any(1)
        frag = (self.Q_C < P["nb_fragile_Q"]) | piv_neg | self.negmaj
        N["gov.coalition_fragile"] = self.edge("fragile", frag, (self.Q_C >= P["nb_fragile_rearm"]) & ~piv_neg & ~self.negmaj)
        theta = self.T["theta"][self.pid]
        mob = (self.M > P["nb_mob"]) & (self.sigma_jstar > theta / 2)
        N["gov.opposition_mobilized"] = self.edge("mob", mob, self.M < P["nb_mob_rearm"])
        N["gov.no_confidence"] = ev["nc"]
        N["gov.floor_crossing"] = ev["floor"]
        N["gov.institution_resists"] = self._ev["institution_resists"]
        N["gov.demand"] = ((self.top != self.top_prev) & (self.top >= 0)).any(1)
        self.top_prev = self.top.copy()
        self.notes = N

    def band(self, key, v, thresholds, up, rearm):
        """Edge-triggered band: fires when v enters a band whose threshold is armed; re-arms by the hysteresis rule."""
        arm = self._armed.setdefault(key, np.ones((self.n, len(thresholds)), bool))
        fire = np.zeros(self.n, bool)
        for k, th in enumerate(thresholds):
            inside = v >= th if up else v < th
            f = arm[:, k] & inside
            fire |= f
            arm[:, k] = np.where(f, False, arm[:, k] | rearm(v, th))
        return fire

    def edge(self, key, cond, rearm):
        arm = self._armed.setdefault(key, np.ones(self.n, bool))
        fire = arm & cond
        self._armed[key] = np.where(fire, False, arm | rearm)
        return fire

    def record(self, att, cok, rtry, rok, due, lost):
        r = self.rec
        for k, v in dict(pid=self.pid_start, coup_att=att, coup_ok=cok, rev_att=rtry, rev_ok=rok, elec=due, elec_lost=lost,
                         L=self.L, R=self.R, Sigma=(self.c * self.A).sum(1), K=self.K, PC=self.PC,
                         pcoup=self.p_coup.sum(1), prev=self.p_rev, ext_ok=self.ext_ok, restored=self.restored,
                         in_cons=self.in_cons, Q_C=self.Q_C, M=self.M, N_eff=self.N_eff, negmaj=self.negmaj,
                         g_pol=self.g_pol, departs=self.departs).items():
            r.setdefault(k, []).append(np.array(v, copy=True))
        for k, v in self.notes.items():
            r.setdefault("n:" + k, []).append(v.copy())
        self.ideal_absmax = np.maximum(getattr(self, "ideal_absmax", np.zeros(self.n)), np.abs(self.ideal).max((1, 2)))
        pinned = np.abs(self.A) > 0.99
        self.pin_run = np.where(pinned, getattr(self, "pin_run", 0) + 1, 0)
        self.pin_max = np.maximum(getattr(self, "pin_max", np.zeros_like(self.A)), self.pin_run)
        if self.record_A:
            r.setdefault("A", []).append(self.A.astype(np.float32))

    def run(self, T=St.T_TOTAL):
        for _ in range(T):
            self.step()
        self.rec = {k: np.stack(v, 1) for k, v in self.rec.items()}
        return self


# ---------- §3.4 orders, gate and gate_preview (GOV-100)
def order_kind(names, kind=None):
    """EnactBudget (budget lines, the strategic share, tax rates) · SetLaw · SetRegulation · SetSpoils · Supplemental."""
    if kind is not None:
        return kind
    budget = set(Pr.BUDGET) | {"strategic"} | set(TAXES)
    if names and all(n_ in budget for n_ in names):
        return "budget"
    if names and all(n_ in LAWS for n_ in names):
        return "law"
    if names == ["regulation"]:
        return "regulation"
    if names == ["spoils"]:
        return "spoils"
    return "invalid"


def gate_preview(g, orders):
    """Pure preview of a list of orders (log order) on Gov g: per order the gate, every scoped institution's signed
    margin m_i (and its faction and corporate-stake parts), ethics slack per moved axis, PC cost and each faction's
    projected approval change. Changes no state and draws no randomness. An order is
    dict(set={instrument: value or (R,) array}, kind=None|'supplemental')."""
    P, T = g.P, g.T
    n = g.n
    PC = g.PC.copy()
    out = []
    for od in orders:
        names = list(od["set"])
        kind = order_kind(names, od.get("kind"))
        if kind == "invalid" or any(nm in LAWS and np.any(~np.isin(np.asarray(v), (0, 1, 2))) for nm, v in od["set"].items()):
            out.append(dict(kind="invalid", code=np.full(n, 5), allowed=np.zeros(n, bool), inst=np.full(n, -1),
                            axis=np.full(n, -1), overridable=np.zeros(n, bool), pc_cost=np.zeros(n), vetoes={}, ethics={},
                            has=np.zeros((n, Pr.NI), bool), margin=np.zeros((n, Pr.NI)), dA=np.zeros((n, Pr.NF)),
                            resists=np.zeros((n, Pr.NI), bool)))
            continue
        x_new = g.x.copy()
        for nm, v in od["set"].items():
            x_new[:, Pr.IX[nm]] = v
        p_new = axes_of(g, x_new)
        e_c = T_ethics(g)
        moved = np.where(np.abs(p_new - g.p).max(0) > 1e-12)[0]
        slack = P["ethics_h"] - np.abs(p_new - e_c)                                     # (R, A)
        unconst = (slack[:, moved] < 0).any(1) if len(moved) else np.zeros(n, bool)
        ax_bad = np.where(unconst, moved[np.argmin(slack[:, moved], 1)] if len(moved) else -1, -1)
        material = kind in ("budget", "supplemental")
        dU = delta_U(g, x_new, material)
        dV, parts = stake(g, x_new, breach=unconst)
        scope = SCOPE[kind]
        m, fac, has = margins(g, dU, dV, scope)
        vet = has & (m < 0)
        inst = np.where(vet.any(1), np.where(vet, m, np.inf).argmin(1), -1)               # smallest margin, ties lowest i
        n_veto = has.sum(1)
        pc = pc_base(g, kind, x_new) * (1 + 0.25 * n_veto)
        code = np.where(unconst, 1, np.where(vet.any(1), 2, np.where(pc > PC + 1e-12, 3, 0)))
        PC = np.where(code == 0, PC - pc, PC)
        A_new = np.tanh((g.U + dU) / P["u_s"]) * g.active
        cover = np.where(has.any(0))[0]
        out.append(dict(kind=kind, code=code, allowed=code == 0, inst=inst, axis=ax_bad,
                        overridable=(code == 2) & g.T["decree"][g.pid], pc_cost=pc,
                        vetoes={int(i): m[:, i] for i in cover}, ethics={int(a): slack[:, a] for a in moved},
                        has=has, margin=m, margin_faction=fac + g.T["tau"][g.pid], stake=dV, stake_parts=parts,
                        dU=dU, dA=A_new - g.A, resists=vet & (fac + g.T["tau"][g.pid] >= 0)))
    return out


def gate_orders(g, orders):
    """R1 gate (§3.4): per order (code (R,), pc_cost (R,), blocking institution (R,)); equal to gate_preview's gate."""
    return [(o["code"], np.where(o["code"] == 0, o["pc_cost"], 0.0), o["inst"]) for o in gate_preview(g, orders)]


def enact(g, orders, override_veto=False):
    """Apply the allowed orders (R1): instruments, PC, morale shocks for budgets that cut an institution's line by more
    than 5% (§4.15), and the `gov.budget_blocked` / `gov.institution_resists` events. With override_veto, a vetoed order
    passes where the preset has `decree_powers` and PC covers the order plus `AuthorizeOverride` against the blocking
    institution (§4.7, §4.15). Returns the previews (each with `overridden`)."""
    pv = gate_preview(g, orders)
    for od, o in zip(orders, pv):
        ok = o["allowed"].copy()
        o["overridden"] = np.zeros(g.n, bool)
        if o["kind"] == "invalid":
            continue
        if override_veto:
            cand = (o["code"] == 2) & g.T["decree"][g.pid]
            for i in np.unique(o["inst"][cand]):
                runs = np.where(cand & (o["inst"] == i))[0]
                runs = runs[g.PC[runs] >= 20 * (1 + g.alpha[runs, i]) + o["pc_cost"][runs]]
                used = override(g, runs, int(i))
                o["overridden"][used] = True
            ok |= o["overridden"]
        B0 = inst_budget(g.x)
        for nm, v in od["set"].items():
            g.x[:, Pr.IX[nm]] = np.where(ok, v, g.x[:, Pr.IX[nm]])
        g.PC = np.where(ok, g.PC - o["pc_cost"], g.PC)
        if o["kind"] == "budget":
            g._ev["budget_blocked"] |= ~ok
            cut = (inst_budget(g.x) < (1 - g.P["budget_cut_morale"]) * B0) & ok[:, None]
            g.morale = np.clip(g.morale + cut * np.tanh(o["stake"] / g.P["u_s"]), -1, 1)
        g._ev["institution_resists"] |= o["resists"].any(1) & ~ok
    return pv


def override(g, runs, inst):
    """`AuthorizeOverride` against institution inst (§4.15): needs `decree_powers`; PC 20·(1 + α_i), L −0.05·(1 + 2α_i),
    morale −0.5, `gov.institution_resists`. Returns the runs where it was used."""
    runs = np.asarray(runs, int)
    a = g.alpha[runs, inst]
    cost = 20 * (1 + a)
    ok = g.T["decree"][g.pid[runs]] & (g.PC[runs] >= cost)
    r = runs[ok]
    g.PC[r] -= cost[ok]; g.L[r] = np.maximum(g.L[r] - 0.05 * (1 + 2 * a[ok]), 0)
    g.morale[r, inst] = np.clip(g.morale[r, inst] - 0.5, -1, 1)
    if g._ev:
        g._ev["institution_resists"][r] = True
    return r


def margins(g, dU, dV, scope_bit):
    """§4.7/§4.15 veto margins m_i = (1 − α_i)·Σ_f q_fi·(ΔU_f + λ_i·1[f∈C]·Λ_f·u_s) + α_i·ΔV_i + τ_i (R, I);
    also the faction sum and the scope mask."""
    T = g.T
    bonus = T["lam"][g.pid][:, None, :] * (g.C * g.Lam)[:, :, None] * g.P["u_s"]       # (R, F, I)
    fac = (g.q * (dU[:, :, None] + bonus)).sum(1)                                     # (R, I)
    a = g.alpha
    m = (1 - a) * fac + a * dV + T["tau"][g.pid]
    has = (T["veto"][g.pid] & scope_bit) > 0
    return m, fac, has


def delta_U(g, x_new, material):
    """ΔU_f of an instrument change: salience-weighted ideology change plus the projected material change (econ.project)."""
    p_new = axes_of(g, x_new)
    dU = (ideology_axes(p_new, g.ideal, g.sal, g.omega, g.P["r_ind"]) - ideology_axes(g.p, g.ideal, g.sal, g.omega, g.P["r_ind"])).sum(2)
    if material:
        rel = g.econ.project(g.x, x_new)                      # (R, K)
        mp = g.m * g.e["pop"][None, None] * g.e["y"][:, None]
        w = mp / np.maximum(mp.sum(2, keepdims=True), 1e-300)
        dU = dU + Pr.MAT_SCALE[None] * (w * rel[:, None]).sum(2)
    return dU


def stake(g, x_new, W_new=None, pid_new=None, breach=None, lowers=None):
    """Corporate stake ΔV_i (§4.15): κ_W·ln(W′/W) + κ_A·(α′ − α) + κ_B·ln(B′/B) + ν_i, each labeled (R, I)."""
    P = g.P
    n = g.n
    pid_new = g.pid if pid_new is None else pid_new
    W0 = g.T["W"][g.pid]
    dW = np.zeros((n, Pr.NI))
    if W_new is not None:
        dW = P["kappa_W"] * np.log(np.where((W0 > 0) & (W_new > 0), W_new / np.where(W0 > 0, W0, 1), 1.0))
        dW = np.where((W0 > 0) & (W_new <= 0), P["kappa_W"] * np.log(1e-3), dW)
    a_new = g.autonomy(x=x_new, pid=pid_new)[1]
    dA = P["kappa_A"] * (a_new - g.alpha)
    B0, B1 = inst_budget(g.x), inst_budget(x_new)
    dB = P["kappa_B"] * np.log(np.where((B0 > 0) & (B1 > 0), B1 / np.where(B0 > 0, B0, 1), 1.0))
    nu = np.zeros((n, Pr.NI))
    low = (x_new[:, Pr.IX["judicial"]] < g.x[:, Pr.IX["judicial"]])
    if breach is not None:
        low = low | breach
    if lowers is not None:
        low = low | lowers
    nu[:, Pr.JUD] = P["nu_jud"] * low
    dV = dW + dA + dB + nu
    if not P["autonomy"]:
        dV = dV * 0
    return dV, dict(weight=dW, autonomy=dA, budget=dB, norm=nu)


def pc_base(g, kind, x_new):
    """§4.7 PC cost before the veto multiplier: law 10 per option step; Supplemental 5 per 1% of GDP; budget, tax,
    regulation and Spoils 0."""
    d = x_new - g.x
    if kind == "law":
        return g.P["pc_law_step"] * np.abs(d[:, [Pr.IX[k] for k in LAWS]]).sum(1)
    if kind == "supplemental":
        return g.P["pc_per_gdp_supp"] * 100 * np.abs(d[:, [Pr.IX[k] for k in Pr.BUDGET]]).sum(1)
    return np.zeros(g.n)


def inst_budget(x):
    """B_i: each institution's own budget line (share of GDP), 0 where it has none (§4.15)."""
    B = np.zeros((x.shape[0], Pr.NI))
    for i, lines in Pr.INST_LINES.items():
        B[:, i] = x[:, [Pr.IX[k] for k in lines]].sum(1)
    return B


# ---------- helpers
def departure_threshold(P, Q_C):
    """§4.5 (v0.8): a member leaves after 3 ticks below −0.3 − 0.2·(Q_C − 0.5)."""
    return P["lam_leave"] - P["leave_q"] * (Q_C - 0.5)


def base_alpha(P, T, pid, x, K, L):
    """§4.15 base autonomy table α_i (R, I), before party-state subordination."""
    n = len(pid)
    a = np.zeros((n, Pr.NI))
    el = T["succ"][pid] == 0
    phi_eff = np.where(el, T["phi"][pid], 0.0)
    a[:, Pr.JUD] = np.where(x[:, Pr.IX["judicial"]] >= 0.5, 0.7, 0.1)
    a[:, Pr.BUR] = 0.6 * (1 - K)
    a[:, Pr.SEC] = np.array([0.2, 0.5, 0.8])[np.clip(np.rint(x[:, Pr.IX["civmil"]]), 0, 2).astype(int)]
    a[:, Pr.MED] = np.array([0.5, 0.2, 0.0])[np.clip(np.rint(x[:, Pr.IX["press"]]), 0, 2).astype(int)]
    a[:, Pr.LEG] = P["alpha_leg"] * phi_eff
    a[:, Pr.REG] = P["alpha_reg"] * phi_eff + P["alpha_reg"] * (1 - phi_eff) * np.maximum(0, 0.5 - L) / 0.5
    a[:, Pr.CLG] = P["alpha_clergy"]
    return a


def axes_of(g, x):
    """p_a = tanh(Σ M(x − x⁰)) with the derived instruments (K, S_share, φ) filled in from the state."""
    xx = x.copy()
    xx[:, Pr.IX["spoils"]] = g.K
    xx[:, Pr.IX["franchise"]] = g.S_share
    xx[:, Pr.IX["fairness"]] = g.T["phi"][g.pid]
    return np.tanh((xx - Pr.X0[None]) @ Pr.MAP.T)


def ideology_axes(p, ideal, sal, omega, r):
    """§4.4 ideology per axis (R, F, A): −Ω_f·s_fa·((p_a − i_fa)² − r²)/Σ_a s_fa on salient axes."""
    d2 = (p[:, None, :] - ideal) ** 2 - r ** 2
    return -omega[None, :, None] * np.where(sal[None] > 0, sal[None] * d2, 0.0) / sal.sum(1)[None, :, None]


def exposure(alpha_med, rents, Ybar):
    """x = α_med·(Rents/GDP)/0.01 (§4.4, §4.6)."""
    return alpha_med * (rents / np.maximum(Ybar, 1e-12)) / 0.01


def dist_one(i1, s1, i2, s2):
    """§4.14 distance √(Σ s̄(i1 − i2)²/Σ s̄)/2 with s̄ = (s1 + s2)/2, over trailing axes."""
    sb = (s1 + s2) / 2
    return np.sqrt((sb * (i1 - i2) ** 2).sum(-1) / np.maximum(sb.sum(-1), 1e-12)) / 2


def pair_dist(it, sal):
    """d_fg for every faction pair (R, F, F)."""
    return dist_one(it[:, :, None, :], sal[None, :, None, :], it[:, None, :, :], sal[None, None, :, :])


def opposition_blocs(d, opp, d_b):
    """Average-linkage (UPGMA) clustering of the opposition, vectorized over runs (Lance–Williams update). Merges the
    closest pair while its mean distance ≤ d_b; ties merge the pair with the lowest smallest-member IDs. Returns labels
    (R, F): the bloc's smallest member index, −1 outside the opposition."""
    R, F = opp.shape
    lab = np.where(opp, np.arange(F)[None], -1)
    D = d.copy()
    alive = opp.copy()
    size = opp.astype(float)
    iu = np.triu(np.ones((F, F), bool), 1)
    ar = np.arange(R)
    for _ in range(F - 1):
        valid = alive[:, :, None] & alive[:, None, :] & iu[None]
        flat = np.where(valid, D, np.inf).reshape(R, -1)
        k = flat.argmin(1)
        go = flat[ar, k] <= d_b + 1e-12
        if not go.any():
            break
        r = ar[go]; i = k[go] // F; j = k[go] % F
        ni, nj = size[r, i], size[r, j]
        row = (ni[:, None] * D[r, i, :] + nj[:, None] * D[r, j, :]) / (ni + nj)[:, None]
        D[r, i, :] = row; D[r, :, i] = row; D[r, i, i] = 0
        size[r, i] += nj; alive[r, j] = False
        lab[r] = np.where(lab[r] == j[:, None], i[:, None], lab[r])
    return lab


def bloc_stats(blab, w, it, sal, A, B):
    """Per bloc (R, B): size σ, centroid and salience (clout-weighted), mean approval and cohesion
    Q = (1 − Δ)·(1 − 0.5·sd(A)) (§4.14, GOV-102)."""
    oh = (blab[:, :, None] == np.arange(B)).astype(float)                  # (R, F, B)
    cnt = oh.sum(1)
    wf = w[:, :, None] * oh
    sigma = wf.sum(1)
    wn = np.where(sigma[:, None, :] > 1e-12, wf / np.maximum(sigma[:, None, :], 1e-300), oh / np.maximum(cnt[:, None, :], 1))
    cent = np.einsum("rfb,rfa->rba", wn, it)
    salB = np.einsum("rfb,fa->rba", wn, sal)
    AB = np.einsum("rfb,rf->rb", wn, A)
    idx = np.clip(blab, 0, B - 1)
    cf = np.take_along_axis(cent, idx[:, :, None], 1)
    sf = np.take_along_axis(salB, idx[:, :, None], 1)
    df = dist_one(it, sal[None], cf, sf)
    Delta = np.einsum("rfb,rf->rb", wn, df)
    var = np.einsum("rfb,rf->rb", wn, (A - np.take_along_axis(AB, idx, 1)) ** 2)
    Q = np.where(cnt > 0, (1 - Delta) * (1 - 0.5 * np.sqrt(np.maximum(var, 0))), 0.0)
    return dict(sigma=sigma, Q=Q, A=AB, cnt=cnt, cent=cent, salB=salB, Delta=Delta, sdA=np.sqrt(np.maximum(var, 0)))


def cohesion_one(it_r, sal, w_r, A_r, mask):
    """Q of one candidate set treated as one bloc (no-confidence check)."""
    lab = np.where(mask, 0, -1)[None]
    return float(bloc_stats(lab, w_r[None], it_r[None], sal, A_r[None], 1)["Q"][0, 0])


def campaign_term(g, k):
    """§4.5 cmp_f: k·(Q_C − Q̄_O) for coalition members, k·(Q_B(f) − Q_C) otherwise (σ-weighted opposition mean)."""
    F = Pr.NF
    sO = np.where(g.isopp, g.sigma, 0)
    QO = (sO * g.Q).sum(1) / np.maximum(sO.sum(1), 1e-12)
    Qown = np.take_along_axis(g.Q, np.clip(g.blab, 0, F), 1)
    return np.where(g.C, k * (g.Q_C - QO)[:, None], k * (Qown - g.Q_C[:, None])) * g.active


def overton_drift(g, P):
    """§4.3a pull toward the window and push away from its center, per salient axis (R, F, A) each."""
    if not P.get("overton", True):
        z = np.zeros_like(g.ideal)
        return z, z
    salb = g.sal[None] > 0
    sh = g.sal / g.sal.max(1, keepdims=True)
    gap = g.ideal - g.o[:, None, :]
    agap = np.abs(gap)
    w = g.w[:, None, None]
    gf = g.g_f[:, :, None]
    step = np.minimum(P["delta_O"] * (1 + gf) / 2 * sh[None], np.maximum(agap - w, 0))
    pull = np.where(salb & (agap > w), -np.sign(gap) * step, 0.0)
    elected = g.T["succ"][g.pid] == 0
    dcap = np.where(elected, 1 - 0.5 * (1 - np.exp(-g.age / P["age_dcap"])), 1.0)
    dirn = np.where(agap < 0.05, np.sign(Pr.IDEAL0[None] - g.o[:, None, :]), np.sign(gap))
    amt = P["delta_P"] * np.maximum(0, -gf) * (1 + 0.5 * ~g.C)[:, :, None] * dcap[:, None, None] * sh[None]
    push = np.where(salb, dirn * amt, 0.0)
    return pull, push


def norm_rows(b):
    """Normalize along the faction axis (axis 1); all-zero rows stay zero."""
    s_ = b.sum(1, keepdims=True)
    return b / np.where(s_ > 0, s_, 1.0)


def coup_logit(P, Lam, kappa, R, L, H, chi, shifts, C):
    """§4.6 coup logit per faction (R, F); shifts = active crisis terms (R,)."""
    return (P["c0"] + P["cL"] * (-Lam) + P["cK"] * kappa
            + (P["cR"] * R + P["cLg"] * (1 - L) + P["cH"] * H - P["cX"] * chi + shifts)[:, None]
            + P["c_praetorian"] * kappa * C * (chi == 0)[:, None])


def sigmoid(z):
    return 1 / (1 + np.exp(-np.clip(z, -50, 50)))


def preset_distance(a, b):
    """§4.9 D between two presets: electorate share moved + institution-weight L1/2 + fairness and ρ moves / 2."""
    dS = abs((St.pop_shares(0) * (Pr.franchise_v(b["franchise"]) - Pr.franchise_v(a["franchise"]))).sum())
    phi = lambda p: p["succ"][2] if p["succ"][0] == "elected" else 0.0
    return float(dS + np.abs(b["W"] - a["W"]).sum() / 2 + abs(phi(b) - phi(a)) / 2 + abs(b["rho"] - a["rho"]) / 2)


def norm_cdf(z):
    from math import erf
    return 0.5 * (1 + np.vectorize(erf)(z / np.sqrt(2)))


def T_ethics(g):
    """Ethics center e per run: the preset's own instrument axes (§4.7 box center) [D]."""
    x = g.T["x"][g.pid].copy()
    return np.tanh((x - Pr.X0[None]) @ Pr.MAP.T)


def shift_to_sigma(U, c, target, u_s, iters=60):
    """Uniform shift Δ per run so that Σ_f c_f tanh((U_f + Δ)/u_s) = target (bisection, §4.12)."""
    lo, hi = np.full(U.shape[0], -5.0), np.full(U.shape[0], 5.0)
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        val = (c * np.tanh((U + mid[:, None]) / u_s)).sum(1)
        lo, hi = np.where(val < target, mid, lo), np.where(val < target, hi, mid)
    return 0.5 * (lo + hi)


# ---------- §4.7 gate for budget/law changes (pure given the state)
def gate_change(g, x_new, scope_bit, project_material=True):
    """Return (allowed (R,), blocking institution or -1 (R,)) under the §4.15 margin (α ≡ 0: v0.7's Σ ≥ −τ rule). The
    blocking institution is the one with the smallest margin (ties: lowest index)."""
    dU = delta_U(g, x_new, project_material)
    dV, _ = stake(g, x_new)
    m, _, has = margins(g, dU, dV, scope_bit)
    blocks = has & (m < 0)
    first = np.where(blocks.any(1), np.where(blocks, m, np.inf).argmin(1), -1)
    return ~blocks.any(1), first


# ---------- §4.9 reform as a staged project
class Reform:
    """One target preset for every run that proposes it. Fallback 'decree' after a veto if allowed."""

    def __init__(self, g, runs, target_pid, D, fallback_decree=False, force=False):
        n = g.n
        self.active = np.zeros(n, bool); self.active[runs] = True
        self.target, self.D = target_pid, D
        self.pi = np.zeros(n); self.ticks = np.zeros(n); self.low = np.zeros(n)
        self.result = np.full(n, "", dtype=object); self.t_done = np.full(n, -1)
        self.fallback = fallback_decree
        self.sup_log = []; self.src = g.pid.copy(); self.force = force   # force: test override (support and vetoes pass)
        g.PC[runs] -= 10 * D

    def clout_under(self, g, pid_new):
        old = g.pid.copy(); state = (g.q_lag.copy(), g.cminus.copy(), getattr(g, "seats", None))
        g.pid = np.full(g.n, pid_new)
        seats = g.seats; g.seats = None                           # new rules: seats from votes under the new franchise
        g.power(); c_new = g.c.copy()
        if g.P.get("expected_exec", True) and g.T["succ"][pid_new] == 0:
            # G-16 "strength to concede": the coalition keeps the executive only if it expects to win under the new rules
            pi_f = sigmoid(g.P["k_e"] * g.A + g.P["b_e"] * (2 * g.C - 1))
            V = (g.cv * pi_f * g.active).sum(1)
            self.p_keep = norm_cdf((V - g.T["theta"][pid_new]) / g.P["sigma_win"])
            ex = g.Weff[:, Pr.EXE][:, None] * g.q[:, :, Pr.EXE]
            opp = (~g.C) * g.cminus * g.active; opp = opp / np.maximum(opp.sum(1, keepdims=True), 1e-12)
            c_new = c_new + (1 - self.p_keep)[:, None] * (opp * ex.sum(1, keepdims=True) - ex)
        g.pid = old; g.q_lag, g.cminus = state[0], state[1]; g.seats = seats
        g.power()
        return c_new

    def survival_gain(self, g):
        """G-16 concession: annual irregular-exit hazard now minus under the target (legitimacy at the target's L*)."""
        P, T, tg = g.P, g.T, self.target
        Dn = g.D.copy()
        Dn[:, 0] = T["phi"][tg] * np.sqrt((g.e["pop"] * T["v"][tg]).sum()) * (T["succ"][tg] == 0)
        dL = (T["legit"][tg] * Dn).sum(1) - (T["legit"][g.pid] * g.D).sum(1)
        chi_t = (2 - T["x"][tg][Pr.IX["civmil"]]) / 2
        lc_new = g.lc - P["cLg"] * dL[:, None] - P["cX"] * (chi_t - g.chi)[:, None]
        pc_new = np.where(g.p_coup > 0, sigmoid(lc_new), 0)
        pr_new = sigmoid(np.log(g.p_rev / (1 - g.p_rev)) - P["rLg"] * dL)
        now = 1 - (1 - g.p_coup.sum(1) - g.p_rev) ** 12
        new = 1 - (1 - np.minimum(pc_new.sum(1) + pr_new, 1)) ** 12
        return now - new

    def stake(self, g):
        """ΔV_i of the reform (§4.15): weight and autonomy moves to the target, and the judiciary's norm term when the
        target lowers φ, the franchise or judicial independence."""
        T, tg = g.T, self.target
        x_t = np.broadcast_to(T["x"][tg], g.x.shape).copy()
        S_t = (g.e["pop"] * T["v"][tg]).sum()
        lowers = (T["phi"][tg] < T["phi"][g.pid] - 1e-12) | (S_t < g.S_share - 1e-12)
        return stake(g, x_t, W_new=np.broadcast_to(T["W"][tg], g.alpha.shape), pid_new=np.full(g.n, tg), lowers=lowers)[0]

    def step(self, g):
        P = g.P
        act = self.active
        if not act.any():
            return
        c_new = self.clout_under(g, self.target)
        xx = g.x.copy(); xx[:, Pr.IX["franchise"]] = (g.e["pop"] * g.T["v"][self.target]).sum()
        xx[:, Pr.IX["fairness"]] = g.T["phi"][self.target]; xx[:, Pr.IX["spoils"]] = g.K
        p_new = np.tanh((xx - Pr.X0[None]) @ Pr.MAP.T)
        dide = (ideology_axes(p_new, g.ideal, g.sal, g.omega, P["r_ind"]) - ideology_axes(g.p, g.ideal, g.sal, g.omega, P["r_ind"])).sum(2)
        eps = P.get("reform_eps", 0.01)                        # G-17: avoid ln(c_new/0) blow-up
        dU = P["w_clout_reform"] * np.log((c_new + eps) / (g.c + eps)) * g.active + dide
        dU = dU + P["k_surv"] * (g.C * g.active) * self.survival_gain(g)[:, None]   # G-16 concession term
        dU = dU + g.T["disc"][g.pid][:, None] * g.C * g.Lam * P["u_s"]                 # G-16 party discipline
        self.dU = dU
        sup = (g.c * sigmoid(P["k_reform"] * dU / P["u_s"])).sum(1)
        self.sup_log.append(float(sup[act].mean()))
        thr = g.T["theta_r"][g.pid] - 2.0 * self.force
        self.pi = np.where(act, self.pi + P["v0_reform"] * (sup - thr) / max(self.D, 0.25), self.pi)
        back = g.rg_ref.uniform(size=g.n) < sigmoid(-5 + 3 * g.R)
        self.pi = np.where(act & back, self.pi - 0.1, self.pi)
        self.ticks += act; self.low = np.where(act & (sup < thr), self.low + 1, 0)
        g.PC = np.where(act, np.maximum(g.PC - 1, 0), g.PC)
        stall = act & (((self.pi <= 0) & (self.ticks >= 6)) | (self.low >= 12))
        self.finish(g, stall, "stall", failed=True)
        ready = self.active & (self.pi >= 1)
        if ready.any():
            dV = self.stake(g)
            m, fac, has = margins(g, dU, dV, Pr.VR)
            vet = has & (m < 0)
            veto = vet.any(1) & (not self.force)
            self.resists = vet & (fac + g.T["tau"][g.pid] >= 0)
            if g._ev:
                g._ev["institution_resists"] |= ready & self.resists.any(1) & (not self.force)
            blocked = ready & veto
            if self.fallback:
                dec = np.where(blocked)[0]
                self.apply(g, dec, decree=True, dV=dV); self.result[dec] = "decree"; self.t_done[dec] = g.t
                self.active[dec] = False
            else:
                self.finish(g, blocked, "veto", failed=True)
            ok = np.where(ready & ~veto)[0]
            self.apply(g, ok, decree=False, dV=dV); self.result[ok] = "ratified"; self.t_done[ok] = g.t
            self.active[ok] = False

    def finish(self, g, mask, label, failed):
        if mask.any():
            g.L[mask] = np.maximum(g.L[mask] - 0.03 * self.D, 0)
            self.result[mask] = label; self.t_done[mask] = g.t; self.active[mask] = False
            if g._ev:
                g._ev["reform"] |= mask

    def apply(self, g, runs, decree, dV=None):
        if len(runs) == 0:
            return
        if dV is not None:                                         # §4.15 morale shock for every moved stake
            g.morale[runs] = np.clip(g.morale[runs] + np.tanh(dV[runs] / g.P["u_s"]), -1, 1)
        if g._ev:
            g._ev["reform"][runs] = True
        c_old = g.c[runs].copy()
        c_new = self.clout_under(g, self.target)[runs]
        g.pid[runs] = self.target
        g.seats = None; g.power()                                  # elections under the new rules re-seat everyone
        g.seats[runs] = g.votes[runs]
        g.prev_pid[runs] = self.src[runs]
        if decree:
            g.L[runs] = np.maximum(g.L[runs] - (0.2 + 0.2 * self.D), 0); g.decree_t[runs] = 24; g.decreeD[runs] = self.D
            g.age[runs] = 0; g.consD[runs] = self.D; g.cons_t[runs] = 0
        else:
            g.L[runs] = np.maximum(g.L[runs] - 0.15 * self.D, 0); g.trans[runs] = np.ceil(6 + 12 * self.D)
            g.consD[runs] = self.D; g.cons_t[runs] = np.inf; g.age[runs] *= 1 - min(1, self.D)
        loss = np.minimum(0, np.log(np.maximum(c_new, 1e-6) / np.maximum(c_old, 1e-6)))
        g.grv[runs] += 0.4 * loss * g.active[runs]
        g.elec_timer[runs] = np.maximum(g.T["period"][self.target], 1)


# ---------- §4.12 macro tier
class Macro:
    """Reduced form: Σ, L, R, K and hazards with no factions."""

    def __init__(self, preset_ids, seed=1, P=None, band="Medium", presets=None):
        self.P = P_DEFAULT | (P or {})
        self.T = make_table(presets or Pr.PRESETS)
        n = self.n = len(preset_ids)
        ss = np.random.SeedSequence(seed).spawn(6)
        self.rg_econ, self.rg_sig, self.rg_coup, self.rg_res, self.rg_rev, self.rg_ext = (np.random.Generator(np.random.PCG64(s)) for s in ss)
        self.pid = np.array(preset_ids, int)
        self.Sig = np.full(n, SIG0[band]); self.L = np.full(n, L0[band]); self.R = np.zeros(n); self.H = np.zeros(n)
        self.K = self.T["x"][self.pid, Pr.IX["spoils"]].copy(); self.age = np.full(n, 240.0)
        self.g = np.full(n, self.P["g_mean"]); self.g_bar = self.g.copy(); self.infl = np.full(n, self.P["infl_mean"])
        self.pi_bar = self.infl.copy(); self.mil = np.array([macro_military(self.T, p) for p in self.pid])
        self.purge = np.zeros(n)
        off = self.P.get("macro_offsets") or {}                  # G-18: per-preset intercepts fitted to high fidelity
        names = self.T["names"]
        self.off_c = np.array([off.get(nm, (0.0, 0.0, 0.5))[0] for nm in names])
        self.off_r = np.array([off.get(nm, (0.0, 0.0, 0.5))[1] for nm in names])
        self.succ = np.array([off.get(nm, (0.0, 0.0, P_DEFAULT["macro_success"]))[2] for nm in names])
        self.rec = {}

    def step(self, t):
        P, T, n = self.P, self.T, self.n
        pid0 = self.pid.copy()
        self.g = P["g_mean"] + P["g_rho"] * (self.g - P["g_mean"]) + P["g_sd"] * np.sqrt(1 - P["g_rho"] ** 2) * self.rg_econ.standard_normal(n)
        self.infl = P["infl_mean"] + 0.95 * (self.infl - P["infl_mean"]) + P["infl_sd"] * 0.31 * self.rg_econ.standard_normal(n)
        self.g_bar += (self.g - self.g_bar) / P["tau_perf"]; self.pi_bar += (self.infl - self.pi_bar) / P["tau_perf"]
        sig_star = np.clip(P["macro_s0"] + 3 * (self.g - self.g_bar) - 2 * (self.infl - self.pi_bar) + 0.4 * (self.L - 0.5)
                           - 0.3 * self.K, -0.95, 0.95)
        self.Sig += (sig_star - self.Sig) / P["macro_tau"] + P["macro_sigma"] * self.rg_sig.standard_normal(n)
        self.Sig = np.clip(self.Sig, -0.99, 0.99)
        elected = T["succ"][self.pid] == 0
        D = np.stack([np.where(elected, T["phi"][self.pid], 0), sigmoid(4 * (self.g - self.g_bar) - 3 * (self.infl - self.pi_bar)),
                      1 - np.exp(-self.age / 240), np.full(n, 0.6)], 1)
        self.L += ((T["legit"][self.pid] * D).sum(1) - self.L) / P["tau_L"]
        self.R += (0.8 * np.maximum(0, -self.Sig) * (1 - 0.5 * self.L) - self.R) / P["tau_R"]
        self.K += (self.T["x"][self.pid, Pr.IX["spoils"]] - self.K) / P["tau_K"]
        self.H *= np.exp(-1 / P["tau_H"]); self.age += 1
        chi = (2 - T["x"][self.pid, Pr.IX["civmil"]]) / 2
        lc = (P["c0"] + P["cL"] * (-self.Sig) + P["cK"] * self.mil + P["cR"] * self.R + P["cLg"] * (1 - self.L)
              + P["cH"] * self.H - P["cX"] * chi + P["macro_coup_k"] + self.off_c[self.pid])
        att = (self.rg_coup.uniform(size=n) < sigmoid(lc)) & (self.purge == 0)
        self.purge = np.maximum(self.purge - 1, 0)
        ok = att & (self.rg_res.uniform(size=n) < self.succ[self.pid])
        lr = P["r0"] + P["rR"] * self.R + P["rLg"] * (1 - self.L) - P["rK"] * self.mil * (self.Sig >= 0) + self.off_r[self.pid]
        rv = ~att & (self.rg_rev.uniform(size=n) < sigmoid(lr))
        rok = rv & (self.rg_res.uniform(size=n) < self.R / (self.R + self.mil * (self.Sig >= 0) + 0.1))
        for r in np.where(ok)[0]:
            self.pid[r] = T["coup"][self.pid[r]]; self.L[r] = 0.25; self.H[r] += 1; self.age[r] = 0
            self.Sig[r] = max(self.Sig[r], 0.2)
        for r in np.where(att & ~ok)[0]:
            self.H[r] += 1; self.purge[r] = 24
        for r in np.where(rok)[0]:
            self.pid[r] = Pr.PIDX["single_party"]; self.L[r] = 0.4; self.age[r] = 0; self.Sig[r] = max(self.Sig[r], 0.2)
        tgt = T["extr"][self.pid]                                      # G-13 extrication, same logit as high fidelity
        le = P["ext_0"] + P["ext_age"] * (1 - np.exp(-self.age / P["tau_fat"])) + P["ext_perf"] * (1 - D[:, 1]) + P["ext_L"] * (1 - self.L)
        ext = (tgt >= 0) & ~ok & ~rok & (self.rg_ext.uniform(size=n) < sigmoid(le))
        self.pid[ext] = tgt[ext]; self.age[ext] = 0
        self.mil = np.array([macro_military(T, p) for p in self.pid])
        for k, v in dict(pid=pid0, coup_att=att, coup_ok=ok, rev_att=rv, rev_ok=rok, ext_ok=ext,
                         elec=np.zeros(n, bool), elec_lost=np.zeros(n, bool), Sigma=self.Sig, L=self.L, R=self.R).items():
            self.rec.setdefault(k, []).append(np.array(v, copy=True))

    def run(self, T=St.T_TOTAL):
        for t in range(T):
            self.step(t)
        self.rec = {k: np.stack(v, 1) for k, v in self.rec.items()}
        return self


def macro_military(T, pid):
    """macro_military_share: the preset's security weight scaled to a coercion-share proxy [D]."""
    return float(np.clip(T["W"][pid, Pr.SEC] / 0.45, 0, 1)) * 0.7
