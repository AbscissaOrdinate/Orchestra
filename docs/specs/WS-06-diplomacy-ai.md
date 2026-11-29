# WS-06 — Diplomacy, Intelligence & AI
Status: Draft v0.2 · Parent: ConOps §3 (AI polities, diplomacy rows), §5 (P-1, P-2, P-3, P-4, P-6, P-7, P-8), §6 (diplomacy & AI, intelligence, strategic forces, ISR rows), SYS-002, SYS-004, SYS-006, SYS-007, SYS-008 · Depends on: WS-02 v1.4, WS-03 Draft v0.7, WS-04 Draft v0.5, WS-05 Draft v0.4.2, WS-07 Approved v1.0.1, WS-08a Draft v0.4, WS-08b Draft v0.5, WS-11 Draft v0.4 · Last updated: 2026-11-29

Tags: **[V]** verified (source linked, or computed and reproducible) · **[R]** recalled, not checked · **[D]** design choice (to be tuned in the M2(g) prototype, `prototypes/ai/PLAN.md`).
**v0.2 changes (Sean's decisions on OQ-D2 and OQ-D3, 2026-11-29):**
- **War aims are typed (§4.6.1).** Besides regions they can be resources (extraction rights over deposits), alignment (neutralize, join a bloc, puppet), regime change (impose a regime, or liberate a client by restoring its prior one) and annexation. Divisible aims can be partly conceded; regime change and annexation can't, so Fearon's indivisibility now matters.
- **Regime change and puppets (§4.7.8).** There's a contract with WS-04: WS-06 publishes `regime_changes` and WS-04 applies them as forced reforms with a collaborator coalition and a counterswing window (P-04-D4). A puppet keeps its constitution but signs a locked `Suzerainty` bundle. A forced bloc entry is a locked bloc treaty.
- **Annexation is possible but very hard (§4.7.9).** You need full occupation for 12 months (24 months to impose it without acceptance), and it costs heavily in reputation, relations and unrest. There's an easier **unification** path when the annexer claims the target's capital region. In DATE that covers Olvana ↔ Republic of Olvana, North ↔ South Torbia and Westmark ↔ Bothnia, plus Sunda Baru → Patani Baru once WS-08a adds the claim (P-08a-D2). Absorbed polities die (P-02-D3, P-03-D4, P-11-D1).
- New DIP-063–069, DIP-105; DIP-052 and DIP-057 revised; OQ-D2 and OQ-D3 closed; OQ-D7 and OQ-D8 added. Snapshot: the budget can be raised if needed (Sean); v0.2 adds ≈ 2 KB.

Note on inputs: `docs/research/m1-findings.md` has no bargaining-model or reputation notes; its only WS-06 material is the Victoria 3 lobby precedent (§2.1). The anchors here were sourced for this spec (§10).

---

## 0. Design intent

WS-06 is the layer that makes the world move. It is thin on purpose: few state variables, simple rules, and most decisions delegated to the subsystems that own the orders. It has to do three things well:

1. **War comes from beliefs, not truth.** Wars start when two sides are jointly optimistic about fighting, or fear a shift in power, and end when fighting has taught them enough to agree (Fearon's bargaining model, §2.1 D3). Every input is the deciding polity's belief (P-2), so intelligence and secrecy change outcomes.
2. **Commitments are only as good as reputation.** Treaties are clause objects. Obligations can be broken, breaches are detected with error, and a public reputation sets what others expect of an ally.
3. **AI polities act through the same orders as the player**, built by one strategic layer that sets goals and by each subsystem's own policy rules that turn goals into orders.

## 1. Purpose & scope

**In scope (MVP):** pairwise relations (affinity, alignment, threat), spheres and the trade access matrix; treaties as clause objects, including overlapping alliances of three kinds; compliance monitoring with probabilistic detection and a repeated-game reputation; intelligence (public baseline, collection effort, espionage, counterintelligence) as `Observation` generators on other subsystems' subjects; crises, war declaration, alliance joining, surprise, war assessment, war termination, peace terms and runtime ownership; escalation to nuclear use; the AI framework (archetype × strength tier strategy, delegated subsystem policies) producing every D2 order; the macro-tier reduced form; whole-polity tier promotion.

**Out of scope:** covert operations beyond espionage (subversion, sabotage, coups abroad; regime change happens only through war or crisis, §4.7.8); leaders and personalities; detailed trade negotiation (tariff schedules are WS-03's); international organizations beyond a lender-of-last-resort stub; restoring an absorbed polity (OQ-D7); civil war.

## 2. Decisions

| # | Decision | Recommendation |
|---|---|---|
| 1 | AI architecture | **Hybrid.** WS-06 computes a per-polity `Strategy` (goals, threat list, posture, budget and domain priorities, treaty constraints) and makes every diplomatic decision. Each subsystem owns an `AiPolicy` function that turns `Strategy` + its own view into its own orders. One fixed, hand-written policy list; no trait objects (§3.7) |
| 2 | Treaty schema | **A treaty is a list of typed clauses.** *Permission* clauses (basing, transit, access, survey, extraction rights) are read by other subsystems' order validation and can't be violated. *Obligation* clauses (defense, arms limits, test ban, demilitarization …) are never enforced by order rejection: they are monitored, breaches are detected probabilistically through beliefs, and detection moves reputation (§4.3–4.4) |
| 3 | Bargaining model | **Fearon-style crisis bargaining on beliefs.** p (win probability) from the believed potential index, refined by WS-07 `forecast` on as-seen views; costs in GDP-years including believed nuclear deterrence; a three-step crisis protocol (demand → response → war or back down) that reveals information; a preventive-war term for shifting power; war ends when updated beliefs open a bargaining range (§4.6–4.7) |
| 4 | Intel collection | **One form for all subjects:** quality Q_ij = (effort / target reference)^½ × (1 − CI_j), noise σ = σ₀/√(1 + Q), the same shape as WS-11 ISR. Public baseline for everyone; effort-driven collection and standing espionage operations on top (§4.5) |
| 5 | Archetypes and tiers | **Six content archetypes × four strength tiers** weighting six goals. Macro polities run the same relation dynamics and decision formulas on stored noisy estimates, quarterly and only for a handful of dyads (§4.9–4.10) |

### 2.1 Options and trade-offs (condensed)

**D1 — AI architecture.** (a) A central utility AI that issues every order needs WS-06 to know every subsystem's order semantics and validity rules, which duplicates five specs (P-8 says avoid parallel models). (b) Fully independent subsystem AIs can't coordinate: the budget wouldn't know a war is coming, and forces wouldn't know which neighbor is the threat. (c) Hybrid: WS-06 owns *intent* (who is a threat, how much to spend on defense, which domains, what not to do because of treaties), each subsystem owns *execution*. → (c). The interface is one struct, so a subsystem's rules can be replaced without touching WS-06. The player could later delegate any subsystem to the same policy (post-MVP; OQ-D5).

**D2 — Treaty schema.** (a) Fixed treaty types (alliance, NAP, arms control) are simple but can't express overlaps (a defense pact that also grants basing). (b) Clause lists compose. (c) Scripted treaties are out of scope. → (b). The permission/obligation split is the key simplification: a permission is a capability check (no clause → order rejected), so it never needs monitoring; an obligation is a promise, so it can be broken, which is where detection and reputation matter. Enforcing obligations by order rejection would remove the interesting choice (cheat or comply) and make detection pointless.

**D3 — Bargaining.** (a) A war-weariness/opinion threshold (Paradox-style) is legible but explains nothing. (b) Full game-theoretic equilibrium solving is too costly and brittle. (c) Fearon's three mechanisms as rules: private information (beliefs differ, so both can be optimistic), commitment problems (shifting power), and indivisibility (skipped: regions are discrete but bundles are divisible enough) [V: [Fearon 1995](https://www.cambridge.org/core/journals/international-organization/article/abs/rationalist-explanations-for-war/E3B716A4034C11ECF8CE8732BC2F80DD)]. Powell's account of prolonged war as a commitment problem [V: [Powell 2006](https://pages.ucsd.edu/~bslantchev/courses/pdf/powell-io2006.pdf)] backs the preventive term. → (c), because it gives the right causal levers: better intelligence and crisis signaling reduce war; secrecy and rapid growth increase it.

**D4 — Intel.** (a) Per-subsystem intel models multiply mechanics. (b) One quality scalar per observer–target pair, mapped to noise by one formula, reused for HUMINT, espionage hazard, WS-05 `intel_q` and compliance detection. → (b), matching WS-11's ISR form so the two sources pool naturally in I1.

**D5 — Archetypes.** (a) Per-polity hand-tuned AIs don't scale to 47 polities or new settings (P-6, SYS-007). (b) Content archetypes with goal weights, assigned by a content rule table from start-state fields and overridable per setting. → (b). Strength tier changes reach and weights, not the formulas, so a polity that grows changes behavior without a new archetype.

## 3. Interfaces

### 3.1 Stage placement (WS-02 §3.3)

| Stage | WS-06 function | Writes | Reads (stage-start unless noted) |
|---|---|---|---|
| D2 AiDecide | `ai::decide(view) -> Vec<Order>` per AI polity: strategy refresh, then the §3.7 policy list | `orders` queue | `PolityView` only (ARC-012) |
| R1 ApplyOrders | `dip::apply_order` for WS-06 variants (§3.3) | `dip` | all; WS-04 `gate_orders` for `DeclareWar` (P-04-D3) |
| R6 External | `dip::update` (§4.1–4.8 mechanics: relations, reputation, compliance evidence, intel, espionage, war accounting, independence) | `dip`; `Observation`s; events | R5b-committed `force`, `gov`, `econ`; `engagements` of the **previous** tick (this tick's are written by WS-07 in the same stage) |
| R6b | none; WS-07 `apply_control` reads `dip.settlements` and `dip.transfers` | — | — |

Rules: **WS-06 makes no AI decision outside D2, and starts no war in R6** (DIP-005). Alliance cascades are `JoinWar` orders issued in D2 of the next tick, so they fight from tick t + 1, which is WS-07's R6-started timing without an R6 decision. `dip.settlements` and `dip.transfers` hold this tick's entries: R1 replaces them, R6 appends, and WS-07 reads them at R6b stage start (WS-07 §3.5, CBT-063).

### 3.2 `dip` block (world-level, like `control`; P-02-D1)

```rust
pub struct DipState {
    // relations (n = polity count; row-major [i][j], i's attitude to j)
    pub aff: Vec<f64>,                    // affinity ∈ [−1, 1]; published as alignment (§4.1); Lazy breakdown
    pub memory: Vec<f64>,                 // slow event memory M_ij (§4.1.2)
    pub trade_policy: Vec<TradeLevel>,    // j's policy toward i (directed): Open | Restricted | Sanctioned | Embargo
    pub owner: Vec<Option<PolityId>>,     // runtime ownership per region; tick 0 = WS-08a ownership.ron; sea = None
    pub claims: Vec<Claim>,               // tick 0 = WS-08a claims.ron; grows with lost regions (§4.7.6)
    pub treaties: Vec<Treaty>, pub proposals: Vec<TreatyProposal>,
    pub crises: Vec<Crisis>, pub wars: Vec<War>, pub peace_offers: Vec<PeaceOffer>,
    pub settlements: Vec<(RegionId, PolityId)>, pub transfers: Vec<(RegionId, PolityId)>,   // this tick
    pub regime_changes: Vec<RegimeChange>,          // this tick; read by WS-04 in R5 (P-04-D4)
    pub absorbed: Vec<(PolityId, PolityId)>,        // this tick: (absorbed, by); R7 sets alive = false (P-02-D3)
    pub rep: Vec<Reputation>,             // per polity: kept, broken, ρ (Tracked)
    pub intel: Vec<IntelState>,           // per polity: priority weights, espionage ops, Q row (Tracked, HF)
    pub strategy: Vec<Option<Strategy>>,  // per AI polity (§3.7)
    pub tier: Vec<StrengthTier>, pub archetype: Vec<ArchetypeIdx>,
    pub macro_est: Vec<[f32; 2]>,         // per (macro observer, target): (Î, Ĉ) noisy estimates (§4.10)
    pub centrality: Vec<(f64, u16)>,      // promotion score and months held (§4.11)
    pub taboo: f64,                       // nuclear taboo T ∈ [0, 1] (§4.8)
}
pub struct War { pub id: WarId, pub sides: [Vec<PolityId>; 2], pub started: Tick, pub surprise: bool,
                 pub aims: [Vec<WarAim>; 2], pub leader: [PolityId; 2], pub cause: WarCause,
                 pub months: u16, pub loss12: [f64; 2], pub quiet_months: u16, pub escalation: u8 }
pub enum WarCause { Demand(CrisisId), Surprise, Independence, CasusBelli(TreatyId) }
pub enum WarAim {                                        // §4.6.1
    Regions(Vec<RegionId>),                              // never the target's capital (that is Annex)
    Resources(Vec<DepositId>),                           // ExtractionRights to the aimer (Earth or off-Earth)
    Align(AlignLevel),                                   // Neutralize < Bloc < Puppet (a ladder)
    Regime(RegimeAim),                                   // Impose { preset } | Liberate { client }
    Annex,                                               // the whole target polity (§4.7.9)
    Defend,                                              // status quo (defenders, casus foederis joiners)
}
pub struct Treaty { pub id: TreatyId, pub name: String, pub kind: TreatyKind, pub parties: Vec<PolityId>,
                    pub clauses: Vec<Clause>, pub signed: Tick, pub expires: Option<Tick>,
                    pub notice_months: u16, pub locked_until: Option<Tick>,   // imposed treaties (§4.7.8)
                    pub status: TreatyStatus /* Active | Notice { ends } | Lapsed */ }
pub struct RegimeChange { pub polity: PolityId, pub kind: RegimeChangeKind /* Impose { preset } | Restore */, pub by: PolityId }
pub enum TreatyKind { Alliance(AllianceKind /* WS-08a: Defense | Bloc | Association */), Bilateral, Peace, Arms, Space }
```

`War` carries WS-07's four fields (`id`, `sides`, `started`, `surprise`) exactly; the rest is WS-06's own. Memory ≈ 0.10 MB at 47 polities (aff, memory, trade policy ≈ 38 KB; `macro_est` ≈ 18 KB; treaties, wars, crises, strategies ≈ 50 KB) [D: arithmetic]; pair-level breakdowns are `Lazy`, rebuilt by one-tick replay (WS-02 §3.5), so they add no snapshot size.

### 3.3 Orders (WS-06 variants of `OrderKind`)

| Order | Effect (R1) | Rejected (event) when |
|---|---|---|
| `IssueDemand { target, aims: Vec<WarAim>, deadline }` | Opens a crisis; public `CrisisOpened` | A `Regions` region not owned by target or not claimed by the issuer; a `Resources` deposit not held by target; `Annex` (never demanded, §4.7.9); `Liberate` of a client the target doesn't patronize; open crisis between the pair; at war with target |
| `RespondDemand { crisis, concede: Vec<WarAim> }` | Target's answer: everything = accept; a subset of regions or deposits, or a lower `Align` rung, = counter-offer; empty = reject | Not the target; an aim not demanded (or above the demanded rung); crisis closed |
| `ResolveCrisis { crisis, action: Accept \| BackDown }` | Challenger closes the crisis: `Accept` signs a `Peace`-kind treaty carrying the conceded aims' terms (§4.7.5); `BackDown` closes it | Not the challenger. Deadline passed with no order: automatic `BackDown` |
| `DeclareWar { target, aims, surprise }` | Creates a `War`; fights this tick (CBT-020); §4.7.3 surprise rule; WS-04 gate (P-04-D3) | Already at war with target; gate blocked; an aim invalid as for `IssueDemand` (`Annex` is allowed as an aim) |
| `JoinWar { war, side }` / `LeaveWar { war }` | Adds the polity to a side (fights this tick) / separate white peace for a joiner | Joining both sides; a principal leaving |
| `OfferPeace { war, terms: PeaceTerms }` / `RespondPeace { offer, accept }` | Offer by a side leader (lapses after 3 ticks); acceptance applies §4.7.5 | Not a side leader; terms cede a capital outside `Annex`; `Annex` before its §4.7.9 condition holds |
| `ProposeTreaty { draft }` / `RespondTreaty { proposal, accept }` | Treaty enters force when every party has accepted; proposals lapse after 6 ticks | Clause references unknown entity; party not alive; permission clause granted by a non-host |
| `WithdrawTreaty { treaty }` | Status `Notice`; lapses after `notice_months` (content per kind) | Not a party |
| `SetTradePolicy { target, level }` | Sets `trade_policy` | — |
| `SetIntelPriority { weights }` / `SetEspionage { target, scope: Option<EspScope> }` | §4.5 | Weight < 0; scope requires a range the issuer omits |
| `SetStrategy { strategy }` | Stores the polity's `Strategy` (AI cache, §3.7) | — |

Other subsystems' orders that WS-06's own policy emits: WS-05 `SetExportPolicy`, `OfferAcquisition`, `RespondOffer` (P-06a); WS-11 `NuclearRelease` (§4.8) and, for force-promoted macro polities, `Deploy` (§4.10.2); WS-03 `DrawBailout` is WS-03's own policy. WS-02 `SetTier` (§4.11).

### 3.4 Outputs to other subsystems

| To | Item | Form |
|---|---|---|
| WS-02/07/11 | `wars(world) -> Vec<&War>` (active), `hostile(world, i, j) -> bool`, `hostility_set(world, i) -> Vec<PolityId>` | pure; stage start |
| WS-07, WS-11, WS-08b, WS-09 | `owner(world, r) -> Option<PolityId>` (runtime ownership); `settlements`, `transfers` | pure; §4.7.5 |
| WS-11, WS-08b | `has_clause(world, host, guest, ClauseKind) -> Option<&Clause>` for `Basing`, `Transit`, `Access`, `SurveyAccess`; `extraction_rights(world, deposit) -> Option<PolityId>` | pure |
| WS-03 | `access(world, i, j) -> f64` (a_ij); `bailout_offer(world, i) -> Option<BailoutOffer>`; `sphere_anchor(world, i) -> Option<PolityId>`; `macro_posture(world, i)` for macro `def_share`; reparations flows (P-03-D1) | pure; previous tick |
| WS-04 | `alignment(world, i, j)`, `threat(world, i, j)`, `war_burden(world, i)`, `war_started_tick(world, i)`, `patron_support(world, i)` (P-04-D1); `regime_changes` and `absorbed` (this tick, P-04-D4, P-04-D5) | pure; previous tick (WS-04 R5 reads stage start), except this-tick lists |
| WS-05 | export tiers via `SetExportPolicy`; `intel_q(world, i, j) = Q_ij` (§4.5.2); espionage calls to `rnd::espionage_yield` | §4.5 |
| All AI policies | `Strategy` (§3.7) | in memory in D2; stored via `SetStrategy` |
| UI | treaties, crises, wars, reputation, access, relations with breakdowns; `AiDecision` events (§4.12) | — |

### 3.5 Inputs consumed

| From | Item | Used in |
|---|---|---|
| WS-02 | `PolityView`; `Aggregates` public subset (P-02-D2) | everything in D2 |
| WS-03 | public credit rating, RER, trade dependence by partner `dep_ij`, FX reserves in months of imports, `internal_security` and `intelligence` paid amounts (P-03-D1), GDP | §4.1, §4.2, §4.5 |
| WS-04 | `GovSummary` (institutions, ethics center, regime age, crisis flags; `elected_executive`), `lobbies (j, Π_j)`, `public_noise_sigma`, truth L, R, Σ (for observations only), `IndependenceDeclared`, coup and revolution events | §4.1, §4.5, §4.9 |
| WS-05 | `DesignFielded`, `ArmsDeal`, `LicenseGranted`, `DeliveryHalted`, `ContractorDistress`, `rnd::espionage_yield`, `market_quotes`, `believed_stats` | §4.1, §4.5, §4.9 |
| WS-07 | `forecast` (pure), `controller(world, r)`, `RegionControlChanged`, `engagements` (losses, previous tick in R6) | §4.6, §4.7 |
| WS-08a | `alliances.ron` (tick-0 treaties), `claims.ron`, `subjects.ron`, `stance`, chokepoints, region graph | §4.1–4.3, §5 |
| WS-08b | discovery events, facility ownership, launches (public) | §4.3 |
| WS-11 | `potential`, `matchup_odds`, `deterrence`/`believed_deterrence`, `combat_view_as_seen`, `isr_coverage`, `force_intel_truth` (P-11-D1), public `MobilizationDeclared`, `NuclearTest`, `NuclearUse`, `UnitDeployed`, `BaseOpened` | §4.5–4.8 |

### 3.6 Belief subjects (P-02-D1)

Two new WS-02 subject ranges, after `force.intel`, both **omitted by macro observers** (macro polities use `macro_est`, §4.10):

| Range | Subjects per observed polity | Scale | Truth | Sources |
|---|---|---|---|---|
| `dip.polity` | 3: legitimacy L, unrest R (Logit), net support Σ (Linear) | as listed | WS-04 `GovSummary` | public baseline, HUMINT, espionage (§4.5) |
| `dip.compliance` | 2: "violating a Strategic obligation", "violating a Presence obligation" | WS-05 §4.2.3 binary mixture (works ↔ violating) | §4.4.1 | §4.4.2 evidence |

Memory ≈ 6 HF observers × 47 × 5 × ~80 B ≈ 0.11 MB, taken from WS-02's unassigned belief reserve (≈ 1.2 MB) [D: arithmetic]. ADR-0008 already names "does polity X violate clause Y" as a logit-scale belief [V: repo `docs/adr/0008-belief-representation.md`].

### 3.7 AI framework interface (decision 1)

```rust
pub struct Strategy {
    pub stance: Stance,                       // Peace | Tension | War | Total
    pub alert: bool,                          // warning perceived (§4.7.3)
    pub threats: Vec<(PolityId, f64)>,        // top 5 by threat_ij
    pub def_share_target: f64,                // WS-03 budget rule
    pub domain_weights: [f64; 5],             // Land, Sea, Air, Space, Strategic (WS-11, WS-05)
    pub rnd_split: [f64; 3],                  // civil, defense, space (WS-05)
    pub fronts: Vec<RegionId>,                // own controlled regions adjacent to rivals or enemies
    pub war_aims: Vec<(WarId, Vec<WarAim>)>,
    pub constraints: Vec<ClauseRef>,          // obligations to honor (§4.4.4)
    pub lifted: Vec<ClauseRef>,               // obligations deliberately breached
    pub warhead_target: f64,                  // 0 = no program wanted
    pub space_priority: f64,                  // ∈ [0, 1]
    pub computed: Tick,
}
pub struct AiCtx<'a> { pub strategy: &'a Strategy, pub archetype: &'a Archetype, pub tier: StrengthTier, rng: AiRng }
pub type AiPolicy = fn(view: &PolityView, ctx: &mut AiCtx) -> Vec<OrderKind>;
pub const AI_POLICIES: &[(&str, AiPolicy)] = &[          // fixed order; owners implement their own entry
    ("dip", dip::ai_orders), ("eco", econ::ai_orders), ("gov", gov::ai_orders),
    ("rnd", rnd::ai_orders), ("frc", force::ai_orders), ("spc", space::ai_orders),
];
```

`ai::decide(view)`: if the strategy is due (every 3 ticks, staggered by `PolityId mod 3`, or on a trigger in §4.9.3), recompute it and emit `SetStrategy`; then call each policy in order with the fresh strategy in memory, wrapping every `OrderKind` in an `Order` for this polity and tick. Macro polities run only `dip` (§4.10). The player runs none.

**D2 order generation, every subsystem** (default rules in §4.9.4; each owner hosts and may refine its rule, P-03-D2, P-04-D3, P-05-D1, P-08b-D1, P-11-D1):

| Subsystem | Orders the AI emits | Strategy inputs | Cadence |
|---|---|---|---|
| WS-06 `dip` | all §3.3 orders; WS-05 `SetExportPolicy`, `OfferAcquisition`, `RespondOffer`; WS-11 `NuclearRelease`; `SetTier`; macro `Deploy` | — (it writes the strategy) | strategy cadence; responses every tick |
| WS-03 `econ` | `EnactBudget`, `AdjustTax`, `SetMonetary`, `Supplemental`, `DrawBailout`, `IndustrialConversion` | `def_share_target`, `stance`, intelligence share | budget once a year; others monthly |
| WS-04 `gov` | `FormCoalition`, `SetLaw` (conscription, nuclear posture), `SetUnity`, `SetSpoils` | `stance`, `warhead_target` | on election; quarterly |
| WS-05 `rnd` | `StartDevelopment`, `StartDesign` (`auto_design`), `Procure`, `RequestAcquisition`, `ReverseEngineer`, `SetProjectFunding`, `CancelProject` | `rnd_split`, `domain_weights`, threats | monthly, slot-driven |
| WS-11 `frc` | `RaiseUnit`, `RefitUnit`, `SetUnitStatus`, `Decommission`, `Deploy`, `Mobilize`, `SetWarheadProduction`, `BuildBase`, `Rebase`, `TransferMunitions` | `stance`, `alert`, `fronts`, `war_aims`, `domain_weights`, `warhead_target`, constraints | monthly; force plan yearly |
| WS-08b `spc` | `Launch`, `Survey`, `DevelopDeposit`, `BuildFacility` | `space_priority`, `domain_weights[Space]` | quarterly |

## 4. Model

Notation: i, j, k are polities; r a region; monthly ticks. "Believed" means from the deciding polity's beliefs (HF) or `macro_est` (macro). σ(x) is the logistic function. All constants live in `content/core/dip/params.ron` [D] unless tagged.

### 4.1 Relations

**4.1.1 Affinity.** For every ordered pair, monthly:

```
aff_ij' = aff_ij + (A*_ij − aff_ij)/τ_a,     τ_a = 24 months
A*_ij   = clamp( b_st·e^(−t/τ_s)·st_ij + b_id·(1 − 2·d_ij) + b_bl·bloc_ij + b_tr·min(1, dep_ij/0.2)
               + b_lo·Π_ij/0.3 − b_cl·claim_ij − b_th·threat_ij + b_rg·regime_ij + M_ij, −1, 1)
```

| Term | Definition | Weight [D] |
|---|---|---|
| st_ij | 1 − \|s_i − s_j\|/2, s = WS-08a `stance` ordinal (StrongWest −2 … StrongEast +2); fades with τ_s = 240 months as treaties and ideology take over | b_st 0.6 |
| d_ij | normalized distance between i's and j's public ethics centers (WS-04 `GovSummary`), ∈ [0, 1] | b_id 0.4 |
| bloc_ij | max over shared active treaties of the clause weight (MutualDefense 1, Consultation 0.7, Association 0.5), minus 1 if i and j are in alliances whose leaders have aff < −0.3 | b_bl 0.5 |
| dep_ij | i's trade share with j (WS-03) | b_tr 0.3 |
| Π_ij | WS-04 lobby pressure of i toward j (0 for macro) | b_lo 0.3 |
| claim_ij | 1 if either claims a region the other owns, or j controls a region i owns | b_cl 0.5 |
| threat_ij | §4.1.3 (previous tick) | b_th 0.4 |
| regime_ij | 1 if both have `elected_executive`, 0.5 if both are single-party, else 0 | b_rg 0.2 |

**4.1.2 Event memory.** M_ij decays with τ_m = 120 months and takes these one-off impulses [D]: j at war with i −0.8; j honored a casus foederis for i +0.4, refused −0.4; j's grant aid to i +0.05 per 0.1% of i's GDP (cap +0.3); arms deal or license from j +0.02; i alleges j's violation −0.3; j's spy exposed in i −0.15; j sanctions i −0.2 (Embargo −0.4); bailout from j +0.1; j's surprise attack on i or an ally −0.3; `NuclearUse` by j −0.5 for every observer (−0.8 if the target is i or i's ally); `PatronIntervened` by j in i's neighbor −0.1 (P-04-D1). M is clamped to [−1, 1].

**Alignment** published to WS-04 and WS-05 is aff_ij. Affinity is public [D] (diplomatic attitudes are broadly observable; OQ-D1).

**4.1.3 Threat.** threat_ij ∈ [0, 1] is i's believed threat from j:

```
h_ij      = min(1, max(0, −aff_ij) + 1[at war])
conv_ij   = h_ij · reach_ij · Î_j / (Î_i + Î_j)                Î = believed potential (WS-11 force.intel means − 1), Σ over domains
nuc_ij    = h_ij · Ĉ_ji                                         Ĉ_ji = believed_deterrence(view_i, j) (WS-11 §4.11.4)
threat_ij = max(conv_ij, nuc_ij)
reach_ij  = 1 if they share a Land or Strait edge, or j is a Superpower, or j had a public UnitDeployed within one edge of i in 12 months; 0.5 within two edges or across one sea zone; else 0.2
```

Î_i (own) is truth: a polity knows its own forces.

### 4.2 Spheres, access and lenders

**Sphere anchor** (WS-03), first rule that applies, changed only after the new candidate has held for 12 months [D]: (1) the patron of a live subject relation (WS-08a `subjects.ron`; condominium: the larger GDP); (2) the leader of the polity's `Bloc` treaty (largest potential among parties, ties by `PolityId`); (3) a Great or Superpower j with aff_ij ≥ 0.6 and Î_j ≥ 3·Î_i, highest aff·Î; (4) none.

**Access matrix** (WS-03, WS-05): a_ij = min(L(policy_ji), L(policy_ij), war_ij, bloc_ij^acc), with L: Open 1, Restricted 0.6, Sanctioned 0.3, Embargo 0; war_ij = 0 if hostile; bloc_ij^acc = 0.4 if i and j are in alliances whose leaders have aff < −0.3 (CoCom-style), else 1 [D]. A `TradePreference` clause sets a floor of 0.9 among its parties; a `JointSanction` clause caps each party's policy toward the target. WS-05's embargo test (a < 0.2, WS-05 §4.8.3) fires only at Embargo, which is the intent.

**Bailout lender** (WS-03 §3.7): `bailout_offer(i)` = the sphere anchor if aff_anchor,i ≥ 0.3 and its FX reserves ≥ 6 months of imports; else the `Fund` stub from `fund_from_year` (1956 [D]) with conditionality × 1.5; else none. WS-03 prices it (lender rate + 100 bp; the Fund's rate is the world mean policy rate [D]). A draw adds +0.05 to M_i,lender per 1% of GDP.

### 4.3 Treaties and clauses (decision 2)

**4.3.1 Clause library** (the union of the inbound proposals, §8.1). Families: P = permission, O = obligation (family for monitoring), X = executed once at signing.

| Clause | Kind | Semantics | Source |
|---|---|---|---|
| `Basing { host, guest, kinds, max_level }` | P | guest may build and keep bases of these kinds up to the level in host regions; lapse → WS-11 §4.10.3 rehoming | WS-11 P-06b |
| `Transit { host, guest }` | P | land and air passage through host regions | WS-11 P-06b |
| `Access { host, guest }` | P | allied supply and resupply at host bases and host-owned space `Resupply` facilities | WS-11 P-06b, WS-08b P-06a |
| `SurveyAccess { host, guest }` | P | WS-08b `Survey` in host regions | WS-08b P-06a |
| `ExtractionRights { holder, scope: Deposit \| Body }` | P | only the holder (or its licensees) may build extractors on the scope; overrides first-extractor (WS-08b OQ-S3) | WS-08b P-06a |
| `TradePreference` | P | a ≥ 0.9 among parties | WS-03 |
| `ExportPreference { tier }` | P | AI export tier floor among parties (§4.9.4) | WS-05 P-06a |
| `SharedDiscovery` | P | body discoveries published to parties at once (not after 12 months); survey observations shared with σ × √2 | WS-08b P-06a |
| `Patronage { patron, client, cap }` | P | patron may support the client's regime (§4.6 of WS-04 via P-04-D1), `patron_support ≤ cap` | WS-04 OQ-G12 |
| `MutualDefense { scope: Option<Vec<RegionId>> }` | O-Commitment | casus foederis when a party is attacked (it is the target of a `DeclareWar`, in scope) | ConOps §3 |
| `Consultation` | O-Commitment | no war on a party; parties' AI share threat lists (Bloc) | WS-08a `Bloc` |
| `NonAggression` | O-Commitment | no `DeclareWar` on a party | — |
| `Suzerainty { patron }` | O-Commitment | client declares no war, makes treaties only with the patron's side, joins the patron's wars (§4.7.8) | Sean (OQ-D2) |
| `Neutrality { party }` | O-Commitment | party joins no `MutualDefense` and declares no war; others don't attack it | — |
| `JointSanction { target, level }` | O-Commitment | each party's trade policy toward target ≤ level | WS-03 |
| `ArmsLimit { metric: Warheads \| Launchers \| Potential(d), cap }` | O-Strategic | quantity ≤ cap | WS-11 |
| `TestBan` | O-Strategic | no `NuclearTest` | WS-11 |
| `NonProliferation` | O-Strategic | non-holders at signing produce no warheads | WS-11 |
| `NoOrbitalWeapons` | O-Strategic | no spacecraft in `Strike` posture and no warheads assigned to spacecraft | WS-08b, WS-11 |
| `Demilitarized { regions, months }` | O-Presence | no units or bases of the parties in the regions | WS-11 |
| `Reparations { payer, payee, share_gdp, months }` | O-Commitment | WS-03 transfer (P-03-D1); arrears are public | — |
| `Cession { regions, to }` | X | ownership transfer at signing (§4.7.5) | WS-07 §3.5 |
| `Withdrawal { regions, by }` | X + O-Presence | settlement restoring owner control at signing; then `Demilitarized` for `by` for 24 months | WS-07 §3.5 |
| `Repatriation` | X | captured personnel return at signing (WS-11 OQ-F9) | WS-11 |

**Tick-0 treaties.** Each WS-08a alliance becomes an `Alliance(kind)` treaty with clauses by kind [D]: `Defense` → MutualDefense + Access + Transit; `Bloc` → MutualDefense + Consultation + TradePreference + Access + Transit; `Association` → TradePreference. Every overseas base in the start forces (WS-11 `forces_start.ron`) implies a `Basing` clause from its host, so the start state is legal. Each WS-08a subject relation becomes a `Patronage` treaty (cap 1 for ConstituentRepublic, 0.5 otherwise) plus `Access` and `Transit`. Optional extra start treaties live in `settings/<s>/treaties.ron`.

**4.3.2 Overlap.** A polity may be party to any number of treaties of any kinds; clauses are evaluated per pair. Contradictions are allowed and resolved by AI choice (a polity with defense pacts with both sides of a war must pick or refuse both; refusals are recorded, §4.4.3).

**4.3.3 Lifecycle.** Proposals need every party's acceptance within 6 ticks. Withdrawal gives notice (`notice_months` by kind: Alliance 12, Arms 6, others 3 [R: NATO Art. 13 and the ABM Treaty used one year and six months]); a withdrawal is legal and costs only ρ_kept credit (§4.4.3). A treaty lapses when its `expires` tick passes, it has fewer than 2 live parties, or the parties are at war with each other.

### 4.4 Compliance, detection and reputation

**4.4.1 Truth.** For each polity i and obligation family F ∈ {Strategic, Presence}: the violation magnitude m_iF = max over i's active F-clauses of the clause's excess: ArmsLimit (quantity − cap)/max(cap, 1); TestBan, NonProliferation, NoOrbitalWeapons 1 while the breach persists (12 months after a test); Demilitarized (Σ I_u of i's units in the regions + base levels) / (0.05·I_i,Land + 1). Violating iff m_iF > 0. Commitment-family clauses are judged on public actions (a declaration, a refusal, a trade policy), so they need no detection: the event is the evidence.

**4.4.2 Evidence (P-2).** For each HF observer j that is party to a treaty with i containing an F-clause, every tick, one draw (stream DETECT):

```
p_d     = 1 − exp(−(k0_F + k1·Q_ji + k2·c_ji) · min(m_iF, 3))   if violating
p_fp    = 0.002                                                    if not (false alarms)
p̂_d    = same formula at m = 1                                    (j's model: it doesn't know m)
hit     → binary evidence with LR = p̂_d / p_fp
no hit  → binary evidence with LR = (1 − p̂_d) / (1 − p_fp)
```

k0 = 0.02 (Strategic), 0.05 (Presence); k1 = 0.1; k2 = 0.05 [D]; c_ji is WS-11 ISR coverage (§4.14.1 there). Evidence is pushed as WS-05 §4.2.3 binary observations on `dip.compliance` subject (i, F), so the posterior is exact under j's model. A public `NuclearTest` under TestBan is LR 10⁴ to every HF observer. Prior p = 0.05 for every subject at worldgen [D].

**4.4.3 Allegation and reputation.** When j's p(i violating F) first reaches 0.9 (re-armed below 0.5), j alleges: public `ViolationAlleged { accuser, accused, family, treaties }`. False alarms are possible by design (misperception crises). Reputation is a public Beta mean [D]:

```
ρ_i = (α0 + K_i) / (α0 + β0 + K_i + B_i),    α0 = 4, β0 = 1 (prior 0.8); K, B decay with half-life 240 months
K_i += 1 per casus foederis honored; += 0.1 per active obligation treaty-year with no allegation
B_i += 1 per allegation by ≥ 2 accusers or on public evidence, 0.5 per single-accuser allegation;
       += 1 per casus foederis refused; += 2 per war declared on a NonAggression, MutualDefense or Consultation partner;
       += 1 per Reparations arrears year; += 2 per NuclearUse
```

**4.4.4 Deliberate breach.** An AI polity honors its constraints by default: its strategy lists every obligation clause as a constraint, and subsystem policies obey them (WS-11 caps warheads, never tests, keeps units out). WS-06 lifts a constraint when the believed gain exceeds the expected reputation cost: Δ_security(lift) > p̂_d,year · ΔU_rep(B + 1) · honor_a (§4.9.2) [D]. Breaches by the player are simply allowed. No order is ever rejected on treaty grounds (DIP-024).

### 4.5 Intelligence (decision 4)

**4.5.1 Quality.** For HF observer i and target j:

```
E_ij  = paid_intel_i × w_ij                      (WS-03 `intelligence` line, real RC, P-03-D1; w from SetIntelPriority, Σ w = 1)
CI_j  = 0.8 · (1 − exp(−(is_j / GDP_j) / 0.01)) · (0.6 + 0.4·o_j)     o_j = (1 + p_Opp,j)/2, WS-04 Oppression axis
Q_ij  = (E_ij / (10⁻⁴ · GDP_j))^½ · (1 − CI_j)
```

So spending 0.01% of the target's GDP gives Q = 1 before counterintelligence [D]. Q and CI are `Tracked` for HF polities.

**4.5.2 Observations** (R6, stream HUMINT/PUBLIC, value drawn on the subject's scale around truth):

| Source | Subjects of j | Noise σ (on the subject's scale) | Cadence |
|---|---|---|---|
| Public baseline (every HF observer, every target) | `dip.polity` | WS-04 `public_noise_sigma_j` (Logit); × 2 on Σ | every 3 ticks, staggered by target |
| Public baseline | `force.intel` (6) | 0.6 + 0.6·o_j (Log) | every 3 ticks |
| Collection (w_ij > 0) | `dip.polity`, `force.intel` | σ_pub / √(1 + Q_ij) | every 3 ticks |
| Collection | `eco.structural` (6) | 0.5 / √(1 + Q_ij) | every 12 ticks |
| Crisis signaling (both sides of an open crisis or war) | `force.intel` | 0.4 | monthly |

Truth comes from WS-04 (`GovSummary`), WS-11 `force_intel_truth(world, j)` (P-11-D1) and WS-03 `structural_truth` (P-03-D1). WS-05 `intel_q` for observer i of a design fielded by j is Q_ij (0 without effort).

**4.5.3 Espionage.** A standing operation per (i, j) with a scope: `Rnd(Field | Tech | Design)`, `Force`, `Econ`, `Polity`. Monthly success hazard 1 − exp(−0.05·Q_ij) [D] (≈ one success per 20 months at Q = 1). On success: `Rnd` scopes call `rnd::espionage_yield(world, i, j, scope)` and push its observations and `TechTransfer` (RND-092; RND-017 bounds the thief); `Force` pushes σ 0.3 on all six `force.intel`; `Econ` σ 0.2 on `eco.structural`; `Polity` σ 0.1 on `dip.polity`. Exposure hazard 1 − exp(−0.15·CI_j·(1 + 1[success this tick])) → public `SpyExposed`, M_ji −0.15, operation suspended 12 months.

### 4.6 Crises and bargaining (decision 3)

**4.6.1 Stakes and war aims.** A dispute is over a set of `WarAim`s. Regions must be claimed (dynamic `claims`, §4.7.6); resource aims count as territorial (divisible, valued in money), as Sean decided. The value of region r to polity x, in RC (20-year annuity at 5%, ≈ 12.5 × annual) [D]:

```
v_x(r) = 12.5 · gdp_owner(r) / n_land(owner(r)) · (1 + 0.5·1[x claims r] + 1·1[x is r's 1955 owner])
```

Territory moves economic weight: a transfer moves the region's share of population and capital to the gainer (P-03-D4), and its deposits and bases (WS-08b, WS-11). V_x(Z) = Σ_{r∈Z} v_x(r).

Every aim has a value to the aimer x and a (usually larger) value to the target y of resisting, with A_y = 12.5·gdp_y [D]:

| Aim | V_x (aimer) | V_y (target) | Goal (§4.9.3) | Divisible |
|---|---|---|---|---|
| `Regions(Z)` | Σ v_x(r) | Σ v_y(r) | Territory | yes, by region |
| `Resources(D)` | Σ believed NPV of the deposits (WS-08b pure function, aimer's beliefs) | Σ holder's believed NPV | Wealth | yes, by deposit |
| `Align(Neutralize)` | 0.05·A_y·(1 + threat_xy) | 0.05·A_y | Security | ladder: a lower rung is a counter-offer |
| `Align(Bloc)` | 0.10·A_y | 0.15·A_y | Influence | ladder |
| `Align(Puppet)` | 0.20·A_y | 0.40·A_y | Influence | ladder |
| `Regime(Impose { preset })` | 0.20·A_y·(1 + d_xy) | 1.0·A_y; 0.6·A_y with `elected_executive` | Ideology | no |
| `Regime(Liberate { client c })` | 0.10·A_c·(1 + d_x,patron) | the patron's `Puppet` value of c | Ideology | no |
| `Annex` | Σ v_x(r) over all y's land regions | 2.0·A_y | Territory | no |

Targets value their regime above any partial loss because the winning coalition loses everything (selectorate logic, WS-04). Indivisible aims can only be accepted or refused, so they leave no partial bargain. That is Fearon's third mechanism, and it makes regime-change and annexation demands end in war more often than regional ones. A side's aims combine additively; V_x(aims) is their sum.

**4.6.2 Win probability (beliefs).** x's believed probability that its side prevails against y's side:

```
Î_side,X  = Σ_d w_d · (Î_x,d + Σ_k π_k · Î_k,d) · reach        (k: x's MutualDefense partners not already on a side)
p⁰_x      = matchup_odds(Î_side,X, Î_side,Y, Land–Land)         (WS-11 §4.13.2)
π_k       = ρ_k · σ(3·(aff_kx − aff_ky)) · (1 − Ĉ_yk)          (expected joining; Ĉ_yk: x's belief of y's deterrence of k)
p_x       = 0.5·p⁰_x + 0.5·mean_c p_win,c   (HF observers, top 3 dyads by screened EV): c = the 3 frontier land cells with most
            combined presence; p_win from WS-07 forecast(Ground) on combat_view_as_seen of units in or adjacent to c
```

Macro observers use p⁰ only, on `macro_est` (§4.10).

**4.6.3 Costs** for x of a war with y, in RC [D]:

```
T_exp = 0.5 / (|2p_x − 1| + 0.2)  years                                            expected duration
c_x   = risk_a · gdp_x · [ T_exp·(0.08 + 0.3·(1 − p_x) + 0.3·dep_xy) + 50·Ĉ_yx + 0.5·regime_xy ]
```

The terms are military spending and losses, lost trade with y, believed nuclear deterrence (50 GDP-years: catastrophic, so nuclear dyads almost never fight directly), and the democratic-peace norm (regime_xy from §4.1.1). Disputes between two democracies are rare and fall to near zero within five years of both democratizing [V: [Wikipedia, MID, citing the MID literature](https://en.wikipedia.org/wiki/Militarized_interstate_dispute)]. risk_a is the archetype's cost multiplier (§4.9.2).

**4.6.4 Protocol.** EV_war_x(Z) = p_x·V_x(Z) − c_x + prev_x, with the preventive term prev_x = 0.5·max(0, p_x − p_x^(10y))·V_x(Z), where p_x^(10y) extrapolates both sides' believed potential growth over the last 4 strategy evaluations (commitment problem).

1. **Demand.** On its strategy cadence, challenger x enumerates candidate aim sets toward each evaluated y: its claims on y, y's deposits it values, the `Align` rungs, and `Regime` aims where d_xy ≥ 0.5 or y is a rival's client (`Liberate`). For each, it computes d_x = clamp(p_x − c_x/V_x(Z), 0, 1) and the status-quo share q_x (the value share of Z it already holds). If d_x − q_x ≥ 0.2 and EV_war_x > 0, it may `IssueDemand` for the highest-value divisible items up to share d_x; an indivisible aim needs d_x ≥ 0.8 (utility choice, §4.9.2). `Annex` is never demanded: it is only a war aim (§4.7.9).
2. **Response.** Target y concedes the largest value-ordered subset D′ ⊆ D (for `Align`, the highest rung) with (1 − p̂_x^(y))·V_y(D′) + a_y ≤ c_y, where p̂_x^(y) is y's own belief and a_y = α_aud·V_y(D′) is the domestic cost of conceding (α_aud 0.2 with `elected_executive`, 0.1 otherwise [D]; audience costs: [V: Fearon 1994, cited in [Gibler & Miller 2024](https://ideas.repec.org/a/sae/compsc/v41y2024i4p463-481.html)]). D′ = D accepts, D′ = ∅ rejects, otherwise a counter-offer.
3. **Resolution.** x compares U_war = EV_war_x(D) with U_settle = V_x(D′) − a_x·1[D′ = ∅]: it declares war for D \ D′ if U_war > U_settle, otherwise it accepts D′ (`ResolveCrisis { Accept }`), or backs down when D′ = ∅. Backing down costs a_x through WS-04 legitimacy (P-04-D3).

While a crisis is open, both sides receive crisis-signaling observations (§4.5.2) and switch strategy stance to Tension (alert), so beliefs converge before the war decision. That is the private-information mechanism; the prototype's ablation must show it is load-bearing (DIP-104).

**4.6.5 Surprise option.** A Revisionist or Ideologue x may skip the crisis and `DeclareWar { surprise: true }` when p_x(first strike) − p_x(no first strike) ≥ 0.1, with forecast's `FirstStrike::Side(x)`, and y's believed posture is not on alert. Cost: B += 1 if no crisis preceded, and M −0.3 with every observer allied to y.

### 4.7 War

**4.7.1 Declaration.** `DeclareWar` in R1 creates the `War` (sides [declarer], [target]; aims; leaders) and the war fights in this tick's R6 (CBT-020). The declarer's MutualDefense partners have no obligation; the target's partners do (casus foederis) when the target is in scope.

**4.7.2 Joining.** Each AI casus-foederis ally k decides in D2 within 3 ticks (an event `CasusFoederis` tells the player, whose silence counts as refusal):

```
U_join_k = p_k·aff_k,t·V_k(Z_t) − c_k        U_stay_k = −ΔU_rep·Δρ_k(B + 1)·honor_a
(t: the attacked party; Z_t: the regions the declarer's aims take from t; p_k: k's believed probability that t's side prevails with k in it; c_k: §4.6.3 against the declarer)
```

Join iff U_join ≥ U_stay. ΔU_rep is the value of reputation: 0.02 × Σ GDP of k's treaty partners per unit of ρ [D]. Target band: about three in four commitments honored, as measured when treaty terms are read precisely [V: [Leeds, Long & Mitchell 2000](https://econbiz.de/Record/reevaluating-alliance-reliability-leeds-brett-ashley/10010801511), 74.5%; [Leeds 2003](https://www.cambridge.org/core/journals/international-organization/article/abs/alliance-reliability-in-times-of-war-explaining-state-decisions-to-violate-treaties/EC9C08122EC24E9800F7AFE6000672E4), about 75%]. Non-obligated partners (Consultation, aligned states) join either side when U_join > 0. A `Client` joins its patron's side by default.

**4.7.3 Surprise and warning (P-06-C1).** Applied in R1 to a `DeclareWar { surprise: true }`:

```
w = 1 − (1 − w_crisis)(1 − w_mob)(1 − w_dep)(1 − w_isr)
w_crisis = 0.7 if a crisis between the pair was open in the last 6 ticks
w_mob    = 0.8 if the declarer had a public MobilizationDeclared { General } in the last 6 ticks; 0.3 for Service scope
w_dep    = 1 − exp(−0.3·n), n = declarer's public UnitDeployed events into regions adjacent to the defender's in 3 ticks
w_isr    = 1 − exp(−c_yx)  (WS-11 ISR coverage of the defender over the declarer)
surprise = u < 1 − w,  u ~ U(0, 1) from stream SURPRISE
```

The flag is set on the war's first tick only; WS-07 §4.2.8 applies it. Joiners never get it. The defender's AI uses the same components: when w (computed against each rival from public events) exceeds 0.5, its strategy sets `alert`, and WS-11's policy moves front units to Defend, which is what blunts surprise (WS-07's intended lesson). A surprise war without warning gives the defender's allies π + 0.2 [D].

**4.7.4 Assessment** (R6, public): per war and side, `months`, the share of potential lost over 12 months (from `engagements` ds × V), and occupation of each side's regions (`controller`). For WS-04: `war_burden_i = clamp(3·L12_i + occ_i, 0, 1)`, occ_i = value share of i's regions controlled by an enemy; `war_started_tick_i` = start of i's oldest active war. Warring pairs receive crisis-signaling observations every tick (fighting reveals information).

**4.7.5 Termination and peace terms.** Each D2, each side leader re-evaluates with updated beliefs:

- **Offer** (every 3 ticks at most): leader x offers terms τ when its continuation value over 12 months, p_x·V_x(aims) − c_x(1 yr), is below the value of τ. Default terms [D]: x keeps the claimed regions it occupies (`Cession`), every other occupied region returns (`Withdrawal`), `Repatriation`, a 120-month `NonAggression`; plus `Reparations` (1% of GDP for 60 months) from the loser if p_x ≥ 0.8. Non-regional aims are added when x's p ≥ 0.7 (`Resources`, `Align`) or ≥ 0.85 with the target's capital occupied (`Regime`), mapped to terms as: `Resources` → `ExtractionRights` for x; `Align` → §4.7.8 bundles; `Regime` → a `regime_changes` entry plus the §4.7.8 Puppet bundle; `Annex` → §4.7.9. A losing leader offers white peace (cessions = what the enemy occupies of its claims, or nothing).
- **Accept**: the other leader accepts iff −V_y(terms) − a_y ≥ −p̂·V_y(aims) − c_y(1 yr), or `war_burden_y` ≥ 0.8, or its capital is occupied (capitulation). V_y(terms) uses the §4.6.1 table.
- **Frozen conflict**: after 60 months with no control change in the last 24, an armistice applies automatically: status quo post bellum, no cessions, `Demilitarized` along the line for 24 months (Korea-style) [D].

On acceptance (R1): the war ends (so WS-07 resolves no engagements for it this tick), `transfers` get the `Cession` regions and `owner` changes, `settlements` get `(r, owner)` for every `Withdrawal` region, WS-03 gets the reparations schedule, WS-11 releases captured personnel (OQ-F9). Every member of the side is bound by its leader's peace; joiners may `LeaveWar` earlier with a white peace for themselves. With no settlement for a region, occupation persists after the war (WS-07 §3.5).

**4.7.6 Claims.** A region lost by cession becomes an `Irredentist` claim of the loser; claims fade after 600 months of no dispute [D]. An absorbed polity's claims lapse with it.

**4.7.7 Independence.** On `IndependenceDeclared { subject }` (WS-04), R6 ends the Patronage treaty. The former patron's AI treats the subject's regions as a demand already rejected: war iff EV_war > a_x (colonial war), else it accepts and the relation ends. Aff between them gets M −0.3 either way.

**4.7.8 Regime change, puppets and forced alignment (OQ-D2; contract with WS-04).** Four peace outcomes, from lightest to heaviest. Each is a treaty bundle with `locked_until`: withdrawing before the lock is allowed (obligations are never enforced by rejection) but is a public Commitment violation, B += 1, and gives the patron `WarCause::CasusBelli` (the Brezhnev-doctrine reflex).

| Outcome | Bundle (imposer x, target y) | Lock | WS-04 effect |
|---|---|---|---|
| `Align(Neutralize)` | `Neutrality { party: y }` (Finlandization) | 120 months | none |
| `Align(Bloc)` | y joins x's Bloc treaty (or a new bilateral Bloc-kind treaty) | 120 months | none |
| `Align(Puppet)` | `Suzerainty { patron: x }` + `Patronage { cap: 1 }` + `Basing` for x (all kinds, level 3) + `TradePreference` + `ExportPreference { License }` | 240 months | `patron_support` (P-04-D1) props y's regime; y's archetype is `client` while it holds |
| `Regime(Impose { preset })` | Puppet bundle, plus `RegimeChange { y, Impose { preset }, by: x }` | 240 months | forced reform (below) |
| `Regime(Liberate { c })` | ends every `Suzerainty` and `Patronage` of c with the enemy patron; `RegimeChange { c, Restore, by: x }` if WS-04 holds a snapshot of c's pre-imposition institutions; c gets `Align(Bloc)` toward x only if c's AI accepts it (U > 0) | — | restore (below) |

New obligation clause: `Suzerainty { patron }` (Commitment family). While it holds, the client declares no war and joins or proposes no treaty except with the patron's side, and it joins the patron's wars as a `MutualDefense` partner would. A breach is a public action, so it needs no detection.

**WS-04 contract (P-04-D4).** WS-06 writes `regime_changes` in R1 (at peace or crisis acceptance), and WS-04 applies them in R5 of the same tick as a **forced reform**, like a coup or revolution (WS-04 §4.6, §4.9):
- `Impose { preset }`: WS-04 saves the current institutions and laws as `prior` (one snapshot, overwritten by later impositions). Then institutions := the preset, and the coalition := a minimal winning set of factions ordered by distance from the imposer's public ethics center (the collaborators). L := 0.2, with no honeymoon. The consolidation window and its counterswing apply: a successful coup inside the window restores `prior`. Macro tier: institutions := the preset, Σ := −0.3, L := 0.2, and the macro coup hazard carries the counterswing.
- `Restore`: institutions and laws := `prior`; L := 0.5; the coalition nearest `prior`'s ideal gets the honeymoon (+0.3, as for revolutions); `prior` is cleared. WS-06 rejects a `Restore` term when no snapshot exists. Liberation then only ends the patron's bundle.
- Both are WS-04 regime-change events: WS-06 re-derives the archetype (§4.9.2), and the imposer's `Patronage` gives `patron_support` against the counterswing (P-04-D1).

**4.7.9 Annexation (OQ-D3): possible, very hard.** `Annex` takes every region of the target, and the target polity dies. Two paths [D]:

| | Unification pair (x claims y's capital region) | Any other pair |
|---|---|---|
| Legal as a peace term once x's side has controlled… | y's capital and ≥ 75% of y's region value, for 6 consecutive months | every land region of y, for 12 consecutive months |
| Imposed without acceptance (debellatio) after full control for | 12 months | 24 months |
| Reputation | B += 1 | B += 3 |
| Every observer's M toward x | −0.15 | −0.4 |
| Annexation unrest in x (WS-04, P-04-D5) | R* += 0.2 × annexed population share, decaying over 120 months | R* += 0.5 × share, same decay |
| AI considers `Annex` as an aim | if Territory weight × tier multiplier ≥ 0.2 | only if the archetype Territory weight ≥ 0.3 and U > 0 including the costs above |

The unification rule is data, not a list: in DATE at 1955 it covers Olvana ↔ Republic of Olvana, North ↔ South Torbia and Westmark ↔ Bothnia, and Sunda Baru → Patani Baru once WS-08a adds Sunda's claim on Patani's capital (canon F-3, P-08a-D2). With V_y(Annex) = 2·A_y, an AI target accepts only by capitulating, so most annexations come by debellatio: the victor's side leader issues `OfferPeace { Annex }` and, once the full-control timer has run, R1 applies it without acceptance. That is still a D2 decision, so DIP-005 holds.

**Absorption** (R1, on the applied term): every region of y transfers to x (`transfers`); y leaves every war and every treaty (they lapse, so its allies' casus foederis ends); `absorbed` gets (y, x); public `PolityAbsorbed`. Then each owner handles its own block: WS-03 merges y's population, capital and resource holdings into x and repudiates y's debt (a default event for y's creditors) (P-03-D4); WS-11 turns y's remaining units into captures (equipment to x's depot) and its personnel into x's population (P-11-D1); WS-05 gives x Field-scope espionage-yield observations on every field y knew, plus y's designs as `ReverseEngineer`-eligible holdings (P-05-D1); WS-04 adds the annexation unrest (P-04-D5); R7 sets `alive = false` and drops y's detail (P-02-D3). Dead polities keep their ID slot (WS-02 §3.2), so restoring one later is possible in principle (OQ-D7).

### 4.8 Escalation and nuclear use (P-06c)

Each war tracks an escalation level 0–4 (conventional, strategic alert, demonstration, counterforce, countervalue). The AI ladder [D], for a polity with warheads whose WS-04 gate allows release (P-04f):

| Step | Condition | Order |
|---|---|---|
| Alert (1) | at war with a nuclear power | strategic units to Deter, `alert` |
| Demonstration (2) | existential loss (capital controlled by an enemy, or occ ≥ 0.3), p < 0.15·(1 + (1 − T)), archetype `nuclear_threshold` met | `NuclearRelease { Demonstration, 1 }` |
| Counterforce (3) | still existential 3 ticks after a demonstration with no peace offer | `NuclearRelease { Counterforce, min(5, warheads) }` on enemy units in occupied core regions |
| Countervalue (4) | only in retaliation for counterforce on the homeland or countervalue; probability = posture law's a (0.8 / 1.0) | `NuclearRelease { Countervalue, … }` |

After a demonstration, the opponent's c_nuc term is multiplied by 3 for 12 months (demonstrated resolve), which usually opens a bargaining range. `NuclearUse` (any) triggers: M impulses (§4.1.2), B += 2 for the user, casus foederis anew for the target's MutualDefense partners, an immediate strategy refresh for every polity, and taboo T ← 0.5·T (recovering 0.02 per year toward 1). `MobilizationDeclared { General }` adds M −0.1 toward the mobilizer for neighbors and rivals and triggers their strategy refresh. Only WS-06's policy emits `NuclearRelease`; WS-11's policy never does.

### 4.9 AI: archetypes, tiers, strategy (decisions 1 and 5)

**4.9.1 Strength tier** (annual, public; score = 0.5·share of world potential + 0.5·share of world GDP, using truth: a published ranking): Superpower ≥ 0.15, Great ≥ 0.04, Middle ≥ 0.01, else Minor, with ±20% hysteresis [D]. Tier sets reach (which dyads the AI evaluates: Superpower all; Great its theater, i.e., polities within 3 edges plus rivals; Middle within 2 edges; Minor neighbors) and multiplies goal weights (Superpower Influence × 1.5; Minor Security × 1.5, Territory × 0.7).

**4.9.2 Archetypes** (`content/core/dip/archetypes.ron`) [D]. Goal weights sum to 1; `risk` multiplies war costs; `honor` multiplies the reputation term; `tau` is the softmax temperature; `nuclear_threshold` gates the §4.8 ladder.

| Archetype | Security | Wealth | Influence | Territory | Ideology | Reputation | risk | honor | tau | nuc. |
|---|---|---|---|---|---|---|---|---|---|---|
| `hegemon` | .25 | .15 | .30 | .05 | .10 | .15 | 1.0 | 1.2 | 0.05 | med |
| `revisionist` | .20 | .10 | .15 | .35 | .10 | .10 | 0.7 | 0.8 | 0.15 | med |
| `ideologue` | .20 | .05 | .20 | .10 | .35 | .10 | 0.8 | 1.0 | 0.10 | low |
| `trader` | .20 | .40 | .10 | .05 | .05 | .20 | 1.3 | 1.2 | 0.05 | high |
| `neutral` | .35 | .30 | .05 | .05 | .05 | .20 | 1.5 | 1.0 | 0.05 | high |
| `client` | .35 | .20 | .05 | .05 | .15 | .20 | 1.2 | 1.0 | 0.05 | high |

Assignment: `content/core/dip/archetype_rules.ron` maps (subject status, government, stance, tier, claims) to an archetype by first match [D]; e.g., a subject or a Minor with a Strong stance → `client`; Superpower → `hegemon`; a Middle+ claimant on a neighbor → `revisionist`; a single-party StrongEast/StrongWest Great power → `ideologue`; non-aligned stance (Neutral) → `neutral`; otherwise `trader`. `settings/<s>/ai.ron` may override per polity (SYS-007). Re-derived after a regime change (coup, revolution, extrication) and a tier change.

**4.9.3 Strategy and diplomatic choice.** Strategy refresh (3-tick cadence, staggered; immediately on: a war or crisis involving the polity starting or ending, a casus foederis, any `NuclearUse`, a rival's `MobilizationDeclared`, its subject's `IndependenceDeclared`, a tier change). It sets:

- `threats` = top 5 threat_ij; `stance` = War if at war, Tension if a crisis is open, alert is set or max threat ≥ 0.5, else Peace; `Total` if war_burden ≥ 0.5 or escalation ≥ 2.
- `def_share_target` = base_a × {Peace 1, Tension 1.3, War 2.0, Total 3.0} × (1 + max threat), base_a per archetype (content, 0.02–0.05 of GDP [R: NATO-era norms 2–5%]).
- `domain_weights` ∝ the believed domain mix of the top threats (Land if threats share land edges, Sea if they're across sea zones, Strategic if they hold warheads), blended 50/50 with the archetype's content prior.
- `rnd_split`, `space_priority` from archetype content × (1 + Prestige events: a rival's first-in-world `DesignFielded` or space milestone raises space_priority by 0.1 for 60 months).
- `warhead_target` > 0 if a top threat holds warheads and the archetype's nuclear threshold is low or medium, unless a `NonProliferation` constraint holds.
- `constraints`, `lifted` per §4.4.4; `fronts`, `war_aims` from wars and claims.

Discrete diplomatic options (propose or accept a treaty, withdraw, sanction, demand or declare war with a given aim set, join, offer or accept peace, aid offer, export tier) are scored U(o) = Σ_g w_g(archetype, tier)·Δ_g(o), with Δ_g [D]: Security = −Δ Σ_j threat_ij; Wealth = Δ(GDP-years) of trade, aid and war costs; Influence = Δ Σ_j aff_ji·gdp_j / world GDP; Territory = ΔV(controlled claims, annexed regions)/gdp_i; Wealth also counts `Resources` NPV; Influence counts `Align` outcomes through the clients' aff and GDP; Ideology = Δ Σ_j (1 − 2 d_ij)·aff_ij / n, where a `Regime` aim changes d_ij for the target; Reputation = Δρ·ΔU_rep. At most 2 new initiatives per refresh, chosen by softmax over options with U ≥ 0.05 at temperature tau (stream DECIDE). Responses to others' proposals are deterministic (accept iff U > 0).

**4.9.4 Default subsystem rules** (the contract each owner hosts, §3.7; owners may refine without changing WS-06):

- **WS-03 (budget).** Once a year, two months before the fiscal year: last year's draft with the defense lines set to `def_share_target` × projected GDP (Supplemental in War), the `intelligence` line at 3% of defense [R], and the existing Bohn primary-balance rule for the rest (prototype `model.py` AI rule); one `econ::project` call to check no warning band is forecast, otherwise scale non-defense lines down 5% and retry once. Monthly `AdjustTax` within band toward the deficit target; `SetMonetary` Taylor rule if CBI < 0.5; `DrawBailout` when reserves < 2 months of imports and `bailout_offer` exists.
- **WS-04 (politics).** `FormCoalition`: minimal winning by ideology distance after each election; conscription law: universal if stance ≥ War, selective if Tension and the services are under-manned, else archetype default; nuclear-posture law to `minimal deterrence` if warhead_target > 0; `SetUnity` 0.5 if L < 0.4; no `ProposeReform` in the MVP beyond hazard-driven extrication (WS-04 §4.6).
- **WS-05 (R&D and procurement).** Split science funding by `rnd_split`; fill free development slots with the `Known` tech of highest p_works × perf mean per cost in the highest-weight domains; `StartDesign` with `auto_design` when the best fielded design in a weighted domain uses components a generation behind the best `Proven` ones; contract type `Arsenal` for state bureaus, `FixedPrice` when the draft's immaturity u < 0.3 and the contractor accepts, else `CostPlus`; `Procure` to meet WS-11's equipment demand; `RequestAcquisition` from the cheapest quote among sellers with aff ≥ 0 when no domestic design meets a need; `ReverseEngineer` when a held foreign design beats the domestic best.
- **WS-06 (export and aid, P-06a).** Export tier per buyer: aff ≥ 0.8 `License`, ≥ 0.5 `Sensitive`, ≥ 0 `Standard`, ≥ −0.2 `Surplus`, else `None` (WS-05's suggestion), raised to at least `Sensitive` for MutualDefense partners and to an `ExportPreference` floor, with 0.1 hysteresis; `Embargo` trade policy → `None`. `RespondOffer`: accept iff the item meets a WS-11 need and the price ≤ the best alternative quote, or it is grant aid from a polity with aff ≥ −0.2. Military aid offers (`OfferAcquisition` at price_factor 0): Influence-weighted, to clients and to friends threatened by a rival, ≤ 0.2% of own GDP per year.
- **WS-08b (space).** Keep ISR and early-warning constellations sized to `domain_weights[Space]` × space budget; a geological `Survey` of each own region once per 10 years; `DevelopDeposit` when the believed NPV (WS-08b pure function) > 0; deep-space missions only if `space_priority` ≥ 0.5.
- **WS-11 (forces).** Yearly force plan: per-domain target potential ∝ `domain_weights` × procurement budget; `RaiseUnit` from era presets to fill shortfalls, `Decommission` the oldest units over budget; Active share by stance (Peace 0.6, Tension 0.8, War 1.0) via `SetUnitStatus`. Monthly deployment: front units Defend when `alert` or stance ≥ Tension; Attack into war-aim regions where the as-seen forecast gives p_win > 0.6; ships Patrol adjacent sea zones; air Defend over fronts; strategic units Deter; Recon on the top threat. `Mobilize { General }` at stance War with war_burden > 0.2 or the enemy mobilized; `SetWarheadProduction` toward `warhead_target` unless an ArmsLimit or NonProliferation constraint binds; `BuildBase` only where a `Basing` clause allows.

### 4.10 Macro tier (P-7)

**4.10.1 Decisions.** Macro polities run §4.1 relations like everyone (all pairs, monthly, ≈ 2,200 pairs × ~20 flops). Their `dip::ai_orders` runs every 3 ticks (staggered), only over at most 5 dyads (claims, neighbors with aff < −0.3, war opponents), with: p = p⁰ on `macro_est`; the §4.6 and §4.7 formulas; treaty options limited to joining or leaving existing alliances (join if U > 0.05 on Security and Ideology only; leave if aff with the leader < −0.2 for 24 months); no espionage, no aid, no export policy (WS-05 macro buyers already use alignment, §4.8.8 there). Macro aims are limited to `Regions`, `Align` and, for unification pairs only, `Annex`; `Resources` and `Regime` aims need HF beliefs. `macro_est[i][j]` = (truth × exp(ε₁), truth × exp(ε₂)) for (Î_j, C_ji), ε ~ N(0, 0.5²), redrawn each January in R6 (stream MACRO_EST): a stored noisy estimate standing in for beliefs, so macro AI stays inside `PolityView` [D].

**4.10.2 Posture.** `macro_posture(i)` ∈ {Peace, Tension, War} from the same stance rule feeds WS-03's macro `def_share` (base × {1, 1.3, 2.0}, P-03-D1). **Macro force posture rule** for force-promoted polities (WS-07 §4.10.1): the WS-07 stub, adopted with one change: Attack only into regions in the war's aims or held by the enemy side adjacent to aims, where the as-seen forecast gives p_win > 0.6. It emits WS-11 `Deploy` orders.

### 4.11 Whole-polity promotion

Centrality z_i = Σ wars with a high-fidelity enemy (1 each) + open crises with a high-fidelity polity (0.5) + alliance leadership (0.5) + tier ≥ Great (1). R6 updates months-held counters; D2 emits `SetTier { High }` for the macro polity with the largest z ≥ 2 held for 6 months while high-fidelity polities number fewer than `n_high_max` = 6 (WS-02 bench; the player counts) [D], and `SetTier { Macro }` for a promoted AI polity whose z < 1 for 24 months. Never the player; never a setting `default_high` polity. At most one tier order per tick. Force-only promotion stays WS-07/WS-11's automatic mechanism; whole-polity promotion is for polities that matter beyond one front.

### 4.12 RNG, determinism, explainability

- Tag `"dip"`. Purposes: DECIDE 1, SURPRISE 2, DETECT 3, ESPIONAGE 4, EXPOSE 5, PUBLIC 6, HUMINT 7, MACRO_EST 8. Entity = polity id, or i·65,536 + j for pairs, or 2³² + war id for wars. Draws within a stream in sorted order of subject or option index.
- D2 AI orders are recomputed on replay (WS-02 §3.3); no wall clock, no `HashMap` iteration; option lists are sorted by (kind, target `PolityId`, region id) before softmax.
- `Lazy` breakdowns: aff_ij (one term per §4.1.1 term, the memory impulses by event, and the adjustment step). `Tracked` (HF): threat, reputation (kept, broken by event), Q_ij, CI_j, war_burden, a_ij (min-of: the binding term is named).
- Every WS-06 AI choice emits `AiDecision { polity, choice, utility: Breakdown, runner_up: Option<(choice, f64)> }` with one term per goal (or per §4.6 term: p·V, cost terms, preventive, audience), so the UI can answer "why did Krasnovia declare war?" (SYS-004, P-3).

### 4.13 Performance (SYS-008; WS-02 §5: D2 AI + R6 diplomacy = 20 ms)

| Part | Budget (ms) [D] | Estimate |
|---|---|---|
| R6 `dip::update` (relations, evidence, intel ≈ 850 observations/tick, wars) | 3 | ≈ 2.2k pairs × ~50 flops + 1k draws × 0.3 µs ≪ 1 ms |
| D2 WS-06 strategy and diplomacy (≈ 2 HF refreshes/tick, ≤ 30 `forecast` calls; macro ≈ 14 polities/tick × 5 dyads) | 6 | 30 forecasts × ≤ 0.1 ms [D, WS-07 C-series to confirm] |
| D2 WS-03 policy (≤ 2 `econ::project` calls per tick, budgets staggered across months) | 5 | — |
| D2 WS-11 / WS-05 / WS-04 / WS-08b policies | 3 / 2 / 0.5 / 0.5 | — |

## 5. Requirements

| ID | Requirement | Acceptance criterion (testable) | Trace |
|---|---|---|---|
| DIP-001 | `dip` is world-level, owned by WS-06, written only in R1 and R6. | Grader grep: no other module writes `dip`; a test calling every stage asserts `dip` changes only after R1 and R6. | P-02-D1, ARC-021 |
| DIP-002 | `wars(world)` returns active wars with WS-07's fields; hostility is opposite sides of an active war. | Fixture: A declares on B with C joining B: `hostile(A,C)` true, `hostile(B,C)` false; after peace, `wars` is empty and `hostile` false for all. | WS-07 §3.2, P-06-C1 |
| DIP-003 | Runtime ownership is WS-06's; tick 0 equals `ownership.ron`. | At tick 0 `owner(r)` matches the file for every region; only `Cession`/independence change it (grep: one writer). | WS-07 §3.5, CBT-064 |
| DIP-004 | Settlements and transfers follow WS-07 §3.5 and are this tick's only. | Fixture: a peace with one `Cession` and one `Withdrawal`: `transfers` and `settlements` hold exactly those entries this tick and are empty next tick; WS-07 `apply_control` then shows CBT-063/064 behavior. | P-06-C1 |
| DIP-005 | No AI decision outside D2; WS-06 starts no war in R6. | Grader grep: `dip::update` emits no `War` creation; alliance joins arrive as `JoinWar` orders; a casus foederis triggered at t yields AI-ally records from t + 1. | §3.1 |
| DIP-006 | D2 code uses `PolityView` only. | `ai::decide` signature takes `&PolityView`; compile-fail doc test for `&Truth` access. | ARC-012 |
| DIP-007 | Invalid AI orders are rejected like player orders. | Batch (§7): AI `OrderRejected { ai: true }` ≤ 1% of AI orders; each rejection names the order. | ARC-022 |
| DIP-010 | Affinity follows §4.1.1–4.1.2. | Two-polity fixture with A* = 0.5 constant: after 24 ticks aff = 0.5·(1 − (23/24)²⁴) within 1e-9; a war impulse moves M by −0.8 and decays by e^(−1/120) per tick. | §4.1 |
| DIP-011 | Affinity breakdown terms sum to the value. | `explain(aff_ij)` terms sum to aff_ij within 1e-9 for every pair in a 24-tick run. | SYS-004 |
| DIP-012 | Threat uses beliefs, not truth. | Two worlds identical except j's true potential (×2): i's threat_ij is identical until i receives an observation. | P-2 |
| DIP-013 | Sphere anchor rules and hysteresis. | Fixtures for each of the four rules; a new candidate replaces the anchor only after 12 consecutive ticks. | §4.2 |
| DIP-014 | Access matrix rules. | Embargo by j → a_ij = 0 and WS-05 `DeliveryHalted`; war → 0; opposed blocs → 0.4; TradePreference overrides the bloc term to ≥ 0.9; breakdown names the binding term. | WS-03 ECO-070, WS-05 §4.8.3 |
| DIP-015 | Bailout availability. | Anchor with aff 0.4 and 8 months of reserves → that lender; aff 0.2 → `Fund` (after 1956); before 1956 and no anchor → none, and WS-03's `DrawBailout` is rejected (ECO-094). | §4.2 |
| DIP-020 | Treaty clauses follow §4.3.1. | One fixture per clause kind checks its semantics (permission lookup, obligation magnitude, one-shot execution). | §4.3 |
| DIP-021 | Tick-0 treaties are legal and complete. | DATE setting at tick 0: 11 alliance treaties with clause sets by kind; one `Basing` clause per overseas start base; one `Patronage` per subject relation; WS-11 accepts every start base (no rehoming event). | §4.3.1, WLD-015 |
| DIP-022 | Permission clauses gate other subsystems' orders. | `BuildBase` abroad without `Basing` is rejected, with it accepted up to `max_level`; `Survey` in a foreign region needs `SurveyAccess`; a second extractor on a deposit under `ExtractionRights` of another polity is rejected. | WS-11 §4.10.3, WS-08b §3.4 |
| DIP-023 | Treaty lifecycle. | A proposal accepted by all parties is Active next R1; withdrawal sets Notice and lapses after `notice_months`; a treaty whose parties go to war lapses that tick. | §4.3.3 |
| DIP-024 | Obligations are never enforced by order rejection. | With `TestBan` active, `NuclearTest` succeeds; with `ArmsLimit` cap 10, warhead production above 10 succeeds; both raise m > 0. | §4.4 |
| DIP-030 | Compliance evidence is exact under the observer's model. | Fixture with fixed p̂_d and p_fp: after a sequence of hits and quiet months, p(violating) equals the Bernoulli posterior within 1e-9 (same check as WS-05 RND-011). | §4.4.2, P-2 |
| DIP-031 | Detection rises with effort and magnitude. | 10,000 draws: hit rate at Q = 4 > Q = 0 and at m = 2 > m = 0.5, both within 3 SE of the formula. | §4.4.2 |
| DIP-032 | Allegations and false alarms. | A compliant target monitored for 600 months at p_fp = 0.002 produces allegations at the rate implied by the posterior (prototype-computed band); a violating one at Q = 1 is alleged within 24 months in ≥ 90% of 1,000 seeds. | §4.4.3 |
| DIP-033 | Reputation is a decaying Beta mean. | Unit: ρ from (K, B) per formula within 1e-12; half-life 240 months for both counts; each listed event adds its weight once. | §4.4.3 |
| DIP-034 | AI breach is deliberate and explained. | Fixture: high-threat AI under an ArmsLimit lifts the constraint only when Δ_security exceeds the expected reputation cost; the `AiDecision` event shows both terms. | §4.4.4 |
| DIP-040 | Intel quality and counterintelligence follow §4.5.1. | Unit values for Q and CI within 1e-12; Q = 0 with zero effort; breakdowns sum. | §4.5 |
| DIP-041 | Observation noise follows §4.5.2. | 10,000 draws per source: sample σ of (value − truth) on the subject's scale within 3% of the formula. | P-2 |
| DIP-042 | Beliefs converge with effort. | 120 ticks at Q = 4 leave σ of i's belief on j's land potential below the public-only run's σ by ≥ 40%. | SYS-005 analog |
| DIP-043 | Espionage uses WS-05 and its hazards. | Success and exposure rates within 3 SE over 10,000 months; a `Tech` success calls `espionage_yield` and RND-092 holds; exposure suspends the op 12 months. | WS-05 §3.5 |
| DIP-044 | `intel_q` for WS-05 is Q_ij. | RND-015 fixture with Q = 1 gives the fielding observation σ = 0.25/2. | WS-05 §4.2.4 |
| DIP-050 | Win probability blends screen and forecast on as-seen views. | Fixture: p equals 0.5·matchup_odds + 0.5·mean forecast p_win within 1e-12; changing only the target's true readiness leaves p unchanged (as-seen views fix r = 1). | §4.6.2, P-06-C1 |
| DIP-051 | Costs follow §4.6.3. | Unit values for each term within 1e-12; Ĉ_yx = 0.3 gives a cost > 10 × gdp. | §4.6.3 |
| DIP-052 | Crisis protocol over typed aims. | Fixtures: a regional demand, a resource demand, an `Align(Puppet)` demand countered with `Bloc`, a rejection followed by war, and a back-down each reach their state in the specified ticks; a missed deadline backs down; an `Annex` demand is rejected as an order. | §4.6.4 |
| DIP-053 | Mutual optimism drives war. | Two-polity fixture with equal true forces: war probability over 100 seeds rises monotonically with the observers' belief σ (σ = 0, 0.3, 0.6). | Fearon, P-2 |
| DIP-054 | Preventive term. | A declining polity facing a rival growing 8%/yr in believed potential declares with the term and not without it (fixed beliefs fixture). | §4.6.4 |
| DIP-055 | Surprise follows the warning rule. | Fixtures: crisis open → P(surprise) = 0.3 within 3 SE; general mobilization → 0.2; no signals and no ISR → 1.0; joiners never get surprise. | P-06-C1, WS-07 §4.2.8 |
| DIP-056 | Casus foederis joining. | Ally with U_join < U_stay refuses and B += 1; the player's silence for 3 ticks counts as refusal. | §4.7.2 |
| DIP-057 | War termination and terms. | Fixture where the attacker occupies one claimed and one unclaimed region and p = 0.9: the peace cedes the claimed region, withdraws the other, adds reparations; transfer and settlement reach WS-07 the same tick. A `Resources` aim at p = 0.75 adds `ExtractionRights` and WS-08b rejects the former holder's new extractor. | §4.7.5 |
| DIP-063 | Aim values follow §4.6.1. | Unit values per row within 1e-12; V_y > V_x for every non-regional aim at d_xy = 0. | §4.6.1 |
| DIP-064 | Indivisible aims raise war odds. | Two-polity fixture with equal beliefs and equal V_x: over 1,000 seeds an `Impose` demand ends in war more often than a regional demand of the same V_x (one-sided binomial test, p < 0.01). | Fearon, §4.6.1 |
| DIP-065 | Alignment bundles and locks. | Each §4.7.8 outcome produces exactly its clause set and lock; an early withdrawal from a locked treaty succeeds, adds B += 1 and gives the patron a `CasusBelli` cause. | §4.7.8 |
| DIP-066 | Regime-change contract with WS-04. | `Impose` → in the same tick's R5 WS-04 shows the preset, L = 0.2, a collaborator coalition and a saved `prior`; a counterswing coup in the window restores `prior`; `Restore` with no snapshot is rejected as a peace term. Macro variant: Σ = −0.3. | P-04-D4 |
| DIP-067 | Annexation difficulty. | An `Annex` peace term is rejected until its control condition has held for the path's months (6 or 12); debellatio applies only after 12 or 24 months of full control; the costs in §4.7.9 apply once. | §4.7.9 |
| DIP-068 | Unification pairs are data. | DATE at tick 0: exactly the pairs (Olvana, Republic of Olvana), (North Torbia, South Torbia), (Westmark, Bothnia) in both directions qualify, plus (Sunda Baru → Patani Baru) after P-08a-D2; a fixture setting with a new capital claim qualifies with no code change. | SYS-007 |
| DIP-069 | Absorption. | After an annexation: every region of y is owned by x; y is in no war or treaty; `alive = false` after R7; WS-03 population and capital totals are conserved across x + y within 1e-9; y's units are gone and x's depot holds their designs. | P-02-D3, P-03-D4, P-11-D1 |
| DIP-058 | Frozen conflicts end. | A war with no control change for 24 months after month 36 ends by armistice at month 60. | §4.7.5 |
| DIP-059 | War burden for WS-04. | Unit: formula within 1e-12; 0 in peace. | WS-04 §3.3 |
| DIP-060 | Nuclear ladder. | Fixtures: demonstration only when existential and p below threshold; counterforce only after 3 ticks without a peace offer; countervalue only in retaliation; WS-11's policy never emits `NuclearRelease` (grep). | §4.8, P-06c |
| DIP-061 | Reactions to `NuclearUse` and `MobilizationDeclared`. | After a use: every observer's M toward the user drops by the listed amount, B += 2, taboo halves, every polity's strategy refreshes that tick; after a mobilization, neighbors' M drops 0.1. | P-06c |
| DIP-062 | Nuclear dyads rarely fight. | Batch (§7.2): direct war onsets between pairs with mutual believed C ≥ 0.3 below the band. | §4.6.3 |
| DIP-070 | Strategy cadence and triggers. | Strategy recomputed every 3 ticks per polity in staggered groups, and immediately on each listed trigger (one fixture each). | §4.9.3 |
| DIP-071 | Every AI-relevant subsystem gets orders from its policy. | A 120-tick run with 4 HF AI polities: each policy in `AI_POLICIES` emits at least one valid order of each kind listed in §3.7 that its conditions reach; no other code path emits AI orders. | §3.7, decision 1 |
| DIP-072 | Archetype weights are content and rule-assigned. | Changing `archetypes.ron` weights changes decisions with no code change; the DATE rule table assigns every polity; `ai.ron` overrides win. | P-6, SYS-007 |
| DIP-073 | Strength tiers and hysteresis. | Fixture shares crossing a threshold by 10% don't change tier; by 25% do; evaluated in January only. | §4.9.1 |
| DIP-074 | Choice determinism and explanation. | Same seed and inputs → identical orders; every WS-06 choice has an `AiDecision` whose terms sum to U within 1e-9. | P-3, P-4 |
| DIP-075 | Export tiers per P-06a. | aff 0.85 → License; MutualDefense partner at aff 0.1 → Sensitive; Embargo → None; hysteresis 0.1. | WS-05 P-06a |
| DIP-076 | Default subsystem rules. | One fixture per §4.9.4 bullet checks the rule's main branch (e.g., `def_share_target` reaches the enacted defense line within 1%). | §4.9.4 |
| DIP-080 | Macro AI is reduced and cheap. | Macro polities run only `dip`; ≤ 5 dyads each; no `forecast` calls; `macro_est` redrawn each January only. | P-7 |
| DIP-081 | Macro posture feeds WS-03. | A macro polity at war has `def_share` = 2 × base (WS-03 §3.13). | P-03-D1 |
| DIP-082 | Macro force posture rule. | Force-promoted fixture: Attack orders only into aims-adjacent enemy regions with as-seen p_win > 0.6; otherwise the WS-07 stub's Defend/Patrol/Deter layout. | WS-07 §4.10.1 |
| DIP-083 | Whole-polity promotion. | Fixture: z ≥ 2 for 6 months with 5 HF polities → `SetTier High` emitted once; at 6 HF none; demotion after 24 months below 1; never the player. | WS-02 §3.8 |
| DIP-090 | Determinism. | Two batch runs with the same seed give byte-identical `dip` blocks and order lists (SYS-002). | P-4 |
| DIP-091 | Performance. | ARC-090 bench with 6 HF + 41 macro polities at war: D2 + R6 WS-06 share ≤ 20 ms median on the reference machine; per-part medians reported against §4.13. | SYS-008 |
| DIP-092 | Memory. | `dip` postcard size ≤ 0.12 MB at 47 polities; the two belief ranges ≤ 0.12 MB. | WS-02 §5 |
| DIP-100 | War frequency band. | §7.2 band holds in M2(g) and in the Rust batch. | §7.2 |
| DIP-101 | Alliance reliability band. | §7.2 band. | §7.2 |
| DIP-102 | Alliance structure is stable but not frozen. | §7.2 bands for count and persistence. | §7.2 |
| DIP-103 | Nuclear-use frequency band. | §7.2 band. | §7.2 |
| DIP-105 | Regime-change and annexation frequency bands. | §7.2 bands. | §7.2 |
| DIP-104 | Information mechanisms are load-bearing. | Ablations in §7.2: no crisis signaling raises war onsets ≥ 20%; perfect beliefs (all σ → 0) lower them ≥ 30%. | P-2, Fearon |

## 6. Content/data

| File | Schema | Owner |
|---|---|---|
| `content/core/dip/params.ron` | every [D] constant of §4 by section (relations weights and τ, access levels, lender rules, notice months, detection k, reputation α0/β0/half-life, intel constants, bargaining constants, ladder thresholds, tier thresholds, cadence, n_high_max) | WS-06 |
| `content/core/dip/archetypes.ron` | `[Archetype { id, weights: [f64; 6], risk, honor, tau, nuclear_threshold, def_share_base, domain_prior: [f64; 5], rnd_split: [f64; 3], space_priority }]` | WS-06 |
| `content/core/dip/archetype_rules.ron` | ordered `[Rule { if: { subject, government, stance, tier, claims }, archetype }]`, first match wins | WS-06 |
| `content/core/dip/clauses_by_kind.ron` | default clause sets per `AllianceKind` and per subject kind (§4.3.1) | WS-06 |
| `content/settings/<s>/ai.ron` (optional) | `[(PolityId, archetype)]` overrides | WS-06 |
| `content/settings/<s>/treaties.ron` (optional) | extra tick-0 treaties as `Treaty` drafts | WS-06 |
| WS-08a `alliances.ron`, `claims.ron`, `subjects.ron`, `start.ron` `stance` | read (tick-0 treaties, claims, patronage, stance prior) | WS-08a |

Validation (ARC-051 style): weights sum to 1 (± 1e-9); every archetype referenced by a rule exists; every polity resolves to an archetype; clause references resolve; tick-0 treaties pass DIP-021.

## 7. Verification

### 7.1 Tests and stubs
Unit tests per DIP- ID, named `dip_0NN_*`. Stubs until the owners host their policies: each `AI_POLICIES` entry defaults to `|_, _| vec![]` (WS-03/05/11 stability tests already run with their own rule-based stand-ins). WS-07's `wars.ron` scenario stub is retired when DIP-002 passes.

### 7.2 Batch bands (M2(g) and later the Rust batch; N = 200 runs, DATE setting, 1955–2060) [D, anchored as tagged]

| Metric | Band | Anchor |
|---|---|---|
| Interstate war onsets per run | median 15–85 (≈ 0.15–0.8/yr); ≥ 95% of runs in [5, 120] | 95 COW interstate wars in 1816–2007 [V: [Reiter, Stam & Horowitz 2016](https://batten.virginia.edu/revised-look-interstate-wars-1816-2007)] ≈ 0.49/yr [V: computed]; post-1945 decline debated [V: [Clauset 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC5834001)] |
| Crises per run | 5–30 per war (crises → war share 0.03–0.2) | > 2,400 MIDs in 1816–2014 [V: [Wikipedia, MID](https://en.wikipedia.org/wiki/Militarized_interstate_dispute)] ≈ 12/yr vs ≈ 0.5 wars/yr [V: computed] |
| Casus foederis honored | 0.60–0.90 of triggers | ≈ 0.75 [V: Leeds et al. 2000; Leeds 2003] |
| Direct war onsets between dyads with mutual believed C ≥ 0.3 | < 1 per 1,000 dyad-years | No direct US–Soviet war [R] |
| Democratic dyads | onset rate ≤ 0.2 × other dyads | [V: MID literature summary above] |
| NuclearUse in a run | ≤ 10% of runs; countervalue ≤ 2% | [D] (catastrophic, rare, not impossible) |
| Imposed regime changes (Impose + Restore) per run | median 2–15 | Roughly 100 foreign-imposed regime changes in 1816–2008 [R: Downes & Monten 2013], so a few per century among ~45 polities [D] |
| Annexations per run | unification pairs: P(any) 10–60%; other pairs: median 0, P(any) ≤ 15% | [D] (very hard, not impossible) |
| Active Defense treaties | always in [5, 40]; the start blocs (Northern Compact, Union Bloc) still active in 1990 in ≥ 70% of runs | [D] |
| War duration | median 3–24 months; frozen-conflict armistices ≤ 20% of wars | [R] most interstate wars are short |
| Relations health | share of pairs with \|aff\| > 0.95 < 10% at every decade; no non-finite values | R-2 |
| Ablations | DIP-104 | Fearon mechanisms |

The prototype plan is `prototypes/ai/PLAN.md` (M2(g)).

## 8. Proposals

### 8.1 Inbound proposals answered

| ID | From | Answer |
|---|---|---|
| P-06-C1 | WS-07 §8 | **Accepted with modifications.** `wars(world)` with two sides, `started`, `surprise` (§3.2), updated in R1 from orders; joiners enter by `JoinWar` in R1 and fight that tick, and never carry surprise. Surprise/warning rule: §4.7.3 (warning from public mobilization, deployments, open crises and ISR; probabilistic). Runtime ownership, settlements and transfers: §3.2, §4.7.5, per WS-07 §3.5, with this-tick lists written in R1 and R6. Macro force posture: the WS-07 stub adopted with aims-limited Attack (§4.10.2). Whole-polity promotion: §4.11. `forecast` on `combat_view_as_seen` views (§4.6.2). Modification: WS-06 starts no war in R6 (DIP-005); WS-07's R6-started-war rule stays valid but unused. Also: `owner(world, r)` comes from WS-06 (P-07-D1) |
| P-06b | WS-11 §8 | **Accepted.** `Basing`, `Transit`, `Access` clauses (§4.3.1) read through `has_clause`; hostility via `wars`/`hostile`; runtime ownership; espionage and the public baseline on `force.intel` (§4.5); `believed_deterrence` in costs and threat (§4.1.3, §4.6.3); `potential`/`matchup_odds` as the screen (§4.6.2); macro posture orders (§4.10.2). Occupation stays WS-07's. Needs `force_intel_truth` (P-11-D1) |
| P-06c | WS-11 §8 | **Accepted** as §4.8 (`NuclearUse`: relations, reputation, cascades, taboo, strategy refresh) and §4.1.2/§4.8 (`MobilizationDeclared`: threat, warning, refresh) |
| P-06a | WS-05 §8 | **Accepted with one modification.** `espionage_yield` (§4.5.3); export tiers as suggested plus an ally floor (`Sensitive`), `ExportPreference` floors and 0.1 hysteresis (§4.9.4); `intel_q` = Q_ij (§4.5.2); AI `RespondOffer` and aid offers (§4.9.4). Modification: AI contract types and `auto_design` use are **delegated** to WS-05's own policy under the §4.9.4 rule (P-05-D1), because the rules depend on WS-05 internals. Events read: §3.5 |
| P-06a | WS-08b §8 | **Accepted with modifications.** `SurveyAccess`, `Access` (resupply facilities), `ExtractionRights`, `SharedDiscovery` clauses (§4.3.1). "Intel observations of others' missions and facilities": launches and facilities are already public in WS-08b; WS-06 adds no space-specific intel model in the MVP (P-08b-D1) |
| OQ-G12 | WS-04 | **Yes**, with a cap and a cost: P-04-D1 |
| OQ-G13 | WS-04 | **Close for the MVP on the provisional rule** (economic status only; no faction tie-in). WS-06 has no communal channel: foreign support for communal factions is covert action, out of scope. P-04-D2 |
| OQ-S6 | WS-08b | **None in the MVP** (default kept). Post-MVP path: a `Concession { deposit, holder, share }` clause plus a `Nationalize` order (P-08b-D1 note) |
| OQ-F9 | WS-11 | **Answered:** every peace carries `Repatriation` (§4.7.5); WS-11's interim rule (return at war's end) is the same behavior |
| WS-03 §2.3 row | WS-03 | **Accepted:** a_ij, bailout lender and terms, sphere anchor (§4.2) |
| WS-04 §3.3 rows | WS-04 | **Accepted:** alignment, war_burden, war_started_tick, threat (§3.4); lobbies, `IndependenceDeclared`, `public_noise_sigma` consumed (§4.1, §4.5, §4.7.7) |
| WS-08a §3.6 | WS-08a | **Accepted:** alliances (tick-0 treaties), claims (dynamic), `stance` (fading prior). Chokepoints: peacetime closure is not modeled; in war they act through WS-11 blockade on `SeaLane` edges |

### 8.2 Edits to other documents (proposed, not made)

| ID | Owner | Document | Edit | Why |
|---|---|---|---|---|
| P-02-D1 | WS-02 | §3.2, §3.3, §3.4, §5 | Add world-level `dip: DipState` (owner WS-06; written in R1 and R6), `TreatyId(u32)`, `CrisisId(u32)`; WS-06 `OrderKind` variants (§3.3) and events (`CrisisOpened`, `CrisisClosed`, `WarDeclared`, `WarEnded`, `CasusFoederis`, `TreatySigned`, `TreatyLapsed`, `ViolationAlleged`, `SpyExposed`, `AiDecision`); subject ranges `dip.polity` (3 per polity) and `dip.compliance` (2, WS-05 binary encoding) after `force.intel`, both omitted by macro observers; `owner(world, r)` reads `dip.owner`; D2 runs `ai::decide` per AI polity with the fixed `AI_POLICIES` list (§3.7); `PolityView` exposes all of `dip` except other polities' `strategy`, `intel` rows and `macro_est` rows; the D2 + R6 budget split of §4.13; memory: `dip` ≈ 0.10 MB (pair breakdowns `Lazy`), beliefs ≈ 0.11 MB from the unassigned reserve (wartime ≈ 7.9 MB of 8) | §3.1–3.7 |
| P-02-D3 | WS-02 | §3.2, §3.3 R7, §3.8 | Polity death: R7 sets `alive = false` for every polity in `dip.absorbed` this tick and drops its detail blocks; dead polities issue no orders (D1/D2 reject them, already ARC-022), are skipped by every stage, and keep their ID slot; `PolityAbsorbed` event | §4.7.9 |
| P-02-D2 | WS-02 | §3.8, ARC-012 | `PolityView` exposes other polities' `gdp`, `population`, `gov_debt`, `treasury` but **not** their `military_power` or `orbital_assets` (beliefs carry those: `force.intel`); own values stay visible. As built, `PolityView::polities()` returns every polity's full `Aggregates`, which would let AI read true military power and bypass P-2 | P-2 |
| P-03-D1 | WS-03 | §2.2, §2.3, §3.6, §3.13 | New `intelligence` budget line (paid amount published); macro `def_share` = base × {1, 1.3, 2.0} by `macro_posture`; `Reparations` as an FX primary-income transfer payer → payee with arrears published; `Fund` lender at the world mean policy rate; pure `structural_truth(truth, j)` for intel observations | §4.2, §4.5, §4.7.5, §4.10 |
| P-03-D2 | WS-03 | new §3.x | Host `econ::ai_orders` with the §4.9.4 budget rule | §3.7 |
| P-03-D4 | WS-03 | §3.9, §3.13 | On an ownership transfer, move the region's share of population (cohorts) and capital, share = 1/n_land(owner) by default (WS-08a may add a region weight later), with breakdown terms. On absorption (`absorbed`), merge the whole block into the annexer (cohorts, capital by sector, household panel reweighted, resource holdings), repudiate the absorbed debt as a default event, and conserve population and capital within 1e-9 | §4.6.1, §4.7.9 |
| P-04-D1 | WS-04 | §4.6, §4.12, §3.3 (OQ-G12) | Read `patron_support_i` ∈ [0, cap] (WS-06: patron's AI choice, default = cap × σ(4·aff_patron,i) × reach, 0 if the patron is at war elsewhere with stance Total). Coup resolution: K_l += 0.5·patron_support; revolution: κ_loyal += 0.5·patron_support (so it also deters attempts); macro: success probability × (1 − 0.5·patron_support). A suppression with support > 0 emits `PatronIntervened` (WS-06 relations −0.1, §4.1.2) | OQ-G12; WS-04 §6.1b gap (a) |
| P-04-D2 | WS-04 | §8 | Close OQ-G13 for the MVP: economic-status proxies only; communal identity and foreign backing of communal factions are post-MVP (with covert ops) | OQ-G13 |
| P-04-D3 | WS-04 | §3.3, §3.4, §6.4 | Host `gov::ai_orders` (§4.9.4 rule); `gate_orders` covers `DeclareWar` (institutions with a `war` veto scope; PC 10 [D]; `JoinWar` under casus foederis PC 0); legitimacy effects of `BackDown` (−a_x as L impulse), territory loss (−0.1 × value share) and lost wars; expose `elected_executive` in `GovSummary` | §4.6.4, §4.9.4 |
| P-04-D4 | WS-04 | §3.3, §4.6, §4.9, §4.12 | Regime-change contract (§4.7.8): read `dip.regime_changes` in R5 (same tick) and apply `Impose { preset }` and `Restore` as forced reforms; keep one `prior` institutions-and-laws snapshot per polity; collaborator coalition by distance from the imposer's ethics center; L := 0.2 (Impose) or 0.5 (Restore); counterswing in the consolidation window restores `prior`; macro form Σ := −0.3; both emit the regime-change event | OQ-D2 |
| P-04-D5 | WS-04 | §4.6 | Annexation unrest: on `absorbed` (y, x), x's R* gains 0.5 × (y's population / x's new population), 0.2 for unification pairs, decaying with τ = 120 months; its breakdown term is labeled "annexation" | §4.7.9 |
| P-05-D1 | WS-05 | §3.10, §4.8 | Host `rnd::ai_orders` (§4.9.4 rule, incl. contract choice and `auto_design`); confirm `intel_q(i, j)` is per (observer, fielder); on absorption, call `espionage_yield(Field(f))` for every field the absorbed polity knew and make its designs `ReverseEngineer`-eligible for the annexer | §4.9.4, §4.7.9, P-06a |
| P-07-D1 | WS-07 | §3.2, §3.5 | `owner(r)` in `controller()` reads WS-06's `owner(world, r)`; joiners enter in R1 and fight that tick without surprise; the §4.10.1 stub becomes the fallback for WS-06's rule (§4.10.2) | P-06-C1 |
| P-08a-D1 | WS-08a | §3.6 | Note that WS-06 converts alliances to tick-0 treaties by kind, treats claims as the start of a dynamic list, and adds optional `settings/<s>/ai.ron` and `treaties.ron` (WS-06-owned) | §4.3.1, §6 |
| P-08a-D2 | WS-08a | `settings/date/claims.ron`, canon §160 claims list, WLD-012 | Add `("region.malay_north", "polity.sunda_baru", Irredentist)`: Sunda calls Patani Baru illegitimate (canon F-3 [V: DATE]), and the claim makes Sunda → Patani a unification pair (§4.7.9). Content only; the claim count goes 19 → 20 | §4.7.9 |
| P-08b-D1 | WS-08b | §3.4, §4.8, §4.9.5–4.9.6, §8 | `Survey` abroad needs `SurveyAccess`; `ExtractionRights` overrides first-extractor; `SharedDiscovery` publishes at once to parties; resupply "access clause" = `Access`; host `space::ai_orders` (§4.9.4); OQ-S6 stays None with the post-MVP `Concession` path | P-06a |
| P-11-D1 | WS-11 | §3.8, §4.10.3, §4.11, §4.8 | On absorption, remove the absorbed polity's units as captures (one of each design to the annexer's depot, the rest destroyed), return its personnel to WS-03 population and its bases in annexed regions to the annexer; expose pure `force_intel_truth(world, j) -> [f64; 6]`; read clauses through `dip::has_clause`; tick-0 overseas bases imply `Basing` (WS-06 generates them); never reject `SetWarheadProduction`, `NuclearTest`, `Deploy` or `BuildBase` on obligation grounds (DIP-024); host `force::ai_orders` (§4.9.4); WS-11's policy never emits `NuclearRelease` | P-06b, §4.4 |

## 9. Open questions

| ID | Question | Default until decided |
|---|---|---|
| OQ-D1 | Is affinity public (as here), or a belief subject per pair? | **Closed (Sean, 2026-11-29): default accepted.** Public. A per-pair belief would cost 47² subjects per observer |
| OQ-D2 | Non-territorial war aims in the MVP? | **Closed (Sean, 2026-11-29): yes.** Regime change (impose, liberate), puppets and forced sphere entry, with a WS-04 contract (§4.7.8, P-04-D4); resource rights count as territorial aims (§4.6.1) |
| OQ-D3 | May polities be conquered? | **Closed (Sean, 2026-11-29): possible but very hard** (§4.7.9), with an easier unification path for mutual-capital claims; puppets and forced sphere entry are the usual outcome instead |
| OQ-D4 | `n_high_max` = 6 including the player (WS-02 bench) | **Closed (Sean, 2026-11-29): default accepted.** 6 |
| OQ-D5 | Player delegation: run any subsystem's AI policy for the player as an advisor or autopilot? | **Closed (Sean, 2026-11-29): default accepted.** Post-MVP; the interface allows it |
| OQ-D6 | Nuclear taboo dynamics (§4.8) in the MVP? | **Closed (Sean, 2026-11-29): default accepted.** In; one scalar |
| OQ-D7 | Restoring an absorbed polity (a government in exile, liberation of its former regions)? | **Closed (Sean, 2026-11-29): default accepted.** Post-MVP. Dead polities keep their slot, so it can be added later without a format change |
| OQ-D8 | The capital-claim rule also makes Westmark ↔ Bothnia a unification pair (the divided-Germany analog). Intended? | **Closed (Sean, 2026-11-29): default accepted.** Yes; it follows from the data |

## 10. Sources

- Bargaining model: [Fearon 1995, Rationalist Explanations for War](https://www.cambridge.org/core/journals/international-organization/article/abs/rationalist-explanations-for-war/E3B716A4034C11ECF8CE8732BC2F80DD); [Powell 2006, War as a Commitment Problem](https://pages.ucsd.edu/~bslantchev/courses/pdf/powell-io2006.pdf); [Wikipedia: Bargaining model of war](https://en.wikipedia.org/wiki/Bargaining_model_of_war).
- Alliance reliability: [Leeds, Long & Mitchell 2000](https://econbiz.de/Record/reevaluating-alliance-reliability-leeds-brett-ashley/10010801511); [Leeds 2003](https://www.cambridge.org/core/journals/international-organization/article/abs/alliance-reliability-in-times-of-war-explaining-state-decisions-to-violate-treaties/EC9C08122EC24E9800F7AFE6000672E4); ATOP [Leeds et al. 2002](https://ideas.repec.org/a/taf/ginixx/v28y2002i3p237-260.html).
- War and dispute frequency: [Reiter, Stam & Horowitz 2016](https://batten.virginia.edu/revised-look-interstate-wars-1816-2007); [Clauset 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC5834001); [Wikipedia: Militarized interstate dispute](https://en.wikipedia.org/wiki/Militarized_interstate_dispute); audience costs (Fearon 1994) as cited in [Gibler & Miller 2024](https://ideas.repec.org/a/sae/compsc/v41y2024i4p463-481.html).
- Foreign-imposed regime change: Downes & Monten 2013, *Forced to Be Free?*, International Security 37(4) [R: count not checked].
- Repo: ADR-0008 (binary facts as logit beliefs), WS-05 §4.2.3 (binary evidence encoding), WS-07 §3.5–3.6, §4.2.8, §4.10, WS-11 §4.11–4.14, WS-04 §4.6, §4.11, §6.1b.
