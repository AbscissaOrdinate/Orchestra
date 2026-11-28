### S1 baseline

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

