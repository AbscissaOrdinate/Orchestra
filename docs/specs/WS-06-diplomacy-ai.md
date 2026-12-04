# WS-06 — Diplomacy, Intelligence & AI
Status: Draft v0.4 (revises Approved v0.3, Sean 2026-12-02, #193 S4; re-approval only for the rows v0.4 adds or changes, listed below, POAM #210) · Parent: ConOps v0.6 §2, §3 (AI polities, player automation, nonstate and proxy, diplomacy rows), §5 (P-1–P-4, P-6–P-8, P-11, P-12), §6 (Diplomacy & AI: Medium; intelligence, strategic forces, ISR, notifications rows), SYS-002, SYS-004, SYS-006–SYS-008, SYS-010–SYS-012 · Depends on: WS-02 Approved v1.5, WS-03 Approved v0.8, WS-04 Approved v0.6, WS-05 Approved v0.5 (v0.6 text), WS-07 Approved v1.1, WS-08a Approved v0.5 (D-17a), WS-08b Approved v0.6, WS-08c Approved v0.2, WS-09 Approved v0.2, WS-11 Approved v0.5 · Last updated: 2026-12-04
Tiering: Core 76 SHALL · Full 6 SHOULD · annex: `docs/specs/full/WS-06-full.md`

Tags: **[V]** verified (source linked, or computed and reproducible) · **[R]** recalled, not checked · **[D]** design choice (to be tuned in the M2(g) prototype, `prototypes/ai/PLAN.md`).

**v0.4 changes (response session, 2026-12-04; `prompts/response/WS-06.md`; Sean's answers: the recommendations, `prompts/response/README.md` §2 S4):**
- **One delegation contract with WS-02 (P-06-A1 accepted; P-02-D4 amended to match).** `ai::decide(view, set: SubsystemSet)`: WS-02's D2 passes every subsystem for an AI polity (WS-06 runs only `dip` for a macro one) and the player's `Auto` set whenever any player entry is not `Manual` (an empty set refreshes the player's strategy only). The mode lives in WS-02's `header.delegation`, which WS-02 applies in R1 (WS-02 v1.5 §3.3); `dip.delegation` is dropped. `ai::advise(view, subsystem) -> Vec<Order>` is what WS-02's `advise` calls (P-06-U1(a)). §3.1, §3.3, §3.7, §3.8; DIP-110, DIP-112 reworded.
- **Advisor rationale is Full (P-06-U1(b)):** new DIP-115, annex §A3.
- **Intelligence sightings (P-06-U2):** collection draws `Sighting`s of the target's tracked units into `dip.sightings`; WS-11 writes them to the collector's contact log (P-11-U1, P-11-D2). §4.5.4, new DIP-045 (Core). Other polities' sightings and rebel-support levels are hidden from `PolityView` (P-02-D5).
- **Core high-fidelity count (P-06-R4, D-17a):** `n_high_max` = 6 in Core and Full; budgets, the DIP-091 bench and the §7.2 nightly at player + 5 HF AI; tests, fixtures and CI smoke at `ai_high` 3. With six at the start, promotion waits for a high-fidelity polity's death (§4.11). DIP-071, 083, 091, 092 and OQ-D4 changed; P-10-D1 amended.
- **Text only:** DIP-068's pairs gain Sunda → Temasir and Ellisia → Kordana (P-06-W1); WS-04 alignment (P-06-G1: Unity intensity 1, `revolution_odds` signature, `JoinWar` gate, `elected_executive`); `Body`-scope `ExtractionRights` never covers Earth deposits (P-06-K1); resource consumers and `deposit_npv` are WS-08c's (P-06-S1).
- **Re-approval rows:** new DIP-045 (Core), DIP-115 (Full); changed DIP-068, 071, 083, 091, 092, 110, 112. Everything else stands as approved in v0.3.

**v0.3 changes (owner revision, 2026-11-30; prompts/WS-06.md, decisions D-2, D-4, D-9, D-13, D-16–D-18):**
- **Player delegation is Core (P-06-R1, accepted with changes; OQ-D5 reopened and closed by D-2).** Manual / Advisor / Auto per subsystem (§3.8). Whenever anything is delegated, WS-06 computes the player's `Strategy` from the player's own `PolityView` on the AI cadence. Auto runs the subsystem's `AiPolicy` in D2 as the player's orders (recomputed on replay, not logged; only `SetDelegation` is logged, D-18(f)). Advisor is a pure query that returns proposed orders and writes nothing. With every subsystem on Auto the player is an AI polity on the same code path (P-12, SYS-011). New DIP-110–113 (Core), DIP-114 (Full: player `Strategy` overrides).
- **Thin proxy support is Core (P-06-R2, accepted with changes; D-4).** `SetRebelSupport { target, level }` (§4.14) mirrors `patron_support`: capped by reach, paid out of the supporter's `intelligence` line, detected by the target through a third compliance family (`Subversion`) on the §4.4 evidence machinery, and judged by the same allegation and reputation rules. Colonial administrations are valid targets; success there is WS-04's independence path. WS-04 reads `rebel_support(world, j)` (P-04-R1; form proposed in P-04-D6). New DIP-120–123 (Core).
- **Batches restated (P-06-R3, applied with WS-10 via P-10-D1).** §7.2 gives each band's unit (world-runs, dyad-years, triggers), N, the live subsystem set, runtime at the SYS-008 ceiling, and smoke (CI) vs. nightly.
- **M2(b) S-12 accepted.** θ_kill and M_pause are defaults of the R&D `AiPolicy` (`rnd::ai_orders`, hosted by WS-05): §4.9.4 states the rule; values and their tuning live with WS-05 (P-05-D2).
- **Notifications (P-02-R3, P-02-R4, OQ-11).** §3.9 maps every WS-06 warning to a notification kind and names the always-on interrupt kinds WS-06 needs (P-02-D4).
- **Tiering pass.** Tier column; Core rows SHALL, Full rows SHOULD. First pass confirmed with these changes: DIP-060 narrowed to Core steps (alert, demonstration, retaliation); AI-initiated counterforce split out as DIP-085 (Full); macro treaty joining/leaving and macro `Align` aims split out as DIP-086 (Full); DIP-032 stays Full but the allegation trigger it relied on moves into DIP-033 (Core), since reputation and DIP-121 need it; Core scale per D-17 (player + 3 high-fidelity AI, ≤ 55 polities) in DIP-083, DIP-091, DIP-092. No merges; no ID reused. Nuclear taboo stays Core (one scalar).
- **Annex** `docs/specs/full/WS-06-full.md`: the Full nuclear step (AI-initiated counterforce) and the Full macro detail (treaty joining/leaving, `Align` aims).
- Stale inbound rows closed: P-06a (WS-05), P-06a (WS-08b), P-06b, P-06c, P-06-C1 were applied in v0.2 (§8.1).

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

**In scope (MVP):** pairwise relations (affinity, alignment, threat), spheres and the trade access matrix; treaties as clause objects, including overlapping alliances of three kinds; compliance monitoring with probabilistic detection and a repeated-game reputation; intelligence (public baseline, collection effort, espionage, counterintelligence) as `Observation` generators on other subsystems' subjects, plus unit sightings for contact logs (§4.5.4); crises, war declaration, alliance joining, surprise, war assessment, war termination, peace terms and runtime ownership; escalation to nuclear use; the AI framework (archetype × strength tier strategy, delegated subsystem policies) producing every D2 order; player delegation (Manual / Advisor / Auto per subsystem, §3.8); thin proxy support (`rebel_support`, §4.14); WS-06's notification kinds (§3.9); the macro-tier reduced form; whole-polity tier promotion.

**Core vs. Full.** Everything above is Core except: AI-initiated counterforce (§4.8 step 3), macro treaty joining/leaving and macro `Align` aims (§4.10.1), player `Strategy` overrides and Advisor rationale (§3.8), and two verification rows (DIP-032 false-alarm band, DIP-104 ablations). Full behavior text sits in the annex; every row stays in §5.

**Out of scope:** covert operations beyond espionage and `rebel_support` (sabotage, coups abroad, insurgency, civil war: WS-12, Full; regime change happens only through war, crisis, or a revolution that rebel support helped, §4.7.8, §4.14); leaders and personalities; detailed trade negotiation (tariff schedules are WS-03's); international organizations beyond a lender-of-last-resort stub; restoring an absorbed polity (OQ-D7); civil war.

## 2. Decisions

| # | Decision | Recommendation |
|---|---|---|
| 1 | AI architecture | **Hybrid.** WS-06 computes a per-polity `Strategy` (goals, threat list, posture, budget and domain priorities, treaty constraints) and makes every diplomatic decision. Each subsystem owns an `AiPolicy` function that turns `Strategy` + its own view into its own orders. One fixed, hand-written policy list; no trait objects (§3.7) |
| 2 | Treaty schema | **A treaty is a list of typed clauses.** *Permission* clauses (basing, transit, access, survey, extraction rights) are read by other subsystems' order validation and can't be violated. *Obligation* clauses (defense, arms limits, test ban, demilitarization …) are never enforced by order rejection: they are monitored, breaches are detected probabilistically through beliefs, and detection moves reputation (§4.3–4.4) |
| 3 | Bargaining model | **Fearon-style crisis bargaining on beliefs.** p (win probability) from the believed potential index, refined by WS-07 `forecast` on as-seen views; costs in GDP-years including believed nuclear deterrence; a three-step crisis protocol (demand → response → war or back down) that reveals information; a preventive-war term for shifting power; war ends when updated beliefs open a bargaining range (§4.6–4.7) |
| 4 | Intel collection | **One form for all subjects:** quality Q_ij = (effort / target reference)^½ × (1 − CI_j), noise σ = σ₀/√(1 + Q), the same shape as WS-11 ISR. Public baseline for everyone; effort-driven collection and standing espionage operations on top (§4.5) |
| 5 | Archetypes and tiers | **Six content archetypes × four strength tiers** weighting six goals. Macro polities run the same relation dynamics and decision formulas on stored noisy estimates, quarterly and only for a handful of dyads (§4.9–4.10) |

### 2.1 Options and trade-offs (condensed)

**D1 — AI architecture.** (a) A central utility AI that issues every order needs WS-06 to know every subsystem's order semantics and validity rules, which duplicates five specs (P-8 says avoid parallel models). (b) Fully independent subsystem AIs can't coordinate: the budget wouldn't know a war is coming, and forces wouldn't know which neighbor is the threat. (c) Hybrid: WS-06 owns *intent* (who is a threat, how much to spend on defense, which domains, what not to do because of treaties), each subsystem owns *execution*. → (c). The interface is one struct, so a subsystem's rules can be replaced without touching WS-06. The player delegates any subsystem to the same policy (Core since v0.3, D-2; §3.8), so delegation, AI-only batches and simulated starts share one path (P-12).

**D2 — Treaty schema.** (a) Fixed treaty types (alliance, NAP, arms control) are simple but can't express overlaps (a defense pact that also grants basing). (b) Clause lists compose. (c) Scripted treaties are out of scope. → (b). The permission/obligation split is the key simplification: a permission is a capability check (no clause → order rejected), so it never needs monitoring; an obligation is a promise, so it can be broken, which is where detection and reputation matter. Enforcing obligations by order rejection would remove the interesting choice (cheat or comply) and make detection pointless.

**D3 — Bargaining.** (a) A war-weariness/opinion threshold (Paradox-style) is legible but explains nothing. (b) Full game-theoretic equilibrium solving is too costly and brittle. (c) Fearon's three mechanisms as rules: private information (beliefs differ, so both can be optimistic), commitment problems (shifting power), and indivisibility (skipped: regions are discrete but bundles are divisible enough) [V: [Fearon 1995](https://www.cambridge.org/core/journals/international-organization/article/abs/rationalist-explanations-for-war/E3B716A4034C11ECF8CE8732BC2F80DD)]. Powell's account of prolonged war as a commitment problem [V: [Powell 2006](https://pages.ucsd.edu/~bslantchev/courses/pdf/powell-io2006.pdf)] backs the preventive term. → (c), because it gives the right causal levers: better intelligence and crisis signaling reduce war; secrecy and rapid growth increase it.

**D4 — Intel.** (a) Per-subsystem intel models multiply mechanics. (b) One quality scalar per observer–target pair, mapped to noise by one formula, reused for HUMINT, espionage hazard, WS-05 `intel_q` and compliance detection. → (b), matching WS-11's ISR form so the two sources pool naturally in I1.

**D5 — Archetypes.** (a) Per-polity hand-tuned AIs don't scale to 47 polities or new settings (P-6, SYS-007). (b) Content archetypes with goal weights, assigned by a content rule table from start-state fields and overridable per setting. → (b). Strength tier changes reach and weights, not the formulas, so a polity that grows changes behavior without a new archetype.

## 3. Interfaces

### 3.1 Stage placement (WS-02 §3.3)

| Stage | WS-06 function | Writes | Reads (stage-start unless noted) |
|---|---|---|---|
| D2 AiDecide | `ai::decide(view, set) -> Vec<Order>`, called by WS-02 per AI polity and for the player when any player entry is not `Manual` (§3.7, §3.8): strategy refresh, then the policies in `set` | `orders` queue | `PolityView` only (ARC-012) |
| (between ticks) | `ai::advise(view, subsystem) -> Vec<Order>`, called by WS-02 `advise` for the player's Advisor subsystems (§3.8); pure, outside the pipeline | nothing | the player's `PolityView` |
| R1 ApplyOrders | `dip::apply_order` for WS-06 variants (§3.3). `SetDelegation` is WS-02's (`header.delegation`, WS-02 §3.3) | `dip` | all; WS-04 `gate_orders` for `DeclareWar` and `JoinWar` (P-04-D3, §3.3) |
| R6 External | `dip::update` (§4.1–4.8 mechanics: relations, reputation, compliance evidence, intel, sightings, espionage, war accounting, independence) | `dip`; `Observation`s; events | R5b-committed `force`, `gov`, `econ`; `engagements` of the **previous** tick (this tick's are written by WS-07 in the same stage) |
| R6b | none; WS-07 `apply_control` reads `dip.settlements` and `dip.transfers`; WS-11 reads `dip.sightings` into contact logs (P-11-D2) | — | — |

Rules: **WS-06 makes no AI decision outside D2, and starts no war in R6** (DIP-005). Alliance cascades are `JoinWar` orders issued in D2 of the next tick, so they fight from tick t + 1, which is WS-07's R6-started timing without an R6 decision. `dip.settlements`, `dip.transfers` and `dip.sightings` hold this tick's entries: R1 replaces the first two (and empties `sightings`), R6 appends, and WS-07 and WS-11 read them at R6b stage start (WS-07 §3.5, CBT-063; §4.5.4).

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
    pub sightings: Vec<Sighting>,                   // this tick: R6 collection draws, read by WS-11 in R6b (§4.5.4, P-11-D2)
    pub regime_changes: Vec<RegimeChange>,          // this tick; read by WS-04 in R5 (P-04-D4)
    pub absorbed: Vec<(PolityId, PolityId)>,        // this tick: (absorbed, by); R7 sets alive = false (P-02-D3)
    pub rep: Vec<Reputation>,             // per polity: kept, broken, ρ (Tracked)
    pub intel: Vec<IntelState>,           // per polity: priority weights, espionage ops, Q row (Tracked, HF)
    pub strategy: Vec<Option<Strategy>>,  // per AI polity, and the player while any WS-02 `header.delegation` entry is not Manual (§3.7, §3.8)
    pub rebel: Vec<RebelOp>,              // standing rebel support, sorted by (supporter, target) (§4.14)
    pub tier: Vec<StrengthTier>, pub archetype: Vec<ArchetypeIdx>,   // every polity, the player included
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
pub struct Sighting { pub observer: PolityId, pub region: RegionId, pub domain: Domain, pub echelon_est: Echelon,
                      pub owner_est: Option<PolityId>, pub q: f32 }   // §4.5.4; no unit ID; q gives WS-09's reliability letter
pub struct RebelOp { pub supporter: PolityId, pub target: PolityId, pub level: f64, pub since: Tick, pub funded: f64 }   // §4.14
```

The player's delegation modes are not in `dip`: they are WS-02's `header.delegation` (v0.4, P-06-A1). `PolityView` hides other polities' `strategy`, `intel` rows, `macro_est` rows (P-02-D1), and, since v0.4, `rebel` ops where the viewer is not the supporter and `sightings` where it is not the observer (P-02-D5; P-2). `War` carries WS-07's four fields (`id`, `sides`, `started`, `surprise`) exactly; the rest is WS-06's own. Memory ≈ 0.14 MB at 55 polities (aff, memory, trade policy ≈ 51 KB; `macro_est` ≈ 24 KB; treaties, wars, crises, strategies, rebel ops ≈ 55 KB; sightings ≈ 11 KB: ≤ 6 observers × ≤ 5 targets × ~30 per cycle × ~12 B) [D: arithmetic]; pair-level breakdowns are `Lazy`, rebuilt by one-tick replay (WS-02 §3.5), so they add no snapshot size.

### 3.3 Orders (WS-06 variants of `OrderKind`)

| Order | Effect (R1) | Rejected (event) when |
|---|---|---|
| `IssueDemand { target, aims: Vec<WarAim>, deadline }` | Opens a crisis; public `CrisisOpened` | A `Regions` region not owned by target or not claimed by the issuer; a `Resources` deposit not held by target; `Annex` (never demanded, §4.7.9); `Liberate` of a client the target doesn't patronize; open crisis between the pair; at war with target |
| `RespondDemand { crisis, concede: Vec<WarAim> }` | Target's answer: everything = accept; a subset of regions or deposits, or a lower `Align` rung, = counter-offer; empty = reject | Not the target; an aim not demanded (or above the demanded rung); crisis closed |
| `ResolveCrisis { crisis, action: Accept \| BackDown }` | Challenger closes the crisis: `Accept` signs a `Peace`-kind treaty carrying the conceded aims' terms (§4.7.5); `BackDown` closes it | Not the challenger. Deadline passed with no order: automatic `BackDown` |
| `DeclareWar { target, aims, surprise }` | Creates a `War`; fights this tick (CBT-020); §4.7.3 surprise rule; WS-04 gate (P-04-D3) | Already at war with target; gate blocked; an aim invalid as for `IssueDemand` (`Annex` is allowed as an aim) |
| `JoinWar { war, side }` / `LeaveWar { war }` | Adds the polity to a side (fights this tick) / separate white peace for a joiner | Joining both sides; a principal leaving; WS-04 gate blocked: a join honoring a casus foederis passes the ethics box only, at PC 0 and outside `war` vetoes; any other join is gated as `DeclareWar` (WS-04 §3.4, P-06-G1) |
| `OfferPeace { war, terms: PeaceTerms }` / `RespondPeace { offer, accept }` | Offer by a side leader (lapses after 3 ticks); acceptance applies §4.7.5 | Not a side leader; terms cede a capital outside `Annex`; `Annex` before its §4.7.9 condition holds |
| `ProposeTreaty { draft }` / `RespondTreaty { proposal, accept }` | Treaty enters force when every party has accepted; proposals lapse after 6 ticks | Clause references unknown entity; party not alive; permission clause granted by a non-host |
| `WithdrawTreaty { treaty }` | Status `Notice`; lapses after `notice_months` (content per kind) | Not a party |
| `SetTradePolicy { target, level }` | Sets `trade_policy` | — |
| `SetIntelPriority { weights }` / `SetEspionage { target, scope: Option<EspScope> }` | §4.5 | Weight < 0; scope requires a range the issuer omits |
| `SetStrategy { strategy }` | Stores the polity's `Strategy` (AI cache, §3.7; the player's when delegated, §3.8) | Issued by the player from the input log (Core: player overrides are Full, DIP-114; reason `NotInCore`) |
| `SetRebelSupport { target, level }` | Sets or ends (level 0) the standing `RebelOp` (§4.14) | Target is the issuer, dead, or the issuer's own client under `Patronage`; level ∉ [0, 1] |
| `SetDelegation { subsystem, mode }` (WS-02's own variant and state, WS-02 §3.3; listed here because §3.8 depends on it) | WS-02 sets `header.delegation[subsystem]` in R1; WS-06 sees it from the next tick's D2 through the `set` WS-02 passes to `ai::decide` | Issuer is not the player (WS-02 D1) |

Other subsystems' orders that WS-06's own policy emits: WS-05 `SetExportPolicy`, `OfferAcquisition`, `RespondOffer` (P-06a); WS-11 `NuclearRelease` (§4.8) and, for force-promoted macro polities, `Deploy` (§4.10.2); WS-03 `DrawBailout` is WS-03's own policy. WS-02 `SetTier` (§4.11).

### 3.4 Outputs to other subsystems

| To | Item | Form |
|---|---|---|
| WS-02/07/11 | `wars(world) -> Vec<&War>` (active), `hostile(world, i, j) -> bool`, `hostility_set(world, i) -> Vec<PolityId>` | pure; stage start |
| WS-07, WS-11, WS-08b, WS-09 | `owner(world, r) -> Option<PolityId>` (runtime ownership); `settlements`, `transfers` | pure; §4.7.5 |
| WS-11, WS-08b, WS-08c | `has_clause(world, host, guest, ClauseKind) -> Option<&Clause>` for `Basing`, `Transit`, `Access` (WS-11, WS-08b) and `SurveyAccess` (WS-08c); `extraction_rights(world, deposit) -> Option<PolityId>` (WS-08c deposit owner; WS-08b extractors), which ignores `Body`-scope clauses for Earth deposits (P-06-K1, §4.3.1) | pure |
| WS-03 | `access(world, i, j) -> f64` (a_ij); `bailout_offer(world, i) -> Option<BailoutOffer>`; `sphere_anchor(world, i) -> Option<PolityId>`; `macro_posture(world, i)` for macro `def_share`; reparations flows (P-03-D1) | pure; previous tick |
| WS-04 | `alignment(world, i, j)`, `threat(world, i, j)`, `war_burden(world, i)`, `war_started_tick(world, i)`, `patron_support(world, i)` (P-04-D1), `rebel_support(world, j) -> f64 ∈ [0, 1]` (§4.14, P-04-R1, P-04-D6); `regime_changes` and `absorbed` (this tick, P-04-D4, P-04-D5) | pure; previous tick (WS-04 R5 reads stage start), except this-tick lists |
| WS-02 notifications | §3.9 kinds, emitted in R1 and R6 through the WS-02 contract (P-02-R4) | this tick |
| WS-02 `advise` → client (WS-09) | `ai::advise(view, subsystem) -> Vec<Order>` (§3.8; WS-02 `advise(world, subsystem)` builds the player's view and returns this); Full: `ai::advise_explained` (DIP-115) | pure query |
| WS-05 | export tiers via `SetExportPolicy`; `intel_q(world, i, j) = Q_ij` (§4.5.2); espionage calls to `rnd::espionage_yield` | §4.5 |
| All AI policies | `Strategy` (§3.7) | in memory in D2; stored via `SetStrategy` |
| UI | treaties, crises, wars, reputation, access, relations with breakdowns; `AiDecision` events (§4.12) | — |

### 3.5 Inputs consumed

| From | Item | Used in |
|---|---|---|
| WS-02 | `PolityView`; `Aggregates` public subset (P-02-D2) | everything in D2 |
| WS-03 | public credit rating, RER, trade dependence by partner `dep_ij`, FX reserves in months of imports, `internal_security` and `intelligence` paid amounts (P-03-D1), GDP | §4.1, §4.2, §4.5 |
| WS-04 | `GovSummary` (institutions, ethics center, regime age, crisis flags; `elected_executive` = `Elected` succession, universal franchise and φ ≥ 0.7, WS-04's definition, P-06-G1; `prior`), `lobbies (j, Π_j)`, `public_noise_sigma`, truth L, R, Σ (for observations only), `IndependenceDeclared`, coup and revolution events; pure `revolution_odds(b: &GovBelief, rebel_support) -> f64` (§4.14.4) | §4.1, §4.5, §4.9, §4.14 |
| WS-05 | `DesignFielded`, `ArmsDeal`, `LicenseGranted`, `DeliveryHalted`, `ContractorDistress`, `rnd::espionage_yield`, `market_quotes`, `believed_stats` | §4.1, §4.5, §4.9 |
| WS-07 | `forecast` (pure), `controller(world, r)`, `RegionControlChanged`, `engagements` (losses, previous tick in R6) | §4.6, §4.7 |
| WS-08a | `alliances.ron` (tick-0 treaties), `claims.ron`, `subjects.ron`, `stance`, chokepoints, region graph | §4.1–4.3, §5 |
| WS-08b | facility ownership, launches (public) | §4.3 |
| WS-08c | discovery events; `deposit_npv(view, d)` (believed NPV, WS-08c §3.6; P-06-S1) | §4.3, §4.6.1, §4.9.4 |
| WS-11 | `potential`, `matchup_odds`, `deterrence`/`believed_deterrence`, `combat_view_as_seen`, `isr_coverage`, `force_intel_truth` (P-11-D1), `sighting_truth` (P-11-D2, §4.5.4), public `MobilizationDeclared`, `NuclearTest`, `NuclearUse`, `UnitDeployed`, `BaseOpened` | §4.5–4.8 |

### 3.6 Belief subjects (P-02-D1)

Two new WS-02 subject ranges, after `force.intel`, both **omitted by macro observers** (macro polities use `macro_est`, §4.10):

| Range | Subjects per observed polity | Scale | Truth | Sources |
|---|---|---|---|---|
| `dip.polity` | 3: legitimacy L, unrest R (Logit), net support Σ (Linear) | as listed | WS-04 `GovSummary` | public baseline, HUMINT, espionage (§4.5) |
| `dip.compliance` | 3: "violating a Strategic obligation", "violating a Presence obligation", "supporting rebels against me or my client" (`Subversion`, §4.14; observed only by the target and its patron) | WS-05 §4.2.3 binary mixture (works ↔ violating) | §4.4.1, §4.14 | §4.4.2 evidence |

Memory ≈ 6 HF observers × 55 × 6 × ~80 B ≈ 0.16 MB at Core scale (player + 5 HF AI, D-17a; the same as Full); ≈ 0.11 MB at test scale (`ai_high` 3), taken from WS-02's unassigned belief reserve [D: arithmetic]. ADR-0008 already names "does polity X violate clause Y" as a logit-scale belief [V: repo `docs/adr/0008-belief-representation.md`].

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
pub const AI_POLICIES: &[(Subsystem, AiPolicy)] = &[     // fixed order = WS-02 `Subsystem` order; owners implement their own entry
    (Subsystem::Dip, dip::ai_orders), (Subsystem::Eco, econ::ai_orders), (Subsystem::Gov, gov::ai_orders),
    (Subsystem::Rnd, rnd::ai_orders), (Subsystem::Frc, force::ai_orders), (Subsystem::Spc, space::ai_orders),
];
pub fn decide(view: &PolityView, set: SubsystemSet) -> Vec<Order>;      // D2 (P-06-A1)
pub fn advise(view: &PolityView, subsystem: Subsystem) -> Vec<Order>;   // between ticks; WS-02 `advise` returns it (§3.8)
```

`SubsystemSet` is WS-02's bit set over `Subsystem` (`ALL`, `EMPTY`, `one(s)`, `contains`; P-02-D4). Who passes what (WS-02 D2, P-06-A1):

| Caller | `set` | What `decide` does |
|---|---|---|
| AI polity, high fidelity | `ALL` | strategy refresh if due, then every policy |
| AI polity, macro | `ALL` | strategy refresh if due, then `dip` only: `decide` intersects `set` with {`Dip`} for macro polities (§4.10), so the tier rule lives here |
| Player, any entry not `Manual` | the `Auto` entries of `header.delegation` (may be `EMPTY`) | strategy refresh if due, then the policies in `set`; with `EMPTY` (Advisor only) it refreshes the strategy and emits no other order |
| Player, all `Manual` | not called | nothing: no strategy is computed (`dip.strategy[player]` is `None` if the player never delegated, else its last value, unused until the next delegation) |

`ai::decide(view, set)`: if the strategy is due (every 3 ticks, staggered by `PolityId mod 3`; on a trigger in §4.9.3; or when none is stored or the stored one is more than 3 ticks old), recompute it and emit `SetStrategy`; then call each policy in `AI_POLICIES` order whose subsystem is in `set`, with the fresh strategy in memory, wrapping every `OrderKind` in an `Order` for this polity and tick. `ai::advise` is the same call for one subsystem with RNG purpose ADVISE, the refreshed strategy kept in memory only and no `SetStrategy` emitted (§3.8).

**D2 order generation, every subsystem** (default rules in §4.9.4; each owner hosts and may refine its rule, P-03-D2, P-04-D3, P-05-D1, P-08b-D1, P-11-D1):

| Subsystem | Orders the AI emits | Strategy inputs | Cadence |
|---|---|---|---|
| WS-06 `dip` | all §3.3 orders; WS-05 `SetExportPolicy`, `OfferAcquisition`, `RespondOffer`; WS-11 `NuclearRelease`; `SetTier`; macro `Deploy` | — (it writes the strategy) | strategy cadence; responses every tick |
| WS-03 `econ` | `EnactBudget`, `AdjustTax`, `SetMonetary`, `Supplemental`, `DrawBailout`, `IndustrialConversion` | `def_share_target`, `stance`, intelligence share | budget once a year; others monthly |
| WS-04 `gov` | `FormCoalition`, `SetLaw` (conscription, nuclear posture), `SetUnity`, `SetSpoils` | `stance`, `warhead_target` | on election; quarterly |
| WS-05 `rnd` | `StartDevelopment`, `StartDesign` (`auto_design`), `Procure`, `RequestAcquisition`, `ReverseEngineer`, `SetProjectFunding`, `CancelProject` | `rnd_split`, `domain_weights`, threats | monthly, slot-driven |
| WS-11 `frc` | `RaiseUnit`, `RefitUnit`, `SetUnitStatus`, `Decommission`, `Deploy`, `Mobilize`, `SetWarheadProduction`, `BuildBase`, `Rebase`, `TransferMunitions` | `stance`, `alert`, `fronts`, `war_aims`, `domain_weights`, `warhead_target`, constraints | monthly; force plan yearly |
| WS-08b `spc` (hosted by WS-08b; its resource orders call WS-08c's rule, P-06-S1) | `Launch`, `Survey`, `DevelopDeposit`, `BuildFacility` | `space_priority`, `domain_weights[Space]` | quarterly |

### 3.8 Player delegation (P-06-R1, D-2, D-18(f)(h), SYS-011, P-12)

The player sets a mode per `AI_POLICIES` entry (one per WS-02 `Subsystem`) with `SetDelegation { subsystem, mode }`: a WS-02 order, logged in the input log, applied by WS-02 in R1 to `header.delegation` and effective from the next D2 (WS-02 §3.3; v0.4, P-06-A1). All entries start `Manual`. WS-06 reads the modes only through the `set` WS-02 passes to `ai::decide` (§3.7) and through the client's choice of Advisor calls.

| Mode | D2 for that subsystem | Orders | In the input log |
|---|---|---|---|
| `Manual` | nothing | the player's own | yes (player orders) |
| `Advisor` | nothing for that subsystem (the strategy still refreshes); the client calls WS-02 `advise` → `ai::advise(view, subsystem)` between ticks | proposals only; the ones the player keeps (as is or edited) are submitted as ordinary player orders | the kept orders, as player orders |
| `Auto` | the subsystem's `AiPolicy` runs for the player | issued as the player's orders, through the same gate (ARC-022) | no: recomputed on replay from state (D-18(f)) |

Rules:
1. **Strategy from the player's beliefs.** While any entry is `Advisor` or `Auto`, WS-02 calls `ai::decide` for the player with its `Auto` set (possibly empty), and it runs exactly as for a high-fidelity AI polity: the same `PolityView` (the player's beliefs, ARC-012), the same cadence, stagger and triggers (§4.9.3), its archetype and tier (the rule table assigns the player one like everyone else), and it emits the player's `SetStrategy`. When every entry is `Manual`, no strategy is computed (no cost); `dip.strategy[player]` is `None` if the player never delegated, otherwise it keeps its last value, unused, and the next delegation finds it due at once (it is older than 3 ticks, §3.7) (v0.4: WS-06 is not called while all entries are `Manual`, so it can't clear it).
2. **Auto.** Policies run in `AI_POLICIES` order, and only the `Auto` ones emit. `dip` on `Auto` covers every §3.3 decision, including casus foederis, demands to the player and peace offers; with `dip` not on `Auto`, the player answers those (silence counts as refusal, §4.7.2).
3. **Advisor.** WS-02 `advise(world, subsystem)` builds the player's view and returns `ai::advise(view, subsystem) -> Vec<Order>` (P-06-U1(a)): it takes the stored player strategy (refreshed in memory first if it is due, with no `SetStrategy`), runs that one policy, and returns its orders wrapped for the player at `header.tick`. It writes no state and draws from RNG purpose ADVISE (§4.12), so it can never collide with a sim stream: calling it any number of times leaves the state hash unchanged. Up to the softmax draw it proposes what `Auto` would issue.
4. **All Auto = AI polity.** With every entry `Auto`, the player's D2 is the same call an AI polity gets, so a run is an AI-only run (SYS-011) and AI-only batches and simulated starts use this path (P-12, D-18(h)).
5. **Full (DIP-114):** player-edited intent (a player `SetStrategy` that pins chosen fields until the player clears them). Core rejects a player `SetStrategy` (§3.3); the field shape is unchanged.
6. **Full (DIP-115, annex §A3; P-06-U1(b)):** `ai::advise_explained(view, subsystem) -> Vec<(Order, Breakdown)>` returns, per proposed order, the policy's utility terms for the Advisor memo (WS-09 UI-129). Core `ai::advise` is unchanged.

Cost: the player is one of the six high-fidelity polities in the §4.13 D2 budget (Core scale: player + 5 HF AI, D-17a).

### 3.9 Notifications (P-02-R4, SYS-012; interrupts P-02-R3, OQ-11)

WS-06 emits through the WS-02 notification contract (kind, severity, subject, tick, source, breakdown link). Notifications go to the polities named (the player sees its own); `AiDecision` is an explain record, not a notification. Kinds, proposed to WS-02 in P-02-D4:

| Kind | Raised when (for polity x) | Severity | Breakdown link | Interrupt |
|---|---|---|---|---|
| `dip.war_declared` | a `War` starts with x or an ally of x on a side (R1) | Critical | war aims; the declarer's `AiDecision` if public cause | **always on** if x is a principal |
| `dip.casus_foederis` | an ally of x is attacked and x must decide within 3 ticks (§4.7.2) | Critical | treaty, U_join vs U_stay (if delegated) | **always on** unless `dip` is `Auto` |
| `dip.crisis_demand` | x is the target of `IssueDemand` (deadline in the payload) | Critical | aims and their V_y | **always on** unless `dip` is `Auto` |
| `dip.peace_offered` | x's side leader receives an `OfferPeace` (lapses after 3 ticks) | Warning | terms and their V_y | **always on** unless `dip` is `Auto` |
| `dip.nuclear_use` | any `NuclearUse` in the world | Critical | user, target, escalation step | **always on** |
| `dip.surprise_warning` | x's warning score w against a rival first exceeds 0.5 (§4.7.3) | Warning | w components | selectable |
| `dip.crisis` | a crisis opens or closes between other polities that x is allied to or threatened by | Info | — | selectable (with "war or crisis") |
| `dip.violation_alleged` | an allegation names x as accuser or accused (§4.4.3; `Subversion` included, §4.14) | Warning | evidence posterior, treaties | selectable |
| `dip.treaty_violation_suspected` | x's p(i violating F) crosses 0.5 upward, before allegation | Info | evidence posterior | selectable |
| `dip.treaty_proposed` | x receives a `ProposeTreaty` (lapses after 6 ticks) | Info | clauses | selectable |
| `dip.treaty_lapsed` | a treaty of x enters `Notice` or lapses | Info | cause | selectable |
| `dip.spy_exposed` | an operation by or against x is exposed (§4.5.3) | Info | — | selectable |
| `dip.regime_imposed` / `dip.polity_absorbed` | a regime change or absorption anywhere | Info (Critical if x is the target) | terms | always on if x is the target |
| `dip.tier_changed` | x's strength tier changes | Info | score | — |

Always-on kinds WS-06 needs (OQ-11, P-02-D4): `dip.war_declared` (x a principal), `dip.nuclear_use`, `dip.regime_imposed` and `dip.polity_absorbed` when x is the target, and, while `dip` is not `Auto`, the three deadline kinds `dip.casus_foederis`, `dip.crisis_demand`, `dip.peace_offered`, because the player's silence decides them. Every warning band in this spec maps to a kind above (DIP-130).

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
| `SurveyAccess { host, guest }` | P | `Survey` in host regions (WS-08c, P-06-S1) | WS-08b P-06a |
| `ExtractionRights { holder, scope: Deposit \| Body }` | P | only the holder (or its licensees) may build extractors on the scope; overrides first-extractor (WS-08b OQ-S3); WS-08c makes the holder the deposit's owner. `Body` scope covers only that body's off-Earth deposits: `extraction_rights(world, d)` ignores a `Body` clause for an Earth deposit, so Earth rights are always per deposit, as `Resources` aims produce (P-06-K1) | WS-08b P-06a, WS-08c §4.6 |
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

**4.4.1 Truth.** For each polity i and obligation family F ∈ {Strategic, Presence}: the violation magnitude m_iF = max over i's active F-clauses of the clause's excess: ArmsLimit (quantity − cap)/max(cap, 1); TestBan, NonProliferation, NoOrbitalWeapons 1 while the breach persists (12 months after a test); Demilitarized (Σ I_u of i's units in the regions + base levels) / (0.05·I_i,Land + 1). Violating iff m_iF > 0. A third family, `Subversion`, is directed: m_i→j = level of i's `RebelOp` against j, whether or not a treaty exists (§4.14). Commitment-family clauses are judged on public actions (a declaration, a refusal, a trade policy), so they need no detection: the event is the evidence.

**4.4.2 Evidence (P-2).** For each HF observer j that is party to a treaty with i containing an F-clause, every tick, one draw (stream DETECT):

```
p_d     = 1 − exp(−(k0_F + k1·Q_ji + k2·c_ji) · min(m_iF, 3))   if violating
p_fp    = 0.002                                                    if not (false alarms)
p̂_d    = same formula at m = 1                                    (j's model: it doesn't know m)
hit     → binary evidence with LR = p̂_d / p_fp
no hit  → binary evidence with LR = (1 − p̂_d) / (1 − p_fp)
```

k0 = 0.02 (Strategic), 0.05 (Presence); k1 = 0.1; k2 = 0.05 [D]; c_ji is WS-11 ISR coverage (§4.14.1 there). For `Subversion` (§4.14) the observers are the target j and, if j is a client under `Patronage`, its patron; every polity i is monitored, and the rate uses j's counterintelligence in place of collection: (k0_S + k_ci·CI_j)·min(m, 3), k0_S = 0.03, k_ci = 0.1 [D]. A macro observer has no belief range, so it alleges at its first hit (no false alarms). Evidence is pushed as WS-05 §4.2.3 binary observations on `dip.compliance` subject (i, F), so the posterior is exact under j's model. A public `NuclearTest` under TestBan is LR 10⁴ to every HF observer. Prior p = 0.05 for every subject at worldgen [D].

**4.4.3 Allegation and reputation.** When j's p(i violating F) first reaches 0.9 (re-armed below 0.5), j alleges: public `ViolationAlleged { accuser, accused, family, treaties }`. False alarms are possible by design (misperception crises). Reputation is a public Beta mean [D]:

```
ρ_i = (α0 + K_i) / (α0 + β0 + K_i + B_i),    α0 = 4, β0 = 1 (prior 0.8); K, B decay with half-life 240 months
K_i += 1 per casus foederis honored; += 0.1 per active obligation treaty-year with no allegation
B_i += 1 per allegation by ≥ 2 accusers or on public evidence, 0.5 per single-accuser allegation
       (a Subversion allegation counts 1 if i and j share a NonAggression, Consultation or MutualDefense clause);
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

**4.5.4 Sightings (v0.4, P-06-U2; contact log WS-11 P-11-U1, D14 of WS-09).** Collection also locates units. On each collection draw (§4.5.2: every 3 ticks, staggered by target), for HF observer i and target j with w_ij > 0, WS-06 walks j's tracked units in WS-11 `sighting_truth(world, j)` order (pure, truth, sorted by unit id; P-11-D2) and draws once per unit (stream SIGHT, entity i·65,536 + j) [D]:

```
p_s = 1 − exp(−k_s·Q_ij),   k_s = 0.1        (Q 1 → 10% of j's units per cycle; Q 4 → 33%; 0 without effort)
e   = 0.5 / √(1 + Q_ij)                       (degraded report: echelon off by one step, up or down 50/50; owner unidentified)
hit → Sighting { observer: i, region, domain, echelon_est, owner_est: Some(j) or None if degraded, q: Q_ij }
```

Region and domain are reported true: a sighting is a located report, and position error is not modeled [D]. Units at home and abroad count alike. A macro target with no tracked units yields none (force-promoted ones do). Sightings go to `dip.sightings` (this tick's list, §3.1); WS-11 owns the contact log and writes each as `source: Intel` with its `q`, kept 3 ticks like every contact (P-11-U1, P-11-D2). The 3-tick cadence and the 3-tick retention match, so a collected target stays on the map between cycles. The sighting carries no unit ID; WS-09 shows `q` as the reliability letter (WS-09 §4.4.5). Cost: ≤ 6 observers × ≤ 5 targets × ~300 units / 3 ticks ≈ 3,000 draws per tick ≈ 1 ms, inside R6's 3 ms (§4.13).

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
| `Resources(D)` | Σ believed NPV of the deposits (WS-08c `deposit_npv`, aimer's beliefs; P-06-S1) | Σ holder's believed NPV | Wealth | yes, by deposit |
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

**4.7.2 Joining.** Each AI casus-foederis ally k decides in D2 within 3 ticks (the player gets `dip.casus_foederis`, §3.9; with `dip` on `Auto` the player's AI decides by this rule, otherwise the player's silence counts as refusal):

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

- **Offer** (every 3 ticks at most): leader x offers terms τ when its continuation value over 12 months, p_x·V_x(aims) − c_x(1 yr), is below the value of τ. Default terms [D]: x keeps the claimed regions it occupies (`Cession`), every other occupied region returns (`Withdrawal`), `Repatriation`, a 120-month `NonAggression`; plus `Reparations` (1% of GDP for 60 months) from the loser if p_x ≥ 0.8. Non-regional aims are added when x's p ≥ 0.7 (`Resources`, `Align`) or ≥ 0.85 with the target's capital occupied (`Regime`), mapped to terms as: `Resources` → `ExtractionRights { holder: x, scope: Deposit }` per deposit (WS-08c then names x the owner; P-06-K1, P-06-S1); `Align` → §4.7.8 bundles; `Regime` → a `regime_changes` entry plus the §4.7.8 Puppet bundle; `Annex` → §4.7.9. A losing leader offers white peace (cessions = what the enemy occupies of its claims, or nothing).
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

The unification rule is data, not a list: in DATE at 1955 it covers Olvana ↔ Republic of Olvana, North ↔ South Torbia and Westmark ↔ Bothnia (both directions), and Sunda Baru → Patani Baru (`region.malay_north`, P-08a-D2), Sunda Baru → Temasir (`region.malay_south`) and Ellisia → Kordana (`region.nile_upper`) (P-06-W1) [V: repo `content/settings/date/claims.ron` and the three polities' `capital`, 2026-12-04]. Temasir and Kordana are latent colonial polities (WS-08a WLD-026) under tick-0 `Patronage`; §4.7.7 independence and §4.14 rebel support apply to them unchanged, and the claim puts a Sunda absorption of Temasir (canon hook HK-13, 1985, a G2 `freq` target) on the easier path. With V_y(Annex) = 2·A_y, an AI target accepts only by capitulating, so most annexations come by debellatio: the victor's side leader issues `OfferPeace { Annex }` and, once the full-control timer has run, R1 applies it without acceptance. That is still a D2 decision, so DIP-005 holds.

**Absorption** (R1, on the applied term): every region of y transfers to x (`transfers`); y leaves every war and every treaty (they lapse, so its allies' casus foederis ends); `absorbed` gets (y, x); public `PolityAbsorbed`. Then each owner handles its own block: WS-03 merges y's population, capital and resource holdings into x and repudiates y's debt (a default event for y's creditors) (P-03-D4); WS-11 turns y's remaining units into captures (equipment to x's depot) and its personnel into x's population (P-11-D1); WS-05 gives x Field-scope espionage-yield observations on every field y knew, plus y's designs as `ReverseEngineer`-eligible holdings (P-05-D1); WS-04 adds the annexation unrest (P-04-D5); R7 sets `alive = false` and drops y's detail (P-02-D3). Dead polities keep their ID slot (WS-02 §3.2), so restoring one later is possible in principle (OQ-D7).

### 4.8 Escalation and nuclear use (P-06c)

Each war tracks an escalation level 0–4 (conventional, strategic alert, demonstration, counterforce, countervalue). The AI ladder [D], for a polity with warheads whose WS-04 gate allows release (P-04f):

| Step (Core unless marked) | Condition | Order |
|---|---|---|
| Alert (1) | at war with a nuclear power | strategic units to Deter, `alert` |
| Demonstration (2) | existential loss (capital controlled by an enemy, or occ ≥ 0.3), p < 0.15·(1 + (1 − T)), archetype `nuclear_threshold` met | `NuclearRelease { Demonstration, 1 }` |
| Counterforce (3) — **Full** (annex §A1; DIP-085) | still existential 3 ticks after a demonstration with no peace offer | `NuclearRelease { Counterforce, min(5, warheads) }` on enemy units in occupied core regions. Core default: the AI stays at level 2 |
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

- **WS-03 (budget).** Once a year, two months before the fiscal year: last year's draft with the defense lines set to `def_share_target` × projected GDP (Supplemental in War), the `intelligence` line at 3% of defense [R] plus the planned rebel-support spend (§4.14.2), and the existing Bohn primary-balance rule for the rest (prototype `model.py` AI rule); one `econ::project` call to check no warning band is forecast, otherwise scale non-defense lines down 5% and retry once. Monthly `AdjustTax` within band toward the deficit target; `SetMonetary` Taylor rule if CBI < 0.5; `DrawBailout` when reserves < 2 months of imports and `bailout_offer` exists.
- **WS-04 (politics).** `FormCoalition`: minimal winning by ideology distance after each election; conscription law: universal if stance ≥ War, selective if Tension and the services are under-manned, else archetype default; nuclear-posture law to `minimal deterrence` if warhead_target > 0; `SetUnity { intensity: 1 }` if L < 0.4 (WS-04 also requires P ≥ 10; intensity is an integer step, P-06-G1); no `ProposeReform` in the MVP beyond hazard-driven extrication (WS-04 §4.6).
- **WS-05 (R&D and procurement).** Split science funding by `rnd_split`; fill free development slots with the `Known` tech of highest p_works × perf mean per cost in the highest-weight domains; `StartDesign` with `auto_design` when the best fielded design in a weighted domain uses components a generation behind the best `Proven` ones; contract type `Arsenal` for state bureaus, `FixedPrice` when the draft's immaturity u < 0.3 and the contractor accepts, else `CostPlus`; `Procure` to meet WS-11's equipment demand; `RequestAcquisition` from the cheapest quote among sellers with aff ≥ 0 when no domestic design meets a need; `ReverseEngineer` when a held foreign design beats the domestic best. Project triage (M2(b) S-12, accepted v0.3): `CancelProject` when the project's p_works falls below θ_kill; on an unsatisfied `Penalty` gate (`FeasibilityFinding`), pause (funding 0) until the enablers are proven (M_pause = 2, i.e. always pause), with the paused project releasing its slot (WS-05 S-13); start development at m_sci ≥ 0.67, highest p_works × perf first. θ_kill = 0.30 [D, tuned M2(b) B4; weakly determined: sweep edge, flat response] and M_pause = 2 [D, M2(b) B4] are parameters of `rnd::ai_orders` and live in WS-05's content (P-05-D2).
- **WS-06 (export and aid, P-06a).** Export tier per buyer: aff ≥ 0.8 `License`, ≥ 0.5 `Sensitive`, ≥ 0 `Standard`, ≥ −0.2 `Surplus`, else `None` (WS-05's suggestion), raised to at least `Sensitive` for MutualDefense partners and to an `ExportPreference` floor, with 0.1 hysteresis; `Embargo` trade policy → `None`. `RespondOffer`: accept iff the item meets a WS-11 need and the price ≤ the best alternative quote, or it is grant aid from a polity with aff ≥ −0.2. Military aid offers (`OfferAcquisition` at price_factor 0): Influence-weighted, to clients and to friends threatened by a rival, ≤ 0.2% of own GDP per year. Rebel support: the §4.14.4 option rule.
- **WS-08b (space; hosted by WS-08b, resource orders by WS-08c's rule, P-06-S1).** Keep ISR and early-warning constellations sized to `domain_weights[Space]` × space budget; a geological `Survey` of each own region once per 10 years; `DevelopDeposit` when WS-08c `deposit_npv` > 0; deep-space missions only if `space_priority` ≥ 0.5.
- **WS-11 (forces).** Yearly force plan: per-domain target potential ∝ `domain_weights` × procurement budget; `RaiseUnit` from era presets to fill shortfalls, `Decommission` the oldest units over budget; Active share by stance (Peace 0.6, Tension 0.8, War 1.0) via `SetUnitStatus`. Monthly deployment: front units Defend when `alert` or stance ≥ Tension; Attack into war-aim regions where the as-seen forecast gives p_win > 0.6; ships Patrol adjacent sea zones; air Defend over fronts; strategic units Deter; Recon on the top threat. `Mobilize { General }` at stance War with war_burden > 0.2 or the enemy mobilized; `SetWarheadProduction` toward `warhead_target` unless an ArmsLimit or NonProliferation constraint binds; `BuildBase` only where a `Basing` clause allows.

### 4.10 Macro tier (P-7)

**4.10.1 Decisions.** Macro polities run §4.1 relations like everyone (all pairs, monthly, ≈ 2,200 pairs × ~20 flops). Their `dip::ai_orders` runs every 3 ticks (staggered), only over at most 5 dyads (claims, neighbors with aff < −0.3, war opponents), with: p = p⁰ on `macro_est`; the §4.6 and §4.7 formulas; treaty options: Core keeps every treaty a macro polity holds until it lapses (§4.3.3) or a peace or alignment bundle changes it, and macro polities answer proposals made to them by §4.9.3 (accept iff U > 0); joining or leaving existing alliances on their own initiative is **Full** (annex §A2, DIP-086); no espionage, no rebel support, no aid, no export policy (WS-05 macro buyers already use alignment, §4.8.8 there). Macro aims are limited to `Regions` and, for unification pairs only, `Annex` (Core); macro `Align` aims are **Full** (annex §A2, DIP-086); `Resources` and `Regime` aims need HF beliefs. A macro polity can still be the *target* of any aim. `macro_est[i][j]` = (truth × exp(ε₁), truth × exp(ε₂)) for (Î_j, C_ji), ε ~ N(0, 0.5²), redrawn each January in R6 (stream MACRO_EST): a stored noisy estimate standing in for beliefs, so macro AI stays inside `PolityView` [D].

**4.10.2 Posture.** `macro_posture(i)` ∈ {Peace, Tension, War} from the same stance rule feeds WS-03's macro `def_share` (base × {1, 1.3, 2.0}, P-03-D1). **Macro force posture rule** for force-promoted polities (WS-07 §4.10.1): the WS-07 stub, adopted with one change: Attack only into regions in the war's aims or held by the enemy side adjacent to aims, where the as-seen forecast gives p_win > 0.6. It emits WS-11 `Deploy` orders.

### 4.11 Whole-polity promotion

Centrality z_i = Σ wars with a high-fidelity enemy (1 each) + open crises with a high-fidelity polity (0.5) + alliance leadership (0.5) + tier ≥ Great (1). R6 updates months-held counters; D2 emits `SetTier { High }` for the macro polity with the largest z ≥ 2 held for 6 months while high-fidelity polities number fewer than `n_high_max` = 6, the player included, in Core and Full content alike (the WS-02-benched maximum; OQ-D4, D-17a) [D], and `SetTier { Macro }` for a promoted AI polity whose z < 1 for 24 months. Never the player; never a setting `default_high` polity. At most one tier order per tick.

**Headroom (v0.4, P-06-R4).** Core content starts with player + 5 HF AI (`ai_high` 5), so every slot is full at tick 0, and `default_high` polities are never demoted. In Core, promotion therefore happens only after a high-fidelity polity dies (absorption, §4.7.9), and a later demotion can only free a slot that such a promotion filled. At test scale (`ai_high` 3) two slots are free, which is where DIP-083 is exercised. A seventh slot was considered and not proposed: it exceeds WS-02's benched maximum (ARC-090, P-02-R6) for a mechanism the G2 bands don't need [D]. Force-only promotion stays WS-07/WS-11's automatic mechanism; whole-polity promotion is for polities that matter beyond one front.

### 4.12 RNG, determinism, explainability

- Tag `"dip"`. Purposes: DECIDE 1, SURPRISE 2, DETECT 3, ESPIONAGE 4, EXPOSE 5, PUBLIC 6, HUMINT 7, MACRO_EST 8, ADVISE 9 (used only by `ai::advise`, from WS-02's throw-away factory, never inside the tick pipeline, §3.8), SIGHT 10 (§4.5.4). Entity = polity id, or i·65,536 + j for pairs, or 2³² + war id for wars. Draws within a stream in sorted order of subject or option index.
- D2 AI orders are recomputed on replay (WS-02 §3.3); no wall clock, no `HashMap` iteration; option lists are sorted by (kind, target `PolityId`, region id) before softmax.
- `Lazy` breakdowns: aff_ij (one term per §4.1.1 term, the memory impulses by event, and the adjustment step). `Tracked` (HF): threat, reputation (kept, broken by event), Q_ij, CI_j, war_burden, a_ij (min-of: the binding term is named).
- Every WS-06 AI choice emits `AiDecision { polity, choice, utility: Breakdown, runner_up: Option<(choice, f64)> }` with one term per goal (or per §4.6 term: p·V, cost terms, preventive, audience), so the UI can answer "why did Krasnovia declare war?" (SYS-004, P-3).

### 4.13 Performance (SYS-008; WS-02 §5: D2 AI + R6 diplomacy = 20 ms)

| Part | Budget (ms) [D] | Estimate |
|---|---|---|
| R6 `dip::update` (relations, evidence incl. `Subversion`, intel ≈ 850 observations/tick, sightings, rebel ops, wars) | 3 | ≈ 3.0k pairs (55 polities) × ~50 flops + 1k draws × 0.3 µs ≪ 1 ms; sightings ≈ 3,000 draws ≈ 1 ms (§4.5.4) |
| D2 WS-06 strategy and diplomacy (6 HF incl. the player ≈ 2 refreshes/tick, ≤ 30 `forecast` calls; macro ≈ 16 polities/tick × 5 dyads) | 6 | 30 forecasts × ≤ 0.1 ms [D, WS-07 C-series to confirm]; Core scale = player + 5 HF AI (D-17a), the case this table was sized for |
| D2 WS-03 policy (≤ 2 `econ::project` calls per tick, budgets staggered across months) | 5 | — |
| D2 WS-11 / WS-05 / WS-04 / WS-08b policies | 3 / 2 / 0.5 / 0.5 | — |

### 4.14 Thin proxy support: `rebel_support` (P-06-R2, D-4; ConOps §3 nonstate row)

Mirrors `patron_support` (P-04-D1) on the other side: a patron props a regime, a supporter backs its opposition. Insurgency, civil war and covert action stay Full (WS-12).

**4.14.1 Order, targets, cap.** `SetRebelSupport { target j, level s ∈ [0, 1] }` sets a standing `RebelOp` (0 ends it). Valid targets: any live polity other than the supporter and the supporter's own clients under `Patronage`. **Colonial administrations** (latent subject polities, D-5, WS-08a P-08a-R1; macro tier, WS-04 §4.12) are valid targets, and a revolution there is WS-04's independence path (`IndependenceDeclared`, §4.7.7). A directly held `Colonial` region with no polity of its own (DATE `region.new_guinea_west`, D-15) is not a target in Core; its owner is. Effective support e_ij = s_ij · reach_ij · f_ij, with reach from §4.1.3 (1, 0.5, 0.2: the cap) and f the funded fraction (§4.14.2). WS-04 reads

```
rebel_support(world, j) = min(1, Σ_i e_ij)        (previous tick; Tracked, one term per supporter)
```

**4.14.2 Cost.** Annual spend = k_reb · s_ij · GDP_j, k_reb = 0.02 [D; R, unchecked: U.S. aid to the Afghan mujahideen in the late 1980s was of the order of 0.1 × Afghanistan's GDP, so 0.02 is a moderate program], paid monthly out of the supporter's `intelligence` paid amount (P-03-D1) before collection effort: E for §4.5.1 is what remains, and f_ij = min(1, paid_intel_i / Σ_j spend_ij). Cheap for a great power against a small target, unaffordable against a peer, which is the intended cap. The AI budget rule adds the planned spend to the `intelligence` line (§4.9.4).

**4.14.3 Detection, allegation, reputation.** Through the §4.4 machinery with family `Subversion`: the target j (and j's patron, if j is a client) monitors every polity i; magnitude m = s_ij; rate (k0_S + k_ci·CI_j)·min(m, 3), so at CI 0.5 and s = 1 about 8% a month (a program is usually exposed within a year or two) [D]. At p ≥ 0.9 the observer alleges publicly (`ViolationAlleged { family: Subversion }`, kind `dip.violation_alleged`): M_ji −0.3 (§4.1.2), B_i += 0.5, or 1 if i and j share a NonAggression, Consultation or MutualDefense clause (§4.4.3); while an alleged op continues, B_i += 0.5 per year. The level itself stays secret; the allegation is public. Detection never blocks the order (DIP-024's principle).

**4.14.4 AI option (HF AI and the player's `dip` on `Auto`).** Scored with the §4.9.3 options, at most 2 standing ops. Candidates: rivals j with aff_ij ≤ −0.4, and clients or colonial administrations of a rival, with believed unrest R̂_j ≥ 0.3 (`dip.polity`). For each, ΔP = p̂_rev,5y(e) − p̂_rev,5y(0), with p̂_rev,5y(x) = 1 − (1 − `revolution_odds`(b̂_ij, x))⁶⁰ from WS-04's pure monthly `revolution_odds(b: &GovBelief, rebel_support)`, where b̂_ij is i's believed L̂, R̂, Σ̂ of j (`dip.polity`) plus j's public preset (WS-04 §3.3, GOV-083; P-04-D6, P-06-G1); U = w_Ideology·ΔP·0.1·A_j·(1 + d_ij)/gdp_i + w_Influence·ΔP·0.1·A_j/gdp_i − w_Wealth·5·spend/gdp_i − w_Reputation·p̂_d,5y·0.5·ΔU_rep·honor_a [D]. Started at s = 1 when chosen; stopped (level 0) when U < 0 at a refresh. Macro polities issue no rebel support (no `dip.polity` beliefs) but can be targets.

**4.14.5 Outcome.** A revolution in j that succeeds while rebel_support_j > 0 is a WS-04 regime change; WS-06 re-derives j's archetype (§4.9.2), adds M +0.3 between j's new regime and each supporter with e_ij > 0, and ends those ops. For a colonial administration the success is independence (§4.7.7).

## 5. Requirements

Core rows SHALL; Full rows SHOULD or MAY (docs/specs/README.md § Tiering). Core 76 · Full 6.

| ID | Requirement | Acceptance criterion (testable) | Trace | Tier |
|---|---|---|---|---|
| DIP-001 | `dip` SHALL be world-level, owned by WS-06 and written only in R1 and R6. | Grader grep: no other module writes `dip`; a test calling every stage asserts `dip` changes only after R1 and R6. | P-02-D1, ARC-021 | Core |
| DIP-002 | `wars(world)` SHALL return the active wars with WS-07's fields; hostility SHALL mean opposite sides of an active war. | Fixture: A declares on B with C joining B: `hostile(A,C)` true, `hostile(B,C)` false; after peace, `wars` is empty and `hostile` false for all. | WS-07 §3.2, P-06-C1 | Core |
| DIP-003 | Runtime ownership SHALL be WS-06's, equal to `ownership.ron` at tick 0. | At tick 0 `owner(r)` matches the file for every region; only `Cession`/independence change it (grep: one writer). | WS-07 §3.5, CBT-064 | Core |
| DIP-004 | Settlements and transfers SHALL follow WS-07 §3.5 and hold this tick's entries only. | Fixture: a peace with one `Cession` and one `Withdrawal`: `transfers` and `settlements` hold exactly those entries this tick and are empty next tick; WS-07 `apply_control` then shows CBT-063/064 behavior. | P-06-C1 | Core |
| DIP-005 | WS-06 SHALL make no AI decision outside D2 and start no war in R6. | Grader grep: `dip::update` emits no `War` creation; alliance joins arrive as `JoinWar` orders; a casus foederis triggered at t yields AI-ally records from t + 1. | §3.1 | Core |
| DIP-006 | D2 code SHALL read only `PolityView`. | `ai::decide` signature takes `&PolityView`; compile-fail doc test for `&Truth` access. | ARC-012 | Core |
| DIP-007 | Invalid AI orders SHALL be rejected like player orders. | Batch (§7): AI `OrderRejected { ai: true }` ≤ 1% of AI orders; each rejection names the order. | ARC-022 | Core |
| DIP-010 | Affinity SHALL follow §4.1.1–4.1.2. | Two-polity fixture with A* = 0.5 constant: after 24 ticks aff = 0.5·(1 − (23/24)²⁴) within 1e-9; a war impulse moves M by −0.8 and decays by e^(−1/120) per tick. | §4.1 | Core |
| DIP-011 | Affinity breakdown terms SHALL sum to the value. | `explain(aff_ij)` terms sum to aff_ij within 1e-9 for every pair in a 24-tick run. | SYS-004 | Core |
| DIP-012 | Threat SHALL use beliefs, not truth. | Two worlds identical except j's true potential (×2): i's threat_ij is identical until i receives an observation. | P-2 | Core |
| DIP-013 | The sphere anchor SHALL follow the §4.2 rules with hysteresis. | Fixtures for each of the four rules; a new candidate replaces the anchor only after 12 consecutive ticks. | §4.2 | Core |
| DIP-014 | The access matrix SHALL follow §4.2. | Embargo by j → a_ij = 0 and WS-05 `DeliveryHalted`; war → 0; opposed blocs → 0.4; TradePreference overrides the bloc term to ≥ 0.9; breakdown names the binding term. | WS-03 ECO-070, WS-05 §4.8.3 | Core |
| DIP-015 | Bailout availability SHALL follow §4.2. | Anchor with aff 0.4 and 8 months of reserves → that lender; aff 0.2 → `Fund` (after 1956); before 1956 and no anchor → none, and WS-03's `DrawBailout` is rejected (ECO-094). | §4.2 | Core |
| DIP-020 | Treaty clauses SHALL follow §4.3.1. | One fixture per clause kind checks its semantics (permission lookup, obligation magnitude, one-shot execution). | §4.3 | Core |
| DIP-021 | Tick-0 treaties SHALL be legal and complete. | DATE setting at tick 0: 11 alliance treaties with clause sets by kind; one `Basing` clause per overseas start base; one `Patronage` per subject relation; WS-11 accepts every start base (no rehoming event). | §4.3.1, WLD-015 | Core |
| DIP-022 | Permission clauses SHALL gate other subsystems' orders. | `BuildBase` abroad without `Basing` is rejected, with it accepted up to `max_level`; `Survey` in a foreign region needs `SurveyAccess`; a second extractor on a deposit under `ExtractionRights` of another polity is rejected. | WS-11 §4.10.3, WS-08b §3.4 | Core |
| DIP-023 | Treaties SHALL follow the §4.3.3 lifecycle. | A proposal accepted by all parties is Active next R1; withdrawal sets Notice and lapses after `notice_months`; a treaty whose parties go to war lapses that tick. | §4.3.3 | Core |
| DIP-024 | Obligations SHALL never be enforced by order rejection. | With `TestBan` active, `NuclearTest` succeeds; with `ArmsLimit` cap 10, warhead production above 10 succeeds; both raise m > 0. | §4.4 | Core |
| DIP-030 | Compliance evidence SHALL be exact under the observer's model. | Fixture with fixed p̂_d and p_fp: after a sequence of hits and quiet months, p(violating) equals the Bernoulli posterior within 1e-9 (same check as WS-05 RND-011). | §4.4.2, P-2 | Core |
| DIP-031 | Detection SHALL rise with effort and magnitude. | 10,000 draws: hit rate at Q = 4 > Q = 0 and at m = 2 > m = 0.5, both within 3 SE of the formula. | §4.4.2 | Core |
| DIP-032 | Allegation and false-alarm rates SHOULD match the posterior-implied band. | A compliant target monitored for 600 months at p_fp = 0.002 produces allegations at the rate implied by the posterior (prototype-computed band); a violating one at Q = 1 is alleged within 24 months in ≥ 90% of 1,000 seeds. (The allegation trigger itself is tested in DIP-033.) | §4.4.3 | Full |
| DIP-033 | Reputation SHALL be a decaying Beta mean, moved by allegations that fire at the §4.4.3 threshold. | Unit: ρ from (K, B) per formula within 1e-12; half-life 240 months for both counts; each listed event adds its weight once; an allegation fires when p first reaches 0.9 and re-arms only after p < 0.5 (scripted evidence fixture). | §4.4.3 | Core |
| DIP-034 | AI breaches SHALL be deliberate and explained. | Fixture: high-threat AI under an ArmsLimit lifts the constraint only when Δ_security exceeds the expected reputation cost; the `AiDecision` event shows both terms. | §4.4.4 | Core |
| DIP-040 | Intel quality and counterintelligence SHALL follow §4.5.1. | Unit values for Q and CI within 1e-12; Q = 0 with zero effort; breakdowns sum. | §4.5 | Core |
| DIP-041 | Observation noise SHALL follow §4.5.2. | 10,000 draws per source: sample σ of (value − truth) on the subject's scale within 3% of the formula. | P-2 | Core |
| DIP-042 | Beliefs SHALL converge with collection effort. | 120 ticks at Q = 4 leave σ of i's belief on j's land potential below the public-only run's σ by ≥ 40%. | SYS-005 analog | Core |
| DIP-043 | Espionage SHALL use WS-05's yield and the §4.5.3 hazards. | Success and exposure rates within 3 SE over 10,000 months; a `Tech` success calls `espionage_yield` and RND-092 holds; exposure suspends the op 12 months. | WS-05 §3.5 | Core |
| DIP-044 | `intel_q` for WS-05 SHALL equal Q_ij. | RND-015 fixture with Q = 1 gives the fielding observation σ = 0.25/2. | WS-05 §4.2.4 | Core |
| DIP-045 | Collection SHALL yield sightings of the target's tracked units at the §4.5.4 rate and accuracy, handed to WS-11's contact log (v0.4). | 10,000 cycles at Q = 0, 1, 4 over a 300-unit fixture: the hit share per unit is within 3 SE of 1 − exp(−0.1·Q) (exactly 0 at Q = 0) and the degraded share within 3 SE of 0.5/√(1 + Q); no sighting without effort or for a target with no tracked units; no sighting carries a unit ID; `dip.sightings` holds this tick's entries only and another polity's `PolityView` shows none of them (P-02-D5); a sighting at tick t is in the observer's contact log with source `Intel` (WS-11, P-11-D2). | §4.5.4, P-06-U2, WS-09 UI-088 | Core |
| DIP-050 | Win probability SHALL blend the screen and the forecast on as-seen views. | Fixture: p equals 0.5·matchup_odds + 0.5·mean forecast p_win within 1e-12; changing only the target's true readiness leaves p unchanged (as-seen views fix r = 1). | §4.6.2, P-06-C1 | Core |
| DIP-051 | War costs SHALL follow §4.6.3. | Unit values for each term within 1e-12; Ĉ_yx = 0.3 gives a cost > 10 × gdp. | §4.6.3 | Core |
| DIP-052 | The crisis protocol SHALL run over typed aims. | Fixtures: a regional demand, a resource demand, an `Align(Puppet)` demand countered with `Bloc`, a rejection followed by war, and a back-down each reach their state in the specified ticks; a missed deadline backs down; an `Annex` demand is rejected as an order. | §4.6.4 | Core |
| DIP-053 | Mutual optimism SHALL drive war. | Two-polity fixture with equal true forces: war probability over 100 seeds rises monotonically with the observers' belief σ (σ = 0, 0.3, 0.6). | Fearon, P-2 | Core |
| DIP-054 | The preventive term SHALL act on believed shifts in power. | A declining polity facing a rival growing 8%/yr in believed potential declares with the term and not without it (fixed beliefs fixture). | §4.6.4 | Core |
| DIP-055 | Surprise SHALL follow the warning rule. | Fixtures: crisis open → P(surprise) = 0.3 within 3 SE; general mobilization → 0.2; no signals and no ISR → 1.0; joiners never get surprise. | P-06-C1, WS-07 §4.2.8 | Core |
| DIP-056 | Casus foederis joining SHALL follow §4.7.2. | Ally with U_join < U_stay refuses and B += 1; the player's silence for 3 ticks counts as refusal when `dip` is not `Auto`; with `dip` on `Auto` the player's AI decides by the same rule. | §4.7.2, §3.8 | Core |
| DIP-057 | War termination and peace terms SHALL follow §4.7.5. | Fixture where the attacker occupies one claimed and one unclaimed region and p = 0.9: the peace cedes the claimed region, withdraws the other, adds reparations; transfer and settlement reach WS-07 the same tick. A `Resources` aim at p = 0.75 adds `ExtractionRights` and WS-08b rejects the former holder's new extractor. | §4.7.5 | Core |
| DIP-058 | Frozen conflicts SHALL end by armistice. | A war with no control change for 24 months after month 36 ends by armistice at month 60. | §4.7.5 | Core |
| DIP-059 | War burden for WS-04 SHALL follow §4.7.4. | Unit: formula within 1e-12; 0 in peace. | WS-04 §3.3 | Core |
| DIP-060 | The AI nuclear ladder SHALL use the Core steps (alert, demonstration, retaliation) and only WS-06's policy SHALL emit `NuclearRelease`. | Fixtures: demonstration only when existential and p below threshold; countervalue only in retaliation for counterforce on the homeland or countervalue; with step 3 off (Core) an AI stays at level 2 after a demonstration; WS-11's policy never emits `NuclearRelease` (grep). | §4.8, P-06c | Core |
| DIP-061 | WS-06 SHALL react to `NuclearUse` and `MobilizationDeclared` as in §4.8. | After a use: every observer's M toward the user drops by the listed amount, B += 2, taboo halves, every polity's strategy refreshes that tick; after a mobilization, neighbors' M drops 0.1. | P-06c | Core |
| DIP-062 | Nuclear dyads SHALL rarely fight directly. | Batch (§7.2): direct war onsets between pairs with mutual believed C ≥ 0.3 below the band. | §4.6.3 | Core |
| DIP-063 | Aim values SHALL follow §4.6.1. | Unit values per row within 1e-12; V_y > V_x for every non-regional aim at d_xy = 0. | §4.6.1 | Core |
| DIP-064 | Indivisible aims SHALL raise war odds. | Two-polity fixture with equal beliefs and equal V_x: over 1,000 seeds an `Impose` demand ends in war more often than a regional demand of the same V_x (one-sided binomial test, p < 0.01). | Fearon, §4.6.1 | Core |
| DIP-065 | Alignment bundles and locks SHALL follow §4.7.8. | Each §4.7.8 outcome produces exactly its clause set and lock; an early withdrawal from a locked treaty succeeds, adds B += 1 and gives the patron a `CasusBelli` cause. | §4.7.8 | Core |
| DIP-066 | The regime-change contract with WS-04 SHALL hold. | `Impose` → in the same tick's R5 WS-04 shows the preset, L = 0.2, a collaborator coalition and a saved `prior`; a counterswing coup in the window restores `prior`; `Restore` with no snapshot is rejected as a peace term. Macro variant: Σ = −0.3. | P-04-D4 | Core |
| DIP-067 | Annexation SHALL meet the §4.7.9 conditions. | An `Annex` peace term is rejected until its control condition has held for the path's months (6 or 12); debellatio applies only after 12 or 24 months of full control; the costs in §4.7.9 apply once. | §4.7.9 | Core |
| DIP-068 | Unification pairs SHALL be derived from data. | DATE at tick 0: exactly the pairs (Olvana, Republic of Olvana), (North Torbia, South Torbia), (Westmark, Bothnia) in both directions, and (Sunda Baru → Patani Baru), (Sunda Baru → Temasir), (Ellisia → Kordana) in one direction qualify (v0.4, P-06-W1); a fixture setting with a new capital claim qualifies with no code change. | SYS-007, P-08a-D2, P-06-W1 | Core |
| DIP-069 | Absorption SHALL transfer everything and end the polity. | After an annexation: every region of y is owned by x; y is in no war or treaty; `alive = false` after R7; WS-03 population and capital totals are conserved across x + y within 1e-9; y's units are gone and x's depot holds their designs. | P-02-D3, P-03-D4, P-11-D1 | Core |
| DIP-070 | Strategy SHALL refresh on cadence and on the §4.9.3 triggers. | Strategy recomputed every 3 ticks per polity in staggered groups, and immediately on each listed trigger (one fixture each). | §4.9.3 | Core |
| DIP-071 | Every AI-relevant subsystem SHALL get its orders from its policy. | A 120-tick run at test scale (`ai_high` 3, D-17a): each policy in `AI_POLICIES` emits at least one valid order of each kind listed in §3.7 that its conditions reach; no other code path emits AI orders; a macro polity passed `ALL` runs only `dip`. | §3.7, decision 1, P-06-A1 | Core |
| DIP-072 | Archetype weights SHALL be content, assigned by rules. | Changing `archetypes.ron` weights changes decisions with no code change; the DATE rule table assigns every polity; `ai.ron` overrides win. | P-6, SYS-007 | Core |
| DIP-073 | Strength tiers SHALL follow §4.9.1 with hysteresis. | Fixture shares crossing a threshold by 10% don't change tier; by 25% do; evaluated in January only. | §4.9.1 | Core |
| DIP-074 | AI choices SHALL be deterministic and explained. | Same seed and inputs → identical orders; every WS-06 choice has an `AiDecision` whose terms sum to U within 1e-9. | P-3, P-4 | Core |
| DIP-075 | Export tiers SHALL follow P-06a. | aff 0.85 → License; MutualDefense partner at aff 0.1 → Sensitive; Embargo → None; hysteresis 0.1. | WS-05 P-06a | Core |
| DIP-076 | The default subsystem rules SHALL follow §4.9.4. | One fixture per §4.9.4 bullet checks the rule's main branch (e.g., `def_share_target` reaches the enacted defense line within 1%; the R&D bullet cancels a project at p_works 0.29 and keeps one at 0.31 with θ_kill = 0.30, and pauses on an unsatisfied Penalty gate). | §4.9.4, M2(b) S-12 | Core |
| DIP-080 | Macro AI SHALL be reduced and cheap. | Macro polities run only `dip`; ≤ 5 dyads each; no `forecast` calls; `macro_est` redrawn each January only; Core macro aims are `Regions` and unification `Annex` only, and macro polities initiate no treaty joins or exits (DIP-086 is Full). | P-7, §4.10.1 | Core |
| DIP-081 | Macro posture SHALL feed WS-03. | A macro polity at war has `def_share` = 2 × base (WS-03 §3.13). | P-03-D1 | Core |
| DIP-082 | Force-promoted macro polities SHALL use the macro force posture rule. | Force-promoted fixture: Attack orders only into aims-adjacent enemy regions with as-seen p_win > 0.6; otherwise the WS-07 stub's Defend/Patrol/Deter layout. | WS-07 §4.10.1 | Core |
| DIP-083 | Whole-polity promotion SHALL follow §4.11. | Fixture at test scale (`ai_high` 3, 4 HF): z ≥ 2 for 6 months → `SetTier High` emitted once; at `n_high_max` = 6 none; demotion after 24 months below 1; never the player, never a `default_high` polity. Core-content fixture (player + 5 HF AI): no promotion until a high-fidelity polity is absorbed, then at most one. | WS-02 §3.8, D-17a, P-06-R4 | Core |
| DIP-085 | AI-initiated counterforce (ladder step 3) SHOULD follow annex §A1. | Fixture: still existential 3 ticks after a demonstration with no peace offer → `NuclearRelease { Counterforce, min(5, warheads) }` on enemy units in occupied core regions; never before. | §4.8, annex §A1 | Full |
| DIP-086 | Macro polities SHOULD join and leave alliances and pursue `Align` aims per annex §A2. | Fixture: a macro polity joins an alliance when U > 0.05 on Security and Ideology only, leaves after 24 months of aff < −0.2 with the leader; a macro `Align(Neutralize)` demand is generated only where §4.6.4 allows. | §4.10.1, annex §A2 | Full |
| DIP-090 | WS-06 SHALL be deterministic. | Two batch runs with the same seed give byte-identical `dip` blocks and order lists (SYS-002). | P-4 | Core |
| DIP-091 | WS-06 SHALL fit its §4.13 time budget. | ARC-090 bench at Core scale (player + 5 HF AI + macro, ≤ 55 polities; D-17a) at war: D2 + R6 WS-06 share ≤ 20 ms median on the reference machine; per-part medians reported against §4.13. | SYS-008, D-17a | Core |
| DIP-092 | WS-06 SHALL fit its memory budget. | `dip` postcard size ≤ 0.15 MB at 55 polities (sightings included); the two belief ranges ≤ 0.17 MB at Core scale (6 HF observers, D-17a). | WS-02 §5, P-02-D1 | Core |
| DIP-100 | Interstate war frequency SHALL fall in its §7.2 band. | §7.2 band holds in M2(g) and in the G2 nightly batch. | §7.2, SYS-010 (G2) | Core |
| DIP-101 | Alliance reliability SHALL fall in its §7.2 band. | §7.2 band (G2 nightly). | §7.2, SYS-010 (G2) | Core |
| DIP-102 | Alliance structure SHALL be stable but not frozen. | §7.2 bands for count and persistence (G2 nightly). | §7.2 | Core |
| DIP-103 | Nuclear-use frequency SHALL fall in its §7.2 band. | §7.2 band (G2 nightly). | §7.2 | Core |
| DIP-104 | The information mechanisms SHOULD be shown load-bearing by ablation. | Ablations in §7.2: no crisis signaling raises war onsets ≥ 20%; perfect beliefs (all σ → 0) lower them ≥ 30%. | P-2, Fearon | Full |
| DIP-105 | Regime-change and annexation frequencies SHALL fall in their §7.2 bands. | §7.2 bands (G2 nightly). | §7.2, SYS-010 (G2) | Core |
| DIP-110 | The player's per-subsystem modes (WS-02 `header.delegation`: Manual, Advisor, Auto per `AI_POLICIES` entry) SHALL take effect in WS-06 from the next D2. | With WS-02's `SetDelegation` applied at tick t (ARC-028), `ai::decide` for the player at t + 1 receives exactly the `Auto` set and runs only those policies; with every entry `Manual` it is not called; replay of an input log with delegation changes reproduces the state hash (SYS-011). | §3.7, §3.8, P-06-R1, P-06-A1, SYS-011 | Core |
| DIP-111 | While any entry is delegated, WS-06 SHALL compute the player's `Strategy` from the player's `PolityView` on the AI cadence, and SHALL compute none when all entries are Manual. | Two worlds differing only in a true value the player hasn't observed give the same player strategy (P-2); all-Manual runs have `dip.strategy[player] = None` and call no policy for the player; with one entry on Advisor the strategy refreshes on the §4.9.3 cadence and triggers. | §3.8, D-18(f), P-2 | Core |
| DIP-112 | Advisor SHALL be a pure query returning the policy's proposed orders and changing no state. | `ai::advise` returns `Vec<Order>` for the player at `header.tick` (WS-02 `advise` returns it unchanged, P-06-U1(a)); calling it 100 times between ticks leaves the state hash unchanged and emits no `SetStrategy`; for a policy with no softmax draw its proposals equal the orders `Auto` issues in the next D2 (identical inputs). | §3.8, SYS-011 | Core |
| DIP-113 | With every entry on Auto, the player SHALL act exactly as an AI polity would. | Same seed and content: a run with the player all-Auto and a run with that polity as a `default_high` AI polity give identical order lists and identical subsystem blocks for 120 ticks (only `header.player` differs), and pass SYS-002. | §3.8, P-12, SYS-011 | Core |
| DIP-114 | The player MAY pin fields of its `Strategy` (player-edited intent). | A player `SetStrategy` pins the set fields until cleared; delegated policies read the pinned values. Core rejects a player `SetStrategy` (§3.3). | ConOps §3 player automation (Full) | Full |
| DIP-115 | The Advisor SHOULD explain each proposed order with the policy's utility terms. | `ai::advise_explained` returns the same orders as `ai::advise`, each with a `Breakdown` whose terms sum to the option's U within 1e-9 for `dip` (the `AiDecision` terms) and name the strategy inputs read for other subsystems (annex §A3); the state hash is unchanged. | WS-09 UI-129, P-06-U1(b) | Full |
| DIP-120 | `SetRebelSupport` SHALL set a standing op on valid targets, capped by reach and paid from the supporter's intelligence line. | Fixtures: a colonial administration is a valid target and the supporter's own client is not; e_ij = s·reach·f within 1e-12; an underfunded intelligence line gives f < 1 and reduces collection effort E by the spend; `rebel_support(world, j)` = min(1, Σ e) with one breakdown term per supporter. | §4.14.1–4.14.2, D-4 | Core |
| DIP-121 | Rebel support SHALL be detected and judged through the §4.4 machinery (`Subversion`). | 10,000 months: hit rate within 3 SE of the §4.4.2 Subversion rate at CI 0 and 0.5; an allegation at p ≥ 0.9 is public, moves M by −0.3 and B by 0.5 (1 with a shared NonAggression, Consultation or MutualDefense clause); an alleged op that continues adds B 0.5 per year; the level is never public; a macro target alleges at its first hit. | §4.14.3, §4.4 | Core |
| DIP-122 | WS-04 SHALL be able to read `rebel_support(world, j)` from the previous tick; a revolution that succeeds with support > 0 SHALL be credited to the supporters. | Two-polity fixture: support set at t is visible to WS-04 R5 at t + 1; a forced successful revolution with support > 0 gives M +0.3 between the new regime and the supporter and ends the op; in a colonial administration it emits `IndependenceDeclared` (WS-04 GOV-055). | §4.14.1, §4.14.5, P-04-R1, P-04-D6 | Core |
| DIP-123 | HF AI SHALL choose rebel support by the §4.14.4 option rule. | Fixture: a rival with believed unrest 0.5 and aff −0.6 draws an op when U ≥ 0.05; the same rival at unrest 0.1 does not; at most 2 ops per polity; macro polities issue none; the `AiDecision` shows the ΔP, cost and reputation terms. | §4.14.4 | Core |
| DIP-130 | Every WS-06 warning SHALL map to a §3.9 notification kind, and the always-on kinds SHALL interrupt advance. | A test raises each §3.9 kind once and finds it in the tick's notification list with its breakdown link (SYS-012); with `dip` not on `Auto`, a demand to the player stops advance on that tick even if the player selected no kinds. | §3.9, SYS-011, SYS-012, P-02-R3, P-02-R4 | Core |

## 6. Content/data

| File | Schema | Owner |
|---|---|---|
| `content/core/dip/params.ron` | every [D] constant of §4 by section (relations weights and τ, access levels, lender rules, notice months, detection k, reputation α0/β0/half-life, intel constants, bargaining constants, ladder thresholds, tier thresholds, cadence, rebel support k_reb, k0_S, k_ci (§4.14), sightings k_s and the degraded-report constant (§4.5.4)) | WS-06 |
| `content/core/dip/archetypes.ron` | `[Archetype { id, weights: [f64; 6], risk, honor, tau, nuclear_threshold, def_share_base, domain_prior: [f64; 5], rnd_split: [f64; 3], space_priority }]` | WS-06 |
| `content/core/dip/archetype_rules.ron` | ordered `[Rule { if: { subject, government, stance, tier, claims }, archetype }]`, first match wins | WS-06 |
| `content/core/dip/clauses_by_kind.ron` | default clause sets per `AllianceKind` and per subject kind (§4.3.1) | WS-06 |
| `content/settings/<s>/ai.ron` (optional) | `[(PolityId, archetype)]` overrides; `n_high_max` (default 6, Core and Full; ≤ 6, WS-02 bench) | WS-06 |
| `content/settings/<s>/treaties.ron` (optional) | extra tick-0 treaties as `Treaty` drafts | WS-06 |
| WS-08a `alliances.ron`, `claims.ron`, `subjects.ron`, `start.ron` `stance` | read (tick-0 treaties, claims, patronage, stance prior) | WS-08a |

Validation (ARC-051 style): weights sum to 1 (± 1e-9); every archetype referenced by a rule exists; every polity resolves to an archetype; clause references resolve; tick-0 treaties pass DIP-021.

## 7. Verification

### 7.1 Tests and stubs
Unit tests per DIP- ID, named `dip_NNN_*` (e.g. `dip_110_delegation_effective_next_d2`). Stubs until the owners host their policies: each `AI_POLICIES` entry defaults to `|_, _| vec![]` (WS-03/05/11 stability tests already run with their own rule-based stand-ins). WS-07's `wars.ron` scenario stub is retired when DIP-002 passes.

### 7.2 Batch bands (P-06-R3, with WS-10 via P-10-D1) [D, anchored as tagged]

**Batches.** Every band below is a G2 band (SYS-010, D-16) unless marked; WS-10's gate plan owns the final N and runtime (P-10-R1, OQ-9).

| Batch | Where | Live subsystems | N and unit | Runtime [D] |
|---|---|---|---|---|
| M2(g) prototype | `prototypes/ai/` | WS-06 at full rule depth; stubbed neighbors | 200 world-runs × 3 base seeds, DATE 1955–2060 | minutes (NumPy, vectorized over runs) |
| Smoke | CI, every PR | everything built so far (G1 time: triad live, `dip` stubs; after M6: all); test scale `ai_high` 3 (D-17a) | 8 world-runs, DATE 1955–1975 (240 ticks), player all-Auto | ≤ 8 × 240 × 100 ms ≈ 3.2 min serial at the SYS-008 ceiling; < 1 min on 4 cores. Checks only: no non-finite values, DIP-007 rejection rate, relations health, determinism (DIP-090) |
| Nightly (G2 bands) | dev machine | everything, DATE, ≤ 55 polities, Core content (player all-Auto + 5 HF AI + macro, D-17a) | 200 world-runs × 1,260 ticks (1955–2060) ≈ 11,000 polity-runs | ≤ 200 × 126 s ≈ 7 h serial at the ceiling; ≈ 1 h on 8 cores (runs are independent). The ceiling is per tick, so 6 HF instead of 4 changes the bound only through P-02-R6's recheck |

Units per band: world-level counts (war onsets, crises, nuclear use, regime changes, annexations, Defense treaties, duration) are per world-run, N = 200; dyad rates (nuclear dyads, democratic dyads) are per dyad-year, ≈ 1,100–1,500 dyads (47–55 polities) × 105 years × 200 runs; casus foederis honored is per trigger, pooled over runs (a few hundred triggers expected [D]). Ablations (DIP-104, Full) run in M2(g) only until after M8.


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
| P-06-A1 | WS-02 §9.2 (v1.5) | **Accepted with one clarification (v0.4).** `ai::decide(view, set: SubsystemSet)` (§3.7): `ALL` for every AI polity, and `decide` itself narrows a macro polity to `dip`, so WS-02 needn't know tiers; the player's `Auto` set whenever any entry is not `Manual` (empty with Advisor only: strategy refresh only); `advise` for one subsystem. The player's `Strategy` comes from its beliefs whenever any entry is non-`Manual` (already v0.3 §3.8 rule 1). This closes the overlap with P-02-D4: the mode lives in WS-02's `header.delegation`, applied by WS-02 (as WS-02 v1.5 already says), `dip.delegation` is dropped, and P-02-D4 is amended to say the same thing (§8.2). DIP-110 reworded |
| P-06-U1 | WS-09 §8 (v0.1) | **(a) Accepted, text (v0.4):** `ai::advise(view, subsystem) -> Vec<Order>`, the orders WS-02 `advise` returns (§3.7, §3.8; DIP-112). **(b) Accepted as Full:** `ai::advise_explained` with a per-order `Breakdown` (DIP-115, annex §A3) |
| P-06-U2 | WS-09 §8 (v0.2) | **Accepted (v0.4).** §4.5.4, DIP-045 (Core): WS-06 owns the draw (rate 1 − exp(−0.1·Q), degraded share 0.5/√(1 + Q), stream SIGHT); WS-11 owns the contact log's shape and retention (P-11-U1 shape used: `source: Intel`, kept 3 ticks; WS-11 v0.6 not merged at writing). Hand-off through `dip.sightings` read at R6b, so WS-06 never writes WS-11's block (ARC-021); truth from WS-11 `sighting_truth` (P-11-D2); other polities' sightings hidden from `PolityView` (P-02-D5) |
| P-06-W1 | WS-08a §8.1 (v0.5) | **Accepted, content-level (v0.4).** DIP-068 lists Sunda → Temasir and Ellisia → Kordana; §4.7.9 cites the claims and capitals (verified in content). The latent polities need nothing new: §4.7.7 independence, tick-0 `Patronage` and §4.14 rebel support cover them |
| P-06-G1 | WS-04 §9.2 (v0.6) | **Accepted, text (v0.4).** (a) §4.9.4 `SetUnity { intensity: 1 }`; (b) §4.14.4 `revolution_odds(b: &GovBelief, rs)` on believed L̂, R̂, Σ̂ and the public preset, compounded to 5 years; (c) §3.3 `JoinWar` gate (casus foederis: ethics box, PC 0, outside `war` vetoes; others as `DeclareWar`), §3.1 R1 reads; (d) §3.5 `elected_executive` definition is WS-04's |
| P-06-K1 | WS-08c §8.2 (v0.2) | **Accepted, text (v0.4).** §4.3.1 `ExtractionRights` row and §3.4: `Body` scope is off-Earth only; `extraction_rights(world, d)` ignores it for Earth deposits; peace terms grant Earth rights per deposit (§4.7.5) |
| P-06-S1 | WS-08b §8 (v0.6) | **Accepted, text (v0.4).** §3.4, §3.5, §3.7, §4.3.1, §4.6.1, §4.7.5, §4.9.4: `SurveyAccess` and `extraction_rights` consumers are WS-08c (WS-08b for extractors); believed NPV is WS-08c `deposit_npv`; the `spc` policy is WS-08b's and calls WS-08c's resource rule |
| P-06-R4 | WS-01 (D-17a) | **Accepted (v0.4); no seventh slot.** `n_high_max` = 6 in Core and Full; DIP-083 promotes in Core only after a high-fidelity polity's death, and says so (§4.11); DIP-071, 083 fixtures at `ai_high` 3; DIP-091 bench and §7.2 nightly at player + 5; smoke at 3; §3.6, §4.13, DIP-092 memory and time at 6 HF; OQ-D4 updated; P-10-D1 amended. A seventh slot (which would need a new WS-02 bench) was not proposed: it exceeds WS-02's benched maximum for a mechanism the G2 bands don't need |
| P-06-R1 | WS-01 (D-2, D-18(f)) | **Accepted with changes (v0.3).** §3.8, DIP-110–113. Changes: Advisor is a pure between-ticks query (`ai::advise`, RNG purpose ADVISE) rather than a D2 output, so it can never perturb state; `SetDelegation` is applied by WS-06 into `dip.delegation` (P-02-D4); the player gets an archetype and tier like any polity; player `Strategy` overrides are Full (DIP-114) |
| P-06-R2 | WS-01 (D-4) | **Accepted with changes (v0.3).** §4.14, DIP-120–123. Changes: the cap is reach (1 / 0.5 / 0.2), not a treaty cap; cost is paid out of the `intelligence` line (no new WS-03 line); detection is a third compliance family, `Subversion`, observed by the target and its patron (macro observers allege at the first hit); directly held `Colonial` regions without a polity are not targets in Core. WS-04's form is proposed in P-04-D6 |
| P-06-R3 | WS-01 (D-9), with WS-10 | **Accepted (v0.3).** §7.2 batch table: units, N, live set, runtime, smoke vs. nightly; handed to WS-10 as P-10-D1 |
| S-12 | WS-05 M2(b) (`prototypes/rnd/FINDINGS.md`, POAM #34 item 3) | **Accepted (v0.3)**, home in the R&D `AiPolicy` (`rnd::ai_orders`, hosted by WS-05): §4.9.4 rule, DIP-076; θ_kill 0.30 (weakly determined) and M_pause 2 live in WS-05 content (P-05-D2) |
| P-06-C1 | WS-07 §8 | **Applied v0.2** (accepted with modifications). `wars(world)` with two sides, `started`, `surprise` (§3.2), updated in R1 from orders; joiners enter by `JoinWar` in R1 and fight that tick, and never carry surprise. Surprise/warning rule: §4.7.3 (warning from public mobilization, deployments, open crises and ISR; probabilistic). Runtime ownership, settlements and transfers: §3.2, §4.7.5, per WS-07 §3.5, with this-tick lists written in R1 and R6. Macro force posture: the WS-07 stub adopted with aims-limited Attack (§4.10.2). Whole-polity promotion: §4.11. `forecast` on `combat_view_as_seen` views (§4.6.2). Modification: WS-06 starts no war in R6 (DIP-005); WS-07's R6-started-war rule stays valid but unused. Also: `owner(world, r)` comes from WS-06 (P-07-D1) |
| P-06b | WS-11 §8 | **Applied v0.2** (accepted). `Basing`, `Transit`, `Access` clauses (§4.3.1) read through `has_clause`; hostility via `wars`/`hostile`; runtime ownership; espionage and the public baseline on `force.intel` (§4.5); `believed_deterrence` in costs and threat (§4.1.3, §4.6.3); `potential`/`matchup_odds` as the screen (§4.6.2); macro posture orders (§4.10.2). Occupation stays WS-07's. Needs `force_intel_truth` (P-11-D1) |
| P-06c | WS-11 §8 | **Applied v0.2** (accepted) as §4.8 (`NuclearUse`: relations, reputation, cascades, taboo, strategy refresh) and §4.1.2/§4.8 (`MobilizationDeclared`: threat, warning, refresh) |
| P-06a | WS-05 §8 | **Applied v0.2** (accepted with one modification). `espionage_yield` (§4.5.3); export tiers as suggested plus an ally floor (`Sensitive`), `ExportPreference` floors and 0.1 hysteresis (§4.9.4); `intel_q` = Q_ij (§4.5.2); AI `RespondOffer` and aid offers (§4.9.4). Modification: AI contract types and `auto_design` use are **delegated** to WS-05's own policy under the §4.9.4 rule (P-05-D1), because the rules depend on WS-05 internals. Events read: §3.5 |
| P-06a | WS-08b §8 | **Applied v0.2** (accepted with modifications). `SurveyAccess`, `Access` (resupply facilities), `ExtractionRights`, `SharedDiscovery` clauses (§4.3.1). "Intel observations of others' missions and facilities": launches and facilities are already public in WS-08b; WS-06 adds no space-specific intel model in the MVP (P-08b-D1) |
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
| P-02-D1 | WS-02 | §3.2, §3.3, §3.4, §5 | Add world-level `dip: DipState` (owner WS-06; written in R1 and R6), `TreatyId(u32)`, `CrisisId(u32)`; WS-06 `OrderKind` variants (§3.3) and events (`CrisisOpened`, `CrisisClosed`, `WarDeclared`, `WarEnded`, `CasusFoederis`, `TreatySigned`, `TreatyLapsed`, `ViolationAlleged`, `SpyExposed`, `AiDecision`); subject ranges `dip.polity` (3 per polity) and `dip.compliance` (3 since v0.3: Strategic, Presence, Subversion; WS-05 binary encoding) after `force.intel`, both omitted by macro observers; `owner(world, r)` reads `dip.owner`; D2 runs `ai::decide` per AI polity with the fixed `AI_POLICIES` list (§3.7); `PolityView` exposes all of `dip` except other polities' `strategy`, `intel` rows and `macro_est` rows; the D2 + R6 budget split of §4.13; memory (v0.3, ≤ 55 polities): `dip` ≈ 0.13 MB (pair breakdowns `Lazy`), beliefs ≈ 0.11 MB at Core scale (4 HF observers) and ≈ 0.16 MB at 6, from the unassigned reserve; v0.3 adds `dip.delegation`, `dip.rebel` and the `SetRebelSupport` order | §3.1–3.7 |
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
| P-02-D4 | WS-02 | §3.3 D2/R1, §3.4 orders, notification contract (P-02-R3, P-02-R4) | **Amended v0.4 to match P-06-A1 and WS-02 v1.5.** (a) The delegation mode stays WS-02's `header.delegation`, applied by WS-02 in R1 (as WS-02 v1.5 §3.3 already says; WS-06 drops `dip.delegation`, so the v0.3 "applied by WS-06" clause is withdrawn). D2 calls `ai::decide(view, set)`: `SubsystemSet::ALL` for every AI polity (WS-06 narrows macro polities to `dip`), and the player's `Auto` set whenever any player entry is not `Manual` (possibly empty). Add `SubsystemSet` (bit set over `Subsystem`: `ALL`, `EMPTY`, `one`, `contains`). (b) WS-02 `advise(world, subsystem) -> Vec<Order>` returns WS-06 `ai::advise(&player_view, subsystem)`; RNG purpose ADVISE (9) under tag `"dip"` comes from the throw-away factory and is never created inside a tick. (c) Order variant `SetRebelSupport { target, level }`. (d) Add the §3.9 `dip.*` notification kinds; always-on interrupt kinds from WS-06 (OQ-11): `dip.war_declared` (principal), `dip.nuclear_use`, `dip.regime_imposed`/`dip.polity_absorbed` (target), and, while `dip` is not Auto, `dip.casus_foederis`, `dip.crisis_demand`, `dip.peace_offered`. The tick cap is WS-02/WS-09's. (e) RNG purpose SIGHT (10) under `"dip"` (§4.5.4) | §3.7, §3.8, §3.9, §4.5.4, §4.14 |
| P-04-D6 | WS-04 | §4.6, §4.12, §3.3 (form for P-04-R1) | Read `rebel_support_j` ∈ [0, 1] (WS-06, previous tick). Suggested form, mirroring P-04-D1: revolution logit ℓ_rev += 2·rebel_support; R* += 0.1·rebel_support before the clamp; macro revolution success × (1 + 0.5·rebel_support), capped at 1; colonial administrations included (success = `IndependenceDeclared`). Expose a pure `revolution_odds(summary_belief, rebel_support) -> f64` (monthly probability on an observer's believed L, R, Σ) for the WS-06 AI option rule (§4.14.4); emit the regime-change event with a `backed: bool` flag | §4.14 |
| P-05-D2 | WS-05 | §4.5.5 (AI defaults), `rnd::ai_orders` content | Host the S-12 triage rule in `rnd::ai_orders`: cancel when p_works < θ_kill = 0.30 [D, M2(b) B4, weakly determined]; always pause on an unsatisfied Penalty gate (M_pause = 2); start development at m_sci ≥ 0.67, highest p_works × perf first; values in WS-05 AI content. Cross-reference WS-06 §4.9.4. (S-13's slot release is WS-05's own) | §4.9.4, S-12 |
| P-10-D1 | WS-10 | gate plan (P-10-R1, #132) | WS-06's batch table (§7.2): G2 nightly 200 world-runs × 1,260 ticks at Core content with the player all-Auto (**amended v0.4, D-17a: player + 5 HF AI + macro**, ≈ 11,000 polity-runs, ≤ 7 h serial at the 100 ms ceiling); CI smoke 8 × 240 ticks at `ai_high` 3; per-band units (world-
| P-02-D5 | WS-02 | §3.8 `PolityView`, ARC-012 | (v0.4) `PolityView` exposes from `dip.rebel` only the ops whose supporter is the viewer, and from `dip.sightings` only the viewer's own (alongside P-02-D1's hidden `strategy`, `intel` and `macro_est` rows). A target learns of rebel support only through `Subversion` evidence (§4.4.2, §4.14.3), and sightings are the collector's intelligence; as built, the whole `dip` block would leak both. Also note `dip.delegation` no longer exists (P-02-D4 (a)) | P-2, §3.2, §4.5.4, §4.14.3 |
| P-11-D2 | WS-11 | §3.5, §4.14 (contact log, P-11-U1) | (v0.4) (a) Expose pure `sighting_truth(world, j) -> Vec<(RegionId, Domain, Echelon)>` over j's tracked units, sorted by unit id (truth, for WS-06's R6 draw only; no IDs leave it). (b) When refreshing the contact log, read `dip.sightings` at R6b stage start (this tick's list) and write each as a contact with `source: Intel`, `seen` = this tick and its `q` (WS-09 shows the reliability letter, §4.4.5 there); retention is P-11-U1's 3 ticks. Unit-level detection rules and the log's shape stay WS-11's | §4.5.4, P-06-U2 |run, dyad-year, trigger); DIP-104 ablations stay in M2(g) | §7.2 |

## 9. Open questions

| ID | Question | Default until decided |
|---|---|---|
| OQ-D1 | Is affinity public (as here), or a belief subject per pair? | **Closed (Sean, 2026-11-29): default accepted.** Public. A per-pair belief would cost 47² subjects per observer |
| OQ-D2 | Non-territorial war aims in the MVP? | **Closed (Sean, 2026-11-29): yes.** Regime change (impose, liberate), puppets and forced sphere entry, with a WS-04 contract (§4.7.8, P-04-D4); resource rights count as territorial aims (§4.6.1) |
| OQ-D3 | May polities be conquered? | **Closed (Sean, 2026-11-29): possible but very hard** (§4.7.9), with an easier unification path for mutual-capital claims; puppets and forced sphere entry are the usual outcome instead |
| OQ-D4 | `n_high_max` = 6 including the player (WS-02 bench) | **Closed (Sean, 2026-11-29): default accepted.** 6; since D-17a (v0.4) Core content uses 6 too (player + 5), with no promotion headroom at the start (§4.11); tests at 4 (`ai_high` 3) |
| OQ-D5 | Player delegation: run any subsystem's AI policy for the player as an advisor or autopilot? | **Reopened and closed by D-2 (Sean, 2026-11-29/30): Core.** §3.8, DIP-110–113 (P-06-R1); player `Strategy` overrides are Full (DIP-114) |
| OQ-D6 | Nuclear taboo dynamics (§4.8) in the MVP? | **Closed (Sean, 2026-11-29): default accepted.** In; one scalar |
| OQ-D7 | Restoring an absorbed polity (a government in exile, liberation of its former regions)? | **Closed (Sean, 2026-11-29): default accepted.** Post-MVP. Dead polities keep their slot, so it can be added later without a format change |
| OQ-D8 | The capital-claim rule also makes Westmark ↔ Bothnia a unification pair (the divided-Germany analog). Intended? | **Closed (Sean, 2026-11-29): default accepted.** Yes; it follows from the data |

## 10. Sources

- Bargaining model: [Fearon 1995, Rationalist Explanations for War](https://www.cambridge.org/core/journals/international-organization/article/abs/rationalist-explanations-for-war/E3B716A4034C11ECF8CE8732BC2F80DD); [Powell 2006, War as a Commitment Problem](https://pages.ucsd.edu/~bslantchev/courses/pdf/powell-io2006.pdf); [Wikipedia: Bargaining model of war](https://en.wikipedia.org/wiki/Bargaining_model_of_war).
- Alliance reliability: [Leeds, Long & Mitchell 2000](https://econbiz.de/Record/reevaluating-alliance-reliability-leeds-brett-ashley/10010801511); [Leeds 2003](https://www.cambridge.org/core/journals/international-organization/article/abs/alliance-reliability-in-times-of-war-explaining-state-decisions-to-violate-treaties/EC9C08122EC24E9800F7AFE6000672E4); ATOP [Leeds et al. 2002](https://ideas.repec.org/a/taf/ginixx/v28y2002i3p237-260.html).
- War and dispute frequency: [Reiter, Stam & Horowitz 2016](https://batten.virginia.edu/revised-look-interstate-wars-1816-2007); [Clauset 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC5834001); [Wikipedia: Militarized interstate dispute](https://en.wikipedia.org/wiki/Militarized_interstate_dispute); audience costs (Fearon 1994) as cited in [Gibler & Miller 2024](https://ideas.repec.org/a/sae/compsc/v41y2024i4p463-481.html).
- Foreign-imposed regime change: Downes & Monten 2013, *Forced to Be Free?*, International Security 37(4) [R: count not checked].
- Repo: ADR-0008 (binary facts as logit beliefs), WS-05 §4.2.3 (binary evidence encoding), WS-07 §3.5–3.6, §4.2.8, §4.10, WS-11 §4.11–4.14, WS-04 §4.6, §4.11, §6.1b.
