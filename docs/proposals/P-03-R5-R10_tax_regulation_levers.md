# Proposals P-03-R5 to P-03-R10, P-04-R13 and P-09-R4: revenue and regulation levers by coalition (corporate schedule and user cost, corruption-scaled avoidance, income brackets, per-sector regulation, minimum wealth tax, labor standards)

**Status:** proposed (2026-12-14; R8 made per sector, R10 and P-09-R4 added 2026-12-15).
**Decision (#472):** approved by Sean 2026-12-22, subject to a WS-03 and WS-04 review before applying; on 2026-12-24 he took both amendments in `prompts/response/README.md` §2: **R8**'s industry externality grows with the industry share only while `reg_g < r0_g` (zero at or above `r0_g`; the drift marker follows), and **R7**'s top bracket (a rate just above 80%) starts near 21× the mean wage, after the 1955 statute (WS-03 fits it). The sections below are unchanged; where they differ, this decision governs. Issuer: WS-01 (letter R, continuing after P-03-R4, P-04-R12 and P-09-R3). Targets: WS-03 owner (R5–R10), WS-04 owner (R13) and WS-09 owner (R4), at their next revision. POAM #470–#474 (block 470–479).
**Constants:** WS-03 sets every final constant (Sean, 2026-12-15). Values here are placeholders and starting points for M2(a); the cited studies are the targets.
**Origin:** PT-0.1 playtest discussion in the claude.ai Project (Sean, 2026-12-14). **Tags:** [V] verified (repo run or file:line), [R] recalled, [D] design choice. Every constant is a placeholder, tuned in M2(a).

**Sean's direction (2026-12-14), binding:**
- A player must be able to raise revenue realistically **without destroying their coalition**, so each faction cluster needs a tax that falls mainly on others. Scope is Core only.
- Corporate tax had a step between small and large firms; model it.
- Corporate tax is an easy lever only when lobbying and corruption are excluded. With corruption it should cost more.
- Regulation must have a downside when lowered (externalities), not just a revenue gain.
- Policy design is a central focus, so regulation is **multi-axis in Core**, kept to a few dials that players tinker with the way they tinker with the budget (2026-12-15).
- Labor standards, including the minimum wage and workplace safety (OSHA-like), follow the **measured historical effects**, not a textbook competitive-market prior (2026-12-15).
- Income tax: **at least 5 brackets, 7 ideal** (modern US, Japan and China each have 7 [R]).
- A wealth tax in the Zucman style is needed for the long game (2020–2060).

## 0. What the repo does today

| Topic | Spec (WS-03 v0.9 / WS-04 v0.8) | Prototype and PT-0.1 harness |
|---|---|---|
| Corporate tax | §3.5: base = capital income × corporate share; profit shifting with openness (0.5 [D]); "raises the user cost of capital in §3.1". **But §3.1's investment rule, `i_rate = i0 + β_r(MPK_net − r_real) + …`, has no corporate-tax term and `MPK_net` is not defined as after tax** [V: WS-03 §3.1 l.176] | One flat rate on each household's private capital income (`prototypes/economy/distribution.py:120`) [V]. No avoidance, no user cost. Its only economic cost is indirect: capital factions' approval → `invest_sentiment` → `invest_mod` (`econ_m2a.py:102`) [V] |
| Income tax | Content-defined brackets, any number (ECO-042) | 4 brackets; bracket 2 starts at 0.5× the mean wage, so the bottom 40% pay nothing and "bracket 2" lands on the 60–80% group [V: PT-0.1 `tax` table and preview] |
| Payroll | "wage income up to a cap" (§3.5) | Flat rate, no cap [V] |
| Wealth, estate, capital gains | Core rows in the §3.5 tax table; estate channel in ECO-143 (Core) | `wealth_groups.step` already takes `tau_w` and `tau_e` (`wealth_groups.py:35–36`) [V]; the harness exposes neither |
| Regulation | Raises the shadow economy (`β_R` 0.1) and moves the top labor tail `α_L*` (§3.5); Economy axis in WS-04's policy map | Shadow economy only [V: `model.py:290`] |
| Corruption | Leaks discretionary spending (`c_leak` 0.4), raises the shadow economy (`β_c` 0.5), slows TFP catch-up (`q_abs`), pays coalition rents; a free press makes rents cost legitimacy (P-04-R11) | Same, in the coupled prototype |
| Lobbying | WS-04 lobbies are foreign-policy only (§4.11) | — |

**Consequence [V, PT-0.1 S-A, seed 101, preview at turn 0]:** a corporate rise worth +0.5% of GDP costs only capital-owning factions (Industrialists −0.10, Landowners −0.08, Financiers and Dependents −0.06). No growth or avoidance penalty comes with it, so for any coalition without capital factions it is the dominant lever. In a 5-seed consolidation test no tax or cut changed mean growth (3.5% in each run).

**Consequence [V, same]:** cutting regulation shrinks the shadow economy and raises revenue, with no economic cost.

## 1. P-03-R5: corporate schedule and user cost (Core)

**Schedule [D].** Corporate tax becomes a bracket schedule over each panel household's **private capital income**, using the same engine and content shape as personal income (ECO-042), with a default of two brackets:

| Bracket | Base (owner's capital income, × the mean wage) | Default rate |
|---|---|---|
| Small profits | 0 – 3.0 | 0.6 × the main rate |
| Main | > 3.0 | main rate |

- **What this stands in for:** owner size stands in for firm size [D]. That is good enough for incidence, since the panel taxes owners, not firms. The historical step was real: in the 1950s the US had a 30% normal rate plus a 22% surtax above $25k of profit, graduated rates lasted until 2017, and the UK had a small-profits rate [R].
- **Who gains:** small business owners in Urban Masses (service capital, bins ≤ 8) and in Traditionalists, and small manufacturers in Industrialists, get a lever distinct from the large-capital factions (Financiers, Landowners, large Industrialists).

**User cost [D].** Define `MPK_net,s = (1 − τ_c,eff)·MPK_s − δ_s`, where `τ_c,eff` is the revenue-weighted average corporate rate on sector s's private capital, after avoidance (R6). §3.1's investment rule and `q_A` read this definition, so the corporate rate reaches investment and asset prices directly, not only through faction sentiment. The existing `β_r` sets the size of the effect.

**Acceptance (new ECO row, Core):**
- Shocks off, corporate main rate +10 pp held for 10 years: `i_rate` is lower by β_r·Δ(MPK_net) each month, within 1e-9.
- K/Y ends below baseline, and the growth breakdown shows a `corporate_tax` term.
- A 2-bracket schedule with equal rates reproduces the flat-rate revenue within 1e-9 relative.

## 2. P-03-R6: corporate avoidance scales with corruption and openness (Core)

The profit-shifting elasticity becomes `ε_c = ε0·openness_rel·(1 + k_K·K)·(1 − 0.5·enforcement_rel)`, with ε0 = 0.5 (the current value), k_K = 1.0 and `enforcement_rel` = the admin & enforcement line relative to its archetype start, clamped to [0, 1] [D]. Untaxed shifted profit stays with the owner: it counts as offshore wealth for the top groups (`φ_off`) and is in no tax base.

**Why this, not domestic lobbying [D]:** it gives Sean's "corruption makes corporate tax cost more" in one parameter, using state WS-04 already exports (K). A corrupt state loses part of a corporate rise to avoidance, so the real choice there is between VAT and payroll, which corruption does not touch except through the shadow economy. Domestic lobbying for tax breaks (carve-outs bought with rents) is **Full**: it needs a per-instrument lobby model that WS-04 does not have.

**Acceptance (new ECO row, Core):**
- At K = 0 and the archetype openness, revenue from a +5 pp rise equals the R5 static estimate × (1 − ε_c·Δτ/(1 − τ)) within 1e-6.
- At K = 0.6 the realized gain is smaller by the formula.
- The shifted amount appears in `φ_off`, and Σ (taxed + shifted) = the base.

## 3. P-03-R7: income brackets, allowance and payroll cap (Core)

- **Default schedule [D]:** 7 brackets, the first a zero-rate personal allowance. Content validation requires **≥ 5** brackets in any start schedule; the engine itself is unchanged (ECO-042 already allows any number).
- **Default 1955 Atlantica shape [D]:** thresholds at 0, 0.3, 0.8, 1.5, 3, 6 and 15× the mean wage. Rates are scaled to the archetype's start revenue, with the top rate above 80% (the 1950s US top rate was 91% across about 24 brackets [R]).
- **Per-era start schedules** are content (D-11 starts). Later starts use the same 7-bracket shape with their era's rates.
- **Payroll cap** becomes a budget field: `payroll_cap` in multiples of the mean wage, default 2.5 [D], indexed to wages.
  - Raising it hits Professionals and Technocrats, not Labor.
  - `indexed` flags apply to both the cap and the bracket thresholds, so bracket creep (ECO-044) also works on the cap.
- **WS-09 note:** the S-TRS budget screen edits each bracket's rate and threshold. It also needs a "scale all rates" shortcut, so 7 brackets don't become 7 chores (Q1).

**Acceptance:** the content check rejects a start schedule with < 5 brackets. With 7 brackets, every ECO-042, ECO-043 and ECO-044 test still passes. Raising the payroll cap from 2.5 to 4 changes `eff_tax_rate` only for keys whose mean wage is above 2.5× the mean.

## 4. P-03-R8: per-sector, two-sided regulation (Core)

Today lower regulation is free money, and it is one scalar. Proposed [D]: product and environmental regulation becomes a **vector over three sector groups**, `reg_g` ∈ [0, 1] for g ∈ {agriculture & extraction, industry, services}. Defense and space follow industry; their regulation comes through WS-05 and WS-11 programs, not this dial. `r0_g` is the archetype start value.

- **Compliance drag (high side):** sector TFP is multiplied by `exp(−c_T·max(0, reg_g − r0_g)²)`. Default c_T = 0.10 [D]. It is booked as a `regulation` term in the ECO-011 growth breakdown, per sector.
- **Externality loss (low side):** `X = Σ_g c_X,g·max(0, r0_g − reg_g)·Y_g/Y`, a share of GDP. Defaults: c_X = 0.06 for agriculture & extraction and for industry, 0.02 for services [D]. It stands in for pollution and product-safety losses.
  - It is booked as a new `EconOutcomes` field `externality_loss`. Like `inflation_loss` it is net inside `real_disp_income`, so WS-04 needs no new channel.
  - It falls on keys by population weight, 1.5× on bins ≤ 10 [D]. Rural and Urban Masses, Organized Labor and Dependents feel deregulation in their material term; the owners of that sector's capital gain from the TFP side.
  - It does not reduce GDP: it is a welfare loss, not lost output.
- **Lag:** both terms move toward their target with τ = 18 months [D]. That stops flip-flopping, and timing becomes a decision.
- **Why per sector:** each group has a different owner faction (Landowners, Industrialists, Financiers and Urban small owners), so each dial has its own winner and loser. As industrialization raises Y_ind/Y, the industry externality grows by itself, so a good 1960 setting goes stale by 1985.
- **Out of Core:** an environment stock, health effects and accident hazards stay Full, with the Environment axis (P-04-R6, WS-04 annex §B).

**Acceptance (new ECO row, Core):**
- At reg_g = r0_g nothing changes (regression).
- With only industry at r0 − 0.2, `externality_loss` = c_X,ind·0.2·Y_ind/Y at steady state within 1e-12, and Σ over keys = X·Y.
- At reg_g = r0_g + 0.3 the sector's TFP multiplier matches the formula within 1e-12 and appears as its own breakdown term; other sectors are unchanged.

## 5. P-03-R9: minimum (Zucman-style) wealth tax form (Core)

The §3.5 wealth tax already exists in Core (per panel household, avoidance 0.5, flight). Add a **form** field to its content:

- `Flat { rate, threshold }`: today's tax on net wealth above a threshold. This was the mid-century European form [R].
- `Minimum { rate, threshold }`: liability = max(0, rate·W − (income + corporate + capital-gains tax paid by the household)), for W > threshold.
  - This is the "minimum tax on billionaires" form, proposed at about 2% of wealth (Zucman's 2024 G20 report [R]).
  - It bites only where income tax doesn't reach wealth, which is why it is the long-game lever once top shares rise (US top 0.1% wealth share 7% in 1978 → 22% in 2012 [V: WS-03 annex, Saez & Zucman]).
- **Avoidance:** the existing `φ_off` and `flight_propensity` channels, scaled by (1 − enforcement) as in §3.5. No new behavior.
- **Resolution:** a billionaire threshold sits around the top 0.001%, inside the T01 block (2,048 households). The tax uses the analytic Pareto tail above the panel's top cell (the same closed form the panel already uses for exact cell values), so revenue is continuous in the threshold.
- **Availability [D]:** from 1955, no tech or era gate. The AI's use of it by era is WS-06's concern. In play it matters after about 2000, as top shares rise.

**Acceptance:**
- `Minimum` with rate 0 changes nothing.
- A household whose other taxes already exceed rate·W pays 0.
- Revenue is continuous in the threshold up to the top 0.001% (max jump < 1e-6 of revenue for a 1e-6 relative threshold move).
- Under an unchanged schedule, the five-group breakdown (ECO-140) shows the tax as its own term.

## 6. P-03-R10: labor standards — minimum wage and workplace protection (Core)

Two new `SetRegulation` kinds. With the existing union law (WS-04 §6.3), these make a three-dial **labor standards** group.

### 6.1 What the evidence says [V unless tagged]

| Finding | Source |
|---|---|
| Across 138 US state minimum-wage rises (1979–2016), the number of low-wage jobs was essentially unchanged; earnings gains were amplified by modest spillovers just above the minimum | Cengiz, Dube, Lindner & Zipperer, *QJE* 2019 ([NBER w25434](https://www.nber.org/papers/w25434)) |
| Same paper: no disemployment at higher minimums either, but some job loss in **tradable** sectors | ibid. ([AEA 2018 draft](https://aeaweb.org/conference/2018/preliminary/paper/DSbE66Rs)) |
| Small US effects hold up to about 59% of the median wage, and in county data up to 81% in low-wage counties | Dube, UK government review 2019 ([gov.uk](https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/844350/impacts_of_minimum_wages_review_of_the_international_evidence_Arindrajit_Dube_web.pdf)) |
| Median own-wage elasticity (OWE) of 72 published studies is −0.13, so about 13% of the earnings gain is offset by job loss; post-2010 estimates sit closer to zero | Dube & Zipperer 2024 ([NBER w32925](https://nber.org/papers/w32925)) |
| Hungary raised its minimum from about 35% to 55% of the median (2001): employment elasticities were negative but small after four years; about 75% of the cost was paid by consumers and 25% by owners; firms substituted capital for labor; job losses were larger where costs were hard to pass on | Harasztosi & Lindner, *AER* 2019 ([AEA](https://www.aeaweb.org/doi/10.1257/aer.20171445)) |
| Seattle's rise: a 6–7% fall in low-wage jobs (University of Washington study; contested) | [AEA research highlight](https://www.aeaweb.org/research/minimum-wage-impact-unemployment-consumer-prices) |
| Developing countries: mixed evidence; simple average elasticity −0.061 | Neumark & Munguia Corella 2020 ([NBER w26462](https://www.nber.org/papers/w26462.pdf)) |
| New Jersey vs. Pennsylvania (1992 rise): no detectable fast-food job loss, the start of the "new minimum wage research" | Card & Krueger 1994 [R] |
| Randomized Cal/OSHA inspections: injury rates −9.4%, injury costs −26%, no detectable effect on employment, sales, credit ratings or firm survival | Levine, Toffel & Johnson, *Science* 2012 ([Duke record](https://scholars.duke.edu/publication/1647316)) |

**Reading [D]:** a competitive-market model predicts large job losses from any binding floor; the data don't show them at moderate bites. The usual explanation is employer wage-setting power (monopsony), turnover and vacancy effects [R]. WS-03 has no search model (unemployment is Okun's law around u*, §3.2), so this proposal is **reduced form**: it targets the measured elasticities directly instead of modeling frictions.

### 6.2 Minimum wage

- **Instrument:** `SetRegulation { kind: MinimumWage, level: m }`, with m the minimum as a share of the **median** wage (the Kaitz index); 0 = none. An `indexed` flag keeps m fixed as wages grow; unindexed, it erodes with nominal wage growth (the US federal pattern [R]). Per-era start values are content.
- **Wage effect:** panel wage earners below m·median are raised to m·median. A spillover lifts wages in [m, 1.2·m]·median by a share that falls linearly from 0.5 to 0 [D, after Cengiz et al.]. This feeds σ_L* through the existing minimum-wage input (§3.5), now with a formula.
- **Employment effect:** the OWE depends on the bite:
  `OWE(m) = −0.05 − 1.2·max(0, m − 0.55)` [D].
  That gives about −0.05 below 55% (near zero, Cengiz), −0.11 at 60%, −0.23 at 70% and −0.35 at 80%. Since the 72-study median of −0.13 [V] mostly comes from rises in the 40–60% range, these values are in the right range.
  - **Tradability:** OWE × 1.5 in agriculture & extraction and in industry, × 0.8 in services [D] (tradable losses per Cengiz et al.; pass-through limits per Harasztosi & Lindner).
  - **Job loss:** OWE × (% rise in the affected wage bill) × affected employment. It is added to u* for the affected bins as a labeled `minimum_wage` term in the unemployment breakdown, phased in over 24 months [D].
- **Who pays:** 75% of the wage-bill rise passes to prices (a one-off price-level step in the affected sectors, so it shows in inflation) and 25% to profits (capital income of those sectors' owners) [V: Hungary; D: used as the default split].
- **Shadow economy:** where enforcement is weak, part of the bite moves jobs into the shadow economy instead: shadow share + β_m·max(0, m − 0.4)·(1 − enforcement_rel), with β_m = 0.2 [D]. This is the developing-country channel behind the mixed evidence.
- **Demand:** the low-bin income gain reaches demand through the panel's MPC with no new code (§3.2).

**Who feels it:** low-bin Wage households (Urban and Rural Masses, Organized Labor) gain income; everyone pays the price step, which falls hardest on Dependents with fixed transfers unless those are indexed; small owners (Urban Masses' service capital, Traditionalists) and Industrialists lose profit.

### 6.3 Workplace protection (OSHA-like)

- **Instrument:** `SetRegulation { kind: WorkplaceProtection, level: s }`, s ∈ [0, 1]: safety rules, inspections and hours limits together. `s0` is the archetype start value.
- **Benefit:** an injury loss on Wage keys, `X_w = c_W·(1 − s)·(employment share of agriculture & extraction and industry)`, with c_W = 0.02 of affected wages [D]. It goes into `externality_loss`, so it reaches the material term of wage-earning factions.
- **Cost:** a small compliance drag on the same sectors' TFP, `exp(−c_S·max(0, s − s0)²)` with c_S = 0.02 [D], one-fifth of R8's c_T, because the randomized evidence finds no detectable job, sales or survival cost [V: Levine et al.].
- **Enforcement:** the effective level is s × enforcement_rel. Rules without inspectors do little, as in the Cal/OSHA experiment, where the inspection was the treatment.
- **Who feels it:** wage earners in dangerous sectors (Organized Labor, Rural Masses) gain; Industrialists and Landowners pay a little; Professionals barely notice.

### 6.4 Not in Core

- **Employment protection (dismissal rules):** the evidence mainly shows effects on flows and duration, which need a search model [R]. Full; in Core, "hours limits" in s stand in.
- **Codetermination (workers on company boards):** needs a labor-vs-capital share channel; Germany 1951/1976 [R]. Full.
- **Sector or regional minimum wages:** Full; Core has one national floor.

### 6.5 Acceptance (new ECO rows, Core)

- m below the panel's lowest wage changes nothing (regression).
- **Bunching:** at m = 0.5, the jobs moved to [m, 1.2·m] equal the jobs removed below m, minus the job loss, within 1e-9 relative; net affected employment changes by OWE·Δ(wage bill) within 1e-9.
- **OWE curve:** at m = 0.45, 0.60 and 0.80 the measured OWE in a shocks-off run equals the formula (sector-weighted) within 1e-6.
- **Hungary replay (calibration batch, nightly):** an archetype-B polity, m 0.35 → 0.55 at once: after four years, affected-bin employment elasticity in [−0.3, 0], price pass-through share in [0.6, 0.9] [V targets: Harasztosi & Lindner].
- **US state band (calibration batch):** rises from 0.40 to 0.50: low-wage employment change within ±1% after five years [V target: Cengiz et al.].
- **Workplace protection:** at s = s0 nothing changes; raising s by 0.3 cuts `X_w` by c_W·0.3·share within 1e-12 and moves TFP by the formula; employment is unchanged by construction.

## 7. P-04-R13 → WS-04: policy-map rows for the new instruments (Core)

GOV-021 requires a row and a channel for every instrument:

| Instrument | Channel | Axis |
|---|---|---|
| Corporate small-profits rate | incidence | Economy +● |
| Payroll cap | incidence | Welfare +● |
| Wealth tax `Minimum` (rate, threshold) | incidence | Welfare +●● |
| Regulation, one row per sector group (replaces the single row) | incidence (now carries `externality_loss`) | Economy +●● (industry), Economy +● (the other two) |
| Minimum wage (m) | incidence | Welfare +●●, Economy +● |
| Workplace protection (s) | incidence | Welfare +● |

WS-04 also confirms that `externality_loss` is net inside `real_disp_income`, mirroring GOV-037 for inflation, as its own `externality` term in the material breakdown, and that all new `SetRegulation` kinds pass the `law` veto scope like the existing ones.

## 8. P-09-R4 → WS-09: a regulation screen built like the budget (Core)

The levers are only fun if they are legible. One screen beside the budget (S-TRS):

- **Groups:** Product & environment (three sector dials) · Labor standards (minimum wage, workplace protection, the union law shown read-only with a link to Laws) · Finance (mortgage cap, capital controls) · Ownership (state ownership per sector, price controls).
- **Preview on every change**, the same shape as the tax preview: revenue, growth, unemployment and inflation (with ± σ), `externality_loss`, and faction approval changes. It also shows whether the change needs the legislature or institutions (`gate_preview`, GOV-100).
- **A "drift" marker** on each dial when conditions have moved since it was last set (for example the industry externality rising with the industry share), so players have a reason to come back.

## 9. Coalition lever guide (for WS-09 help text and PT-1 scripts) [V preview, D reading]

| Coalition core | Cheapest revenue | Regulation that pays politically | Avoid |
|---|---|---|---|
| Masses, Labor, Dependents | corporate main rate (R5), top brackets, wealth tax (R9) | higher regulation, minimum wage up to about 55–60% of median, workplace protection | VAT, low brackets, minimum wage far above 60% (unemployment returns) |
| Industrialists, Financiers, Landowners | VAT, payroll, low/middle brackets | deregulate their own sector | corporate, wealth, estate taxes; high minimum wage |
| Professionals, Technocrats | VAT, corporate | services regulation low, industry regulation moderate | top brackets, payroll cap |
| Any coalition with State Apparatus or the military | capital taxes, VAT | — | any wage tax (public pay is taxed) |

With R6, a high-corruption state should prefer VAT or payroll over corporate tax. With R8, deregulation is a capital-coalition lever paid for by the Masses.

## 10. Not proposed here

- **Property tax:** not a new tax. If wanted, it is content: a `Flat` wealth tax on the housing component with no threshold. Full candidate.
- **Excises:** fold into VAT; who pays is similar.
- **Domestic tax lobbying:** Full (§2).
- **Antitrust and markups, bank capital rules:** Full (no market-power or financial-sector model in Core).
- **Harness follow-up (not a P-xx, POAM #473):** PT-0.2 exposes `tau_w`, `tau_e`, the 7-bracket schedule, a 2-bracket corporate rate, the payroll cap and the three sector regulation dials, the minimum wage and workplace protection, all as harness wiring or thin wrappers over the prototype.
