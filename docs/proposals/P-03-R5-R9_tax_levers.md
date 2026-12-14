# Proposals P-03-R5 to P-03-R9 and P-04-R13: revenue levers by coalition (corporate schedule and user cost, corruption-scaled avoidance, income brackets, two-sided regulation, minimum wealth tax)

**Status:** proposed (2026-12-14). Issuer: WS-01 (letter R, continuing after P-03-R4 and P-04-R12). Targets: WS-03 owner (R5–R9) and WS-04 owner (R13), at their next revision. POAM #470–#473 (block 470–479).
**Origin:** PT-0.1 playtest discussion in the claude.ai Project (Sean, 2026-12-14). **Tags:** [V] verified (repo run or file:line), [R] recalled, [D] design choice. Every constant is a placeholder, tuned in M2(a).

**Sean's direction (2026-12-14), binding:**
- A player must be able to raise revenue realistically **without destroying their coalition**, so each faction cluster needs a tax that falls mainly on others. Scope is Core only.
- Corporate tax had a step between small and large firms; model it.
- Corporate tax is an easy lever only when lobbying and corruption are excluded. With corruption it should cost more.
- Regulation must have a downside when lowered (externalities), not just a revenue gain.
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

## 4. P-03-R8: two-sided regulation (Core)

Today lower regulation is free money. Proposed [D], with `reg` ∈ [0, 1] and an archetype reference level `r0` (the start value):

- **Compliance drag (high side):** sector TFP is multiplied by `exp(−c_T·max(0, reg − r0)²)`, scaled by the sector's regulatory intensity `ι_s`. Defaults: c_T = 0.10; ι = 1.0 for industry and agriculture & extraction, 0.5 for services, 0.3 for defense and space [D]. Booked as a `regulation` term in the ECO-011 growth breakdown.
- **Externality loss (low side):** `X = c_X·max(0, r0 − reg)·(Y_ind + Y_ext)/Y`, a share of GDP, with c_X = 0.04 [D]. It stands in for pollution, workplace and product-safety losses.
  - It is booked as a new `EconOutcomes` field `externality_loss`. Like `inflation_loss` it is net inside `real_disp_income`, so WS-04 needs no new channel.
  - It falls on keys by population weight, 1.5× on bins ≤ 10 [D], so Rural and Urban Masses, Organized Labor and Dependents feel deregulation in their material term, while capital factions gain from the TFP side.
  - It does not reduce GDP: it is a welfare loss, not lost output.
- **What this delivers:** deregulation now raises revenue and growth for capital, and costs the Masses' real income.
- **Out of Core:** an environment stock, health effects and accident hazards stay Full, with the Environment axis (P-04-R6, WS-04 annex §B).

**Acceptance (new ECO row, Core):**
- At reg = r0 nothing changes (regression).
- At reg = r0 − 0.2, `externality_loss` = c_X·0.2·(industrial + extraction share) within 1e-12, and Σ over keys = X·Y.
- At reg = r0 + 0.3, the TFP multiplier matches the formula within 1e-12 and appears as its own breakdown term.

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

## 6. P-04-R13 → WS-04: policy-map rows for the new instruments (Core)

GOV-021 requires a row and a channel for every instrument:

| Instrument | Channel | Axis |
|---|---|---|
| Corporate small-profits rate | incidence | Economy +● |
| Payroll cap | incidence | Welfare +● |
| Wealth tax `Minimum` (rate, threshold) | incidence | Welfare +●● |
| Regulation (unchanged row) | incidence (now carries `externality_loss`) | Economy +●● |

WS-04 also confirms that `externality_loss` is net inside `real_disp_income`, mirroring GOV-037 for inflation, as its own `externality` term in the material breakdown.

## 7. Coalition lever guide (for WS-09 help text and PT-1 scripts) [V preview, D reading]

| Coalition core | Cheapest revenue | Avoid |
|---|---|---|
| Masses, Labor, Dependents | corporate main rate (R5), top brackets, wealth tax (R9) | VAT, low brackets |
| Industrialists, Financiers, Landowners | VAT, payroll, low/middle brackets | corporate, wealth, estate |
| Professionals, Technocrats | VAT, corporate | top brackets, payroll cap |
| Any coalition with State Apparatus or the military | capital taxes, VAT | any wage tax (public pay is taxed) |

With R6, a high-corruption state should prefer VAT or payroll over corporate tax. With R8, deregulation is a capital-coalition lever paid for by the Masses.

## 8. Not proposed here

- **Property tax:** not a new tax. If wanted, it is content: a `Flat` wealth tax on the housing component with no threshold. Full candidate.
- **Excises:** fold into VAT; who pays is similar.
- **Domestic tax lobbying:** Full (§2).
- **Harness follow-up (not a P-xx, POAM #473):** PT-0.2 exposes `tau_w`, `tau_e`, the 7-bracket schedule, a 2-bracket corporate rate and the payroll cap, all of which the prototype supports or needs only harness wiring for.
