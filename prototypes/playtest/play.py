"""PT-0.1 playtest harness (POAM #299 PT-0, #465 PT-0.1; docs/playtest-roadmap.md §3): one polity, 1955 on, over the coupled prototypes.
Throwaway: the findings are the deliverable. Python stdlib + NumPy only (the prototypes need SciPy themselves).

    python play.py --script S-A                 new session (log: out/<session>.jsonl)
    python play.py --resume <session>           replay the logged inputs, then carry on (the log is the save)
    python play.py --script S-A --headless 2000 --no-survey   no orders, run to a year, print the end state

One turn = 3 monthly steps (D4). Couplings use existing seams only:
  governance + economy: gov.Gov(..., econ=scenarios.m2a(seed), policy=<hook>); the hook enacts the player's orders through
  gov.enact (gate, political capital, vetoes); budget lines and taxes are pending until the economy's fiscal-year rollover
  R&D: the rnd b2_full loop pieces on the WS-05 §6.3 Core tranche, player-chosen starts
  forces: a stub (WS-11 §4.13 lite) kept here
Seams that were missing are wrapped here (fiscal.py, bands.py, explain.py) and listed in README "Harness gaps".
Tags: [V] checked in the repo, [R] recalled, [D] design choice (README has the table).
"""
import argparse
import difflib
import hashlib
import json
import pathlib
import sys
import time
from collections import deque
from types import SimpleNamespace

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
GOV_DIR, RND_DIR = HERE.parent / "governance", HERE.parent / "rnd"

# =====================================================================================================================
# PARAMS: every constant of the harness. [D] unless marked.
# =====================================================================================================================
PARAMS = dict(
    start_year=1955,                  # [V] ConOps §3 start scenarios: the year the player takes control
    warmup_months=12,                 # [D] the model runs this long before turn 0, so the opening coalition, Σ, L and growth are settled (PT-0.1 review)
    months_per_turn=3,                # [D] #297 D4
    pulse_turns=20,                   # [D] engagement pulse every 5 game years
    # --- money (H-01)
    gdp_1955_bn=425.0,                # [R] 1955 GDP of a US-analog polity in $bn (about 415-425 nominal); an ASSUMPTION: every money figure scales with it
    # --- R&D coupling
    rnd_share_default=0.375,          # [D] defense R&D share of the defense line: 0.015 / 0.04, the rnd stub's 1955 defense R&D [V]
    content_seed=1,                   # [D] rnd content seed (gate candidates and truth are drawn from it; tech ids do not depend on it)
    civil_g_gain=0.0005,              # [D] +0.05 %/yr TFP growth per proven civil tech, through econ.extra_g
    mil_q_gain=1.05,                  # [D] q multiplier per proven military tech
    q_cap=1.5,                        # [V] WS-11 FRC-123: q <= 1.5
    # --- forces stub (WS-11 §4.13 lite)
    life_years=20.0,                  # [D] procurement stock depreciates over a 20-year life
    os_rate=0.06,                     # [D] O&S required = 6 %/yr of V
    k_match=2.0,                      # [V] WS-11 §4.13.2: matchup_odds = 1 / (1 + (I_T / I)^k), k = 2
    # --- warnings: spec bands (bands.py); only the forces stub has harness bands
    warn_deterrence=0.40, warn_rearm=0.9,        # [D] deterrence odds < 40 % warns; re-arms 10 % back inside
    crisis=dict(deterrence=0.25),     # [D] deterrence < 25 % is a crisis; the other crises are the spec's Critical kinds
    # --- orders (H-13, H-19, H-21)
    confirm_pc_share=0.5,             # [D] an order costing more than this share of the available PC needs `confirm`
    confirm_x_default=3.0,            # [D] a value more than 3x its default needs `confirm`
    idle_secs=120.0,                  # [D] thinking time above this between two inputs counts as idle (H-22)
    # --- governance switches (H-: PT-0.1 decision). prototypes/governance/params.py keeps its own defaults; these are what the harness passes in
    gov_nc_better=True,               # G-35 stabilizer ON: the no-confidence alternative must be more cohesive than C
    gov_nc_cooldown=12,               # G-35: no motion within 12 months of a government forming
    gov_gap_trend=True,               # G-36 candidate ON (Sean 2026-12-11, for play): the climate income gap subtracts trend growth, so steady growth is neutral and shrinking reads as a bust
    wire_fiscal=True,                 # [D] gaps 3-4, 7: the budget clock, annual budgets, taxes, regulation (False = the prototypes as coupled)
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
SURVEY_END = [   # (key, question, roadmap question it informs)
    ("fun", "Fun", ""), ("understood", "Understood why things happened", "Q2"), ("mattered", "Decisions mattered", "Q3"),
    ("time_well_spent", "Time well spent", "Q1 Q5"), ("play_20_more", "Would play another 20 years", ""),
    ("failures_earned", "Failures felt foreseeable and earned", "Q7"), ("trust_rnd", "Trusted the R&D estimates", "Q4"),
    ("forces_mattered", "Force planning mattered without a war", "Q8")]
SURVEY_OPEN = [("annoying", "Most annoying moment?"), ("interesting", "Most interesting decision?"),
               ("delegate_first", "First thing you'd delegate? (Q6)"), ("matched", "Did the outcome match your start expectation?")]
VOLATILE = {"secs", "secs_active", "secs_idle", "session"}   # log fields left out of the replay hash
STAGES = ["design", "build", "integration test", "test phase", "acceptance"]

# =====================================================================================================================
# Prototype wiring (the governance and rnd prototypes both have params.py, stubs.py and scenarios.py)
# =====================================================================================================================
sys.path.insert(0, str(GOV_DIR))
sys.path.insert(0, str(HERE))
import econ_m2a as E          # noqa: E402  (loads the economy modules)
import gov as G               # noqa: E402
import presets as Pr          # noqa: E402
import scenarios as S         # noqa: E402
import bands as BD            # noqa: E402
import explain as EX          # noqa: E402
import fiscal as FS           # noqa: E402
import helptext as HT         # noqa: E402
import rnd_core as RC         # noqa: E402

LAST_FINANCE = {}             # economy finance() output of the latest month (wrapper below)
BUDGET_LINES = list(Pr.BUDGET) + ["strategic"]           # pending until the next budget
LAW_LINES = list(G.LAWS)                                 # SetLaw: next month, PC 10 per step
OTHER_LINES = ["regulation", "spoils"]                   # SetRegulation / SetSpoils: next month, no PC
DERIVED = {"top_rate": "tax bracket 4 rate <r>", "vat": "tax vat <r>"}   # instruments derived from the tax schedule
INERT = {"franchise", "fairness"}
QUIET = {"gov.demand"}                                   # Info kinds that are logged but not printed: `factions` shows the demands
POLITICAL_ONLY = {"strategic": "political only: moves the Nuclear axis and the Disarmament faction; the forces stub does not read it",
                  "franchise": "no effect: gov.axes overwrites it from the regime", "fairness": "no effect: gov.axes overwrites it from the regime"}
BOUNDS = dict(default=(0.0, 0.30), transfers=(0.0, 0.30), strategic=(0.0, 1.0), regulation=(0.0, 1.0), spoils=(0.0, 1.0),
              judicial=(0, 1), press=(0, 2), assembly=(0, 2), intsec_law=(0, 2), civmil=(0, 2), religion=(0, 2), conscription=(0, 2), nuclear_law=(0, 2), women=(0, 2))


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
if not getattr(E.M.step, "_playtest_wrapper", False):   # gap 1: EconM2a.step discards finance()'s flows and debt terms
    _orig_step = E.M.step

    def _capture(st, ctrl):
        out = _orig_step(st, ctrl)
        LAST_FINANCE.clear(); LAST_FINANCE.update(out)
        return out
    _capture._playtest_wrapper = True
    E.M.step = _capture


def econ_factory(seed, d0):
    """gap 2: EconM2a has no start-debt argument; set D_d before its first step."""
    make = S.m2a(seed)

    def build(n, rng, P):
        econ = make(n, rng, P)
        econ.st["D_d"][:] = d0
        return econ
    return build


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


# =====================================================================================================================
# R&D: the b2_full loop pieces on the WS-05 §6.3 Core tranche, with the player in place of ai_start
# =====================================================================================================================
class Rnd:
    def __init__(self, P, seed):
        R, self.P = RND, P
        self.c = c = RC.core_content(P["content_seed"], R.P, R.CG.pick_candidates)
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
        self.row_of = {r[0]: r for r in c.rows}

    # ---- budget: Y x (civil_rnd + defense x rnd share), in rnd money units per month
    def budget(self, year, Ybar, civil_rnd, defense, rnd_share):
        R = RND
        return R.STUBS.GDP_SCALE * Ybar * (civil_rnd + defense * rnd_share) / 12 / R.STUBS.cost_index(year)

    def bn(self, units, year, gdp_1955_bn):
        """rnd money units -> $bn at 1955 prices [D]: the pool is a share of GDP x GDP_SCALE, so one unit = GDP_1955_BN / GDP_SCALE x cost index."""
        return units * gdp_1955_bn / RND.STUBS.GDP_SCALE * RND.STUBS.cost_index(year)

    def line_row(self, t):
        return self.row_of[self.c.line_id[self.c.tech_line[t]]]

    def is_military(self, t):
        return not RC.DOMAINS[int(self.c.tech_domain[t])][2]

    def label(self, t):
        return str(self.c.label[self.c.tech_line[t]]) + (f", generation {int(self.c.tech_gen[t])}" if self.c.ngen[self.c.tech_line[t]] > 1 else "")

    def effect(self, t, short=False):
        return RC.effect_text(self.line_row(t), self.P["civil_g_gain"], self.P["mil_q_gain"], short)

    def find(self, text):
        hit = np.flatnonzero(self.short == text)
        if not len(hit):
            hit = np.flatnonzero([text in n for n in self.short])
        if len(hit) != 1:
            near = difflib.get_close_matches(text, list(self.short), n=3, cutoff=0.5)
            raise ValueError(f"'{text}' matches {len(hit)} techs (use more of the id from `rnd list`)" + (f"; did you mean {', '.join(near)}?" if near else ""))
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

    def startable(self):
        return set(int(t) for t in np.flatnonzero(self.s.status[0, 0] == RND.SC.KNOWN))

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

    def row(self, t, year):
        R, s, c = RND, self.s, self.c
        pw = R.SC.p_works(s, c)[0, 0]
        r = dict(tech=int(t), name=self.short[t], label=self.label(t), status=self.status_name(t), mil=self.is_military(t), pw=float(pw[t]),
                 m=float(s.m[0, 0, t]), cls=R.CLASSES[int(c.tech_cls[t])], due=float(c.tech_D[t]), domain=RC.DOMAINS[int(c.tech_domain[t])][1],
                 gen=int(c.tech_gen[t]), ngen=int(c.ngen[c.tech_line[t]]), effect=self.effect(t), short=self.effect(t, True))
        r.update(self.estimate(t, year))
        r["spent"] = float(self.stats.spend_dev[0, 0, t])
        running = r["status"] in ("running", "paused")
        r["prog"] = float(s.p_prog[0, 0, t]) if running else 0.0
        r["stage"] = STAGES[int(s.p_stage[0, 0, t])] if running else ""
        return r

    def rows(self, year, budget_dev, which="open"):
        """Startable and running techs for `rnd list` (which='proven' lists the proven ones)."""
        R, s, c = RND, self.s, self.c
        st = s.status[0, 0]
        if which == "proven":
            idx = np.flatnonzero((st == R.SC.PROVEN) & ~c.tech_hist)
        else:
            idx = np.flatnonzero((st >= R.SC.KNOWN) & (st < R.SC.PROVEN) & ~c.tech_hist)
        return [self.row(t, year) for t in idx]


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
        self.y0 = P["start_year"] - P["warmup_months"] / 12        # the model clock starts this early (warm-up)
        self.seed = sc["seed"] if seed is None else seed
        self.name = name or script
        self.log, self.survey, self.live_echo = Log(log_path), survey, echo
        self.replay = list(replay)                                   # logged inputs to re-run first: silent, and off the disk
        self.log.muted = bool(self.replay)
        self.echo = (lambda *_: None) if self.replay else echo
        self.ask = ask or input
        gov_P = dict(nc_better=P["gov_nc_better"], nc_cooldown=P["gov_nc_cooldown"], gap_trend=P["gov_gap_trend"])
        self.g = G.Gov([Pr.PIDX[sc["preset"]]], seed=self.seed, P=gov_P, econ=econ_factory(self.seed, sc["d0"]), policy=self.hook)
        g = self.g
        if not hasattr(g, "U"):                                      # gate_preview reads g.U, which Gov sets only in its first step: A = tanh(U / u_s)
            g.U = np.arctanh(np.clip(g.A, -0.999999, 0.999999)) * g.P["u_s"]
        self.defaults = g.x[0].copy()
        self.enacted = g.x[0].copy()                                 # the enacted annual budget (the instrument row)
        st0 = g.econ.st
        self.start_tax = {k: FS.rate(st0, k) for k in ("corp", "vat", "payroll")}
        self.start_sched = {"thresholds": list(st0["dist"]["schedule"]["thresholds"]), "rates": [float(r) for r in st0["dist"]["schedule"]["rates"]]}
        self.pending, self.pend_tax, self.pend_sched = {}, {}, None  # pending budget lines, taxes and bracket edits (enact at the rollover)
        self.supp = {}                                               # supplemental changes this fiscal year: line -> change
        self.queue = []                                              # immediate orders (laws, regulation, spoils, supplemental) for the next hook
        self.plan = None                                             # what the economy wiring applies at this month's rollover
        self.preview_pending = False                                 # econ.project includes the pending taxes (set around budget previews)
        self.awaiting = None                                         # an order waiting for `confirm`
        self.notices = []                                            # texts the hook produced (budget enacted or blocked, queued orders); printed at the next turn
        self.auto_lines = set()                                      # lines held at the default (delegated)
        self.version = 0                                             # bumps when enacted taxes or budget change (cache key)
        self._cache = {}
        if P["wire_fiscal"]:
            FS.install(self)
        self.forces = Forces(P, sc["threat"], float(self.defaults[Pr.IX["defense"]]))
        self.rnd = Rnd(P, self.seed)
        self.extra_g = 0.0
        self.bands = BD.Bands(P)
        self.crisis_open = {}                                        # kind -> last turn of the current run of crisis turns
        self.turn = 0
        self.turn_orders = self.turn_why = 0
        self.turn_text = []                                          # the `why` texts of this turn (logged, H-20)
        self.collapsed = self.done = False
        self.debt_terms = [{k: float(v[0]) for k, v in LAST_FINANCE["debt_terms"].items()}]   # last 12 monthly debt terms
        self.d_hist = [float(g.econ.st["d"][0])]                     # debt/GDP, the last 13 months
        self.flow_hist = deque(maxlen=12)
        self.prod_hist = deque(maxlen=12)
        self.dev_hist = deque(maxlen=13)
        self.pre = dict(pie=float(g.econ.st["pie"][0]), gap=float(g.econ.st["gap"][0]))
        self.pid_seen = int(g.pid[0])
        self.record_month()
        self.t_input, self.secs_active, self.secs_idle = time.time(), 0.0, 0.0
        self.inputs = 0
        self.helped = False
        self.snap = self.snapshot()
        self.log.add(dict(k="start", session=self.name, script=script, seed=self.seed, params=jsonable(P), start=jsonable(sc),
                          gov_switches=dict(nc_better=g.P["nc_better"], nc_cooldown=g.P["nc_cooldown"], gap_trend=g.P["gap_trend"]),
                          cannot_fire=BD.CANNOT_FIRE))
        self.warm_up()

    def warm_up(self):
        """Run the model for `warmup_months` with no player input, then hand over at turn 0: the opening coalition
        forms (or falls) before the player arrives, and the monthly series behind the strip and `why` are filled.
        Warnings, crises and budget notices from the warm-up are dropped; the log stays muted."""
        muted, self.log.muted = self.log.muted, True
        for _ in range(self.P["warmup_months"]):
            self.month()
        self.log.muted = muted
        self.notices, self.crisis_open, self.bands = [], {}, BD.Bands(self.P)
        self.pid_seen, self.enacted = int(self.g.pid[0]), self.g.x[0].copy()
        g, sc = self.g, self.sc
        if sc["coalition_margin"] is not None:                       # S-B: put the coalition just over its threshold
            clout = float((g.C * g.cminus).sum())
            g.T["theta"][g.pid] = np.maximum(g.T["theta"][g.pid], clout - sc["coalition_margin"])
        self.snap = self.snapshot()

    # ---- accessors used by fiscal, bands, explain
    def last_finance(self):
        return LAST_FINANCE

    def last_flows(self):
        if not LAST_FINANCE:
            return None
        f = {k: float(v[0]) for k, v in LAST_FINANCE["flows"].items()}
        f["ynom"] = float(LAST_FINANCE["ynom"][0])
        return f

    def trailing(self, key):
        """12-month actual of revenue or deficit as a share of GDP."""
        h = list(self.flow_hist)
        y = sum(m["ynom"] / 12 for m in h)
        if key == "revenue":
            return sum(m["revenue"] for m in h) / y
        return sum(m["spending"] + m["mandatory"] + m["interest"] - m["revenue"] for m in h) / y

    def pending_tax(self):
        st = self.g.econ.st
        return {k: self.pend_tax.get(k, FS.rate(st, k)) for k in ("corp", "vat", "payroll")}

    def pending_schedule(self):
        return self.pend_sched if self.pend_sched is not None else self.g.econ.st["dist"]["schedule"]

    def tax_instruments(self, tax, sched):
        """The governance instruments derived from a tax state: top_rate and vat move by the same points as the statutory rates."""
        top0, vat0 = self.start_sched["rates"][-1], self.start_tax["vat"]
        return (self.defaults[Pr.IX["top_rate"]] + float(sched["rates"][-1]) - top0, self.defaults[Pr.IX["vat"]] + float(tax["vat"]) - vat0)

    def has_pending(self):
        return bool(self.pending or self.pend_tax or self.pend_sched is not None)

    # ---- hook: the order queue, the budget rollover and the scripted exogenous inputs, at the start of each month (before the economy steps)
    def hook(self, t, g):
        year = self.y0 + t / 12
        st = g.econ.st
        if int(g.pid[0]) != self.pid_seen:                           # a regime change replaced the instruments: take the new ones as enacted
            self.pid_seen = int(g.pid[0])
            self.enacted = g.x[0].copy()
            self.pending, self.pend_tax, self.pend_sched, self.supp = {}, {}, None, {}
        self.plan = None
        rollover = int(st["t"]) % 12 == 0 and st["t"] > 0
        if rollover:
            self.supp.clear()                                        # supplementals last the fiscal year
            self.enact_budget(year)
        self.run_queue()
        for line in BUDGET_LINES:                                    # the instruments I own: enacted budget + this year's supplementals
            g.x[0, Pr.IX[line]] = self.enacted[Pr.IX[line]] + self.supp.get(line, 0.0)
        top, vat = self.tax_instruments({"vat": FS.rate(st, "vat")}, st["dist"]["schedule"])
        g.x[0, Pr.IX["top_rate"]], g.x[0, Pr.IX["vat"]] = top, vat
        cp = self.sc["cost_push"]
        g.econ.cost_push = 0.0 if cp is None else cp[0] * 0.5 ** (max(year - self.P["start_year"], 0.0) / cp[1])
        g.econ.extra_g = np.array([self.extra_g])

    def budget_order(self, lines, tax, sched):
        """The EnactBudget order for a set of budget lines and a tax state (top_rate and vat are the schedule's instruments)."""
        top, vat = self.tax_instruments(tax, sched)
        return dict(set={**lines, "top_rate": top, "vat": vat}, kind="budget")

    def enact_budget(self, year):
        """The fiscal-year rollover: pending lines and taxes go through the gate as one EnactBudget order (§3.4)."""
        for line in self.auto_lines & set(BUDGET_LINES):             # delegated lines return to their preset default in every budget
            if abs(self.enacted[Pr.IX[line]] - self.defaults[Pr.IX[line]]) > 1e-12:
                self.pending[line] = float(self.defaults[Pr.IX[line]])
        if not self.has_pending():
            self.notices.append(f"Budget {FS.date_label(year)}: the enacted lines and taxes continue unchanged.")
            return
        g = self.g
        lines = {k: self.pending.get(k, float(self.enacted[Pr.IX[k]])) for k in BUDGET_LINES}
        order = self.budget_order(lines, self.pending_tax(), self.pending_schedule())
        self.preview_pending = True
        try:
            pv = G.enact(g, [order])[0]
        finally:
            self.preview_pending = False
        if bool(pv["allowed"][0]):
            self.enacted = g.x[0].copy()
            self.plan = dict(tax=self.pending_tax() if self.pend_tax else None, schedule=self.pend_sched)
            self.notices.append(f"Budget {FS.date_label(year)} ENACTED: {', '.join(self.pending_names())}.")
            self.log.add(dict(k="budget", tick=g.t, turn=self.turn, enacted=True, lines=jsonable(self.pending), taxes=jsonable(self.pend_tax),
                              schedule=jsonable(self.pend_sched), pc_cost=float(pv["pc_cost"][0])))
        else:
            who = Pr.INST[int(pv["inst"][0])] if int(pv["inst"][0]) >= 0 else G.GATE_CODES[int(pv["code"][0])]
            self.notices.append(f"Budget {FS.date_label(year)} BLOCKED ({G.GATE_CODES[int(pv['code'][0])]}: {who}). Last year's budget and taxes stay; your pending changes were dropped.")
            self.log.add(dict(k="budget", tick=g.t, turn=self.turn, enacted=False, code=G.GATE_CODES[int(pv["code"][0])], by=who, lines=jsonable(self.pending),
                              taxes=jsonable(self.pend_tax), schedule=jsonable(self.pend_sched)))
        self.pending, self.pend_tax, self.pend_sched = {}, {}, None
        self.version += 1

    def pending_names(self):
        names = [f"{k} {100 * v:.2f}%" if k not in ("strategic",) else f"{k} {v:.2f}" for k, v in self.pending.items()]
        names += [f"{k} rate {100 * v:.1f}%" for k, v in self.pend_tax.items()]
        if self.pend_sched is not None:
            names.append("income-tax brackets")
        return names or ["no changes"]

    def run_queue(self):
        """Immediate orders go through gov.enact (gate, PC, vetoes) at the start of the month, so the gov.* events land in this tick."""
        g, queue, self.queue = self.g, self.queue, []
        for od in queue:
            pv = G.enact(g, [od["order"]])[0]
            ok = bool(pv["allowed"][0])
            if ok and od["order"]["kind"] == "supplemental":
                for line, val in od["order"]["set"].items():
                    self.apply_supplemental(line, val)
            who = Pr.INST[int(pv["inst"][0])] if int(pv["inst"][0]) >= 0 else ""
            self.notices.append(f"Order {od['text']}: " + ("enacted" if ok else f"BLOCKED ({G.GATE_CODES[int(pv['code'][0])]} {who})".strip()) + f"; PC charged {float(pv['pc_cost'][0]) if ok else 0:.1f}")
            self.log.add(dict(k="enacted", tick=g.t, turn=self.turn, text=od["text"], allowed=ok, code=G.GATE_CODES[int(pv["code"][0])], pc=float(pv["pc_cost"][0]) if ok else 0.0))

    def apply_supplemental(self, line, val):
        """A supplemental changes the line now, for the rest of the fiscal year only; the economy's year appropriation moves with it."""
        g, st = self.g, self.g.econ.st
        delta = val - float(self.enacted[Pr.IX[line]]) - self.supp.get(line, 0.0)
        self.supp[line] = self.supp.get(line, 0.0) + delta
        if line != "transfers" and line != "strategic":              # discretionary: the appropriation, and the purchases derived from it
            p = st["p"]
            ynom_f = float((st["Y12"].mean(axis=0) * st["Pl"])[0])
            st["disc_m"] = st["disc_m"] + delta * ynom_f / 12
            defense_frac = p["disc"]["defense"] / (p["disc"]["defense"] + p["disc"]["other"])
            st["proc_m"] = st["disc_m"] * defense_frac * st["proc_frac"]
            st["space_m"] = st["disc_m"] * st["space_frac"]
            st["infra_m"] = st["disc_m"] * (1 - defense_frac) * 0.3

    def lever(self, line):
        return float(self.g.x[0, Pr.IX[line]])

    @property
    def year(self):
        return self.y0 + self.g.t / 12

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
        coup_annual = float(1 - np.prod((1 - g.p_coup[0]) ** 12)) if hasattr(g, "p_coup") else 0.0   # WS-04 §3.7: 1 - prod_f (1 - p_f)^12
        fin = LAST_FINANCE
        return dict(
            year=round(self.year, 3), gdp=ybar, growth=float(e["growth"][0]), inflation=float(e["infl"][0]),
            unemployment=float(e["unemp"][0]), debt=float(e["debt"][0]), spread=float(fin["spread"][0]) if fin else 0.0,
            legitimacy=float(g.L[0]), unrest=float(g.R[0]), support=float((g.c * g.A).sum()),
            coalition=float((g.C * g.cminus).sum()), theta=float(g.T["theta"][g.pid][0]), pc=float(g.PC[0]),
            coup_annual=coup_annual, months_to_election=float(g.elec_timer[0]),
            regime=g.T["names"][int(g.pid[0])], V=self.forces.V, r=self.forces.r, q=self.forces.q, I=self.forces.I,
            threat=self.forces.threat(self.year), deterrence=self.forces.odds(self.year),
            rnd_budget=self.rnd_budget, slots=int(RND.PR.n_slots(self.rnd_budget)), running=self.rnd.running(),
            proven=len(self.rnd.proven), extra_g=self.extra_g)

    def budget_lines(self):
        return {k: round(self.lever(k), 5) for k in Pr.BUDGET}

    def record_month(self):
        """Keep the monthly series the explanations need: flows, the CES inputs (growth), debt, population."""
        st = self.g.econ.st
        f = self.last_flows()
        if f:
            self.flow_hist.append(f)
        snap = {k: np.array(v, float).copy() for k, v in FS.CAPTURE.items()}
        snap["Y"] = float(st["Y"][0])
        self.prod_hist.append(snap)
        self.dev_hist.append((float(self.g.e["Ybar"][0]), float(st["pop"][0].sum())))

    # ---- one monthly step
    def month(self):
        g, P = self.g, self.P
        st = g.econ.st
        t = g.t
        year = self.y0 + t / 12
        self.pre = dict(pie=float(st["pie"][0]), gap=float(st["gap"][0]))
        startable0 = self.rnd.startable()
        g.step()
        fin = LAST_FINANCE
        self.debt_terms = (self.debt_terms + [{k: float(v[0]) for k, v in fin["debt_terms"].items()}])[-12:]
        self.d_hist = (self.d_hist + [float(st["d"][0])])[-13:]
        self.record_month()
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
        band_events, _ = self.bands.month(self, flags)
        return events, flags, band_events, startable0

    # ---- one turn: 3 months, then warnings, crises, the turn record. Returns the interrupt kinds that fired.
    def advance_turn(self):
        events, band_events, startable0 = [], [], self.rnd.startable()
        flags = dict.fromkeys(("coup_att", "coup_ok", "rev_att", "rev_ok", "elec", "elec_lost", "arrears"), False)
        msgs, interrupts = list(self.notices), []
        if self.notices:
            interrupts.append("budget")
        self.notices = []
        for _ in range(self.P["months_per_turn"]):
            ev, fl, be, _s = self.month()
            events += ev
            band_events += be
            flags = {k: flags[k] or fl[k] for k in flags}
            msgs += self.notices
            if self.notices:
                interrupts.append("budget")
            self.notices = []
        self.turn += 1
        self.snap = snap = self.snapshot()
        for kind, tech in events:
            interrupts.append("project")
            msg = self.project_message(kind, tech, startable0)
            msgs.append(msg)
            self.log.add(dict(k="rnd_event", tick=self.g.t, turn=self.turn, ev=kind, tech=self.rnd.short[tech], text=msg, **self.project_outcome(tech, kind)))
        if flags["elec"]:
            interrupts.append("election")
        w, c, kinds = self.warn_and_crisis(band_events, flags, snap)
        interrupts += kinds
        msgs += w + c
        if flags["coup_att"] or flags["rev_att"]:
            interrupts.append("regime")
        if flags["coup_ok"] or flags["rev_ok"]:
            self.collapsed = True
            msgs.append("COLLAPSE: irregular change of government. The run ends here; `end` takes the survey.")
        budget_dt = FS.months_to_budget(self)
        rec = dict(k="turn", turn=self.turn, tick=self.g.t, secs=round(self.secs_active + self.secs_idle, 2), secs_active=round(self.secs_active, 2),
                   secs_idle=round(self.secs_idle, 2), orders=self.turn_orders,
                   n_default=int(sum(abs(self.g.x[0, Pr.IX[l]] - self.defaults[Pr.IX[l]]) < 1e-12 for l in Pr.INAMES)),
                   n_lines=len(Pr.INAMES), n_auto=len(self.auto_lines), why=self.turn_why, state=snap,
                   budget=self.budget_lines(), split=self.forces.split.round(4).tolist(), interrupts=sorted(set(interrupts)),
                   pending=jsonable(dict(lines=self.pending, taxes=self.pend_tax, brackets=self.pend_sched is not None)), months_to_budget=budget_dt,
                   fiscal=self.fiscal_record(), why_text=list(self.turn_text))
        self.log.add(rec)
        self.turn_orders = self.turn_why = 0
        self.turn_text = []
        self.secs_active = self.secs_idle = 0.0
        return sorted(set(interrupts)), msgs

    def fiscal_record(self):
        """H-20: the turn's fiscal figures: revenue by source, spending by line, deficit, yield (annual rates, shares of GDP)."""
        rev = EX.revenue_now(self)
        terms, f = EX.spending_terms(self)
        yp = {k: float(v[0]) for k, v in LAST_FINANCE["yield_parts"].items()}
        tot = f["spending"] + f["mandatory"] + f["interest"]
        return dict(revenue_total=sum(rev.values()), revenue=rev, spending_total=tot, spending=dict(terms), deficit=tot - sum(rev.values()),
                    deficit_12m=self.trailing("deficit"), interest=f["interest"], debt=float(self.g.econ.st["d"][0]), yield_=float(self.g.econ.st["yld"][0]),
                    yield_parts=yp, gdp_bn=FS.ledger(self)["gdp_bn"])

    def project_message(self, kind, tech, startable0):
        r = self.rnd
        info = r.start_info.get(tech)
        out = self.project_outcome(tech, kind)
        free = int(RND.PR.n_slots(self.rnd_budget)) - r.running()
        new = sorted(r.short[t] for t in r.startable() - startable0)
        bn = lambda u: r.bn(u, self.year, self.P["gdp_1955_bn"])
        text = f"R&D {kind}: {r.short[tech]} ({r.label(tech)})"
        if kind == "proven":
            text += f". Effect: {'force quality q x%.2f' % self.forces.q if r.is_military(tech) else 'trend growth now +%.2f %%/yr' % (100 * self.extra_g)}"
        if info:
            prog = float(r.s.p_prog[0, 0, tech]) if kind != "proven" else 1.0
            spent = out.get("spent", 0.0)
            eac = spent if kind == "proven" else spent / max(prog, 0.05)
            text += f". Cost to date ${bn(spent):.2f}bn; EAC ${bn(eac):.2f}bn vs BAC ${bn(info['bac']):.2f}bn ({100 * (eac / info['bac'] - 1):+.0f}%); start P50 ${bn(info['cost50']):.2f}bn / P80 ${bn(info['cost80']):.2f}bn"
        text += f". Slots: {r.running()} running, {max(free, 0)} free"
        if new:
            text += ". Now startable: " + ", ".join(new[:6]) + (f" and {len(new) - 6} more" if len(new) > 6 else "")
        return text

    def project_outcome(self, tech, kind):
        info = self.rnd.start_info.get(tech)
        if not info:
            return {}
        spent, months = float(self.rnd.stats.spend_dev[0, 0, tech]), (self.g.t - info["tick"])
        return dict(spent=spent, months=months, est_cost50=info["cost50"], est_cost80=info["cost80"], est_mon50=info["mon50"],
                    est_mon80=info["mon80"], cost_vs_p50=spent / info["cost50"], months_vs_p50=months / info["mon50"])

    def warn_and_crisis(self, band_events, flags, snap):
        """H-18: the spec bands (bands.py). Entries are warnings (Info kinds are listed but do not interrupt); the Critical kinds, coup or
        revolution attempts, election losses and deterrence below 25 % are crises; `lead_turns` is turns since a live warning of the lead-up kinds."""
        g, found, msgs, kinds = self.g, [], [], []
        for kind, edge, value in band_events:
            sev, enter, leave, text, link = BD.KINDS[kind]
            if edge == "exit":
                self.log.add(dict(k="band_exit", turn=self.turn, tick=g.t, kind=kind, value=value))
                continue
            if kind == "gov.election":
                sev = "Warning" if flags["elec_lost"] else "Info"
                text = "election LOST" if flags["elec_lost"] else "election held; the government survives"
            if kind in ("gov.coup", "gov.revolution"):
                sev = "Critical" if (flags["coup_ok"] or flags["rev_ok"]) else "Warning"
            self.bands.last[kind] = self.turn
            self.log.add(dict(k="warning", turn=self.turn, tick=g.t, kind=kind, severity=sev, value=value, enter=enter, text=text, why=link))
            if kind in QUIET:                                         # logged, not printed (about one a turn and a half)
                continue
            shown = kind.startswith(("eco.", "forces.")) or kind in ("gov.unrest", "gov.legitimacy", "gov.coup_risk", "gov.revolution_risk", "gov.coalition_fragile")
            msgs.append(f"{sev.upper()} {kind}: {text}" + (f" ({value:.3g})" if shown else "") + f"  -> `why {link}`")
            if sev != "Info" and kind != "gov.election":
                kinds.append("critical" if sev == "Critical" else "warning")
            if kind in ("eco.debt_critical", "eco.fiscal_crisis"):
                found.append(("debt", "debt crisis: " + ("bond spread %.1f%%" % (100 * value) if kind == "eco.debt_critical" else "arrears or a bailout")))
            elif kind in ("eco.hyperinflation", "eco.inflation_critical"):
                found.append(("inflation", f"inflation crisis ({kind})"))
            elif kind == "gov.no_confidence":
                found.append(("coalition", "no-confidence vote replaced the coalition"))
        for kind, label, on in (("coup", "coup attempt", flags["coup_att"]), ("coup", "revolution attempt", flags["rev_att"]), ("election", "election lost", flags["elec_lost"])):
            if on:
                found.append((kind, label))
        if snap["deterrence"] < self.P["crisis"]["deterrence"]:
            found.append(("deterrence", f"deterrence crisis: odds {snap['deterrence']:.0%}"))
        crisis_msgs = []
        for kind, label in found:
            if self.crisis_open.get(kind) == self.turn - 1:          # one record per run of consecutive turns
                self.crisis_open[kind] = self.turn
                continue
            self.crisis_open[kind] = self.turn
            lead = self.bands.lead(kind, self.turn, g)
            self.log.add(dict(k="crisis", turn=self.turn, tick=g.t, kind=kind, label=label, lead_turns=lead))
            crisis_msgs.append(f"CRISIS {label}. " + ("Unwarned." if lead is None else f"Warned {lead} turn(s) ago."))
            kinds.append("crisis")
        return msgs, crisis_msgs, kinds

    # =================================================================================================================
    # I/O
    # =================================================================================================================
    def read(self, prompt):
        if self.replay:
            line = self.replay.pop(0)
        else:
            if self.log.muted:                                       # replay finished: from here on it is live
                self.log.muted, self.echo = False, self.live_echo
                self.t_input = time.time()
                self.say(self.cmd_status([]))
            line = self.ask(prompt)
            gap = time.time() - self.t_input
            if gap > self.P["idle_secs"]:
                self.secs_idle += gap
            else:
                self.secs_active += gap
        self.inputs += 1
        self.log.add(dict(k="in", n=self.inputs, line=line))
        self.t_input = time.time()
        return line

    def say(self, text):
        if text:
            self.echo(text)

    def play(self):
        """The REPL. Ends on `end` or EOF (the log is already on disk)."""
        self.say(f"{self.script}  seed {self.seed}  to {self.sc['end_year']}.  Governance switches: no-confidence stabilizer "
                 f"{'ON' if self.g.P['nc_better'] else 'off'} (cooldown {self.g.P['nc_cooldown']} mo), climate-trend candidate "
                 f"{'ON' if self.g.P['gap_trend'] else 'off'}.  Money: GDP_1955_BN = {self.P['gdp_1955_bn']:.0f} (an assumption).")
        self.say(HT.help_text())
        self.helped = True
        self.say(self.cmd_status([]))
        if self.survey:
            self.survey_start()
        while not self.done:
            try:
                line = self.read(f"[{self.year:.2f} t{self.turn}] > ")
            except EOFError:
                break
            self.say(self.execute(line))
            if not self.done and line.split()[:1] not in (["help"], ["why"], ["note"], ["end"], ["next"], ["status"], []):
                self.say(self.strip())

    def execute(self, line):
        words = line.split()
        if not words:
            return ""
        cmd = words[0].lower()
        if self.awaiting is not None and cmd not in ("confirm", "help", "why", "status", "note", "levers", "budget", "pending", "society", "factions", "institutions"):
            self.awaiting = None
        fn = getattr(self, "cmd_" + cmd, None)
        if fn is None:
            near = HT.nearest(cmd, list(HT.COMMANDS))
            return f"unknown command '{words[0]}'" + (f"; did you mean `{near}`?" if near else "") + " (try help)"
        try:
            return fn(words[1:])
        except (ValueError, KeyError, IndexError) as ex:
            return f"error: {ex.args[0] if ex.args else ex}"

    def order(self, **kw):
        self.turn_orders += 1
        self.log.add(dict(k="order", turn=self.turn, tick=self.g.t, **kw))

    # =================================================================================================================
    # Gate preview and the confirm step (H-13, H-19)
    # =================================================================================================================
    def gate_text(self, pv, name):
        """Text for a gate_preview result: allowed or blocked, PC, each institution's signed margin, each faction's approval change."""
        g = self.g
        code = int(pv["code"][0])
        if pv["kind"] == "invalid":
            return f"  gate: {name}: invalid order (no effect)."
        pc = float(pv["pc_cost"][0])
        lines = [f"  gate [{pv['kind']}]: " + ("ALLOWED" if code == 0 else f"BLOCKED: {G.GATE_CODES[code]}" + (f" by {Pr.INST[int(pv['inst'][0])]}" if int(pv["inst"][0]) >= 0 else "")
                                              + (" (can be overridden: decree powers)" if bool(pv["overridable"][0]) else ""))
                 + f".  Political capital: costs {pc:.1f} of {float(g.PC[0]):.0f} available" + ("" if pc > 0 else " (budgets and taxes cost none, WS-04 §4.7)")]
        has, m = pv["has"][0], pv["margin"][0]
        if has.any():
            lines.append("  institutions with a say (margin m >= 0 approves, < 0 vetoes): " + ", ".join(
                f"{Pr.INST[i]} {m[i]:+.4f} {'approves' if m[i] >= 0 else 'VETOES'}" for i in np.flatnonzero(has)))
        else:
            lines.append("  institutions: none has a say on this kind of order.")
        dA = pv["dA"][0] * g.active[0]                               # a dormant faction (Disarmament before 1958) has no approval to change
        order = np.argsort(-np.abs(dA))
        shown = [f for f in order if abs(dA[f]) >= 0.005][:6]
        lines.append("  factions' projected approval change: " + (", ".join(f"{Pr.FACTIONS[f]} {dA[f]:+.2f}" for f in shown) if shown else "none above 0.005"))
        return "\n".join(lines)

    def gate(self, order, with_pending=False):
        """gate_preview of one order after the orders already queued (log order: PC spent by the earlier ones is deducted first)."""
        orders = [od["order"] for od in self.queue] + [order]
        self.preview_pending = with_pending
        try:
            return G.gate_preview(self.g, orders)[-1]
        finally:
            self.preview_pending = False

    def commit_or_confirm(self, text, pv, apply, reasons):
        """Apply an order now, or ask for `confirm` when it is blocked, costs over the PC share, or trips an input check."""
        pc = float(pv["pc_cost"][0])
        if int(pv["code"][0]) != 0:
            reasons = [f"BLOCKED by the gate; it will fail again at enactment and may raise gov.institution_resists"] + reasons
        if pc > self.P["confirm_pc_share"] * float(self.g.PC[0]):
            reasons.append(f"it costs {pc:.1f} political capital, over {100 * self.P['confirm_pc_share']:.0f}% of the {float(self.g.PC[0]):.0f} available")
        if reasons:
            self.awaiting = dict(text=text, apply=apply)
            return "Confirm needed: " + "; ".join(reasons) + ". `confirm` to apply, anything else cancels."
        return apply()

    def cmd_confirm(self, a):
        if self.awaiting is None:
            return "nothing to confirm"
        aw, self.awaiting = self.awaiting, None
        return aw["apply"]()

    # =================================================================================================================
    # Commands
    # =================================================================================================================
    def cmd_help(self, a):
        self.helped = True
        return HT.help_text(a[0] if a else None)

    def strip(self):
        """H-03: the headline strip after every command: economy, public finances (enacted and pending), polity, the next budget."""
        s, L = self.snap, FS.ledger(self)
        ck = (self.g.t, self.version)
        if self._cache.get("strip") != ck:
            self._cache["strip"], self._cache["rev"] = ck, EX.revenue_now(self)
        rev = sum(self._cache["rev"].values())
        f = EX.flow_shares(self)
        spend = f["spending"] + f["mandatory"] + f["interest"]
        deficit = spend - rev
        m = lambda x: FS.money(x, L)
        pc = lambda x: f"{100 * x:.1f}%"
        interest_rev = f["interest"] / rev if rev else 0
        lines = [f"| {int(self.year)} Q{int((self.year % 1) * 4) + 1} t{self.turn} | GDP {s['gdp']:.2f}x ({m(1)}/yr, 1955 $)  growth {pc(s['growth'])}  inflation {pc(s['inflation'])}  unemployment {pc(s['unemployment'])}",
                 f"| FISCAL (annual rate, % of GDP and $bn at 1955 prices): revenue {pc(rev)} {m(rev)} | spending {pc(spend)} {m(spend)} | deficit {pc(deficit)} {m(deficit)} | "
                 f"interest {pc(f['interest'])} = {pc(interest_rev)} of revenue | debt {pc(s['debt'])}"]
        if self.has_pending():
            e = self.estimate_cached()
            lines.append(f"| PENDING (from {FS.budget_label(self)}, static estimate): revenue {pc(rev + e['revenue'])} ({100 * e['revenue']:+.1f} pp) | spending {pc(spend + e['spending'])} "
                         f"({100 * e['spending']:+.1f} pp) | deficit {pc(deficit + e['deficit'])} ({m(e['deficit']) if e['deficit'] >= 0 else '-' + m(-e['deficit'])})")
        lines.append(f"| POLITY Σ {s['support']:+.2f}  L {s['legitimacy']:.2f}  PC {s['pc']:.0f}  election in {s['months_to_election']:.0f} mo | next budget {FS.budget_label(self)} "
                     f"(in {FS.months_to_budget(self) + 1} mo)" + ("  [COLLAPSED]" if self.collapsed else ""))
        return "\n".join(lines)

    def estimate_cached(self):
        ck = (self.g.t, self.version, json.dumps(jsonable([self.pending, self.pend_tax, self.pend_sched]), sort_keys=True))
        if self._cache.get("est_key") != ck:
            self._cache["est_key"], self._cache["est"] = ck, FS.estimate(self)
        return self._cache["est"]

    def cmd_status(self, a):
        s = self.snap
        pct = lambda x: f"{100 * x:.1f}%"
        det = s["deterrence"]
        yr = self.year
        lines = [f"{int(yr)} Q{int((yr % 1) * 4) + 1}  turn {self.turn}  {s['regime']}  coalition {s['coalition']:.3f} (needs {s['theta']:.2f})  coup {pct(s['coup_annual'])}/yr  unrest {s['unrest']:.3f}",
                 self.strip(),
                 f"FORCES   V {s['V']:.3f}  r {s['r']:.2f}  q {s['q']:.2f}  I {s['I']:.3f} vs threat {s['threat']:.3f}  deterrence {det:.0%}  "
                 f"defense {pct(self.lever('defense'))}  split proc/O&S/R&D {'/'.join(f'{100 * x:.0f}' for x in self.forces.split)}",
                 f"R&D      pool ${self.rnd.bn(12 * s['rnd_budget'], yr, self.P['gdp_1955_bn']):.2f}bn/yr  {s['running']}/{s['slots']} slots  proven {s['proven']}  extra growth {100 * s['extra_g']:.2f}%/yr"]
        return "\n".join(lines)

    # ---- levers (H-02)
    def cmd_levers(self, a):
        L, est = FS.ledger(self), self.estimate_cached()
        fx = {**{k: v for k, v in est["d_sp"].items()}, **{"tax:" + k: -v for k, v in est["d_rev"].items()}}
        rows = ["line             value    unit             default  money/yr         status                              deficit effect if enacted"]
        mand = FS.mandatory_share(self)
        for name in BUDGET_LINES:
            v, dflt = self.lever(name), self.defaults[Pr.IX[name]]
            if name == "strategic":
                unit, money = "share of defense", "-"
                val = f"{v:.2f}"
            else:
                unit = "% of GDP"
                val = f"{100 * v:.2f}%"
                money = FS.money(mand if name == "transfers" else v, L) + ("*" if name == "transfers" else "")
            status = "auto" if name in self.auto_lines else "enacted"
            if name in self.pending:
                status = f"PENDING -> {100 * self.pending[name]:.2f}%" if name != "strategic" else f"PENDING -> {self.pending[name]:.2f}"
                status += f" ({FS.budget_label(self)})"
            if name in self.supp:
                status += f"  supplemental {100 * self.supp[name]:+.2f} pp until the next budget"
            eff = fx.get(name)
            effs = f"{100 * eff:+.2f} pp ({FS.money(eff, L, signed=True)})" if eff else ""
            note = POLITICAL_ONLY.get(name, "")
            rows.append(f"{name:<16} {val:<8} {unit:<16} {100 * dflt if name != 'strategic' else dflt:<8.2f} {money:<16} {status:<35} {effs} {note}")
        rows.append("  * transfers: the line is an index (cover = line / 6% of GDP); the money shown is the actual pensions + benefits outlay.")
        st = self.g.econ.st
        sched = st["dist"]["schedule"]
        parts = EX.revenue_now(self)
        for name, key, base in (("corporate tax", "corp", "profits"), ("payroll tax", "payroll", "wages"), ("VAT", "vat", "consumption")):
            cur, new = FS.rate(st, key), self.pending_tax()[key]
            part = parts[{"corp": "corporate tax", "payroll": "payroll tax", "vat": "VAT"}[key]]
            status = "enacted" if key not in self.pend_tax else f"PENDING -> {100 * new:.1f}% ({FS.budget_label(self)})"
            eff = fx.get("tax:" + {"corp": "corporate tax", "payroll": "payroll tax", "vat": "VAT"}[key])
            rows.append(f"{name:<16} {100 * cur:<7.1f}% rate on {base:<10} {100 * self.start_tax[key]:<8.1f} {FS.money(part, L) + ' revenue':<16} {status:<35} "
                        + (f"{100 * eff:+.2f} pp ({FS.money(eff, L, signed=True)})" if eff else ""))
        for b, (thr, rate) in enumerate(zip(self.pending_schedule()["thresholds"], self.pending_schedule()["rates"])):
            cur = sched["rates"][b]
            part = parts[f"income tax, bracket {b + 1}"]
            same = self.pend_sched is None or (abs(rate - cur) < 1e-12 and abs(thr - sched["thresholds"][b]) < 1e-12)
            status = "enacted" if same else f"PENDING -> {100 * rate:.1f}% from {thr:.2f}x ({FS.budget_label(self)})"
            rows.append(f"income tax {b + 1:<5} {100 * cur:<7.1f}% on earnings above {sched['thresholds'][b]:.2f}x mean wage ({FS.unit_usd(L, st) * sched['thresholds'][b]:,.0f} $/yr)  {FS.money(part, L)} revenue  {status}")
        for name in ("regulation", "spoils"):
            v = self.lever(name)
            doc = {"regulation": "shadow economy -> revenue (WS-03 §3.5); Economy axis", "spoils": "corruption stock K; Government axis"}[name]
            rows.append(f"{name:<16} {v:<8.2f} {'0 to 1':<16} {self.defaults[Pr.IX[name]]:<8.2f} {'-':<16} {'enacted next month (no PC)':<35} {doc}")
        for name in LAW_LINES:
            if "all" not in a:
                continue
            rows.append(f"{name:<16} {self.lever(name):<8.0f} {'option':<16} {self.defaults[Pr.IX[name]]:<8.0f} {'-':<16} {'law: next month, 10 PC per step':<35} {HT.LINE_DOC[name][0]}")
        for name in INERT:
            if "all" in a:
                rows.append(f"{name:<16} {self.lever(name):<8.2f} {'-':<16} {self.defaults[Pr.IX[name]]:<8.2f} {'-':<16} {'no effect':<35} {POLITICAL_ONLY[name]}")
        rows.append("split (proc/O&S/R&D) " + "/".join(f"{x:.3f}" for x in self.forces.split) + "   default " + "/".join(f"{x:.3f}" for x in self.forces.default_split))
        rows.append(f"Budget lines and taxes enact together at the next budget ({FS.budget_label(self)}, in {FS.months_to_budget(self) + 1} months). `help <line>` explains one. `levers all` adds the laws.")
        return "\n".join(rows)

    # ---- budget and pending (H-04, H-05)
    def cmd_budget(self, a):
        L, st = FS.ledger(self), self.g.econ.st
        est = self.estimate_cached()
        rev = EX.revenue_now(self)
        pend = self.has_pending()
        head = f"PUBLIC ACCOUNTS: annual rates at today's GDP; % of GDP and $bn at 1955 prices (current prices: x{L['pl']:.2f})."
        head2 = f"{'':<44}{'enacted':>16}" + (f"{'pending':>18}{'change':>10}" if pend else "")
        out = [head, head2, "REVENUE"]
        cell = lambda x: f"{100 * x:5.2f}% {FS.money(x, L):>9}"
        tot0 = tot1 = 0.0
        for k, v in rev.items():
            d = est["d_rev"].get(k, 0.0)
            tot0, tot1 = tot0 + v, tot1 + v + d
            out.append(f"  {k:<42}{cell(v):>16}" + (f"{cell(v + d):>18}{100 * d:+9.2f}" if pend else ""))
        out.append(f"  {'total revenue':<42}{cell(tot0):>16}" + (f"{cell(tot1):>18}{100 * (tot1 - tot0):+9.2f}" if pend else ""))
        out.append("SPENDING")
        terms, f = EX.spending_terms(self)
        sp0 = sp1 = 0.0
        lines = FS.spending_lines(self)
        tot_lines = sum(lines.values())
        for name, v in terms:
            d = est["d_sp"].get(name, 0.0)
            if name.endswith("(no lever)"):
                d = 0.0
            if name == "pensions" and "transfers" in est["d_sp"]:
                d = est["d_sp"]["transfers"] * f["pensions"] / max(f["pensions"] + f["benefits"], 1e-12)
            if name == "unemployment benefits" and "transfers" in est["d_sp"]:
                d = est["d_sp"]["transfers"] * f["benefits"] / max(f["pensions"] + f["benefits"], 1e-12)
            sp0, sp1 = sp0 + v, sp1 + v + d
            if abs(v) > 1e-9 or abs(d) > 1e-9:
                out.append(f"  {name:<42}{cell(v):>16}" + (f"{cell(v + d):>18}{100 * d:+9.2f}" if pend else ""))
        out.append(f"  {'total spending':<42}{cell(sp0):>16}" + (f"{cell(sp1):>18}{100 * (sp1 - sp0):+9.2f}" if pend else ""))
        prim0, over0 = tot0 - (sp0 - f["interest"]), tot0 - sp0
        out.append("BALANCE")
        out.append(f"  {'primary balance (+ surplus)':<42}{cell(prim0):>16}" + (f"{cell(prim0 + (tot1 - tot0) - (sp1 - sp0)):>18}" if pend else ""))
        out.append(f"  {'overall balance (+ surplus)':<42}{cell(over0):>16}" + (f"{cell(over0 + (tot1 - tot0) - (sp1 - sp0)):>18}" if pend else ""))
        out.append(f"  debt service: interest {100 * f['interest']:.2f}% of GDP = {100 * f['interest'] / tot0:.1f}% of revenue; effective rate on debt {100 * float(st['ieff_d'][0]):.2f}%")
        h = list(self.flow_hist)
        yy = sum(m["ynom"] / 12 for m in h)
        fin = lambda k: sum(m[k] for m in h) / yy
        out.append("FINANCING (last 12 months, % of GDP): " + f"bonds {100 * fin('bonds'):.2f}  money {100 * fin('money'):.2f}  reserves {100 * fin('reserves'):.2f}  "
                   f"bailout {100 * fin('bailout'):.2f}  arrears {100 * fin('arrears'):.2f}  (yield {100 * float(st['yld'][0]):.2f}%, spread {100 * self.snap['spread']:.2f}%, treasury {float(st['treasury'][0]):.3f})")
        out.append(f"Last 12 months actual: revenue {100 * self.trailing('revenue'):.2f}%, deficit {100 * self.trailing('deficit'):.2f}%. "
                   + (f"Pending changes take effect at the budget of {FS.budget_label(self)}; the pending column is a static estimate, no behavioural response, no interest on the added debt." if pend
                      else f"Next budget {FS.budget_label(self)}; nothing pending."))
        return "\n".join(out)

    def cmd_pending(self, a):
        if not self.has_pending():
            return "nothing pending. Next budget " + f"{FS.budget_label(self)}."
        est = self.estimate_cached()
        L = est["L"]
        out = [f"PENDING for the budget of {FS.budget_label(self)} (static estimate over a full year at today's GDP; no behavioural response, no interest on the added debt):"]
        for k, v in self.pending.items():
            out.append(f"  {k}: {self.fmt_line(k, self.enacted[Pr.IX[k]])} -> {self.fmt_line(k, v)}   spending {100 * est['d_sp'][k]:+.2f}% of GDP ({FS.money(est['d_sp'][k], L, signed=True)})")
        for k, v in est["d_rev"].items():
            if abs(v) > 1e-12:
                out.append(f"  {k}: revenue {100 * v:+.2f}% of GDP ({FS.money(v, L, signed=True)})")
        out.append(f"  total: revenue {100 * est['revenue']:+.2f}%, spending {100 * est['spending']:+.2f}%, deficit {100 * est['deficit']:+.2f}% of GDP ({FS.money(est['deficit'], L, signed=True)})")
        out.append(self.gate_text(self.gate(self.pending_order(), with_pending=True), "budget"))
        return "\n".join(out)

    def pending_order(self):
        lines = {k: self.pending.get(k, float(self.enacted[Pr.IX[k]])) for k in BUDGET_LINES}
        return self.budget_order(lines, self.pending_tax(), self.pending_schedule())

    @staticmethod
    def fmt_line(k, v):
        return f"{v:.2f}" if k == "strategic" else f"{100 * v:.2f}%"

    # ---- set, supplemental, tax
    def parse_value(self, text):
        return float(text[:-1]) / 100 if text.endswith("%") else float(text)

    def check_line(self, line, val):
        """H-21: unknown names are rejected with a suggestion; out-of-bound values and values over 3x the default need a confirm."""
        if line in DERIVED:
            raise ValueError(f"{line} is derived from the tax schedule; use `{DERIVED[line]}` (`tax` shows the schedule)")
        if line not in Pr.IX:
            near = difflib.get_close_matches(line, list(Pr.IX) + list(HT.COMMANDS), n=3, cutoff=0.5)
            raise ValueError(f"unknown line '{line}'" + (f"; did you mean {', '.join(near)}?" if near else "") + " (see `levers all`)")
        reasons = []
        lo, hi = BOUNDS.get(line, BOUNDS["default"])
        if not lo <= val <= hi:
            reasons.append(f"{val:g} is outside the usual range {lo:g} to {hi:g} for {line}")
        dflt = float(self.defaults[Pr.IX[line]])
        if dflt > 0 and val > self.P["confirm_x_default"] * dflt and line in BUDGET_LINES + OTHER_LINES:
            reasons.append(f"{val:g} is more than {self.P['confirm_x_default']:g}x the default {dflt:g}")
        return reasons

    def cmd_set(self, a):
        if len(a) != 2:
            raise ValueError("usage: set <line> <value>   (value may be 5% or 0.05; `levers` lists the lines)")
        line = a[0]
        try:
            val = self.parse_value(a[1])
        except ValueError:
            raise ValueError(f"'{a[1]}' is not a number (use 5% or 0.05)")
        reasons = self.check_line(line, val)
        if line in INERT:
            return f"{line}: {POLITICAL_ONLY[line]}"
        if line in BUDGET_LINES:
            cur = self.pending.get(line, float(self.enacted[Pr.IX[line]]))
            cand = dict(self.pending)
            if abs(val - self.enacted[Pr.IX[line]]) < 1e-12:
                cand.pop(line, None)
            else:
                cand[line] = val
            lines = {k: cand.get(k, float(self.enacted[Pr.IX[k]])) for k in BUDGET_LINES}
            pv = self.gate(self.budget_order(lines, self.pending_tax(), self.pending_schedule()), with_pending=True)
            text = f"set {line} {val:g}"

            def apply():
                self.pending = cand
                self.auto_lines.discard(line)
                self.order(cmd="set", line=line, value=val, kind="budget", pc_cost=float(pv["pc_cost"][0]), allowed=bool(pv["allowed"][0]))
                return self.set_report(line, val, pv)
            return self.preview_text(line, val) + "\n" + self.gate_text(pv, "budget") + "\n" + self.commit_or_confirm(text, pv, apply, reasons)
        # laws, regulation, spoils: an immediate order for the next month
        kind = G.order_kind([line])
        order = dict(set={line: val}, kind=kind)
        pv = self.gate(order)
        text = f"set {line} {val:g}"

        def apply_now():
            self.queue.append(dict(order=order, text=text))
            self.auto_lines.discard(line)
            self.order(cmd="set", line=line, value=val, kind=kind, pc_cost=float(pv["pc_cost"][0]), allowed=bool(pv["allowed"][0]))
            return f"queued for next month: {text}" + (f". Political capital {float(pv['pc_cost'][0]):.1f} is charged then, if still allowed." if kind == "law" else ".")
        return self.gate_text(pv, line) + "\n" + self.commit_or_confirm(text, pv, apply_now, reasons)

    def preview_text(self, line, val):
        L = FS.ledger(self)
        old = float(self.enacted[Pr.IX[line]])
        if line == "strategic":
            return f"{line}: {old:.2f} -> {val:.2f} of defense (political only)."
        d = val - old
        dd = d * FS.mandatory_share(self) / max(old, 1e-9) * old if line == "transfers" else d
        if line == "transfers":
            dd = (val / max(old, 1e-9) - 1) * FS.mandatory_share(self)
        return (f"{line}: {100 * old:.2f}% -> {100 * val:.2f}% of GDP. Static estimate, full year: spending {100 * dd:+.2f}% of GDP "
                f"({FS.money(dd, L, signed=True)}/yr at 1955 prices), deficit {100 * dd:+.2f}% of GDP; no behavioural response. Takes effect at the budget of {FS.budget_label(self)}.")

    def set_report(self, line, val, pv):
        return f"pending: {line} = {self.fmt_line(line, val)} (enacted {self.fmt_line(line, self.enacted[Pr.IX[line]])}; enacts {FS.budget_label(self)}). `revert {line}` drops it." + (
            "  Marked political only." if line in POLITICAL_ONLY else "")

    def cmd_supplemental(self, a):
        if len(a) != 2:
            raise ValueError("usage: supplemental <line> <value>   (changes the line now, until the next budget)")
        line = a[0]
        val = self.parse_value(a[1])
        if line not in BUDGET_LINES or line == "strategic":
            near = difflib.get_close_matches(line, Pr.BUDGET, n=2, cutoff=0.5)
            raise ValueError(f"'{line}' is not a spending line" + (f"; did you mean {', '.join(near)}?" if near else "") + f". Lines: {', '.join(Pr.BUDGET)}")
        reasons = self.check_line(line, val)
        live = self.lever(line)
        months_left = FS.months_to_budget(self) + 1
        L, d = FS.ledger(self), val - live
        cost = d * L["gdp_bn"] * months_left / 12
        order = dict(set={line: val}, kind="supplemental")
        pv = self.gate(order)
        text = f"supplemental {line} {val:g}"

        def apply():
            self.queue.append(dict(order=order, text=text))
            self.order(cmd="supplemental", line=line, value=val, pc_cost=float(pv["pc_cost"][0]), allowed=bool(pv["allowed"][0]))
            return f"queued for next month: {text}. It reverts at the budget of {FS.budget_label(self)}."
        head = (f"supplemental {line}: {100 * live:.2f}% -> {100 * val:.2f}% of GDP for the {months_left} months to the next budget: "
                f"${cost:+,.2f}bn this fiscal year at 1955 prices (static: no behavioural response).")
        return head + "\n" + self.gate_text(pv, line) + "\n" + self.commit_or_confirm(text, pv, apply, reasons)

    def cmd_revert(self, a):
        if not a:
            raise ValueError("usage: revert <line|corp|vat|payroll|bracket|all>")
        what = a[0].lower()
        if what == "all":
            self.pending, self.pend_tax, self.pend_sched = {}, {}, None
        elif what in self.pending:
            del self.pending[what]
        elif what in self.pend_tax:
            del self.pend_tax[what]
        elif what in ("bracket", "brackets", "income") and self.pend_sched is not None:
            self.pend_sched = None
        else:
            raise ValueError(f"nothing pending named '{what}'")
        self.order(cmd="revert", line=what)
        return f"dropped pending {what}. Pending now: {', '.join(self.pending_names())}."

    def cmd_tax(self, a):
        L, st = FS.ledger(self), self.g.econ.st
        if not a:
            return self.tax_table()
        sub = a[0].lower()
        sched = self.pending_schedule()
        new_tax, new_sched = dict(self.pending_tax()), {"thresholds": list(sched["thresholds"]), "rates": [float(r) for r in sched["rates"]]}
        if sub in ("corp", "vat", "payroll"):
            if len(a) != 2:
                raise ValueError(f"usage: tax {sub} <rate>   (a statutory rate on {FS.TAX_BASE[sub]}: 0.25 or 25%)")
            val = self.parse_value(a[1])
            new_tax[sub] = val
            desc, reasons = f"{sub} tax rate {100 * FS.rate(st, sub):.1f}% -> {100 * val:.1f}% on {FS.TAX_BASE[sub]}", []
            if not 0 <= val <= 0.8:
                reasons.append(f"{100 * val:.1f}% is outside 0 to 80%")
            if val > self.P["confirm_x_default"] * self.start_tax[sub]:
                reasons.append(f"more than {self.P['confirm_x_default']:g}x the starting {100 * self.start_tax[sub]:.1f}%")
        elif sub == "bracket":
            if len(a) != 4 or a[2] not in ("rate", "threshold"):
                raise ValueError("usage: tax bracket <1-4> rate <r>   |   tax bracket <2-4> threshold <t>   (threshold: multiples of the mean wage, or $12000 for $ per year at 1955 prices)")
            i = int(a[1]) - 1
            if not 0 <= i < len(new_sched["rates"]):
                raise ValueError(f"bracket must be 1 to {len(new_sched['rates'])}")
            reasons = []
            if a[2] == "rate":
                val = self.parse_value(a[3])
                new_sched["rates"][i] = val
                desc = f"bracket {i + 1} rate {100 * sched['rates'][i]:.1f}% -> {100 * val:.1f}% on earnings above {sched['thresholds'][i]:.2f}x the mean wage"
                if not 0 <= val <= 0.95:
                    reasons.append(f"{100 * val:.1f}% is outside 0 to 95%")
                if val > self.P["confirm_x_default"] * max(self.start_sched["rates"][i], 0.05):
                    reasons.append(f"more than {self.P['confirm_x_default']:g}x the starting {100 * self.start_sched['rates'][i]:.1f}%")
            else:
                if i == 0:
                    raise ValueError("bracket 1 starts at 0")
                u = FS.unit_usd(L, st)
                val = float(a[3][1:]) / u if a[3].startswith("$") else float(a[3])
                new_sched["thresholds"][i] = val
                if any(new_sched["thresholds"][j] >= new_sched["thresholds"][j + 1] for j in range(len(new_sched["thresholds"]) - 1)):
                    raise ValueError("thresholds must increase from bracket to bracket")
                desc = f"bracket {i + 1} threshold {sched['thresholds'][i]:.2f}x -> {val:.2f}x the mean wage (${val * u:,.0f}/yr)"
        else:
            raise ValueError("usage: tax | tax corp|vat|payroll <rate> | tax bracket <i> rate|threshold <value>")
        cand_tax = {k: v for k, v in new_tax.items() if abs(v - FS.rate(st, k)) > 1e-12}
        cand_sched = new_sched if any(abs(x - y) > 1e-12 for x, y in zip(new_sched["thresholds"] + new_sched["rates"], st["dist"]["schedule"]["thresholds"] + list(st["dist"]["schedule"]["rates"]))) else None
        lines = {k: self.pending.get(k, float(self.enacted[Pr.IX[k]])) for k in BUDGET_LINES}
        # the estimate and the gate are for the candidate tax state, not the old pending one
        saved = (self.pend_tax, self.pend_sched)
        self.pend_tax, self.pend_sched = cand_tax, cand_sched
        try:
            est = FS.estimate(self)
            pv = self.gate(self.budget_order(lines, self.pending_tax(), self.pending_schedule()), with_pending=True)
            inc = self.incidence_text(L)
        finally:
            self.pend_tax, self.pend_sched = saved
        text = "tax " + " ".join(a)

        def apply():
            self.pend_tax, self.pend_sched = cand_tax, cand_sched
            self.order(cmd="tax", args=" ".join(a), kind="budget", pc_cost=float(pv["pc_cost"][0]), allowed=bool(pv["allowed"][0]),
                       d_revenue=est["revenue"])
            return f"pending: {desc}; enacts {FS.budget_label(self)}. `revert {sub}` drops it."
        rev_lines = [f"  revenue {100 * v:+.2f}% of GDP ({FS.money(v, L, signed=True)}/yr)  {k}" for k, v in est["d_rev"].items() if abs(v) > 1e-12 and k in self.touched(cand_tax, cand_sched)]
        return (desc + f". Takes effect at the budget of {FS.budget_label(self)}.\n  estimated revenue change, full year at today's GDP (static: no growth, avoidance or income response): "
                f"{100 * est['revenue']:+.2f}% of GDP = {FS.money(est['revenue'], L, signed=True)} at 1955 prices (${est['revenue'] * L['gdp_cur_bn']:+,.1f}bn now)\n"
                + "\n".join(rev_lines) + "\n" + inc + "\n" + self.gate_text(pv, "budget") + "\n" + self.commit_or_confirm(text, pv, apply, reasons))

    @staticmethod
    def touched(tax, sched):
        names = {"corp": "corporate tax", "vat": "VAT", "payroll": "payroll tax"}
        out = {names[k] for k in tax}
        if sched is not None:
            out |= {f"income tax, bracket {b + 1}" for b in range(4)}
        return out

    def incidence_text(self, L):
        """Who pays the pending tax change: per adult per year, by income group, from the household panel."""
        st = self.g.econ.st
        hh = FS.household(self.g.econ)
        d = FS.tax_delta(self, self.pending_tax(), self.pending_schedule(), hh)
        tot = d["income"] + d["corp"] + d["vat"] + d["payroll"]
        rows = FS.group_rows(hh, tot, L, st)
        return "  who pays the change (per adult per year, 1955 $; % of the group's income): " + "; ".join(f"{n} {v:+,.0f} ({100 * s:+.2f}%)" for n, v, s in rows)

    def tax_table(self):
        L, st = FS.ledger(self), self.g.econ.st
        hh = FS.household(self.g.econ)
        sched = st["dist"]["schedule"]
        cur_rates, band = FS.bracket_rates(hh, sched)
        rev = EX.revenue_now(self)
        u = FS.unit_usd(L, st)
        le, wt = FS.earnings(hh), hh["wt"]
        out = [f"INCOME TAX on wages and pensions above each threshold (marginal rates). Mean wage = {u:,.0f} $/yr (1955 prices) per adult [D]; {L['adults_m']:.0f}m adults.",
               "bracket  from (x mean wage)  from ($/yr)  rate    taxpayers   revenue            status"]
        ps = self.pending_schedule()
        for b in range(len(sched["rates"])):
            thr, rate = sched["thresholds"][b], sched["rates"][b]
            payers = float(wt[le > thr + 1e-12].sum()) * L["adults_m"] if b else L["adults_m"]
            r = rev[f"income tax, bracket {b + 1}"]
            status = "enacted" if self.pend_sched is None or (abs(ps["rates"][b] - rate) < 1e-12 and abs(ps["thresholds"][b] - thr) < 1e-12) else \
                f"PENDING -> {100 * ps['rates'][b]:.1f}% from {ps['thresholds'][b]:.2f}x"
            out.append(f"  {b + 1}      {thr:>10.2f}x   {thr * u:>12,.0f}  {100 * rate:>5.1f}%  {payers:>7.1f}m   {100 * r:5.2f}% {FS.money(r, L):>9}   {status}")
        out.append("OTHER TAXES")
        for name, key, part in (("corporate", "corp", "corporate tax"), ("payroll", "payroll", "payroll tax"), ("VAT", "vat", "VAT")):
            cur = FS.rate(st, key)
            status = "enacted" if key not in self.pend_tax else f"PENDING -> {100 * self.pend_tax[key]:.1f}%"
            out.append(f"  {name:<9} {100 * cur:5.1f}% on {FS.TAX_BASE[key]:<22} (start {100 * self.start_tax[key]:.1f}%)  {100 * rev[part]:5.2f}% {FS.money(rev[part], L):>9}   {status}")
        out.append(f"  SOE profits: {100 * rev['SOE profits']:.2f}% {FS.money(rev['SOE profits'], L)} (state-owned share of capital income; not a lever)")
        out.append(f"  Shadow economy {100 * float(st['shadow'][0]):.0f}%: that share of every base pays nothing (raised by regulation and corruption).")
        out.append("Change: `tax corp 0.25`, `tax vat 7%`, `tax payroll 0.05`, `tax bracket 3 rate 0.4`, `tax bracket 3 threshold 2.0` (x mean wage) or `$6000`. Each prints the revenue estimate and who pays; all take effect at the next budget.")
        return "\n".join(out)

    # ---- society, factions, institutions (H-10 to H-12)
    def cmd_society(self, a):
        L, st = FS.ledger(self), self.g.econ.st
        hh = FS.household(self.g.econ)
        out = st["dist"]["out"]
        wt, p = hh["wt"], st["p"]
        le = FS.earnings(hh)
        pgdp = (wt @ le) / p["lab_share"]
        cons = FS.D.MPC_BIN[hh["bin"]] * hh["yd"]
        cons = cons * (p["cons_share"] * pgdp / (wt @ cons))
        lab_tax = FS.PN.bracket_tax(le, st["dist"]["schedule"]["thresholds"], st["dist"]["schedule"]["rates"])[0]
        tax = lab_tax + FS.rate(st, "corp") * hh["cap"] + FS.rate(st, "payroll") * le + FS.rate(st, "vat") * cons
        disp = hh["y"] - tax
        u = FS.unit_usd(L, st)
        y_sorted = np.argsort(hh["y"])
        cum = np.cumsum(wt[y_sorted] * hh["y"][y_sorted]) / (wt @ hh["y"])
        pop = np.cumsum(wt[y_sorted])
        bot50 = float(cum[np.searchsorted(pop, 0.5)])
        pc = lambda x: f"{100 * x:.1f}%"
        h0, g0 = self.dev_hist[0], self.dev_hist[-1]
        per_head = lambda ybar, pop: self.P["gdp_1955_bn"] * ybar * 1e9 / (pop * 1e6)
        lines = [f"DISTRIBUTION (the model's truth; no official-statistics layer, WS-03 §3.11)",
                 f"  Gini of income: before tax {float(out['gini_pre'][0]):.3f}, after tax and transfers {float(out['gini_post'][0]):.3f} (the panel's own taxes: brackets and corporate)",
                 f"  Income shares:  top 10% {pc(float(out['y_top10'][0]))}   top 1% {pc(float(out['y_top1'][0]))}   bottom 50% {pc(bot50)}",
                 f"  Wealth shares:  top 10% {pc(float(out['w_top10'][0]))}   top 1% {pc(float(out['w_top1'][0]))}   bottom 50% {pc(float(out['w_bot50'][0]))}",
                 f"BY INCOME GROUP  (per adult per year, 1955 $; tax = income + corporate + payroll + VAT at today's rates)",
                 "  group           gross income   tax paid   disposable   tax burden"]
        for name, lo, hi in FS.INCOME_GROUPS:
            m = (hh["bin"] >= lo) & (hh["bin"] < hi)
            w = wt[m] / wt[m].sum()
            y_, t_, d_ = (w @ hh["y"][m]) * u, (w @ tax[m]) * u, (w @ disp[m]) * u
            lines.append(f"  {name:<14} {y_:>12,.0f} {t_:>10,.0f} {d_:>12,.0f}   {pc(t_ / y_)}")
        lines.append("BY WEALTH GROUP")
        for g_, name in enumerate(FS.WEALTH_GROUPS):
            m = hh["group"] == g_
            w = wt[m] / wt[m].sum()
            y_, t_, d_ = (w @ hh["y"][m]) * u, (w @ tax[m]) * u, (w @ disp[m]) * u
            lines.append(f"  {name:<18} {y_:>10,.0f} {t_:>10,.0f} {d_:>12,.0f}   {pc(t_ / y_)}   ({100 * float(GROUP_POP[g_]):.1f}% of adults)")
        gd = per_head(*g0) / per_head(*h0) - 1 if len(self.dev_hist) > 1 else 0.0
        lines += [f"DEVELOPMENT   unemployment {pc(self.snap['unemployment'])}   GDP per head ${per_head(*g0):,.0f} (1955 $; start ${per_head(1.0, 165.0):,.0f}), "
                  f"change over the last {len(self.dev_hist) - 1} months {100 * gd:+.1f}%   education {pc(self.lever('education'))} of GDP   health {pc(self.lever('health'))}   civil R&D {pc(self.lever('civil_rnd'))}"]
        return "\n".join(lines)

    def cmd_factions(self, a):
        g = self.g
        F_ = Pr.NF
        names = [n.lower() for n in Pr.FACTIONS]
        if a:
            key = " ".join(a).lower()
            hit = [i for i, n in enumerate(names) if key in n]
            if len(hit) != 1:
                near = difflib.get_close_matches(key, names, n=2, cutoff=0.4)
                raise ValueError(f"'{key}' matches {len(hit)} factions" + (f"; did you mean {', '.join(near)}?" if near else ""))
            return self.faction_detail(hit[0])
        out = [f"FACTIONS (clout = share of power; approval A in [-1, +1]; bloc: C = governing coalition, else an opposition bloc number). Σ = {self.snap['support']:+.3f}, θ = {self.snap['theta']:.2f}",
               "  faction            clout  approval  bloc  main stances (axis: ideal -> current policy)                  demand"]
        for f in np.argsort(-g.c[0] * g.active[0]):
            if not g.active[0, f]:
                continue
            bloc = "C" if g.C[0, f] else str(int(g.blab[0, f]) + 1)
            sal = np.argsort(-g.sal[f] * np.abs(g.ideal[0, f] - g.p[0]))[:2]
            stance = "; ".join(f"{Pr.AXES[a_][:5]} {g.ideal[0, f, a_]:+.1f} -> {g.p[0, a_]:+.1f}" for a_ in sal if g.sal[f, a_] > 0)
            out.append(f"  {Pr.FACTIONS[f]:<18} {g.c[0, f]:.3f}  {g.A[0, f]:+.2f}      {bloc:<4}  {stance:<62}{self.demand_text(f)}")
        out.append("`factions <name>` shows the terms behind a faction's approval and what each budget line does to it.")
        return "\n".join(out)

    def demand_text(self, f):
        g = self.g
        if not (g.active[0, f] and g.Lam[0, f] < g.P["demand_lam"]):
            return ""
        code, up = divmod(int(g.item[0, f]), 2)
        what = Pr.AXES[code] + " axis" if code < Pr.NA else "defense line"
        return f"wants {'more' if up else 'less'} {what}"

    def faction_detail(self, f):
        g = self.g
        tm = EX.safe_terms(g)
        k = g.P["kappa_adapt"]
        parts = dict(material=tm["mat"][0], public=tm["pub"][0] - k * g.ema_pub[0], private=tm["prv"][0] - k * g.ema_prv[0], ideology=tm["ide"][0],
                     defense_line=tm["lin"][0], war=tm["war"][0], grievance=g.grv[0], baseline=g.b[0])
        U = sum(float(v[f]) for v in parts.values())
        out = [f"{Pr.FACTIONS[f]}: clout {g.c[0, f]:.3f}, approval {g.A[0, f]:+.3f} (= tanh(U / {g.P['u_s']}), U = {U:+.3f}), "
               f"{'in the coalition' if g.C[0, f] else 'opposition bloc ' + str(int(g.blab[0, f]) + 1)}",
               "  approval terms: " + ", ".join(f"{n} {float(v[f]):+.3f}" for n, v in parts.items()),
               "  stances (axis: ideal, salience, current policy): " + "; ".join(f"{Pr.AXES[a_]} {g.ideal[0, f, a_]:+.2f} s{g.sal[f, a_]:g} now {g.p[0, a_]:+.2f}" for a_ in range(Pr.NA) if g.sal[f, a_] > 0),
               f"  line interest (defense line term in U): {float(tm['lin'][0][f]):+.3f}" + (f"; demand: {self.demand_text(f)}" if self.demand_text(f) else "")]
        eff = []
        for line in Pr.BUDGET:
            x_new = float(self.enacted[Pr.IX[line]]) + 0.01
            pv = G.gate_preview(g, [dict(set={line: float(g.x[0, Pr.IX[line]]) + 0.01}, kind="budget")])[0]
            eff.append(f"{line} {pv['dA'][0, f]:+.3f}")
        out.append("  approval change from +1 pp of GDP in each line (before any money effect on others; gate_preview): " + ", ".join(eff))
        return "\n".join(out)

    def cmd_institutions(self, a):
        g = self.g
        out = ["INSTITUTIONS (W weight; veto scope: B budget, L law, R reform, W war; τ tolerance; λ party discipline; α autonomy effective (base); M morale in [-1, 1]; own = its budget line, % of GDP)",
               "  institution   W     veto   τ      λ     α eff (base)  M      own budget      controlling factions (share of control)"]
        B = G.inst_budget(g.x)[0]
        veto = g.T["veto"][g.pid[0]]
        for i, name in enumerate(Pr.INST):
            bits = "".join(ch for ch, b in zip("BLRW", (1, 2, 4, 8)) if int(veto[i]) & b) or "-"
            ctl = np.argsort(-g.q[0, :, i])[:3]
            ctl_s = ", ".join(f"{Pr.FACTIONS[f]} {100 * g.q[0, f, i]:.0f}%" for f in ctl if g.q[0, f, i] > 0.01)
            out.append(f"  {name:<12} {g.T['W'][g.pid[0], i]:.2f}  {bits:<5} {g.T['tau'][g.pid[0], i]:.3f}  {g.T['lam'][g.pid[0], i]:.2f}  {g.alpha[0, i]:.2f} ({g.alpha_base[0, i]:.2f})   {g.morale[0, i]:+.2f}  "
                       f"{('%.1f%%' % (100 * B[i])) if B[i] > 0 else '-':<14}  {ctl_s}")
        out.append("An institution vetoes an order when its margin m < 0 (see the gate preview). Its α weights its own corporate stake against its controllers' interest.")
        return "\n".join(out)

    # ---- other commands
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
        elif what in BUDGET_LINES or what in LAW_LINES or what in OTHER_LINES:
            self.auto_lines.add(what)
            if what in BUDGET_LINES:
                self.pending.pop(what, None)
                if abs(self.enacted[Pr.IX[what]] - self.defaults[Pr.IX[what]]) > 1e-12:
                    self.pending[what] = float(self.defaults[Pr.IX[what]])
            elif abs(self.lever(what) - self.defaults[Pr.IX[what]]) > 1e-12:
                self.queue.append(dict(order=dict(set={what: float(self.defaults[Pr.IX[what]])}, kind=G.order_kind([what])), text=f"auto {what}"))
            sub = "budget"
        else:
            near = difflib.get_close_matches(what, BUDGET_LINES + LAW_LINES + OTHER_LINES, n=2, cutoff=0.5)
            raise ValueError(f"cannot delegate '{what}'" + (f"; did you mean {', '.join(near)}?" if near else ""))
        self.order(cmd="auto", line=what)
        self.log.add(dict(k="delegate", turn=self.turn, tick=self.g.t, line=what, subsystem=sub))
        return f"{what} delegated: held at the preset default (applied at each budget)"

    def cmd_rnd(self, a):
        sub = a[0] if a else "list"
        year = self.year
        bn = lambda u: self.rnd.bn(u, year, self.P["gdp_1955_bn"])
        if sub == "list":
            which = a[1] if len(a) > 1 else "open"
            rows = self.rnd.rows(year, self.rnd_budget, "proven" if which == "proven" else "open")
            pool = 12 * self.rnd_budget
            out = [f"R&D pool ${bn(pool):.2f}bn/yr ({100 * (self.lever('civil_rnd') + self.lever('defense') * self.forces.split[2]):.2f}% of GDP); "
                   f"{self.rnd.running()}/{self.snap['slots']} slots. Costs in $bn (1955 prices) and months, P50 (median) / P80 (80% chance of not exceeding); "
                   f"Established/Promising/Speculative/Fringe/Longshot = how likely the line works.",
                   "tech                       dom  gen  status    class        P50 $bn  P80 $bn  P50 mo  P80 mo  effect when proven"]
            for r in rows:
                note = f"[{r['stage']} {100 * r['prog']:.0f}%, spent ${bn(r['spent']):.2f}bn] " if r["stage"] else (f"[ahead of its time: cost x{r['prem']:.1f}] " if r["prem"] > 1.05 else "")
                out.append(f"{r['name']:<26} {'mil' if r['mil'] else 'civ'}  {r['gen']}/{r['ngen']}  {r['status']:<8}  {r['cls']:<11} {bn(r['cost50']):>7.2f}  {bn(r['cost80']):>7.2f}  {r['mon50']:>6.0f}  {r['mon80']:>6.0f}  {note}{r['short']}")
            out.append("`rnd info <tech>` for the full card (what it unlocks, belief, estimate); `rnd list proven` for finished techs. Costs are the rnd prototype's, scaled to $bn by GDP_1955_BN [D].")
            return "\n".join(out)
        if len(a) != 2:
            raise ValueError("usage: rnd list [proven] | rnd info <tech> | rnd start <tech> | rnd cancel <tech>")
        t = self.rnd.find(a[1])
        if sub == "info":
            r = self.rnd.row(t, year)
            info = self.rnd.start_info.get(t)
            out = [f"{r['name']}: {r['label']} ({r['domain']}); generation {r['gen']} of {r['ngen']}; first possible {r['due']:.0f}; class {r['cls']}; {'military' if r['mil'] else 'civil'}; status {r['status']}",
                   f"  What proving it does: {r['effect']}",
                   f"  Belief (not truth): p(works) {r['pw']:.2f}; science maturity m {r['m']:.2f}; immaturity u {r['u']:.2f}" + (f"; premature by {r['due'] - year:.0f} years, cost x{r['prem']:.2f}" if r["prem"] > 1.05 else ""),
                   f"  Estimate now: cost P50 ${bn(r['cost50']):.2f}bn / P80 ${bn(r['cost80']):.2f}bn (BAC ${bn(r['bac']):.2f}bn), duration P50 {r['mon50']:.0f} / P80 {r['mon80']:.0f} months",
                   f"  = {100 * r['cost50'] / (12 * self.rnd_budget):.0f}% / {100 * r['cost80'] / (12 * self.rnd_budget):.0f}% of a year of the R&D pool (${bn(12 * self.rnd_budget):.2f}bn)"]
            if info:
                out.append(f"  Started {info['year']:.1f}: P50 ${bn(info['cost50']):.2f}bn / P80 ${bn(info['cost80']):.2f}bn; spent ${bn(r['spent']):.2f}bn; {r['stage']} {100 * r['prog']:.0f}%; failed tests {int(self.rnd.s.n_fail[0, 0, t])}")
            return "\n".join(out)
        if sub == "start":
            what = self.rnd.start(t, year, self.g.t, self.rnd_budget)
            self.order(cmd="rnd_start", tech=self.rnd.short[t])
            if what == "started":
                i = self.rnd.start_info[t]
                self.log.add(dict(k="rnd_start", turn=self.turn, tick=self.g.t, tech=self.rnd.short[t], mil=self.rnd.is_military(t),
                                  **{k: i[k] for k in ("m", "pw", "u", "bac", "cost50", "cost80", "mon50", "mon80")}))
                return (f"started {self.rnd.short[t]}: P50 ${bn(i['cost50']):.2f}bn / P80 ${bn(i['cost80']):.2f}bn, P50 {i['mon50']:.0f} / P80 {i['mon80']:.0f} months, "
                        f"p_works {i['pw']:.2f}. {self.rnd.effect(t)}")
            return f"resumed {self.rnd.short[t]}"
        if sub == "cancel":
            out = self.project_outcome(t, "cancel")
            self.rnd.cancel(t)
            self.order(cmd="rnd_cancel", tech=self.rnd.short[t])
            self.log.add(dict(k="rnd_cancel", turn=self.turn, tick=self.g.t, tech=self.rnd.short[t], **out))
            return f"cancelled {self.rnd.short[t]} after {out.get('months', 0)} months, ${bn(out.get('spent', 0)):.2f}bn spent"
        raise ValueError("usage: rnd list [proven] | rnd info <tech> | rnd start <tech> | rnd cancel <tech>")

    def cmd_why(self, a):
        if not a:
            raise ValueError("usage: why <figure>  (" + ", ".join(EX.VARS) + ", or a tech id)")
        var = a[0].lower()
        self.turn_why += 1
        text = self.explain(var)
        if text is None:
            self.log.add(dict(k="why", turn=self.turn, tick=self.g.t, var=var, hit=False, why_miss=True, text=""))
            near = HT.nearest(var, EX.VARS + list(EX.ALIAS))
            return f"why {var}: no breakdown" + (f"; did you mean `why {near}`?" if near else "") + f" (figures: {', '.join(EX.VARS)}, or a tech id)"
        self.turn_text.append(text)
        self.log.add(dict(k="why", turn=self.turn, tick=self.g.t, var=var, hit=True, text=text))
        return text

    def explain(self, var):
        b = EX.breakdown(self, var)
        if b is not None:
            return EX.render(b)
        if var == "rnd":
            return "use `why <tech id>` for a project (ids in `rnd list`)"
        try:
            t = self.rnd.find(var)
        except ValueError:
            return None
        return self.explain_project(t)

    def explain_project(self, t):
        r = self.rnd
        row = next((x for x in r.rows(self.year, self.rnd_budget) if x["tech"] == t), None)
        if row is None:
            return f"{r.short[t]}: {r.status_name(t)}; no open project"
        bn = lambda u: r.bn(u, self.year, self.P["gdp_1955_bn"])
        info, yr_budget = r.start_info.get(t), 12 * self.rnd_budget
        lines = [f"{row['name']} ({row['status']}, {row['cls']}, due {row['due']:.0f}, m_sci {row['m']:.2f}, p_works {row['pw']:.2f}):",
                 f"  engineering base {r.c.tech_base_dev[t]:.0f} x cost belief x premature {row['prem']:.2f} = budget at completion ${bn(row['bac']):.2f}bn",
                 f"  estimate now: P50 ${bn(row['cost50']):.2f}bn / P80 ${bn(row['cost80']):.2f}bn; {row['mon50']:.0f} / {row['mon80']:.0f} months (immaturity u = {row['u']:.2f})"]
        if info:
            s = r.s
            lines += [f"  at start (year {info['year']:.1f}): P50 ${bn(info['cost50']):.2f}bn / P80 ${bn(info['cost80']):.2f}bn; spent so far ${bn(row['spent']):.2f}bn "
                      f"= {100 * row['spent'] / yr_budget:.0f}% of a year's budget; {row['stage']} {100 * row['prog']:.0f}%",
                      f"  failed tests {int(s.n_fail[0, 0, t])}, rework still owed {float(s.p_rework[0, 0, t]):.0f}, gate finding seen: {bool(s.gate_event[0, 0, t])}"]
        return "\n".join(lines)

    def cmd_next(self, a):
        if self.collapsed:
            return "The government has fallen. Only `why`, `note` and `end` remain."
        n = int(a[0]) if a and a[0].isdigit() else 1
        ignore = "all" in a
        out, done, interrupts, stop = [], 0, [], "cap"
        if self.has_pending():
            e = self.estimate_cached()
            rev = sum(EX.revenue_now(self).values())
            f = EX.flow_shares(self)
            deficit = f["spending"] + f["mandatory"] + f["interest"] - rev + e["deficit"]
            if deficit > 0.06:
                out.append(f"WARNING: the pending budget would take the deficit to {100 * deficit:.1f}% of GDP (static estimate), above the 6% `eco.deficit_high` band.")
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
        """H-21: help has been offered (printed above). An answer that is a command is run as a command and the question repeats,
        so `help` is never logged as the survey answer."""
        while True:
            ans = self.read("Start survey: what do you expect to happen? (one line; `help` and the other commands still work) ")
            if ans.split()[:1] and hasattr(self, "cmd_" + ans.split()[0].lower()) and ans.split()[0].lower() not in ("note", "end"):
                self.say(self.execute(ans))
                continue
            break
        self.log.add(dict(k="survey", phase="start", key="expect", answer=ans, turn=self.turn))

    def survey_pulse(self):
        self.question("pulse", f"engaged_{self.turn}", f"[pulse, turn {self.turn}] Engaged right now, 1-5, plus an optional word:")

    def survey_end(self):
        self.say("End-of-session survey: 1-5, then optionally one line (e.g. `4 the trade-offs were clear`).")
        for key, text, qs in SURVEY_END:
            self.question("end", key, f"{text} {('(' + qs + ')') if qs else ''}, 1-5:")
        for key, text in SURVEY_OPEN:
            self.question("end", key, text)


GROUP_POP = sys.modules["econ_params"].GROUP_POP   # the five wealth groups' population shares (economy params)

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
