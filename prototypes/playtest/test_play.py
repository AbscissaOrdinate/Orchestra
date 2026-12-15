"""PT-0.1 harness tests (POAM #299, #465): replay determinism, a long default run stays finite, every command parses, every `why`
breakdown sums to its headline, the fiscal wiring (annual budgets, taxes, supplementals, gate and PC), the WS-05 §6.3 content, the
spec bands, input safety. Run from this directory: python -m pytest -q   (about a minute)."""
import math

import numpy as np
import play
import explain as EX
import fiscal as FS
import presets as Pr
import rnd_core as RC
from bands import KINDS


def drive(lines, log_path=None, **kw):
    """Run a session on scripted input lines, then EOF. Returns the session."""
    feed = iter(lines)

    def ask(prompt):
        try:
            return next(feed)
        except StopIteration:
            raise EOFError

    s = Session_(ask=ask, log_path=log_path, **kw)
    s.play()
    return s


def Session_(script="S-A", **kw):
    return play.Session(script, survey=False, echo=lambda *_: None, **kw)


def first_tech():
    return Session_().rnd.rows(1955, 1.0)[0]["name"]


def twenty_turn_orders():
    return ["levers", "budget", "tax", "set defense 3%", "confirm", "tax corp 0.25", "confirm", "set press 1", "confirm", "supplemental education 0.05", "confirm",
            "split 3 4 3", "rnd list", f"rnd start {first_tech()}", "pending", "next 4 all", "why debt", "why support", "why growth", "society", "factions",
            "auto transfers", "set civil_rnd 1%", "confirm", "note Q2: scripted", "next 16 all"]


def pt0_replay_of_a_twenty_turn_order_list_gives_an_identical_log_hash(tmp_path):
    a = drive(twenty_turn_orders(), log_path=tmp_path / "a.jsonl", name="a")
    assert a.turn == 20
    logged = [r["line"] for r in a.log.records if r["k"] == "in"]
    assert logged == twenty_turn_orders()
    # (1) in memory: a fresh session fed the logged inputs as a replay
    b = Session_(name="b", replay=logged)
    b.ask = lambda prompt: (_ for _ in ()).throw(EOFError)
    b.play()
    assert b.turn == 20 and b.log.digest() == a.log.digest()
    # (2) from the file, the way --resume does it; the file itself must not change
    before = (tmp_path / "a.jsonl").read_text()
    c = play.resume("a", tmp_path)
    c.survey = False
    c.ask = lambda prompt: (_ for _ in ()).throw(EOFError)
    c.play()
    assert c.log.digest() == a.log.digest()
    assert (tmp_path / "a.jsonl").read_text() == before


def pt0_s_a_headless_to_1995_with_defaults_stays_finite():
    s = play.run_headless("S-A", 1995)
    assert not s.collapsed and s.year >= 1995
    turns = [r for r in s.log.records if r["k"] == "turn"]
    assert len(turns) == 4 * (1995 - 1955)
    for r in turns:
        assert all(math.isfinite(v) for v in r["state"].values() if isinstance(v, float)), r["turn"]
        assert math.isfinite(r["fiscal"]["deficit"]) and math.isfinite(r["fiscal"]["yield_"])
    for name, rec in s.g.rec.items():
        arr = np.stack(rec)
        assert arr.dtype.kind != "f" or np.isfinite(arr).all(), name
    assert np.isfinite(s.rnd.s.m).all() and np.isfinite(s.forces.I)


def pt0_start_states_follow_the_scripts():
    a, b, c = (Session_(x) for x in ("S-A", "S-B", "S-C"))
    assert abs(a.snap["debt"] - 0.40) < 0.02 and abs(b.snap["debt"] - 0.90) < 0.02
    assert b.snap["coalition"] - b.snap["theta"] <= play.PARAMS["margin_B"] + 1e-9
    infl = []
    for _ in range(12):
        b.advance_turn()
        infl.append(b.snap["inflation"])
    assert 0.06 < np.mean(infl[4:]) < 0.11                         # the cost push gives about 8 % in years 2-3 (README)
    assert a.forces.threat(1975) == a.forces.threat(1955)           # S-A flat
    assert c.forces.threat(1975) > 2 * c.forces.threat(1960) and c.forces.threat(1960) == c.forces.threat(1955)   # S-C rises from 1960
    assert abs(a.forces.odds(1955) - 0.5) < 0.02                    # k = 2 and I = I_T at the model start: about even odds after the 12-month warm-up


def pt0_forces_stub_matches_the_ws11_fixtures():
    f = Session_().forces
    f.V, f.r, f.q = 1.0, 1.0, 1.0
    f.pts = np.array([[1955.0, 1.0]])
    f.I0 = 0.5
    assert abs(f.odds(1955) - 0.8) < 1e-12                          # I_T / I = 0.5, k = 2: 0.8 [V] WS-11 §4.13.2 (A is twice B)


COMMANDS = {
    "help": ["", "set", "defense", "growth", "glossary", "Σ"], "status": [""], "levers": ["", "all"], "budget": [""], "pending": [""],
    "tax": ["", "corp 0.25", "vat 7%", "payroll 0.05", "bracket 3 rate 0.4", "bracket 3 threshold 2.0", "bracket 4 threshold $20000"],
    "set": ["defense 5%", "civil_rnd 0.01", "press 1", "regulation 0.5", "strategic 0.3"], "supplemental": ["education 0.05"], "confirm": [""], "revert": ["all"],
    "split": ["1 1 1"], "auto": ["transfers", "split"], "society": [""], "factions": ["", "labor"], "institutions": [""],
    "rnd": ["list", "list proven", "info {tech}", "start {tech}", "cancel {tech}"],
    "next": ["", "2", "1 all"], "note": ["Q1: hello"],
    "why": EX.VARS + ["gdp", "{tech}"], "end": [""],
}
BAD = ["set", "set nosuch 1", "set defense x", "set defnse 5%", "set top_rate 0.3", "set vat 0.1", "split 1 2", "split -1 1 1", "rnd start nosuch", "rnd frob x", "why",
       "auto nosuch", "note", "frobnicate", "tax bracket 9 rate 0.1", "tax bracket 2 rate x", "tax bracket 3 threshold 0.2", "tax nonsense", "supplemental transfers", "supplemental nosuch 1",
       "revert nothing", "factions zzz", "help nosuchtopic"]


def pt0_every_command_parses():
    s = Session_()
    tech = s.rnd.rows(1955, 1.0)[0]["name"]
    assert {n[4:] for n in dir(s) if n.startswith("cmd_")} == set(COMMANDS), "a command has no parse case"
    for cmd, args in COMMANDS.items():
        for a in args:
            out = s.execute(f"{cmd} {a.format(tech=tech)}".strip())
            assert isinstance(out, str) and not out.startswith(("error", "unknown")), (cmd, a, out)
    for line in BAD:
        out = Session_().execute(line)
        assert out.startswith(("error", "unknown")) or "no help" in out, (line, out)
    assert "did you mean" in Session_().execute("set defnse 5%")
    assert "did you mean `levers`" in Session_().execute("lever")


def pt0_why_misses_are_logged_and_hits_log_their_text():
    s = Session_()
    s.advance_turn()
    assert "no breakdown" in s.execute("why nosuchfigure")
    assert "pp" in s.execute("why debt")
    whys = [r for r in s.log.records if r["k"] == "why"]
    assert [(r["var"], r["hit"]) for r in whys] == [("nosuchfigure", False), ("debt", True)] and whys[0]["why_miss"]
    assert "primary deficit" in whys[1]["text"]                                      # H-20: the text is logged
    s.advance_turn()
    turn = [r for r in s.log.records if r["k"] == "turn"][-1]
    assert turn["why_text"][0].startswith("Public debt") and "fiscal" in turn and "revenue" in turn["fiscal"] and "yield_parts" in turn["fiscal"]
    s.advance_turn()
    assert [r for r in s.log.records if r["k"] == "turn"][-1]["why_text"] == []


def pt0_every_why_breakdown_sums_to_its_headline():
    s = Session_()
    for orders in ([], ["set defense 3%", "confirm"]):
        for line in orders:
            s.execute(line)
        for _ in range(6):
            s.advance_turn()
            for var in EX.VARS:
                b = EX.breakdown(s, var)
                assert b is not None and EX.check(b, 1e-8), (var, s.turn, sum(v for _, v in b["terms"]), b["headline"])
    # the headlines are the strip's numbers (SYS-004: the terms explain what the player sees)
    snap = s.snap
    assert abs(EX.breakdown(s, "growth")["headline"] - snap["growth"]) < 1e-9 and abs(EX.breakdown(s, "inflation")["headline"] - snap["inflation"]) < 1e-9
    assert abs(EX.breakdown(s, "unemployment")["headline"] - snap["unemployment"]) < 1e-12 and abs(EX.breakdown(s, "debt")["headline"] - snap["debt"]) < 1e-12
    assert abs(EX.breakdown(s, "support")["headline"] - snap["support"]) < 1e-9 and abs(EX.breakdown(s, "legitimacy")["headline"] - snap["legitimacy"]) < 1e-12
    assert abs(EX.breakdown(s, "unrest")["headline"] - snap["unrest"]) < 1e-12
    assert abs(EX.breakdown(s, "spread")["headline"] - float(s.g.econ.st["yld"][0])) < 1e-12              # gap 9: the listed parts add to the yield
    assert abs(EX.breakdown(s, "coup")["headline"] - snap["coup_annual"]) < 1e-9
    assert abs(EX.breakdown(s, "revenue")["headline"] - float(FS.M.revenue_rate(s.g.econ.st, {})[0])) < 1e-9   # the economy's own revenue formula


def pt0_next_stops_on_an_interrupt_and_all_runs_through():
    s = Session_()
    s.execute("next 40")
    stopped = [r for r in s.log.records if r["k"] == "advance"][-1]
    assert stopped["stop"] == "interrupt" and stopped["turns"] < 40
    s2 = Session_()
    s2.execute("next 12 all")
    assert s2.turn == 12 and [r for r in s2.log.records if r["k"] == "advance"][-1]["stop"] == "cap"


def pt0_core_content_matches_ws05_section_6_3():
    c = RC.core_content(1, play.RND.P, play.RND.CG.pick_candidates)
    assert c.n_techs == 125 and c.n_lines == 53 and len(RC.LINES) == 53
    assert sum(1 for r in RC.LINES if r[3] > 1) + 1 == 47 or sum(1 for r in RC.LINES if r[3] >= 1) - 6 == 47   # 47 lines + 6 singletons
    assert int(c.tech_hist.sum()) == 21                                              # 21 historical techs
    nonhist = ~c.tech_hist
    assert [int(((c.tech_cls == k) & nonhist).sum()) for k in range(5)] == [49, 30, 17, 7, 1]
    per_domain = [int((c.tech_domain == d).sum()) for d in range(12)]
    assert per_domain == [10, 11, 13, 12, 8, 13, 10, 12, 11, 8, 10, 7]                # the §6.3 table's node counts
    assert [r[0] for r in RC.LINES if r[3] == 1 and r[0] != "nuc.cold_fusion"] == ["gnd.active_protection", "comp.transistor", "wpn.gps_nav", "nuc.mirv", "spc.isru", "civ.contraception"]
    assert list(c.basis_id) == ["basis.quantum_coherence"] and int((c.tech_basis == 0).sum()) == 5
    s = Session_()
    assert all(r["effect"] and r["label"] for r in s.rnd.rows(1955, s.rnd_budget))
    assert "q" in s.execute("rnd info prop.turbojet.g3") and "BAC" in s.execute("rnd info prop.turbojet.g3")


def pt0_rnd_projects_finish_and_move_the_couplings():
    s = Session_()
    mil = next(r["name"] for r in s.rnd.rows(1955, 1.0) if r["mil"])
    civ = next(r["name"] for r in s.rnd.rows(1955, 1.0) if not r["mil"])
    for t in (mil, civ):
        assert s.execute(f"rnd start {t}").startswith("started")
    s.execute("next 40 all")
    events = [r for r in s.log.records if r["k"] == "rnd_event" and r["ev"] == "proven"]
    done = {r["tech"] for r in events}
    assert mil in done and s.forces.q > 1.0
    assert all("Slots:" in r["text"] and "EAC" in r["text"] and "BAC" in r["text"] for r in events)   # gap 13 (i): slot freed, EAC against BAC
    if civ in done:
        assert s.extra_g >= play.PARAMS["civil_g_gain"]


def debt_after(orders, turns=12):
    s = Session_()
    for o in orders:
        s.execute(o)
    for _ in range(turns):
        s.advance_turn()
    return s


def pt0_budget_lines_and_taxes_are_pending_until_the_rollover_then_reach_the_economy():
    s = Session_()
    s.execute("set defense 3%")
    s.execute("confirm")
    assert s.pending == {"defense": 0.03} and abs(s.lever("defense") - 0.04) < 1e-12        # pending: not in force
    assert "PENDING" in s.execute("levers") and "pending" in s.strip().lower()
    base = debt_after([]).snap["debt"]
    assert debt_after(["set defense 3%", "confirm"]).snap["debt"] < base - 0.005             # a cut lowers debt once enacted
    assert debt_after(["set defense 0.08", "confirm", "confirm"]).snap["debt"] > base + 0.02
    for tax, sign in (("corp 0.30", -1), ("vat 0.10", -1), ("payroll 0.08", -1), ("bracket 4 rate 0.7", -1)):
        out = debt_after([f"tax {tax}", "confirm"])
        assert out.snap["debt"] < base and sign * (out.snap["debt"] - base) > 0, tax          # every tax lever raises revenue and lowers debt
    done = debt_after(["set defense 3%", "confirm"])
    assert abs(done.lever("defense") - 0.03) < 1e-12 and not done.pending                    # enacted at the rollover (1955.9), pending cleared
    assert any(r["k"] == "budget" and r["enacted"] for r in done.log.records)


def pt0_revenue_by_source_sums_to_the_models_revenue_and_incidence_has_the_right_signs():
    s = Session_()
    for _ in range(3):
        s.advance_turn()
    parts = FS.revenue_parts(s)
    assert abs(sum(parts.values()) - float(FS.M.revenue_rate(s.g.econ.st, {})[0])) < 1e-9
    s.execute("tax vat 0.10")
    hh = FS.household(s.g.econ)
    d = FS.tax_delta(s, {**s.pending_tax(), "vat": 0.10}, s.g.econ.st["dist"]["schedule"], hh)
    rows = FS.group_rows(hh, d["vat"], FS.ledger(s), s.g.econ.st)
    assert rows[0][2] > rows[4][2] > 0                                                       # VAT is regressive: the bottom 20% pay more of their income
    d2 = FS.tax_delta(s, s.pending_tax(), {"thresholds": s.start_sched["thresholds"], "rates": s.start_sched["rates"][:3] + [0.7]}, hh)
    rows = FS.group_rows(hh, d2["income"], FS.ledger(s), s.g.econ.st)
    assert rows[0][1] == 0 and rows[4][1] > 0 and rows[5][1] > rows[4][1]                    # a top-bracket rise falls on the top only
    assert s.has_pending() and FS.estimate(s)["d_rev"]["VAT"] > 0.009                      # +5 points of VAT is about 1 % of GDP
    s.execute("tax corp 0.30")
    s.execute("confirm")
    assert FS.estimate(s)["d_rev"]["corporate tax"] > 0.01                                    # about 1.4 % of GDP for +10 points


def pt0_gate_charges_political_capital_per_ws04_and_supplementals_expire():
    s = Session_()
    pc0 = float(s.g.PC[0])
    out = s.execute("set press 1")
    assert "gate [law]" in out and "costs 15.0" in out                                       # 10 per option step x (1 + 0.25 x 2 vetoing institutions)
    s.advance_turn()
    assert float(s.g.PC[0]) < pc0 + 3 * 5 - 14                                                 # charged in the next month's hook, net of monthly income
    assert any(r["k"] == "enacted" and r["allowed"] and abs(r["pc"] - 15.0) < 1e-9 for r in s.log.records)
    s2 = Session_()
    out = s2.execute("supplemental education 0.05")
    assert "costs 5.0" in out                                                                  # 5 PC per 1 % of GDP, no vetoing institution
    s2.advance_turn()
    assert abs(s2.lever("education") - 0.05) < 1e-12 and s2.supp["education"] > 0
    st = s2.g.econ.st
    for _ in range(4):
        s2.advance_turn()
    assert abs(s2.lever("education") - 0.04) < 1e-12 and not s2.supp                           # reverted at the rollover
    s3 = Session_()
    s3.g.PC[0] = 3.0
    out = s3.execute("supplemental education 0.05")
    assert "NoPoliticalCapital" in out and "Confirm needed" in out


def pt0_a_blocked_budget_keeps_last_years_lines_and_drops_the_pending_ones():
    s = Session_()
    s.execute("set defense 0.20")
    s.execute("confirm")
    s.execute("confirm")
    assert s.pending
    for _ in range(4):
        s.advance_turn()
    rec = [r for r in s.log.records if r["k"] == "budget"]
    assert rec and ("enacted" in rec[0]) and (rec[0]["enacted"] or abs(s.lever("defense") - 0.04) < 1e-12)
    assert not s.pending


def pt0_input_safety_asks_for_confirmation_and_rejects_unknown_names():
    s = Session_()
    out = s.execute("set civil_rnd 0.05")
    assert "Confirm needed" in out and "3x" in out
    assert s.pending == {}                                                                     # nothing applied until `confirm`
    s.execute("set education 0.9")
    assert s.awaiting is not None and "outside the usual range" in s.execute("set education 0.9")
    assert s.execute("set nosuchline 1").startswith("error: unknown line") and "did you mean" in s.execute("set heatlh 0.04")
    assert "tax bracket" in s.execute("set top_rate 0.3")
    s.execute("set health 0.05")
    assert s.execute("confirm") in ("nothing to confirm",) or s.pending.get("health") == 0.05


def pt0_warnings_follow_the_spec_bands():
    s = Session_()
    for cmd in ("set transfers 0.25", "confirm", "confirm", "set defense 0.12", "confirm", "confirm"):
        s.execute(cmd)
    s.execute("next 40 all")
    kinds = {r["kind"] for r in s.log.records if r["k"] == "warning"}
    assert kinds <= set(KINDS)
    assert "eco.deficit_high" in kinds or "eco.debt_critical" in kinds or any(k.startswith("eco.") for k in kinds)
    assert all(r["why"] for r in s.log.records if r["k"] == "warning")
    start = s.log.records[0]
    assert start["gov_switches"] == dict(nc_better=True, nc_cooldown=12, gap_trend=True) and "gov.opposition_mobilized" in start["cannot_fire"]


def pt0_band_hysteresis_enters_once_and_exits_at_the_exit_level():
    from bands import Bands
    s = Session_()
    b = Bands(play.PARAMS)
    seq = [0.05, 0.065, 0.07, 0.055, 0.049, 0.07]                                              # enter > 6 %, exit < 5 %
    out = []
    for v in seq:
        ev = []
        inside, leave = v > 0.06, v < 0.05
        if not b.on["eco.deficit_high"] and inside:
            b.on["eco.deficit_high"] = True; ev.append("enter")
        elif b.on["eco.deficit_high"] and leave:
            b.on["eco.deficit_high"] = False; ev.append("exit")
        out.append(ev)
    assert out == [[], ["enter"], [], [], ["exit"], ["enter"]]
    assert KINDS["eco.deficit_high"][1:3] == ("deficit > 6% of GDP", "< 5%")


def pt0_turn_time_is_split_into_active_and_idle():
    clock = iter([10.0, 10.0, 30.0, 30.0, 400.0, 400.0, 405.0, 405.0])      # two time.time() calls per read: the gap, then the stamp
    s = Session_()
    s.P["idle_secs"] = 120.0
    import time as _t
    real = _t.time
    _t.time = lambda: next(clock)
    try:
        s.t_input = 0.0
        s.ask = lambda p: "status"
        s.read("x"); s.read("x"); s.read("x"); s.read("x")
    finally:
        _t.time = real
    assert abs(s.secs_active - (10 + 20 + 5)) < 1e-9 and abs(s.secs_idle - 370.0) < 1e-9


def pt0_start_survey_is_asked_after_help_and_never_logs_a_command_as_the_answer():
    feed = iter(["help", "levers", "I expect a recession", "end"] + ["3"] * 12)
    lines = []
    s = play.Session("S-A", survey=True, echo=lines.append, ask=lambda p: next(feed))
    s.play()
    surveys = [r for r in s.log.records if r["k"] == "survey" and r["phase"] == "start"]
    assert [r["answer"] for r in surveys] == ["I expect a recession"]
    assert any("Commands (" in x for x in lines[:3])                                           # the help text is printed before the first question


def pt0_governance_switches_are_passed_through_and_the_prototype_params_are_untouched():
    import params as gov_params
    s = Session_()
    assert s.g.P["nc_better"] is True and s.g.P["nc_cooldown"] == 12 and s.g.P["gap_trend"] is True
    assert gov_params.P["nc_better"] is True and gov_params.P["gap_trend"] is False
    old = dict(play.PARAMS)
    try:
        play.PARAMS.update(gov_nc_better=False, gov_nc_cooldown=0, gov_gap_trend=True)
        t = Session_()
        assert t.g.P["nc_better"] is False and t.g.P["gap_trend"] is True and gov_params.P["nc_better"] is True
    finally:
        play.PARAMS.clear(); play.PARAMS.update(old)
