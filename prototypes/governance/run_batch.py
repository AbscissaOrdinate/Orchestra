"""Run one scenario and save its summary: python run_batch.py S1|...|S16 [--runs N] [--seed S] [--variant lit|cand]
S13–S16 run on the coupled M2(a) economy; --variant cand turns on the G-36 trend-adjusted income gap (FINDINGS §G)."""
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
    S10=lambda a: dict(  # v0.5 G-16: concession and gradualism (hegemonic party -> parliamentary republic)
        medium=S.s10_concession(n=a.runs or 200, seed=a.seed), high=S.s10_concession(n=a.runs or 200, seed=a.seed, band="High"),
        high_3=S.s10_concession(n=a.runs or 200, seed=a.seed, band="High", steps=3),
        shock=S.s10_concession(n=a.runs or 200, seed=a.seed, L_shock=0.2),
        forced_1=S.s10_concession(n=a.runs or 400, seed=a.seed, force=True),
        forced_3=S.s10_concession(n=a.runs or 400, seed=a.seed, force=True, steps=3),
        forced_1_linear=S.s10_concession(n=a.runs or 400, seed=a.seed, force=True, P=dict(D_g=1e9))),
    S11=lambda a: S.s11_federal(n=a.runs or 200, seed=a.seed),
    S12=lambda a: S.s12_cohesion(n=a.runs or 200, seed=a.seed, P=VAR[a.variant]),
    S13=lambda a: S.s13_crisis(n=a.runs or 200, seed=a.seed, P=VAR[a.variant]),
    S14=lambda a: S.s14_depression(n=a.runs or 200, seed=a.seed, P=VAR[a.variant]),
    S15=lambda a: S.s15_trade(n=a.runs or 200, seed=a.seed, P=VAR[a.variant]),
    S16=lambda a: S.s16_boom(n=a.runs or 200, seed=a.seed, P=VAR[a.variant]),
)
VAR = dict(lit={}, cand=dict(gap_trend=True))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario", choices=RUN)
    ap.add_argument("--runs", type=int, default=0)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--variant", choices=VAR, default="lit")
    a = ap.parse_args()
    out = pathlib.Path(__file__).parent / "out"; out.mkdir(exist_ok=True)
    res = RUN[a.scenario](a)
    tag = f"{a.scenario}_s{a.seed}" + ("" if a.variant == "lit" else f"_{a.variant}")
    pickle.dump(res, open(out / f"{tag}.pkl", "wb"))
    print("saved", out / f"{tag}.pkl")
