"""PT-0.1 H-18: warnings and crises on the spec bands.

* WS-03 §3.8 `eco.*` bands: tracked here from the economy's monthly output, edge-triggered on entry with the spec's exit
  levels (hysteresis); an exit is an event only.
* WS-04 §3.7 `gov.*` kinds: read from the governance prototype's per-tick flags (`g.notes`), which already apply §3.7's bands.
* `forces.deterrence`: the harness's own band on the forces stub (not in any spec) [D].
Severity, thresholds and the `why` link per kind are in KINDS. Kinds the prototype cannot raise are listed in CANNOT_FIRE
(README lists them with the reason).
"""
import numpy as np

# kind -> (severity, enter, exit, text, why variable). Thresholds are the spec's [D] content values.
KINDS = {
    "eco.negative_growth": ("Warning", "12-month real growth < 0", "> 0.5%", "real growth is negative", "growth"),
    "eco.inflation_high": ("Warning", "inflation > 10%", "< 8%", "inflation is high", "inflation"),
    "eco.inflation_critical": ("Warning", "inflation > 40%", "< 30%", "inflation is critical", "inflation"),
    "eco.hyperinflation": ("Critical", "monthly inflation >= 50%", "< 50% for 12 months", "hyperinflation", "inflation"),
    "eco.deficit_high": ("Warning", "deficit > 6% of GDP", "< 5%", "the deficit is very high", "deficit"),
    "eco.debt_critical": ("Critical", "bond spread > 500 bp", "< 400 bp", "the debt market is closing", "spread"),
    "eco.fiscal_crisis": ("Critical", "arrears > 0 or a bailout drawn", "both zero for 6 months", "the state cannot pay its bills", "deficit"),
    "eco.reserves_bloated": ("Info", "treasury > 6 months of spending while debt > 0", "< 4 months", "treasury reserves are bloated", "deficit"),
    "eco.shortages": ("Warning", "overhang > 10% of GDP", "< 7%", "price controls are causing shortages", "inflation"),
    "gov.unrest": ("Warning", "R >= 0.3 or 0.6", "5 points below", "unrest is rising", "unrest"),
    "gov.legitimacy": ("Warning", "L < 0.4 or 0.25", "5 points above", "legitimacy is falling", "legitimacy"),
    "gov.coup_risk": ("Warning", "coup odds >= 5% or 20% a year", "below 0.8x", "coup risk is rising", "coup"),
    "gov.revolution_risk": ("Warning", "revolution odds >= 2% or 10% a year", "below 0.8x", "revolution risk is rising", "coup"),
    "gov.coalition": ("Warning", "a member departs, or the coalition falls below theta", "event", "the coalition lost ground", "support"),
    "gov.budget_blocked": ("Warning", "the budget is vetoed or unconstitutional", "event", "the budget was blocked; last year's stays", "support"),
    "gov.election": ("Warning", "an election is held (Warning if lost)", "event", "election", "support"),
    "gov.succession": ("Warning", "a succession window opens", "event", "a succession is under way", "coup"),
    "gov.coup": ("Critical", "a coup is attempted (Critical if it succeeds)", "event", "coup attempt", "coup"),
    "gov.revolution": ("Critical", "a revolution is attempted (Critical if it succeeds)", "event", "revolution attempt", "coup"),
    "gov.extrication": ("Critical", "the regime exits by negotiated extrication", "event", "negotiated exit of the regime", "support"),
    "gov.regime_changed": ("Info", "any regime change", "event", "the regime changed", "support"),
    "gov.reform": ("Info", "a reform ratifies, fails or backlashes", "event", "a reform concluded", "support"),
    "gov.faction_activated": ("Info", "a dormant faction (Navy, Aerospace, Disarmament) activates", "event", "a faction became active", "support"),
    "gov.coalition_fragile": ("Warning", "Q_C < 0.35, a pivotal member turns negative, or a negative majority", "Q_C >= 0.40 and none of those", "the coalition is fragile", "support"),
    "gov.opposition_mobilized": ("Warning", "M > 1.2 while the main bloc exceeds theta/2", "M < 1.1", "the opposition is mobilised", "unrest"),
    "gov.no_confidence": ("Critical", "a constructive no-confidence vote replaces the coalition", "event", "no-confidence vote: a new coalition took over", "support"),
    "gov.floor_crossing": ("Warning", "a departing member joins an opposition bloc that reaches theta", "event", "a member crossed the floor", "support"),
    "gov.institution_resists": ("Warning", "an institution vetoes or is overridden", "event", "an institution resists", "support"),
    "gov.demand": ("Info", "the top agenda item changes", "event", "the top demand changed", "support"),
    "forces.deterrence": ("Warning", "deterrence odds < 40% (harness stub band)", "> 44%", "deterrence odds are low", "deterrence"),
}
CANNOT_FIRE = {   # kind -> reason (README)
    "gov.opposition_mobilized": "G-42: after the m0 calibration M <= 1.07, so the band 'M > 1.2' is unreachable (0 events over S1)",
    "eco.shortages": "the harness scripts run no price controls, so the overhang stays 0",
    "eco.hyperinflation": "needs monthly inflation >= 50%; the prototype's inflation never gets near it in the three scripts (possible only after a very long run of orders)",
    "eco.inflation_critical": "needs inflation > 40%; as for hyperinflation, not reached by the three scripts",
    "gov.extrication": "only the 'extrication' regimes (military junta presets) can raise it; the scripts use parliamentary_republic",
    "gov.succession": "only hereditary and appointed regimes have succession windows; parliamentary_republic is elected",
    "gov.faction_activated": "fires once, when Disarmament activates at month 36 (1958) in the stub world",
}
WARNS_FOR = dict(   # crisis kind -> warning kinds that count as its lead-up (Q7)
    debt=["eco.deficit_high", "eco.negative_growth", "eco.debt_critical"], inflation=["eco.inflation_high", "eco.inflation_critical"],
    coup=["gov.coup_risk", "gov.revolution_risk", "gov.unrest", "gov.legitimacy"], election=["gov.coalition", "gov.coalition_fragile"],
    coalition=["gov.coalition", "gov.coalition_fragile"], deterrence=["forces.deterrence"])
ARM_KEY = {"gov.unrest": "unrest", "gov.legitimacy": "legit", "gov.coup_risk": "coup", "gov.revolution_risk": "rev",
           "gov.coalition_fragile": "fragile", "gov.opposition_mobilized": "mob"}   # g._armed keys: a kind is live while its band is not re-armed
EVENT_LIVE_TURNS = 12      # an event kind (no band) counts as a live warning for this many turns [D]


class Bands:
    def __init__(self, P):
        self.P = P
        self.on = {k: False for k in KINDS}
        self.quiet = {"eco.fiscal_crisis": 0, "eco.hyperinflation": 0}
        self.last = {}                       # kind -> turn of the latest entry/event

    def live(self, kind, turn, g):
        """Is the warning of this kind still on (band not exited or re-armed; event within EVENT_LIVE_TURNS)?"""
        if kind in ARM_KEY:
            arm = g._armed.get(ARM_KEY[kind])
            return arm is not None and not np.all(arm)
        if kind.startswith(("eco.", "forces.")):
            return self.on[kind]
        return kind in self.last and turn - self.last[kind] <= EVENT_LIVE_TURNS

    def lead(self, crisis_kind, turn, g):
        live = [self.last[k] for k in WARNS_FOR.get(crisis_kind, []) if k in self.last and self.live(k, turn, g)]
        return turn - max(live) if live else None

    # ---- monthly update: returns events [(kind, edge, value)] with edge "enter" | "exit" | "event"
    def month(self, sess, flags):
        P, g = self.P, sess.g
        st, e = g.econ.st, g.e
        ev = []
        pi = float(e["infl"][0])
        pi_m = (1 + pi) ** (1 / 12) - 1
        f = sess.last_flows()
        spend_m = (f["spending"] + f["mandatory"]) if f else 0.0
        vals = dict(
            growth=float(e["growth"][0]), infl=pi, deficit=float(np.mean(st["def12"][:, 0])), spread=float(sess.last_finance()["spread"][0]),
            reserves=float(st["treasury"][0]) / spend_m if spend_m > 0 else 0.0, overhang=float(st["overhang"][0]),
            det=sess.forces.odds(sess.year))

        def band(kind, v, enter, leave, up=True):
            inside = v > enter if up else v < enter
            out = v < leave if up else v > leave
            if not self.on[kind] and inside:
                self.on[kind] = True
                ev.append((kind, "enter", v))
            elif self.on[kind] and out:
                self.on[kind] = False
                ev.append((kind, "exit", v))
        band("eco.negative_growth", vals["growth"], 0.0, 0.005, up=False)     # enter below 0, exit above +0.5%
        band("eco.inflation_high", pi, 0.10, 0.08)
        band("eco.inflation_critical", pi, 0.40, 0.30)
        band("eco.deficit_high", vals["deficit"], 0.06, 0.05)
        band("eco.debt_critical", vals["spread"], 0.05, 0.04)
        band("eco.shortages", vals["overhang"], 0.10, 0.07)
        band("eco.reserves_bloated", vals["reserves"], 6.0, 4.0)
        # hyperinflation: exit needs 12 months below 50% (monthly)
        if not self.on["eco.hyperinflation"] and pi_m >= 0.5:
            self.on["eco.hyperinflation"], self.quiet["eco.hyperinflation"] = True, 0
            ev.append(("eco.hyperinflation", "enter", pi_m))
        elif self.on["eco.hyperinflation"]:
            self.quiet["eco.hyperinflation"] = 0 if pi_m >= 0.5 else self.quiet["eco.hyperinflation"] + 1
            if self.quiet["eco.hyperinflation"] >= 12:
                self.on["eco.hyperinflation"] = False
                ev.append(("eco.hyperinflation", "exit", pi_m))
        # fiscal crisis: arrears or a bailout; exit after 6 quiet months
        hit = bool(flags["arrears"]) or bool(f and f["bailout"] > 1e-12)
        if hit:
            self.quiet["eco.fiscal_crisis"] = 0
            if not self.on["eco.fiscal_crisis"]:
                self.on["eco.fiscal_crisis"] = True
                ev.append(("eco.fiscal_crisis", "enter", 1.0))
        elif self.on["eco.fiscal_crisis"]:
            self.quiet["eco.fiscal_crisis"] += 1
            if self.quiet["eco.fiscal_crisis"] >= 6:
                self.on["eco.fiscal_crisis"] = False
                ev.append(("eco.fiscal_crisis", "exit", 0.0))
        band("forces.deterrence", vals["det"], P["warn_deterrence"], P["warn_deterrence"] / P["warn_rearm"], up=False)
        for kind, fired in g.notes.items():
            if kind in KINDS and bool(fired[0]):
                ev.append((kind, "event", self.gov_value(kind, g)))
        return ev, vals

    @staticmethod
    def gov_value(kind, g):
        return dict(**{"gov.unrest": float(g.R[0]), "gov.legitimacy": float(g.L[0]), "gov.coup_risk": float(1 - np.prod((1 - g.p_coup[0]) ** 12)),
                       "gov.revolution_risk": float(1 - (1 - g.p_rev[0]) ** 12), "gov.coalition_fragile": float(g.Q_C[0]),
                       "gov.opposition_mobilized": float(g.M[0])}).get(kind, 1.0)
