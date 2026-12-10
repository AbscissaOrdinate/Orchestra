"""PT-0 harness tests (POAM #299): replay determinism, a long default run stays finite, every command parses.
Run from this directory: python -m pytest -q   (the S-A run to 2000 takes about 6 s)."""
import math

import numpy as np
import play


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
    return ["levers", "set defense 5%", "split 3 4 3", "rnd list", f"rnd start {first_tech()}", "next 4 all", "why debt", "why support",
            "auto transfers", "set civil_rnd 1%", "note Q2: scripted", "next 16 all"]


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


def pt0_s_a_headless_to_2000_with_defaults_stays_finite():
    s = play.run_headless("S-A", 2000)
    assert not s.collapsed and s.year >= 2000
    turns = [r for r in s.log.records if r["k"] == "turn"]
    assert len(turns) == 4 * (2000 - 1955)
    for r in turns:
        assert all(math.isfinite(v) for v in r["state"].values() if isinstance(v, float)), r["turn"]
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
    assert abs(a.forces.odds(1955) - 0.5) < 1e-9                    # k = 2 and I = I_T: even odds


def pt0_forces_stub_matches_the_ws11_fixtures():
    f = Session_().forces
    f.V, f.r, f.q = 1.0, 1.0, 1.0
    f.pts = np.array([[1955.0, 1.0]])
    f.I0 = 0.5
    assert abs(f.odds(1955) - 1 / (1 + 0.25)) < 1e-12              # I_T / I = 0.5, k = 2: 0.8 [V] WS-11 §4.13.2 (A is twice B)
    assert abs(f.odds(1955) - 0.8) < 1e-12


COMMANDS = {
    "help": [""], "status": [""], "levers": ["", "all"], "set": ["defense 5%", "top_rate 0.2", "civil_rnd 0.01"],
    "split": ["1 1 1"], "auto": ["transfers", "split"], "rnd": ["list", "start {tech}", "cancel {tech}"],
    "next": ["", "2", "1 all"], "note": ["Q1: hello"],
    "why": ["debt", "deficit", "spread", "support", "legitimacy", "deterrence", "gdp", "unrest", "{tech}"],
    "end": [""],
}
BAD = ["set", "set nosuch 1", "set defense x", "split 1 2", "split -1 1 1", "rnd start nosuch", "rnd frob x", "why", "auto nosuch", "note", "frobnicate"]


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
        assert out.startswith(("error", "unknown")), (line, out)


def pt0_why_misses_are_logged_and_hits_are_not_misses():
    s = Session_()
    s.advance_turn()
    assert "no breakdown" in s.execute("why gdp")
    assert "pp" in s.execute("why debt")
    whys = [r for r in s.log.records if r["k"] == "why"]
    assert [(r["var"], r["hit"]) for r in whys] == [("gdp", False), ("debt", True)] and whys[0]["why_miss"]


def pt0_next_stops_on_an_interrupt_and_all_runs_through():
    s = Session_()
    s.execute("next 40")
    stopped = [r for r in s.log.records if r["k"] == "advance"][-1]
    assert stopped["stop"] == "interrupt" and stopped["turns"] < 40
    s2 = Session_()
    s2.execute("next 12 all")
    assert s2.turn == 12 and [r for r in s2.log.records if r["k"] == "advance"][-1]["stop"] == "cap"


def pt0_rnd_projects_finish_and_move_the_couplings():
    s = Session_()
    mil = next(r["name"] for r in s.rnd.rows(1955, 1.0) if r["mil"])
    civ = next(r["name"] for r in s.rnd.rows(1955, 1.0) if not r["mil"])
    for t in (mil, civ):
        assert s.execute(f"rnd start {t}").startswith("started")
    s.execute("next 40 all")
    done = {r["tech"] for r in s.log.records if r["k"] == "rnd_event" and r["ev"] == "proven"}
    assert mil in done and s.forces.q > 1.0
    if civ in done:
        assert s.extra_g >= play.PARAMS["civil_g_gain"]


def pt0_fiscal_levers_reach_the_economy_when_wired():
    def debt_after(order, wire=True):
        play.PARAMS["wire_fiscal"] = wire
        try:
            s = Session_()
            s.execute(order)
            for _ in range(12):
                s.advance_turn()
            return s.snap["debt"]
        finally:
            play.PARAMS["wire_fiscal"] = True
    base = debt_after("note x")
    assert debt_after("set defense 0.10") > base + 0.05          # +6 pp of GDP for three years
    assert debt_after("set top_rate 0.30") < base                # a higher top rate raises revenue
    assert abs(debt_after("set defense 0.10", wire=False) - debt_after("note x", wire=False)) < 0.01   # unwired: the line is dead (the gap)
