"""G-18: fit per-preset macro intercepts (coup logit, revolution logit, coup success) to the high-fidelity S1 rates.
python macro_cal.py  -> out/macro_offsets.json (fit seed 7001; validate with test_gov.gov_092 on seed 7002)."""
import json
import pathlib
import pickle
import numpy as np
import presets as Pr
import scenarios as S

OUT = pathlib.Path(__file__).parent / "out"


def fit(s1_stats, n=200, seed=7001, iters=4):
    off = {nm: [0.0, 0.0, max(0.05, min(0.95, s1_stats[nm]["success"]))] for nm in Pr.HIGH_FI}
    for _ in range(iters):
        st = S.s7_macro(n=n, seed=seed, P=dict(macro_offsets={k: tuple(v) for k, v in off.items()}))
        for nm in Pr.HIGH_FI:
            hi_c, lo_c = s1_stats[nm]["coup_rate"], st[nm]["coup_rate"]
            hi_r, lo_r = s1_stats[nm]["rev_rate"], st[nm]["rev_rate"]
            off[nm][0] += np.log(max(hi_c, 1e-4) / max(lo_c, 1e-4))
            off[nm][1] += np.log(max(hi_r, 1e-4) / max(lo_r, 1e-4))
    return {k: tuple(float(x) for x in v) for k, v in off.items()}


def load():
    return {k: tuple(v) for k, v in json.load(open(OUT / "macro_offsets.json")).items()}


if __name__ == "__main__":
    s1 = pickle.load(open(OUT / "S1_s1.pkl", "rb"))
    off = fit(s1["stats"])
    json.dump(off, open(OUT / "macro_offsets.json", "w"), indent=1)
    print(json.dumps(off, indent=1))
