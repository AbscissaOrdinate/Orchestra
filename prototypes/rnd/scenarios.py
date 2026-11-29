"""M2(b) scenarios B1 (truth), B2-lite and B2 full (belief calibration and convergence), B3 (growth), B4 (kill policy).
Each returns a dict or a statistics namespace."""
from types import SimpleNamespace
import numpy as np
from scipy.special import ndtr
import belief as B
import projects as PR
import science as SC
import stubs as STUBS
import truth as T
from content_gen import make_content
from params import P, immaturity, rep_bound


# ------------------------------------------------------------------ B1 truth calibration (RND-004..008)

def b1_truth(n_worlds=10_000, seed=1, content_seed=1, chunk=1000):
    """RND-004/006/009 truth checks. Class shares exclude basis members and gating-schedule lines; those are
    checked separately (members' own outcomes against their class, schedules per generation), as RND-004 states."""
    c = make_content(content_seed)
    nh = ~c.tech_hist
    cls, K = c.tech_cls, len(P["s_gate"])
    member, sched = c.tech_basis >= 0, np.isfinite(c.tech_gating)
    plain = nh & ~member & ~sched
    long = cls == 4
    cnt = np.zeros((K, 3))                                    # per class: ungated, soft, hard (plain non-historical techs)
    own_hard, own_n = np.zeros(K), np.zeros(K)
    modes, kap = np.zeros(3), []
    n_en = dict(std=np.zeros(3), long=np.zeros(3))
    kinds = dict(std=np.zeros(2), long=np.zeros(2))
    basis_sum, sched_gated, sched_works, false_basis_works = 0, 0, 0, 0
    hard, soft, hard_r, soft_r, edges, rep_sum = [], [], [], [], [], []
    for lo in range(0, n_worlds, chunk):
        worlds = np.arange(lo, min(lo + chunk, n_worlds))
        t = T.sample_truth(c, seed, worlds)
        hard_m, soft_m = ~t.works & nh, t.gated & nh
        for k in range(K):
            m = (cls == k) & plain
            cnt[k] += [(t.works & ~t.gated)[:, m].sum(), soft_m[:, m].sum(), hard_m[:, m].sum()]
            mm = (cls == k) & member
            own_hard[k] += (~t.own[:, mm]).sum(); own_n[k] += t.own[:, mm].size
        modes += np.bincount(t.perf_mode[:, nh].ravel(), minlength=3)
        for key, mask in (("std", ~long), ("long", long)):
            g = t.gated & mask
            n_en[key] += np.bincount(t.n_enablers[g] - 1, minlength=3)[:3]
            kinds[key] += [t.requires[g].sum(), (g & ~t.requires).sum()]
        kap.append(t.ln_kappa[:, nh].ravel())
        basis_sum = basis_sum + t.basis_true.sum(0)
        sched_gated = sched_gated + (t.gated & t.works)[:, sched].sum(0)
        sched_works = sched_works + t.works[:, sched].sum(0)
        false_basis_works += (t.works[:, member] & ~t.basis_true[:, c.tech_basis[member]]).sum()
        hard.append(hard_m.sum(1)); soft.append(soft_m.sum(1))
        hard_r.append((hard_m & t.reachable).sum(1)); soft_r.append((soft_m & t.reachable).sum(1))
        e = T.sample_edges(c, seed, worlds)
        edges.append(np.bincount(e.world, minlength=len(worlds)))
        rep_sum.append(T.sample_repeatable(seed, worlds).sum(-1).ravel())
    kap = np.concatenate(kap)
    pbar = P["beta_ab"][:, 0] / P["beta_ab"].sum(1)
    has_cand = (c.cands[c.tech_line] >= 0).any(1)
    exp_share = np.full((K, 3), np.nan)
    for k in range(K):
        m = (cls == k) & plain
        if m.any():
            g = P["s_gate"][k] * has_cand[m].mean()
            exp_share[k] = [pbar[k] * (1 - g), pbar[k] * g, 1 - pbar[k]]
    p_work = pbar[cls] * np.where(member, c.basis_p[np.maximum(c.tech_basis, 0)], 1.0)
    s_t = np.where(sched, c.tech_gating, P["s_gate"][cls])
    exp_hard = float((nh * (1 - p_work)).sum())
    exp_soft = float((nh * has_cand * p_work * s_t).sum())
    with np.errstate(invalid="ignore"):
        share = cnt / cnt.sum(1, keepdims=True)
    return dict(content=c, n_worlds=n_worlds,
                share=share, exp_share=exp_share, own_hard=own_hard / np.maximum(own_n, 1), own_n=own_n, pbar=pbar,
                perf_modes=modes / modes.sum(),
                requires_share=kinds["std"][0] / kinds["std"].sum(), requires_share_long=kinds["long"][0] / kinds["long"].sum(),
                two_share=n_en["std"][1] / n_en["std"][:2].sum(), three_share_long=n_en["long"][2] / n_en["long"][1:].sum(),
                ln_kappa_mean=kap.mean(), ln_kappa_sd=kap.std(),
                basis_freq=basis_sum / n_worlds, false_basis_works=int(false_basis_works),
                sched_rate=sched_gated / np.maximum(sched_works, 1), sched_target=c.tech_gating[sched],
                hard=np.concatenate(hard), soft=np.concatenate(soft), hard_reach=np.concatenate(hard_r),
                soft_reach=np.concatenate(soft_r), exp_hard=exp_hard, exp_soft=exp_soft,
                edges=np.concatenate(edges), rep_sum=np.concatenate(rep_sum), rep_bound=rep_bound(),
                gate_report=T.gate_report(c, seed, 0, 20))


# ------------------------------------------------------------------ B2-lite belief calibration (RND-012/013)

STAGES = ("prior", "sci 25%", "sci 50%", "sci 75%", "sci 100%", "after dev")


def b2_beliefs(n_worlds=200, seed=1, cross_gen="counts", content_seed=1, max_attempts=10, gate_evidence=True):
    """Every non-historical tech gets one full science phase in four steps, then (unless Requires-gated) a
    development project with integration and acceptance tests. Beliefs are updated with exact observations from
    the sampled truth. Generations run in order within each line, so the §4.2.5 cross-generation rule can act.
    cross_gen: 'none' | 'spec' (LR 3 and 1/3) | 'beta' (conjugate LRs from the class Beta) |
               'counts' (prior for gen k = (a+s)/(a+b+s+f) over all earlier generations of the line).
    gate_evidence: a Blocked / FeasibilityFinding event proves the tech works (hard-dead techs are never gated).
    Basis members (§4.2.8): the viability subject is the own outcome; each basis has one shared subject; science
    splits its information half and half; tests and gate events update both exactly; p_works = p(basis) p(own)."""
    c = make_content(content_seed)
    rng = np.random.default_rng(seed)
    t = T.sample_truth(c, seed, np.arange(n_worlds))
    W, Tn = t.works.shape
    ab = P["beta_ab"][c.tech_cls]
    pbar = ab[:, 0] / ab.sum(1)
    out = {s: dict(sig_perf=np.full((W, Tn), np.nan), sig_cost=np.full((W, Tn), np.nan), err_perf=np.full((W, Tn), np.nan),
                   err_cost=np.full((W, Tn), np.nan), cov_perf=np.full((W, Tn), np.nan), cov_cost=np.full((W, Tn), np.nan),
                   p_works=np.full((W, Tn), np.nan)) for s in STAGES}
    proven = np.zeros((W, Tn), bool)
    proven[:, c.tech_hist] = True
    declared_dead = np.zeros((W, Tn), bool)
    member = c.tech_basis >= 0
    v_true = np.where(member, np.where(t.own, 1.0, -1.0), np.where(t.works, 1.0, -1.0))   # own outcome for members
    bb = B.prior_viability(np.broadcast_to(c.basis_p, (W, len(c.basis_p))).copy())       # one subject per basis
    b_true = np.where(t.basis_true, 1.0, -1.0)
    n_tests_failed = np.zeros((W, Tn), int)
    p_after_k = np.full((5, W, Tn), np.nan)                     # p_works right after the k-th failed test
    for g in range(1, c.line_tech.shape[1] + 1):
        cols = np.flatnonzero((c.tech_gen == g) & ~c.tech_hist)
        if len(cols) == 0:
            continue
        if cross_gen == "counts":
            lt = c.line_tech[c.tech_line[cols], :g - 1]                     # earlier generations of each line
            s_n = np.where(lt >= 0, proven[:, np.maximum(lt, 0)], False).sum(-1)
            f_n = np.where(lt >= 0, declared_dead[:, np.maximum(lt, 0)], False).sum(-1)
            a, b = ab[cols].T
            bv = B.prior_viability((a + s_n) / (a + b + s_n + f_n))
        else:
            bv = B.prior_viability(np.broadcast_to(pbar[cols], (W, len(cols))).copy())
        if g > 1 and cross_gen in ("spec", "beta"):
            prev = c.line_tech[c.tech_line[cols], g - 2]
            ok, dead = proven[:, prev], declared_dead[:, prev]
            a, b = ab[cols].T
            lr_ok, lr_dead = (3.0, 1 / 3) if cross_gen == "spec" else ((a + 1) / a, b / (b + 1))
            bv = B.observe_binary(bv, np.where(ok, np.log(lr_ok), 0.0) + np.where(dead, np.log(lr_dead), 0.0) + 1e-12)
        bp, bk = B.prior_perf((W, len(cols))), B.prior_cost((W, len(cols)))
        tp, tk, vt = t.ln_perf[:, cols], t.ln_kappa[:, cols], v_true[:, cols]
        prior_sig = (B.sigma(bp), B.sigma(bk))

        mem = member[cols]
        tb = c.tech_basis[cols]

        def p_works(bv):
            return B.p_works(bv) * np.where(mem, B.p_works(bb)[:, np.maximum(tb, 0)], 1.0)

        def record(stage, bv, bp, bk):
            o = out[stage]
            o["sig_perf"][:, cols], o["sig_cost"][:, cols] = B.sigma(bp) / prior_sig[0], B.sigma(bk) / prior_sig[1]
            o["err_perf"][:, cols], o["err_cost"][:, cols] = np.abs(B.mean(bp) - tp), np.abs(B.mean(bk) - tk)
            for name, bb, tr in (("perf", bp, tp), ("cost", bk, tk)):
                o["cov_" + name][:, cols] = (B.quantile(bb, 0.1) <= tr) & (tr <= B.quantile(bb, 0.9))
            o["p_works"][:, cols] = p_works(bv)

        record("prior", bv, bp, bk)
        for step in range(4):                                     # science phase, quarterly pooled emission
            sd = lambda info: 1 / np.sqrt(info / 4)
            sd_v = sd(P["info"]["viability"] * np.where(mem, 0.5, 1.0))
            bv = B.observe(bv, vt + sd_v * rng.standard_normal(vt.shape), sd_v)
            bb = basis_science(bb, b_true, tb, sd(P["info"]["viability"] * 0.5), rng)
            bp = B.observe(bp, tp + sd(P["info"]["perf"]) * rng.standard_normal(tp.shape), sd(P["info"]["perf"]))
            bk = B.observe(bk, tk + sd(P["info"]["cost"]) * rng.standard_normal(tk.shape), sd(P["info"]["cost"]))
            record(STAGES[step + 1], bv, bp, bk)
        if gate_evidence:
            ln_lr = np.where(t.gated[:, cols], np.log(1e4), 1e-12)
            bb = basis_push(bb, bv, ln_lr, tb)
            bv = B.observe_binary(bv, ln_lr)
        # development: u = 2/3 (project starts at TRL 4)
        pf = P["p_fail_base"] + P["p_fail_u"] * (2 / 3)
        active = ~t.requires[:, cols]
        done = np.zeros_like(active)
        stage_int = np.ones_like(active)                          # True: next test is integration, else acceptance
        works = t.works[:, cols]
        for _ in range(max_attempts):
            live = active & ~done
            if not live.any():
                break
            u = rng.random(live.shape)
            ok = np.where(stage_int, np.where(works, u > pf, u < P["p_false_pass"]), works & (u < P["q_accept"]))
            ln_lr = np.where(stage_int, np.where(ok, np.log((1 - pf) / P["p_false_pass"]), np.log(pf / (1 - P["p_false_pass"]))),
                             np.where(ok, np.log(1e4), np.log(1 - P["q_accept"])))
            ln_lr = np.where(live, ln_lr, 1e-12)
            bb = basis_push(bb, bv, ln_lr, tb)
            bv = B.observe_binary(bv, ln_lr)
            for name, prec in (("p", P["test_prec"]["perf"]), ("k", P["test_prec"]["cost"])):
                y = (tp if name == "p" else tk) + rng.standard_normal(tp.shape) / np.sqrt(prec)
                upd = B.observe(bp if name == "p" else bk, y, 1 / np.sqrt(prec))
                cur = bp if name == "p" else bk
                new = tuple(np.where(live[..., None], x, o) for x, o in zip(upd, cur))
                if name == "p":
                    bp = new
                else:
                    bk = new
            n_tests_failed[:, cols] += live & ~ok
            done = done | (live & ~stage_int & ok)
            stage_int = np.where(live, stage_int & ~ok, stage_int)         # integration pass -> acceptance next
            for k in range(5):
                first = live & ~ok & (n_tests_failed[:, cols] == k + 1) & np.isnan(p_after_k[k][:, cols])
                p_after_k[k][:, cols] = np.where(first, p_works(bv), p_after_k[k][:, cols])
        proven[:, cols] = done
        declared_dead[:, cols] = B.p_works(bv) < 0.02
        record("after dev", bv, bp, bk)
    out["_truth_works"] = t.works
    out["_requires"] = t.requires
    out["_failed"] = n_tests_failed
    out["_p_after_k"] = p_after_k
    out["_content"] = c
    out["_basis_p"] = B.p_works(bb)
    out["_basis_true"] = t.basis_true
    return out


# ------------------------------------------------------------------ B3 cost and schedule overruns (RND-033, RND-038)

def b3_growth(n=10_000, seed=1, p=P):
    rng = np.random.default_rng(seed)
    mature = rng.random(n) < p["mature_share"]
    trl = np.where(mature, 6.0, rng.uniform(*p["trl_range"], n))
    u = immaturity(trl, p["u_max"])
    ln_k = p["sigma_kappa"] * rng.standard_normal(n)
    b = PR.start_belief(trl, ln_k, rng)
    e = np.exp(ln_k) / B.mean(b, log=True)                       # estimation error: what the belief gets wrong
    g, s = PR.growth(u, rng.standard_normal((n, 2)), p)
    ratio = e * g
    (c50, c80), (s50, s80) = PR.estimate(b, u)
    m = PR.phase_multipliers(g)
    cpi20, cpi_final = 1 / m[:, 0], 1 / g
    return dict(u=u, trl=trl, ratio=ratio, sched=s, e=e, g=g, belief_sd=B.sigma(b),
                cover80=(ratio > c80).mean(), cover50=(ratio > c50).mean(), sched80=(s > s80).mean(), sched50=(s > s50).mean(),
                cpi_unstable=(np.abs(cpi_final / cpi20 - 1) > 0.10).mean())


def b3_summary(r):
    u, x = r["u"], r["ratio"]
    return dict(mean_u0=x[u == 0].mean(), mean_imm=x[u > 0].mean(), mean_all=x.mean(), cv_all=x.std() / x.mean(),
                p50=np.quantile(x, .5), p85=np.quantile(x, .85), p95=np.quantile(x, .95),
                sched_mean=r["sched"].mean(), sched_cv=r["sched"].std() / r["sched"].mean(), corr=np.corrcoef(np.log(x), np.log(r["sched"]))[0, 1],
                exceed_p80=r["cover80"], exceed_p50=r["cover50"], sched_exceed_p80=r["sched80"], cpi_unstable=r["cpi_unstable"])


def b2_summary(o):
    nh = ~o["_content"].tech_hist
    works = np.broadcast_to(o["_truth_works"], o["prior"]["p_works"].shape)
    res = dict(stage={}, reliability={})
    for st in STAGES:
        d = o[st]
        res["stage"][st] = dict(sig_perf=np.nanmedian(d["sig_perf"]), sig_cost=np.nanmedian(d["sig_cost"]),
                                err_perf=np.nanmedian(d["err_perf"][:, nh]), err_cost=np.nanmedian(d["err_cost"][:, nh]),
                                cov_perf=np.nanmean(d["cov_perf"][:, nh]), cov_cost=np.nanmean(d["cov_cost"][:, nh]),
                                n=int(np.isfinite(d["cov_perf"][:, nh]).sum()))
    for st in ("prior", "after dev"):                           # reliability of p_works by decile
        p = o[st]["p_works"][:, nh].ravel()
        w = works[:, nh].ravel()
        edges = np.quantile(p, np.linspace(0, 1, 11))
        idx = np.clip(np.searchsorted(edges, p, side="right") - 1, 0, 9)
        res["reliability"][st] = np.array([[p[idx == k].mean(), w[idx == k].mean(), (idx == k).sum()] for k in range(10) if (idx == k).any()])
    dead = ~works & ~o["_requires"] & nh[None]
    cls = np.broadcast_to(o["_content"].tech_cls, works.shape)
    res["dead_below_010"] = np.array([[np.nanmean(o["_p_after_k"][k][dead & (cls == c)] < 0.10) for c in range(4)] for k in range(5)])
    res["dead_below_010_all"] = np.array([(o["_p_after_k"][k][dead][np.isfinite(o["_p_after_k"][k][dead])] < 0.10).mean() for k in range(5)])
    return res


def mid_gap(o, lo=0.2, hi=0.9, min_n=30):
    """(gap in pp, n): |mean p_works - observed working share| for p in [lo, hi) after development; nan if n < min_n."""
    nh = ~o["_content"].tech_hist
    p = o["after dev"]["p_works"][:, nh].ravel()
    w = np.broadcast_to(o["_truth_works"], o["prior"]["p_works"].shape)[:, nh].ravel()
    m = (p >= lo) & (p < hi)
    return (100 * abs(p[m].mean() - w[m].mean()) if m.sum() >= min_n else np.nan), int(m.sum())


def member_calibration(o, edges=(0.1, 0.3, 0.5, 0.7, 0.9), min_n=200, k=3.0, floor=0.02):
    """Per stage, the worst excess |dev| - max(k SE, floor) over basis members' p_works bins (pass if <= 0).
    SE is clustered by world, because members share a basis draw; the floor stops near-certain bins
    (p ~ 0.005 against an observed 0, SE ~ 0) from reading as large z."""
    m = o["_content"].tech_basis >= 0
    W = o["_truth_works"][:, m]
    out = {}
    for st in STAGES:
        Pw = o[st]["p_works"][:, m]
        bins = np.digitize(Pw, edges)
        worst = np.nan
        for j in range(len(edges) + 1):
            sel = bins == j
            if sel.sum() < min_n:
                continue
            d = np.where(sel, W - Pw, 0.0)
            dev = d.sum() / sel.sum()
            se = cluster_se(d.sum(1), sel.sum(1), dev)
            worst = np.nanmax([worst, abs(dev) - max(k * se, floor)])
        out[st] = worst
    return out


# ------------------------------------------------------------------ B2 full: 1955-2060 time loop (RND-012/013), B4 kill sweep

LOGIT_BINS = np.linspace(-12, 12, 481)                  # fine p_works bins for decile reliability
MEMBER_EDGES = (0.1, 0.3, 0.5, 0.7, 0.9)               # RND-012 basis-member bins
SIG_BINS, ERR_BINS = np.linspace(0, 1.5, 151), np.linspace(0, 1.0, 2001)   # 0.0005 bins: exact enough for medians ~ 0.007
EFF_BINS = np.concatenate([[-1, 1e-9], np.logspace(-3, 3, 121)])   # cumulative money / base_dev (first bin: none yet)
DECADES = np.arange(1950, 2070, 10)


def b2_full(n_worlds=200, seed=1, archetypes=STUBS.B2_POLITIES, theta_kill=None, m_pause=None, gate_evidence=True,
            info=None, content_seed=1, ticks=None, leftover=None):
    """B2 full: 6 polities (2 superpower, 2 middle, 2 developing), AI policy, 1955-2060 monthly (PLAN §4).
    Publication, observing others, espionage, Boost edges and repeatables are off (they are B5). Polities are
    independent, so a world gives len(archetypes) samples that share truth. Returns accumulated statistics."""
    theta = P["theta_kill"] if theta_kill is None else theta_kill
    m_pause = P["m_pause"] if m_pause is None else m_pause
    leftover = P["science_leftover"] if leftover is None else leftover
    ticks = ticks or 12 * (2060 - P["start_year"])
    c = make_content(content_seed)
    tr = T.sample_truth(c, seed, np.arange(n_worlds))
    member = c.tech_basis >= 0
    tr.v_own = np.where(np.where(member, tr.own, tr.works), 1.0, -1.0)
    arch = np.asarray(archetypes)
    Pol, Tn = len(arch), c.n_techs
    s = SC.new_state(c, tr, n_worlds, Pol)
    s.gate_evidence = float(gate_evidence)
    PR.alloc_projects(s)
    s.cross_fail = np.full(s.status.shape, 99, np.int16)             # failed tests when p_works first fell below 0.10
    s.cross_u = np.full(s.status.shape, np.nan)
    s.started = np.zeros(s.status.shape, bool)
    s.tested_ever = np.zeros(s.status.shape, bool)
    s.sci_prec = np.zeros(s.status.shape)
    draws = SC.Draws(seed, np.arange(n_worlds), Pol, c)
    st = new_stats(s.status.shape, n_worlds)
    nh = ~c.tech_hist
    prior_sig = (B.sigma(B.prior_perf()), P["sigma_kappa"])
    civ0, def0 = STUBS.budgets(P["start_year"], 0)
    e_ref = (civ0 + def0) / P["n_fields"]                            # a 1955 major power's field effort (§4.4)
    s.ema[:] = e_ref * STUBS.GDP_LEVEL[arch][None, :, None]
    for tick in range(ticks):
        year = P["start_year"] + tick / 12
        civ, dfn = STUBS.budgets(year, arch)
        civ, dfn = civ[None, :] * STUBS.RND_MORALE, dfn[None, :] * STUBS.RND_MORALE
        proven = s.status == SC.PROVEN
        en = tr.enabler                                                # (W, T, 3)
        sat = np.ones(s.status.shape, bool)
        for j in range(en.shape[-1]):
            e = np.broadcast_to(np.maximum(en[:, None, :, j], 0), s.status.shape)
            sat &= (en[:, None, :, j] < 0) | np.take_along_axis(proven, e, -1)
        # projects
        seen = s.gate_event.copy()
        ev, tested, done, failed = PR.project_step(s, c, tr, sat, dfn, tick, draws, m_pause, st)
        SC.push_viability(s, c, ev)
        new_event = s.gate_event & ~seen                               # gate-evidence row: p_works right at the event
        if new_event.any():
            pw_now = SC.p_works(s, c)[new_event]
            st.gate_now += [len(pw_now), (np.broadcast_to(tr.works[:, None, :], new_event.shape)[new_event] - pw_now).sum()]
        SC.emit(s, tr, tested, draws, tick, 12)
        s.tested_ever |= tested
        pw = SC.p_works(s, c)
        cross = (pw < 0.10) & (s.cross_fail == 99) & s.started
        s.cross_fail[cross], s.cross_u[cross] = s.n_fail[cross], s.p_u[cross]
        for k in range(5):
            first = failed & (s.n_fail == k + 1)
            st.p_after_fail[k][first] = pw[first]
        s.status[done] = SC.PROVEN
        st.sig_proof[done] = (B.sigma(s.bp) / prior_sig[0])[done]
        nxt = np.zeros(s.status.shape, bool)
        g_next = c.line_tech[c.tech_line, np.minimum(c.tech_gen, c.line_tech.shape[1] - 1)]
        has_next = (c.tech_gen < c.ngen[c.tech_line])
        wi, pi, ti = np.nonzero(done & has_next)
        nxt[wi, pi, g_next[ti]] = True
        SC.make_known(s, c, nxt & (s.status == SC.UNKNOWN))
        own = B.p_works(s.bv)
        s.dead_counted |= (own < P["p_dead_count"]) & (s.status >= SC.KNOWN)
        kill = np.isin(s.status, (SC.DEV, SC.PAUSED)) & (pw < theta)
        s.status[kill] = SC.KNOWN
        s.killed |= kill
        st.kill_months += np.where(kill, tick - s.p_start_tick, 0)
        st.n_kills += kill
        # science: civil lines plus defense money the projects did not use, equally over fields (AI policy)
        spent = np.where(s.status == SC.DEV, s.p_f_req, 0).sum(-1)
        e_field = np.broadcast_to(((civ + leftover * np.maximum(dfn - spent, 0)) / P["n_fields"])[..., None], s.ema.shape)
        s.ema += (e_field - s.ema) / P["ema_months"]
        SC.science_step(s, c, tr, e_field, year, tick, draws, info)
        SC.discovery_step(s, c, year, tick, draws, e_ref)
        quarter = ((tick + c.tech_field) % 3 == 0)[None, None] & (s.status >= SC.KNOWN)
        s.sci_prec += np.where(quarter, s.acc[..., 1], 0.0)            # science-only perf precision emitted so far
        SC.emit(s, tr, quarter, draws, tick, 0)
        full = quarter & ~s.tested_ever & np.isnan(st.sig_sci1) & (s.sci_prec >= (info or P["info"])["perf"] - 1e-9)
        st.sig_sci1[full] = (B.sigma(tuple(x[full] for x in s.bp)) / prior_sig[0])
        if tick % 3 == 0:
            SC.emit_basis(s, tr, draws, tick)
        # AI: resume paused projects whose gate is now satisfied, then start new ones (slots and budget allow)
        ai_start(s, c, tr, sat, dfn, year, tick, draws, theta)
        st.months_paused += s.status == SC.PAUSED
        if tick % 3 == 2:
            sample(st, s, c, tr, year, prior_sig)
    st.proven = ((s.status == SC.PROVEN) & nh).sum(-1)
    st.final = s
    st.content, st.truth, st.arch, st.theta, st.m_pause, st.leftover = c, tr, arch, theta, m_pause, leftover
    return st


def ai_start(s, c, tr, sat, budget_dev, year, tick, draws, theta):
    """AI policy (PLAN §4): resume satisfied paused projects first, then start Known techs with m_sci >= 0.67 and
    p_works >= theta, highest p_works x perf first, while slots and the project budget allow."""
    pw = SC.p_works(s, c)
    resume = (s.status == SC.PAUSED) & sat
    new = (s.status == SC.KNOWN) & (s.m >= P["m_sci_start"]) & (pw >= theta)
    prem = np.exp(np.maximum(0.0, c.tech_D - year) / P["tau_p"])
    f_new = c.tech_base_dev * B.mean(s.bk, log=True) * prem / P["t_nominal"]
    f_cand = np.where(resume, s.p_f_req, f_new)
    score = np.where(resume, 10 + pw, np.where(new, pw * B.mean(s.bp, log=True), -np.inf))
    running = s.status == SC.DEV
    free = (PR.n_slots(budget_dev) - running.sum(-1))[..., None]
    room = (budget_dev - np.where(running, s.p_f_req, 0).sum(-1))[..., None]
    order = np.argsort(-score, -1, kind="stable")
    ok = np.isfinite(np.take_along_axis(score, order, -1))
    cum = np.cumsum(np.where(ok, np.take_along_axis(f_cand, order, -1), 0), -1)
    pick_sorted = ok & (np.arange(order.shape[-1]) < free) & (cum <= room)
    pick = np.zeros_like(pick_sorted)
    np.put_along_axis(pick, order, pick_sorted, -1)
    s.status[pick & resume] = SC.DEV
    start = pick & new
    s.started |= start
    PR.start_projects(s, c, tr, start, year, tick, draws)


def new_stats(shape, n_worlds):
    nd, nb = len(DECADES), len(MEMBER_EDGES) + 1
    z = lambda *sh: np.zeros(sh)
    return SimpleNamespace(
        spend_dev=z(*shape), spend_penalty=z(*shape), pause_penalty=np.zeros(shape, int), months_paused=np.zeros(shape, int),
        kill_months=np.zeros(shape, int), n_kills=np.zeros(shape, int), gate_now=np.zeros(2),
        sig_sci1=np.full(shape, np.nan), sig_proof=np.full(shape, np.nan), p_after_fail=np.full((5,) + shape, np.nan),
        cov=z(nd, 3),                                              # per decade: n, perf covered, cost covered
        rel=z(3, len(LOGIT_BINS) + 1), rel_open=z(3, len(LOGIT_BINS) + 1), rel_gate=z(3, len(LOGIT_BINS) + 1), rel_hint=z(3, len(LOGIT_BINS) + 1),
        member_d=z(n_worlds, nb), member_n=z(n_worlds, nb),
        fan=z(4, nd, len(ERR_BINS) + 1),                           # perf sigma ratio, perf |err|, cost sigma ratio, cost |err|
        eff=z(2, len(EFF_BINS) + 1, len(ERR_BINS) + 1))            # perf / cost |err| by cumulative effort


def sample(st, s, c, tr, year, prior_sig):
    """One quarter of (polity, tech) samples over known non-historical techs (RND-012/013)."""
    known = (s.status >= SC.KNOWN) & ~c.tech_hist
    idx = np.nonzero(known)
    w, t = idx[0], idx[2]
    d = np.searchsorted(DECADES, year, side="right") - 1
    covs = []
    for b, truth in ((s.bp, tr.ln_perf), (s.bk, tr.ln_kappa)):
        wt, mu, sd = (x[idx] for x in b)
        F = (wt * ndtr((truth[w, t][:, None] - mu) / sd)).sum(-1)
        covs.append(((F >= 0.1) & (F <= 0.9)).sum())
    st.cov[d] += [len(w), *covs]
    pw = SC.p_works(s, c)[idx]
    works = tr.works[w, t].astype(float)
    mem = c.tech_basis[t] >= 0
    open_ = s.status[idx] != SC.PROVEN
    for acc, m in ((st.rel, ~mem), (st.rel_open, ~mem & open_), (st.rel_gate, s.gate_event[idx]),
                   (st.rel_hint, s.hint[idx] & ~s.gate_event[idx])):
        b = np.digitize(logit(pw[m]), LOGIT_BINS)
        for k, v in enumerate((pw[m], works[m], np.ones(m.sum()))):
            acc[k] += np.bincount(b, v, minlength=acc.shape[1])
    bm = np.digitize(pw[mem], MEMBER_EDGES)
    np.add.at(st.member_d, (w[mem], bm), works[mem] - pw[mem])
    np.add.at(st.member_n, (w[mem], bm), 1)
    sig = (B.sigma(tuple(x[idx] for x in s.bp)) / prior_sig[0], B.sigma(tuple(x[idx] for x in s.bk)) / prior_sig[1])
    err = (np.abs(B.mean(tuple(x[idx] for x in s.bp)) - tr.ln_perf[w, t]), np.abs(B.mean(tuple(x[idx] for x in s.bk)) - tr.ln_kappa[w, t]))
    for k, (v, bins) in enumerate(((sig[0], SIG_BINS), (err[0], ERR_BINS), (sig[1], SIG_BINS), (err[1], ERR_BINS))):
        st.fan[k, d, :len(bins) + 1] += np.bincount(np.digitize(v, bins), minlength=len(bins) + 1)[:st.fan.shape[2]]
    eb = np.digitize(s.cum_effort[idx], EFF_BINS)
    for k in range(2):
        np.add.at(st.eff[k], (eb, np.digitize(err[k], ERR_BINS)), 1)


def b2_full_summary(st):
    """RND-012 / RND-013 numbers from b2_full statistics."""
    c, tr, s = st.content, st.truth, st.final
    n, cp, ck = st.cov.sum(0)
    rel, rel_open = decile_table(st.rel), decile_table(st.rel_open)
    W = st.member_d.shape[0]
    member_worst = np.nan                                               # stays nan (a fail) if no bin has data
    for j in range(st.member_d.shape[1]):
        N = st.member_n[:, j].sum()
        if N >= 200:
            dev = st.member_d[:, j].sum() / N
            se = cluster_se(st.member_d[:, j], st.member_n[:, j], dev)
            member_worst = np.nanmax([member_worst, abs(dev) - max(3 * se, 0.02)])
    hard = ~tr.works[:, None, :] & ~c.tech_hist
    rec = {}
    for label, sel in (("all", np.ones_like(hard)), ("u~2/3", s.p_u <= 0.70 + 1e-9), ("Fringe", np.broadcast_to(c.tech_cls == 3, hard.shape))):
        base = hard & s.started & sel
        rec[label] = [float(((s.cross_fail <= k) & base & ((s.n_fail >= k) | (s.cross_fail < k))).sum() /
                            max((base & ((s.n_fail >= k) | (s.cross_fail < k))).sum(), 1)) for k in range(1, 6)]
        rec[label + "_n"] = [int((base & ((s.n_fail >= k) | (s.cross_fail < k))).sum()) for k in range(1, 6)]
    eff = [decile_medians(st.eff[k]) for k in range(2)]
    return dict(cov_perf=cp / n, cov_cost=ck / n, n_samples=int(n), cov_by_decade=st.cov[:, 1:] / np.maximum(st.cov[:, :1], 1),
                rel=rel, rel_dev=100 * np.abs(rel[:, 0] - rel[:, 1]).max(), member_worst=member_worst,
                rel_open=rel_open, rel_open_dev=100 * np.abs(rel_open[:, 0] - rel_open[:, 1]).max(),
                gate=decile_table(st.rel_gate, 30), hint=decile_table(st.rel_hint, 30),
                gate_now=(100 * st.gate_now[1] / max(st.gate_now[0], 1), int(st.gate_now[0])),
                sig_sci1=np.nanmedian(st.sig_sci1), sig_proof=np.nanmedian(st.sig_proof),
                n_sci1=int(np.isfinite(st.sig_sci1).sum()), n_proof=int(np.isfinite(st.sig_proof).sum()),
                eff_perf=eff[0], eff_cost=eff[1], recognized=rec, fan=fan_quantiles(st.fan),
                proven=st.proven.mean(0))


def b4_metrics(st):
    """Kill-policy and gate-response metrics for one arm (PLAN B4)."""
    c, tr, s = st.content, st.truth, st.final
    nh = ~c.tech_hist
    works = tr.works[:, None, :]
    hard = np.broadcast_to(~works & nh, s.status.shape)
    rows = st.arch < 2                                                       # developing polities run no projects
    spend = st.spend_dev.sum()
    started_working = s.started & works & nh
    abandoned = s.killed & works & (s.status != SC.PROVEN) & nh
    dead_kills = s.killed & hard
    return dict(theta=st.theta, m_pause=st.m_pause, leftover=st.leftover, sunk_dead=st.spend_dev[hard].sum() / spend,
                type2=abandoned.sum() / max(started_working.sum(), 1),
                months_to_kill=st.kill_months[dead_kills].sum() / max(st.n_kills[dead_kills].sum(), 1),
                dead_killed=dead_kills.sum() / max((s.started & hard).sum(), 1),
                penalty_share=st.spend_penalty.sum() / spend,
                years_waited_penalty=(st.months_paused * (tr.gated & ~tr.requires)[:, None, :]).sum() / 12 / (rows.sum() * len(works)),
                proven=st.proven[:, rows].mean(), proven_by_arch=st.proven.mean(0))


def b4_sweep(n_worlds=200, seed=1, thetas=(0.02, 0.05, 0.10, 0.15, 0.20, 0.30), m_pauses=(2, 4, 8), theta_for_m=None):
    """theta_kill sweep at M_pause = inf, then M_pause sweep at the chosen theta (PLAN B4). Same truth and keyed
    draws in every arm (common random numbers). Returns (theta arms, M_pause arms, b2 summaries of theta arms)."""
    arms_t, summ = [], {}
    for th in thetas:
        st = b2_full(n_worlds, seed, theta_kill=th, m_pause=np.inf)
        arms_t.append(b4_metrics(st))
        summ[th] = b2_full_summary(st)
    best = theta_for_m if theta_for_m is not None else choose(arms_t, "theta")
    arms_m = [b4_metrics(b2_full(n_worlds, seed, theta_kill=best, m_pause=m)) for m in m_pauses]
    arms_m.append(next(a for a in arms_t if a["theta"] == best))
    return arms_t, arms_m, summ


def choose(arms, key):
    """Decision rule: most non-historical techs proven by 2060 per project-running polity; ties (within 0.5%)
    go to the lower sunk cost in hard dead ends."""
    top = max(a["proven"] for a in arms)
    near = [a for a in arms if a["proven"] >= top * 0.995]
    return min(near, key=lambda a: a["sunk_dead"])[key]


def cluster_se(d_w, n_w, dev):
    """Cluster-robust SE of a ratio mean sum(d)/sum(n) with clusters (worlds): sqrt(sum (d_w - dev n_w)^2) / N."""
    return np.sqrt(((d_w - dev * n_w) ** 2).sum()) / n_w.sum()


def logit(p):
    p = np.clip(p, 1e-12, 1 - 1e-12)
    return np.log(p / (1 - p))


def decile_table(acc, min_n=1):
    """Group fine p_works bins into deciles of the sample: rows (mean p, observed share, n). Bins with ties are
    kept whole, so heavily tied regions (p ~ 0.99) give fewer, larger groups."""
    sp, sw, n = acc
    cum = np.cumsum(n) / max(n.sum(), 1)
    grp = np.minimum((cum * 10 - 1e-9).astype(int), 9)
    out = []
    for g in range(10):
        m = (grp == g) & (n > 0)
        if n[m].sum() >= min_n:
            out.append([sp[m].sum() / n[m].sum(), sw[m].sum() / n[m].sum(), n[m].sum()])
    return np.array(out).reshape(-1, 3)


def decile_medians(h):
    """Median |err| per decile of cumulative effort from a 2-D (effort bin, err bin) histogram."""
    n_e = h.sum(1)
    cum = np.cumsum(n_e) / n_e.sum()
    grp = np.minimum((cum * 10 - 1e-9).astype(int), 9)
    mids = np.concatenate([[0], (ERR_BINS[1:] + ERR_BINS[:-1]) / 2, [ERR_BINS[-1]]])
    out = []
    for g in np.unique(grp[n_e > 0]):
        col = h[grp == g].sum(0)
        out.append(mids[np.searchsorted(np.cumsum(col), col.sum() / 2)])
    return np.array(out)


def fan_quantiles(fan, qs=(0.1, 0.5, 0.9)):
    """(4 metrics, decades, quantiles) from per-decade histograms; nan where a decade has no samples."""
    out = np.full(fan.shape[:2] + (len(qs),), np.nan)
    for k, bins in enumerate((SIG_BINS, ERR_BINS, SIG_BINS, ERR_BINS)):
        mids = np.concatenate([[bins[0]], (bins[1:] + bins[:-1]) / 2, [bins[-1]]])
        for d in range(fan.shape[1]):
            h = fan[k, d, :len(bins) + 1]
            if h.sum():
                out[k, d] = mids[np.searchsorted(np.cumsum(h) / h.sum(), qs)]
    return out


# ------------------------------------------------------------------ helpers

def basis_push(bb, bv_own, ln_lr, tech_basis):
    """§4.2.8: evidence with ln LR on member j moves its basis by ln(p_j LR + 1 - p_j), p_j = own p before the update.
    Factors of members of the same basis add (members are independent given the basis)."""
    p_j = B.p_works(bv_own)
    with np.errstate(divide="ignore"):
        f = np.logaddexp(np.log(p_j) + ln_lr, np.log1p(-p_j))
    f = np.where(tech_basis >= 0, f, 0.0)
    total = np.stack([f[:, tech_basis == b].sum(1) for b in range(bb[0].shape[1])], 1)
    return B.observe_binary(bb, total + 1e-12)


def basis_science(bb, b_true, tech_basis, sd, rng):
    """Half of each member's science information observes its basis truth (+-1); n members pool to sd/sqrt(n)."""
    n = np.array([(tech_basis == b).sum() for b in range(b_true.shape[1])])
    if not n.any():
        return bb
    y = b_true + sd / np.sqrt(np.maximum(n, 1)) * rng.standard_normal(b_true.shape)
    upd = B.observe(bb, y, sd / np.sqrt(np.maximum(n, 1)))
    return tuple(np.where((n > 0)[None, :, None], x, o) for x, o in zip(upd, bb))
