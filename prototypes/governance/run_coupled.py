"""Coupled reruns (POAM #63/#84): S2 and S5 with the M2(a) P3 economy, plus the G-24 inflation-incidence check and a
1955–2060 boundedness run. python run_coupled.py [--runs N] [--procs P]  ->  out/coupled_s{seed}.pkl
The S2 power top-up (G-30): python run_coupled.py --s2-only --runs 600 --seed 12  ->  out/coupled_s2_n600_s12.pkl
(≈ 60 min and ≈ 70 min wall on 2 cores; coupled_report.py pools the two S2 batches)."""
import argparse
import pathlib
import pickle
from multiprocessing import Pool

import numpy as np
import scenarios as S


def task(job):
    name, n, seed = job
    if name.startswith("S2:"):
        arm = name[3:]
        return name, S.s2_squeeze(n=n, seed=seed, arm=arm, squeeze=arm != "none", econ=S.m2a(seed))
    if name == "S5":
        return name, S.s5_coupled(n=n // 2, seed=seed + 3)
    if name == "S5_inflation":
        return name, S.s5_inflation(n=n // 2, seed=seed + 53)
    if name == "S1_long":
        return name, long_run(n // 4, seed + 99)
    raise KeyError(name)


def long_run(n, seed, names=("oligarchic_republic", "parliamentary_republic")):
    """GOV-058 boundedness and crisis rates over 1955–2060 with the coupled economy (2 presets)."""
    import gov as G
    import presets as Pr
    ids = [Pr.PIDX[nm] for nm in names for _ in range(n)]
    g = G.Gov(ids, seed=seed, econ=S.m2a(seed)).run(1260)
    r = g.rec
    out = {}
    for i, nm in enumerate(names):
        sl = slice(i * n, (i + 1) * n)
        inp = (r["pid"][sl] == Pr.PIDX[nm]) & ~r["in_cons"][sl]
        yrs = inp.sum() / 12
        out[nm] = dict(finite=all(np.isfinite(v[sl]).all() for v in r.values() if v.dtype.kind == "f"),
                       coup=(r["coup_att"][sl] & inp).sum() / yrs, rev=(r["rev_att"][sl] & inp).sum() / yrs,
                       R_high=(r["R"][sl] > 0.9).mean(), pin=(g.pin_max[sl] > 120).any(1).mean(),
                       still=(r["pid"][sl, -1] == Pr.PIDX[nm]).mean())
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=200)
    ap.add_argument("--seed", type=int, default=2)
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--s2-only", action="store_true")
    a = ap.parse_args()
    jobs = [(f"S2:{arm}", a.runs, a.seed) for arm in list(S.ARMS) + ([] if a.s2_only else ["none"])]
    if not a.s2_only:
        jobs += [("S5", a.runs, a.seed), ("S5_inflation", a.runs, a.seed), ("S1_long", a.runs, a.seed)]
    jobs.sort(key=lambda j: j[0] != "S5")          # longest first
    with Pool(a.procs) as pool:
        res = dict(pool.imap_unordered(task, jobs))
    out = pathlib.Path(__file__).parent / "out"; out.mkdir(exist_ok=True)
    if a.s2_only:
        res = {k[3:]: v for k, v in res.items()}
    name = f"coupled_s2_n{a.runs}_s{a.seed}.pkl" if a.s2_only else f"coupled_s{a.seed}.pkl"
    pickle.dump(res, open(out / name, "wb"))
    print("saved", out / name)
