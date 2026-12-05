# M2(e) — Forces prototype plan

Workstream WS-11 · Spec: `docs/specs/WS-11-force-design.md` (Approved v0.5; v0.6 draft adds the contact log, which is not prototyped here) · Language: Python 3 + NumPy (+ matplotlib) · Same conventions as `prototypes/governance/PLAN.md`: one function per stage, a leading `runs` axis, PCG64 generators per (scenario, run, purpose), every [D] constant in one params file.

## 1. Goal

Show that the WS-11 model is **legible, conserved and stable over 1955–2060**, and tune its [D] constants before the Rust port (P-9). This is a model sketch, not a port: no breakdown plumbing and no save format, but the same equations and the same stub interfaces.

Exit criteria:
1. The FRC acceptance fixtures marked (P) below pass in the prototype.
2. Scenarios F1–F8 meet their pass criteria at full batch size.
3. Every parameter in the annex §J.1 tuning table (`docs/specs/full/WS-11-full.md`) has a tuned value (or a confirmed default) written back to spec §4 with its tag before the Rust port.

## 2. Layout

```
prototypes/forces/
  PLAN.md        this file
  params.py      every [D] constant in spec §4 (classes, programs, accession bounds, readiness, supply, index, deterrence)
  content.py     fixture designs (hand-made DesignStats per hull class), the spec §6.4 Core tranche (18 template lines / 22 versions, 6 ship templates, 15 elements, 7 classes with `standard` programs, 7 doctrines with ROE defaults); F4 adds 2 Full programs
  stubs.py       WS-03 cohorts/attainment/funded fractions; WS-04 laws; WS-05 deliveries; WS-06 hostility; a toy region graph
  rollup.py      flatten, operators, GroundStats, s = min(e, m), headline scalars, potential index
  manpower.py    pool, accession policy, intake, programs, pipelines, schools, transfers, separation, conscripts, mobilization
  readiness.py   O&S, rationing, readiness, experience, deployment rule
  supply.py      edge capacities, multi-source Dijkstra, y
  strategic.py   S2, deterrence, believed deterrence
  meanfield.py   stand-in deterministic Lanchester-square and Hughes-salvo forecasts (until WS-07 provides P-07-F2)
  scenarios.py   F1–F8
  run_batch.py   CLI: python run_batch.py F2 --runs 200 --seed 1 --out out/F2.npz
  report.py      plots plus a pass/fail table
```

## 3. Stubs

| Stub | Provides | Model |
|---|---|---|
| WS-03 | pool by sex and band, attainment shares (P-03o), wage, unemployment, φ per line | Fixed 1955 pyramid aged by a 1%/yr growth stub; tertiary share 5% → 40% logistic over 1955–2060; φ scripted per scenario |
| WS-04 | conscription regime, term, draft band, women's status, posture law | Scripted per scenario |
| WS-05 | deliveries by design per month; O&S per design; fixture DesignStats | Constant rates per scenario; designs hand-made per §3.6 fields |
| WS-06/07 | `wars`, `control`, `EngagementRecord`s (WS-07 §3.4 schema incl. `s_before`, `withdraw_to`, `captured_by`, `MacroLoss`) | Scripted war months with record streams; `control` flips scripted |

## 4. Scenarios

| ID | Scenario | Pass criterion (spec ID) |
|---|---|---|
| F1 | **Rollup fixtures.** Every Core-tranche preset version (§6.4) × fixture designs; ROE resolution fixture | FRC-003, 010–012, 016, 018, 019, 073 (P): hand tables to 1e-12; ≤ 12 terms per brigade; group → parent → JTF → polity default → doctrine → Engage chain |
| F2 | **Peacetime baseline 1955–2060** (volunteer, standard programs, φ = 1) | Personnel within the pool; per-class conservation (FRC-037, P); O&S 30–50% of defense spend [R band]; readiness in (0.6, 1]; no negative stock |
| F3 | **Specialist shock.** Cut nuclear and aircrew intake to 0 for 3 years, then restore | Nuclear-critical units' m falls toward 0 (FRC-018 softmin manning; FRC-039 merged into it in v0.5); recovery starts exactly at lag after restoration (FRC-033) |
| F4 | **Mobilization surge.** General mobilization in 1970: Core run with `standard` programs only (FRC-036); then a **Full (post-M8)** variant with accelerated / standard / rigorous programs and fixed school seats | Core: officer classes bind first (report), FRC-036. Full variant (FRC-024, 025, not needed for M8): accelerated fields more brigades by +12 months at lower mean q(x); rigorous highest q(x) by +36 months |
| F5 | **Conscription vs. volunteer.** Same budget share, three regimes | Conscription: larger force and reserve pool, lower x, more labor withdrawn (to the WS-03 stub); conscripts never in non-`conscript_ok` classes (FRC-032) |
| F6 | **Underfunding and deployment.** φ_os = 0.6 for 5 years; half the force in Patrol | Readiness follows FRC-041 time constants; deployed units don't recover (FRC-026); index falls with no substitution from supply (FRC-123) |
| F7 | **Supply and blockade** on the toy graph | FRC-080, 081 fixtures; y saturates at 2 without adding to the index |
| F8 | **Index calibration.** Latin hypercube over Core-tranche preset compositions (§6.4); p_win from WS-07's `forecast` (stand-in until M2(f)) | Least-squares fit of logit(p_win) on ln(I_A/I_B) per domain pair (FRC-124, P-11-C4); residuals by pair; tier round trip conserves I_d (FRC-122) |
| F9 | **Force promotion and R6b.** A macro polity force-promoted for a 3-year war, then demoted; scripted record streams with multi-record units, withdrawals, unit and base captures, base damage | FRC-125 conservation; FRC-053, 054, 061, 065 fixtures; controlled-region passability and supply (FRC-070, 080) |

The deterrence fixture (FRC-101, 102) and softmin sharpness p ∈ {−8, −20, −∞} run once, not batched.

## 5. Dependencies on M2(f)

- WS-07 is approved (v1.0.1): `forecast`, K and the record schema are specified. F8 uses `prototypes/combat/` once M2(f) delivers `forecast`; until then, a stand-in built from WS-07 §4.9's equations. Its k values are provisional until rerun against M2(f).
- The Falklands-scale check of the cube-root staying-power anchor (spec §7 item 6) waits for the WS-07 salvo prototype.

## 6. Effort

≈ 24–28 h (unchanged; the F4 Full variant is ≈ 2 h and can be dropped): F1 4 h, manpower 6 h, readiness and supply 4 h, strategic 2 h, F9 and R6b 4 h, scenarios and report 6 h.
