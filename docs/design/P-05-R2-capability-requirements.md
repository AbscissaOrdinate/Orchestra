# Proposal P-05-R2 → WS-05: Capability requirements, competition and verification for craft design

> Committed by WS-05 v0.7 (2026-12-04, POAM #290) as the proposal record and rationale. The normative text is WS-05 v0.7 §4.13 and RND-110–127; where they differ, the spec wins. WS-05's resolutions of §18 are in WS-05 §9 (OQ-R7–R11). The one scope change on applying: multiyear commitments (§5.4) moved to Full, the first item in the §14 trim order.

**From:** owner / WS-01 (issuer letter R) · **To:** WS-05 (owner applies; target v0.7) · **Companions:** P-06-R5, P-09-R2, P-11-R2 (§13) · **Date:** 2026-12-04
**Base:** WS-05 v0.6 (PR #79, commit 4319faf), annex `docs/specs/full/WS-05-full.md` v0.6, WS-06 v0.3 §4.9.4, WS-09 v0.1 (S-RND-1–4), WS-11 v0.5.
**Tags:** [V] verified (source in §15), [R] recalled, not checked, [D] design choice (to tune in M2(b)). All new parameters are [D].
**Owner decisions already taken (Sean, 2026-12-04):** (1) no component requirements in Core; (2) competition in Core; (3) add the derived stats this needs; (4) requirements are the default design path; (5) this doc is handed to WS-05, which commits it.

## 1. Summary

- **Gap.** A design today is a draft (hull + slot fills). Only feasibility is checked (RND-051). `specified` is an output, not a promise. There is no object that says what the craft must do, so the requirements-to-design chain, the most basic systems engineering lesson, is missing. "Requirements churn is expensive" is taught through `ChangeSpec`, which edits the design, not a requirement.
- **Fix.** Add a **capability requirement**: a hull class plus up to 8 parameters, each with a **threshold** (minimum acceptable) and an **objective** (beyond which more is worth nothing), a planned quantity and rate, a cost cap, a need date, and optional prescriptive rules. The government's staff drafts it, the player edits and issues it, and the polity's contractors **compete** with bids: a draft, its believed stats, the probability of meeting each threshold, cost and schedule at P50/P80, unit cost at the planned quantity, and what relaxing each threshold would save.
- **Difficulty becomes cost and schedule through mechanisms that already exist.** A hard threshold forces higher-generation or immature components, which raises immaturity u, which raises §4.5.3 growth. No new cost law. One small new term: thin mass or power margin adds to u.
- **Verification.** At acceptance, `achieved` is checked against each threshold. A missed key parameter needs a waiver or a revision. Under fixed price, the contractor pays for the revision.
- **Quantity matters.** Unit cost caps are average procurement unit cost (APUC) at the planned quantity; bids quote it; a multiyear commitment buys a discount and carries a termination liability.
- **Contractors differ.** Competence, specialty lines (know-how that lowers u on those lines) and design philosophy (stat weights) are drawn per contractor, so two bids on one requirement differ the way YF-22 and YF-23 did.
- **Scope.** Core: everything above. Full: mission-level requirements across hull classes, competitive prototyping (fly-off), bid costs, incentive fees, variant families and commonality, joint requirements, subsystem (component) targets, competence and know-how evolution.

## 2. Lessons added (rows for annex §N)

| Lesson (SE / OR) | Mechanism | § here |
|---|---|---|
| State the capability, not the solution | Requirements name `DesignStats` values and flags; contractors choose components. Mandated components are allowed but shrink the trade space, and bids show what the mandate costs | 4, 7 |
| Threshold vs. objective; gold plating | Value is linear from threshold (0) to objective (1) and flat above it; scoring rewards nothing past the objective | 4.3, 7.4 |
| The trade space is priced | Every bid quotes the cost and months saved by relaxing each threshold to the next-cheaper design | 7.3 |
| Hard requirements cost money and time, through technology risk | A threshold beyond `Proven` performance forces immature components → higher u → §4.5.3 growth; beyond any `Known` generation → no bid, with the tech to develop named | 6 |
| Design margin | Designs that use nearly all mass or power capacity carry extra growth (the ATF takeoff-weight goal rose from 50,000 to 60,000 lb because neither team could meet it [V]) | 6.2 |
| More key parameters, fewer feasible designs | Each KPP is a constraint on the draft search; cost rises from the constraints themselves, not from a penalty term | 7.2 |
| Requirements creep after award | `ChangeRequirement` after award re-runs the contractor's design against the new value and prices the `ChangeSpec`s it needs (rework, ×2 after design freeze) | 8.2 |
| Verification and waivers | `achieved` is tested against each threshold; a missed KPP is waived (fielded short) or revised | 9 |
| Contract type allocates performance risk | Under fixed price, a missed KPP is fixed at the contractor's expense (KC-46 anchor, existing) | 9 |
| Quantity and unit cost; the death spiral | Cost caps are APUC at a planned quantity; a quantity cut raises APUC and program unit cost (F-22: 750 planned, 187 bought [V]) | 5.4 |
| Multiyear commitment trades flexibility for price | Commitment discount (CRS: typically 5–10% [V]); cutting below the commitment pays a termination liability | 5.4 |
| Sustainment is a requirement | Availability and O&S caps are mandatory parameters (the JCIDS Sustainment KPP [V]); maintainability is a design stat that low-observable coatings, for example, reduce [R] | 5.2 |
| Competition and industrial base | Contractors with specialty know-how, competence and capital bid differently; a strong base gives more and better bids | 7.1 |

## 3. Concept of operations

**Player flow (Core).**
1. **Need.** A staff draft appears (`rnd.requirement_drafted`) when WS-11 demand for a role has no current design, a rival fields a better design in the hull class, or the player asks for one. Staff = the polity's service staff, not the contractors.
2. **Edit and issue.** The player edits the parameters, quantity, cost cap, need date and rules, and issues it (`IssueRequirement`). The editor shows, live, the staff's own best draft and P(meet) for each threshold (pure `staff_preview`).
3. **Solicitation.** Every domestic contractor active in the domain may bid. Bids arrive after 3 months [D] (`rnd.proposals_received`). A contractor that can't meet a key threshold sends a no-bid naming the binding parameter and, where one exists, the tech generation that would close it (`rnd.no_bid`).
4. **Award.** The player compares bids and awards one (`AwardProposal`), choosing contract type and funding as today. This starts a normal design project with the bid's draft and contractor. It needs a slot.
5. **Execution.** As beliefs move (quarterly observations, tests), P(meet) per parameter is recomputed. If a key threshold becomes doubtful, the contractor sends `rnd.requirement_at_risk` with priced options (§8.1).
6. **Change.** The player may change a parameter (`ChangeRequirement`); the contractor's priced response is shown before confirming (pure `change_quote`).
7. **Verification.** At acceptance, `achieved` is checked. A missed key parameter raises `rnd.requirement_missed`: waive, or revise (§9).
8. **Production.** `Procure` uses the requirement's planned quantity and rate by default, as annual buys or a multiyear commitment (§5.4).

**State bureaus.** Same flow. Bureaus are bidders, not requirement writers: the military issues the requirement, bureaus compete for it and work under `Arsenal` (the Soviet air force issued tactical-technical requirements to competing design bureaus such as MiG and Sukhoi [R]).

**Direct drafting stays.** `StartDesign` with a hand draft and a named contractor remains valid: it is a sole-source design with no requirement attached, so nothing is verified and no competition happens. `ReviseDesign` stays draft-based and may optionally carry the original requirement.

**AI and delegation.** The same path, through WS-06's rule (P-06-R5, §11).

## 4. Data model and orders

### 4.1 Types (sketch)

```rust
pub struct RequirementId { pub owner: PolityId, pub seq: u16 }
pub struct Requirement {
    pub id: RequirementId, pub hull: HullClassIdx,
    pub params: Vec<Param>,                  // ≤ 8 in Core [D]; at least the mandatory set (§5.2)
    pub rules: Vec<Rule>,                    // prescriptive, optional
    pub quantity: u32, pub rate: f64,        // planned buy and units/month
    pub need_tick: Option<Tick>,             // schedule parameter (§5.2)
    pub status: ReqStatus,                   // Draft | Open { closes: Tick } | Awarded { project: ProjectId, bid: u8 } | Closed
    pub origin: ReqOrigin,                   // Staff | Player | Ai
    pub bids: Vec<Bid>,                      // filled at close (R3), kept until Closed
}
pub struct Param { pub stat: ReqStat, pub dir: Dir /* AtLeast | AtMost */, pub threshold: f64, pub objective: f64,
                   pub weight: f64, pub key: bool /* KPP (true) vs KSA (false) */ }
pub enum ReqStat { Stat(StatId) /* a DesignStats field or derived value, §5 */, Flag(CapFlag), Apuc, OsPerYear, Months, Sensitivity, DomesticShare }
pub enum Rule { Require(ComponentIdx), Exclude(ComponentIdx), RequireLine(LineIdx), DomesticOnly }
pub struct Bid {
    pub contractor: ContractorId, pub draft: Option<DesignDraft>,      // None = no-bid
    pub believed: DesignStats, pub band: (DesignStats, DesignStats),  // believed_stats_band (P-05-U1)
    pub p_meet: Vec<f64>,                                              // per Param, threshold
    pub value: f64,                                                    // §7.4
    pub dev: Estimate, pub apuc: (f64, f64) /* P50, P80 at quantity */, pub pauc_p50: f64, pub os_per_year: f64,
    pub accepts_fixed_price: bool,                                     // §4.8.5 expected-loss rule
    pub trades: Vec<Trade>,                                            // §7.3
    pub no_bid: Option<NoBid { param: u8, gap: f64, needs: Option<TechIdx> }>,
}
pub struct Trade { pub param: u8, pub relaxed_to: f64, pub d_dev: f64, pub d_apuc: f64, pub d_months: f64 }
```

`RndBlock` gains `requirements: Vec<Requirement>`. `Project` gains `requirement: Option<RequirementId>`. `Design` gains `requirement: Option<RequirementId>` and `waivers: Vec<u8>`. `ProductionLine` gains `commitment: Commitment` (§5.4). `Contractor` gains `specialty: Vec<(LineIdx, f64)>` and `philosophy: Vec<f64>` (§7.1).

### 4.2 Orders

| Order | Effect | Gate |
|---|---|---|
| `IssueRequirement { req }` | Opens a requirement (a staff draft as edited, or a new one); rejected if > 8 params, a param's stat doesn't apply to the hull, or objective is on the wrong side of threshold | none |
| `WithdrawRequirement { id }` | Closes an open requirement; bids are discarded | none |
| `AwardProposal { id, bid, contract, funding, line }` | Starts a design project from the bid (as `StartDesign`, with `requirement` set); needs a free slot | none |
| `ChangeRequirement { id, param, threshold, objective }` | Before award: edits the draft. After award: applies the contractor's change plan (§8.2) | none |
| `WaiveRequirement { design, param }` | Accepts a design that missed a threshold (§9) | none |
| `Procure { …, commitment }` | New field; default `Annual` | none |

Rejected orders use `rnd.order_rejected` with the binding reason, as today.

### 4.3 Pure functions (UI and AI, `PolityView` only)

- `staff_requirement(view, hull) -> Requirement` (§10).
- `staff_preview(view, req) -> Bid`: the staff's own constrained draft (a bid with no contractor effect), for the editor.
- `p_meet(view, draft, param) -> f64` (§6.1).
- `value(view, draft, req) -> f64` (§7.4).
- `apuc(view, design_or_draft, quantity, rate, commitment) -> (f64, f64)` and `pauc(…)` (§5.4).
- `change_quote(view, project, change) -> Trade` (§8.2).

Bids themselves are computed in R3 at solicitation close and stored, because they use contractor draws (§7.1); the inputs are the owner's beliefs, so they are reproducible from a `PolityView` plus the contractor rows.

## 5. Parameter catalogue

### 5.1 New derived stats (Core)

Six new `DesignStats` fields, all pure functions of the draft inside §4.6.3 with breakdowns. WS-07 and WS-11 do not read them in Core (P-11-R2 lists Full candidates).

| Field | Domains | Rule [D] |
|---|---|---|
| `cruise_speed` | air, rotary, surface, subsurface | `speed` × cruise ratio. Air: max over engine contributions `cruise_ratio` (default 0.45; supercruise-capable engine generations contribute ≥ 0.75, so cruise ≥ Mach 1 is possible). Rotary 0.8. Surface and subsurface: the Admiralty law at 25% of installed power, i.e. ratio 0.25^(1/3) ≈ 0.63. `speed` is redefined in text as maximum (dash) speed; its value is unchanged |
| `payload` (t) | air, rotary | Σ hardpoints × `kg_per_hardpoint` (hull content) + internal bay and cargo contributions (`sum`) |
| `combat_radius` | air, rotary | `r_prof` (hull content: fighter and strike 0.40, bomber and transport 0.45, rotary 0.40) × the `LogMassRatio` range computed with `payload` carried throughout. Existing `range` stays the ferry range (payload 0). Ships quote `range` at `cruise_speed`: range_cruise = range × (speed / cruise_speed)², from power ∝ V³ |
| `endurance_hours` | air, rotary | ferry `range` / `cruise_speed`: time on station for AEW&C, patrol and ISR roles |
| `maintainability` | all except munitions | hull base × Π component `maint` multipliers (`product`; default 1.0). Examples: low-observable coating 0.7, steam plant 0.85, gas turbine 1.1, AESA 1.1 vs. pulse radar 0.9 [D]. Non-personnel O&S becomes `os_per_year` × maintainability^(−0.5) |
| `availability` | all except munitions | A = r / (r + (1 − r) · k_dom / maintainability), r = `reliability`, k_dom: air 4, rotary 5, surface and subsurface 2, ground 3, space 0 [D]. Fixture: r 0.9, maintainability 1, air → A = 0.692, close to typical fighter mission-capable rates [R] |

Evaluator-only values (functions, not fields): `cost_per_tonne` = `unit_cost_ref` / `payload_leo`; `domestic_share` = share of unit cost from `InHouse` components; `sensitivity` = the §4.8.2 tier; `apuc`, `os_per_year`, `months`.

### 5.2 Common parameters (every hull)

| Parameter | Dir | Kind | Source | Notes |
|---|---|---|---|---|
| Unit cost: APUC at planned quantity | ≤ | KPP, mandatory | §5.4 | The cost cap is a requirement, not a budget line |
| Availability | ≥ | KPP, mandatory (manned and space hulls) | 5.1 | Mirrors the JCIDS Sustainment KPP (materiel and operational availability) [V] |
| Reliability | ≥ | KSA, mandatory | existing | Supports availability, as the JCIDS reliability KSA does [V] |
| O&S per unit-year | ≤ | KSA, mandatory | existing × maintainability | The ownership-cost KSA [V] |
| Need date (months to first delivery, P80) | ≤ | KSA | `estimate` + §4.7.1 lead time | Schedule as a requirement |
| Crew | ≤ | optional | existing | Ties to WS-11 manning |
| Exportable (sensitivity ≤ tier) | ≤ | optional | §4.8.2 | Newest techs (fielded < 5 years) raise sensitivity: an export requirement pushes bids to older techs |
| Domestic share | ≥ | optional | provenance | Embargo-proofing costs money |

Maintenance and repairability: maintainability is the design stat, availability is the requirement, O&S carries the cost. Battle-damage repairability is Full.

### 5.3 Per-domain parameters and staff defaults

Default KPPs are the staff template per hull (`requirements.ron`, §12); every hull also gets the §5.2 mandatory set. "T" marks technology-linked parameters: a threshold past the best `Proven` generation forces development or concurrent maturation.

| Domain · hulls | Parameters (staff default KPPs in bold) | Tech-linked |
|---|---|---|
| **Air** · fighter | **dash speed**, **cruise speed** (supercruise), **combat radius**, **signature**, sensor, AAM capacity (mounts cap), flags `carrier_capable` / `no_runway` | signature (T: `aero.low_observable`), cruise (T: engine line), sensor (T) |
| strike | **combat radius**, **payload**, **signature**, dash speed, ew | signature, ew |
| bomber | **combat radius**, **payload**, **signature**, cruise speed | signature |
| aewc | **sensor**, **endurance hours**, cruise speed, `carrier_capable` | sensor (T: `sen.phased_array`) |
| transport | **payload**, **combat radius** (range at payload), troop capacity, `no_runway` | — |
| **Rotary** · utility | **troop capacity**, **combat radius**, cruise speed, `ship_capable` | — |
| attack | **mounts (ATGM)**, **staying power**, cruise speed, signature, `ship_capable` | — |
| **Surface** · frigate | **sensor** (sonar), **range at cruise**, **endurance**, max speed, mounts cells, crew | sensor (T) |
| destroyer | **air-defense channels** (layers), **mounts cells**, **sensor**, max speed, range at cruise, staying power | channels (T: `sen.phased_array`) |
| carrier | **air capacity**, **max speed**, **staying power**, endurance | reactor (T: `nuc.naval_reactor`) for endurance |
| **Subsurface** · ssk | **signature** (quiet), **endurance**, **mounts (tubes)**, max speed | signature (T: `nav.quieting`) |
| ssn | **signature**, **max speed**, **sensor**, endurance | signature, reactor |
| ssbn | **signature**, **SLBM tubes**, **endurance** | signature |
| **Ground** · mbt | **firepower `direct_at`**, **staying power** (protection), **mobility**, mass ≤ (bridges, air transport), crew | armor (T: `gnd.composite_armor`) |
| ifv | **troop capacity**, **staying power**, **mobility**, firepower | — |
| spa | **firepower `indirect`**, **mobility**, munition range band | — |
| **Munitions** · aam, sam, ashm, torpedo, pgm | **range band**, **p_rel**, **lethality vs. a named target class**, threat class (speed class, ordinal), eccm | seeker and guidance (T) |
| icbm | **range**, **warheads per round** (mounts via `comp.bus.mirv`), p_rel | warhead, MIRV (T) |
| **Launch vehicle** · medium, heavy | **payload to LEO**, **cost per tonne**, reliability | `rkt.cryogenic`, `rkt.reusable` (T) |
| **Spacecraft** · isr, early_warning | **sensor** / **survey sensor**, **design life** (`endurance_months`), mass ≤ own best LV payload | sensor (T) |

### 5.4 Quantity, unit cost and commitment

- **APUC** at (N, r) = [T(N) + tooling] / N from the existing §4.7.1 learning curve and §4.7.2 tooling (6·c1·r), at the bid's believed c1; P50/P80 from the cost belief (§6.1). **PAUC** adds the development EAC: (dev EAC + Σ procurement) / N. Both show in bids and on the project card.
- The quantity in the requirement is the planning assumption the cost cap is stated at. ATF's goal was $35M flyaway per aircraft (FY1985 dollars) for 750 aircraft [V]. When quantity falls, APUC and PAUC rise from the curve alone. GAO's F-22 chart shows total investment per aircraft rising from $149M at 750 to $342M at 183 [V]. This needs no new law.
- **Commitment** on `Procure`:
  - `Annual` (default): no discount, no liability. Cutting quantity just raises unit cost.
  - `Multiyear { quantity, months }`: lot cost × (1 − d_MY), d_MY = 0.07 [D; CRS: estimates mostly 5–10% [V]]. If the line stops or `SetRate` makes the commitment unreachable in its window, the government pays a termination liability L = d_MY × value of the whole commitment at contract prices, i.e. it gives the discount back [D]. The anchor is GAO-06-991T on the F-22 multiyear: projected savings of about $225M (2.7%), and cancellation costs up to $201M [V], so the two are of similar size. Settlement follows the FAR rule of paying for work done and preparations, but no anticipated profit [V: FAR 49.202]. L goes to the contractor's capital and is paid from `defense_procurement`.

## 6. Difficulty model: how a requirement becomes cost, schedule and risk

### 6.1 Probability of meeting a threshold

`p_meet(view, draft, param)` evaluates the stat with every uncertain tech at a common quantile q of the viewer's perf belief. This is the comonotone assumption already chosen for `believed_stats_band` (P-05-U1) [D]. If the stat is monotone in q, bisection on q (≤ 12 `design_stats` calls) finds the crossing q*, and P(meet) = 1 − q* for `AtLeast` (q* for `AtMost`). If it isn't monotone (a flag stat or mixed signs), the stat is evaluated on a 33-point quantile grid and the share of grid points that meet the threshold is used. Cost parameters use the cost (κ) belief the same way. Comonotone draws are slightly wide: P(meet) errs toward caution, which matches what a program office would see.

### 6.2 Immaturity, margin and know-how

- **Existing:** a design's u is set by its least mature technology (§4.5.3). Thresholds beyond what `Proven` components give force placing `Known` components at m_sci ≥ 1/3 (§4.6.2), so u rises and growth follows. A TRL 4 start has mean growth 1.39 vs 1.03 at TRL 6 (§4.5.3).
- **New, design margin:** m = min(1 − Σmass/capacity_after_fuel_min, 1 − Σdraw/Σgeneration). If m < m_ref = 0.10, u += 0.33 × (m_ref − m)/m_ref, capped so u ≤ 5/3 [D]. A draft at exactly the limit adds 0.33, about one TRL step. This is why a stretch requirement that "just fits" is risky.
- **New, contractor know-how:** for techs on a contractor's specialty lines, TRL_eff = min(6, TRL + 1.5·h) when computing that project's u (§7.1).

### 6.3 Out of reach

A threshold that no placeable component can meet by believed mean yields a no-bid with `needs` = the lowest generation on the relevant line whose prior perf mean would close the gap, or `None` if no line can. The player can start that development, relax the requirement, or wait.

## 7. Competition and contractor responses

### 7.1 Contractor differentiation (Core, matched to what exists)

What exists: two contractors per domain cluster (or setting rows), competence c_d ∈ [0.5, 1.5], start 1.0 and constant in Core; `capital_0` = 2·B_slot; state bureaus where defense-sector state ownership > 0.5 (§4.8.5). The industrial-base index IB = clamp((defense + space sector capacity / GDP)/0.03, 0, 2) exists only in Full ventures (annex §G). Proposed changes, all drawn once at contractor creation with key `contractor:<polity>:<idx>` under the `rnd` worldgen tag. Setting rows override any of them.

| Attribute | Draw [D] | Effect |
|---|---|---|
| Competence c_d | ln c_d ~ N(0.15·(IB − 1), 0.15), clamp [0.5, 1.5] | Existing: scales G (§4.5.3). A strong base gives more competent firms on average |
| Capital | `capital_0` = 2·B_slot × LogNormal(0, 0.3) × IB^0.5 | Existing: fixed-price acceptance (§4.8.5). Rich firms take fixed-price and stretch bids |
| Specialty lines | 2 lines from the contractor's domains' Core lines, uniformly; know-how h ~ U[0.3, 1.0] each | New: TRL_eff for u (§6.2). The firm is "ahead of its nation" on those lines in cost and schedule risk, not in what the nation knows (knowledge stays per polity, ConOps P-1) |
| Philosophy | per stat in the domain: ω ~ LogNormal(0, 0.25) | New: multiplies the requirement weights above threshold in the contractor's own search, so bids on one requirement differ in emphasis |

Core keeps all four fixed after creation. Evolution (competence +0.05 per completed project and decay, already annex §F; know-how growth on wins, loss on idle years) is Full.

**Assumption [D]:** contractors share the polity's beliefs. Firms differ in execution and emphasis, not in what they know. Contractor-private beliefs would need new belief subjects per firm, which conflicts with the memory budget (§4.12).

### 7.2 Bid generation (R3, at close)

For each eligible contractor (domain in its domains; state bureaus only at home; at most 3 per requirement, highest competence first [D]):

1. **Seed.** `auto_design` on the hull with weights = requirement weights × the contractor's philosophy ω, with prescriptive rules applied (mandated components pre-placed, excluded ones removed).
2. **Repair.** While some KPP has P(meet) < 0.5 at the believed mean: for the most-violated KPP, swap in the placeable component with the largest gain on that stat per unit of u-adjusted cost (cost × expected growth at the contractor's u), keeping feasibility. Specialty lines therefore look cheaper to that firm. Stop when every KPP is met or no swap improves the binding stat. Iterations ≤ slots × candidates; ties by component ID.
3. **Polish.** With KPPs met, use remaining mass and power for KSAs and above-threshold value, by philosophy-weighted value per cost, without lowering any KPP's P(meet) below 0.5.
4. **Price.** `estimate()` with the contractor's competence and u (incl. margin and know-how), APUC and PAUC at the planned quantity, O&S, fixed-price acceptance by the existing expected-loss rule.
5. **No-bid** if step 2 ends with a KPP unmet (§6.3).

Cost: ≤ 3 contractors × slots (≤ ~12) × candidates (≤ 45 Core components) × a few `design_stats` calls, once per requirement close. Negligible against §4.12.

### 7.3 Trades ("relaxing this saves…")

For each KPP, the contractor re-runs steps 2–4 with that threshold relaxed to the value the draft had before step 2's last swap for that KPP (the next-cheaper design), and reports Δdev, ΔAPUC and Δmonths. Under a fixed price, trades are priced at the P80 basis. If relaxing nothing helps (the parameter wasn't binding), no trade is listed for it. This is the computed version of "achieving this requires x months or y dollars."

### 7.4 Value and source selection

- v_k = clamp((x − T)/(O − T), 0, 1) for `AtLeast` (mirrored for `AtMost`), on the believed mean. Above the objective adds nothing (no gold plating).
- Bid value V = Σ_k w_k · P(meet_k) · (0.5 + 0.5·v_k) / Σ_k w_k ∈ [0, 1] [D]. Meeting the threshold earns half the credit, reaching the objective earns the rest, and both are discounted by the chance of meeting the threshold at all.
- Eligibility: every KPP P(meet) ≥ 0.5.
- The AI awards the eligible bid with the highest V / (PAUC_P50 / cap), where cap is the APUC threshold × quantity (best value) [D]. The player sees V, PAUC and the per-parameter bars and chooses freely, including ineligible bids.

## 8. During execution

### 8.1 At-risk notices

P(meet) for each parameter is recomputed whenever the project's techs get a new observation (quarterly emission, test, espionage, others fielding). When a KPP first drops below 0.5, `rnd.requirement_at_risk` (warning) is raised, and below 0.2 it is critical. The contractor attaches up to three options, each priced by `change_quote`:
- **(a) Recover:** the `ChangeSpec`(s) that restore P(meet) ≥ 0.8, with rework at the current k_rw (0.5 before design freeze, 1.0 after), the 1-month halt and fresh growth on the changed share (existing §4.5.6).
- **(b) Relax:** lower the threshold to the current P50 value. No cost.
- **(c) Accept risk:** do nothing.

AI default: take (a) if it costs ≤ 20% of BAC, else (b) [D] (P-06-R5).

### 8.2 Requirement changes (engineering change proposals)

`ChangeRequirement` after award re-runs the §7.2 repair from the current draft against the new value. The resulting `ChangeSpec`s apply with existing rework. `change_quote` shows the cost before the order is sent.
- **Tightening** costs rework. Under fixed price, the contract price is raised by the P80 quote × 1.10 (the §4.8.5 margin).
- **Relaxing** costs nothing. Under fixed price, the price falls by half the contractor's quoted saving [D]: firms keep part of a descoping windfall.

The lesson: the same change costs twice as much after design freeze (existing k_rw).

## 9. Verification and acceptance

At acceptance (progress 1.0), each parameter is evaluated on `achieved` (truth).
- **All KPPs met:** normal completion. KSAs below threshold are recorded and shown on the plate.
- **A KPP missed:** `rnd.requirement_missed` (warning). The design is accepted but not cleared for production until either:
  - `WaiveRequirement { design, param }`: fielded short, the waiver is recorded on the design and plate; or
  - `ReviseDesign` against the same requirement. Under `FixedPrice`, the revision runs as `FixedPrice { price: 0 }`, so every cost falls on the contractor's capital by the existing rule. Under `CostPlus`/`Arsenal`, the government pays.

No bonus for exceeding the objective in Core (award and incentive fees are Full).

## 10. Staff drafts (default requirements)

`staff_requirement(view, hull)` builds the draft the player edits:
- **Parameters:** the hull's template KPPs (§5.3) plus the mandatory set (§5.2), ≤ 8 total.
- **Thresholds, threat-based:** for each parameter, T = the best believed value among rival designs fielded in this hull class (`believed_stats` of foreign fielded designs; rivals = polities with aff < 0 or any if none), or the polity's own best fielded value × 1.05 if no rival has one. O = T × 1.15 in the improving direction [D]. Thresholds are not capped by what the polity can build: the bids reveal that, which is the point.
- **Cost cap:** the APUC of the polity's current design in the hull class at the new quantity × 1.3, or the staff preview's P50 × 1.2 if none [D].
- **Quantity and rate:** WS-11's demand for the role over 10 years (auth − on hand + expected retirements; P-11-R2 query); rate = quantity / 60 months [D].
- **Need date:** now + the domain's typical development months (content) + lead time.

**Triggers** for a staff draft (one open draft per hull at a time): WS-11 demand for the role with no own design that meets the current staff thresholds; a rival `DesignFielded` in the hull class that beats the own best on any staff KPP by > 10%; the existing trigger (fielded components a generation behind the best `Proven`).

## 11. AI and delegation (WS-06 rule, P-06-R5)

Replace in WS-06 §4.9.4 (and WS-05 §3.5): "`StartDesign` with `auto_design` when the best fielded design in a weighted domain uses components a generation behind the best `Proven` ones" with:
1. Issue the staff draft unchanged when a §10 trigger fires in a weighted domain and a slot will be free at close.
2. At close, `AwardProposal` to the best-value eligible bid; if none is eligible, relax the KPP with the cheapest trade and re-issue once; if still none, start the development named in the most common no-bid `needs`.
3. Contract type as today (`Arsenal` for bureaus; `FixedPrice` if u < 0.3 and the contractor accepts; else `CostPlus`).
4. At-risk: §8.1 default. Missed KPP: waive if P(meet) at acceptance was ≥ 0.5 and the shortfall is < 10% of the threshold, else revise [D].
5. `Procure` at the requirement's quantity and rate; `Multiyear` if stance is Peace or Tension and the design is the AI's only one in its hull class [D].

Values go in `ai.ron` (WS-05 content); the rule is WS-06's. Delegated player subsystems use the same function (ConOps P-12).

## 12. UI and content

**UI (P-09-R2).**
- **Requirement editor:** parameter table with threshold and objective, staff value and live P(meet) from `staff_preview`, quantity/rate, cost cap, rules.
- **Proposal comparison:** 2–3 bids side by side: P(meet) bars per parameter, V, dev P50/P80, APUC and PAUC vs. quantity curve, O&S, trades, no-bid reasons.
- **Elsewhere:** KPP ticks (met, at risk, missed, waived) on the S-RND-4 plate and S-RND-2 project card.

Suggested home: a new S-RND-5 "Requirements" register, or a tab on S-RND-4. WS-09 decides.

**Content.**
- `content/core/rnd/requirements.ron`: per hull, the template KPPs and weights (26 rows).
- `hulls.ron`: `kg_per_hardpoint`, `r_prof`, maintainability base, `options` (below).
- `components.ron`: `cruise_ratio` and `maint` contributions.
- `contractors.ron`: optional overrides of §7.1 draws.

**Hull options (carrier capability).** Add `HullClass.options: Vec<HullOption { id, mass_mult, cost_mult, os_mult, grants: Vec<CapFlag> }>` and `Design.options`. Core content: `opt.naval` on `hull.air.{fighter, strike, aewc}` (structure mass ×1.12, unit cost ×1.08, O&S ×1.05, grants `carrier_capable`) and on `hull.rotary.{utility, attack}` (grants `ship_capable`) [D; navalized variants are heavier [R]; the F-35C's differences come mostly from carrier operations, e.g. larger wing and tail surfaces for low-speed approaches [V]]. Today `carrier_capable` is named in `DesignStats.flags` but no Core hull or component grants it, so this also closes a content gap. VTOL is not a hull option: it stays a lift component (`comp.lift.vectored_thrust` grants `no_runway`), and a requirement asks for the capability (`Flag(no_runway)`), not the technology. A player who wants to force the technology uses `Rule::RequireLine`.

## 13. Proposals to other specs (companions; ledger rows below)

| ID | To | Summary |
|---|---|---|
| P-06-R5 | WS-06 §4.9.4 | Replace the tech-currency `StartDesign` branch with the §11 requirement path; at-risk and missed-KPP defaults |
| P-09-R2 | WS-09 §3, screens | Requirement editor and proposal comparison (S-RND-5 or S-RND-4 tab); KPP ticks on plates and project cards; new `rnd.*` kinds below |
| P-11-R2 | WS-11 | (a) Confirm basing: fixed-wing designs base on a `flight_deck` ship only with `carrier_capable` or `no_runway`; (b) pure `role_demand(view, hull) -> (u32, u32)` (10-year need, current on hand) for staff drafts; (c) Full candidates: `availability` scales equipment fill, `combat_radius` limits air reach |

New `rnd.*` notification kinds (§3.11), to register with WS-02's kind index:

| Kind | Raised when | Severity | Tier |
|---|---|---|---|
| `rnd.requirement_drafted` | Staff draft created (§10) | info | Core |
| `rnd.proposals_received` ● | Solicitation closes with ≥ 1 bid | info | Core |
| `rnd.no_bid` | A contractor declines (binding parameter, needs) | warning | Core |
| `rnd.requirement_at_risk` ● | A KPP's P(meet) first < 0.5 (warning) or < 0.2 (critical) | warning / critical | Core |
| `rnd.requirement_missed` ● | A KPP missed at acceptance | warning | Core |
| `rnd.multiyear_liability` | A commitment is broken (L paid) | warning | Core |

## 14. Requirements (draft rows for WS-05 §5; IDs from RND-110)

| ID | Requirement | Acceptance criterion (testable) | Tier |
|---|---|---|---|
| RND-110 | A requirement SHALL hold ≤ 8 parameters with threshold, objective, weight and key flag, plus quantity, rate, need date and rules; `IssueRequirement` SHALL reject malformed ones. | Fixtures: 9 params, a stat the hull lacks, objective below threshold for `AtLeast` → rejected with that reason; a valid one opens with `closes` = now + 3 months | Core |
| RND-111 | Every requirement SHALL include the mandatory parameters (APUC, availability for manned and space hulls, reliability, O&S). | Content check over the 26 staff templates; an issued requirement missing one is rejected | Core |
| RND-112 | The six derived stats SHALL follow §5.1 with exact breakdowns. | Fixture: r 0.9, maintainability 1, air → availability 0.692 (1e-3); surface cruise ratio 0.63 (1e-3); `combat_radius` = r_prof × payload-laden `LogMassRatio` range (1e-9); a 0.7 `maint` component multiplies O&S by 0.7^(−0.5) | Core |
| RND-113 | `p_meet` SHALL be the comonotone quantile probability (§6.1). | Single-tech fixture with lognormal perf: p_meet equals the analytic normal CDF within 1e-6; monotone in threshold; flag stats use the grid | Core |
| RND-114 | The design-margin term SHALL add to u per §6.2. | Drafts at margin 0.20, 0.10, 0.05, 0.00 → Δu 0, 0, 0.165, 0.33; u never exceeds 5/3 | Core |
| RND-115 | Contractor attributes SHALL be drawn once from the keyed stream per §7.1. | Same seed → identical competence, capital, specialties and philosophy; IB 2 vs. 0.5 shifts mean ln c by 0.225 (batch of 10⁴ contractors, 3 SE) | Core |
| RND-116 | Bids SHALL be generated per §7.2, deterministically, and meet every KPP at P(meet) ≥ 0.5 or be no-bids that name the binding parameter. | Fixture requirement with two contractors: identical bids on replay; each bid's KPP P(meet) ≥ 0.5; a threshold above every placeable component's mean → no-bid with `needs` set to the closing generation | Core |
| RND-117 | Specialty know-how SHALL lower the u a contractor's bid uses. | Same draft, contractor with h = 1 on the line vs. none: TRL_eff +1.5, u and P50 cost lower, exactly per §4.5.3 | Core |
| RND-118 | Every bid SHALL quote trades for binding KPPs per §7.3. | Fixture where the signature KPP binds: its trade lists a lower Δdev and ΔAPUC; a non-binding KPP lists none | Core |
| RND-119 | Bid value and the AI award SHALL follow §7.4; no value accrues above the objective. | Raising a stat beyond its objective leaves V unchanged (1e-12); AI picks max V/(PAUC/cap) among eligible bids | Core |
| RND-120 | At-risk notices SHALL fire on first crossing of 0.5 and 0.2 with priced options. | Fixture: forced test failure drops a KPP's P(meet) 0.7 → 0.4 → one warning; the recover option's cost equals the `ChangeSpec` rework of §4.5.6 | Core |
| RND-121 | `ChangeRequirement` after award SHALL price rework through existing `ChangeSpec` rules. | Same tightening before and after design freeze: lost progress ratio 2.0 (k_rw 1.0 vs. 0.5); fixed-price price change = P80 quote × 1.10; relaxation lowers price by half the saving | Core |
| RND-122 | Acceptance SHALL verify `achieved` against each threshold; a missed KPP SHALL block production until waived or revised; under fixed price the revision SHALL be contractor-funded. | Fixture with truth below a KPP threshold: `rnd.requirement_missed`; `Procure` rejected; after `WaiveRequirement` accepted; under `FixedPrice` the revision's cost falls on capital, government outlay 0 | Core |
| RND-123 | APUC, PAUC and commitments SHALL follow §5.4. | Fixture: quantity 750 → 187 on one design raises PAUC by the curve alone (no other term); `Multiyear` lot cost × 0.93; stopping a line short of the commitment pays L = 0.07 × commitment value to contractor capital | Core |
| RND-124 | `opt.naval` SHALL apply its multipliers and grant its flag. | Fighter with and without the option: mass, cost, O&S ratios 1.12, 1.08, 1.05; `carrier_capable` set only with it | Core |
| RND-125 | Staff drafts SHALL follow §10 (threat-based thresholds, triggers, one open draft per hull). | Fixture: a rival fields a design beating own signature by 15% → one draft with T = rival's believed signature, O = T × 1.15 (improving direction); a second trigger before close creates no second draft | Core |
| RND-126 | Requirement-level lessons SHALL emerge in batch (B10, §16). | B10 shows: mean development growth rises with the number of KPPs set past `Proven`; at-risk and missed-KPP rates fall when thresholds sit at staff values; quantity cuts raise PAUC monotonically | Core |
| RND-127 | Full: mission-level requirements, competitive prototyping, bid costs, incentive fees, variant families, joint requirements, subsystem targets, competence and know-how evolution SHOULD keep the Core interfaces. | Annex §P | Full |

Tiering note: ConOps P-11 says new requirements default to Full unless the M8 slice needs them. The case for Core: this replaces the default design path and the AI design rule, so it can't be bolted on later without changing both; and it carries the central systems-engineering lesson. If WS-05 needs to trim, the order to cut is: commitments (§5.4 multiyear; APUC/PAUC stay), philosophy draws, the design-margin term.

## 15. Sources

- AcqNotes, "Key Performance Parameter": threshold = minimum acceptable; objective = desired goal beyond which more does not justify the expense; the gap is the trade space. https://acqnotes.com/acqnote/acquisitions/key-perfrormance-parameter [V]
- AcqNotes, "Key System Attribute": KSAs listed with threshold and objective, important but not critical. https://acqnotes.com/?p=3848 [V]
- AcqNotes, "Sustainment KPP": mandatory; materiel and operational availability with reliability, maintainability and ownership-cost KSAs. https://acqnotes.com/acqnote/acquisitions/sustainment-key-performance-parameter [V]
- Wikipedia, "Advanced Tactical Fighter" (citing USAF and program histories): supercruise Mach 1.4–1.5; radius 500 nmi; weight goal 50,000 → 60,000 lb; $35M flyaway for 750; stealth requirements raised Dec 1985; seven proposals; two firm fixed-price Dem/Val contracts ($691M) with ≈ $650–675M of each team's own money; selection April 1991. https://en.wikipedia.org/wiki/Advanced_Tactical_Fighter [V, secondary]
- GAO-06-991T highlights: F-22 quantity 750 → 183 and total investment per aircraft $149M → $342M; multiyear savings ≈ $225M (2.7%), cancellation costs up to $201M. https://www.gao.gov/assets/gao-06-991t-highlights.pdf [V]
- GAO-05-519T: planned F/A-22 deliveries cut from 750 to fewer than 180. https://www.gao.gov/assets/gao-05-519t.pdf [V]
- CRS R41909, Multiyear Procurement and Block Buy Contracting: savings estimates mostly 5–10%. https://www.everycrsreport.com/reports/R41909.html [V]
- FAR 49.202: termination settlements allow profit on work done and preparations, not anticipated profit. https://www.acquisition.gov/far/part-49 [V]
- Wikipedia, "F-35 development": three variants planned to share ≈ 80% of parts, ≈ 20% by 2017 (Full validation case). https://en.wikipedia.org/wiki/Lockheed_Martin_F-35_Lightning_II_development [V, secondary]
- FAS, "Joint Strike Fighter": carrier operations drive most CV-variant differences (larger wing and tail). https://man.fas.org/dod-101/sys/ac/jsf.htm [V]
- [R]: Soviet tactical-technical requirements to competing bureaus; low-observable maintenance burden; fighter mission-capable rates near 70%; TFX/F-111 joint-requirement failure; YF-16/YF-17 fly-off.

## 16. Verification: historical emulation (M2(b) B10, new)

The setting is fictional (ADR-0003), so these are synthetic fixtures shaped like real programs, run in `prototypes/rnd/` (new `requirements.py`, `contractors.py`). They check the shape of the outcome, not exact numbers.

| Case | Fixture | Expected (pass bands [D]) |
|---|---|---|
| **V1 ATF-like** (Core) | Air polity, mid-1980s content: `aero.low_observable` gen 2 `Known` (m_sci 0.5), supercruise engine gen `Known`; 4 contractors, 2 eligible; requirement: cruise ≥ Mach 1.4, radius ≥ 926 km, signature ≤ the gen-2 LO level, takeoff mass ≤ 22.7 t, APUC cap at 750 | (a) the mass KPP has P(meet) < 0.3 in every bid, and its trade (relax to ≈ 27 t) is the cheapest offered (ATF: 50k → 60k lb [V]); (b) two bids differ in emphasis on at least one objective stat by > 10%; (c) both bids carry u ≥ 0.5 (immature LO and engine); (d) PAUC(187)/PAUC(750) within [1.8, 2.8] (GAO: 342/149 = 2.30 [V]) |
| **V2 fixed-price shortfall** (Core) | Mature airframe, one immature subsystem, `FixedPrice`, truth below a KPP | Missed KPP → contractor-funded revision; contractor capital falls by the revision cost; government outlay unchanged (KC-46 anchor) |
| **V3 requirements creep** (Core) | Same tightening issued at progress 0.3 and 0.6 | Lost progress ×2 after freeze; schedule P50 later by ≥ the 1-month halt plus rework |
| **V4 quantity spiral** (Core) | One design; buys 750, 442, 187 | APUC and PAUC rise monotonically; a broken multiyear commitment pays L |
| **V5 JSF-like** (Full) | One requirement, three variants (CTOL, `carrier_capable`, `no_runway`) | Variant families and commonality erosion (planned ≈ 80% → ≈ 20% [V]) |
| **V6 TFX-like** (Full) | Joint air force/navy requirement with conflicting KPPs | No eligible bid meets both services; one service withdraws |

## 17. POAM and ledger entries (for WS-05 to commit with this doc)

**Ledger rows** (`docs/proposals.md`), status `proposed`, source this doc:
- P-05-R2 | WS-01 | WS-05 §3.2, §3.3, §3.10, §3.11, §4.5.3, §4.6.3, §4.7, §4.8.5, §5, §6, §7, annex §N | Capability requirements, competition, verification, quantity commitments, contractor draws, six derived stats, hull options
- P-06-R5 | WS-01 | WS-06 §4.9.4 | Requirement-path design rule (§11)
- P-09-R2 | WS-01 | WS-09 | Requirement editor, proposal comparison, KPP ticks, six `rnd.*` kinds
- P-11-R2 | WS-01 | WS-11 | Carrier basing flag, `role_demand` query, Full availability/reach candidates

**POAM rows** (WS-01 block 290–299):
- #290 WS-05 owner: apply P-05-R2 as v0.7 (Core count +17; re-approval by Sean); add B10 to `prototypes/rnd/PLAN.md` | ☐
- #291 WS-06, WS-09, WS-11 owners: apply P-06-R5, P-09-R2, P-11-R2 after #290 | ☐
- #292 M2(b) B10: build `requirements.py`, `contractors.py`; run V1–V4; tune §5.1, §6.2, §7.1, §7.4 defaults | ☐

**Change log line:** 2026-12-04 | P-05-R2 capability requirements proposal (owner session): drafted and handed to WS-05; companions P-06-R5, P-09-R2, P-11-R2; POAM #290–292.

## 18. Open questions for WS-05

1. **GDP for IB in Core.** §7.1 needs IB at contractor creation. WS-05's WS-03 inputs list sector capacity but not GDP. Read GDP at `rnd::init`, or use capacity per capita? If neither is available, raise a P-03 row.
2. **Speed units.** `DesignStats.speed` units aren't stated. Mach is natural for air; knots for sea. Pick one per domain in content, or one global unit?
3. **Requirements on revisions.** Should `ReviseDesign` re-verify against the original requirement by default (recommended), or only when the player attaches it?
4. **Rival definition for staff thresholds.** aff < 0 (WS-06) vs. any foreign polity. Recommended aff < 0, falling back to all.
5. **Bid cap of 3 contractors.** With 2 per domain cluster by default this rarely binds; keep it for setting rows that define more.
