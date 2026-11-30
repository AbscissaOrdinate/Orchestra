# WS-02 — Architecture & Data Model
Status: v1.5 for re-approval (2026-11-30; Approved v1.4 2026-11-29; v1.3, v1.2, v1.1 2026-11-27, v1.0 2026-11-25) · Parent: ConOps §2, §5 (P-11, P-12), §7, SYS-002, SYS-003, SYS-004, SYS-006, SYS-007, SYS-008, SYS-009, SYS-011, SYS-012 · Last updated: 2026-11-30
Tiering: Core 53 SHALL · Full 2 SHOULD · annex: none

Tags: **[V]** verified (source or measurement given) · **[R]** recalled, not checked · **[D]** design choice.
Decisions are recorded in ADR-0004 to ADR-0009. This spec is the contract that WS-03 to WS-09 code against.

**v1.5 changes (WS-01 reform, D-1–D-18):** Tier column, SHALL/SHOULD wording. Applied P-02-R1 (16 MB snapshot, ≤ 55 polities, bench at Core counts), P-02-R2 (compressed disk saves, Full), P-02-R3 (delegation; interrupts as a session setting, not an order), P-02-R4 (notification contract), P-02-R5 (start date from content), P-02-D1 (`dip` block, `dip.*` ranges), P-02-D2 (public aggregates in `PolityView`), P-02-D3 (polity death). Recorded the M4d/M4e conventions (POAM #38, #101, #102, #115–#117). New rows ARC-027, 028, 029, 054, 064, 084; no merges, no IDs retired.

---

## 1. Purpose & scope

WS-02 defines the skeleton of the simulation: the Cargo workspace, the world-state data model, the monthly tick pipeline, the RNG, explainability, content loading, save/load and replay, the CLI, fidelity tiers, the performance budget, and the cross-cutting contracts for notifications (SYS-012), delegation and advance-to-interrupt (SYS-011).

**In scope (Core):** everything listed above, plus no-op stub subsystems so the pipeline, breakdowns, hashing and batch runner can be tested before WS-03 to WS-05 exist. **Full:** JSON export (ARC-072) and compressed disk saves (ARC-064); their interfaces are in §3 at full shape.

**Out of scope:** every subsystem's model equations (WS-03 to WS-08, WS-11); the meaning of specific orders, events, notification kinds and variables; any UI beyond a Tauri hello-world (WS-09); scripted or trigger→choice events (Full, D-3; not a WS-02 stage); save migration between format versions (post-MVP); cross-platform bit-identical determinism (§7, OQ-A1 in §8).

## 2. Decisions summary

| # | Decision | Recommendation | ADR |
|---|---|---|---|
| 1 | ECS vs. plain structs | **Plain structs of `Vec`s indexed by typed IDs.** No ECS. | 0004 |
| 2 | Breakdown storage | **Polity-level and world-level variables store their current-tick breakdown inline. Unit-level variables store values only and rebuild breakdowns on query by a one-tick replay. A user-adjustable ring of recent snapshots (default 12) is kept in memory; older ticks are replayed from autosaves or user saves.** | 0007 |
| 3 | Belief representation | **Gaussian mixture, 1–3 components, on a declared scale (linear / log / logit), with a (mean, σ) facade.** | 0008 |
| 4 | Phase ordering | **Fixed ordered stages. Within a stage, subsystems read the stage-start state and return new blocks; blocks are committed at stage end. One writer per block per stage.** | 0005 |
| 5 | Save format | **postcard for saves and hashing, blake3 for the state hash, JSON for export, RON for content. Versioned header; mismatched versions are rejected.** | 0009 |
| — | RNG | **ChaCha8Rng, one fresh stream per (subsystem, entity, tick, purpose) keyed by blake3 `derive_key` from the world seed. Exact version pins plus golden values.** | 0006 |

### 2.1 Options and trade-offs (condensed; full text in the ADRs)

**D1 — ECS vs. structs.** The MVP world is tiny: ~45 polities, ~100 regions, ~50 bodies, a few hundred techs [D]. An ECS (`bevy_ecs` 0.20.1 is current [V: crates.io, 2026-11-22]) buys cache-friendly iteration over millions of entities and a parallel scheduler. Here that's unneeded, and the parallel scheduler is a determinism hazard. It also adds a large dependency whose API changes every minor release [R], and its components are harder to serialize as one value for hashing and saves. Plain structs are serde-derivable, hashable as one value, and borrow-checked for the read-old/write-new rule (D4). → Structs.

**D2 — Breakdown memory.** Estimate [D]: ~1,600 tracked scalars (6 high-fidelity polities × ~200 + 40 macro × ~10) × ~6 terms × ~40 B ≈ 0.4 MB/tick. Keeping every tick for 1,260 ticks is ≈ 0.5 GB, so that's out. Keeping the current tick only can't answer "why did this change last month?". Recomputing always means every query waits on a replay. Force units (WS-11, ConOps §6.1) add ~1,800 tracked units (6 high-fidelity polities × ~300) × ~8 stock variables. Inline, that's ≈ 1,800 × 8 × 6 × 40 B ≈ 3.5 MB per snapshot, about 9× the polity-level figure; as plain values it's ≈ 0.1 MB. → Inline breakdowns for polity- and world-level variables only (`Tracked`). Unit-level variables use `Lazy`: same setter, value kept, breakdown discarded, rebuilt on query by replaying that one tick in capture mode (OQ-A6). Plus a ring of recent snapshots (user setting, default 12) and replay from autosaves or user saves for older ticks. Determinism (SYS-002) makes every replay exact.

**D3 — Beliefs.** A single Gaussian (mean, σ) satisfies P-2 for intel, fog of war, treaties and prospecting. It can't represent "this tech either works well or is a dead end", which WS-05 needs (ConOps §6: mixtures for multimodal outcomes). Particle sets are general but heavy (~100× memory) and noisy. → A mixture capped at 3 components, stored inline (no heap). A Gaussian observation updates it in closed form, and its moment-matched (mean, σ) is what every consumer outside R&D sees. Positive and bounded quantities use log and logit scales so σ stays meaningful.

**D4 — Ordering.** In-place sequential updates are simplest, but every subsystem's view depends silently on call order. A full double buffer (everyone reads tick t−1) gives a one-month lag on every coupling, which breaks the tax-revenue-from-this-month's-output chain. → Staged commit: a few ordered stages, read-stage-start/commit-at-end inside each stage. Each coupling lag becomes explicit (it follows from stage placement), and the borrow checker enforces it.

**D5 — Save format.** RON is readable but large and slow, and saves don't need to be hand-edited. bincode is out: 3.0.0 is a tombstone release whose source is `compile_error!` [V: built 2026-11-22], and 2.0.1 is the end of the line. postcard 1.2.0 is maintained [V: crates.io], compact, serde-based, and encodes `f64` as its exact 8 little-endian bytes [V: measured `2.5_f64` → `00 00 00 00 00 00 04 40`]. That makes it a bit-exact hash input. It isn't self-describing, so any type change breaks old saves; a version header plus a fixture test catches that. → postcard.

## 3. Interfaces

Signatures below are normative in shape. Names may change in implementation if the spec is updated to match.

### 3.1 Workspace

```
Cargo.toml              workspace; members = crates/sim-core, crates/cli, app/src-tauri
                        default-members = crates/sim-core, crates/cli   (app needs webkit system libs)
rust-toolchain.toml     pinned stable release, edition 2024
clippy.toml             disallowed-types / disallowed-methods (ARC-004)
crates/sim-core/        headless library: state, pipeline, rng, explain, content, save, tier
crates/cli/             binary `orchestra`
app/                    Tauri 2 hello-world (src-tauri depends on sim-core)
content/core/           setting-agnostic content (techs, components, hulls, gov types)
content/maps/earth/     region graph
content/maps/sol/       Solar System body graph template (WS-08 generates the world variant)
content/settings/date/  polities, ownership, start state (ADR-0003)
content/scenarios/      scenario = map + setting + start date + overrides
```

Dependencies for `sim-core` (each justified, all pinned in `Cargo.lock`, RNG crates pinned with `=`):

| Crate | Version | Why it can't be avoided |
|---|---|---|
| `serde` (derive) | 1.0.x [V 1.0.229 latest] | One derive feeds content, saves, export, hashing |
| `ron` | 0.12.x [V 0.12.3] | Content format (ADR-0001) |
| `rand_core` / `rand_chacha` / `rand` / `rand_distr` | `=0.10.1` / `=0.10.0` / `=0.10.4` / `=0.6.0` [V: compiled together 2026-11-22] | ChaCha8Rng and standard distributions; `rand_distr` requires `rand` |
| `postcard` (`use-std`) | 1.2.x [V 1.2.0] | Saves and the hash byte stream (ADR-0009) |
| `blake3` | 1.8.x [V 1.8.7] | State hash, content hash, RNG key derivation — one crate for three jobs |
| `lz4_flex` (`default-features = false`, features `std`, `safe-encode`, `safe-decode`, `checked-decode`) | 0.14.x [V 0.14.2, index.crates.io 2026-11-30; no normal dependencies with `frame` off] | Compressed disk saves (ARC-064, Full; added to the allowlist when ARC-064 is built). Block format with the size prepended; pure Rust. Chosen over `miniz_oxide` 0.9.x [V 0.9.1] for speed, since autosaves are written synchronously in `History::step` [D]; ratio to be measured by `bench` |

**Lint scope (v1.5, POAM #38).** `clippy.toml` sits at the workspace root, so its ARC-004 bans apply to every member. A member outside `sim-core` may opt out for one item with an item-scoped `#[allow(clippy::disallowed_types, clippy::disallowed_methods)]` and a comment giving the reason: the CLI `bench` timer (`Instant`, §3.9) and the Tauri crate's generated `HashMap`. `sim-core` has no such `allow` (ARC-004).

`cli` adds `clap` (derive) 4.6.x [V 4.6.9] and `serde_json` 1.0.x [V 1.0.154]. Graph search (delta-v shortest path) uses `std::collections::BinaryHeap`; no `petgraph` [D]. Errors are a hand-written enum; no `thiserror`/`anyhow` in sim-core [D].

### 3.2 World state model

```rust
// Typed dense indices. Never reused within a world; dead entities keep their slot.
pub struct PolityId(pub u16);  pub struct RegionId(pub u16);  pub struct BodyId(pub u16);
pub struct TechIdx(pub u32);   // content entities get dense indices at load (sorted by string ID)
// v1.4 additions to ids.rs (P-02i, P-02-C1); semantics are defined by the owning spec:
pub struct BaseId(pub u32);  pub struct GroupId(pub u32);  pub struct ClassIdx(pub u8);   // WS-11 §3.2
pub struct EngagementId(pub u32);  pub struct WarId(pub u32);                              // WS-07 §3.4; wars: WS-06
pub enum Cell { Region(RegionId), Node(NodeId) }                                           // WS-07 §3.4
pub struct FacilityId(pub u32);                                                            // WS-08b space facilities
pub struct TreatyId(pub u32);  pub struct CrisisId(pub u32);                               // WS-06 §3.2 (v1.5, P-02-D1)
// As built (M4d, #117(b)): BaseId, GroupId, ClassIdx and Owner::Base are added by the WS-11
// increment's PR, TreatyId and CrisisId by WS-06's; the shapes above are fixed here.

pub struct Tick(pub u32);      // months since scenario start; Date derived from it. No wall clock.

pub struct WorldHeader {
    pub seed: u64, pub scenario: String, pub content_hash: [u8; 32], pub tick: Tick,
    pub start: YearMonth,                 // scenario start, copied from content at worldgen (v1.5, P-02-R5)
    pub player: Option<PolityId>,         // None = headless (every polity AI); in the state hash (v1.5, #116)
    pub delegation: [Delegation; SUBSYSTEMS],   // the player's per-subsystem mode (v1.5, P-02-R3, §3.3)
    pub subject_ranges: Vec<SubjectRange>,      // §3.2 order (ARC-016)
}
pub struct YearMonth { pub year: i32, pub month: u8 }   // month 1..=12
impl WorldHeader { pub fn date(&self) -> YearMonth; }    // start + tick months; the only calendar source

pub struct World {
    pub header: WorldHeader,
    truth: Truth,                         // private field; read via &Truth only (ARC-011)
    pub map: Graph<Region, RegionEdge>,   // static after load
    pub sol: Sol,                         // static after worldgen; WS-08b §3.2 (v1.2, P-02a)
    pub polities: Vec<Polity>,
    // one block vector per subsystem, indexed by PolityId; added by each WS:
    pub econ: Vec<EconBlock>,             // WS-03 (stub in M4)
    pub gov:  Vec<GovBlock>,              // WS-04 (stub in M4)
    pub rnd:  Vec<RndBlock>,              // WS-05 (stub in M4)
    pub force: Vec<ForceBlock>,           // WS-11 (stub in M4): units, groupings, manpower, munitions, bases
    pub resources: ResourceState,         // world-level, WS-08 (v1.2, P-02b): prices, deposits, rents
    pub space: SpaceState,                // world-level, WS-08 (v1.2, P-02b): positions, Δv, missions, facilities, debris, orbital assets
    pub engagements: Vec<EngagementRecord>, // WS-07, this tick only; schema: WS-07 §3.4 (v1.4, P-02-C1)
    pub control: ControlState,            // world-level, WS-07 (v1.4, P-02-C1): military occupation per region, WS-07 §3.5
    pub dip: DipState,                    // world-level, WS-06 (v1.5, P-02-D1): relations, runtime ownership, treaties,
                                          // crises, wars, strategies; written in R1 and R6; schema WS-06 §3.2
    beliefs: Vec<BeliefBlock>,            // per polity; private: read via `World::beliefs(p)`, written only by the
                                          // pub(crate) I1 writer (ARC-014; v1.4, POAM #48)
    pub events: Vec<Event>,               // this tick only
    pub notifications: Vec<Notification>, // this tick only (v1.5, P-02-R4, §3.3)
}

pub struct Polity {
    pub id: PolityId, pub content_id: String,
    pub alive: bool,                      // false after absorption (R7, P-02-D3); the slot is kept, never reused
    pub kind: PolityKind,                 // NationState only in MVP; enum is open (ConOps §3)
    pub tier: Tier,                       // High | Macro
    pub agg: Aggregates,                  // always present, every tier (§3.8)
}

pub struct NodeId(pub u16);    // Sol graph node = (body, orbit regime); v1.2, P-02a
pub struct Sol { pub bodies: Vec<Body>, pub graph: Graph<SolNode, Transfer> }  // node/edge types: WS-08b

pub struct Graph<N, E> { pub nodes: Vec<N>, pub edges: Vec<(u16, u16, E)>, adj: Vec<Vec<u32>> }
// edges sorted by (from, to) at load; adjacency derived, not serialized.
```

Rules: every collection in `World` is a `Vec` or `BTreeMap`. Subsystem blocks hold the high-fidelity detail as `Option<Box<Detail>>` (`None` for macro polities). Caches that can be rebuilt are `#[serde(skip)]` and rebuilt after load.

**Polity death (v1.5, P-02-D3).** R7 sets `alive = false` for every polity in this tick's `dip.absorbed` and drops its detail blocks (`Option` → `None`; its `agg` keeps the last values). A dead polity keeps its ID slot, issues no orders (D1 and D2 reject them, ARC-022), and is skipped by every stage function and by D2; `PolityAbsorbed` (WS-06) is its event. Every stage iterates `alive` polities only, so a dead polity's blocks never change again.

**Truth vs. belief (P-1, P-2).** `Truth` holds every latent value sampled at world generation (tech parameters, deposits, hidden enabler edges). It is constructed only by `worldgen` and exposed only as `&Truth`. Beliefs live per polity in a `BeliefBlock`, indexed by a dense `SubjectIdx` (`None` = the polity doesn't know the subject exists, or doesn't hold that subsystem's range).

**Subject ranges (v1.3, WS-05 P-02a; v1.4, P-02b, P-02h; v1.5, P-02-D1).** Worldgen assigns contiguous `SubjectIdx` ranges in this fixed order:

| # | Range | Owner | Size | Macro observers |
|---|---|---|---|---|
| 1 | `eco.structural` | WS-03 | 6 per polity | hold it |
| 2 | `rnd.tech` | WS-05 | 3 per tech (viability, perf, cost; `tech_base + 3·t + k`) | omit |
| 3 | `rnd.repeatable` | WS-05 | 1 per repeatable line, level-bound (RND-105) | omit |
| 4 | `wld.deposits` | WS-08b | 1+ per deposit | hold it |
| 5 | `force.intel` | WS-11 | 6 per polity, every polity observed (potential Land/Sea/Air/Space, warheads, second strike; Log scale on value + 1) | omit |
| 6 | `dip.polity` | WS-06 | 3 per polity (legitimacy L, unrest R: Logit; net support Σ: Linear) | omit |
| 7 | `dip.compliance` | WS-06 | 2 per polity (Strategic, Presence obligation violated; binary mixture, WS-05 §4.2.3) | omit |

The ranges are recorded in `World.header` and are identical for every polity. A subsystem may own more than one range. A polity's `BeliefBlock` stores one optional slice per range, so a macro polity omits the ranges marked "omit": it holds only `MacroRnd { level: [f64; 12] }` and WS-06's `macro_est`, and no tech, repeatable, force-intel or `dip.*` beliefs. Ranges 6–7 are added by the WS-06 increment's PR (as built, M4d has ranges 1–5).

```rust
pub struct SubjectRange { pub owner: Cow<'static, str>, pub start: u32, pub len: u32 }
        // `owner` holds the range name (`"eco.structural"`, `"rnd.tech"`, …), not the WS (as built, #117(a))
pub struct BeliefBlock { ranges: Vec<Option<Vec<Option<Belief>>>> }   // one entry per SubjectRange
impl BeliefBlock {
    pub fn get(&self, s: SubjectIdx) -> Option<&Belief>;   // None if unknown or range omitted
}   // the only accessor: callers never index storage directly
```

```rust
pub enum Scale { Linear, Log, Logit }           // positive quantities use Log, probabilities Logit
pub struct Component { pub w: f64, pub mu: f64, pub sigma: f64 }   // on `scale`
pub struct Belief { pub scale: Scale, pub n: u8, pub comps: [Component; 3] }  // Copy, no heap
impl Belief {
    pub fn normal(scale: Scale, mu: f64, sigma: f64) -> Self;
    pub fn mixture(scale: Scale, comps: &[Component]) -> Result<Self, BeliefError>; // 1..=3, Σw = 1
    pub fn mean(&self) -> f64;      // moment-matched, in natural units
    pub fn sigma(&self) -> f64;     // moment-matched, in natural units
    pub fn observe(&mut self, value: f64, noise_sigma: f64); // exact Bayesian update per component
                                                             // + likelihood reweighting
        // `value` is in natural units (transformed to `scale` inside); `noise_sigma` is on the
        // belief's scale, e.g. log-space σ for a Log belief (v1.2, P-02e)
}
pub struct Observation { pub polity: PolityId, pub subject: SubjectIdx, pub value: f64,
                         pub noise_sigma: f64, pub source: Cow<'static, str> }
```

Subsystems never call `observe` directly: they push `Observation`s, and the Observe stage (I1) applies them all in push order. That keeps one belief mechanic (P-2) and one writer for `beliefs`.

**I1 post-observation hooks (v1.4, P-02b).** After every observation of the tick is applied, I1 runs a fixed, hand-written list of hooks, each `fn(world: &World, beliefs: &mut BeliefsWriter, ctx: &mut TickCtx)`. A hook sees this tick's post-observation beliefs and the I1 stage-start state of everything else, and may only re-bind or re-initialize subjects in its own ranges. The MVP list has one entry: WS-05's repeatable re-bind (a line whose level advanced this tick gets its subject reset to the next level's prior). Hooks are part of the single I1 writer, so the one-writer rule holds. `BeliefsWriter` is the `pub(crate)` handle that I1 uses for both steps. As built (M4d, #117(d)): I1 takes the beliefs out of `World` while the hooks run, so `world.beliefs(p)` is empty inside a hook; a hook reads this tick's post-observation beliefs through its `BeliefsWriter`.

### 3.3 Tick pipeline

Stages run in this fixed order every tick [D]:

| Stage | Purpose | Owners (writers) | Reads |
|---|---|---|---|
| D1 Orders | Take player orders for this tick from the input log/UI; validate | `orders` queue | all |
| D2 AiDecide | AI polities emit orders (WS-06 `ai::decide`, `AI_POLICIES`); the player's delegated (Auto) subsystems emit orders the same way (v1.5, P-02-R3) | `orders` queue | `PolityView` only (ARC-012) |
| R1 ApplyOrders | Route each validated order to the owning subsystem's `apply_order`; rejected orders become events; `SetDelegation` writes `header.delegation` | each block, for its own orders; `dip` (WS-06); `header.delegation` (WS-02) | all |
| R2 Exogenous | Shocks and regime switches (WS-03); commodity prices, deposit production, rents, discoveries (WS-08b). No scripted events (D-3, v1.5) | `econ` shock state (WS-03), `resources` (WS-08) | stage-start |
| R3 Production | Output, industry learning, R&D project progress | `econ` (production part), `rnd` | stage-start |
| R4 Finance | Tax revenue, budget, bonds, monetary, demographics | `econ` (finance part) | R3 results |
| R5 Politics | Factions, stability, reform | `gov` | R4 results |
| R5b Forces | Readiness and upkeep, mobilization and manpower draw, unit deliveries and lifecycle, deployments (WS-11); space movement, launches, logistics, facility supply, orbital-asset refresh (WS-08) | `force` (WS-11), `space` (WS-08) | R5 results |
| R6 External | Diplomacy, treaties, engagements (WS-06/07). Combat reads `force` and `space` and writes `engagements`; it never writes `force` or `space`. WS-08 has no R6 function. | `dip` (WS-06), `engagements` (WS-07) | R5b results |
| R6b Losses | Apply `engagements` to `force`: casualties, destroyed units, munitions drawdown, captured bases (WS-11); to `space`: Δv spent, facilities damaged, debris added, dead units' positions dropped (WS-08); to `control`: region occupation changes (WS-07 `cbt::apply_control`, called last) | `force` (WS-11), `space` (WS-08), `control` (WS-07) | R6 results |
| R7 Tier | Refresh `Polity.agg` from detail; polity death from `dip.absorbed` (§3.2); execute tier switches, and force-only promotion and demotion from WS-07's contact list (§3.8) | `polities[].agg`, `alive`, `tier`, detail `Option`s | R6b results |
| I1 Observe | Apply all `Observation`s to `beliefs`, then run the post-observation hooks (§3.2) | `beliefs` | all |
| I2 Report | Finalize events and notifications, record time series | `events`, `notifications`, `Recorder` | all |

A subsystem's entry point is a plain function. The pipeline calls these in a hand-written, static `stage_*` function (no runtime registry, no inventory/linker magic) [D]. "Registering" a subsystem means adding its block field to `World` and one line to the stage it belongs in.

```rust
pub struct TickCtx<'a> {
    pub tick: Tick,
    rng: RngFactory,                      // §3.4; subsystems call ctx.rng(key)
    pub events: &'a mut Vec<Event>,
    pub observations: &'a mut Vec<Observation>,
    pub notifications: &'a mut Vec<Notification>,  // v1.5, P-02-R4
    capture: Option<&'a BTreeSet<VarKey>>,        // Some only during an explain replay (§3.5)
    captured: Vec<(VarKey, Breakdown)>,
}
impl TickCtx<'_> { pub fn rng(&mut self, key: StreamKey) -> ChaCha8Rng; }

// Typical subsystem function: reads the stage-start world, returns its new block(s).
pub fn production(world: &World, ctx: &mut TickCtx) -> Vec<EconBlock>;

// Stage body: every function sees the same &World; commits happen after all have run.
fn stage_r3(world: &mut World, ctx: &mut TickCtx) {
    let econ = econ::production(world, ctx);
    let rnd  = rnd::progress(world, ctx);
    world.econ = econ;
    world.rnd = rnd;
}

pub fn step(world: &mut World, orders: &[Order]) -> TickReport; // runs D1..I2, increments tick
```

**Force state (ConOps OQ-6).** WS-11 owns `force` and writes it in two stages: R5b (its own dynamics) and R6b (applying combat results). WS-07 only ever writes `engagements`. Losses therefore reach `force` and `agg.military_power` in the same tick, and the one-writer-per-block-per-stage rule holds. Known lag: manpower drawn in R5b reduces the labor force seen by WS-03 the following tick.

**Space and resource state (v1.2, P-02b/c).** WS-08 owns `resources` (written in R2) and `space` (written in R5b and R6b), so combat in R6 sees this tick's positions. Known lags: R2 reads last tick's `f_g`, GDP and FX; WS-08 in R5b reads `force` at stage start, so a unit WS-11 delivers in R5b gets a position, and can launch or fight, from the next tick (WS-08b §3.3).

**Control state (v1.4, P-02-C1).** WS-07 owns `control` and writes it only in R6b, from this tick's `engagements` and WS-06's published settlements and ownership transfers. Like every R6b function it reads the stage-start state (ARC-021), so calling it after WS-11 and WS-08 fixes only the order of R6b events, not any value. Every change emits `RegionControlChanged`, which serves as the breakdown of this discrete variable (SYS-004). As built (M4d, #117(c)): `ControlState.controller` stores the occupier directly (`None` = the region's owner controls it), and R6b runs `combat::apply_control` last. The owner is `dip.owner` (WS-06 `owner(world, r)`, P-02-D1) once the WS-06 increment lands; until then it is the tick-0 `ownership.ron` value.

**Events (v1.4, P-02i, P-02-C1; v1.5, P-02-D1).** `EventKind` gains, by PR from the owning increment: WS-11 `MobilizationDeclared`, `NuclearTest`, `NuclearUse`, `UnitDeployed`, `BaseOpened`, `UnitFormed`, `UnitCaptured`, `InvariantViolated`; WS-07 `RegionControlChanged`, `StrikeOutOfReach`; WS-06 `CrisisOpened`, `CrisisClosed`, `WarDeclared`, `WarEnded`, `CasusFoederis`, `TreatySigned`, `TreatyLapsed`, `ViolationAlleged`, `SpyExposed`, `AiDecision`, `PolityAbsorbed`. Payloads are defined in the owning spec. Events are the state-change log; what the player is warned about is a `Notification` (below).

Within a stage, subsystems run sequentially in the listed order. Sinks (`events`, `observations`, `notifications`) are appended in that order, so they're deterministic. A subsystem that needs a value computed later in the same stage must move to a later stage instead.

**Orders.** `Order { polity: PolityId, tick: Tick, kind: OrderKind }`. `OrderKind` is one enum in sim-core that each WS extends with its own variants by PR, and `OrderKind::subsystem(&self) -> Option<Subsystem>` names the delegable subsystem each variant belongs to (`None` for WS-02's own `SetDelegation` and `SetTier`). Only player orders go in the input log (including `SetDelegation`). AI orders, and the orders D2 emits for the player's delegated subsystems, are recomputed deterministically on replay. D2 validates AI orders exactly as D1 validates player orders: an invalid AI order becomes an `OrderRejected { ai: true }` event, never a panic (ARC-022; v1.4, POAM #48).

**Delegation (v1.5, P-02-R3; ConOps P-12, SYS-011).**

```rust
pub enum Subsystem { Dip, Eco, Gov, Rnd, Frc, Spc }      // WS-06 AI_POLICIES order; SUBSYSTEMS = 6
pub enum Delegation { Manual, Advisor, Auto }             // default Manual
// OrderKind::SetDelegation { subsystem: Subsystem, mode: Delegation }   (WS-02's own variant)
pub fn advise(world: &World, subsystem: Subsystem) -> Vec<Order>;   // Advisor: a query, nothing applied
```

- `SetDelegation` is a player order: logged, validated in D1 (rejected unless `polity == header.player`), applied in R1 to `header.delegation`. Since D2 precedes R1, a change takes effect from D2 of the next tick [D].
- **Auto.** In D2, if any player subsystem is `Auto`, WS-06 `ai::decide` runs for the player on the player's own `PolityView` with the set of `Auto` subsystems, and only their policies emit orders (D-18(f); WS-06 P-06-R1, P-06-A1). WS-06 computes the player's `Strategy` from the player's beliefs whenever any subsystem is not `Manual`. These orders are validated as AI orders (`ai: true`) and are not logged.
- One source per subsystem per tick: D1 rejects a player order whose `subsystem()` is `Auto` (reason `"delegated"`) [D].
- **Advisor** is `Manual` inside the simulation. `advise` runs the same policy for one subsystem on the committed world (player's `PolityView`, a throw-away `RngFactory` keyed for tick `header.tick`) and returns the proposed orders without applying anything. The player accepts or edits them and submits them as ordinary player orders, which are logged. `advise` takes `&World`, so it cannot change the state hash.
- With `player: None` every polity is AI. With a player and all six subsystems `Auto`, the run is an AI-only run through the same code path (ConOps P-12): this is the path for AI-only batches and simulated starts.

**Notifications (v1.5, P-02-R4; SYS-012).** One contract for every subsystem's warnings and reports:

```rust
pub enum Severity { Info, Warning, Critical }
pub enum Audience { Public, Polity(PolityId) }   // who may see it (P-2)
pub struct Notification {
    pub kind: Cow<'static, str>,     // e.g. "eco.debt_band"; prefix = the owner's RNG tag; registered in KINDS
    pub severity: Severity,
    pub subject: Owner,              // what it is about (§3.5)
    pub audience: Audience,
    pub tick: Tick,
    pub source: Cow<'static, str>,   // emitting subsystem's tag from rng::TAGS
    pub link: Option<VarKey>,        // the breakdown to open (SYS-004); None only for a discrete fact that has an Event
}
pub const KINDS: &[(&str, &str)] = &[ /* (kind, owner tag) */ ];   // notify.rs: the only place a kind is defined
```

- Every subsystem emits through `ctx.notifications`; the sink is appended in stage order, so it is deterministic, and I2 moves it to `World.notifications` (this tick only, like `events`).
- Every warning band named in a spec maps to one kind, which its owner registers in `KINDS` by PR. Emitting an unregistered kind panics in debug and test builds (as `TAGS` does). Display text is WS-09 content keyed by kind (P-6).
- Edge or level triggering is the owner's choice per kind; the default is edge (on entering a band) [D].
- There is no scripted-event stage (D-3). Lore popups and a trigger→choice framework are Full and would consume notifications, not add a stage.

**Advance and interrupts (v1.5, P-02-R3; SYS-011; answers ConOps OQ-11).**

```rust
pub struct InterruptSet { pub kinds: BTreeSet<Cow<'static, str>>, pub cap: u16 }  // session setting
pub enum Stop { Interrupt(Vec<Notification>), Cap }
impl History { pub fn advance(&mut self, orders: &[Order], set: &InterruptSet) -> (Tick, Stop); }
```

- `advance` runs `step` with `orders` on the first tick and no player orders after, and stops after the first tick whose notifications visible to the player (audience = the player's polity, or `Public`) include a selected kind or an always-on one, or after `cap` ticks.
- **Always on** [D]: every `Critical` notification visible to the player. Owners mark `Critical` only what must stop the clock, e.g. war declared on or by the player, the player's government overthrown, nuclear use anywhere, `InvariantViolated`.
- **Cap** [D]: default 12 ticks; allowed {1, 3, 6, 12, 24, 60}. WS-09 may change both defaults without a WS-02 revision.
- The interrupt set is not an `OrderKind` (P-02-R3 accepted with this change): like `HistoryConfig` it is a session setting, not in `World`, not hashed and not logged, because it never changes simulated state. The UI's "set interrupts" action edits it. With `player: None`, `advance` stops only on the cap.

### 3.4 RNG

```rust
pub struct StreamKey<'a> { pub tag: &'a str, pub entity: u64, pub purpose: u32 }
impl RngFactory {
    /// One fresh ChaCha8Rng per (world seed, tag, entity, tick, purpose).
    pub fn stream(&mut self, key: StreamKey) -> ChaCha8Rng;
}
// key material = seed u64 LE ‖ tag.len() u32 LE ‖ tag bytes ‖ entity u64 LE ‖ tick u32 LE ‖ purpose u32 LE
// rng = ChaCha8Rng::from_seed(blake3::derive_key("orchestra rng v1", &material))

// World truth (v1.4, POAM #79 and #64): tick-free, keyed by subsystem tag + content string ID.
pub struct WorldgenKey<'a> { pub tag: &'a str, pub id: &'a str, pub purpose: u32 }
impl WorldgenRng {                       // one per world generation; records issued keys
    pub fn new(seed: u64) -> Self;
    pub fn stream(&mut self, key: WorldgenKey) -> ChaCha8Rng;   // panics on a repeated key (debug/test)
}
// key material = seed u64 LE ‖ tag.len() u32 LE ‖ tag ‖ id.len() u32 LE ‖ id ‖ purpose u32 LE
// rng = ChaCha8Rng::from_seed(blake3::derive_key("orchestra worldgen v1", &material))

pub const TAGS: &[(&str, &str)] = &[    // tag → owning spec; the only place a tag is defined
    ("eco", "WS-03"), ("gov", "WS-04"), ("rnd", "WS-05"), ("dip", "WS-06"), ("cbt", "WS-07"),
    ("wld", "WS-08b"), ("spc", "WS-08b"), ("frc", "WS-11"),
];                                       // test-only stub tags are registered under the `stubs` feature
```

- Fresh keyed streams make every draw independent of how many draws any other subsystem, polity or tick made. Adding a polity, reordering subsystems inside a stage, or parallelizing later can't perturb other streams [D].
- World truth is keyed by (tag, content string ID, purpose), so adding a tech to content doesn't change any other tech's truth, and two subsystems that key truth by the same ID (WS-03 and WS-04 both use polity IDs) can't share a stream, because their tags differ [D] (v1.4, #79). Before v1.4 the key was (content ID, purpose) only, so `eco` and `gov` truth drawn at equal purpose for one polity would have been identical.
- Domain separation: worldgen uses its own `derive_key` context and length-prefixes both strings, so no worldgen key material can equal a tick-stream key material or another worldgen key with a different (tag, id) split.
- Tag registry: `rng::TAGS` lists every tag with its owner. `stream` and `WorldgenRng::stream` debug-assert that the tag is registered; a new subsystem adds its tag there by PR. WS-07 uses `"cbt"` with the purposes in WS-07 §4.11 (P-02-C1).
- Duplicate worldgen draws: `WorldgenRng` records every issued `(tag, id, purpose)` and panics on a repeat in debug and test builds, mirroring the per-tick check. A value meant to be shared (e.g., WS-08b's public deposit observation, identical for every polity) is drawn once and copied, never re-drawn.
- Spec text that writes `worldgen_stream(seed, id, purpose)` (WS-03, WS-04, WS-05, WS-08b at v1.4) means `WorldgenRng::stream` with that subsystem's own tag from `TAGS` (proposals P-03-A1, P-04-A1, P-05-A1, P-08b-A1 in §9 align the text).
- Cost: 288 ns per stream creation [V: measured, release build, x86-64 container, 2026-11-22]. About 1,000 streams per tick is ≈ 0.3 ms.
- The factory records issued keys and panics if one is requested twice in the same tick (that would silently correlate draws). This check runs in debug and test builds.
- Batch runs: run *i* uses seed `u64::from_le_bytes(derive_key("orchestra batch v1", base_seed ‖ i)[0..8])`.

### 3.5 Explainability

```rust
pub struct Term { pub label: Cow<'static, str>, pub value: f64, pub link: Option<VarKey> }
pub struct Breakdown { pub total: f64, pub terms: Vec<Term> }   // total = Σ terms (ARC-020)
impl Breakdown {
    pub fn sum(terms: Vec<Term>) -> Self;
    pub fn product(label_base: &str, base: f64, factors: &[(Cow<'static, str>, f64)])
        -> Result<Self, BreakdownError>;                                    // v1.4 (#64): returns Result
        // multiplicative model → additive terms by log share:
        // term_i = (total − base) · ln f_i / Σ ln f_j, plus a `base` term; exact sum by construction.
        // Requires every f_i > 0 (else Err). If Σ ln f_j = 0 the factor terms are 0 and total = base.
    pub fn stock(prev: f64, flows: Vec<Term>) -> Self;   // first term "previous", then flows
}
pub struct Tracked { value: f64, why: Breakdown }      // value is private; polity/world-level
impl Tracked { pub fn set(&mut self, b: Breakdown); pub fn get(&self) -> f64; pub fn why(&self) -> &Breakdown; }

pub struct Lazy { value: f64 }                         // value is private; unit-level (WS-11) and other bulk state
impl Lazy {
    /// Same contract as Tracked::set: value = b.total. The breakdown is stored only if
    /// `ctx` is capturing this key (explain replay); otherwise it is dropped.
    pub fn set(&mut self, key: &VarKey, b: Breakdown, ctx: &mut TickCtx);
    pub fn get(&self) -> f64;
}

#[derive(Clone, PartialEq, Eq, PartialOrd, Ord)]
pub struct VarKey { pub owner: Owner, pub block: Cow<'static, str>, pub field: Cow<'static, str> }
pub enum Owner { World, Polity(PolityId), Region(RegionId), Body(BodyId), Unit(UnitId),
                 Deposit(DepositId), Facility(FacilityId), Node(NodeId), Base(BaseId) }
        // UnitId, BaseId: WS-11 (Base for base-level Lazy vars; v1.4, P-02i); DepositId, FacilityId: WS-08b (v1.2, P-02d)

pub trait Explain {                         // implemented by hand for each block type
    fn tracked(&self) -> Vec<(&'static str, &Tracked)>;
    fn lazy_keys(&self) -> Vec<VarKey>;      // Lazy variables are listed but have no stored breakdown
}
// Query API (sim-core):
pub fn list_vars(world: &World) -> Vec<VarKey>;
pub fn explain(world: &World, key: &VarKey) -> Option<&Breakdown>;            // current tick
pub fn explain_at(hist: &History, key: &VarKey, tick: Tick) -> Result<Breakdown, ExplainError>;
        // Tracked: read from the snapshot. Lazy: replay `tick` from snapshot tick−1 with capture = {key}.
pub fn explain_many(hist: &History, keys: &BTreeSet<VarKey>, tick: Tick) -> Result<Vec<(VarKey, Breakdown)>, ExplainError>;
        // one replay captures any number of Lazy keys
pub fn explain_change(hist: &History, key: &VarKey, tick: Tick) -> Result<Breakdown, ExplainError>;
        // why(tick) − why(tick−1), terms matched by (label, link); unmatched terms count as 0.
        // total = value(tick) − value(tick−1). This answers "why did X change?" for rollups too.

pub struct HistoryConfig { pub ring: u8, pub autosave_every: u8, pub autosaves_kept: u8 }
        // ring, autosave_every ∈ {1, 2, 3, 6, 12, 18, 24} (user setting; default 12, 12);
        // autosaves_kept = 3 (rolling). User saves are never pruned.
```

- A displayed variable must be a `Tracked` or a `Lazy`, and the only way to change either is `set(Breakdown)`. So "every update produces a breakdown" is enforced by the type, not by review. The value is always `b.total`, so it can't differ between a normal run and a capture replay.
- Use `Lazy` for per-unit state (strength, readiness, experience, munitions on hand, and similar) and anything else with more than ~100 instances per polity. Use `Tracked` for polity- and world-level variables, including unit rollups such as `agg.military_power` [D].
- Internal arrays (cohort vectors, income-quantile bins) may be plain `f64`s. Any aggregate of them that is displayed must be `Tracked`.
- `link` lets the UI drill down into another variable's breakdown without copying it.
- `History` holds the current committed `World` plus the previous `ring` snapshots (`Arc<World>`), so the current tick's `Lazy` variables are always explainable without disk access. Autosaves are written every `autosave_every` ticks; only the newest `autosaves_kept` are retained. User saves persist until the user deletes them.
- `explain_at` resolution order: ring → nearest earlier autosave → nearest earlier user save → replay from scenario start (always possible, since every save carries the full input log). Only the first is instant; the UI should show "recomputing" for the others.
- **Snapshot convention (v1.4, #64).** A snapshot with `header.tick = n` is the committed state *after* tick n−1 has run (so `n = 0` is the post-worldgen start state). `explain_at(t)` returns the breakdown computed *during* tick t, i.e. the one stored in snapshot t+1 (`Tracked`) or rebuilt by replaying tick t from snapshot t (`Lazy`). An autosave with `header.tick = n` is written before tick n runs, for every n that is a positive multiple of `autosave_every`.
- `HistoryConfig` is a run setting, not world state: it isn't saved in `World`, isn't hashed, and can't change any simulated value.
- **Disk writes (as built, M4e, #102).** With a save directory set, autosaves and user saves are written as `Save` files (§3.7). A failed write is collected in `History::io_errors()` and never stops or alters the run.

### 3.6 Content loading

- Each content kind is a Rust struct with `#[derive(Deserialize)] #[serde(deny_unknown_fields)]`; the Rust types are the schema (ADR-0001).
- Load order: scenario → map → setting → core content. Every entity has a string ID (`"tech.fusion_torch"`, `"polity.donovia"`); dense indices are assigned after sorting by string ID.
- Validation collects **all** errors before failing: unresolved references, duplicate IDs, graph edges to missing nodes, region ownership referencing unknown polities, parameter ranges (σ > 0, probabilities ∈ [0, 1], mixture weights sum to 1), and setting files that reference map regions by ID only. Each error names its file and ID; RON's line/column is included for parse errors.
- Setting/map separation: setting files may reference map region IDs but never define geography; map files never mention polities.
- Validation of files that fail to parse stops there: a parse failure suppresses cross-reference validation, so one bad file does not cascade into reference errors (as built, M4d, #117(e)). "All errors" (ARC-051) means every error in the files that parse, plus every parse error.
- **Content hash (v1.5, replaces the v1.4 file-bytes rule; as built, M4d, #115).** blake3 in `derive_key` mode (context `"orchestra content v1"`) over the postcard bytes of the canonical parsed content. Canonical form: every collection is sorted by its ID or key tuple (ownership by region; edges by (from, to); claims by (region, polity)); vectors whose order is meaningful keep file order (a region's resource tags, generations, path lists). Unordered lists inside one entity (an alliance's members, a facility's regimes) also keep file order, so reordering them changes the hash [D]; content authors keep them sorted. Comments, whitespace and file order don't change the hash, which ARC-053 requires and the v1.4 file-bytes rule could not meet. It goes in the world header and the save header.
- Dense-index IDs that content implies but does not write: a `TechLine`'s generation techs are `<line>.g<k>` [D] (as built, M4d, #117(f)).

### 3.7 Save, load, replay, hash

```
Save file = postcard( SaveHeader { magic: *b"ORCH", format: u32, sim_core: String,
                                   content_hash: [u8; 32], seed: u64, tick: Tick,
                                   platform: String /* std::env::consts::{OS, ARCH} */,
                                   codec: Codec /* v1.5, P-02-R2 */ } )
          ‖ codec( postcard( World,
                             InputLog { orders: Vec<Order>, checkpoints: Vec<(Tick, [u8; 32])> } ) )
pub enum Codec { None, Lz4 }    // Lz4 = lz4_flex block format, size prepended (ARC-064, Full)
state_hash(world) = blake3(postcard(world))   // always the uncompressed bytes
```

- `SAVE_FORMAT_VERSION` must be bumped whenever any serialized type changes. A committed fixture (`tests/fixtures/save_v{N}.bin`) of a tiny fixed world catches unbumped changes. The fixture is written with `Codec::None`, so it stays byte-comparable.
- **Compression (v1.5, P-02-R2; Full).** Disk saves SHOULD be written with `Codec::Lz4`; the header stays uncompressed, so magic, format and content-hash checks run before any decompression. The hash and replay never see compressed bytes, so determinism is untouched. Until ARC-064 is built every save is `Codec::None`; the `codec` field is Core shape now so that compression needs no format change later.
- Load rejects a format or content-hash mismatch with a clear error. No migration in the MVP.
- Replay = initial save (or seed + scenario) + input log. The log optionally carries state-hash checkpoints every *k* ticks, so replay reports the first diverging tick.
- **Conventions (as built, M4e/M4d, #102, #116).** A save's `World` is the state at `header.tick`, and its `InputLog` holds every player order since scenario start. A checkpoint `(n, h)` is the `state_hash` of the world with `header.tick = n`, for every positive multiple *n* of *k*. `replay` also checks the saved `World` as a final checkpoint. `Save::start_world(content)` regenerates the scenario-start world from the save's seed and `header.player` (WLD-005), and `replay` starts there; `player` is inside the state hash because it fixes the start tiers.
- Loading a save made on another platform is allowed. Its state is valid, but continued play may diverge from what the original platform would produce (OQ-A1), so `replay` reports checkpoint mismatches as a platform difference, not corruption, when `platform` differs.
- Every `f64` in the state must be finite after each stage (checked in debug/test builds). That catches runaway feedback early (ConOps R-2) and keeps NaN payloads out of the hash.

### 3.8 Fidelity tiers

```rust
pub enum Tier { High, Macro }
pub struct Aggregates { pub gdp: Tracked, pub population: Tracked, pub military_power: Tracked,
                        pub orbital_assets: Tracked,   // v1.2, P-02g: Σ of WS-08 per-regime assets
                        /* WS-03..07 may add fields by spec revision */ }
pub trait Tiered {                          // implemented by each subsystem block with detail
    fn aggregate(detail: &Self::Detail) -> Self::Macro;                       // High → Macro
    fn disaggregate(m: &Self::Macro, template: &Self::Template) -> Self::Detail; // Macro → High
    fn conserved(m: &Self::Macro) -> Vec<(&'static str, f64)>;
}
```

- Every polity always has `agg`. For high-fidelity polities R7 recomputes it from detail each tick, so diplomacy, AI and combat can compare polities of any tier through one interface.
- **Public and private fields (v1.5, P-02-D2).** `PolityView` exposes the decider's own full `Aggregates`, but for every other polity only the public subset: `gdp`, `population`, and WS-03's `gov_debt` and `treasury` when added (OQ-A4). `military_power` and `orbital_assets` of other polities are private: AI reads them through beliefs (`force.intel`, P-2). A field WS-03–WS-11 add to `Aggregates` is private unless its spec revision marks it public. Combat (R6) and R7 still read full `agg` from `&World`; the restriction is on D2 only.

```rust
pub struct PublicAggregates<'a> { pub gdp: &'a Tracked, pub population: &'a Tracked /* + WS-03 public fields */ }
impl PolityView<'_> {
    pub fn own(&self) -> &Aggregates;
    pub fn other(&self, p: PolityId) -> PublicAggregates<'_>;   // replaces M4b's polities() -> full Aggregates
    pub fn dip(&self) -> DipView<'_>;   // all of `dip` except other polities' `strategy`, `intel` rows, `macro_est` rows (WS-06 §3.2)
}
```
- Tier switches are requested by order (`OrderKind::SetTier`, normally emitted by WS-06 AI) and executed only in R7.
- Demotion drops detail; `agg` already holds the aggregates. Promotion calls `disaggregate` with a content-defined template (e.g., age pyramid shape, quantile shares), rescales to hit the conserved values, then re-aggregates and checks them.
- `military_power` is WS-11's potential index (WS-11 §4.13: Σ over units of I_u, one term per unit, with a per-domain vector), which is the rollup of tracked-unit aggregates (ConOps P-10/SYS-009) [v1.4, P-02i]. Tracked engagements never use it; WS-07 uses it only in its macro reduced form (WS-07 §4.10.2). Until M6 the stub is the sum of stub unit strengths.
- **Force-only promotion (v1.4, P-02-C2).** A macro polity's `force` block may hold detail while its other blocks stay macro and `Polity.tier` stays `Macro`. R7 calls WS-11's `promote_force`/`demote_force` from WS-07's contact list (cap 4, WS-07 §4.10.1); no order is needed, because the trigger is a combat condition, not a policy choice. The ARC-081 conservation rule applies per domain potential I_d. In the MVP `force` is the only block allowed to diverge from `Polity.tier`; readers that need "does p have unit detail?" check `force[p].detail.is_some()`, not `tier`.
- `orbital_assets` (v1.2, P-02g) is the sum of `space.orbital_assets[polity]` over the four Earth-orbit regimes. WS-08 keeps the per-regime values in `space` for both tiers: stored for macro polities, recomputed from unit positions in R5b for high-fidelity polities (WS-08b §4.10). Per-regime conservation on a tier switch is WS-08b's to test; ARC-081 checks the sum.
- Interface constraint for WS-11: promotion must conserve `military_power` within 1e-6 relative (ARC-081), but units are discrete. So each tracked unit needs a continuous strength fraction (0 < s ≤ 1), and `disaggregate` creates units from a content template and then scales the last unit's (or every unit's) strength to hit the target exactly.

### 3.9 CLI (`orchestra`)

| Command | Behavior |
|---|---|
| `validate --scenario <id>` | Load and validate; print every error; exit non-zero on any |
| `run --scenario <id> --seed <u64> --ticks <n> [--player <polity id>] [--inputs <log>] [--save <file>] [--hash-every <k>] [--ring <n>] [--autosave-every <n>]` | Run headless; print the final state hash. `--player` takes a content ID (`polity.x`) and sets `header.player` (default none: every polity AI). `--ring`/`--autosave-every` take the §3.5 set |
| `replay --save <file>` | Replay from the save's start + input log; report match or the first diverging checkpoint |
| `batch --scenario <id> --runs <N> --seed-base <u64> --ticks <n> --metrics <list> [--at <ticks>] [--threads <t>] --out <file.json>` | N independent runs; per metric and per sampled tick: mean, sd, min, p5, p50, p95, max, count of runs that panicked or produced non-finite values |
| `export --save <file> [--tick <t>] --format json --out <file>` | Full world (or listed vars + breakdowns) as JSON |
| `explain --save <file> --var <key> [--tick <t>] [--change]` | Print a breakdown, or with `--change` the change breakdown |
| `bench --scenario <id> --ticks <n>` | Median and p95 ms per tick, per-stage medians, postcard size of one `World`, and the implied ring memory `(ring + 1) × size` (timing lives in the CLI, never in sim-core) |

Every command that loads content takes `--content <dir>` (default `content`, the §3.1 layout root; as built for `run`, #101); the ARC-060 CI step passes `--content crates/sim-core/tests/content`. `batch` and `bench` also take `--player`. `--player` is Core but not yet built (#116).

Batch uses `std::thread::scope`; each run is single-threaded; results are gathered by run index, so the summary is identical for any `--threads` [D].

### 3.10 Tauri stub

`app/src-tauri` exposes two commands: `sim_version() -> String` and `new_world_hash(seed: u64) -> String`. The front end is one HTML page that calls both and prints the results. Nothing else.

## 4. Requirements

Every row is Core except ARC-064 and ARC-072 (Full: the M8 slice, the `SYS-` acceptances and the G1/G2 bands pass without them; their §3 interfaces are fixed).

| ID | Requirement | Acceptance criterion (testable) | Trace | Tier |
|---|---|---|---|---|
| **Workspace** |||||
| ARC-001 | The repo SHALL be a Cargo workspace with `crates/sim-core`, `crates/cli`, and `app/src-tauri` (package `orchestra-app`, not a default member). | `cargo build` and `cargo test` (default members) pass on the pinned stable toolchain. | §7 | Core |
| ARC-002 | `sim-core` SHALL have no UI, async-runtime, or I/O-framework dependency. | CI step: `cargo tree -p sim-core -e normal` contains none of `tauri`, `wry`, `tokio`, `serde_json`, `clap`. | P-5 | Core |
| ARC-003 | Third-party dependencies SHALL be limited to the table in §3.1, with RNG crates pinned with `=` and `Cargo.lock` committed. | CI step compares `cargo tree -p sim-core --depth 1 -e normal` against an allowlist file and fails on any addition. | ADR-0004, ADR-0006 | Core |
| ARC-004 | `sim-core` SHALL NOT use `HashMap`/`HashSet`, `SystemTime`, `Instant`, thread-local/OS RNG, or `unsafe`. | `clippy.toml` `disallowed-types`/`disallowed-methods` lists them; `#![forbid(unsafe_code)]`; `cargo clippy -p sim-core -- -D warnings` passes; a CI `grep` finds no `allow(clippy::disallowed_` in `crates/sim-core/` (v1.5, §3.1 lint scope). | P-4, SYS-002 | Core |
| **State model** |||||
| ARC-010 | Polities SHALL be a single generic type with `kind` and `tier` fields; no polity, tech, region or name is hard-coded. | Test: loading the test setting creates polities only from data; a CI `grep` for every setting/content ID in `crates/*/src/` returns no matches. | P-6, P-7 | Core |
| ARC-011 | World truth SHALL be immutable after world generation. | Test: `blake3(postcard(world.truth()))` is identical at tick 0 and after a 120-tick run with stub subsystems. A `compile_fail` doc test shows no `&mut Truth` is reachable from `World`. | P-1, SYS-005 | Core |
| ARC-012 | Decide-stage code SHALL see only its polity's own state, its beliefs and public information. | `PolityView` has no accessor returning `&Truth`, another polity's detail block, or another polity's `military_power` or `orbital_assets` (`compile_fail` doc tests); `other(p)` returns `PublicAggregates` (v1.5, P-02-D2). | P-1, P-2 | Core |
| ARC-013 | `Belief` SHALL support 1–3 Gaussian components on a linear, log or logit scale, with moment-matched mean and σ; observations are in natural units with σ on the belief's scale. | Unit tests: (a) a single-component update matches the Kalman closed form within 1e-12; (b) a two-component belief observed near one mode shifts > 90% weight to that mode; (c) mean/σ of a mixture equal analytic moments within 1e-12; (d) 100 unbiased observations of a truth bring σ below 10% of its prior and the mean within 3σ of truth; (e) on a Log belief, 100 observations of truth × exp(N(0, 0.3)) bring the log-space mean within 3σ of ln(truth). | P-2, SYS-005 | Core |
| ARC-014 | All belief updates SHALL go through `Observation`s applied in stage I1. | Test: a stub subsystem's observations change `beliefs` only after I1; `World.beliefs` is private and its only writer is the `pub(crate)` `BeliefsWriter` used by I1 (`compile_fail` doc test for writing from outside the crate; grader check inside it). | P-2 | Core |
| ARC-015 | The region graph and the Sol node graph SHALL support neighbor queries and minimum-cost paths. | Test: on a 5-node fixture graph (Sol nodes: surface/orbit regimes of the test bodies), `shortest_path` returns the known optimum delta-v path and cost; adjacency lists are sorted. | ConOps §3 | Core |
| ARC-016 | `SubjectIdx` ranges SHALL be assigned in the fixed order of §3.2, and a polity may omit a range. | Tests: (a) the test setting's ranges are `eco.structural`, `rnd.tech`, `rnd.repeatable`, `wld.deposits`, `force.intel`, `dip.polity`, `dip.compliance` in that order, contiguous, with the §3.2 sizes, and identical across two worldgens with shuffled content files (the two `dip.*` ranges from the WS-06 increment on; until then the first five); (b) a macro polity's `BeliefBlock::get` returns `None` for every subject of a range marked "omit" and stores no slice for it; (c) `BeliefBlock` storage is private (only `get` and the I1 writer touch it). | P-2, WS-05 P-02a/b, WS-11 P-02h, WS-06 P-02-D1 | Core |
| **Pipeline** |||||
| ARC-020 | Each tick SHALL run stages D1, D2, R1–R5, R5b, R6, R6b, R7, I1, I2 in that order. | Test: stub subsystems append their stage name to an event list; the per-tick sequence equals the table in §3.3. | ConOps §2 | Core |
| ARC-021 | Within a stage, every subsystem SHALL read the stage-start state; blocks commit at stage end; each block has exactly one writer per stage. | Test: two stub subsystems in one stage each read the other's block; results are identical when their call order is swapped. Ownership holds because subsystem functions take `&World` (compile-enforced). | P-4 | Core |
| ARC-022 | Player (D1) and AI (D2) orders SHALL be validated the same way before application; invalid orders are rejected as events, never panics. | Test: an order for a dead polity, a past tick, and an out-of-range value each produce a rejection event and leave state unchanged, once as a player order (`ai: false`) and once emitted by a stub D2 (`ai: true`). | SYS-001, P-12 | Core |
| ARC-023 | All state `f64`s SHALL be finite after every stage in debug and test builds. | Test: a stub subsystem that writes NaN causes a panic naming the stage and block. | R-2, SYS-002 | Core |
| ARC-024 | Combat losses SHALL reach `force` and aggregates in the same tick, and only WS-11 functions write `force`. | Test: a stub combat function in R6 records the destruction of one stub unit in `engagements`; after R7 of the same tick the unit is gone from `force`; `explain_change(agg.military_power)` for that tick has a term for that unit equal to minus its strength (within 1e-9 relative); and the R6b removal event references the engagement record. Grader check: no WS-07 function returns a `ForceBlock`. | SYS-009, P-4 | Core |
| ARC-025 | I1 SHALL run post-observation hooks after all of the tick's observations, and hooks touch only their own ranges. | Test: a stub `rnd.repeatable` subject receives an observation and its line advances a level in the same tick; after I1 the subject equals the next level's prior (1e-12), not the observed posterior. A stub hook that writes a subject outside its own range panics in debug builds. | P-2, WS-05 RND-105 | Core |
| ARC-026 | Only WS-07 SHALL write `control`, only in R6b, and every change emits `RegionControlChanged`. | Test: a stub R6 engagement record carrying one `ControlChange` sets `control[r]` after R6b of the same tick and emits exactly one `RegionControlChanged` naming the engagement; swapping the R6b call order changes event order only, not any state hash. Grader check: no non-WS-07 function returns a `ControlState`. | SYS-004, P-4 | Core |
| ARC-027 | Every subsystem's warnings and reports SHALL be `Notification`s of a registered kind, carrying severity, subject, audience, tick, source and breakdown link (v1.5). | Tests: (a) `notify::KINDS` has no duplicate kind, and every kind's prefix is its owner tag, which is in `rng::TAGS`; (b) a stub subsystem raises every registered kind once, and each is in that tick's `World.notifications` with all fields set, `source` equal to the stub's tag, and either a `link` for which `explain` returns `Some` or a same-tick event; (c) emitting an unregistered kind panics in a debug build. | SYS-012, D-3 | Core |
| ARC-028 | The player SHALL be able to set each subsystem to `Manual`, `Advisor` or `Auto`; `Auto` runs the subsystem's AI policy on the player's `PolityView` in D2, and only `SetDelegation` is logged (v1.5). | Tests: (a) a 120-tick stub run whose input log is six `SetDelegation { Auto }` orders at tick 0 has player-polity orders from D2 (`ai: true`) every tick from tick 1, the saved log holds only those six orders, and `replay` matches every checkpoint; (b) a player order for an `Auto` subsystem is rejected with reason `"delegated"` and leaves state unchanged; (c) `SetDelegation` from a non-player polity is rejected; (d) on a world where subsystem s is `Auto`, `advise(world, s)` equals the orders D2 emits for s in the next `step`, and `advise` leaves `state_hash` unchanged. | SYS-011, P-12, SYS-002 | Core |
| ARC-029 | `History::advance` SHALL stop after the first tick that raises a selected or always-on notification visible to the player, or after the tick cap; the interrupt set never affects state (v1.5). | Test with a stub that raises kind K (Warning, player audience) at tick 5 and a Critical `Public` notification at tick 9: set {K} stops at 5 with K; set {} stops at 9; cap 3 stops at 3 with `Cap`; K with another polity's audience does not stop it. State hashes at every tick equal a plain `step` run. `cap` accepts exactly {1, 3, 6, 12, 24, 60}. | SYS-011, SYS-002 | Core |
| **RNG** |||||
| ARC-030 | All randomness SHALL come from `RngFactory::stream` or `WorldgenRng::stream`, as specified in §3.4. | Grader check plus ARC-004 lint; no other `SeedableRng` constructor in `sim-core` outside `rng.rs` (CI `grep`). | P-4, SYS-002 | Core |
| ARC-031 | RNG golden values SHALL be pinned. | Test `arc_031_rng_golden`: `ChaCha8Rng::seed_from_u64(42)` first three `u64`s = `12578764544318200737, 17529487244874322312, 7886285670807131020`; `LogNormal::new(0.0, 0.5)` first sample from seed 42 = `1.2699666231939588`; `stream(seed 42, tag "eco", entity 3, tick 0, purpose 0)` first `u64` = `16460933805651989612`, first `f64` after it = `0.9772430632731485`. [V: measured 2026-11-22, x86-64 Linux, the pinned versions] `WorldgenRng::new(42).stream({tag "rnd", id "tech.x.g1", purpose 0})` first `u64` = `3836930447119007349`, first `f64` after it = `0.22075548803030975`; the same key with tag `"gov"` gives first `u64` = `17605137790745200010`. [V: measured 2026-11-29, x86-64 Linux, the pinned versions; v1.4] The `u64` and uniform `f64` values must match exactly on every platform. The `LogNormal` value uses `exp`, so it must match exactly on x86-64 Linux (CI) and within 1e-12 relative elsewhere (e.g., the Windows dev machine). That still catches any sampler-algorithm change. | SYS-002 | Core |
| ARC-032 | Streams SHALL be independent of other subsystems' draw counts. | Test: adding a stub subsystem that draws 1,000 values in R2 leaves every other subsystem's outputs bit-identical. | P-4 | Core |
| ARC-033 | A stream key SHALL NOT be issued twice within a tick. | Test: requesting the same key twice in one tick panics in a debug build. | P-4 | Core |
| ARC-034 | World truth for an entity SHALL depend only on (seed, tag, content ID, purpose). | Test: adding an unrelated tech to the test content leaves every existing tech's sampled truth bit-identical; WS-03-stub and WS-04-stub truth drawn for the same polity ID at equal purpose differ. | P-1, SYS-005 | Core |
| ARC-035 | Every RNG tag SHALL be registered, and no worldgen key drawn twice. | Tests: (a) `TAGS` has no duplicate tag; (b) requesting a stream (tick or worldgen) with an unregistered tag panics in a debug build; (c) requesting the same `WorldgenKey` twice from one `WorldgenRng` panics in a debug build; (d) a full worldgen of the test setting completes without either panic. | P-4, SYS-002 | Core |
| **Explainability** |||||
| ARC-040 | Every displayed variable SHALL be a `Tracked` or `Lazy`, settable only with a `Breakdown`. | `Tracked.value` and `Lazy.value` are private; `compile_fail` doc test for direct assignment. | P-3, SYS-004 | Core |
| ARC-041 | Breakdown terms SHALL sum to the value. | Property test over every `VarKey` from `list_vars` after a 120-tick stub run (`Lazy` keys all captured in one replay of the final tick): `\|Σ terms − total\| ≤ 1e-9 · max(1, \|total\|)`. Unit tests for `sum`, `product`, `stock` with edge cases (factor = 1, base = 0, a single factor). | SYS-004 | Core |
| ARC-042 | `list_vars` SHALL list every `Tracked` and `Lazy` variable, and each one is explainable at the current tick. | Test: every `Tracked` key returns `Some` from `explain`; every `Lazy` key returns `Ok` from `explain_at(current tick)` without touching disk. | SYS-004 | Core |
| ARC-043 | `explain_at` SHALL return breakdowns for past ticks via the §3.5 resolution order. | Test with ring 12, autosave every 12, 3 kept, one user save at tick 2: after 60 ticks, `explain_at` for ticks 55 (ring), 30 (autosave), 5 (user save) and 1 (scenario start) each equal the breakdown captured live at that tick, bit-for-bit. | SYS-004, SYS-002 | Core |
| ARC-044 | `Lazy` breakdowns rebuilt on query SHALL equal what inline storage would have held. | Test: run ticks 0–24 with a stub force block of 300 units under a test-only feature that also stores every `Lazy` breakdown inline. For every unit variable at ticks 1, 12 and 24, `explain_at` equals the stored breakdown bit-for-bit and satisfies the ARC-041 sum tolerance. | SYS-004, SYS-009, P-3 | Core |
| ARC-045 | `explain_change` SHALL decompose a variable's change since the previous tick. | Unit test on hand-built breakdowns: matched, added and removed terms; `total` equals the value difference and terms sum to it within the ARC-041 tolerance. | SYS-004, P-3 | Core |
| ARC-046 | History settings SHALL be user-adjustable, bounded, and never affect simulation results. | Tests: (a) `ring` and `autosave_every` accept exactly {1, 2, 3, 6, 12, 18, 24} and reject other values; (b) state hashes at every tick are identical for ring = 1 and ring = 24; (c) after 100 ticks with autosave every 6, exactly 3 autosaves exist and no user save was removed. | SYS-002, SYS-004 | Core |
| **Content** |||||
| ARC-050 | Content SHALL deserialize into Rust types with unknown fields rejected. | Test: a fixture with a misspelled field fails, naming the file and field. | ADR-0001, P-6 | Core |
| ARC-051 | Validation SHALL report all errors in one pass (§3.6: parse errors, and every error in the files that parse). | Test: a fixture with 3 independent errors (dangling ref, duplicate ID, σ ≤ 0) reports exactly those 3. | P-6 | Core |
| ARC-052 | Setting and map SHALL be separate; a polity can be added with data only. | Test (SYS-007): copying the test setting and adding one polity file plus an ownership entry yields a world with N+1 polities and no code change. A map file mentioning a polity ID fails validation. | SYS-007, ADR-0003 | Core |
| ARC-053 | Content indices and the content hash SHALL be deterministic. | Test: shuffling file order and entries within files yields the same content hash (§3.6 canonical form) and the same dense indices. | P-4 | Core |
| ARC-054 | The scenario start date SHALL come from content, and sim code SHALL contain no calendar year (v1.5). | Tests: (a) a second test scenario on the same setting starting 1980-01 loads and runs one tick, after which `header.date()` = 1980-02; (b) CI `ci/arc_054_no_literal_year.sh`: no integer literal in 1800–2199 on a non-comment line of `crates/sim-core/src/` or `crates/cli/src/` outside `#[cfg(test)]` code, unless the line ends with `// arc-054: not a year` (ARC-010 style). | SYS-007, D-11 | Core |
| **Save / replay** |||||
| ARC-060 | Two runs with the same seed, scenario and input log SHALL produce identical state hashes at every tick. | Test: 2 × 120-tick runs with stub subsystems and a scripted input log; hashes equal every tick. CI also runs `orchestra run` twice and compares output. | SYS-002 | Core |
| ARC-061 | Save → load → continue SHALL equal an uninterrupted run. | Test: run 60, save, load, run 60 more; final hash equals a straight 120-tick run. | SYS-002 | Core |
| ARC-062 | Saves SHALL carry a versioned header and be rejected on mismatch. | Tests: wrong magic, wrong format version and wrong content hash each give a specific error. The fixture test fails if serialized types change without a version bump; the fixture world uses no transcendental functions, so it is byte-identical on every platform. A save whose `platform` differs loads successfully. | SYS-002 | Core |
| ARC-063 | Replay SHALL detect divergence. | Test: a log with a deliberately corrupted checkpoint reports that checkpoint's tick. | SYS-002 | Core |
| ARC-064 | Disk saves SHOULD be compressed with `Codec::Lz4`, with the header uncompressed and the state hash on uncompressed bytes (v1.5). | Tests: a `Codec::Lz4` save loads to a `World` whose `state_hash` equals the in-memory one; magic, format and content-hash errors are reported without decompressing; on the ARC-090 scenario the compressed save is smaller than the `Codec::None` save, and `bench` prints the ratio. | D-10 | Full |
| **CLI** |||||
| ARC-070 | `orchestra run` and `validate` SHALL work as in §3.9, including `--content` and `--player`. | Integration test via `std::process::Command` on the test scenario, with and without `--player`. | SYS-003 | Core |
| ARC-071 | `orchestra batch` SHALL emit the summary statistics of §3.9 as JSON, independent of thread count. | Test: `--runs 8` with `--threads 1` and `--threads 4` produce byte-identical JSON; mean/sd for a stub metric with known distribution match analytic values within 3 standard errors. | SYS-003 | Core |
| ARC-072 | `export` SHOULD write valid JSON of the world or of selected variables with breakdowns. | Test: the output parses with `serde_json` and round-trips the selected values exactly. | SYS-003, P-5 | Full |
| **Tiers** |||||
| ARC-080 | Every polity SHALL expose `Aggregates` regardless of tier. | Test: after each tick, every alive polity has finite `gdp`, `population`, `military_power` and `orbital_assets` with breakdowns. | P-7, SYS-006 | Core |
| ARC-081 | A tier switch SHALL conserve aggregates. | Test: promote then demote a stub polity with stub units in at least two orbit regimes; each conserved quantity (including `orbital_assets`) is within 1e-6 relative of its pre-switch value at both steps. | SYS-006 | Core |
| ARC-082 | Tier switches SHALL happen only in R7 and only by order. | Test: a `SetTier` order issued in D1 changes `tier` only after R7 of the same tick; no other stage changes `tier`. | SYS-006 | Core |
| ARC-083 | A macro polity's `force` block SHALL be promotable and demotable alone, in R7, conserving each domain potential. | Test: a stub contact list names one macro polity with P = (100, 50, 30, 0, 10); after R7 its `force` detail is `Some`, `tier` is still `Macro`, every other block's postcard bytes are unchanged, and each I_d is within 1e-6 relative; clearing the contact list demotes it with the same tolerance. No other stage changes `force` detail presence. | SYS-006, WS-07 §4.10.1 | Core |
| ARC-084 | A polity absorbed this tick SHALL be dead from R7 on: `alive = false`, detail dropped, ID slot kept, no further change (v1.5). | Test: a stub `dip.absorbed = [(y, x)]` at tick t: after R7 of t, `alive` is false and every detail `Option` of y is `None`; at t+1 an order from y is rejected as a player order and as an AI order; y's blocks' postcard bytes are unchanged over the next 12 ticks; `polities.len()` is unchanged. | WS-06 P-02-D3, DIP-069, P-4 | Core |
| **Performance** |||||
| ARC-090 | Pipeline overhead (stubs that touch every tracked variable) SHALL be ≤ 5 ms/tick at Core scale, and one `World` snapshot ≤ 16 MB. | `orchestra bench` on a synthetic scenario (v1.5, P-02-R1: 1 player + 3 high + 51 macro = 55 polities, 132 regions, the Sol node graph (≤ 70 nodes, ≤ 129 deposits), 300 techs, ~300 stub tracked units per high-fidelity polity with ~8 `Lazy` variables each, ~1,300 polity-level `Tracked` vars), release build: median ≤ 5 ms on the reference machine (§5); CI threshold 10 ms. `bench` also reports the postcard size of one `World`, which must be ≤ 16 MB in both this peacetime scenario and a wartime variant with 4 force-promoted macro polities (~300 stub units each) and ~70 stub engagement records per tick (P-11-A1). | SYS-008 | Core |
| ARC-091 | Per-subsystem budgets SHALL sum to the SYS-008 total. | Budget table (§5) is in this spec; each WS spec states its own budget; `bench` prints per-stage medians. | SYS-008 | Core |
| **Tauri stub** |||||
| ARC-100 | The Tauri app SHALL build and call sim-core. | Manual check on the dev machine: the window shows the version and a world hash that matches `orchestra run --ticks 0 --seed <same>`. | ADR-0002 | Core |

## 5. Performance budget (SYS-008) [D]

Target: median ≤ 100 ms per tick, release build, at the Core polity counts (v1.5, P-02-R1; ConOps SYS-008): 1 player + 3 high-fidelity AI + macro polities to 55 in total. The Full configuration (up to 6 high-fidelity polities including the player, WS-06 OQ-D4) SHOULD meet the same target; `bench` reports it for information only.

**Reference machine (OQ-A3):** Lenovo Legion 5 laptop (older generation), AMD Ryzen 7 5800H (8 cores), 16 GB DDR4-3200, Windows 11 Home. A single run is single-threaded, so per-core speed is what counts; the extra cores serve `batch`. Bench on mains power in the laptop's performance power mode, so results are repeatable. CI (Linux, shared runners) uses the looser CI thresholds; the reference-machine number is the one SYS-008 is judged on.

| Stage / owner | Budget (ms) |
|---|---|
| Pipeline overhead, RNG, commits, finiteness checks (WS-02) | 5 |
| R2–R4 Economy, finance, demographics (WS-03) | 20 |
| R5 Politics (WS-04) | 10 |
| R3 R&D, design, industry (WS-05) | 15 |
| D2 AI (all owners' policies, incl. the player's delegated subsystems) + R6 diplomacy (WS-06; split in WS-06 §4.13) | 20 |
| R6 combat, R6b control (WS-07) | 10 |
| R2 resources, R5b/R6b space (WS-08) | 5 |
| R5b forces, R6b losses (WS-11) | 5 |
| I1 Observe and hooks, I2 Report, R7 Tier and force-only promotion | 5 |
| Margin | 5 |

Memory budget [D]: ≤ 16 MB per `World` snapshot, measured as postcard size (v1.5, P-02-R1, D-10; was 8 MB). Ring memory is `(ring + 1) × snapshot`: ≤ 208 MB at the default of 12 and ≤ 400 MB at the maximum of 24, both small next to 16 GB. If a WS pushes the snapshot past 16 MB, move its bulk state to `Lazy` or share unchanged data between snapshots before raising the budget. Disk saves are compressed (ARC-064, Full); the in-memory ring is not.

Snapshot mix (v1.5, 55 polities, 4 high-fidelity: player + 3) [D unless tagged; per-subject ~80 B as since v1.0]:

| Item | Peacetime | Wartime worst case | Source |
|---|---|---|---|
| Beliefs, allocation | 4.5 MB | 4.5 MB | §5 allocation (v1.5; was 3.6 MB) |
| · of which `eco.structural` | ≈ 1.45 MB | | 55 observers × 55 polities × 6 × ~80 B [V: computed]; WS-03 P-03-R2's figure |
| · of which `rnd.tech` + `rnd.repeatable` | ≈ 0.33 MB | | WS-05 P-02c (0.49 MB at 6 observers) × 4/6, + P-02b (≈ 4 KB) |
| · of which `wld.deposits` | ≈ 0.84 MB | | WS-08b §4.12 (0.72 MB at 47 observers) × 55/47 |
| · of which `force.intel` | ≈ 0.11 MB | | 4 × 55 × 6 × ~80 B (WS-11 P-02h) |
| · of which `dip.polity` + `dip.compliance` | ≈ 0.09 MB | | 4 × 55 × 5 × ~80 B (WS-06 P-02-D1, §3.6) |
| · unassigned reserve (WS-04, latent-colony beliefs, Full 6-HF config ≈ +0.25 MB) | ≈ 1.7 MB | | remainder |
| Polity-level breakdowns | ≈ 0.31 MB | ≈ 0.31 MB | D2 method: (4 × 200 + 51 × 10) scalars × 6 terms × ~40 B |
| `force` | ≈ 1.3 MB | ≈ 2.7 MB | WS-11 FRC-141 (2.0 MB at 6 polities) × 4/6; wartime + 4 force-promoted polities × 300 units, scaled linearly |
| `dip` | ≈ 0.13 MB | ≈ 0.13 MB | WS-06 §3.2 (0.10 MB at 47) rescaled: n² pair rows ≈ 51 kB, `macro_est` ≈ 22 kB, treaties, wars, crises, strategies ≈ 55 kB |
| `resources` + `space` | ≈ 0.20 MB | ≈ 0.20 MB | WS-08b §4.12 with POAM #95 (+24 kB) |
| `engagements` | ≈ 0 | ≤ 0.3 MB | WS-07 CBT-093 |
| `control` | < 0.5 kB | < 0.5 kB | WS-07 CBT-093 |
| **Total** | **≈ 6.5 MB** | **≈ 8.1 MB** | within 16 MB |

Headroom is ≈ 7.9 MB in the wartime case even with the belief allocation fully used. ARC-090's wartime variant measures it. The ≤ 55 count is an upper bound: latent colonial polities that are not yet independent may hold lazily initialized beliefs (WS-03 P-03-R2), which only lowers the figures.

Tick-time recheck (v1.5): the Core counts (4 high-fidelity polities, 51 macro) cost less than the v1.4 bench (6 high-fidelity, 40 macro), since high-fidelity work dominates every row; no budget row changes. Notifications, delegation and polity death add no stage: the player's `Auto` subsystems cost one high-fidelity AI polity's policies in D2, inside WS-06's 20 ms (WS-06 §4.13 assumed 5 high-fidelity AI polities; Core has 3 plus the player). Risk carried from v1.4: force-only promotion adds up to 1,200 units to WS-11's 1,200 Core units (+100%); P-11-A1 asks WS-11 to bench that case, and the 5 ms margin absorbs an overrun until then. WS-07 already includes promoted units in CBT-092.

## 6. Content/data

The schemas themselves belong to each WS. WS-02 fixes only these:

- `content/scenarios/<id>.ron`: `Scenario { id, map: String, setting: String, start: (year, month), end: (year, month), overrides: [...] }`. `start` is the only source of the calendar (copied to `header.start`, ARC-054); 1955 is the only Core start (D-11), later starts are Full content.
- Optional and required files (as built, M4d, #117(h)): `start.ron` and `bodies.ron` are required; status, claims, subjects, alliances, region names, deposit start, gen rules, surveys, space files, resource kinds and size classes may be absent (empty).
- `content/maps/earth/regions.ron`: `[Region { id, name, lat, lon, terrain, ... }]`, `edges.ron`: `[(from_id, to_id, RegionEdge { kind, cost, chokepoint })]` (`chokepoint` optional, default empty; added in v1.1 per WS-08a OQ-W2)
- `content/settings/<setting>/polities/*.ron` (one per polity), `ownership.ron`: `[(region_id, polity_id)]`, `start.ron`: start values keyed by polity ID
- `content/maps/sol/bodies.ron`, `transfers.ron`, `gen_rules.ron`: template bodies with their nodes, override/Lagrange edges, and hypothetical-body rules; WS-08b defines the seeded variant
- `content/core/resources/{kinds, size_classes, body_deposits, surveys}.ron` and `content/maps/earth/resources.ron`: resource kinds and deposits (WS-08b §3.1); `content/settings/<setting>/deposit_start.ron` (WS-08a)
- `crates/sim-core/tests/content/`: a minimal test setting (3 polities, 6 regions, 4 bodies, 5 techs) used by every ARC test. The 4 bodies are a star, a planet, a moon of that planet, and a small body (v1.2, P-02f; WS-08b WLD-063/066). It has two scenarios on the same setting: the default and one starting 1980-01 (v1.5, ARC-054)

## 7. Verification

- Unit and integration tests named `arc_NNN_*`, one or more per requirement.
- Stub subsystems in `sim-core/src/stubs.rs` (test feature only): each writes one `Tracked` per polity per stage with a random-walk breakdown. They exercise the pipeline, RNG, breakdowns, tiers and hashing before any real model exists.
- CI: `fmt --check`, `clippy -D warnings`, `test`, the ARC-002/003 dependency checks, the ARC-004 and ARC-054 `grep` checks, the ARC-060 double-run hash comparison, and `bench` against the ARC-090 CI threshold.
- Stubs also raise one notification of a stub kind per stage and run a stub `AiPolicy` per `Subsystem`, so ARC-027–029 run before the real subsystems exist.
- Determinism scope (OQ-A1 closed: no): bit-identical results are guaranteed for the same target triple and the same build. `f64` transcendental functions (`ln`, `exp`, `powf`) come from the platform math library and may differ across platforms [R], and `rand_distr` uses them. Development is on Windows and CI is on Linux, so every determinism test compares runs *on the same platform*. Tests never compare a Windows result to a Linux golden value, except for the platform-independent cases ARC-031 lists.

## 8. Open questions

| ID | Question | Default if unanswered |
|---|---|---|
| OQ-A1 | Is cross-platform determinism needed (e.g., shared saves between Windows and Linux, or MP lockstep)? If yes: route all transcendental functions through the `libm` crate and replace `rand_distr` samplers with in-house ones. | **Closed (2026-11-25): no.** Same-platform only; §7 and ARC-031/062 adjusted for Windows dev + Linux CI |
| OQ-A2 | Is the 12-tick ring and 12-tick autosave interval right for "why did X change?" UX (WS-09)? | **Closed:** both are user settings from {1, 2, 3, 6, 12, 18, 24}, default 12; keep the newest 3 autosaves; user saves persist (§3.5, ARC-046) |
| OQ-A3 | Reference hardware for SYS-008. | **Closed:** Ryzen 7 5800H, 16 GB DDR4-3200, Windows 11 (§5) |
| OQ-A4 | Should `Aggregates` include government debt and treasury from the start, so WS-06 AI can compare fiscal strength across tiers? | **Closed:** wait. The WS-03 spec must add debt and treasury to `Aggregates` |
| OQ-A5 | ConOps §7 says the architecture is to be confirmed in an ADR during WS-02. ADR-0004 does that; ConOps §7 should cite it and drop "provisional". | **Closed:** ConOps §7 edited in this PR, effective when the PR is approved |
| OQ-A6 | Unit-level state (~1,800 units × readiness/strength/experience) would multiply the D2 inline-breakdown estimate several-fold and push the snapshot ring past 64 MB. Should unit-level variables store plain values and build breakdowns on query (stock form: the previous snapshot's value + this tick's flows), keeping inline breakdowns for polity-level aggregates only? | **Closed: yes**, via the `Lazy` type with capture replay (§3.5), with ARC-044 proving equivalence to inline storage. D2, ADR-0007, §5 and ARC-090 updated. Unit rollups (`military_power`) stay `Tracked`; "why did it change?" uses `explain_change` (ARC-045) |
| OQ-A7 | ConOps OQ-11: which notification kinds are always on for interrupts, and the default advance tick cap? | **Answered (v1.5) [D]:** every `Critical` notification visible to the player is always on; cap default 12 ticks from {1, 3, 6, 12, 24, 60} (§3.3). Owners choose which kinds are `Critical`; WS-09 may change the defaults. ConOps OQ-11 closure proposed as P-CON-A1 |

## 9. Proposals

### 9.1 Inbound proposals answered (v1.5)

| ID | From | Decision | Where |
|---|---|---|---|
| P-02-R1 | WS-01 | Accepted: snapshot 16 MB; §5 table at 55 polities, 4 high-fidelity; ARC-090 bench at Core counts plus the P-11-A1 wartime variant | §5, ARC-090 |
| P-02-R2 | WS-01 | Accepted with changes: `lz4_flex` 0.14 (no default features) chosen; `codec` header field is Core shape, compression itself Full (ARC-064), because the M8 slice and every `SYS-` acceptance pass without it | §3.1, §3.7, ARC-064 |
| P-02-R3 | WS-01 | Accepted with changes: `SetDelegation` as proposed (logged; D2 runs `Auto` subsystems on the player's `PolityView`); Advisor is a pure `advise` query; the interrupt set is a session setting, not an `OrderKind`, since an unlogged order must not change `World` and one that doesn't isn't an order. OQ-11 answered (OQ-A7) | §3.2, §3.3, ARC-028, ARC-029 |
| P-02-R4 | WS-01 | Accepted with one added field: `audience` (Public or one polity), so a warning never leaks another polity's private state (P-2). "Scripted events" removed from R2 (also the stale "WS-08 events", WS-01 §6.1) | §3.3, ARC-027 |
| P-02-R5 | WS-01 | Accepted: `header.start` from content, `header.date()` the only calendar; ARC-054 with a 1980 test scenario and a CI year check | §3.2, §6, ARC-054 |
| P-02-D1 | WS-06 | Accepted: `dip` block, `TreatyId`/`CrisisId`, WS-06 orders and events, ranges `dip.polity`/`dip.compliance`, D2 with `AI_POLICIES`, `DipView`, budget split; memory restated at 55 polities | §3.2, §3.3, §3.8, §5, ARC-016 |
| P-02-D2 | WS-06 | Accepted: `PolityView::other` returns `PublicAggregates` (POAM #105) | §3.8, ARC-012 |
| P-02-D3 | WS-06 | Accepted: polity death in R7 | §3.2, §3.3, ARC-084 |
| P-02a | WS-05 | Already applied in v1.3 (ledger was stale) | §3.2 |
| P-07b | WS-11 | WS-02 part needs no change: the `EngagementRecord` schema is WS-07 §3.4's (§3.2 refers to it); as built it holds M4b stub fields until WS-07/WS-11 replace them (#117(b)) | §3.2 |

POAM #100: WS-05 v0.4.2 and WS-11 v0.4 were approved with P-02b, P-02c, P-02h and P-02i as v1.4 applied them (sizes, order, memory figures, IDs and events checked against WS-05 §8 and WS-11 §8), so no new P-02 row is needed.

### 9.2 Proposals to other specs

| ID | Target | Change | Why | Status |
|---|---|---|---|---|
| P-03-A1 | WS-03 §3.11 (truth) | Read `worldgen_stream(seed, polity_id, purpose)` as `WorldgenRng::stream({tag: "eco", id: polity_id, purpose})` | §3.4 tag namespace (#79) | proposed (v1.4); in #98, #123 |
| P-04-A1 | WS-04 (truth draws) | Same, with tag `"gov"` | §3.4 (#79) | proposed (v1.4); in #98, #124 |
| P-05-A1 | WS-05 §4.1.2, §4.11 | Same, with tag `"rnd"` | §3.4 (#79) | proposed (v1.4); in #98, #125 |
| P-08b-A1 | WS-08b §4.2 G-2/G-3/G-8, §4.8, §4.11 | Same, with tag `"wld"`. The public start observation per deposit (`P_PUBLIC`) is drawn once and copied to every polity, never re-drawn, so the ARC-035 duplicate check passes | §3.4 (#79), ARC-035 | proposed (v1.4); in #98, #129 |
| P-11-A1 | WS-11 FRC-141 | Extend the bench to the wartime variant (4 force-promoted macro polities × ~300 units): R5b + R6b ≤ 5 ms and `force` ≤ 3.3 MB. v1.5: at Core counts the expected `force` is ≈ 2.7 MB, so 3.3 MB stays a safe cap | §5 recheck | proposed (v1.4); in #99, #130 |
| P-06-A1 | WS-06 §3.7 | `ai::decide` takes the set of subsystems to run (`SubsystemSet`): all six for an AI polity (`dip` only for macro), the player's `Auto` set in D2, and one subsystem for `advise`; the player's `Strategy` is computed from the player's beliefs whenever the player has any non-`Manual` subsystem (D-18(f)) | §3.3 delegation (P-02-R3) | proposed (v1.5); in #126 |
| P-CON-A1 | ConOps §11 | Close OQ-11 with WS-02 OQ-A7: always-on = every `Critical` notification visible to the player; cap default 12 ticks, set {1, 3, 6, 12, 24, 60} | P-02-R3 | proposed (v1.5); in #137 |
