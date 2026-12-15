# M2(c) results — governance & factions prototype

Spec: WS-04 Draft v0.4 (v0.5 rerun below) with the prototype changes in `FINDINGS.md` (G-0–G-25). Constants: `params.py` (tuned values are marked). Stub economy: `stubs.py`, except the coupled section, which uses the M2(a) economy (`econ_m2a.py`). 1,260 monthly ticks (1955–2060) unless stated.

Reproduce: `python run_batch.py S1 --seed 1` (and S2…S9 with seeds 2…9), `python macro_cal.py`, then `python report.py > out/tables.md` and `pytest -q`. A full S1 batch (2,000 runs × 1,260 ticks) takes about 12 CPU-minutes.

## v0.8 rerun (2026-12-10; spec WS-04 v0.8, POAM #291 = #464; findings G-35–G-43)

Code: WS-04 v0.8 in `gov.py` (see FINDINGS §G for what each switch reproduces). Defaults: the spec's v0.8 constants, m₀ = 0.716, and the G-35 no-confidence stabilizer; the G-36 candidate (`gap_trend`) is off. Batches: `run_v08.sh` (4 processes, ≈ 1.7 h wall; coupled S13–S16 at ≈ 25 ms per run-tick, stub S1 ≈ 0.2 ms). Full tables: `out/tables.md`; GOV-108 orderings: `out/v08_batches.json` (read by `test_gov.gov_108_s12_s16_orderings`). The coupled S2 at 800 runs (G-30) was not rerun (≈ 6 CPU-hours); the stub S2 was.

**For the PT-0.1 harness (#465):** `gov.gate_preview(g, orders)` previews a list of orders (`dict(set={instrument: value}, kind=None|'supplemental')`) without changing state: per order `code` (Allowed, Unconstitutional, Veto, NoPoliticalCapital, InvalidTarget), `inst` (the blocking institution), `pc_cost` (with the veto multiplier), `vetoes` {institution: signed margin m_i}, `margin_faction` and `stake` (ΔV_i, with `stake_parts`), `ethics` {axis: slack}, `dA` (each faction's projected approval change). `gov.enact(g, orders)` applies the allowed ones. Notifications: `g.notes` maps each `gov.*` kind to an (R,) bool flag for the last tick; agenda and blocs: `g.top`, `g.agenda_C`, `g.agenda_O`, `g.blab`, `g.Q_C`, `g.M`, `g.N_eff`, `g.negmaj`, `g.divided`, `g.rent_claim`.

### S1 baseline

| Preset | Years | Coup attempts / yr | Success | Revolutions / yr | Mean duration (yr) | Elections lost | Still in start preset 2060 |
|---|---|---|---|---|---|---|---|
| `parliamentary_republic` | 21601 | 0.10% ✓ | 0.50 ✓ | 0.08% ✓ | 1662 ✓ | 0.15 | 0.94 |
| `presidential_republic` | 22010 | 0.15% ✓ | 0.47 ✓ | 0.08% ✓ | 1158 ✓ | 0.09 | 0.95 |
| `constitutional_monarchy` | 20197 | 0.09% ✓ | 0.63 ✓ | 0.10% ✓ | 1683 ✓ | 0.09 | 0.94 |
| `absolute_monarchy` | 18656 | 0.54% ✗ | 0.43 ✓ | 0.08% ✗ | 415 ✗ | 0.00 | 0.78 |
| `single_party` | 34584 | 0.88% ✓ | 0.64 ✓ | 0.98% ✗ | 79 ✗ | 0.00 | 0.82 |
| `personalist` | 15337 | 1.37% ✓ | 0.41 ✓ | 0.17% ✗ | 158 ✗ | 0.00 | 0.52 |
| `military_junta` | 28013 | 9.66% ✓ | 0.41 ✓ | 0.21% ✗ | 13 ✓ | 0.00 | 0.29 |
| `hegemonic_party` | 15981 | 0.77% ✓ | 0.56 ✓ | 0.13% ✓ | 208 ✗ | 0.23 | 0.61 |
| `oligarchic_republic` | 15299 | 0.80% ✗ | 0.54 ✓ | 0.27% ✓ | 182 ✗ | 0.21 | 0.58 |
| `theocracy` | 17130 | 1.21% ✓ | 0.62 ✓ | 0.25% ✓ | 111 ✗ | 0.00 | 0.60 |
| `semi_presidential` | 20176 | 0.11% ✓ | 0.48 ✓ | 0.07% ✓ | 1834 ✓ | 0.08 | 0.94 |

Boundedness: all finite = True; run-months with R > 0.9 = 0.000; K pinned at 1 = 0.000; runs with any faction pinned |A| > 0.99 for > 120 ticks = 0.000. 200 runs per start preset, seed 1.

### S1 v0.8 statistics

| Preset | Q_C | M | N_eff | Negative majority (share of months) | No-confidence / yr |
|---|---|---|---|---|---|
| `parliamentary_republic` | 0.80 | 1.00 | 1.32 | 0.006 | 0.014 |
| `presidential_republic` | 0.80 | 1.00 | 1.26 | 0.047 | 0.000 |
| `constitutional_monarchy` | 0.80 | 0.99 | 1.06 | 0.006 | 0.011 |
| `absolute_monarchy` | 0.87 | 0.99 | 1.41 | 0.010 | 0.000 |
| `single_party` | 0.93 | 1.05 | 1.52 | 0.031 | 0.000 |
| `personalist` | 0.90 | 0.99 | 1.75 | 0.012 | 0.000 |
| `military_junta` | 0.90 | 1.02 | 1.48 | 0.044 | 0.000 |
| `hegemonic_party` | 0.91 | 0.97 | 1.41 | 0.022 | 0.000 |
| `oligarchic_republic` | 0.88 | 0.98 | 1.33 | 0.020 | 0.052 |
| `theocracy` | 0.92 | 1.00 | 1.22 | 0.017 | 0.000 |
| `semi_presidential` | 0.80 | 1.00 | 1.23 | 0.044 | 0.000 |

Mean M over the batch 0.999 (m₀ = 0.716); largest |ideal| over every run and tick 1.000. Notifications per polity-year: `gov.unrest` 0.007, `gov.legitimacy` 0.013, `gov.coup_risk` 0.040, `gov.revolution_risk` 0.025, `gov.coalition` 0.063, `gov.budget_blocked` 0.000, `gov.election` 0.120, `gov.succession` 0.051, `gov.coup` 0.021, `gov.revolution` 0.004, `gov.extrication` 0.005, `gov.regime_changed` 0.013, `gov.reform` 0.000, `gov.faction_activated` 0.010, `gov.coalition_fragile` 0.087, `gov.opposition_mobilized` 0.000, `gov.no_confidence` 0.007, `gov.floor_crossing` 0.015, `gov.institution_resists` 0.000, `gov.demand` 0.315

### S2 fiscal squeeze

| Arm | Regime | Turnover (5 yr) | Irregular exit | Coup attempt | Election lost | Peak unrest | Min legitimacy | Budgets blocked / yr |
|---|---|---|---|---|---|---|---|---|
| a_cut_spending | `oligarchic_republic` | 0.695 ± 0.033 | 0.120 ± 0.023 | 0.115 | 0.625 | 0.190 | 0.411 | 0.399 |
| a_cut_spending | `parliamentary_republic` | 0.660 ± 0.033 | 0.010 ± 0.007 | 0.025 | 0.660 | 0.064 | 0.699 | 0.389 |
| b_progressive_tax | `oligarchic_republic` | 0.770 ± 0.030 | 0.115 ± 0.023 | 0.120 | 0.710 | 0.169 | 0.405 | 0.858 |
| b_progressive_tax | `parliamentary_republic` | 0.505 ± 0.035 | 0.010 ± 0.007 | 0.020 | 0.505 | 0.054 | 0.700 | 0.172 |
| c_cut_rents | `oligarchic_republic` | 0.445 ± 0.035 | 0.075 ± 0.019 | 0.080 | 0.405 | 0.120 | 0.424 | 0.129 |
| c_cut_rents | `parliamentary_republic` | 0.385 ± 0.034 | 0.010 ± 0.007 | 0.010 | 0.380 | 0.043 | 0.722 | 0.032 |
| none | `oligarchic_republic` | 0.390 ± 0.034 | 0.050 ± 0.015 | 0.060 | 0.355 | 0.105 | 0.431 | 0.000 |
| none | `parliamentary_republic` | 0.265 ± 0.031 | 0.005 ± 0.005 | 0.005 | 0.265 | 0.036 | 0.730 | 0.000 |

### S11 federal overlay

| Federal preset | Coup attempts / yr | Revolutions / yr | Still in preset 2060 |
|---|---|---|---|
| `parliamentary_republic_federal` | 0.10% | 0.04% | 0.94 |
| `presidential_republic_federal` | 0.13% | 0.07% | 0.93 |

| Reform (θ_r 0.35, 1 veto) | Unitary ratified | Federal ratified |
|---|---|---|
| power | 0.925 | 0.925 |
| universal | 0.740 | 0.815 |

### S12 cohesion sweep (stub, Q forced)

| Preset | Rate / yr | Q = 0.0 | Q = 0.25 | Q = 0.5 | Q = 0.75 | Q = 1.0 |
|---|---|---|---|---|---|---|
| `oligarchic_republic` | departure | 0.5855 ± 0.0667 | 0.3117 ± 0.0408 | 0.1951 ± 0.0327 | 0.1427 ± 0.0230 | 0.1196 ± 0.0184 |
| `oligarchic_republic` | revolution | 0.0035 ± 0.0007 | 0.0036 ± 0.0007 | 0.0035 ± 0.0007 | 0.0036 ± 0.0007 | 0.0039 ± 0.0007 |
| `oligarchic_republic` | no_confidence | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.1715 ± 0.0089 | 0.1711 ± 0.0088 | 0.1705 ± 0.0090 |
| `parliamentary_republic` | departure | 0.3990 ± 0.0394 | 0.2256 ± 0.0259 | 0.1258 ± 0.0174 | 0.0976 ± 0.0150 | 0.0798 ± 0.0137 |
| `parliamentary_republic` | revolution | 0.0013 ± 0.0004 | 0.0013 ± 0.0004 | 0.0011 ± 0.0004 | 0.0013 ± 0.0004 | 0.0010 ± 0.0003 |
| `parliamentary_republic` | no_confidence | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0771 ± 0.0056 | 0.0790 ± 0.0059 | 0.0774 ± 0.0060 |
| `single_party` | departure | 0.1284 ± 0.0137 | 0.0989 ± 0.0127 | 0.0941 ± 0.0142 | 0.1027 ± 0.0167 | 0.1046 ± 0.0189 |
| `single_party` | revolution | 0.0025 ± 0.0006 | 0.0030 ± 0.0007 | 0.0036 ± 0.0007 | 0.0053 ± 0.0009 | 0.0068 ± 0.0010 |
| `single_party` | no_confidence | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 |

### S3 selectorate (GOV-035 at K = 0.05 still holds: rents win for single party, personalist and junta; public goods for the democracies)

| Franchise (S_share) | ρ = 0.01 | ρ = 0.02 | ρ = 0.05 | ρ = 0.1 | ρ = 0.2 | ρ = 0.35 | ρ = 0.5 | ρ = 0.7 |
|---|---|---|---|---|---|---|---|---|
| officers (0.007) | +0.27 | +0.52 | +1.35 R | +1.81 R | +1.91 R | +1.52 R | +1.01 R | +0.30 |
| bins (0.100) | +2.16 R | +2.23 R | +1.73 R | +1.01 R | +0.29 | -0.14 | -0.35 | -0.52 |
| universal (1.000) | +0.80 | +0.11 | -0.54 | -4.53 | -0.96 | -1.03 | -1.06 | -1.07 |

Cells: survival-support gain from +0.1% of GDP as rents ÷ gain from +0.1% of GDP as public spending; R = rents win.

| Preset | Rents ÷ public at K = 0.05 | at preset K | Spec GOV-035 expects |
|---|---|---|---|
| `parliamentary_republic` | -0.69 | -0.81 | public |
| `presidential_republic` | -0.71 | -0.49 | public |
| `constitutional_monarchy` | -0.65 | -0.68 | public |
| `absolute_monarchy` | +0.52 | +0.99 | rents |
| `single_party` | +2.51 | +2.25 | rents |
| `personalist` | +3.77 | +2.08 | rents |
| `military_junta` | +3.53 | +1.55 | rents |
| `hegemonic_party` | -0.37 | -0.61 | — |
| `oligarchic_republic` | -0.33 | -2.68 | rents |
| `theocracy` | -0.35 | -0.40 | — |
| `semi_presidential` | -0.71 | -0.71 | — |

### S13–S16 and the GOV-108 orderings

Effect sizes and the ordering verdicts are summarized in FINDINGS §G.1; the per-arm tables (both variants) and the full ordering table are in `out/tables.md`.


## Coupled to M2(a) (2026-11-29; POAM #63, #84; findings G-30–G-34)

S2 and S5 rerun with the M2(a) P3 economy in place of the stub (`econ_m2a.py`; archetype A, panel coupled, P1 wealth defaults per POAM #57), plus a G-24 inflation-incidence check and a 1955–2060 boundedness run on two presets. Governance constants unchanged (v0.5). Reproduce: `python run_coupled.py --seed 2` (≈ 60 min on 2 cores), `python run_coupled.py --s2-only --runs 600 --seed 12` (≈ 70 min), then `python coupled_report.py`. Cost: ≈ 0.09 CPU-s per run-year, most of it the annual panel rebuild.

**Verdicts.** S2 pass test (irregular exits, G-21): **met** in every arm at 800 runs per regime (+4.2, +3.4, +3.1 SE); at 200 runs it was +2.0, +1.75, +1.75 SE because coupled base rates are 3–5× lower (G-30). Turnover (reported only): the oligarchy now loses office more often than the democracy in arm (a) (0.43 vs. 0.29), with no clear gap in (b) and (c). S5 (PLAN): top-faction clout doesn't rise with inequality; revolution counts too small to compare (G-32). G-24: the income-incidence channel carries inflation's bite, so G-24 closes (G-33). Oligarchy baseline rates fall below the elite band on the coupled economy (G-31; retune after M2(a) freezes).

#### S2 fiscal squeeze, coupled (seed 2, 200 runs per regime + seed 12, 600 runs)

| Arm | Regime | Turnover (5 yr) | Irregular exit | Coup attempt | Election lost | Peak unrest | Min legitimacy | Budgets blocked / yr |
|---|---|---|---|---|---|---|---|---|
| a_cut_spending | `oligarchic_republic` | 0.431 ± 0.018 | 0.025 ± 0.006 | 0.039 | 0.411 | 0.103 | 0.446 | 0.119 |
| a_cut_spending | `parliamentary_republic` | 0.291 ± 0.016 | 0.001 ± 0.001 | 0.005 | 0.290 | 0.043 | 0.713 | 0.013 |
| b_progressive_tax | `oligarchic_republic` | 0.292 ± 0.016 | 0.018 ± 0.005 | 0.030 | 0.276 | 0.048 | 0.455 | 0.109 |
| b_progressive_tax | `parliamentary_republic` | 0.264 ± 0.016 | 0.001 ± 0.001 | 0.005 | 0.264 | 0.037 | 0.702 | 0.007 |
| c_cut_rents | `oligarchic_republic` | 0.191 ± 0.014 | 0.015 ± 0.004 | 0.028 | 0.177 | 0.055 | 0.455 | 0.046 |
| c_cut_rents | `parliamentary_republic` | 0.211 ± 0.014 | 0.001 ± 0.001 | 0.005 | 0.211 | 0.036 | 0.710 | 0.005 |
| none | `oligarchic_republic` | 0.215 ± 0.029 | 0.010 ± 0.007 | 0.035 | 0.210 | 0.053 | 0.458 | 0.000 |
| none | `parliamentary_republic` | 0.100 ± 0.021 | 0.000 ± 0.000 | 0.005 | 0.100 | 0.033 | 0.724 | 0.000 |

| Arm | Irregular-exit gap (oligarchy − democracy) / SE | Turnover gap (democracy − oligarchy) / SE |
|---|---|---|
| a_cut_spending | +4.2 | -5.9 |
| b_progressive_tax | +3.4 | -1.3 |
| c_cut_rents | +3.1 | +1.0 |

#### S5 inequality drift, coupled (seed 5, 100 runs per regime, 1955–2005)

| Regime | Run | Top-10% income share 2005 | Top-10% wealth share 2005 | Gini (disposable) | Top/bottom-half income | Top-faction clout 1955 → 2005 | Labor A | Rural A | Revolutions / yr | Irregular exit (50 yr) |
|---|---|---|---|---|---|---|---|---|---|---|
| `oligarchic_republic` | drift | 0.510 | 0.721 | 0.548 | 9.9 → 14.8 | 0.417 → 0.360 | -0.14 | +0.28 | 0.08% | 0.12 |
| `oligarchic_republic` | flat | 0.457 | 0.719 | 0.469 | 9.9 → 10.0 | 0.417 → 0.379 | -0.16 | +0.06 | 0.02% | 0.11 |
| `parliamentary_republic` | drift | 0.511 | 0.722 | 0.549 | 8.0 → 12.5 | 0.143 → 0.203 | +0.59 | +0.62 | 0.02% | 0.02 |
| `parliamentary_republic` | flat | 0.458 | 0.720 | 0.470 | 8.0 → 8.6 | 0.143 → 0.202 | +0.57 | +0.44 | 0.00% | 0.01 |

#### G-24 recheck: inflation incidence (seed 55, 100 runs per regime, cost push 1970–79)

| Regime | Run | Mean inflation | Creditor A (Industrialists, Landowners) | Debtor A (Labor, Rural) | Mean unrest | Coup attempts / yr | Incumbent lost an election |
|---|---|---|---|---|---|---|---|
| `oligarchic_republic` | incidence | 12.1% | +0.028 | -0.057 | 0.036 | 1.20% | 0.84 |
| `oligarchic_republic` | no_incidence | 12.1% | +0.202 | -0.064 | 0.034 | 0.80% | 0.56 |
| `oligarchic_republic` | no_shock | 2.0% | +0.276 | +0.048 | 0.016 | 0.60% | 0.28 |
| `parliamentary_republic` | incidence | 12.0% | -0.246 | +0.468 | 0.027 | 0.00% | 0.88 |
| `parliamentary_republic` | no_incidence | 12.0% | -0.192 | +0.456 | 0.028 | 0.00% | 0.38 |
| `parliamentary_republic` | no_shock | 1.9% | -0.100 | +0.534 | 0.017 | 0.00% | 0.14 |

#### 1955–2060 boundedness, coupled (seed 101, 50 runs per preset)

| Preset | Finite | Coup attempts / yr | Revolutions / yr | Run-months R > 0.9 | Runs pinned > 120 ticks | Still in start preset 2060 |
|---|---|---|---|---|---|---|
| `oligarchic_republic` | True | 0.71% | 0.04% | 0.000 | 0.00 | 0.70 |
| `parliamentary_republic` | True | 0.06% | 0.02% | 0.000 | 0.00 | 0.98 |

S5 drift: top bracket 54.7% → 20% and ECO-041 skill bias 0 → 1 over 1955–2000 [D]; flat: neither. The inflation runs add `cost_push` 0.015 [D] to the M2(a) cost-shock state each month of 1970–79 (≈ 12% inflation); "no_incidence" zeroes `inflation_loss` in the keys; the last column is the share of runs whose incumbent lost an election in the decade.

## v0.5 rerun (2026-11-28; spec WS-04 v0.5, findings G-26–G-29)

Supersedes the S1, S1-robustness and S4 tables below, which are the v0.4 runs. The other sections are unchanged: G-13 and G-16 don't touch them. `macro_offsets.json` is refit.

### S1 baseline (seed 1, v0.5)

Democracy rates are for runs that start in the preset (G-29). All rates exclude transition and consolidation months (4580 polity-years, coup attempts 27.9%/yr, 1099 counterswing restorations).

| Preset | Coup attempts / yr | Success | Revolutions / yr | Extrications | Median spell (yr) | Still in start preset 2060 |
|---|---|---|---|---|---|---|
| `parliamentary_republic` | 0.17% ✓ | 0.38 | 0.06% ✓ | 0 | > 105 ✓ | 0.93 |
| `presidential_republic` | 0.23% ✓ | 0.52 | 0.08% ✓ | 0 | > 105 ✓ | 0.92 |
| `constitutional_monarchy` | 0.14% ✓ | 0.50 | 0.06% ✓ | 0 | > 105 ✓ | 0.93 |
| `absolute_monarchy` | 1.56% ✓ | 0.62 | 0.26% ✓ | 0 | 64.4 ✓ | 0.29 |
| `single_party` | 1.23% ✓ | 0.67 | 0.90% ✗ | 0 | 82.2 ✓ | 0.57 |
| `personalist` | 3.30% ✓ | 0.54 | 0.32% ✓ | 0 | 38.2 ✓ | 0.12 |
| `military_junta` | 9.28% ✓ | 0.47 | 0.17% ✗ | 1452 | 9.5 ✓ | 0.49 |
| `hegemonic_party` | 1.16% ✓ | 0.64 | 0.28% ✓ | 0 | 84.1 ✓ | 0.38 |
| `oligarchic_republic` | 1.74% ✓ | 0.74 | 0.54% ✓ | 0 | 52.3 ✓ | 0.16 |
| `theocracy` | 2.78% ✓ | 0.76 | 0.50% ✓ | 0 | 84.2 ✓ | 0.41 |
| `semi_presidential` | 0.22% ✓ | 0.30 | 0.10% ✓ | 0 | > 105 ✓ | 0.93 |

Boundedness: finite = True; run-months with R > 0.9 = 0.000; K pinned = 0.000; runs with |A| > 0.99 for > 120 ticks = 0.002.

| Seed | Coup band | Revolution band | Duration band | Pooled success | Junta median (yr) |
|---|---|---|---|---|---|
| 1 | 11/11 | 9/11 | 11/11 | 0.533 | 9.5 |
| 101 | 11/11 | 8/11 | 11/11 | 0.528 | 10.4 |
| 202 | 11/11 | 8/11 | 11/11 | 0.541 | 9.4 |

Duration bands pass for every preset at every seed. The coup bands pass everywhere. Revolution misses: `single_party` (0.84–0.90%/yr) and `military_junta` (0.15–0.22%/yr), both open since v0.4, and `presidential_republic` at 0.105% and 0.14% on two seeds (band < 0.1%).

### S10 concession and gradualism (hegemonic party → parliamentary republic, seed 10)

| Arm | Runs | D per step | Mean deliberation support | Reached steps (0/1/…) | Ended democratic | Reversed (counterswing) | Any irregular exit |
|---|---|---|---|---|---|---|---|
| medium | 200 | 0.88 | 0.379 | 1.00 / 0.00 | 0.00 | 0.02 | 0.14 |
| high | 200 | 0.88 | 0.470 | 1.00 / 0.00 | 0.00 | 0.00 | 0.02 |
| high_3 | 200 | 0.29 | 0.627 | 0.81 / 0.19 / 0.00 / 0.00 | 0.00 | 0.00 | 0.01 |
| shock | 200 | 0.88 | 0.387 | 1.00 / 0.00 | 0.00 | 0.07 | 0.31 |
| forced_1 | 400 | 0.88 | 0.361 | 0.03 / 0.97 | 0.39 | 0.54 | 0.59 |
| forced_3 | 400 | 0.29 | 0.471 | 0.03 / 0.15 / 0.07 / 0.75 | 0.67 | 0.29 | 0.32 |
| forced_1_linear | 400 | 0.88 | 0.361 | 0.03 / 0.97 | 0.63 | 0.30 | 0.34 |

`forced_*` arms ratify by test override (GOV-078). `forced_1_linear` sets D_g → ∞, which removes the transition shift. The S4 natural oligarchy arms still stall in ≥ 99% of runs. Mean support is the mean over ticks of the active runs' support, so it rises as low-support runs stall; read it comparatively.

### S11 federal overlay (seed 11)

| | Coup attempts / yr | Revolutions / yr | Still in preset 2060 |
|---|---|---|---|
| `parliamentary_republic_federal` | 0.21% | 0.03% | 0.92 |
| `presidential_republic_federal` | 0.23% | 0.09% | 0.90 |

Oligarchic republic, one extra reform veto, θ_r 0.35: weight shift from the oligarchs ratified 0.60 unitary vs. 0.62 federal; universal franchise 0.58 vs. 0.73 (G-28).

## Exit criteria (PLAN §1)

| Criterion | Status |
|---|---|
| Stable over 1955–2060 | **Met.** All values finite in every batch; no run-month with unrest > 0.9; corruption never pinned at 1; faction approval pinned (\|A\| > 0.99 for > 120 ticks) in ≤ 0.3% of runs across three seeds. S8: 1,000 random valid constitutions run with Σc = Σq = 1 to 4·10⁻¹⁶. |
| GOV-035, 044, 057, 058, 063, 076, 092 pass at full batch counts | **Met with revisions.** GOV-035 and GOV-076 pass in the reworded form proposed in G-15 and G-20. The GOV-057 duration bands fail for a structural reason (G-13, test xfail). GOV-057 coup bands: 10 of 10 presets at each of seeds 1, 101 and 202. |
| S2 shows the predicted oligarchy/democracy divergence | **Met** on irregular exits (every arm, > 3 SE). The turnover half of the PLAN criterion fails for two of three arms; G-21 explains why. |
| Tuned defaults written back to spec §4 | **Not yet**, by design: they are proposals in FINDINGS.md for Sean's decision, then WS-04 v0.5 applies them. |

## Plots

- `out/s2_squeeze.png`: irregular exits under the fiscal squeeze, oligarchy vs. democracy, per arm.
- `out/s3_selectorate.png`: rents ÷ public goods across ρ for three selectorate sizes.

## Scenario results

### S1 baseline (seed 1)

| Preset | Years | Coup attempts / yr | Success | Revolutions / yr | Mean duration (yr) | Elections lost | Still in start preset 2060 |
|---|---|---|---|---|---|---|---|
| `parliamentary_republic` | 20236 | 0.16% ✓ | 0.41 ✓ | 0.04% ✓ | 1265 ✓ | 0.73 | 0.92 |
| `presidential_republic` | 20428 | 0.24% ✓ | 0.35 ✗ | 0.06% ✓ | 1075 ✓ | 0.86 | 0.91 |
| `constitutional_monarchy` | 20078 | 0.15% ✓ | 0.47 ✓ | 0.08% ✓ | 1255 ✓ | 0.63 | 0.92 |
| `absolute_monarchy` | 12787 | 1.32% ✓ | 0.68 ✗ | 0.38% ✓ | 93 ✗ | 0.00 | 0.32 |
| `single_party` | 35433 | 1.32% ✓ | 0.69 ✗ | 0.91% ✗ | 67 ✗ | 0.00 | 0.64 |
| `personalist` | 9057 | 3.30% ✓ | 0.51 ✓ | 0.42% ✓ | 51 ✗ | 0.00 | 0.12 |
| `military_junta` | 50756 | 9.35% ✓ | 0.48 ✓ | 0.19% ✗ | 22 ✗ | 0.00 | 0.51 |
| `hegemonic_party` | 13847 | 1.10% ✓ | 0.62 ✓ | 0.30% ✓ | 117 ✗ | 0.16 | 0.41 |
| `oligarchic_republic` | 10226 | 2.00% ✓ | 0.70 ✗ | 0.47% ✓ | 61 ✗ | 0.50 | 0.17 |
| `theocracy` | 17152 | 2.59% ✓ | 0.72 ✗ | 0.48% ✓ | 46 ✗ | 0.00 | 0.43 |

Boundedness: all finite = True; run-months with R > 0.9 = 0.000; K pinned at 1 = 0.000; runs with any faction pinned |A| > 0.99 for > 120 ticks = 0.002. 200 runs per start preset, seed 1.

### S2 fiscal squeeze

| Arm | Regime | Turnover (5 yr) | Irregular exit | Coup attempt | Election lost | Peak unrest | Min legitimacy | Budgets blocked / yr |
|---|---|---|---|---|---|---|---|---|
| a_cut_spending | `oligarchic_republic` | 0.720 ± 0.032 | 0.085 ± 0.020 | 0.085 | 0.675 | 0.177 | 0.422 | 0.431 |
| a_cut_spending | `parliamentary_republic` | 0.795 ± 0.029 | 0.000 ± 0.000 | 0.005 | 0.795 | 0.078 | 0.625 | 0.247 |
| b_progressive_tax | `oligarchic_republic` | 0.795 ± 0.029 | 0.095 ± 0.021 | 0.105 | 0.745 | 0.161 | 0.421 | 0.981 |
| b_progressive_tax | `parliamentary_republic` | 0.790 ± 0.029 | 0.005 ± 0.005 | 0.010 | 0.790 | 0.073 | 0.611 | 0.322 |
| c_cut_rents | `oligarchic_republic` | 0.505 ± 0.035 | 0.055 ± 0.016 | 0.065 | 0.470 | 0.123 | 0.435 | 0.221 |
| c_cut_rents | `parliamentary_republic` | 0.655 ± 0.034 | 0.000 ± 0.000 | 0.005 | 0.655 | 0.067 | 0.644 | 0.165 |
| none | `oligarchic_republic` | 0.405 ± 0.035 | 0.030 ± 0.012 | 0.055 | 0.395 | 0.102 | 0.444 | 0.000 |
| none | `parliamentary_republic` | 0.515 ± 0.035 | 0.000 ± 0.000 | 0.005 | 0.515 | 0.053 | 0.667 | 0.000 |

### S3 selectorate

| Franchise (S_share) | ρ = 0.01 | ρ = 0.02 | ρ = 0.05 | ρ = 0.1 | ρ = 0.2 | ρ = 0.35 | ρ = 0.5 | ρ = 0.7 |
|---|---|---|---|---|---|---|---|---|
| officers (0.007) | +0.25 | +0.50 | +1.30 R | +1.80 R | +1.89 R | +1.50 R | +1.00 | +0.28 |
| bins (0.100) | +2.15 R | +2.23 R | +1.70 R | +0.99 | +0.26 | -0.16 | -0.37 | -0.53 |
| universal (1.000) | +0.95 | +0.28 | -0.37 | -0.63 | -0.78 | -0.84 | -0.91 | -0.89 |

Cells: survival-support gain from +0.1% of GDP as rents ÷ gain from +0.1% of GDP as public spending; R = rents win.

| Preset | Rents ÷ public at K = 0.05 | at preset K | Spec GOV-035 expects |
|---|---|---|---|
| `parliamentary_republic` | -0.58 | -0.58 | public |
| `presidential_republic` | -0.60 | -0.59 | public |
| `constitutional_monarchy` | -0.58 | -0.39 | public |
| `absolute_monarchy` | +0.88 | +0.73 | rents |
| `single_party` | +6.23 | +2.25 | rents |
| `personalist` | +9.89 | +1.32 | rents |
| `military_junta` | +3.43 | +1.67 | rents |
| `hegemonic_party` | -0.15 | -0.24 | — |
| `oligarchic_republic` | -0.05 | -2.10 | rents |
| `theocracy` | -0.08 | -0.11 | — |

### S4 reform

| Case | Vetoing institutions | Reform | D | Ratified | Vetoed | Stalled | Decree | Median months to ratify | Irregular exit in window |
|---|---|---|---|---|---|---|---|---|---|
| natural | 0 | bins14 | 0.20 | 0.000 | 0.000 | 1.000 | 0.000 | — | 0.195 |
| natural | 0 | universal | 0.90 | 0.000 | 0.000 | 1.000 | 0.000 | — | 0.200 |
| natural | 1 | bins14 | 0.20 | 0.000 | 0.000 | 1.000 | 0.000 | — | 0.195 |
| natural | 1 | universal | 0.90 | 0.000 | 0.000 | 1.000 | 0.000 | — | 0.200 |
| natural | 2 | bins14 | 0.20 | 0.000 | 0.000 | 1.000 | 0.000 | — | 0.195 |
| natural | 2 | universal | 0.90 | 0.000 | 0.000 | 1.000 | 0.000 | — | 0.200 |
| natural | 3 | bins14 | 0.20 | 0.000 | 0.000 | 1.000 | 0.000 | — | 0.195 |
| natural | 3 | universal | 0.90 | 0.000 | 0.000 | 1.000 | 0.000 | — | 0.200 |
| low_threshold | 0 | bins14 | 0.20 | 0.920 | 0.000 | 0.080 | 0.000 | 18 | 0.205 |
| low_threshold | 0 | power | 0.30 | 0.900 | 0.000 | 0.100 | 0.000 | 27 | 0.230 |
| low_threshold | 0 | universal | 0.90 | 0.805 | 0.000 | 0.195 | 0.000 | 74 | 0.230 |
| low_threshold | 0 | both | 1.20 | 0.090 | 0.000 | 0.320 | 0.000 | 174 | 0.190 |
| low_threshold | 1 | bins14 | 0.20 | 0.850 | 0.070 | 0.080 | 0.000 | 18 | 0.200 |
| low_threshold | 1 | power | 0.30 | 0.725 | 0.175 | 0.100 | 0.000 | 27 | 0.210 |
| low_threshold | 1 | universal | 0.90 | 0.745 | 0.060 | 0.195 | 0.000 | 74 | 0.225 |
| low_threshold | 1 | both | 1.20 | 0.015 | 0.075 | 0.320 | 0.000 | 172 | 0.190 |
| low_threshold | 2 | bins14 | 0.20 | 0.850 | 0.070 | 0.080 | 0.000 | 18 | 0.200 |
| low_threshold | 2 | power | 0.30 | 0.680 | 0.220 | 0.100 | 0.000 | 27 | 0.210 |
| low_threshold | 2 | universal | 0.90 | 0.745 | 0.060 | 0.195 | 0.000 | 74 | 0.225 |
| low_threshold | 2 | both | 1.20 | 0.000 | 0.090 | 0.320 | 0.000 | — | 0.190 |
| low_threshold | 3 | bins14 | 0.20 | 0.850 | 0.070 | 0.080 | 0.000 | 18 | 0.200 |
| low_threshold | 3 | power | 0.30 | 0.680 | 0.220 | 0.100 | 0.000 | 27 | 0.210 |
| low_threshold | 3 | universal | 0.90 | 0.745 | 0.060 | 0.195 | 0.000 | 74 | 0.225 |
| low_threshold | 3 | both | 1.20 | 0.000 | 0.090 | 0.320 | 0.000 | — | 0.190 |
| decree | 0 | power | 0.30 | 0.900 | 0.000 | 0.100 | 0.000 | 27 | 0.230 |
| decree | 1 | power | 0.30 | 0.725 | 0.000 | 0.100 | 0.175 | 27 | 0.245 |
| decree | 2 | power | 0.30 | 0.680 | 0.000 | 0.100 | 0.220 | 27 | 0.250 |
| decree | 3 | power | 0.30 | 0.680 | 0.000 | 0.100 | 0.220 | 27 | 0.250 |

### S6 war

| Regime | Coup attempt (war → peace) | Coup success | Election lost | Mean legitimacy |
|---|---|---|---|---|
| `military_junta` | 0.635 vs 0.445 | 0.515 vs 0.295 | 0.000 vs 0.000 | 0.475 vs 0.500 |
| `parliamentary_republic` | 0.015 vs 0.005 | 0.010 vs 0.005 | 0.810 vs 0.490 | 0.678 vs 0.708 |
| `single_party` | 0.065 vs 0.010 | 0.055 vs 0.010 | 0.000 vs 0.000 | 0.586 vs 0.589 |

### S7 macro tier

| Preset | Coup attempts / yr, high fidelity | macro (fit seed) | macro (validation seed) | Revolutions / yr high → macro (val.) |
|---|---|---|---|---|
| `parliamentary_republic` | 0.16% | 0.17% | 0.19% | 0.04% → 0.07% |
| `presidential_republic` | 0.24% | 0.23% | 0.25% | 0.06% → 0.09% |
| `constitutional_monarchy` | 0.15% | 0.14% | 0.13% | 0.08% → 0.09% |
| `absolute_monarchy` | 1.32% | 1.32% | 1.24% | 0.38% → 0.38% |
| `single_party` | 1.32% | 1.32% | 1.27% | 0.91% → 0.75% |
| `personalist` | 3.30% | 3.32% | 3.58% | 0.42% → 0.29% |
| `military_junta` | 9.35% | 10.44% | 10.82% | 0.19% → 0.22% |
| `hegemonic_party` | 1.10% | 1.10% | 1.05% | 0.30% → 0.22% |
| `oligarchic_republic` | 2.00% | 2.02% | 2.33% | 0.47% → 0.49% |
| `theocracy` | 2.59% | 2.60% | 2.63% | 0.48% → 0.49% |

### S9 institutions and programs

- Budget block rate on random ±1%-of-GDP proposals: `parliamentary_republic` 0.101, `presidential_republic` 0.249
- GOV-063 acceptance with 0–3 budget-vetoing institutions: 0.997, 0.650, 0.488, 0.385
- Junta security weight: 0.25: coup attempts 9.69%/yr, coup share of irregular exits 0.91 (1142 coups, 118 revolutions); 0.45: coup attempts 11.19%/yr, coup share of irregular exits 0.88 (1440 coups, 191 revolutions)
- Spoils ramp: largest monthly fall in K 0.0101 (bound 1/τ_K = 0.0278); K at the 20-year peak 0.683; 10 years after the target returns to 0: K 0.369 vs floor 0.358
- Unity after 36 months (single party): press free intensity 0: L 0.548, R 0.142; press free intensity 3: L 0.582, R 0.125; press censored intensity 0: L 0.555, R 0.161; press censored intensity 3: L 0.673, R 0.100


### S1 robustness (three seeds)

| Seed (runs/preset) | Coup rates in band | Revolution rates in band | Coup success in band | Pooled success | Runs with pinned approval |
|---|---|---|---|---|---|
| 1 (200) | 10/10 | 8/10 (single_party, military_junta out) | 5/10 | 0.526 | 0.0015 |
| 101 (100) | 10/10 | 7/10 (presidential_republic, single_party, military_junta out) | 5/10 | 0.527 | 0.0030 |
| 202 (100) | 10/10 | 8/10 (single_party, military_junta out) | 4/10 | 0.530 | 0.0010 |

### S8 random constitutions

1000 random valid `Institutions` (weights Dirichlet, ρ ∈ [0.01, 1], θ ∈ [0.3, 0.8], random franchise, succession, vetoes, laws and instruments), 120 ticks each: all finite = True; max |Σ_f c_f − 1| = 4.4e-16; max |Σ_f q_fi − 1| = 4.4e-16; max share of run-months with R > 0.9 = 0.000.

### S5 inequality drift (stub: top-decile wealth share 0.30 → 0.55 over 1955–2000)

| Regime | Top-faction clout 1955 | 2005: drift vs flat | Revolutions / yr | Labor approval |
|---|---|---|---|---|
| `oligarchic_republic` | 0.592 | 0.604 vs 0.602 | 0.32% vs 0.32% | -0.63 |
| `parliamentary_republic` | 0.182 | 0.209 vs 0.208 | 0.02% vs 0.02% | +0.41 |

The stub changes wealth only, so inequality barely moves power (G-24); the income channel waits for the coupled run with M2(a).

## Requirement coverage (`test_gov.py`: 31 tests on 2026-11-29, 30 pass, `gov_092` needs the S1 pickle (see Limitations); 27 passed in v0.5)

| Requirement | Test | Result |
|---|---|---|
| GOV-009 (v0.5) | `gov_009_federal_overlay` (weights, veto, Territorial control to 1e-12) | pass |
| GOV-046 (v0.5) | `gov_046_extrication` (target, no same-tick coup or revolution, transition set, presets without the field never exit) | pass |
| GOV-057 durations (v0.5) | `gov_057_duration_bands` (Kaplan–Meier median, no longer xfail) | pass |
| GOV-073 (v0.5) | `gov_073_convex_transition_and_consolidation` | pass |
| GOV-077 (v0.5) | `gov_077_strength_raises_reform_support` | pass |
| GOV-078 (v0.5) | `gov_078_gradual_safer_than_rapid` (> 3 SE) | pass |
| GOV-003 | `gov_003_random_constitutions_playable` (300 random constitutions) | pass |
| GOV-007 | `gov_007_clout_two_pass` (c = (1 − W_exec)·c⁻ + W_exec·q_exec to 1e-12) | pass |
| GOV-011 | `gov_011_membership_conserves_headcount` | pass |
| GOV-033 | `gov_033_rents_dilute_with_W` (linear form) | pass |
| GOV-034 | `gov_034_loyalty_secures_one_minus_rho` | pass |
| GOV-035 (revised, G-15) | `gov_035_selectorate_tradeoff_small_W` | pass |
| GOV-044 | `gov_044_unhappier_electorates_remove_incumbents` (3 approval levels, > 3 SE apart) | pass |
| GOV-052 | `gov_052_corruption_floor_pace` | pass |
| GOV-053 | `gov_053_coup_logit_formula`, `gov_053_hazard_frequency_matches_probability` | pass |
| GOV-056 | `gov_056_coup_trap_one_logit_per_two_coups` | pass |
| GOV-057 | coup bands, pooled success: pass; duration bands: **xfail (G-13)** | partial |
| GOV-058 | `gov_058_bounded` | pass |
| GOV-059 | `gov_059_one_irregular_change_per_tick` (logits forced to +10) | pass |
| GOV-063 | `gov_063_more_vetoes_fewer_accepted` | pass |
| GOV-067 | `gov_067_unity_media_amplifies` | pass |
| GOV-076 (revised, G-20) | `gov_076_reform_success_falls_with_vetoes_and_distance` | pass |
| GOV-091 | `gov_091_promotion_shift_conserves_sigma` (< 1e-6) | pass |
| GOV-092 | `gov_092_macro_matches_high_fidelity` (validation seed 7002, ×1.5) | pass |
| S2 headline | `s2_oligarchy_has_more_irregular_exits_under_squeeze` | pass |
| S2 headline, coupled (2026-11-29, G-30) | `s2_coupled_oligarchy_has_more_irregular_exits` (800 runs per regime, from the pickles) | pass |
| WS-03 §2.4 contract (coupled) | `m2a_adapter_matches_stub_interface` | pass |
| GOV-095 (coupled) | `gov_095_coupled_run_deterministic` (120 ticks, all recorded arrays) | pass |
| G-24 / G-33 inflation channel (no GOV ID yet, #110) | `g24_inflation_incidence_reaches_keys` | pass |

Not exercised by the prototype: lobbies (GOV-080/081), ethics gating (GOV-061), discretion band (GOV-066), service-faction activation thresholds (GOV-012), WS-08a start mapping (GOV-089), and the exact-sum breakdown plumbing (Rust port).

## Limitations

- The economy is a stub for S1, S3, S4 and S6–S11. S2 and S5 have been rerun coupled to M2(a) (section above); the bands were tuned on the stub and need a retune once M2(a) freezes (G-31).
- `gov_092_macro_matches_high_fidelity` needs `out/S1_s1.pkl` (git-ignored). In a fresh clone the fixture falls back to a 40-run S1 batch and the ×1.5 check fails on sampling noise; run `python run_batch.py S1 --seed 1` first.
- One polity per run, so WS-06 effects (lobbies, alignment) are off; war burden is scripted (S6).
- The neutral player script only re-forms coalitions; it never reforms institutions, so duration bands reflect irregular exits only (G-13).
