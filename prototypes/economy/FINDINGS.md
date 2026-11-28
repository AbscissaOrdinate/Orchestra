# M2(a) findings (WS-03 economy prototype)

Status: P1 done (2026-11-28). 21 acceptance tests pass (`python -m pytest -q`). Spec write-backs were applied in WS-03 v0.6 (same PR).

| Phase | Scope | Result |
|---|---|---|
| P1 | `panel.py` (household panel, marginals, group rebuild, tax engine), `wealth_groups.py` (five-group stock-flow), `demography.py` (cohort component, Brass/Preston, TFR) | ECO-040, 042, 043, 044, 045, 048, 049, 080, 081, 082, 083, 140, 141, 142, 143 (6 channels), 147 pass |
| P2–P5 | Closed economy, distribution/planning/beliefs, multi-polity, batch criteria | Not started |

Deferred from P1 by design: ECO-041 (labor-marginal laws of motion need the P2 economy), ECO-143's pension *augmented* criterion and the social-housing → homeownership dynamic (P3), ECO-144–146 (P5 calibration runs).

## Findings and spec write-backs

| ID | Finding | Change (WS-03 v0.6) |
|---|---|---|
| F-1 | §3.9's Preston curve `e_max − (e_max − e_min)(y/y_ref)^(−k)` falls below e_min for y < y_ref, and to −∞ as y → 0. | `e0 = e_min + (e_max − e_min)(1 − (1 + y/y_ref)^(−k_e))`: concave, bounded, monotone. |
| F-2 | The v0.2 calibration script used a midpoint grid, which under-counts the heavy tail. At its fitted values the exact top-10% share is 0.698, not 0.689. | Exact antiderivative fits. US: σ_w 1.891, α_w 1.484, p0 0.332, giving top 0.1% 15.3% (data 15.0%) and the other three shares exact. Algeria: σ_w 1.240, α_w 1.566, p0 0.314. |
| F-3 | The panel's capital income used a flat 5% while the wealth dynamics use group portfolio returns. Unifying them on group returns helps (returns rise with wealth: 1.8% for B50 to 7.6% for T01). With a plausible labor tail (α_L ≥ 1.5 [R]) the fit also needs the equity return to include retained earnings (r_E = 9%, DINA-style [R]). | Converged joint fit: σ_L 0.744, α_L 1.501 (at the floor), ρ_LW 0.303 → SCF log RMSE **0.188**, income top 10/1 = 0.458/0.202. **OQ-E7 closed:** group-level heterogeneous returns are enough for ECO-049; per-household returns are not needed. Remaining misfit: the 40–90th income percentiles are too wealthy and the top decile not wealthy enough (5.46× vs 6.23× the mean). |
| F-4 | Panel design. (a) Oversample by wealth *group* (fixed counts per group) instead of by score: group membership and group means are then exact (ECO-142), and the top 0.1% gets its own block. (b) Oversample the labor tail within each group (60/25/15% of each group's households in the labor-score ranges p0–90/p90–99/p99–100). (c) Exact cell integrals from closed-form antiderivatives instead of quadrature. (d) With the refit labor tail (α_L 1.5), 8,192 households give 12.5% bin error and ±0.008 on the top-1% share against a 524k reference. 32,768 gives 2.1% / ±0.003 / 2.8% on the top-bracket base. | H = **32,768**. Error budget: bin wealth ≤ 5%, top-1% income ≤ 0.005, top-bracket base ≤ 3%. Calibrate on a 131k panel, not the game panel, to avoid fitting sampling noise. ECO-040's bin tolerance is ± the largest household weight, not ±1/H. Korobov generator a = 2207. |
| F-5 | Rebuilding the marginal from five group means with linear (B50) and geometric (M40) pieces distorts the top (chained tail exponents 0.99 and 4.6 from smooth data). | B50 and M40 share one lognormal body (two means fix σ and the median), with a linear net-debt/zero segment below p0 and chained Pareto segments above p90. When the groups come from the 3-parameter marginal, σ and α are recovered exactly. |
| F-6 | Mobility as a *downward dilution* flux (∝ the upper group's wealth) piles wealth into B50 (37% share after 150 years). Rank exchange moves wealth in proportion to the *gap* between neighbouring means. | `Mob` = diffusion across each boundary, `F_b = μ_b·pop_upper·(W_upper − W_lower)`. μ = (0.003, 0.01, 0.05, 0.10) gives a 23–26-year half-life (ECO-147). Speed and top levels trade off, so P5 must raise top-group accumulation (Gabaix et al. type dependence) to reach US top-0.1% levels. |
| F-7 | Leverage with deductibility *raises* B50 wealth in the group model, because cheap leveraged housing has positive carry. The Netherlands mechanism (interest-only, high-LTV norms) works through lost amortization saving. Separately, without house-price growth ownership loses wealth (rent yield < mortgage rate); in the full model q_H is endogenous, and the P1 stub sets house prices to track income. | `s_g` gains `− β_lev·(lev_mult − 1)` on B50/M40 (β_lev = 0.06 [D]). Drop `s_y·ln(Yd_g/Yd)`: it double-counts the rank effect already in `s0`. |
| F-8 | ECO-143 repression criterion: with modern portfolio shares (U9 and M40 both 30% bonds), a −3 pp real bond return lowers M40's share but raises U9's slightly as M40 falls. | Criterion narrowed to M40. The 1955 portfolios (more bonds at the top) belong in the archetype content (P5). |
| F-9 | ECO-141 random-policy bounds hold (top-10% share in [0.30, 0.90], ordering kept, 0 clamp hits over 1,000 runs × 105 years). | None. |

## Stationary shares under the P1 stub (for P5 calibration)

| Top rate | B50 | M40 | U9 | T09 | T01 |
|---|---|---|---|---|---|
| 70% (1955-style) | 0.096 | 0.481 | 0.374 | 0.042 | 0.007 |
| 28% (1980s) | 0.057 | 0.373 | 0.427 | 0.119 | 0.025 |

Both are too compressed at the top against data (US top 0.1% ≈ 15%, 2026 DFA). The stub has a flat labor profile and no estate tax or offshore channel. P5 calibrates `s0`, the top returns and μ jointly against ECO-144 (US/UK paths) and ECO-145 (NL/BE).
