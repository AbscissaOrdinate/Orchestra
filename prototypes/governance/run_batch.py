"""Run one scenario and save its summary: python run_batch.py S1|S2|S3|S4|S5|S6|S7|S8|S9 [--runs N] [--seed S]"""
import argparse
import pathlib
import pickle
import scenarios as S

RUN = dict(
    S1=lambda a: S.s1_baseline(n=a.runs or 200, seed=a.seed),
    S2=lambda a: {arm: S.s2_squeeze(n=a.runs or 200, seed=a.seed, arm=arm) for arm in S.ARMS}
    | {"none": S.s2_squeeze(n=a.runs or 200, seed=a.seed, squeeze=False)},
    S3=lambda a: dict(sweep=S.s3_sweep(n=a.runs or 20, seed=a.seed), gov035_lowK=S.gov035(n=a.runs or 40, seed=a.seed, K_level=0.05),
                      gov035_default=S.gov035(n=a.runs or 40, seed=a.seed)),
    S4=lambda a: dict(natural=S.s4_reform(n=a.runs or 200, seed=a.seed, steps=("bins14", "universal")),
                      low_threshold=S.s4_reform(n=a.runs or 200, seed=a.seed, theta_r=0.35),
                      decree=S.s4_reform(n=a.runs or 200, seed=a.seed, theta_r=0.35, steps=("power",), fallback_decree=True)),
    S5=lambda a: S.s5_inequality(n=a.runs or 200, seed=a.seed),
    S6=lambda a: S.s6_war(n=a.runs or 200, seed=a.seed),
    S7=lambda a: S.s7_macro(n=a.runs or 200, seed=a.seed),
    S8=lambda a: S.s8_random(n=a.runs or 1000, seed=a.seed),
    S9=lambda a: dict(blocks=S.s9_budget_blocks(n=a.runs or 200, seed=a.seed), gov063=S.gov063(n=a.runs or 100, seed=a.seed),
                      security=S.s9_security_weight(n=a.runs or 200, seed=a.seed), spoils=S.s9_spoils_ramp(n=a.runs or 100, seed=a.seed),
                      unity=S.s9_unity(n=a.runs or 100, seed=a.seed)),
)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario", choices=RUN)
    ap.add_argument("--runs", type=int, default=0)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    out = pathlib.Path(__file__).parent / "out"; out.mkdir(exist_ok=True)
    res = RUN[a.scenario](a)
    pickle.dump(res, open(out / f"{a.scenario}_s{a.seed}.pkl", "wb"))
    print("saved", out / f"{a.scenario}_s{a.seed}.pkl")
