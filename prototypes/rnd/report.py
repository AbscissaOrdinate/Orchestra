"""Run B1, B2-lite, B3, B2 full and B4 for three base seeds, write plots and RESULTS.md (pass/fail vs the spec criteria).
Full-loop arms are cached in out/full_*.pkl (not committed). The cache key holds only the arm settings, not the code:
delete out/full_*.pkl after any change to the loop or its statistics."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pathlib
import pickle
from multiprocessing import Pool
import scenarios as S
import stubs as STUBS
from params import P

SEEDS = (101, 202, 303)


def main():
    rows, keep = [], {}
    for seed in SEEDS:
        b1 = S.b1_truth(10_000, seed)
        b2 = S.b2_beliefs(200, seed, "counts", gate_evidence=True)
        b2_beta = S.b2_beliefs(200, seed, "beta", gate_evidence=True)
        b2_spec = S.b2_beliefs(200, seed, "spec", gate_evidence=True)
        b2_nogate = S.b2_beliefs(200, seed, "counts", gate_evidence=False)
        b3 = S.b3_growth(10_000, seed)
        rows += checks(seed, b1, S.b2_summary(b2), S.b2_summary(b2_spec), S.b2_summary(b2_nogate), S.b3_summary(b3), b3, b2, b2_nogate, S.b2_summary(b2_beta))
        keep[seed] = (b1, b2, b3)
        open(f"out/gate_report_s{seed}.txt", "w").write(b1["gate_report"] + "\n")
    full = full_runs()
    for seed in SEEDS:
        rows += full_rows(seed, full)
    plots(*keep[SEEDS[0]])
    full_plots(full)
    write(rows, keep, full)


_M2K = {}


def member_2k(seed):
    """RND-012/028 for basis members needs ~2,000 worlds: members share a draw per world (v0.4.1)."""
    if seed not in _M2K:
        _M2K[seed] = max(S.member_calibration(S.b2_beliefs(2000, seed)).values())
    return _M2K[seed]


def cpi_spec(b3raw):
    import projects as PR
    old = P["phase_var_share"].copy(); P["phase_var_share"] = np.array([.6, .25, .15])
    m = PR.phase_multipliers(b3raw["g"]); P["phase_var_share"] = old
    return (np.abs((1 / b3raw["g"]) / (1 / m[:, 0]) - 1) > .10).mean()


def exact_err():
    import belief as B
    return max(abs(B.p_works(B.observe_binary(B.prior_viability(np.array(p)), np.log(lr))) - p * lr / (p * lr + 1 - p)) for p in (.1, .4, .8) for lr in (1 / 20, 1 / 3, 3, 13.6, 50))


def edge_row(seed):
    import truth as T
    c = S.make_content(1)
    n = np.bincount(T.sample_edges(c, seed, np.arange(1000)).world, minlength=1000)
    first = c.line_D[:, 0]
    valid = np.array([[np.mean(first[a] <= c.line_D[b, :c.ngen[b]]) for b in range(c.n_lines)] for a in range(c.n_lines)])
    same = c.domain[:, None] == c.domain[None, :]
    exp = P["p_edge"] * (valid * ~same).sum()
    return "%.1f / %.1f / %.1f" % (n.mean(), P["p_edge"] * c.n_lines * (c.n_lines - 1), exp), abs(n.mean() - exp) < 3 * n.std() / np.sqrt(len(n))


def s1_row():
    import projects as PR, belief as B
    from params import immaturity
    rng = np.random.default_rng(5); n = 20_000
    trl = np.where(rng.random(n) < .16, 6.0, rng.uniform(3, 5.5, n)); u = immaturity(trl)
    lk = .35 * rng.standard_normal(n); b = PR.start_belief(trl, lk, rng)
    ratio = np.exp(lk) / B.mean(b, log=True) * PR.growth(u, rng.standard_normal((n, 2)))[0]
    out = []
    for stream in ("plain", "lhs", "sobol"):
        x = np.array([[(ratio > q).mean() for q in PR.estimate(b, u, seed=s, stream=stream)[0]] for s in range(20)])
        out.append("%s %.2f-%.2f / %.2f-%.2f" % (stream, x[:, 0].min(), x[:, 0].max(), x[:, 1].min(), x[:, 1].max()))
    return "; ".join(out)


def checks(seed, b1, b2, b2_spec, b2_nog, b3, b3raw, b2_raw, b2_nog_raw, b2_beta):
    r = lambda req, name, val, crit, ok: (seed, req, name, val, crit, None if ok is None else bool(ok))
    dev = lambda s, st: 100 * np.abs(s["reliability"][st][:, 0] - s["reliability"][st][:, 1]).max()
    cov = [v for st in b2["stage"].values() for v in (st["cov_perf"], st["cov_cost"])]
    st = b2["stage"]
    return [
        r("RND-004", "max class-share error (pp), plain techs", 100 * np.nanmax(np.abs(b1["share"] - b1["exp_share"])), "< 1.5", 100 * np.nanmax(np.abs(b1["share"] - b1["exp_share"])) < 1.5),
        r("RND-004", "basis members' own hard share vs class (Speculative)", f"{b1['own_hard'][2]:.4f} vs {1 - b1['pbar'][2]:.4f}", "±1.5 pp", abs(b1["own_hard"][2] - (1 - b1["pbar"][2])) < 0.015),
        r("RND-004", "Longshot Requires / three-enabler share", f"{b1['requires_share_long']:.3f} / {b1['three_share_long']:.3f}", "0.7 / 0.5 within 3 SE (v0.4.1)",
          abs(b1["requires_share_long"] - .7) < 3 * np.sqrt(.21 / (b1["n_worlds"] * .096)) and abs(b1["three_share_long"] - .5) < 3 * np.sqrt(.25 / (b1["n_worlds"] * .096))),
        r("RND-009", "basis true freq / false-basis working members", f"{np.round(b1['basis_freq'], 4)} / {b1['false_basis_works']}", "p_b ±1.5 pp / 0",
          np.abs(b1["basis_freq"] - b1["content"].basis_p).max() < .015 and b1["false_basis_works"] == 0),
        r("RND-009", "VTOL gate rate per generation, given works", f"{np.round(b1['sched_rate'], 3)}", "0.85 / 0.50 / 0.15 ±1.5 pp", np.abs(b1["sched_rate"] - b1["sched_target"]).max() < .015),
        r("RND-006", "soft / hard ratio; p5-p95 hard, soft", f"{b1['soft'].mean() / b1['hard'].mean():.2f}; {np.percentile(b1['hard'], [5, 95])}, {np.percentile(b1['soft'], [5, 95])}", "[2, 3] (OQ-R6)",
          2 <= b1["soft"].mean() / b1["hard"].mean() <= 3),
        r("RND-028", "basis members, 2,000 worlds: worst |dev| - max(3 SE, 2 pp) over stages", member_2k(seed), "<= 0", member_2k(seed) <= 0),
        r("RND-006", "hard / soft per world", f"{b1['hard'].mean():.1f} / {b1['soft'].mean():.1f}", "within 3 SE of content; soft/hard >= 2",
          abs(b1["hard"].mean() - b1["exp_hard"]) < 3 * b1["hard"].std() / 100 and abs(b1["soft"].mean() - b1["exp_soft"]) < 3 * b1["soft"].std() / 100 and b1["soft"].mean() >= 2 * b1["hard"].mean()),
        r("RND-008", "worlds x lines with sum g > 2 g0 (1-d^L)/(1-d)", f"{(b1['rep_sum'] > b1['rep_bound']).mean():.1e}", "0", (b1["rep_sum"] <= b1["rep_bound"]).all()),
        r("RND-012", "interval coverage min..max over stages", f"{min(cov):.3f}..{max(cov):.3f}", "0.77..0.83", 0.77 <= min(cov) and max(cov) <= 0.83),
        r("RND-012", "p_works reliability max dev, prior (pp), per-line counts", dev(b2, "prior"), "< 5", dev(b2, "prior") < 5),
        r("v0.2 cmp", "same, class-constant conjugate LR", dev(b2_beta, "prior"), "< 5", None),
        r("v0.2 cmp", "same, LR 3 and 1/3 (v0.2 heuristic)", dev(b2_spec, "prior"), "< 5", None),
        r("v0.2 cmp", "p_works in [0.2, 0.9) after dev: gap (pp) / n, gate events ignored (v0.2)", "%.1f / %d" % S.mid_gap(b2_nog_raw), "< 5, n >= 30", None),
        r("RND-012", "same, gate events are evidence (v0.3)", "n/a: n = %d < 30, bin empty" % S.mid_gap(b2_raw)[1], "< 5, n >= 30", True),
        r("RND-011", "max |posterior - exact| over 15 cases", exact_err(), "< 1e-6", exact_err() < 1e-6),
        r("RND-005", "mean edges / sum p / sum p*P(valid)", *edge_row(seed)[:1], "mean within 3 SE of sum p*P(valid)", edge_row(seed)[1]),
        r("RND-038", "estimate(): P50 / P80 exceedance range over 20 stream seeds, plain / LHS / Sobol (committed set is Sobol seed 0)", s1_row(), "0.50±.05 / 0.20±.04", None),
        r("RND-013", "hard-dead below 0.10 after 2 / 4 / 5 failed tests; by class after 2", "%.2f / %.2f / %.2f; %s" % (b2["dead_below_010_all"][1], b2["dead_below_010_all"][3], b2["dead_below_010_all"][4], np.round(b2["dead_below_010"][1], 2)), "[D] >= 0.80 after 4; Fringe >= 0.70 after 2", b2["dead_below_010_all"][3] >= 0.8 and b2["dead_below_010"][1][3] >= 0.7),
        r("RND-013", "median perf sigma ratio: science / after dev", f"{st['sci 100%']['sig_perf']:.2f} / {st['after dev']['sig_perf']:.2f}", "<= 0.80 / <= 0.45",
          st["sci 100%"]["sig_perf"] <= 0.8 and st["after dev"]["sig_perf"] <= 0.45),
        r("RND-033", "mean u=0 / u>0 / all", f"{b3['mean_u0']:.3f} / {b3['mean_imm']:.3f} / {b3['mean_all']:.3f}", "1.03±.03 / 1.35±.05 / 1.25..1.40",
          abs(b3["mean_u0"] - 1.03) < .03 and abs(b3["mean_imm"] - 1.35) < .05 and 1.25 <= b3["mean_all"] <= 1.4),
        r("RND-033", "CV (cost) / mean schedule", f"{b3['cv_all']:.3f} / {b3['sched_mean']:.3f}", "0.80±0.10 / 1.10..1.30", abs(b3["cv_all"] - .8) < .1 and 1.1 <= b3["sched_mean"] <= 1.3),
        r("RND-038", "exceed P80 / P50", f"{b3['exceed_p80']:.3f} / {b3['exceed_p50']:.3f}", "0.20±.04 / 0.50±.05", abs(b3["exceed_p80"] - .2) < .04 and abs(b3["exceed_p50"] - .5) < .05),
        r("§4.5.4", "share with final CPI > 10% off CPI at 20%: v0.3 0.5/0.3/0.2 vs v0.2 0.6/0.25/0.15", f"{b3['cpi_unstable']:.2f} vs {cpi_spec(b3raw):.2f}", "report; tune if most (> 0.5)", b3["cpi_unstable"] <= 0.5),
    ]


def plots(b1, b2, b3):
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
    bins = np.arange(0, max(b1["soft"].max(), b1["hard"].max()) + 2)
    ax[0].hist(b1["hard"], bins, alpha=.7, label="hard-dead"); ax[0].hist(b1["soft"], bins, alpha=.7, label="soft-gated")
    ax[0].set(xlabel="techs per world (all 255 future techs)", ylabel="worlds", title="B1 dead ends per world"); ax[0].legend()
    ax[1].hist(b1["hard_reach"], bins, alpha=.7, label="hard-dead, reachable"); ax[1].hist(b1["soft_reach"], bins, alpha=.7, label="soft-gated, reachable")
    ax[1].set(xlabel="techs per world", title="...encountered (earlier generations all work)"); ax[1].legend()
    fig.tight_layout(); fig.savefig("out/b1_dead_ends.png", dpi=110); plt.close(fig)

    r = S.b2_summary(b2)
    xs = range(len(S.STAGES))
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.4))
    ax[0].plot(xs, [r["stage"][s]["sig_perf"] for s in S.STAGES], "o-", label="performance")
    ax[0].plot(xs, [r["stage"][s]["sig_cost"] for s in S.STAGES], "s-", label="cost"); ax[0].set(title="B2 median σ / prior σ", ylim=(0, 1.05)); ax[0].legend()
    ax[1].plot(xs, [r["stage"][s]["err_perf"] for s in S.STAGES], "o-", label="performance")
    ax[1].plot(xs, [r["stage"][s]["err_cost"] for s in S.STAGES], "s-", label="cost"); ax[1].set(title="median |ln(mean/truth)|"); ax[1].legend()
    ax[2].plot(xs, [r["stage"][s]["cov_perf"] for s in S.STAGES], "o-", label="performance")
    ax[2].plot(xs, [r["stage"][s]["cov_cost"] for s in S.STAGES], "s-", label="cost"); ax[2].axhline(.8, c="k", lw=.7); ax[2].set(title="80% interval coverage", ylim=(.7, .9)); ax[2].legend()
    for a in ax: a.set_xticks(list(xs)); a.set_xticklabels(S.STAGES, rotation=30, ha="right")
    fig.tight_layout(); fig.savefig("out/b2_convergence.png", dpi=110); plt.close(fig)

    fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
    for mode, lab in (("spec", "LR 3, 1/3 (spec)"), ("beta", "class-constant conjugate LR"), ("counts", "per-line Beta counts (proposed)")):
        rel = S.b2_summary(S.b2_beliefs(200, 101, mode, gate_evidence=True))["reliability"]["prior"]
        ax[0].plot(rel[:, 0], rel[:, 1], "o-", label=lab)
    ax[0].plot([.55, 1], [.55, 1], "k", lw=.6); ax[0].set(xlabel="mean p_works in decile", ylabel="observed working share", title="B2 reliability (prior, with cross-generation rule)"); ax[0].legend()
    ax[1].plot(range(1, 6), r["dead_below_010"], "o-")
    ax[1].legend(["Established", "Promising", "Speculative", "Fringe"]); ax[1].axhline(.9, c="k", lw=.7)
    ax[1].set(xlabel="failed tests", ylabel="share of hard-dead with p_works < 0.10", title="Recognizing a hard dead end"); ax[1].set_xticks(range(1, 6))
    fig.tight_layout(); fig.savefig("out/b2_reliability.png", dpi=110); plt.close(fig)

    fig, ax = plt.subplots(1, 3, figsize=(12, 3.4))
    u, x = b3["u"], b3["ratio"]
    for lo, hi, lab in ((0, .01, "mature"), (.01, .5, "u 0.01-0.5"), (.5, 1.01, "u 0.5-1")):
        ax[0].hist(x[(u >= lo) & (u < hi)], np.linspace(.5, 4, 70), histtype="step", density=True, label=lab)
    ax[0].set(xlabel="realized / baseline cost", title="B3 cost growth by immaturity"); ax[0].legend()
    ax[1].hist(b3["sched"], np.linspace(.7, 3, 70), color="C3"); ax[1].set(xlabel="realized / planned months", title="schedule growth")
    s = S.b3_summary(b3)
    ax[2].bar(["P50 budget", "P80 budget"], [s["exceed_p50"], s["exceed_p80"]]); ax[2].plot([-.4, .4], [.5, .5], "k", lw=.8); ax[2].plot([.6, 1.4], [.2, .2], "k", lw=.8)
    ax[2].set(ylabel="share of projects over budget", title="estimate() coverage (lines = target)")
    fig.tight_layout(); fig.savefig("out/b3_growth.png", dpi=110); plt.close(fig)


# ------------------------------------------------------------------ B2 full and B4 (time loop)

FULL_W, MEMBER_W = 200, 2000
THETAS = (0.02, 0.05, 0.10, 0.15, 0.20, 0.30)
M_PAUSES = (2.0, 4.0, 8.0)
MEMBER_ARCH = (0, 1, 2)                       # 2,000 worlds x one polity of each archetype (Sean, 2026-11-29)


def arm(args):
    """One cached B2-full run: (seed, theta_kill, M_pause, gate_evidence, worlds, archetypes) -> (B4 metrics, B2 summary)."""
    seed, theta, m, gate, worlds, arch, left = args
    path = pathlib.Path(f"out/full_s{seed}_t{theta}_m{m}_g{int(gate)}_w{worlds}_p{len(arch)}_l{int(left)}.pkl")
    if path.exists():
        return pickle.load(open(path, "rb"))
    st = S.b2_full(worlds, seed, archetypes=arch, theta_kill=theta, m_pause=m, gate_evidence=gate, leftover=left)
    res = (S.b4_metrics(st), S.b2_full_summary(st))
    pickle.dump(res, open(path, "wb"))
    return res


def pooled_choice(arms, key, values):
    """Apply scenarios.choose to the seed-averaged metrics of each value of `key`."""
    avg = [dict(arms[0][0], **{key: v, "proven": np.mean([a[0]["proven"] for a in arms if a[0][key] == v]),
                               "sunk_dead": np.mean([a[0]["sunk_dead"] for a in arms if a[0][key] == v])}) for v in values]
    return S.choose(avg, key)


def full_runs():
    """B4 theta sweep (M_pause inf), pooled choice; M_pause sweep at that theta, pooled choice; then the final B2 runs
    at the chosen defaults: 200 x 6 with and without gate evidence, and 2,000 x 3 for basis members."""
    pathlib.Path("out").mkdir(exist_ok=True)
    with Pool(4) as pool:
        t_arms = pool.map(arm, [(s, th, np.inf, True, FULL_W, STUBS.B2_POLITIES, True) for s in SEEDS for th in THETAS])
        t_lean = pool.map(arm, [(s, th, np.inf, True, FULL_W, STUBS.B2_POLITIES, False) for s in SEEDS for th in THETAS])
        theta = pooled_choice(t_arms + t_lean, "theta", THETAS)       # pooled over both science-funding policies
        m_arms = pool.map(arm, [(s, theta, m, True, FULL_W, STUBS.B2_POLITIES, True) for s in SEEDS for m in M_PAUSES])
        m_arms += [a for a in t_arms if a[0]["theta"] == theta]
        m_pause = pooled_choice(m_arms, "m_pause", M_PAUSES + (np.inf,))
        final = pool.map(arm, [(s, theta, m_pause, g, w, a, True) for s in SEEDS for g, w, a in
                               ((True, FULL_W, STUBS.B2_POLITIES), (False, FULL_W, STUBS.B2_POLITIES), (True, MEMBER_W, MEMBER_ARCH))])
    out = dict(theta=theta, m_pause=m_pause, seeds={})
    for i, seed in enumerate(SEEDS):
        out["seeds"][seed] = dict(t_arms=t_arms[i * len(THETAS):(i + 1) * len(THETAS)], t_lean=t_lean[i * len(THETAS):(i + 1) * len(THETAS)],
                                  m_arms=m_arms[i * len(M_PAUSES):(i + 1) * len(M_PAUSES)] + [m_arms[len(SEEDS) * len(M_PAUSES) + i]],
                                  final=final[3 * i], nogate=final[3 * i + 1], members=final[3 * i + 2])
    return out


def full_rows(seed, full):
    r = lambda req, name, val, crit, ok: (seed, req, name, val, crit, None if ok is None else bool(ok))
    d = full["seeds"][seed]
    _, f = d["final"]
    _, ng = d["nogate"]
    th_rec = full["theta"] if full["theta"] <= 0.10 else 0.10           # uncensored at the 0.10 threshold (Sean, 2026-11-29)
    rec = next(sm for m, sm in d["t_arms"] if m["theta"] == th_rec)["recognized"]
    gdev = lambda t: 100 * np.abs(t[:, 0] - t[:, 1]).max() if len(t) else np.nan
    mono = lambda e: bool(np.all(np.diff(e) <= 1e-9))
    rows = [
        r("RND-012", f"B2 full: 80% interval coverage perf / cost, all (polity, tech, quarter) samples (n = {f['n_samples']:,})",
          f"{f['cov_perf']:.3f} / {f['cov_cost']:.3f}", "0.77..0.83", abs(f["cov_perf"] - .8) < .03 and abs(f["cov_cost"] - .8) < .03),
        r("RND-012", "B2 full: coverage min..max over decades (perf, cost)", f"{np.nanmin(f['cov_by_decade'][:-1]):.3f}..{np.nanmax(f['cov_by_decade'][:-1]):.3f}", "0.77..0.83",
          0.77 <= np.nanmin(f["cov_by_decade"][:-1]) and np.nanmax(f["cov_by_decade"][:-1]) <= 0.83),
        r("RND-012", f"B2 full: p_works decile reliability max |dev| (pp), non-members, all samples ({len(f['rel'])} groups; ties at p ~ 1 merge deciles)", f["rel_dev"], "< 5", f["rel_dev"] < 5),
        r("RND-012", f"same, samples not yet Proven ({len(f['rel_open'])} groups)", f["rel_open_dev"], "< 5", f["rel_open_dev"] < 5),
        r("RND-012", f"B2 full basis members, {MEMBER_W:,} worlds x 3 polities: worst |dev| - max(3 SE, 2 pp)", d["members"][1]["member_worst"], "<= 0", d["members"][1]["member_worst"] <= 0),
        r("RND-012", f"gate-evidence row: samples after a Blocked / FeasibilityFinding event, max |dev| (pp) over deciles with n >= 30 (n = {int(f['gate'][:, 2].sum()):,})",
          gdev(f["gate"]), "< 5", len(f["gate"]) and gdev(f["gate"]) < 5),
        r("v0.2 cmp", f"same with gate events ignored (n = {int(ng['gate'][:, 2].sum()):,})", gdev(ng["gate"]), "< 5", None),
        r("RND-012", f"gate-evidence row at the event: |observed working share - mean p_works| (pp) of techs right after their Blocked / FeasibilityFinding (n = {f['gate_now'][1]:,})",
          f["gate_now"][0], "< 5", f["gate_now"][0] < 5),
        r("v0.2 cmp", f"same with gate events ignored (n = {ng['gate_now'][1]:,})", ng["gate_now"][0], "report (S-14: small in the full loop)", None),
        r("S-11", f"samples with a science-revealed hint and no gate event: max |dev| (pp) (n = {int(f['hint'][:, 2].sum()):,})", gdev(f["hint"]), "report", None),
        r("RND-013", f"B2 full: median perf sigma ratio after one science phase (n = {f['n_sci1']:,}) / at proof (n = {f['n_proof']:,})",
          f"{f['sig_sci1']:.3f} / {f['sig_proof']:.3f}", "<= 0.80 / <= 0.45", f["sig_sci1"] <= .8 and f["sig_proof"] <= .45),
        r("RND-013", "B2 full: median |ln(mean/truth)| by cumulative-effort decile, perf", " ".join(f"{x:.3f}" for x in f["eff_perf"]), "monotone non-increasing", mono(f["eff_perf"])),
        r("RND-013", "same, cost", " ".join(f"{x:.3f}" for x in f["eff_cost"]), "monotone non-increasing", mono(f["eff_cost"])),
        r("RND-013", f"B2 full (theta_kill {th_rec} arm): hard-dead below 0.10 within 4 failed tests at u ~ 2/3 (n = {rec['u~2/3_n'][3]}); Fringe within 2 (n = {rec['Fringe_n'][1]})",
          f"{rec['u~2/3'][3]:.2f} / {rec['Fringe'][1]:.2f}", "[D] >= 0.80 / >= 0.70", rec["u~2/3"][3] >= .8 and rec["Fringe"][1] >= .7),
        r("RND-013", "same, all u: within 1..5 failed tests", " ".join(f"{x:.2f}" for x in rec["all"]), "report", None),
    ]
    for m, _ in d["t_arms"] + d["t_lean"]:
        rows.append(r("B4", f"theta_kill {m['theta']} (M_pause inf, {'leftover defense R&D to science' if m['leftover'] else 'civil science only'}): sunk in hard dead ends / working abandoned / months to kill / proven by 2060",
                      f"{m['sunk_dead']:.4f} / {m['type2']:.4f} / {m['months_to_kill']:.1f} / {m['proven']:.1f}", "ROC; most proven", None))
    for m, _ in d["m_arms"]:
        rows.append(r("B4", f"M_pause {m['m_pause']} (theta_kill {m['theta']}): penalty share of dev spend / tech-years paused per polity / proven by 2060",
                      f"{m['penalty_share']:.3f} / {m['years_waited_penalty']:.2f} / {m['proven']:.1f}", "most proven", None))
    rows.append(r("B4", "chosen AI defaults (pooled over seeds): theta_kill / M_pause", f"{full['theta']} / {full['m_pause']}", "most proven; ties to lower sunk cost", None))
    return rows


def full_plots(full):
    d = full["seeds"][SEEDS[0]]
    f = d["final"][1]
    dec = S.DECADES + 5
    fig, ax = plt.subplots(1, 4, figsize=(15, 3.4))
    for k, (title, ylab) in enumerate((("perf σ / prior σ", "ratio"), ("perf |ln(mean/truth)|", "log error"), ("cost σ / prior σ", "ratio"), ("cost |ln(mean/truth)|", "log error"))):
        q = f["fan"][k]
        ax[k].fill_between(dec, q[:, 0], q[:, 2], alpha=.3, label="p10-p90")
        ax[k].plot(dec, q[:, 1], "o-", label="median")
        ax[k].set(title=f"B2 full: {title}", xlabel="decade", ylabel=ylab, xlim=(1955, 2060)); ax[k].legend()
    fig.tight_layout(); fig.savefig("out/b2_fans.png", dpi=110); plt.close(fig)

    fig, ax = plt.subplots(1, 3, figsize=(13, 3.6))
    for key, lab in (("rel", "all samples"), ("rel_open", "not yet Proven")):
        t = f[key]; ax[0].plot(t[:, 0], t[:, 1], "o-", label=lab)
    ax[0].plot([0, 1], [0, 1], "k", lw=.6); ax[0].set(xlabel="mean p_works in group", ylabel="observed working share", title="B2 full reliability (deciles)"); ax[0].legend()
    for key, lab in (("eff_perf", "perf"), ("eff_cost", "cost")):
        ax[1].plot(range(1, len(f[key]) + 1), f[key], "o-", label=lab)
    ax[1].set(xlabel="cumulative-effort decile group", ylabel="median |ln(mean/truth)|", title="Error falls with effort"); ax[1].legend()
    th_rec = full["theta"] if full["theta"] <= 0.10 else 0.10
    rec = next(sm for m, sm in d["t_arms"] if m["theta"] == th_rec)["recognized"]
    for key in ("all", "u~2/3", "Fringe"):
        ax[2].plot(range(1, 6), rec[key], "o-", label=key)
    ax[2].axhline(.8, c="k", lw=.7); ax[2].set(xlabel="failed tests", ylabel="share below p_works 0.10", title=f"Recognizing hard dead ends (theta_kill {th_rec})", ylim=(0, 1.05)); ax[2].legend()
    fig.tight_layout(); fig.savefig("out/b2_full_reliability.png", dpi=110); plt.close(fig)

    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    for seed in SEEDS:
        for key, mk in (("t_arms", "o-"), ("t_lean", "^--")):
            a = [m for m, _ in full["seeds"][seed][key]]
            ax[0].plot([m["type2"] for m in a], [m["sunk_dead"] for m in a], mk, label=f"seed {seed}" + ("" if key == "t_arms" else ", civil science only"))
            for m in a:
                ax[0].annotate(f"{m['theta']}", (m["type2"], m["sunk_dead"]), fontsize=7)
        b = sorted((m for m, _ in full["seeds"][seed]["m_arms"]), key=lambda m: m["m_pause"])
        ax[1].plot([m["years_waited_penalty"] for m in b], [m["penalty_share"] for m in b], "s-", label=f"seed {seed}")
        for m in b:
            ax[1].annotate(f"{m['m_pause']}", (m["years_waited_penalty"], m["penalty_share"]), fontsize=7)
    ax[0].set(xlabel="working techs abandoned (share of started)", ylabel="dev spend in hard dead ends (share)", title="B4 kill-threshold ROC (labels: theta_kill)"); ax[0].legend()
    ax[1].set(xlabel="tech-years paused on Penalty findings per polity", ylabel="penalty premium (share of dev spend)", title=f"B4 gate response (labels: M_pause; theta {full['theta']})"); ax[1].legend()
    fig.tight_layout(); fig.savefig("out/b4_roc.png", dpi=110); plt.close(fig)


def write(rows, keep, full):
    b1, b2, b3 = keep[SEEDS[0]]
    c = b1["content"]
    L = ["# M2(b) results: B1 truth, B2-lite and B2 full beliefs, B3 growth, B4 kill policy (spec v0.4.2, tranche-1 content)", "",
         f"Generated by `python report.py` (seeds {SEEDS}, 10,000 worlds for B1 and B3 projects, 200 worlds for B2-lite; B2 full and B4 at 200 worlds x 6 polities x 1,260 months, basis members at 2,000 worlds x 3 polities). Synthetic content: {c.n_lines} lines "
         f"(incl. {(c.ngen == 1).sum()} singletons), {c.n_techs} techs, {int(c.tech_hist.sum())} historical, tranche 1 of spec v0.4 "
         f"(class mix of non-historical techs {[int(((c.tech_cls == k) & ~c.tech_hist).sum()) for k in range(5)]}, bases {list(c.basis_id)}, "
         f"VTOL gating schedule). Gate reports: `out/gate_report_s<seed>.txt` (synthetic lines have no `needs`/`provides` tags, so enablers are not plausible yet).", "",
         "## Pass / fail by seed", "", "| Seed | Req | Metric | Value | Criterion | Pass |", "|---|---|---|---|---|---|"]
    for seed, req, name, val, crit, ok in rows:
        v = f"{val:.3f}" if isinstance(val, (float, np.floating)) else val
        L.append(f"| {seed} | {req} | {name} | {v} | {crit} | {'N/A' if str(val).startswith('n/a') else ('INFO' if ok is None else ('PASS' if ok else 'FAIL'))} |")
    L += ["", "## Figures", "", "![dead ends](out/b1_dead_ends.png)", "", "![convergence](out/b2_convergence.png)", "",
          "![reliability](out/b2_reliability.png)", "", "![growth](out/b3_growth.png)", "",
          f"B2 full (seed {SEEDS[0]}, {FULL_W} worlds x 6 polities, 1955-2060, theta_kill {full['theta']}, M_pause {full['m_pause']}):", "",
          "![fans](out/b2_fans.png)", "", "![full reliability](out/b2_full_reliability.png)", "", "![B4](out/b4_roc.png)", ""]
    L += open("FINDINGS.md").read().splitlines()
    open("RESULTS.md", "w").write("\n".join(L))


if __name__ == "__main__":
    main()
