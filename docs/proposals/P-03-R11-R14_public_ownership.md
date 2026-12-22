# Proposals P-03-R11 to P-03-R14, P-04-R14/R15, P-05-R10, P-06-R7 and P-09-R5: public ownership, privatization and public goods

**Status:** proposed (2026-12-15). Issuer: WS-01 (letter R, continuing after P-03-R10, P-04-R13 and P-09-R4 in `P-03-R5-R10_tax_regulation_levers.md`, PR #105, merged). Targets: WS-03 owner (R11–R14), WS-04 owner (R14, R15), WS-05 owner (R10), WS-06 owner (R7), WS-09 owner (R5), each at their next revision. POAM #480–#485 (block 480–489).
**Amended 2026-12-22** (`P-03-R16-R21_concentration_trade_power.md`): R12 values extraction transfers with resource value (P-03-R18, proposed); `public_filing` and the `compliance` kind move to Full (§8 there, Sean 2026-12-22).
**Constants:** as with #105, **WS-03 sets every final economic constant and WS-04 every political one** (Sean, 2026-12-15). Values here are starting points for M2(a)/M2(c). §8 lists each constant with its owner, its real-world calibration target and the batch or test that fixes it. Where a target is missing, the owner finds one before approval.
**Builds on #105** (§7 lists every link): R11 reads P-03-R8's per-sector `reg_g` and `r0_g`; R12 and R13 read P-03-R6's `enforcement_rel`; R11 and R13 add material terms the way R8 adds `externality_loss`; privatized profit enters P-03-R5's corporate schedule; P-09-R5 extends P-09-R4's Ownership group.
**Origin:** PT-0 debrief in the claude.ai Project (Sean, 2026-12-10 and 2026-12-15). **Tags:** [V] verified (source or file:line), [R] recalled, [D] design choice.

**Sean's direction (2026-12-15), binding:**
- Build on nationalization and privatization as real transactions, not a free dial.
- Model state-owned enterprises' costs **and** benefits: some public forms are cheaper and better than private ones (tax filing, some utilities), others fail (British Rail). Corruption should decide much of which.
- Model collective public goods that help everyone (NOAA weather, GPS), and survey the others (parks, consumer banking, social care, …), proposed or implemented.
- End constants and models are set by WS-03/WS-04 from real-world data. Scope each item Core or Full.
- Full: lobbying, so the player feels why real governments do or don't adopt these policies.

## 0. What the repo does today

| Topic | Spec (WS-03 v0.9 / WS-04 v0.8) and #105 | Gap |
|---|---|---|
| Ownership | `state_own_s` per sector, set monthly by `SetRegulation` (WS-03 §3.12, §2.5 l.144) [V]. Start value from `economy.system`: about 0.1 / 0.4 / 0.8 (l.661) [V]. P-09-R4 puts "state ownership per sector" in the regulation screen's Ownership group | A free dial: no sale proceeds, no compensation, no investor reaction |
| SOE efficiency | One TFP penalty `x_ineff` = 0.15, relative to start ownership (§3.1 l.166) [V] | The same in every sector and at every corruption level |
| SOE finances | Profits go to the budget; state capital leaves `W_hh` (§3.5 l.250); "soft-budget-constraint subsidies" named (§3.12 l.430) [V] | Subsidies have no formula. SOE investment isn't tied to the budget |
| Natural monopolies | None. P-03-R8 regulates per sector group, low side → `externality_loss` | A private grid and a public grid charge the same |
| Public goods | Lines: education, health, infrastructure (`G_pub`, φ = 0.08, l.172), admin & enforcement (`stat_capacity`, l.417; `enforcement_rel`, P-03-R6), internal security (police, courts), civil R&D, social housing [V]. WS-04 values each public line with a weight v_l in `pub_f` (§4.4 l.340) [V] | No targeted, low-cost, high-return programs; no private-substitute logic |
| Politics | Ownership shares a row with regulation (WS-04 §6.3) [V]; lobbies are foreign-policy only (§4.11) [V]; #105 deferred domestic tax lobbying to Full | No ownership faction channel; no domestic lobbying |
| Prototype | `ctrl["state_own"]` scales TFP and SOE payout (`prototypes/economy/model.py:181, 312`) [V] | PT-0 austerity: privatizing only loses the payout, so it **raises** the deficit |

**Evidence the model should reproduce:**
- SOEs are on average about one-third less productive than private firms, and SOE productivity in low-corruption countries is more than three times that in high-corruption ones [V: [IMF Fiscal Monitor, April 2020, ch. 3](https://imf.org/-/media/Files/Publications/fiscal-monitor/2020/April/English/ch3execsum.ashx)]. The productivity measure there is sales per employee, not TFP.
- Chinese industrial SOEs' TFP was about 15% below private firms' in 1998–2013, controlling for sector [V: IMF FM 2020 online annex 3.1]. This is the TFP-scale anchor.
- Privatized firms in competitive markets usually gain efficiency and profit [V: [Megginson & Netter 2001](https://ideas.repec.org/a/aea/jeclit/v39y2001i2p321-389.html)]. For utilities and networks, a later review finds no general private advantage [V: [Mühlenkamp 2013](https://mpra.ub.uni-muenchen.de/47570/1/MPRA_paper_47570.pdf)]. In strong-governance countries SOEs concentrate in utilities and transport [V: IMF FM 2020 presentation].
- Rushed sales under high corruption transfer wealth to insiders (Russia's 1995–96 loans-for-shares) [R].
- British Rail (1948–97): chronic Treasury capex rationing, then a fragmented privatization. The private infrastructure owner, Railtrack, failed in 2001 and was replaced by the not-for-profit Network Rail [R].
- Weather forecasts are worth about $31.5B a year to US households, against about $5.1B of public plus private cost [V: [Lazo et al. 2009](https://impacts.ucar.edu/en/publications/300-billion-served/)].
- GPS: about $1.4T to the US private sector in 1984–2017, about 90% of it after 2010 [V: [RTI for NIST 2019](https://www.rti.org/impact/gps-14-trillion-economic-engine)].
- Individual income-tax compliance costs were estimated at 5–7% of income-tax revenue [V: [JEC 2005 survey](https://www.jec.senate.gov/public/_cache/files/e53e36ca-71bd-4cf7-b4ee-37422b16e12a/individuals-and-the-compliance-costs-of-taxation-study-november-2005.pdf)].
- Quebec's $5-a-day childcare (1997) raised maternal labor supply, with an elasticity of 0.236 [V: [Baker, Gruber & Milligan, NBER w11832](https://www.nber.org/papers/w11832)]. The employment rate of mothers with young children reached nearly 70% by 2010, against about 63% in the rest of Canada [V: [NBER Digest 2026-10, w35514](https://www.nber.org/digest/202610/subsidized-childcare-and-mothers-labor-outcomes-quebec)].

## 1. P-03-R11 → WS-03: SOE performance by market structure (Core)

**Segments.** Industry and services each split by output share into a **network** segment (utilities, rail, telecom, post, water) and a **competitive** segment. Network shares n_ind and n_srv are content [D start 0.15, 0.10; WS-03 sets them from national-accounts utility, transport and telecom shares, §8].
- Agriculture & extraction stay competitive; their rents are WS-08c's. Defense and space stay with WS-05 contractors.
- Each segment has its own ownership share σ_{s,g}, and `state_own_s = n_s·σ_{s,net} + (1 − n_s)·σ_{s,comp}`, so `W_hh`, SOE payout and WS-08c's σ read are unchanged.

**SOE efficiency.** The flat `x_ineff` becomes per segment:
```
x_g = x0_g + x_K·K + x_sb·sb                    K: corruption (WS-04); sb: soft-budget share (below)
Z_s ×= (1 − Σ_g w_g·x_g·σ_{s,g}) / (1 − Σ_g w_g·x_g,0·σ_{s,g,0})     still relative to the start (F-26)
```
- Start values [D]: x0_comp 0.08, x0_net 0.02, x_K 0.15, x_sb 0.05. A competitive SOE then loses 12% at K = 0.1, sb = 0.5, and 19% at K = 0.6; a network SOE 6% and 13%.
- WS-03 fits these to the IMF targets (§8): the TFP gap at mid K near 15%, and the low-to-high corruption ratio.

**Private network markup.** Private network segments charge μ = μ0·(1 − q_reg), with q_reg = (1 − K)·min(1, reg_g/r0_g), using P-03-R8's dial for the segment's sector group [D start μ0 0.25].
- The markup is a transfer from all keys, by consumption weight, to the segment's capital owners. Its deadweight loss is ½·ε·μ² of segment output [D start ε 0.5].
- Booked as `monopoly_markup`, net in `real_disp_income` like R8's `externality_loss`.
- Result: a well-regulated private grid is about as cheap as a clean public one. A deregulated or captured one gouges. That is the network half of the Mühlenkamp result.

**SOE investment through the budget.** Investment in the state share of each segment moves from the `i_rate` pool onto a demand-billed line `soe_capex`, reusing P-03b's rule.
- Demand is what the market rule would invest in that share. The line pays min(appropriation, demand) and publishes φ_soe.
- φ_soe < 1 lets the state share's capital decay. This is **British Rail**: cutting `soe_capex` saves cash now and loses capacity over years.

**Soft budget.** A mandatory line `soe_support` = sb·Σ_g x_g·σ_{s,g}·Y_{s,g}.
- sb is the `SetRegulation` level `soe_budget_rule` ∈ [0, 1], with start values by `economy.system` [D: 0.3 / 0.6 / 0.9].
- A hard budget saves `soe_support` and lowers x, but the uncovered loss lands on SOE workers' wages.

**Acceptance (new ECO rows, Core):**
- With n = 0, x0_comp = 0.15, x_K = x_sb = 0 and φ_soe = 1, every regression reproduces v0.9 within 1e-9 relative.
- x_g matches the formula within 1e-12.
- With σ_net = 0, K = 0.5 and reg_g = r0_g: `monopoly_markup` = μ0·0.5 × segment share, Σ keys equals the owners' gain, and the deadweight loss is booked once.
- `soe_capex` funded at 50% for 10 years: state-share K ends below baseline by the depreciation formula, as its own breakdown term.
- `soe_support` + SOE profit = gross SOE operating surplus within 1e-9.

## 2. P-03-R12 → WS-03: ownership transfers as transactions (Core)

New order `TransferOwnership { sector, segment, target_share, months, compensation }`, monthly, 1 ≤ months ≤ 60. It replaces the per-sector `state_ownership` kind of `SetRegulation`, and P-09-R5 moves it in the screen. Each month moves 1/months of the gap.

**Privatization (σ falls):**
```
V        = q_A · P · |Δσ| · K_{s,g}
discount = clamp(d0 + d_K·K + d_T·max(0, 1 − months/24), 0, 0.9)     start d0 0.10, d_K 0.5, d_T 0.2 [D]
proceeds = (1 − discount)·V   → one-off revenue line `asset_sales`, excluded from the structural primary balance and from the AI's pb* rule (§3.17)
```
- **Buyers:** domestic wealth groups by wealth share; foreign share = openness × 0.3 [D]. Buyers gain `discount·V`. That gain is in P-03-R9's wealth-tax base.
- **Insider capture:** the corruption part, d_K·K·V, goes to the oligarch key (bins ≥ 18) and is labeled in the rents output (loans-for-shares).
- **Afterwards:** the segment's profit leaves the SOE payout and enters **P-03-R5's corporate base**, so part of the lost payout comes back as corporate tax, net of R6 avoidance. Private network segments start charging μ (R11).

**Nationalization (σ rises):**
- Compensation c ∈ [0, 1] of V, paid in bonds (added to `D_d`), or in cash if `treasury` covers it.
- The uncompensated (1 − c)·V is wiped from the holding capital keys pro rata. Foreign holdings go to P-06-R7 (Full).
- **Expropriation premium:** `eq_premium` += e_X·(1 − c)·V/(q_A·P·K) with a 5-year half-life, and Capital-role `flight_propensity` rises by the same scaled amount [D start e_X 0.5].

**AI:** no `TransferOwnership` in Core. WS-04's `Impose`/`Restore` may carry one.

**Acceptance (new ECO rows, Core):**
- K = 0, months = 24: proceeds = 0.9·V, and buyers' gain + proceeds = V within 1e-9.
- K = 0.6, months = 6: discount 0.55, with 0.30·V in the oligarch key and the rents output.
- c = 1: wealth −V and `D_d` +V, with `eq_premium` unchanged. c = 0: `D_d` unchanged, and `eq_premium` jumps by the formula, then halves in 60 months.
- After privatizing a segment: SOE payout falls by its profit share, and corporate revenue rises by R5's schedule on that profit within 1e-9.
- PT-0 austerity replay: selling 0.3 of competitive industry over 24 months lowers year-1 d by the proceeds less the lost payout.

## 3. P-03-R13 → WS-03: public-good programs (Core mechanism, four Core rows)

**Content table `public_goods.ron`:** each program has {line, effect kind, weights, gain g_max, spend scale s_ref (share of GDP), private-substitute share χ, gate}. Effect kinds in Core:
- `tfp`: Z_s ×= 1 + w_s·g·B_eff;
- `participation`: female participation in the ages a program covers rises by g·B_eff;
- `compliance`: lowers `compliance_cost`.
```
B_p   = 1 − exp(−s_p/s_ref)        s_p: paid spend / GDP after the corruption leak (c_leak, §3.6), so corruption lowers the benefit
B_eff = max(B_p, χ_p·B_mkt)        private provision captures χ of the benefit once the gate is met
private provision cost = χ_p·s_ref·Y·(1 − B_p), net in real_disp_income (`private_provision_cost`, by consumption weight)
```
- New programs are content rows: no code, one acceptance fixture each.
- WS-04 values each program's line through the existing `pub_f` weight v_l (§4.4). New rows need only v_l values (P-04-R14).

**Core rows:**

| Program | Kind and weights | Funding | Gate | Real-world target (WS-03 fits g_max, s_ref) |
|---|---|---|---|---|
| `meteorology` | `tfp`: ag 1.0, ind 0.2, srv 0.3; χ 0.3 | `public_goods` line | none; boost with a weather-satellite capability (P-05-R10) | household value ≈ 6× public plus private cost [V: Lazo 2009] |
| `navigation` (civil GNSS) | `tfp`: ag 0.5, ind 0.5, srv 1.0; χ 0; adoption ramp over 20 years | none: a spillover from an owned constellation | WS-05 GNSS capability (`wpn.gps_nav` [V: WS-05 l.996]) and a constellation (WS-11/WS-08b) | $1.4T over 1984–2017, ≈ 90% after 2010 [V: RTI 2019] |
| `public_filing` (return-free filing) | `compliance`: κ_cc from private-filing to public-filing level; `enforcement_rel` +0.1 (P-03-R6) | admin & enforcement; a `SetRegulation` toggle | none | compliance cost 5–7% of income-tax revenue [V: JEC 2005]; pre-filled returns in the Nordics [R] |
| `childcare` | `participation`: women 25–44; also feeds the existing TFR `family policy` term (§3.9) | `childcare` line | none | maternal labor-supply elasticity 0.236; mothers ≈ 70% vs 63% employed by 2010 [V: Baker, Gruber & Milligan] |

- **Who loses from `public_filing`:** the tax-preparation industry (Professionals' service capital), which gives P-04-R15 its canonical lobby. **Synergy with P-03-R7:** κ_cc under private filing rises with the number of brackets and with R5's two-bracket corporate schedule [D: κ_cc = κ0 + κ_b·(n_brackets − 5)]. Seven brackets have a visible cost unless filing is public.
- **Who gains from `childcare`:** female wage earners and Dependents. Its growth effect comes through the labor force, not TFP.

**Acceptance (new ECO rows, Core):**
- No program funded and χ = 0: v0.9 is reproduced.
- `meteorology` at s = s_ref: Z_ag rises by g_max·(1 − e⁻¹) within 1e-12. Corruption 0.5 (leak 0.2) gives B at 0.8·s.
- `navigation` is 0 before its gate.
- `public_filing` on: `compliance_cost` falls by the κ difference × income-tax revenue, and `enforcement_rel` rises by 0.1.
- `childcare` at s = s_ref raises participation in the covered ages by g·(1 − e⁻¹).
- **Calibration batch (nightly):** a Quebec replay (an advanced archetype, `childcare` from 0 to the Quebec spend share): the mothers' employment gap reaches 5–9 pp after 13 years [V target].

## 4. P-04-R14 → WS-04: map rows, gates, values and material terms (Core)

| Instrument | Channel | Axis |
|---|---|---|
| `TransferOwnership` toward state | incidence | Economy +●●● |
| Compensation below 1 (expropriation) | incidence | Economy +●, Government +● |
| `soe_budget_rule` (softer) | incidence | Economy +● |
| `soe_capex` line | incidence | Economy +● |
| `public_goods` line (meteorology) | public (v: WS-04 sets) | Economy +●, Knowledge +● |
| `public_filing` | incidence (via `compliance_cost`) | Government +● |
| `childcare` line | public (v: WS-04 sets) | Welfare +●● |

- **Gate:** `TransferOwnership` takes `law` scope. With c < 0.5 the judiciary's corporate stake (§4.15) counts the property-rights loss.
- **Material terms:** `monopoly_markup`, `compliance_cost` and `private_provision_cost` are netted in `real_disp_income`, each its own term beside #105's `externality`.
- **Notifications:** `gov.expropriation` (Critical when c < 0.5) and `eco.asset_sale` (WS-02 registers them).
- **Public values v_l:** WS-04 sets them for the new lines, using its existing S3 fit of `pub_f` (rents beat public goods only in tiny coalitions, G-15) so the selectorate result holds.

**Acceptance:**
- GOV-021 coverage passes with the new rows.
- `gate_preview` on a c = 0 nationalization with an independent judiciary names the judiciary veto when factions are indifferent.
- Each material term sums to its WS-03 total within 1e-9.
- S3 rerun with the new lines keeps the G-15 band.

## 5. P-09-R5 → WS-09: Ownership and Public services in the P-09-R4 screen (Core)

- **Ownership group:** per sector and segment, showing current σ, a `TransferOwnership` composer (target, months, compensation), and a live preview of proceeds, discount, insider capture, the expropriation premium and the year-1 debt change. Plus `soe_budget_rule` and the `soe_capex` funded fraction φ_soe with a "capacity decaying" drift marker.
- **Public services group:** each program's spend, B_eff, the gate status and the private-substitute share.

## 6. Full

### 6.1 P-03-R14 → WS-03: ownership depth and further public goods (Full)

- **Health-finance modes:** `single_payer` / `social_insurance` / `private_insurance` / `mandated_savings` (from the 2026-12-10 debrief).
- **Bailout nationalization:** a private network segment that fails a distress test is taken over at c ≈ 0 (Railtrack → Network Rail [R]).
- **Regulatory capture:** q_reg decays with private network incumbency and lobbying (R15).
- **Other ownership forms:** state banks and directed credit (with P-03-R4's banking band); golden shares and partial listings (σ_cash ≠ σ_control); a sovereign wealth fund; universal-service obligations.
- **SOE employment:** SOE workers as Public-role keys with a wage premium, and #105's minimum wage and workplace protection applied at SOE enforcement.
- **Further program rows:** see the §7 survey.

### 6.2 P-04-R15 → WS-04: domestic lobbying (Full)

Extend §4.11 with a per-instrument domestic lobby. It covers the "domestic tax lobbying" that #105 §2 deferred.
- **Who and how:** factions with a capital stake in an instrument spend part of their rents as pressure Π_i. The pressure adds to veto margins and biases the AI's order choice.
- **Effectiveness:** scaled by K and reduced by media autonomy (P-04-R11 exposure).
- **Examples the player should feel:** return-free filing stalling under a strong tax-preparation lobby (the US Direct File fight [R]); privatization proceeds flowing to insiders; slow renationalization; and the corporate-tax carve-outs #105 left out.

### 6.3 P-05-R10 → WS-05 (text; Core if the lines exist)

Confirm `wpn.gps_nav` (or a civil successor) as the GNSS gate, and name a weather-satellite line (about 1960, TIROS-1 [R]) for the meteorology boost.

### 6.4 P-06-R7 → WS-06 (Full)

Expropriating foreign-held shares lowers relations with the owners' polities in proportion to (1 − c)·V_foreign, with arbitration and sanction options (Anglo-Iranian 1951, Suez 1956 [R]).

## 7. Survey: public goods and services — implemented, proposed, and where the rest go

| Good or service | Status | Channel in Orchestra | Tier |
|---|---|---|---|
| Education | spec (WS-03 §3.6 line; human capital h) | h, Knowledge/Welfare axes | Core, done |
| Health care spending | spec (mandatory line, scales with age) | Welfare axis only | Core, done; finance modes Full (R14) |
| Infrastructure | spec (`G_pub`, φ = 0.08) | TFP | Core, done |
| Statistics | spec (admin line → `stat_capacity`) | belief precision | Core, done |
| Police and courts | spec (`internal_security` non-unit share) | enforcement, K_floor | Core, done |
| Civil R&D | spec (WS-05) | tech multipliers | Core, done |
| Social housing | spec (line; ownership effect Full, ECO-148) | B50 consumption | Core line, Full dynamics |
| Product, environmental and workplace regulation; minimum wage | #105, P-03-R8, R10 | `externality_loss`, wages | Core, proposed |
| Weather service, civil GNSS, return-free filing, childcare | this proposal, R13 | TFP, compliance, participation | **Core** |
| Utilities, rail, telecom, post (as public companies) | this proposal, R11 | network segment, markup | **Core** |
| Public transit | covered by the rail network segment (R11); urban transit has no regional economy | — | Core via R11 |
| Parks and green space | amenity with no output channel at this fidelity; pairs with the Environment axis (P-04-R6) | amenity term in `pub_f` | Full (R14 content row) |
| Public or postal banking (consumer banking) | needs the financial sector (WS-03 Out list); Japan Post Bank, the US Postal Savings System 1911–67 [R] | unbanked share → shadow economy and transfer leakage | Full (with P-03-R4) |
| Social and long-term care | the health line already scales with the old-age share; care-worker labor and family caregivers' participation are the missing channel | `participation` kind (ages 45–64, mostly women) | Full (R14 row; same mechanism as childcare) |
| Public health and sanitation | e0 depends only on income and health tech (§3.9); clean water explains much of early-1900s US urban mortality decline (Cutler & Miller 2005 [R]) | e0 offset in low-income polities | Full, flagged for PT-1: promote to Core if 1955 poor polities need it |
| Agricultural extension | cheap TFP for agriculture | `tfp` row | Full content row |
| Disaster preparedness | needs disaster shocks (none in WS-03 §3.3) | loss reduction | Full |
| Public broadcasting | WS-04 media autonomy covers press freedom | media term | Full |
| Property registry, contract enforcement | partly in admin & enforcement | investment premium | Full |
| Libraries, culture | no measurable channel at this fidelity | — | Out |

## 8. Constants: owner, real-world target, and what fixes them

| Constant | Owner | Start [D] | Calibration target | Fixed by |
|---|---|---|---|---|
| n_ind, n_srv | WS-03 | 0.15, 0.10 | utilities + transport + telecom share of value added, OECD national accounts (to source) | content check |
| x0_comp, x0_net, x_K, x_sb | WS-03 | 0.08, 0.02, 0.15, 0.05 | SOE TFP gap ≈ 15% (China industry 1998–2013); low-to-high corruption productivity ratio > 3 (sales per employee, so not 1:1 with TFP) [V: IMF FM 2020] | M2(a) batch, a new ECO calibration row |
| μ0, ε | WS-03 | 0.25, 0.5 | regulated vs unregulated utility price-cost margins (to source; Mühlenkamp's network finding as an ordinal check) | M2(a) |
| sb start values | WS-03 | 0.3 / 0.6 / 0.9 | SOE subsidies, share of GDP, by archetype [IMF FM 2020 fiscal-cost data, to source] | worldgen check |
| d0, d_K, d_T | WS-03 | 0.10, 0.5, 0.2 | IPO underpricing in UK privatizations (to source); Russian 1995–96 sale prices against later values [R] | M2(a) |
| e_X, half-life | WS-03 | 0.5, 5 yr | spread or equity-premium response after major expropriations (to source) | M2(a) |
| meteorology g_max, s_ref | WS-03 | 0.004, 0.02% GDP | value ≈ 6× cost [V: Lazo 2009] | ECO fixture |
| navigation g_max, ramp | WS-03 | 0.01, 20 yr | $1.4T, 90% after 2010 [V: RTI 2019] → ≈ 1% of GDP at maturity [D arithmetic] | ECO fixture |
| κ_cc private/public, κ_b | WS-03 | 0.06 / 0.02, 0.005 | 5–7% of income-tax revenue [V: JEC 2005] | ECO fixture |
| childcare g, s_ref | WS-03 | set by fit | Quebec gap 5–9 pp after 13 years; elasticity 0.236 [V] | Quebec replay batch |
| v_l for new lines; axis dots; c < 0.5 judiciary rule | WS-04 | — | S3 band (G-15); GOV-021 | M2(c) S3 rerun |

## 9. Not proposed here

- **Sector-level state monopolies by law** (alcohol, tobacco): content, if wanted.
- **Harness follow-up (POAM #485, not a P-xx):** expose `TransferOwnership`, `soe_capex`, `public_filing` and `childcare` in PT-0.2, and replay the PT-0 austerity scenario with asset sales.
