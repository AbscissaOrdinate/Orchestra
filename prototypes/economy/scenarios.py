"""M2(a) scenarios (prototype README §3). P2 runs S00 and S05–S07; P3 adds S02, S10, S17 and the coupled baselines.

A scenario is an archetype, parameter overrides and a `ctrl(t, st)` function returning that month's inputs
(stubbed WS-04/05/11 values and scripted policy). `run` returns monthly histories with a leading time axis.
"""
import numpy as np
import model

START_YEAR = 1955
RECORD = ("Y", "pi", "pi_true", "overhang", "shadow", "gap", "u", "i", "yld", "d", "C", "Cm", "regime", "arrears", "mf_share", "D_f", "treasury")


def scenario(name):
    """(archetype, overrides, ctrl) for a scenario id."""
    yr = lambda t: START_YEAR + t // 12
    if name.startswith("S00"):
        arch = name.split("_")[-1]
        return arch, {}, lambda t, st: dict(shocks=False, regimes=False)
    if name == "S01_baseline_A":
        return "A", {}, lambda t, st: dict()
    if name == "S02_baseline_B":
        return "B", {}, lambda t, st: dict()
    if name.startswith("P3_coupled"):                                # P3 panel-coupled baselines (distribution rows)
        return name.split("_")[-1], dict(couple_panel=True), lambda t, st: dict()
    if name == "S10_price_release":                                   # ECO-034: pc 0.8 for 1970–89, lifted Jan 1990
        return "B", dict(price_controls=0.0), lambda t, st: dict(price_controls=0.8 if 1970 <= yr(t) < 1990 else 0.0)
    if name == "S05_profligate":
        return "A", dict(cbi=0.5), lambda t, st: dict(cbi=0.5, pb_target=-0.08, **from_start(t, st, -0.08))
    if name == "S06_printing_press":
        def ctrl(t, st):
            stop = stop_month(st, t)
            printing = t < stop
            just_stopped = t == stop
            return dict(cbi=np.where(printing, 0.0, 0.9), financing_share=np.where(printing, 1.0, 0.0),
                        pb_target=np.where(printing, -0.10, 0.01) if t % 12 == 0 else None,
                        emergency_pb=np.where(just_stopped, 0.01, np.nan) if t > 0 else np.full(st["R"], -0.10))
        return "C", dict(cbi=0.0), ctrl
    if name == "S07_consolidation":
        return "A", dict(d0=1.20), lambda t, st: dict(pb_target=0.04, **from_start(t, st, 0.04))
    raise KeyError(name)


def from_start(t, st, pb):
    """Apply a scenario's primary-balance target from month 0 (the init budget is the archetype's)."""
    return dict(emergency_pb=np.full(st["R"], pb)) if t == 0 else {}


def stop_month(st, t):
    """S06: financing stops 12 months after each run first enters hyperinflation (monthly π ≥ 50%), else at year 15."""
    on = (1 + st["pi"]) ** (1 / 12) - 1 >= 0.5
    if "hyper_start" not in st:
        st["hyper_start"] = np.full(st["R"], -1)
    st["hyper_start"] = np.where((st["hyper_start"] < 0) & on, t, st["hyper_start"])
    return np.where(st["hyper_start"] >= 0, st["hyper_start"] + 12, 15 * 12)


def run(name, runs=200, seed=0, years=105, record=RECORD, keep_flows=False, overrides=None):
    arch, over, ctrl = scenario(name)
    st = model.init(arch, runs=runs, seed=seed, overrides={**over, **(overrides or {})})
    dist = []
    hist = {k: np.empty((years * 12, runs)) for k in record}
    hist["spread"] = np.empty((years * 12, runs))
    hist["deficit"] = np.empty((years * 12, runs))
    flows_log = []
    for t in range(years * 12):
        c = {k: v for k, v in ctrl(t, st).items() if v is not None}
        out = model.step(st, c)
        for k in record:
            hist[k][t] = st[k]
        hist["spread"][t] = out["spread"]
        hist["deficit"][t] = out["deficit_share"]
        if keep_flows:
            flows_log.append(out)
        if "dist" in st and t % 12 == 11:
            dist.append({k: v.copy() for k, v in st["dist"]["out"].items()})
    if dist:
        hist["dist"] = {k: np.array([d[k] for d in dist]) for k in dist[0]}
    hist["clamp_hits"] = st["clamp_hits"]
    hist["hyper_start"] = st.get("hyper_start")
    if keep_flows:
        hist["flows"] = flows_log
    return hist


def s17_projection(rel_sd, runs=200, seed=17, months=12, arch="A"):
    """ECO-102 / S17: |12-month GDP projection error| per run with beliefs centred on truth at σ = rel_sd.
    Truth is sampled per run; shocks are off in both paths, so the error is the belief error alone."""
    import beliefs
    st = model.init(arch, runs=runs, seed=seed, overrides=dict(sample_truth=True, beliefs=True, belief_rel_sd=rel_sd))
    proj = beliefs.project(beliefs.polity_view(st), horizon=months, cases=False)["mid"]["Y"][-1]
    for _ in range(months):
        model.step(st, dict(shocks=False, regimes=False))
    return np.abs(proj / st["Y"] - 1)


def annual_mean(x):
    return x[: x.shape[0] // 12 * 12].reshape(-1, 12, *x.shape[1:]).mean(axis=1)
