"""M2(b) scenarios B1 (truth), B2-lite (belief calibration and convergence), B3 (growth). Each returns a dict."""
import numpy as np
import belief as B
import projects as PR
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
        worst = -1.0
        for j in range(len(edges) + 1):
            sel = bins == j
            if sel.sum() < min_n:
                continue
            d = np.where(sel, W - Pw, 0.0)
            dev = d.sum() / sel.sum()
            se = d.sum(1).std() * np.sqrt(d.shape[0]) / sel.sum()
            worst = max(worst, abs(dev) - max(k * se, floor))
        out[st] = worst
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
