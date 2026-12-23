# WS-02 — Architecture & Data Model
Status: **Approved v1.7** (Sean, 2026-12-22, #496; PR #108, with two edits he asked for: player-tier rule, §3.10 signature; §3.7 `InputLog` edit approved the same day, #521, PR #111) · Approved v1.6 (2026-12-07, Sean, #280; PR #91) · v1.5 2026-11-30; v1.4 2026-11-29; v1.3, v1.2, v1.1 2026-11-27, v1.0 2026-11-25) · Parent: ConOps §2, §5 (P-11, P-12), §7, SYS-002, SYS-003, SYS-004, SYS-006, SYS-007, SYS-008, SYS-009, SYS-011, SYS-012 · Last updated: 2026-12-22
Tiering: Core 61 SHALL · Full 2 SHOULD · annex: none (v1.7: one new Core row, ARC-073; kind index 107 kinds, 103 Core · 4 Full)

Tags: **[V]** verified (source or measurement given) · **[R]** recalled, not checked · **[D]** design choice.
Decisions are recorded in ADR-0004 to ADR-0009. This spec is the contract that WS-03 to WS-09 code against.

**v1.7 changes (response cycle 2026-12, owner revision #495, IDs 495–499; light re-approval #496 lists only these):** **New row:** ARC-073 (`orchestra play`, Core). **Changed rows:** ARC-071 (`gate` joins the thread-independence rule), ARC-082 (the player's tier is fixed, §3.8; added 2026-12-22), ARC-090 (bench bounds). **Checked, no text change:** ARC-016, 027, 028, 029 (§9.1). **Counts:** requirement rows Core 61 · Full 2 (was 60 · 2); kind index 107 kinds, 103 Core · 4 Full (was 99; 96 · 3), `wld` 7 → 9 and `rnd` 23 → 29. **Applied:** P-02-S3 (bench 68 / 89 / 1,934 / 182; `wld.deposits` ≈ 1.24 MB; §5 re-totalled to ≈ 8.15 / 9.85 MB, 16 MB holds), P-02-K2 (two `wld.*` kinds; `SetStockpileTarget` is `Spc`, in the new §3.3 order index), P-02-T2 (six `rnd.*` kinds, 5 Core · 1 Full), P-02-V1 (`orchestra gate`, Core per WS-10, cli only), P-02-R7 (`orchestra play`, accepted with change: `--player` required, a note stream beside the `Recorder`, one more save section). **Rejected:** P-02-S4 (not needed: the snapshot keeps ≥ 5.3 MB of headroom under every reading in §5; reopen trigger in §9.1). **Format:** the `NoteLog` save section rides the one format bump (§3.7, POAM #501). **Not registered here:** the crewed `spc.*` kinds (D-19), reserved for POAM #430–#439 after WS-08b's crewed revision (#356). Outbound: P-05-A3, P-09-A2 (§9.2).

**v1.6 changes (response cycle 2026-12, wave 2; approved by Sean 2026-12-07, #280, with the four design calls as drafted):** P-02-R6 (D-17a): Core is player + 5 high-fidelity AI, so the 6-HF case is the SYS-008 gate; §5 and ARC-090 restated at 6 HF with the v1.6 additions (still ≤ 100 ms, snapshot ≈ 8.1 / 9.8 MB of 16). Notification kinds (P-02-T1, G1, G3, F1, C3, K1, S2, D4(d)): registered by each owner's increment; §3.3 gains one index table (99 kinds, 8 prefixes) and a `deadline` flag, so the always-on rule covers WS-06's decisions that the player's silence settles. P-02-D4 (as amended in WS-06 v0.4): `SubsystemSet`, `advise` returns `ai::advise` (purpose ADVISE), `SetRebelSupport`; P-02-D5 (`DipView` hides others' rebel ops and sightings); `dip.compliance` corrected to 3 subjects. P-02-E1: `PolityView::econ()`, `own()`/`other()` read `gdp_official`. P-02-U1 (this tick's observations kept), U2 + G2 (`TickReport`, `validate_orders` returning `GatePreview`), U3 (`Recorder`, outside `World` and the hash), U4 (front-end allowlist), U5 (`Stop::EndOfRun`, `header.end`). P-02-W3 (UI-only files outside the content hash), P-02-W4 (accepted with change: an `AiHigh` scenario override instead of a CLI flag, so replay needs no new header field). P-02-F1 (`SetRoe`, `ForcesAbsorbed`, `BaseInactive`, R5b reads `dip.absorbed`), P-02-F2 and P-02-S1 (text). New Core rows ARC-005, 017, 055, 056, 110, 111, 112; changed ARC-012, 016, 027, 028, 029, 090. Outbound P-05-A2, P-06-A2, P-08a-A1, P-09-A1, P-11-A2 (§9.2).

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
content/gates/          gate plans (v1.7, P-02-V1; WS-10 §6), read by `orchestra gate` only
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

**Front-end allowlist (v1.6, P-02-U4; ARC-005).** The `app/` front end (WS-09) may use only these packages and assets; `app/package.json` pins exact versions:

| Package or asset | Version | License | Scope | Why |
|---|---|---|---|---|
| `milsymbol` | 3.0.x [V 3.0.6, npm registry 2026-12-07] | MIT [V: npm] | runtime | APP-6 unit symbols (WS-09 §4.7; Sean S10) |
| `@playwright/test` | 1.65.x [V 1.65.2, npm registry 2026-12-07] | Apache-2.0 [V: npm] | dev only (`devDependencies`) | Headless front-end tests against a mock IPC (WS-09 D12) |
| Liberation Serif, Courier Prime, IBM Plex Mono, VT323 | as bundled | SIL OFL 1.1 [V: WS-09 §2.2 license table] | bundled font files under `app/` | WS-09 D7 typography; no network font loading |

`cli` adds `clap` (derive) 4.6.x [V 4.6.9] and `serde_json` 1.0.x [V 1.0.154]. From v1.7 (P-02-V1) `cli` also lists `ron` and `serde` as direct dependencies, at the versions in the table above, to read the `orchestra gate` plan files (§3.9, §6): no new crate and no new version enters `Cargo.lock`, and `sim-core`'s tree, which ARC-002 and ARC-003 check, is unchanged. `orchestra play` (P-02-R7) adds no dependency: it reads orders as `serde_json` text. Graph search (delta-v shortest path) uses `std::collections::BinaryHeap`; no `petgraph` [D]. Errors are a hand-written enum; no `thiserror`/`anyhow` in sim-core [D].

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
    pub end: YearMonth,                   // last month played, copied from `Scenario.end` (v1.6, P-02-U5, §3.3)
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
    pub force: Vec<ForceBlock>,           // WS-11 (stub in M4): units, groupings, manpower, munitions, bases,
                                          // contact logs (high-fidelity polities; v1.6, P-02-F2)
    pub resources: ResourceState,         // world-level, WS-08c (v1.2, P-02b; v1.6, P-02-S1): prices, deposits, rents,
                                          // surveys, body discoveries; written in R1 (order fields) and R2
    pub space: SpaceState,                // world-level, WS-08b (v1.2, P-02b): positions, Δv, missions, facilities, debris, orbital assets
    pub engagements: Vec<EngagementRecord>, // WS-07, this tick only; schema: WS-07 §3.4 (v1.4, P-02-C1)
    pub control: ControlState,            // world-level, WS-07 (v1.4, P-02-C1): military occupation per region, WS-07 §3.5
    pub dip: DipState,                    // world-level, WS-06 (v1.5, P-02-D1): relations, runtime ownership, treaties,
                                          // crises, wars, strategies; written in R1 and R6; schema WS-06 §3.2
    beliefs: Vec<BeliefBlock>,            // per polity; private: read via `World::beliefs(p)`, written only by the
                                          // pub(crate) I1 writer (ARC-014; v1.4, POAM #48)
    pub events: Vec<Event>,               // this tick only
    pub notifications: Vec<Notification>, // this tick only (v1.5, P-02-R4, §3.3)
    pub observations: Vec<Observation>,   // this tick's observations as I1 applied them, in push order (v1.6, P-02-U1)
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
| 4 | `wld.deposits` | WS-08c (v1.6, P-02-S1) | 1+ per deposit | hold it |
| 5 | `force.intel` | WS-11 | 6 per polity, every polity observed (potential Land/Sea/Air/Space, warheads, second strike; Log scale on value + 1) | omit |
| 6 | `dip.polity` | WS-06 | 3 per polity (legitimacy L, unrest R: Logit; net support Σ: Linear) | omit |
| 7 | `dip.compliance` | WS-06 | 3 per polity (Strategic, Presence obligation violated, supporting rebels (`Subversion`); binary mixture, WS-05 §4.2.3; 3 since WS-06 v0.3, corrected in v1.6) | omit |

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

**Kept observations (v1.6, P-02-U1, accepted with one change).** After applying them, I1 moves the tick's list into `World.observations` (I1 is its only writer; the next tick replaces it, like `events`). The ring therefore holds 12 ticks of "evidence on file" for a belief annex (WS-09 UI-034), and older ticks come back by replay like any other state. Change: `Observation` gets no `tick` field, since the snapshot that holds the list dates it (snapshot n holds tick n − 1's observations, §3.5 convention). Every polity's observations are in the list; a reader shows a polity only its own (`polity == viewer`), and `PolityView` does not expose the list (P-2). ≈ 3,000 per tick at 6 high-fidelity observers × ~48 B ≈ 0.15 MB per snapshot [D: WS-09's estimate rescaled].

**I1 post-observation hooks (v1.4, P-02b).** After every observation of the tick is applied, I1 runs a fixed, hand-written list of hooks, each `fn(world: &World, beliefs: &mut BeliefsWriter, ctx: &mut TickCtx)`. A hook sees this tick's post-observation beliefs and the I1 stage-start state of everything else, and may only re-bind or re-initialize subjects in its own ranges. The MVP list has one entry: WS-05's repeatable re-bind (a line whose level advanced this tick gets its subject reset to the next level's prior). Hooks are part of the single I1 writer, so the one-writer rule holds. `BeliefsWriter` is the `pub(crate)` handle that I1 uses for both steps. As built (M4d, #117(d)): I1 takes the beliefs out of `World` while the hooks run, so `world.beliefs(p)` is empty inside a hook; a hook reads this tick's post-observation beliefs through its `BeliefsWriter`.

### 3.3 Tick pipeline

Stages run in this fixed order every tick [D]:

| Stage | Purpose | Owners (writers) | Reads |
|---|---|---|---|
| D1 Orders | Take player orders for this tick from the input log/UI; validate | `orders` queue | all |
| D2 AiDecide | AI polities emit orders (WS-06 `ai::decide`, `AI_POLICIES`); the player's delegated (Auto) subsystems emit orders the same way (v1.5, P-02-R3) | `orders` queue | `PolityView` only (ARC-012) |
| R1 ApplyOrders | Route each validated order to the owning subsystem's `apply_order`; rejected orders become events; `SetDelegation` writes `header.delegation` | each block, for its own orders; `dip` (WS-06); `header.delegation` (WS-02) | all |
| R2 Exogenous | Shocks and regime switches (WS-03); commodity prices, deposit production, rents, surveys, discoveries (WS-08c; v1.6, P-02-S1). No scripted events (D-3, v1.5) | `econ` shock state (WS-03), `resources` (WS-08c) | stage-start |
| R3 Production | Output, industry learning, R&D project progress | `econ` (production part), `rnd` | stage-start |
| R4 Finance | Tax revenue, budget, bonds, monetary, demographics | `econ` (finance part) | R3 results |
| R5 Politics | Factions, stability, reform | `gov` | R4 results |
| R5b Forces | Absorbed polities' forces first (WS-11 §4.8.4), then readiness and upkeep, mobilization and manpower draw, unit deliveries and lifecycle, deployments (WS-11); space movement, launches, logistics, facility supply, orbital-asset refresh (WS-08b) | `force` (WS-11), `space` (WS-08b) | R5 results, incl. this tick's `dip.absorbed` as R1 wrote it (v1.6, P-02-F1) |
| R6 External | Diplomacy, treaties, engagements (WS-06/07). Combat reads `force` and `space` and writes `engagements`; it never writes `force` or `space`. WS-08b and WS-08c have no R6 function. | `dip` (WS-06), `engagements` (WS-07) | R5b results |
| R6b Losses | Apply `engagements` to `force`: casualties, destroyed units, munitions drawdown, captured bases (WS-11); to `space`: Δv spent, facilities damaged, debris added, dead units' positions dropped (WS-08b); to `control`: region occupation changes (WS-07 `cbt::apply_control`, called last) | `force` (WS-11), `space` (WS-08b), `control` (WS-07) | R6 results |
| R7 Tier | Refresh `Polity.agg` from detail; polity death from `dip.absorbed` (§3.2); execute tier switches, and force-only promotion and demotion from WS-07's contact list (§3.8) | `polities[].agg`, `alive`, `tier`, detail `Option`s | R6b results |
| I1 Observe | Apply all `Observation`s to `beliefs`, then run the post-observation hooks (§3.2); keep the applied list (v1.6, P-02-U1) | `beliefs`, `observations` | all |
| I2 Report | Finalize events and notifications | `events`, `notifications` | all |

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

// v1.6 (P-02-U2, P-02-G2): what the player's tick did, and a pure preview of a draft tray.
pub struct TickReport {
    pub tick: Tick,                          // the tick that ran
    pub delegated: Vec<(Order, Gate)>,       // orders D2 emitted for the player's Auto subsystems, with their R1 gate
    pub gates: Vec<(Order, Gate)>,           // the player's own (D1) orders that reached R1, with their gate
    pub rejected: Vec<(Order, Rejection)>,   // the player polity's orders rejected this tick (D1, D2 or an owner's R1 check)
}
pub struct Rejection { pub reason: Cow<'static, str> }   // the `OrderRejected` event's reason (ARC-022)
pub fn validate_orders(world: &World, orders: &[Order]) -> Vec<Result<GatePreview, Rejection>>;
// `Gate`, `BlockReason`, `GatePreview` and `gate_preview` are WS-04's (WS-04 §3.4), re-exported by sim-core.
```

**Tick report and order preview (v1.6, P-02-U2, P-02-G2).**
- `TickReport` is empty when `header.player` is `None`. Its gates are `gov::gate_orders` on the R1 stage-start state and the tick's queue (D1 orders, then D2's), the call every owner makes in R1, so they equal what was applied (WS-04 GOV-064). `rejected` comes from the tick's `OrderRejected` events whose polity is the player. Before the WS-04 increment the stub gate is `Allowed { pc_cost: 0 }`.
- `validate_orders` is pure and takes `&World` (the committed state the orders will meet). It runs the D1 validator on each order (dead polity, wrong tick, out-of-range value, `"delegated"`, and `"not player"` for any order whose polity isn't `header.player`), then `gov::gate_preview` on the orders that pass, in log order, so PC spent by earlier orders is deducted (WS-04 §3.4). Owners' R1 checks that need the tick's state (e.g. a crisis already closed) are not previewed; they appear in the next `TickReport.rejected`.
- Placement [D] (WS-04's recommendation): a session call on `&World`, like `gate_orders`, not a `PolityView` accessor. Veto margins and ethics slacks are the player's own-polity truth; keeping them off `PolityView` keeps them out of D2 (ARC-012), and the player's `"not player"` rule keeps another polity's margins out of the client. WS-09's `validate` and `gate_preview` commands are both this call (P-09-A1).

**Force state (ConOps OQ-6).** WS-11 owns `force` and writes it in two stages: R5b (its own dynamics) and R6b (applying combat results). WS-07 only ever writes `engagements`. Losses therefore reach `force` and `agg.military_power` in the same tick, and the one-writer-per-block-per-stage rule holds. Known lag: manpower drawn in R5b reduces the labor force seen by WS-03 the following tick.

**Space and resource state (v1.2, P-02b/c; v1.6, P-02-S1).** WS-08c owns `resources` (written in R1 for its order fields and in R2) and WS-08b owns `space` (written in R1, R5b and R6b), so combat in R6 sees this tick's positions. Known lags: R2 reads last tick's `f_g`, GDP and FX; WS-08 in R5b reads `force` at stage start, so a unit WS-11 delivers in R5b gets a position, and can launch or fight, from the next tick (WS-08b §3.3).

**Control state (v1.4, P-02-C1).** WS-07 owns `control` and writes it only in R6b, from this tick's `engagements` and WS-06's published settlements and ownership transfers. Like every R6b function it reads the stage-start state (ARC-021), so calling it after WS-11 and WS-08 fixes only the order of R6b events, not any value. Every change emits `RegionControlChanged`, which serves as the breakdown of this discrete variable (SYS-004). As built (M4d, #117(c)): `ControlState.controller` stores the occupier directly (`None` = the region's owner controls it), and R6b runs `combat::apply_control` last. The owner is `dip.owner` (WS-06 `owner(world, r)`, P-02-D1) once the WS-06 increment lands; until then it is the tick-0 `ownership.ron` value.

**Events (v1.4, P-02i, P-02-C1; v1.5, P-02-D1).** `EventKind` gains, by PR from the owning increment: WS-11 `MobilizationDeclared`, `NuclearTest`, `NuclearUse`, `UnitDeployed`, `BaseOpened`, `UnitFormed`, `UnitCaptured`, `InvariantViolated`; WS-07 `RegionControlChanged`, `StrikeOutOfReach`; WS-06 `CrisisOpened`, `CrisisClosed`, `WarDeclared`, `WarEnded`, `CasusFoederis`, `TreatySigned`, `TreatyLapsed`, `ViolationAlleged`, `SpyExposed`, `AiDecision`, `PolityAbsorbed`; WS-11 `ForcesAbsorbed`, `BaseInactive` (v1.6, P-02-F1). Payloads are defined in the owning spec. Events are the state-change log; what the player is warned about is a `Notification` (below).

Within a stage, subsystems run sequentially in the listed order. Sinks (`events`, `observations`, `notifications`) are appended in that order, so they're deterministic. A subsystem that needs a value computed later in the same stage must move to a later stage instead.

**Orders.** `Order { polity: PolityId, tick: Tick, kind: OrderKind }`. `OrderKind` is one enum in sim-core that each WS extends with its own variants by PR, and `OrderKind::subsystem(&self) -> Option<Subsystem>` names the delegable subsystem each variant belongs to (`None` for WS-02's own `SetDelegation` and `SetTier`). **Rule (v1.6):** a variant's subsystem is its owning spec's: WS-03 `Eco`, WS-04 `Gov`, WS-05 `Rnd`, WS-06 `Dip`, WS-11 and WS-07 `Frc`, WS-08b and WS-08c `Spc` (WS-06 §3.7 hosts the resource orders under `spc`). So WS-04's `SetConscriptionTerms` is `Gov` (P-02-G1), WS-11's `SetRoe` is `Frc` (P-02-F1) and WS-06's `SetRebelSupport { target, level }` is `Dip` (P-02-D4(c)); an owner adds its variants by its increment's PR and needs no WS-02 row per order. `BlockReason::LawForbids { group }` is WS-04's gate type, re-exported (P-02-G1). Only player orders go in the input log (including `SetDelegation`). AI orders, and the orders D2 emits for the player's delegated subsystems, are recomputed deterministically on replay. D2 validates AI orders exactly as D1 validates player orders: an invalid AI order becomes an `OrderRejected { ai: true }` event, never a panic (ARC-022; v1.4, POAM #48).

**Order index (v1.7, P-02-K2).** The variants whose subsystem a ledger row asked WS-02 to record. Any other variant follows the rule above and needs no row.

| Variant | Owner | `subsystem()` | Ledger |
|---|---|---|---|
| `SetDelegation`, `SetTier` | WS-02 | `None` | P-02-R3, §3.8 |
| `SetConscriptionTerms` | WS-04 | `Gov` | P-02-G1 |
| `SetRoe` | WS-11 | `Frc` | P-02-F1 |
| `SetRebelSupport { target, level }` | WS-06 | `Dip` | P-02-D4(c) |
| `Survey`, `DevelopDeposit` | WS-08c | `Spc` | WS-06 §3.7 hosts the resource orders under `spc` |
| `SetStockpileTarget { tag, months }` | WS-08c | `Spc` | P-02-K2 (v1.7) |

`SetStockpileTarget` is `Spc`, like `Survey`, because WS-06's `spc` entry issues it for the player's `Auto` set and for high-fidelity AI polities (WS-08c §4.8.1, P-06-K2(c)). So D1 rejects a player's order with reason `"delegated"` while `Spc` is `Auto` (ARC-028(b)), a macro polity's order is rejected in R1 by WS-08c as `wld.order_rejected`, and the order, which commits money on WS-03's `strategic_stockpile` line, passes `gov::gate_orders` and appears in `validate_orders` previews (P-04-K2, WS-04 GOV-064).

**Delegation (v1.5, P-02-R3; ConOps P-12, SYS-011).**

```rust
pub enum Subsystem { Dip, Eco, Gov, Rnd, Frc, Spc }      // WS-06 AI_POLICIES order; SUBSYSTEMS = 6
pub enum Delegation { Manual, Advisor, Auto }             // default Manual
pub struct SubsystemSet(u8);                              // bit set over Subsystem (v1.6, P-02-D4(a))
impl SubsystemSet { pub const ALL: Self; pub const EMPTY: Self;
                    pub fn one(s: Subsystem) -> Self; pub fn contains(&self, s: Subsystem) -> bool; }
// OrderKind::SetDelegation { subsystem: Subsystem, mode: Delegation }   (WS-02's own variant)
pub fn advise(world: &World, subsystem: Subsystem) -> Vec<Order>;   // Advisor: a query, nothing applied
```

- `SetDelegation` is a player order: logged, validated in D1 (rejected unless `polity == header.player`), applied by WS-02 in R1 to `header.delegation`. Since D2 precedes R1, a change takes effect from D2 of the next tick [D]. The mode lives only in `header.delegation`; WS-06 keeps no copy (v1.6, P-02-D4(a) as amended in WS-06 v0.4).
- **D2 calls (v1.6, P-02-D4(a); WS-06 §3.7).** For every alive AI polity, D2 calls `ai::decide(view, SubsystemSet::ALL)` (WS-06 narrows a macro polity to `dip` itself). For the player, when any `header.delegation` entry is not `Manual`, D2 calls `ai::decide(player_view, set)` with `set` = the `Auto` entries (possibly `EMPTY`: Advisor only, which refreshes the player's `Strategy` and emits nothing else); with every entry `Manual` it does not call it. Only the policies in `set` emit orders (D-18(f); WS-06 P-06-R1, P-06-A1). These orders are validated as AI orders (`ai: true`) and are not logged.
- One source per subsystem per tick: D1 rejects a player order whose `subsystem()` is `Auto` (reason `"delegated"`) [D].
- **Advisor** is `Manual` inside the simulation. `advise(world, s)` builds the player's `PolityView` on the committed world and returns WS-06 `ai::advise(&view, s)` (v1.6, P-02-D4(b)): the stored strategy (refreshed in memory if due, with no `SetStrategy`), that one policy, orders wrapped for the player at `header.tick`. Its draws come from a throw-away `RngFactory` under tag `"dip"` with purpose ADVISE (9), which no sim stage ever uses, so it never collides with a tick stream. The player accepts or edits the orders and submits them as ordinary player orders, which are logged. `advise` takes `&World`, so it cannot change the state hash. Up to the policy's random draw it proposes what `Auto` would issue (WS-06 §3.8).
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
pub struct KindDef { pub kind: &'static str, pub owner: &'static str,   // owner = RNG tag in rng::TAGS
                     pub deadline: Option<Subsystem> }                    // v1.6: see always-on below
pub const KINDS: &[KindDef] = &[ /* … */ ];   // notify.rs: the only place a kind is defined
```

- Every subsystem emits through `ctx.notifications`; the sink is appended in stage order, so it is deterministic, and I2 moves it to `World.notifications` (this tick only, like `events`).
- Every warning band named in a spec maps to one kind, which its owner registers in `KINDS` **by its own increment's PR**, with the severities, audiences and links of its spec table; WS-02 keeps no per-kind row (v1.6). Emitting an unregistered kind panics in debug and test builds (as `TAGS` does). Display text and interrupt defaults (the owners' ● marks) are WS-09's (P-6).
- Severity belongs to each notification, not to the kind: an owner may raise one kind as `Critical` in one case and `Warning` in another (`gov.coup` succeeds or fails) [D, v1.6].
- Edge or level triggering is the owner's choice per kind; the default is edge (on entering a band) [D].
- There is no scripted-event stage (D-3). Lore popups and a trigger→choice framework are Full and would consume notifications, not add a stage.

**Kind index (v1.6; P-02-T1, G1, G3, F1, C3, K1, S2, D4(d); v1.7: P-02-T2, K2).** The registration requests, by owner. Counts and Critical cases are as the owner's table states at the version cited; the owner's table governs.

| Prefix (owner tag) | Owner spec section | Kinds | Raised as `Critical` (always on) | `deadline` (on unless delegated) | Ledger |
|---|---|---|---|---|---|
| `eco` | WS-03 §3.8 (v0.9) | 9 | `eco.hyperinflation`, `eco.debt_critical`, `eco.fiscal_crisis` | — | WS-03 v0.8 (by increment) |
| `gov` | WS-04 §3.7 (v0.8) | 21 | `gov.coup` and `gov.revolution` when they succeed; `gov.extrication`; `gov.no_confidence` | — | P-02-G1, P-02-G3 |
| `rnd` | WS-05 §3.11 (v0.8) | 29 (3 Full) | `rnd.dead_end_consensus`, `rnd.delivery_halted` (confirmed, P-05-A2); `rnd.requirement_at_risk` below P(meet) 0.2 (WS-05 §3.11 table, WS-09 §4.12.3; P-05-A3 asks about a `deadline`); Full `rnd.contractor_distress` | — | P-02-T1, P-02-T2 |
| `dip` | WS-06 §3.9 (v0.4) | 15 | `dip.war_declared` when x is a principal (P-06-A2), `dip.nuclear_use`, `dip.regime_imposed` and `dip.polity_absorbed` when x is the target | `dip.casus_foederis`, `dip.crisis_demand`, `dip.peace_offered`: `Dip` | P-02-D4 |
| `cbt` | WS-07 §3.9 (v1.2) | 5 | none | — | P-02-C3 |
| `wld` | WS-08c §3.7 (v0.4) | 9 | none | — | P-02-K1, P-02-K2 |
| `spc` | WS-08b §3.6 (v0.7) | 6 | none | — | P-02-S2 |
| `frc` | WS-11 §3.10 (v0.6) | 13 (1 Full) | none | — | P-02-F1 |

107 kinds (103 Core, 4 Full: three `rnd`, one `frc`). A Full kind is registered when its annex is ported. v1.7 adds `wld.supply_disruption` and `wld.strategic_shortfall` (Warning, Core, source `"wld"`; audiences Own, and Public for a disruption that removes ≥ 5% of a kind's world capacity), and `rnd.requirement_drafted`, `rnd.proposals_received`, `rnd.no_bid`, `rnd.requirement_at_risk`, `rnd.requirement_missed` (Core) and `rnd.multiyear_liability` (Full). None carries `deadline` (checked against ARC-027 and ARC-029 in §9.1), so the two `wld` kinds and every non-Critical `rnd` raise stop `advance` only if selected. The crewed-mission `spc.*` kinds (ConOps D-19) are not registered here; they are a table addition in the A-letter block, POAM #430–#439, after WS-08b's crewed revision (#356).

**Advance and interrupts (v1.5, P-02-R3; SYS-011; answers ConOps OQ-11).**

```rust
pub struct InterruptSet { pub kinds: BTreeSet<Cow<'static, str>>, pub cap: u16 }  // session setting
pub enum Stop { Interrupt(Vec<Notification>), Cap, EndOfRun(EndReason) }   // EndOfRun: v1.6, P-02-U5
pub enum EndReason { EndDate, PlayerPolityEnded }
impl History {
    pub fn step(&mut self, orders: &[Order]) -> Result<TickReport, EndReason>;   // Err: the run has ended; nothing runs
    pub fn advance(&mut self, orders: &[Order], set: &InterruptSet) -> (Tick, Stop, Vec<TickReport>);  // one report per tick
    pub fn ended(&self) -> Option<EndReason>;
}
```

- `advance` runs `step` with `orders` on the first tick and no player orders after, and stops after the first tick whose notifications visible to the player (audience = the player's polity, or `Public`) include a selected kind or an always-on one, or after `cap` ticks.
- **Always on** [D]: a notification visible to the player stops `advance` whatever the interrupt set holds if (a) its kind has `deadline: None` and it is raised as `Critical`, or (b) its kind has `deadline: Some(s)` and the player's `header.delegation[s]` is not `Auto` (v1.6, P-02-D4(d)). A deadline kind marks a decision that the player's silence settles (WS-06 casus foederis, demands, peace offers); while `s` is `Auto` the AI answers it, so it stops the clock only if selected, whatever its severity. Owners raise `Critical` only for what must stop the clock, e.g. war declared on or by the player, the player's government overthrown, nuclear use anywhere, `InvariantViolated`.
- **End of run (v1.6, P-02-U5).** `ended()` is `Some(EndDate)` once the tick for month `header.end` has run (`header.date()` > `end`), and `Some(PlayerPolityEnded)` once the player's polity is not `alive` (R7, §3.2). From then on `History::step` returns `Err` and `advance` returns `EndOfRun` at once without running a tick; after a tick that ends the run, `advance` returns `EndOfRun` even if that tick also raised an interrupt (the notifications are in its report). `header.end` comes from `Scenario.end` (§6; the 1955 Core scenario ends 2060-12, ConOps timeframe). With `player: None` only `EndDate` applies. The pipeline `step(world, orders)` and the CLI (`run --ticks`, `batch`) are not bounded by it [D]: tests and batches choose their own length.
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
    ("wld", "WS-08c"), ("spc", "WS-08b"), ("frc", "WS-11"),     // "wld" owner WS-08c since v1.6 (P-02-S1)
];                                       // test-only stub tags are registered under the `stubs` feature
```

- Fresh keyed streams make every draw independent of how many draws any other subsystem, polity or tick made. Adding a polity, reordering subsystems inside a stage, or parallelizing later can't perturb other streams [D].
- World truth is keyed by (tag, content string ID, purpose), so adding a tech to content doesn't change any other tech's truth, and two subsystems that key truth by the same ID (WS-03 and WS-04 both use polity IDs) can't share a stream, because their tags differ [D] (v1.4, #79). Before v1.4 the key was (content ID, purpose) only, so `eco` and `gov` truth drawn at equal purpose for one polity would have been identical.
- Domain separation: worldgen uses its own `derive_key` context and length-prefixes both strings, so no worldgen key material can equal a tick-stream key material or another worldgen key with a different (tag, id) split.
- Tag registry: `rng::TAGS` lists every tag with its owner. `stream` and `WorldgenRng::stream` debug-assert that the tag is registered; a new subsystem adds its tag there by PR. Purposes under a tag are listed in the owning spec, not here: e.g. WS-07 `"cbt"` in WS-07 §4.11 (P-02-C1); WS-06 `"dip"` in WS-06 §4.12, including SIGHT (10) for R6 sightings and ADVISE (9), which only `advise`'s throw-away factory uses (§3.3; v1.6, P-02-D4(b)(e)).
- Duplicate worldgen draws: `WorldgenRng` records every issued `(tag, id, purpose)` and panics on a repeat in debug and test builds, mirroring the per-tick check. A value meant to be shared (e.g., WS-08c's public deposit observation, identical for every polity) is drawn once and copied, never re-drawn.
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
        // UnitId, BaseId: WS-11 (Base for base-level Lazy vars; v1.4, P-02i); DepositId: WS-08c, FacilityId: WS-08b (v1.2, P-02d; v1.6, P-02-S1)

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
- **Recorder (v1.6, P-02-U3, amended by WS-09 v0.2).** Whole-run series for charts and the cable archive, kept in `History`, outside `World` and the state hash:

```rust
pub struct Recorder { keys: Vec<VarKey>, values: Vec<Option<f64>> /* tick-major */, log: Vec<Notification> }
impl History {
    pub fn record(&mut self, keys: &[VarKey]);   // session setting: adds keys (never removes); earlier months read None
    pub fn series(&self, keys: &[VarKey], months: u16) -> Vec<Vec<Option<f64>>>;   // the last `months` values per key
    pub fn notification_log(&self) -> &[Notification];   // every notification visible to the player, whole run
}
```

  `History::step` appends one row after each tick: each key's committed value (`Tracked::get` or `Lazy::get`; `None` if the variable doesn't exist that tick, e.g. a dead polity's detail) and the tick's notifications visible to `header.player` (none with `player: None`). It reads the committed `World` only, so it can't change any simulated value, and it is rebuilt exactly by replay (SYS-002). The client chooses the keys (WS-09: ≈ 300 headline and chart keys). Size ≈ 1,272 months × 300 × 9 B ≈ 3.4 MB plus a log of ≈ 50 a month × 64 B ≈ 4.1 MB, so ≤ 8 MB once per run, not per snapshot [D: WS-09's estimate]. It is written with saves (§3.7) so that loading needs no full replay.
- **Note stream (v1.7, P-02-R7).** The player's free-text notes, kept beside the `Recorder` for the playtest evidence (`docs/playtest-roadmap.md` §1):

```rust
pub struct Note { pub tick: Tick, pub text: String }         // text ≤ 1 KiB [D]
impl History {
    pub fn note(&mut self, text: &str) -> Result<(), NoteError>;   // appends a Note at header.tick; Err if text is longer than 1 KiB
    pub fn notes(&self) -> &[Note];
}
```

  The stream lives in `History`, outside `World` and the state hash, and is written with saves (`NoteLog`, §3.7). It is not an order and is not in the `InputLog`. Unlike the `Recorder` it is player input, not derived state, so `replay` and `explain_at` replays neither rebuild nor use it; a load restores exactly what the save holds. It is not part of the snapshot, so §5 does not count it; its size is what the player types.
- **Disk writes (as built, M4e, #102).** With a save directory set, autosaves and user saves are written as `Save` files (§3.7). A failed write is collected in `History::io_errors()` and never stops or alters the run.

### 3.6 Content loading

- Each content kind is a Rust struct with `#[derive(Deserialize)] #[serde(deny_unknown_fields)]`; the Rust types are the schema (ADR-0001).
- Load order: scenario → map → setting → core content. Every entity has a string ID (`"tech.fusion_torch"`, `"polity.donovia"`); dense indices are assigned after sorting by string ID.
- Validation collects **all** errors before failing: unresolved references, duplicate IDs, graph edges to missing nodes, region ownership referencing unknown polities, parameter ranges (σ > 0, probabilities ∈ [0, 1], mixture weights sum to 1), and setting files that reference map regions by ID only. Each error names its file and ID; RON's line/column is included for parse errors.
- Setting/map separation: setting files may reference map region IDs but never define geography; map files never mention polities.
- Validation of files that fail to parse stops there: a parse failure suppresses cross-reference validation, so one bad file does not cascade into reference errors (as built, M4d, #117(e)). "All errors" (ARC-051) means every error in the files that parse, plus every parse error.
- **Content hash (v1.5, replaces the v1.4 file-bytes rule; as built, M4d, #115).** blake3 in `derive_key` mode (context `"orchestra content v1"`) over the postcard bytes of the canonical parsed content. Canonical form: every collection is sorted by its ID or key tuple (ownership by region; edges by (from, to); claims by (region, polity)); vectors whose order is meaningful keep file order (a region's resource tags, generations, path lists). Unordered lists inside one entity (an alliance's members, a facility's regimes) also keep file order, so reordering them changes the hash [D]; content authors keep them sorted. Comments, whitespace and file order don't change the hash, which ARC-053 requires and the v1.4 file-bytes rule could not meet. It goes in the world header and the save header.
- **UI-only content (v1.6, P-02-W3).** `maps/<map>/display.geojson`, `settings/<s>/flags/*` and `settings/<s>/offices.ron` are read by the front end only. `sim-core` checks that each `Polity.flag` names an existing file (WS-08a WLD-018) and never opens it. Their bytes are outside the content hash, and `Polity.flag` and `Polity.color` are `#[serde(skip_serializing)]`, so the canonical form omits them: a flag, color or office-name edit doesn't change `content_hash` and doesn't invalidate saves (ARC-055). Additive fields; no format bump.
- Dense-index IDs that content implies but does not write: a `TechLine`'s generation techs are `<line>.g<k>` [D] (as built, M4d, #117(f)).

### 3.7 Save, load, replay, hash

```
Save file = postcard( SaveHeader { magic: *b"ORCH", format: u32, sim_core: String,
                                   content_hash: [u8; 32], seed: u64, tick: Tick,
                                   platform: String /* std::env::consts::{OS, ARCH} */,
                                   codec: Codec /* v1.5, P-02-R2 */ } )
          ‖ codec( postcard( World,
                             InputLog { orders: Vec<(Tick, Order)> /* tick submitted in, #521 */,
                                        checkpoints: Vec<(Tick, [u8; 32])> },
                             Recorder /* v1.6, P-02-U3: not hashed; replay rebuilds it */,
                             NoteLog /* v1.7, P-02-R7: Vec<Note>; not hashed; replay neither rebuilds nor uses it */ ) )
pub enum Codec { None, Lz4 }    // Lz4 = lz4_flex block format, size prepended (ARC-064, Full)
state_hash(world) = blake3(postcard(world))   // always the uncompressed bytes
```

- **One format bump for v1.5, v1.6 and v1.7 (POAM #135, #501).** The serialized additions not yet built (v1.5: `WorldHeader.start`, `delegation`, `SaveHeader.codec`, `World.notifications`, `Polity.alive` if absent; v1.6: `WorldHeader.end`, `World.observations`, the `Recorder` section; v1.7: the `NoteLog` section) land in one code increment that bumps `SAVE_FORMAT_VERSION` once (2 → 3) and regenerates the fixture once. The `SetStockpileTarget` variant (an `OrderKind` entry in the `InputLog`) rides the same bump, and so does the submitted tick in `InputLog.orders` (#521); the v1.7 kinds are strings and change no serialized type.
- `SAVE_FORMAT_VERSION` must be bumped whenever any serialized type changes. A committed fixture (`tests/fixtures/save_v{N}.bin`) of a tiny fixed world catches unbumped changes. The fixture is written with `Codec::None`, so it stays byte-comparable.
- **Compression (v1.5, P-02-R2; Full).** Disk saves SHOULD be written with `Codec::Lz4`; the header stays uncompressed, so magic, format and content-hash checks run before any decompression. The hash and replay never see compressed bytes, so determinism is untouched. Until ARC-064 is built every save is `Codec::None`; the `codec` field is Core shape now so that compression needs no format change later.
- Load rejects a format or content-hash mismatch with a clear error. No migration in the MVP.
- Replay = initial save (or seed + scenario) + input log. The log optionally carries state-hash checkpoints every *k* ticks, so replay reports the first diverging tick.
- **Conventions (as built, M4e/M4d, #102, #116).** A save's `World` is the state at `header.tick`, and its `InputLog` holds every player order since scenario start, each with the tick it was submitted in. That tick can differ from `Order.tick`: D1 rejects such an order, and `replay`, `explain_at` and a resumed session feed it to the same tick again, so the rejection and its hashed `OrderRejected` event are reproduced (#521). A checkpoint `(n, h)` is the `state_hash` of the world with `header.tick = n`, for every positive multiple *n* of *k*. `replay` also checks the saved `World` as a final checkpoint. `Save::start_world(content)` regenerates the scenario-start world from the save's seed and `header.player` (WLD-005), and `replay` starts there; `player` is inside the state hash because it fixes the start tiers.
- Loading a save made on another platform is allowed. Its state is valid, but continued play may diverge from what the original platform would produce (OQ-A1), so `replay` reports checkpoint mismatches as a platform difference, not corruption, when `platform` differs.
- Every `f64` in the state must be finite after each stage (checked in debug/test builds). That catches runaway feedback early (ConOps R-2) and keeps NaN payloads out of the hash.

### 3.8 Fidelity tiers

```rust
pub enum Tier { High, Macro }
pub struct Aggregates { pub gdp: Tracked, pub population: Tracked, pub military_power: Tracked,
                        pub orbital_assets: Tracked,   // v1.2, P-02g: Σ of WS-08 per-regime assets
                        pub gov_debt: Tracked, pub treasury: Tracked, pub gdp_official: Tracked,   // WS-03 ECO-004, public
                        /* WS-03..11 may add fields by spec revision */ }
pub trait Tiered {                          // implemented by each subsystem block with detail
    fn aggregate(detail: &Self::Detail) -> Self::Macro;                       // High → Macro
    fn disaggregate(m: &Self::Macro, template: &Self::Template) -> Self::Detail; // Macro → High
    fn conserved(m: &Self::Macro) -> Vec<(&'static str, f64)>;
}
```

- Every polity always has `agg`. For high-fidelity polities R7 recomputes it from detail each tick, so diplomacy, AI and combat can compare polities of any tier through one interface.
- **Public and private fields (v1.5, P-02-D2).** `PolityView` exposes the decider's own `Aggregates`, but for every other polity only the public subset: `gdp`, `population`, and WS-03's `gov_debt` and `treasury` (ECO-004, closing OQ-A4). `military_power` and `orbital_assets` of other polities are private: AI reads them through beliefs (`force.intel`, P-2). A field WS-03–WS-11 add to `Aggregates` is private unless its spec revision marks it public. Combat (R6) and R7 still read full `agg` from `&World`; the restriction is on D2 only.

```rust
pub struct PublicAggregates<'a> { pub gdp: &'a Tracked /* = agg.gdp_official */, pub population: &'a Tracked,
                                  pub gov_debt: &'a Tracked, pub treasury: &'a Tracked }
pub struct OwnAggregates<'a> { /* every Aggregates field by reference, except that `gdp` = &agg.gdp_official
                                  and the true `gdp` is absent */ }
impl PolityView<'_> {
    pub fn own(&self) -> OwnAggregates<'_>;                     // v1.6, P-02-E1 (was &Aggregates)
    pub fn other(&self, p: PolityId) -> PublicAggregates<'_>;   // replaces M4b's polities() -> full Aggregates
    pub fn econ(&self) -> EconView<'_>;                         // v1.6, P-02-E1: WS-03's official-statistics view (WS-03 §3.11)
    pub fn dip(&self) -> DipView<'_>;   // all of `dip` except other polities' `strategy`, `intel` rows, `macro_est` rows (WS-06 §3.2),
                                        // `rebel` ops whose supporter isn't the viewer, `sightings` whose observer isn't the viewer (v1.6, P-02-D5)
}
```
- **Official statistics in D2 (v1.6, P-02-E1; F-37, WS-03 ECO-104).** Decide-stage code sees the economy only as official statistics: `own().gdp` and `other(p).gdp` read `agg.gdp_official`, and the rest of the economy comes through `econ()`, a WS-03 type with no accessor for true π, true or shadow GDP, the seed or `Truth`. R6, R7, combat and every R-stage function keep reading true `agg.gdp` from `&World`. The client's snapshot builder takes the same view (WS-09 UI-020), so the player sees official figures too.
- **Covert `dip` rows (v1.6, P-02-D5).** A target learns of rebel support only through `Subversion` evidence (WS-06 §4.4.2) and a sighting is its collector's intelligence, so `DipView` filters both by viewer.
- Tier switches are requested by order (`OrderKind::SetTier`, normally emitted by WS-06 AI) and executed only in R7.
- **The player's tier is fixed (v1.7, Sean 2026-12-22).** The player's polity stays High. D1 and D2 reject any `SetTier` whose polity is `header.player`, with reason `"player tier is fixed"`, so neither a typed `orchestra play` order nor a delegated `dip` policy can drop the player's detail. `validate_orders` reports the same reason.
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
| `gate --plan <file> [--base <u64> \| --held-out] [--runs <N>] [--ticks <n>] [--threads <t>] --out <file.json>` (v1.7, P-02-V1; Core, WS-10 §8.2) | `cli` crate only; `sim-core` is unchanged. Runs the plan's scenario like `batch`. After each tick it feeds that tick's events, the world notifications (all audiences, not `Recorder`'s player filter) and the plan's listed vars into WS-10 §6's run-level reducers, evaluates the bands, and writes the JSON (per band: value, range, pass, base). Exit code 1 on a gate-band or invariant fail, else 0. Output byte-identical for any `--threads`. `batch` is unchanged. Plan files are `content/gates/*.ron` (§6) |
| `play <scenario> --player <polity id> [--seed <n>]` (v1.7, P-02-R7; Core, ARC-073) | A line-oriented console in `crates/cli` over the session API; no new dependency. `--seed` defaults to 0 [D]. Commands: `show <screen>` (until a WS-09 row maps screens to text, a raw dump of `PolityView::own()`, which holds official statistics, and the player's visible notifications); `order <json>` (the `serde_json` form of an `OrderKind`; the console fills in polity and tick, adds it to the tray and prints the `validate_orders` preview of the whole tray), `tray`, `drop <n>`; `delegate <subsystem> <manual\|advisor\|auto>` (adds a `SetDelegation` to the tray); `advise <subsystem>` (prints `advise`'s orders in the `order` form; added in v1.7 because Advisor mode has no other viewer); `confirm` (signs the tray if every order passes `validate_orders`); `advance [n \| interrupt]` (`History::advance`; submits the signed tray on its first tick; `n` ∈ the §3.3 cap set, default 1, `interrupt` = cap 12; the interrupt set is empty, so only always-on kinds stop it, until a WS-09 row names the ● defaults); `why <key>` (`explain_at`, only for keys in the player's own-and-public `list_vars`, WS-09 §3.3); `note <text>` (`History::note`, §3.5); `save <file>` (a user save, §3.7; prints its `state_hash`); `quit` or end of input |

Every command that loads content takes `--content <dir>` (default `content`, the §3.1 layout root; as built for `run`, #101); the ARC-060 CI step passes `--content crates/sim-core/tests/content`. `batch` and `bench` also take `--player`. `--player` is Core but not yet built (#116). `gate` and `play` follow the §3.1 lint scope: no `HashMap` and no `Instant`.

Batch uses `std::thread::scope`; each run is single-threaded; results are gathered by run index, so the summary is identical for any `--threads` [D].

### 3.10 Tauri stub

`app/src-tauri` exposes two commands: `sim_version() -> String` and `new_world_hash(seed: u64) -> Result<String, String>`. The second calls `sim_core::new_world_hash(content_root: &Path, scenario: &str, seed: u64) -> Result<String, ContentError>`, the tick-0 `state_hash` with no player (v1.7, POAM #37). It uses the first scenario by file name in `content/scenarios`, so it matches `orchestra run --scenario <that scenario> --seed <seed> --ticks 0`; the error is shown as text. The front end is one HTML page that calls both and prints the results. Nothing else.

## 4. Requirements

Every row is Core except ARC-064 and ARC-072 (Full: the M8 slice, the `SYS-` acceptances and the G1/G2 bands pass without them; their §3 interfaces are fixed).

| ID | Requirement | Acceptance criterion (testable) | Trace | Tier |
|---|---|---|---|---|
| **Workspace** |||||
| ARC-001 | The repo SHALL be a Cargo workspace with `crates/sim-core`, `crates/cli`, and `app/src-tauri` (package `orchestra-app`, not a default member). | `cargo build` and `cargo test` (default members) pass on the pinned stable toolchain. | §7 | Core |
| ARC-002 | `sim-core` SHALL have no UI, async-runtime, or I/O-framework dependency. | CI step: `cargo tree -p sim-core -e normal` contains none of `tauri`, `wry`, `tokio`, `serde_json`, `clap`. | P-5 | Core |
| ARC-003 | Third-party dependencies SHALL be limited to the table in §3.1, with RNG crates pinned with `=` and `Cargo.lock` committed. | CI step compares `cargo tree -p sim-core --depth 1 -e normal` against an allowlist file and fails on any addition. | ADR-0004, ADR-0006 | Core |
| ARC-004 | `sim-core` SHALL NOT use `HashMap`/`HashSet`, `SystemTime`, `Instant`, thread-local/OS RNG, or `unsafe`. | `clippy.toml` `disallowed-types`/`disallowed-methods` lists them; `#![forbid(unsafe_code)]`; `cargo clippy -p sim-core -- -D warnings` passes; a CI `grep` finds no `allow(clippy::disallowed_` in `crates/sim-core/` (v1.5, §3.1 lint scope). | P-4, SYS-002 | Core |
| ARC-005 | The `app/` front end SHALL use only the packages and bundled assets of the §3.1 front-end allowlist (v1.6). | CI step compares the `dependencies` and `devDependencies` of `app/package.json` with the allowlist and fails on any addition; `@playwright/test` appears only under `devDependencies`; every bundled font file is one the table names. | P-5, WS-09 D7, D12 | Core |
| **State model** |||||
| ARC-010 | Polities SHALL be a single generic type with `kind` and `tier` fields; no polity, tech, region or name is hard-coded. | Test: loading the test setting creates polities only from data; a CI `grep` for every setting/content ID in `crates/*/src/` returns no matches. | P-6, P-7 | Core |
| ARC-011 | World truth SHALL be immutable after world generation. | Test: `blake3(postcard(world.truth()))` is identical at tick 0 and after a 120-tick run with stub subsystems. A `compile_fail` doc test shows no `&mut Truth` is reachable from `World`. | P-1, SYS-005 | Core |
| ARC-012 | Decide-stage code SHALL see only its polity's own state, its beliefs and public information. | `PolityView` has no accessor returning `&Truth`, another polity's detail block, or another polity's `military_power` or `orbital_assets` (`compile_fail` doc tests); `other(p)` returns `PublicAggregates` (v1.5, P-02-D2). v1.6 (P-02-E1, P-02-D5): `PolityView` has no accessor for true `agg.gdp` (`compile_fail`); with a stub `gdp_official` = 1.2 × `gdp`, `own().gdp` and `other(p).gdp` both return `gdp_official`; `econ()` returns WS-03's `EconView` (its own `compile_fail` tests are WS-03 ECO-104); with stub `dip.rebel` ops (a→c, b→c) and sightings by a and b, `dip()` seen by a lists only a's op and a's sightings. | P-1, P-2, F-37 | Core |
| ARC-013 | `Belief` SHALL support 1–3 Gaussian components on a linear, log or logit scale, with moment-matched mean and σ; observations are in natural units with σ on the belief's scale. | Unit tests: (a) a single-component update matches the Kalman closed form within 1e-12; (b) a two-component belief observed near one mode shifts > 90% weight to that mode; (c) mean/σ of a mixture equal analytic moments within 1e-12; (d) 100 unbiased observations of a truth bring σ below 10% of its prior and the mean within 3σ of truth; (e) on a Log belief, 100 observations of truth × exp(N(0, 0.3)) bring the log-space mean within 3σ of ln(truth). | P-2, SYS-005 | Core |
| ARC-014 | All belief updates SHALL go through `Observation`s applied in stage I1. | Test: a stub subsystem's observations change `beliefs` only after I1; `World.beliefs` is private and its only writer is the `pub(crate)` `BeliefsWriter` used by I1 (`compile_fail` doc test for writing from outside the crate; grader check inside it). | P-2 | Core |
| ARC-015 | The region graph and the Sol node graph SHALL support neighbor queries and minimum-cost paths. | Test: on a 5-node fixture graph (Sol nodes: surface/orbit regimes of the test bodies), `shortest_path` returns the known optimum delta-v path and cost; adjacency lists are sorted. | ConOps §3 | Core |
| ARC-016 | `SubjectIdx` ranges SHALL be assigned in the fixed order of §3.2, and a polity may omit a range. | Tests: (a) the test setting's ranges are `eco.structural`, `rnd.tech`, `rnd.repeatable`, `wld.deposits`, `force.intel`, `dip.polity`, `dip.compliance` in that order, contiguous, with the §3.2 sizes (v1.6: `dip.compliance` 3 per polity), and identical across two worldgens with shuffled content files (the two `dip.*` ranges from the WS-06 increment on; until then the first five); (b) a macro polity's `BeliefBlock::get` returns `None` for every subject of a range marked "omit" and stores no slice for it; (c) `BeliefBlock` storage is private (only `get` and the I1 writer touch it). | P-2, WS-05 P-02a/b, WS-11 P-02h, WS-06 P-02-D1 | Core |
| ARC-017 | After each tick `World.observations` SHALL hold exactly the observations I1 applied that tick, in push order (v1.6). | Test: a stub subsystem pushes 3 observations at tick t and none at t+1; after t the list equals the 3 in push order and is in the `state_hash` input; after t+1 it is empty; `explain_at`-style replay of tick t rebuilds the same list; `PolityView` has no accessor for it (`compile_fail`). | P-2, WS-09 UI-034 | Core |
| **Pipeline** |||||
| ARC-020 | Each tick SHALL run stages D1, D2, R1–R5, R5b, R6, R6b, R7, I1, I2 in that order. | Test: stub subsystems append their stage name to an event list; the per-tick sequence equals the table in §3.3. | ConOps §2 | Core |
| ARC-021 | Within a stage, every subsystem SHALL read the stage-start state; blocks commit at stage end; each block has exactly one writer per stage. | Test: two stub subsystems in one stage each read the other's block; results are identical when their call order is swapped. Ownership holds because subsystem functions take `&World` (compile-enforced). | P-4 | Core |
| ARC-022 | Player (D1) and AI (D2) orders SHALL be validated the same way before application; invalid orders are rejected as events, never panics. | Test: an order for a dead polity, a past tick, and an out-of-range value each produce a rejection event and leave state unchanged, once as a player order (`ai: false`) and once emitted by a stub D2 (`ai: true`). | SYS-001, P-12 | Core |
| ARC-023 | All state `f64`s SHALL be finite after every stage in debug and test builds. | Test: a stub subsystem that writes NaN causes a panic naming the stage and block. | R-2, SYS-002 | Core |
| ARC-024 | Combat losses SHALL reach `force` and aggregates in the same tick, and only WS-11 functions write `force`. | Test: a stub combat function in R6 records the destruction of one stub unit in `engagements`; after R7 of the same tick the unit is gone from `force`; `explain_change(agg.military_power)` for that tick has a term for that unit equal to minus its strength (within 1e-9 relative); and the R6b removal event references the engagement record. Grader check: no WS-07 function returns a `ForceBlock`. | SYS-009, P-4 | Core |
| ARC-025 | I1 SHALL run post-observation hooks after all of the tick's observations, and hooks touch only their own ranges. | Test: a stub `rnd.repeatable` subject receives an observation and its line advances a level in the same tick; after I1 the subject equals the next level's prior (1e-12), not the observed posterior. A stub hook that writes a subject outside its own range panics in debug builds. | P-2, WS-05 RND-105 | Core |
| ARC-026 | Only WS-07 SHALL write `control`, only in R6b, and every change emits `RegionControlChanged`. | Test: a stub R6 engagement record carrying one `ControlChange` sets `control[r]` after R6b of the same tick and emits exactly one `RegionControlChanged` naming the engagement; swapping the R6b call order changes event order only, not any state hash. Grader check: no non-WS-07 function returns a `ControlState`. | SYS-004, P-4 | Core |
| ARC-027 | Every subsystem's warnings and reports SHALL be `Notification`s of a registered kind, carrying severity, subject, audience, tick, source and breakdown link (v1.5; v1.6: `KindDef` with `deadline`). | Tests: (a) `notify::KINDS` has no duplicate kind, and every kind's prefix is its owner tag, which is in `rng::TAGS`; (b) a stub subsystem raises every registered kind once, and each is in that tick's `World.notifications` with all fields set, `source` equal to the stub's tag, and either a `link` for which `explain` returns `Some` or a same-tick event; (c) emitting an unregistered kind panics in a debug build. | SYS-012, D-3 | Core |
| ARC-028 | The player SHALL be able to set each subsystem to `Manual`, `Advisor` or `Auto`; `Auto` runs the subsystem's AI policy on the player's `PolityView` in D2, and only `SetDelegation` is logged (v1.5). | Tests: (a) a 120-tick stub run whose input log is six `SetDelegation { Auto }` orders at tick 0 has player-polity orders from D2 (`ai: true`) every tick from tick 1, the saved log holds only those six orders, and `replay` matches every checkpoint; (b) a player order for an `Auto` subsystem is rejected with reason `"delegated"` and leaves state unchanged; (c) `SetDelegation` from a non-player polity is rejected; (d) on a world where subsystem s is `Auto` and s's stub policy draws no randomness, `advise(world, s)` equals the orders D2 emits for s in the next `step`; with a stub policy that draws, `advise` draws only under (`"dip"`, ADVISE), calling it twice gives equal results, and `state_hash` is unchanged (v1.6, P-02-D4(b)); (e) D2 passes `SubsystemSet::ALL` for an AI polity, the player's `Auto` set when any entry is not `Manual` (`EMPTY` with only `Advisor` entries), and makes no player call when all are `Manual` (stub `ai::decide` records its arguments; v1.6). | SYS-011, P-12, SYS-002 | Core |
| ARC-029 | `History::advance` SHALL stop after the first tick that raises a selected or always-on notification visible to the player, or after the tick cap; the interrupt set never affects state (v1.5). | Test with a stub that raises kind K (Warning, player audience) at tick 5 and a Critical `Public` notification at tick 9: set {K} stops at 5 with K; set {} stops at 9; cap 3 stops at 3 with `Cap`; K with another polity's audience does not stop it. State hashes at every tick equal a plain `step` run. `cap` accepts exactly {1, 3, 6, 12, 24, 60}. v1.6 (P-02-D4(d)): a stub deadline kind D (`deadline: Some(Dip)`, Warning, player audience) raised at tick 4 stops set {} at 4 while `Dip` is `Manual` or `Advisor`, and does not stop it while `Dip` is `Auto`; a Critical raise of D with `Dip` on `Auto` does not stop set {} either. `advance` returns one `TickReport` per tick run. | SYS-011, SYS-002 | Core |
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
| ARC-055 | UI-only content SHALL stay outside the content hash (v1.6). | Test: on the test setting, editing a flag file's bytes, a polity's `flag` or `color`, or `offices.ron` leaves `content_hash` unchanged and a save made before the edit loads; editing any other polity field changes it. | WS-08a P-02-W3, ARC-062 | Core |
| ARC-056 | A scenario's `AiHigh(n)` override SHALL replace `Setting.ai_high` at worldgen (v1.6). | Test: two scenarios on one test setting with `ai_high` 3 in the setting, one carrying `AiHigh(1)`: worldgen gives 3 and 1 AI high-fidelity polities (WS-08a D13 order); the override scenario saves, and `replay` matches every checkpoint; `AiHigh(6)` fails validation. | WS-08a P-02-W4, D-17a | Core |
| **Save / replay** |||||
| ARC-060 | Two runs with the same seed, scenario and input log SHALL produce identical state hashes at every tick. | Test: 2 × 120-tick runs with stub subsystems and a scripted input log; hashes equal every tick. CI also runs `orchestra run` twice and compares output. | SYS-002 | Core |
| ARC-061 | Save → load → continue SHALL equal an uninterrupted run. | Test: run 60, save, load, run 60 more; final hash equals a straight 120-tick run. | SYS-002 | Core |
| ARC-062 | Saves SHALL carry a versioned header and be rejected on mismatch. | Tests: wrong magic, wrong format version and wrong content hash each give a specific error. The fixture test fails if serialized types change without a version bump; the fixture world uses no transcendental functions, so it is byte-identical on every platform. A save whose `platform` differs loads successfully. | SYS-002 | Core |
| ARC-063 | Replay SHALL detect divergence. | Test: a log with a deliberately corrupted checkpoint reports that checkpoint's tick. | SYS-002 | Core |
| ARC-064 | Disk saves SHOULD be compressed with `Codec::Lz4`, with the header uncompressed and the state hash on uncompressed bytes (v1.5). | Tests: a `Codec::Lz4` save loads to a `World` whose `state_hash` equals the in-memory one; magic, format and content-hash errors are reported without decompressing; on the ARC-090 scenario the compressed save is smaller than the `Codec::None` save, and `bench` prints the ratio. | D-10 | Full |
| **CLI** |||||
| ARC-070 | `orchestra run` and `validate` SHALL work as in §3.9, including `--content` and `--player`. | Integration test via `std::process::Command` on the test scenario, with and without `--player`. | SYS-003 | Core |
| ARC-071 | `orchestra batch` SHALL emit the summary statistics of §3.9 as JSON, and `orchestra gate` its band verdicts (v1.7), both independent of thread count. | Test: `--runs 8` with `--threads 1` and `--threads 4` produce byte-identical JSON; mean/sd for a stub metric with known distribution match analytic values within 3 standard errors. `gate` (v1.7, P-02-V1): its acceptance tests are WS-10's VV-003 (byte-identical JSON for `--threads 1` and `--threads 4`, and on a rerun), VV-030 (exit code 1 on a failed band, 0 without it) and VV-032 (each reducer against a known distribution); WS-02 adds none. | SYS-003, P-02-V1, WS-10 VV-003 | Core |
| ARC-072 | `export` SHOULD write valid JSON of the world or of selected variables with breakdowns. | Test: the output parses with `serde_json` and round-trips the selected values exactly. | SYS-003, P-5 | Full |
| ARC-073 | `orchestra play` SHALL be a line-oriented console in `crates/cli` over the session API, with no new dependency, that shows the player only its own and public knowledge, and a session's input log SHALL replay to the console's state hash with `note`s never changing it (v1.7). | Integration test via `std::process::Command` on the test scenario, with `--player` set to a test polity and a fixed seed, and a scripted stdin: one valid `order` and one that `validate_orders` rejects, `delegate`, `advise`, `confirm`, `advance 3`, `advance interrupt`, `why`, `note`, `save`. (a) **Hash:** the `state_hash` that `save` prints equals the final hash of `orchestra replay --save` and that of `orchestra run` with the same scenario, seed and player over the same ticks, replaying the save's input log, which holds only the player's orders. (b) **Notes:** the same script with its `note` lines removed, and with ten more inserted, prints the same hash; loading the save returns every `Note` (tick, text) in order; a note over 1 KiB is refused and leaves the stream unchanged. (c) **Tray:** `confirm` with a rejected order submits nothing and names it; `advance` with a non-empty unconfirmed tray refuses; an order for an `Auto` subsystem previews as `"delegated"`. (d) **Knowledge:** `why` on a key outside the player's own-and-public `list_vars` is refused; at tick 0, changing only another polity's truth leaves the whole stdout transcript byte-identical (UI-020's test); grader check: `crates/cli/src/play*` calls no `truth()` accessor and reads `list_vars` only through the filter. (e) **Dependencies:** the cli crate's direct dependencies are `sim-core`, `clap`, `serde_json`, `ron` and `serde` (§3.1). | P-02-R7, PT-1, roadmap step 11, UI-020, SYS-004, P-2 | Core |
| **Tiers** |||||
| ARC-080 | Every polity SHALL expose `Aggregates` regardless of tier. | Test: after each tick, every alive polity has finite `gdp`, `population`, `military_power` and `orbital_assets` with breakdowns. | P-7, SYS-006 | Core |
| ARC-081 | A tier switch SHALL conserve aggregates. | Test: promote then demote a stub polity with stub units in at least two orbit regimes; each conserved quantity (including `orbital_assets`) is within 1e-6 relative of its pre-switch value at both steps. | SYS-006 | Core |
| ARC-082 | Tier switches SHALL happen only in R7 and only by order. | Test: a `SetTier` order issued in D1 changes `tier` only after R7 of the same tick; no other stage changes `tier`. A `SetTier` for `header.player` is rejected in D1 and in D2 with reason `"player tier is fixed"`, and the tier is unchanged after R7 (v1.7). | SYS-006 | Core |
| ARC-083 | A macro polity's `force` block SHALL be promotable and demotable alone, in R7, conserving each domain potential. | Test: a stub contact list names one macro polity with P = (100, 50, 30, 0, 10); after R7 its `force` detail is `Some`, `tier` is still `Macro`, every other block's postcard bytes are unchanged, and each I_d is within 1e-6 relative; clearing the contact list demotes it with the same tolerance. No other stage changes `force` detail presence. | SYS-006, WS-07 §4.10.1 | Core |
| ARC-084 | A polity absorbed this tick SHALL be dead from R7 on: `alive = false`, detail dropped, ID slot kept, no further change (v1.5). | Test: a stub `dip.absorbed = [(y, x)]` at tick t: after R7 of t, `alive` is false and every detail `Option` of y is `None`; at t+1 an order from y is rejected as a player order and as an AI order; y's blocks' postcard bytes are unchanged over the next 12 ticks; `polities.len()` is unchanged. | WS-06 P-02-D3, DIP-069, P-4 | Core |
| **Session API (v1.6)** |||||
| ARC-110 | `step` SHALL return the player's `TickReport`, and `validate_orders` SHALL preview a draft tray purely (v1.6). | Tests with a stub gate (blocks orders whose value is odd): (a) after a tick with two player orders (one blocked) and one delegated order, the report's `gates` and `delegated` hold their gates in log order and `rejected` holds an out-of-range order's rejection; (b) for the same tray before the tick, `validate_orders` gives the same gate per order and the D1 rejection, an order for another polity gives `"not player"`, and `state_hash` is unchanged; (c) with `player: None` the report is empty. | SYS-001, SYS-004, WS-09 UI-043, WS-04 GOV-100 | Core |
| ARC-111 | `History` SHALL record the selected keys and the player-visible notifications for the whole run, outside `World` and the hash (v1.6). | Test: 120 stub ticks with 3 recorded keys, one added at tick 60: `series` returns 120 values for the first two and `None` before tick 60 for the third; the log holds every notification with audience = the player or `Public` and no other; state hashes equal a run with no keys; save at 60, load, run 60: `series` and the log equal the straight run's; `replay` rebuilds them equal. | SYS-002, SYS-004, WS-09 UI-025, UI-067 | Core |
| ARC-112 | A run SHALL end after the scenario's end month or when the player's polity dies, and `History` SHALL refuse to run past it (v1.6). | Tests: a test scenario 1955-01 → 1955-12: after 12 ticks `ended()` is `EndDate`, `advance` returns `EndOfRun(EndDate)` without running and `step` returns `Err`; `advance` from tick 10 with cap 12 stops at 12 with `EndOfRun`; a stub absorption of the player at tick 3 gives `EndOfRun(PlayerPolityEnded)` after tick 3; with `player: None` only the end date applies. | WS-09 UI-115, SYS-011 | Core |
| **Performance** |||||
| ARC-090 | Pipeline overhead (stubs that touch every tracked variable) SHALL be ≤ 5 ms/tick at Core scale, and one `World` snapshot ≤ 16 MB. | `orchestra bench` on a synthetic scenario (v1.6, P-02-R6: 1 player + 5 high + 49 macro = 55 polities, 132 regions, the Sol graph at WS-08b's worst case (≤ 68 bodies, ≤ 89 nodes, ≤ 1,934 directed edges; v1.7, P-02-S3) with ≤ 182 deposits (82 Earth + 100 off Earth, ≤ 282 `wld.deposits` subjects, WS-08c §4.12), 300 techs, ~300 stub tracked units per high-fidelity polity with ~8 `Lazy` variables each, ~3,200 polity-level `Tracked` vars (v1.7: + ~110 strategic-feed vars, P-02-K2), ~3,000 kept observations per tick), release build: median ≤ 5 ms on the reference machine (§5); CI threshold 10 ms. `bench` also reports the postcard size of one `World`, which must be ≤ 16 MB in both this peacetime scenario and a wartime variant with 4 force-promoted macro polities (~300 stub units each) and ~70 stub engagement records per tick (P-11-A1). | SYS-008 | Core |
| ARC-091 | Per-subsystem budgets SHALL sum to the SYS-008 total. | Budget table (§5) is in this spec; each WS spec states its own budget; `bench` prints per-stage medians. | SYS-008 | Core |
| **Tauri stub** |||||
| ARC-100 | The Tauri app SHALL build and call sim-core. | Manual check on the dev machine: the window shows the version and a world hash that matches `orchestra run --ticks 0 --seed <same>`. | ADR-0002 | Core |

## 5. Performance budget (SYS-008) [D]

Target: median ≤ 100 ms per tick, release build, at the Core polity counts (v1.6, P-02-R6, D-17a; ConOps SYS-008): 1 player + 5 high-fidelity AI + macro polities to 55 in total. That 6-HF case, which v1.5 reported for information only, is now the SYS-008 gate. Tests, fixtures, G1 and CI smoke run at `ai_high` 3 (§6 `AiHigh`); they are cheaper and are not the gate.

**Reference machine (OQ-A3):** Lenovo Legion 5 laptop (older generation), AMD Ryzen 7 5800H (8 cores), 16 GB DDR4-3200, Windows 11 Home. A single run is single-threaded, so per-core speed is what counts; the extra cores serve `batch`. Bench on mains power in the laptop's performance power mode, so results are repeatable. CI (Linux, shared runners) uses the looser CI thresholds; the reference-machine number is the one SYS-008 is judged on.

| Stage / owner | Budget (ms) |
|---|---|
| Pipeline overhead, RNG, commits, finiteness checks (WS-02) | 5 |
| R2–R4 Economy, finance, demographics (WS-03) | 20 |
| R5 Politics (WS-04) | 10 |
| R3 R&D, design, industry (WS-05) | 15 |
| D2 AI (all owners' policies, incl. the player's delegated subsystems) + R6 diplomacy (WS-06; split in WS-06 §4.13) | 20 |
| R6 combat, R6b control (WS-07) | 10 |
| R2 resources (WS-08c), R5b/R6b space (WS-08b) | 5 |
| R5b forces, R6b losses (WS-11) | 5 |
| I1 Observe and hooks, I2 Report, R7 Tier and force-only promotion | 5 |
| Margin | 5 |

Memory budget [D]: ≤ 16 MB per `World` snapshot, measured as postcard size (v1.5, P-02-R1, D-10; was 8 MB). Ring memory is `(ring + 1) × snapshot`: ≤ 208 MB at the default of 12 and ≤ 400 MB at the maximum of 24, both small next to 16 GB; the `Recorder` adds ≤ 8 MB once per run (§3.5; v1.6, P-02-U3). If a WS pushes the snapshot past 16 MB, move its bulk state to `Lazy` or share unchanged data between snapshots before raising the budget. Disk saves are compressed (ARC-064, Full); the in-memory ring is not.

Snapshot mix (v1.7, re-totalled for P-02-S3 and P-02-K2; 55 polities, 6 high-fidelity: player + 5; 49 macro) [D unless tagged; per-subject ~80 B and per-`Tracked` ~240 B as since v1.0]:

| Item | Peacetime | Wartime worst case | Source |
|---|---|---|---|
| Beliefs, allocation | 4.5 MB | 4.5 MB | §5 allocation (v1.5) |
| · of which `eco.structural` | ≈ 1.45 MB | | 55 observers × 55 polities × 6 × ~80 B [V: computed]; WS-03 P-03-R2's figure |
| · of which `rnd.tech` + `rnd.repeatable` | ≈ 0.49 MB | | WS-05 P-02c (0.49 MB at 6 observers), + P-02b (≈ 4 kB) |
| · of which `wld.deposits` | ≈ 1.24 MB | | WS-08c §4.12 (v0.4): ≤ 282 subjects (82 Earth + 2 × 100 off Earth) × 55 × ~80 B = 1.2408 MB [V: computed]; the bound equals the `max_candidates` ceiling, so no further reserve is held for it (P-02-S3; supersedes P-02-K2's 0.98 and 1.11 MB) |
| · of which `force.intel` | ≈ 0.16 MB | | 6 × 55 × 6 × ~80 B (WS-11 P-02h) |
| · of which `dip.polity` + `dip.compliance` | ≈ 0.16 MB | | 6 × 55 × 6 × ~80 B (WS-06 §3.6) |
| · unassigned reserve (WS-04, latent-colony beliefs) | ≈ 1.0 MB | | remainder of the 4.5 MB allocation: 4.5 − (1.45 + 0.49 + 1.24 + 0.16 + 0.16 = 3.50); was 1.4 MB before `wld.deposits` rose by 0.40 MB |
| Polity-level breakdowns | ≈ 0.92 MB | ≈ 0.92 MB | D2 method, v1.6 (P-02-G3): per HF polity WS-04 ≈ 85 kB (≈ 230 `Tracked`, WS-04 §9.2) + ≈ 200 other `Tracked` × 240 B ≈ 48 kB; × 6, + 49 macro × 10 × 240 B |
| `force` | ≈ 2.2 MB | ≈ 3.6 MB | WS-11 FRC-141: 2.0 MB at 6 polities, + contact logs ≤ 0.20 MB (P-02-F2, WS-11 §4.14.3); wartime + 4 force-promoted polities × 300 units (≈ 1.4 MB, v1.5's increment) |
| `dip` | ≈ 0.14 MB | ≈ 0.14 MB | WS-06 §3.2 (v0.4, incl. rebel ops and ≈ 11 kB of sightings) |
| `resources` + `space` | ≈ 0.24 MB | ≈ 0.24 MB | WS-08b §4.12 (`space` ≈ 125 kB) + WS-08c §4.12 v0.4 (`resources` ≈ 115 kB with the strategic state and outages of P-02-K2; computed at 152 deposits, and the extra 30 add ≈ 2–3 kB [D]) |
| `observations` (this tick) | ≈ 0.15 MB | ≈ 0.15 MB | §3.2 (v1.6, P-02-U1) |
| `engagements` | ≈ 0 | ≤ 0.3 MB | WS-07 CBT-093 |
| `control` | < 0.5 kB | < 0.5 kB | WS-07 CBT-093 |
| **Total** | **≈ 8.15 MB** | **≈ 9.85 MB** | within 16 MB (v1.6: ≈ 8.1 / 9.8) |

Check: peacetime 4.5 + 0.92 + 2.2 + 0.14 + 0.24 + 0.15 = 8.15; wartime 4.5 + 0.92 + 3.6 + 0.14 + 0.24 + 0.15 + 0.3 = 9.85 (`control` < 0.5 kB adds nothing). The beliefs row is the 4.5 MB allocation, which S3's +0.40 MB leaves unchanged because it comes out of the reserve.

Headroom is ≈ 6.15 MB in the wartime case even with the belief allocation fully used; ARC-090's wartime variant measures it. **Worst reading (v1.7):** if S3's 0.40 MB were counted on top of the allocation instead, the totals would be ≈ 8.55 / 10.25 MB and the wartime headroom ≈ 5.75 MB; with P-11-A2's suggested `force` share of ≤ 4.0 MB as well, ≈ 10.65 MB and ≈ 5.35 MB. The 16 MB snapshot holds at 6 HF under all three readings. **Not in the table:** the static `Truth`, `map` and `sol`, which are part of every `World` value and so of ARC-090's measured postcard size. At the v1.7 bound `sol` is ≈ 55 kB [D: 1,934 edges × ~24 B, 89 nodes × ~21 B, 68 bodies × ~100 B]; the rest is small against the headroom, and the bench measures the whole `World`. P-02-S4 (off-Earth beliefs for the 6 high-fidelity polities only, −0.78 MB) is not adopted (§9.1). The ≤ 55 count is an upper bound: latent colonial polities that are not yet independent may hold lazily initialized beliefs (WS-03 P-03-R2), which only lowers the figures. The wartime `force` estimate (≈ 3.6 MB) passes WS-11's 3.3 MB FRC-141 share, which was set at 4 HF; WS-02's total still fits, and P-11-A2 asks WS-11 to move its share with its 6-HF bench (#232).

Tick-time recheck (v1.6, P-02-R6). The budget table was sized in v1.4 for 6 high-fidelity polities (40 macro), and v1.5 only noted that 4 cost less, so going back to 6 changes no row. The owners' shares already hold at 6: WS-03 keeps 20 ms (≈ 3 ms per HF polity, P-03-R3), WS-06's D2 budget counts the player as one of six HF deciders (WS-06 §3.8, §4.13), WS-11 benched 6 before v1.5 (FRC-141 moves back to 6, #232). The v1.6 additions add no stage and ≪ 1 ms: I1 moves its list into `World` (P-02-U1); the `Recorder` row (≈ 300 values and a notification filter) is written by `History` outside the tick (P-02-U3); `TickReport` reuses the R1 gate call and the tick's events (P-02-U2); `validate_orders` and `advise` run between ticks. The risk carried from v1.4 stays: force-only promotion can add up to 1,200 units to WS-11's 1,800 Core units at 6 HF (+67%), and the 5 ms margin absorbs an overrun until FRC-141's 6-HF wartime bench reports. v1.7 adds no stage and no row: outages and the strategic feeds are WS-08c R2 work inside the 5 ms WS-08 row (WS-08c §4.12: ≪ 0.1 ms); `gate`, `play` and the `NoteLog` run outside the tick; the larger Sol graph (≤ 1,934 edges) is searched only by WS-08b's path queries, which WS-08b budgets (WLD-099).

## 6. Content/data

The schemas themselves belong to each WS. WS-02 fixes only these:

- `content/scenarios/<id>.ron`: `Scenario { id, map: String, setting: String, start: (year, month), end: (year, month), overrides: [Override] }`. `start` is the only source of the calendar (copied to `header.start`, ARC-054) and `end` sets `header.end` (§3.3 end of run; v1.6); 1955 is the only Core start (D-11), later starts are Full content.
- `enum Override { AiHigh(u8) }` (v1.6, P-02-W4, accepted with change; ARC-056): `AiHigh(n)`, n ≤ 5, replaces `Setting.ai_high` (WS-08a D13) at worldgen. Tests, fixtures, G1 and CI smoke run the shipped setting at 3 through a scenario that carries `AiHigh(3)` (P-08a-A1), instead of a `--ai-high` CLI flag. The scenario is content, so it is in the content hash and `Save::start_world` regenerates the same start with no new header field; a CLI flag would have needed one. Further overrides are added by spec revision.
- Optional and required files (as built, M4d, #117(h)): `start.ron` and `bodies.ron` are required; status, claims, subjects, alliances, region names, deposit start, gen rules, surveys, space files, resource kinds and size classes may be absent (empty).
- UI-only files (front end only, outside the content hash; v1.6, P-02-W3, §3.6): `content/maps/<map>/display.geojson` (WS-08a), `content/settings/<s>/flags/*` (WS-08a), `content/settings/<s>/offices.ron` (WS-09 §6.1)
- Gate plans (v1.7, P-02-V1): `content/gates/g1.ron` and `g2.ron`, with the `GatePlan` schema owned by WS-10 §6, are read by `orchestra gate` in the `cli` crate only. `sim-core` never opens them, so they are outside the canonical parsed content and the content hash: editing a band range changes a verdict and invalidates no save.
- `content/maps/earth/regions.ron`: `[Region { id, name, lat, lon, terrain, ... }]`, `edges.ron`: `[(from_id, to_id, RegionEdge { kind, cost, chokepoint })]` (`chokepoint` optional, default empty; added in v1.1 per WS-08a OQ-W2)
- `content/settings/<setting>/polities/*.ron` (one per polity), `ownership.ron`: `[(region_id, polity_id)]`, `start.ron`: start values keyed by polity ID
- `content/maps/sol/bodies.ron`, `transfers.ron`, `gen_rules.ron`: template bodies with their nodes, override/Lagrange edges, and hypothetical-body rules; WS-08b defines the seeded variant
- `content/core/resources/{kinds, size_classes, body_deposits, surveys}.ron` and `content/maps/earth/resources.ron`: resource kinds and deposits (WS-08c §3.1; v1.6, P-02-S1); `content/settings/<setting>/deposit_start.ron` (WS-08a)
- `crates/sim-core/tests/content/`: a minimal test setting (3 polities, 6 regions, 4 bodies, 5 techs) used by every ARC test. The 4 bodies are a star, a planet, a moon of that planet, and a small body (v1.2, P-02f; WS-08b WLD-063/066). It has two scenarios on the same setting: the default and one starting 1980-01 (v1.5, ARC-054)

## 7. Verification

- Unit and integration tests named `arc_NNN_*`, one or more per requirement.
- Stub subsystems in `sim-core/src/stubs.rs` (test feature only): each writes one `Tracked` per polity per stage with a random-walk breakdown. They exercise the pipeline, RNG, breakdowns, tiers and hashing before any real model exists.
- CI: `fmt --check`, `clippy -D warnings`, `test`, the ARC-002/003 dependency checks, the ARC-004 and ARC-054 `grep` checks, the ARC-060 double-run hash comparison, and `bench` against the ARC-090 CI threshold. From v1.7 CI also runs the ARC-073 scripted-session test with the other CLI integration tests; the `gate` tests are WS-10's (VV-003, 030, 031, 032).
- Stubs also raise one notification of a stub kind per stage (one stub kind with `deadline: Some(Dip)`), run a stub `AiPolicy` per `Subsystem` and a stub gate, so ARC-027–029 and ARC-110–112 run before the real subsystems exist.
- CI also runs the ARC-005 front-end allowlist check once `app/package.json` exists (M7).
- Determinism scope (OQ-A1 closed: no): bit-identical results are guaranteed for the same target triple and the same build. `f64` transcendental functions (`ln`, `exp`, `powf`) come from the platform math library and may differ across platforms [R], and `rand_distr` uses them. Development is on Windows and CI is on Linux, so every determinism test compares runs *on the same platform*. Tests never compare a Windows result to a Linux golden value, except for the platform-independent cases ARC-031 lists.

## 8. Open questions

| ID | Question | Default if unanswered |
|---|---|---|
| OQ-A1 | Is cross-platform determinism needed (e.g., shared saves between Windows and Linux, or MP lockstep)? If yes: route all transcendental functions through the `libm` crate and replace `rand_distr` samplers with in-house ones. | **Closed (2026-11-25): no.** Same-platform only; §7 and ARC-031/062 adjusted for Windows dev + Linux CI |
| OQ-A2 | Is the 12-tick ring and 12-tick autosave interval right for "why did X change?" UX (WS-09)? | **Closed:** both are user settings from {1, 2, 3, 6, 12, 18, 24}, default 12; keep the newest 3 autosaves; user saves persist (§3.5, ARC-046) |
| OQ-A3 | Reference hardware for SYS-008. | **Closed:** Ryzen 7 5800H, 16 GB DDR4-3200, Windows 11 (§5) |
| OQ-A4 | Should `Aggregates` include government debt and treasury from the start, so WS-06 AI can compare fiscal strength across tiers? | **Closed:** wait. The WS-03 spec must add debt and treasury to `Aggregates` (done: WS-03 ECO-004 adds `gov_debt`, `treasury` and `gdp_official`, all public; §3.8 v1.6) |
| OQ-A5 | ConOps §7 says the architecture is to be confirmed in an ADR during WS-02. ADR-0004 does that; ConOps §7 should cite it and drop "provisional". | **Closed:** ConOps §7 edited in this PR, effective when the PR is approved |
| OQ-A6 | Unit-level state (~1,800 units × readiness/strength/experience) would multiply the D2 inline-breakdown estimate several-fold and push the snapshot ring past 64 MB. Should unit-level variables store plain values and build breakdowns on query (stock form: the previous snapshot's value + this tick's flows), keeping inline breakdowns for polity-level aggregates only? | **Closed: yes**, via the `Lazy` type with capture replay (§3.5), with ARC-044 proving equivalence to inline storage. D2, ADR-0007, §5 and ARC-090 updated. Unit rollups (`military_power`) stay `Tracked`; "why did it change?" uses `explain_change` (ARC-045) |
| OQ-A7 | ConOps OQ-11: which notification kinds are always on for interrupts, and the default advance tick cap? | **Answered (v1.5) [D]:** every `Critical` notification visible to the player is always on; cap default 12 ticks from {1, 3, 6, 12, 24, 60} (§3.3). Owners choose which kinds are `Critical`; WS-09 may change the defaults. ConOps OQ-11 closure proposed as P-CON-A1 |

## 9. Proposals

### 9.1 Inbound proposals answered

**v1.7 (owner revision #495, 2026-12-15).** Each new order variant and kind was checked against ARC-027 (registered kind, owner tag in `TAGS`, severity, audience, link or event), ARC-028 (`OrderKind::subsystem`: the rule gives the variant's subsystem, D1 rejects a player order while that subsystem is `Auto`) and ARC-029 (`KindDef.deadline`: only a decision that the player's silence settles gets one). No text of ARC-016, 027, 028 or 029 changes: the stub fixtures raise every registered kind, and the owners' increments add their own cases.

| ID | From | Decision | Where |
|---|---|---|---|
| P-02-S3 | WS-08b | Accepted (binding): ARC-090 bench at bodies ≤ 68, nodes ≤ 89, directed edges ≤ 1,934, deposits ≤ 182 (≤ 282 `wld.deposits` subjects); §5 `wld.deposits` ≈ 1.24 MB, superseding P-02-K2's 0.98 and 1.11 MB. §5 re-totalled: ≈ 8.15 / 9.85 MB (the 0.40 MB comes out of the belief reserve, 1.4 → 1.0 MB, and `resources` rises 0.03 MB). The 16 MB snapshot holds at 6 HF: worst reading ≈ 10.25 MB, and ≈ 10.65 MB with P-11-A2's 4.0 MB `force` share | §5, ARC-090 |
| P-02-S4 | WS-08b | **Rejected** (non-binding). It would save 0.78 MB (`wld.deposits` 1.24 → 0.46 MB) but nothing needs it: ≥ 5.3 MB of headroom remains under every §5 reading. It would also add a slice-length rule for macro observers (§3.2 row 4 "hold it" and ARC-016(b) change), one public belief record per published body, and an initialization of the missing slice when a macro polity is promoted. Reopen if `bench` reports a `World` above 12 MB at 6 HF (75% of the budget); the change would be storage only, but after M4g it costs a second format bump | §5 |
| P-02-K2 | WS-08c | Accepted: `wld.supply_disruption` and `wld.strategic_shortfall` in the kind index (Warning, Core, source `"wld"`, no `deadline`, never Critical, so they stop `advance` only if selected); `SetStockpileTarget { tag, months }` is `Spc` by the §3.3 rule, recorded in the new order index; memory per P-02-S3 plus `resources` ≈ 115 kB. K2's bench figures (≤ 152 deposits, ≤ 52 bodies) are superseded by P-02-S3 | §3.3, §5, ARC-090 |
| P-02-T2 | WS-05 | Accepted: six kinds registered, five Core and `rnd.multiyear_liability` Full (WS-05 now 29 kinds, 3 Full). None gets a `deadline` (WS-05 asked for none). One flag: `rnd.requirement_at_risk` is raised Critical below P(meet) 0.2 (WS-05 §3.11 table, WS-09 §4.12.3), always on under ARC-029(a), yet WS-05 §4.13.8 item 4 gives the AI a default answer when `Rnd` is `Auto`, the case `deadline: Some(Rnd)` exists for. P-05-A3 asks WS-05 | §3.3 index, §9.2 |
| P-02-V1 | WS-10 | Accepted as WS-10 v0.1 §8.2 specifies, Core (VV-030). No new ARC row: the tests are VV-003, 030 and 032, and ARC-071 now names `gate`. The plan files are RON, so `cli` lists `ron` and `serde` directly (§3.1) at the versions already pinned; ARC-002 and ARC-003 check `sim-core` and are unaffected. Plans are outside the content hash (§6) | §3.1, §3.9, §6, ARC-071 |
| P-02-R7 | WS-01 | Accepted with changes; Core [D] confirmed. By the tiering test alone the console would be Full, but ConOps v0.9 §10 makes PT-1 a gate before M5 completes and the console its only front end before M7. Changes: (1) `--player` is required: with `player: None` there is no view to show, and headless play is `run`; (2) the note stream needs `sim-core` storage, so `History::note` and `notes` and a `NoteLog` save section ride the one format bump, outside `World` and the hash (§3.5, §3.7); (3) `advise <subsystem>` is added, since PT-1 allows Advisor mode and `delegate … advisor` has no other viewer; (4) orders are typed as the `serde_json` form of `OrderKind`, which needs no dependency; (5) `confirm` signs the tray and `advance` submits it; (6) `why` honors WS-09's own-and-public `list_vars` filter (WS-09 §3.3), tested like UI-020. Open for WS-09: whether that filter lists true `agg.gdp`, since the player is to see official statistics only (F-37); the console inherits the answer (P-09-A2) | §3.5, §3.7, §3.9, ARC-073 |

**v1.6 (response cycle 2026-12, wave 2).** Kinds rule, one decision for every kind request: each owner registers its kinds in `notify::KINDS` with its own increment's PR (§3.3 already said so); WS-02 adds the §3.3 kind index, the `deadline` flag and the per-notification severity rule, not one row per kind. Order variants follow the §3.3 subsystem rule.

| ID | From | Decision | Where |
|---|---|---|---|
| P-02-R6 | WS-01 (D-17a) | Accepted: Core = player + 5 HF AI; the 6-HF case is the SYS-008 gate; ≤ 100 ms holds (budget rows were sized at 6 in v1.4); snapshot ≈ 8.1 / 9.8 MB with the v1.6 additions; tests and smoke at `ai_high` 3 | §5, ARC-090 |
| P-02-T1 | WS-05 | Accepted per the kinds rule (23 `rnd.*`, 2 Full). WS-05's two Core Criticals stop the clock under OQ-A7; P-05-A2 asks WS-05 to confirm or downgrade | §3.3 index |
| P-02-G1 | WS-04 | Accepted: 15 `gov.*` kinds per the rule; `SetConscriptionTerms` is `Gov` by the subsystem rule; `BlockReason::LawForbids` is WS-04's type, re-exported | §3.3 |
| P-02-G2 | WS-04 | Accepted: `validate_orders` returns `GatePreview`; placement: a session call on `&World` (WS-04's recommendation), own polity only | §3.3, ARC-110 |
| P-02-G3 | WS-04 | Accepted: six more `gov.*` kinds per the rule; D2 breakdown estimate raised (≈ 230 `Tracked`, ≈ 85 kB per HF polity) | §3.3 index, §5 |
| P-02-F1 | WS-11 | Accepted: 13 `frc.*` kinds per the rule; `SetRoe` is `Frc`; `ForcesAbsorbed`, `BaseInactive` events; R5b reads this tick's `dip.absorbed` | §3.3 |
| P-02-F2 | WS-11 | Accepted (text): `World.force` comment; §5 `force` row + 0.20 MB at 6 HF | §3.2, §5 |
| P-02-C3 | WS-07 | Accepted: 5 `cbt.*` kinds per the rule | §3.3 index |
| P-02-K1 | WS-08c | Accepted: 7 `wld.*` kinds per the rule | §3.3 index |
| P-02-S1 | WS-08b | Accepted (text): `resources` and `wld.deposits` cite WS-08c; `TAGS` `("wld", "WS-08c")`; `DepositId` WS-08c's; content list. The code rename in `rng.rs` rides with #135 | §3.2, §3.3, §3.4, §3.5, §5, §6 |
| P-02-S2 | WS-08b | Accepted: 6 `spc.*` kinds per the rule | §3.3 index |
| P-02-D4 | WS-06 | Accepted as amended in WS-06 v0.4: (a) mode stays in `header.delegation`; `SubsystemSet`; D2 calls as WS-06 §3.7; (b) `advise` returns `ai::advise`, purpose ADVISE (9) on a throw-away factory; (c) `SetRebelSupport` is `Dip`; (d) `dip.*` kinds per the rule; always-on: Critical raises plus the new `deadline` flag for the three decisions silence settles, which needed a WS-02 rule change; `dip.war_declared` stays Critical only for principals (P-06-A2); (e) SIGHT (10) is WS-06's purpose. Also corrected `dip.compliance` to 3 subjects (WS-06 v0.3) | §3.2, §3.3, §3.4, ARC-016, ARC-028, ARC-029 |
| P-02-D5 | WS-06 | Accepted: `DipView` filters `rebel` by supporter and `sightings` by observer | §3.8, ARC-012 |
| P-02-E1 | WS-03 | Accepted (Core): `econ()`; `own()` now returns `OwnAggregates` (a `&Aggregates` can't hide the true `gdp`) and `own().gdp`/`other(p).gdp` read `gdp_official`; `Aggregates` lists WS-03's three public fields | §3.8, ARC-012 |
| P-02-U1 | WS-09 | Accepted with one change: `World.observations` (this tick, written by I1); no `tick` field on `Observation`, since the snapshot dates it; ≈ 0.15 MB | §3.2, §3.3, §5, ARC-017 |
| P-02-U2 | WS-09 | Accepted: `TickReport` (also the player's own orders' gates) and pure `validate_orders` (with P-02-G2) | §3.3, ARC-110 |
| P-02-U3 | WS-09 (amended v0.2) | Accepted: `Recorder` with series and the player-visible notification log, in `History` and in saves, outside `World` and the hash; ≤ 8 MB per run, not in the snapshot | §3.5, §3.7, §5, ARC-111 |
| P-02-U4 | WS-09 | Accepted: front-end allowlist (milsymbol 3.0.x MIT, `@playwright/test` 1.65.x dev-only, four OFL fonts) | §3.1, ARC-005 |
| P-02-U5 | WS-09 | Accepted: `Stop::EndOfRun(EndReason)`; `header.end` from `Scenario.end`; `History` refuses past it; pipeline and CLI unbounded | §3.2, §3.3, §6, ARC-112 |
| P-02-W3 | WS-08a | Accepted: UI-only files registered in §6, outside the content hash; `flag`, `color` skipped in the canonical form | §3.6, §6, ARC-055 |
| P-02-W4 | WS-08a | Accepted with change: WS-08a's alternative, `Scenario.overrides` entry `AiHigh(n)`, not a `--ai-high` flag: the scenario is content, so replay regenerates the same start without a new header field. P-08a-A1 asks WS-08a for the `AiHigh(3)` scenario | §6, ARC-056 |

**v1.5.**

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
| P-03-A1 | WS-03 §3.11 (truth) | Read `worldgen_stream(seed, polity_id, purpose)` as `WorldgenRng::stream({tag: "eco", id: polity_id, purpose})` | §3.4 tag namespace (#79) | applied (WS-03 v0.8) |
| P-04-A1 | WS-04 (truth draws) | Same, with tag `"gov"` | §3.4 (#79) | applied (WS-04 v0.6, text) |
| P-05-A1 | WS-05 §4.1.2, §4.11 | Same, with tag `"rnd"` | §3.4 (#79) | applied (WS-05 v0.5) |
| P-08b-A1 | WS-08b §4.2 G-2/G-3/G-8, §4.8, §4.11 | Same, with tag `"wld"`. The public start observation per deposit (`P_PUBLIC`) is drawn once and copied to every polity, never re-drawn, so the ARC-035 duplicate check passes | §3.4 (#79), ARC-035 | applied (WS-08b v0.6 with tag `"spc"` for Sol; WS-08c v0.1 `"wld"`) |
| P-11-A1 | WS-11 FRC-141 | Extend the bench to the wartime variant (4 force-promoted macro polities × ~300 units): R5b + R6b ≤ 5 ms and `force` ≤ 3.3 MB. v1.5: at Core counts the expected `force` is ≈ 2.7 MB, so 3.3 MB stays a safe cap | §5 recheck | applied (WS-11 v0.5, FRC-141) |
| P-06-A1 | WS-06 §3.7 | `ai::decide` takes the set of subsystems to run (`SubsystemSet`): all six for an AI polity (`dip` only for macro), the player's `Auto` set in D2, and one subsystem for `advise`; the player's `Strategy` is computed from the player's beliefs whenever the player has any non-`Manual` subsystem (D-18(f)) | §3.3 delegation (P-02-R3) | applied (WS-06 v0.4) |
| P-CON-A1 | ConOps §11 | Close OQ-11 with WS-02 OQ-A7: always-on = every `Critical` notification visible to the player, **plus (v1.6) a kind registered with `deadline: Some(s)` while the player's s is not `Auto`** (WS-06's three decisions; matches P-CON-U2); cap default 12 ticks, set {1, 3, 6, 12, 24, 60} | P-02-R3, P-02-D4(d) | proposed (v1.5; amended v1.6); in #137 |
| P-05-A2 | WS-05 §3.11 | Confirm that `rnd.dead_end_consensus` and `rnd.delivery_halted` should stop the clock for the player (`Critical` is always on, OQ-A7, which WS-05 v0.5 wrote before P-02-R4 landed); if not, raise them as `Warning` with ● (on by default, deselectable). Text only | §3.3 always-on | proposed (v1.6); #281 |
| P-06-A2 | WS-06 §3.9 | Raise `dip.war_declared` as `Critical` only when x is a principal and as `Warning` when x is an ally that isn't (its decision is `dip.casus_foederis`); register `dip.casus_foederis`, `dip.crisis_demand`, `dip.peace_offered` with `deadline: Some(Dip)` (no severity change). Text only | §3.3 per-notification severity and `deadline` | proposed (v1.6); #282 |
| P-08a-A1 | WS-08a §3.1, §6 | Ship a scenario on the DATE setting carrying `overrides: [AiHigh(3)]` (name WS-08a's, e.g. `date_1955_ai3`) for tests, fixtures, G1 and CI smoke, in place of P-02-W4's `--ai-high` flag; content goes with #153 | P-02-W4 answer | proposed (v1.6); #283 |
| P-09-A1 | WS-09 §3.3 | Align the IPC to v1.6: `validate` and `gate_preview` both call `validate_orders` (`Result<GatePreview, Rejection>` per order); `sign` returns `advance`'s `TickReport`s; `belief` takes evidence from `World.observations` in the ring (no `tick` field: the snapshot dates it) and replay beyond it; `series` and the cable archive call `History::series` / `notification_log` after `record(keys)`; `Stop::EndOfRun` as P-02-U5. Text only | §3.3, §3.5 | proposed (v1.6); #284 |
| P-11-A2 | WS-11 FRC-141 | Bench at 6 HF (player + 5) and its wartime variant; WS-02's wartime `force` estimate at 6 HF is ≈ 3.6 MB (2.0 + 1.4 promoted + 0.20 contacts), above the 3.3 MB share set at 4 HF: set the share from the 6-HF bench (WS-02 suggests ≤ 4.0 MB [D]; the snapshot total stays ≤ 10.2 MB) | §5 recheck (P-02-R6) | proposed (v1.6); #232 |
| P-05-A3 | WS-05 §3.11, §4.13.5 | Decide whether `rnd.requirement_at_risk` should be registered with `deadline: Some(Rnd)`. It is raised Critical below P(meet) 0.2, which is always on whatever the player's `Rnd` mode (ARC-029(a)), but §4.13.8 item 4 gives the AI a default answer under `Auto`, so an `Auto` player would be stopped for a decision the AI settles; with the flag, the Critical raise stops `advance` only while `Rnd` is not `Auto` (P-02-D4(d)). Either way, add the kind's Critical case to §3.11's "Critical kinds" paragraph, which names only two. Text only | ARC-029, P-02-D4(d), P-02-T2 | proposed (v1.7); #498 |
| P-09-A2 | WS-09 §3.3 (`list_vars`), §4.3.2 | State whether the player-filtered `list_vars` ("own and public") lists the true `agg.gdp` of the player's polity or only `agg.gdp_official`. The player sees official statistics only (F-37, ECO-104), and `explain` of the true key would show its breakdown. `orchestra play`'s `why` (ARC-073(d)) uses the same filter, so the answer binds both clients. Text only | P-02-R7, P-02-E1, ARC-073 | proposed (v1.7); #499 |
