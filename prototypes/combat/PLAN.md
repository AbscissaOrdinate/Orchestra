# M2(f) — Combat prototype plan

Workstream WS-07 · Spec: `docs/specs/WS-07-combat.md` (Draft v0.1) · Language: Python 3 + NumPy + SciPy (+ matplotlib) · Same conventions as `prototypes/forces/PLAN.md`: one function per kernel step, a leading `trials` axis, PCG64 generators per (scenario, trial batch, purpose), every [D] constant in one params file, helpers at the bottom of each script.

## 1. Goal

Show that both kernels reproduce their closed-form oracles, that the moment-propagation `forecast` is accurate enough for AI use and `matchup_k` calibration, and that outcomes are plausible on historical-style cases, then tune WS-07's [D] constants before the Rust port (P-9).

Exit criteria:
1. Every CBT requirement marked (P) below passes in the prototype.
2. C7 meets the §4.9 accuracy targets for every domain pair, or the pairs that miss are listed for the OQ-C4 fallback.
3. C8 cases fall inside their plausibility bands, with the tuned values written back to spec §6.2 with tags.
4. C10's per-tick estimate is under 10 ms after scaling, or the levers in spec §4.12 are shown to get it there.

## 2. Layout

```
prototypes/combat/
  PLAN.md        this file
  fixtures.py    reproduces every [V: computed] value cited in the spec (run first)
  params.py      every [D] constant in spec §3.3, §4, §6 (salvo era, ground, terrain, detection, reach, macro)
  content.py     fixture munition, threat and target classes; pk, legal, K; hand-made UnitCombatViews per WS-11 §6.4 preset
  sampler.py     Draw (NumPy RNG) and Moments (μ, σ², clipped-normal) samplers with one interface
  salvo.py       fire plan, allocation, aim, M-9 exposure, soft, area, point, damage, termination (spec §4.4)
  ground.py      Lanchester sub-rounds, suppression, acquisition time, frontage, break (spec §4.5)
  generator.py   cells, postures, detection draws, evasion, reach (spec §4.2) on a toy map and Sol slice
  control.py     withdrawal, capture, flip (spec §4.7)
  macro.py       reduced form and fronts (spec §4.10)
  scenarios.py   C1–C10
  run_batch.py   CLI: python run_batch.py C7 --cases 2000 --trials 2000 --seed 1 --out out/C7.npz
  report.py      plots plus a pass/fail table
```

`salvo.py` and `ground.py` take a sampler argument, so the stochastic kernel and `forecast` are the same code (spec §4.9). That is the property the Rust port must keep.

## 3. Scenarios

| ID | Scenario | Pass criterion (spec ID) |
|---|---|---|
| C1 | **Armstrong oracle.** Salvo §10 degenerate config, 200k trials | Survivors mean 0.512, SD 0.723, P(wipe) 0.556 ± 0.01 (CBT-030, P); forecast 0.5178 ± 0.001 (CBT-071, P) |
| C2 | **Salvo properties.** First strike vs simultaneous vs second; saturation sweep over salvo size; κ ∈ {2, 5, 20, ∞}; layer order; M-9 exposure with AShM at 0; lots `best_first`/`oldest_first`; conservation | CBT-031–038 (P) |
| C3 | **Hooks.** s, r, y, x varied one at a time on a destroyer, a strike squadron and an armored brigade | CBT-010–012 (P): each factor moves only its §3.3 parameter |
| C4 | **Ground oracles.** Square and linear law; hard/soft reduction; EW isolation | CBT-040–043 (P) |
| C5 | **Ground mechanics.** Frontage sweep; suppression; terrain and crossing π; salvo support before the ground phase; κ_ground spread at 3 vs 3 brigades | CBT-044–048 (P) |
| C6 | **Generator statistics** on a toy map (6 land regions, 3 sea zones) and a Sol slice (LEO, MEO, GEO, LLO) | Detection and subsurface contact frequencies (CBT-023, 024, P); posture table (CBT-022); reach bands (CBT-025); space reach and Δv (CBT-026); evasion (CBT-027); report monthly submarine contact rates under ASW coverage 0–5 |
| C7 | **Forecast vs Monte Carlo.** Latin hypercube over preset compositions per domain pair (sea–sea, air–sea, air–air, air–land AD, land–land, space–space): ≥ 2,000 cases × 2,000 trials | |loss-share error| ≤ 0.05 and |p_win error| ≤ 0.10 in ≥ 90% of cases per pair (CBT-073, P); p_win symmetry (CBT-074, P). Report where moment propagation fails (near break thresholds, small salvos) and which pairs need the OQ-C4 fallback. Hand the forecast to M2(e) F8 |
| C8 | **Historical-style sanity cases** (outcome bands, not reproductions) | See §4 |
| C9 | **Macro reduced form.** Fixture and front advance; a mixed war where high-fidelity units are tracked in one cell and reduced-form elsewhere | CBT-080, 081 (P); no unit counted in both |
| C10 | **Performance estimate.** Draw counts and NumPy timings for the §4.12 reference load, with and without shooter pooling | Draw count and stream count per tick; projected Rust time at 50–100 ns per draw ≤ 10 ms (CBT-092 input) |

## 4. Historical-style cases (C8)

Each case is a fixture built from WS-11 §6.4 preset analogues with era content, run at 10⁴ trials. The bands are deliberately wide: the point is to catch a kernel or parameter set that is wrong by a factor, not to fit history. Facts below are [R] (recalled) unless a source is added when the case is built.

| Case | Setup | Plausibility band [D] |
|---|---|---|
| Falklands-style AShM strike (E2) | 2 strike aircraft with 1 AShM each vs a 2-destroyer picket with E2 area and point layers and chaff; no AEW | P(≥ 1 ship hit) in 0.3–0.8; a hit on a ~4,000 t ship is a mission kill or worse in ≥ 50% of hits (checks the cube-root staying power, WS-11 §7 item 6) |
| Coral Sea-style carrier duel (E1) | Two carrier groups, one wins the detection contest | First striker's mean loss < second's in ≥ 80% of seeds; adding a third carrier to the side that strikes second doesn't reverse that on average (Armstrong 2014) |
| Moskva-style undetected strike (E3) | 2 coastal AShM vs one cruiser with degraded readiness (r = 0.5) and distracted sensors (low σ) | P(hit) > 0.5 when the shooter wins first strike; < 0.2 when the cruiser's layers are at r = 1 and it isn't surprised |
| Red Sea-style saturation (E4) | 10–20 mixed drones and AShM per month vs 2–4 escorts with deep magazines, over 6 ticks | Leakers ≈ 0 below channel capacity; interceptor stock falls monthly; reload at base needed within the run (the magazine-depth lesson) |
| Kursk-style armored defense (E1) | Attacking armored and mechanized brigades vs a prepared defense on Plains with artillery | Attacker loses more than defender per tick; artillery accounts for a large share of attacker losses (heterogeneous K split, Lanchester §2) |
| Ardennes-style breakthrough with air (E1) | Attacker with local superiority, then defender air sorties from tick 2 | Without air, attacker advances (control flips) within 1–3 ticks; with air, attacker losses rise and flips slow (Fricker: sorties matter) |

## 5. Not covered yet

- WS-06 war and settlement logic: scripted in `wars.ron`-style stubs.
- Imperfect BDA, area-fire salvo, theater-band layer reach beyond the cell (OQ-C5): out of the prototype.
- Rust performance is measured in M6 (CBT-092); C10 only projects it.
