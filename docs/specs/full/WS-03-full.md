# WS-03 Full annex — model detail beyond the Core equations

Status: annex to `docs/specs/WS-03-economy.md` Draft v0.8 · Owner: WS-03 · Last updated: 2026-12-01

Same owner as the main spec and excluded from the Project sync (D-14). The main file keeps every requirement row (Core and Full), §1, the §2 interfaces in full shape and the Core model; this annex holds design rationale, calibration detail, Full behavior (ECO-087, ECO-144–146, ECO-148) and version history. Section letters below are cited from the main file as "annex §A" and so on. Tags as in the main file: [V] checked, [R] recalled, [D] design choice.

## A. Version history (v0.2–v0.6)

**v0.6 changes (2026-11-28, M2(a) P1 write-back; `prototypes/economy/FINDINGS.md` F-1–F-9):** the panel is now 32,768 households, oversampled by wealth group and by labor tail, with exact cell integrals. The calibration is refit with exact integrals and the joint fit uses group returns (r_E 9% including retained earnings). The marginal rebuild uses one lognormal body for B50+M40. Mobility is now an exchange (diffusion) flux. `s_g` drops `s_y` and adds the leverage term `β_lev`. The Preston curve is bounded. ECO-040, 048 and 143 criteria are revised. OQ-E7 is closed.

**v0.5 changes (2026-11-28):** applies WS-05 P-03a–d (approved WS-05 v0.2+). `M_s` is relative to the world mean and bounded. R&D, space and procurement lines pay min(appropriation, demand) with a funded fraction; the space line is prorated between WS-05 and WS-08b. Contractor flows stay inside sector profits. Also publishes `extraction_share` and the rents split for WS-04 OQ-G11 (ECO-155) and confirms the structural-subject count (POAM #46). M2(a) uses `params.py`, not `params.toml` (M2(b) convention). WS-11 P-03l–o wait for WS-11 approval (POAM #51).

**v0.4 changes (2026-11-27, WS-08b hooks):** applies WS-08b P-03a–k. Resource rents are an additive term in agriculture & extraction output. There is a firm-level royalty, SOE take and diverted rents, and commodity net positions enter NX, FX reserves and import prices. Macro-tier rents are added. **P-03j decided:** private resource equity `V_res` is a separate equity line in household wealth, not folded into q_E; it earns its own payout, not r_E, so nothing is counted twice. **P-03f decided, with a change:** the residual world shock becomes a separate non-commodity factor `f_w` (λ_w = 0.3), not a smaller loading on `f_g`, because a residual still tied to `f_g` keeps part of the double count. Archetype D, S22 and S23 are added; S11 moves to M2(d). New ECO-023, ECO-150 to ECO-154.

**v0.3 changes (2026-11-27):** wealth is now a **dynamic stock tracked for five WID-style groups** (§3.5 wealth dynamics). Each group's change breaks down into saving, returns, asset-price gains, taxes, estates and mobility. The wealth marginal is rebuilt from the group means each year, replacing the hand-written α_w and p0 laws. New instruments: mortgage LTV cap, mortgage-interest deductibility, pension funded share, and a social housing spending line. Measured (offshore excluded) and pension-augmented wealth shares are reported. The panel is now 8,192 households with oversampled tails (measured in `panel_size.py`). New ECO-140 to ECO-147, calibrated to the 1978–2012 US path, UK 1955–1975, and a Netherlands-like vs. Belgium-like pair.

**v0.2 changes (2026-11-27, after WS-04 v0.2):** §3.5 replaces the parametric income bins and the v0.1 linear key-wealth rule with a **synthetic household panel** calibrated to US and Algerian wealth data and the SCF 2022 joint income–wealth profile (new ECO-048, ECO-049; ECO-040, 042, 090 revised). Aggregate household wealth and an asset-price index are now defined. CBI is read only from WS-04 (WS-04 OQ-G7 item 2). WS-03 now cites the WS-08a start-state bands it owns (§5.1, WLD-022), and OQ-E3 is closed by WS-04's discretion-band formula. WS-04's shocks, laws and order gate are added to §2.3/§2.5.

## B. Design options behind §3.1 (decision 1)

Sector count:

| Option | Pros | Cons |
|---|---|---|
| A. 3 sectors (primary, industry, services); defense and space are government purchases from industry | Cheapest; easy calibration | No defense-industrial base state for WS-05/WS-11; no mobilization trade-off |
| **B. 5 sectors**: agriculture & extraction, industry (manufacturing, construction, energy), services, defense industry, space industry | Defense and space capacity exist as stocks for WS-05; mobilization (conversion) is a real trade-off; structural transformation (Engel's law) emerges | 5 × capital stocks; defense and space need demand caps |
| C. 7 sectors (B + separate energy and resources) | Better oil shocks and resource curse | More data and calibration; energy shocks can be done as a global cost shock instead |

**Recommendation: B [D].** Energy enters as a global commodity cost shock (§3.3) and a resource-rent hook from WS-08, not as a sector.

Production form:

| Form | Pros | Cons |
|---|---|---|
| Cobb-Douglas (σ = 1) | Exact log-additive breakdown; constant factor shares; stable | Empirically rejected: a meta-analysis finds the evidence "emphatically rejects" Cobb-Douglas [V: [Gechert et al., CEPR DP15687](https://repec.cepr.org/repec/cpr/ceprdp/DP15687.pdf)]; factor shares (and so inequality) can't move |
| **CES with labor-augmenting tech** | Matches evidence (σ < 1: Chirinko et al. estimate ≈ 0.40 [V: [JBES 2011](https://ideas.repec.org/a/taf/jnlbes/v29y2011i4p587-594.html)]); labor share responds to capital deepening; Cobb-Douglas is the σ = 1 case | Breakdown needs a Törnqvist split plus an explicit interaction term |
| Nested KLEM / translog | Richest | Far beyond MVP need |

## C. Distribution calibration detail (§3.5)

### C.1 Cross-section calibration (ECO-040, ECO-049; Core rows, data here)

Calibration [V data; fits are measured with `prototypes/economy/calib_wealth.py`]:

| Target | Data | Model fit |
|---|---|---|
| US wealth shares (Fed DFA, 2026 Q2) | top 0.1% 15.0%, top 1% 32.5%, top 10% 68.9%, bottom 50% 2.3%, per [Wikipedia, citing Fed DFA](https://en.wikipedia.org/wiki/Wealth_inequality_in_the_United_States) | Exact fit (v0.6, F-2): σ_w 1.891, α_w 1.484, p0 0.332. Top 10%, top 1% and bottom 50% exact; top 0.1% 15.3% |
| Algeria wealth (WIR 2022): an emerging-economy check | top 10% 57%, bottom 50% 5.9%, top 1% 24.8% ([WIR 2022 country sheets](https://wir2022.wid.world/www-site/uploads/2022/03/0098-21_WIL_RIM_COUNTRY_SHEETS.pdf)) | Exact fit: σ_w 1.240, α_w 1.566, p0 0.314; the three shares exact |
| US income shares | top 1% ≈ 20%, bottom 50% ≈ 13% (2016) ([WIR 2018 summary](https://inequality.hks.harvard.edu/file_url/2572)) | Panel total income (v0.6): top 10% 0.458, top 1% 0.202 |
| Joint: mean net worth by percentile of usual income ÷ overall mean (SCF 2022: <20: 129.7k; 20–40: 218.7k; 40–60: 385.4k; 60–80: 636.8k; 80–90: 1,264.7k; 90–100: 6,629.6k; all: 1,063.7k) ([Fed SCF 2022 table 2](https://s3.documentcloud.org/documents/24173157/scf-net-worth.pdf)) | 0.12, 0.21, 0.36, 0.60, 1.19, 6.23 | Panel (v0.6, converged 131k fit: σ_L 0.744, α_L 1.501 at its 1.5 floor, ρ_LW 0.303, group returns with r_E 9%, retirees and pensions in the panel): 0.11, 0.22, 0.50, 0.71, 1.46, 5.46, **log RMSE 0.19**. v0.2 comparisons on the old midpoint-grid basis: linear rule c = 0.6: 0.61; best c (0.9): 0.23; Gaussian copula without the capital-income channel: 0.34 |
| Trend | US top 0.1% wealth share 7% (1978) → 22% (2012) on capitalized income [V: [Saez & Zucman](https://inequality.stanford.edu/node/7537)]; series differ by method (compare DFA's 15%) | A drift target for the advanced archetype, not a point fit |

Why the panel: the top income decile holds about 62% of US wealth (SCF 2022), because top incomes are partly capital income generated by that wealth. A rule that only correlates income rank with wealth rank misses this. The v0.1 linear rule put 4.5× mean wealth in the top income decile against 6.2× in the data, and 0.41× in the bottom quintile against 0.12×. The remaining misfit (80–90th percentile too rich, top decile not rich enough) points to heterogeneous returns (r_hh rising with wealth rank, [R] Fagereng et al.), which the prototype may add as one parameter. 1955 starting shapes are [R] (lower concentration; for example, US top 1% wealth share in the low-to-mid 20s). The prototype pulls WID series for each archetype before tuning.

### C.2 Wealth-dynamics calibration targets (ECO-144 to ECO-146, Full)

Calibration targets for the dynamics (data [V]; acceptance in ECO-144 to ECO-146):

| Case | Data | Policy differences scripted in the scenario |
|---|---|---|
| US 1955–2012 | Top 0.1% wealth share 7% (1978) → 22% (2012) (Saez–Zucman, above); top 1% saves ~35% of income, bottom 90% ~0 ([VoxEU](https://cepr.org/index%2Ephp/voxeu/columns/exploding-wealth-inequality-united-states)) | Top income rate 91% → 70% → 28% → ~39%; estate tax cut after 1980; repression 1945–75; equity price rise as rates fall |
| UK 1955–1975 | Concentration fell sharply 1914–1979 and the UK became less wealth-unequal than the US ([V] [Alvaredo, Atkinson & Morelli](https://tmp.gc.cuny.edu/?p=2417)); top estate tax rate almost 80% in the 1950s ([V] Cummins) | High estate tax, repression, nationalization (state ownership) |
| Netherlands-like | Income Gini 0.28 (2013) with top 1% wealth ~24% and top 10% ~60% ([V] [OECD 2015](https://www.oecd.org/netherlands/oecd2015-in-it-together-highlights-netherlands.pdf)); wealth Gini 0.82 without pension rights vs. 0.54 with them ([V] [ISI 2019](https://isi2019.org/proceeding/1.IPS/IPS%20Volume%201/files/basic-html/page101.html)) | Large funded pensions; low homeownership (large social rental sector); high LTV with full deductibility |
| Belgium-like | Top 10% 43–44%, top 1% 12% of net wealth (HFCS 2010/2014) ([V] [NBB](https://nbb.be/en/node/135991)); high homeownership and house prices ([V] [NBB](https://www.nbb.be/en/node/464029)) | Same tax-transfer schedule as NL-like; PAYG pensions; high homeownership, moderate LTV |
| Cross-check | The lowest-homeownership western EU countries (DE, AT, FR, NL) have among the highest wealth inequality ([V] [Eurofound](https://www.eurofound.europa.eu/en/publications/all/a-picture-of-wealth-inequality-across-eu-member-states)) | — |

Survey (HFCS/SCF) and capitalized-income (Saez–Zucman) or DFA series measure the top differently. Each test compares against the data for its own concept, and acceptance bands are wide enough to cover that gap.

**Cheaper fallback (if the panel misses the time budget):** keep v0.1's linear rule but with c = 0.9 and role factors normalized within each bin. It fits the SCF profile nearly as well (0.23) but gives no income/wealth consistency, no emergent roles and no per-household tax bases.

## D. Housing and pension instruments (Full behavior, ECO-148)

Core keeps the shapes: the `SetRegulation` kinds `mortgage_ltv_cap` and `mortgage_deductibility`, the `EnactBudget` fields `pension_funded_share` and `social_housing`, the portfolio shares `h_g`, `m_g`, the house-price index `q_H` and the augmented wealth concept in the distribution summary. **Core default:** homeownership `own` and the funded share `f_p` stay at their archetype content values (orders are accepted and stored but move nothing), so `h_g` and `m_g` for B50/M40 are constant, the pension-fund stock is zero when `f_p = 0`, and augmented wealth equals measured wealth. `q_H` still adjusts to `r_real` and real income growth in Core (the instrument terms drop out). Full behavior:

- **Homeownership** `own` moves 0.05/yr toward `f(LTV cap, deductibility, social housing/GDP, house price/income)` [D]. It sets `h_g` and `m_g` for B50 and M40. Mortgage claims are owned by the top groups through their bonds and bank equity, so leverage moves net wealth *between* groups without changing `W_hh`.
- **House prices (Full terms):** `q_H`'s target also rises with the LTV cap and falls with social housing/GDP [D].
- **Pensions:** `pens_gen` = replacement rate × coverage. A funded share `f_p` builds a pension-fund stock (held in equity and bonds and counted in `W_hh`'s capital) that is **excluded from measured household wealth** and allocated to groups pro rata to labor income for the *augmented* concept. Generous pensions lower B50/M40 saving (precautionary and retirement saving crowded out).
- **Social housing** (spending line, Core as a line): Full adds its effect on homeownership (lowers `own` toward renting) and on B50 real consumption.

Acceptance: ECO-148. Calibration pair: ECO-145 (NL-like vs. BE-like).

## E. Educational attainment by sex and band (Full behavior, ECO-087; P-03o, F-29)

Core keeps the shape: `attainment: [[(f64, f64); BANDS]; 2]` (shares with ≥ secondary and with tertiary, by sex and 5-year band, ages 15–64) in the WS-11 output, filled from the archetype's content table (`archetypes/*.ron: attainment_start`), constant over time. Core readers: none (WS-11 FRC-027, accession by education, is Full).

Full behavior [D]: attainment is cohort-embodied, like `h`. A cohort's shares are set when it turns 15 (secondary) and 20 (tertiary) and then age with the pyramid:

```
sec(c)  = L(a_s + b_s·ln(e_ps / e_ref) − g_f·1[F]·(1 − women_status))
tert(c) = sec(c) · L(a_t + b_t·ln(e_ps / e_ref) − g_f·1[F]·(1 − women_status))
```

`e_ps` is real education spending per student (§3.6), `women_status` ∈ [0, 1] is WS-04's ordered women's-status law mapped to a number, and L is the logistic. The prototype (F-29) used income per head as the driver; v0.8 uses education spending per student, which is what `h*` already reads (§3.6), so attainment and `h` move together. [R] check from F-29: archetype A, ages 25–29 in 1955: 61%/52% secondary and 6%/4% tertiary (M/F), against roughly 60% high school and 11%/6% college in the US 1960 census. The form cannot produce the post-1980 female tertiary lead unless `women_status` reaches 1 and `g_f` is allowed below 0; P5 tunes `g_f` per era.

## F. Full verification scenarios

S19 (US 1955–2012), S20 (UK 1955–1975) and S21 (NL-like vs. BE-like) in `prototypes/economy/README.md` §3 test ECO-144–146 with 200 polity-runs each (economy alone, stubs as in main §6.0). They stay prototype checks; the Rust port runs them after M8.
