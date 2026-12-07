# M2(f) — Combat prototype plan

Workstream WS-07 · Spec: `docs/specs/WS-07-combat.md` (Approved v1.2; last full revision for Approved v1.1) · Language: Python 3 + NumPy + SciPy (+ matplotlib) · Same conventions as `prototypes/forces/PLAN.md`: one function per kernel step, a leading `trials` axis, PCG64 generators per (scenario, trial batch, purpose), every [D] constant in one params file, helpers at the bottom of each script.

## 1. Goal

Show that both kernels reproduce their closed-form oracles, that the moment-propagation `forecast` is accurate enough for AI use and `matchup_k` calibration, and that outcomes are plausible on historical-style cases, then tune WS-07's [D] constants before the Rust port (P-9).

Exit criteria:
1. Every CBT requirement marked (P) below passes in the prototype.
2. C7 meets the §4.9 accuracy targets for every domain pair, or the pairs that miss are listed for the OQ-C4 fallback.
3. C8 cases fall inside their plausibility bands, with the tuned values written back to spec §6.2 with tags.
4. C10's per-tick estimate is under 10 ms after scaling, or the levers in spec §4.12 are shown to get it there.
5. C11 outcomes fall inside the open-source wargame bands (§4.2), or each miss is explained and either a parameter is retuned or the gap is recorded as a known model limitation in spec §9.

## 2. Layout

```
prototypes/combat/
  PLAN.md        this file
  fixtures.py    reproduces every [V: computed] value cited in the spec (run first); region sizes come from `content/maps/earth/regions.ron` `area_km2` (WLD-039, spec §4.2.9), not a Voronoi estimate; re-run 2026-12-07: 44 / 26 / 62 regions at n = 1 / 2 / 3
  params.py      every [D] constant in spec §3.3, §4, §6 (salvo era, ground, terrain, detection, reach, macro)
  content.py     fixture munition, threat and target classes; pk, legal, K; hand-made UnitCombatViews per WS-11 §6.4 preset
  sampler.py     Draw (NumPy RNG) and Moments (μ, σ², clipped-normal) samplers with one interface
  salvo.py       fire plan, allocation, aim, M-9 exposure, soft, area, point, damage, termination (spec §4.4)
  ground.py      Lanchester sub-rounds, suppression, acquisition time, frontage, break (spec §4.5)
  generator.py   cells, postures, detection draws, contact groups, surprise, evasion, reach (spec §4.2) on a toy map and Sol slice
  control.py     withdrawal, capture, flip (spec §4.7)
  macro.py       force promotion stub and reduced form (spec §4.10)
  cases/         C8 and C11 case files (order-of-battle analogues built from WS-11 §6.4 presets; test fixtures only, never setting content, ADR-0003)
  scenarios.py   C1–C11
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
| C6 | **Generator statistics** on a toy map (6 land regions, 3 sea zones) and a Sol slice (LEO, MEO, GEO, LLO) | Detection and subsurface contact frequencies (CBT-023, 024, P); posture table (CBT-022); reach bands (CBT-025); space reach and Δv (CBT-026); evasion (CBT-027); surprise (CBT-019, P); contact groups and formation-pooled layers (CBT-029, P); subgrid sizing, positions, distance and horizon coverage, theater overlay (CBT-015–018, P); report monthly submarine contact rates under ASW coverage 0–5, and engagements per sea zone vs. formations present. **ROE cases (v1.1, POAM #174):** evasion frequency vs. speed ratio and detection, with initiators always able to withhold and fixed or Garrison targets never evading (CBT-027); withdrawal vs. `withdraw_below`, ground through `withdraw_to`, others in place, never capture (CBT-065); and a **Core-doctrine patrol check**: with the WS-11 §6.4 default `evade_below` 0.3 for Patrol, Recon and Transit, run Patrol groups against the §6.4 presets over 1955–2060 mixes and report the share of hostile-pair ticks that still produce an engagement, failing the check if Patrol groups become unengageable (share below 0.5 of the no-ROE baseline) [D] |
| C7 | **Forecast vs Monte Carlo.** Latin hypercube over preset compositions per domain pair (sea–sea, air–sea, air–air, air–land AD, land–land, space–space): ≥ 2,000 cases × 2,000 trials | |loss-share error| ≤ 0.05 and |p_win error| ≤ 0.10 in ≥ 90% of cases per pair (CBT-073, P); p_win symmetry (CBT-074, P). Report where moment propagation fails (near break thresholds, small salvos) and which pairs need the OQ-C4 fallback. Hand the forecast to M2(e) F8 |
| C8 | **Historical-style sanity cases** (outcome bands, not reproductions) | See §4 |
| C9 | **Macro tier.** Reduced-form fixture and front advance; force promotion of a macro polity in contact, with the cap at 4 and overflow to the reduced form; tracked-vs-reduced outcome comparison for the same matchup | CBT-080–083 (P); no unit counted in both; report how far the reduced form's loss fractions sit from the promoted kernels' for the same forces (feeds λ_d) |
| C11 | **Open-source wargame comparisons** (CSIS, RAND) | See §4.2 |
| C10 | **Performance estimate.** Draw counts and NumPy timings for the §4.12 reference load, with and without shooter pooling | Draw count and stream count per tick; projected Rust time at 50–100 ns per draw ≤ 10 ms (CBT-092 input); P1 includes the ROE decision forecasts (`combat_view_as_seen` rollups for the evasion rule and the withdrawal check) in the draw and time budget |

## 4. Validation cases

### 4.1 Historical-style cases (C8)

Each case is a fixture built from WS-11 §6.4 preset analogues with era content, run at 10⁴ trials. The bands are deliberately wide: the point is to catch a kernel or parameter set that is wrong by a factor, not to fit history. Facts below are [R] (recalled) unless a source is added when the case is built.

| Case | Setup | Plausibility band [D] |
|---|---|---|
| Falklands-style AShM strike (E2) | 2 strike aircraft with 1 AShM each vs a 2-destroyer picket with E2 area and point layers and chaff; no AEW | P(≥ 1 ship hit) in 0.3–0.8; a hit on a ~4,000 t ship is a mission kill or worse in ≥ 50% of hits (checks the cube-root staying power, WS-11 §7 item 6) |
| Coral Sea-style carrier duel (E1) | Two carrier groups, one wins the detection contest | First striker's mean loss < second's in ≥ 80% of seeds; adding a third carrier to the side that strikes second doesn't reverse that on average (Armstrong 2014) |
| Moskva-style undetected strike (E3) | 2 coastal AShM vs one cruiser with degraded readiness (r = 0.5) and distracted sensors (low σ) | P(hit) > 0.5 when the shooter wins first strike; < 0.2 when the cruiser's layers are at r = 1 and it isn't surprised |
| Red Sea-style saturation (E4) | 10–20 mixed drones and AShM per month vs 2–4 escorts with deep magazines, over 6 ticks | Leakers ≈ 0 below channel capacity; interceptor stock falls monthly; reload at base needed within the run (the magazine-depth lesson) |
| Subgrid sensitivity (E3–E4) | One 3 × 3 sea zone: an escort group defending a convoy in the same sub-cell vs. one sub-cell away, with and without AEW, vs. sea-skimming AShM | Same sub-cell: leakers follow channel capacity; one sub-cell away without AEW: the escorts' area layer engages nothing (horizon); with AEW: engagement restored. Then repeat C11 W2 with L_sub ∈ {300, 400, 500} and report outcome sensitivity |
| Kursk-style armored defense (E1) | Attacking armored and mechanized brigades vs a prepared defense on Plains with artillery | Attacker loses more than defender per tick; artillery accounts for a large share of attacker losses (heterogeneous K split, Lanchester §2) |
| Ardennes-style breakthrough with air (E1) | Attacker with local superiority, then defender air sorties from tick 2 | Without air, attacker advances (control flips) within 1–3 ticks; with air, attacker losses rise and flips slow (Fricker: sorties matter) |

### 4.2 Open-source wargame comparisons (C11)

The published games below are models too, with contested assumptions, so they set outcome bands, not targets. Each case is built from WS-11 preset analogues on the WS-08a map (`region.formosa`, `region.baltic_shore`), at 10³ runs. Facts are [V] with the source in spec §10; bands are [D].

| Case | Published result [V] | Orchestra band [D] |
|---|---|---|
| **W1 Baltic coup de main** (RAND RR-1253, 2016) | Across many games with expert players on both sides, the longest it took Russian forces to reach the outskirts of Tallinn and Riga was 60 hours; press summaries give 36–60 hours | With a 2016-like posture (attacker heavy brigades ≫ defender light forces in `region.baltic_shore`, defender air arriving from tick 1), the attacker flips the region in the war's first tick in ≥ 80% of runs. A stronger forward posture (several more heavy brigades, the RAND report's recommendation [R: about seven brigades, three of them heavy]) drops that below 30%. Checks ground pacing (n_sub, frontage, break) |
| **W2 Formosa invasion** (CSIS *First Battle of the Next War*, 2023; 24 iterations) | In most scenarios the invasion was defeated; an opening bombardment destroyed most of Taiwan's navy and air force in the first hours; the U.S. typically lost two carriers and 10–20 major surface combatants, over about three weeks; in the base case China lost about 155 combat aircraft and 138 ships against U.S. losses of about 270 aircraft and 17 ships | Over 1 tick with `surprise` on: the invader fails to flip `region.formosa` in ≥ 60% of runs; the defender's naval and air units not on alert lose ≥ 50% of strength in round 1; the intervening side's carrier losses have median 1–3; ship and aircraft losses on each side within × 2 of the CSIS base case. Checks surprise, salvo exchange at scale, amphibious π_cross |
| **W3 Magazine depth** (CSIS munitions-use slides to the House Select Committee) | In the game, LRASM stocks were all used in 3–7 days and JASSM-ER ran out at about 30 days | In W2, the intervener's long-range anti-ship class falls below 10% of starting stock within tick 1, and its long-range land-attack class within ≈ 1–2 ticks, without reload. Checks doctrine `want`/`reserve_frac` and the "out of AShM" fallback (CBT-034) |
| **W4 Escalating blockade** (CSIS *Lights Out?*, 2025; 26 iterations) | At higher escalation levels the U.S. lost hundreds of aircraft and dozens of warships, and Chinese losses were also high, often exceeding the American ones | A Blockade-posture case that escalates to full conflict over 6 ticks: each side loses aircraft in the hundreds and ships in the tens; the blockader's losses exceed the intervener's in ≥ 40% of runs |
| **W5 Engagement-scale scorecards** (RAND *U.S.-China Military Scorecard*, 2015) | Ten scorecards at snapshot years 1996, 2003, 2010 and 2017, including Chinese attacks on air bases, anti-surface warfare against carriers and counterspace | Not yet extracted: read chapters 3 (air base attack), 7 (Chinese anti-surface warfare) and 10–11 (counterspace) when C11 is built, reproduce their engagement calculations as kernel fixtures (base strikes against facility staying power and runway repair; carrier-group exposure vs. distance; DA-ASAT against constellations), and set bands then. Its 1996 → 2017 trend is a useful era check: the same matchup should shift toward the attacker as E2 → E4 content changes |

`Confronting Armageddon` (CSIS–MIT, 2024) is out of scope: nuclear use is an event in Orchestra, not modeled exchange.

## 5. Not covered yet

- WS-06 war and settlement logic: scripted in `wars.ron`-style stubs.
- Imperfect BDA, area-fire salvo, theater-band layer reach beyond the cell (OQ-C5): out of the prototype.
- Rust performance is measured in M6 (CBT-092); C10 only projects it.
