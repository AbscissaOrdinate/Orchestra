"""WS-04 v0.5 §4 as a NumPy model, vectorized over runs (leading axis R).

Gov(...).run(T) advances econ stub + governance one month per tick and records per-tick metrics.
Equation references are to docs/specs/WS-04-governance.md. Prototype-only simplifications:
  * lobbies (§4.11) and foreign terms are off (no WS-06 stub beyond war burden);
  * one polity per run; coalition-based control mixes use the previous tick's c⁻ (FINDINGS G-3);
  * the neutral player script keeps the coalition and re-forms it greedily only when it falls below θ.
"""
import numpy as np
import presets as Pr
import stubs as St
from params import P as P_DEFAULT

SIG0 = {"VeryLow": -0.4, "Low": -0.2, "Medium": 0.0, "High": 0.2, "VeryHigh": 0.4}
L0 = {"VeryLow": 0.20, "Low": 0.35, "Medium": 0.50, "High": 0.65, "VeryHigh": 0.80}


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
        self.t = 0
        # first econ tick and settle the start state (§4.12): coalition, EMAs, baseline shift to Σ0
        self.e = self.econ.step(0, self.x, self.K, self.out)
        self.cminus = np.full((n, Pr.NF), 1.0 / Pr.NF)
        self.q_jud = None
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
        self.b = -(1 - self.P["kappa_adapt"]) * t0["pub"]
        self.power()
        U0 = self.utility(t0, adapt=False)
        self.b += shift_to_sigma(U0, self.c * self.active, SIG0[band], self.P["u_s"])[:, None]
        self.A = np.tanh(self.utility(t0, adapt=False) / self.P["u_s"]); self.Lam = self.A.copy()
        self.rec = {}

    # ---------- §4.2 membership, control, clout
    def membership(self):
        a = Pr.AFF[None] * self.active[:, :, None]
        for f in (Pr.NAVY, Pr.AERO):               # inactive services fold into Military
            a[:, Pr.ARMY] += Pr.AFF[f][None] * (~self.active[:, f])[:, None]
        return a / np.maximum(1.0, a.sum(1, keepdims=True))

    def power(self):
        T, e, pid = self.T, self.e, self.pid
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
        n_ = lambda b: b / np.where(b.sum(1, keepdims=True) > 0, b.sum(1, keepdims=True), 1.0)
        empty = ~self.C.any(1, keepdims=True)
        coal_n = n_(np.where(empty, self.cminus, self.C * self.cminus))   # caretaker basis when there is no government
        phi = T["phi"][pid][:, None]
        q = np.zeros_like(basis)
        q[:, :, Pr.LEG] = phi * n_(basis[:, :, Pr.LEG]) + (1 - phi) * coal_n
        q[:, :, Pr.BUR] = (1 - self.K[:, None]) * n_(b_bur) + self.K[:, None] * coal_n
        press = self.x[:, Pr.IX["press"]][:, None]
        q[:, :, Pr.MED] = np.where(press < 0.5, n_(b_med), np.where(press < 1.5, 0.5 * n_(b_med) + 0.5 * coal_n, coal_n))
        q[:, :, Pr.IND] = n_(b_ind); q[:, :, Pr.OLI] = n_(b_oli)
        q[:, :, Pr.SEC] = n_(coer); q[:, :, Pr.CLG] = n_(b_clg)
        q[:, :, Pr.REG] = phi * n_(b_reg) + (1 - phi) * coal_n            # unfair elections: regional posts by patronage
        if self.q_jud is not None:
            q[:, :, Pr.JUD] = self.q_jud
        else:
            q[:, :, Pr.JUD] = coal_n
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
        wne = W.copy(); wne[:, Pr.EXE] = 0
        cminus = (q * wne[:, None]).sum(2) / np.maximum(wne.sum(1, keepdims=True), 1e-12)
        q[:, :, Pr.EXE] = n_(np.where(empty, cminus, self.C * cminus))   # caretaker executive when C is empty (G-23)
        self.cminus, self.q, self.Weff = cminus, q, W
        self.c = (q * W[:, None]).sum(2)
        self.kappa = q[:, :, Pr.SEC]
        self.cv = n_(votes)
        jud_tau = np.where(self.x[:, Pr.IX["judicial"]] >= 0.5, 120.0, 12.0)[:, None]
        base = self.q_jud if self.q_jud is not None else q[:, :, Pr.EXE]
        self.q_jud = n_(base + (q[:, :, Pr.EXE] - base) / jud_tau)
        self.S_share = (e["pop"][None] * v).sum(1)
        self.W_people = T["rho"][pid] * self.S_share

    # ---------- §4.3 axes
    def axes(self):
        x = self.x.copy()
        x[:, Pr.IX["spoils"]] = self.K
        x[:, Pr.IX["franchise"]] = self.S_share
        x[:, Pr.IX["fairness"]] = self.T["phi"][self.pid]
        self.p = np.tanh((x - Pr.X0[None]) @ Pr.MAP.T)

    # ---------- §4.4 utility terms
    def terms(self):
        P, e = self.P, self.e
        mp = self.m * e["pop"][None, None]
        core = mp * e["y"][:, None]
        wcore = core / np.maximum(core.sum(2, keepdims=True), 1e-300)
        self.h = mp.sum(2)
        self.yf = np.where(self.h > 1e-12, np.maximum((wcore * e["y"][:, None]).sum(2), 1e-9), 1.0)
        mat = (wcore * e["g12"][:, None]).sum(2)
        pub = P["beta_public"] * e["G_pc"][:, None] / self.yf
        kC = self.C * self.c
        kC = kC / np.maximum(kC.sum(1, keepdims=True), 1e-12)
        r_alloc = getattr(self, "r_alloc", None)
        share = kC if r_alloc is None else r_alloc
        ratio = self.C * e["rents"][:, None] * np.where(kC > 0, share / np.maximum(kC, 1e-12), 0) / (
            np.maximum(self.W_people, 1e-4)[:, None] * self.yf)
        prv = ratio if P["prv_form"] == "linear" else P["prv_max"] * ratio / (P["prv_half"] + ratio)
        d = np.where(Pr.SALIENT[None], self.p[:, None, :] - self.ideal, 0.0)
        ide = -(P["omega"] * np.where(Pr.SALIENT[None], d ** 2 - P["r_ind"] ** 2, 0.0)).sum(2)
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
        return dict(mat=mat, pub=pub, prv=prv, ide=ide, lin=lin, war=war)

    def utility(self, t, adapt=True):
        k = self.P["kappa_adapt"]
        pubA = t["pub"] - k * (self.ema_pub if adapt else t["pub"])
        prvA = t["prv"] - k * (self.ema_prv if adapt else t["prv"])
        self.prvA = prvA
        return t["mat"] + pubA + prvA + t["ide"] + t["lin"] + t["war"] + self.grv + getattr(self, "b", 0.0)

    # ---------- coalition formation (§4.5)
    def form_coalition(self, runs, seed_f, require=None):
        """Greedy: seed, then add factions by ideal distance to the coalition ideal until Σ c⁻ ≥ θ."""
        C = np.zeros((self.n, Pr.NF), bool)
        theta = self.T["theta"][self.pid]
        pol = getattr(self, "p", np.zeros((self.n, Pr.NA)))
        if require is None and hasattr(self, "Lam") and self.P.get("join_rule_all", True):
            require = self.Lam >= self.P["lam_join"]          # G-9: every formation path uses Λ_join
        for r, s0 in zip(runs, np.broadcast_to(seed_f, len(runs))):
            ok = self.active[r] if require is None else (self.active[r] & require[r])
            if require is not None and self.cminus[r, ok].sum() + self.cminus[r, s0] < theta[r]:
                ok = self.active[r]                                # cannot reach θ with willing factions: relax
            ok = ok.copy(); ok[s0] = True
            members = [s0]
            while self.cminus[r, members].sum() < theta[r] - 1e-12:
                cand = [f for f in range(Pr.NF) if ok[f] and f not in members]
                if not cand:
                    break
                w = self.cminus[r, members] / max(self.cminus[r, members].sum(), 1e-12)
                ideal_C = (w[:, None] * np.where(Pr.SALIENT[members], self.ideal[r, members], pol[r])).sum(0)
                dist = [np.abs(np.where(Pr.SALIENT[f], self.ideal[r, f], pol[r]) - ideal_C)[Pr.SALIENT[f] | Pr.SALIENT[members].any(0)].mean()
                        for f in cand]
                members.append(cand[int(np.argmin(dist))])
            C[r, members] = True
        return C[runs] if len(runs) < self.n else C

    def set_coalition(self, runs, Cnew):
        self.C[runs] = Cnew if Cnew.shape[0] == len(runs) else Cnew[runs]
        self.leave[runs] = 0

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
        if self.policy is not None:
            self.policy(t, self)
        self.pid_start = self.pid.copy()
        self.e = e = self.econ.step(t, self.x, self.K, self.out)
        if t >= Pr.DISARM_START:
            self.active[:, Pr.DISARM] = True
        self.power(); self.axes()
        tm = self.terms()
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
        # -- coalition departure and minority (§4.5)
        self.leave = np.where(self.C & (Lam < P["lam_leave"]), self.leave + 1, 0)
        left = self.C & (self.leave >= P["leave_ticks"])
        self.C &= ~left
        theta = T["theta"][self.pid]
        minority = (self.C * self.cminus).sum(1) < theta - 1e-12
        elected = T["succ"][self.pid] == 0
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
        # -- elections
        self.elec_timer -= elected
        due = elected & (self.elec_timer <= 0)
        eps = self.rg_elec.normal(0, P["sigma_e"], n)
        pi_f = 1 / (1 + np.exp(-(P["k_e"] * A + P["b_e"] * (2 * self.C - 1))))
        V = (self.cv * pi_f * self.active).sum(1) + eps
        phi = T["phi"][self.pid]
        Vrep = phi * V + (1 - phi) * np.maximum(V, theta + 0.1)
        lost = due & (Vrep < theta)
        if lost.any():
            runs = np.where(lost)[0]
            seed = (self.cv * (1 - pi_f) * self.active).argmax(1)[runs]
            self.set_coalition(runs, self.form_coalition(runs, seed))
        # the winner forms a government: re-form if the retained coalition is still short of θ
        short = due & ~lost & ((self.C * self.cminus).sum(1) < theta - 1e-12)
        if short.any():
            runs = np.where(short)[0]
            seed = (self.C * self.cminus).argmax(1)[runs]
            self.set_coalition(runs, self.form_coalition(runs, seed))
        self.seats = np.where(due[:, None], self.votes, self.seats)
        self.elec_timer = np.where(due, T["period"][self.pid], self.elec_timer)
        self.on_schedule = np.where(due, True, self.on_schedule)
        # -- succession (non-electoral)
        u_s = self.rg_succ.uniform(size=n)
        mu = np.where(T["succ"][self.pid] == 1, P["mu_hereditary"], T["mu"][self.pid])
        succ = ~elected & (u_s < 1 / mu)
        self.window = np.where(succ, 3, np.maximum(self.window - 1, 0))
        self.C &= ~(succ[:, None] & (Lam < 0))
        # -- legitimacy (§4.6)
        a60 = 1 / P["tau_perf"]
        self.g_bar += (e["growth"] - self.g_bar) * a60; self.pi_bar += (e["infl"] - self.pi_bar) * a60
        self.u_bar += (e["unemp"] - self.u_bar) * a60
        D = np.zeros((n, 4))
        D[:, 0] = np.where(elected & self.on_schedule, phi * np.sqrt(self.S_share), 0)
        D[:, 1] = sigmoid(4 * (e["growth"] - self.g_bar) - 3 * (e["infl"] - self.pi_bar) - 2 * (e["unemp"] - self.u_bar))
        D[:, 2] = (1 - np.exp(-self.age / 240)) * (0.5 + 0.5 * sbar[:, Pr.CLG])
        ethics = T_ethics(self)
        dist = np.sqrt((np.where(Pr.SALIENT[None], self.ideal - ethics[:, None], 0) ** 2).sum(2))
        D[:, 3] = 1 - (self.c * dist).sum(1) / (2 * np.sqrt(3))
        med = self.q[:, :, Pr.MED]; m_eff = 0.3 + 0.7 * (self.C * med).sum(1)
        Lstar = (T["legit"][self.pid] * D).sum(1) + P["unity_L"] * self.unity * m_eff
        self.L = np.clip(self.L + (Lstar - self.L) / P["tau_L"], 0, 1)
        self.D = D
        # -- unrest
        ilaw = self.x[:, Pr.IX["intsec_law"]]
        psi = np.minimum(P["psi_cap"], 0.2 * ilaw + 0.1 * self.x[:, Pr.IX["int_security"]] / 0.01) * sbar[:, Pr.SEC]
        Rstar = np.clip((1 - psi) * (1 - 0.5 * self.L) * (self.h * Pr.MOBIL * np.maximum(0, -A)).sum(1), 0, 1)
        Rstar *= 1 - P["unity_R"] * self.unity * m_eff
        self.R += (Rstar - self.R) / P["tau_R"]
        # -- corruption
        jud = (self.x[:, Pr.IX["judicial"]] >= 0.5).astype(float)
        cap = np.clip(0.4 * self.x[:, Pr.IX["admin"]] / 0.01 + 0.3 * jud
                      + 0.3 * sbar[:, Pr.BUR] * (1 - (self.C * self.q[:, :, Pr.BUR]).sum(1)), 0, 1)
        self.K_floor = 0.6 * (1 - cap)
        self.K += (np.maximum(self.x[:, Pr.IX["spoils"]], self.K_floor) - self.K) / P["tau_K"]
        # -- hazards (§4.6)
        self.H *= np.exp(-1 / P["tau_H"])
        cons = np.log(1 + (self.consD / P["D_g"]) ** 2) * np.exp(-np.where(np.isfinite(self.cons_t), self.cons_t, 0) / P["tau_cons"])
        in_cons = (self.trans > 0) | (self.cons_t < 3 * P["tau_cons"])
        crisis = (np.log(3) * self.crisis + np.where(in_cons, cons, 0)                      # G-16: convex in D
                  + np.log(1 + 2 * self.decreeD) * (self.decree_t > 0))
        self.in_cons = in_cons.copy()
        self.fat = P["fat_c"] * T["fatigue"][self.pid] * (1 - np.exp(-self.age / P["tau_fat"]))   # G-13
        chi = (2 - self.x[:, Pr.IX["civmil"]]) / 2
        coercive = (self.kappa > 1e-9) & self.active
        can_plot = coercive & ((self.purge == 0) | (not self.P.get("purge_blocks", True)))   # G-10
        lc = coup_logit(P, Lam, self.kappa, self.R, self.L, self.H, chi,
                        crisis + self.fat + np.log(T["wm"][self.pid]) * (self.window > 0), self.C)
        self.lc, self.chi = lc, chi
        p_coup = np.where(can_plot, sigmoid(lc), 0)
        self.p_coup = p_coup
        u = self.rg_coup.uniform(size=(n, Pr.NF))
        hit = u < p_coup
        attempt = hit.any(1)
        initiator = hit.argmax(1)
        lr = P["r0"] + P["rR"] * self.R + P["rLg"] * (1 - self.L) - P["rK"] * (self.kappa * (Lam >= 0)).sum(1) + crisis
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
        for r in np.where(rev_try)[0]:
            kl = (self.kappa[r] * (Lam[r] >= 0)).sum()
            if u_rres[r] < self.R[r] / (self.R[r] + kl + 0.1):
                rev_ok[r] = True
                f0 = int((self.h[r] * Pr.MOBIL * np.maximum(0, -A[r])).argmax())
                newp = Pr.PIDX[Pr.REV_CONST[f0]]
                self.regime_change(np.array([r]), newp, 0.4, 0, np.zeros(Pr.NF, bool))
                self.C[r] = self.form_coalition(np.array([r]), np.array([f0]))[0]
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
        # -- drift (§4.2) and Unity pull (§4.8)
        dpol = np.sign(self.ideal - self.p[:, None, :])
        drift_ok = ~self.C if self.P.get("drift_opposition_only", True) else np.ones_like(self.C)
        away = ((A < 0) & drift_ok)[:, :, None] * Pr.SALIENT[None] * P["delta_drift"] * (-A)[:, :, None] * dpol
        back = (A > 0.3)[:, :, None] * Pr.SALIENT[None] * (P["delta_drift"] / 2) * np.sign(Pr.IDEAL0[None] - self.ideal)
        cw = self.C * self.c; cw = cw / np.maximum(cw.sum(1, keepdims=True), 1e-12)
        ideal_C = (cw[:, :, None] * self.ideal).sum(1)
        pull = (P["unity_pull"] * self.unity * m_eff)[:, None, None] * Pr.SALIENT[None] * np.sign(ideal_C[:, None] - self.ideal)
        new = self.ideal + away + back + pull
        cap = P.get("drift_cap", None)                       # G-11: stay within ±cap of the content default
        if cap is not None:
            new = np.clip(new, Pr.IDEAL0[None] - cap, Pr.IDEAL0[None] + cap)
        self.ideal = np.clip(new, -1, 1)
        # -- political capital, timers, grievance decay
        W_exec = self.Weff[:, Pr.EXE]
        inc = P["pc_base"] * ((self.C * self.c * s).sum(1) / theta) * (0.5 + self.L) * (0.5 + W_exec / 0.4)
        self.PC = np.clip(self.PC + np.where(self.crisis, 0, inc) - 2 * self.unity, 0, P["pc_cap"])
        self.grv *= np.exp(-1 / 24); self.purge = np.maximum(self.purge - 1, 0)
        self.age += 1; self.decree_t = np.maximum(self.decree_t - 1, 0)
        self.cons_t = np.where(self.trans == 1, 0, self.cons_t + (self.trans == 0))   # consolidation clock starts as T ends
        self.trans = np.maximum(self.trans - 1, 0)
        if self.reform is not None:
            self.reform.step(self)
        # -- outputs to the econ stub (§4.10), read next tick
        capw = (self.m * e["pop"][None, None] * e["y"][:, None] * (Pr.KR == Pr.CAPITAL)).sum(2)
        capw = capw / np.maximum(capw.sum(1, keepdims=True), 1e-12)
        self.out["invest"] = (capw * np.clip(A - 0.5 * self.R[:, None], -1, 1)).sum(1)
        self.out["unrest"] = self.R.copy()
        self.record(attempt, coup_ok, rev_try, rev_ok, due, lost)
        self.out["capital_loss"] = np.zeros(n); self.out["output_loss"] = np.zeros(n)
        self.t += 1

    def record(self, att, cok, rtry, rok, due, lost):
        r = self.rec
        for k, v in dict(pid=self.pid_start, coup_att=att, coup_ok=cok, rev_att=rtry, rev_ok=rok, elec=due, elec_lost=lost,
                         L=self.L, R=self.R, Sigma=(self.c * self.A).sum(1), K=self.K, PC=self.PC,
                         pcoup=self.p_coup.sum(1), prev=self.p_rev, ext_ok=self.ext_ok, restored=self.restored,
                         in_cons=self.in_cons).items():
            r.setdefault(k, []).append(np.array(v, copy=True))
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


# ---------- helpers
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
    """Return (allowed (R,), blocking institution or -1 (R,)). Ideology Δ from the proposed axes plus the
    projected material Δ (econ.project) for budget changes; λ_i·Λ_f·u_s discipline bonus for coalition members."""
    P, T = g.P, g.T
    x_old, K = g.x, g.K
    p_old = g.p
    xx = x_new.copy(); xx[:, Pr.IX["spoils"]] = K; xx[:, Pr.IX["franchise"]] = g.S_share
    xx[:, Pr.IX["fairness"]] = T["phi"][g.pid]
    p_new = np.tanh((xx - Pr.X0[None]) @ Pr.MAP.T)
    d_old = np.where(Pr.SALIENT[None], p_old[:, None, :] - g.ideal, 0.0)
    d_new = np.where(Pr.SALIENT[None], p_new[:, None, :] - g.ideal, 0.0)
    dU = -(P["omega"] * np.where(Pr.SALIENT[None], d_new ** 2 - d_old ** 2, 0)).sum(2)
    if project_material:
        rel = g.econ.project(x_old, x_new)                      # (R, K)
        mp = g.m * g.e["pop"][None, None] * g.e["y"][:, None]
        w = mp / np.maximum(mp.sum(2, keepdims=True), 1e-300)
        dU = dU + (w * rel[:, None]).sum(2)
    bonus = T["lam"][g.pid][:, None, :] * (g.C * g.Lam)[:, :, None] * P["u_s"]       # (R, F, I)
    score = (g.q * (dU[:, :, None] + bonus)).sum(1)                                  # (R, I)
    has = (T["veto"][g.pid] & scope_bit) > 0
    blocks = has & (score < -T["tau"][g.pid])
    first = np.where(blocks.any(1), blocks.argmax(1), -1)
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
        old = g.pid.copy(); state = (g.q_jud.copy(), g.cminus.copy(), getattr(g, "seats", None))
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
        g.pid = old; g.q_jud, g.cminus = state[0], state[1]; g.seats = seats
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

    def step(self, g):
        P = g.P
        act = self.active
        if not act.any():
            return
        c_new = self.clout_under(g, self.target)
        e_new = np.tanh((g.T["x"][self.target] - Pr.X0) @ Pr.MAP.T)
        xx = g.x.copy(); xx[:, Pr.IX["franchise"]] = (g.e["pop"] * g.T["v"][self.target]).sum()
        xx[:, Pr.IX["fairness"]] = g.T["phi"][self.target]; xx[:, Pr.IX["spoils"]] = g.K
        p_new = np.tanh((xx - Pr.X0[None]) @ Pr.MAP.T)
        d_old = np.where(Pr.SALIENT[None], g.p[:, None, :] - g.ideal, 0.0)
        d_new = np.where(Pr.SALIENT[None], p_new[:, None, :] - g.ideal, 0.0)
        dide = -(P["omega"] * np.where(Pr.SALIENT[None], d_new ** 2 - d_old ** 2, 0)).sum(2)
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
            bonus = g.T["lam"][g.pid][:, None, :] * (g.C * g.Lam)[:, :, None] * P["u_s"]
            score = (g.q * (dU[:, :, None] + bonus)).sum(1)
            has = (g.T["veto"][g.pid] & Pr.VR) > 0
            veto = (has & (score < -g.T["tau"][g.pid])).any(1) & (not self.force)
            blocked = ready & veto
            if self.fallback:
                dec = np.where(blocked)[0]
                self.apply(g, dec, decree=True); self.result[dec] = "decree"; self.t_done[dec] = g.t
                self.active[dec] = False
            else:
                self.finish(g, blocked, "veto", failed=True)
            ok = np.where(ready & ~veto)[0]
            self.apply(g, ok, decree=False); self.result[ok] = "ratified"; self.t_done[ok] = g.t
            self.active[ok] = False

    def finish(self, g, mask, label, failed):
        if mask.any():
            g.L[mask] = np.maximum(g.L[mask] - 0.03 * self.D, 0)
            self.result[mask] = label; self.t_done[mask] = g.t; self.active[mask] = False

    def apply(self, g, runs, decree):
        if len(runs) == 0:
            return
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
