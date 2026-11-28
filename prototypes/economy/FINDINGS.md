# M2(a) findings (WS-03 economy prototype)

Status: P1 and P2 done (2026-11-28). 61 acceptance tests pass (`python -m pytest -q`, ≈ 10 s). P1 write-backs are in WS-03 v0.6 and P2 write-backs in v0.7. Batch numbers: `results/criteria_p2.md` (`python batch.py`).

| Phase | Scope | Result |
|---|---|---|
| P1 | `panel.py` (household panel, marginals, group rebuild, tax engine), `wealth_groups.py` (five-group stock-flow), `demography.py` (cohort component, Brass/Preston, TFR) | ECO-040, 042, 043, 044, 045, 048, 049, 080, 081, 082, 083, 140, 141, 142, 143 (6 channels), 147 pass |
| P2 | `model.py` (single-polity closed economy: normalized CES, IS gap, Phillips/Taylor/Cagan, budget, financing waterfall, bonds, credibility, bands), `scenarios.py`, `batch.py`, `test_model.py` | ECO-010–017, 020, 021, 023, 030–033, 035, 050–056, 060–067, 133 pass; S00 (A/B/C), S05, S06, S07 meet the revised §6.2 rows |
| P3–P5 | Distribution/panel coupling, planning, beliefs; multi-polity, trade/FX, macro tier; batch calibration | Not started |

Deferred from P2 by design: ECO-022 (needs several polities sharing one world factor, P4), ECO-034 (price controls, P3), ECO-041 (labor-marginal laws of motion need the panel coupling, P3). Deferred from P1 by design: ECO-041 (labor-marginal laws of motion need the P2 economy), ECO-143's pension *augmented* criterion and the social-housing → homeownership dynamic (P3), ECO-144–146 (P5 calibration runs).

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

## P2 findings and spec write-backs (WS-03 v0.7)

| ID | Finding | Change |
|---|---|---|
| F-10 | §3.4's Cagan semi-elasticity a = 4 is in the wrong units. With adaptive expectations, a × (expectation speed ≈ 1/yr) > 1 makes *any* money financing explosive. Cagan's estimates are ~3–8 months [R]. | a = 0.5 years, m0 = 0.08 of GDP → maximum seigniorage `m0/(a·e)` ≈ 5.9% of GDP. |
| F-11 | Purely adaptive expectations never forget, so hyperinflation could not end. | Credible stabilization (mf = 0, CBI ≥ 0.8, primary balance ≥ 0) resets expectation memory toward π* (λ 0.5/month) and raises C_m with a 0.5-yr half-life. S06: ends within 24 months in 100% of runs. |
| F-12 | `β_d·d + tp0` charged 1.8 pp for 60% debt on top of the term premium, giving 8% yields in the 1950s. Laubach's slope is a marginal effect. | Linear term `β_d·(d − d_ref)`, d_ref 0.6. Baseline yields ≈ 6%. |
| F-13 | With d_lim 1.6 and k 0.06/pp, 120% debt already carried a 4% spread (13% yields), so a 4% primary surplus could not stop debt rising. | d_lim 2.2 / 0.9 / 0.6 (advanced/emerging/planned), k 0.04/pp. |
| F-14 | The unbounded inflation drag on technology sends the tech level to 0 under hyperinflation. | Drag at most 10%/yr. |
| F-15 | Nothing bounded the output gap (it reached 1,000× potential). Budgets sized to an inflation-inflated forecast *and* indexed monthly doubled real spending under high inflation. | tanh soft saturation (+12% / −35%); appropriations sized to the year-average price, indexed monthly above 50%/yr. ECO-030's tolerance is 1%. |
| F-16 | Policy-rate smoothing kept rates at hyperinflation levels for months after stabilization (5-year −15% slump). | No smoothing when the target moves > 50 pp. |
| F-17 | S06 onset is set by the financing level, not the memory parameters: 10% of GDP with base money at 8% of GDP means 125% money growth at once (quantity theory) and hyperinflation in ~1.5 years. "2–8 years" implicitly assumed gradual financing. | §6.2: within 1–4 years of the start of financing. |
| F-18 | A zero-CBI government pegging the nominal rate is unstable with adaptive expectations (planned archetype drifted to 24–35% inflation without shocks). | Default `i_gov_pref = r* + π`. |
| F-19 | §3.2's fiscal impulse against last year's *level* counted ordinary spending growth as stimulus. A December base counted the nominal-appropriation sawtooth. Both gave a persistent +1.5% gap in archetype B. | Impulses in GDP shares against last fiscal year's average share. Shocks-off inflation now stays within 0.14 pp of target for A, B and C over 105 years. |
| F-20 | ECO-033's 0.8× max-seigniorage case sits on the seigniorage hump: its stable steady state is already 100–170% inflation. | Criterion at 0.5× (peak 58%); 1.5× reaches hyperinflation in 20 months. |
| F-21 | S05: with the AI's 20% maximum acceptable yield, arrears bind near 150–170% debt (median peak 1.73), so "debt > 150%" was the wrong test of the failure mode. Arithmetic puts the crisis at ~6 years for 8% primary deficits from 60% debt. | §6.2: fiscal crisis (arrears) with spread > 500 bp in 4–15 years (99% of runs); none within 3 years. |
| F-22 | S07: 4% primary surpluses take 120% debt to 90% in ~7 years (arithmetic; Belgium 1993–2007 [R] is similar). | §6.2: 6–20 years (91%). |
| F-23 | A zero-output sector breaks normalized CES. | Every sector exists at ≥ 0.01% of output. |
| F-24 | S01 preview: recessions in 8.7% of years, against the §6.1 band of 10–25%. | P5: retune the regime matrix and demand-shock σ jointly with the other §6.1 rows. |
| F-25 | P2 taxes use aggregate effective rates. WS-04 M2(c) finding G-24 needs income incidence from the panel to give inequality its political bite. | P3: couple `panel.py` into `model.py` (incidence, MPC by bin, ECO-041) and rerun WS-04 S5 against it. |
