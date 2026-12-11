"""PT-0 playtest harness (POAM #299, docs/playtest-roadmap.md §3): one polity, 1955 on, over the coupled Python prototypes.
Throwaway: the findings are the deliverable. Python stdlib + NumPy only (the prototypes need SciPy themselves).

    python play.py --script S-A                 new session (log: out/<session>.jsonl)
    python play.py --resume <session>           replay the logged inputs, then carry on (the log is the save)
    python play.py --script S-A --headless 2000 --no-survey   no orders, run to a year, print the end state

One turn = 3 monthly steps (D4). Couplings use existing seams only:
  governance + economy: gov.Gov(..., econ=scenarios.m2a(seed), policy=<hook>); the hook writes the player's levers into g.x
  R&D: the rnd b2_full loop pieces (projects / science / belief / truth), player-chosen starts
  forces: a stub (WS-11 §4.13 lite) kept here
Seams that were missing are wrapped here and listed in FINDINGS.md under "Harness gaps".
Tags: [V] checked in the repo, [R] recalled, [D] design choice (README has the table).
"""
import argparse
import hashlib
import json
import pathlib
import sys
import time
from types import SimpleNamespace

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
GOV_DIR, RND_DIR = HERE.parent / "governance", HERE.parent / "rnd"

# =====================================================================================================================
# PARAMS: every constant of the harness. [D] unless marked.
# =====================================================================================================================
PARAMS = dict(
    start_year=1955,                  # [V] ConOps §3 start scenarios
    months_per_turn=3,                # [D] #297 D4
    pulse_turns=20,                   # [D] engagement pulse every 5 game years
    # --- R&D coupling
    rnd_share_default=0.375,          # [D] defense R&D share of the defense line: 0.015 / 0.04, the rnd stub's 1955 defense R&D [V]
    content_seed=1,                   # [D] rnd content seed (tech ids are the same in every session)
    civil_g_gain=0.0005,              # [D] +0.05 %/yr TFP growth per proven civil tech, through econ.extra_g
    mil_q_gain=1.05,                  # [D] q multiplier per proven military tech
    q_cap=1.5,                        # [V] WS-11 FRC-123: q <= 1.5
    military_domains=(0, 2, 3, 5, 7),  # [D] rnd content has no civil/military tag; guessed from the tranche-1 lines (README)
    # --- forces stub (WS-11 §4.13 lite)
    life_years=20.0,                  # [D] procurement stock depreciates over a 20-year life
    os_rate=0.06,                     # [D] O&S required = 6 %/yr of V
    k_match=2.0,                      # [V] WS-11 §4.13.2: matchup_odds = 1 / (1 + (I_T / I)^k), k = 2
    # --- warnings (print and log when crossed) and crises (what Q7 measures the lead time to)
    warn=dict(debt=0.80, inflation=0.06, unrest=0.10, coup=0.01, deterrence=0.40),   # debt/GDP, inflation, unrest R, coup odds/yr, odds
    warn_rearm=0.9,                   # [D] a warning re-arms when the value is 10 % back inside its threshold
    crisis=dict(inflation=0.15, deterrence=0.25, spread=0.03),   # [D] spread: 300 bp is the economy's stress-index knee [V] model.stress
    wire_fiscal=True,                 # [D] gaps 3-4: realign the economy's budget clock and wire the top rate (False = the prototypes as coupled)
    margin_B=0.02,                    # [D] S-B: coalition clout margin over its threshold
)

SCRIPTS = {   # roadmap §4. d0 = debt/GDP at start; cost_push = (annual rate at 1955, half-life years); threat = [(year, I_T / I_0)]
    "S-A": dict(seed=101, preset="parliamentary_republic", d0=0.40, end_year=1975, cost_push=None,
                threat=[(1955, 1.0)], coalition_margin=None),
    "S-B": dict(seed=202, preset="parliamentary_republic", d0=0.90, end_year=1970, cost_push=(0.004, 5.0),
                threat=[(1955, 1.0)], coalition_margin=PARAMS["margin_B"]),
    "S-C": dict(seed=303, preset="parliamentary_republic", d0=0.40, end_year=1975, cost_push=None,
                threat=[(1955, 1.0), (1960, 1.0), (1975, 2.6)], coalition_margin=None),   # [D] calibrated, README
}

SUBSYSTEM = {   # [D] which subsystem a lever belongs to (Q6: what gets delegated first)
    "defense": "forces", "strategic": "forces", "space": "forces", "civil_rnd": "rnd",
    "education": "budget", "health": "budget", "transfers": "budget", "infrastructure": "budget", "admin": "budget",
    "int_security": "budget", "subsidies": "budget", "top_rate": "taxes", "vat": "taxes", "regulation": "taxes",
}
LINE_NOTES = {   # [V] checked in the prototype code and by a debt sensitivity run (FINDINGS, Harness gaps)
    "franchise": "no effect (gov.axes overwrites it)", "fairness": "no effect (gov.axes overwrites it)",
    "vat": "political only: not wired to revenue in econ_m2a", "regulation": "political only: not wired in the economy",
    "strategic": "political only: not read by the forces stub"}
SURVEY_END = [   # (key, question, roadmap question it informs)
    ("fun", "Fun", ""), ("understood", "Understood why things happened", "Q2"), ("mattered", "Decisions mattered", "Q3"),
    ("time_well_spent", "Time well spent", "Q1 Q5"), ("play_20_more", "Would play another 20 years", ""),
    ("failures_earned", "Failures felt foreseeable and earned", "Q7"), ("trust_rnd", "Trusted the R&D estimates", "Q4"),
    ("forces_mattered", "Force planning mattered without a war", "Q8")]
SURVEY_OPEN = [("annoying", "Most annoying moment?"), ("interesting", "Most interesting decision?"),
               ("delegate_first", "First thing you'd delegate? (Q6)"), ("matched", "Did the outcome match your start expectation?")]
WARNS_FOR = dict(debt=["debt"], inflation=["inflation"], deterrence=["deterrence"], coup=["coup", "unrest"], election=[])   # crisis kind -> warning kinds
VOLATILE = {"secs", "session"}   # log fields left out of the replay hash
STAGES = ["design", "build", "integration test", "test phase", "acceptance"]


# =====================================================================================================================
# Prototype wiring (the governance and rnd prototypes both have params.py, stubs.py and scenarios.py)
# =====================================================================================================================
sys.path.insert(0, str(GOV_DIR))
import econ_m2a as E          # noqa: E402  (loads the economy modules)
import gov as G               # noqa: E402
import presets as Pr          # noqa: E402
import scenarios as S         # noqa: E402

LAST_FINANCE = {}             # economy finance() output of the latest month (wrapper below)


def load_rnd():
    """Import the rnd modules with their own params/stubs, then put the governance ones back (as econ_m2a does)."""
    clash = ("params", "stubs", "scenarios")
    saved = {k: sys.modules.pop(k) for k in clash if k in sys.modules}
    sys.path.insert(0, str(RND_DIR))
    try:
        import belief, content_gen, params, projects, science, stubs, truth   # noqa: E401
        mods = SimpleNamespace(B=belief, CG=content_gen, P=params.P, CLASSES=params.CLASSES, PR=projects, SC=science, STUBS=stubs, T=truth)
    finally:
        sys.path.remove(str(RND_DIR))
        for k in clash:
            sys.modules.pop(k, None)
        sys.modules.update(saved)
    return mods


RND = load_rnd()
if not getattr(E.M.step, "_playtest_wrapper", False):   # gap 1: EconM2a.step drops finance()'s flows and debt terms
    _orig_step = E.M.step

    def _capture(st, ctrl):
        out = _orig_step(st, ctrl)
        LAST_FINANCE.clear(); LAST_FINANCE.update(out)
        return out
    _capture._playtest_wrapper = True
    E.M.step = _capture


def econ_factory(seed, d0, top_rate_path=None):
    """gap 2: EconM2a has no start-debt argument; set D_d before its first step. top_rate_path is m2a's existing seam;
    it is called as top_rate_path(t, start_top_rate)."""
    box = {}
    make = S.m2a(seed, top_rate_path=(lambda t: top_rate_path(t, box["top0"])) if top_rate_path else None)

    def build(n, rng, P):
        econ = make(n, rng, P)
        econ.st["D_d"][:] = d0
        box["top0"] = econ.top0
        return econ
    return build


def wire_fiscal(econ, defaults):
    """gaps 3 and 4. (3) EconM2a.ctrl sends `disc_share` when Gov's t % 12 == 0, but the economy rolls its fiscal year over when its own
    st["t"] % 12 == 0, and Gov's init step puts the two clocks one apart: the budget override is never consumed, so every discretionary
    line (defense included) and the top-rate schedule did nothing. Call ctrl with the economy's own clock, and take spending lines
    relative to the start so that untouched levers leave the default path alone. (4) The top rate reaches revenue and incomes through the
    schedule (top_rate_path); hold the immediate x-based incidence at its start value so the change is not counted twice."""
    disc = [Pr.IX[k] for k in Pr.BUDGET if k != "transfers"]
    top = Pr.IX["top_rate"]
    ctrl0, step0 = econ.ctrl, econ.step

    def ctrl(t, x, K, gov_out):
        xm = x.copy()
        xm[:, disc] = x[:, disc] - defaults[disc] + Pr.X0[disc]
        return ctrl0(econ.st["t"], xm, K, gov_out)

    def step(t, x, K, gov_out):
        xs = x.copy()
        xs[:, top] = defaults[top]
        return step0(t, xs, K, gov_out)
    econ.ctrl, econ.step = ctrl, step


# =====================================================================================================================
# Forces stub (WS-11 §4.13 lite)
# =====================================================================================================================
class Forces:
    """V: procurement stock (GDP-years at the 1955 real level), r: O&S readiness, q: quality, I = V r q (no s, no sigma gates)."""

    def __init__(self, P, threat_pts, defense0):
        self.P, self.pts = P, np.array(threat_pts, float)
        rnd = P["rnd_share_default"]
        os_per_proc = P["os_rate"] * P["life_years"]                      # r = 1 needs O&S share >= os_per_proc * procurement share
        proc = (1 - rnd) / (1 + os_per_proc)
        self.default_split = np.array([proc, os_per_proc * proc, rnd])
        self.split = self.default_split.copy()
        self.V, self.q, self.r = proc * defense0 * P["life_years"], 1.0, 1.0   # start at the steady state of the default budget
        self.os_paid = self.os_req = 0.0
        self.I0 = self.V

    @property
    def I(self):
        return self.V * self.r * self.q

    def month(self, defense, Ybar):
        P = self.P
        proc, os_share, _ = self.split
        self.V = self.V * (1 - 1 / (12 * P["life_years"])) + defense * proc * Ybar / 12
        self.os_paid, self.os_req = defense * os_share * Ybar, P["os_rate"] * self.V
        self.r = min(1.0, self.os_paid / self.os_req) if self.os_req > 0 else 1.0

    def threat(self, year):
        return self.I0 * float(np.exp(np.interp(year, self.pts[:, 0], np.log(self.pts[:, 1]))))

    def odds(self, year):
        return 1 / (1 + (self.threat(year) / max(self.I, 1e-12)) ** self.P["k_match"])

    def terms(self, year):
        return [("V  procurement stock (GDP-yr)", self.V), ("r  O&S paid / required", self.r), ("q  quality", self.q),
                ("I  = V r q", self.I), ("I_T threat (exogenous)", self.threat(year)), ("deterrence odds", self.odds(year))]


# =====================================================================================================================
# R&D: the b2_full loop pieces with the player in place of ai_start
# =====================================================================================================================
class Rnd:
    def __init__(self, P, seed):
        R, self.P = RND, P
        self.c = c = R.CG.make_content(P["content_seed"])
        self.tr = tr = R.T.sample_truth(c, seed, np.arange(1))
        tr.v_own = np.where(np.where(c.tech_basis >= 0, tr.own, tr.works), 1.0, -1.0)
        self.s = s = R.SC.new_state(c, tr, 1, 1)
        R.PR.alloc_projects(s)
        s.gate_evidence = 1.0
        self.draws = R.SC.Draws(seed, np.arange(1), 1, c)
        shape = s.status.shape
        self.stats = SimpleNamespace(spend_dev=np.zeros(shape), spend_penalty=np.zeros(shape), pause_penalty=np.zeros(shape, int))
        self.start_info = {}                                         # tech -> dict of the estimate at start (Q4 evidence)
        self.proven = []                                             # newly proven techs, in order: (tech, month tick)
        civ0, def0 = R.STUBS.budgets(P["start_year"], 0)
        self.e_ref = (civ0 + def0) / R.P["n_fields"]
        s.ema[:] = self.e_ref
        self.short = np.array([t.removeprefix("tech.") for t in c.tech_id])

    # ---- budget: Y x (civil_rnd + defense x rnd share), in rnd money units per month
    def budget(self, year, Ybar, civil_rnd, defense, rnd_share):
        R = RND
        return R.STUBS.GDP_SCALE * Ybar * (civil_rnd + defense * rnd_share) / 12 / R.STUBS.cost_index(year)

    def is_military(self, t):
        return int(self.c.tech_domain[t]) in self.P["military_domains"]

    def find(self, text):
        hit = np.flatnonzero(self.short == text)
        if not len(hit):
            hit = np.flatnonzero([text in n for n in self.short])
        if len(hit) != 1:
            raise ValueError(f"'{text}' matches {len(hit)} techs (use more of the id from `rnd list`)")
        return int(hit[0])

    def estimate(self, t, year):
        """Cost belief -> (bac, P50 and P80 cost, P50 and P80 months, immaturity)."""
        R, s, c = RND, self.s, self.c
        u = R.PR.immaturity(1 + 3 * s.m[0, 0, t])
        bk = tuple(x[0, 0, t][None] for x in s.bk)
        prem = np.exp(max(0.0, c.tech_D[t] - year) / R.P["tau_p"])
        bac = float(c.tech_base_dev[t] * R.B.mean(bk, log=True)[0] * prem)
        (c50, c80), (s50, s80) = R.PR.estimate(bk, np.array([u]))
        months = R.P["t_nominal"]
        return dict(bac=bac, cost50=bac * float(c50[0]), cost80=bac * float(c80[0]), mon50=months * float(s50[0]),
                    mon80=months * float(s80[0]), u=float(u), prem=float(prem))

    def sat(self):
        s, en = self.s, self.tr.enabler
        ok = np.ones(s.status.shape, bool)
        proven = s.status == RND.SC.PROVEN
        for j in range(en.shape[-1]):
            e = np.broadcast_to(np.maximum(en[:, None, :, j], 0), s.status.shape)
            ok &= (en[:, None, :, j] < 0) | np.take_along_axis(proven, e, -1)
        return ok

    def running(self):
        return int((self.s.status == RND.SC.DEV).sum())

    def start(self, t, year, tick, budget_dev):
        R, s = RND, self.s
        status = s.status[0, 0, t]
        if status == R.SC.PAUSED:
            if not self.sat()[0, 0, t]:
                raise ValueError(f"{self.short[t]} is blocked: a required enabler is not proven yet")
            s.status[0, 0, t] = R.SC.DEV
            return "resumed"
        if status != R.SC.KNOWN:
            raise ValueError(f"{self.short[t]} is not startable (status {self.status_name(t)})")
        free = int(R.PR.n_slots(budget_dev)) - self.running()
        if free <= 0:
            raise ValueError(f"no free project slot ({self.running()} running, {int(R.PR.n_slots(budget_dev))} slots at this budget)")
        est = self.estimate(t, year)
        mask = np.zeros(s.status.shape, bool)
        mask[0, 0, t] = True
        s.n_fail[0, 0, t] = 0
        self.stats.spend_dev[0, 0, t] = 0.0
        R.PR.start_projects(s, self.c, self.tr, mask, year, tick, self.draws)
        self.start_info[t] = dict(est, year=year, tick=tick, m=float(s.m[0, 0, t]), pw=float(R.SC.p_works(s, self.c)[0, 0, t]))
        return "started"

    def cancel(self, t):
        s = self.s
        if s.status[0, 0, t] not in (RND.SC.DEV, RND.SC.PAUSED):
            raise ValueError(f"{self.short[t]} is not running")
        s.status[0, 0, t] = RND.SC.KNOWN
        s.killed[0, 0, t] = True

    def status_name(self, t):
        return ("unknown", "known", "running", "paused", "proven")[int(self.s.status[0, 0, t])]

    def month(self, tick, year, budget_dev):
        """One month of the b2_full loop: projects, evidence, science and discovery. Returns events [(kind, tech)]."""
        R, s, c, tr, draws = RND, self.s, self.c, self.tr, self.draws
        before = s.status.copy()
        ev, tested, done, failed = R.PR.project_step(s, c, tr, self.sat(), budget_dev, tick, draws, R.P["m_pause"], self.stats)
        R.SC.push_viability(s, c, ev)
        R.SC.emit(s, tr, tested, draws, tick, 12)
        s.status[done] = R.SC.PROVEN
        nxt = np.zeros(s.status.shape, bool)
        g_next = c.line_tech[c.tech_line, np.minimum(c.tech_gen, c.line_tech.shape[1] - 1)]
        wi, pi, ti = np.nonzero(done & (c.tech_gen < c.ngen[c.tech_line]))
        nxt[wi, pi, g_next[ti]] = True
        R.SC.make_known(s, c, nxt & (s.status == R.SC.UNKNOWN))
        s.dead_counted |= (R.B.p_works(s.bv) < R.P["p_dead_count"]) & (s.status >= R.SC.KNOWN)
        # science gets what the projects don't spend of the one R&D pool (civil line + defense R&D)
        spent = min(float(np.where(s.status == R.SC.DEV, s.p_f_req, 0).sum()), budget_dev)
        e_field = np.full(s.ema.shape, max(budget_dev - spent, 0.0) / R.P["n_fields"])
        s.ema += (e_field - s.ema) / R.P["ema_months"]
        R.SC.science_step(s, c, tr, e_field, year, tick, draws)
        R.SC.discovery_step(s, c, year, tick, draws, self.e_ref)
        quarter = ((tick + c.tech_field) % 3 == 0)[None, None] & (s.status >= R.SC.KNOWN)
        R.SC.emit(s, tr, quarter, draws, tick, 0)
        if tick % 3 == 0:
            R.SC.emit_basis(s, tr, draws, tick)
        events = [("proven", int(t)) for t in np.flatnonzero(done[0, 0])]
        events += [("test_failed", int(t)) for t in np.flatnonzero(failed[0, 0])]
        events += [("paused", int(t)) for t in np.flatnonzero((s.status[0, 0] == R.SC.PAUSED) & (before[0, 0] != R.SC.PAUSED))]
        self.proven += [(t, tick) for k, t in events if k == "proven"]
        return events

    def rows(self, year, budget_dev):
        """Startable and running techs for `rnd list`."""
        R, s, c = RND, self.s, self.c
        pw = R.SC.p_works(s, c)[0, 0]
        out = []
        for t in np.flatnonzero((s.status[0, 0] >= R.SC.KNOWN) & (s.status[0, 0] < R.SC.PROVEN) & ~c.tech_hist):
            r = dict(tech=int(t), name=self.short[t], status=self.status_name(t), mil=self.is_military(t), pw=float(pw[t]),
                     m=float(s.m[0, 0, t]), cls=R.CLASSES[int(c.tech_cls[t])],
                     due=float(c.tech_D[t]))
            r.update(self.estimate(t, year))
            r["spent"] = float(self.stats.spend_dev[0, 0, t])
            r["prog"] = float(s.p_prog[0, 0, t]) if r["status"] in ("running", "paused") else 0.0
            r["stage"] = STAGES[int(s.p_stage[0, 0, t])] if r["status"] in ("running", "paused") else ""
            out.append(r)
        return out


# =====================================================================================================================
# Log
# =====================================================================================================================
class Log:
    """Append-only jsonl. Records are also kept in memory for the replay hash; `muted` (replay) keeps them off disk."""

    def __init__(self, path=None):
        self.path, self.records, self.muted = path, [], False
        if path:
            pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)

    def add(self, rec):
        rec = json.loads(json.dumps(rec, default=plain))
        self.records.append(rec)
        if self.path and not self.muted:
            with open(self.path, "a") as f:
                f.write(json.dumps(rec, sort_keys=True) + "\n")

    def digest(self):
        keep = [{k: v for k, v in r.items() if k not in VOLATILE} for r in self.records]
        return hashlib.sha256(json.dumps(keep, sort_keys=True).encode()).hexdigest()


# =====================================================================================================================
# Session
# =====================================================================================================================
class Session:
    def __init__(self, script="S-A", seed=None, log_path=None, survey=True, ask=None, name=None, echo=print, replay=()):
        P, sc = PARAMS, SCRIPTS[script]
        self.P, self.script, self.sc = P, script, sc
        self.seed = sc["seed"] if seed is None else seed
        self.name = name or script
        self.log, self.survey, self.live_echo = Log(log_path), survey, echo
        self.replay = list(replay)                                   # logged inputs to re-run first: silent, and off the disk
        self.log.muted = bool(self.replay)
        self.echo = (lambda *_: None) if self.replay else echo
        self.ask = ask or input
        def top_path(t, top0):                                       # start top-bracket rate + the player's change of the top_rate line
            if not hasattr(self, "defaults"):
                return top0
            return float(np.clip(top0 + self.lever("top_rate") - self.defaults[Pr.IX["top_rate"]], 0.0, 0.95))
        self.g = G.Gov([Pr.PIDX[sc["preset"]]], seed=self.seed, econ=econ_factory(self.seed, sc["d0"], top_path if P["wire_fiscal"] else None),
                       policy=self.hook)
        g = self.g
        if sc["coalition_margin"] is not None:                       # S-B: put the coalition just over its threshold
            clout = float((g.C * g.cminus).sum())
            g.T["theta"][g.pid] = np.maximum(g.T["theta"][g.pid], clout - sc["coalition_margin"])
        self.defaults = g.x[0].copy()
        if P["wire_fiscal"]:
            wire_fiscal(g.econ, self.defaults)
        self.levers = {}                                             # line -> value the player set (written into g.x every tick)
        self.auto_lines = set()                                      # lines held at the default (delegated)
        self.forces = Forces(P, sc["threat"], float(self.defaults[Pr.IX["defense"]]))
        self.rnd = Rnd(P, self.seed)
        self.extra_g = 0.0
        self.crisis_open = {}                                        # kind -> last turn of the current run of crisis turns
        self.turn = 0
        self.turn_orders = self.turn_why = 0
        self.collapsed = self.done = False
        self.warn_armed = {k: True for k in P["warn"]}
        self.warn_turn = {}                                          # kind -> turn of the latest warning
        self.debt_terms = [{k: float(v[0]) for k, v in LAST_FINANCE["debt_terms"].items()}]   # last 12 monthly debt terms
        self.last_secs = time.time()
        self.inputs = 0
        self.snap = self.snapshot()
        self.log.add(dict(k="start", session=self.name, script=script, seed=self.seed, params=jsonable(P), start=jsonable(sc)))

    # ---- hook: the player's levers and the scripted exogenous inputs, written at the start of each month
    def hook(self, t, g):
        year = self.P["start_year"] + t / 12
        for line in self.auto_lines:
            g.x[0, Pr.IX[line]] = self.defaults[Pr.IX[line]]
        for line, val in self.levers.items():
            if line not in self.auto_lines:
                g.x[0, Pr.IX[line]] = val
        cp = self.sc["cost_push"]
        g.econ.cost_push = 0.0 if cp is None else cp[0] * 0.5 ** ((year - self.P["start_year"]) / cp[1])
        g.econ.extra_g = np.array([self.extra_g])

    def lever(self, line):
        return float(self.g.x[0, Pr.IX[line]])

    @property
    def year(self):
        return self.P["start_year"] + self.g.t / 12

    @property
    def rnd_budget(self):
        """Rnd money per month now: Y x (civil_rnd + defense x R&D share of the defense split)."""
        return self.budget_at(self.year)

    def budget_at(self, year):
        return self.rnd.budget(year, float(self.g.e["Ybar"][0]), self.lever("civil_rnd"), self.lever("defense"), self.forces.split[2])

    # ---- state
    def snapshot(self):
        g, e = self.g, self.g.e
        ybar = float(e["Ybar"][0])
        p = float(g.p_coup.sum()) if hasattr(g, "p_coup") else 0.0
        fin = LAST_FINANCE
        return dict(
            year=round(self.year, 3), gdp=ybar, growth=float(e["growth"][0]), inflation=float(e["infl"][0]),
            unemployment=float(e["unemp"][0]), debt=float(e["debt"][0]), spread=float(fin["spread"][0]) if fin else 0.0,
            legitimacy=float(g.L[0]), unrest=float(g.R[0]), support=float((g.c * g.A).sum()),
            coalition=float((g.C * g.cminus).sum()), theta=float(g.T["theta"][g.pid][0]), pc=float(g.PC[0]),
            coup_annual=1 - (1 - min(p, 1.0)) ** 12, months_to_election=float(g.elec_timer[0]),
            regime=g.T["names"][int(g.pid[0])], V=self.forces.V, r=self.forces.r, q=self.forces.q, I=self.forces.I,
            threat=self.forces.threat(self.year), deterrence=self.forces.odds(self.year),
            rnd_budget=self.rnd_budget, slots=int(RND.PR.n_slots(self.rnd_budget)), running=self.rnd.running(),
            proven=len(self.rnd.proven), extra_g=self.extra_g)

    def budget_lines(self):
        return {k: round(self.lever(k), 5) for k in Pr.BUDGET}

    # ---- one monthly step
    def month(self):
        g, P = self.g, self.P
        t = g.t
        year = P["start_year"] + t / 12
        g.step()
        fin = LAST_FINANCE
        self.debt_terms = (self.debt_terms + [{k: float(v[0]) for k, v in fin["debt_terms"].items()}])[-12:]
        Ybar, defense = float(g.e["Ybar"][0]), self.lever("defense")
        events = self.rnd.month(t, year, self.budget_at(year))
        for kind, tech in events:
            if kind == "proven":
                if self.rnd.is_military(tech):
                    self.forces.q = min(P["q_cap"], self.forces.q * P["mil_q_gain"])
                else:
                    self.extra_g += P["civil_g_gain"]
        self.forces.month(defense, Ybar)
        r = g.rec
        flags = {k: bool(r[k][-1][0]) for k in ("coup_att", "coup_ok", "rev_att", "rev_ok", "elec", "elec_lost")}
        flags["arrears"] = bool(fin["flows"]["arrears"][0] > 1e-9)
        return events, flags

    # ---- one turn: 3 months, then warnings, crises, the turn record. Returns the interrupt kinds that fired.
    def advance_turn(self):
        decide_secs = time.time() - self.last_secs
        events, flags = [], dict.fromkeys(("coup_att", "coup_ok", "rev_att", "rev_ok", "elec", "elec_lost", "arrears"), False)
        for _ in range(self.P["months_per_turn"]):
            ev, fl = self.month()
            events += ev
            flags = {k: flags[k] or fl[k] for k in flags}
        self.turn += 1
        self.snap = snap = self.snapshot()
        interrupts, msgs = [], []
        for kind, tech in events:
            interrupts.append("project")
            msgs.append(f"R&D {kind}: {self.rnd.short[tech]}" + (" (military q x%.2f)" % self.forces.q if kind == "proven" and self.rnd.is_military(tech) else ""))
            self.log.add(dict(k="rnd_event", tick=self.g.t, turn=self.turn, ev=kind, tech=self.rnd.short[tech], **self.project_outcome(tech, kind)))
        if flags["elec"]:
            interrupts.append("election")
            msgs.append("ELECTION " + ("LOST" if flags["elec_lost"] else "held; the government survives"))
        w, c = self.check_warnings(snap), self.check_crises(snap, flags)
        interrupts += ["warning"] * len(w) + ["crisis"] * len(c) + (["regime"] if flags["coup_att"] or flags["rev_att"] else [])
        msgs = w + c + msgs
        if flags["coup_ok"] or flags["rev_ok"]:
            self.collapsed = True
            msgs.append("COLLAPSE: irregular change of government. The run ends here; `end` takes the survey.")
        self.log.add(dict(k="turn", turn=self.turn, tick=self.g.t, secs=round(decide_secs, 2), orders=self.turn_orders,
                          n_default=int(sum(abs(self.g.x[0, Pr.IX[l]] - self.defaults[Pr.IX[l]]) < 1e-12 for l in Pr.INAMES)),
                          n_lines=len(Pr.INAMES), n_auto=len(self.auto_lines), why=self.turn_why, state=snap,
                          budget=self.budget_lines(), split=self.forces.split.round(4).tolist(), interrupts=sorted(set(interrupts))))
        self.turn_orders = self.turn_why = 0
        self.last_secs = time.time()
        return sorted(set(interrupts)), msgs

    def project_outcome(self, tech, kind):
        info = self.rnd.start_info.get(tech)
        if not info:
            return {}
        spent, months = float(self.rnd.stats.spend_dev[0, 0, tech]), (self.g.t - info["tick"])
        return dict(spent=spent, months=months, est_cost50=info["cost50"], est_cost80=info["cost80"], est_mon50=info["mon50"],
                    est_mon80=info["mon80"], cost_vs_p50=spent / info["cost50"], months_vs_p50=months / info["mon50"])

    def check_warnings(self, s):
        P, msgs = self.P, []
        val = dict(debt=s["debt"], inflation=s["inflation"], unrest=s["unrest"], coup=s["coup_annual"], deterrence=s["deterrence"])
        for kind, thr in P["warn"].items():
            v = val[kind]
            bad = v < thr if kind == "deterrence" else v > thr
            back = v > thr / P["warn_rearm"] if kind == "deterrence" else v < thr * P["warn_rearm"]
            if bad and self.warn_armed[kind]:
                self.warn_armed[kind] = False
                self.warn_turn[kind] = self.turn
                self.log.add(dict(k="warning", turn=self.turn, tick=self.g.t, kind=kind, value=v, threshold=thr))
                msgs.append(f"WARNING {kind}: {v:.3f} crossed {thr}")
            elif back:
                self.warn_armed[kind] = True
        return msgs

    def check_crises(self, s, flags):
        P, found = self.P, []
        if flags["arrears"] or s["spread"] >= P["crisis"]["spread"]:
            found.append(("debt", "debt crisis: spending cut for lack of financing" if flags["arrears"] else f"debt crisis: bond spread {s['spread']:.3f}"))
        if s["inflation"] >= P["crisis"]["inflation"]:
            found.append(("inflation", f"inflation crisis: {s['inflation']:.1%}"))
        if s["deterrence"] < P["crisis"]["deterrence"]:
            found.append(("deterrence", f"deterrence crisis: odds {s['deterrence']:.0%}"))
        for kind, label, on in (("coup", "coup attempt", flags["coup_att"]), ("coup", "revolution attempt", flags["rev_att"]),
                                ("election", "election lost", flags["elec_lost"])):
            if on:
                found.append((kind, label))
        msgs = []
        for kind, label in found:
            if self.crisis_open.get(kind) == self.turn - 1:          # one record per run of consecutive turns
                self.crisis_open[kind] = self.turn
                continue
            self.crisis_open[kind] = self.turn
            live = [self.warn_turn[w] for w in WARNS_FOR[kind] if w in self.warn_turn and not self.warn_armed[w]]   # warnings still on
            lead = self.turn - max(live) if live else None
            self.log.add(dict(k="crisis", turn=self.turn, tick=self.g.t, kind=kind, label=label, lead_turns=lead))
            msgs.append(f"CRISIS {label}. " + ("Unwarned." if lead is None else f"Warned {lead} turn(s) ago."))
        return msgs

    # =================================================================================================================
    # I/O
    # =================================================================================================================
    def read(self, prompt):
        if self.replay:
            line = self.replay.pop(0)
        else:
            if self.log.muted:                                       # replay finished: from here on it is live
                self.log.muted, self.echo = False, self.live_echo
                self.say(self.cmd_status([]))
            line = self.ask(prompt)
        self.inputs += 1
        self.log.add(dict(k="in", n=self.inputs, line=line))
        return line

    def say(self, text):
        if text:
            self.echo(text)

    def play(self):
        """The REPL. Ends on `end` or EOF (the log is already on disk)."""
        self.say(f"{self.script}  seed {self.seed}  to {self.sc['end_year']}.  `help` lists the commands.")
        self.say(self.cmd_status([]))
        if self.survey:
            self.survey_start()
        while not self.done:
            try:
                line = self.read(f"[{self.year:.2f} t{self.turn}] > ")
            except EOFError:
                break
            self.say(self.execute(line))

    def execute(self, line):
        words = line.split()
        if not words:
            return ""
        fn = getattr(self, "cmd_" + words[0].lower(), None)
        if fn is None:
            return f"unknown command '{words[0]}' (try help)"
        try:
            return fn(words[1:])
        except (ValueError, KeyError, IndexError) as ex:
            return f"error: {ex.args[0] if ex.args else ex}"

    def order(self, **kw):
        self.turn_orders += 1
        self.log.add(dict(k="order", turn=self.turn, tick=self.g.t, **kw))

    # =================================================================================================================
    # Commands
    # =================================================================================================================
    def cmd_help(self, a):
        return HELP

    def cmd_status(self, a):
        s, fin = self.snap, self.forces
        yr = self.year
        pct = lambda x: f"{100 * x:.1f}%"
        det = s["deterrence"]
        lines = [
            f"{int(yr)} Q{int((yr % 1) * 4) + 1}  turn {self.turn}  {s['regime']}" + ("  [COLLAPSED]" if self.collapsed else ""),
            f"ECONOMY  GDP {s['gdp']:.2f}x  growth {pct(s['growth'])}  inflation {pct(s['inflation'])}  unemployment {pct(s['unemployment'])}  "
            f"debt {pct(s['debt'])}  spread {pct(s['spread'])}",
            f"POLITY   legitimacy {s['legitimacy']:.2f}  unrest {s['unrest']:.3f}  support {s['support']:+.2f}  coalition {s['coalition']:.3f} "
            f"(needs {s['theta']:.2f})  capital {s['pc']:.0f}  coup {pct(s['coup_annual'])}/yr  election in {s['months_to_election']:.0f} mo",
            f"FORCES   V {s['V']:.3f}  r {s['r']:.2f}  q {s['q']:.2f}  I {s['I']:.3f} vs threat {s['threat']:.3f}  deterrence {det:.0%}  "
            f"defense {pct(self.lever('defense'))}  split proc/O&S/R&D {'/'.join(f'{100 * x:.0f}' for x in fin.split)}",
            f"R&D      budget {s['rnd_budget']:.0f}/mo  {s['running']}/{s['slots']} slots  proven {s['proven']}  extra growth {100 * s['extra_g']:.2f}%/yr",
        ]
        return "\n".join(lines)

    def cmd_levers(self, a):
        rows = ["line             now      default  subsystem  note"]
        for name in Pr.INAMES:
            sub = SUBSYSTEM.get(name, "institution")
            if "all" not in a and sub == "institution":
                continue
            note = ("auto  " if name in self.auto_lines else "set   " if name in self.levers else "") + LINE_NOTES.get(name, "")
            rows.append(f"{name:<16} {self.lever(name):<8.4g} {self.defaults[Pr.IX[name]]:<8.4g} {sub:<10} {note}")
        rows.append("split (proc/O&S/R&D) " + "/".join(f"{x:.3f}" for x in self.forces.split) + "   default " + "/".join(f"{x:.3f}" for x in self.forces.default_split))
        rows.append("`levers all` also lists the institutional lines.")
        return "\n".join(rows)

    def cmd_set(self, a):
        if len(a) != 2:
            raise ValueError("usage: set <line> <value>   (value may be 5% or 0.05)")
        line = a[0]
        if line not in Pr.IX:
            raise ValueError(f"unknown line '{line}' (see levers all)")
        val = float(a[1][:-1]) / 100 if a[1].endswith("%") else float(a[1])
        self.levers[line] = val
        self.auto_lines.discard(line)
        self.g.x[0, Pr.IX[line]] = val
        self.order(cmd="set", line=line, value=val)
        return f"{line} = {val:g} (default {self.defaults[Pr.IX[line]]:g})" + (f"  [{LINE_NOTES[line]}]" if line in LINE_NOTES else "")

    def cmd_split(self, a):
        if len(a) != 3:
            raise ValueError("usage: split <procurement> <O&S> <R&D>   (any positive numbers; normalised to 1)")
        v = np.array([float(x) for x in a])
        if (v < 0).any() or v.sum() <= 0:
            raise ValueError("shares must be non-negative with a positive sum")
        self.forces.split = v / v.sum()
        self.order(cmd="split", split=self.forces.split)
        return "defense split proc/O&S/R&D = " + "/".join(f"{x:.3f}" for x in self.forces.split)

    def cmd_auto(self, a):
        if len(a) != 1:
            raise ValueError("usage: auto <line|split>")
        what = a[0]
        if what == "split":
            self.forces.split = self.forces.default_split.copy()
            sub = "forces"
        elif what in Pr.IX:
            self.levers.pop(what, None)
            self.auto_lines.add(what)
            self.g.x[0, Pr.IX[what]] = self.defaults[Pr.IX[what]]
            sub = SUBSYSTEM.get(what, "institution")
        else:
            raise ValueError(f"unknown line '{what}'")
        self.order(cmd="auto", line=what)
        self.log.add(dict(k="delegate", turn=self.turn, tick=self.g.t, line=what, subsystem=sub))
        return f"{what} delegated: held at the preset default"

    def cmd_rnd(self, a):
        sub = a[0] if a else "list"
        year = self.year
        if sub == "list":
            rows = self.rnd.rows(year, self.rnd_budget)
            yr_budget = 12 * self.rnd_budget
            out = [f"R&D budget {self.rnd_budget:.0f}/mo ({100 * (self.lever('civil_rnd') + self.lever('defense') * self.forces.split[2]):.2f}% GDP); "
                   f"{self.rnd.running()}/{self.snap['slots']} slots. Costs as % of a year's budget (P50 / P80); months P50 / P80.",
                   "tech                      kind status   m_sci  p_works class        P50 cost  P80 cost  P50 mo  P80 mo  note"]
            for r in rows:
                note = f"{r['stage']} {100 * r['prog']:.0f}%, spent {100 * r['spent'] / yr_budget:.0f}%" if r["stage"] else (f"premature x{r['prem']:.1f}" if r["prem"] > 1.05 else "")
                out.append(f"{r['name']:<25} {'mil' if r['mil'] else 'civ'}  {r['status']:<8} {r['m']:.2f}   {r['pw']:.2f}    {r['cls']:<11} "
                           f"{100 * r['cost50'] / yr_budget:>7.0f}%  {100 * r['cost80'] / yr_budget:>7.0f}%  {r['mon50']:>6.0f}  {r['mon80']:>6.0f}  {note}")
            return "\n".join(out)
        if len(a) != 2:
            raise ValueError("usage: rnd list | rnd start <tech> | rnd cancel <tech>")
        t = self.rnd.find(a[1])
        if sub == "start":
            what = self.rnd.start(t, year, self.g.t, self.rnd_budget)
            self.order(cmd="rnd_start", tech=self.rnd.short[t])
            if what == "started":
                i = self.rnd.start_info[t]
                self.log.add(dict(k="rnd_start", turn=self.turn, tick=self.g.t, tech=self.rnd.short[t], mil=self.rnd.is_military(t),
                                  **{k: i[k] for k in ("m", "pw", "u", "bac", "cost50", "cost80", "mon50", "mon80")}))
                return (f"started {self.rnd.short[t]}: P50 {i['cost50']:.0f} / P80 {i['cost80']:.0f} money, P50 {i['mon50']:.0f} / P80 {i['mon80']:.0f} months, "
                        f"p_works {i['pw']:.2f}")
            return f"resumed {self.rnd.short[t]}"
        if sub == "cancel":
            out = self.project_outcome(t, "cancel")
            self.rnd.cancel(t)
            self.order(cmd="rnd_cancel", tech=self.rnd.short[t])
            self.log.add(dict(k="rnd_cancel", turn=self.turn, tick=self.g.t, tech=self.rnd.short[t], **out))
            return f"cancelled {self.rnd.short[t]} after {out.get('months', 0)} months, {out.get('spent', 0):.0f} money spent"
        raise ValueError("usage: rnd list | rnd start <tech> | rnd cancel <tech>")

    def cmd_why(self, a):
        if not a:
            raise ValueError("usage: why <var>  (" + ", ".join(WHY_VARS) + ", or a tech id)")
        var = a[0].lower()
        self.turn_why += 1
        text = None
        text = self.explain(var)
        if text is None:
            self.log.add(dict(k="why", turn=self.turn, tick=self.g.t, var=var, hit=False, why_miss=True))
            return f"why {var}: no breakdown"
        self.log.add(dict(k="why", turn=self.turn, tick=self.g.t, var=var, hit=True))
        return text

    def explain(self, var):
        g, fin, snap = self.g, LAST_FINANCE, self.snap
        pp = lambda x: f"{100 * float(x):+.3f} pp"       # a share-of-GDP change as percentage points
        if var in ("debt", "d"):
            terms = {k: sum(m[k] for m in self.debt_terms) for k in self.debt_terms[0]}
            lines = [f"debt/GDP now {100 * snap['debt']:.1f}%. Change over the last {len(self.debt_terms)} months by source:"]
            lines += [f"  {k:<16}{pp(v)}" for k, v in terms.items()]
            return "\n".join(lines + [f"  {'total':<16}{pp(sum(terms.values()))}"])
        if var in ("deficit", "budget", "flows"):
            ynom = float(fin["ynom"][0]) / 12
            lines = ["Last month, % of GDP (annualised):"]
            lines += [f"  {k:<20}{100 * float(v[0]) / ynom:>7.2f}" for k, v in fin["flows"].items()]
            return "\n".join(lines)
        if var in ("spread", "yield"):
            lines = [f"bond yield {100 * float(fin['yield_parts']['policy'][0] + fin['yield_parts']['term'][0]):.2f}% = policy + term + spread parts (pp):"]
            lines += [f"  {k:<16}{100 * float(v[0]):>7.2f}" for k, v in fin["yield_parts"].items()]
            return "\n".join(lines)
        if var in ("support", "approval", "sigma"):
            return self.explain_support()
        if var in ("legitimacy", "legit", "L"):
            if not hasattr(g, "D"):
                return "legitimacy sources are computed when the first month runs: play a turn first"
            D, w = g.D[0], g.T["legit"][g.pid[0]]
            names = ["elections", "performance", "tradition", "ideology fit"]
            lines = [f"legitimacy now {snap['legitimacy']:.3f}, moving toward L* = sum(weight x source) over 24 months:"]
            lines += [f"  {n:<14} weight {wi:.2f} x {d:.3f} = {wi * d:.3f}" for n, wi, d in zip(names, w, D)]
            return "\n".join(lines + [f"  unity term      {g.P['unity_L'] * g.unity[0]:.3f}"])
        if var in ("deterrence", "forces", "i", "v", "r", "q", "threat"):
            return "\n".join(f"  {n:<30}{v:.4f}" for n, v in self.forces.terms(self.year))
        if var == "rnd":
            return "use `why <tech id>` for a project (ids in `rnd list`)"
        try:
            t = self.rnd.find(var)
        except ValueError:
            return None                                                   # not a variable the prototypes break down
        return self.explain_project(t)

    def explain_support(self):
        """Per-faction approval A = tanh(U / u_s) with its utility parts, and each faction's clout x approval contribution to support."""
        g = self.g
        h, yf = g.h.copy(), g.yf.copy()
        tm = g.terms()
        g.h, g.yf = h, yf
        k = g.P["kappa_adapt"]
        parts = dict(material=tm["mat"][0], public=tm["pub"][0] - k * g.ema_pub[0], private=tm["prv"][0] - k * g.ema_prv[0],
                     ideology=tm["ide"][0], defense_line=tm["lin"][0], war=tm["war"][0], grievance=g.grv[0], baseline=g.b[0])
        order = np.argsort(-g.c[0] * g.active[0])[:6]
        lines = [f"support = sum(clout x approval) = {self.snap['support']:+.3f}. Top factions by clout (C = in coalition):",
                 "faction            clout  A      clout*A  " + "  ".join(f"{n[:8]:>8}" for n in parts)]
        for f in order:
            lines.append(f"{Pr.FACTIONS[f]:<17}{'C' if g.C[0, f] else ' '} {g.c[0, f]:.3f} {g.A[0, f]:+.2f}  {g.c[0, f] * g.A[0, f]:+.3f}  "
                         + "  ".join(f"{float(v[f]):+8.3f}" for v in parts.values()))
        return "\n".join(lines + ["(U = sum of the parts; A = tanh(U / u_s))"])

    def explain_project(self, t):
        r = self.rnd
        row = next((x for x in r.rows(self.year, self.rnd_budget) if x["tech"] == t), None)
        if row is None:
            return f"{r.short[t]}: {r.status_name(t)}; no open project"
        info, yr_budget = r.start_info.get(t), 12 * self.rnd_budget
        lines = [f"{row['name']} ({row['status']}, {row['cls']}, due {row['due']:.0f}, m_sci {row['m']:.2f}, p_works {row['pw']:.2f}):",
                 f"  engineering base {r.c.tech_base_dev[t]:.0f} x cost belief x premature {row['prem']:.2f} = budget at completion {row['bac']:.0f}",
                 f"  estimate now: P50 {row['cost50']:.0f} / P80 {row['cost80']:.0f} money; {row['mon50']:.0f} / {row['mon80']:.0f} months (immaturity u = {row['u']:.2f})"]
        if info:
            s = r.s
            lines += [f"  at start (year {info['year']:.1f}): P50 {info['cost50']:.0f} / P80 {info['cost80']:.0f}; spent so far {row['spent']:.0f} "
                      f"= {100 * row['spent'] / yr_budget:.0f}% of a year's budget; {row['stage']} {100 * row['prog']:.0f}%",
                      f"  failed tests {int(s.n_fail[0, 0, t])}, rework still owed {float(s.p_rework[0, 0, t]):.0f}, gate finding seen: {bool(s.gate_event[0, 0, t])}"]
        return "\n".join(lines)

    def cmd_next(self, a):
        if self.collapsed:
            return "The government has fallen. Only `why`, `note` and `end` remain."
        n = int(a[0]) if a and a[0].isdigit() else 1
        ignore = "all" in a
        out, done, interrupts, stop = [], 0, [], "cap"
        while done < n:
            if self.year >= self.sc["end_year"]:
                out.append(f"Reached {self.sc['end_year']}, the end of {self.script}. `end` for the survey, or keep playing.")
                stop = "end"
                break
            interrupts, msgs = self.advance_turn()
            done += 1
            out += msgs
            if self.survey and self.turn % self.P["pulse_turns"] == 0:
                self.survey_pulse()
            if self.collapsed:
                stop = "collapse"
                break
            if interrupts and not ignore:
                stop = "interrupt"
                break
        self.log.add(dict(k="advance", turn=self.turn, tick=self.g.t, requested=n, turns=done, ignore=ignore, stop=stop,
                          interrupts=interrupts))
        return "\n".join(out + [f"({done}/{n} turns, stopped: {stop})", self.cmd_status([])])

    def cmd_note(self, a):
        if not a:
            raise ValueError("usage: note <text>   (prefix with Q1..Q8 if it is evidence for one)")
        self.log.add(dict(k="note", turn=self.turn, tick=self.g.t, year=round(self.year, 2), text=" ".join(a)))
        return "noted"

    def cmd_end(self, a):
        self.log.add(dict(k="end", turn=self.turn, tick=self.g.t, state=self.snap, collapsed=self.collapsed, digest=self.log.digest()))
        if self.survey:
            self.survey_end()
        self.done = True
        return "session ended. The log is in " + str(self.log.path or "memory")

    # ---- survey (the instrument that replaces roadmap §4's survey text)
    def question(self, phase, key, text):
        ans = self.read(text + " ")
        self.log.add(dict(k="survey", phase=phase, key=key, answer=ans, turn=self.turn))

    def survey_start(self):
        self.question("start", "expect", "What do you expect to happen? (one line)")

    def survey_pulse(self):
        self.question("pulse", f"engaged_{self.turn}", f"[pulse, turn {self.turn}] Engaged right now, 1-5, plus an optional word:")

    def survey_end(self):
        self.say("End-of-session survey: 1-5, then optionally one line (e.g. `4 the trade-offs were clear`).")
        for key, text, qs in SURVEY_END:
            self.question("end", key, f"{text} {('(' + qs + ')') if qs else ''}, 1-5:")
        for key, text in SURVEY_OPEN:
            self.question("end", key, text)


HELP = """status | levers [all] | set <line> <value> | split <proc> <O&S> <R&D> | rnd list|start|cancel <tech>
why <var> | auto <line|split> | next [n] [all] | note <text> | end | help
lines: any of `levers all` (set defense 5%, set top_rate 0.2, set civil_rnd 1%).  split normalises: `split 3 4 3`.
rnd: costs are P50 / P80 (% of a year's R&D budget) from estimate(); `rnd start` on a paused project resumes it.
why: debt, deficit, spread, support, legitimacy, deterrence (V r q threat), or a tech id. Anything else says "no breakdown".
next: stops early on a warning, crisis, election, regime event or R&D event; `next 8 all` ignores them. 3 months a turn.
auto: hold a line at its preset default (logged as a delegation)."""
WHY_VARS = ["debt", "deficit", "spread", "support", "legitimacy", "deterrence"]


# =====================================================================================================================
# Entry points
# =====================================================================================================================
def run_headless(script="S-A", until=2000, seed=None):
    """No orders, no survey: advance to `until` (or a collapse). Returns the session."""
    s = Session(script, seed=seed, survey=False, echo=lambda *_: None)
    while s.year < until and not s.collapsed:
        s.advance_turn()
    return s


def resume(name, out_dir):
    """Rebuild a session from its log: the logged inputs are replayed silently, then play() carries on live."""
    path = pathlib.Path(out_dir) / f"{name}.jsonl"
    recs = read_log(path)
    head = recs[0]
    return Session(head["script"], seed=head["seed"], log_path=path, survey=any(r["k"] == "survey" for r in recs), name=name,
                   replay=[r["line"] for r in recs if r["k"] == "in"])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--script", choices=list(SCRIPTS), default="S-A")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--session", help="session name (default: <script>-<time>)")
    ap.add_argument("--resume", metavar="SESSION")
    ap.add_argument("--no-survey", action="store_true")
    ap.add_argument("--headless", type=int, metavar="YEAR", help="no orders: run to YEAR and print the end state")
    ap.add_argument("--out", default=str(HERE / "out"))
    a = ap.parse_args()
    if a.headless:
        s = run_headless(a.script, a.headless, a.seed)
        print(s.cmd_status([]))
        return
    if a.resume:
        s = resume(a.resume, a.out)
    else:
        name = a.session or f"{a.script}-{time.strftime('%Y%m%d-%H%M%S')}"
        s = Session(a.script, a.seed, log_path=pathlib.Path(a.out) / f"{name}.jsonl", survey=not a.no_survey, name=name)
    s.play()


# =====================================================================================================================
# Helpers (general, at the bottom)
# =====================================================================================================================
def plain(x):
    """json default: NumPy scalars and arrays."""
    if isinstance(x, np.generic):
        return x.item()
    if isinstance(x, np.ndarray):
        return x.tolist()
    raise TypeError(type(x))


def jsonable(x):
    return json.loads(json.dumps(x, default=plain))


def read_log(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


if __name__ == "__main__":
    main()
