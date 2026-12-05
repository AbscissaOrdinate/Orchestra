# WS-11 — Force Design, Manpower, Basing, Munitions & Strategic Forces
Status: Draft v0.6 (2026-12-04; revises Approved v0.5 of 2026-12-01, which stands until Sean re-approves, POAM #230) · Parent: ConOps v0.6 §3 (force design, manpower & readiness, basing, munitions, strategic forces, combat ROE rows), §5 (P-2, P-3, P-4, P-6, P-7, P-8, P-10, P-11, P-12), §6 and §6.1, R-6, SYS-002, SYS-004, SYS-006–SYS-009, SYS-011, SYS-012 · Depends on: WS-02 v1.5 (§3.2, §3.3 R5b/R6b and notifications, §3.5 `Lazy`, §3.8, ARC-024, ARC-027, ARC-044, ARC-081, ARC-090), WS-03 v0.8 (§2.2–2.3, §3.6, §3.9, §3.13), WS-04 v0.6 (§3.1–3.4, §4.2, §6.3; GOV-084), WS-05 v0.5 (§3.6, §4.6–4.8, §4.10, §6.3; P-11a/b, P-11-T1), WS-06 v0.4 (§3.1, §3.2 `Sighting`, §3.4, §3.7, §4.5.4, §4.7.9, §4.9.4; P-11-D1, P-11-D2), WS-07 v1.1 (§3.2–3.7, §4.2–4.10; P-11-C1–C7), WS-09 v0.2 (D14, UI-088; P-11-U1), WS-08a v0.5 (§3.2, §3.5), WS-08b v0.6 and WS-08c v0.1 (P-11a–e, P-11-S1), salvo note v0.3, Lanchester note v0.1 · Last updated: 2026-12-04
Tiering: Core 77 SHALL · Full 5 SHOULD · annex: `docs/specs/full/WS-11-full.md`

Tags: **[V]** verified (source linked, or computed and reproducible) · **[R]** recalled, not checked · **[D]** design choice (to be tuned in the M2(e) prototype, §7).

Requirement prefix: `FRC`. Real-world orders of battle are inspiration for presets only; every template in the setting is fictional (ADR-0003).

**v0.6 changes (response session, 2026-12-04; `prompts/response/WS-11.md`).** v0.5's change notes moved to the annex (§I). Re-approval is needed because a Core interface was added (§5 R5 of `prompts/project-setup.md`).
- **Contact log (P-11-U1 amended v0.2 by Sean, accepted with changes; P-11-D2, accepted).** Each high-fidelity polity keeps a private log of foreign units it has seen: cell, domain, estimated echelon and owner, count, source (engagement, ISR, intelligence) and month seen, kept 3 ticks and capped at 2,048 entries. R6b refreshes it from this tick's engagements, a WS-11 detection draw (WS-07's search formula on own sensors plus ISR coverage) and WS-06's `dip.sightings`. Pure `contacts(world, viewer)` serves the WS-09 map; pure `sighting_truth(world, j)` serves WS-06's draw. Changes from the proposal: `cell: Cell` instead of a region (space contacts sit at Sol nodes); identical reports merge into one entry with a `count`; macro polities keep no log (§3.1, §3.2, §3.8, §4.14.3). New FRC-093 (Core).
- **ROE text (P-11-C7, accepted).** §4.7.4 now says `evade_below` declines before an engagement (break-off inside one is Full, WS-07 CBT-066); `withdraw_below` relocates only ground units; ROE exits never capture.
- **Budgets.** The log adds ≤ 0.20 MB to `force` at 6 high-fidelity polities (inside FRC-141's 3.3 MB) and one keyed stream per observer per tick (`"frc"`, purpose CONTACT; FRC-140). Outbound: P-02-F2 (WS-02 §3.2 comment and §5 snapshot row, text only) (§8.1).

---

## 0. Design intent: what the system should teach

The player runs a defense ministry, not a battle. The lessons the model must produce without scripts:

1. **Forces are built years before they fight.** Equipment comes from WS-05 production lines with multi-year lead times. Nuclear operators and pilots take two years to train, and senior officers take a decade of service. "When the invasion begins, the army you built is the army you fight with" is War Footing's premise [V: [War Footing store page](https://store.steampowered.com/app/4727860/)], and it is ours.
2. **Upkeep is the budget.** O&S and personnel cost more than procurement over a unit's life (WS-05 §4.7.4). An unfunded force decays into a paper force: units still on the map, readiness falling month by month.
3. **Manpower is labor, and specialists are the bottleneck.** Every soldier is withdrawn from WS-03's labor force. Conscription is cheap in pay and expensive in output; it can't fill specialist classes. A carrier with a full deck crew and half its reactor operators is half-manned.
4. **Structure is a choice.** Templates are customizable, research unlocks new slots and doctrines, and a refit costs experience. There is no best template, only trade-offs among firepower, upkeep, supply need and mobility.
5. **Deterrence is a perception.** Second-strike capability matters through what rivals believe about it (P-2), so ISR and secrecy matter.

## 1. Purpose & scope

WS-11 owns the `force` block (WS-02 §3.2): formation templates and their rollup into unit aggregates, tracked units and their lifecycle, groupings and deployment, manpower, readiness, bases, munitions stockpiles, supply capacity, strategic forces and ISR assets, for both fidelity tiers.

**In (MVP):** everything in the ConOps §3 force rows; the WS-07 per-unit input contract (salvo note §8, Lanchester note §7); standing rules of engagement storage (D-8); start-state mapping for the WS-08a `forces` and `tech.nuclear` fields; the `frc.*` notifications; WS-11's AI order policy (WS-06 §3.7).

**Core vs. Full (D-1).** Everything above is Core except training programs other than `standard`, schools, accession policy by age, education and aptitude, the officer channel mix as a policy lever, doctrine personnel modifiers, unit and equipment sales, shipyard capacity limits and second-hand age (annex §A–§F). Their interfaces stay whole in §3, with the Core default stated where they appear.

**Out:** tactical combat and engagement resolution (WS-07); generals and leaders; tracked division and corps HQs; detailed logistics networks (supply is capacity along region edges, §4.9); nuclear exchange modeling (use is an event, §4.11); cyber and EW beyond the `ew` modifier; player-authored doctrine (doctrines are content options, §4.2.4); unit-level loyalty during coups (OQ-F6, deferred); orbital movement and Δv (WS-08b owns them); rank ladders, promotion by grade, MOS/rating codes, a separate NCO tier, and per-person age tracking (detailed personnel management, ConOps §3).

## 2. Decisions

| # | Decision | Recommendation |
|---|---|---|
| 1 | Template schema and rollup | **Templates are trees of content element types (company level) and sub-templates, with equipment slots keyed by role (WS-05 hull class or a kit class) and personnel slots keyed by class.** A unit holds one fill per role and per class. Aggregates are a pure, cached function of (template version, fills, design stats, doctrine), with one breakdown term per role. Five field operators only. |
| 2 | OQ-6 (force block placement, loss path) | **Already closed in WS-02 v1.0** (§3.3, ARC-024): WS-11 writes `force` in R5b and R6b only; WS-07 writes `engagements` only. This spec adds the R6b rules (§4.8) and the engagement record fields WS-11 needs (P-07b). |
| 3 | Aggregate set for WS-07 | **`UnitCombatView`**: the salvo §8.1–8.3 fields plus Lanchester `GroundStats { o[w], c[t], mobility, frontage }` (P-11-L1). Strength s, readiness r, supply ratio y and experience q(x) are separate fields that WS-07 applies at parameter level (P-07-F1). The six P-10 headline scalars are summaries for UI and AI (P-CON-F1). |
| 4 | Manpower and mobilization | **Content-defined personnel classes** (7 MVP rows, one training program each in Core) with per-class pipeline lag, yield, separation, source and conscript eligibility. Polity-level stocks per class; units hold counts per class. **Manning m is a softmin over a unit's critical classes; s = min(equipment fill, m).** Four unit statuses (Active, Reserve, Cadre, Mothballed) with readiness caps and lags. Sex and age enter through per-class content profiles. |
| 5 | Era presets | **31 template lines in 7 services (80 versions),** ≈ 40 element types and 12 doctrines in tranche 1; the **Core tranche** is 18 lines, 22 versions, 15 elements and 7 doctrines (§6.4). Research unlocks versions, slots and doctrines through `requires` lists; the player may also define custom templates from unlocked elements (§4.2.3). |
| 6 | `military_power` (OQ-F1, revised) | **Bounded potential index I = V·s·r·σ(y)·q(x),** vector by domain, scalar = weights · vector (default weights 1). Used for budgeting, UI ranking and the AI's first-pass threat screen; never for combat resolution (§4.13). |

Options and trade-offs behind these decisions (D1–D7): annex §H.

## 3. Interfaces

### 3.1 Stage placement (WS-02 §3.3)

| Stage | WS-11 function | Writes | Reads (stage-start) |
|---|---|---|---|
| Scenario start | `force::init` | `force` (units, bases, stocks per class, stockpiles from WS-08a bands and `forces_start.ron`, §6.3) | setting, content, `rnd` designs |
| R1 ApplyOrders | `force::apply_order` | `force` order fields (queued lifecycle actions, deployments, templates, priorities, ROE) | orders; WS-04 `gate_orders`; WS-06 `has_clause` |
| R5b Forces | `force::forces` | `force`: absorptions from this tick's `dip.absorbed` first (§4.8.4); deliveries → units/depot/base stocks; intake, pipelines, transfers, separations, conscript releases; status transitions and mobilization; readiness, experience; replacements; refits; movement; supply; base construction; warhead production; reloads (incl. WS-08b `resupply_flows`); service and polity summaries; ISR `Observation`s; events; `frc.*` notifications (§3.10) | `rnd.outputs.deliveries` (R3, same tick); `econ` funded fractions and recruitment pool (R4, same tick); `gov` laws and `coercion_loyalty` (R5, same tick); `space` positions (stage start); WS-06 access matrix and clauses (previous tick) |
| R6 External | `force::combat_view`, `force::combat_view_as_seen`, `force::base_view`, `force::isr_coverage` (pure, called by WS-07); `force::sighting_truth` (pure, called by WS-06 for its sighting draw, §4.14.3) | nothing | `force` (R5b-committed) |
| R6b Losses | `force::losses` (before WS-07's `cbt::apply_control`, WS-07 §3.1) | `force`: Δs in record order, withdrawals, destroyed and captured units, munitions and CM spent, base damage and capture, macro losses, casualties by class; WS-08b `space.hazards`; then the contact-log refresh (§4.14.3) | `engagements`, `space.hazards`, `control`, `dip.sightings` (stage start) |
| R7 Tier | `Tiered for ForceBlock`, incl. force-only promotion and demotion on WS-07's contact list (§4.12.1, P-02-C2) | `agg.military_power`, `force.macro`, detail `Option` | R6b results |
| D1/D2 | `force::deterrence`, `force::believed_deterrence`, `force::potential`, `force::matchup_odds`, `force::rollup`, `force::validate_template`, `force::force_intel_truth`, `force::contacts` (pure; `contacts` takes `&World` and serves the UI, never D2); `force::ai_orders` (WS-06 `AI_POLICIES` entry `"frc"`, §4.15) | nothing (`ai_orders` returns orders) | `PolityView` for the believed forms and the AI rule; `World` for `force_intel_truth` (WS-06 I1 truth only) |

Lags that follow (stated so nobody is surprised): manpower drawn in R5b reaches WS-03's labor force next tick (WS-02 §3.3). WS-03 sees this tick's upkeep demand in next tick's R4. Deliveries from R3 arrive in R5b the same tick (RND-093). WS-04 reads personnel and readiness one tick old (WS-04 §3.3). A unit created in R5b gets a WS-08b `positions` entry from the next tick (WS-08b §3.3). Combat losses reach `military_power` in the same tick (ARC-024).

### 3.2 Data model (sketch; Rust types are the schema, ADR-0001)

```rust
pub struct BaseId(pub u32);  pub struct GroupId(pub u32);  pub struct TemplateId(pub u16);  // dense, never reused
// Cell, EdgeKind, EngagementId: WS-02 ids (WS-07 P-02-C1); TargetClassIdx: WS-05 v0.4.2
pub struct ClassIdx(pub u8);                                // content personnel class, sorted by string ID

pub struct ForceBlock {
    pub units: Vec<Unit>,                 // dense by UnitId (global, owner in Unit); dead units keep their slot
    pub groups: Vec<Group>,
    pub bases: Vec<Base>,                 // owned by this polity (host may differ)
    pub templates: Vec<TemplateDef>,      // custom templates; content presets are referenced, not copied
    pub depot: BTreeMap<DesignId, f64>,   // national equipment stock (ground vehicles, aircraft, kit)
    pub manpower: Vec<ClassStock>,        // one per content class (§4.5)
    pub doctrine: Vec<(ServiceIdx, DoctrineIdx, Tick /* adopted */)>,
    pub priorities: ServicePriorities,    // rationing weights when funded fraction < 1
    pub roe_defaults: Vec<(ServiceIdx, PostureKind, Roe)>,   // polity overrides of the doctrine's posture defaults (§4.7.4); sorted
    pub strategic: Strategic,
    pub summary: ForceSummary,            // Tracked polity-level outputs (§3.3–3.8), incl. potential by domain
    pub macro_: Option<MacroForce>,       // macro tier only (§4.12)
    pub contacts: Vec<Contact>,           // contact log (§4.14.3); high-fidelity polities only, else empty; sorted by key; ≤ 2,048
    agg_cache: Vec<UnitAgg>,              // #[serde(skip)]; rebuilt on load and on any fill/template/doctrine change
}

pub struct Unit {
    pub id: UnitId, pub owner: PolityId, pub alive: bool, pub name: String,
    pub template: (TemplateRef, u8 /* version */), pub service: ServiceIdx, pub domain: ForceDomain,
    pub status: Status,                   // Active | Reserve | Cadre | Mothballed | Refit { until: Tick, to: u8 }
    pub fills: Vec<Fill>,                 // equipment, one per role, sorted by role ID
    pub crew: Vec<CrewFill>,              // personnel, one per class present, sorted by class
    pub conscript_share: f32,
    pub s: Lazy, pub readiness: Lazy, pub experience: Lazy /* x ∈ [0, 1] */, pub supply: Lazy /* y ∈ [0, 2] */,
    pub home: BaseRef,                    // Base(b) | Unit(carrier or tender) | None
    pub location: RegionId, pub path: Vec<RegionId>, pub posture: Posture,
    pub op_cell: Option<Cell>,            // air units: operating region set by Deploy, within range/2 of home (WS-07 §4.2.2)
    pub entered_from: Option<(RegionId, EdgeKind)>,   // this tick's last movement edge; cleared at the start of R5b movement
    pub group: Option<GroupId>,
    pub magazines: Vec<MagStock>,         // ships, batteries, spacecraft: (class, ≤ 2 lots, cap)
    pub cm_stock: u32,
    pub commissioned: Tick,
}
pub struct Fill { pub role: RoleIdx, pub item: Item /* Design(DesignId) | Kit(KitIdx) */,
                  pub auth: f32, pub on_hand: f32 }   // on_hand ≤ auth; ships and spacecraft: condition in [0, 1]
pub struct CrewFill { pub class: ClassIdx, pub auth: f32, pub on_hand: f32, pub critical: bool }
pub struct ClassStock {                   // polity-level, per class
    pub pipeline: Vec<Cohort>,            // one entry per (channel, program, intake tick): count, months left, x₀
    pub unassigned: f64,                  // qualified, not yet in a unit
    pub unassigned_x: f64,                // count-weighted mean experience of `unassigned` (graduates arrive at their program's x₀)
    pub program: ProgramIdx,              // program for new intake (§4.5.10); Core: always `standard`
    pub conscripts: [f64; 24],            // in units, by months of service remaining (conscript_ok classes only)
    pub reserve_pool: f64,                // qualified ex-service personnel, not in a unit
    pub wounded: [f64; 4],                // returning to unassigned, by months remaining
}
pub enum Posture { Garrison, Defend, Attack, Patrol, Blockade, Strike { target: Cell }, Deter, Recon, Transit }
pub enum ForceDomain { Land, Sea, Air, Space, Strategic }    // potential split (§4.13)
pub enum PostureKind { Garrison, Defend, Attack, Patrol, Blockade, Strike, Deter, Recon, Transit }   // Posture without payload
pub struct Roe { pub evade_below: Option<f32>, pub withdraw_below: Option<f32> }   // D-8; both None = Engage; semantics WS-07 (P-07-R1)
pub type Domain = ForceDomain;           // the name WS-06's `Sighting` uses
pub enum Echelon { Element, Company, Battalion, Regiment, Brigade, Ship, Squadron, Spacecraft, Constellation }   // content `echelon`
pub struct Contact {                     // §4.14.3; P-11-U1 (amended v0.2), P-11-D2; no unit ID is stored or exposed
    pub cell: Cell, pub domain: Domain, pub echelon_est: Echelon, pub owner_est: Option<PolityId>,   // key, in this order
    pub count: u16,                      // units matching the key when last seen
    pub source: ContactSource,           // Engagement | Isr | Intel (best this tick, in that order)
    pub seen: Tick, pub q: Option<f32>,  // q: WS-06 reliability, Intel only (max over this tick's sightings)
}

pub struct Group { pub id: GroupId, pub owner: PolityId, pub kind: GroupKind /* Squadron | Fleet | Wing | AirForce | OrbitalGroup | JointTaskForce */,
                   pub name: String, pub members: Vec<UnitId>, pub subgroups: Vec<GroupId>,
                   pub area: Vec<RegionId> /* JTF: its theater */, pub posture: Option<Posture>,
                   pub roe: Option<Roe> /* None: inherit (§4.7.4) */ }

pub struct Base { pub id: BaseId, pub owner: PolityId, pub host: PolityId, pub region: RegionId, pub kind: BaseKindIdx,
                  pub level: u8, pub damage: Lazy /* capacity lost, [0, 1] */, pub building: Option<(u8, Tick)>,
                  pub munitions: Vec<MagStock>, pub active: bool /* false when host access lapses or the region is hostile-controlled */,
                  pub subcell: Option<u8> /* WS-07 §4.2.9; default placement when None */ }

pub struct Strategic { pub warheads: Tracked, pub production: Option<WarheadLine>, pub tested: bool,
                       pub alert: AlertLevel /* from WS-04 nuclear-posture law, §4.11 */ }
```

`UnitAgg` (§4.3) and `UnitCombatView` (§3.5) are derived values, never serialized. `Lazy` per unit: `s`, `readiness`, `experience`, `supply`, plus each base's `damage` (ARC-044 pattern). Everything polity-level in `summary` is `Tracked` (WS-02 §3.5), including per-class stocks and the potential per domain.

### 3.3 Orders (WS-11 variants of `OrderKind`)

| Order | Effect | Gate / rejection |
|---|---|---|
| `DefineTemplate { def }` / `RetireTemplate { id }` | Adds a custom template (validated, §4.2.3) or hides one from new raises | Rejected if `validate_template` fails (each error named) |
| `RaiseUnit { template, version, home, status, designs: [(role, design)] }` | Creates a unit (§4.4.1) | Template locked; designs not of the role's hull class; home base lacks capacity |
| `RefitUnit { unit, version, designs }` | Version bump and/or design change per role (§4.4.2) | Version locked; ship or spacecraft refit without a yard (ship) or depot facility (spacecraft) |
| `SetUnitStatus { unit, status }` | Active ↔ Reserve ↔ Cadre ↔ Mothballed (§4.5.5) | Illegal transition (table §4.5.5), incl. irreversible reactivation |
| `Decommission { unit }` / `SellUnit { unit }` / `SellEquipment { design, count }` | §4.4.3 | Unit in combat this tick; SellEquipment above depot count; Core: both sale orders locked (Full, annex §E) |
| `Mobilize { scope: Unit(u) \| Service(s) \| General }` / `Demobilize { scope }` | §4.5.6 | `General` is gated by WS-04 (PC cost, P-04f) |
| `SetTrainingProgram { class, program }` | Program for **new** intake of that class (§4.5.10); cohorts already in the pipeline keep theirs | Program locked (its `requires`); Core: every program but `standard` is locked (Full, annex §A) |
| `SetAccessionPolicy { enlist_age, officer_mix, education_min }` | National accession policy within content bounds (annex §C) | Outside the bounds; a channel with share > 0 that is locked; Core: locked (Full) |
| `SetClassPriority { weights }` / `SetServicePriority { weights }` | Allocation of scarce class stock (§4.5.3) and of underfunded lines (§4.6.3) | Any weight < 0 |
| `FormGroup { kind, members, area }` / `EditGroup` / `DisbandGroup` | §4.7 | Members of another polity; a member in two groups of the same kind |
| `SetRoe { scope: Group(g) \| Posture { service, posture: PostureKind }, roe: Option<Roe> }` | Sets a group's ROE or the polity's default for a service and posture; `None` clears it back to inheritance (§4.7.4) | Group of another polity; a threshold outside (0, 1) |
| `Deploy { target: Unit(u) \| Group(g), region, posture, op_cell: Option<Cell> }` | Sets destination, posture (incl. `Strike { target }`) and, for air units, the operating region (§4.7) | No path through passable regions (§4.7.2); posture illegal for domain; air destination beyond ferry range of any usable base; `op_cell` beyond range/2 of the home base. Strike reach isn't checked here: WS-07 checks it at resolution (`StrikeOutOfReach`) |
| `Rebase { unit, base }` | Changes home base | Capacity or access missing |
| `BuildBase { region, kind, subcell: Option<u8> }` / `CloseBase { base }` | Adds one level (§4.10.3) or closes | Region attribute caps; host access; sea region |
| `TransferMunitions { from, to, class, count }` | Moves lots between bases over the supply graph (§4.8.3) | No path; count > stock |
| `SetDoctrine { service, doctrine }` | §4.2.4 | Doctrine locked |
| `SetWarheadProduction { rate }` | §4.11.1 | Fission-weapon tech not `Proven`; no `NuclearComplex` base |
| `NuclearTest` / `NuclearRelease { target, count, kind }` | §4.11.3 | Gated by WS-04 (posture law ≠ no program; P-04f); no warheads |

AI polities and delegated player subsystems emit the same orders through `force::ai_orders` (§4.15); macro polities emit none (§4.12). Every order here is `Subsystem::Force` for delegation (WS-02 §3.3). Invalid orders become rejection events (ARC-022). **Obligations never reject an order** (WS-06 DIP-024, P-11-D1): `SetWarheadProduction`, `NuclearTest`, `Deploy` and `BuildBase` are checked only against permission clauses (`Basing`, `Transit`, `Access`, read through `dip::has_clause`) and WS-04's gates.

### 3.4 WS-03 contract

**From WS-03 (R4, same tick):** recruitment pool by sex and 5-year band, ages 15–49 (ECO-084); educational attainment shares (secondary, tertiary) by sex and band (P-03o; read only by the Full accession levers, annex §C); average wage (for pay); funded fraction φ per line: `defense_personnel`, `defense_os`, `defense_procurement` (WS-11 share, P-03l), `internal_security` (P-03m); unemployment rate.

**To WS-03 (R5b, read next tick):**

| Item | Definition | § |
|---|---|---|
| Upkeep demand per line | personnel pay and per-intake training cost (§4.5.7), O&S (§4.6.1), WS-11 procurement demand: base construction, kit, warhead production, refit labor (P-03l), all real | §4.5, §4.6, §4.10.3, §4.11.1 |
| Military personnel withdrawn, by sex and band | per class: active + mobilized personnel in units + pipelines + unassigned + 0.1 × reserve-status personnel [D], mapped to bands by each class's profile (§6.2) | §4.5.2 |
| War casualties by sex and band | deaths from R6b by class (§4.8.1) through the same profiles; captured personnel separately (out of the labor force until their war ends, OQ-F9) | §4.8 |
| Capital destruction events | base damage and capture (value = base build cost × damage); nuclear use (§4.11.3) | §4.10.4 |
| Absorption | an absorbed polity's withdrawn personnel drop to 0 in the tick of absorption, so they rejoin the population WS-03 merges into the annexer (P-03-D4, P-11-D1) | §4.8.4 |

### 3.5 WS-07 contract (WS-07 Approved v1.0.1 §3.2–3.6; P-07b, P-07-F1, P-07-F2 closed there)

WS-07 reads nothing from `force` except through these pure functions (P-10, SYS-009, ARC-024):

```rust
pub fn combat_view(world: &World, u: UnitId) -> UnitCombatView;   // salvo §8.1–8.3 + Lanchester §7 GroundStats
pub fn combat_view_as_seen(world: &World, viewer: PolityId, u: UnitId) -> UnitCombatView;   // P-11-C1
pub fn base_view(world: &World, b: BaseId) -> BaseCombatView;     // target_class facility: staying power, intrinsic layers (none in MVP), munitions, subcell
pub fn isr_coverage(world: &World, p: PolityId, r: RegionId) -> f64;  // §4.14.2; detection input and Lanchester j_side

pub struct UnitCombatView {
    pub unit: UnitId, pub owner: PolityId, pub location: RegionId, pub posture: Posture /* Strike carries its target */,
    pub group: Option<GroupId>,     // lowest tactical group: squadron, wing or orbital group; else JTF; else None (WS-07 §4.2.7)
    pub op_cell: Option<Cell>,      // air units' operating region (from Deploy)
    pub entered_from: Option<(RegionId, EdgeKind)>,   // this tick's last movement edge (WS-07 π_cross, withdrawal)
    pub target_class: TargetClassIdx, pub orbit: Option<NodeId>,       // orbit from WS-08b positions
    pub s: f64,                     // strength = N (min of equipment fill and manning); never multiplied in again
    pub readiness: f64,             // r ∈ [0, 1]
    pub supply: f64,                // y ∈ [0, 2], sufficiency ratio (delivered / need)
    pub experience: f64,            // q(x) ∈ [0.8, 1.5]
    pub staying_power: f64, pub signature: f64, pub signature_fired: f64, pub sensor: f64, pub ew: f64, pub aew: bool,
    pub cm_stock: u32, pub cm_cap: u32, pub cm_per_threat: f64,
    pub mounts: Vec<MountView>,     // munition_class, rate, cap, stock lots | aircraft: count, sortie_rate, loadouts (+ base stock ref)
    pub layers: Vec<LayerView>,     // ordered: kind, munition_class or consumes=false, channels, range_band, stock/cap
    pub reload: ReloadRule, pub doctrine: SalvoDoctrine,             // salvo §7.3 preset from the service doctrine; break_loss
    pub ground: Option<GroundStats>,                                  // land units (P-11-L1)
    pub speed: f64, pub range: f64,
    pub mass_t: f64,                // Σ design mass × on_hand (spacecraft debris, WS-07 §4.8); 0 for others is allowed
    pub roe: Roe,                   // resolved standing ROE (§4.7.4); WS-07 applies it (P-07-R1, P-07-F3)
}
pub struct GroundStats { pub o: Vec<f64> /* per weapon class, at s = 1 */, pub c: Vec<f64> /* per target class, Σ = 1 */,
                         pub mobility: f64, pub frontage: f64 /* km */ }
```

- **`combat_view_as_seen(world, viewer, u)`** runs the same rollup with the viewer's `believed_stats` for u's designs (WS-05 §4.6.4). It keeps s as true (perfect battle-damage assessment, salvo G-4) and sets r = 1, y = 1 and x = 0.3 (nominal) [D, WS-07 §3.2]. It reads only the viewer's beliefs and u's public composition (template and designs), never u's true readiness, supply or experience. WS-07 evasion, the Measured doctrine and WS-06 AI call it.
- **ROE.** `combat_view` carries the unit's resolved `roe` (§4.7.4). `combat_view_as_seen` reports the owner's doctrine default for the unit's service and posture, never a group or polity override, since those are private orders [D].
- **`staying_power`** is also what WS-08b's debris hazard uses (ds = min(s, 1/staying_power), WS-08b §4.9.7, P-11e); hazards are Full on WS-08b's side (WLD-105), and the field is already in the view.
- **`base_view`** `layers` are intrinsic base defenses only, and there are none in the MVP. Co-located batteries defend through their own unit layers, so nothing is counted twice (P-11-C1).
- **`aew`** is true for air units whose root design carries the WS-05 `aew` flag (P-05g) (P-11-C6).
- **Hooks.** The parameter-level use of s, r, y and q(x) is WS-07 §3.3 (P-07-F1, accepted with p_cap clamps and no q on soft kill). WS-11 supplies the values and never pre-multiplies them.
- **From WS-07 (`engagements`, R6):** the WS-07 §3.4 `EngagementRecord` schema. WS-11 applies `UnitResult` and `BaseResult` and `MacroLoss` in R6b (§4.8). `FacilityResult`, `debris` and `dv_spent` are WS-08b's. `control` is WS-07's, written after WS-11's R6b function. The same records feed the contact log (§4.14.3): each side's units become contacts for the other side's high-fidelity polities.
- **`forecast`** (WS-07 §3.6, P-07-F2) is the source for fitting `matchup_k` (§4.13.3).
- **Postures:** WS-07 §4.2.3 defines what each posture does in combat; WS-11 owns legality, tempo and basing (§4.7.3).

### 3.6 WS-05 contract (accepts WS-05 P-11a and P-11b)

- **Stats:** unit aggregates use `DesignStats.achieved` (true) for simulation (RND-054); other polities' reasoning uses `believed_stats` (P-11a).
- **Deliveries (R3 → R5b):** ship and submarine designs create one tracked unit per delivered hull at the line's site base (§4.4.1); spacecraft create units at the launch site named in `Procure`, or join a named constellation unit (`destination: Unit`); ground vehicles and aircraft go to `depot`; munition lots go to the destination base's stock (salvo option C, §4.8.3); refit lots (`destination: Unit`) complete a refit (§4.4.2).
- **O&S:** non-personnel O&S per unit-year from WS-05 §4.7.4 with its foreign share and `embargoed` flag (§4.6.1).
- **Sales:** `SellUnit` and `SellEquipment` create WS-05 spot listings (§4.8.4 there); on sale, the unit is removed and the buyer receives a delivery of that design (P-05c).
- **Refit:** a design change in a role is a WS-05 `ReviseDesign` result or another existing design; WS-11 only applies it (P-11a).
- **Captures:** a captured unit or base equipment adds 1 unit of that design to the captor's `depot`, which satisfies WS-05's `ReverseEngineer` precondition (§4.8.7 there; reverse engineering is Full in WS-05).
- **Macro quality:** macro equipment efficiency uses `MacroRnd.level` (§4.12; P-11a).
- **Rotary (P-11b accepted):** rotary hulls fill roles in army aviation templates (tracked as squadrons, ConOps §6.1 Air row) and in ship flights (sub-slots of ship templates). Basing reads the design flags `no_runway` (any army base, any air base, any ship with `flight_deck`), `sea_only` (sea zones and coastal bases only) and `ship_capable`.
- **WS-05 v0.5 fields WS-11 reads (P-05c–g applied there; P-11-T1 accepted here):** `DesignStats.air_capacity`, `troop_capacity`, the `flight_deck`, `yard` and `aew` flags; ground `firepower[w]` per WS-07 weapon class, so a template role carries no weapon split (§4.2.1, FRC-019); `crew_by_class` keyed by WS-11 `ClassIdx`, which replaces the ship template's class shares (§4.2.1); ship lines name their Shipyard base in `Procure.site` (`ProductionLine.site: Option<BaseId>`). Full on both sides: the shipyard tonnage limit (`site_capacity`) and second-hand `age_months` (annex §F); in Core, `site_capacity` returns +∞ and every delivery has age 0.
- **Core hulls:** Core force templates use only WS-05's 26 Core hulls (WS-05 §6.3, P-11-T1(b)); §6.4.

### 3.7 WS-04 contract

- **From WS-04 (R5, same tick):** conscription law (none / selective / universal) with its term and draft age band; women's status (per-class sex eligibility, §4.5.2); nuclear-posture law (§4.11.2); `coercion_loyalty[faction]` (read and reported; no unit effect in the MVP, OQ-F6); gate results for `Mobilize { General }`, `NuclearTest`, `NuclearRelease` (P-04f). The term (6–36 months, default 24) and draft band (within 17–27, default 18–20) arrive through WS-04's `SetConscriptionTerms`, and women's status is the ordered `WomensStatus { Restricted < Partial < Equal }`, compared with each class's `female_min_status` (WS-04 GOV-084, P-11-G1).
- **To WS-04 (previous tick):** per service (army, navy, air, space, internal security): personnel, personnel-weighted readiness, spend (§4.6.3), and the strategic share of defense spending (closes WS-04 OQ-G9, §4.11.4). Services are content (`services.ron`); every template names one.
- **Budget competition:** services compete through WS-04's service factions (WS-04 §4.2, line interest `lin_f`) over the per-service spend WS-11 publishes (P-04g), and inside WS-11 through `SetServicePriority` when a line is underfunded (§4.6.3).

### 3.8 WS-06 contract

- **From WS-06 (previous tick):** access matrix `a_ij`; treaty clauses `Basing { host, kinds, max_level }`, `Transit { host }` (land and air passage), `Access { host }` (allied supply and resupply, already used by WS-08b §4.9.6), all read through `dip::has_clause(world, host, guest, kind)` (P-11-D1); `absorbed` pairs written in R1 this tick (§4.8.4); hostility from `wars(world)` (WS-07 §3.2: two sides per war; stub `wars.ron` until WS-06 exists); runtime ownership `owner(region)`; posture orders for force-promoted macro polities (WS-07 §4.10.1, P-06-C1). **Occupation is not WS-06's:** `controller(world, r)` comes from WS-07's `control` block (WS-07 §3.5, P-11-C3), read at stage start.
- **To WS-06:** `force_intel_truth(world, j) -> [f64; 6]`, the truth of j's six `force.intel` subjects in §4.14.2 order (potential Land, Sea, Air, Space; warheads; second strike), for WS-06's public baseline and espionage in I1 only (P-11-D1); `potential(world, p, weights)` and the per-domain vector; `matchup_odds(I_A, I_B, domain pair)` (§4.13); `deterrence(world, i, j)` and `believed_deterrence(view_j, i)` (pure, with breakdowns, §4.11.4); public events `MobilizationDeclared`, `NuclearTest`, `NuclearUse`, `UnitDeployed { region, domain }` (visible deployments), `BaseOpened`; ISR `Observation`s (§4.14); `sighting_truth(world, j) -> Vec<(RegionId, Domain, Echelon)>` over j's alive tracked units sorted by `UnitId`, truth for WS-06's R6 sighting draw only, no IDs (P-11-D2, §4.14.3). **From WS-06 (this tick):** `dip.sightings`, read at R6b stage start into the observer's contact log (§4.14.3). WS-06 owns espionage and the public-noise baseline for force subjects (P-06b). WS-11 hosts `force::ai_orders`, WS-06's `"frc"` policy entry (§4.15). Tick-0 overseas bases from `forces_start.ron` imply a `Basing` clause, which WS-06 generates at worldgen (P-11-D1).

**Passable, friendly and hostile regions** (used throughout §4): a land region is *friendly* to polity p if `controller(r)` is p or a polity on p's side of every war p is in, or an ally with an `Access` clause; *hostile* if `controller(r)` is on the opposite side of an active war; otherwise *neutral* (passable only with a `Transit` clause).

### 3.9 WS-08 contract

- **WS-08a (accepted field ownership, WLD-022):** `forces.size`, `navy`, `air` → preset counts (§6.3); `forces.posture` → default postures; `tech.nuclear` → warheads and test flag (§6.3); region `terrain`, `port_class`, `airfield_class` and edge kinds feed base caps (§4.10.2) and supply (§4.9); region `frontage` (WLD-047: optional, km, > 0, land regions only, unset in the MVP, so WS-07's `frontage_km[terrain]` default applies; P-08e accepted, P-11-W1). WS-11's optional `settings/<s>/forces_start.ron` follows WLD-035's header rule.
- **WS-08b (accepts P-11a–d with these forms):** launch sites are `Base` kind `LaunchSite` with `pads = level`, `cadence` and `max_class` from content, latitude = region centroid (P-11a); `GroundStation` bases support spacecraft (§4.10.1) (P-11a); a spacecraft's position and Δv stock are WS-08b state, everything else is WS-11's, and a delivered spacecraft sits at its launch site (P-11b); spacecraft `reload: at_depot` refills through `resupply_flows`, applied by WS-11 in R5b (P-11c); macro promotion creates stub constellations conserving `MacroSpace.assets`, and R6b applies `space.hazards` like engagement Δs (P-11d; hazards are Full on WS-08b's side, so Core receives none).
- **WS-08c:** the fissile self-sufficiency index (WS-08c §4.6) prices warheads (§4.11.1, P-05b, P-11-S1).

### 3.10 Notifications (P-02-R4, SYS-012; interrupts P-02-R3, D-2)

WS-11 raises notifications only through the WS-02 contract (kind, severity, subject, audience, tick, source `"frc"`, breakdown link or same-tick event); display text is WS-09 content. This table is the registration request to WS-02 (P-02-F1). Bands are **edge-triggered** on entering a band and re-arm after the value leaves it by the hysteresis shown [D]. Kinds that concern units are batched: one notification per kind, polity and tick, whose payload lists the units. "Own" = audience is the subject polity. Macro polities raise only the two public kinds.

| Kind | Raised when (for polity x) | Severity | Audience | Breakdown link or event | Interrupt default | Tier |
|---|---|---|---|---|---|---|
| `frc.unit_commissioned` | a delivered ship hull or spacecraft becomes a unit (§4.4.1) | Info | Own | the unit's s (crew still empty) | ● selectable (D-2 "deliveries") | Core |
| `frc.unit_formed` | a raised, mobilized or reactivated unit first reaches s ≥ 0.7 (`UnitFormed`) | Info | Own | s | ● selectable (D-2 "deliveries") | Core |
| `frc.refit_complete` | a refit ends (§4.4.2) | Info | Own | x and its refit term | selectable | Core |
| `frc.readiness` | a service's personnel-weighted readiness falls below 0.6 or 0.4 (re-arm 0.05 above) | Warning | Own | readiness terms (funding, crowding, supply, status cap) | ● selectable (D-2 "warning bands") | Core |
| `frc.manning` | a critical class's stock S_c / demand D_c falls below 0.9 or 0.7 (re-arm 0.05 above) | Warning | Own | the class stock's flows (intake, pipeline, separation, losses) | ● selectable | Core |
| `frc.supply` | a unit outside Garrison enters y < 0.5 (re-arm at 0.6) | Warning | Own | y and its source and edge terms | selectable | Core |
| `frc.munitions_low` | a holder's stock of a munition class falls below 25% of its cap (re-arm at 35%) | Warning | Own | the holder's lot ledger | selectable | Core |
| `frc.base_inactive` | a base turns inactive (access clause lapsed, or the region is hostile-controlled); the rehoming deadline is in the payload | Warning | Own | `BaseInactive` event | ● selectable | Core |
| `frc.unit_lost` | a unit of x is destroyed or captured, or a base of x is captured | Warning | Own | `UnitRemoved`, `UnitCaptured` or `RegionControlChanged` event | ● selectable | Core |
| `frc.mobilization` | any `MobilizationDeclared` | Warning if the declarer is hostile to x or controls a region adjacent to one of x's, else Info | Public | `MobilizationDeclared` event | ● selectable (D-2 "war or crisis") | Core |
| `frc.nuclear_test` | any `NuclearTest` | Info | Public | `NuclearTest` event | selectable | Core |
| `frc.order_rejected` | a WS-11 order of x is rejected (ARC-022) | Warning | Own | the binding constraint | — | Core |
| `frc.intake_capped` | a class's intake is cut by school seats (annex §B) | Warning | Own | seats vs. need | selectable | Full |

WS-11 has no Critical kind: nuclear use is WS-06's `dip.nuclear_use` (always on), so WS-11 raises none for `NuclearUse`. ● = suggested on by default (WS-09 owns defaults). Every warning band in this spec maps to a kind above (FRC-143).

## 4. Model

### 4.1 Echelons (ConOps §6.1)

| Domain | Design blocks (content) | Tracked unit | Groupings | Size bounds [R/D] |
|---|---|---|---|---|
| Army | element (company, battery, troop) → battalion → regiment (optional) → brigade/BCT | brigade | JTF | brigade 2,000–8,000 personnel, 2–8 maneuver battalions |
| Special operations | element | company | JTF | 60–250 |
| Navy | ship design (WS-05) + ship template (crew, crews per hull, embarked flight) | ship | squadron → fleet | 1 hull |
| Air (incl. army and naval aviation) | aircraft or rotary design → squadron template | squadron | wing → air force | 6–36 aircraft |
| Space | spacecraft design → constellation template | spacecraft or constellation | orbital group | 1–64 spacecraft |
| Internal security | element → battalion → brigade | brigade | JTF | as army |

Missile and air-defense units are brigade templates with `mounts`/`layers` (salvo T-4). Marines, airborne, carrier air wings and gendarmerie are templates (ConOps §6.1). Each template's `echelon` decides whether it can be a root (tracked) or only a child.

### 4.2 Templates

**4.2.1 Schema (content; Rust types are the schema).**

```ron
// content/core/force/elements.ron
Element(id: "elem.tank_company", service_tags: ["army", "security"],
  slots: [ Slot(role: "hull.ground.mbt", count: 14, target: "hard") ],
  personnel: [ ("cls.technical", 56), ("cls.general", 10), ("cls.officer_junior", 4) ],
  kit: Some("kit.crew"), supply_need: 0.12, frontage_km: 1.5, moves: true, requires: [])

// content/core/force/templates/army.ron
Template(id: "tmpl.army.armored_bct", service: "army", echelon: Brigade, root: true, domain: Land,
  versions: [
    Version(v: 1, from_year: 1955, requires: [],
      children: [ Child(t: "tmpl.army.tank_bn", n: 2), Child(t: "tmpl.army.mech_bn", n: 1),
                  Child(e: "elem.sp_artillery_battery", n: 3), Child(e: "elem.bde_hq", n: 1),
                  Child(e: "elem.support_company", n: 2) ],
      rules: []),
    Version(v: 2, from_year: 1965, requires: ["tech.aero.rotorcraft.g2"],
      children: [ /* v1 + */ Child(t: "tmpl.army.aviation_flight", n: 1) ],
      rules: [ Rule(id: "rule.combined_arms", requires: ["doctrine.army.combined_arms"],
                    field: "o.direct_at", op: Mul, value: 1.10) ]),
  ])

// content/core/force/ship_templates.ron (excerpt)
ShipTemplate(id: "tmpl.navy.ssbn", hull_classes: ["hull.sub.ssbn"], crews: 2, flight: None, critical_extra: [])
```

- A `Child` names an element (`e`) or a non-root template (`t`) with a count. Depth ≤ 4, acyclic (FRC-002).
- `requires` lists tech IDs (`Proven` for the polity), capability flags (WS-05 §3.7) or doctrine IDs. A version is unlocked when all its requires hold. `from_year` only steers the **AI's default choice**; the year never locks anything for the player [D].
- A version may set `readiness_cap` (default 1.0) for deliberately cheap formations, such as garrison brigades (0.6) [D].
- `rules` are template-level multipliers on one aggregate field (`Mul` > 0) or additions (`Add`), each a breakdown term with its rule ID as label. At most 4 per version [D].
- Roles are WS-05 hull-class IDs or kit classes (`kit.infantry`, `kit.crew`, `kit.sof`; §4.3.4). Ground roles carry the Lanchester `target` tag (target class); the weapon-class split comes from the design's per-class `firepower` (WS-05 v0.5, P-11-T1(a)). Ship and spacecraft templates have one hull role whose `count` is 1 (ship) or `n` (constellation, chosen at raise within bounds).
- `personnel` entries name content classes (§4.5.1) and may set `critical: true|false` to override the class default.
- Ship crews come from WS-05 `crew_by_class` (by `ClassIdx`, e.g. an SSN's reactor department is `cls.nuclear`; P-11-T1(d)), times `crews` (2 for SSBNs: each has Blue and Gold crews that alternate on patrol [V: [U.S. Navy SSBN fact file](https://www.navy.mil/Resources/Fact-Files/Display-FactFiles/Article/2169580/ballistic-missile-submarines-ssbn/)]).

**4.2.2 Flattening.** `flatten(template, version) -> Vec<(RoleIdx, auth)> + Vec<(ClassIdx, auth, critical)> + supply_need + frontage + moves_roles` multiplies counts down the tree and sums by role and by class. Squadrons take aircrew `crew × aircraft`, plus 12 technical per aircraft [R: maintainer ratios of roughly 10–20 per combat aircraft], plus officers per content.

**4.2.3 Custom templates (player and AI; OQ-F3 accepted).** A custom template is a `TemplateDef` with the same schema, built only from unlocked elements and unlocked sub-templates, within the §4.1 size bounds. Elements themselves are content and not player-editable. `validate_template` returns every error (locked child, bound, cycle, depth, unknown role or class). Custom templates live in `ForceBlock.templates` (state), presets in content. Up to 32 custom templates per polity [D].

**4.2.4 Doctrines (content options, not authored).** Each service has 2–4 doctrines (§6.4) with `requires`, a salvo doctrine preset (Saturation / Measured / Conserve, salvo §7.3, including `break_loss`, which the Lanchester step also uses, §4.5 there), ≤ 4 field multipliers (e.g., maneuver: mobility ×1.1, supply need ×1.1), and an **ROE default per posture** (§4.7.4; a posture it omits defaults to `Engage`). `SetDoctrine` applies from the next tick; every unit of that service takes x × 0.9 [D], which recovers through the normal experience rule (§4.5.9). One doctrine per service at a time. Personnel modifiers (lag multipliers, training ceiling, default program) are Full (annex §D); Core doctrines carry none.

### 4.3 Rollup (P-10, SYS-009)

**4.3.1 Inputs.** For unit u: its flattened template version, its `fills` (design per role), the polity's doctrine for its service, the template rules, `DesignStats.achieved` per design, and kit stats (§4.3.4). The rollup is evaluated at **authorized counts and full condition** (s = 1). Strength, readiness, supply and experience are separate (§3.5) and never enter the aggregates.

**4.3.2 Operators.**

| Field (salvo §8.1, Lanchester §7) | Operator | Per-role term |
|---|---|---|
| `staying_power`, `signature`, `cm_cap`, `upkeep`, `frontage` | `sum` | auth × per-item value |
| `o[w]` (ground offense per weapon class) | `sum` by weapon class | auth × firepower[w] (P-11-T1(a)) |
| `c[t]` (ground composition) | staying-power share by target class: c[t] = Σ_{roles with target t} staying / Σ staying | one term per role |
| `sensor`, `ew` | `max` over roles with auth > 0 | the max role's value (single term, labeled with that role) |
| `speed`, `range`, ground `mobility` | `min` over roles flagged `moves` | the min role's value |
| `cm_per_threat`, `signature_fired` (as multiplier), `reliability` | `mean` weighted by auth × unit_cost_ref | weight share × value |
| `mounts` (by munition class), `layers` (by kind, class, range band) | `merge`: sum `rate`, `cap`, `channels`; keep content order | one term per contributing role |

Doctrine and template rule multipliers then apply to the listed fields, each as one term (`Breakdown::product` form, WS-02 §3.5). `target_class` is a WS-05 v0.4.2 `TargetClassIdx` (WS-07 `target_classes.ron`). Ships, aircraft and spacecraft take their root hull's `DesignStats.target_class`. Land units take the template's domain default (`ground_mobile`, or `ground_fixed` for a brigade whose roles are all `TEL` or `air_defense` with a `static` doctrine) [D]. Munition designs have none (WS-05 P-05-C2) and never fill a role.

**Ground units (P-11-L1 accepted).** Ground staying power = Σ vehicles × `staying_power` + general-class personnel × w_inf, w_inf = 0.002 standard hits per soldier [D]. That personnel term counts toward `c[soft]`. Infantry offense = general personnel × kit firepower, in `o[direct_ap]` (§4.3.4). `protection` is gone: vehicle armor is already in vehicle staying power, and posture, terrain and fortification are WS-07's π multiplier (Lanchester §4.1). Weapon and target classes are WS-07 content (Lanchester §5: MVP W = 3 `direct_at`, `direct_ap`, `indirect`; T = 2 `soft`, `hard`); WS-11 reads their IDs. Unguided artillery contributes to `o[indirect]`. Guided fires and CAS are salvo mounts (Lanchester §6).

**Ship staying power.** Hughes's cube-root rule: about two thousand-pound-bomb equivalents to put an 8,000-ton ship out of action [V: [CIMSEC, citing Hughes's salvo equations](https://cimsec.org/distributed-maritime-operations-a-salvo-equation-analysis/)], i.e. w = 0.1 · Δ^(1/3) standard hits with Δ in tonnes (k = 0.100 [V: computed]; 1,500 t → 1.15, 9,000 t → 2.08, 100,000 t → 4.64). WS-05 §4.6.3 item 6 already uses hull base × (mass/mass_ref)^(1/3), so WS-05 sets the surface and subsurface hull bases to match k = 0.1 before armor and compartment add-ons (P-05e, applied in WS-05 v0.5). Caveat: an analysis fitting historical damage data finds a single cube-root coefficient for every warship type implausible, and expects closer to linear scaling for some damage mechanisms [V: [IMA, historical data in modelling warship battle damage](https://cdn.ima.org.uk/wp/wp-content/uploads/2011/10/Historical-Data-in-Modelling-Warships-Battle-Damage-Survival-Probability.pdf)]. The MVP keeps the cube root; M2(e) checks Falklands-scale outcomes (salvo G-11).

**4.3.3 Headline scalars (UI and AI summaries; P-10's six).** Fixed formulas over the structured view, at s = 1:

```
offense   = Σ_mounts rate × p_rel × lethality_ref(class) + Σ_w o[w] × K[w, ref]     (K: shared lethality matrix, WS-07 content; ref: content reference mix)
defense   = Σ_layers channels × pk_ref(kind)
staying   = staying_power
detection = sensor
mobility  = speed (Sea, Air, Space) | mobility (Land)
upkeep    = personnel pay + O&S per year (real, §4.5–4.6)
```

Each is a `Breakdown` whose terms link to the structured fields. WS-07 never reads them.

**4.3.4 Kit.** Infantry and crew equipment isn't a WS-05 design. A kit class has a quality index = the polity's best `Proven` component of the classes it lists (WS-05 components in a `kit` slot kind: small arms, man-portable ATGM, MANPADS, night vision, radios) [D], firepower and cost per person from content × quality. Kit is bought automatically for new personnel and when quality rises (one refresh per person per 15 years [D]) and billed to WS-11 procurement demand (P-03l).

**4.3.5 Strength fraction s.** Equipment fill and manning, combined as a limiting factor:

```
e   = Σ_j v_j · min(1, on_hand_j / auth_j) / Σ_j v_j          (equipment fills; v_j = auth_j × unit_cost_ref at reference prices)
f_c = min(1, on_hand_c / auth_c)                               (per crew class in the unit)
m   = M_p( {f_c : c critical} ∪ {f̄_nc} ),  M_p(x) = (Σ_i x_i^p / n)^(1/p),  p = −20 [D];  m = 0 if any critical f_c = 0
      f̄_nc = auth-weighted mean of the non-critical classes' f_c (omitted when there are none)
s   = min(e, m)
```

Class defaults: `general` is non-critical; every other MVP class is critical (§4.5.1); elements may override. `s` is `Lazy` and its breakdown is s = e − max(0, e − m): one term per equipment fill and one "manning shortfall" term. The shortfall term links to m's breakdown, which attributes 1 − m to classes in proportion to (f_c^p − 1). Fixture [V: computed]: general 1.0 and nuclear 0.4 → m = 0.41411; with e = 0.75 → s = 0.41411. A new unit, refit, loss, replacement, transfer or separation changes `on_hand` and so s; nothing else does. M_p and the weighted mean are homogeneous of degree 1, so scaling every on_hand by a factor scales s by the same factor (FRC-060).

### 4.4 Unit lifecycle

**4.4.1 Raise and commission.**
- *Army, SOF, air, internal security:* `RaiseUnit` creates the unit at its home base with on_hand = 0 everywhere, readiness 0.2, x = 0.3, status as ordered. Replacement (§4.5.3) then fills it from the depot and the class stocks. A unit is reported `Formed` when s ≥ 0.7 [D].
- *Ships:* each delivered hull creates a ship unit at the site base with the service's default template for that hull class (`ship_templates.ron`), condition 1, crew on_hand 0. The player may re-template it later with a refit.
- *Spacecraft:* delivered as a unit at the launch site (WS-08b P-11b); a delivery with `destination: Unit(c)` adds `count` spacecraft to constellation c (auth += count up to the template bound).

**4.4.2 Refit and modernization.** `RefitUnit` sets `status = Refit { until, to }`. Changed roles return their old equipment to the depot (ships: the old design is consumed) and draw the new designs from the depot. Duration [D]: ground and air 2 months; ships `0.25 × WS-05 lead time` at a base with `yard`; spacecraft only if co-located with a `Resupply` facility (WS-08b §4.9.6), 1 month. During refit, readiness cap 0.3. On completion, experience partially resets:

```
χ  = Σ_changed v_j / Σ_j v_j              (changed value share)
x' = x · (1 − 0.5 · χ)
```

A version bump that adds roles or classes raises `auth`; replacement fills it.

**4.4.3 Mothball, decommission, sell.** Mothballing is a status (§4.5.5). `Decommission` returns volunteers to their class's `reserve_pool`, releases conscripts, sends equipment to the depot, and scraps ships and spacecraft. `SellUnit` and `SellEquipment` are Full (annex §E, FRC-029); Core rejects them as locked.

### 4.5 Manpower

**4.5.1 Personnel classes (content rows).** `content/core/force/classes.ron`:

| Field | Meaning |
|---|---|
| `id`, `service_tags` | class name; services that use it |
| `channels` | list of (lag months, share) intake channels; most classes have one |
| `yield` | share of intake that qualifies, in (0, 1]; dropouts leave (civilian source) or return to the donor class (transfer source) |
| `cost_trainee` | training cost per intake (real, personnel line) |
| `pay` | annual pay per person as a multiple of the WS-03 average wage, Active (Reserve = 0.1 of it) |
| `separation` | annual attrition of the qualified stock; separated volunteers join `reserve_pool` |
| `source` | `Civilian` (the WS-03 pool) or `Transfer { from: [(class, share)], min_tenure_months }` |
| `conscript_ok` | whether conscripts may enter this class |
| `female_min_status` | lowest WS-04 women's-status option at which women are eligible |
| `profile` | sex/age-band weights for intake, stock and casualties (§6.2) |
| `critical` | default criticality in units (§4.3.5) |
| `reversible_idle` | false → a unit for which this class is critical can't return from Mothballed to Active (e.g., defueled nuclear hulls) |

MVP rows (7; presets keep the count ≤ 10, R-6):

| Class | Lag (months) | Yield | Separation /yr | Source | Conscripts | Critical | Reversible idle | Notes |
|---|---|---|---|---|---|---|---|---|
| `general` (infantry, deck, support) | 4 [R] | 0.9 [R] | 0.12 [R] | civilian | yes | no | yes | |
| `technical` (maintainers, operators, submariners outside the reactor) | 9 [R] | 0.8 [R] | 0.10 [R] | civilian | yes | yes | yes | |
| `aircrew` | 24 [R] | 0.5 [R] | 0.08 [R] | civilian | no | yes | yes | 24 months means "qualified", not "flight lead"; a combat-ready pilot takes about five years [V: Air & Space Forces Magazine, §10]; seasoning continues in units through x |
| `nuclear` (reactor operators; SSBN and strategic-missile crews) | 24 [V] | 0.65 [R] | 0.10 [R] | civilian | no | yes | **no** | U.S. Navy nominal 24-month pipeline: "A" School, Nuclear Power School, prototype [V: navy.mil, MyNavyHR, MILPERSMAN 1306-500, §10] |
| `sof` | 24 [R] | 0.25 [V] | 0.10 [R] | transfer from general 0.7 / technical 0.3, tenure ≥ 24 | no | yes | yes | BUD/S graduation 19.7% (FY10); SEAL pipeline attrition ≈ 73% [V: Defense Media Network, SOFREP, §10] |
| `officer_junior` | channels: academy 48 [R] (share 0.3), OCS 3 [V] (0.7) [D]; field commission is Full (annex §C) | 0.9 [R] | 0.10 [R] | civilian | no | yes | yes | Navy OCS is 12 weeks [V: recruiting brochure, §10] |
| `officer_senior` (field grade and up) | 12 [R] | 0.8 [R] | 0.06 [R] | transfer from officer_junior, tenure ≥ 96 | no | yes | yes | Seasoning |

**Deviation from the Project proposal.** The proposal gives officer_senior a lag of about 120 months. A 120-month pipeline would take juniors out of their units for a decade. Here the decade is the donor tenure requirement (8 years in the junior stock, in units), followed by a 12-month staff-course pipeline [D]. Officer share as a check: a Columbia-class SSBN crew is 15 officers and 144 enlisted (9.4%) [V: navy.mil Columbia fact file, §10].

**4.5.2 Pool and eligibility.**

```
pool        = Σ_bands(18–49) pop(sex, band) × elig(sex) × fit,    fit = 0.7 [R: roughly a third of young men fail entry standards]
elig_c(F)   = 1 if WS-04 WomensStatus ≥ class.female_min_status, else 0  (per class; MVP: general/technical/officer Partial, aircrew/nuclear/sof Equal)
```

Total military personnel never exceeds the pool (FRC-030). Every stock and flow maps to sex × band through its class's profile, so WS-03 receives exact counts (ECO-084).

**Core intake bands.** Volunteers come from the 18–24 band (§4.5.4) and conscripts from WS-04's draft band; each class's intake splits across its channels by the content shares. The national accession levers (enlistment age band, education minimum per channel, aptitude shares, officer channel mix, field commission) are Full (annex §C, FRC-027).

**4.5.3 Demand, allocation and replacement.** Demand D_c = Σ_units auth_c. Each tick, `unassigned` stock of class c goes to unit shortfalls by `SetClassPriority` order (default: posture priority Attack/Defend first, then by UnitId), capped by the absorption rate of 25% of auth per tick [D]. When stock is short overall, units get f_c = min(1, S_c / D_c) pro rata within a priority level. Equipment replacement from the depot follows the same rule per role.

**4.5.4 Intake.**
- **Needed intake** per civilian class: need_c = max(0, D_c − S_c − Σ pipeline_c·yield_c) / yield_c, where S_c is the qualified stock (in units plus unassigned).
- **Volunteers.** Total supply:
  `V = Σ_{18–24} pop × elig × fit × b_vol × (pay/wage)^η_p × (u/u_ref)^η_u × war × e^z`,
  with b_vol = 0.0008 per month [R: an all-volunteer force of ≈ 180k recruits a year from ≈ 20M aged 18–24 is ≈ 0.9%/yr], η_p = 1.0, η_u = 0.3 [R: enlistment elasticities recalled as ≈ 0.5–1.0 for pay and ≈ 0.2–0.4 for unemployment], u_ref = 0.05, war = 1.5 in a defensive war and 0.8 in an expeditionary one [D], and z ~ N(0, 0.1²) (stream `"frc"`, entity polity, purpose RECRUIT). Volunteers are allocated to civilian classes pro rata to need_c among those whose eligibility admits them; V never exceeds Σ need_c × 1.05 [D]. Fixture: 10M eligible, pay ratio 1.2, u = 0.06, war = 1, z = 0 → 10,139.71 recruits/month [V: computed].
- **Conscripts** enter only `conscript_ok` classes, pro rata to need. Under `selective`, intake = min(need, 0.25 × men turning 18 × fit) per year; under `universal`, 0.9 × fit of the eligible turning-18 cohort per year [D]. They serve WS-04's term (`SetConscriptionTerms`, default 24 months [R: terms of 12–36 months are typical]) and then join their class's `reserve_pool`; the turning-18 cohort is the draft band's cohort. A class whose lag is at least the term is excluded by its flag, not by a special case.
- **Transfer classes** draw from the donor's qualified Active stock, unassigned first, then units pro rata (which opens shortfalls there). The eligible donor stock is S_from × exp(−separation_from × min_tenure_years) [D]: with a constant separation hazard, that is the share of a steady-state stock whose tenure is at least min_tenure. Eligible shares: SOF from general ≈ 0.787; senior officers from junior ≈ 0.449 [V: computed]. The monthly draw is capped at 2% of the eligible stock [D]. Dropouts return to the donor's `unassigned`. A donor shortfall therefore cuts transfer intake, and no stock goes negative (FRC-038).
- **Pipelines.** Intake I_c(t) enters the delay buffer of each channel in proportion to the channel share; yield_c × I_c(t − lag) qualifies into `unassigned` lag months later. Personnel in pipelines are counted as withdrawn labor and are paid (trainee pay = 0.5 × class pay [D]); `cost_trainee` is billed at intake.

**4.5.5 Status transitions.**

| From → To | Lag [D] | Readiness cap | Personnel kept | Notes |
|---|---|---|---|---|
| Active → Reserve | immediate | 0.5 | 30% full-time; the rest to `reserve_pool` with a unit tag | reservists stay civilian (withdrawn 0.1) |
| Active/Reserve → Cadre | immediate | 0.15 | 15% | equipment stays with the unit |
| any → Mothballed | 1 month | 0 | 0 | equipment preserved; O&S 0.03 |
| Reserve → Active (mobilize) | 1 month [R: reserve call-ups take days to weeks] | 1.0 | refill from tagged reservists, then `reserve_pool`, then `unassigned`, per class | readiness starts at the reserve value |
| Cadre → Active | 3 months fill | 1.0 | as above | readiness rises from 0.15 at the §4.5.9 rate |
| Mothballed → Active | 3 months (ships 6) | 1.0 | as above | **rejected** if any critical class of the unit has `reversible_idle = false` |

**4.5.6 Mobilization.** `Mobilize { General }` moves every Reserve and Cadre unit to Active, allows drafting the `reserve_pool` regardless of the conscription law, raises volunteer `war` to its war value, and emits `MobilizationDeclared` (public, WS-06). It is not industrial conversion (WS-03 ECO-016), which the player orders separately. Reserve pools exist per class, so a mobilization can't conjure nuclear operators or senior officers it never trained. `Demobilize` reverses status changes over 3 months.

**4.5.7 Pay.** Personnel demand = Σ_c (Active and mobilized stock × pay_c + reservists × 0.1·pay_c + pipeline × 0.5·pay_c) × wage + intake × cost_trainee_c. Conscripts are paid 0.25 × the class pay [D]. With φ_pers < 1, volunteer intake scales by φ_pers^η_p and separation by 1/φ_pers (capped at 3×) [D].

**4.5.8 Separation and the reserve.** Each month, qualified volunteer stock leaves at separation_c/12: unassigned first, then units pro rata. It joins `reserve_pool_c`, which decays by 1/120 per month (ageing out) [D].

**4.5.9 Readiness and experience.**

```
target_u = cap(status) × cap_template × min(φ_os,u, φ_pers) × crowd_u × min(1, y_u / 0.5),     crowd_u = min(1, capacity(home) / use(home))
r'       = r + (target − r)/τ,   τ = 6 months if target > r, 4 months if target < r     [D: readiness is slow to build, quick to lose]
x'       = x + (x_train − x)/24 + 0.05·(1 − x)·1[engaged this tick],    x ∈ [0, 1]
x_train  = x_max · r · (1 − 0.25·conscript_share),  x_max = 0.4 (doctrine adjustment Full, annex §D)   [D: training alone reaches x_max; combat pushes toward 1]
deployed = posture ∈ {Attack, Patrol, Blockade, Strike, Recon, Transit} or location ≠ home base region
if deployed:  target_u ← min(target_u, r)  (no recovery)  and  the (x_train − x)/24 term is dropped when x_train > x  (no training gain; decay still applies)
q(x)     = 0.8 + 0.7·x ∈ [0.8, 1.5]                                       [D]
```

New personnel joining a unit (graduates at their program's x₀, recalled reservists at 0.1 [D]) dilute x by count-weighted average, so high turnover lowers experience. Fixtures [V: computed]: r = 0.8, target 0.4 → 0.7 after one month; r = 0.2, target 1.0 → 0.33333; x = 0, r = 1, conscript share 0 → x = 0.016667 after one month; adding 50% new personnel to x = 0.6 → 0.4. Each update is a `Lazy` set with terms (previous, funding, crowding, supply, status cap, combat, turnover).

**4.5.10 Training programs.** Core: every class runs one program, `standard` (lag, yield and cost × 1; graduate x₀ = 0.15 [D]). Graduates enter `unassigned` at x₀ and join units by count-weighted dilution (§4.5.9). `accelerated` and `rigorous` programs and their surge trade-offs are Full (annex §A, FRC-024).

### 4.6 Upkeep

**4.6.1 O&S demand and funded fraction.**

```
os_u     = Σ_fills on_hand_j × os_per_year(design_j, age_j) / 12 × k_status × tempo(posture)       (real)
k_status = 1.0 Active, 0.4 Reserve, 0.15 Cadre, 0.03 Mothballed, 1.2 Refit (yard work) [D]
tempo    = 1.0 Garrison/Defend/Deter; 1.3 Patrol/Recon; 1.6 Attack/Blockade/Strike; 1.1 Transit [D]
φ_os,u   = φ_os × (1 − foreign_share_u × embargoed_u)      (WS-05 §3.6)
```

Gendarmerie and border-guard units (service `internal_security`) bill the `internal_security` line instead of defense lines (P-03m).

**4.6.2 Personnel.** §4.5.7.

**4.6.3 Rationing and service priority.** When φ < 1 on a line, WS-11 allocates the paid amount across services ∝ demand × weight (default weights 1) [D], then pro rata within a service. The effective φ per unit is what readiness uses. Per-service spend (personnel + O&S + procurement attributed by hull class → service, content map) is published to WS-04.

### 4.7 Groupings and deployment

**4.7.1 Groups.** A group has a kind (§3.2), members of one owner and, for a JTF, an area (its theater: a set of regions). Orders to a group apply to all members; members may still take unit orders. Groups have no stats of their own: a group's display aggregates are sums of member aggregates. Squadron/fleet, wing/air force and orbital groups organize a service; a JTF mixes services. Default groups at start come from `forces_start.ron` or the §6.3 generator.

**4.7.2 Movement (R5b).** Paths come from WS-02's graph search over passable regions (§3.8: friendly, neutral with a `Transit` clause, or hostile only as the final region with posture `Attack`, which WS-07 resolves). Friendliness is by `controller(r)`, not ownership, so an occupied home region is hostile to its owner until retaken (P-11-C3). At the start of R5b movement, `entered_from` is cleared; each unit that crosses an edge this tick sets it to (previous region, edge kind) of its last edge. Monthly reach [D]:

| Domain | Reach per tick |
|---|---|
| Land | 600 km in friendly regions (rail and road); stops on entering a hostile region |
| Sea | speed_kn × 1.852 × 24 × 30 × 0.6 (15 kn ≈ 12,000 km [V: computed]) along `SeaLane`/`Coast` edges |
| Air | rebase to any usable base within ferry range in one tick |
| Space | none (WS-08b missions move spacecraft) |

**4.7.3 Postures.** WS-11 owns posture legality, tempo and basing; WS-07 §4.2.3 owns what postures do in combat (summarized here).

| Posture | Legal domains | Meaning in WS-07 §4.2.3 |
|---|---|---|
| Garrison | all | at base; internal security; default |
| Defend | Land, Sea, Air, Space | reactive: engages units in Attack, Strike, Patrol or Blockade in its cell |
| Attack | Land, Sea, Air | seeks engagement in the target region |
| Patrol | Sea, Air, Space | initiates against surface, subsurface, air, rotary, ground-effect and space targets |
| Blockade | Sea, Air | interdicts `SeaLane` edges (§4.9); engages surface and ground-effect targets in its zone |
| Strike { target: Cell } | Air, Sea (LACM), Land (missile brigades), Space (ASAT) | fires into the target cell by doctrine priority; reach is checked by WS-07 at resolution |
| Deter | Strategic, any | counted for deterrence alert (§4.11) |
| Recon | SOF, Air, Space | never initiates; generates ISR coverage (§4.14) |
| Transit | all | moving; no engagement initiative |

Air units in Attack, Defend, Patrol, Blockade, Strike or Recon are present in their `op_cell` (WS-07 §4.2.2); `Deploy` sets `op_cell` and rejects one beyond range/2 of the home base. Without an `op_cell` an air unit in those postures operates over its home base's region [D].

**4.7.4 Rules of engagement (D-8, D-18(e); P-11-R1).** A standing ROE is the player's accept / evade / withdraw choice made in advance, so short wars resolve inside one tick without a pause. It is stored on groups and as per-service posture defaults, **never on a unit** (R-6, ConOps §6.1), and resolved on query by a pure function:

1. the unit's groups, lowest first: its lowest tactical group (`UnitCombatView.group`), then that group's parents up the subgroup tree, then any JTF that contains the unit or one of those groups (lowest `GroupId` first); the first `roe: Some` wins;
2. else the polity's `roe_defaults` entry for (service, posture kind);
3. else the service doctrine's default for that posture (§4.2.4);
4. else Engage (both thresholds `None`).

`SetRoe` changes a group or a polity default from the next R6. WS-07 owns the semantics (P-07-R1): `evade_below` (ConOps "EvadeIf") declines **before** an engagement when its `forecast` p_win is below the threshold (WS-07 §4.2.5); breaking off by re-forecast inside an engagement is Full (WS-07 CBT-066). `withdraw_below` ("WithdrawIf") takes a unit whose s falls below the threshold out of the engagement: only ground units are relocated, through the existing `withdraw_to` path (§4.8.1); ships, aircraft and spacecraft disengage in place. An ROE exit never causes capture (§4.8.1 item 4 applies only to broken units) (P-11-C7). One `Roe` may set both; Engage sets neither. A struct rather than an enum so that combining the two needs no interface change [D]. Core doctrine defaults [D]: Patrol, Recon and Transit → evade below 0.3; every other posture → Engage. AI polities and Auto delegation use the same fields; Core AI keeps the doctrine defaults and emits no `SetRoe` (§4.15) [D].

### 4.8 Losses, munitions and supply links (R6b)

**4.8.1 Applying engagements (P-11-C2, P-11-C3).** WS-11's R6b function runs before WS-07's `apply_control` and reads the WS-07 §3.4 records.

1. **Order.** Records are applied in resolution order. For each `UnitResult`, WS-11 checks that `s_before` equals the unit's current s within 1e-12. A mismatch is an invariant violation (debug assertion; an `InvariantViolated` event in release), not a game state. Then on_hand ← on_hand × (1 − ds/s) for every equipment and crew fill, so s ← s − ds exactly by degree-1 homogeneity (§4.3.5), and across records on_hand × Π(1 − ds_k/s_k) = on_hand × s_final/s_0 (WS-07 §3.4). Each record adds one term to the `Lazy` s breakdown, labeled with and linked to its engagement.
2. **Withdrawal.** `withdraw_to: Some(r)` sets `location = r` and clears `path`. The unit's posture becomes Defend [D], so it doesn't re-enter the region it broke from next tick unless re-ordered.
3. **Destruction.** `destroyed` → `alive = false`, `UnitRemoved { engagement }` (ARC-024); its magazines and CM are lost (§4.8.2).
4. **Unit capture** (a broken unit with no friendly region to withdraw to, or an immobile unit, WS-07 §4.7). The unit is removed with `UnitCaptured { engagement, captor }`. The captor's depot gets 1 of each design in the unit with on_hand ≥ 1 [D], which meets WS-05's `ReverseEngineer` precondition. Captured personnel leave the force and aren't deaths; they are exported to WS-03 as `captured` by class profile, and repatriation is a WS-06 settlement matter (deferred, §9) [D].
5. **Personnel losses** per class = on_hand_c × ds/s: 30% deaths (to WS-03 by class profile) and 70% wounded, of whom half return through `wounded` after 4 months [R: killed-to-wounded ratios of roughly 1:3].
6. **Bases.** `BaseResult.d_damage` adds to `damage` (capped at 1) and destroys the same share of every stored lot (§4.8.2). `captured_by: Some(c)` (WS-07 §4.7 item 3, on a control flip) transfers the base to c at level − 1 with its remaining munitions, and reports build cost × damage as a WS-03 capital-destruction event. Units homed at that base with status Mothballed or Refit are captured with it, as in item 4. Other units homed there are rehomed per §4.10.3.
7. **Macro losses.** `MacroLoss { polity, domain, dp }` sets P_d ← P_d·(1 − dp) for an unpromoted macro polity (§4.12; WS-07 §4.10.2). Committed high-fidelity units in a reduced-form war arrive as ordinary `UnitResult`s.
8. **Not WS-11's:** `FacilityResult`, `debris` and `dv_spent` (WS-08b), and `control` (WS-07). WS-08b debris hazards (`space.hazards`) apply to spacecraft as Δs after the engagement records.

**4.8.2 Munitions.** Classes come from WS-07 content (≈ 12, salvo F-5). Each holder (base, ship, battery, spacecraft) holds ≤ 2 lots per class (salvo §7.4, option C). Engagement `munitions spent by (class, lot)` decrements the holder's lot; aircraft rounds come from the home base's stock and unexpended rounds return there (salvo §7.2). Stock never goes below 0 (FRC-061). Unguided artillery ammunition isn't a lot: it's tonnage inside supply y (Lanchester §6). **Stored munitions have no target class** (WS-07 v1.0.1): they are lost only through base damage (each lot at the base × (1 − d_damage), counts rounded down) and through the destruction or capture of the holding unit. A unit's partial Δs doesn't destroy magazine stock [D].

**4.8.3 Refill (R5b).** WS-05 munition deliveries join the destination base's matching lot by count-weighted average or open the second lot; a third merges into its nearest match by categorical fields (salvo §7.4). Units reload min(`reload_per_tick`, base stock) when at a base of their home kind in the same region and in Garrison or Defend posture; ships with `unrep` reload from a replenishment ship in their group; spacecraft through `resupply_flows` (WS-08b). `TransferMunitions` moves lots along the supply graph, arriving after ceil(path km / 600) months and consuming supply capacity [D]. Lots never upgrade: a delivery of a new design never changes an existing lot's categorical fields (FRC-063, RND-058).

**4.8.4 Absorption (R5b, first step; P-11-D1, WS-06 §4.7.9).** For each (y, x) in this tick's `dip.absorbed`, before deliveries: every alive unit of y is removed; x's depot gains 1 of each distinct design held by y's units or depot with on_hand ≥ 1, and the rest of y's equipment, magazines, CM and warheads are destroyed [D]. All of y's personnel (in units, pipelines, unassigned, reserve pools, wounded, conscripts) leave the force with no deaths, so y's withdrawn export is 0 and they rejoin the population WS-03 merges into x (P-03-D4). y's bases in regions now owned by x transfer to x at their level with their munition lots; y's bases hosted elsewhere close. A macro y's `MacroForce` is dropped. One `ForcesAbsorbed { from: y, to: x, units, designs }` event records it; R7 then drops y's detail (WS-02 ARC-084).

### 4.9 Supply (abstract capacity along region edges)

Supply points (SP): 1 SP = one month of a 5,000-person brigade at tempo 1 [D]; a unit's need n_u = supply_need (template) × tempo.

```
cap_e  = c_kind × terrain_factor × (1 − interdiction_e)          c: Land 100, Strait 40, Coast 60 (+20 per naval-base level at either end), SeaLane 200 [D]
interdiction_e = min(0.9, Σ hostile blockade strength on e / 10)   (SeaLane only; strength = Σ s × r of Blockade units in an adjacent sea zone)
sources = friendly Army, Naval and Air bases of level ≥ 2 (capacity 50 × level SP), plus every region the polity controls (`controller(r)` = p, 0.5 SP) [D]
```

Each tick, one multi-source Dijkstra per polity over friendly and passable regions (§3.8; hostile-controlled regions carry no supply) (by km) gives each unit's path to its nearest source. With load = Σ n_u routed through an edge or drawing on a source, ratio = cap / load (uncapped). The supply target is y* = min(2, min(ratio_src, min over path edges of ratio_e) × exp(−km / 1,500)), and `supply` y moves to y* with τ = 2 months (`Lazy`). Fixture: an ample source and one edge with cap 100 and load 150 over a 600 km path → y* = 0.44688; one tick from y = 1.0 gives 0.72344 [V: computed]. Above 1, y adds nothing to readiness or to the index (σ(y) = min(1, y)). In combat, WS-07 may grant at most 5% more fire (§3.5).

### 4.10 Basing

**4.10.1 Kinds (content `base_kinds.ron`).**

| Kind | Capacity measure per level 1–5 [D] | Used by |
|---|---|---|
| `Naval` | home-ported hull tonnes: 20k, 60k, 150k, 400k, 1M | ships; munitions reload; `yard` at level ≥ 3 |
| `Shipyard` | concurrent hull tonnes building: 10k, 40k, 120k, 300k, 600k | WS-05 ship line sites (P-05d) |
| `Air` | aircraft: 24, 72, 144, 288, 500 | squadrons (runway designs) |
| `Army` | personnel: 5k, 15k, 40k, 100k, 250k | brigades, SOF, internal security; `no_runway` aviation |
| `LaunchSite` | pads = level; cadence and max vehicle class from content | WS-08b launches |
| `GroundStation` | spacecraft supported: 4, 12, 30, 80, 200 | spacecraft readiness (crowding) and ISR downlink |
| `MissileField` | silos: 10, 50, 150, 400, 1,000 | silo ICBM brigades (σ_silo, §4.11.2) |
| `NuclearComplex` | warheads per month: 1, 5, 20, 60, 150 | warhead production |
| `Plant` | none (location and target only) | WS-05 non-ship line sites; WS-07 strikes |
| `School` (Full, annex §B) | trainee seats per class | intake cap per class; Core loads no schools, so no cap binds |

Mobile bases: a ship with `air_capacity` > 0 is a base for its embarked squadrons; one with `troop_capacity` carries marine units; a replenishment ship carries munitions as cargo and reloads ships of its group at sea (salvo `unrep`).

**4.10.2 Caps from the map.** Naval and Shipyard bases need a land region with a `Coast` edge; level ≤ `port_class` when set, else ≤ 3 [D]. Air level ≤ `airfield_class` when set, else ≤ 4 (≤ 2 on Mountain, Ice or Jungle terrain) [D]. No base in sea zones (WS-08a §3.2).

**4.10.3 Construction and access.** `BuildBase` adds one level after content months (6–36 by kind and level) at a content cost billed to WS-11 procurement demand. Overseas bases need a WS-06 `Basing` clause with the host listing the kind and a max level. If the clause lapses, the base turns inactive (`BaseInactive` event, also on a hostile control flip); its units must `Rebase` within 3 months, after which they are moved home automatically (event) [D]. A base in a region whose controller is hostile to its owner is inactive (no capacity, reload or supply) until the region is retaken. It changes hands only through `BaseResult.captured_by` on a control flip (§4.8.1). Units that must rehome go to the nearest active friendly base of their kind with capacity, by path km, ties by `BaseId`. With none, they stay put without a home base: y target 0.5, no reload [D]. `BuildBase { subcell }` and `forces_start.ron` may set `subcell` (WS-07 §4.2.9); otherwise WS-07's default placement applies (P-11-C6).

**4.10.4 Capacity effects.** Use > capacity sets crowding (§4.5.9). Forward deployment: an air unit can operate in regions within `range/2` of its base (haversine, WS-08a §4 rule 5); a ship away from any friendly or access base for longer than `endurance_months` has its y target capped at 0.5 [D]; an army unit's supply follows §4.9. Base damage (WS-07) lowers effective capacity by `damage`, which repairs at 0.05/month [D]. Capture follows §4.8.1 item 6.

### 4.11 Strategic forces

**4.11.1 Warheads.** `SetWarheadProduction { rate }` at `NuclearComplex` bases (rate ≤ Σ capacity) needs the WS-05 fission-weapon generation-1 tech `Proven`; thermonuclear and MIRV techs raise yield and warheads per missile through content. Cost per warhead comes from content × (1 + k_fis·(1 − fissile_self_sufficiency)) (WS-08c §4.6 fissile index, P-05b, P-11-S1; k_fis = 1.0) and is billed to WS-11 procurement demand. `warheads` is `Tracked`. Strategic delivery crews are the `nuclear` class.

**4.11.2 Legs, survivability and posture.** Delivery units carry the `strategic` tag (SSBN hulls, ICBM/SLBM-armed brigades, bomber squadrons in Deter posture). A silo brigade has no vehicle hull: its launchers are its home `MissileField` base's silos, loaded with `hull.mun.icbm` lots held at that base (launchers = min(silos, ICBM rounds)) [D]; mobile ICBMs need the Full TEL hull. Warheads are assigned to legs in proportion to launchers × warheads per launcher, up to stock.

| Leg | Survivability σ_leg [D] |
|---|---|
| Silo ICBM | 0.3; 0.6 with launch-on-warning (posture law "assured destruction" and early warning: ≥ 1 EW constellation with s·r ≥ 0.5) |
| Mobile ICBM (TEL) | 0.6 |
| SSBN | deployed fraction (units in Patrol/Deter away from base) × 0.95; two crews per hull raise the attainable deployed fraction (FRC-018 manning applies per crew set) |
| Bomber | alert fraction × 0.9; alert = 0.1 (minimal deterrence), 0.3 (assured destruction) |

```
S2_i   = Σ_legs W_leg × σ_leg × r_leg × p_rel_leg          (second-strike warheads; Tracked)
D_ij   = max(0, S2_i − I_j × pk_j)                         (I_j: interceptors held by j's units in strategic Defend posture)
C_ij   = (1 − exp(−D_ij / W_j)) × a_i,   W_j = 100 × (pop_j / 10⁸)^0.5,   a = 0, 0.8, 1.0 by posture law   [D]
```

W_j is the "unacceptable damage" scale; it stands in for McNamara-era assured-destruction criteria [R: roughly a quarter of population and half of industry]. Fixture [V: computed]: SSBN leg 32 warheads, deployed 0.5, r 0.9, p_rel 0.85 → 11.628; silo leg 40, σ 0.3, r 0.9, p_rel 0.8 → 8.640; bomber leg 48, alert 0.3, 0.9, r 0.9, p_rel 0.8 → 9.331; S2 = 29.599. With I_j = 10, pk 0.5 and pop_j = 200M: D = 24.599, W_j = 141.42, and C = 0.1597 at a = 1.

**4.11.3 Tests and use.** `NuclearTest` consumes one warhead and emits a public `NuclearTest` event (sets `tested`; WS-04 activates the Disarmament Movement). `NuclearRelease { target, count, kind: Demonstration | Counterforce | Countervalue }` removes `count` warheads and emits `NuclearUse { user, target, count, kind, yield }`. WS-11 models nothing else. WS-06, WS-04 and WS-03 own the consequences (P-06c, P-04f, P-03n).

**4.11.4 Outputs.** `deterrence(world, i, j)` returns C_ij with a breakdown by leg. `believed_deterrence(view_j, i)` uses j's belief mean of i's second-strike subject instead of truth (P-2), so ISR and secrecy shape bargaining. Strategic share of defense spending = spend of `strategic`-tagged units and warhead production ÷ total defense-line spend (WS-04 OQ-G9).

### 4.12 Macro tier (P-7, SYS-006)

```rust
pub struct MacroForce { pub value: [f64; 5] /* P_d = Σ V·s, Land, Sea, Air, Space, Strategic */,
                        pub effectiveness: [f64; 5] /* e_d = I_d / P_d */,
                        pub personnel: Vec<f64> /* per class */, pub warheads: f64, pub second_strike: f64 }
```

```
spend      = def_share × GDP (WS-03 §3.13);  split by domain with archetype shares (content), proc_share = 0.3 [R: procurement ≈ a quarter to a third of defense budgets]
P_d'       = P_d·(1 − δ_d/12) + spend·share_d·proc_share/12 × η_d,     δ: Land 0.05, Sea 0.04, Air 0.07, Space 0.10, Strategic 0.04 /yr [D]
η_d        = φ_dom·step_d^(L_d − L_front,d) + (1 − φ_dom)·q_import,d     (equipment efficiency; WS-05 §4.8.8, §4.10)
e_d'       = e_d + (q_0 · min(1, os_paid / (0.05·P_d)) − e_d)/6,   q_0 = q(0.3) = 1.01 [D]
I_d        = P_d × e_d;   military_power = Σ_d I_d
```

**Tier switch.** Demotion: P_d = Σ_{u in d} V_u·s_u, and e_d = I_d / P_d (0 if P_d = 0), so each I_d and the total are conserved exactly. Promotion: build units from the era preset force mix for the polity's bands (§6.3) with y = 1, x = 0.3 and r = min(1, e_d / q(0.3)). If e_d > q(0.3), set r = 1 and x = (e_d − 0.8)/0.7, clipped to [0, 1]. Then scale every new unit's on_hand so that Σ V_u·s_u = P_d per domain. This holds ARC-081 within 1e-6 per domain whenever e_d ≤ 1.5. Crew stocks per class are copied; warheads are copied. Spacecraft follow WS-08b P-11d (stub constellations). Units are created at the polity's owned bases. Where a domain needs a base kind the polity lacks, the §6.3 generator adds it at the capital or the largest coastal region.

**4.12.1 Force-only promotion (P-11-C5; WS-07 §4.10.1; WS-02 P-02-C2).** `promote_force(world, p)` and `demote_force(world, p)` apply the tier-switch recipe above to the `force` block alone, while p's economy, governance and R&D stay macro. R7 calls them from WS-07's contact list (cap `n_force_promo` = 4 is WS-07's). While force-promoted [D]:
- **Funding:** the WS-03 macro defense spend (def_share × GDP) is the only budget. O&S and personnel are paid first, so φ_os = φ_pers = min(1, (1 − proc_share)·spend / (O&S + personnel demand)). The procurement share buys replacements at reference value V into unit shortfalls (pro rata, capped at auth). Any excess accumulates in `P_pending[d]`, which is added to P_d at demotion.
- **Manpower:** class stocks start from `MacroForce.personnel`. Intake per class is the macro replacement rule: separation_c/12 × S_c per month, no programs or schools (those are high-fidelity choices).
- **Orders:** postures come from WS-06's macro force rule, or until WS-06 exists the WS-07 §4.10.1 stub (P-06-C1). WS-11 validates them like any `Deploy`.
- **Demotion** when p's last war with a high-fidelity enemy ends: P_d = Σ V_u·s_u + P_pending[d] and e_d = (I_d without pending) / P_d. I_d is conserved exactly except for the pending value, which enters at the macro effectiveness e_d (stated in FRC-125).

### 4.13 Potential index and matchup odds (OQ-F1, revised)

**4.13.1 Definition.**

```
I_u = V_u · s_u · r_u · σ(y_u) · q(x_u)         V_u = Σ_j auth_j·unit_cost_ref_j + Σ_c auth_c·cost_trainee_c / yield_c   (reference prices)
σ(y) = min(1, y) ∈ [0, 1]                        gates: s, r, σ ∈ [0, 1]; only q exceeds 1, and q ≤ 1.5
I_d = Σ_{u ∈ d} I_u                              vector over Land, Sea, Air, Space, Strategic
potential(world, p, w) = Σ_d w_d · I_d           Aggregates.military_power uses w = 1
```

- Hard bottlenecks are inside s (equipment versus manning is a limiting factor, §4.3.5), not in the product.
- `military_power` is `Tracked`, with one term per unit; each unit's term is rebuilt on query as a `product` breakdown over (V; s, r, σ, q). If any gate is 0, the unit's term is a single "zero gate: <name>" term.
- Uses: budgeting, UI ranking, and the AI's first-pass threat screen. **Not** tracked combat resolution; WS-07 consumes `UnitCombatView` only. One exception, by design: WS-07's macro reduced form (§4.10.2 there) uses I_d^k for wars with an unpromoted macro participant, because such a polity has no units to fight with. Force promotion keeps every fight involving a high-fidelity polity's forces on the real kernels unless WS-07's cap binds.

**4.13.2 Matchup odds.** `matchup_odds(I_A, I_B, (d_A, d_B)) = 1 / (1 + (I_B / I_A)^k_dd')`, i.e. logistic(k · ln(I_A/I_B)). One calibration parameter k per domain pair lives in content (`matchup_k.ron`), default k = 2 [D: Lanchester square-law scaling of the ratio]. Fixture: k = 2, I_A/I_B = 2 → 0.8 exactly [V: computed].

**4.13.3 Calibration (prototype, offline; P-11-C4).** For each domain pair, sample a few thousand engagements across force compositions (Latin hypercube over the §6.4 Core presets; the Full presets in annex §G when ported) and evaluate them with WS-07's deterministic `forecast` (WS-07 §3.6), which returns p_win. Fit k by least squares through the origin: logit(p_win) = k · ln(I_A/I_B), with p_win clipped to [10⁻⁶, 1 − 10⁻⁶]. The fit is against forecast probabilities, not binary outcomes, because deterministic outcomes would make a logistic fit degenerate. The same k feeds WS-07's macro reduced form. Re-fit in CI when either combat kernel changes. Diagnostics: large systematic residuals for a domain pair mark a non-transitive matchup (handle with matchup-specific weights w in `potential`); a k that varies wildly across samples means the index is poor and should be fixed, not the fit. Not Elo (annex §H, D5).

### 4.14 ISR assets (P-2)

**4.14.1 Coverage of a target polity j by observer i.**

```
c_ij = Σ_spacecraft(ISR, EW) sensor × s × r × gs_i     (global; gs_i = min(1, GroundStation capacity / ISR spacecraft))
     + Σ_squadrons(recon, AEW, MPA, UAV) sensor × s × r × 1[j has a region within range/2 of the squadron's base]
     + Σ_SOF(Recon posture) s × r × 1[unit located in a region j owns or controls]
```

**4.14.2 Observations.** Each tick with c_ij > 0, WS-11 pushes one `Observation` per force subject of j (6 subjects: potential Land, Sea, Air, Space; warheads; second strike) with value = (truth + 1) × exp(N(0, σ²)), σ = 1.0 / √(1 + c_ij) on the Log scale (stream `"frc"`, entity = i·65,536 + j, purpose ISR) [D]. The "+1" keeps zero stocks on a Log scale. These subjects are a new WS-02 range `force.intel` (P-02h). `force_intel_truth(world, j)` returns their six truths in this order (P-11-D1); WS-06 calls it in I1 only, for the public baseline and espionage (ARC-012: never from D2). `isr_coverage(p, r)` for WS-07 detection (and the Lanchester note's j_side) is the same sum restricted to assets covering region r.

**4.14.3 Contact log (P-11-U1 amended v0.2, P-11-D2; WS-09 D14, WS-06 §4.5.4).** What a polity has seen of foreign units, for the map (WS-09 UI-088). It is state, so the display age (a WS-09 setting) never changes the hash. Only high-fidelity polities keep one (the player is always one); macro polities' logs stay empty [D]. "Foreign" excludes the observer's own units and those of polities with a `Defense` alliance with it (WS-09 shows both as Friend from its own map state) [D].

Refresh, at the end of R6b after losses (so destroyed and captured units are not seen), for each high-fidelity observer i in `PolityId` order:

1. **Drop** entries with `now − seen > 3` (ages 0–3 are kept: P-11-U1's 3 ticks, WS-09's 0–3 months) [D].
2. **Collect this tick's reports**, each a key (cell, domain, echelon_est, owner_est) with a source:
   - *Engagement:* for every record where i is on a side, every alive, uncaptured unit of the other side, at the record's `cell`, true echelon and owner.
   - *ISR:* for every cell c holding alive foreign tracked units, S_i(c) = Σ own units in c sensor·s·r + w_isr·`isr_coverage`(i, c); if S_i(c) > 0, each foreign unit v there (sorted by `UnitId`) is seen with p = 1 − exp(−λ[medium(v)]·S_i(c) / max(signature_v, sig_floor)), WS-07 §4.2.4's formula with WS-07's content constants, read-only (one detection physics; ground units sharing a land region with an own unit are seen with p = 1, as there). True echelon and owner. Draws use one stream per observer per tick (`"frc"`, entity i, purpose CONTACT), consumed in (cell, `UnitId`) order [D].
   - *Intel:* each `dip.sightings` entry with observer i, as written by WS-06 (degraded ones carry `owner_est: None` and a shifted echelon), with its q.
   An echelon "step" (WS-06's degraded report) moves along the domain's ladder: Element–Company–Battalion–Regiment–Brigade (Land, Strategic), Ship (Sea), Squadron (Air), Spacecraft–Constellation (Space); a one-rung ladder stays put [D].
3. **Merge.** Reports with the same key form one entry: `count` = number of reports with that key this tick (Intel and Engagement/ISR reports of one unit can both count; the overstatement is accepted fog) [D], `source` = the best present (Engagement > Isr > Intel), `q` = max Intel q if the source is Intel, `seen` = now. It replaces any older entry with the same key; older entries with other keys stay (last known positions).
4. **Cap** at 2,048 entries, dropping the oldest `seen` first, then the highest key [D]. Store sorted by key.

`contacts(world, viewer) -> Vec<(Contact, u8 /* age = now − seen */)>` returns the viewer's log in key order, empty for a macro viewer. It takes `&World`, so D2 code can't call it (ARC-012); Core AI does not read contacts, and a `PolityView` form is Full [D]. `sighting_truth(world, j)` lists j's alive tracked units (detail or force-promoted) as (region, domain, echelon), sorted by `UnitId`; empty for an unpromoted macro j.

Budget [D: arithmetic]: an entry is ≈ 16 B in postcard, so ≤ 6 high-fidelity observers (D-17a: player + 5) × 2,048 × 16 B ≈ 0.20 MB, inside FRC-141's 3.3 MB (wartime `force` ≈ 2.7 MB at FRC-141's 4-polity bench, + 0.20). Cost: ≤ 6 observers × ≈ 2,400 foreign tracked units (wartime) ≈ 15k draws from 6 streams plus a sort, ≪ 1 ms inside FRC-141's 5 ms. FRC-141's own polity count moves to 6 with WS-02's P-02-R6 (POAM #232).

### 4.15 AI order policy (`force::ai_orders`; WS-06 §3.7, §4.9.4, P-11-D1)

WS-11 hosts the `"frc"` entry of WS-06's `AI_POLICIES`. It reads only `PolityView` and the `Strategy`, and runs for AI polities and for a player whose `frc` delegation is Auto (WS-06 §3.8). Core rule (WS-06 §4.9.4 default, adopted unchanged) [D]:

- **Yearly force plan:** per-domain target potential ∝ `domain_weights` × procurement budget; `RaiseUnit` from the Core presets (`ai_default_version`, §4.2.1) to fill shortfalls; `Decommission` the oldest units over budget; Active share by stance (Peace 0.6, Tension 0.8, War 1.0) via `SetUnitStatus`; `SetWarheadProduction` toward `warhead_target`.
- **Monthly deployment:** front units Defend when `alert` or stance ≥ Tension; Attack into war-aim regions where the as-seen forecast gives p_win > 0.6; ships Patrol adjacent sea zones; air Defend over fronts; strategic units Deter; Recon on the top threat. `Mobilize { General }` at stance War with war_burden > 0.
- **Never:** `NuclearRelease` (WS-06's ladder owns it, §4.8 there), `SetRoe` (doctrine defaults stand, §4.7.4), or any Full order (`SetTrainingProgram`, `SetAccessionPolicy`, sales). Constraints in `Strategy.constraints` are honored by not emitting the order, never by validation (DIP-024).

## 5. Requirements

Tier per `docs/specs/README.md` § Tiering: Core rows SHALL, Full rows SHOULD. Core 77 · Full 5 (FRC-024, 025, 027, 028, 029). New in v0.6: FRC-093. Merged in v0.5: FRC-039 into FRC-018 (ID retired). New in v0.5: FRC-029, 066, 073, 092, 111, 143.

| ID | Requirement | Acceptance criterion (testable) | Trace | Tier |
|---|---|---|---|---|
| FRC-001 | Templates, elements, classes, doctrines, services and base kinds SHALL load from content with `deny_unknown_fields`, and every reference SHALL resolve. | The core content loads; fixtures with an unknown role, an unknown child, an unknown class, an unknown service and an unknown tech in `requires` each report that error naming file and ID, all in one run (ARC-051). | SYS-007, P-6 | Core |
| FRC-002 | Template trees SHALL be acyclic and ≤ 4 deep, and only `root: true` templates SHALL be raisable. | A fixture cycle (A → B → A), a depth-5 fixture and `RaiseUnit` on a battalion template are each rejected with a named error. | §4.2.1 | Core |
| FRC-003 | Flattening SHALL multiply counts down the tree and sum by role and by class. | Fixture brigade: 2 battalions × 3 companies × 14 MBT + 1 HQ element with 4 MBT → auth(MBT) = 88; per-class personnel sums equal the hand totals exactly; an SSBN template with `crews: 2` doubles every crew class's auth. | §4.2.2 | Core |
| FRC-004 | A template version SHALL be usable only when its `requires` hold; the year SHALL only steer the AI's default. | With `tech.aero.rotorcraft.g2` not `Proven`, `RaiseUnit` on v2 is rejected; after it is `Proven` the same order succeeds; at year < `from_year` with requires met, the order succeeds for the player and the version is skipped by `ai_default_version`. | §4.2.1 | Core |
| FRC-005 | Custom templates SHALL be validated before use and stored in state. | `DefineTemplate` with a locked element, a brigade of 9,000 personnel and a 33rd template reports exactly those 3 errors; a valid one is raisable and survives save/load (ARC-062 fixture). | §4.2.3 | Core |
| FRC-006 | A new template defined only in content SHALL be buildable and deployable (SYS-009). | Test scenario adds `tmpl.test.brigade` and its element in content files only; `RaiseUnit` plus replacement fills it to s ≥ 0.7 within 6 ticks with stocked depot and class stocks; `Deploy` moves it to an adjacent owned region next tick. No code change. | SYS-009, SYS-007 | Core |
| FRC-007 | `combat_view_as_seen` SHALL use the viewer's beliefs and nominal state. | Fixture where the viewer believes a design's `p_rel` is 0.6 (true 0.8): the as-seen view's mount p_rel = 0.6, s equals the true s, r = 1, y = 1, q = q(0.3) = 1.01; the function reads no other polity's true readiness, supply or experience (ARC-012 pattern); same input twice → bit-identical. | WS-07 §3.2, P-2 | Core |
| FRC-010 | The rollup SHALL apply the §4.3.2 operators. | Fixture unit with 3 roles: `staying_power` = Σ auth × value (1e-12 rel); `sensor` = max role value; `speed` = min over `moves` roles; `reliability` = cost-weighted mean; mounts of the same class merge (rates and caps summed); layer order follows content. | P-10, SYS-009 | Core |
| FRC-011 | Every aggregate SHALL have a breakdown whose terms sum to the value, one term per contributing role plus doctrine and rule terms. | Property test over every unit in a 120-tick stub-economy run: for every `UnitAgg` field, `|Σ terms − total| ≤ 1e-9·max(1, |total|)` (ARC-041); term labels name roles, rules or doctrines only; ≤ 12 terms for a preset brigade. | SYS-004, SYS-009, P-3 | Core |
| FRC-012 | Unit aggregates SHALL equal the rollup of sub-units and equipment. | For each preset template version (fixture designs per role): `rollup` of the unit equals the hand computation from the flattened table within 1e-12 rel; changing one design changes only terms of that role. | SYS-009 | Core |
| FRC-013 | Aggregates SHALL exclude s, readiness, supply and experience, which WS-07 receives separately. | Halving a unit's readiness leaves every `UnitAgg` field bit-identical and halves `combat_view().readiness`. | §3.5 | Core |
| FRC-014 | Aggregates SHALL be a cache with no effect on state or hash. | Clear and rebuild `agg_cache` mid-run: state hash and all subsequent hashes equal a run without the rebuild (ARC-060). Save/load rebuilds it identically. | P-4, SYS-002 | Core |
| FRC-015 | Ship staying power SHALL follow the cube-root anchor. | With WS-05 hull bases set per P-05e and no armor add-ons, a 9,000 t surface fixture has staying power 2.08 ± 0.01 and a 100,000 t one 4.64 ± 0.01. | §4.3.2, salvo §8.6 | Core |
| FRC-016 | Headline scalars SHALL follow §4.3.3 and link to the structured fields. | Fixture: offense, defense, staying, detection, mobility and upkeep equal the formulas within 1e-12 (with a fixture K); every term carries a `link` to a `UnitAgg` field. | P-10 | Core |
| FRC-017 | `UnitCombatView` SHALL fill every WS-07 §3.2 field (and `ground` for land units) with no NaN. | For one preset per domain: every field is present and finite; `target_class` is a valid `TargetClassIdx`; `group` is the lowest tactical group (a squadron member reports its squadron, not its wing); an air unit deployed with `op_cell` reports it; a unit that crossed a `Strait` edge this tick reports `entered_from = (prev, Strait)`, and it is `None` after a tick without movement; a spacecraft's `mass_t` = Σ design mass × on_hand; `aew` is true only for designs with the `aew` flag; `combat_view` and `combat_view_as_seen` are the only `force` readers in WS-07 code (grader grep). | WS-07 §3.2, P-11-C1, P-11-C6, ARC-024 | Core |
| FRC-018 | s SHALL be the minimum of value-weighted equipment fill and softmin manning over critical classes (FRC-039 merged v0.5). | Fixture: equipment fills (auth 10, on_hand 5, value 2) and (auth 4, on_hand 4, value 5) → e = 0.75; crew general 1.0 (non-critical), nuclear 0.4 (critical) → m = 0.41411 ± 1e-5 and s = m; with nuclear 1.0, s = 0.75; zeroing nuclear on_hand gives m = s = 0 regardless of general and technical surplus; general 0.5 alone (critical classes full) gives m = M_p(1, …, 0.5) within 1e-12; a non-critical class above auth never raises m; `explain` of s has one term per equipment fill plus one shortfall term that links to m. | §4.3.5, WS-02 §3.8 | Core |
| FRC-019 | `GroundStats` SHALL follow P-11-L1, with offense from the designs' per-class firepower (P-11-T1). | Fixture brigade: o[w] = Σ auth × firepower[w] per weapon class (1e-12); Σ_t c[t] = 1 within 1e-12; c[soft] includes the infantry personnel term; frontage = Σ element frontage; no `protection` field and no template `weapon` share exist. | Lanchester §5, §7; P-11-T1 | Core |
| FRC-020 | `RaiseUnit` SHALL create an empty unit that replacement fills. | Raise with an empty depot and empty class stocks: s = 0; add stock: s rises by at most the absorption cap per tick (25% of auth) and reaches 1. | §4.4.1 | Core |
| FRC-021 | Each delivered ship hull or spacecraft SHALL become one tracked unit the same tick; vehicles and aircraft SHALL go to the depot. | A stub R3 delivery of 2 frigates, 1 spacecraft and 30 MBT: after R5b there are 3 new units (2 ships at the site base, 1 spacecraft at the launch site) and depot(MBT) += 30. | RND-093, WS-08b P-11b | Core |
| FRC-022 | Refit SHALL swap designs, return old equipment and partially reset experience. | Fixture with x = 0.6 and changed value share χ = 0.4: after refit, x = 0.48 exactly; depot(old design) += old on_hand; readiness ≤ 0.3 during refit; a ship refit at a base without `yard` is rejected. | §4.4.2 | Core |
| FRC-023 | Decommissioning SHALL remove the unit and route its personnel and equipment (sales split to FRC-029 in v0.5). | Decommission: volunteers to their class `reserve_pool`, conscripts released, ground equipment to depot, ship scrapped, `UnitRemoved` emitted; headcount per class conserved within 1e-9. | §4.4.3 | Core |
| FRC-024 | Training programs SHOULD change lag, yield, cost and graduate experience for new intake only (annex §A). | Nuclear `rigorous`: a 1,000 step qualifies 520 at t + 36 at x₀ 0.35, and none before; switching the program at t + 1 leaves that cohort unchanged; aircrew `accelerated`: 500 at t + 12 at x₀ 0; cost billed = 1,000 × cost_trainee × multiplier. | §4.5.10 | Full |
| FRC-025 | Schools SHOULD cap pipeline seats per class (annex §B). | Nuclear school capacity 600 seats, standard lag 24: steady intake ≤ 25/month (600/24 within 1e-9); with `accelerated`, ≤ 50/month (lag 12); a class with no school takes 0 intake and the order is reported as an event. | §4.10.1 | Full |
| FRC-026 | Deployed units SHALL neither train nor recover. | A unit in Patrol away from home with r = 0.5 and target 1.0 keeps r ≤ 0.5 and x non-increasing (no combat); the same unit in Garrison at home rises per §4.5.9. | §4.5.9, War Footing | Core |
| FRC-027 | Accession SHOULD follow national policy by age band, education and aptitude per channel, with a policy officer channel mix (annex §C). | Fixture with tertiary attainment 10%: the OCS-eligible pool = pool × 0.10 × 0.5 within 1e-12; raising the enlistment minimum age from 17 to 18 drops the 17-year-olds' share of the 15–19 band from intake; a policy outside the bounds is rejected; the field-commission share is rejected unless doctrine or general mobilization allows it. | §4.5.2, P-03o, P-04h | Full |
| FRC-028 | Doctrine personnel modifiers SHOULD compose with programs (annex §D). | Mass-army doctrine with general `accelerated`: lag 2 and x_train max 0.3; changing doctrine affects only cohorts that start afterward. | §4.2.4, §4.5.10 | Full |
| FRC-029 | `SellUnit` and `SellEquipment` SHOULD list units and depot stock on the WS-05 market and remove them on sale (new v0.5, split from FRC-023; annex §E). | `SellUnit` creates a WS-05 listing; the listed unit is Mothballed; on sale it is removed with `UnitRemoved` and the buyer receives a delivery of the design with the unit's `age_months`; `SellEquipment` above depot count is rejected. In Core both orders are rejected as locked. | §4.4.3, WS-05 §4.8.4, RND-096 | Full |
| FRC-030 | The pool, per-class eligibility and the personnel ceiling SHALL follow §4.5.2. | Fixture cohorts: pool equals the formula within 1e-12; with `WomensStatus::Partial`, women are eligible for general but not for nuclear; total personnel never exceeds the pool across a 240-tick forced-intake run. | §4.5.2, ECO-084 | Core |
| FRC-031 | Volunteer intake SHALL follow the elasticity formula and be allocated by need. | Fixture (10M eligible, pay ratio 1.2, u = 0.06, war 1, z = 0) → 10,139.71 per month within 1e-6 rel; doubling the pay ratio doubles intake (η_p = 1); with needs (3:1) in two civilian classes, intake splits 3:1. | §4.5.4 | Core |
| FRC-032 | Conscription SHALL follow WS-04's law, term and draft band and SHALL never fill a non-conscript class. | Universal law, 1M fit eligible turning 18 per year: monthly intake = 0.9 × 1M/12 within 1e-9; with `SetConscriptionTerms { term_months: 24 }` conscripts leave after exactly 24 ticks into `reserve_pool`, and with 18 after 18; across a 240-tick run, conscript intake to `aircrew`, `nuclear`, `sof` and both officer classes is exactly 0; with law `none`, intake = 0 unless `Mobilize { General }`. | §4.5.4, WS-04 §3.3, GOV-084, P-11-G1 | Core |
| FRC-033 | Pipelines SHALL delay qualification by class lag and scale it by yield, per channel, with content channel shares. | A step of 1,000 intake at tick t: `nuclear` qualifies 650 at t + 24 and none before; `officer_junior` qualifies 0.7·0.9·1,000 = 630 at t + 3 and 270 at t + 48; pipeline personnel are counted as withdrawn and paid. | §4.5.4 | Core |
| FRC-034 | Manpower draws and casualties SHALL reach WS-03 by sex and band, conserving counts. | Σ over bands of the exported withdrawn personnel equals total withdrawn personnel within 1e-9 rel; ECO-084's labor test passes against the WS-11 export; exported deaths equal 30% of personnel losses, by class profile. | WS-03 §2.3, ECO-084 | Core |
| FRC-035 | Status transitions SHALL follow §4.5.5. | Each row of the table on a fixture: lag, readiness cap, personnel kept and O&S factor match; an illegal transition (Mothballed → Reserve) is rejected; Mothballed → Active is rejected for an SSN whose `nuclear` class is critical and non-reversible, and accepted for a frigate. | §4.5.5 | Core |
| FRC-036 | General mobilization SHALL activate reserves within the lag, per class, and SHALL be public. | 10 Reserve and 5 Cadre units with full per-class reserve pools: after 1 tick all Reserve units are Active; Cadre units are Active after 3; with the `nuclear` reserve pool empty, a nuclear-critical Reserve unit is Active with m < 1 and its nuclear f_c equals the pool-limited share; one `MobilizationDeclared` event; the order is rejected if WS-04's gate refuses it. | §4.5.6 | Core |
| FRC-037 | Class stocks SHALL be conserved, and a class SHALL be addable by content alone. | Over a 240-tick run, per class: Δ(pipelines + unassigned + in units + reserve pool + wounded) = intake + transfers in − transfers out − dropouts − separations out of service − deaths − reserve ageing, within 1e-9 rel. A test scenario adds `cls.test_crew` with a template that uses it, in content only, and the unit fills from its pipeline with no code change. | SYS-007, P-6 | Core |
| FRC-038 | Transfer classes SHALL draw from eligible donor stock and stop when the donor is short. | Donor `general` stock 10,000 with separation 0.12 and min tenure 24 months: eligible = 7,866.3 ± 0.1 and the monthly SOF draw ≤ 157.3; with donor stock 0, SOF intake = 0 and no stock < 0; SOF dropouts return to the donor's `unassigned`. | §4.5.4 | Core |
| FRC-039 | *Merged in v0.5 into FRC-018* (both defined softmin manning). ID retired. | — | — | — |
| FRC-040 | O&S and personnel demand SHALL follow §4.6.1 and §4.5.7, billed to the right lines. | Fixture: os_u equals the formula for each status and posture; internal-security units appear only in `internal_security` demand; training cost appears at intake; Σ unit and pool demands = exported line demand within 1e-9. | §4.5–4.6, WS-03 §3.6 | Core |
| FRC-041 | Readiness SHALL move toward its funded target with asymmetric time constants. | r = 0.8, target 0.4 → 0.7 after 1 tick; r = 0.2, target 1.0 → 0.33333 after 1 tick; with φ_os = 0.7 (ECO-093 fixture), target = 0.7 × cap; with y = 0.25, target halves; breakdown terms sum to the change. | §4.5.9, ECO-093 | Core |
| FRC-042 | An embargo SHALL unfund the foreign O&S share. | Unit with foreign share 0.5 and φ_os = 1: target falls to 0.5 × cap when `embargoed`, and stays 1 × cap otherwise. | WS-05 §3.6 | Core |
| FRC-043 | Rationing SHALL follow service priority weights. | Two services with equal demand, paid amount = 50% of demand, weights (3, 1): funded fractions 0.75 and 0.25 within 1e-12. | §4.6.3 | Core |
| FRC-044 | Experience SHALL follow §4.5.9, stay bounded, and dilute with new personnel. | One tick of training at r = 1, conscript share 0, from x = 0 → 0.016667 within 1e-6; adding 50% new personnel to x = 0.6 → 0.4; x stays in [0, 1] and q(x) in [0.8, 1.5] over a 1,260-tick run with continuous combat. | §4.5.9 | Core |
| FRC-045 | A doctrine change SHALL apply an experience penalty and change the doctrine terms. | `SetDoctrine` on a service: next tick every unit of that service has x × 0.9 and its aggregates carry the new doctrine term; locked doctrines are rejected. | §4.2.4 | Core |
| FRC-050 | Bases SHALL enforce kind capacity, map caps and access. | A Naval base in a region with no `Coast` edge is rejected; Air level 5 on Mountain terrain is rejected; an overseas base without a `Basing` clause is rejected; clause lapse → inactive base and automatic rehoming after 3 ticks. | §4.10 | Core |
| FRC-051 | Over-capacity crowding SHALL lower readiness targets. | Air base level 1 (24 aircraft) with 36 home aircraft: crowd = 0.6667 and each squadron's target scales by it. | §4.10.4 | Core |
| FRC-052 | Launch sites and ground stations SHALL expose the WS-08b fields. | A LaunchSite of level 3 exposes pads = 3, content cadence and max class, and its region's latitude; ISR spacecraft beyond GroundStation capacity reduce `gs_i` proportionally. | WS-08b P-11a | Core |
| FRC-053 | Base damage and capture SHALL apply in R6b. | `BaseResult.d_damage` 0.4 → capacity × 0.6, and 0.65 after one tick of repair; `captured_by` → base owner = captor, level − 1, remaining munitions transferred, one WS-03 capital-destruction event; a Mothballed unit and a Refit unit homed there are captured with it, and an Active unit homed there is rehomed to the nearest active friendly base of its kind. | §4.8.1, P-11-C3, WS-07 §4.7 | Core |
| FRC-054 | Stored munitions SHALL be lost only through base damage and holder destruction or capture. | A base lot of 100 with d_damage 0.25 → 75; a unit with Δs = 0.5 keeps its magazine; a destroyed unit's magazine and CM are removed and recorded in the conservation ledger (FRC-061). | §4.8.2, WS-07 v1.0.1 | Core |
| FRC-060 | Combat losses SHALL apply proportionally and reach aggregates the same tick (ARC-024). | Engagement Δs = 0.2 on s = 0.8 (both with e > m and with e < m): every equipment and crew fill's on_hand × 0.75 and s = 0.6 within 1e-12 after R6b; `explain_change(military_power)` has that unit's term; a destroyed unit is gone after R7 with `UnitRemoved` referencing the record. | ARC-024, SYS-009 | Core |
| FRC-061 | Munition stocks SHALL be conserved and never negative. | Over a 120-tick stub-combat run: per holder and class, Δstock = deliveries + transfers in + captured − spent − transfers out − lost to base damage − lost with destroyed or captured holders, exactly; no stock < 0; aircraft returned rounds = loadout − fired. | salvo §10, §4.8.2 | Core |
| FRC-062 | Lots SHALL follow option C. | A delivered lot with the same categorical fields averages `p_rel` by count; a different `threat_class` opens a second lot; a third different lot merges into the nearest categorical match. | salvo §7.4 | Core |
| FRC-063 | New munition designs SHALL never change existing stock. | After a new AShM design is fielded, every pre-existing lot's stats are bit-identical until a delivery of the new design arrives at that holder. | RND-058, salvo G-5 | Core |
| FRC-064 | Reload SHALL follow §4.8.3. | A ship at its Naval base in Garrison refills min(reload_per_tick, stock); the same ship in Patrol away from base does not, unless an `unrep` replenishment ship in its group has stock; a spacecraft's magazine delta equals WS-08b's depot delta (WLD-097). | salvo §7.2, WS-08b P-11c | Core |
| FRC-065 | Records SHALL apply in order, with the `s_before` check, withdrawal and capture. | A unit with two records (ds 0.1 from s 0.8, then ds 0.2 from s 0.7): after R6b, s = 0.5 within 1e-12 and every on_hand × 0.625; a record whose `s_before` differs from the current s by 1e-9 raises the invariant check (test asserts the debug panic); `withdraw_to: Some(r)` sets location r, clears path and sets Defend; a captured unit is removed with `UnitCaptured`, the captor's depot gains 1 per design, and its personnel are exported as captured, not as deaths; a `MacroLoss { dp: 0.1 }` lowers P_d by 10% exactly. | WS-07 §3.4, P-11-C2 | Core |
| FRC-066 | Absorption SHALL remove the absorbed polity's forces per §4.8.4 (new v0.5). | Stub `dip.absorbed = [(y, x)]` with y holding 12 units of 5 designs, 2 bases in regions x now owns and 1 base hosted abroad: after R5b, y has no alive unit; x's depot gains exactly 1 of each of the 5 designs; y's withdrawn export is 0 and no WS-11 deaths are exported; the 2 bases belong to x at their level with their lots, the hosted one is closed; one `ForcesAbsorbed` event; a macro y's `MacroForce` is dropped; DIP-069 passes against it. | §4.8.4, P-11-D1, DIP-069, P-03-D4 | Core |
| FRC-070 | Movement SHALL follow passability by control and reach. | A land unit on a 1,500 km path through friendly regions arrives on tick 3; an owned region that a hostile polity controls (WS-07 `control`) is impassable except as an Attack destination; a path through a neutral region without `Transit` is rejected; an air rebase beyond ferry range and an `op_cell` beyond range/2 are rejected; a sea unit at 15 kn covers ≤ 12,001 km per tick. | §4.7.2, P-11-C3 | Core |
| FRC-071 | Postures SHALL be checked for legality per domain. | `Blockade` for a land brigade and `Recon` for a frigate are rejected; every legal pair in §4.7.3 is accepted. | §4.7.3 | Core |
| FRC-072 | Group orders SHALL reach every member. | `Deploy` on a fleet of 5 ships sets all 5 destinations and postures; a unit in two fleets is rejected. | §4.7.1 | Core |
| FRC-073 | Standing ROE SHALL be stored on groups and per-service posture defaults, never on a unit, and resolved per §4.7.4 (new v0.5). | `Unit` has no ROE field (grader grep); a squadron with evade below 0.4 inside a wing set to Engage: its members' `combat_view().roe` is evade below 0.4; clearing it gives the wing's Engage; with no group ROE a polity default (army, Defend) of withdraw below 0.3 applies, else the doctrine default (Patrol → evade below 0.3), else Engage; `combat_view_as_seen().roe` is the doctrine default even when an override is set; `SetRoe` with a threshold of 1.2 or on another polity's group is rejected; a change applies from the next R6. | §4.7.4, D-8, D-18(e), P-11-R1, P-07-R1 | Core |
| FRC-080 | Supply SHALL follow §4.9 over controlled regions and saturate. | Fixture with an ample source, edge cap 100, load 150 and a 600 km path → y* = 0.44688 within 1e-5; after one tick at τ = 2 from 1.0, y = 0.72344; a unit with source ratio 5 and no path has y* = 2 (cap); a region the polity owns but a hostile polity controls supplies nothing and blocks paths; raising y from 1 to 2 leaves its readiness target and its potential term unchanged. | §4.9, P-11-C3 | Core |
| FRC-081 | Blockades SHALL interdict sea lanes. | 5 Blockade units with s·r = 1 adjacent to a SeaLane → interdiction 0.5 and the edge cap halves; 20 such units cap interdiction at 0.9. | §4.9 | Core |
| FRC-090 | ISR coverage SHALL generate observations whose noise falls with coverage. | Observer with c_ij = 3 on a target with true Land potential P: 10,000 observations' log-errors have SD 0.5 ± 0.01; with c_ij = 0, no observation is pushed; I1 is the only belief writer (ARC-014 pattern). | P-2, §4.14 | Core |
| FRC-091 | ISR SHALL use the WS-02 `force.intel` subject range, omitted by macro observers. | A high-fidelity observer holds 6 × n_polities force subjects; a macro observer's `BeliefBlock::get` returns `None` for them. | P-02h, ARC-016 | Core |
| FRC-092 | `force_intel_truth` SHALL return the truth of the six `force.intel` subjects for WS-06's I1 (new v0.5). | For a fixture polity, the six values equal (I_Land, I_Sea, I_Air, I_Space, warheads, S2) within 1e-12 in that order; it is pure (same input → bit-identical); it is not reachable from `PolityView` (ARC-012 compile_fail). | §4.14.2, P-11-D1, WS-06 §4.5 | Core |
| FRC-093 | Each high-fidelity polity's contact log SHALL be refreshed in R6b from engagements, the detection draw and `dip.sightings`, kept 3 ticks and capped, per §4.14.3; `contacts` and `sighting_truth` SHALL be pure and expose no unit ID (new v0.6). | Fixtures: (a) an engagement against 3 enemy brigades adds their keys with source Engagement; a destroyed one is absent; (b) a unit seen at tick t is in `contacts` with age 0–3 for ticks t to t+3 and gone at t+4; (c) a `dip.sightings` entry becomes an Intel contact with its q and `owner_est: None` when degraded; (d) two brigades of one owner in a region give one entry with count 2; (e) 10,000 draws with S/sig = 1 at λ = 0.5 give a seen share within 3 SE of 1 − e^−0.5; (f) a macro polity's log is empty and an allied unit never appears; (g) 3,000 reports cap the log at 2,048, oldest dropped; (h) `Contact` and `sighting_truth`'s output have no `UnitId` (grader grep), `sighting_truth` is sorted by `UnitId` and bit-identical on repeat; (i) `contacts` is not reachable from `PolityView` (ARC-012 compile_fail). | P-11-U1, P-11-D2, WS-09 UI-088, WS-06 DIP-045 | Core |
| FRC-100 | Warhead production SHALL respect tech, capacity and fissile cost. | Rejected before fission gen-1 is `Proven`; rate capped at Σ NuclearComplex capacity; unit cost doubles at fissile self-sufficiency 0 (k_fis = 1). | §4.11.1, WS-08c §4.6, P-05b | Core |
| FRC-101 | Second strike and deterrence SHALL follow §4.11.2. | The §4.11.2 fixture gives S2 = 29.599 and C = 0.15965 within 1e-4; the breakdown terms are the three legs and sum to S2; a = 0 under "no program". | §4.11, SYS-004 | Core |
| FRC-102 | Believed deterrence SHALL use the viewer's belief, not truth. | Fixture where j's belief mean of i's second strike is 2 × truth: `believed_deterrence(view_j, i)` equals `deterrence` computed with 2 × S2; it reads only `PolityView` (ARC-012). | P-2 | Core |
| FRC-103 | Nuclear tests and use SHALL be events, not modeled exchanges. | `NuclearTest`: warheads − 1, `tested = true`, one public event; `NuclearRelease { count: 5 }`: warheads − 5, one `NuclearUse` event with the payload fields; no other WS-11 state changes; both rejected when WS-04's gate refuses. | ConOps §3, §4.11.3 | Core |
| FRC-104 | The strategic share of defense spending SHALL be published. | Fixture with strategic units' spend 30 and warhead production 10 out of 200 total defense-line spend → 0.2 exactly. | WS-04 OQ-G9 | Core |
| FRC-110 | Per-service outputs SHALL reach WS-04. | Per service: personnel (sum over units), personnel-weighted readiness and spend; Σ services' spend = total WS-11 spend within 1e-9; GOV-012 and GOV-014 pass against them. | WS-04 §3.3 | Core |
| FRC-111 | `force::ai_orders` SHALL implement §4.15 from `PolityView` and `Strategy` only, and SHALL never emit `NuclearRelease`, `SetRoe` or a Full order (new v0.5). | Fixture strategies: stance War with an `alert` front → front units ordered Defend and `Mobilize { General }` emitted when war_burden > 0; Attack ordered only into war-aim regions with as-seen p_win > 0.6; across a 1955–2060 AI-only run (Core content) no `NuclearRelease`, `SetRoe`, `SetTrainingProgram`, `SetAccessionPolicy`, `SellUnit` or `SellEquipment` is emitted; same view and strategy → identical orders; the player's Auto `frc` runs the same function (WS-06 DIP-110). | §4.15, WS-06 §3.7, §4.9.4, P-11-D1, SYS-011 | Core |
| FRC-120 | `military_power` SHALL be the potential index rollup and be Tracked. | Fixture unit V = 100, s = 0.6, r = 0.8, y = 1.5, x = 0.5 → I_u = 55.2 within 1e-12; military_power = Σ_u I_u with one term per unit; the domain vector sums to the total; `potential` with weights (2, 0, 0, 0, 0) returns 2 × I_Land. | WS-02 §3.8, SYS-009 | Core |
| FRC-121 | Macro forces SHALL follow §4.12. | One year of spend at η_d = 1 and δ = 0 adds spend·share·proc_share to P_d within 1e-9; e_d moves toward q_0 × the O&S ratio at τ = 6. | §4.12, P-7 | Core |
| FRC-122 | A tier switch SHALL conserve the potential and its domain split (ARC-081). | Promote then demote a polity with forces in all five domains (incl. spacecraft in two regimes, and one domain with e_d > q(0.3)): military_power and each I_d within 1e-6 rel at both steps; per-class personnel and warheads exact. | SYS-006, ARC-081 | Core |
| FRC-123 | The index's gates SHALL be bounded and complementary. | For any state: σ ∈ [0, 1], r ∈ [0, 1], s ∈ [0, 1], q ∈ [0.8, 1.5]; doubling y above 1 leaves I_u unchanged; halving r and doubling y from 1 lowers I_u by half (no substitution); a zero gate gives I_u = 0 with a single "zero gate" breakdown term. | §4.13.1 | Core |
| FRC-124 | `matchup_odds` SHALL be the calibrated logistic in log-index, fitted to forecast p_win. | k = 2, I_A/I_B = 2 → 0.8 exactly; equal indices → 0.5; odds(A, B) + odds(B, A) = 1 within 1e-12; k is read per domain pair from content; the fitting routine recovers k = 1.7 within 1e-6 from synthetic p_win generated with k = 1.7, and clips p_win of exactly 0 or 1 without error. | §4.13, P-11-C4 | Core |
| FRC-125 | Force-only promotion and demotion SHALL conserve the domain potential. | A macro polity with P = (100, 50, 30, 0, 10), e = 1.01 and no pending value: promote_force then demote_force gives each I_d within 1e-6 rel, with economy, governance and R&D blocks untouched (state hash of those blocks unchanged); while promoted, φ_os = min(1, 0.7·spend/demand) within 1e-12; P_pending enters P_d at demotion. | §4.12.1, P-11-C5, ARC-081 | Core |
| FRC-130 | The start state SHALL follow the WS-08a bands (§6.3) and use only Core-tranche presets. | For each `forces.size`/`navy`/`air` band and each `tech.nuclear` status, the generated force matches the §6.3 counts and stockpile; two polities with identical bands and no overrides get identical forces (WLD-021); with Core content loaded, every generated unit's template is in the §6.4 Core tranche. | WS-08a §3.5 | Core |
| FRC-140 | WS-11 SHALL be deterministic and use only its registered RNG streams. | ARC-060 double run with forces active is hash-identical; WS-11 uses only the `"frc"` tag with RECRUIT, ISR and CONTACT purposes, and no stream key repeats in a tick (WS-02 §3.4). | SYS-002, P-4 | Core |
| FRC-141 | WS-11 SHALL meet its share of the tick and memory budgets in peace and in the wartime variant. | ARC-090 bench at Core counts (4 high-fidelity polities, ~300 units each, preset mix, 20 bases each, 7 classes, supply, ISR and contact logs on) and its wartime variant (plus 4 force-promoted macro polities × ~300 units and ~70 engagement records per tick, P-11-A1): R5b + R6b WS-11 functions ≤ 5 ms median on the reference machine in both; `force` blocks ≤ 3.3 MB of the postcard snapshot in both. | SYS-008, WS-02 §5, ARC-090, P-11-A1 | Core |
| FRC-142 | Unit-level variables SHALL be `Lazy` and explainable on query. | ARC-044 passes with WS-11's real unit variables (s, readiness, experience, supply, base damage) in place of the stub. | ARC-044, SYS-004 | Core |
| FRC-143 | Every WS-11 warning band and report SHALL be a registered `frc.*` notification per §3.10 (new v0.5). | A stub run raises each Core kind of §3.10 once with severity, audience and a link (or same-tick event) as listed; a band re-arms only after its hysteresis; the batching rule gives at most one notification per kind, polity and tick; no WS-11 kind is Critical; ARC-027 passes for `"frc"`. | §3.10, ARC-027, SYS-012, D-2 | Core |

## 6. Content/data

### 6.1 Files

| File | Owner | Contents |
|---|---|---|
| `content/core/force/services.ron` | WS-11 | services (army, navy, air, space, internal_security, plus `sof` mapped to army for WS-04), hull class → service map |
| `content/core/force/classes.ron` | WS-11 | personnel classes (§4.5.1): 7 MVP rows, their channels and programs (Core: `standard` only, §4.5.10) |
| `content/core/force/accession.ron` | WS-11 | default accession policy and bounds (Full, annex §C; not loaded in Core) |
| `content/core/force/elements.ron` | WS-11 | ≈ 40 element types (§6.4), with Lanchester role tags |
| `content/core/force/templates/<service>.ron` | WS-11 | preset templates and versions |
| `content/core/force/ship_templates.ron` | WS-11 | default template per surface/subsurface hull class: crew class shares, crews per hull, flight |
| `content/core/force/doctrines.ron` | WS-11 | per-service doctrines with salvo presets, multipliers and ROE defaults per posture (§4.2.4) |
| `content/core/force/base_kinds.ron` | WS-11 | §4.10.1 table, build months and costs (`School` is Full) |
| `content/core/force/kit.ron` | WS-11 | kit classes → WS-05 component classes, per-person firepower and cost |
| `content/core/force/profiles.ron` | WS-11 | age/sex profiles referenced by class rows (§6.2) |
| `content/core/force/start_mix.ron` | WS-11 | band → preset force mix per era (§6.3) |
| `content/core/force/matchup_k.ron` | WS-11 | k per domain pair (§4.13.2) |
| `content/settings/<s>/forces_start.ron` | WS-11 | optional per-polity overrides: named units, bases, groups (WLD-035 header) |
| munition, weapon and target classes; `K`, λ, π | WS-07 | salvo §8.4, §8.6; Lanchester §5, §7 (WS-11 reads class IDs and K for the headline offense only) |

### 6.2 Profiles (shares by 5-year band) [D]

| Profile | Used by | 15–19 | 20–24 | 25–29 | 30–34 | 35–39 | 40–44 | 45–49 |
|---|---|---|---|---|---|---|---|---|
| `enlisted` | general, technical (volunteers) | 0.10 | 0.40 | 0.25 | 0.13 | 0.07 | 0.03 | 0.02 |
| `conscript` | any conscript_ok class (conscripts) | 0.45 | 0.55 | 0 | 0 | 0 | 0 | 0 |
| `specialist` | aircrew, nuclear, sof | 0.02 | 0.35 | 0.33 | 0.18 | 0.08 | 0.03 | 0.01 |
| `officer_junior` | officer_junior | 0 | 0.40 | 0.40 | 0.15 | 0.05 | 0 | 0 |
| `officer_senior` | officer_senior | 0 | 0 | 0 | 0.15 | 0.35 | 0.30 | 0.20 |
| `reservist` | every class's reserve pool | 0 | 0.20 | 0.30 | 0.25 | 0.15 | 0.07 | 0.03 |

Sex split per class = the eligible pool's sex shares for that class (§4.5.2). Age drift of long-service stocks is ignored in the MVP [D].

### 6.3 Start-state mapping (WS-11 is primary owner of `forces.*` and `tech.nuclear` weapon status)

| Band | `forces.size` → army brigades (+ SOF companies) | `navy` → major surface + subsurface hulls | `air` → squadrons |
|---|---|---|---|
| VeryHigh | 60 (+12) | 120 | 90 |
| High | 25 (+6) | 40 | 35 |
| Medium | 10 (+3) | 12 | 12 |
| Low | 4 (+1) | 3 | 4 |
| VeryLow | 1 (+0) | 0 | 1 |

Counts [D] are 1955-era preset units in the `start_mix.ron` proportions (e.g., infantry 50%, mechanized 25%, armored 15%, artillery 10% of brigades). They are created 70% Active and 30% Reserve [D], fully manned per class, with class stocks at 5% of demand unassigned and reserve pools at 50% of demand [D]. Bases are generated at the capital (Army, Air), the largest coastal region (Naval, plus Shipyard if `navy` ≥ Medium) and one `NuclearComplex` for `Tested`/`Arsenal`. `forces.posture` → default posture (Defensive → Defend; Deterrent → Deter for strategic units, Defend otherwise; Expeditionary → Garrison with one JTF; Internal → Garrison with the internal-security share doubled; Minimal → Garrison, all Reserve). `tech.nuclear`: `NoProgram`/`Program` → 0 warheads; `Tested` → 5; `Arsenal` → 2,000 for VeryHigh `forces.size`, 200 for High, 50 otherwise [D; 1955 stockpiles were of the order of a few thousand for the largest holder and a few hundred for the second [R]]. Macro polities get the same numbers as `MacroForce` value (V of the generated mix, e_d = q(0.3)) without units. Per-polity overrides belong in `forces_start.ron`; an override base hosted by another polity implies a `Basing` clause, which WS-06 generates at worldgen (P-11-D1). Only the 1955 era rows of `start_mix.ron` are Core (D-11).

### 6.4 Core content tranche (ConOps OQ-8, D-17; deliverable for POAM #54)

The M8 slice runs on this subset of the tranche 1 presets (the full list of 31 lines and 80 versions is annex §G). Rules: every Core template uses only WS-05's 26 Core hulls (WS-05 §6.3, P-11-T1(b)); every WS-07 target-class medium with a Core hull and every Core deterrence leg has a template; a later version exists only where a Core tech adds a role. A design's generation changes by refit, not by template version, so one version can serve 1955–2060. Tech IDs follow WS-05 (`tech.<line>.g<k>`). Real-world analogues are inspiration only [R].

| Service | Template line | Core versions (unlock) | Core hulls and kit | Critical classes beyond technical, officer_junior |
|---|---|---|---|---|
| Army | Infantry brigade | v1 | `kit.infantry` | — |
| Army | Mechanized brigade | v1 | `hull.ground.ifv` | — |
| Army | Armored brigade | v1; v2 + aviation flight (`tech.aero.rotorcraft.g2`) | `hull.ground.mbt`, `ifv`, `spa`; v2 `hull.rotary.utility` | aircrew (v2) |
| Army | Artillery brigade | v1 | `hull.ground.spa` | — |
| Army | Strategic missile brigade (silo) | v1 | none: `MissileField` silos with `hull.mun.icbm` lots (§4.11.2) | nuclear |
| Army | Army aviation squadron | v1 utility; v2 + attack (`tech.aero.rotorcraft.g2`) | `hull.rotary.utility`, `attack` | aircrew |
| SOF | SOF company (recon) | v1 | `kit.sof` | sof |
| Navy | Surface combatant | v1; v2 + helicopter flight (`tech.aero.rotorcraft.g2`) | `hull.surface.frigate`, `destroyer`; v2 `hull.rotary.utility` | aircrew (v2) |
| Navy | Carrier | v1 | `hull.surface.carrier` + embarked squadrons | nuclear (nuclear hulls) |
| Navy | Submarine (SSK/SSN) | v1 | `hull.sub.ssk`, `ssn` | nuclear (SSN) |
| Navy | SSBN (2 crews) | v1 | `hull.sub.ssbn` | nuclear |
| Air | Fighter squadron | v1 | `hull.air.fighter` | aircrew |
| Air | Strike squadron | v1 | `hull.air.strike` | aircrew |
| Air | Bomber squadron | v1 | `hull.air.bomber` | aircrew, nuclear (strategic role) |
| Air | AEW&C squadron | v1 | `hull.air.aewc` | aircrew |
| Air | Transport squadron | v1 | `hull.air.transport` | aircrew |
| Space | Constellation | v1 ISR; v2 + early warning (`tech.spc.satellite_bus.g2`) | `hull.sc.isr`, `early_warning` | — |
| Internal security | Gendarmerie brigade | v1 | `kit.infantry` | — |

**Count:** **18 lines** (of 31) and **22 versions** (28% of 80), 6 ship templates (`ship_templates.ron`: frigate, destroyer, carrier, SSK, SSN, SSBN), **15 elements** (tank, mech infantry, motorized infantry, SP artillery, HQ, support, silo group, utility and attack aviation flights, naval helicopter flight, SOF recon, gendarmerie, aircrew block, maintenance block, constellation block), **7 classes** (all; one program each), **7 doctrines** (army attrition and combined arms; navy sea control and sea denial; air "air superiority first" and strike-centric; space support; internal security uses the army set), 9 base kinds (all but `School`), 3 kit classes (`kit.infantry`, `kit.crew`, `kit.sof`), 6 profiles, the 1955 `start_mix` rows and `matchup_k` [D]. ≈ 100 entries, about half of tranche 1's force entries, above ⅓ because every Core hull and deterrence leg needs a template (as WS-05's hulls, 46%).

**Full content (annex §G):** airborne, medium, mountain and garrison brigades; air-defense and SRBM/mobile-ICBM brigades (Full air-defense vehicle and TEL hulls); SOF direct action; amphibious, auxiliary and marine lines; UAV, recon/MPA and tanker squadrons; space combat groups; the later versions of every line; field-commission and school content.

## 7. Verification

- Unit and integration tests are named `frc_NNN_*`, one or more per requirement, with fixtures in `crates/sim-core/tests/content/force/`.
- **M2(e) forces prototype** (P-9, before M6; `prototypes/forces/`, plan in `prototypes/forces/PLAN.md`): the scenario list and the table of parameters it must tune (every [D] and [R] value in §4, written back here before the Rust port) are in annex §J.
- Batch stability (WS-10): no unit count above 400 per high-fidelity polity (R-6) in 1,000 AI runs; zero non-finite values (WS-02 §3.7).

## 8. Edits to other documents (proposed, not made)

### 8.1 Outbound (v0.6)

| ID | To | Edit | Why |
|---|---|---|---|
| P-02-F2 | WS-02 §3.2, §5 | Text only. §3.2 `World.force` comment: add "contact logs (high-fidelity polities)". §5 snapshot mix: `force` row + ≤ 0.13 MB at the current 4 high-fidelity polities (≈ 1.4 / 2.8 MB peacetime / wartime; ≤ 2,048 contacts × ~16 B per observer, WS-11 §4.14.3), + ≤ 0.20 MB at D-17a's 6 when P-02-R6 rescales the table; source "WS-11 FRC-141, FRC-093". No subject range, stage, tag or `PolityView` change (`contacts` takes `&World`; its stream is WS-11's own purpose under `"frc"`) | §3.2, §4.14.3, FRC-093 |

### 8.1a Outbound (v0.5)

| ID | To | Edit | Why |
|---|---|---|---|
| P-02-F1 | WS-02 §3.3, §3.4 | Register the 13 `frc.*` kinds of §3.10 in `notify::KINDS` (severities, audiences and interrupt defaults as listed; `frc.intake_capped` Full); `SetRoe` is an `OrderKind` of `Subsystem::Force`; `EventKind` gains `ForcesAbsorbed` and `BaseInactive`; R5b reads this tick's `dip.absorbed` (written in R1) | §3.10, §4.7.4, §4.8.4, SYS-012 |
| P-07-F3 | WS-07 (with P-07-R1, #127) | Read the standing ROE only as the resolved `UnitCombatView.roe` (the other side's from `combat_view_as_seen`, which reports its doctrine default); never read groups or polity defaults; `Roe` is a struct of two optional thresholds (`evade_below`, `withdraw_below`; both `None` = Engage), not the three-variant enum of D-18(e), so a group can evade and withdraw at once; withdrawal goes through the existing `withdraw_to` | §3.5, §4.7.4, D-18(e) |
| P-CON-F3 | ConOps §11 | Close OQ-8: the Core content tranches are WS-05 v0.5 §6.3 and WS-11 v0.5 §6.4 | §6.4 |

Earlier outbound (v0.1–v0.4): P-CON-F1/F2, P-02h/i, P-03l–o, P-04f–h, P-05c–g, P-06b/c, P-08d and P-08e are applied by their owners; P-07b, P-07-F1 and P-07-F2 are accepted in WS-07 v1.0. Wording and status: `docs/proposals.md`.

### 8.2 Inbound answered in v0.6

| ID | From | Answer | Where |
|---|---|---|---|
| P-11-U1 | WS-09 (amended v0.2, Sean) | **Accepted with changes:** Core contact log in `ForceBlock`, high-fidelity polities only; `cell: Cell` instead of a region (space contacts sit at Sol nodes); identical reports merge into one entry with `count`; capped at 2,048; the detection rule is WS-07's search formula on own sensors plus ISR coverage, drawn by WS-11; pure `contacts(world, viewer)` returns entries with their age; display age stays WS-09's setting | §3.1, §3.2, §4.14.3, FRC-093 |
| P-11-D2 | WS-06 | **Accepted:** pure `sighting_truth(world, j)`; `dip.sightings` read at R6b stage start as `source: Intel` with q; WS-11 defines the echelon ladder for WS-06's degraded step | §3.1, §3.8, §4.14.3, FRC-093 |
| P-11-C7 | WS-07 | **Accepted** (text) | §4.7.4 |

### 8.2a Inbound answered in v0.5

| ID | From | Answer | Where |
|---|---|---|---|
| P-11-R1 | WS-01 | **Accepted with changes:** `Roe` on groups and as per-service posture defaults (doctrine, overridable per polity by `SetRoe`), resolved on query and passed in `UnitCombatView.roe`; no unit field; the as-seen view reports the doctrine default; `Roe` is two optional thresholds rather than three variants, so evade and withdraw can combine | §3.2, §3.3, §3.5, §4.7.4, FRC-073 |
| P-11-A1 | WS-02 | **Accepted:** wartime variant in FRC-141; `force` ≤ 3.3 MB in both variants | FRC-141 |
| P-11-D1 | WS-06 | **Accepted** | §3.3, §3.8, §4.8.4, §4.14.2, §4.15, §6.3, FRC-066, 092, 111 |
| P-11-T1 | WS-05 | **Accepted:** (a) per-class firepower, no template weapon share; (b) Core templates on the 26 Core hulls; (c) `age_months` Full; (d) `crew_by_class` by `ClassIdx`; (e) `Procure.site`, yard limit Full | §3.6, §4.2.1, §4.3.2, §6.4, FRC-019 |
| P-11-G1 | WS-04 | **Accepted** | §3.7, §4.5.2, §4.5.4, FRC-030, FRC-032 |
| P-11-S1 | WS-08b | **Accepted** (text) | §3.9, §4.11.1, FRC-100 |
| P-11-W1 | WS-08a | **Accepted:** P-08e is accepted (applied in WS-08a v0.4, WLD-047) | §3.9 |
| P-11e | WS-08b | **Accepted, no change needed:** `staying_power` was already in the view; hazards are Full on WS-08b's side | §3.5 |
| P-02-R4 | WS-01 (WS-02 v1.5) | **Applied:** `frc.*` kinds | §3.10, FRC-143 |
| P-11a, P-11b (WS-05); P-11a–d (WS-08b); P-11-L1; P-05b | — | Already applied in v0.4 (§3.5, §3.6, §3.9, §4.3.2, §4.11.1); ledger rows marked applied | — |

## 9. Open questions

Every question is closed or explicitly deferred, with what the MVP does in the meantime.

| ID | Question | Status |
|---|---|---|
| OQ-F1 | `military_power` definition | **Closed (2026-11-28, Sean):** the bounded potential index (§4.13) |
| OQ-F2 | National equipment depot and per-base munitions (D6) | **Closed:** accepted |
| OQ-F3 | Custom templates built from fixed content elements | **Closed:** accepted |
| OQ-F4 | Warheads as a WS-11 production abstraction (D7) | **Closed:** accepted |
| OQ-F5 | ConOps edits P-CON-F1/F2 | **Closed:** accepted and applied (ConOps v0.5) |
| OQ-F6 | Units following a coup (`coercion_loyalty`) | **Deferred post-MVP.** The MVP has no unit-level split: units keep their owner, and WS-04 resolves coups from service personnel × readiness. WS-11 reads and reports `coercion_loyalty`. Revisit with civil war, which is out of MVP scope (ConOps §3) |
| OQ-F7 | Region control and occupation | **Closed (WS-07 v1.0, §3.5):** WS-07 owns `control`; WS-11 reads `controller` (P-11-C3) |
| OQ-F8 | Softmin sharpness p and the criticality defaults | **Deferred to M2(e)** (annex §J.1 Manning). The MVP default is p = −20 with every class but general critical; the prototype's value is written back before the port |
| OQ-F9 | Repatriation of captured personnel | **Deferred to WS-06** (settlement terms). Until then, captured personnel stay out of service and out of the labor force for the rest of the war, and return to the WS-03 population at war's end [D] |
| OQ-F10 | Elements and content values (§6.4) | **Deferred to the content session** (POAM #54), Core tranche only (§6.4), after approval and M2(e). The §6.4 table fixes the structure; numbers come from M2(e) |

## 10. Sources

- War Footing: [store page](https://store.steampowered.com/app/4727860/); [Dev Blog #2](https://sdg-website.pages.dev/dev-blog/02-how-war-footing-plays.html) [V]; [Dev Blog #4](https://sdg-website.pages.dev/dev-blog/04-the-economy.html) (via m1-findings §3.4).
- Hughes cube-root rule: [CIMSEC salvo-equation analysis](https://cimsec.org/distributed-maritime-operations-a-salvo-equation-analysis/); Hughes 1995, [Naval Research Logistics 42(2)](https://ideas.repec.org/a/wly/navres/v42y1995i2p267-289.html); critique: [IMA paper on historical warship damage data](https://cdn.ima.org.uk/wp/wp-content/uploads/2011/10/Historical-Data-in-Modelling-Warships-Battle-Damage-Survival-Probability.pdf).
- Personnel classes: nuclear pipeline [navy.mil](https://www.navy.mil/Press-Office/News-Stories/display-news/Article/2923038/sea-shore-flow-modified-for-nuclear-propulsion-ratings-here-are-the-details/), [MyNavyHR nuclear ratings](https://www.mynavyhr.navy.mil/Career-Management/Community-Management/Enlisted/Nuclear/Nuclear-Ratings), [MILPERSMAN 1306-500](https://www.mynavyhr.navy.mil/Portals/55/Reference/MILPERSMAN/1000/1300Assignment/1306-500.pdf); SOF yield [Defense Media Network](https://defensemedianetwork.com/stories/navspecwarcom-concentrates-on-nsws-human-element/2), [SOFREP](https://sofrep.com/amp/news/naval-study-reveals-attributes-that-make-it-more-likely-to-pass-seal-selection); pilots [Air & Space Forces Magazine](https://www.airandspaceforces.com/new-report-combat-pilot-crisis/); OCS [recruiting brochure](https://gold.sdsmt.edu/pipermail/hardrockerstudentathletes/attachments/20250424/b7403089/attachment-0001.pdf); SSBN crews [navy.mil SSBN fact file](https://www.navy.mil/Resources/Fact-Files/Display-FactFiles/Article/2169580/ballistic-missile-submarines-ssbn/), [Columbia fact file](https://www.navy.mil/Resources/Fact-Files/Display-FactFiles/Article/2169580/columbia-class-ssbn/).
- War Footing templates and training: [Dev Blog #5](https://sdg-website.pages.dev/dev-blog/05-unit-templates.html) (garrison battalions, SOF training facility), [Dev Blog #2](https://sdg-website.pages.dev/dev-blog/02-how-war-footing-plays.html) (deployed units can't train or recover). Its dev blog has no post on doctrine or personnel as of 2026-11-28 [V: [index](https://sdg-website.pages.dev/dev-blog.html)].
- Mobilization and training capacity: [RUSI commentary](https://rusi.org/explore-our-research/publications/commentary/cgs-right-uk-must-urgently-rebuild-its-capacity-expand); [RUSI, Mobilisation and Training for War (2026)](https://static.rusi.org/mobilisation-training-for-war-april-2026_1.pdf).
- Combat kernels: `docs/research/salvo-model.md`; `docs/research/lanchester-ground.md` (PR #36).
- Project proposals: `claude/P-xx_ws11_manpower_specialty_classes.md`, `claude/P-xx_ws11_force_potential_index.md`.
