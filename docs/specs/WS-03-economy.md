# WS-03 — Macroeconomy, Fiscal & Monetary Policy, Demographics
Status: Draft v0.9 (v0.8 approved 2026-12-02, #165; v0.9 is a text and interface patch with two Core acceptance edits, light re-approval #220) · Parent: ConOps §3, §5 (P-1, P-2, P-3, P-7, P-8, P-11, P-12), §6 economy rows, §8 R-1/R-2/R-9, SYS-002, SYS-004, SYS-006, SYS-008, SYS-010–012 · Depends on: WS-02 v1.5, WS-04 Draft v0.6, WS-05 v0.5, WS-06 v0.3, WS-08a v0.5, WS-08c v0.2, WS-09 v0.1, WS-11 v0.4 · Last updated: 2026-12-04
Tiering: Core 94 SHALL · Full 5 SHOULD · annex: `docs/specs/full/WS-03-full.md`

**v0.9 changes (2026-12-04, response cycle 2026-12; no new mechanism, counts unchanged at Core 94 · Full 5):**
- **P-03-K1 (WS-08c v0.2), accepted:** `resource_development` and `exploration` reuse the demand-billed funding rule (P-03b): pay min(appropriation, WS-08c demand) and publish φ_dev, φ_exp to WS-08c (§2.2, §3.6). The capex input is `capex_state` (the line's demand), `capex_private` (agriculture & extraction investment, unrationed) and `exploration_due` (§2.3, §3.1). Macro polities receive rents in real RC (e/P = 1) and carry no plans (§3.13). Text: σ is WS-03's current `state_own`; the SOE share lands on `soe_resource_take`. ECO-093 and ECO-154 acceptance extended.
- **P-03-R3 (WS-01 D-17a), accepted:** Core counts are player + 5 high-fidelity AI (6 HF, ≤ 55 polities) in the §3.15 budget, ECO-132 and §6.0; tests, fixtures and CI smoke stay at `ai_high` = 3. The 20 ms R2–R4 row stands (WS-02 §5) but leaves ≈ 3 ms per HF polity; risk passed to the P-02-R6 bench.
- **P-03-U1 (WS-09 v0.1), accepted:** the detailed incidence-table and cohort-pyramid screens are Full (§3.16); their data and ECO-045 stay Core.
- P-03-G1, P-03-G2: still accepted, prototype only (#166); no change.

**v0.8 changes (2026-12-01, owner revision; WS-01 reform D-1, D-9, D-13, D-17, D-18; M2(a) P3 write-back, `prototypes/economy/FINDINGS.md` F-26–F-39):**
- **Sean's decisions (POAM #14, 2026-12-01):** OQ-E1, E2, E4, E5, E6 and E8 closed at their defaults (§7). #20 (the v0.3 review) is folded into this approval; §3.5 now says how the five wealth groups, the household panel and the income vigintiles fit together. F-37: the decide-stage view of the economy carries **official statistics only** (§3.11), and the central bank's rule uses its belief of r*.
- **Tiering (D-1, D-18):** Tier column; Core rows SHALL, Full rows SHOULD. Full: ECO-144–146 (historical wealth calibrations, prototype checks), new ECO-148 (housing and pension instruments, split out of ECO-143, which keeps its Core channels) and new ECO-087 (educational attainment). ECO-045 (incidence by tax × bin), the shadow economy and price controls stay Core (archetype B). No merges; no IDs retired.
- **Annex (D-14):** design-option tables, calibration tables, housing/pension and attainment behavior, and v0.2–v0.6 history moved to `docs/specs/full/WS-03-full.md`.
- **Inbound proposals:** P-03-R1 (§6.0 batch table in polity-runs, live subsystem set, runtime, smoke vs. nightly), P-03-R2 (belief memory 1.45 MB at 55 polities; eager allocation, §3.11), P-03-D1 (`intelligence` line, macro `def_share` by posture, `Reparations`, `Fund` pricing, `structural_truth`), P-03-D2 (`econ::ai_orders`, new §3.17), P-03-D4 (territory transfer and absorption, new §3.18), P-03l/m (procurement proration, `internal_security` pro rata), P-03n (countervalue nuclear damage, captured personnel), P-03o (attainment, Full with a content default), P-03-A1 (worldgen stream), P-03-S1 (resource-model references now read WS-08c), P-03-G1/G2 (prototype only, accepted). Answers in §8.1.
- **M2(a) P3 write-back:** start-normalized revenue and SOE TFP, shadow coefficients (F-26); price controls anchor expectations, the overhang leaks and dilutes, and release is a function of Δpc (F-28, F-36); directive misallocation penalty (F-36); planned wage grid in σ_L* and planned-archetype wealth bounds (F-31); σ_L bounds (F-38); Pareto segment bound (F-30); `inflation_loss` defined (F-32); `stat_capacity` formula and official statistics wired to the view (F-37); ECO-034 on window means (F-39). Prototype-only gaps (F-27, F-33, F-34, F-35, parts of F-36–F-39) go to P5 (POAM #89, #166).
- **Notifications (P-02-R4, SYS-012):** every §3.8 band maps to an `eco.*` kind with a severity (§3.8, ECO-066).
- **Counts (D-17):** benches and budgets at the Core counts (player + 3 high-fidelity AI, ≤ 55 polities).
- New rows: ECO-024, 086, 087, 095, 096, 097, 104, 123, 148, 160, 161, 162. Revised: ECO-034, 041, 066, 093, 100, 120, 130, 131, 132, 143. Outbound: P-02-E1 (official-statistics view), P-04-E1 (shortage term; applied in WS-04 v0.6), P-10-E1 (batch table), P-CON-E1 (OQ-E5, already in the ledger). Inbound P-03-G3 (WS-04 v0.6) accepted; `eco.budget_failed` dropped in favor of WS-04's `gov.budget_blocked`.

**v0.7 changes (2026-11-28, M2(a) P2 write-back; `prototypes/economy/FINDINGS.md` F-10–F-25):**
- **Demand (§3.2):** the fiscal and disposable-income impulses are measured in GDP shares against last fiscal year's *average* share, and the gap is soft-saturated.
- **Prices and money (§3.4):** inflation expectations use an adaptive memory that shortens under high inflation; a credible-stabilization rule resets it; the Cagan parameter is a = 0.5 *years* (not 4); a dovish government's default rate is r* + π.
- **Budget (§3.6):** sized to the year-average price, with monthly indexation above 50% inflation.
- **Bonds (§3.7):** the linear debt term acts on d − d_ref; d_lim 2.2/0.9/0.6 and k = 0.04/pp.
- **Production (§3.1):** the inflation drag on technology is bounded.
- **Criteria:** ECO-030 and ECO-033 and the §6.2 S05/S06/S07 rows are revised.

**v0.2–v0.6 changes:** moved to the Full annex, `docs/specs/full/WS-03-full.md` §A.

Tags: **[V]** checked against the linked source this session · **[R]** recalled, not checked · **[D]** design choice. Every [R] value is a calibration starting point that the M2(a) prototype must confirm or replace.
Contract: WS-02 v1.5 (stages R2–R4, `Tracked`/`Breakdown`, keyed RNG streams, `Tiered`, `PolityView`, `Notification`). One outbound proposal to WS-02: P-02-E1 (§8.2).

---

## 0. Design intent: the TNO feel, made causal

Reference: a player-written TNO economy guide ([Steam guide 3111917450](https://steamcommunity.com/sharedfiles/filedetails/?id=3111917450); Steam lists it as removed, and it gives almost no numbers). Sean's stated target is slow-building pressure from debt and the credit rating, inflation eating real growth, and pressure from trade relations. Hyperinflation and critical debt should exist, austerity and bailouts should be soft and continuous, and the model should go deeper and broader than TNO.

| TNO element (guide) | Orchestra mechanism | Where |
|---|---|---|
| Real growth = nominal growth − inflation; "negative real growth" crisis | Real growth comes from the production function and the demand gap. Inflation above a threshold reduces TFP growth, so inflation literally eats growth. | §3.2, §3.4 |
| Credit rating limits debt capacity | Credibility state → nonlinear spread → displayed rating. A market absorption curve makes heavy borrowing progressively dearer, with no hard cap. | §3.7 |
| Critical debt, extremely high deficit | Continuous debt dynamics with rollover lag (pressure builds over years). Named warning bands with hysteresis emit events but never switch equations. | §3.6–3.8 |
| Inflation critical, money printing | Monetary financing → Cagan money demand. Hyperinflation emerges when financing exceeds the seigniorage maximum; it is not scripted. | §3.4 |
| Reserves, auto-repay, bloated reserves | Treasury stock, an auto-repay toggle, and a "reserves while indebted" warning band | §3.6 |
| Austerity toggles, tax cuts, investment once a year | An annual budget plus limited monthly discretion; austerity is just spending cuts with multiplier and faction effects | §3.6, §3.13 |
| Economic sphere limits trade partners | Trade access matrix from WS-06 (spheres, sanctions, tariffs) feeding demand, diffusion and import prices | §3.10 |

What we deliberately do *not* copy: opaque crisis states with fixed modifiers, and mechanics with no stated formula. Every number on screen decomposes (P-3).

## 1. Purpose & scope

WS-03 simulates each polity's real economy, public finances, money, prices, income and wealth distribution, and population. It hands the outcomes to WS-04 (factions), WS-05 (R&D and industry), WS-06 (diplomacy and AI) and WS-11 (forces).

**In (MVP):** five production sectors; capital accumulation; stochastic shocks and Markov regimes; a 20-bin income and wealth distribution; a full tax suite with behavioral response; an annual budget with monthly discretion; deficit financing through bonds, reserves, monetary financing and a bailout facility; a bond market with a nonlinear high-debt spread; monetary policy with central-bank independence (CBI); a Phillips curve with Cagan hyperinflation; cohort-component demographics; corruption and a shadow economy; planned-economy settings; a trade-access stub; a minimal FX stub; per-polity structural-parameter beliefs and a budget projection; a macro-tier reduced form.

**Out:** detailed trade networks and bilateral trade balances by good; the financial sector (banks, credit cycles, asset bubbles); FX markets, pegs, currency blocs and speculative attacks (OQ-E2); corporate stocks and bonds; hard sovereign default, restructuring and haircuts (soft only, OQ-E1; the one hard default is repudiation of an absorbed polity's debt, §3.18); migration beyond a net-rate stub; regional (sub-polity) economies (a transferred region carries a polity share, §3.18).

**Tiers (v0.8):** everything above is Core except the housing and pension instruments' effects (ECO-148), educational attainment dynamics (ECO-087) and the historical wealth calibrations (ECO-144–146), which are Full with documented defaults (annex §D, §E). Their interface shapes are Core.

## 2. Interfaces

### 2.1 Stage placement (WS-02 §3.3)

| Stage | WS-03 function | Writes | Reads (stage-start) | Cadence |
|---|---|---|---|---|
| R1 ApplyOrders | `econ::apply_order` | `econ` order fields | orders | monthly |
| R2 Exogenous | `econ::exogenous` | `econ.shock` (shock states, regimes, global factor; pending destruction shares from war damage, WS-04 shocks and nuclear use, applied by R3 to capital and by R4 to cohorts) | `econ`, `gov`, `events` (incl. `NuclearUse`) | monthly |
| R3 Production | `econ::production` | `econ.prod` (potential, gap, output, factor incomes, capital, trade flows; capital moved by this tick's territory transfers, §3.18) | `econ`, `gov`, `rnd`, `force`, `dip.transfers`, `dip.absorbed` | monthly; sector reallocation annual |
| R4 Finance | `econ::finance` | `econ.fin` (taxes, budget, debt, yields, policy rate, inflation, FX, reparations), `econ.dist`, `econ.demo` (incl. population moved by transfers and the `captured` stock), observations, official statistics, `eco.*` notifications | R3 results | monthly; distribution shape and demographics annual (fiscal-year rollover); deaths and transfers monthly |
| R7 Tier | `Tiered for EconBlock` | `agg.gdp`, `agg.population`, `agg.gov_debt`, `agg.treasury` | R6b results | monthly |
| D1/D2 Decide | `econ::project` (pure); `econ::ai_orders` (D2, §3.17) | orders only | `PolityView` only (official statistics, §3.11) | on demand; budget yearly, others monthly |

`EconBlock { shock, prod, fin, dist, demo, macro: Option<MacroEcon>, detail flags }`. Each sub-block has one writer in one stage (ARC-021).

Explicit lags that follow from placement: the policy rate set in R4 reaches the demand gap in R3 of the next tick (one month). Faction behavior from R5 reaches investment in the next tick. War capital damage recorded in R6 is applied in R2 of the next tick. The R5b manpower draw reaches the labor force one tick late (already noted in WS-02). WS-05 in R3 sees last month's defense-sector capacity.

### 2.2 Outputs other subsystems consume

| To | Item | Unit |
|---|---|---|
| WS-04 | `EconOutcomes` per `EconKey` (§2.4): real disposable income level and 12-month growth, effective tax rate, transfers received, unemployment exposure, inflation loss, employment and profits (sector keys) | real per capita / share |
| WS-04 | Spending per budget line (WS-04 classifies public vs. private goods); corruption rents available to the winning coalition, split `{ leakage, resource_diversion }` (sum = the total; v0.5, OQ-G11) | real |
| WS-04 | `extraction_share` = min(1, extraction_va / Y_ext) ∈ [0, 1], with extraction_va from WS-08c (WLD-058; P-03-S1); used to split agriculture & extraction owners between Landowners and Industrialists (v0.5, OQ-G11) | share |
| WS-04 | Stress indicators: spread, rating band, inflation, real growth, shortage index, arrears, conditionality index, active warning bands (as events) | — |
| WS-04 | Distribution summary: wealth shares (top 10/1/0.1%, bottom 50%) in three concepts (**measured**, which excludes offshore wealth; **true**; and **augmented** with pension rights), the five group shares with their flow breakdown, income shares (same cuts), homeownership rate, aggregate household wealth and wealth/income ratio (§3.5) | share / real |
| WS-04 | `project()` incidence per `EconKey` for a draft budget, so factions can preview and react before enactment | — |
| WS-05 | Funding per R&D line (civil fields, defense R&D, space program) and procurement appropriations, in real terms deflated by an R&D cost index (wage-weighted) | real |
| WS-05 | Paid amount and funded fraction per WS-05 line (v0.5, P-03b); defense and space sector capacity, utilization, fill rate and wage index; FX rates and reserves. (The skilled-labor pool `h × L` is published for WS-11 and the UI; WS-05 does not read it, P-03c) | — |
| WS-11 | Recruitment pool by sex and 5-year band (ages 15–49); O&S and personnel appropriation; funded fraction of WS-11's demand on `defense_personnel`, `defense_os`, `defense_procurement` (WS-11 share, P-03l) and `internal_security` (P-03m); educational attainment by sex and 5-year band (P-03o: shape Core, content default; dynamics Full, annex §E); average wage; unemployment rate | persons / real / share |
| WS-06 | `Aggregates` (gdp, population, gov_debt, treasury, `gdp_official`); public credit rating; real exchange rate; trade dependence by partner `dep_ij`; FX reserves in months of imports; paid amounts of the `intelligence` and `internal_security` lines; reparations paid and reparations arrears (public) (P-03-D1); pure `structural_truth(truth, j) -> [f64; 6]` for WS-06 intelligence observations of j's structural parameters (§3.11, P-03-D1) | reference currency (RC) |
| WS-08c (resource model; P-03-S1) | `f_g` (commodity factor, R2 draw), GDP, price level, FX `e_i`, royalty rate, **current** `state_own` of agriculture & extraction (σ in WS-08c §4.6), corruption, `r_real + eq_premium` (annuity rate for V_res); funded fractions φ_dev of `resource_development` and φ_exp of `exploration` (v0.9, P-03-K1; §3.6); all read one tick old. Macro polities: no e or P; WS-08c uses e/P = 1 | — / share |
| All | `Aggregates` additions, all **public** in `PublicAggregates` (WS-02 §3.8): **`gov_debt`, `treasury`** (closes WS-02 OQ-A4) in RC at current market FX; **`gdp_official`** (v0.8, F-37: official GDP, §3.11; the decide-stage view reads it in place of `gdp`, P-02-E1) | RC |

### 2.3 Inputs consumed

| From | Item | Used in |
|---|---|---|
| WS-04 | `cbi ∈ [0,1]` (WS-04 is the only source; WS-03 has no default), `corruption ∈ [0,1]`, `stat_bias ∈ [0, 0.3]` (statistics inflation by low-accountability regimes), `FactionEconBehavior` (§2.4), budget enactment result, monthly discretion band, legality of price controls, laws read by WS-03 (pension age → §3.6 retirees and §3.5 Transfer role; women's status → female participation §3.9 and TFR), conscription law (passed to WS-11) | §3.3–3.8, §3.11, §3.12 |
| WS-04 | `shocks { capital_loss, output_loss } ∈ [0, 0.5]` from coups and revolutions: capital_loss destroys that share of every sector's K (and the matching private wealth) in R2; output_loss is a one-tick gap shock | §3.1, §3.2 |
| WS-05 | Sector TFP multipliers `M_s`, **relative to the world mean of high-fidelity polities** (zero-sum in logs, |ln M_s| ≤ 0.15, 12-month lag; WS-05 §4.9, P-03a), so world growth stays on WS-03's `g_front`; capital-quality and depreciation modifiers; health-tech, contraception-tech and **skill-bias** indices (the last drives σ_L*, §3.5; P-03c); procurement spending by seller polity, arms export receipts and license fees | §3.2, §3.9, §3.10 |
| WS-06 | Trade access matrix `a_ij ∈ [0,1]` (spheres, sanctions, embargoes); `bailout_offer(i)` (sphere anchor or the `Fund` stub, with conditionality multiplier); sphere anchor polity; `macro_posture(i)` ∈ {Peace, Tension, War} for macro `def_share`; active `Reparations { payer, payee, share_gdp, months }` terms; this tick's ownership `transfers` and `absorbed` list (all P-03-D1/D4; pure, previous tick, except transfers and absorption, which WS-06 writes in R1 of this tick) | §3.7, §3.10, §3.13, §3.18 |
| WS-11 | Upkeep demand (personnel count, pay, O&S cost); WS-11 demand on `defense_procurement` (base construction, kit, warhead production; P-03l) and on `internal_security` (gendarmerie and border-guard units; P-03m); manpower drawn by sex and band; war casualties by sex and band; `captured` personnel by sex and band (P-03n) | §3.6, §3.9 |
| WS-07/11/08 events | Capital destruction by sector (war damage, base damage and capture, disasters); `NuclearUse { kind: Countervalue }` (WS-11 §4.11.3; magnitudes are WS-03 content, P-03n) | §3.3 (R2) |
| WS-08c (R2, same tick; P-03-S1) | `ResourceIncome` per polity: rent ρ_i (real LCU, per-kind breakdown), royalty, SOE take, private, diverted; private resource equity `V_res` (Tracked, per-deposit breakdown); commodity net positions `n_k` (units and value at p_k); monthly demands `capex_state` (on `resource_development`), `capex_private` (agriculture & extraction investment) and `exploration_due` (on `exploration`), real LCU (v0.9, P-03-K1); macro polities' rents in real RC | §3.1, §3.5, §3.6, §3.10, §3.13 |

### 2.4 WS-04 contract (decision 5)

P-8: factions *are* the economic interest groups. WS-04 owns the faction list, membership and utility. WS-03 owns material outcomes and how behavior moves the economy. Neither side duplicates the other.

```rust
pub enum Role { Wage, Capital, Transfer, Public }    // Public = government employees and the military
pub struct EconKey { pub bin: u8 /* 0..20 */, pub sector: Option<SectorIdx>, pub role: Role }
// sector is Some for Wage and Capital keys and None for Transfer and Public keys:
// at most 20·5·2 + 20 + 20 = 240 keys; keys with pop_share = 0 are omitted.
// WS-03 publishes, each tick (R4):
pub struct EconOutcomes { pub by_key: Vec<(EconKey, KeyOutcome)> }   // sorted by key
pub struct KeyOutcome { pub pop_share: f64, pub real_disp_income: f64, pub disp_growth_12m: f64,
                        pub eff_tax_rate: f64, pub transfers: f64, pub unemp_exposure: f64, pub inflation_loss: f64,
                        pub wealth: f64 /* real net wealth per capita, §3.5 key wealth */ }
// Corruption rents are reported separately (§2.2) and are never added to any key's real_disp_income.
// WS-04 publishes, each tick (R5):
pub struct FactionEconBehavior {
    pub membership: Vec<(FactionId, EconKey, f64)>,  // weights; Σ over factions per key ≤ 1 (split membership allowed)
    pub invest_sentiment: Vec<f64>,    // per faction, [-1, 1]
    pub labor_militancy: Vec<f64>,     // per faction, [0, 1]
    pub flight_propensity: Vec<f64>,   // per faction, [0, 1]: capital flight / emigration of the top bins
    pub compliance: Vec<f64>,          // per faction, [-1, 1]: tax compliance and directive compliance
}
```

WS-03 projects behavior onto keys: `mod_k = Σ_f membership(f,k) · behavior_f`. Key modifiers act on private investment (capital keys), labor supply, wage cost-push and strike losses (wage keys), the capital-flight share of top-bin wealth, and the shadow-economy share. WS-03 never reads faction utility. WS-04 never reads WS-03 internals beyond `EconOutcomes`, the budget lines and the stress indicators.

**Field definitions (v0.8, F-32, F-36).** `inflation_loss` is the 12-month real loss on the key's net nominal assets as a share of its disposable income: `π₁₂ · (bonds_k − mortgages_k) / Yd_k` from the panel portfolios (negative for net debtors, who gain). At 10% inflation the prototype gives −2 to −3% in the bottom bins and +10 to +17% in bins 15–19 (F-32). Wage stickiness is not modeled. `real_disp_income` and `disp_growth_12m` are **net of `inflation_loss`** (v0.8, P-03-G3, WS-04 GOV-037: the inflation term is part of the income total, not added to it) and **net of the shortage index** (§3.12): under price controls they are deflated by `(1 + O/Y)` for every key, which WS-04 labels as its own `shortage` breakdown term (P-04-E1, WS-04 GOV-038).

### 2.5 Orders (WS-03 variants of `OrderKind`)

| Order | Cadence | Effect |
|---|---|---|
| `EnactBudget(BudgetDraft)` | annual, effective at fiscal-year start (content; default January) | Full tax schedule, tariffs, appropriations by line, transfer parameters, debt rule. Gated by WS-04 (veto players). If it fails, last year's budget continues (continuing resolution). |
| `AdjustTax { tax, delta }` | monthly, within the WS-04 discretion band: 2 pp × clamp(W_exec / 0.2, 0.5, 2) per tax per fiscal year (WS-04 §3.2) | Temporary rate change; out-of-band orders are rejected with an event |
| `PublicInvestment { sector or infrastructure, amount }` | monthly | Discretionary investment within the investment envelope plus borrowing |
| `SetRegulation { kind, level }` | monthly | Regulation level, price controls, capital controls, investment directives (share and sector split), **wage grid** ∈ [0, 1] (v0.8, F-31: planned wage compression, §3.5), **mortgage LTV cap**, **mortgage-interest deductibility** (v0.3; effect Full, ECO-148) |
| `EnactBudget` fields (v0.3, v0.8) | annual | **Pension funded share** ∈ [0, 1] (the share of pension promises pre-funded in pension funds instead of pay-as-you-go; moves at most 0.05/yr; effect Full, ECO-148) and the **social housing** spending line; the **`intelligence`** line (P-03-D1) and the **`internal_security` non-unit** amount (P-03m) |
| `Supplemental { line, amount }` | monthly | Emergency appropriation (war, disaster); WS-04 charges political cost |
| `IndustrialConversion { from, to, share }` | monthly | Moves capital between industry and defense at a conversion cost and lag |
| `SetMonetary { policy_rate_pref, financing_share }` | monthly | Effective only in proportion to (1 − CBI) |
| `SetDebtRule { auto_repay, reserve_floor_months, max_yield }` | monthly | TNO-style reserve and repayment behavior; arrears threshold |
| `DrawBailout { amount }` | monthly | Draws the facility if WS-06 offers one; raises the conditionality index |

All WS-03 orders pass through WS-04's pure `gate_orders` function in R1 (WS-04 GOV-064), so both subsystems reject exactly the same orders; WS-03 adds no gate of its own beyond range validation.

## 3. Model

Notation: `t` is in months; annual rates are converted as `x_m = (1+x)^(1/12) − 1`. Real quantities are in base-year local currency (LCU); nominal = real × price level `P`. `d` = debt/GDP (nominal/nominal). All state variables shown in the UI are `Tracked`; internal arrays (cohorts, bins, fine tax grid) are plain `f64`s (WS-02 §3.5).

### 3.1 Sectors and production function (decision 1)

**Five sectors [D]:** agriculture & extraction, industry (manufacturing, construction, energy), services, defense industry, space industry. Defense and space capacity exist as stocks for WS-05 and WS-11, and conversion is a real mobilization trade-off. Energy enters as a global commodity cost shock (§3.3) and a resource-rent hook from WS-08c, not as a sector. Options considered: annex §B.

**CES with labor-augmenting tech, σ per sector in content, default 0.6 [D]** (σ < 1 per the evidence: Chirinko et al. estimate ≈ 0.40 [V: [JBES 2011](https://ideas.repec.org/a/taf/jnlbes/v29y2011i4p587-594.html)], and a meta-analysis rejects Cobb-Douglas [V: [Gechert et al., CEPR DP15687](https://repec.cepr.org/repec/cpr/ceprdp/DP15687.pdf)]; 0.6 sits between the 0.40 estimate and the biased literature average of 0.9; the prototype tests 0.4–1.0; options in annex §B). Per sector `s`:

```
Y*_s = Z_s · [ α_s K_s^ρ + (1−α_s) (A_s h L_s)^ρ ]^(1/ρ) · G_pub^φ,    ρ = (σ_s − 1)/σ_s
Z_s  = M_s (WS-05 tech multiplier) · (1 − x_ineff · state_own_s) / (1 − x_ineff · state_own_s,0) · exp(z_s)   (z_s: TFP shock, §3.3; relative to the start ownership, v0.8 F-26)
A_s  : labor-augmenting tech; ln A_s grows by
       g_A = g_front + θ · q_abs · ln(A_frontier / A_s) − β_inf · clamp(π − π_thr, 0, 1)      (drag at most β_inf = 10%/yr, v0.7 F-14)
```

- `A_frontier` = max over polities of `A_s` (public information, 12-month lag). Catch-up speed `q_abs ∈ [0,1]` = f(h, openness, 1 − corruption) [D].
- `G_pub` = public capital per worker (infrastructure line). Elasticity φ = 0.08 [R].
- The `β_inf` term is the "inflation eats growth" channel: above a threshold `π_thr`, inflation reduces TFP growth [R: threshold estimates of roughly 1–3% for advanced and 11–12% for developing economies, Khan & Senhadji].
- Capital: `K_s(t+1) = (1 − δ_s/12) K_s + I_s/12`.
- **Resource rents (P-03a):** agriculture & extraction output is `Y_ext = Y*_CES,ext · (1 + gap) + ρ_i`. Only the above-normal return is added, because unit costs already pay the CES factors. The breakdown has one term per resource kind. WS-08c's capex demand enters as investment: `capex_private` is agriculture & extraction investment, always paid [D] (WS-08c §4.6), and `capex_state` is the demand on the `resource_development` line, funded under §3.6's rule (v0.9, P-03-K1). A WS-04 `capital_loss` shock also lowers deposit `dev` in WS-08c in the same tick.
- Investment: `I = i_rate · Y`, with `i_rate = i0 + β_r (MPK_net − r_real) + Σ_k invest_mod_k + regime_s − χ · deficit_share`. In planned mode the directive rate applies, scaled by compliance (§3.12).
- Annual sector reallocation: labor and new investment move toward equal net returns with partial adjustment λ_L = 0.10/yr [D]. Consumption shares follow Engel curves (food share income elasticity ≈ 0.5 [R]).
- Defense and space output = min(capacity Y*_s, demand from WS-05 procurement plus export orders). Spare capacity shows as utilization < 1. WS-05 reads capacity and utilization.
- Industrial conversion moves capital between industry and defense at a loss `c_conv` (default 30% of moved K [D]) over `T_conv` months (default 12 [D]).
- Breakdown (P-3): sector output growth = capital term + labor term + `h` term + TFP term + public-capital term + interaction, using Törnqvist (mean-of-period) factor shares. The interaction term makes the sum exact (ARC-041).

### 3.2 Demand, gap and output

A reduced-form IS curve sets the output gap; output equals potential × (1 + gap). This is deliberately not a full demand accounting model: it is cheap, stable and calibratable.

```
gap*     = m_G(regime) · (G_disc/Y − g_base) + MPC · (Disp/Y − disp_base) − ψ (r_real − r*)
           + NX_dev/Y − strike_loss + μ_d(regime)
gap(t+1) = sat(ρ_g · gap + (1 − ρ_g) · sat(gap*) + ε_d),   sat(x) = 0.12·tanh(x/0.12) for x ≥ 0, 0.35·tanh(x/0.35) below   (v0.7, F-15)
Y = Σ_s Y*_s · (1 + gap)            (defense and space sectors use their own utilization)
u = u* − gap / β_okun               (Okun's law)
```

`g_base` and `disp_base` are last fiscal year's **average** shares of GDP (v0.7, F-19). A level-based base counted ordinary spending growth as stimulus every year, and a December base counted the nominal-appropriation sawtooth. A permanent +1% of GDP impulse moves the gap toward `m_G × 1%` and fades after one fiscal year as the base catches up. MPC is the panel's income-weighted `Σ_b MPC_b`, with the bin schedule below scaled so the effective MPC is 0.6 [D] at the start (v0.8, F-35).

- MPC by bin falls from 0.9 at the bottom to 0.3 at the top [R], so transfers to poor bins stimulate more than top-rate cuts. This is the distribution-to-demand coupling.
- `m_G` is 0.8 in expansion and 1.5 in recession [R: Auerbach–Gorodnichenko range]. It is also a belief subject (§3.11).
- `ρ_g` = 0.95/month [D]; ψ = 0.5 [D]; β_okun = 2 [R].

### 3.3 Shocks and regimes (decision 4)

All draws use WS-02 streams `{tag: "eco", entity: polity, purpose: P_*}`; the global factor uses `entity = u64::MAX`.

| Variable | Distribution | Default | Why this distribution |
|---|---|---|---|
| Sector TFP `z_s` | AR(1) in logs, Normal innovations | ρ_z = 0.98/month; annual σ ≈ 1.5% [R] | Lognormal levels; persistence makes booms and slumps last |
| Demand `ε_d` | Normal | annual σ ≈ 1.5% of GDP [R] | Symmetric business-cycle noise |
| Cost-push `ε_π` | Student-t, ν = 4, scaled | annual σ ≈ 1 pp [D] | Fat tails: oil-shock-like jumps without scripting |
| Global commodity factor `f_g` | AR(1), Student-t ν = 4 | **No direct loading** (v0.4). It reaches economies only through WS-08c commodity prices: rents, NX, reserves and import prices (P-03e) | Avoids double counting (WS-08b OQ-S2) |
| World non-commodity factor `f_w` (v0.4) | AR(1), Normal | load λ_w = 0.3 on ε_π and ε_d [D]; corr(f_g, f_w innovations) = ρ_gw = 0.3 [D] (global demand moves commodity prices too); both tuned in M2(d) | World demand and financial cycle |
| Risk premium `ε_rp` | Normal × (1 + S_nl/500 bp) | σ = 15 bp/month at low debt [D] | Markets are jumpier near the debt limit |
| Fertility, mortality levels | Normal on logit TFR / Brass α | σ = 0.02/yr [D] | Small, bounded noise |
| Regime | Markov {Expansion, Recession, Crisis} | see below | Persistent states with legible names |

Not stochastic: tax and budget formulas, accounting identities, cohort aging.

**Destruction (v0.8; R2 records, R3 applies to capital, R4 to cohorts).** Every destruction source becomes a share of a polity's sector capital and, for nuclear use, of its population, applied once with one breakdown term per source: war damage and base capture (value ÷ P·K_s, WS-07/WS-11 events), WS-04 `capital_loss`, and **countervalue nuclear use** (P-03n). For `NuclearUse { kind: Countervalue, target, count, yield }` on region r owned by polity p, with region share `w_r = 1/n_land(p)` (§3.18):

```
x_K = w_r · (1 − exp(−count · c_K · (yield / 1 Mt)^(2/3)))      capital share destroyed, every sector
x_P = w_r · (1 − exp(−count · c_P · (yield / 1 Mt)^(2/3)))      population share killed, pro rata over cohorts and sexes
```

`c_K` = 0.05 and `c_P` = 0.03 per 1 Mt-equivalent warhead on a region [D, content `nuclear_effects.ron`; the 2/3 power is the blast-area scaling [R: Glasstone & Dolan]; order of magnitude from OTA 1979, where one 1 Mt airburst on a metropolitan area of a few million kills on the order of 10% of it [R], diluted over a region several times larger]. The matching private wealth falls with K (as for `capital_loss`). Values approved for now (Sean, 2026-12-01); a game-end or collapse condition for enough countervalue fire is POAM #170. Counterforce and demonstration use have no WS-03 effect beyond what WS-04 and WS-06 do with the event. Fallout, injuries and long-run health effects are out of scope.

Regimes: monthly transition matrix in content (default: E→R 1.2%, R→E 8%, R→C 3%, C→R 12% [D], tuned so recessions hit about 1 year in 6 [R]). Exit from Expansion rises with a stress index `S = w1·max(0, spread − 300 bp) + w2·max(0, π − 10%) + w3·max(0, −real growth)` via `p_ER = p0 · exp(k_S · S)`, capped at 10% [D]. Regimes shift `μ_d`, `m_G` and the TFP mean. Correlation: `ε = λ_w f_w + √(1−λ_w²) ε_idio`; `f_g = ρ_gw f_w + √(1−ρ_gw²) ν` in innovations. M2(d) tunes λ_w and ρ_gw against **total** comovement (median pairwise correlation of annual real GDP growth among advanced archetypes, target 0.3–0.5 [R]), because trade links and commodity prices now carry part of it.

### 3.4 Prices, money and monetary policy

```
π (12-month)   = π^e + κ·gap + c + max(0, μ − g_Y − π^e) + β_imp·Δ(import price, tariffs, FX) + wage_push     c: cost-push AR(1), ρ_c = 0.85/month
π^e            = A·π* + (1 − A)·π̄,   π̄ ← π̄ + λ_e·(π − π̄),   λ_e = min(0.5, 1/12 + 0.5·π_monthly),   A = max(CBI · C_m, pc)     (v0.7: ≈ 1-year memory that shortens under high inflation, indexation; v0.8, F-28: price controls pc anchor expectations too)
i_rule         = r̂* + π + 0.5(π − π*) + 0.5·gap          [R: Taylor 1993]; r̂* = the polity's belief mean of r* (§3.11; v0.8, F-37)
i_target       = CBI · i_rule + (1 − CBI) · i_gov_pref,   default i_gov_pref = r̂* + π (dovish but Fisher-neutral; a fixed nominal peg with adaptive expectations is unstable, F-18); no smoothing across target jumps > 50 pp (F-16)
i(t+1)         = ρ_i i + (1 − ρ_i) i_target,  floored at i_zlb
```

- Import price (P-03e): `Δ(import price) = (1 − c_m) · Δ(non-commodity import prices, tariffs, FX) + c_m · Σ_k w_k Δln p_k`, where c_m is the commodity share of imports and w_k the kind weights from net imports.
- κ = 0.15 [R]; ρ_i = 0.93/month [R]; r* = 2%, π* = 2% are content parameters per era (1955 settings may target price stability, not 2%).
- **Cagan block (hyperinflation, v0.7):** real money balances `m = m0 · exp(−a·π^e)` with **a = 0.5 years** [R: Cagan's semi-elasticities are ~3–8 months; the v0.1 value 4 was in the wrong units and would make any money financing explosive, F-10] and m0 = 0.08 of GDP [R] (base money). The money growth needed to finance a share `mf` of GDP is `μ = mf / m(π^e)`; the inflation term `max(0, μ − g_Y − π^e)` has a stable low-inflation fixed point only when mf ≤ max seigniorage `m0/(a·e)` ≈ 5.9% of GDP. Beyond that, π^e and π run away. Hyperinflation is a band at monthly π ≥ 50% [V: Cagan's definition, [Banque de France](https://banque-france.fr/en/publications-and-statistics/publications/fiscal-roots-hyperinflation-historical-perspective)], emergent, not a switch. **Ending it (F-11):** a credible stabilization (mf = 0, CBI ≥ 0.8, primary balance ≥ 0) resets π̄ toward π* at λ = 0.5/month and raises C_m with a 0.5-year half-life. That gives abrupt, Sargent-style ends [R]; without stabilization, adaptive expectations never forget.
- Price controls (§3.12) suppress measured π and accumulate a monetary overhang. Expectations, the policy rule and the overhang use **true** π; measured π (controlled prices plus the release, §3.12) sets the price level `P` and official statistics (F-28). The true r* still sets the demand gap's neutral rate (§3.2), so a wrong belief about r* shows up as a policy error.

### 3.5 Income and wealth distribution and taxes

**How the layers fit (v0.8, #20).** The wealth *state* is the five group means `W_g` (B50/M40/U9/T09/T01, wealth dynamics below); nothing else about wealth is stored. The **household panel** is a deterministic instrument, not a simulator: each fiscal year it rebuilds the wealth marginal from the five means, places 32,768 lattice households on it and on the labor marginal, assigns roles and sectors, and evaluates every tax per household. The 20 income vigintiles and the `EconKey` outcomes are *outputs* of the panel. v0.3 introduced the groups; v0.6 replaced the v0.3 panel size (8,192), wealth rebuild and mobility flux (annex §A), but the layering is unchanged.

**State [D]:** three parametric marginals, each with a lognormal body below p_t = 0.90 and a Pareto tail above, matched continuously at p_t:
- labor income `L`: `(σ_L, α_L)`; mean from the wage bill
- household net wealth `W`: rebuilt each year from the five group means (v0.6, F-5): a linear segment from `q_min` (net debt, ≤ 0) to 0 on [0, p0); **one lognormal body** `y50·exp(σ_w Φ⁻¹(u))` on [p0, 0.9) shared by B50 and M40 (their two means fix σ_w and y50); then chained Pareto segments (`α_U9`, `α_T09`, `α_T01`) above p90, p99 and p99.9, continuous at every edge. A segment whose group mean admits no α in the admissible range takes the bound (α = 1000, flat, or 0.05, fat) instead of failing; this happens when planned settings compress T01 toward T09 (v0.8, F-30). If the group means come from the 3-parameter start marginal `(σ_w, α_w, p0)`, the rebuild recovers σ_w and α_w exactly. `p0` is the share of households with zero net wealth; mean = `W_hh` / households
- aggregate household wealth `W_hh = q_A · P · Σ_s (1 − state_own_s) K_s + dom_hold · D_d + κ_h · Y_nominal + P · V_res` (the last term is resource equity, v0.4, P-03j). `q_A` is an asset-price index with partial adjustment 0.2/yr toward `MPK_net / (r_real + eq_premium)`, bounded [0.5, 2.5] [D]. `dom_hold` is the domestic share of government bonds (0.8 [D]). `κ_h` stands for housing and land, calibrated so `W_hh/Y` is 2–3 in the 1955 advanced archetype. Rich countries' private wealth/national income ratios rose from about 200–300% in 1970 to 400–600% in 2010 [V: [Piketty & Zucman 2014](https://researchonline.lse.ac.uk/id/eprint/66106)], and with s/g dynamics the model should reproduce that drift when growth slows.

Laws of motion (annual, partial adjustment rate λ_d = 0.1/yr [D]):
- `σ_L → σ_L* = (1 − g_w)·σ_L,mkt*(skill-biased tech from WS-05, sector mix, Σ labor_militancy, minimum-wage regulation) + g_w·σ_grid`, bounded [0.4, 1.2] [D] (v0.8, F-38). `g_w` is the wage-grid setting (§2.5; archetype default 0.8 for planned, 0 otherwise [D]) and σ_grid = 0.5 [D] (a lognormal Gini of ≈ 0.28; Soviet-type earnings Ginis were ≈ 0.25–0.30 [R]) (v0.8, F-31; approved for now, Sean 2026-12-01; to be replaced with sourced USSR earnings data, POAM #171)
- `α_L → α_L*(top marginal rate, regulation)`, bounded [1.3, 3.5] [D]
- The wealth shape has no law of motion of its own (v0.3): it follows from the group stock-flow below.

**Household panel [D]** (replaces v0.1's parametric income bins and the linear key-wealth rule). Each high-fidelity polity carries `H = 32,768` synthetic households (v0.6, F-4). **Oversampling is by wealth group**: fixed counts of 10,240 / 10,240 / 6,144 / 4,096 / 2,048 for B50 / M40 / U9 / T09 / T01, so group membership and group means are exact and the top 0.1% has its own block. Within each group the **labor-score tail is oversampled** too (60/25/15% of the group's households in p0–90/p90–99/p99–100), with weights that sum to the group's population share. Against a 524,288-household reference (`prototypes/economy/panel_size.py`), the errors are: worst bin wealth 2.1%, top-1% income share ±0.003, top-bracket tax base ±2.8%; 8,192 households would give 12.5% / ±0.008 / 6.8% with the heavy labor tail. Error budget [D]: bin wealth ≤ 5%, top-1% income ≤ 0.005, top-bracket base ≤ 3%. Calibration fits use a 131,072-household panel so they don't fit sampling noise. Korobov generator a = 2207 [D]. Each has fixed scores from a deterministic rank-1 lattice: no RNG, regenerated on load, `#[serde(skip)]`, so nothing is added to the save. The scores are `z_L` and `z_W` (Gaussian with correlation `ρ_LW`), `z_A` (age, with correlation `ρ_AW` to `z_W`), `u_pub` and `u_sec` (uniform). Each fiscal year, and whenever a marginal or a role share changes:
1. **Exact cell values.** A household's wealth is the exact integral of the rebuilt quantile over its wealth cell (fixed by its group and position), and its labor income is the exact integral of the labor marginal over its weighted rank cell in labor score. Both use closed-form antiderivatives (lognormal partial expectations, Pareto segments), so marginals, totals and group means are exact.
2. **Roles.** *Transfer* = the top `old_share` of `z_A`, where `old_share` = population at or above the WS-04 pension age ÷ adult population (§3.9). These households' labor income is replaced by their pension. *Public* = a `public_emp_share` of the remainder, chosen by `u_pub`. *Capital* = remaining households with `r_hh·W ≥ θ_cap·L` (θ_cap = 1 [D]). Everyone else is *Wage*. Sector is assigned by cutting `u_sec` on sector employment shares (Wage) or private-capital shares (Capital). Roles and sectors therefore come out of the economy, with no role multipliers.
3. **Income** = labor income or pension + `r_hh · W_domestic` + transfers. Ranking by pre-tax total income gives the 20 income vigintiles. `EconKey` = (bin, sector, role).
4. **Taxes are evaluated per household** on each household's own wage, capital income, consumption (MPC by bin), wealth and, for Transfer households via age-specific mortality, estate. This replaces v0.1's 1,000-point grid. Capital-income and wealth taxes therefore fall on the households that actually hold the wealth.
5. **Key outputs** are weight-averaged over member households. A key with `n_k < n0 = 20` households is shrunk toward its bin mean, `x_k ← (n_k x_k + n0 x_bin)/(n_k + n0)`, and the bin's keys are then rescaled so the bin total is unchanged. Σ_k pop_k·wealth_k = W_hh holds exactly.
6. **Offshore wealth.** A share `φ_off` of top-vigintile wealth, driven by `flight_propensity` and capital controls, still counts in key wealth (oligarchs stay rich and keep their clout) but leaves the domestic tax bases and the domestic investment pool.
7. **Shares.** Top 10/1/0.1% and bottom 50% wealth shares are reported analytically from the marginal; income shares come from the panel.

**US parameter set** (ECO-040, ECO-049) [D, fitted M2(a) F-2/F-3 to Fed DFA 2026 Q2 wealth shares and SCF 2022 mean net worth by income percentile [V]]: wealth σ_w 1.891, α_w 1.484, p0 0.332; labor σ_L 0.744, α_L 1.501, ρ_LW 0.303; group returns with r_E 9% including retained earnings. Fit: DFA top 10/1% and bottom 50% exact, SCF log RMSE 0.19, income top 10/1% 0.458/0.202. Targets, sources, the Algeria check and why the panel is needed: annex §C.1.

**Wealth dynamics (v0.3) [D].** The distribution's state is the mean real wealth `W_g` of five rank groups with fixed population shares: B50 (p0–50), M40 (p50–90), U9 (p90–99), T09 (p99–99.9), T01 (p99.9–100). These are WID's standard cuts, so every group maps one-to-one to published data. Annual update at fiscal-year rollover:

```
W_g' = W_g + S_g + Ret_g + Gain_g − Tax_g − Est_g + Mob_g,      then rescale Σ_g pop_g W_g' = W_hh (national-accounts anchor)
S_g    = s_g · Yd_g                                           Yd_g from the panel (households currently in wealth group g)
s_g    = s0_g − β_p · pens_gen · 1[g ∈ B50, M40] − β_lev · (lev_mult − 1) · 1[g ∈ B50, M40] + β_t · (1 − transfer_security) − β_c · consumption_need     (v0.6: s_y dropped, β_lev added, F-7)
Ret_g  = (1 − τ_k,g) · (r_H h_g + r_E e_g + r_B b_g) · A_g − r_M · m_g · A_g · (1 − τ_ded · deductibility)     r_E includes retained earnings (DINA-style, 9% [R], tuned M2(a) F-3); the panel's capital income uses the same group returns
Gain_g = (h_g Δln q_H + e_g Δln q_E) · A_g                      realized share taxed as capital gains
Tax_g  = wealth tax (per panel household, exact)
Est_g  = d_g · W_g · τ_estate,eff(g)                           d_g: deaths share of the group (age profile from §3.9)
Mob_g  = (F_g − F_{g−1}) / pop_g,   F_b = μ_b · pop_{b+1} · (W_{b+1} − W_b)    exchange (diffusion) flux across each group boundary (v0.6, F-6)
```

- **Portfolio by group** (`A_g` gross assets; shares `h` housing, `e` equity/business, `b` bonds/deposits; mortgage debt `m_g`). Content per archetype, e.g. middle groups housing-heavy and top groups equity-heavy [R; ECB HFCS/SCF portfolio tables in M2(a)].
- **Homeownership** `own` sets `h_g` and `m_g` for B50 and M40. Mortgage claims are owned by the top groups through their bonds and bank equity, so leverage moves net wealth *between* groups without changing `W_hh`. **Core:** `own` stays at its archetype value; its law of motion under the LTV cap, deductibility and social housing is Full (ECO-148, annex §D).
- **Asset prices:** `q_E` (the v0.2 `q_A`) for equity and business; `q_H` for housing, with partial adjustment 0.15/yr toward `f(r_real, real income growth)` [D] (the LTV-cap term is Full, annex §D). Falling rates raise both, and the gains go to the owners in proportion to their holdings.
- **Financial repression** appears with no special rule: `r_B` is the bond yield minus inflation, so 1945–75-style inflation with capped yields erodes bond-heavy groups.
- **Pensions:** `pens_gen` = replacement rate × coverage. Generous pensions lower B50/M40 saving (precautionary and retirement saving crowded out). **Core:** the funded share `f_p` stays at its archetype value (0 in the DATE archetypes [D]), so augmented wealth equals measured wealth; the pension-fund stock and the augmented concept's allocation are Full (ECO-148, annex §D).
- **Mobility μ_g** (boundary rates below M40/U9/T09/T01, default 0.003/0.01/0.05/0.10 per yr [D, tuned M2(a) for ECO-147: 23–26-year half-life]; households swap ranks, so wealth moves in proportion to the gap between neighbouring means. A downward dilution flux piled wealth into B50, F-6) is what makes the distribution stationary. In compartment form it is the random-growth logic: the top share settles where `r_net,g + s_g·Yd_g/W_g − g` balances `μ_g`. Policy moves `r_net` and `s_g` at once, so transitions take decades rather than centuries. Standard random-growth models generate transitions an order of magnitude too slow ([V] [Gabaix, Lasry, Lions & Moll](https://img.nber.org/papers/21363)); group-specific (type-dependent) returns and saving are their proposed fix. ECO-147 tests the speed.
- **Resource equity (v0.4, P-03j decided: separate line).** `V_res` (from WS-08c, P-03-S1) is an equity line held through each group's equity share: group g holds `V_res · e_g A_g / Σ_h e_h A_h`. Two rules keep it from being counted twice: (1) in `Ret_g` the resource line earns its **payout** (the WS-08c private rent flow, ×12, pro rata), **not** r_E; (2) `Gain_g` gets the group's share of `ΔV_res` (revaluation as prices, reserves and depletion change), not `Δln q_E`. In the panel, each household's equity carries the same resource fraction, and its income on that fraction is the payout. `V_res` is added to agriculture & extraction's private-capital share used for the panel's sector assignment, so windfalls create more agriculture & extraction Capital-role households: resource oligarchs, who are WS-04 Industrialists via P-04c. `φ_off` applies. *Why not fold the rent into q_E:* q_E prices all sectors, so a windfall would raise manufacturing and service equity too, the opposite of Dutch disease. A depleting deposit's value would also follow a perpetual-return formula instead of its remaining life, and the breakdown would hide where the gain came from.
- **Offshore:** `φ_off` of T09+T01 wealth (§ household panel step 6) rises with estate and wealth tax rates × (1 − enforcement) and with flight propensity. *Measured* shares exclude it; *true* shares include it. England's declared top-1% share fell from over 75% in 1900 to under 20% by 1970 [V: [Cummins, VoxEU](https://cepr.org/index%2Ephp/voxeu/columns/using-history-understand-hidden-wealth-uk)], but hidden elite wealth reverses about a third of the observed top-10% decline (same source). The model reproduces both.
- **Invariants:** group means stay strictly ordered (B50 < M40 < … < T01); B50 may be ≤ 0 (net debt). The panel's wealth marginal is rebuilt from the five means so that they match exactly.
- **Breakdown (P-3):** each group's Δ share = saving + returns + price gains − taxes − estates + mobility + rescale, with an exact sum. This is the distributional-national-accounts style decomposition, so "why did the top 1% get richer?" has an answer on screen.

Calibration targets for the dynamics (US 1955–2012, UK 1955–1975, NL-like vs. BE-like; ECO-144–146, Full), the measurement-concept note and the cheaper fallback: annex §C.2.

**Tax engine:** Every schedule is content data: brackets with rates and thresholds (nominal, with an `indexed` flag), base definitions and elasticities. Revenue is computed per panel household and aggregated to keys and bins, so bracket thresholds inside a bin cause no artifacts. The panel is re-evaluated when the schedule, a marginal or a role share changes, and scaled by monthly income growth otherwise.

| Tax | Base | Behavioral response |
|---|---|---|
| Personal income (progressive) | Reported income `z` | `z = z0 · ((1−τ_m)/(1−τ_m0))^e`, ETI e = 0.25 [V: SSG midpoint, [Wikipedia summary of SSG 2012](https://en.wikipedia.org/wiki/Taxable_income_elasticity)]; top vigintile e = 0.4 [R] |
| Payroll / social insurance (added; not in the kickoff list) | Wage income up to a cap | Same ETI; funds pensions |
| Corporate | Capital income × corporate share | Profit shifting elasticity with openness (0.5 [D]); raises the user cost of capital in §3.1 |
| Capital gains | Realized gains = realization rate × asset wealth × Δq_A (asset-price index, above) | Realization elasticity (lock-in), 0.7 [R] |
| VAT/sales | Consumption by bin (MPC × disposable) | Through the shadow economy |
| Wealth | Net wealth above threshold | Avoidance elasticity 0.5 [D] plus flight (`flight_propensity`) |
| Estate | Mortality-weighted wealth of old cohorts | Avoidance 0.3 [D] |
| Resource royalty (v0.4, P-03b/k) | Rent base ρ_i | Firm-level, **outside the household panel** (like the SOE take): `royalty = ρ·τ·(1 − c_div·K)` per WS-08c; the WS-04 discretion band (GOV-066) applies like any tax. Behavioral response comes through WS-08c's development decisions, not an ETI |
| Tariffs | Imports by partner | Import elasticity (1.5 [R]); domestic price pass-through; protection raises the industry sector's demand share |
| Subsidies (negative tax) | Sector output, or bin transfers | — |

- Laffer behavior emerges. Check: for a top bracket with Pareto parameter `a` and ETI `e`, the revenue-maximizing rate is τ* = 1/(1 + a·e) [R: Saez 2001].
- Non-indexed brackets produce bracket creep under inflation (a silent revenue gain that WS-04 bins feel).
- **Shadow economy:** share `sh = clamp(sh0 + β_T·tax_burden + β_R·regulation + β_c·corruption − β_E·enforcement − Σ compliance_mod, 0.05, 0.65)`. Calibration anchor: an average of about 32% of GDP across 158 countries in 1991–2015, ranging from 7.2% (Switzerland) to 62.3% (Bolivia) [V: [Medina & Schneider, IMF WP/18/17](https://papers.ssrn.com/abstract=3124402)]. Shadow output is real output (it counts for the gap and welfare) but is outside every tax base. Official GDP excludes it. Coefficients (v0.8, F-26) [D, tuned M2(a) P3]: `sh0` 0.02, `β_T` 0.2, `β_R` 0.1, `β_c` 0.5, `β_E` 0.03, giving start shares of 0.10 / 0.31 / 0.21 for archetypes A / B / C (mean 0.21). SOE profits are on the official base (ECO-046).
- **Key wealth (WS-04 OQ-G7):** from the household panel above (v0.1's linear rule was withdrawn in v0.2).
- **Outputs (incidence view):** revenue by tax × bin; effective average and marginal rates per bin; pre-tax and post-tax-and-transfer Gini; income and wealth top 10/1/0.1% and bottom 50% shares; W_hh/Y; offshore share; shadow share.

### 3.6 Budget (cadence per Sean: majority annual, limited monthly discretion)

Spending lines (content, extensible): defense personnel, defense O&S, defense procurement, defense R&D, space program, civil R&D (by WS-05 field), education, health, pensions, welfare transfers, unemployment benefits, social housing (v0.3; lowers homeownership toward renting, raises B50 real consumption), infrastructure (public capital), administration & enforcement, internal security, **intelligence** (v0.8, P-03-D1), subsidies, **reparations** (mandatory while a `Reparations` term is active, v0.8), interest. Revenue lines include **reparations received** (v0.8). Social housing's effect on homeownership and B50 consumption is Full (ECO-148).

- **Mandatory (formula-driven):** pensions = retirees(age ≥ retirement age, a WS-04 policy) × replacement rate × average wage × coverage; health scales with the old-age share; unemployment benefits = u × LF × benefit rate (automatic stabilizer); interest = i_eff × debt. Demographic aging builds pressure here without any script.
- **Resource lines (v0.4, P-03c/d):** revenue lines `resource_royalty` and `soe_resource_take`; spending lines `resource_development` (state capex) and `exploration` (surveys). Diverted rents (WS-08c) are **added to the corruption-rents amount** exported to WS-04 (labeled separately, P-04b) and never to key income. In planned and mixed economies most rent arrives as SOE take, so revenue becomes procyclical with `f_g`. **v0.9 (P-03-K1):** the SOE take ρ(1 − τ)σ(1 − c_div K) arrives on `soe_resource_take`, with σ = WS-03's **current** `state_own` of agriculture & extraction (not the start value). `resource_development` and `exploration` are demand-billed lines under the WS-05/WS-08b/WS-11 rule below: each pays min(appropriation, WS-08c demand) (`capex_state`, `exploration_due`) and publishes φ_dev, φ_exp; WS-08c advances plans and surveys by them a tick later. No order is rejected for funds, and arrears cuts reach these lines pro rata like any discretionary line.
- **Execution:** appropriations are spent at 1/12 per month. Corruption leakage `leak = c_leak · corruption` (default c_leak = 0.4 [D]) removes part of each discretionary line's real effect. The leaked amount goes to `EconOutcomes` rents (WS-04 allocates it to the coalition as private goods). Appropriations are sized at enactment to the year-average price level, `(1 + π)^½`, and indexed monthly when annual inflation exceeds 50% (v0.7, F-15: sizing to end-of-year prices *and* indexing doubled real spending under hyperinflation).
- **Enforcement spending** raises tax compliance and statistical capacity, and lowers leakage (diminishing returns).
- **WS-11 coupling:** defense personnel and O&S lines pay min(appropriation, WS-11 demand). WS-11 sees the funded fraction and decays readiness accordingly. **`internal_security` (v0.8, P-03m, accepted with a change):** the line serves WS-11's gendarmerie and border-guard demand `D_u` and the budget's non-unit amount `N_is` (police, courts, the enforcement it buys) pro rata: funded fraction `φ_is = min(1, A_is / (D_u + N_is))` applies to both, and the paid amount is published for WS-06. Pro rata replaces the proposal's single min() so units and policing share a shortfall the way `space_program` shares one.
- **WS-05/WS-08b/WS-11 coupling (v0.5, P-03b; v0.8, P-03l):** `civil_rnd[field]`, `defense_rnd`, `space_program` and `defense_procurement` also pay min(appropriation, demand) and export a funded fraction. `space_program` is prorated between WS-05 demand (projects, hardware) and WS-08b demand (operations), and `defense_procurement` between WS-05 demand (designs, production lines) and WS-11 demand (base construction, kit, warhead production), each in proportion to each demand.
- **Contractor flows (v0.5, P-03d):** WS-05 contractor fees, margins, private-venture and co-investment spending are part of defense and space sector profits and investment, not new money. `BailoutContractor` is a `Supplemental` on `defense_procurement`.
- **Education** moves human capital `h` toward `h*(education spending per student)` with a 15-year lag structure (cohort-embodied, partial adjustment 0.05/yr [D]). Educational attainment by sex and band (P-03o) is published from the archetype's content table in Core and derived from the same spending per student in Full (annex §E, ECO-087).
- **`intelligence` (v0.8, P-03-D1):** discretionary and leakable; its paid amount (real RC, after leakage) is published for WS-06 collection effort and rebel support (WS-06 §4.5.1, §4.14.2). No demand cap: WS-06 spends what is paid.
- **Reparations (v0.8, P-03-D1):** for each active `Reparations { payer, payee, share_gdp, months }`, the payer owes `share_gdp · Y_nominal/12` per month as a mandatory line paid in FX: it leaves the payer's FX reserves and enters the payee's reserves and revenue (an FX primary-income transfer, its own breakdown term in both budgets and in NX-adjusted reserves). An unpaid amount (the payer's waterfall reaches arrears) accrues to a public **reparations arrears** stock that WS-06 reads; arrears cost credibility like other arrears.
- **Start normalization (v0.8, F-26):** at worldgen, revenue is scaled by `rev_cal` = archetype revenue target ÷ modeled revenue at t = 0 (one constant per polity, in the breakdown), so the SOE, shadow and panel channels change revenue only through their movement after the start and give no year-1 fiscal impulse.

**Financing waterfall (monthly, continuous; no hard default):**
1. Need `N = spending + interest − revenue`.
2. Surplus: auto-repay on → repay debt (domestic first); off → reserves.
3. Deficit: draw reserves down to the floor → monetary financing (share `financing_share × (1 − CBI)`) → issue bonds at the marginal yield `y_issue = y + γ_s · max(0, issuance/Y − b_cap)` (default b_cap = 1% of GDP per month; γ_s = 5 bp per pp [D]) → draw the bailout facility if offered and ordered (§3.7) → when `y_issue > max_yield`, the remainder becomes **arrears**: discretionary lines are cut pro rata, and an arrears stock accrues that must be paid later and costs credibility.
4. Debt stocks: domestic-currency `D_d` and foreign-currency `D_f` (from bailouts and FX issuance), each with an effective rate.

**Maturity (minimal) [D]:** one average maturity `M` (default 6 years [R]). Each month 1/(12M) of each stock rolls over at the current yield: `i_eff(t+1) = i_eff + (1/(12M) + new/D)·(y − i_eff)`. Yield spikes therefore feed interest cost over years: the TNO slow build.

**Debt identity (exact):** `D(t+1) = D + N_bonds − repay + FX valuation(D_f) + arrears conversion`. The breakdown of `Δd` = interest–growth differential `(i − g − π)/(1 + g + π)·d` + primary deficit + inflation erosion + FX valuation + stock-flow adjustments, with an interaction term so the terms sum exactly.

### 3.7 Bond market and credibility

Shape from the Millennium Dawn precedent (linear in debt/GDP, coupled to the policy rate; m1-findings §1.2 [V]), with an inflation term and a nonlinear tail added. MD's slope (debt/GDP × 10, roughly 10 bp per pp) is about 3× the empirical level effect, so Orchestra uses the empirical linear slope and gets its drama from the tail.

```
y = max(y_floor,  ī_pol  + tp0  + β_d·(d − d_ref)  + β_def·def_struct  + S_nl(d)  + β_v·σ_π  + ε_rp)      (v0.7, F-12: Laubach's slope is a marginal effect around d_ref = 0.6; β_d·d gave 8% yields at 60% debt)
ī_pol   = ω·i + (1 − ω)(r* + π^e)                       ω = 0.3 [D]
S_nl(d) = S_max · [L(k(d − d_eff)) − L(−k·d_eff)],      L = logistic
d_eff   = d_lim · (0.6 + 0.4·C) · (1 − γ_f · share_FX)
y_FX    = y_world + β_d·d + S_nl(d) + ε_rp            (no domestic inflation term)
```

| Parameter | Default | Tag |
|---|---|---|
| β_d | 3 bp per pp of debt/GDP | [V] Laubach 2009: 3–4 bp ([EconPapers](https://econpapers.repec.org/RePEc:tpr:jeurec:v:7:y:2009:i:4:p:858-885)); CBO: 2–3 bp ([CBO WP](https://www.cbo.gov/system/files/2019-03/55018-Debt%20Rates%20WP.pdf)) |
| β_def | 25 bp per pp of structural deficit/GDP | [V] Laubach 2009 |
| Cross-check | IMF rule of thumb: about 4 bp per pp of debt above 60% | [V] [WEF summary](https://www.weforum.org/stories/global-risks/public-debt-and-the-risk-premium-a-dangerous-doom-loop/) |
| tp0 | 100 bp | [R] |
| S_max | 2,500 bp | [R] (euro-crisis peak spreads were of this order) |
| k | 0.04 per pp (v0.7, F-13) | [D, tuned M2(a)] (marginal slope at d_eff is S_max·k/4 = 25 bp per pp, about 8× β_d) |
| d_lim | advanced 2.2, emerging 0.9, planned/closed 0.6 (v0.7, F-13) | [D, tuned M2(a)], informed by fiscal-fatigue debt limits of roughly 190–260% for advanced economies (Ghosh et al. 2013) [R]. At 1.6, a 4% primary surplus could not stabilize 120% debt (13% yields) |
| γ_f | 0.4 | [D] (original sin) |
| β_v | 0.5 × σ_π (12-month) | [D] |

- **Credibility `C ∈ [0,1]`** (fiscal) and `C_m` (monetary): asymmetric partial adjustment toward a target set by track record. It rises with a 5-year half-life when the primary balance responds to debt and inflation is near target. It falls with a 1-year half-life on monetary financing, arrears, missed conditionality targets, failed budgets, and WS-04 instability.
- **Rating (display):** implied annual default probability `p = S_nl / (1 − R)`, R = 0.4 [R], mapped to AAA…CCC bands. The rating is public (WS-06).
- **Bailout facility:** if WS-06 marks a lender available (`bailout_offer`: the sphere anchor, or the `Fund` stub from 1956 with conditionality × 1.5, WS-06 §4.2), draws come at `y_bail` (lender's rate + 100 bp [D]) in foreign currency. The `Fund`'s rate is the population-weighted mean policy rate of alive high-fidelity polities, previous tick (v0.8, P-03-D1, accepted with a change: WS-06 said "world mean"; macro polities carry no policy rate, so the mean is over high-fidelity polities) [D]. The conditionality index `CI = min(1, bailout stock/Y / 0.15)` [D] sets a primary-balance path; deviation costs credibility. CI goes to WS-04 (sovereignty loss, austerity anger). All continuous.

### 3.8 Warning bands (UI and WS-04 events; no equation switches)

| Band (TNO name) | Enter | Exit | Notification kind (v0.8) | Severity |
|---|---|---|---|---|
| Negative real growth | 12-month real growth < 0 | > 0.5% | `eco.negative_growth` | Warning |
| High / critical inflation | π > 10% / > 40% | < 8% / < 30% | `eco.inflation_high` / `eco.inflation_critical` | Warning / Warning |
| Hyperinflation | monthly π ≥ 50% [V Cagan] | monthly < 50% for 12 months [V Cagan's end rule] | `eco.hyperinflation` | Critical |
| Extremely high deficit | deficit > 6% of GDP | < 5% | `eco.deficit_high` | Warning |
| Critical debt | spread > 500 bp | < 400 bp | `eco.debt_critical` | Critical |
| Fiscal crisis | arrears > 0 or bailout drawn | both zero for 6 months | `eco.fiscal_crisis` | Critical |
| Bloated reserves | treasury > 6 months of spending while debt > 0 | < 4 months | `eco.reserves_bloated` | Info |
| Shortages (planned) | overhang > 10% of GDP | < 7% | `eco.shortages` | Warning |

Thresholds are [D] content values. Bands emit `Event`s on entry and exit and never change any state equation (ECO-066).

**Notifications (v0.8, P-02-R4, SYS-012).** Each band is one `eco.*` kind in WS-02's `notify::KINDS`, registered by the WS-03 increment's PR (WS-02 §3.3). Trigger: edge, on entry; exit is an `Event` only [D]. Audience: `Polity(p)` (the polity's own warning, P-2; WS-06 reads ratings and spreads directly, not notifications). `link`: the band variable's breakdown (spread, π, deficit, real growth, treasury months, overhang/GDP). The three `Critical` kinds are the always-on interrupts for an economy (WS-02 OQ-A7): a debt market closing, arrears or bailout, and hyperinflation. Other WS-03 kinds [D]: `eco.bailout_drawn` (Info; the conditionality index starts), `eco.rating_changed` (Info, `Public`), `eco.debt_repudiated` (Warning, `Public`; absorption, §3.18), `eco.reparations_arrears` (Warning, `Public`). A failed budget (continuing resolution, ECO-050) is notified once, by WS-04's `gov.budget_blocked`; WS-03 raises no kind for it. Display text is WS-09 content keyed by kind.

### 3.9 Demographics

**Deviation from ConOps wording (P-CON-E1, OQ-E5 closed; WS-01 applies it on this spec's approval):** ConOps §6 says "5-year bands". Stepping 5-year bands annually means moving 1/5 of each band per year, which smears cohorts (a 5-year baby boom spreads over decades). **Recommendation [D]:** single-year ages 0–100+, two sexes, stepped annually; content schedules and every interface use 5-year bands, interpolated in and aggregated out. That is 202 cohorts per polity per year, a trivial cost.

```
pop(a+1, s, y+1) = pop(a, s, y)·(1 − q(a, s)) − war_deaths(a, s) + mig(a, s)
births(y)        = Σ_a f(a)·pop(a, F),  f = TFR · shape(a) (content);  sex ratio 1.05 [R]
e0(y)            = e_min + (e_max(health tech) − e_min)·(1 − (1 + y_pc / y_ref)^(−k_e))     concave, bounded Preston curve (v0.6, F-1)
q(a, s)          : Brass logit relational model from a standard schedule; level α solved so the life table hits e0 within 0.1 yr [R method]
TFR              = TFR_min + (TFR_max − TFR_min)·L(−(ln y_pc − ln y_mid)/s_f) · (1 + family policy) · (1 − contraception tech) + noise
                   bounded [1.0, 7.5] [D]
```

- Within a year, population for labor-force purposes is interpolated linearly between January values.
- Labor force = Σ participation(a, s) × pop − military personnel (WS-11) − `captured` (v0.8, P-03n). Female participation is a WS-04 social-policy input.
- **Captured personnel (v0.8, P-03n).** WS-11 exports captured personnel by sex and band. They stay in the owning polity's population (they are alive and age with their cohorts) but sit in a `captured[s][band]` stock outside the labor force and outside military personnel. When WS-06 ends the war they were captured in, the stock returns to the labor force in the next R4 (repatriation detail is WS-06's, deferred). Deaths in captivity are not modeled.
- **Educational attainment (P-03o):** published by sex and 5-year band for ages 15–64; Core from content, Full dynamics in annex §E (ECO-087).
- Recruitment pool: ages 15–49 by sex and 5-year band to WS-11.
- Net migration: a rate stub (policy plus income gap), bounded at ±1% per year [D].

### 3.10 Trade and FX stubs (minimal)

- **Trade:** partner weights `w_ij` (content, historical ties) drift toward access-weighted demand. Exports `X_i = o_i · Y_i · Σ_j w_ij · a_ij · (1 − τ_tariff_j) · demand_j`. Imports follow the openness target and the domestic gap. Commodity net positions (v0.4, P-03e): `NX_comm = Σ_k n_k p_k e_i / P_i` is added to NX, so it reaches the §3.2 gap through `NX_dev`, and to FX reserves. It is reported as its own breakdown term in both. NX shocks feed §3.2. Access cuts (embargo, sphere change) lower demand, slow TFP diffusion (`q_abs` uses access-weighted openness) and raise import prices. That is the "pressure from trade relations". With ≤ 55 polities this is ≤ 3,000 pairs per month, a trivial cost.
- **FX (minimal stub, what arms purchases need):** `e_ij = (P_i/P_j)·exp(ψ_fx·(spread_i − spread_j))` relative to a reference currency (RC = a world unit at 1955 PPP [D]). There is no FX market and no pegs (OQ-E2). Each polity holds FX reserves `R_fx`, fed by exports, arms exports and borrowing, and drained by imports, foreign procurement (WS-05), license fees, FX debt service and reparations paid (received reparations feed them, §3.6). When reserves fall below 3 months of imports, the spread rises and foreign purchases are rationed pro rata (continuous) [D].

### 3.11 Structural beliefs, official statistics and the budget projection (P-1, P-2)

The player gets "an informed but imperfect" projection. The imperfection comes from three sources: unknown future shocks, uncertain structural parameters, and noisy statistics.

- **Truth:** at worldgen, each polity's six structural parameters are sampled into `Truth` from `WorldgenRng::stream({tag: "eco", id: polity_id, purpose})` (v0.8, P-03-A1; WS-02 §3.4). They are potential growth trend, fiscal multiplier `m_G`, Phillips slope κ, ETI `e`, debt limit `d_lim` (the market's true tolerance), and natural rate `r*`, sampled around the archetype values with σ of 15–30% [D]. `structural_truth(truth, j) -> [f64; 6]` is a pure accessor for WS-06's intelligence observations (v0.8, P-03-D1); nothing in D2 can call it (ARC-012).
- **Belief layout (v0.8, P-03-R2).** WS-02 range `eco.structural`: 6 subjects per polity, and every observer, macro included, holds the range for every polity (WS-02 §3.2). A polity's beliefs about **itself** narrow from its own statistics (below); beliefs about **others** start at the public prior (archetype value, σ_struct) and narrow only from WS-06 intelligence observations. Memory at the Core count of 55 polities: 55 observers × 55 subjects-polities × 6 × ~80 B ≈ **1.45 MB** [V: computed], the figure in WS-02's §5 table. **Allocation is eager** [D]: lazy allocation for the 8 latent colonial polities (no slice as observers, and none about them, until independence) would give 47 × 47 × 6 × 80 B ≈ 1.06 MB, saving 0.39 MB (2.4% of the 16 MB snapshot budget) at the cost of an allocation path at independence and a second start-prior draw. Not worth it; a latent polity's own beliefs simply receive no observations while it is macro.
- **Observations:** each January a high-fidelity polity pushes one `Observation` per own subject with noise `σ_obs = σ0 / stat_capacity`, where `stat_capacity = clamp((adm/Y ÷ adm_ref)^0.5, 0.25, 2)` and `adm/Y` is the paid administration & enforcement line as a share of GDP, `adm_ref` its archetype start value [D] (v0.8, F-37). Beliefs therefore narrow over time and faster with better statistics. A polity is never told exactly where its debt cliff is. Macro polities receive none until promoted.
- **Official statistics:** reported GDP, inflation and unemployment = truth × (1 + stat_bias + noise), with GDP measured **excluding the shadow economy** and inflation as **measured** π (§3.12). The breakdown includes a "statistical discrepancy" term. Official GDP is published as `Aggregates.gdp_official` (public).
- **The decide-stage view carries official statistics only (v0.8, F-37, Sean 2026-12-01).** D2 code (AI policies, delegated subsystems, the projection, the Advisor) sees the economy through `EconView`: official GDP, inflation and unemployment; budget, debt, yields, spread, rating, reserves and arrears (these are market or accounting facts, not estimates); the polity's beliefs; last year's observations. It has no accessor for true π, true or shadow GDP, the seed or `Truth` (ECO-104; WS-02 P-02-E1 puts `EconView` in `PolityView` and makes `gdp` read `gdp_official` there). Inside the tick the model's own equations use truth, except the central bank's rule, which uses the belief mean r̂* (§3.4).
- **Projection:** `econ::project(view: &PolityView, draft: &BudgetDraft, horizon) -> Projection` runs the same step functions from the view's official state, with shocks at their means, the current regime frozen, and parameters at the belief means (mid case), with a pessimistic and an optimistic case at ±1σ on the three most influential subjects. It returns summary paths, warning-band forecasts and incidence per `EconKey`. It uses `PolityView` only, so ARC-012 (no access to `&Truth`) is compile-enforced. AI budgeting uses the same function (§3.17). Belief error matters little for 12-month GDP and bites at 5–10 years through `d_lim` and `m_G` (F-34).

### 3.12 Corruption and planned-economy settings (option a, per Sean)

A planned economy is the market model with policy settings. The economy does not fully follow the state; corruption drives the gap between directive and outcome.

| Setting | Effect |
|---|---|
| `investment_directive` (share of GDP, sector split) | Replaces the market `i_rate`. Achieved = directive × (1 − slippage), slippage = min(0.9, 0.5·corruption + β_mis·½Σ_s |sh_s^dir − sh_s^mkt|) [D], where `sh^mkt` is the sector split the market rule would choose (equal net returns, §3.1) and β_mis = 0.5 [D] (v0.8, F-36): directing investment away from where it earns most wastes part of it |
| `price_controls ∈ [0,1]` | See the price-control block below (v0.8, F-28, F-36) |
| `state_ownership_s` | SOE profits go to the budget (an SOE revenue line) instead of capital-key incomes; an X-inefficiency TFP penalty `x_ineff` (default 15% [D]), relative to the start ownership (§3.1, F-26), and soft-budget-constraint subsidies |
| `capital_controls` | Caps flight; lowers access-weighted openness and diffusion |
| Corruption | Budget leakage (§3.6), shadow-economy share (§3.5), directive slippage, statistics bias (via WS-04 `stat_bias`) |
| `wage_grid ∈ [0,1]` (v0.8, F-31) | Pulls σ_L* toward σ_grid (§3.5): planned wage compression |

**Price controls (v0.8, F-28, F-36) [D].** With `pc` the control level and `π_m` true monthly inflation:

```
measured π_m = (1 − pc)·π_m + rel_m                                       sets P and official statistics; expectations use A = max(CBI·C_m, pc) (§3.4)
o' = max(0, o·(1 − λ_o/12)/(1 + g_nom,m) + pc·π_m) − Δo_rel                overhang o = O/Y: accrues from true π (either sign), leaks λ_o = 5%/yr to queues and black markets, diluted by nominal growth
Δo_rel = o·max(0, pc_prev − pc)/pc_prev                                    a cut in pc moves its proportional share of o to the release pool (0 if pc_prev = 0)
pool' = pool + Δo_rel − rel_m,   rel_m = pool·(1 − e^(−1/3))                 the pool enters the price level with a 3-month e-folding time: a 6–12-month burst
```

Shortage index = o (lowers `real_disp_income` for every key, §2.4). A partial relaxation (0.8 → 0.4) releases half the overhang; full decontrol releases all of it. Calibration (M2(a) P3, F-28): S10 (pc 0.8 for 1970–89, lifted 1990) passes all three ECO-034 criteria in 98% of runs, median overhang 0.20 of GDP in 1989 (Soviet late-1980s estimates ≈ 20–30% [R]), median peak 120%/yr; S02 (pc 0.6) spends 82% of run-months in the 10–30% shortage band.

### 3.13 Macro tier (SYS-006, P-7)

Macro polities carry `MacroEcon { y_real, pop, debt_d, debt_f, treasury, i_eff, credibility, tfp_gap, def_share }`:

```
ln y_nr' = ln y_nr + (g_pop + g_front + θ q_abs ln(y_front/y_pc) + z)/12 − β_inf max(0, π_arch − π_thr)/12     non-resource output
y        = y_nr + ρ_i                                                       (v0.4, P-03g)
pop'    = pop · (1 + (b(y_pc) − m(y_pc) + mig)/12)          b, m from the same TFR and e0 curves applied to a template age structure
d'      : same yield function (§3.7), with a fiscal reaction function pb = pb0 + ρ_B (d − d_ref) + (royalty + SOE take)/y [R: Bohn-type, ρ_B = 0.03]
def_share = base_arch × {Peace 1, Tension 1.3, War 2.0}[macro_posture]     → defense spending to WS-11 (v0.8, P-03-D1; WS-06 §4.10.2, DIP-081) [D]
```

Macro polities also pay and receive reparations (§3.6) from `treasury` and their primary balance, and take part in territory transfers and absorption (§3.18) through `pop`, `y_real` and debt. Latent colonial polities (WS-08a WLD-026) are macro polities like any other. **Rents (v0.9, P-03-K1):** macro polities carry no FX or price level, so WS-08c books their ρ_i, royalty and SOE take in real RC (e_i/P_i = 1), the unit of `y_real`. They issue no `Survey` or `DevelopDeposit` (WS-08c §4.10), so they bill no `resource_development` or `exploration` demand.

Tier switch (R7): demote copies conserved values. Promote calls `disaggregate` with a content template by archetype and income level (age pyramid shape, sector shares, K/Y, distribution shape, maturity at i_eff = y), rescaled so that gdp, population, gov_debt and treasury match.

### 3.14 Damping and stability strategy (decision 3, R-2)

Runaway paths we must control: the debt spiral (i > g with deficits), hyperinflation, population explosion or collapse, inequality divergence, tax-base collapse, and FX/reserve spirals.

1. **Stable by construction:** diminishing returns plus depreciation (Solow convergence); σ < 1; every slow shape variable uses partial adjustment toward a bounded target; saturating forms (logistic spread, bounded TFR, e0, α, shadow share); every AR coefficient < 1.
2. **Behavioral damping for AI and macro polities only:** a Bohn fiscal reaction (ρ_B > 0) and the Taylor principle (effective φ_π > 1 when CBI is high). The player is not damped, so spirals are reachable by policy, but slowly: rollover over M years and credibility smoothing (TNO feel).
3. **Soft limiters with legible causes:** the market absorption curve, arrears, reserve rationing, the bailout facility. All continuous, all explained.
4. **Numerical:** explicit monthly Euler steps with every `λ·Δt < 1`. The prototype checks the spectral radius of the linearized monthly map (< 1 for baseline settings).
5. **Last-resort clamps:** finiteness (ARC-023) plus range clamps (|monthly π| ≤ 10,000%, d ≤ 10, y ≤ 100%). Each clamp hit emits `ClampHit`. Baseline runs must have zero clamp hits.

### 3.15 Decision 2 summary: update cadence

| Variable group | Cadence | Rationale |
|---|---|---|
| Output, gap, inflation, policy rate, yields, debt, revenue accrual, spending, trade flows, FX, reserves | Monthly | Player feels the monthly turn; financial variables move fast |
| Capital stocks | Monthly (cheap) | Avoids annual jumps in output |
| Sector reallocation, distribution shape, structural observations | Annual (fiscal-year rollover) | Slow; annual removes noise and cost |
| Demographics | Annual, single-year ages | Exact aging (no band diffusion); population interpolated monthly |
| Budget and tax schedule | Annual (with monthly discretion within band) | Sean's cadence decision; continuing resolution on failure |

Budget [D]: ≤ 20 ms for R2–R4 at the Core counts, player + 5 high-fidelity AI (6 HF) and macro polities to 55 in total (WS-02 §5; D-17a, P-03-R3). That leaves ≈ 3 ms per high-fidelity polity with macro work < 1 ms (ECO-120); the WS-02 bench rerun (P-02-R6) confirms it, and a breach goes back to WS-02 rather than cutting the model. Tests and CI smoke run at `ai_high` = 3. Estimate: high-fidelity monthly work is ~10⁴ flops per polity; the 32,768-household panel (one sort plus per-household taxes, ≈ 2 ms per polity-year, scaled from 0.5 ms at 8,192 [D estimate]) and the five-group wealth update runs on schedule, shape or role-share change, normally once a year; demographics once a year. Projection runs outside the tick (UI on demand) or inside D2 for AI (WS-06 budget).

### 3.16 UI data (progressive disclosure)

- **Summary (rounded):** real GDP growth, inflation, unemployment (0.1 pp); debt/GDP, deficit/GDP (1 pp); 10-year yield and spread (10 bp); credit rating; interest/revenue (1 pp); treasury in months of spending (0.5); active warning bands; projection fan for debt/GDP and inflation (mid/low/high).
- **Detail:** full schedule editor; incidence table (bin × tax); effective average/marginal rates; pre/post Gini and top shares; spending by line with leakage; debt-change and yield breakdowns; sector table; cohort pyramid (5-year bands); structural beliefs with σ.
- **Tier (v0.9, P-03-U1, WS-09 S-TRS-6):** the detailed incidence-table screen and the cohort-pyramid screen are **Full**. Their data stay Core: incidence by tax × bin (ECO-045) and the cohort counts are computed and published in Core, and the Core UI shows them in the summary and the budget screen's totals.

### 3.17 AI economic policy: `econ::ai_orders` (v0.8, P-03-D2)

WS-03 hosts the economy's `AiPolicy` in WS-06's `AI_POLICIES` (entry `"eco"`, WS-06 §3.7). It runs in D2 for every high-fidelity AI polity and for the player's `econ` entry when it is `Auto`, and `ai::advise` runs it for `Advisor`. It reads only `PolityView` (official statistics, §3.11) and the `Strategy` WS-06 passes in (`def_share_target`, `stance`, the rebel-support plan), and emits only WS-03 orders, which pass WS-04's gate like any other. Macro polities don't run it; their fiscal reaction is the §3.13 Bohn rule. The default rule is WS-06 §4.9.4, adopted as written [D]:

| Order | When | Rule |
|---|---|---|
| `EnactBudget` | once a year, two months before the fiscal year | Last year's draft, with: defense lines = `def_share_target` × projected GDP (split over personnel, O&S, procurement and R&D in last year's proportions); `intelligence` = 3% of defense [R] + the planned rebel-support spend (WS-06 §4.14.2); every other discretionary line scaled so the primary balance hits the Bohn target `pb* = clamp(ρ_B·(d − d_ref), −5%, +6%)` (ρ_B 0.03, d_ref 0.6 [R]; the M2(a) AI rule). Then one `project` call over 24 months; if any warning band is forecast in the mid case, scale non-defense discretionary lines down 5% and retry once. |
| `Supplemental` | monthly, at stance War | Defense lines up to `def_share_target` × GDP when the enacted budget falls short |
| `AdjustTax` | monthly | Within the discretion band, toward the deficit target: ±0.5 pp on the broadest tax (VAT/sales, else personal income) when the 12-month official deficit misses the target by > 1 pp [D] |
| `SetMonetary` | monthly, only if CBI < 0.5 | `policy_rate_pref` = the Taylor rule on official π and the belief r̂*; `financing_share` 0 [D] |
| `DrawBailout` | monthly | When FX reserves < 2 months of imports and `bailout_offer` exists: draw enough to restore 3 months [D] |
| `IndustrialConversion` | monthly, at stance War | Move industry capital to defense while defense utilization is 1 and unfilled demand > 10% of capacity, 5% of industry K per order [D] |

Owners may refine their rule without changing WS-06 (WS-06 §4.9.4). ECO-160 tests it; DIP-076 tests the WS-06 side. Behavioral damping for AI polities (§3.14 item 2) is this rule.

### 3.18 Territory transfer and absorption (v0.8, P-03-D4)

WS-06 changes region ownership in R1 (`transfers`, and the `absorbed` list for annexations, WS-06 §4.6.1, §4.7.9). WS-03 follows in the same tick: capital in R3, everything else in R4, so the totals are conserved before R7.

- **Region share.** A region's economic weight in its owner is `w_r = 1/n_land(owner)` by default, or WS-08a's optional `pop_weight` when set (WS-08a §3.6). The same `w_r` serves nuclear damage (§3.3).
- **Transfer** of region r from loser L to gainer G: G gains and L loses `w_r` of L's cohorts (every age and sex), sector capital `K_s`, public capital, and resource holdings follow the deposits (WS-08c). High-fidelity sides: G's household panel is rebuilt at the next annual step from G's updated groups; L's and G's group means are rescaled by the moved share of `W_hh` (wealth moves with people, pro rata across groups [D]). Macro sides: `pop` and `y_real` move by `w_r` (`y_real` at L's per-capita level), and `tfp_gap` is population-weighted. Debt stays with L. Each moved quantity is one breakdown term (`territory_transfer`) on both sides.
- **Absorption** of y by x: every block of y merges into x (cohorts, capital by sector, public capital, the five wealth groups population-weighted, resource holdings; macro y contributes its `pop` and `y_real`). y's debt is **repudiated**: `D_d` and `D_f` go to zero with a `DebtRepudiated` event (its holders are the creditors; with no bilateral holdings in the MVP, the loss lands on y's domestic bond holders, whose wealth is already merged into x) and an `eco.debt_repudiated` notification; y's treasury and FX reserves go to x. x's credibility is unchanged [D]. y's beliefs and `Truth` stay in place for a dead polity (WS-02 §3.2). y's military personnel are already in its cohorts, so WS-11's P-11-D1 (personnel into x's population) needs no WS-03 step beyond the merge.
- **Conservation:** population and capital of x + y (or L + G) are equal before and after within 1e-9 relative (DIP-069, ECO-161, ECO-162).

## 4. Requirements

Tolerances: "rel" = relative. All tests run with fixed seeds. "Shocks off" means every stochastic term is at its mean. Tier per `docs/specs/README.md` § Tiering: Core rows SHALL, Full rows SHOULD; a Full row's Core default is stated in its acceptance criterion or in the annex.

| ID | Requirement | Acceptance criterion (testable) | Trace | Tier |
|---|---|---|---|---|
| **Structure** |||||
| ECO-001 | `EconBlock` SHALL have sub-blocks `shock`, `prod`, `fin`, `dist`, `demo` (high fidelity) or `macro` (macro tier), each with one writer stage. | Compile: R2–R4 functions return only their sub-block types; ARC-021 swap test passes with a stub WS-04 in the same stages. | ARC-021, P-4 | Core |
| ECO-002 | WS-03 SHALL run only in R2 (shocks), R3 (production), R4 (finance, monetary, distribution, demographics), R7 (tier) and, as pure functions, D1/D2. | ARC-020-style trace test: WS-03 functions appear only in R2–R4 and R7 (tier) in the per-tick stage log. | ARC-020 | Core |
| ECO-003 | All WS-03 randomness SHALL use `"eco"` streams with enumerated purposes; the global factor uses entity `u64::MAX`. | Adding a stub subsystem drawing 1,000 values leaves every WS-03 output bit-identical (ARC-032 pattern); duplicate key panics in test builds. | SYS-002, ARC-032 | Core |
| ECO-004 | `Aggregates` SHALL gain `gov_debt` and `treasury` in reference currency (closes OQ-A4) and `gdp_official` (v0.8), all public. | ARC-080 extended: after each tick every alive polity has finite `gov_debt`, `treasury` with breakdowns; values equal Σ domestic + FX debt × FX rate within 1e-9 rel. | SYS-006 | Core |
| **Production** |||||
| ECO-010 | Sector output SHALL follow CES with labor-augmenting tech, public capital and the WS-05 multiplier; σ = 1 reduces to Cobb-Douglas. | Unit: with σ = 1 − 1e-9 and σ = 1 exactly, output matches the Cobb-Douglas formula within 1e-6 rel; for σ = 0.6, matches a hand-computed value within 1e-12 rel. | §3.1 | Core |
| ECO-011 | Output growth SHALL have a breakdown into capital, labor, h, TFP, public capital and interaction terms that sums exactly. | For 1,000 random inputs, Σ terms = Δ ln Y within ARC-041 tolerance; interaction term < 5% of |Δ ln Y| when factor changes < 2%. | SYS-004, P-3 | Core |
| ECO-012 | Capital SHALL converge to the Solow steady state. | Deterministic one-sector run, shocks off, constant s = 0.2, n, g, δ: K/Y within 2% of s/(δ + n + g) after 100 years (an accumulation identity, so it holds for any σ). | R-2 | Core |
| ECO-013 | Sector reallocation SHALL produce structural transformation. | Shocks off, exogenous A growth so income per capita rises ×4: agriculture employment share falls by ≥ 50% of its start value; services share rises. | §3.1 | Core |
| ECO-014 | Labor-augmenting tech SHALL catch up to the frontier at a speed set by absorptive capacity. | Two polities, A_follower = 0.25·A_frontier, q_abs = 1: the log gap halves in ln 2/θ years ±10%; with q_abs = 0 it does not shrink. | §3.1 | Core |
| ECO-015 | Defense and space output SHALL equal min(capacity, demand); capacity and utilization are exposed to WS-05. | Demand = 2 × capacity → output = capacity, utilization = 1, unfilled demand reported = capacity; demand = 0.5 × capacity → utilization = 0.5. | WS-05 | Core |
| ECO-016 | Industrial conversion SHALL move capital with loss c_conv over T_conv months. | Convert 10% of industry K: after T_conv, defense K gained = 0.1·K_ind·(1 − c_conv) within 1e-9 rel; total K lost = c_conv share. | WS-11 | Core |
| ECO-017 | Inflation above π_thr SHALL reduce TFP growth. | Shocks off, π held at π_thr + 10 pp for 10 years: A ends lower than the π = π_thr run by β_inf·0.10·10 in log terms within 1e-9. | §0 | Core |
| **Shocks & regimes** |||||
| ECO-020 | Regimes SHALL follow the content Markov matrix, with stress raising the exit from Expansion. | 10⁵ months at S = 0: empirical transition frequencies within ±10% rel of the matrix; at S = 1, p_ER = p0·exp(k_S) within sampling error (3σ). | §3.3 | Core |
| ECO-021 | Shock distributions SHALL match §3.3. | 10⁵ draws each: Normal shocks' mean within 0.02σ and σ within 2%; Student-t (ν = 4) fraction of |x| > 3·scale within ±10% rel of the theoretical t₄ tail probability; AR(1) ρ estimate within ±0.01. | §3.3 | Core |
| ECO-022 | Polity shocks SHALL share the non-commodity world factor with loading λ_w (v0.4). | 20 polities × 10⁴ months: mean pairwise correlation of ε_π within λ_w² ± 0.03; the correlation of f_g and f_w innovations within ρ_gw ± 0.03. | §3.3 | Core |
| ECO-023 | `f_g` SHALL reach economies only through WS-08c channels. | With WS-08c disabled (no deposits, n_k = 0), every WS-03 output is bit-identical when f_g is replaced by any other series. | §3.3, WS-08b OQ-S2 | Core |
| ECO-024 | Destruction SHALL apply once per source, including countervalue nuclear use (§3.3). | Unit: one 1 Mt countervalue warhead on a region with w_r = 0.1 destroys 0.1·(1 − e^(−0.05)) of every sector's K and kills 0.1·(1 − e^(−0.03)) of every cohort within 1e-12; counterforce use changes no WS-03 state; the K drop appears in R3 and the deaths in R4 of the tick after the event, each as one breakdown term; private wealth falls with private K. | P-03n, WS-11 §4.11.3 | Core |
| **Demand, prices, monetary** |||||
| ECO-030 | The IS gap SHALL respond to discretionary spending with multiplier m_G. | Shocks off, Expansion, r_real = r*, gap 0, base fixed: +1% of GDP discretionary spending sustained for 12 months → gap(12) = m_G · 0.01 · (1 − ρ_g^12) within 1% rel (soft capacity saturation, v0.7). | §3.2 | Core |
| ECO-031 | Expectations anchoring SHALL depend on CBI, monetary credibility and price controls. | One-off +5 pp cost shock, shocks otherwise off: CBI = 1, C_m = 1 → |π − π*| < 0.5 pp within 24 months; CBI = 0 → > 0.5 pp after 36 months; CBI = 0, pc = 0.6 → A = 0.6 within 1e-12 (F-28). | §3.4 | Core |
| ECO-032 | The policy rate SHALL follow the blended Taylor rule with smoothing and the floor. | Unit: given inputs, i(t+1) equals the formula within 1e-12; i never below i_zlb. | §3.4 | Core |
| ECO-033 | Hyperinflation SHALL emerge from monetary financing beyond the seigniorage maximum. | Shocks off, CBI = 0: financing at 0.5 × max seigniorage → π stays < 100% annual for 20 years (v0.7, F-20: at 0.8–1.0× the stable steady state is already 100–180%, on the seigniorage hump); at 1.5 × → monthly π ≥ 50% within 8 years. | §3.4, R-2 | Core |
| ECO-034 | Price controls SHALL suppress measured inflation, accumulate a leaking overhang and release it in proportion to the cut in control (§3.12). | Planned archetype, pc = 0.8 for 20 years: measured π ≤ 0.2 × true π on the 20-year window mean (v0.8, F-39: checked month by month the ratio fails in deflation months); overhang/GDP ≥ 10%; set pc = 0 → annual π ≥ 50% within 12 months. Partial relaxation pc 0.8 → 0.4: half the overhang moves to the release pool within 1e-9 rel and the other half stays; the pool decays with e-folding 3 months (F-36). | §3.12 | Core |
| ECO-035 | Unemployment SHALL follow Okun's law. | Unit: gap = −2% → u = u* + 1 pp (β_okun = 2) within 1e-12. | §3.2 | Core |
| **Distribution & tax** |||||
| ECO-040 | Labor income and wealth marginals SHALL be lognormal-body/Pareto-tail (wealth with a zero-wealth mass p0); the 20 income vigintile bins come from the panel; wealth top shares are analytic. | Bin population shares = 0.05 each (± the largest household weight); income shares sum to 1 within 1e-12; analytic wealth top-1% share matches a 10⁶-point quadrature within 1e-4; with the US parameter set, top 10%, top 1% and bottom 50% wealth shares equal the Fed DFA targets within 0.002. | §3.5 | Core |
| ECO-041 | Shape parameters SHALL move by partial adjustment toward bounded targets, including the wage grid (§3.5). | Step change in target: after 1 year the parameter has moved λ_d of the gap within 1e-9; values never leave bounds (σ_L [0.4, 1.2], α_L [1.3, 3.5]) over 10⁴ random target sequences; wage grid g_w = 1 → σ_L* = σ_grid within 1e-12 (F-31, F-38). | R-2 | Core |
| ECO-042 | Every tax SHALL be content-defined and computed per panel household; revenue = Σ households = Σ bins. | A test schedule adding a new bracket loaded from RON changes revenue with no code change; Σ bin revenue = total within 1e-9 rel; a bracket threshold inside a bin produces revenue continuous in the threshold (max jump < 1e-6 of revenue for a 1e-6 threshold move). | P-6, SYS-007 | Core |
| ECO-048 | The household panel SHALL be deterministic, add nothing to the save, and have exact weighted marginals. | Two loads of the same save give bit-identical panels; weights sum to 1 within 1e-12; weighted Σ labor income and Σ wealth equal the analytic totals within 1e-9 rel; the weighted wealth top-10% share equals the analytic value within 1e-6; vs. a 524,288-household reference, the §3.5 error budget holds (bin wealth ≤ 5%, top-1% income ≤ 0.005, top-bracket base ≤ 3%); the `World` postcard size is unchanged with and without the panel. | §3.5, SYS-002 | Core |
| ECO-049 | The joint income–wealth profile SHALL match the US calibration. | With the §3.5 US parameter set: log RMSE of mean wealth by income group vs. SCF 2022 ≤ 0.25, total-income top 10% share in [0.43, 0.50], top 1% in [0.17, 0.23]; Σ_k pop_k·wealth_k = W_hh within 1e-9 rel. | §3.5, WS-04 OQ-G7 | Core |
| ECO-043 | Reported income SHALL respond to marginal rates with the ETI, so Laffer behavior emerges. | Top bracket over a Pareto tail with a = 2, e = 0.25: revenue from that bracket maximized at τ* = 1/(1 + a·e) = 0.667 within ±0.01 (grid sweep, step 0.005). | §3.5 | Core |
| ECO-044 | Non-indexed brackets SHALL produce bracket creep. | 10% inflation, real incomes constant, non-indexed: effective rate of bin 10 rises; indexed: unchanged within 1e-12. | §3.5 | Core |
| ECO-045 | Incidence outputs (revenue by tax × bin, effective rates, Ginis) SHALL exist and be consistent. | Revenue by tax × bin sums to total revenue; post-tax Gini ≤ pre-tax Gini for any schedule with non-negative marginal rates increasing in income and positive transfers to the bottom; effective rates in [0, 1]. | §3.5, §3.16 | Core |
| ECO-046 | The shadow-economy share SHALL follow its function and bounds. | Unit: formula reproduced within 1e-12; share ∈ [0.05, 0.65] for 10⁴ random inputs; shadow output is excluded from every tax base (revenue unchanged when shadow output changes with official base fixed). | §3.5 | Core |
| ECO-047 | Corruption SHALL leak discretionary spending into rents. | corruption = 0.5, c_leak = 0.4: effective real spending = 0.8 × appropriation; rents output = 0.2 × appropriation within 1e-9 rel. | §3.6, P-8 | Core |
| **Budget & debt** |||||
| ECO-050 | The annual budget SHALL take effect at fiscal-year start; a failed budget continues last year's. | Enacted in month 11 with FY start month 1: no change until month 1; WS-04 stub rejects → schedule identical to prior year. | §2.5 | Core |
| ECO-051 | Monthly tax adjustments SHALL be limited to the discretion band. | Cumulative AdjustTax beyond ±band in one FY is rejected with an event; within band applied next tick. | §2.5 | Core |
| ECO-052 | Mandatory lines SHALL follow their formulas. | Pensions doubled when retirees double, other inputs fixed (within 1e-12 rel); unemployment benefits rise with u at fixed rate; interest = i_eff × D. | §3.6 | Core |
| ECO-053 | The budget and financing identity SHALL hold every month. | Revenue + reserves drawn + money financing + bonds + bailout + arrears = spending + interest + repayment within 1e-9 rel for 10⁴ random months. | §3.6 | Core |
| ECO-054 | The debt-change breakdown SHALL sum exactly. | Σ terms of Δd = d(t+1) − d(t) within ARC-041 tolerance for 10⁴ random months. | SYS-004 | Core |
| ECO-055 | Effective interest rates SHALL converge to the market yield with time constant M. | Yield stepped +2 pp, no new borrowing: after M years, i_eff has closed 1 − e^(−1) ± 0.03 of the gap. | §3.6 | Core |
| ECO-056 | Reserves and auto-repay SHALL behave per the debt rule. | Surplus with auto_repay on: debt falls by the surplus; off: treasury rises by it (within 1e-9 rel). | §3.6 | Core |
| **Bonds & credibility** |||||
| ECO-060 | The yield SHALL have the components in §3.7, each in the breakdown. | Σ components = y within 1e-12 (when above floor); for d ≪ d_eff, ∂y/∂d = β_d ± 0.2 bp/pp. | §3.7, P-3 | Core |
| ECO-061 | The nonlinear spread SHALL be zero at d = 0, monotone, saturating, and steep near the limit. | S_nl(0) = 0; S_nl increasing on [0, 5]; S_nl(5) < S_max; marginal slope at d_eff ≥ 5 × β_d. | §3.7, R-2 | Core |
| ECO-062 | Credibility SHALL move asymmetrically toward its target. | Target 1 from 0: reaches 0.5 in 5 years ± 0.25; target 0 from 1: reaches 0.5 in 1 year ± 0.1. | §3.7 | Core |
| ECO-063 | The rating SHALL be a monotone map of the spread. | Rating band never improves as S_nl increases over a 1,000-point sweep. | §3.7 | Core |
| ECO-064 | Issuance beyond market capacity SHALL raise the marginal yield continuously. | y_issue is continuous and non-decreasing in issuance; equals y for issuance ≤ b_cap. | §3.6 | Core |
| ECO-065 | Financing gaps SHALL resolve continuously with no hard default. | Sweeping need from 0 to 20% of GDP in 1,000 steps: every financing source is continuous in need (max jump < 1e-6 × need step × 10); arrears > 0 only when y_issue would exceed max_yield. | Sean: soft | Core |
| ECO-066 | Warning bands SHALL emit events with hysteresis and one registered notification kind each (§3.8), and SHALL never change equations. | Scripted path crossing each enter/exit threshold yields exactly one enter and one exit event, and exactly one notification at entry with the §3.8 kind and severity, audience the polity and `link` the band variable's breakdown; every §3.8 band has an `eco.*` kind registered in `notify::KINDS` (ARC-027); a run with bands disabled is bit-identical in state (excluding `events` and `notifications`). | §3.8, R-1 | Core |
| ECO-067 | The bailout facility SHALL raise conditionality continuously. | Drawing 0–30% of GDP: CI = min(1, stock/0.15) within 1e-12; CI exported to WS-04. | §3.7 | Core |
| **Trade & FX** |||||
| ECO-070 | Trade flows SHALL use the WS-06 access matrix. | Embargo by the largest partner (a = 0 from year 20): 2 years later GDP is 1–5% below a no-embargo run with the same seed (median over 200 seeds), and 12-month π is +1 to +4 pp higher in year 1. | §3.10 | Core |
| ECO-071 | FX rates SHALL follow PPP plus a spread term; foreign purchases are paid from FX reserves. | Unit: e_ij formula within 1e-12; a WS-05 foreign purchase of X (seller currency) reduces reserves by X × e within 1e-9 rel; reserves < 3 months of imports → purchases rationed pro rata, continuous in reserves. | WS-05 | Core |
| **Demographics** |||||
| ECO-080 | Demographics SHALL be a single-year, two-sex cohort-component model stepped annually, with exact accounting. | pop(y+1) = pop + births − deaths − war deaths + net migration within 1e-9 rel; every cohort non-negative. | §3.9 | Core |
| ECO-081 | Interfaces SHALL use 5-year bands. | Band aggregation of single-year cohorts sums exactly; content 5-year schedules interpolated to single years reproduce band totals within 1e-9 rel. | §3.9 | Core |
| ECO-082 | Mortality SHALL hit the target life expectancy. | For 100 random (y_pc, health tech) inputs, the life table e0 equals the Preston target within 0.1 year. | §3.9 | Core |
| ECO-083 | Fertility SHALL be bounded and fall with income. | TFR ∈ [1.0, 7.5] for 10⁴ random inputs; shocks off, income ×4 over 50 years from TFR 6 → TFR < 2.5 at the end. | §3.9, R-2 | Core |
| ECO-084 | The recruitment pool SHALL go to WS-11 and the manpower draw come back. | Pool = Σ pop ages 15–49 by sex and band (exact); drawing 5% of men 20–24 cuts the labor force next tick by that count × participation (within 1e-9 rel). | WS-11 | Core |
| ECO-085 | Aging SHALL raise mandatory spending. | Old-age dependency doubled, everything else fixed: pension + health spending rise by the formula's factor within 1e-9 rel. | §3.6 | Core |
| ECO-086 | Captured personnel SHALL stay in the population, leave the labor force, and return to it when their war ends. | WS-11 stub exports 10,000 captured men aged 20–24: population unchanged; labor force lower by 10,000 × participation within 1e-9 rel the next tick; when the stub war ends, the labor force recovers in the next R4 and the stock is 0. | P-03n, WS-11 OQ-F9 | Core |
| ECO-087 | Educational attainment by sex and band SHOULD be cohort-embodied and driven by education spending per student (annex §E); Core publishes the archetype's content table. | Core: the WS-11 output equals `attainment_start` every tick. Full, shocks off: doubling education spending per student raises the secondary share of the cohort entering at 15 by the logistic's response within 1e-9 and leaves older cohorts unchanged; shares age with the pyramid; archetype A, ages 25–29 in 1955, within ±10 pp of F-29's values. | P-03o, F-29, WS-11 FRC-027 | Full |
| **Wealth dynamics (v0.3)** |||||
| ECO-140 | Group wealth SHALL follow the stock-flow identity and the national-accounts anchor. | For 10⁴ random years: W_g' − W_g equals Σ flows within 1e-9 rel before rescale; Σ_g pop_g W_g' = W_hh within 1e-9 rel after; each group's share breakdown sums exactly (ARC-041). | §3.5, P-3 | Core |
| ECO-141 | Group means SHALL stay ordered and shares bounded. | 10⁴ random policy sequences × 105 years, shocks on: B50 < M40 < U9 < T09 < T01 every year; top-10% share ∈ [0.30, 0.90]; no `ClampHit`. | R-2 | Core |
| ECO-142 | The wealth marginal SHALL reproduce the five group means exactly. | Weighted panel group means equal W_g within 1e-9 rel; the quantile function is non-decreasing and continuous at p50, p90, p99 and p99.9. | §3.5 | Core |
| ECO-143 | Each Core policy channel (estate tax, real bond return, equity prices) SHALL move wealth in the documented direction. | Shocks off, 20 years after a one-time change vs. baseline: estate tax +20 pp → T01 share lower; real bond return −3 pp for 20 years → M40 share lower (v0.6, F-8: with modern portfolios U9's share can rise as M40 falls); q_E +50% → top-1% share higher. (The funded-pension, LTV/deductibility and social-housing channels moved to ECO-148 in v0.8.) | §3.5 | Core |
| ECO-144 | The US and UK paths SHOULD reproduce the direction and size of the historical change (prototype check; annex §C.2). | Scripted policy paths (§3.5 table), median of 200 seeds: US top 0.1% share in 1978 ∈ [0.05, 0.10], 2012/1978 ratio ≥ 2, 2012 ∈ [0.13, 0.24], and 1955→1978 not rising by > 0.01; UK measured top-1% share in 1970 ∈ [0.15, 0.25] and below the US value. | §3.5 | Full |
| ECO-145 | The same tax-transfer system SHOULD yield NL-like and BE-like wealth outcomes from pensions and housing alone (prototype check; needs ECO-148). | Two polities with identical schedules, differing only in funded pension share, social housing and mortgage regime, after 40 years: both income Ginis ∈ [0.25, 0.31]; NL-like measured top 10% ∈ [0.55, 0.65] and top 1% ∈ [0.19, 0.29]; BE-like top 10% ∈ [0.39, 0.49] and top 1% ∈ [0.08, 0.16]; NL-like augmented Gini at least 0.15 below its measured Gini. | §3.5 | Full |
| ECO-146 | Measured and true wealth SHOULD diverge under high estate taxes (prototype check). | UK-like path 1955–1975: true top-10% share minus measured ∈ [0.2, 0.45] × the measured decline. | §3.5 | Full |
| ECO-147 | Wealth transitions SHALL take decades, not centuries. | Top rate 70% → 28% at year 0, everything else fixed: half of the eventual change in T01 share is reached in 15–35 years. | §3.5, R-1 | Core |
| ECO-148 | Housing and pension instruments SHOULD move wealth in the documented direction (annex §D); Core holds homeownership and the funded share at archetype values. | Core: the orders are accepted and stored, `own` and `f_p` unchanged, augmented = measured within 1e-12. Full, shocks off, 20 years after a one-time change vs. baseline: funded pension share 0 → 1 → B50+M40 measured share lower and augmented share within ±0.02 of baseline; LTV cap 0.8 → 1.1 with full deductibility → B50 share lower; social housing +1% of GDP → homeownership lower. | §3.5, annex §D, split from ECO-143 (v0.8) | Full |
| **Resource hooks (v0.4, WS-08b; resource model now WS-08c)** |||||
| ECO-150 | Rents SHALL enter agriculture & extraction output additively, with a per-kind breakdown. | Unit: Y_ext = Y*_CES,ext(1 + gap) + ρ_i within 1e-12; ρ_i = 0 → output identical to v0.3; breakdown terms per kind sum to ρ_i (ARC-041). | P-03a | Core |
| ECO-151 | The rent split SHALL be booked once and only once. | Royalty + SOE take reach their revenue lines; diverted rents appear in the corruption-rents output and in no `KeyOutcome` income; private rent appears in capital income; Σ of the four = ρ_i within 1e-9 rel. Royalty is not in any per-household tax base. | P-03b–d, k | Core |
| ECO-152 | Resource equity SHALL enter wealth without double counting. | W_hh rises by exactly P·ΔV_res when only V_res changes (within 1e-9 rel); the resource line's return in Ret_g equals the private payout, with no r_E term on V_res; Σ_g of resource gains = ΔV_res; with σ = 1 (state-owned), household wealth is unchanged by rents. q_E is unchanged by a V_res shock (shocks off). | P-03j | Core |
| ECO-153 | Commodity net positions SHALL reach NX, reserves and import prices. | NX and FX-reserve breakdowns each contain a commodity term = n·p·e/P within 1e-9 rel; c_m = 0 → import-price term identical to v0.3. | P-03e | Core |
| ECO-155 | `extraction_share` and the rents split SHALL be published for WS-04. | Unit: extraction_share = min(1, extraction_va/Y_ext) within 1e-12, 0 when Y_ext's extraction_va = 0; leakage + resource_diversion = corruption-rents amount within 1e-9 rel; resource_diversion = WS-08c `ResourceIncome.diverted`. | WS-04 OQ-G11 | Core |
| ECO-154 | Macro polities SHALL carry rents. | Unit: y = y_nr + ρ_i with ρ_i in real RC (e/P = 1, P-03-K1); pb includes (royalty + SOE)/y; tier round trip conserves gdp including rents (ARC-081). | P-03g | Core |
| **Interfaces** |||||
| ECO-090 | WS-03 SHALL consume the WS-04 inputs (cbi, corruption, stat_bias, behavior) and publish `EconOutcomes` for every key. | Stub WS-04 setting cbi 0 → 1 changes the policy-rate breakdown's CBI term; every `EconKey` with pop_share > 0 appears in `EconOutcomes` sorted by key; Transfer and Public keys have `sector = None`; Σ_k pop_k·wealth_k equals W_hh within 1e-9 relative; mean wealth per income bin (all roles pooled) is non-decreasing in bin. (v0.1 required monotonicity within each (sector, role); that is dropped because Transfer keys are legitimately wealthier than their low incomes imply, which is the life-cycle pattern in the data.) | P-8, WS-04 OQ-G7 | Core |
| ECO-091 | Behavior SHALL be projected onto keys by membership. | Unit: mod_k = Σ_f membership·behavior within 1e-12; a faction with invest_sentiment −1 on capital keys lowers i_rate by the content coefficient × its membership. | P-8 | Core |
| ECO-092 | The WS-05 interface SHALL be complete in both directions. | Stub WS-05: M_s = 1.1 raises Y*_s by 10% (shocks off, within 1e-9 rel); R&D funding lines appear in its input deflated by the R&D cost index; procurement from a foreign seller moves reserves (ECO-071). | WS-05 | Core |
| ECO-093 | WS-11 and WS-08c demand SHALL be funded up to appropriation on every line they bill, prorated where lines are shared (P-03l, P-03m, P-03-K1). | Appropriation = 0.7 × demand → funded fraction 0.7 exported; spending = appropriation. `defense_procurement` with WS-05 demand 60, WS-11 demand 40 and appropriation 50 → both funded 0.5, paid 30 and 20 (P-03l). `internal_security` with WS-11 demand 30, non-unit 70 and appropriation 80 → φ_is = 0.8 for both (P-03m). `resource_development` with `capex_state` 40 and appropriation 30 → φ_dev = 0.75 published to WS-08c, paid 30; `capex_private` enters investment in full; `exploration` with `exploration_due` 10 and appropriation 0 → φ_exp = 0, no order rejected (P-03-K1, WS-08c WLD-087). | WS-11, WS-08c | Core |
| ECO-094 | WS-06 SHALL receive the public rating, RER and trade dependence; WS-06 bailout availability gates `DrawBailout`. | A DrawBailout without an available lender is rejected with an event. | WS-06 | Core |
| ECO-095 | The `intelligence` line SHALL publish its paid amount, and `structural_truth` SHALL be a pure accessor of the six true structural parameters. | Appropriation 100, corruption 0.5, c_leak 0.4 → paid amount 80 published to WS-06 (real RC); `structural_truth(truth, j)` equals j's sampled values; no `PolityView` method returns it (`compile_fail`, ARC-012). | P-03-D1, WS-06 §4.5 | Core |
| ECO-096 | Reparations SHALL move FX from payer to payee monthly, with public arrears. | share_gdp 0.02, payer nominal GDP 1,200/yr: payer FX reserves −2 per month and payee +2 (× FX) within 1e-9 rel, a breakdown term in both budgets; payer in arrears → the unpaid amount joins the public reparations-arrears stock and `eco.reparations_arrears` is raised once; payments stop after `months`. | P-03-D1, WS-06 §4.7.5, DIP-057 | Core |
| ECO-097 | Bailout draws SHALL be priced at the lender's rate + 100 bp, the `Fund`'s rate being the population-weighted mean policy rate of high-fidelity polities. | Two high-fidelity polities at 4% and 6% with populations 1:3 → Fund rate 5.5% and y_bail 6.5% within 1e-12; a sphere-anchor lender at 3% → y_bail 4%. | P-03-D1, WS-06 §4.2, DIP-015 | Core |
| **Beliefs & projection** |||||
| ECO-100 | Structural parameters SHALL be per-polity truth, with beliefs that narrow with observation at a rate set by statistical capacity. | Same seed → same truth regardless of polity count order (keyed by polity content ID, drawn from `WorldgenRng::stream` with tag `"eco"`, P-03-A1); belief σ after 20 annual observations < 50% of initial σ at default stat capacity; `stat_capacity` = 1 at `adm_ref` and 2 at 4 × `adm_ref` (bound); a polity's beliefs about another polity change only on a WS-06 intelligence observation. | SYS-005, P-1, P-2 | Core |
| ECO-101 | `project()` SHALL use only `PolityView`. | `compile_fail` doc test: `project` cannot access `&Truth` (ARC-012). | ARC-012 | Core |
| ECO-102 | The projection SHALL be exact when beliefs equal truth and shocks are off, and degrade with belief error. | Beliefs set to truth, shocks off: projected 60-month GDP path equals the simulated path within 1e-9 rel. With belief σ = 30% vs 5%: median absolute 12-month GDP projection error over 200 seeds is larger in the 30% case. | Sean: projection | Core |
| ECO-103 | Official statistics SHALL carry bias and noise and exclude the shadow economy. | stat_bias = 0.2, noise 0, shadow share 0: reported GDP = 1.2 × true and the breakdown has a "statistical discrepancy" term = 0.2 × true; with shadow share 0.3, reported GDP = 1.2 × 0.7 × true. | §3.11 | Core |
| ECO-104 | The decide-stage economic view SHALL carry official statistics only, and the central bank's rule SHALL use the belief mean of r* (F-37). | `compile_fail` doc tests: `EconView` has no accessor for true π, true or shadow GDP, the seed or `Truth`; with stat_bias 0.2 and shadow 0, the view's GDP = `gdp_official` = 1.2 × true and `PolityView::other(p).gdp` returns `gdp_official` (P-02-E1); shifting the belief mean of r* by +1 pp with truth fixed raises i_rule by 1 pp within 1e-12. | P-1, P-2, ARC-012, F-37 | Core |
| **UI data** |||||
| ECO-110 | The summary view SHALL expose rounded headline numbers and the detail view the incidence table, both from the same state. | API returns the §3.16 summary set rounded per its rules and the detail set unrounded; summary values equal rounded detail values. | m1 §1.3 | Core |
| ECO-111 | Every WS-03 displayed variable SHALL be `Tracked` with a breakdown. | `list_vars` contains every §3.16 variable; each passes the ARC-041 sum check every tick of a 120-month run. | SYS-004 | Core |
| **Macro tier** |||||
| ECO-120 | Macro polities SHALL run the §3.13 reduced form. | Shocks off, unit test of each equation within 1e-12; macro tick for 51 polities < 1 ms (bench). | P-7 | Core |
| ECO-121 | Tier switches SHALL conserve gdp, population, gov_debt and treasury. | Promote then demote: each within 1e-6 rel at both steps (ARC-081). | SYS-006 | Core |
| ECO-122 | Macro and high-fidelity versions of the same polity SHALL agree statistically. | 200 seeds, 20 years from the same start: median GDP within 15% and population within 5% between tiers. | SYS-006 | Core |
| ECO-123 | Macro `def_share` SHALL scale with WS-06 `macro_posture`. | Macro polity with base 3%: Peace 3%, Tension 3.9%, War 6% of GDP within 1e-12 (DIP-081). | P-03-D1 | Core |
| **AI policy and territory (v0.8)** |||||
| ECO-160 | `econ::ai_orders` SHALL follow §3.17. | One fixture per §3.17 row: enacted defense lines = `def_share_target` × projected GDP within 1% (DIP-076); `intelligence` = 3% of defense + the rebel-support plan; non-defense lines hit pb* within 1e-9 when no band is forecast and are 5% lower when one is; `DrawBailout` emitted at 1.9 months of reserves with an offer, not at 2.1 or without one; `SetMonetary` only when CBI < 0.5; the policy compiles against `&PolityView` only. | P-03-D2, WS-06 §4.9.4 | Core |
| ECO-161 | A territory transfer SHALL move the region's share of population, capital and wealth, conserving totals. | Transfer of a region with w_r = 0.25 from L to G (both high fidelity): every L cohort and sector K falls by 25% and G's rise by the same amounts; population, Σ K and W_hh of L + G conserved within 1e-9 rel; debt unchanged; same with a macro L (`pop`, `y_real`); a `territory_transfer` breakdown term on both sides. | P-03-D4, WS-06 §4.6.1 | Core |
| ECO-162 | Absorption SHALL merge the absorbed polity's economy into the annexer and repudiate its debt. | After x absorbs y: x's population and capital equal x + y before within 1e-9 rel (DIP-069); y's `D_d` and `D_f` are 0 with one `DebtRepudiated` event and one `eco.debt_repudiated` notification; y's treasury and reserves are added to x's; x's credibility unchanged; y's blocks unchanged after R7. | P-03-D4, WS-06 §4.7.9 | Core |
| **Stability & performance** |||||
| ECO-130 | Baseline batch runs SHALL meet every §6.1 criterion at the §6.0 batch sizes. | At the §6.0 nightly N and live set (`cli batch` in M5, the prototype batch in M2): all §6.1 rows pass. The §6.0 CI smoke batch passes on every PR. | R-2, SYS-003 | Core |
| ECO-131 | Each failure mode SHALL be reachable by policy, on a plausible timescale. | All §6.2 rows pass at the §6.0 N. | R-1, R-2 | Core |
| ECO-132 | WS-03 SHALL stay within its time budget at the Core polity counts. | `bench`: R2–R4 median ≤ 20 ms on the reference machine at the Core counts (player + 5 high-fidelity AI, 55 polities in total; WS-02 §5; D-17a, P-03-R3). | SYS-008, ARC-091 | Core |
| ECO-133 | WS-03 SHALL be deterministic. | Two 1,260-tick runs with the same seed and inputs: identical state hashes (ARC-060 pattern). | SYS-002 | Core |

## 5. Content/data

| File | Schema (Rust type, `deny_unknown_fields`) |
|---|---|
| `content/econ/sectors.ron` | `[Sector { id, alpha, sigma, delta, engel_elasticity, demand_capped: bool }]` |
| `content/econ/taxes.ron` | `[TaxKind { id, base: BaseKind, elasticity, indexed_default }]` |
| `content/econ/spending_lines.ron` | `[Line { id, kind: Mandatory(Formula) | Discretionary, ws_link: Option<String>, leakable: bool }]` |
| `content/econ/regimes.ron` | `Regimes { states, matrix, stress_weights, effects }` |
| `content/econ/bands.ron` | `[Band { id, var, enter, exit, kind, severity }]` (v0.8: the §3.8 notification kind and severity) |
| `content/econ/nuclear_effects.ron` | `NuclearEffects { c_k, c_p, ref_yield_mt, exponent }` (v0.8, §3.3) |
| `content/econ/ai.ron` | `EconAi { bohn_rho, d_ref, pb_clamp, intel_share, retry_cut, tax_step, bailout_months }` (v0.8, §3.17) |
| `content/econ/archetypes/*.ron` | `Archetype { id, d_lim, sigma_struct, marginals: { sigma_l, alpha_l, sigma_w, alpha_w, p0 }, rho_lw, rho_aw, kappa_h, template_pyramid, sector_shares, k_y, wage_grid, own, f_p, attainment_start, adm_ref, def_share_base, ... }` (no CBI: WS-04 owns it; v0.8 adds `wage_grid`, `own`, `f_p`, `attainment_start`, `adm_ref`, `def_share_base`) |
| `content/econ/demography.ron` | Standard life table, fertility shape by 5-year band, participation schedules |
| `content/econ/start_bands.ron` | Band → number maps for the WS-08a fields WS-03 owns (§5.1) |
| `content/settings/<s>/econ_overrides.ron` | Optional per-polity WS-03 overrides (archetype, debt, tax schedule, budget, pyramid shape), keyed by polity ID. WS-08a `start.ron` stays enums-only (WLD-021) |

All parameter defaults in §3 live in content; the code holds formulas only (ARC-010).

### 5.1 WS-08a start-state fields owned by WS-03 (WLD-022)

| Field | WS-03 mapping (numbers set in M2(a) calibration, stored in `start_bands.ron`) |
|---|---|
| `economy.size` (Band) | Monotone band → share of world GDP; the world total is fixed by the 1955 calibration |
| `economy.development` (Band) | Monotone band → GDP per capita; with `size` it implies population. It also selects the archetype marginals (σ_w, α_w, p0, κ_h) and the `template_pyramid` |
| `economy.system` (`Market` · `Mixed` · `Planned`) | `state_own_s` (≈ 0.1 / 0.4 / 0.8 [D]), planning flags (§3.12) and the default price controls. WS-04 consumes the result, and its `gov` preset supplies CBI |

## 6. Verification

Unit and integration tests are named `eco_NNN_*`. M2(a) runs the batch criteria in Python first (`prototypes/economy/`); M5 ports them to `cli batch` tests in CI.

### 6.0 Batch budget (v0.8, P-03-R1, D-9; for the WS-10 gate plan, P-10-E1)

**Unit.** A *polity-run* is one high-fidelity polity simulated 1955–2060 (1,260 ticks). Runs are independent and run in parallel.

**Live set "economy alone".** WS-03 live, with its AI policy (§3.17) running the polity's budget. Stubs: WS-04 fixed `cbi`, `corruption`, `stat_bias` by archetype, behavior 0, budgets pass unless the scenario says otherwise; WS-05 `M_s` = 1 and no foreign procurement; WS-06 access 1 to a stub world demand, posture Peace, a bailout lender only where the scenario names one; WS-08c rents from the archetype D stub (0 for A–C); WS-11 upkeep demand = the archetype's defense share. `f_g` and `f_w` are drawn per run. Multi-polity rows (S04, S09, S16): one world of 3 high-fidelity polities (A, B, C) and 10 macro polities with trade live, counted as 3 polity-runs per world-run (tests at `ai_high` = 3, D-17a). Coupled batches with the other triad subsystems live are WS-10's G1 and G2.

| Batch | Rows checked | N | Live set | Runtime estimate [D] | Where |
|---|---|---|---|---|---|
| Nightly baseline | §6.1, per archetype A, B, C, D | 1,000 polity-runs each (4,000) | economy alone | 1.4–7 h on one core, ≈ 11–53 min on the reference machine's 8 cores | dev machine, nightly |
| Nightly failure modes | §6.2 | 200 polity-runs per scenario (200 world-runs for the multi-polity rows) | economy alone | ≈ 2,600 polity-runs: ≈ 1–5 h on one core, ≈ 8–40 min on 8 cores | dev machine, nightly |
| CI smoke | finiteness and 0 `ClampHit` (gated), ECO-133 state hash (gated), §6.1 medians (reported, not gated) | 8 polity-runs per archetype (32) | economy alone | ≈ 1–3.5 min on one CI core | every PR |
| G1, G2 | world bands (SYS-010) | WS-10 gate plan (P-10-R1) | triad (G1), everything (G2) | WS-10 | before M5g, M6g |

Runtime basis: a high-fidelity polity costs 1–5 ms per tick in Rust [D: v0.8 fitted 4 high-fidelity polities in the 20 ms R2–R4 budget; at the D-17a Core counts (6 high-fidelity, 49 macro; macro work < 1 ms, ECO-120) the budget allows ≈ 3 ms each, so the upper part of this range is a WS-02 bench risk, P-02-R6], so 1.3–6.3 s per polity-run. Prototype, measured 2026-12-01 on the session container [V: timed]: 1,000 uncoupled runs of S01 in 2.8 s (NumPy, vectorized across runs) and 2.2 s per polity-run with the household panel coupled (the panel is not vectorized across runs). **Monte Carlo:** N = 1,000 puts the standard error of a median at ≈ 1.25σ/√N ≈ 4% of the run-to-run σ, which meets §6.1's last row for any metric with a run-to-run coefficient of variation below ≈ 1.3; N = 200 puts the standard error of a pass share at ≤ 3.5 pp, enough for §6.2's 70–80% criteria (v0.7's N = 500 is cut to 200 [D]).

### 6.1 Baseline stability criteria (AI policy rules on; §6.0 nightly N, 1955–2060)

| Metric | Criterion | Basis |
|---|---|---|
| Finiteness, clamp hits | 100% finite; 0 `ClampHit` | ARC-023 |
| Real GDP per capita growth, 1955–2060 mean | 95% of runs in [0.5%, 4.5%]/yr; advanced archetype 1955–2000 median in [1.5%, 3.5%] | [R] long-run OECD ≈ 2% |
| Catch-up | Developing archetype with corruption ≤ 0.3 grows ≥ 0.5 pp/yr faster than advanced (median, 1960–2020) | [R] conditional convergence |
| Recession frequency | Years with negative real growth: 10–25% (median) | [R] |
| Detrended annual growth σ | Median in [1.5%, 3.5%] | [R] |
| Inflation, high-CBI archetype | Run median in [1%, 6%]; P(any 12-month π > 100%) < 1%; P(Cagan hyperinflation) = 0 | [V] Cagan threshold; [R] |
| Debt/GDP, advanced | 95th percentile of run maximum ≤ 200%; P(max > 250%) < 1% | [D] |
| Spread | Median < 300 bp in months with d < 90% | [R] |
| Population ×(2060/1955) | Advanced [0.7, 2.5]; developing [1.5, 12] | [R] UN history/projections |
| TFR, e0 | Always within [1.0, 7.5] and [30, 95] | §3.9 |
| Disposable-income Gini | [0.20, 0.65]; top 1% income share [3%, 35%] | [R] WID range |
| Wealth shares | Market archetypes (A, C, D): top 10% in [0.45, 0.85]; bottom 50% in [0, 0.10]; top 1% in [0.12, 0.45]. Planned archetype B (v0.8, F-31): top 10% in [0.25, 0.85], bottom 50% in [0, 0.20], top 1% in [0.03, 0.45] | [V] the §3.5 calibration points lie inside; bounds [D]. Planned bounds allow the compression that an 80% state share of capital produces (coupled B reached top-1% 0.11 by 2060, F-31) |
| W_hh / Y | [1.5, 7.0]; the advanced archetype's 1970→2010 median rises if g falls | [V] Piketty–Zucman 200–300% → 400–600% |
| Shadow share | [5%, 65%]; cross-archetype mean in [20%, 40%] | [V] Medina–Schneider |
| Labor share | [0.45, 0.80] | [R] |
| Archetype D (resource exporter, v0.4) | Run-median rents/GDP in [10%, 45%]; detrended growth σ in [2%, 7%]; debt/GDP 95th percentile ≤ 120%; every other §6.1 row as for C | [R] WDI rent shares; WLD-089 |
| World rents | World rents/GDP in [1%, 8%] every year | [R] World Bank band, per WS-08c §7 (P-03-S1) |
| Monte Carlo convergence | Standard error of each reported median < 5% of its value | [D] |

### 6.2 Failure-mode reachability (positive tests; §6.0 N = 200)

| Scenario | Criterion |
|---|---|
| Profligate: primary deficit 8% of GDP sustained, CBI 0.5 (v0.7, F-21) | Fiscal crisis (arrears) with spread > 500 bp within 4–15 years in ≥ 80% of runs; in < 5% within 3 years. The AI's 20% maximum acceptable yield makes the soft limiter bind near 150–170% debt, so the debt level itself is not the criterion |
| Printing press: monetary financing 10% of GDP/yr (≈ 1.7× max seigniorage), CBI 0 (v0.7, F-17) | Hyperinflation within 1–4 years of the start of financing in ≥ 80%; with stabilization (stop financing, CBI 0.9, emergency budget pb +1%), it ends within 24 months in ≥ 70% |
| Consolidation: primary surplus 4% from d = 120% (v0.7, F-22) | d < 90% within 6–20 years in ≥ 70%; gap negative in years 1–2 (median) |
| Laffer sweep: top MTR 0–95% | Top-bracket revenue peaks within ±3 pp of the analytic τ* |
| Price-control release | ECO-034 criteria in ≥ 90% of runs with shocks on |
| Embargo | ECO-070 criteria |
| Demographic transition | ECO-083 criteria in ≥ 90% with shocks on |
| S22 Price collapse (D, f_g −2σ from 1986 for 3 years) | Budget deficit widens ≥ 3 pp of GDP within 2 years in ≥ 70% of runs; no debt spiral (spread > 500 bp) within 5 years in ≥ 80% (slow build) |
| S23 Discovery windfall (unknown giant found 1969, developed by 1975) | Owner GDP +2 to +8% by 1980 vs. no-discovery run; the commodity price dips while capacity exceeds demand |
| War mobilization: defense 25% of GDP for 5 years, 8% of labor force drawn | Civil output falls 10–30%; π rises ≥ 3 pp unless taxed; recovery to pre-war trend ± 5% within 10 years in ≥ 60% |

## 7. Open questions

All closed. Sean's answers of 2026-12-01 (POAM #14; #20 folded in) are recorded below; reopening one is a new OQ.

| ID | Question | Answer |
|---|---|---|
| OQ-E1 | Should players be able to order a debt restructuring/haircut (credibility hit, debt relief), post-MVP or MVP? | **Closed (2026-12-01):** post-MVP (Full candidate). Arrears and bailouts only; the one hard default is repudiation on absorption (§3.18) |
| OQ-E2 | FX pegs (Bretton Woods 1955–71, sphere currency blocs): needed for the MVP feel? | **Closed (2026-12-01):** no; PPP + spread stub only. Pegs and blocs are a Full candidate |
| OQ-E3 | The monthly tax discretion band | **Closed (2026-11-27):** WS-04 sets it to 2 pp × clamp(W_exec/0.2, 0.5, 2) (WS-04 §3.2, GOV-066) |
| OQ-E4 | Should the shadow economy and true (vs. official) GDP ever be visible to the player? | **Closed (2026-12-01):** no; only official statistics and beliefs. Extended by the F-37 decision to every decide-stage reader (§3.11, ECO-104) |
| OQ-E5 | ConOps edits: (a) §6 Demographics "5-year bands" → "single-year cohorts, 5-year bands at interfaces"; (b) §6 Taxation adds payroll tax; (c) §6 Macroeconomy adds "IS-curve demand gap; per-polity structural beliefs (P-1) drive the budget projection" | **Closed (2026-12-01):** accepted; WS-01 applies them as P-CON-E1 when this spec is approved (§8.2). WS-03 does not edit the ConOps |
| OQ-E6 | Reference currency for `Aggregates`: world unit at 1955 PPP or market FX? | **Closed (2026-12-01):** 1955-PPP world unit; debt at market FX |
| OQ-E7 | Is group-level heterogeneous return enough for the SCF top-end fit, or are per-household returns needed? | **Closed (M2(a) P1, F-3):** group returns are enough (ECO-049 log RMSE 0.19 with r_E 9% including retained earnings). Remaining top-decile under-fill (5.5× vs 6.2×) goes to P5 calibration |
| OQ-E8 | Should the augmented (pension-inclusive) wealth concept also go into `KeyOutcome`? | **Closed (2026-12-01):** no; the distribution summary reports it, and `KeyOutcome.wealth` stays marketable wealth (oligarch clout and flight act on marketable wealth). In Core augmented = measured (ECO-148) |

## 8. Proposals

### 8.1 Inbound (answered in v0.8 and v0.9)

| ID | From | Answer | Where |
|---|---|---|---|
| P-03-K1 | WS-08c (v0.2) | **Accepted (v0.9)**, reusing the P-03b demand-billed rule with no new mechanism: (a) φ_dev, φ_exp published; (b) `capex_state` / `capex_private` / `exploration_due`, `capex_private` unrationed; (c) macro rents in real RC; (d) σ = current `state_own`, line `soe_resource_take`. Settles WS-08c §7.2 items 7 and 8, and item 6 in part, at spec level (M2(d) still measures them; POAM #25) | §2.2, §2.3, §3.1, §3.6, §3.13; ECO-093, ECO-154 |
| P-03-R3 | WS-01 (D-17a) | **Accepted (v0.9):** player + 5 HF AI in §3.15, ECO-132, §6.0; tests at 3; 20 ms kept, ≈ 3 ms per HF flagged to P-02-R6 | §3.15, §6.0; ECO-132 |
| P-03-U1 | WS-09 (v0.1) | **Accepted (v0.9):** detailed incidence and cohort-pyramid screens Full; data and ECO-045 Core | §3.16 |
| P-03-R1 | WS-01 (with WS-10) | **Accepted.** N restated in polity-runs, live set "economy alone" with named stubs, runtime estimate from the WS-02 budget and the prototype's timings, CI smoke vs. nightly; §6.2 N 500 → 200 | §6.0, ECO-130, ECO-131 |
| P-03-R2 | WS-01 | **Accepted; lazy allocation declined.** 1.45 MB at 55 polities (WS-02 §5's figure confirmed); lazy allocation for latent colonies would save 0.39 MB for an extra code path | §3.11 |
| P-03-D1 | WS-06 | **Accepted with one change:** the `Fund` rate is the mean over high-fidelity polities (population-weighted), since macro polities carry no policy rate. `intelligence` line, macro `def_share` by posture, `Reparations`, `structural_truth` as proposed | §2.2, §2.3, §3.6, §3.7, §3.11, §3.13; ECO-095–097, ECO-123 |
| P-03-D2 | WS-06 | **Accepted** with WS-06 §4.9.4's rule as written, plus the parameters it left open (tax step, bailout size, conversion rule) [D] | §3.17, ECO-160 |
| P-03-D4 | WS-06 | **Accepted.** Capital in R3, the rest in R4 of the same tick; wealth moves with people pro rata; repudiation lands on y's own bond holders (no bilateral holdings in the MVP) | §3.18, ECO-161, ECO-162 |
| P-03l | WS-11 | **Accepted** | §3.6, ECO-093 |
| P-03m | WS-11 | **Accepted with a change:** pro rata between WS-11 units and non-unit policing (one funded fraction for both), not min(appropriation, sum) | §3.6, ECO-093 |
| P-03n | WS-11 | **Accepted.** Countervalue magnitudes in `nuclear_effects.ron` [D]; captured personnel held out of the labor force until their war ends | §3.3, §3.9; ECO-024, ECO-086 |
| P-03o | WS-11 | **Accepted with a change:** the shape (attainment by sex × 5-year band) is Core and filled from content; the dynamics are Full (WS-11's reader, FRC-027, is Full), driven by education spending per student rather than F-29's income proxy | §2.2, §3.9, annex §E; ECO-087 |
| P-03-A1 | WS-02 | **Accepted** | §3.11, ECO-100 |
| P-03-S1 | WS-08b | **Applied:** resource-model references now read WS-08c (text only) | §2.2, §2.3, §3.5, §3.6 |
| P-03-G3 | WS-04 (v0.6, G-33) | **Accepted:** `real_disp_income` and `disp_growth_12m` are net of `inflation_loss` | §2.4 |
| P-03-G1, P-03-G2 | WS-04 (M2(c), G-34) | **Accepted, prototype only:** per-run schedules in `distribution.py`; `tau_e`/`tau_w` passed to `wealth_groups.step`. No spec change; done with M2(a) P4/P5 (POAM #166). Reconfirmed in v0.9 | — |
| P-03a–d | WS-05 | Already applied in v0.5 | — |
| P-03a–k | WS-08b | Already applied in v0.4 | — |

### 8.2 Outbound

| ID | To | Proposal | Why |
|---|---|---|---|
| P-02-E1 | WS-02 §3.8, ARC-012 | In D2, `PolityView` gives the economy only as official statistics: add `PolityView::econ() -> EconView<'_>` (a WS-03 type: official GDP, π, u; budget, debt, yields, spread, rating, reserves, arrears; own beliefs; last observations), and make the `gdp` that `own()` and `other(p)` return read `agg.gdp_official`. R6, R7 and combat keep reading true `agg.gdp`. ARC-012 gains a `compile_fail` test that `EconView` exposes no true π, true or shadow GDP, or `Truth` | F-37 decision (Sean, 2026-12-01); ECO-104 |
| P-04-E1 | WS-04 §4.4 | A `shortage` term in the material breakdown (Δln(1 + o) from the shortage index), so price-control shortages aren't left in the residual. **Applied in WS-04 v0.6 (GOV-038)** | F-36, §2.4 |
| P-10-E1 | WS-10 gate plan | Take WS-03's batch table (§6.0): N in polity-runs, the "economy alone" live set, runtime estimate, CI smoke 32 polity-runs vs. nightly 4,000 + 2,600 | P-03-R1, P-10-R1 |
| P-CON-E1 | ConOps §6 | OQ-E5 (a)–(c): single-year cohorts with 5-year bands at interfaces; payroll tax in the Taxation row; IS-curve demand gap and structural beliefs in the Macroeconomy row. Apply on this spec's approval | OQ-E5 (already in the ledger) |
