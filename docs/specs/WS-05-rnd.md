# WS-05 — R&D Uncertainty, Craft Design, Defense Industry & Market
Status: Approved v0.8 (Sean, 2026-12-07, #336; §4.6.8 and RND-137/138 added at his direction after approval, #339) · P-05-R3–R7 design variants and real-world replicability; Core 108 · v0.7 approved 2026-12-04 (#330; covers the v0.6 changes of #200) · Parent: ConOps v0.6 §3 (R&D, craft design, defense market, corporations rows), §5 (P-1, P-2, P-3, P-4, P-6, P-7, P-8, P-10, P-11), §6 (R&D, craft design, defense industry, notifications rows), SYS-002, SYS-004, SYS-005, SYS-006, SYS-008, SYS-009, SYS-012 · Depends on: WS-02 v1.4, ADR-0006, ADR-0008, WS-03 Draft v0.7 (§2.2–2.3, §3.1, §3.6, §3.10), WS-04 Draft v0.5 (§3.3), WS-06 v0.3 (§4.5, §4.9.4), WS-07 v1.0.1 (§4.3), WS-08a v0.4 (§3.5), WS-08b v0.6 (§4.9.1, §8 P-05a/b), WS-08c v0.2 (§4.8, P-05-K1), WS-09 v0.1 (P-05-U1/U2), WS-11 v0.4 (§3.5, §3.9), salvo note v0.4 (§7.4, §8) · Last updated: 2026-12-07
Tiering: Core 108 SHALL · Full 11 SHOULD (v0.8; was 99 · 11) · annex: `docs/specs/full/WS-05-full.md`

Tags: **[V]** verified (source linked, or computed and reproducible) · **[R]** recalled, not checked · **[D]** design choice (to be tuned in M2(b)).
Prototype plan and results: `prototypes/rnd/PLAN.md`, `prototypes/rnd/RESULTS.md`.

**v0.8 (P-05-R3–R7, 2026-12-07; POAM #296, #336; Core rows added; approved by Sean 2026-12-07).** Applies WS-01's design-variant proposals (`docs/proposals/P-05-R3-R7_design_variants.md`) under Sean's 2026-12-06 decisions: modernized variants and upgrades in every domain are Core; AoA, baselines and variant families stay Full.
- **R3 (§4.6.3 item 5):** revision effort ∝ max(χ_min, χ), months × max(0.25, √χ); χ_min = 0.10 [D, B11]. RND-130.
- **R4 (§4.6.7, §4.7.3):** generic hull options (`opt.stretch`, `opt.bay`; `opt.naval` folded in), once each, applied before feasibility; sibling hulls by `derivable_to` (Core pairs only, OQ-R13); refit lots only within hull class and options (`RefitHullChanged`). RND-131, RND-132.
- **R5 (§4.8.2a):** buyer-funded export variants (`Item::Variant`, `Sponsor::Buyer`), seller owns and may adopt. Changes: request-only in Core (no `Variant` offers, so WS-06 is untouched); a state bureau runs it as `Arsenal` and the seller government bears the overrun; no fixed-price contractor → refused. Seller adopts freely (OQ-R14); `exclusivity_months` is Full (annex §Q). RND-133.
- **R6 (§4.8.1, §4.8.2b):** licensee revisions; royalty × `licensed_share` = Π(1 − χ_k) [D]; re-export needs the licensor's tier. RND-134.
- **R7 (§4.13.6):** revisions inherit the base requirement unless the order names another or `None`. Change: a buyer-attached requirement on a `Variant` is Full. RND-135. P-05-R2 OQ-1–OQ-5 were all closed in v0.7 (OQ-R7–R11).
- **B11 (§7):** V7–V9 in `prototypes/rnd/PLAN.md`; RND-136 (#301 runs B10 and B11). Outbound P-09-T1 (UI for the new orders, #337).
- **Text rows:** P-05-S2 (`cap.isru` has no Core reader; `cap.lander` is WS-08c's), P-05-A2 (both Critical `rnd.*` kinds confirmed), P-06a/P-11a/P-11b marked applied (#295).
- **Real-world replicability (§4.6.8, added at Sean's direction after approval, 2026-12-07):** reference systems per Core hull; mission-subsystem coverage (RND-137) and stat bands (RND-138); POAM #338.
- **Tiering:** Core 99 → 108 (+9: RND-130–138); Full 11. 119 rows.

Earlier change notes (v0.2–v0.7) are in the annex (§A).

---

## 0. Design intent

Innovation should feel uncertain, and the uncertainty should have causes the player can learn to manage; each lesson comes out of a mechanism, none is scripted. The lesson-to-mechanism table is in the annex (§N).

## 1. Purpose & scope

WS-05 owns technology truth and every polity's knowledge of it; science programs; development and design projects; craft designs and their derived stats; production (learning, rate, capacity, lifecycle cost); and the defense market (spot buy, arms deal, license, in-house), with contractors as AI suppliers.

**Core (M8 slice):** P-1 truth per tech sampled at worldgen (viability, performance, cost, hidden enabler edges); P-2 beliefs (estimate ± σ) narrowed by science, tests, espionage and observing others; the science/engineering split; lognormal cost and schedule growth scaled by immaturity; beta-distributed line viability, hard and soft dead ends, and binary test evidence; repeatable techs; mixture performance priors; physics bases and a Longshot class; per-generation gating schedules; funding-scaled project slots with diminishing returns per project; hull presets, component slots and derived stats for 8 craft domains; component provenance; Wright learning with flattening, rate effects, capacity, O&S; spot buy, arms deal, license and in-house, requested by buyers or offered by sellers; contractors with `Arsenal`, `CostPlus` and `FixedPrice` contracts; civil technology effects on WS-03; a macro-tier reduced form; the WS-08a `tech.level` mapping; the AI policy (§3.5); notifications (§3.11); the Core content tranche (§6.3); capability requirements as the default design path, with contractor competition, priced trades, at-risk notices, verification, program unit cost and the `opt.naval` hull option (§4.13, v0.7); design variants: revisions priced by changed share, hull options and sibling hulls, buyer-funded export variants, licensee revisions and re-export consent (v0.8).

**Full (after M8; annex):** `SpecialAccess` and `CommercialMilestone` contracts; contractor capital beyond fixed-price margins and fees, distress and bailout; competence evolution; private ventures; reverse engineering; `SciBoost`; niche craft; second-hand sales; shipyard capacity; multiyear commitments, mission-level and joint requirements, competitive prototyping, bid costs, incentive fees, variant families and subsystem targets, buyer exclusivity on funded variants (annex §Q); the rest of tranche 1 and tranche 2.

**Out:** movable external components having any stat effect (OQ-3: cosmetic only); 3D; supply chains beyond component provenance; contractor finance beyond a capital memo account (no equity, debt or share prices); per-munition-type stock (salvo F-5); doctrine (WS-11); combat resolution (WS-07); station and facility design (WS-08b templates); player-authored tech content at runtime.

## 2. Decisions

| # | Decision | Recommendation |
|---|---|---|
| 1 | Tech graph granularity | **≈ 300 tech nodes over 12 engineering domains**, authored as **≈ 75 tech lines of 2–6 generations plus ≈ 20 singletons**, with per-generation parameters generated procedurally from each line's template. **10 science fields** sit beside the graph. **≈ 12 repeatable lines** (up to 30 levels each, decaying gains) come on top of the baseline, and content may grow past 300 within the performance budget (§4.12). §4.1, §6 |
| 2 | Belief representation and update rule | **ADR-0008 mixtures, exact Bayesian observations only, no σ decay.** Three subjects per tech: viability (a two-point mixture on a ±1 latent), performance (log, up to 3 components) and cost (log). Effort accrues precision, which is emitted as at most one pooled observation per subject per quarter. Binary test outcomes are converted to Gaussian observations that reproduce the exact Bernoulli likelihood ratio. §4.2 |
| 3 | Dead ends | **Two kinds, mostly soft.** A **hard** dead end fails physically (`works` false; drawn per generation from a line-level Beta, so lines are good or bad together). A **soft** dead end works but is **gated** by 1–2 hidden enablers from authored candidate lines: a `Requires` gate blocks completion; a `Penalty` gate allows completion at ×3–10 effort and ×0.5–0.8 performance until the enablers are proven. With the default class mix, soft ≈ 52 and hard ≈ 21 per world. Hard dead ends are learned through viability evidence (science, tests, others fielding, espionage, adjacent generations). Soft gates are learned through hints (design-review findings, science, blocked tests); a gate event or a science hint also proves the tech works (v0.3, S-3; hints from v0.6, S-11), because only working techs are gated. §4.1.2–4.1.3, §4.2.3, §4.4 |
| 4 | Design performance from components | **Slot-and-budget sums plus four named laws.** Components fill typed slots and consume mass and power; stats combine by `sum`, `max`, `min` or `product`; four physics-lite laws (log mass ratio, Admiralty speed, power ratio, staged payload) give range, Δv, speed, mobility and payload. Every stat has an exact breakdown. §4.6 |
| 5 | Market pricing and AI suppliers | **Cost-plus quotes**: seller's current marginal cost × a path markup × a utilization surcharge, in seller currency. **Rule-based sellers**: accept when the seller's export policy tier for the buyer covers the design's sensitivity tier and capacity allows. Sellers may also make offers (priced 0–1.5× quote; 0 = military aid). Contractors are domestic AI firms with domain competence and a capital account. They take government work under five contract types (Core: `Arsenal`, `CostPlus`, `FixedPrice`) and, in Full, innovate privately at a hazard driven by their capital and the strength of the home industrial base. WS-06 sets AI export policy and decides AI responses to offers; WS-05 applies them. §4.8 |

Options and trade-offs for D1–D5 (v0.4.2 §2.1) are in the annex (§B).

## 3. Interfaces

### 3.1 Stage placement (WS-02 §3.3)

| Stage | WS-05 function | Writes | Reads (stage-start) |
|---|---|---|---|
| Worldgen | `rnd::worldgen` | `Truth.tech`, `Truth.edges` | content, seed |
| Scenario start | `rnd::init` | `rnd` (from WS-08a `tech` bands, §3.9), tech `Observation`s | `Truth`, setting |
| R1 ApplyOrders | `rnd::apply_order` | `rnd` order fields (allocations, new projects, procurement, requests) | orders, WS-04 `gate_orders` result |
| R1 (absorption, WS-06 §4.7.9; P-05-D1) | `rnd::on_absorb(x, y)` | annexer x: `Field`-scope `espionage_yield` observations for every field y knew (applied in I1), y's designs added to `x.reverse_eligible` | `rnd` of y, `beliefs` |
| R3 Production | `rnd::progress` | `rnd` (all polities: science, discovery, projects, designs, lines, contracts, market, macro, outputs); `Observation`s; events; notifications (§3.11) | `rnd`, `econ` (funded lines, cost index, capacity and fill rate: last tick), `gov.rnd_morale`, `space` (fissile index), `force` (sell listings), WS-06 access matrix, `Truth` |
| R6 External | `rnd::espionage_yield` (pure, called by WS-06) | nothing itself; returns `Observation`s and a `TechTransfer` that WS-06 pushes as an event | `rnd`, `beliefs` |
| R7 Tier | `Tiered for RndBlock` | `rnd.macro`, detail `Option` | R6b results |
| D1/D2 | `rnd::estimate`, `rnd::market_quotes`, `rnd::believed_stats` (pure); `rnd::ai_orders` (WS-06 `AI_POLICIES`, §3.5) | orders only | `PolityView` only |

Lags that follow from placement (stated so nobody is surprised): WS-03 production in R3 reads `rnd.outputs` at stage start, so tech multipliers act one month after WS-05 computes them. WS-05 spends the line amounts WS-03 paid in last tick's R4, and sees last tick's sector fill rate. Deliveries computed in R3 are read by WS-11 and WS-08 in R5b of the same tick (WS-08b §3.3 already expects this). `TechTransfer` events from R6 are applied in the next tick's R3.

### 3.2 Data model (sketch; Rust types are the schema, ADR-0001)

```rust
// World truth (WS-02 Truth, private, immutable after worldgen; ARC-011)
pub struct TechTruth { pub works: bool, pub perf: f64 /* multiplier on component stats; per-level gain for repeatables */,
                       pub cost: f64 /* κ, multiplier on dev and unit cost */, pub gate: Option<GateTruth> }
pub struct GateTruth { pub kind: GateKind, pub enablers: Vec<TechIdx> /* 1–2 */ }
pub enum GateKind { Requires, Penalty { cost_mult: f64, perf_mult: f64 } }
pub struct EdgeTruth { pub from: TechIdx, pub to: TechIdx, pub boost: f64 /* effort × (1 − b) */ }

pub struct RndBlock {
    pub fields: Vec<FieldState>,     // per science field: effort EMA (Tracked), classified flag
    pub techs: Vec<TechState>,       // dense by TechIdx
    pub projects: Vec<Project>,      // development, design, license setup, reverse engineering
    pub designs: Vec<Design>,        // own and licensed designs
    pub lines: Vec<ProductionLine>,
    pub contracts: Vec<Contract>,    // arms deals and licenses, as buyer or seller
    pub contractors: Vec<Contractor>,
    pub requirements: Vec<Requirement>,  // capability requirements, open and awarded (§4.13)
    pub offers: Vec<Offer>,          // open offers made or received (§4.8.2)
    pub export_policy: ExportPolicy, // tier per buyer, default tier
    pub known_edges: BTreeSet<EdgeIdx>, pub hints: BTreeSet<(TechIdx, FieldIdx)>,
    pub findings: BTreeMap<TechIdx, Finding>,  // revealed gate kind and penalty factors (§4.4)
    pub stolen: BTreeMap<(PolityId, SubjectIdx), f64>,  // precision already copied (§4.2.6)
    pub reverse_eligible: BTreeSet<DesignId>,  // foreign designs held or inherited (P-05-D1); read only by Full annex §H
    pub slots: Tracked,
    pub outputs: RndOutputs,         // §3.4 and §3.8 values for other WS
    pub macro_: Option<MacroRnd>,    // macro tier only (§4.10)
}
pub enum TechStatus { Unknown, Known, Developing(ProjectId), Proven { tick: Tick }, Fielded { tick: Tick } }
pub struct TechState { pub status: TechStatus, pub m_sci: f64 /* science maturity 0..1 */, pub priority: f64,
                       acc: [f64; 3] /* precision accrued since last emission, per subject */ }
// TRL (displayed, derived): Unknown —; Known 1 + 3·m_sci; Developing 4 + 2·progress; Proven 6; Fielded 8.

pub struct Project {
    pub id: ProjectId, pub kind: ProjectKind, pub line: BudgetLine, pub funding: f64 /* requested, real per month */,
    pub sponsor: Sponsor,            // Government | PrivateVenture(ContractorId) | Buyer(PolityId) (v0.8, §4.8.2a)
    pub contractor: Option<ContractorId>, pub contract: ContractType,   // §4.8.5
    pub baseline: Estimate,          // BAC and months at start (point), plus P50/P80 shown at approval
    pub progress: f64, pub ev: f64, pub ac: Tracked, pub eac: Tracked, pub phase: Phase, pub frozen: bool,
    pub tests: Vec<TestRecord>, pub blocked: Option<FieldIdx>,
    pub requirement: Option<RequirementId>,  // §4.13; None = sole-source draft
    draws: ProjectDraws,             // pub(crate): true phase efforts, schedule factor, test thresholds (§4.5)
}
pub enum ProjectKind { Develop(TechIdx), Design(DesignDraft), Revise { base: DesignId, draft: DesignDraft },
                       LicenseSetup(ContractId), Reverse(DesignId) }

pub struct DesignId { pub owner: PolityId, pub seq: u16 }   // no global counter
pub struct Design {
    pub id: DesignId, pub domain: Domain, pub hull: HullClassIdx, pub slots: Vec<SlotFill>,
    pub placement: Vec<(u8, f32, f32)>,   // cosmetic only (OQ-3); never read by stat code
    pub specified: DesignStats,           // believed at design time
    pub achieved: Option<DesignStats>,    // revealed to the owner at acceptance test
    pub origin: Provenance, pub sensitivity: Tier, pub status: DesignStatus,
    pub options: Vec<HullOptionIdx>,      // §4.6.7: sorted, each at most once (opt.naval, opt.stretch, opt.bay)
    pub requirement: Option<RequirementId>, pub waivers: Vec<u8>,   // §4.13.6: params fielded short
    pub sponsored_by: Option<PolityId>,   // buyer that funded it as a Variant (§4.8.2a)
    pub licensed_share: f64,              // royalty base share (§4.8.2b): 1 for a licensed design, Π(1 − χ_k) after licensee revisions, 0 if not licensed
}
pub struct SlotFill { pub slot: u8, pub component: ComponentIdx, pub provenance: Provenance }
pub struct Provenance { pub origin: PolityId, pub source: Source /* InHouse | Licensed{licensor} | Imported{supplier} */ }

pub struct ProductionLine { pub design: DesignId, pub rate: f64 /* units/month */, pub n_cum: f64, pub n_reset: f64,
                            pub c1: f64, pub start_tick: Tick, pub first_delivery: Tick,
                            pub site: Option<BaseId>,          // WS-11 base where built; a Shipyard for surface/subsurface (P-05d)
                            pub destination: Destination,      // Base(BaseId) | Site(FacilityId) launch site | Unit(UnitId) refit/constellation
                            pub refit_of: Option<DesignId>,    // refit lots: priced at the changed share (§4.7.3, P-05e)
                            pub unit_cost: Tracked, acc: f64 /* fractional units */, pub halted: Option<HaltReason>,
                            pub commitment: Commitment }      // Annual (Core) | Multiyear { quantity, months } (Full, annex §Q)

pub struct Contractor { pub id: ContractorId, pub home: PolityId, pub domains: Vec<Domain>, pub competence: Vec<f64>,
                        pub capital: Tracked, pub state_owned: bool, pub revenue_12m: f64, pub venture: Option<ProjectId> /* Full */,
                        pub specialty: Vec<(LineIdx, f64)> /* know-how h */, pub philosophy: Vec<f64> /* ω per stat */ }  // §4.8.5 draws

pub struct RequirementId { pub owner: PolityId, pub seq: u16 }
pub struct Requirement {                     // §4.13
    pub id: RequirementId, pub hull: HullClassIdx, pub options: Vec<HullOptionIdx>,
    pub params: Vec<Param>,                  // ≤ 8, incl. the mandatory set (§4.13.1)
    pub rules: Vec<Rule>,                    // Require(ComponentIdx) | Exclude(ComponentIdx) | RequireLine(LineIdx) | DomesticOnly
    pub quantity: u32, pub rate: f64, pub need_tick: Option<Tick>,
    pub status: ReqStatus,                   // Draft | Open { closes } | Awarded { project, bid } | Closed
    pub origin: ReqOrigin,                   // Staff | Player | Ai
    pub bids: Vec<Bid>,                      // computed at close (R3), kept until Closed
}
pub struct Param { pub stat: ReqStat, pub dir: Dir /* AtLeast | AtMost */, pub threshold: f64, pub objective: f64,
                   pub weight: f64, pub key: bool /* KPP; false = KSA */ }
pub enum ReqStat { Stat(StatId), Flag(CapFlag), Apuc, OsPerYear, Months, Sensitivity, DomesticShare }
pub struct Bid { pub contractor: ContractorId, pub draft: Option<DesignDraft> /* None = no-bid */,
                 pub believed: DesignStats, pub band: (DesignStats, DesignStats), pub p_meet: Vec<f64>, pub value: f64,
                 pub dev: Estimate, pub apuc: (f64, f64) /* P50, P80 */, pub pauc_p50: f64, pub os_per_year: f64,
                 pub accepts_fixed_price: bool, pub trades: Vec<Trade>, pub no_bid: Option<NoBid /* param, gap, needs: Option<TechIdx> */> }
pub struct Trade { pub param: u8, pub relaxed_to: f64, pub d_dev: f64, pub d_apuc: f64, pub d_months: f64 }
pub enum ContractType { Arsenal, CostPlus, FixedPrice { price: f64 }, SpecialAccess /* Full */, CommercialMilestone { gov_share: f64 } /* Full */ }
// Item (acquisition object) gains, v0.8: Variant { base: DesignId, draft: DesignDraft } (§4.8.2a; RequestAcquisition only in Core)
pub struct Offer { pub seller: PolityId, pub buyer: PolityId, pub item: Item, pub path: Path, pub quantity: u32,
                   pub rate: f64, pub price_factor: f64 /* 0 = grant */, pub expires: Tick }
```

`Tracked` variables per polity: `slots`, per field `effort`, per contractor `capital`, per project `ac` and `eac`, per line `unit_cost`, and every §3.4/§3.8 output. Design stats don't change after acceptance, so they are stored as values; their breakdowns are rebuilt on query by the pure function `design_stats` (RND-056). SubjectIdx layout: three per tech, `tech_base + 3·t + k`, k ∈ {viability, perf, cost}, in the `rnd.tech` range; one per repeatable line in `rnd.repeatable` (WS-02 §3.2, P-02a/b applied).

**Full fields and variants (Core defaults, README § Tiering rule 2).** `Sponsor::PrivateVenture`, `ProjectKind::Reverse`, `ContractType::SpecialAccess` and `CommercialMilestone` are never produced in Core; orders that would produce them are rejected. `Contractor.venture` is `None`; `competence` stays at its content start value; `capital` changes only by fixed-price outcomes and cost-plus fees (§4.8.5). `reverse_eligible` is filled but never read. `HaltReason::Yard` is never produced. Porting the annex behavior needs no interface change.

### 3.3 Orders (WS-05 variants of `OrderKind`)

| Order | Effect | Gate |
|---|---|---|
| `SetRndAllocation { line, targets: [(Target, real per month)] }` | Splits an R&D line among science fields and projects (Target = `Field(f)` or `Project(id)`) | none (within an enacted line) |
| `SetResearchPriority { tech, weight }` | Weight within its field's science effort (default 1) | none |
| `SetClassification { field, classified }` | Classified science is not published but runs at 0.8× information rate [D] | none |
| `StartDevelopment { tech, line, funding, contractor, contract }` | Development project, needs a free slot and `Known` with m_sci ≥ 1/3. Core accepts `Arsenal`, `CostPlus` and `FixedPrice` contracts | none |
| `StartDesign { draft, line, funding, contractor, contract }` / `ReviseDesign { base, draft, ... }` | Design project; draft must pass feasibility (RND-051). `StartDesign` is the sole-source path: no requirement, no competition, no verification. `ReviseDesign { base, draft, requirement, ... }` (v0.8): `draft` may take unused hull options and a `derivable_to` sibling hull (§4.6.7) and is priced by χ (§4.6.3 item 5); `requirement` defaults to the base's (`Inherit`), or names another of the polity's requirements, or `None` (§4.13.6, OQ-R9); a licensee may revise a design it holds under license (§4.8.2b) | none |
| `AdoptVenture { design }` | Full (annex §G): procure a contractor's private-venture design without development cost. Core rejects it | none |
| `BailoutContractor { contractor, amount }` | Full (annex §F): cover a distressed contractor's negative capital from `defense_procurement`. Core rejects it | WS-04 (as `Supplemental`) |
| `ChangeSpec { project, slot, component }` | Rework (§4.5.6) | none |
| `SetProjectFunding { project, funding }` / `CancelProject { project }` | — | none |
| `Procure { design, quantity, rate, site, destination, line, commitment }` / `SetRate` / `StopProduction` | Production line (§4.7). Rejected for a design with a missed, unwaived KPP (§4.13.6). `commitment`: `Annual` (default); `Multiyear` is Full (annex §Q), Core rejects it. `site`: WS-11 base where built, required (a `Shipyard`) for surface and subsurface hulls, else optional (P-05d). `destination`: where deliveries go; for a refit, `Unit(u)` with a `ReviseDesign` result of the same hull class and options (§4.7.3; else rejected `RefitHullChanged`) | none |
| `RequestAcquisition { seller, item, path, quantity, rate }` | Spot buy, arms deal or license (§4.8); with `item: Variant { base, draft }` and path `Deal` or `License`, a buyer-funded variant (§4.8.2a) | WS-04 (ethics only, PC 0; P-04a) |
| `SetExportPolicy { buyer or default, tier }` | Seller-side policy; AI polities get it from WS-06 | WS-04 (ethics only; P-04a) |
| `OfferAcquisition { buyer, item, path, quantity, rate, price_factor }` / `RespondOffer { offer, accept }` | Seller-initiated deal, license or spot sale; price_factor ∈ [0, 1.5] (0 = grant aid paid from the seller's procurement line); expires after 3 months unanswered. `item: Variant` is rejected in Core (offers deliver existing designs) | WS-04 (ethics only; P-04a) |
| `ReverseEngineer { design }` | Full (annex §H): needs a design in `reverse_eligible`. Core rejects it | none |
| `IssueRequirement { req }` | Opens a capability requirement (§4.13; a staff draft as edited, or new); solicitation closes in 3 months [D]. Rejected if > 8 params, a mandatory param is missing, a stat doesn't apply to the hull, or the objective is on the wrong side of the threshold | none |
| `WithdrawRequirement { id }` | Closes an open requirement; bids are discarded | none |
| `AwardProposal { id, bid, contract, funding, line }` | Starts a design project from the bid's draft and contractor (as `StartDesign`, with `requirement` set); needs a free slot. Any bid may be awarded, eligible or not | none |
| `ChangeRequirement { id, param, threshold, objective }` | Before award: edits the requirement. After award: applies the contractor's priced change plan (§4.13.5) | none |
| `WaiveRequirement { design, param }` | Clears a design that missed a threshold for production, fielded short (§4.13.6) | none |

Invalid orders become rejection events (ARC-022): no slot, unknown tech, infeasible draft, unaffordable line, policy refusal, malformed requirement, unverified design; v0.8: option repeated or not on the hull, hull not in `derivable_to`, `RefitHullChanged`, `LicensorRefused { licensor }`, `NoContractor` (variant).

### 3.4 WS-03 contract

**From WS-03 (one tick old):** paid amount and funded fraction per WS-05 line (`civil_rnd[field]`, `defense_rnd`, `space_program`, `defense_procurement`); the R&D cost index (deflates every R&D amount to real effort); defense and space sector capacity, utilization and fill rate; FX rates and reserves (WS-03 performs and rations foreign payments, ECO-071). The skilled-labor pool (WS-03 §2.2) is not read in the MVP: it reaches WS-05 through the wage-weighted cost index.

**To WS-03 (`rnd.outputs`, R3):**

| Item | Definition | §, ID |
|---|---|---|
| Demand per line | Σ allocations + project funding + line spend + license fees (real). WS-03 pays min(appropriation, demand) and reports the funded fraction, as for the WS-11 lines (P-03b) | §4.5, RND-090 |
| Sector production demand | Real value of this month's lots on defense and space lines (domestic orders plus export contracts) → ECO-015 demand | §4.7, RND-067 |
| `M_s` per sector | exp(Σ_t e_ts · (a_tp − ā_t)): adoption relative to the world mean (OQ-R1) | §4.9, RND-091 |
| Capital-quality and depreciation modifiers; health-tech, contraception-tech and skill-bias indices | Same adoption form, content effects | §4.9 |
| Foreign procurement by seller | FX outflows: spot, deal deliveries, license fees and variant development (§4.8.2a), royalties, foreign spares | §4.8 |
| Arms export receipts and license fees by buyer | FX inflows, incl. variant development payments (§4.8.2a) | §4.8 |

### 3.5 WS-06 contract (espionage, intel, AI)

- **Espionage.** WS-06 decides the operation and its success. On success it calls `rnd::espionage_yield(world, thief, target, scope) -> (Vec<Observation>, Option<TechTransfer>)`, pushes the observations (source `"espionage"`) and emits the transfer as an event. Scopes: `Field(f)` (every subject the target knows in f), `Tech(t)` (one tech, plus m_sci transfer), `Design(d)` (blueprints: a 50% effort discount on a later `ReverseEngineer`) [D]. Yield is the target's knowledge minus what the thief already copied (§4.2.6). `RndBlock.fields[f].classified` is the counter-intelligence hook WS-06 may use.
- **AI inputs (pure, `PolityView` only):** `estimate(view, draft)`, `market_quotes(view, item)`, `believed_stats(view, design)`, and the §4.13 functions (`staff_requirement`, `p_meet`, `value`, `apuc`, `pauc`, `change_quote`).
- **AI outputs consumed:** export policy per buyer (`SetExportPolicy`), acquisition requests and offers, `RespondOffer` for offers made to AI polities (WS-06 owns the acceptance logic and the relations effect of aid), the access matrix `a_ij` (embargo: `a_ij` < 0.2 [D]).
- **Events WS-06 reads:** `DesignFielded { polity, design, hull, techs }` (public), `ArmsDeal`, `LicenseGranted`, `DeliveryHalted { reason: Embargo }`. `ContractorDistress` is a Full event (never raised in Core).
- **`intel_q` (P-05-D1).** `intel_q(i, j)` is per (observer i, fielder j): the WS-06 Q_ij of the observer toward the polity that fielded the design (WS-06 §4.5.2, DIP-044), 0 without collection effort.
- **Absorption (P-05-D1, WS-06 §4.7.9).** When x absorbs y, `rnd::on_absorb` calls `espionage_yield(world, x, y, Field(f))` for every field in which y knows a subject, pushes the observations (source `"absorption"`) with the usual `stolen` bookkeeping, applies y's `TechTransfer`s on the next R3, and adds y's designs to `x.reverse_eligible`. R7 then drops y's detail (P-02-D3). RND-092.
- **AI policy (P-05-D1).** WS-05 hosts `rnd::ai_orders` in WS-06's `AI_POLICIES` (D2, `PolityView` only; DIP-076), with the WS-06 §4.9.4 default rule: science funding split by `rnd_split`; free development slots filled with the `Known` tech of highest p_works × perf mean per cost in the highest-weight domains; design through the requirement path (§4.13.8; P-06-R5 proposes it as WS-06's rule, replacing the v0.6 branch "`StartDesign` with `auto_design` when the best fielded design in a weighted domain uses components a generation behind the best `Proven` ones", which stays in force until WS-06 applies it); contract `Arsenal` for state bureaus, `FixedPrice` when the draft's u < 0.3 and the contractor accepts (§4.8.5), else `CostPlus`; `Procure` to meet WS-11's equipment demand; `RequestAcquisition` from the cheapest quote among sellers with aff ≥ 0 when no domestic design meets a need. Core omits the rule's `ReverseEngineer` branch (Full). **Project triage (S-12, P-05-D2; WS-06 §4.9.4, DIP-076):** start development only on a tech with m_sci ≥ m_start = 0.67 [D, M2(b) B4]; cancel a project when its tech's p_works < θ_kill = 0.30 [D, M2(b) B4, weakly determined: the sweep's edge, flat]; on a `FeasibilityFinding` with the enablers not yet `Proven`, pause (funding 0) until they are, M_pause = 2 [D] ("always pause on `Penalty`"; M_pause = ∞ would always pay). The values are WS-05 AI content (`ai.ron`, §6.1); the rule is WS-06's. The same function serves delegated player subsystems (ConOps P-12, D-18(f)). RND-108.

### 3.6 WS-11 and WS-07 contract: design stats

WS-07 reads only WS-11 unit aggregates (salvo note §8, ARC-024). WS-11 builds them from `DesignStats`, which WS-05 publishes per design (true values for simulation; `believed_stats` for any other polity's reasoning):

```rust
pub struct DesignStats {
    pub domain: Domain, pub hull: HullClassIdx, pub target_class: Option<TargetClassIdx>, pub orbit_capable: bool,  // WS-07 row; None exactly for munitions (P-05-C2)
    pub staying_power: f64, pub signature: f64, pub signature_fired: f64, pub sensor: f64, pub ew: f64,
    pub cm_cap: u32, pub cm_per_threat: f64,
    pub mounts: Vec<MountStat>,    // munition_class, rate, cap | aircraft: hardpoints, sortie_rate (salvo §8.2)
    pub layers: Vec<LayerStat>,    // kind, munition_class or consumes=false, channels, range_band, cap (§8.3)
    pub reload: ReloadRule,        // at_base | unrep | at_depot | none
    pub speed: f64, pub range: f64, pub endurance_months: f64, pub dv: f64,  // dv: spacecraft only (WS-08b); speed = maximum (dash) speed, km/h (OQ-R8); range = ferry range, km
    pub cruise_speed: f64, pub payload: f64 /* t */, pub combat_radius: f64 /* km */, pub endurance_hours: f64,
    pub maintainability: f64, pub availability: f64,   // v0.7 derived stats (§4.6.3 item 7); WS-07 and WS-11 don't read them in Core
    pub mass: f64, pub crew: u32 /* Σ crew_by_class */, pub crew_by_class: Vec<(ClassIdx, u32)> /* WS-11 personnel classes, from the hull (P-05e) */,
    pub reliability: f64, pub air_capacity: u32 /* aircraft carried */, pub troop_capacity: u32 /* personnel lifted */,   // P-05e
    pub unit_cost_ref: f64, pub os_per_year: f64,   // non-personnel O&S at age 0 (§4.7.4)
    pub munition: Option<MunitionStats>,  // class, threat_class, p_rel, lethality[TargetClassIdx], eccm, range_band (§8.4)
    pub ground: Option<GroundStats>,      // firepower per weapon class, mobility (P-05f); WS-11 builds its unit GroundStats from it
    pub space: Option<SpaceStats>,        // payload_leo, dry_mass, survey_sensor (WS-08b P-05a)
    pub flags: Vec<CapFlag>,              // e.g., carrier_capable, unrep, aerocapture, aew, flight_deck, yard, no_runway, sea_only, ship_capable
}
pub struct GroundStats { pub firepower: Vec<f64> /* per WS-07 ground weapon class (lethality_k.ron rows), `sum` */, pub mobility: f64 }
```

- **Target class (P-05-C1, P-05-C2).** `target_class` comes from the hull (`HullClass.target_class: Option<_>`, a WS-07 `target_classes.ron` ID resolved to `TargetClassIdx` at load); WS-05 never interprets it. WS-07 owns the rows and their `medium`, and decides what can hit what (`legal`) from them. It is `None` exactly for munition hulls (`munition: Some`) and required for every other hull: a munition is never a unit or a site, only a threat engaged through `threat_class` (WS-07 §4.3). Default mapping in §6.3; RND-106.
- **Ground firepower (P-05f).** Ground designs publish `firepower` per WS-07 ground weapon class (`direct_at`, `direct_ap`, `indirect` in the MVP rows), summed from component contributions tagged with a weapon class; `protection` is gone (armor is in `staying_power`; posture and terrain are WS-07's). WS-11's unit `GroundStats { o[w], c[t], mobility, frontage }` is built from it (P-11-L1), so the template `weapon` share is no longer needed (P-11-T1).
- **Carrying and flags (P-05e, P-05g).** `air_capacity` and `troop_capacity` are `sum` contributions of hull and components; `crew_by_class` comes from the hull class's content `crew: [(class, n)]`. Flags come from the hull class and from components that grant them: `aew` (the AEW&C hull and any component granting airborne early warning), `flight_deck`, `yard` (the design can host refits; its meaning is WS-11's) and the P-11b basing flags. WS-11 reads them for basing, lift and the combat view's `aew`.
- Munition designs deliver **lots** whose stats are the design's `MunitionStats` (salvo §7.4, option C). A new munition design never changes stock already delivered (RND-058).
- Deliveries: `rnd.outputs.deliveries: Vec<Delivery { design, count, destination: Site | Base | Unit, lot: Option<MunitionStats>, age_months: u16 }>`, produced in R3 and consumed by WS-11 (and WS-08 for launch vehicles) in R5b. Ship lines deliver to their `site` base (WS-11 §3.9); `age_months` is 0 except for second-hand sales (Full, P-05c).
- **Kit (P-05e).** Components may have slot kind `kit` (small arms, man-portable ATGM, MANPADS, night vision, radios). No hull has a `kit` slot; WS-11 reads the polity's best `Proven` component per kit class through the pure `best_kit(world, polity, kit_class) -> Option<ComponentIdx>` (highest `quality` contribution, ties by component ID).
- WS-11 → WS-05: unit sales (`Sell` → a market listing, Full, annex §E); refits are `ReviseDesign` projects whose result WS-11 applies to units, with refit lots from `Procure { destination: Unit(u) }` priced at the changed share (§4.7.3); captured units (WS-07/WS-11 event) add their design to `reverse_eligible`; `site_capacity(base)` for ship lines (Full, RND-072).
- WS-05 → WS-11 per unit-year: non-personnel O&S cost, its foreign share and supplier, and an `embargoed` flag. Under embargo the foreign share is unfunded, and WS-11's readiness rule decays as for any funded-fraction shortfall.

### 3.7 WS-08b and WS-08c contract (P-05a/b, applied; P-05-S1)

- Capability flags (`cap.offshore`, `cap.arctic`, `cap.observatory.{1,2,3}`, `cap.orbital_spectrometry`, `cap.lander`, `cap.aerocapture`, `cap.isru`) are content fields `grants: [CapFlag]` on techs, set when the tech is `Proven` by the polity. The resource flags (`cap.offshore`, `cap.arctic`, `cap.observatory.*`, `cap.orbital_spectrometry`) are WS-08c's interface (WS-08c §3, §4.8); `cap.aerocapture`, `cap.isru` and `cap.skyhook` are WS-08b's; `cap.lander` is read by WS-08c's `survey.in_situ`. Of these, WS-08b's Core rows read only `cap.aerocapture`; `cap.isru` stays granted but has no Core reader (P-05-S2, v0.8). Which flags Core content grants: §6.3 (P-05-K1).
- Best exhaust velocity `v_e` = max over the polity's proven rocket-propulsion techs of `base_ve × perf_true` (true value; WS-08 uses it for logistics).
- Launch-vehicle and spacecraft `DesignStats.space` (payload to LEO, dry mass, Δv, reliability, survey sensor class); deliveries to the launch site in `Procure.destination` (`Site(FacilityId)`), or to a constellation unit (`Unit`).
- **Launch cost per tonne (#93).** Every launch-vehicle design publishes `unit_cost_ref` > 0 and `space.payload_leo` > 0 (RND-059), so WS-08b's c_LEO = min over the polity's launch-vehicle designs of `unit_cost_ref` / `payload_leo` (WS-08b §4.9.1) is defined whenever the polity has one. WS-05 adds no separate field.
- **`cap.skyhook` (P-08c, #93).** Confirmed as the capability name, granted by the tranche-1 skyhook line (Fringe, 1 generation). That line is Full content, matching WS-08b's Full skyhook (P-08b-R1); Core content grants no `cap.skyhook`.
- **P-05b:** dev and unit cost of techs and components tagged `fissile` are multiplied by `1 + k_fis · (1 − fissile_self_sufficiency)`, k_fis = 1.0 [D], the fissile index published by WS-08c (P-05-S1) (no domestic fissile production doubles nuclear program costs).

### 3.8 WS-04 contract

- Out: `arms_dependency[j]` ∈ [0, 1] = share of this polity's 12-month procurement + O&S value whose supply depends on polity j (imported components, deals, spot buys, foreign spares).
- In: `rnd_morale` = 1 + 0.1·A_Technocrats (WS-04 §3.3), multiplying science information and maturity rates and dividing project execution growth mean excess: m_G − 1 → (m_G − 1)/rnd_morale.
- Gate: P-04a (RequestAcquisition, SetExportPolicy).

### 3.9 WS-08a start-state mapping (WS-05 is primary owner of `tech.level`)

| `tech.level` | Frontier year Y_b [D] | Public start observations per known tech [D] |
|---|---|---|
| VeryHigh | 1955 | 3 |
| High | 1952 | 2 |
| Medium | 1948 | 1 |
| Low | 1943 | 0 |
| VeryLow | 1935 | 0 |

- Techs with nominal date D_t ≤ Y_b are `Proven` (they are historical, so they work, §4.1.2), with one observation σ = 0.05 per subject.
- Techs with Y_b < D_t ≤ Y_b + 6 are `Known` with m_sci = 1 − (D_t − Y_b)/6 and the band's public observations (σ 0.3 perf, 0.5 cost, LR 2 viability) [D]. Observations, not a wider prior, carry the band difference, so beliefs stay calibrated.
- `tech.nuclear` (WS-11 owns weapon status): `Program` = a running development project on the fission-weapon generation-1 tech at progress 0.3 [D]; `Tested` and `Arsenal` = that tech `Proven`.
- Two polities in the same band start identical (WLD-021); per-polity overrides, if any, live in `content/settings/<s>/rnd_start.ron` (optional, owned by WS-05).

### 3.10 Pure query functions (UI, AI)

`estimate(view, draft) -> Estimate { point, p50, p80, months_p50, months_p80 }` (§4.5.7) · `market_quotes(view, item) -> Vec<Quote { seller, path, unit_price, lead_months, dependency }>` · `believed_stats(view, design) -> DesignStats` · `design_stats(content, truth, design) -> (DesignStats, Vec<Breakdown>)` (sim-only, for WS-11) · `believed_stats_band(view, design) -> (DesignStats, DesignStats)` (P-05-U1): the stats function of `believed_stats` evaluated twice, with every tech the design uses at the 10th and then the 90th percentile of the viewer's perf belief (comonotone [D]: no sampling, pure, and slightly wider than independent draws); each field's (low, high) is the min and max of the two evaluations, so a stat that falls as perf rises is still bracketed; fields that depend on no uncertain tech have low = high. For WS-09's craft plates and Procurement screen (UI-091) · **Requirements (§4.13):** `staff_requirement(view, hull) -> Requirement`; `staff_preview(view, req) -> Bid` (the staff's own constrained draft, for the editor; no contractor draws); `p_meet(view, draft, param) -> f64`; `value(view, draft, req) -> f64`; `apuc(view, draft, quantity, rate) -> (f64, f64)` and `pauc(…)`; `change_quote(view, project, change) -> Trade` · `p_works(belief) -> f64` = weight of the +1 component · `auto_design(view, hull, objective) -> Option<DesignDraft>`: greedy slot fill, in slot order, choosing the placeable component with the highest marginal objective value per unit cost that keeps the draft feasible; ties break by component ID; objectives are per-hull-class weight vectors in content. AI polities (WS-06, §3.5) and private ventures (Full, annex §G) use it; the player may use it as a starting draft.

### 3.11 Notifications (SYS-012, P-02-R4)

WS-05 raises player-facing notifications only through WS-02's notification contract (kind, severity, subject, tick, source, breakdown link; ConOps §6). The kinds below are content-named `rnd.*`; severity uses three levels, info · warning · critical [D], mapped to WS-02's enum when P-02-R4 lands. A notification goes to the polity that owns the subject (and, for public kinds, to every high-fidelity polity). Events other subsystems read (§3.5) are unchanged; a notification is raised beside the event, not instead of it. Interrupt defaults are WS-02/WS-09's (ConOps OQ-11); the suggested on-by-default set is marked ●.

| Kind | Raised when | Severity | Subject | Breakdown link | Tier |
|---|---|---|---|---|---|
| `rnd.design_review` | Project passes progress 0.4 (design review; design freeze) | info | project | EAC | Core |
| `rnd.feasibility_finding` ● | `Penalty` gate revealed at the review (§4.4) | warning | project, tech | EAC gate-penalty term | Core |
| `rnd.blocked` ● | `Requires` gate stops the project at 0.7 (§4.4) | warning | project, tech | the hint fields (needs tags) | Core |
| `rnd.test_passed` | Integration or acceptance test passes (§4.5.5) | info | project | p_works evidence terms | Core |
| `rnd.test_failed` ● | Integration or acceptance test fails | warning | project | p_works evidence terms; EAC rework term | Core |
| `rnd.project_complete` ● | Development completes (tech `Proven`) or a design is accepted | info | tech or design | achieved stats (`design_stats`) | Core |
| `rnd.overrun` | EAC first exceeds BAC × 1.25, then each further +0.25 × BAC [D] | warning | project | EAC | Core |
| `rnd.dead_end_likely` | A `Developing` or funded tech's p_works first falls below 0.10 (§4.2.3 band) | warning | tech | p_works evidence terms | Core |
| `rnd.dead_end_consensus` ● | p_works first falls below 0.02 (the §4.2.5 dead count) | critical | tech | p_works evidence terms | Core |
| `rnd.discovery` | A tech becomes `Known` by discovery (§4.4) | info | tech | field effort | Core |
| `rnd.gate_hint` | Science reveals a gate hint or penalty factors (§4.4) | info | tech | field effort | Core |
| `rnd.boost_revealed` | A Boost edge is revealed (§4.4) | info | edge | EAC | Core |
| `rnd.first_delivery` ● | A line's first delivery (with `DesignFielded`) | info | line, design | unit cost | Core |
| `rnd.delivery` | Whole units delivered this tick (one per line per tick) | info | line | unit cost | Core |
| `rnd.delivery_halted` ● | A line or deal stops delivering (`DeliveryHalted`: embargo; yard in Full) | critical | line or contract | dependency | Core |
| `rnd.foreign_fielded` | Another polity fields a design (public `DesignFielded`) | info | design | — | Core |
| `rnd.request_accepted` | A request to the player as seller was accepted automatically (OQ-R5) | info | contract | quote | Core |
| `rnd.offer_received` ● | An offer reaches the player (§4.8.2) | info | offer | quote | Core |
| `rnd.offer_lapsed` | An offer made or received lapses unanswered | info | offer | — | Core |
| `rnd.deal_signed` | `ArmsDeal` or `LicenseGranted` for the polity | info | contract | quote | Core |
| `rnd.order_rejected` | An order is rejected (ARC-022: no slot, infeasible draft, policy refusal, …) | warning | order | the binding constraint | Core |
| `rnd.requirement_drafted` | A staff draft is created (§4.13.2) | info | requirement | the trigger | Core |
| `rnd.proposals_received` ● | A solicitation closes with ≥ 1 bid (§4.13.3) | info | requirement | bid values | Core |
| `rnd.no_bid` | A contractor declines (§4.13.3) | warning | requirement, contractor | binding param, gap, `needs` | Core |
| `rnd.requirement_at_risk` ● | A KPP's P(meet) first falls below 0.5 (warning) or 0.2 (critical) (§4.13.5) | warning / critical | project | P(meet) evidence terms; option quotes | Core |
| `rnd.requirement_missed` ● | A KPP missed at acceptance (§4.13.6) | warning | design | achieved vs. threshold | Core |
| `rnd.contractor_distress` | `ContractorDistress` (annex §F) | critical | contractor | capital | Full |
| `rnd.multiyear_liability` | A multiyear commitment is broken (annex §Q) | warning | line | liability L | Full |
| `rnd.venture_result` | A private venture completes (annex §G) | info | contractor, tech or design | EAC | Full |

**Critical kinds (P-05-A2, v0.8):** `rnd.dead_end_consensus` and `rnd.delivery_halted` stay `critical`, so they always stop the clock for the player (WS-02 §3.3 always-on rule): each is a once-per-tech or once-per-line decision point (stop funding; re-source or revise), rare enough (≈ 10 hard dead ends per world) not to nag. Project gates are the review, block, test and completion kinds; deliveries are `rnd.first_delivery`, `rnd.delivery` and `rnd.delivery_halted` (D-2's interrupt list). The 0.10 and 0.02 bands are the §4.2.3 UI bands; `rnd.overrun` is the only band introduced here. Full kinds are listed so the kind set needs no change when the annex is ported. RND-107.

## 4. Model

Notation: monthly ticks; real amounts are deflated by WS-03's R&D cost index for R&D and by the price level for procurement; `u` = immaturity (§4.5.3).

### 4.1 Tech graph and world truth (P-1)

**4.1.1 Structure.** Content defines science fields, engineering domains, tech lines and singletons, components, hull classes and enabler candidates (§6). A line expands into generation techs `tech.<line>.g<k>`. Generation k+1 lists generation k as a prerequisite. Lines may list prerequisites in other lines. Each tech carries: field weights (1–2 fields), a domain, a nominal date D_t = `first + (k − 1)·step_years`, base development cost `base_dev × step_dev^(k−1)`, viability class, a performance prior, a cost prior, `gate_candidates` (2–5 other lines that could plausibly enable it), optional `grants`, `econ_effects` and component templates. Optional per line: `basis` (§4.1.5), `gating` (per-generation gate probabilities, §4.1.3), `sci_boost` (§4.3), and the `needs`/`provides` tags and `precedent` that §6.4 validates.

**4.1.2 Sampled truth** (`WorldgenRng::stream` with tag `"rnd"`, keyed by content ID and purpose; WS-02 §3.4, ARC-034, P-05-A1):
- **Outcome: works, soft-gated or hard dead.** Per line: p_line ~ Beta(α_c, β_c) by class (key: line ID) is the probability a generation is *not* hard-dead. Per generation (key: tech ID): works ~ Bernoulli(p_line); if it works, it is soft-gated with probability s_c (§4.1.3). Techs with D_t ≤ scenario start are `historical`: they work, are never gated and have nominal-mode performance. For a line with a `basis`, a generation works iff its basis is true and this draw succeeds (§4.1.5).

| Class | Beta(α, β) not hard-dead [D] | s_c (gated, given works) [D] | Works ungated / soft / hard |
|---|---|---|---|
| Established | (99, 1) | 0.06 | 0.93 / 0.06 / 0.01 |
| Promising | (23, 2) | 0.29 | 0.65 / 0.27 / 0.08 |
| Speculative | (8, 2) | 0.56 | 0.35 / 0.45 / 0.20 |
| Fringe | (3, 2) | 0.83 | 0.10 / 0.50 / 0.40 |
| Longshot | (1, 14) | 0.90 | 0.007 / 0.060 / 0.933 |

- **Performance** (Log): a mixture (disappointing, nominal, breakthrough) with weights (0.15, 0.75, 0.10), component medians (0.75, 1.0, 1.3) and log-σ 0.10 each [D]. A line may override it. Truth is drawn from the same mixture as the prior, so beliefs are calibrated.
- **Cost** κ (Log): Normal(0, σ_κ) in logs, σ_κ = 0.35 [D]. κ multiplies the tech's development effort and the unit cost of components that use it.
- **Boost edges** (help, never gate). (a) Authored (`enablers.ron`: from, to, p, b), one draw each (key `edge:<from>><to>`). (b) Procedural: for every ordered pair of lines in different fields, an edge exists with p_rand = 0.002 [D] (≈ 10 valid edges per world for the default content: a pair yields an edge only if the source has a generation dated no later than the target's chosen generation), keyed by the pair, so adding a line only adds pairs. The target generation is drawn uniformly; the source is the source line's generation with the latest D ≤ target D; b ~ U[0.15, 0.40] [D].

**Expected dead ends** with the Core tranche (§6.3, v0.6: 21 historical, 49 Established, 30 Promising, 17 Speculative, 7 Fringe, 1 Longshot; 5 Speculative techs are members of `basis.quantum_coherence` at p_b 0.8; VTOL gating schedule): hard ≈ 10.8, soft ≈ 22.2, ratio 2.05 [V: computed, same rule]. Tranche 1: hard ≈ 31, soft ≈ 65 (annex §M). The target band for soft/hard is 2–3 (OQ-R6, closed): a dead end should more often be "not yet" than "never". Not every hard dead end is encountered, because a dead generation truncates its line. M2(b) B1 reports both counts and their spread.

**4.1.3 Soft gates** (`GateTruth`, key `gate:<tech>`):
- Enablers: 1 (p 0.7) or 2 (p 0.3) [D] (Longshot: 2 or 3, p 0.5 each) lines drawn from the tech's `gate_candidates`. In each, the enabling generation is the one whose D is closest to D_t + Δ, Δ ~ U[−5, +25] years [D], so enablers often arrive *after* the tech's nominal date: the tech is possible before it is practical.
- Kind: `Requires` with p 0.4 (Longshot 0.7), else `Penalty` with cost_mult ~ LogUniform[3, 10] and perf_mult ~ U[0.5, 0.8] [D].
- Enablers come only from authored candidates, so a tech's gate depends only on its own content and its candidates' IDs (ARC-034). Content validation requires the line graph of prerequisites ∪ `gate_candidates` to be acyclic, so no gate cycle can be sampled.
- Gates are satisfied for a polity when all enablers are `Proven` by it.
- **Gating schedule.** A line may set `gating: [s_1, …, s_n]`, one gate probability per generation, replacing s_c [D]. Example: VTOL `[0.85, 0.5, 0.15]`; its early generations usually work but need thrust, control and structure they don't yet have, and later ones rarely do. Hard-dead odds stay line-level, so §4.2.5 is unchanged. Validation: entries in [0, 1], one per generation.

**4.1.4 Repeatable techs.** A `Repeatable` line (≈ 12, about one per domain: engine efficiency, sensor sensitivity, computing density, specific strength, manufacturing productivity, crop yields, medicine, launch cost, power density, armor efficiency, quieting, guidance accuracy) has levels `tech.<line>.r<k>`, k ≤ max_levels (default 30), all sampled at worldgen. Level k: always works and is never gated; true gain g_k = g0 · d^(k−1) · min(LogNormal(mean 1, CV 0.3), 2.0) [D] (the clip binds in 0.6% of draws; mean multiplier 0.999, so g0 is not renormalized) (g0 and d per line, e.g., 0.03 and 0.95); nominal date D_k = first + (k − 1)·cadence; effort = base_dev · step_dev^(k−1) · premature(D_k) (step_dev ≈ 1.35). Only level k+1 is `Known` when level k is `Proven`. Levels are **not** `TechIdx` entities: a repeatable line is one `RepeatableIdx` (dense, sorted by line ID) with a `level_proven: u8` counter. Level string IDs are zero-padded, `tech.<line>.r01`…`r30` (`max_levels` ≤ 99, validated), and prerequisites may not name a level. Each line has **one belief subject** (gain of the currently `Known` level, Log scale), in its own WS-05 subject range (P-02b); the subject is **bound** to one level (stored with it). Observation producers compute the value from the truth gain of the receiver's bound level, whatever level the source event concerns. When the bound level is proven (R3), its achieved gain moves to `RndState`, and the subject is re-bound and re-initialized to the next level's prior in **I1, after that tick's observations are applied**, so no observation crosses a level-up. It is developed by a development project at fixed u = 1/3 with no science phase. The cumulative effect exp(Σ g_k) multiplies the line's target stats (`effects: [(domain, stat)]`) in designs finalized afterwards, or enters §4.9 as an econ effect. So Σ g_k ≤ 2 · g0 (1 − d^L)/(1 − d) for L = max_levels: the gain is bounded (≤ 0.94 in logs for g0 0.03, d 0.95, L 30; expected ≈ 0.47). Repeatables are not counted in the 300 baseline nodes.

**4.1.5 Physics bases.** Content may define bases (`bases.ron`: id, name, field, p), each an uncertain physical premise that several lines rely on: e.g., `basis.high_tc` (high-temperature superconductors are practical engineering materials) and `basis.quantum_coherence` (large coherent quantum systems are practical). Truth: B_b ~ Bernoulli(p_b), key `basis:<id>`, one draw per world. A member line (`basis: "basis.x"`) draws its own outcome per §4.1.2 from its class, which for members means engineering risk *given* the premise; a member generation works iff B_b and its own draw succeed. A false premise makes every member hard-dead at once; a true one leaves each with its own risk. Gates are drawn only for members that work. Historical lines can't be members (RND-003). Use a basis when ≥ 2 lines share a premise; a lone long shot uses the Longshot class. Bases are keyed by ID, so adding a basis or a member changes no other truth (ARC-034).

### 4.2 Beliefs (P-2, ADR-0008)

**4.2.1 Subjects.** Per known tech, three subjects:

| k | Subject | Scale | Prior (= sampling distribution) |
|---|---|---|---|
| 0 | viability v | Linear | 2 components at +1 (not hard-dead) and −1 (hard-dead), σ_c = 1e-3, weights (p̄_class, 1 − p̄_class), p̄ = Beta mean |
| 1 | performance | Log | the §4.1.2 mixture |
| 2 | cost κ | Log | Normal(0, σ_κ) |

For a basis member, the viability subject is the tech's own outcome given its premise; each basis known to the polity has one more viability subject of the same form (prior p_b), known as soon as any member is (§4.2.8). Gates have no belief subject: they are revealed as discrete findings (§4.4). Unknown techs are `None`. A tech becomes known by discovery (§4.4), by a prerequisite generation becoming `Proven`, by public fielding (§4.2.4), by espionage, or at start (§3.9).

**4.2.2 Effort → precision → observations.** Science, tests and other sources add precision Δτ_k (on the subject's scale) to `acc[k]`. At most once per quarter per subject (in months where (month + field index) mod 3 = 0, which spreads the load), and at every test, an accumulated `acc[k]` is emitted as one `Observation` with noise σ = 1/√acc[k] and value = truth (perf, cost: truth × exp(N(0, σ)) on the Log scale; viability: v_true + N(0, σ)), then `acc[k]` is reset. Pooling is exact for Gaussian observations (D2).

**4.2.3 Binary evidence.** A test outcome with likelihood ratio LR = P(outcome | works)/P(outcome | dead) is pushed on the viability subject as value +1 (if LR > 1) or −1 with noise σ_o² = 2/|ln LR| − σ_c². The mixture update then reproduces the exact Bernoulli posterior [V: computed, `prototypes/rnd/test_rnd.py::rnd_011`: 15 cases, error < 1e-15]. UI bands on `p_works` [D]: "likely dead end" < 0.10, "consensus dead end" < 0.02. Nothing ever sets it to 0.

**4.2.4 Observing others.** When a polity's design receives its first production delivery, its techs become `Fielded` for that polity and a public `DesignFielded` event fires. Every other high-fidelity polity, for each tech in the design: becomes `Known` if it was `Unknown`; receives viability evidence LR = 50 [D]; and receives a perf observation with σ = 0.25 / (1 + intel_q), where `intel_q(i, j)` ≥ 0 is WS-06's Q_ij of observer i toward fielder j (default 0; P-05-D1) [D]. Fast followers therefore skip most of the dead-end risk, not the cost.

**4.2.5 Cross-generation inference.** Generations of a line share the line-level p (§4.1.2), so a polity's history with the line is exact evidence. For each line the polity keeps counts s (generations `Proven`, including historical ones) and f (**dead generations**: a generation counts as dead when the polity's `p_works` for it first falls below 0.02, the "consensus dead end" band; it is never un-counted). When generation k becomes `Known`, its viability prior weight is p̄ = (α + s)/(α + β + s + f), with (α, β) the line's class Beta and s, f over generations < k. If s or f changes while k is already `Known`, k receives binary evidence with LR = odds(new p̄)/odds(old p̄), which is exact because k's own evidence depends only on k's viability. Note that f uses a belief threshold, so about 2% of counted dead generations work [D]. Calibration evidence: annex §M. For Established and Promising lines (α ≥ 23) history barely moves the prior; that is the correct inference.

**4.2.6 Espionage yield.** For each subject in scope that the target knows: Log/Linear subjects yield an observation with precision max(0, τ_target − τ_stolen)/k_spy², k_spy = 1.2 [D], where τ_target = 1/σ² of the target's belief on the subject's scale; viability yields evidence with ln LR = max(0, logit p_T − logit p̄_class − L_stolen). The copied amount is recorded in `stolen`, so repeated thefts never make the thief more certain than the target. `TechTransfer`: thief m_sci ← max(own, 0.7·m_sci,target) [D].

**4.2.7 Published science.** Science funded from `civil_rnd` in an unclassified field is published: each emitted observation is also pushed to every other high-fidelity polity that knows the tech, with σ ×√2 and an independent noise draw [D]. Defense-line science and classified fields are private. This is Terra Invicta's global/private split (m1-findings §3.1) as a policy choice.

**4.2.8 Basis updates (exact).** Let L_B be the log-odds of a basis and L_j the log-odds of member j's own outcome given the premise. Members' own outcomes are independent given B, and every piece of viability evidence about a tech depends only on whether it works, so the posterior factorizes and these updates are exact [V: computed, `prototypes/rnd/basis_check.py`]:
- Viability evidence on member j with likelihood ratio LR (tests, fielding, espionage, and gate events per S-3, §4.4): L_j += ln LR and L_B += ln(p_j·LR + 1 − p_j), where p_j = σ(L_j) before the update. Both are pushed as §4.2.3 binary observations.
- Science on member j splits its viability information between the member's own subject and the basis subject, half each [D]. The producer observes the two truths separately (B_b and the member's own draw, each ±1, at half the phase precision), not whether the member works; that is what keeps this split exact. A polity can also set `SetResearchPriority` on the basis itself (its field comes from content), which buys basis information only.
- A member becoming `Proven` pushes LR = 10⁴ by the first rule, so the premise is effectively proven for every other member.
- A member's p_works = σ(L_B)·σ(L_j). Everything that reads p_works (UI bands, maturity labels, the AI kill threshold, RND-012) reads this product. §4.2.5's counts run on the own subject: s counts generations whose own outcome is proven, f counts generations whose σ(L_j) first falls below 0.02, and p̄ is the own subject's prior. A false premise therefore never inflates a line's dead count, and a basis member's line history stays exact evidence about its own Beta.

**4.2.9 Maturity label.** The class a player sees for a known tech comes from its current p_works, not from content [D]: ≥ 0.955 Established · ≥ 0.86 Promising · ≥ 0.70 Speculative · ≥ 0.33 Fringe · otherwise Longshot. The thresholds are midpoints between the class prior means (0.99, 0.92, 0.80, 0.60, 0.067), so a newly known tech shows its authored class, except a basis member, whose p_works includes the premise: a Speculative member shows Fringe at discovery (0.8 · 0.8 = 0.64; 0.8 · 0.6 = 0.48). That is intended: the label carries the premise's doubt. A known gate hint appends "needs <tag>" (§6.4); an unresolved `Penalty` finding appends "premature".

### 4.3 Science

Per field f, real effort per month e_f = (paid civil_rnd[f] + defense allocations to f) × rnd_morale. The `effort` Tracked variable is a 60-month EMA of e_f (used for discovery and display). Within the field, e_f is split across `Known` techs that are not `Proven`, by `priority`:

```
e_t       = e_f · priority_t · w_tf / Σ_j priority_j · w_jf
Δm_sci,t  = e_t / E_sci,t,          E_sci,t = φ_sci · base_dev_t · premature(t, year)    φ_sci = 0.15 [D]
Δτ_k,t    = info_k · e_t / E_sci,t  (× 0.8 if classified)    info = (viability 1.2, perf 30, cost 15) per full science phase [D]
premature = exp(max(0, D_t − year) / τ_p),   τ_p = 8 years [D]
```

m_sci is capped at 1 (TRL 4). One full science phase cuts perf σ from ≈ 0.17 (the mixture's moment σ) to ≈ 0.12 and cost σ from 0.35 to ≈ 0.21, and gives a working tech an expected viability ln LR of 2·1.2 = 2.4 [D: arithmetic]. Premature work is possible but costly, which paces the 1955–2060 timeline without hard date gates.

**Science infrastructure (`SciBoost`, Full, RND-027).** Moved to the annex (§C). Core parses `sci_boost` and applies no multiplier.

### 4.4 Discovery and hidden enablers

- **Hidden techs.** A line's first generation (and singletons) start `Unknown` unless §3.9 makes them known. Monthly discovery hazard h_t = 1 − exp(−κ_d · (effort_f/e_ref,f) · r(year)), r = clamp((year − (D_t − 10))/10, 0, 1)², κ_d = 0.05 [D], `e_ref,f` from content (≈ a 1955 major power's effort in the field). Requires every prerequisite to be at least `Known`. One stream per (polity, field, tick) draws all of the field's discovery checks.
- **`Requires` gates.** A project on gated tech B reaches its integration milestone (progress 0.7) and stops there with a `Blocked { fields }` event unless the gate is satisfied. The hint (B, field of each missing enabler) is recorded. The event pushes viability evidence ln LR = ln 10⁴ (§0). While blocked, spending buys no progress (§4.5.2); the player can pause.
- **`Penalty` gates.** While the gate is unsatisfied, B's true effort is × cost_mult, and components of B placed in designs finalized meanwhile get perf × perf_mult. At the design review (progress 0.4), a `FeasibilityFinding { fields, cost_mult, perf_mult }` reveals the penalty exactly and pushes viability evidence ln LR = ln 10⁴ (§0); the EAC is re-baselined with it as its own breakdown term. The player decides: pay to be early (completion is allowed, e.g., an early, weak laser weapon) or pause until the enablers are proven. Once they are, the effort for remaining progress returns to normal, and a `ReviseDesign` restores full performance.
- **Finding gates early.** Science in B's field reveals each gate's hint with monthly probability 1 − exp(−κ_g · e_B/E_sci,B), κ_g = 0.5 [D] (about 40% over a full science phase), and reveals a `Penalty` gate's factors as well with half that probability. Only working techs are gated, so a revealed hint proves viability: it pushes ln LR = ln 10⁴ like the gate events (S-11, Sean 2026-12-02; the UI shows "not a dead end; needs <tag>"). Espionage on a polity that has the finding copies it, with the same evidence. When every enabler is `Proven` and a hint exists, the gate is marked satisfied in the UI.
- **Boost edges.** If A is `Proven` when B's project starts, B's true phase efforts are multiplied by (1 − b), so EAC shows an unexplained underrun. The edge is revealed (a) at that project's first test, or (b) monthly with probability 1 − exp(−κ_e · effort_field(B)/e_ref) while A is `Proven` and B is `Known`, κ_e = 0.02 [D] (Terra Invicta's random unlock, m1-findings §3.1).

### 4.5 Projects (engineering)

**4.5.1 Slots.** N_slots = clamp(round(√(B/B_slot)), 1, 20), where B is the 12-month paid total of `defense_rnd` + `space_program` + the project share of `civil_rnd`, and `B_slot` (content, real RC) is the cost of a typical project-year in the era [D]. B = 25·B_slot gives 5 slots. Science programs use no slots. Starting a project beyond the slot count is rejected; a drop in slots never cancels running projects, it only blocks new ones. **Slot use (S-13, Sean 2026-12-02):** a paused project (funding 0) and a `Blocked` project hold no slot. Raising a paused project's funding above 0 needs a free slot, else the order is rejected (`rnd.order_rejected`). When a `Blocked` project's gate is satisfied and no slot is free, it becomes paused (funding 0) and waits for the owner's order; otherwise it resumes at its funding. A `Sponsor::Buyer` project (§4.8.2a) holds no slot (v0.8). Slots are counted at stage start, projects in ID order. M2(b) S-12's "pause on `Penalty`" pays only because of this rule.

**4.5.2 Funding response (diminishing returns per project).** Each project has a true efficient rate R* = E_phase / T_phase (§4.5.3). With requested funding f and x = f/R*:

```
productive work  w = f − o·R*·(1 − x)     for x ≤ 1      (standing-army overhead o = 0.25 [D])
                 w = R*·(1 + β·ln x)       for x > 1      (crash returns β = 0.5 [D]; x capped at 3)
progress         Δp_phase = max(0, w) / E_phase
```

Fixture: x = 0.5 → w = 0.375 R*, so cost per unit progress is ×1.33; x = 2 → w = 1.347 R*, cost ×1.49 for a ×0.74 duration. Progress stops at x ≤ o/(1 + o) = 0.2. Spending is always f: unproductive spending is booked as overhead or crash premium in the EAC breakdown. While `Blocked`, w = 0.

**4.5.3 Execution growth (calibrated, [V: computed] against [V] anchors).** At project start, immaturity u = clamp((6 − TRL_min)/3, 0, 5/3), with TRL_min the lowest TRL among the techs the project must mature (a development project's own tech; a design's non-`Proven` techs; 6 if none). Two v0.7 terms (§4.13; P-05-R2): **contractor know-how**: for a tech on the contractor's specialty lines, TRL_eff = min(6, TRL + 1.5·h) replaces TRL in TRL_min (§4.8.5); **design margin**: for a design, m = min(1 − Σ mass/(capacity·(1 − fuel_min)), 1 − Σ draw/Σ generation); if m < m_ref = 0.10, u += 0.33·(m_ref − m)/m_ref [D], about one TRL step at m = 0, then the clamp at 5/3. A draft that "just fits" a stretch requirement carries growth risk. From one stream per project:

```
G (execution growth)  ~ LogNormal(mean 1.03 + 0.54u, CV 0.20 + 0.80u)       contractor competence c: (mean − 1)/c, CV/c
S (schedule growth)   ~ LogNormal(mean 1.04 + 0.30u, CV 0.15 + 0.30u),  corr(ln G, ln S) = 0.6 [D]
BAC (baseline)     = base · E_belief[κ] · premature · fissile             (the engineering point estimate)
True effort E_true = base · κ_true · premature · fissile · (1 − boosts) · G
True months T_true = T̂ · S
```

The estimation error κ_true/E_belief[κ] is not a separate draw: it is whatever the polity's belief gets wrong, and its spread is the belief σ (calibrated, RND-012).

Fit and evidence (GAO-07-406SP start mix, GAO split, ACAT CV, RAND schedule; `scenarios.py::b3_growth`): annex §M. **The GAO split governs** (OQ-R3): the overall mean follows from the start mix (1.30), and only the CV is fitted to ACAT. By TRL_min: 3 → mean 1.57, 4 → 1.39, 5 → 1.21, 6 → 1.03.

**4.5.4 Phases and earned value.** Phases Design [0, 0.4), Build [0.4, 0.7), Test [0.7, 1.0] of planned effort ω = (0.4, 0.3, 0.3). ln G is split across phases with variance shares (0.5, 0.30, 0.20) [D, tuned M2(b)], so most growth appears early: phase cost rates 1.37, 1.30, 1.20 on average (CPI-stability evidence: annex §M). Reported monthly:

```
BAC = baseline point cost,   EV = progress · BAC,   AC = Σ spending,   CPI = EV/AC
EAC = AC + (BAC − EV)/CPI                                            [R: standard EVM CPI method]
EAC breakdown: BAC + realized growth by phase + rework (tests, spec changes) + overhead + crash premium + projected growth (BAC − EV)(1/CPI − 1)
```

The true final cost is never shown. Terms sum exactly (ARC-041).

**4.5.5 Tests.** Two milestones: integration test at progress 0.7 and acceptance at 1.0. For each tech the project matures:
- If the tech works: the integration test fails iff the test-phase growth draw exceeds a threshold, so P(fail) = 0.15 + 0.25u [D]. Failure and overrun are the same event, not separate rolls. Acceptance passes with q = 0.9; each failure costs 10% of BAC and 2 months of rework [D].
- If the tech is a hard dead end: tests pass with p_fp = 0.05 [D], and acceptance always fails, so a hard-dead project can never complete. (Soft gates act before tests, §4.4.)
- Each outcome pushes binary evidence (LR from these probabilities; e.g., u = 0.67 gives LR 1/3.0 for a failure and 13.6 for a pass) plus perf precision 100 and cost precision 50 [D].
- AI triage on these outcomes (θ_kill, M_pause, m_start) is the §3.5 rule (S-12, P-05-D2).
- Completion: the tech becomes `Proven`; its components unlock; `grants` apply; the next generation becomes `Known`; the cost belief gets an observation with σ 0.05.

**4.5.6 Spec changes.** `ChangeSpec` replaces one slot's component. Changed share χ = the changed component's share of the draft's unit cost. Lost progress Δp = p·χ·k_rw, k_rw = 0.5 before design freeze (progress 0.4) and 1.0 after [D], plus a 1-month review halt; the changed share draws a fresh phase growth factor. GAO found that 63% of programs changed requirements after development began [V: GAO-08-467SP].

**4.5.7 Estimates.** The baseline shown at approval is the **engineering point estimate** (belief mean of cost × base effort; T̂ from content). `estimate()` also gives P50/P80 for cost and months by Monte Carlo over the polity's cost belief and the public G and S distributions at its u over a **committed 256 × 3 scrambled Sobol point set** (`content/core/rnd/estimate_points.ron`, normal-transformed, generated offline by `prototypes/rnd/make_estimate_points.py`, so the UI is reproducible and sim-core needs no QMC crate) [D]. A polity that budgets at P80 overruns in about 20% of projects (RND-038). AI budgets at P50 by default; the player chooses.

### 4.6 Craft design

**4.6.1 Domains and hull classes.** 8 domains, 57 hull classes, 26 of them in the Core tranche (§6.3). Rotary-wing is its own domain because a domain owns its structure line: rotor craft scale with the rotorcraft line, not with fixed-wing airframes. A hull class defines target class, slot list (kind, count, max size), mass capacity, base structure stats, the laws used, its sensitivity tier, its hull options and its `derivable_to` siblings (§4.6.7). Hull instances scale by the domain's structure tech generation (airframe, hull materials, armor), so there are 57 class templates, not one per generation.

**4.6.2 Components.** A component template belongs to a tech line; generation k's instance has stats `base × step^(k−1) × perf_true(tech)` for performance-scaled stats, and unit cost `base_cost × cost_step^(k−1) × κ_true`. Each has slot kind and size, mass, power, and contributions `(stat, op, value)`. Components with tech status below `Proven` can be placed if m_sci ≥ 1/3 (TRL ≥ 2); the design project then matures them concurrently at its u.

**4.6.3 Derived stats.** Pure, ordered; every stat returns a `Breakdown`:
1. **Feasibility:** hull options apply first (capacity, added slots, structure mass; §4.6.7). Each slot's kind matches and size ≤ max; Σ component mass + structure ≤ mass capacity × (1 − fuel_min); Σ power draw ≤ Σ power generation. Infeasible drafts are rejected with the binding constraint named.
2. **Combine:** `sum` (staying power add-ons, magazine capacity, channels, cm_cap), `max` (sensor, ew), `min` (reliability floors), `product` (signature multipliers).
3. **Fill:** leftover mass becomes fuel or propellant where the domain has a fill law.
4. **Laws** (code; constants in domain content):

| Law | Form | Used for |
|---|---|---|
| `LogMassRatio` | out = k · eff · ln(m₀/m₁) | Spacecraft Δv (Tsiolkovsky, eff = v_e); aircraft and missile range (Breguet, eff = (V/c)·(L/D)) [R: textbook] |
| `Admiralty` | V = c · (P / Δ^(2/3))^(1/3) | Ship and submarine speed [R: Admiralty coefficient] |
| `Ratio` | out = k · (a/b)^e | Ground mobility (power/mass), sortie rate (maintainability) |
| `StagedPayload` | payload = m₀ · ((e^(−Δv_req/(n·v_e)) − ε)/(1 − ε))^n | Launch-vehicle payload to LEO, Δv_req = 9.4 km/s [R] |

Fixtures [V: computed]: `StagedPayload` with n = 2, v_e = 3.0 km/s, ε = 0.1, m₀ = 100 t gives 1.460 t to LEO; with v_e = 4.4, 7.328 t. `LogMassRatio` with eff 3.1, m₀/m₁ = 10/4 gives 2.841 km/s.

5. **Cost:** first-unit cost c1 = (hull cost(mass) + Σ component costs) × Π option `cost_mult` (v0.7's `opt.naval` unit-cost rule, kept for every option); design development effort = k_dev(domain) × c1 × (1 + 0.5 × number of new components) [D]. **Revisions (v0.8, P-05-R3):** for `Revise { base, draft }` (own, licensee or buyer-funded):

   ```
   χ       = changed cost share of the draft's c1: components not in the same slot in the base,
             plus the structure cost if the hull class, hull options or structure generation changed
   effort  = k_dev(domain) × c1_draft × max(χ_min, χ) × (1 + 0.5 × n_new),   χ_min = 0.10 [D, B11]
   months  = T̂_design × max(0.25, √χ)                                         [D, B11]
   n_new   = components in the draft that are not in the base
   ```

   χ_min is the floor for integration and test. u, growth (§4.5.3), tests (§4.5.5) and the margin term are unchanged, so a revision with proven components is also low risk through u alone. The effort breakdown gains a `revision_share` term (ARC-041). χ here is the same χ §4.7.3 and §4.8.2b use. RND-130.
6. **Staying power:** hull base × (mass/mass_ref)^(1/3) + Σ armor and compartment contributions [D]. Surface and subsurface hull bases are set so the hull term is 0.1 · (mass in t)^(1/3) standard hits before add-ons (Hughes's cube root as WS-11 fits it: 9,000 t → 2.08; P-05e, FRC-015).
7. **Requirement stats (v0.7, P-05-R2; all [D], tuned in B10):** pure functions of the draft with breakdowns, used by requirements (§4.13); WS-07 and WS-11 don't read them in Core (P-11-R2 lists Full uses).

| Field | Domains | Rule |
|---|---|---|
| `cruise_speed` | air, rotary, surface, subsurface | `speed` × ratio. Air: max over engines' `cruise_ratio` contribution (default 0.45; supercruise-capable generations ≥ 0.75). Rotary 0.8. Surface and subsurface: `Admiralty` at 25% power, ratio 0.25^(1/3) = 0.630 |
| `payload` (t) | air, rotary | Σ hardpoints × hull `kg_per_hardpoint` / 1000 + internal bay and cargo contributions (`sum`) |
| `combat_radius` (km) | air, rotary | hull `r_prof` (fighter, strike 0.40; bomber, transport 0.45; rotary 0.40) × the `LogMassRatio` range with `payload` carried throughout. `range` stays the ferry range (payload 0). Ships quote range at cruise: `range` × (speed/cruise_speed)², from P ∝ V³ |
| `endurance_hours` | air, rotary | ferry `range` / `cruise_speed` (time on station for AEW&C, patrol, ISR) |
| `maintainability` | all but munitions | hull base × Π component `maint` (`product`, default 1.0; e.g. low-observable coating 0.7, steam plant 0.85, gas turbine 1.1, AESA 1.1, pulse radar 0.9) |
| `availability` | all but munitions | A = r / (r + (1 − r)·k_dom/maintainability), r = `reliability`; k_dom air 4, rotary 5, surface and subsurface 2, ground 3, space 0. Fixture [V: computed]: r 0.9, maintainability 1, air → 0.692, near typical fighter mission-capable rates [R] |

Requirement-only values (functions, not fields): `cost_per_tonne` = `unit_cost_ref`/`payload_leo`; `domestic_share` = share of unit cost from `InHouse` slots; `sensitivity` (§4.8.2 tier); `apuc`, `os_per_year`, `months` (§4.7.5, §4.5.7). Hull options (§4.6.7) apply in steps 1 and 5 and to O&S (§4.7.4).

**4.6.4 Specified vs. achieved.** `specified` = the stats computed from the owner's belief means at design time. `achieved` = the stats computed from truth, revealed to the owner at acceptance and used by WS-11 from then on. Any other polity's view is `believed_stats`: the same function over its own beliefs (prior means for techs it doesn't know). This needs no per-design belief subjects, and the Measured doctrine (salvo §7.3) reads it directly.

**4.6.5 Placement.** External placement is stored for the 2D silhouette and never read by stat, cost, hash-relevant derived or combat code (OQ-3).

**4.6.6 Lift and roles.** Air and rotary hulls have one `lift` slot [D]. Fixed-wing hulls take wing components (straight, swept, delta, variable sweep) and the VTOL family (vectored thrust, lift fan, tailsitter); rotary hulls take rotor, compound and tiltrotor components. Lift components act through ordinary contributions: a tailsitter sets the `no_runway` flag and costs payload and reliability; a tiltrotor beats a rotor on speed and range and loses on unit cost and O&S. Each rotary hull has ≥ 2 role slots: scout (EO/IR, datalink), utility (cargo, troops), ASW (dipping sonar, torpedo), attack (gun, ATGM, armor) (RND-060). The ground-effect hull is an air-domain hull with `sea_only` and a high-L/D `LogMassRatio` [D] (Full content). Niche craft (hydrofoil, air cushion, parasite bay, supercruise) and the niche-dominance rule are Full (annex §D, RND-062).

**4.6.7 Hull options and sibling hulls (v0.7 `opt.naval`, P-05-R2; generalized v0.8, P-05-R4).**

```rust
pub struct HullOption { pub id: HullOptionIdx, pub capacity_mult: f64, pub add_slots: Vec<SlotSpec>,
                        pub mass_mult: f64 /* structure */, pub cost_mult: f64 /* c1 */, pub os_mult: f64, pub grants: Vec<CapFlag> }
// HullClass gains options: Vec<HullOption> and derivable_to: Vec<HullClassIdx> (same domain)
```

A draft lists the options it takes (`Design.options`, sorted, each at most once; a repeat or an option not on the hull is rejected). Options apply in §4.6.3 before feasibility: mass capacity × `capacity_mult`, `add_slots` appended, structure mass × `mass_mult`; then c1 × `cost_mult` (step 5) and O&S × `os_mult` (§4.7.4); `grants` add flags. Core content [D]:

| Option | Core hulls | Effect [D] | Analogue |
|---|---|---|---|
| `opt.naval` | `hull.air.{fighter, strike, aewc}` (grants `carrier_capable`); `hull.rotary.{utility, attack}` (grants `ship_capable`) | capacity × 1; structure mass × 1.12; c1 × 1.08; O&S × 1.05 | Navalized variants are heavier [R]; carrier operations drive most of the F-35C's differences, e.g. larger wing and tail [V: FAS] |
| `opt.stretch` | every Core air, rotary, surface, subsurface, ground and launch-vehicle hull (18) | capacity × 1.10; +1 slot of a kind the hull lists (content names it); structure mass × 1.06; c1 × 1.08 | Burke Flight IIA lengthened 505 → 509.5 ft, 90 → 96 VLS cells [V: Navy fact file]; launch-vehicle stretches [R] |
| `opt.bay` | `hull.surface.{frigate, destroyer}` (hangar), `hull.air.{fighter, strike}` (conformal or internal bay), `hull.ground.{mbt, ifv}` (turret ring) | +1 slot of a kind the hull lists; structure mass × 1.04; c1 × 1.05 | Burke Flight IIA hangars [V: SURFPAC]; F-15E conformal tanks [R] |

`opt.naval` closed a v0.7 content gap: no Core hull or component granted `carrier_capable` before. VTOL is not an option: `no_runway` stays a lift-component flag; a requirement asks for the flag, and `Rule::RequireLine` forces a technology. Because each option applies once, a family can only grow so far: once its options are used and its margin is thin (§4.5.3), the next requirement needs a new hull, the Burke Flight III lesson [V: SPY-6 is its core; R: margin limits]. RND-124, RND-131.

**Sibling hulls (v0.8).** A revision may change `hull` to a class in the base hull's `derivable_to`. Every slot fill that fits the sibling's slot list carries over; the rest must be refilled; options not on the sibling drop. χ counts the structure cost. Target class, sensitivity tier and required stats follow the new hull. Core pairs [D], all among the §6.3 Core hulls (OQ-R13): `hull.air.fighter` ↔ `hull.air.strike` (F-15 → F-15E, a contractor-initiated derivative that won the 1981 Enhanced Tactical Fighter program [V, secondary]); `hull.surface.frigate` → `hull.surface.destroyer`; `hull.sub.ssn` → `hull.sub.ssbn`; `hull.rotary.utility` ↔ `hull.rotary.attack`; `hull.ground.ifv` → `hull.ground.spa`; `hull.sc.isr` ↔ `hull.sc.early_warning`. Production and refit rules for both: §4.7.3. RND-132.

**4.6.8 Real-world replicability (v0.8, Sean 2026-12-07, POAM #338).** A player who bases a design on a real system SHALL be able to fit components in the same roles and land near its published figures. This is not exact reproduction. The aim is that building a frigate teaches what a frigate needs: separate search and fire-control sensors, a main gun and missile cells, a helicopter deck, a choice of power plant, and the mass and cost each brings.
- **Reference set.** Each Core hull class (§6.3) has ≥ 2 reference systems of its class, from different eras or design schools where the Core tranche allows, e.g. frigate: OHP (FFG-7) and Knox; destroyer: Spruance and Burke Flight I; strike: F-111 and F-15E; fighter: F-4 and F-15C; MBT: M1 and T-72; SSN: Los Angeles; ICBM: Minuteman III; launch vehicle: Atlas and Delta. Each reference lists its mission subsystems by role (e.g. air-search radar, fire-control radar, hull sonar, main gun, missile launcher, aviation facility, propulsion type and power, armor) and its published stats with [V] sources. References are test fixtures (`prototypes/rnd/hull_fidelity/references.csv`, mirrored to `crates/sim-core/tests/fixtures/`), never setting content, so no real system name enters a playable world (ADR-0003).
- **Fixture drafts.** For each reference, one draft on the class's hull at the reference's era, filled from Core components at the generation `Proven` in that era (truth at nominal perf and κ = 1), with options (§4.6.7) where the reference used them.
- **Mission coverage (RND-137).** Each reference subsystem maps to its own slot holding a Core component of that role. Two subsystems of one role (e.g. search and fire-control radar) need two slots and must each move a stat; a subsystem whose component moves no stat is a coverage gap ("decorative fill").
- **Stat fidelity (RND-138).** `design_stats` of each fixture draft vs. the reference, bands [D]: full-load or gross mass ±15%; maximum speed ±10%; range or combat radius ±25%; payload or `payload_leo` ±25%; crew ±25%; staying power and firepower in the reference's rank order within its class; c1 ratios between the class's references within a factor 1.5 of the published unit-cost ratio (same-year currency).
- **Gaps.** A miss is fixed in content (#35, #202) where a component or hull value is off, or raised as a P-05 row (new slot kind, stat or law) where the model can't represent it. A gap may be waived only with a written reason in `prototypes/rnd/RESULTS.md`, at most one stat per reference.

### 4.7 Production and defense industry

**4.7.1 Learning curve** (Wright cumulative average [V: DoD standard, m1-findings §3.3] with flattening):

```
A(N) = c1 · N^b · ((1 + N/N_f)/(1 + 1/N_f))^(−b),    b = log2(slope)
T(N) = N · A(N);   lot cost for q units after N = [T(N + q) − T(N)] · (r/r_ref)^(b_r) · producibility
```

The local slope b/(1 + N/N_f) diminishes with N, so A flattens to a plateau ≈ c1·(N_f + 1)^b instead of falling forever [D form; motivation in annex §M]. Marginal cost A·(1 + b/(1 + N/N_f)) > 0 for every slope > 50%, so T is increasing [V: computed for slopes 0.75–0.95, N_f 10–1,000, N ≤ 2×10⁵]. Fixture: c1 = 100, slope 0.8, N_f = 500: units 11–20 cost 292.36; A(500) = 16.895 [V: computed].

| Domain | Slope [R] | N_f [D] | Rate slope b_r [R/D] | Lead time to first delivery [D] |
|---|---|---|---|---|
| Air | 0.80–0.85 (m1-findings) | 500 | log2(0.95) | 24 months |
| Surface, subsurface | 0.88 | 20 | log2(0.95) | 36 + 0.004·tonnes months |
| Ground vehicles | 0.88 | 2,000 | log2(0.95) | 12 |
| Munitions | 0.85 | 5,000 | log2(0.93) | 12 |
| Launch vehicles, spacecraft | 0.92 | 50 | log2(0.97) | 18 / 24 |

**4.7.2 Rate, capacity and setup.** `Procure` sets a rate r (units/month); r_ref = the design's content reference rate. Tooling cost at setup = 6 · c1 · r [D], spread over the lead time. Monthly lot value is WS-03 sector demand; WS-03 returns a fill rate φ ≤ 1 (ECO-015), and next month's deliveries are r·φ (fractional units accumulate; whole units are delivered). Producibility ~ LogNormal(1.10, CV 0.20 + 0.20u_design) [D], drawn at line start and revealed at the first lot.

**4.7.3 Revisions.** A production line switched to a revised design keeps N_eff = N·(1 − 0.5χ) [D] (χ = changed cost share) and uses slope b·1.2 for its next 0.2·N_f units, the steeper post-change learning AFIT found [V: AFIT AD1016823, qualitative]. **Refit lots (P-05e):** a line with `refit_of: Some(base)` and `destination: Unit(u)` delivers conversion lots for units already holding the base design; each lot costs χ × the lot cost of the revised design at the line's N [D], and WS-11 applies the result (§4.4.2 there). **v0.8 (P-05-R4):** a sibling-hull or option revision may take over its base's line, with N_eff by the rule above at its larger χ. Refit lots stay limited to revisions with the base's hull class and options: conversions across hulls were rare and costly [R], so Core rejects such a line with `RefitHullChanged`. Block upgrades of fielded units (Burke Flight I/II modernization with ESSM [V, secondary]) are ordinary refit lots.

**Production site (P-05d).** `ProductionLine.site` is the WS-11 base where a line builds; surface and subsurface lines need a `Shipyard` base and deliver there. The shipyard tonnage limit is Full (annex §I, RND-072); Core has no yard limit.

**4.7.4 O&S.** Non-personnel O&S per unit-year = f_os · A(N_ref) · (1.02)^age · maintainability^(−0.5) (v0.7; maintainability 1 leaves it unchanged), f_os = 0.04 [D], age in years. Over 30 years this totals 0.04 · 40.6 ≈ 1.6× acquisition, so O&S is ≈ 62% of lifecycle cost before personnel [D: arithmetic; the commonly cited ≈ 70% share including personnel is [R]]. Foreign-sourced designs pay 50% of O&S to the supplier in FX [D].

**4.7.5 Program unit cost (v0.7, P-05-R2).** APUC(N, r) = (T(N) + tooling(r)) / N, from §4.7.1 and §4.7.2 at the draft's believed c1, with P50 and P80 from the cost belief as in `estimate` (§4.5.7). PAUC(N, r) = (development EAC + T(N) + tooling) / N. A requirement states its cost cap as APUC at its planned quantity, and bids, the project card and the line quote both. A quantity cut raises both through the curve and the fixed costs alone, with no extra term: ATF's goal was $35M flyaway at 750 aircraft, and GAO's F-22 total investment per aircraft rose from $149M at 750 to $342M at 183 [V: GAO-06-991T; Wikipedia, secondary]. Multiyear commitments (discount and termination liability) are Full (annex §Q).

### 4.8 Market and contractors

**4.8.1 Paths.**

| Path | Price (seller currency) | Lead | Dependency score [D] | Other effects |
|---|---|---|---|---|
| In-house | own development + production | full | share of imported components | — |
| Spot buy | listing price, or mc × 1.5 | 1–3 months | 1.0 | quantity ≤ listing or 5% of seller's 12-month output |
| Arms deal | mc × 1.25 per delivery | seller lead + rate share | 0.8 | `ArmsDeal` event (WS-06 relations); the seller's N grows |
| License | fee 0.15 × design dev effort; royalty 5% of buyer lot cost × `licensed_share` (§4.8.2b) | `LicenseSetup` project: effort 0.25 × dev, months 0.5 × original, u = 0.33 | 0.3 (unlicensed sub-components stay imported) | buyer c1 = seller c1 × 1.3 × (wage ratio)^0.5; tech transfer: perf/cost precision 100, m_sci → 1, viability LR 50 |

`mc` = the seller line's marginal unit cost at its current N; × (1 + 0.5·max(0, utilization − 0.8)) [D]. War Footing's ordering holds: deals are cheaper than spot buys, licensing is slow but cheapest per unit at volume [V: m1-findings §3.4]. With `component_rights` (×1.5 fee), licensed components can go into the buyer's own designs with `Licensed` provenance.

**4.8.2 Seller behavior (minimal AI).** A request is accepted iff `export_policy[buyer] ≥ sensitivity(item)`, the buyer isn't embargoed (`a_ij ≥ 0.2`), and, for deals, the seller line has spare rate (otherwise the earliest start month is offered and auto-accepted if within 12 months) [D]. Sensitivity = hull class tier (content; e.g., SSBN and ICBM `Never`, fighters `Sensitive`, trucks `Surplus`) + 1 if any tech in the design was first fielded in the world < 5 years ago. Policy tiers: `None < Surplus < Standard < Sensitive < License`. Player sellers use the same rule with their own policy (OQ-R5), and get a notification per accepted request.

**Offers (seller-initiated).** `OfferAcquisition` sets price = quote × price_factor (0–1.5); 0 is grant aid, paid by the seller from its `defense_procurement` line at its own marginal cost (US Military Assistance Program-style [R]). The offer needs the same capacity check as a request and lapses after 3 months. Accepting creates the same contract a request would. AI buyers answer through WS-06 (P-06a); a player buyer answers with `RespondOffer`.

**4.8.2a Buyer-funded export variants (v0.8, P-05-R5).** A `RequestAcquisition` with `item: Variant { base, draft }` (path `Deal` or `License`) asks the seller to develop a variant of its design `base` for the buyer. The draft must pass feasibility and the §4.6.7 rules. The seller accepts by §4.8.2 on the **variant's** sensitivity, so a downgraded export model (older components, no tech fielded < 5 years ago) can pass where the base would not (F-15S pattern [R]). On acceptance:
1. The seller starts `Revise { base, draft }` (effort and months by §4.6.3 item 5) with `sponsor: Sponsor::Buyer(buyer)`, priced P = the seller's P80 estimate × 1.10, the §4.8.5 fixed-price margin. The executor is the seller's highest-competence contractor in the domain that accepts P by the §4.8.5 fixed-price rule (ties by ID), under `FixedPrice { price: P }`; overruns fall on its capital. If the seller's contractors in the domain are state bureaus, the highest-competence bureau runs it as `Arsenal` and the seller government bears P − actual cost from `defense_rnd` [D; change from the proposal, since bureaus take only `Arsenal` in Core]. If no firm accepts and no bureau exists, the request is refused (`NoContractor`).
2. The buyer pays P in FX as milestone payments by progress (§3.4 FX rows; no WS-03 change). The project holds no seller slot (§4.5.1) and uses no seller budget line (except the bureau overrun above).
3. At acceptance the design belongs to the seller (`origin` seller, `InHouse`, `sponsored_by: Some(buyer)`). Deliveries then run on the chosen path: a deal from the seller's line, or license setup (§4.8.1).
4. **Adoption.** The seller may `Procure` the variant for itself at once, on the same line, with no development cost of its own (F-15SA → QA → EX on the active export line [V, secondary: AIN 2021]). The buyer can't prevent it in Core (OQ-R14); buyer exclusivity (`exclusivity_months`) is Full (annex §Q).
5. Events `ArmsDeal` or `LicenseGranted` as today, with `variant: true`.

A `Variant` carries no requirement in Core; a buyer-attached requirement is Full (annex §Q). AI sellers accept by the §4.8.2 rule; AI buyers in Core don't originate `Variant` requests, and `OfferAcquisition` doesn't take `Variant`, so WS-06's AI rules are unchanged. RND-133.

**4.8.2b Licensee revisions and re-export (v0.8, P-05-R6).** A licensee may `ReviseDesign` a design it holds under license; §4.6.3 item 5 prices it. Unchanged slots keep `Licensed { licensor }` provenance; changed slots get the licensee's. `licensed_share` = 1 for the licensed design and × (1 − χ) at each licensee revision, so χ_cum = 1 − Π(1 − χ_k) against the original [D; one revision gives exactly 1 − χ]; the royalty is 5% × lot cost × `licensed_share` (F-15J license production and later local upgrades [R]). **Re-export:** a request or offer to a third polity for any design with `Licensed` slots also needs the licensor's `export_policy[third] ≥ sensitivity`, a third-party transfer consent [R: US third-party transfer rules]; a refusal names the licensor (`LicensorRefused`). RND-134.

**4.8.3 Provenance and embargo.** Every slot fill carries `Provenance`. If WS-06 access from the buyer to an origin polity drops below 0.2: production lines of designs with imported components from it halt (`DeliveryHalted`) until a `ReviseDesign` swaps the component (a spec change with its rework); open deals with it stop delivering; and foreign O&S shares are unfunded (§3.6). `arms_dependency` is reported to WS-04 (§3.8).

**4.8.4 Second-hand (Full, RND-096; P-05c).** Moved to the annex (§E). Core rejects `SellUnit` listings.

**4.8.5 Contractors and contract types.** Each high-fidelity polity has contractors (setting content `contractors.ron`, optional; else two per domain cluster are generated with placeholder names from the polity name) with competence c_d ∈ [0.5, 1.5] per domain (v0.7: drawn, see below). Where WS-03 defense-sector `state_ownership` > 0.5, contractors are state design bureaus (`state_owned`). A project's contractor scales G (§4.5.3). Competence evolution is Full (annex §F, RND-086); in Core it stays at its start value. A contractor's export catalog is the home polity's designs in its domains that the home policy permits (plus its own ventures, Full).

**Contractor draws (v0.7, P-05-R2; [D], tuned in B10).** Drawn once at creation in `rnd::init` from `WorldgenRng::stream("rnd")` keyed `contractor:<polity>:<idx>`; `contractors.ron` rows override any of them; all are constant in Core (evolution is Full, annex §F). IB = clamp((defense + space sector capacity / GDP)/0.03, 0, 2), from the start state at worldgen (OQ-R7; the same index as annex §G).

| Attribute | Draw | Effect |
|---|---|---|
| Competence c_d | z_d ~ N(0.15·(IB − 1), 0.15); c_d = clamp(e^{z_d}, 0.5, 1.5) | Scales G (§4.5.3); a strong base has more competent firms on average |
| Capital | `capital_0` = 2·B_slot × LogNormal(0, 0.3) × IB^0.5 | Fixed-price acceptance (below); rich firms take fixed price and stretch bids |
| Specialty | 2 lines drawn uniformly from the Core lines of its domains; know-how h ~ U[0.3, 1.0] each | TRL_eff = min(6, TRL + 1.5h) in u (§4.5.3): ahead of its nation in cost and schedule risk, not in what the nation knows (P-1) |
| Philosophy | ω_s ~ LogNormal(0, 0.25) per stat of its domains | Multiplies requirement weights in its own bid search (§4.13.3), so bids on one requirement differ in emphasis |

Contractors share their polity's beliefs [D]: firms differ in execution and emphasis, not knowledge (per-firm beliefs would break the §4.12 memory budget).

The sponsoring government picks a contract type per project (default `CostPlus`; `Arsenal` for state bureaus):

| Type | Government pays | Overrun borne by | Execution effect [D] | Eligibility and other effects | Anchor |
|---|---|---|---|---|---|
| `Arsenal` | actual cost | government | competence of the state organization (start 0.9) | No fee; IP state-owned; the only Core type for state bureaus | U.S. arsenal system, Soviet design bureaus [R] |
| `CostPlus` | actual cost + 8% fee | government | none | Default | DoD non-fixed-price margins are typically 5–12% [V] |
| `FixedPrice` | price P = P80 estimate × 1.10, on milestones | contractor, from capital | (m_G − 1) × 0.85: an incentive to control cost | The contractor accepts iff its expected loss E[max(0, cost − P)] ≤ 0.2 × capital, judged on the same belief and growth distribution as `estimate()`, so firms refuse fixed price on immature technology unless they are rich | KC-46: a $4.9B fixed-price development ceiling; Boeing has paid > $7B of overruns itself [V] |

`SpecialAccess` and `CommercialMilestone` (U-2 and COTS anchors) are Full: annex §F, RND-042, RND-043.

**Capital (Core).** Each contractor starts with `capital_0` = 2 · B_slot × its v0.7 draw (above; exactly 2 · B_slot at IB 1 and a unit draw) [D] (setting `contractors.ron` may override). In Core it changes only by cost-plus fees and fixed-price outcomes (P − actual cost, which can be negative), so the fixed-price acceptance rule and RND-041 have a real balance to judge. The full memo account (export and commercial margins, venture and co-investment spending, dividends, state initiative funds), `ContractorDistress`, `BailoutContractor` and restructuring are Full (annex §F, RND-046). P-03d (applied in WS-03 v0.5) counts these flows as defense/space-sector profit, not new money.

**4.8.6 Private ventures (Full, RND-044).** Moved to the annex (§G). Core starts no ventures and rejects `AdoptVenture`.

**4.8.7 Reverse engineering (Full, RND-087).** Moved to the annex (§H). Core rejects `ReverseEngineer`.

**4.8.8 Macro buyers.** Macro polities field mostly foreign-bought or licensed kit (OQ-R2). Per domain, their procurement splits into domestic design φ_dom = clamp((L_d − L_front,d + 1.5)/1.5, 0, 1)², licensed production φ_lic = 0.7·(1 − φ_dom)·clamp(L_d/L_front,d, 0, 1), and imports φ_imp = 1 − φ_dom − φ_lic [D]. Licensed production pays the §4.8.1 fee once per design and royalties per unit, and adds nothing to the seller's N. Imports are allocated to sellers ∝ policy-allowed × alignment weight (WS-06) × quality^η (η = 2) of the seller's newest exportable design in the domain; units = spend / price. Sellers book receipts and add the units to their line's N. This gives the market about 40 buyers without macro AI.

### 4.9 Civil technology effects (WS-03)

After `Proven`, adoption follows a logistic a(τ) = 1/(1 + exp(−(τ − 8)/2)) in years since proof [D], or imitation of a tech proven elsewhere at half the rate, scaled by WS-03 access-weighted openness. Each tech's `econ_effects` list maps to sectors and indices with effect e × perf_true. Repeatable econ effects (§4.1.4) enter with a = 1 from proof.

```
x_s,p   = Σ_t e_ts · (a_tp − ā_t),     ā_t = mean of a_t over high-fidelity polities, 12 months old
ln M_s,p = L_max · tanh(x_s,p / L_max),   L_max = 0.15 [D]
```

World-level growth stays on WS-03's calibrated `g_front`; WS-05 supplies only relative advantage (OQ-R1). Macro polities get no `M_s` (WS-03 §3.13 has its own catch-up). Why this can't spiral:
1. ā is a mean of **adoption shares**, not of M. Adoption ∈ [0, 1] depends on proof dates and imitation, not on M, so there is no M → ā → M loop. Including every high-fidelity polity in the mean makes Σ_p x_s,p = 0 exactly: the effect is zero-sum among them.
2. The economic loop (M → GDP → R&D budget → earlier proof → higher a) is capped by |ln M| ≤ L_max (≈ ±16% in level) and dies out as laggards imitate (a → 1 everywhere ⇒ x → 0).
3. The 12-month lag puts no same-tick feedback into the stage order.

If M2(b) B5 shows unwanted divergence anyway, the fallback is e_ts = 0 for civil techs (M_s ≡ 1), leaving tech-driven growth to WS-03 alone. Health, contraception and skill-bias indices use the same bounded form.

### 4.10 Macro tier (P-7, SYS-006)

Macro polities carry `MacroRnd { level: [f64; 12] }` (one per domain, in generation-equivalents) and hold **no tech belief subjects** (P-02a):

```
L_d' = min(L_front,d + 0.5,  L_d + (κ_m · √(rnd_share_of_GDP) + θ_m · max(0, L_front,d − L_d)) / 12)     κ_m = 4, θ_m = 0.08/yr [D]
L_front,d = max over high-fidelity polities of their level in d (12-month lag)
level of a high-fidelity polity in d = Σ_{t ∈ d} prog_t / n_lines,d,   prog_t = clamp((TRL_t − 1)/5, 0, 1)
```

Macro polities don't design (OQ-R2); their kit comes from §4.8.8, and `MacroRnd.level` feeds WS-11's macro equipment quality (`step_d^L`) for domestically made items. Demotion sets L_d to the formula above. Promotion walks each domain's working techs in D order, setting them `Proven`, until the sum reaches L_d·n_lines,d, gives the last one a fractional TRL through m_sci (or a development project at progress p), and seeds beliefs with the band's observations; L_d is conserved within 1e-6 (ARC-081 pattern).

### 4.11 RNG and explainability

| Draw | Stream |
|---|---|
| Truth | `WorldgenRng::stream(tag "rnd", line or tech ID or edge pair key, purpose ∈ {VIAB_LINE, VIAB, GATE, PERF, COST, EDGE, LEVEL})` (P-05-A1) |
| Discovery, Boost reveal | `{tag "rnd", entity: polity << 16 | field, purpose: DISCOVER / REVEAL}` per tick |
| Observation noise | `{tag "rnd", entity: polity << 16 | field, purpose: OBS}` per tick (sorted subject order) |
| Project draws (E, G phases, S, tests) | `{tag "rnd", entity: polity << 32 | project seq, purpose: START}` once, at start |
| Producibility | `{tag "rnd", entity: polity << 32 | line seq, purpose: PROD}` once |
| Gate and hint reveal | `{tag "rnd", entity: polity << 16 | field, purpose: GATE}` per tick |
| Private-venture start | `{tag "rnd", entity: contractor ID, purpose: VENTURE}` each January |
| Estimate Monte Carlo | `{tag "rnd.est", entity: polity << 32 | draft hash, purpose: 0}` (pure functions use a local factory; not world state) |

Breakdowns: EAC (§4.5.4), unit cost (learning × rate × producibility × factors via `Breakdown::product`), `M_s` (one term per tech), slots (budget terms), field effort (line terms), design stats (§4.6.3), dependency (per supplier).

### 4.12 Performance and memory (SYS-008, ARC-091)

Budget: R3 WS-05 ≤ 15 ms (WS-02 §5). Estimate [D]: per high-fidelity polity ~340 techs × a few flops, ≤ 20 projects, ≤ 40 lines, ~20 RNG streams per tick (≈ 6 µs); macro polities 12 updates each; own and published observations total ≈ 4,500 per month after field staggering (≈ 0.5 ms in I1). Expected ≤ 3 ms; content up to ≈ 600 nodes keeps this under 6 ms because every term is linear in node count. Memory: tech beliefs at most 6 high-fidelity polities × ≈ 1,020 subjects (339 techs × 3 + bases) × ~80 B ≈ 0.49 MB (P-02c), plus the repeatable range (P-02b, ≈ 6 KB) (versus ≈ 4.5 MB if all 55 polities held them). Core runs the player and 3 AI high-fidelity polities (D-17) on the Core tranche (≈ 370 subjects each): ≈ 0.12 MB; `RndBlock`s ≤ 0.25 MB per high-fidelity polity; total ≤ 2 MB.

### 4.13 Capability requirements, competition and verification (v0.7, P-05-R2)

Requirements are the default design path (owner decision, 2026-12-04). A requirement states what a craft must do; contractors choose how. Rationale, lesson table and program anchors: `docs/design/P-05-R2-capability-requirements.md` and annex §N. All parameters here are [D] unless tagged, and B10 tunes them (POAM #332).

**4.13.1 The requirement.** A hull class (with options), ≤ 8 parameters [D], prescriptive rules, a planned quantity and rate, and a need date. Each parameter names a stat (a `DesignStats` field, a §4.6.3 requirement-only value, or a capability flag), a direction, a **threshold** T (minimum acceptable), an **objective** O (more is worth nothing), a weight, and whether it is a **KPP** (key: must be met) or a **KSA**. This follows DoD usage: the threshold is the minimum acceptable, the objective is the level beyond which more doesn't justify the cost, and the gap between them is the trade space [V: AcqNotes KPP, KSA]. **Mandatory parameters** (RND-111): APUC at the planned quantity ≤ cap (KPP); availability ≥ (KPP, manned and space hulls); reliability ≥ (KSA); O&S per unit-year ≤ (KSA). This mirrors the mandatory sustainment KPP with its reliability and ownership-cost KSAs [V: AcqNotes Sustainment KPP]. Optional common parameters: need date (months to first delivery, P80), crew, exportable (sensitivity ≤ tier), domestic share. Per-hull parameters and staff default KPPs are content (`requirements.ron`, 26 rows; the table in the design doc §5.3 is the authoring guide). Core has no component-level requirements; `Rule::Require` and `Rule::Exclude` mandate or forbid a component, and bids show what that costs.

**4.13.2 Staff drafts.** `staff_requirement(view, hull)` builds the draft the player edits:
- **Parameters:** the hull's template plus the mandatory set.
- **Thresholds:** threat-based. T = the best believed value (`believed_stats`) among rival designs fielded in the hull class. Rivals are polities with aff < 0, or every foreign polity if none (OQ-R10). With no rival design, T = own best fielded × 1.05. O = T × 1.15 for `AtLeast`, T / 1.15 for `AtMost`. Thresholds are not capped by what the polity can build: the bids show that.
- **Cost cap:** own current design's APUC at the new quantity × 1.3, else `staff_preview` P50 × 1.2.
- **Quantity and rate:** WS-11's 10-year role need (P-11-R2 `role_demand`); rate = quantity/60 months.
- **Need date:** now + the domain's development months (content) + lead time.

**Triggers** (one open draft per hull class; `rnd.requirement_drafted`):
- WS-11 demand for the role and no own design meets the current staff thresholds;
- a rival `DesignFielded` in the hull class beats the own best on a staff KPP by > 10%;
- the v0.6 trigger (fielded components a generation behind the best `Proven`);
- or the player asks.

**4.13.3 Solicitation and bids.** `IssueRequirement` opens it for 3 months. At close (R3), each eligible contractor bids:
- Eligible means the domain is in its domains, at home. Take the highest competence first, ≤ 3 [D] (OQ-R11).
- State bureaus bid like firms and then work under `Arsenal`. The Soviet air force issued requirements to competing design bureaus [R].

Bid generation is deterministic, with ties by component ID (RND-116):
1. **Seed:** `auto_design` with the requirement weights × the contractor's philosophy ω, and the rules applied (mandated components pre-placed, excluded ones removed).
2. **Repair:** while a KPP has P(meet) < 0.5, take the most-violated KPP. Swap in the placeable component with the largest gain on its stat per unit of u-adjusted cost (cost × expected G at the contractor's u, so specialty lines look cheaper to that firm), keeping feasibility. Stop when all KPPs are met or no swap helps; at most slots × candidates iterations.
3. **Polish:** spend the remaining mass and power on KSAs and above-threshold value, by philosophy-weighted value per cost, keeping every KPP's P(meet) ≥ 0.5.
4. **Price:** `estimate` at the contractor's competence and u (including margin and know-how, §4.5.3); APUC and PAUC at the planned quantity (§4.7.5); O&S; fixed-price acceptance by the §4.8.5 expected-loss rule.
5. **No-bid** if a KPP is still unmet. It names the binding parameter, the gap, and `needs`: the lowest generation on the relevant line whose prior perf mean closes the gap, or `None` (`rnd.no_bid`).

Cost: ≤ 3 × ~12 slots × ≤ 45 components × a few `design_stats` calls per requirement close. This is negligible against §4.12.

`rnd.proposals_received` follows. `staff_preview` runs the same steps with no contractor (ω = 1, h = 0, competence 1) for the editor.

**4.13.4 P(meet), trades and value.**
- **P(meet)** (`p_meet`, RND-113): the stat is evaluated with every uncertain tech at a common quantile q of the viewer's perf belief, the comonotone rule of `believed_stats_band` [D].
  - If the stat is monotone in q, bisection (≤ 12 `design_stats` calls) finds the crossing q*: P = 1 − q* for `AtLeast`, q* for `AtMost`.
  - Otherwise (flags, mixed signs), P is the share of a 33-point quantile grid that meets the threshold.
  - Cost parameters use the κ belief the same way.
  - Comonotone evaluation errs wide, so P(meet) leans cautious.
- **Trades** (RND-118): for each KPP, steps 2–4 are re-run with its threshold relaxed to the value the draft had before the repair's last swap for that KPP. The bid reports Δdev, ΔAPUC and Δmonths, at the P80 basis under fixed price. A parameter that didn't bind lists no trade.
- **Value** (RND-119):
  - v_k = clamp((x̄ − T)/(O − T), 0, 1) on the believed mean, mirrored for `AtMost`.
  - V = Σ_k w_k·P(meet_k)·(0.5 + 0.5·v_k) / Σ_k w_k ∈ [0, 1]: half the credit for the threshold, half for reaching the objective, none beyond it (no gold plating).
  - A bid is eligible iff every KPP has P(meet) ≥ 0.5.
  - The AI awards the eligible bid with the highest V / (PAUC_P50 / cap), with cap = APUC threshold × quantity. The player sees V, PAUC and per-parameter bars, and may award any bid.

**4.13.5 Execution: at-risk and changes.**
- **At-risk** (RND-120): P(meet) is recomputed whenever one of the project's techs gets an observation.
  - A KPP's first drop below 0.5 raises `rnd.requirement_at_risk` (warning); below 0.2 it is critical. Each crossing raises once.
  - The contractor attaches priced options (`change_quote`): (a) **recover**, the `ChangeSpec`s restoring P(meet) ≥ 0.8 under §4.5.6 rework (k_rw 0.5 before freeze, 1.0 after; 1-month halt; fresh growth on the changed share); (b) **relax** the threshold to the current P50, free; (c) **accept the risk**.
  - AI default: (a) if it costs ≤ 20% of BAC, else (b) (`ai.ron`, P-06-R5).
- **Changes** (`ChangeRequirement` after award, RND-121): the §4.13.3 repair is re-run from the current draft against the new value, and the resulting `ChangeSpec`s apply with existing rework, so the same change costs twice as much after design freeze. `change_quote` shows the price first. Under fixed price:
  - tightening raises the price by the P80 quote × 1.10;
  - relaxing lowers it by half the quoted saving [D].

**4.13.6 Verification and acceptance** (RND-122). At acceptance, each parameter is checked against `achieved` (truth).
- **All KPPs met:** normal completion. KSA shortfalls are recorded on the design.
- **A KPP missed:** `rnd.requirement_missed`. The design is accepted, but `Procure` is rejected (reason "unverified") until one of two things happens:
  - `WaiveRequirement` records the parameter in `waivers` (fielded short);
  - or a `ReviseDesign` against the same requirement passes. Under `FixedPrice` that revision is obligatory for the contractor and runs at price 0: every cost falls on its capital by the §4.8.5 rule (the KC-46 pattern). Under `CostPlus` or `Arsenal` the government pays.

`ReviseDesign` carries and re-verifies its base design's requirement by default (OQ-R9; P-05-R7, v0.8). The order may name another of the polity's requirements, which is then verified instead, or `None`, which skips verification. A licensee revision inherits nothing (the licensor's requirement isn't the licensee's); a `Variant` carries none in Core (§4.8.2a). RND-135. Exceeding the objective earns nothing in Core; award and incentive fees are Full.

**4.13.7 Sole source.** `StartDesign` with a hand draft and named contractor stays valid. It has no requirement, no bids and no verification, and it is the path for player-authored designs. Over-thin margins still add to u (§4.5.3).

**4.13.8 AI and delegation** (WS-06 rule, P-06-R5; values in `ai.ron`):
1. Issue the staff draft unchanged when a §4.13.2 trigger fires in a weighted domain and a slot will be free at close.
2. At close, award the best-value eligible bid. If none is eligible, relax the KPP with the cheapest trade and re-issue once. If still none, start the development most often named in the no-bids' `needs`.
3. Contract type as today.
4. At-risk: the §4.13.5 default. Missed KPP: waive if the last believed P(meet) before acceptance was ≥ 0.5 and the shortfall is < 10% of the threshold, else revise.
5. `Procure` at the requirement's quantity and rate (`Annual`).

Delegated player subsystems use the same function (ConOps P-12).

## 5. Requirements

Tier per `docs/specs/README.md` § Tiering: Core rows SHALL, Full rows SHOULD. Full rows stay here with their wording; their acceptance criteria (annex §P) and behavior text are in the annex. Merged in v0.5: RND-066 into RND-065 (ID retired). Split: RND-046 from RND-041.

| ID | Requirement | Acceptance criterion (testable) | Trace | Tier |
|---|---|---|---|---|
| **Truth and worldgen** |||||
| RND-001 | Tech lines SHALL expand into generation techs with deterministic IDs, dense indices, dates and costs. | Fixture line (gens 4, first 1950, step 10, base_dev 100, step_dev 1.6): IDs `tech.x.g1..g4`, D = 1950/60/70/80, base_dev = 100/160/256/409.6 (exact); shuffling content files gives identical indices (ARC-053). | P-6, R-3 | Core |
| RND-002 | Truth per tech SHALL depend only on (seed, content ID) and be identical for every polity. | Adding an unrelated line leaves all existing `TechTruth` and edges bit-identical; every polity's view of truth is the same object (ARC-011/034). | SYS-005, P-1 | Core |
| RND-003 | Historical techs (D ≤ scenario start) SHALL always work and have nominal-mode performance. | Over 1,000 seeds, every historical tech has works = true and perf within the nominal component's ±4σ. | P-1 | Core |
| RND-004 | Viability, gate and performance truth SHALL follow the content priors. | 10,000 worlds: shares of ungated / soft-gated / hard-dead per class within ±1.5 pp of the §4.1.2 table; Requires vs. Penalty share 0.4 ± 0.015 (Longshot 0.7 within 3 SE); one vs. two enablers 0.7 ± 0.015 (Longshot two vs. three 0.5 within 3 SE: 10,000 worlds give only ≈ 1,200 gated Longshots, SE ≈ 0.014); perf mode frequencies within ±1.5 pp of (0.15, 0.75, 0.10); ln κ mean within ±0.01 and sd within ±0.01 of (0, σ_κ); Longshot shares within ±1.5 pp of (0.007, 0.060, 0.933); lines with a `gating` schedule are checked per generation against their s_k, and basis members' own outcomes against their class. | SYS-005 | Core |
| RND-005 | Boost edges SHALL follow §4.1.2. | 1,000 worlds with default content: mean edge count within 3 SE of Σ p·P(valid) over different-field pairs, computed from content; every edge runs from an earlier to a later D; adding a line changes no edge between other lines. | P-1 | Core |
| RND-006 | Dead-end frequency SHALL match the content class mix, with soft outnumbering hard. | 10,000 worlds: mean hard dead ends per world within 3 SE of the class-mix expectation (≈ 10.8 with the Core tranche, ≈ 31 with tranche 1) and soft-gated within 3 SE of theirs (≈ 22.1; ≈ 65); the ratio soft/hard within [2, 3] in the mean; M2(b) B1 reports p5–p95 of both. | §0 | Core |
| RND-007 | Soft gates SHALL be drawn per §4.1.3 from authored candidates only and SHALL NOT form cycles. | Unit: every sampled enabler belongs to a line in the tech's `gate_candidates`; adding a line that no candidate list names leaves every gate bit-identical (ARC-034); content validation rejects a fixture whose prerequisites ∪ `gate_candidates` line graph has a cycle. | P-1, P-6 | Core |
| RND-008 | Repeatable lines SHALL follow §4.1.4. | Unit: all levels are sampled at worldgen and always work, never gated; only level k+1 is known after level k is proven; level effort = base_dev·step_dev^(k−1)·premature (1e-12); Σ gains ≤ 2·g0(1 − d^L)/(1 − d) for every world (10⁵ worlds); the gain multiplies the target stats only in designs finalized after proof. | P-1, R-3 | Core |
| RND-009 | Physics bases and gating schedules SHALL follow §4.1.3 and §4.1.5. | 10,000 worlds: each basis true within ±1.5 pp of p_b; every working member has a true basis; with a false basis every member is hard-dead; a line with `gating: [0.85, 0.5, 0.15]` is gated at those rates per generation (±1.5 pp, given works); adding a basis or a member leaves all other truth bit-identical; validation rejects a historical member and a `gating` list of the wrong length. | P-1, ARC-034 | Core |
| **Beliefs** |||||
| RND-010 | Each known tech SHALL have the three §4.2.1 subjects with priors equal to the sampling distributions; unknown techs SHALL be `None`. | Unit: subjects created at discovery equal the content prior component-for-component (1e-12). | P-2, ADR-0008 | Core |
| RND-011 | Binary evidence SHALL reproduce the exact Bernoulli posterior. | For priors {0.1, 0.4, 0.8} × LR {1/20, 1/3, 3, 13.6, 50}: `p_works` after one observation equals p·LR/(p·LR + 1 − p) within 1e-6. | P-2 | Core |
| RND-012 | Beliefs SHALL be calibrated. | Batch (≥ 1,200 polity-runs, D-9: e.g. 200 worlds × 6 high-fidelity polities (Core, D-17a), or 400 worlds × 3 at the test setting `ai_high` = 3; 1955–2060, B2 policy): 80% credible intervals of perf and cost contain truth in 80 ± 3% of (polity, tech, quarter) samples; in `p_works` deciles, the observed not-hard-dead frequency is within ± 5 pp of the decile mean. Basis members are checked separately in bins of p_works ([0, 0.1, 0.3, 0.5, 0.7, 0.9, 1]) with SE clustered by world, \|dev\| ≤ max(3 SE, 2 pp), on ≥ 2,000 worlds: members share one premise draw per world, so a fixed tolerance at 200 worlds is mostly noise (M2(b): one bin missed at 200 worlds, all pass at 2,000) [V: computed]. | SYS-005 | Core |
| RND-013 | Beliefs SHALL converge toward truth as research increases. | B2: median perf σ ≤ 0.80 × prior after one full science phase and ≤ 0.45 × prior after development completes; median \|ln(mean/truth)\| decreases monotonically in cumulative effort deciles; [D] design intent: a dead Established tech is meant to be hard to recognize (the sunk-cost lesson), so hard-dead techs reach p_works < 0.10 in ≥ 80% of cases after 4 failed tests at u = 2/3 (M2(b): 89%) and, for Fringe lines, in ≥ 70% after 2 (M2(b): 80–83%). | SYS-005 | Core |
| RND-014 | Observations SHALL be pooled: at most one per subject per quarter (plus one per test), with precision equal to the accrued sum. | Unit: 3 months of accrual Δτ = 5, 7, 11 yields one observation with noise 1/√23 (1e-12); no subject emits twice in a tick (ARC-033 holds). | P-2, SYS-008 | Core |
| RND-015 | Fielding SHALL be public. | A stub design's first delivery makes every other high-fidelity polity know its techs and gives each viability LR 50 and one perf observation with σ = 0.25/(1 + intel_q). | P-2 | Core |
| RND-016 | Cross-generation inference SHALL follow §4.2.5. | Fixture line (Promising, α 23, β 2): with g1 proven and g2 counted dead, g3's prior p̄ = 24/27 (1e-12); if instead g3 becomes known with only g2 counted (p̄ = 23/26) and g1 is proven afterwards, g3 receives LR = odds(24/27)/odds(23/26) = 24/23 (1e-12); a generation re-crossing 0.02 upward is not un-counted; nothing else changes g3's viability. | P-2 | Core |
| RND-017 | Espionage SHALL never make the thief more certain than the target. | Repeated `Field` thefts (×10) against a fixed target leave the thief's τ on every subject ≤ τ_target/k_spy² + own τ (1e-9); `stolen` records the copied amount. | P-2, WS-06 | Core |
| RND-018 | Science from unclassified civil lines SHALL be published with σ×√2; defense and classified science SHALL NOT be. | Two-polity fixture: B receives exactly A's civil-field emissions with σ ×√2 and none of A's defense-line or classified emissions. | P-2 | Core |
| RND-019 | Decide-stage code SHALL NOT be able to read truth or hidden project draws. | `compile_fail` doc tests: no `PolityView` accessor returns `TechTruth`, `EdgeTruth` or `ProjectDraws`. | ARC-012, P-1 | Core |
| RND-028 | Basis updates SHALL be exact (§4.2.8). | Fixture: p_b 0.2, own priors (0.8, 0.6); member 1 passes, fails and passes a test at P(pass \| works) 0.9, LR 13.6 → p_works (0.7905, 0.4803) within 1e-4, equal to exact enumeration; from that state, member 1 `Proven` → basis p > 0.999 (in general the basis gain from a proof depends on the member's own odds: own p 0.05 gives 0.992); RND-012 holds on B2 content with bases. | P-2, ADR-0008 | Core |
| RND-029 | The maturity label SHALL follow §4.2.9. | p_works 0.99, 0.92, 0.80, 0.60, 0.067 → Established, Promising, Speculative, Fringe, Longshot; the label changes only when p_works crosses a threshold; a known gate hint appends its tag. | §4.2.9 | Core |
| **Science and discovery** |||||
| RND-020 | Field effort SHALL be split by priority and convert to maturity and precision per §4.3. | Unit: e_f = 10, priorities (1, 3), equal weights, E_sci = 20 → Δm = (0.125, 0.375); classified → precision × 0.8; rnd_morale 1.1 scales both by 1.1 (1e-12). | §4.3 | Core |
| RND-021 | Premature work SHALL cost exp(Δyears/τ_p). | E_sci for a tech 8 years early = e × base value (1e-12); 0 years early = base. | §4.3 | Core |
| RND-022 | Discovery SHALL follow the hazard in §4.4 and need known prerequisites. | 10⁵ trials at fixed effort: monthly discovery frequency within 3 SE of h_t; zero discoveries when a prerequisite is `Unknown` or year < D_t − 10. | §4.4 | Core |
| RND-023 | `Requires` gates SHALL block at progress 0.7 with field hints, and gate events SHALL prove viability. | Fixture: B gated by A (Requires); B's project stops at 0.7 with `Blocked { [field(A)] }`; B's `p_works` equals exact Bayes with ln LR = ln 10⁴ (1e-9; from the Fringe prior 0.6 that is 0.99993); a Penalty-gated fixture's `FeasibilityFinding` does the same; after A is `Proven`, the project resumes. | §4.4, RND-012 | Core |
| RND-025 | `Penalty` gates SHALL follow §4.4. | Fixture: B gated by A (Penalty 5×, perf 0.6): effort for progress made while A is unproven is × 5; `FeasibilityFinding` at progress 0.4 carries exactly (5, 0.6), and the EAC gains a gate-penalty term; B completes; a design finalized meanwhile has B's component perf × 0.6; after A is `Proven`, remaining effort is unpenalized and a `ReviseDesign` restores full perf. | §0, §4.4 | Core |
| RND-026 | Science SHALL reveal gate hints per §4.4. | 10⁵ trials at fixed effort: monthly hint frequency within 3 SE of 1 − exp(−κ_g·e/E_sci), and factor reveals at half that rate; no hint is ever produced for an ungated tech. A hint proves viability: the tech's `p_works` after the hint equals exact Bayes with ln LR = ln 10⁴ (1e-9), as RND-023 (S-11). | §4.4, S-11 | Core |
| RND-024 | Boost edges SHALL cut effort and be revealed per §4.4. | Fixture: A proven, b = 0.3: B's true effort = 0.7 × unboosted (1e-12); revealed at B's first test; reveal hazard in the passive path within 3 SE over 10⁵ trials. | §4.4 | Core |
| RND-027 | `SciBoost` SHOULD follow annex §C. | Annex §P (behavior: annex §C) | §4.3 | Full |
| **Projects** |||||
| RND-030 | Slots SHALL be clamp(round(√(B/B_slot)), 1, 20); new projects beyond slots SHALL be rejected. | B/B_slot ∈ {0, 1, 4, 25, 1000} → {1, 1, 2, 5, 20}; a 6th project at 5 slots → rejection event; a slot drop cancels nothing. At 5 slots with 5 running projects, pausing one (funding 0) lets a new project start; resuming the paused one is then rejected; a `Blocked` project holds no slot, and when its gate is satisfied with all slots taken it becomes paused, not running (S-13). | §4.5.1, S-13 | Core |
| RND-031 | The funding response SHALL follow §4.5.2. | x = 0.5 → w = 0.375 R*; x = 1 → R*; x = 2 → R*(1 + 0.5 ln 2); x ≤ 0.2 → 0; x = 4 is clamped to 3 (all 1e-12). | §0 | Core |
| RND-032 | Execution growth SHALL use the §4.5.3 distributions, drawn once at start from the project stream. | 10⁵ projects at u ∈ {0, 0.67, 1, 1.67}: mean and CV of G and S within 3 SE of target; corr(ln G, ln S) = 0.6 ± 0.02; draws unchanged when other subsystems draw more (ARC-032). | §4.5.3 | Core |
| RND-033 | Cost growth SHALL be calibrated to the anchors. | B3 (10⁴ design projects, default start mix, funded at the efficient rate x = 1): realized/baseline mean 1.03 ± 0.03 at u = 0 and 1.35 ± 0.05 for u > 0; overall CV 0.80 ± 0.10; overall mean within [1.25, 1.40]; schedule mean within [1.10, 1.30]. | m1 §3.2 | Core |
| RND-034 | EVM quantities and the EAC breakdown SHALL be exact. | Every tick of a fixture project: EV, AC, CPI and EAC follow §4.5.4; EAC breakdown terms sum to EAC within ARC-041 tolerance; at completion EAC = AC. | SYS-004, P-3 | Core |
| RND-035 | Tests SHALL follow §4.5.5; dead-end projects SHALL never complete. | 10⁵ tests: working-tech failure frequency within 3 SE of 0.15 + 0.25u; dead-end pass frequency 0.05 ± 3 SE; zero completions of dead-end projects over 10⁴ attempts. | §4.2.3 | Core |
| RND-036 | Completion SHALL prove the tech and unlock its consequences. | On completion: status `Proven`, components placeable without concurrency, `grants` set, next generation `Known`, one cost observation σ 0.05. | §4.5.5 | Core |
| RND-037 | Spec changes SHALL rework per §4.5.6. | p = 0.3, χ = 0.2 → Δp = 0.03 and 1 month halt; p = 0.6 (post-freeze) → Δp = 0.12; the changed share has a new phase draw. | §0 | Core |
| RND-038 | `estimate()` SHALL be calibrated. | B3: projects budgeted at P80 exceed it in 20 ± 4%; at P50 in 50 ± 5%; `estimate` is identical across repeated calls with the same view and reads its draws from `estimate_points.ron`. | §0 | Core |
| RND-039 | Cancelling a project SHALL refund nothing and keep evidence already gained. | Fixture: cancel at p = 0.5: AC unchanged, beliefs unchanged, slot freed next tick. | §0 | Core |
| RND-040 | The Core contract types (`Arsenal`, `CostPlus`, `FixedPrice`) SHALL apply the §4.8.5 payments, fees and execution modifiers. | For each Core type, a fixture project with fixed draws: government outlay, contractor margin and G/S modifiers match the §4.8.5 table (1e-12); in Core, orders naming `SpecialAccess` or `CommercialMilestone` are rejected. | §0, §4.8.5 | Core |
| RND-041 | Fixed-price risk SHALL fall on the contractor, and acceptance SHALL follow the expected-loss rule. | Fixture: overrun of 30% → government pays exactly P; contractor capital falls by cost − P; a contractor with capital below 5 × expected loss refuses; a contractor starts at its `capital_0` (2·B_slot × the §4.8.5 draw; a `contractors.ron` override fixes it) and its capital changes only by cost-plus fees and fixed-price outcomes (1e-12). | §0, §4.8.5 | Core |
| RND-042 | Special-access eligibility and effects SHOULD follow annex §F. | Annex §P (behavior: annex §F) | §4.8.5 | Full |
| RND-043 | Commercial-milestone projects SHOULD keep IP with the contractor and can stall (annex §F). | Annex §P (behavior: annex §F) | §4.8.5 | Full |
| RND-044 | Private ventures SHOULD start and run per annex §G. | Annex §P (behavior: annex §G) | §0, §4.8.6 | Full |
| RND-045 | `auto_design` SHALL return a deterministic feasible draft. | 1,000 random fixture inventories: output is always feasible or `None`; identical across calls; with two engines differing only in value per cost, the better one is chosen. | §3.10 | Core |
| RND-046 | Contractor distress, bailout, restructuring and the full capital memo account SHOULD follow annex §F. | Annex §P (behavior: annex §F) | §0, annex §F | Full |
| **Design** |||||
| RND-050 | Designs SHALL be built from hull classes in 8 domains with typed slots (26 hulls in the Core tranche, 57 in tranche 1). | Content validation: every hull class has a domain, target class, ≥ 1 slot and a sensitivity tier; every component's slot kind exists. | §4.6.1 | Core |
| RND-051 | Feasibility SHALL reject drafts that break slot, mass or power limits and name the binding constraint. | Three fixture drafts (wrong slot kind, 1% over mass, 1 kW short) are rejected with those reasons; a feasible draft passes. | §4.6.3 | Core |
| RND-052 | Derived stats SHALL follow §4.6.3 ops and laws with exact breakdowns. | Fixtures reproduce `StagedPayload` 1.460 t and 7.328 t, `LogMassRatio` 2.841 km/s (1e-3 rel); `sum`, `max`, `min`, `product` unit tests; every stat breakdown sums exactly (ARC-041); a surface hull fixture with no add-ons has staying power 0.1·m^(1/3) (9,000 t → 2.08 ± 0.01; P-05e). | P-3, P-10 | Core |
| RND-053 | Component stats SHALL scale with the true performance and cost of their tech. | Doubling a tech's truth perf in a fixture doubles every perf-scaled stat of its components; κ scales unit cost (1e-12). | P-1 | Core |
| RND-054 | Specified stats SHALL use the owner's beliefs; achieved stats SHALL use truth and be revealed at acceptance. | Fixture with perf truth 0.8 and belief mean 1.0: `specified` speed uses 1.0, `achieved` (after acceptance) uses 0.8; WS-11 reads `achieved`. | P-1, P-2 | Core |
| RND-055 | `believed_stats` for another polity's design SHALL use only the viewer's beliefs. | Two viewers with different beliefs compute different stats for the same design; neither changes when the design's truth changes but beliefs don't. `believed_stats_band` (P-05-U1): low ≤ high in every field; both equal `believed_stats` (1e-12) when every tech the design uses is `Proven` with perf σ → 0; two calls return identical values; truth changes don't move it. | P-2, WS-07, WS-09 P-05-U1 | Core |
| RND-056 | Stored design stats SHALL equal a fresh recomputation, and placement SHALL never affect them. | For every design after a 120-tick run, `design_stats()` equals the stored values bit-for-bit; permuting `placement` changes no stat and no `DesignStats` hash (OQ-3). | SYS-004, OQ-3 | Core |
| RND-057 | `DesignStats` SHALL fill every field WS-11 needs for the salvo and Lanchester inputs. | For one fixture design per domain, every §3.6 field required for its domain is present (per-domain required-field table in content), with no NaN; `crew` = Σ `crew_by_class`; a ground design's `firepower` has one entry per WS-07 ground weapon class and no `protection` field exists (P-05f); a design whose hull or a component grants `aew` carries the flag (P-05g). | SYS-009, WS-07 | Core |
| RND-058 | Munition deliveries SHALL carry the delivering design's stats as a lot. | Two munition designs of one class deliver two lots with their own stats; a later third design doesn't change existing lots. | salvo §7.4 | Core |
| RND-059 | Launch vehicles and spacecraft SHALL publish the WS-08b fields; capability flags and v_e SHALL follow §3.7. | Fixture: proving a tech with `grants: [cap.lander]` sets the flag; on Core content, proving `civ.offshore.g1`, `civ.offshore.g2`, `sen.eoir.g1`, `sen.eoir.g2`, `spc.reentry.g2` and `spc.isru` sets `cap.offshore`, `cap.arctic`, `cap.observatory.1`, `cap.orbital_spectrometry`, `cap.aerocapture` and `cap.isru`, and an auto-designed `hull.sc.isr` with `comp.sat.survey_sensor` has `space.survey_sensor` > 0 (P-05-K1); v_e = max over proven propulsion techs of base × perf_true; every launch-vehicle design has `unit_cost_ref` > 0 and `payload_leo` > 0, so WS-08b's c_LEO is finite (#93). | WS-08b P-05a | Core |
| RND-060 | Rotary-wing SHALL be a craft domain whose hulls have a lift slot and role slots. | Content validation: `craft.rotary` has the rotorcraft line as its structure line; every loaded rotary hull has a `lift` slot that accepts only rotary lift components and ≥ 2 role slots; no air hull is a helicopter; one fixture design per loaded rotary hull passes RND-057. The Core tranche loads utility and attack; tranche 1 adds scout and ASW. | §4.6.1, §4.6.6 | Core |
| RND-061 | Tech content SHALL pass the believability rules (§6.4), and the Core tranche SHALL be closed under references. | Content check rejects fixtures with: a prerequisite, gate candidate or Boost edge whose source `provides` and target `needs` don't intersect; a non-historical line without `precedent`; a gate candidate whose first generation comes more than 25 years after the target's last; a Longshot with < 4 gate candidates. Core and tranche-1 content pass; a Core-tranche fixture whose prerequisite, gate candidate, Boost edge, component line or hull structure line names a non-Core ID is rejected. | R-3, §6.4 | Core |
| RND-062 | Niche components SHOULD lose on at least one objective stat. | Annex §P (behavior: annex §D) | §4.6.6 | Full |
| **Production** |||||
| RND-065 | Lot costs SHALL follow §4.7.1 and the §4.7.2 rate term. | c1 = 100, slope 0.8, N_f = 500: units 11–20 = 292.36 and A(500) = 16.895 (1e-4 rel); T(N) strictly increasing for N ≤ 10⁵ at slopes 0.75–0.95; r = 2 r_ref with b_r = log2(0.95) → lot cost × 0.95 (1e-12) (RND-066 merged here). | m1 §3.3 | Core |
| RND-067 | Deliveries SHALL respect lead time and WS-03 capacity. | First delivery at start + lead time; with fill rate 0.5, deliveries are 0.5 r per month (fractions accumulate, whole units delivered); total demand value reported to WS-03 equals Σ lot values. | ECO-015 | Core |
| RND-068 | Producibility SHALL be drawn once and revealed at the first lot. | Distribution test over 10⁵ lines (mean, CV within 3 SE); `unit_cost` breakdown gains a producibility term at first delivery. | §4.7.2 | Core |
| RND-069 | Revisions SHALL reset learning per §4.7.3, and refit lots SHALL be priced at the changed share. | N = 100, χ = 0.4 → N_eff = 80; the next 0.2 N_f units use slope b·1.2; a refit line (`refit_of`, `destination: Unit`) with χ = 0.4 prices each lot at 0.4 × the revised design's lot cost (1e-12). | §0 | Core |
| RND-070 | O&S SHALL follow §4.7.4. | Default values: 30-year O&S = 0.04 × Σ 1.02^k × A_ref (1e-12); O&S share of lifecycle cost before personnel in [0.55, 0.70]. | §0 | Core |
| RND-071 | A quantity cut SHALL raise unit cost (death spiral reachable). | Fixture: cutting planned quantity from 500 to 200 raises program average unit cost (vs. the original plan) by the analytic A(200)/A(500) ratio (1e-9). | §0 | Core |
| RND-072 | Ship lines SHOULD respect shipyard capacity per annex §I. | Annex §P (behavior: annex §I) | P-05d, WS-11 §4.10 | Full |
| **Market** |||||
| RND-080 | Quotes SHALL follow §4.8.1 prices, leads and dependency scores. | Fixture seller (mc = 10, utilization 0.9): spot 15 × 1.05; deal 12.5 × 1.05; license fee 0.15 × dev effort; scores 1.0/0.8/0.3. | §4.8 | Core |
| RND-081 | Sellers SHALL accept by policy tier, embargo and capacity per §4.8.2. | Matrix test over tiers × sensitivities × access {0.1, 0.5}: accept iff policy ≥ sensitivity and access ≥ 0.2; a deal beyond spare rate gets the earliest start offer. | D5 | Core |
| RND-082 | Arms deals SHALL deliver from the seller's line, pay through WS-03 FX, raise the seller's N and emit `ArmsDeal`. | Two-polity fixture: 10 units at rate 1/month: seller N grows by 10, buyer reserves drop by Σ price × e (ECO-071), event once. | WS-03, WS-06 | Core |
| RND-083 | Licenses SHALL run a setup project, then domestic production with royalties and tech transfer. | Fixture: setup effort 0.25 × dev; after it, buyer c1 = 1.3 × seller c1 × wage ratio^0.5; royalty = 5% of each lot; licensed techs m_sci = 1 and viability LR 50. | §4.8.1 | Core |
| RND-084 | Provenance SHALL be tracked per slot and drive embargo effects. | Embargo on the origin of one imported component halts the line (`DeliveryHalted`), sets that O&S share unfunded, and a `ReviseDesign` swapping it restores deliveries after its rework. | §4.8.3 | Core |
| RND-085 | `arms_dependency[j]` SHALL be the 12-month value share dependent on j. | Fixture with known flows: values match by hand (1e-12); Σ_j ≤ 1. | WS-04 | Core |
| RND-086 | Contractor competence SHOULD scale growth and evolve per annex §F. | Annex §P (behavior: annex §F) | §0 | Full |
| RND-087 | Reverse engineering SHOULD work per annex §H. | Annex §P (behavior: annex §H) | §4.8.6 | Full |
| RND-088 | Macro procurement SHALL split and allocate per §4.8.8. | Fixture: L = L_front − 0.75 → φ_dom = 0.25, φ_lic = 0.7·0.75·clamp(L/L_front); imports to 2 sellers with alignment weights (2, 1) and equal quality split 2:1; seller N rises by imported units only. | §4.8.8, OQ-R2 | Core |
| RND-089 | Offers SHALL follow §4.8.2. | Fixture: an offer at price_factor 0.8 accepted → contract at 0.8 × quote; price_factor 0 → buyer pays nothing and the seller's procurement line pays marginal cost; unanswered offers lapse after 3 months; offers beyond capacity are rejected. | §4.8.2, OQ-R5 | Core |
| **Interfaces** |||||
| RND-090 | WS-03 line demand and funding SHALL follow §3.4. | Stub WS-03 paying 50%: every project's and field's real funding is half its request, deflated by the cost index; demand equals Σ requests. | ECO-092 | Core |
| RND-091 | `M_s` and indices SHALL be relative and bounded per §4.9. | Two-polity fixture with symmetric adoption: M_s = 1 for both (1e-12); one-sided adoption a = 1, e = 0.05: ln M_s = ±0.15·tanh(1/6) = ±0.024771 (1e-6); every tick, Σ_p x_s,p = 0 over high-fidelity polities (1e-12) and \|ln M_s\| ≤ L_max. | ECO-092, OQ-R1 | Core |
| RND-092 | Espionage and absorption yield SHALL follow §4.2.6 and §3.5 and transfer maturity on the next R3. | Fixture: `Tech` theft → thief m_sci = max(own, 0.7 × target) after the next R3, observations applied in I1 of the theft tick; on absorption of y by x, x receives `Field`-scope yield for every field y knew and y's designs enter `x.reverse_eligible`. | WS-06 | Core |
| RND-093 | Deliveries SHALL reach WS-11 and WS-08 in the same tick. | A delivery produced in R3 is visible to stub WS-11 and WS-08 functions in R5b of the same tick. | WS-02 §3.3 | Core |
| RND-094 | The fissile multiplier SHALL follow P-05b. | Self-sufficiency 0 → nuclear-tagged costs × 2; 1 → × 1 (1e-12). | WS-08b P-05b | Core |
| RND-095 | WS-08a `tech.level` and `tech.nuclear` SHALL map per §3.9. | Each band yields the stated Proven/Known sets and observation counts on a fixture content; `Program` → running project at p = 0.3; same band → identical start. | WLD-022 | Core |
| RND-096 | Second-hand sales SHOULD follow annex §E. | Annex §P (behavior: annex §E) | P-05c, WS-11 §4.4.3 | Full |
| **Tiers, explainability, determinism, performance** |||||
| RND-100 | Macro polities SHALL run §4.10 and hold no tech belief subjects. | Unit equations within 1e-12; promote then demote conserves every L_d within 1e-6; a macro polity has zero tech subjects. | SYS-006, P-7 | Core |
| RND-101 | Every WS-05 `Tracked` variable SHALL have a breakdown. | Property test over WS-05 keys after a 120-tick run (ARC-041). | SYS-004 | Core |
| RND-102 | WS-05 SHALL be deterministic and order-independent. | Two 240-tick runs with the same seed and inputs give identical hashes; reordering projects in the input log within one tick gives identical outcomes. | SYS-002 | Core |
| RND-103 | WS-05 SHALL stay within its time and memory budgets. | `bench`: R3 WS-05 median ≤ 15 ms on the reference machine; WS-05 share of the `World` postcard ≤ 2 MB. | SYS-008 | Core |
| RND-104 | `M_s` SHALL NOT spiral. | B5 coupled to a stub economy (GDP ∝ M_s, R&D ∝ GDP): the cross-polity sd of ln M_s in 2060 ≤ 0.8 × its 1955–2060 maximum in ≥ 90% of runs; no run exceeds L_max. | R-2, OQ-R1 | Core |
| RND-105 | Repeatable levels SHALL be a per-line counter with zero-padded IDs and one belief subject per line. | Fixture repeatable (max_levels 12): IDs `tech.x.r01..r12` sort in level order; no level has a `TechIdx`; the line holds exactly 1 subject in the repeatable range; proving r03 re-initializes the subject to r04's prior in I1 (1e-12) and records r03's achieved gain; an observation pushed in the tick r03 is proven does not update r04's prior; an observation produced while r04 is bound has r04's true gain as its noise-free value; content naming a level in `prereq` or `max_levels` 100 is rejected. | P-2 | Core |
| RND-106 | Every non-munition hull SHALL name a WS-07 target class, and no munition hull SHALL (P-05-C1, P-05-C2). | Content validation against `content/core/combat/target_classes.ron`: each non-munition `HullClass.target_class` resolves to a `TargetClassIdx` (unknown ID rejected with the hull ID); a munition hull that names a target class, or a non-munition hull that names none, is rejected with the hull ID; default content follows the §6.3 mapping (rotary hulls `rotary`, the ground-effect hull `ground_effect`); a fielded design's `DesignStats.target_class` equals its hull's (`None` for munitions). | P-05-C1, P-05-C2, WS-07 §4.3 | Core |
| RND-107 | Every §3.11 notification kind SHALL be raised through the WS-02 notification contract. | One fixture per Core kind in §3.11 raises it once: it appears in that tick's notification list for the owning polity with the stated severity, subject and a breakdown link that `explain` resolves; `rnd.overrun` fires at EAC/BAC 1.26 and not at 1.24, and not again until 1.50; `rnd.dead_end_consensus` fires once per tech. Full kinds are never raised in Core. | SYS-012, P-02-R4 | Core |
| RND-108 | `rnd::ai_orders` SHALL implement the §3.5 AI policy from `PolityView` only. | One fixture per Core branch of the WS-06 §4.9.4 WS-05 rule emits the expected orders: science split by `rnd_split`; slot fill by p_works × perf mean per cost; design branch: the v0.6 `auto_design` trigger one generation behind until WS-06 applies P-06-R5, then the §4.13.8 requirement path (staff draft issued on a trigger, best-value award, re-issue once on no eligible bid); contract `Arsenal` for a state bureau, `FixedPrice` at u = 0.2 with an accepting contractor, `CostPlus` at u = 0.5; `Procure` to a stub WS-11 demand; `RequestAcquisition` from the cheapest aff ≥ 0 quote. It takes only `PolityView` (compile-fail as RND-019) and never emits `ReverseEngineer`, `AdoptVenture` or a Full contract type in Core. Triage (P-05-D2): with `ai.ron` defaults it cancels a project at p_works 0.29 and keeps one at 0.31; pauses (funding 0) on a `FeasibilityFinding` with unproven enablers and resumes when they are `Proven` and a slot is free; does not start development at m_sci 0.66 and does at 0.67. | P-05-D1, P-05-D2, WS-06 DIP-076, SYS-011 | Core |
| RND-110 | A requirement SHALL hold ≤ 8 parameters with threshold, objective, weight and key flag, plus quantity, rate, need date and rules; `IssueRequirement` SHALL reject malformed ones. | Fixtures: 9 params, a stat the hull lacks, objective below threshold for `AtLeast` → each rejected with that reason; a valid one opens with `closes` = now + 3 months. | §4.13.1, P-05-R2 | Core |
| RND-111 | Every requirement SHALL include the mandatory parameters (APUC; availability for manned and space hulls; reliability; O&S). | Content check over the 26 `requirements.ron` templates; an issued requirement missing one is rejected. | §4.13.1 | Core |
| RND-112 | The six requirement stats SHALL follow §4.6.3 item 7 with exact breakdowns. | Fixture: r 0.9, maintainability 1, air → availability 0.692 (1e-3); surface cruise ratio 0.630 (1e-3); `combat_radius` = r_prof × payload-laden `LogMassRatio` range (1e-9); a 0.7 `maint` component multiplies O&S by 0.7^(−0.5) (1e-12). | §4.6.3, §4.7.4 | Core |
| RND-113 | `p_meet` SHALL be the comonotone quantile probability (§4.13.4). | Single-tech fixture with lognormal perf: p_meet equals the analytic normal CDF (1e-6); monotone in threshold; a flag stat uses the 33-point grid. | §4.13.4 | Core |
| RND-114 | The design-margin term SHALL add to u per §4.5.3. | Drafts at margin 0.20, 0.10, 0.05, 0.00 → Δu 0, 0, 0.165, 0.33 (1e-12); u never exceeds 5/3. | §4.5.3 | Core |
| RND-115 | Contractor attributes SHALL be drawn once from the keyed stream per §4.8.5. | Same seed → identical competence, capital, specialties and philosophy; IB 2 vs. 0.5 shifts the mean of the pre-clamp draw z by 0.225 (10⁴ contractors, within 3 SE); a `contractors.ron` row overrides each attribute. | §4.8.5 | Core |
| RND-116 | Bids SHALL be generated per §4.13.3, deterministically, and either meet every KPP at P(meet) ≥ 0.5 or be no-bids naming the binding parameter. | Fixture requirement, two contractors: identical bids on replay; every bid's KPPs at P(meet) ≥ 0.5; a threshold above every placeable component's mean → no-bid with `needs` = the closing generation. | §4.13.3 | Core |
| RND-117 | Specialty know-how SHALL lower the u a contractor's bid uses. | Same draft, h = 1 on the line vs. none: TRL_eff +1.5, u −0.5 (until the clamp), P50 cost lower exactly per §4.5.3. | §4.5.3, §4.8.5 | Core |
| RND-118 | Every bid SHALL quote trades for binding KPPs per §4.13.4. | Fixture where the signature KPP binds: its trade has Δdev < 0 and ΔAPUC < 0; a non-binding KPP lists none. | §4.13.4 | Core |
| RND-119 | Bid value and the AI award SHALL follow §4.13.4; no value accrues above the objective. | Raising a stat beyond its objective leaves V unchanged (1e-12); the AI picks max V/(PAUC_P50/cap) among eligible bids. | §4.13.4 | Core |
| RND-120 | At-risk notices SHALL fire on first crossing of 0.5 and 0.2 with priced options. | Fixture: a forced test failure drops a KPP's P(meet) 0.7 → 0.4 → one warning, none on the next observation at 0.45; the recover option's cost equals the §4.5.6 `ChangeSpec` rework. | §4.13.5 | Core |
| RND-121 | `ChangeRequirement` after award SHALL price rework through the `ChangeSpec` rules. | Same tightening before and after design freeze: lost progress per unit progress (Δp/p = χ·k_rw) doubles, ratio 2.0 (1e-12; Δp itself also scales with p); fixed-price price change = P80 quote × 1.10; a relaxation lowers the price by half the quoted saving. | §4.13.5, §4.5.6 | Core |
| RND-122 | Acceptance SHALL verify `achieved` against each threshold; a missed KPP SHALL block production until waived or revised; under fixed price the revision SHALL be contractor-funded. | Fixture with truth below a KPP threshold: `rnd.requirement_missed`; `Procure` rejected; accepted after `WaiveRequirement`; under `FixedPrice` the revision's cost falls on capital and government outlay is 0. | §4.13.6 | Core |
| RND-123 | APUC and PAUC SHALL follow §4.7.5. | Fixture: quantity 750 → 187 on one design raises APUC and PAUC through the curve and fixed costs alone (recomputed by hand, 1e-9); `Procure` with `Multiyear` is rejected in Core. | §4.7.5 | Core |
| RND-124 | `opt.naval` SHALL apply its multipliers and grant its flag. | Fighter with and without it: structure mass, unit cost and O&S ratios 1.12, 1.08, 1.05; `carrier_capable` only with it; utility rotary with it has `ship_capable`. | §4.6.7 | Core |
| RND-125 | Staff drafts SHALL follow §4.13.2 (threat-based thresholds, triggers, one open draft per hull class). | Fixture: a rival (aff < 0) fields a design beating own signature by 15% → one draft with T = the rival's believed signature, O = T/1.15 (improving direction for `AtMost`); a second trigger before close creates no second draft. | §4.13.2 | Core |
| RND-126 | Requirement-level lessons SHALL emerge in batch (M2(b) B10). | B10: mean development growth rises with the number of KPPs set past `Proven`; at-risk and missed-KPP rates are lower at staff thresholds than at stretched ones; PAUC is monotone in quantity cuts; V1–V4 pass bands (`prototypes/rnd/PLAN.md`). | §4.13, §7 | Core |
| RND-127 | Full: multiyear commitments, mission-level requirements, competitive prototyping, bid costs, incentive fees, variant families, buyer exclusivity and buyer-attached requirements on funded variants (v0.8), joint requirements, subsystem targets, and competence and know-how evolution SHOULD keep the Core interfaces. | Annex §P (behavior: annex §Q) | P-05-R2 | Full |
| **Design variants (v0.8, P-05-R3–R7)** |||||
| RND-130 | Revision effort and months SHALL scale with the changed share χ per §4.6.3 item 5. | Fixture base, c1 = 100: a revision swapping one component worth 20 (χ = 0.2, n_new = 1) has effort = 0.2 × 1.5 × k_dev × c1 and months = T̂ × √0.2 (1e-12); a revision changing only a 2% component uses χ_min = 0.10; a revision changing every slot and the hull (χ = 1) equals a new design's effort for the same draft (1e-12); the effort breakdown has a `revision_share` term. | P-05-R3, §0 | Core |
| RND-131 | Hull options SHALL apply per §4.6.7, at most once each. | Destroyer with and without `opt.stretch`: capacity ratio 1.10, structure mass 1.06, c1 1.08 (1e-12) and one extra slot; a draft listing an option twice, or one not on the hull, is rejected; `opt.naval` still meets RND-124. | P-05-R4, §4.6.7 | Core |
| RND-132 | Sibling-hull revisions SHALL follow §4.6.7 and §4.7.3. | Fighter → strike revision: fitting fills carry over, χ includes structure, target class and sensitivity are the strike hull's; a hull not in `derivable_to` is rejected; a refit line from it is rejected with `RefitHullChanged`; the line switch gives N_eff = N(1 − 0.5χ). Content check: every `derivable_to` entry is a Core hull of the same domain. | P-05-R4, §4.7.3 | Core |
| RND-133 | Buyer-funded variants SHALL follow §4.8.2a. | Two-polity fixture: the buyer requests a variant of a seller fighter swapping one sensor (χ 0.2): a `Revise` project with `Sponsor::Buyer` starts without a seller slot; buyer FX falls by P over the project, seller government outlay 0; a forced overrun lowers the contractor's capital; at acceptance the seller owns the design (`sponsored_by` = buyer) and its `Procure` books no development cost; a variant with no tech fielded < 5 years ago is accepted under a `Standard` policy where the base was refused; with only a state bureau the overrun is paid from the seller's `defense_rnd`; `OfferAcquisition` with `Variant` is rejected. | P-05-R5, §4.8.2a | Core |
| RND-134 | Licensee revisions, royalties and re-export SHALL follow §4.8.2b. | Licensed fighter, licensee revises 30% of cost: royalty per lot = 0.05 × lot × 0.7 (1e-12); a second 50% revision gives 0.35; unchanged slots keep `Licensed`; a sale of the revision to a polity the licensor ranks below its tier is rejected with `LicensorRefused` naming the licensor. | P-05-R6, §4.8.2b | Core |
| RND-135 | A revision SHALL inherit its base's requirement unless the order names another or `None`. | A revision of a design built to requirement Q is checked against Q's thresholds at acceptance; naming requirement Q' checks Q' instead; `None` runs no check; a licensee revision and a `Variant` carry none. | P-05-R7, §4.13.6 | Core |
| RND-136 | Variant lessons SHALL emerge in batch (M2(b) B11). | B11 report in `prototypes/rnd/RESULTS.md`: V7–V9 pass bands (`prototypes/rnd/PLAN.md`) met at 3 SE over ≥ 1,000 runs each. | P-05-R3–R7, §7 | Core |
| RND-137 | Every Core hull class SHALL let fixture drafts of its ≥ 2 reference systems fill each mission subsystem in its own slot with a Core component of that role, each moving a stat (§4.6.8). | Content and fixture test over the 26 Core hulls: every reference draft is feasible (RND-051); every listed subsystem maps to a distinct slot whose component changes at least one `design_stats` value; two same-role subsystems (e.g. search and fire-control radar) occupy two slots; the report lists zero coverage gaps. | §4.6.8, #338 | Core |
| RND-138 | Fixture drafts of reference systems SHALL match published stats within the §4.6.8 bands. | `design_stats` per reference vs. its [V] values: mass ±15%, maximum speed ±10%, range or combat radius ±25%, payload ±25%, crew ±25%; staying power and firepower in the class's rank order; c1 ratios within ×1.5 of published unit-cost ratios. At most one waived stat per reference, each with a written reason; report in `prototypes/rnd/RESULTS.md` and test `rnd_138_*`. | §4.6.8, #338 | Core |

## 6. Content/data

### 6.1 Files

```
content/core/rnd/
  fields.ron          Field { id, name, e_ref }                                      10 entries
  domains.ron         Domain { id, name, structure_line, laws: [...], required_stats: [...] }   12 eng. + 8 craft
  lines/<domain>.ron  TechLine { ... } and Tech { ... } (singletons)                 Core 47 + 6 + 4 repeatable; tranche 1 ≈ 90 + ≈ 23 + ≈ 12
  bases.ron           Basis { id, name, field, p }                                    Core 1; tranche 1 2
  components.ron      ComponentTemplate { id, line, slot, size, mass, power, cost, contrib: [(stat, op, base, step)], tags /* incl. weapon class, niche */ }  Core 45; ≈ 112
  hulls/<domain>.ron  HullClass { id, domain, target_class: Option /* WS-07 ID; none for munitions */, slots, mass_cap, base_stats, crew: [(class, n)], flags, sensitivity, lead, slope, n_f }   Core 26; 57
  enablers.ron        [(from, to, p, b)]  Boost edges only (gates are line fields)  Core 13; ≈ 40
  params.ron          every [D] constant in §4 (one file, tagged comments)
  ai.ron              RndAiParams { m_start: 0.67, theta_kill: 0.30, m_pause: 2, recover_max_bac: 0.20, waive_shortfall: 0.10 }   AI defaults (§3.5, §4.13.8)
  requirements.ron    ReqTemplate { hull, params: [(stat, dir, weight, key)] }   staff templates incl. the mandatory set (§4.13.1)   Core 26; 57
  domains.ron (v0.7)  + k_avail (availability k_dom), dev_months (need date)
  hulls (v0.7)        + kg_per_hardpoint, r_prof, maint_base, options: [HullOption]   (opt.naval on 5 Core hulls)
  components (v0.7)   + contributions to cruise_ratio and maint (product)
content/settings/<s>/contractors.ron, rnd_start.ron   (optional)
content/core/rnd/objectives.ron   auto_design value weights per hull class           Core 26; 57
```

### 6.2 Tech line schema (example)

```ron
TechLine(
    id: "line.prop.turbofan",
    domain: "dom.air_propulsion",
    fields: [("field.fluids", 0.6), ("field.materials", 0.4)],
    generations: 5, first: 1958, step_years: 11,
    base_dev: 900.0, step_dev: 1.5,                // real RC (millions)
    viability: Established,
    perf: Default, cost_sigma: Default,
    prereq: [("line.mat.superalloy", 1)],          // line, generation offset
    gate_candidates: ["line.mat.ceramics", "line.comp.cfd", "line.mat.coatings"],   // soft-gate enablers (§4.1.3)
    components: ["comp.engine.turbofan"],
    econ_effects: [(Sector("services"), 0.004)],   // civil aviation spillover
    grants: [],
    tags: [],                                      // e.g. "fissile"
)

Tech(                                             // singleton: one tech, no generations
    id: "tech.comp.transistor",                    // required; used as is (no .g<k> suffix)
    domain: "dom.computing",                       // required
    fields: [("field.solidstate", 1.0)],           // default [] (no science phase: u from TRL at start)
    date: 1950,                                    // nominal date D; default: none (content check requires it in core)
    base_dev: 120.0,                               // default: none (content check requires it in core)
    viability: Established,                        // default Established
    perf: Default, cost_sigma: Default,
    prereq: ["tech.mat.germanium"],                // absolute tech IDs (line generation or singleton); default []
    gate_candidates: [],                           // lines, as for TechLine; default []
    components: [], econ_effects: [], grants: [], tags: [],   // default []
)

TechLine(
    id: "line.rep.computing_density",
    kind: Repeatable(max_levels: 30, g0: 0.05, decay: 0.93, gain_cv: 0.3, cadence_years: 2),
    domain: "dom.computing", fields: [("field.solidstate", 1.0)],
    first: 1962, base_dev: 150.0, step_dev: 1.35,
    effects: [Stat("dom.sensors", "sensor"), Econ(Sector("services"), 1.0)],
)

TechLine(                                          // v0.3 fields
    id: "line.aero.vtol", domain: "dom.aerostructures",
    fields: [("field.fluids", 0.7), ("field.cs", 0.3)],
    generations: 3, first: 1957, step_years: 14, base_dev: 600.0, step_dev: 1.5,
    viability: Promising,
    gating: [0.85, 0.5, 0.15],                     // works early, practical late (§4.1.3)
    gate_candidates: ["line.prop.turbofan", "line.comp.flight_control", "line.mat.composites"],
    needs: [Thrust, Control, Lightweight], provides: [Vtol],   // §6.4
    precedent: "[R] Ryan X-13 (1957), Harrier (1969), F-35B (2015)",
    components: ["comp.lift.vectored_thrust", "comp.lift.lift_fan"],
)

Basis(id: "basis.quantum_coherence", name: "Large coherent quantum systems", field: "field.physics", p: 0.8)
TechLine(id: "line.comp.quantum", basis: "basis.quantum_coherence", viability: Speculative, /* ... */)
TechLine(id: "line.nuc.cold_fusion", generations: 1, first: 1989, viability: Longshot,
         precedent: "[R] Fleischmann–Pons claim (1989), not replicated", /* ≥ 4 gate candidates */)
TechLine(id: "line.sci.collider", generations: 3, viability: Established,
         sci_boost: [("field.nuclear", [0.15, 0.20, 0.25]), ("field.physics", [0.05, 0.05, 0.05])],
         grants: [Cap("cap.collider")], /* ... */)
```

Every `Tech` field except `id` and `domain` has a serde default, so M4b's test techs (`id`, `domain` only) load unchanged; the WS-05 content check (M5) rejects a core-content singleton without `date` or `base_dev`. A singleton gets a `TechIdx` like a generation tech and its own 3 belief subjects.

**Content types as built (#120).** M4d's `content::rnd` types (`LineEntry::{Tech, TechLine, Basis}`, `LineKind`, `Grant`, `Effect`) carry exactly the §6.2 fields, all defaulted except `id` and `domain`; `perf`, `cost_sigma`, `needs` and `provides` hold bare identifiers, and plain values read as `Some`. They use `deny_unknown_fields`, so every field v0.5 adds (component weapon-class tags and `kit` slot kind, `HullClass.target_class: Option`, `crew`, `flags`, the P-05e capacities) is an additive change: a new serde-defaulted field in code first, then content. The M5 content check (#35) pins the rest.

### 6.3 Granularity and authoring volume (Decision 1)

**Core content tranche (v0.6; ConOps OQ-8, D-17; P-05-K1).** The M8 slice runs on this subset of tranche 1, ≈ ⅓ of it [D]: 125 of 339 nodes (37%), chosen so every Core mechanism has at least one exemplar (historical lines, every viability class, one basis, one Longshot, one gating schedule, repeatables, a `Penalty`-prone Speculative line), every Core hull has a structure line and components, and every capability flag a WS-08b or WS-08c Core row reads is granted (v0.6). POAM #35 authors only this tranche; the rest of tranche 1 and tranche 2 are Full content (annex §J). IDs below drop the `line.`/`tech.` prefix; generation techs are `<line>.g<k>`. Class: E Established, P Promising, S Speculative, F Fringe, L Longshot.

| Domain (`dom.*`) | Lines: `line.<id>` (generations, first, step years, class) | Singletons: `tech.<id>` (date, class) | Nodes |
|---|---|---|---|
| Air-breathing propulsion (`dom.air_propulsion`) | `prop.turbojet` (3, 1944, 8, E), `prop.turbofan` (3, 1958, 11, E), `prop.turboshaft` (2, 1956, 12, E), `prop.scramjet` (2, 1995, 20, F) | — | 10 |
| Rocketry and space propulsion (`dom.rocketry`) | `rkt.liquid` (3, 1944, 10, E), `rkt.solid` (3, 1958, 12, P), `rkt.cryogenic` (3, 1963, 12, P), `rkt.reusable` (2, 1981, 25, S) | — | 11 |
| Aerostructures (`dom.aerostructures`) | `aero.airframe` (4, 1945, 12, E), `aero.rotorcraft` (3, 1950, 14, E), `aero.vtol` (3, 1957, 14, P, gating), `aero.low_observable` (3, 1975, 15, S) | — | 13 |
| Naval architecture (`dom.naval`) | `nav.hull` (4, 1940, 15, E), `nav.pressure_hull` (3, 1950, 15, E), `nav.gas_turbine` (2, 1960, 13, E), `nav.quieting` (3, 1960, 15, P) | — | 12 |
| Ground vehicles (`dom.ground`) | `gnd.armor` (3, 1945, 15, E), `gnd.composite_armor` (2, 1975, 15, P), `gnd.fire_control` (2, 1960, 15, E) | `gnd.active_protection` (1985, P) | 8 |
| Sensors and EW (`dom.sensors`) | `sen.radar` (3, 1940, 13, E), `sen.phased_array` (3, 1962, 15, P), `sen.sonar` (3, 1945, 15, E), `sen.eoir` (2, 1958, 14, E; flags), `sen.quantum_sensing` (2, 2015, 15, S, basis) | — | 13 |
| Computing and communications (`dom.computing`) | `comp.ic` (3, 1960, 10, E), `comp.networks` (3, 1969, 15, P), `comp.quantum` (3, 2010, 15, S, basis) | `comp.transistor` (1950, E) | 10 |
| Weapons and guidance (`dom.weapons`) | `wpn.radar_seeker` (2, 1956, 13, E), `wpn.ir_seeker` (2, 1956, 13, E), `wpn.inertial` (2, 1957, 15, E), `wpn.hypersonic_glide` (2, 1990, 20, S), `wpn.dew` (3, 1985, 15, S) | `wpn.gps_nav` (1985, P) | 12 |
| Nuclear (`dom.nuclear`) | `nuc.fission_weapon` (3, 1945, 10, E), `nuc.thermonuclear` (2, 1952, 10, E), `nuc.naval_reactor` (2, 1954, 14, E), `nuc.fusion` (2, 2030, 20, F), `nuc.cold_fusion` (1, 1989, —, L) | `nuc.mirv` (1970, P) | 11 |
| Space systems (`dom.space`) | `spc.satellite_bus` (3, 1958, 12, E), `spc.reentry` (2, 1960, 20, P; flag), `spc.life_support` (2, 1961, 20, P) | `spc.isru` (2025, F) | 8 |
| Materials and manufacturing (`dom.materials`) | `mat.superalloy` (3, 1950, 12, E), `mat.composites` (3, 1965, 15, P), `mat.ceramics` (2, 1975, 20, S), `mat.metamaterial` (2, 2005, 20, F) | — | 10 |
| Civil and biomedical (`dom.civil`) | `civ.green_revolution` (2, 1962, 20, E), `civ.medicine` (2, 1944, 20, E), `civ.offshore` (2, 1947, 25, E; flags) | `civ.contraception` (1960, E) | 7 |
| **Total** | **47 lines** | **6** | **125** |

- **Mix:** 21 historical techs; non-historical 49 E, 30 P, 17 S, 7 F, 1 L (shares 0.47, 0.29, 0.16, 0.07, 0.01 against tranche 1's 0.45, 0.30, 0.18, 0.07, 0.01). Expected hard ≈ 10.8, soft ≈ 22.2, ratio 2.05 [V: computed with the §4.1.2 class table and Beta means, incl. the basis and VTOL schedule], inside the OQ-R6 band and next to tranche 1's 2.07. v0.6 added one historical and one Established tech, so the mix moved by < 0.01.
- **Basis:** `basis.quantum_coherence` (p 0.8, `field.physics`), members `sen.quantum_sensing` and `comp.quantum`. `basis.high_tc` is Full.
- **Capability flags (v0.6, P-05-K1, P-08b-T1).** Core content grants these `cap.*` flags, through 2 new nodes and existing ones [D]:

| Flag | Granted by | Reader (Core row) | Precedent |
|---|---|---|---|
| `cap.offshore` | `civ.offshore.g1` (1947, historical: `Proven` at start for `tech.level` Medium and above, §3.9) | WS-08c WLD-087, WLD-091 (9 offshore tags, S23) | First well out of sight of land, Gulf of Mexico 1947 [R] |
| `cap.arctic` | `civ.offshore.g2` (1972, E) | WS-08c WLD-087, WLD-091 (3 arctic tags) | Prudhoe Bay (found 1968) and Beaufort Sea gravity and island platforms of the 1970s [R] |
| `cap.observatory.1` | `sen.eoir.g1` (1958, E) | WS-08c WLD-057 (telescopic discovery) | Baker-Nunn satellite-tracking cameras, 1958 [R] |
| `cap.orbital_spectrometry` | `sen.eoir.g2` (1972, E); also unlocks `comp.sat.survey_sensor` | WS-08c WLD-092 (orbital survey) | Apollo 15 orbital gamma-ray spectrometer (1971), Landsat 1 multispectral scanner (1972) [R] |
| `cap.aerocapture` | `spc.reentry.g2` (1980, P: uncertain on purpose) | WS-08b WLD-067 | Aerobraking flown (Magellan 1993); aerocapture proposed, never flown [R] |
| `cap.isru` | `spc.isru` (2025, F) | none in Core: WS-08b WLD-096 doesn't gate on it (P-05-S2, v0.8) | unchanged |

  `civ.offshore` is one of tranche 1's civil energy lines (annex §J), so tranche 1 stays 339 nodes. It needs Hydro, Strength; provides Hydro; prerequisite `nav.hull`; #35 picks its 2–5 Core gate candidates under §6.4. Not granted in Core: `cap.lander` (no WS-08b Core row needs it; WS-08c's in-situ survey stays inert), `cap.observatory.2/3` (Full; WS-08c D50 uses tier 1), `cap.skyhook` (Full). The WS-08b Core rows (WLD-052–073, 093–099) name only `cap.aerocapture`; the WS-08c Core rows name the four resource flags.
- **Survey sensor (P-05-K1).** `hull.sc.isr` has a sensor slot that accepts `comp.sat.survey_sensor` (`sen.eoir`), which sets `DesignStats.space.survey_sensor` > 0, so a Core spacecraft can run WS-08c's orbital survey. `hull.sc.early_warning` doesn't take it.
- **Requirement content (v0.7, P-05-R2):** `requirements.ron` has one row per Core hull (26); `opt.naval` is on `hull.air.{fighter, strike, aewc}` and `hull.rotary.{utility, attack}`; every Core engine carries a `cruise_ratio` (supercruise-capable generations ≥ 0.75) and components with a maintenance burden carry `maint`. No new nodes or components; the counts above are unchanged. Authored after #35 (POAM #202).
- **Variant content (v0.8, P-05-R4):** `opt.stretch` on the 18 Core air, rotary, surface, subsurface, ground and launch-vehicle hulls, each naming the slot kind it adds; `opt.bay` on `hull.surface.{frigate, destroyer}`, `hull.air.{fighter, strike}`, `hull.ground.{mbt, ifv}`; `derivable_to` per the §4.6.7 pairs. All [D], authored with the requirement content (#202). No new nodes, components or hulls.
- **Replicability (v0.8, §4.6.8):** Core hull slot lists name mission roles finely enough for RND-137 (e.g. separate search and fire-control sensor slots, main and secondary armament, aviation, propulsion), and component values are set so RND-138 holds; #35 and #202 author against the reference fixtures (#338).
- **Gating schedule:** `aero.vtol` `[0.85, 0.5, 0.15]`. **Longshot:** `nuc.cold_fusion` (≥ 4 Core gate candidates, §6.4).
- **Repeatables (4 of 12):** `line.rep.engine_efficiency`, `line.rep.computing_density`, `line.rep.manufacturing_productivity`, `line.rep.crop_yields`.
- **Components (45 of ≈ 112):** `comp.engine.{turbojet, turbofan, turboshaft, scramjet}`; `comp.rocket.{liquid, solid, cryogenic, reusable_stage}`; `comp.lift.{wing_swept, wing_delta, rotor, vectored_thrust}`, `comp.coat.low_observable`; `comp.ship.{steam_plant, gas_turbine, quieting}`; `comp.armor.{steel, composite}`, `comp.fc.{tank_gun, howitzer}`, `comp.aps.hardkill`; `comp.radar.{pulse, aesa}`, `comp.sonar.hull`, `comp.eoir.turret`, `comp.sensor.quantum`; `comp.datalink`, `comp.computer.mission`; `comp.seeker.{radar, ir}`, `comp.guidance.{inertial, gps}`, `comp.dew.laser`, `comp.rv.hgv`; `comp.reactor.naval`, `comp.warhead.{fission, thermonuclear}`, `comp.bus.mirv`; `comp.sat.{bus, heatshield, life_support, survey_sensor}`; kit (P-05e): `comp.kit.{atgm, manpads, night_vision}`. #35 assigns each to a Core line (kit components to `wpn.ir_seeker` and `sen.eoir`; `comp.sat.survey_sensor` to `sen.eoir`).
- **Hulls and objectives (26 of 57; each with one `objectives.ron` row):** air `hull.air.{fighter, strike, bomber, aewc, transport}`; rotary `hull.rotary.{utility, attack}`; surface `hull.surface.{frigate, destroyer, carrier}`; subsurface `hull.sub.{ssk, ssn, ssbn}`; ground `hull.ground.{mbt, ifv, spa}`; munition `hull.mun.{aam, sam, ashm, torpedo, pgm, icbm}` (ICBM/SLBM); launch vehicle `hull.lv.{medium, heavy}`; spacecraft `hull.sc.{isr, early_warning}`. Hulls run above ⅓ (46%) because every WS-07 target-class medium and every WS-11 Core force template needs a hull (P-11-T1).
- **Boost edges (13 of ≈ 40):** `mat.superalloy → prop.turbofan`, `mat.superalloy → nuc.naval_reactor`, `mat.composites → aero.low_observable`, `mat.composites → gnd.composite_armor`, `mat.ceramics → prop.scramjet`, `comp.ic → sen.phased_array`, `comp.ic → wpn.inertial`, `comp.networks → wpn.gps_nav`, `rkt.cryogenic → rkt.reusable`, `sen.eoir → wpn.ir_seeker`, `sen.sonar → nav.quieting`, `spc.reentry → wpn.hypersonic_glide`, `prop.turboshaft → aero.rotorcraft`. Procedural edges follow §4.1.2 over the loaded lines.
- **Fields:** all 10 (an interface shape: `FieldIdx` and the field budget lines).
- **Closure (RND-061):** prerequisites, gate candidates (2–5 per line, all Core), Boost edges, component lines and hull structure lines name only Core IDs. Capability flags: the table above; no `cap.skyhook`, `cap.lander` or `cap.observatory.2/3` in Core.

Science fields (10): physics, nuclear physics, chemistry, materials science, fluid dynamics, solid-state electronics, computer and information science, life sciences, earth and planetary sciences, astronomy.

Target class per hull (P-05-C1, WS-07 rows): air hulls `air`, except the ground-effect craft `ground_effect`; rotary `rotary`; surface `surface`; subsurface `subsurface`; ground `ground_mobile`; munition none (P-05-C2); launch vehicle and spacecraft `space`. Fixed sites (launch pads, depots, yards) are WS-07/WS-08b `facility` or `ground_fixed` rows, not hulls.

**Full content (annex §J):** the rest of tranche 1 (≈ 214 nodes, 31 hulls, ≈ 67 components, 8 repeatables, `basis.high_tc`, ≈ 27 Boost edges; niche craft, the collider, the skyhook line, railgun, warm and ambient superconductors) and tranche 2 (≈ 75 nodes). The schema and budget allow ≈ 600 nodes (§4.12). A content-check test (like WS-08a's) validates references, dates, cycles, the domain node counts and the §6.4 rules on whatever tranche is loaded.

### 6.4 Believability rules (RND-061, RND-062)

A player judges a tech tree by whether each requirement has a reason they can name. Content carries the reason and the validator enforces it [D]:

1. **Capability tags.** Every line declares `needs` and `provides` from a closed list in `domains.ron` (≈ 20: Thrust, HighTemp, Strength, Lightweight, PowerDensity, Compute, Control, Precision, Sensing, Comms, Stealth, Cryo, Superconduct, Fissile, Fusion, Bio, Manufacturing, Vtol, Hydro, Orbit). A prerequisite, gate candidate or Boost edge A → B is valid only if A.provides ∩ B.needs ≠ ∅. Gate hints and `Blocked` events show the shared tag ("needs high-temperature materials"): the category, not the line, so a hint doesn't hand over the answer.
2. **Precedent.** Every non-historical line names its real-world analog or claim in `precedent:`, tagged [V] with a source or [R] (Concorde and Tu-144; Ryan X-13; Shkval; Fleischmann–Pons). The tech card shows it.
3. **Dates.** A gate candidate's first generation comes at most 25 years after the target's last (the §4.1.3 Δ window); a line meant to be uncertain must start after the scenario start (RND-003).
4. **Longshots** have ≥ 4 gate candidates, so even a lucky world needs a believable stack of enablers.
5. **Niche dominance** (Full: annex §D, RND-062).
6. **Audit.** `gate_report(content, seed) -> String` is a pure, sim-side debug function (never reachable from `PolityView`, RND-019). It lists every sampled gate and basis with its tags, so a reviewer can read 20 random gates per seed and flag implausible ones. M2(b) B1 writes one per base seed.

## 7. Verification

- Unit and integration tests named `rnd_NNN_*`, one or more per requirement.
- **M2(b) prototype** (`prototypes/rnd/PLAN.md`): Python + NumPy, vectorized over worlds and polities. Scenarios B1–B8 produce the three required outputs over 1955–2060 (belief convergence, dead-end frequency, cost-overrun distributions) and evaluate RND-004/005/006/012/013/033/038/104 at full batch size, plus the AI kill-threshold sweep that sets the default AI policy and a contracting/venture scenario (B9).
- **Batch stability (WS-10):** in ≥ 600 polity-runs over 1955–2060 (D-9; e.g. 100 worlds × 6 high-fidelity AI polities (Core, D-17a) or 200 × 3 at `ai_high` = 3, WS-05 live, batch budget per WS-10 P-10-R1) with the B5 portfolio policy on the Core tranche: every WS-05 `f64` finite; ≥ 60% of non-dead-end techs with D ≤ 2040 proven by some polity by 2060; median proof date of funded Established techs within ±6 years of D [D]; no polity's dead-end spending exceeds 25% of its cumulative R&D [D].
- **Core tranche:** M2(b) tuned against tranche 1. The B1 (RND-004/006) and B2 (RND-012/013) checks are rerun on the v0.6 Core tranche (125 nodes, §6.3) before #35 freezes it; any class-mix change follows OQ-R6's order (POAM #146).
- **M2(b) B10 (v0.7, POAM #332):** `requirements.py` and `contractors.py`; synthetic program-shaped fixtures V1 ATF-like, V2 fixed-price shortfall, V3 requirements creep, V4 quantity spiral (pass bands in `prototypes/rnd/PLAN.md` and the design doc §16); RND-126 and the tuning of §4.6.3 item 7, the §4.5.3 margin term, the §4.8.5 draws and the §4.13.4 value weights. Runs after B3 and B8.
- **M2(b) B11 (v0.8, POAM #301):** variant fixtures V7 Burke-like, V8 F-15-like, V9 export downgrade (pass bands in `prototypes/rnd/PLAN.md` and `docs/proposals/P-05-R3-R7_design_variants.md` §8); RND-136 and the tuning of χ_min, the √χ schedule and the option multipliers. Runs with B10.
- **Hull fidelity (v0.8, POAM #338):** `prototypes/rnd/hull_fidelity.py` builds the §4.6.8 fixture drafts from the #35/#202 content and reports RND-137 coverage and RND-138 bands per hull; the Rust tests `rnd_137_*` and `rnd_138_*` replay the same fixtures. Runs once #35 and #202 exist, and again whenever Core hull or component content changes.
- **M2(b) part 1 (exists):** `python prototypes/rnd/report.py` reproduces B1, B2-lite and B3 and writes `RESULTS.md`; `pytest` in `prototypes/rnd/` runs the requirement-named tests.

## 8. Edits to other documents

Outbound edits. Full text of the v0.4.2 rows is in the annex (§K); statuses as of v0.7 (ledger `docs/proposals.md`).

| ID | To | Summary | Status |
|---|---|---|---|
| P-02a | WS-02 §3.2, §5 | Subject ranges per subsystem in a fixed order; macro polities may omit a range. The deposit range in that order is WS-08c's (P-05-S1) | applied (WS-02 v1.3) |
| P-02b | WS-02 §3.2, §5 | Second range `rnd.repeatable`, level-bound, I1 post-observation hook | applied (WS-02 v1.4) |
| P-02c | WS-02 §5 | Memory mix: tech beliefs ≈ 0.49 MB | applied (WS-02 v1.4) |
| P-03a–d | WS-03 | `M_s` relative to world mean; lines pay min(appropriation, demand); skill-bias index; contractor flows are sector profit | applied (WS-03 v0.5) |
| P-04a | WS-04 | `gate_orders` covers the acquisition and export orders; export-openness row | applied (WS-04 v0.5) |
| P-06a | WS-06 | `espionage_yield`, export tiers, `intel_q`, AI offers and responses | applied (WS-06 v0.2, with AI contract choice delegated back as P-05-D1) |
| P-11a | WS-11 | Unit aggregates from `DesignStats.achieved`; deliveries; non-personnel O&S | applied (WS-11 v0.4) |
| P-11b | WS-11 | Rotary units as squadrons or flights; basing flags | applied (WS-11 v0.4) |
| P-SAL | salvo note §8 | `DesignStats` names source the salvo unit inputs | applied (WS-07 v1.0 §3, salvo note v0.4) |
| P-07a | WS-07 | Rotary and ground-effect target classes | applied (closed by WS-07 v1.0, P-05-C1) |
| P-08b | WS-08b §8 | Mark P-05a/b accepted with the §3.7 forms | applied (WS-08b v0.5 §8 status line) |
| P-08c | WS-08b | `cap.skyhook`; WS-08b owns the lift effect | applied (WS-08b v0.5) |
| P-CON | ConOps §6 | R&D row text | applied (ConOps v0.6) |
| **P-02-T1** | WS-02 (with P-02-R4) | Register the `rnd.*` notification kinds of §3.11 (23 kinds, 2 of them Full) in the notification contract; severity info/warning/critical or WS-02's enum; suggested interrupt defaults marked ● | proposed (v0.5) |
| **P-11-T1** | WS-11 | (a) P-05f: `GroundStats.firepower` is per weapon class in the design, so the template role `weapon` share drops out: o[w] = Σ auth × firepower[w] (restate FRC-019); (b) WS-11's Core force templates (#130, OQ-8) use only the 26 Core hulls of §6.3; (c) second-hand deliveries carry `age_months` (Full); (d) `crew_by_class` uses WS-11 `ClassIdx`; (e) ship lines name their Shipyard base in `Procure.site`; the yard limit is Full on both sides | proposed (v0.5) |
| **P-08b-T1** | WS-08b | #93 answered: `cap.skyhook` confirmed; c_LEO = `unit_cost_ref` / `payload_leo`, both > 0 for every launch vehicle (RND-059); the skyhook line is Full content. Core content grants only `cap.isru` among the P-05a flags: if a WS-08b or WS-08c Core row needs another (`cap.offshore`, `cap.observatory.*`, `cap.lander`, …), say which and WS-05 adds its line to the Core tranche. Launch-vehicle deliveries go to `Procure.destination`. **v0.6:** both halves answered on the WS-05 side. WS-08c's flags come from P-05-K1; WS-08b's Core rows (WLD-052–073, 093–099) name only `cap.aerocapture`, now granted by `spc.reentry.g2` (§6.3); `cap.lander` is not needed in Core. WS-08b closes #93 and the row | proposed (v0.5; WS-05 side complete v0.6) |
| **P-02-T2** | WS-02 (kind index) | v0.7: register 6 more `rnd.*` kinds from §3.11: `rnd.requirement_drafted`, `rnd.proposals_received`, `rnd.no_bid`, `rnd.requirement_at_risk`, `rnd.requirement_missed` (Core), `rnd.multiyear_liability` (Full). WS-05 now has 29 kinds, 3 of them Full. v0.8 adds no kinds | proposed (v0.7; WS-02 v1.6 ran without it, owner row #335) |
| P-06-R5 · P-09-R2 · P-11-R2 | WS-06 · WS-09 · WS-11 | Companions of P-05-R2, issued by WS-01 (`docs/design/P-05-R2-capability-requirements.md` §13): the requirement-path AI rule (§4.13.8); the requirement editor and proposal comparison, KPP ticks on plates and cards, and display units (km/h stored; knots at sea, Mach for air, OQ-R8); `carrier_capable` / `no_runway` basing and `role_demand(view, hull)` for staff drafts | proposed (WS-01, 2026-12-04); WS-06 v0.4 and WS-11 v0.6 ran without them: owner rows #333 (P-06-R5), #334 (P-11-R2); P-09-R2 rides with WS-09 v0.3 |
| **P-09-T1** | WS-09 | v0.8 orders on the Design bureau and Procurement desks: hull options and sibling hull in the design/revision editor, with χ and the revision effort and months shown before ordering (§4.6.3 item 5, §4.6.7); the `ReviseDesign` requirement choice (inherit, another, none; §4.13.6); `Variant` in the acquisition request with the seller's price P and the adoption note (§4.8.2a); licensee revision and the re-export refusal naming the licensor (§4.8.2b). Fold into P-09-R2's Design bureau work | proposed (v0.8, #337) |

**Inbound, closed in v0.5:** P-05-C2 (WS-07), P-05c, P-05d, P-05e, P-05f, P-05g (WS-11), P-05-D1 (WS-06), P-05-A1 (WS-02) applied; P-05a, P-05b (WS-08b) applied (§3.7); P-05-C1 applied in v0.4.2. Changes made while applying: P-05c's behavior is Full (annex §E); P-05d keeps a separate delivery `destination` beside `site` (launch sites and constellation units are not WS-11 bases) and its yard limit is Full (annex §I); P-05e's `yard` flag means the design can host refits, as WS-11 defines; P-05-D1 omits the `ReverseEngineer` branch in Core.

**Inbound, closed in v0.8 (text):** P-05-S2 (WS-08b) applied in §3.7 and the §6.3 flag table; P-05-A2 (WS-02) answered: both kinds stay Critical (§3.11). P-06a, P-11a, P-11b set to applied (#295).

**Inbound, closed in v0.8:** P-05-R3 (accepted; RND-130), P-05-R4 (accepted; OQ-R13: siblings only among §6.3 Core hulls; RND-131, RND-132), P-05-R5 (accepted with changes: request-only in Core, state bureaus run it as `Arsenal` with the seller government bearing the overrun, refused with no executor; OQ-R14 seller adopts freely, `exclusivity_months` Full; RND-133), P-05-R6 (accepted; χ_cum as Π(1 − χ_k), equal to the proposal for one revision; RND-134), P-05-R7 (accepted with one change: a buyer-attached requirement on a `Variant` is Full; RND-135); B11 batch row RND-136. All from WS-01 (`docs/proposals/P-05-R3-R7_design_variants.md`).

**Inbound, closed in v0.7:** P-05-R2 (WS-01) applied as §4.13 and RND-110–127, with one change: multiyear commitments moved to Full (annex §Q), the first item of its §14 trim order. Its §18 questions are answered in §9 (OQ-R7–R11).

**Inbound, closed in v0.6:** P-05-K1 (WS-08c) applied with the flag table of §6.3 and `cap.aerocapture` added for WS-08b; P-05-D2 (WS-06) applied (§3.5, RND-108; values in `ai.ron`); P-05-U1 (WS-09) applied (§3.10, RND-055); P-05-U2 (WS-09) applied (annex §F); P-05-S1 (WS-08b) applied, text only (§3.7, P-02a row); P-05-R1 (WS-01, D-17a) applied, text only (header, RND-012, §7). M2(b) S-11 and S-13 applied per Sean (#193 S7): §4.4, §4.5.1, RND-026, RND-030.

## 9. Open questions

OQ-R1–R6 are closed; their resolutions are in the annex (§L). v0.5 and v0.6 open none. v0.7 opens and closes OQ-R7–R11 (P-05-R2 §18, all five; none left open for v0.8). v0.8 opens and closes OQ-R12–R14 (P-05-R3–R7 §10):

| OQ | Question | Resolution (v0.7) |
|---|---|---|
| OQ-R7 | GDP for the industrial-base index at contractor creation | Contractors are created at worldgen, so IB reads the setting start state (ADR-0003): start GDP and defense and space sector capacity, the same values WS-03 initializes `Aggregates` from. It is sim-side truth, not a decide-stage read, and needs no new WS-03 output, so no P-03 row |
| OQ-R8 | Speed units | One global unit: `speed` and `cruise_speed` in km/h, `range` and `combat_radius` in km [D]. WS-07 compares `speed` across units (WS-07 §4, "fast enough"), which needs one unit. Display units (knots at sea, Mach for air at 1,062 km/h, the standard-atmosphere speed of sound at 11 km [R]) are WS-09's (P-09-R2) |
| OQ-R9 | Requirements on revisions | `ReviseDesign` carries and re-verifies its base design's requirement by default (§4.13.6); a sole-source base has none |
| OQ-R10 | Rivals for staff thresholds | Polities with aff < 0; all foreign polities if none (§4.13.2) |
| OQ-R11 | Bid cap | Kept at 3, highest competence first; it binds only for setting rows with more than 3 contractors in a domain |
| OQ-R12 | χ_min and the √χ schedule | Kept as placeholders [D] (χ_min 0.10, months floor 0.25); B11 tunes them against V7/V8 (#301) |
| OQ-R13 | Sibling list | Restricted to §6.3 Core hulls; the six pairs of §4.6.7. Full hulls get siblings with their content (annex §J) |
| OQ-R14 | Buyer veto on adoption | None in Core: the seller adopts freely. A Full `exclusivity_months` on the `Variant` is the fix if it reads wrong in play (annex §Q) |

## 10. Sources

Sources used only by Full text (NAFCOM, U-2) are in the annex (§O). v0.7 sources (requirements): the design doc §15; the ones the main text cites are:

- AcqNotes, "Key Performance Parameter" and "Key System Attribute": threshold, objective and the trade space; KSAs with threshold and objective. https://acqnotes.com/acqnote/acquisitions/key-perfrormance-parameter , https://acqnotes.com/?p=3848 [V]
- AcqNotes, "Sustainment KPP": mandatory; availability with reliability, maintainability and ownership-cost KSAs. https://acqnotes.com/acqnote/acquisitions/sustainment-key-performance-parameter [V]
- GAO-06-991T highlights: F-22 750 → 183 aircraft, total investment per aircraft $149M → $342M; multiyear savings ≈ $225M (2.7%), cancellation costs up to $201M. https://www.gao.gov/assets/gao-06-991t-highlights.pdf [V]
- Wikipedia, "Advanced Tactical Fighter": weight goal 50,000 → 60,000 lb; $35M flyaway for 750. https://en.wikipedia.org/wiki/Advanced_Tactical_Fighter [V, secondary]
- FAS, "Joint Strike Fighter": carrier operations drive most CV-variant differences. https://man.fas.org/dod-101/sys/ac/jsf.htm [V]

- GAO-06-391, *Defense Acquisitions: Assessments of Selected Major Weapon Programs* (2006): RDT&E cost growth 34.9% (immature technology at start) vs. 4.8% (mature). https://www.gao.gov/assets/gao-06-391.pdf [V]
- GAO-07-406SP (2007): 32.3% vs. 2.6%; fully mature technologies in 16% of systems at development start. https://www.gao.gov/assets/a258435.html [V]
- GAO-08-467SP (2008): 63% of programs changed requirements after development start; average delays in initial capability of 16–21 months. https://www.gao.gov/assets/a274174.html [V]
- RAND (1971), DTIC AD0730921: typical programs ≈ 40% cost growth, ≈ 15% schedule slip, performance deviating 30–40% from specification. https://apps.dtic.mil/sti/pdfs/AD0730921.pdf [V: search excerpt]
- RAND RB236: completed programs grew ≈ 46% over the Milestone B estimate. https://www.rand.org/pubs/research_briefs/RB236.html [V]
- Defense ARJ Vol. 32 No. 1 (2025): ACAT I lognormal fit (via m1-findings §3.2; see OQ-R3). https://online.flippingbook.com/view/638780396/47 [V via m1-findings]
- Elshaw et al., *A New Learning Curve for DoD Acquisition Programs: How to Account for the "Flattening Effect"*, AFIT-AM-20-161 / SYM-AM-21-112: Boone's diminishing-rate curve fits 169 DoD end items better. https://www.dair.nps.edu/bitstream/123456789/4419/1/SYM-AM-21-112.pdf [V]
- Moore (2015), AFIT thesis: Wright cumulative-average model as DoD standard (via m1-findings §3.3). https://apps.dtic.mil/sti/pdfs/ADA616177.pdf [V via m1-findings]
- AFIT AD1016823: steeper learning slope after configuration changes (via m1-findings §3.3). https://apps.dtic.mil/sti/tr/pdf/AD1016823.pdf [V via m1-findings]
- Terra Invicta wiki and DD #10; War Footing Dev Blog #4 (via m1-findings §3.1, §3.4) [V via m1-findings]
- KC-46: $4.9B fixed-price development ceiling, more than $7B absorbed by Boeing; non-fixed-price margins typically 5–12%. https://breakingdefense.com/2026/01/boeing-runs-up-fresh-565m-loss-on-kc-46-tanker/; https://news.yahoo.com/cautionary-tale-boeing-won-us-110000005.html [V]
- EVM CPI method, CPI stability after 20% complete (Christensen) [R]; Breguet, Tsiolkovsky, Admiralty coefficient [R: textbook]; Boeing 367-80, Northrop N-156/F-5, Lockheed 1971 loan guarantee, Rolls-Royce RB211 1971, U.S. Military Assistance Program [R]
