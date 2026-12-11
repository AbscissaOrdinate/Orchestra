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

### S3 selectorate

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

### S4 reform

| Case | Vetoing institutions | Reform | D | Ratified | Vetoed | Stalled | Decree | Median months to ratify | Irregular exit in window |
|---|---|---|---|---|---|---|---|---|---|
| natural | 0 | bins14 | 0.20 | 0.000 | 0.000 | 1.000 | 0.000 | — | 0.125 |
| natural | 0 | universal | 0.90 | 0.000 | 0.000 | 1.000 | 0.000 | — | 0.125 |
| natural | 1 | bins14 | 0.20 | 0.000 | 0.000 | 1.000 | 0.000 | — | 0.125 |
| natural | 1 | universal | 0.90 | 0.000 | 0.000 | 1.000 | 0.000 | — | 0.125 |
| natural | 2 | bins14 | 0.20 | 0.000 | 0.000 | 1.000 | 0.000 | — | 0.125 |
| natural | 2 | universal | 0.90 | 0.000 | 0.000 | 1.000 | 0.000 | — | 0.125 |
| natural | 3 | bins14 | 0.20 | 0.000 | 0.000 | 1.000 | 0.000 | — | 0.125 |
| natural | 3 | universal | 0.90 | 0.000 | 0.000 | 1.000 | 0.000 | — | 0.125 |
| low_threshold | 0 | bins14 | 0.20 | 0.915 | 0.000 | 0.085 | 0.000 | 21 | 0.155 |
| low_threshold | 0 | power | 0.30 | 0.905 | 0.000 | 0.095 | 0.000 | 32 | 0.170 |
| low_threshold | 0 | universal | 0.90 | 0.800 | 0.000 | 0.200 | 0.000 | 97 | 0.260 |
| low_threshold | 0 | both | 1.20 | 0.000 | 0.000 | 0.970 | 0.000 | — | 0.130 |
| low_threshold | 1 | bins14 | 0.20 | 0.885 | 0.030 | 0.085 | 0.000 | 21 | 0.155 |
| low_threshold | 1 | power | 0.30 | 0.885 | 0.020 | 0.095 | 0.000 | 32 | 0.170 |
| low_threshold | 1 | universal | 0.90 | 0.750 | 0.050 | 0.200 | 0.000 | 97 | 0.255 |
| low_threshold | 1 | both | 1.20 | 0.000 | 0.000 | 0.970 | 0.000 | — | 0.130 |
| low_threshold | 2 | bins14 | 0.20 | 0.880 | 0.035 | 0.085 | 0.000 | 21 | 0.155 |
| low_threshold | 2 | power | 0.30 | 0.575 | 0.330 | 0.095 | 0.000 | 31 | 0.150 |
| low_threshold | 2 | universal | 0.90 | 0.640 | 0.160 | 0.200 | 0.000 | 95 | 0.245 |
| low_threshold | 2 | both | 1.20 | 0.000 | 0.000 | 0.970 | 0.000 | — | 0.130 |
| low_threshold | 3 | bins14 | 0.20 | 0.880 | 0.035 | 0.085 | 0.000 | 21 | 0.155 |
| low_threshold | 3 | power | 0.30 | 0.575 | 0.330 | 0.095 | 0.000 | 31 | 0.150 |
| low_threshold | 3 | universal | 0.90 | 0.475 | 0.325 | 0.200 | 0.000 | 94 | 0.185 |
| low_threshold | 3 | both | 1.20 | 0.000 | 0.000 | 0.970 | 0.000 | — | 0.130 |
| decree | 0 | power | 0.30 | 0.905 | 0.000 | 0.095 | 0.000 | 32 | 0.170 |
| decree | 1 | power | 0.30 | 0.885 | 0.000 | 0.095 | 0.020 | 32 | 0.175 |
| decree | 2 | power | 0.30 | 0.575 | 0.000 | 0.095 | 0.330 | 31 | 0.185 |
| decree | 3 | power | 0.30 | 0.575 | 0.000 | 0.095 | 0.330 | 31 | 0.185 |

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

### S13 crisis vs. recession (lit)

| Arm | Outside share (start → rise) | Outside pairs, relative rise | Radicalization, relative rise | Coalition clout change | N_eff change |
|---|---|---|---|---|---|
| crisis | 1.000 → +0.000 | +0.404% | -0.098% ± 0.328% | -0.0199 | +0.072 ± 0.044 |
| recession | 1.000 → +0.000 | -2.445% | -1.181% ± 0.311% | -0.0128 | -0.023 ± 0.042 |

### S14 Depression persistence (lit)

| Persistence (yr) | Regime age (yr) | Radicalization (horizon) | Peak | Irregular exit | Ideals at drift_cap | Z at horizon |
|---|---|---|---|---|---|---|
| 2 | 5 | 0.0247 ± 0.0004 | 0.0820 | 0.020 | 0.0000 | 0.057 |
| 2 | 50 | 0.0099 ± 0.0003 | 0.0522 | 0.020 | 0.0000 | 0.057 |
| 6 | 5 | 0.0727 ± 0.0009 | 0.1096 | 0.020 | 0.0000 | 0.451 |
| 6 | 50 | 0.0389 ± 0.0007 | 0.0658 | 0.020 | 0.0000 | 0.451 |

### S15 trade shock (lit)

| Arm | Labor away | Urban Masses away | Centrist expected vote change | N_eff change |
|---|---|---|---|---|
| shock | -0.00162 ± 0.00021 | -0.00842 ± 0.00034 | -0.0447 | -0.430 ± 0.044 |
| shock_k2_0 | -0.00045 ± 0.00011 | -0.00296 ± 0.00023 | -0.0450 | -0.155 ± 0.049 |
| control | -0.00095 ± 0.00023 | -0.00205 ± 0.00027 | -0.0253 | -0.274 ± 0.041 |

### S16 boom (lit)

| Arm | Within w (start → change) | N_eff change | Q_C change | Growth at end |
|---|---|---|---|---|
| boom | 0.239 → +0.0122 ± 0.0014 | -0.558 ± 0.040 | +0.0402 ± 0.0021 | 0.046 |
| control | 0.239 → +0.0151 ± 0.0018 | -0.501 ± 0.037 | +0.0409 ± 0.0022 | 0.040 |

### S13 crisis vs. recession (cand)

| Arm | Outside share (start → rise) | Outside pairs, relative rise | Radicalization, relative rise | Coalition clout change | N_eff change |
|---|---|---|---|---|---|
| crisis | 0.999 → +0.000 | +1.397% | +2.221% ± 0.327% | -0.0142 | +0.389 ± 0.049 |
| recession | 0.999 → +0.000 | +1.086% | -0.201% ± 0.323% | -0.0126 | +0.080 ± 0.044 |

### S14 Depression persistence (cand)

| Persistence (yr) | Regime age (yr) | Radicalization (horizon) | Peak | Irregular exit | Ideals at drift_cap | Z at horizon |
|---|---|---|---|---|---|---|
| 2 | 5 | 0.0556 ± 0.0005 | 0.1148 | 0.020 | 0.0000 | 0.057 |
| 2 | 50 | 0.0273 ± 0.0004 | 0.0736 | 0.020 | 0.0000 | 0.057 |
| 6 | 5 | 0.1549 ± 0.0008 | 0.1785 | 0.020 | 0.0000 | 0.451 |
| 6 | 50 | 0.0880 ± 0.0010 | 0.1126 | 0.020 | 0.0000 | 0.451 |

### S15 trade shock (cand)

| Arm | Labor away | Urban Masses away | Centrist expected vote change | N_eff change |
|---|---|---|---|---|
| shock | +0.00148 ± 0.00024 | -0.00017 ± 0.00010 | -0.0464 | +0.245 ± 0.050 |
| shock_k2_0 | -0.00045 ± 0.00011 | -0.00296 ± 0.00023 | -0.0450 | -0.155 ± 0.049 |
| control | -0.00019 ± 0.00013 | -0.00043 ± 0.00014 | -0.0279 | +0.013 ± 0.039 |

### S16 boom (cand)

| Arm | Within w (start → change) | N_eff change | Q_C change | Growth at end |
|---|---|---|---|---|
| boom | 0.240 → +0.0090 ± 0.0016 | -0.084 ± 0.043 | +0.0280 ± 0.0023 | 0.046 |
| control | 0.240 → +0.0133 ± 0.0021 | -0.100 ± 0.045 | +0.0278 ± 0.0025 | 0.040 |

### GOV-108 orderings (> 3 SE)

| Ordering | a | b | z | Pass | Required (approved spec) | Finding |
|---|---|---|---|---|---|---|
| S12 parliamentary_republic: departures fall with Q (Q 0 > Q 1) | +0.39900 | +0.07975 | +7.7 | ✓ | yes |  |
| S12 parliamentary_republic: no-confidence rises with Q (Q 1 > Q 0) | +0.07737 | +0.00000 | +12.8 | ✓ | yes |  |
| S12 oligarchic_republic: departures fall with Q (Q 0 > Q 1) | +0.58550 | +0.11962 | +6.7 | ✓ | yes |  |
| S12 oligarchic_republic: no-confidence rises with Q (Q 1 > Q 0) | +0.17050 | +0.00000 | +19.0 | ✓ | yes |  |
| S12 single_party: revolutions rise with Q (Q 1 > Q 0) | +0.00675 | +0.00250 | +3.6 | ✓ | yes |  |
| S12 parliamentary_republic: departure monotone over all 5 Q levels (largest adjacent reversal, z) | -0.87790 | +3.00000 | -0.9 | ✓ | yes |  |
| S12 oligarchic_republic: departure monotone over all 5 Q levels (largest adjacent reversal, z) | -0.78575 | +3.00000 | -0.8 | ✓ | yes |  |
| S12 parliamentary_republic: no_confidence monotone over all 5 Q levels (largest adjacent reversal, z) | +0.19161 | +3.00000 | +0.2 | ✓ | yes |  |
| S12 oligarchic_republic: no_confidence monotone over all 5 Q levels (largest adjacent reversal, z) | +0.04987 | +3.00000 | +0.0 | ✓ | yes |  |
| S12 single_party: revolution monotone over all 5 Q levels (largest adjacent reversal, z) | -0.54745 | +3.00000 | -0.5 | ✓ | yes |  |
| S13 lit: crisis radicalizes more than recession | -0.00098 | -0.01181 | +2.4 | ✗ | yes | G-36 |
| S13 lit: crisis raises N_eff more than recession | +0.07192 | -0.02319 | +1.6 | ✗ | yes | G-36 |
| S13 lit: coalition clout shrinks more in the crisis | -0.01994 | -0.01283 | +1.4 | ✗ | no |  |
| S13 lit: recession < ⅓ of the crisis rise | -0.01181 | -0.00033 | +nan | ✗ | yes | G-36 |
| S13 lit: crisis rise in the 15–60% band | -0.00098 | +0.15000 | +nan | ✗ | no | G-37 |
| S14 lit: radicalization 6 yr > 2 yr at age 5 | +0.07273 | +0.02469 | +50.9 | ✓ | yes |  |
| S14 lit: radicalization 6 yr > 2 yr at age 50 | +0.03892 | +0.00995 | +39.1 | ✓ | yes |  |
| S14 lit: radicalization age 5 > age 50 at 2 yr | +0.02469 | +0.00995 | +30.3 | ✓ | yes |  |
| S14 lit: radicalization age 5 > age 50 at 6 yr | +0.07273 | +0.03892 | +30.8 | ✓ | yes |  |
| S14 lit: irregular exits young > old | +0.02000 | +0.02000 | +0.0 | ✗ | no | power |
| S14 lit: drift_cap binds (share of ideals at the cap) | +0.00000 | +0.00000 | +nan | ✓ | no |  |
| S15 lit: Labor moves away (shock > control) | -0.00162 | -0.00095 | -2.1 | ✗ | yes | G-36 |
| S15 lit: Urban Masses move away (shock > control) | -0.00842 | -0.00205 | -14.5 | ✗ | yes | G-36 |
| S15 lit: centrist coalition members lose expected vote | -0.04473 | -0.02525 | +4.2 | ✓ | yes | G-36 |
| S15 lit: N_eff rises (shock > control) | -0.42974 | -0.27439 | -2.6 | ✗ | yes | G-36 |
| S15 lit: the Labor effect needs k₂ (shock > shock with k₂ = 0) | -0.00162 | -0.00045 | -4.8 | ✗ | yes | G-36 |
| S16 lit: ideals converge (within-w share rises) | +0.01218 | +0.00000 | +9.0 | ✓ | yes | G-36 |
| S16 lit: N_eff falls | +0.00000 | -0.55839 | +13.8 | ✓ | yes | G-36 |
| S16 lit: Q_C rises | +0.04016 | +0.00000 | +18.8 | ✓ | yes | G-36 |
| S16 lit: boom converges more than control | +0.01218 | +0.01509 | -1.3 | ✗ | no | G-36 |
| S13 cand: crisis radicalizes more than recession | +0.02221 | -0.00201 | +5.3 | ✓ | no |  |
| S13 cand: crisis raises N_eff more than recession | +0.38934 | +0.07986 | +4.7 | ✓ | no |  |
| S13 cand: coalition clout shrinks more in the crisis | -0.01421 | -0.01261 | +0.3 | ✗ | no |  |
| S13 cand: recession < ⅓ of the crisis rise | -0.00201 | +0.00740 | +nan | ✓ | no |  |
| S13 cand: crisis rise in the 15–60% band | +0.02221 | +0.15000 | +nan | ✗ | no | G-37 |
| S14 cand: radicalization 6 yr > 2 yr at age 5 | +0.15491 | +0.05556 | +102.6 | ✓ | no |  |
| S14 cand: radicalization 6 yr > 2 yr at age 50 | +0.08799 | +0.02730 | +55.5 | ✓ | no |  |
| S14 cand: radicalization age 5 > age 50 at 2 yr | +0.05556 | +0.02730 | +42.3 | ✓ | no |  |
| S14 cand: radicalization age 5 > age 50 at 6 yr | +0.15491 | +0.08799 | +51.5 | ✓ | no |  |
| S14 cand: irregular exits young > old | +0.02000 | +0.02000 | +0.0 | ✗ | no | power |
| S14 cand: drift_cap binds (share of ideals at the cap) | +0.00000 | +0.00000 | +nan | ✓ | no |  |
| S15 cand: Labor moves away (shock > control) | +0.00148 | -0.00019 | +6.1 | ✓ | no |  |
| S15 cand: Urban Masses move away (shock > control) | -0.00017 | -0.00043 | +1.5 | ✗ | no | G-43 |
| S15 cand: centrist coalition members lose expected vote | -0.04640 | -0.02795 | +3.9 | ✓ | no |  |
| S15 cand: N_eff rises (shock > control) | +0.24508 | +0.01282 | +3.6 | ✓ | no |  |
| S15 cand: the Labor effect needs k₂ (shock > shock with k₂ = 0) | +0.00148 | -0.00045 | +7.3 | ✓ | no |  |
| S16 cand: ideals converge (within-w share rises) | +0.00900 | +0.00000 | +5.8 | ✓ | no |  |
| S16 cand: N_eff falls | +0.00000 | -0.08366 | +2.0 | ✗ | no |  |
| S16 cand: Q_C rises | +0.02797 | +0.00000 | +12.0 | ✓ | no |  |
| S16 cand: boom converges more than control | +0.00900 | +0.01327 | -1.6 | ✗ | no | G-36 |
