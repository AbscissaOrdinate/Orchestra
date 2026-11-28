# WS-07 — Combat
Status: Draft v0.1 · Parent: ConOps §3 (Combat, Munitions rows), §5 (P-2, P-3, P-4, P-6, P-7, P-9, P-10), §6 Combat row, SYS-002, SYS-004, SYS-006, SYS-008, SYS-009 · Depends on: WS-02 v1.3 (§3.2, §3.3 R6/R6b, §3.4, §3.5, ARC-024, §5), WS-11 Draft v0.3 (§3.5, §4.3, §4.7.3, §4.8, §4.10, §4.12–4.14, §8 P-07b/F1/F2, OQ-F7), WS-05 Draft v0.4 (§3.6, §4.6.4, §4.6.6, §8 P-07a, P-SAL), WS-08a Draft v0.3 (§3.2, §4 rules 4–5), WS-08b Draft v0.4 (§3.2, §4.9.6–4.9.8, §8 P-07a), salvo note v0.3 (`docs/research/salvo-model.md`), Lanchester note v0.1 (`docs/research/lanchester-ground.md`) · Last updated: 2026-11-28

Tags: **[V]** verified (source linked, or computed and reproducible) · **[R]** recalled, not checked · **[D]** design choice (tuned in the M2(f) combat prototype, `prototypes/combat/PLAN.md`).

Requirement prefix: `CBT`. This spec turns the two research notes into one contract. Where it says "salvo §n" or "Lanchester §n" it adopts that section as written, except for the changes listed here; the notes stay the derivation record.

---

## 0. Design intent: what the system should teach

1. **The force you built is the force you fight with.** Combat consumes the structured unit view and nothing else. There are no combat bonuses that aren't in templates, designs, doctrine, readiness, supply or experience.
2. **Magazines and channels are strategy.** Saturation, running out of anti-ship missiles, and interceptors that cost more than the threats they kill come out of inventory state, not scripts (salvo §7).
3. **Seeing first wins.** Detection decides who fires first, so ISR, signature and EW matter more than raw firepower in naval, air and space fights (Armstrong 2014, salvo M-8).
4. **Ground is held, not scored.** Territory changes only when ground units take a region and nobody is left to hold it. Air and missile power shape the ground fight; they don't occupy.
5. **Outcomes are uncertain but explainable.** Every loss traces to a shooter, a munition class and a hit count (P-3), and the same kernels give the AI a deterministic forecast to reason with (P-2).

## 1. Purpose & scope

WS-07 resolves engagements between hostile forces once per monthly tick, in stage R6, and applies region control in R6b. It owns the engagement generator, two stochastic kernels (salvo for naval, air, space, air/missile defense and strikes; Lanchester for ground maneuver), their deterministic `forecast` mode, a macro-tier reduced form, the combat content matrices and the per-region `control` block.

**In (MVP):** salvo kernel with hard and soft kills, munition classes and lots (≤ 2 per class), slim EW and subsurface (salvo §5–§8); Lanchester square/linear with weapon × composition lethality, fires, suppression, acquisition-time EW and frontage (Lanchester §4–§6); cross-domain pairings; space engagements per WS-08b §4.9.8; region control and capture; `EngagementRecord`s; `forecast`; macro reduced form.

**Out:** any tactical layer (positions inside a region, ranges in km within an engagement, maneuver beyond withdrawal); nuclear exchanges (WS-11 §4.11.3: use is an event); cyber, ESM and DEW beyond the salvo §6 terms; orbital bombardment of Earth targets (no `OrbitToSurface` reach in WS-08b); imperfect BDA (salvo G-4); area-fire salvo variants (salvo G-9); aircraft destroyed on the ground; entrenchment over time; insurgency (Lanchester GL-6); deciding wars, peace or ownership transfer (WS-06).

## 2. Decisions

| # | Decision | Recommendation |
|---|---|---|
| D1 | Round structure inside a monthly tick | **Fixed phases per tick: space → sea → land salvo → land ground → control. Salvo engagements run `R_max = 3` rounds (salvo F-3); ground engagements run `n_sub = 4` sub-rounds (≈ weekly, Lanchester OQ-L5). One engagement per (war, cell) per tick; each unit fires in at most one cell per tick.** |
| D2 | Engagement generator | **Cells are land regions, sea zones and Sol nodes. Units are hostile only across sides of an active WS-06 war. A cell's engagement is joined when an initiator (by posture, §4.2.3) detects a legal target (search draw, §4.2.4). Non-initiating fast units may evade on their own side's forecast. Ground units always meet in a contested region.** |
| D3 | Cross-domain pairing and kernel selection | **Anything fired from a mount, and anything intercepted by a layer, is salvo. Only ground maneuver fire (`GroundStats.o[w]`) is Lanchester. Salvo hits on ground units convert through the shared lethality matrix K and staying power before the ground phase (G-6). Target classes become content rows with a fixed `medium`; legality is content (§4.3).** |
| D4 | Region control (OQ-F7) | **WS-07 decides and owns it: a new world-level `control` block written in R6b. A land region flips when attacking ground units remain at the end of the ground phase and no defending ground units do. Sea zones are never controlled. WS-06 owns ownership transfer at peace.** |
| D5 | Forecast fidelity vs. cost | **Moment propagation through the same kernel code (mean and variance per count, clipped-normal moments at every min/clip), not naive expectation. Same cost as one stochastic pass, no RNG. Output includes p_win = Φ(μ/σ) of the loss-share margin. Validated against Monte Carlo over a Latin hypercube; a fixed-seed 16-trial fallback is kept in reserve (OQ-C4).** |

### 2.1 Options and trade-offs (condensed)

**D1 — Time step.**
(a) One engagement per pairing per tick, fixed rounds. Cheap and legible; a month of fighting compresses into a few pulses.
(b) Sub-ticks for the whole theater (e.g., weekly phases, each re-running the generator and movement). More faithful to tempo; 4× generator cost and it re-opens movement, which WS-11 owns in R5b.
(c) Event-driven continuous time. Out of scope for a thin system.
→ (a), with a fixed domain order. Sea control before strikes ashore, and air and missile strikes before the ground fight, reproduce the dependence of ground attrition on air sorties that Fricker found in the Ardennes data [V: Lanchester §2]. Aircraft re-strike within a tick through `sortie_rate`, which is already per engagement (salvo §8.2). Ground pacing is n_sub = 4 sub-rounds; sustained campaigns emerge from consecutive ticks, with the break rule ending a lost battle inside the month.
The "fires in at most one cell" rule removes a per-unit round budget across engagements: a unit's **active cell** (where its mounts fire) is its Strike target or air operating region if set, else its location (§4.2.2).

**D2 — Who meets whom.**
(a) Everything hostile in a cell fights every tick. Submarines fight as often as surface ships, which the salvo note flags as wrong (§8.5), and nothing ever avoids battle.
(b) **Posture initiative × detection draw.** Initiative comes from postures WS-11 already has; detection is a search-theory rate in total sweep over signature. Submarines appear rarely, ISR buys contacts, and garrisons don't sortie.
(c) Full search-and-evasion game. Too heavy.
→ (b). Evasion is allowed only to mobile non-ground units that saw the initiator first and are at least as fast, and only when their side's forecast says they'd lose. Ground units can't evade: holding ground is the point, and they leave only by breaking (§4.7).

**D3 — Pairing and kernels.**
(a) Pairing table hard-coded per (domain, domain). Brittle against content (P-6).
(b) **Kernel by mechanism:** mounts and layers → salvo; ground maneuver offense → Lanchester. Which targets a munition can hit is the content `legal` matrix; which medium a target class lives in (surface, subsurface, air, ground, space, facility) drives detection and reach in code.
→ (b). Every cross-domain case in §4.3 falls out of it. WS-05 P-07a's rotary attack hulls deliver "Lanchester support fires against ground units" as salvo supporting fire into the ground step, which is how the Lanchester note already handles CAS (L-2, Taylor 1980 additive supporting fire). The effect is the one P-07a asks for; the mechanism adds the air-defense exposure that a Lanchester `o[w]` term wouldn't have.

**D4 — Region control.**
(a) WS-06 decides control from war outcomes. WS-06 doesn't exist yet, and control would lag combat by a tick and need a second model of who is winning.
(b) WS-11 decides. It owns units, not territory.
(c) **WS-07 decides from the ground engagement it just ran, and owns a small `control` block written in R6b.** One writer, same-tick effect, and the rule is a direct consequence of combat. WS-02's one-writer-per-block-per-stage rule holds; WS-07 gains an R6b function (P-02-C1).
→ (c). WS-06 keeps everything political: who is at war, peace terms, and ownership transfer, which it hands to WS-07 as settlements (P-06-C1).

**D5 — Forecast.**
(a) Closed forms only (Armstrong single-salvo normal approximations, Lanchester ODE). Cheapest, but neither covers layers, lots, multiple rounds or frontage.
(b) Naive mean-field: replace each draw by its mean. Same code path, but wrong where it matters: the Armstrong degenerate case gives 0.100 expected survivors against a Monte Carlo 0.512 [V: computed, §4.9], because min/clip at staying power is where battles are decided.
(c) **Moment propagation:** carry (μ, σ²) for each count and use clipped-normal moments at each min/clip. Same case: 0.518 vs 0.512 [V: computed]. It is Armstrong's own approximation, generalized to the full kernel.
(d) Fixed-seed small Monte Carlo (16 trials). Deterministic and accurate, 16× the cost.
(e) Learned surrogate. Opaque, needs retraining whenever content changes.
→ (c), with (d) as the fallback if the prototype's accuracy targets fail (OQ-C4).

## 3. Interfaces

### 3.1 Stage placement (WS-02 §3.3)

| Stage | WS-07 function | Writes | Reads (stage-start unless noted) |
|---|---|---|---|
| R6 External | `cbt::resolve` | `engagements` (this tick only) | `force` via `combat_view`, `combat_view_as_seen`, `base_view`, `isr_coverage` (R5b-committed); `space.positions` (R5b-committed); `facility_view` (WS-08b); WS-06 `wars`; `control`; map; content |
| R6b Losses | `cbt::apply_control` (new, P-02-C1) | `control` | `engagements` (R6), WS-06 `settlements` (stage start) |
| D1/D2 | `cbt::forecast` (pure, no RNG, no `World`) | nothing | caller-supplied views |

WS-06 also runs in R6. Because every R6 function sees the same stage-start `World`, a war that WS-06 declares in tick t produces its first engagements in tick t + 1 [D]. WS-11 (`force`) and WS-08 (`space`) apply the records in R6b; WS-07 runs its R6b function after theirs (P-02-C1), so captured bases and withdrawals are already applied when control changes are written.

### 3.2 Input contract (P-07b, accepted)

WS-07 reads `force` only through these WS-11 pure functions, `space` only through `positions` and `facility_view`, and never writes either block (ARC-024).

| Source | What WS-07 uses | Notes |
|---|---|---|
| `combat_view(world, u) -> UnitCombatView` (WS-11 §3.5) | every field; `ground` for land units | Adopted as written, plus the additions in P-11-C1 |
| `combat_view_as_seen(world, viewer, u)` (new, P-11-C1) | evasion and Measured-doctrine forecasts | Same rollup with the viewer's `believed_stats` (WS-05 §4.6.4); s as true (perfect BDA, salvo G-4); r = 1, y = 1, x = 0.3 (nominal) [D] |
| `base_view(world, b) -> BaseCombatView` | facility targets on Earth | P-11-C1: `layers` hold intrinsic base defenses only (none in MVP); co-located batteries defend through their own unit layers, so nothing is counted twice |
| `isr_coverage(world, p, r)` | detection effort (§4.2.4), Lanchester `j_side` | As WS-11 §4.14.1; for Sol nodes, WS-07 uses the observer's spacecraft sensor sum at that node [D] |
| `space.positions` | node per spacecraft, `dv_stock` | WS-08b §3.2; `node: None` (Transit) is never engaged |
| `facility_view(world, f)` (new, P-08-C1) | space facilities as targets | `target_class` facility, `orbit_regime`, staying power from mass, no layers in MVP |
| WS-06 `wars(world) -> Vec<War { id, sides: [Vec<PolityId>; 2] }>` | hostility | Stub until WS-06 exists: scenario content `wars.ron` [D] |
| WS-08a map | region terrain, edges (kind, km), centroids, owner; `frontage` when P-08e lands | |

Salvo fields are salvo §8.1–8.5 with WS-05 `DesignStats` names (P-SAL accepted). Ground fields are `GroundStats { o[w], c[t], mobility, frontage }` (Lanchester P-11-L1, accepted in WS-11 v0.2).

### 3.3 Parameter-level hooks (P-07-F1, accepted)

Each factor enters exactly once, at the parameter it physically affects. `s` is strength (WS-11 §4.3.5), `r` readiness ∈ [0, 1], `y` supply ∈ [0, 2], `q = q(x)` ∈ [0.8, 1.5].

| Factor | Salvo kernel | Lanchester step |
|---|---|---|
| s | Launchers `rate·s`, ready airframes `aircraft·s`, layer channels `channels·s`; damage as Δs against staying power | engaged fire ∝ s; density d_v ∝ s |
| r | Employable fraction: multiplies the same three terms (`rate·s·r`, `aircraft·s·r`, `channels·s·r`); never staying power, signature or stock | multiplies engaged fire |
| y | Aircraft: `sortie_rate · min(1, y)`. Magazine units: none in-kernel; y acts through WS-11 reload (§4.8.3 there) | fire-rate coefficient g(y) = min(y, 1) + 0.05·(1 − e^(−max(0, y − 1)/0.5)) ≤ 1.05 |
| q(x) | Aim: p_hit = min(p_cap, σ_side·p_rel·q_shooter). Intercept: pk_eff = min(p_cap, pk·q_defender). Scouting: + ln q of the side's best-sensor unit in the detection margin | kill-efficiency multiplier on F |

`p_cap` = 0.98 [D]. Soft kill uses equipment ratings only (`ew`, `eccm`), with no q term [D]. This replaces salvo §8.1's ρ = readiness × supply and §5 step 3's ε. In Lanchester §4.1, ρ = r·g(y) and ε = q(x). Fixtures: g(0.25) = 0.25, g(1) = 1, g(1.5) = 1.031606, g(2) = 1.043233 [V: computed].

### 3.4 Output contract: `EngagementRecord` (P-07b, accepted with additions)

```rust
pub struct EngagementId(pub u32);                       // dense within the tick, in resolution order (§4.1)
pub enum Cell { Region(RegionId), Node(NodeId) }
pub enum EngKind { Salvo, Ground, Macro }
pub enum EndReason { Rounds, Break { side: u8 }, NoOffense, Unopposed, Evaded }

pub struct EngagementRecord {
    pub id: EngagementId, pub kind: EngKind, pub war: WarId, pub cell: Cell,
    pub sides: [Vec<PolityId>; 2], pub first_strike: Option<u8>, pub rounds: u8, pub end: EndReason,
    pub units: Vec<UnitResult>,          // sorted by UnitId
    pub bases: Vec<BaseResult>,          // WS-11 bases
    pub facilities: Vec<FacilityResult>, // WS-08b space facilities
    pub control: Vec<ControlChange>,     // filled only on Ground records and Macro front records
    pub macro_losses: Vec<MacroLoss>,    // Macro records only
    pub debris: Vec<(NodeId, f64 /* t */)>,
}
pub struct UnitResult {
    pub unit: UnitId, pub s_before: f64, pub ds: f64,   // 0 ≤ ds ≤ s_before; s_before = s after earlier records this tick
    pub destroyed: bool, pub captured_by: Option<PolityId>, pub withdraw_to: Option<RegionId>,
    pub spent: Vec<Spent>,                               // munitions by (holder, class, lot)
    pub cm_spent: u32, pub dv_spent: f64,                // dv: spacecraft maneuver and co-orbital attack
    pub hits: Vec<Hit>,                                  // received, by (attacker, class)
    pub overkill: f64, pub leakers: Vec<(u8 /* layer index */, u32)>,
    pub evaded: bool,
}
pub struct Spent { pub holder: Holder /* Unit | Base(BaseId) for aircraft */, pub class: MunitionClassIdx, pub lot: u8, pub count: u32 }
pub struct Hit { pub attacker: Attacker /* Unit(UnitId) | Base(BaseId) */, pub class: WeaponRef /* Munition(idx) | Ground(w) */, pub hits: f64, pub ds: f64 }
pub struct BaseResult { pub base: BaseId, pub d_damage: f64, pub captured_by: Option<PolityId>, pub hits: Vec<Hit> }
pub struct FacilityResult { pub facility: FacilityId, pub d_damage: f64, pub destroyed: bool, pub hits: Vec<Hit> }
pub struct ControlChange { pub region: RegionId, pub from: PolityId, pub to: PolityId }
pub struct MacroLoss { pub polity: PolityId, pub domain: ForceDomain, pub dp: f64 /* fraction of P_d lost */ }
```

Rules the appliers rely on:
- **Order.** Records are in resolution order. A unit can appear in several (for example a land salvo record, then a ground record). WS-11 applies them in record order with s ← s − ds, which telescopes exactly under its proportional rule (FRC-060): on_hand × Π(1 − ds_k / s_k) = on_hand × s_final / s_0. `s_before` lets WS-11 assert this (P-11-C2).
- **Bounds.** Σ ds over a unit's records ≤ its R6-start s. `destroyed` iff s after the record ≤ s_min (content, default 0) [D].
- **Withdrawal and capture** are WS-07 decisions that WS-11 applies: `withdraw_to` sets `location` and clears `path`; `captured_by` follows FRC-053/§4.8.1 there.
- **Explainability.** For each `UnitResult`, Σ_hits `Hit.ds` − overkill = ds exactly (within 1e-12). WS-11's `Lazy` s breakdown gets one term per record, labeled with the engagement and linked to it; the per-hit split is rebuilt by capture replay (WS-02 §3.5).

### 3.5 `control` block (OQ-F7, decided here; P-02-C1)

```rust
pub struct ControlState { pub controller: Vec<Option<PolityId>> }   // per region; None = the owner controls. Sea zones always None.
pub fn controller(world: &World, r: RegionId) -> PolityId;          // control[r].unwrap_or(owner(r)) for land; panics for sea zones
```

Readers: WS-11 passability and supply sources (P-11-C3: "owned region" becomes "controlled region"), WS-06 war assessment and settlements, WS-09 map. Every change emits `RegionControlChanged { region, from, to, engagement }`, which is the breakdown of this discrete variable (SYS-004).

### 3.6 `forecast` (P-07-F2, accepted)

```rust
pub struct ForecastInput<'a> {
    pub kind: EngKind,                              // Salvo or Ground
    pub sides: [&'a [UnitCombatView]; 2],
    pub bases: [&'a [BaseCombatView]; 2],
    pub cell: CellContext,                          // terrain, frontage, littoral flag, isr per side
    pub first_strike: FirstStrike,                  // Auto (detection contest on means) | Side(u8) | None
}
pub struct Forecast {
    pub ds: Vec<(UnitId, f64 /* mean */, f64 /* sd */)>,
    pub loss_share: [(f64, f64); 2],                // staying-power-weighted Δs / s0 per side: (mean, sd)
    pub p_win: [f64; 2],                            // Φ(μ_M/σ_M), M = loss_share[1] − loss_share[0]; p_win[0] + p_win[1] = 1
    pub spent: Vec<(UnitId, MunitionClassIdx, f64)>, pub rounds: f64, pub breaks: [bool; 2],
}
pub fn forecast(input: &ForecastInput, content: &CombatContent) -> Forecast;   // pure; no RNG; no World access
```

Callers choose the inputs: WS-11's `matchup_k` calibration passes true views of preset compositions; WS-06 AI and WS-07's own evasion and Measured doctrine pass `combat_view_as_seen` views (P-2). WS-11 fits k to logit(p_win) against ln(I_A/I_B) by least squares, not to binary outcomes (deterministic outcomes would make the logistic fit degenerate) (P-11-C4).

### 3.7 Inbound proposals closed here

| ID | From | Resolution |
|---|---|---|
| P-07b | WS-11 §8 | **Accepted** with additions: `s_before`, `withdraw_to`, `dv_spent`, `evaded`, `leakers`, `overkill`, facilities, debris, macro losses (§3.4); posture semantics in §4.2.3 |
| P-07-F1 | WS-11 §8 | **Accepted** as §3.3, with p_cap clamps and no q on soft kill |
| P-07-F2 | WS-11 §8 | **Accepted** as §3.6, using moment propagation rather than "a few salvo iterations" (D5), and returning p_win |
| P-07a | WS-05 §8 | **Accepted.** Rotary: `rotary` target class (medium air, low altitude); attack hulls are salvo shooters with point-band mounts into the ground phase (D3); ASW hulls are salvo shooters with ASW-legal mounts; scout and utility hulls carry staying power and sensors only. Ground-effect: `ground_effect` target class (medium surface for detection) legal to anti-ship and anti-air classes (§6.2) |
| P-07a | WS-08b §8 | **Accepted** as §4.8 |
| P-07-L1 | Lanchester note §11 | **Accepted**: WS-07 owns K, λ, q, f_acq, π, κ_ground, n_sub and the §8 oracles |
| P-SAL | WS-05 §8 | **Accepted**: `DesignStats` names are the source of salvo §8.1–8.4 fields |
| OQ-L1–L5 | Lanchester note §10 | **Closed at the note's recommendations**: L1 yes (K × composition, shared with salvo); L2 yes (unguided artillery in Lanchester, guided in salvo; G-9 stays deferred); L3 no; L4 no; L5 n_sub = 4, κ_ground = 20 |
| T-3 | salvo note §12 | **Confirmed**: EW stays at the salvo §6 modifier level |

## 4. Model

### 4.1 Tick phases (R6, `cbt::resolve`)

| Phase | Work | Order |
|---|---|---|
| P0 Build | Views for every alive unit of high-fidelity polities with a cell; bases; space positions. A working copy holds s, stock lots, CM, Δv and sorties left, and is updated after each engagement | units by `UnitId` |
| P1 Contacts | Hostile pairs per (war, cell); initiators; detection draws (§4.2.4); evasion (§4.2.5) | wars by id, cells by code |
| P2 Space | Salvo engagements at Sol nodes (§4.8) | node id |
| P3 Sea | Salvo engagements in sea zones | region id |
| P4 Land salvo | Salvo engagements in land regions: air-to-air, air and missile defense, strikes on bases and units, CAS and attack helicopters, naval fire support | region id |
| P5 Land ground | Lanchester engagements in contested land regions, starting from P4's working s (§4.5–4.6) | region id |
| P6 Control | Control decisions (§4.7); written to `ControlChange` on the region's Ground record | region id |
| P7 Macro | Reduced form for fronts with macro participants (§4.10) | war id, then polity pair |

Engagement ids are assigned in this order. Cell code: Region r → r; Node n → 65,536 + n.

### 4.2 Engagement generator

**4.2.1 Hostility.** Units of polities i and j are hostile iff i and j are on opposite sides of an active war in WS-06 `wars` (stage start). One engagement per (war, cell); a unit whose owner is in two wars that both reach the cell fights in the lower war id only [D].

**4.2.2 Cells.**

| Unit | Presence cell (where it can be hit) | Active cell (where its mounts fire) |
|---|---|---|
| Land, Sea | `location` | `location`, or the Strike target (P-11-C1 `Posture::Strike { target }`) |
| Air (incl. rotary) | the operating region (P-11-C1 `op_cell`, within range/2 of the home base, WS-11 §4.10.4) when in Attack, Defend, Patrol, Blockade, Strike or Recon; otherwise none (on the ground) | same as presence |
| Space | `space.positions[u].node`; none in Transit | the node, or the Strike target node |
| Base | its region | — (bases have no mounts in MVP) |
| Space facility | its node | — |

A unit whose active cell differs from its presence cell is a **remote shooter**: it fires into the active cell and can be hit only where it is present. Aircraft are never remote: they fly into the cell, so they are present there and exposed (salvo M-9).

**4.2.3 Posture semantics (WS-11 §4.7.3 "meaning for WS-07").**

| Posture | Initiates against detected hostiles in its active cell | Fires mounts | Layers |
|---|---|---|---|
| Attack | all legal targets (ground: forces a ground engagement in the region) | yes | yes |
| Patrol | surface, subsurface, air, rotary, ground-effect and space targets; not ground units or bases | yes | yes |
| Blockade | surface and ground-effect targets in its sea zone (merchant interdiction stays WS-11 §4.9) | yes | yes |
| Strike | bases, facilities and units in its Strike target, by doctrine priority | yes, into the target | yes, at its presence cell |
| Defend | only units in Attack, Strike, Patrol or Blockade posture in its cell (reactive) | yes, once engaged | yes |
| Recon | never | no | yes |
| Garrison, Deter, Transit | never | no | yes (self-defense) |

Fixed sites (bases, facilities, `ground_fixed` units) are always detected [D]. An engagement in (war, cell) is joined iff at least one initiator has a detected legal target; otherwise nothing happens there this tick. Units that don't fire mounts still defend with layers and can be targeted if detected. Space Transit units are absent (WS-08b §4.9.8 item 1).

**4.2.4 Detection (search draw).** Side A's effort in cell c and its chance of detecting hostile unit v present there:

```
S_A   = Σ_{u ∈ A searching in c} sensor_u · s_u · r_u · f_post(u) + w_isr · isr_coverage(A, c)
p_det = 1 − exp( −λ[medium(v)] · S_A / max(signature_v, sig_floor) )
```

- Searching units: present in c in Attack, Patrol, Blockade, Recon (f_post = 1) or Defend (0.5) [D]. Remote shooters don't search; Strike relies on ISR and the presence units of its side.
- `λ`: surface, air, ground-effect 0.5; space 1.0; ground units in the same land region p_det = 1 [D].
- **Subsurface** (salvo §8.5): only searchers with an ASW-legal mount or layer count toward S_A, and λ_sub = 0.02 [D]. Fixture: S = 2, signature 0.25 → p = 0.14786 per tick [V: computed]; for comparison, a surface target with S = 2 and signature 1 gives 0.63212 [V: computed].
- `sig_floor` = 0.01 [D]. One draw per (side, hostile unit) per tick, stream purpose DETECT. A unit detected once is detected in every engagement it is part of that tick.

**4.2.5 Evasion.** Before a salvo engagement runs, side B's units may evade it if all hold: domain Sea, Air or Space; posture Transit, Patrol, Recon or Deter; B detected at least one initiator; the unit's `speed` ≥ the fastest detected initiator's; and B's `forecast` on `combat_view_as_seen` inputs gives p_win(B) < `evade_below` (doctrine, default 0.4) [D]. One forecast per side per engagement. Evaders get a record with `evaded = true` and no losses. Ground units, bases and units in Defend or Garrison never evade.

**4.2.6 Reach of fire (Earth).** A mount can fire into its active cell from its location only if the munition's range band allows it [D]:

| Band | Reach from `location` |
|---|---|
| `point` | same cell |
| `area` | same cell, or the littoral pair (a sea zone and a land region joined by a `Coast` edge) |
| `extended` | any region one edge away with edge `cost` ≤ `extended_km` = 600 |
| `theater` | haversine(centroids) ≤ `theater_km` = 3,000 |

Band-to-km values live in `combat/reach_bands.ron`. A Strike order out of reach fires nothing and emits `StrikeOutOfReach`. Space reach follows WS-08b `reach.ron` (§4.8).

### 4.3 Pairing and kernel selection

`TargetClass` becomes a content row with a code-level `medium` ∈ {surface, subsurface, air, ground, space, facility} (P-05-C1). Code uses the medium for detection and cells; content `legal[munition_class, target_class]` decides what can hit what; `pk[interceptor_class, threat_class]` decides what can stop what.

| Case | Kernel | How |
|---|---|---|
| Ship vs ship; submarine vs ship; ship or MPA vs submarine | salvo | Mounts vs layers in a sea zone; torpedo threat class mostly met by the soft layer; subs found by §4.2.4 |
| Aircraft vs ship (anti-ship strike) | salvo | Squadron present in the sea zone; launches standoff munitions, or penetrates as a threat to area layers when its munition band ≤ the defender's area band (M-9) |
| Fighter vs aircraft | salvo | AAM mounts vs `air` targets; aircraft as threats (`aircraft` threat class) vs layers |
| Missile or AD battery (brigade) vs aircraft | salvo | The brigade's layers engage aircraft as threats, and its mounts can target `air` and `rotary` where legal |
| Missile brigade or ship vs base, city or unit ashore | salvo | Remote shooter (Strike) into a land region within band reach; facility damage via `base_view` |
| CAS, attack helicopter, guided rocket artillery vs ground unit | salvo | P4, before the ground phase; hits → Δs through K and staying power (§4.6) |
| Unguided artillery, tanks, infantry vs ground unit | Lanchester | P5, `o[w]` vs `c[t]` |
| Naval gunfire support | salvo | Ship in Strike posture targeting the littoral land region (`area` band) |
| Amphibious or strait assault | Lanchester | Attacker entering via `Coast` or `Strait` this tick takes the crossing multiplier (§4.5) |
| Ground vs base | control | Bases are taken by control change (§4.7), not attrited by ground fire |
| Spacecraft vs spacecraft (co-located) | salvo | §4.8 |
| DA-ASAT battery vs spacecraft | salvo | Remote shooter from an Earth region into a node by `SurfaceToOrbit` reach |
| Co-orbital kill vehicle vs adjacent node | salvo | Remote shooter by `Adjacent { max_dv }`; spends Δv |
| Spacecraft vs space facility | salvo | Facility target from `facility_view` |
| Ground-effect craft | salvo | Detected as surface; legal targets of anti-ship and anti-air classes per content |
| SSBN, strategic legs | — | Not engaged as strategic forces; an SSBN at sea is an ordinary subsurface target if found (WS-11 §4.11) |

### 4.4 Salvo kernel

Salvo §5 steps 1–9, §6 and §7 are adopted with these changes [D unless noted]:

1. **Hooks** per §3.3. Fire plan: `fire[u,w] = min( n_int(rate·s·r), Σ lots available − reserve_frac·cap, want )`. Aircraft: ready = aircraft·s·r, sorties = sortie_rate·min(1, y), per-sortie loadout from base stock (salvo §7.2).
2. **Integer counts.** `n_int(z) = floor(z) + Bernoulli(z − floor(z))` (stream purpose FRAC), so small units still fire in expectation. The forecast uses z directly.
3. **Pooling.** Shooters of one side with identical (munition class, lot, p_hit) fire as one binomial. This is exact (sums of independent binomials with the same p) and is the main performance lever (§4.12).
4. **Lots.** Firing draws lots per the doctrine's `best_first` (default) or `oldest_first` (Conserve). Spent counts are recorded per (holder, class, lot). Lot stats are read, never written (FRC-063).
5. **Area layers** pool over the side's units present in the cell, including AD brigades and ships; they defend every friendly target in the cell, bases included. Theater-band layers defend only their own cell in MVP (OQ-C5).
6. **Damage vs ground units.** `leth_eff = leth_lot[ground] × (Σ_t K[w,t]·c_v[t]) / (Σ_t K[w,t]·c_ref[t])`. The reference mix gets the lot's design lethality exactly; composition shifts it by the K row. Δs = hits·leth_eff / S_v, as for any target.
7. **Detection margin** per salvo §6 plus the scouting term: margin_A = sensor_best_A + ln q(x of that unit) + w_isr·ln(1 + isr_A) − signature_mean_B − ew_mean_B. Round 1 is one-sided when |margin_A − margin_B| > `first_strike_margin`.
8. **Space maneuver.** For spacecraft, the soft layer is maneuver: it consumes `dv_per_threat` from `dv_stock` instead of CM while Δv lasts (WS-08b §4.9.8 item 3); spent Δv goes to `dv_spent`.
9. **Termination** per salvo §5 step 9: `R_max`, a side's staying-power-weighted loss share > its `break_loss` (staying-power-weighted mean of its units' doctrine values), or no legal offensive stock left.

### 4.5 Ground kernel

Lanchester §4.1–4.6 are adopted with ρ = r·g(y) and ε = q(x) (§3.3), and these rules [D]:

- **Who fights.** A ground engagement runs in land region r for war w when a side has ground units (`ground: Some`) present in r in Attack posture, and the other side has ground units present. The **defender** is the side containing `controller(r)`; the other is the attacker. Defender units in Attack posture (a counterattack) don't get the Defend π.
- **Incoming-fire multiplier:** π_v = π_terrain[terrain(r), posture_v] × π_cross, with π_cross = 1.5 for attacker units that entered r via a `Strait` or `Coast` edge this tick (P-11-C1 `entered_from`), else 1.
- **Frontage.** Each side may engage up to `frontage(r)` km: the region attribute when WS-08a P-08e lands, else `frontage_km[terrain]` from WS-07 content. Units are ordered Attack/Defend first, then by `UnitId`; the last unit that fits partly gets `front_u` ∈ (0, 1].
- **Common mode:** g ~ Gamma(κ_ground, 1/κ_ground) per (side, weapon class, sub-round), κ_ground = 20.
- **Break.** After each sub-round, a side whose staying-power-weighted loss share since the engagement start exceeds its `break_loss` breaks; the engagement ends (§4.7 applies).

### 4.6 Coupling salvo and ground (G-6)

P4 and P5 run on one working copy. Salvo hits on ground units in P4 reduce s before P5 starts, so CAS and missile fires shape the ground fight in the same tick, and the two kernels never count the same weapon: WS-11's rollup puts unguided tube and rocket artillery in `o[indirect]` and guided fires in mounts (WS-11 §4.3.2), and WS-07 uses `o[w]` only in P5 and mounts only in P2–P4. Air-defense brigades are both: their layers act in P4 and their `GroundStats` (mostly `soft`) make them targets in P5.

### 4.7 Region control (OQ-F7)

Evaluated in P6 for every land region with a Ground record this tick, and for every land region where a side has ground units in Attack posture and the controller's side has none (an unopposed entry, recorded as a Ground record with `rounds = 0` and `end = Unopposed`).

1. **Withdrawal of a broken side.** Each of its ground units in r gets `withdraw_to`: the adjacent land region (Land or Strait edge) controlled by its side with the lowest edge cost, ties by `RegionId`. A broken attacker tries its `entered_from` region first. A unit with no such region is `captured_by` the strongest polity of the other side present in r (largest Σ s·staying power; ties by `PolityId`). Immobile ground units (`mobility` = 0) in r are captured instead of withdrawing.
2. **Flip.** If attacking ground units with s > s_min remain in r and no defending ground units do (destroyed, broken or absent), control passes to the attacking polity with the largest Σ s·staying power in r. If the region's owner is on the attacking side, control returns to the owner (liberation, `control[r] = None`).
3. **Captured on flip.** Bases in r owned by a polity of the losing side get `captured_by` the new controller (WS-11 FRC-053). Units homed at such a base with status Mothballed or Refit are WS-11's to capture with it (P-11-C3).
4. **Otherwise** the region is contested and control stays as it is.
5. **Settlements.** In R6b, `apply_control` first writes this tick's `ControlChange`s, then applies WS-06 `settlements` (stage start): each `(region, to)` sets the controller (`None` if `to` is the owner). Ownership itself is WS-06's (P-06-C1). With no settlement, occupation persists after a war ends [D].
6. Sea zones are never controlled. Air and missile units never take control.

### 4.8 Space engagements (WS-08b P-07a)

- Presence by `space.positions`: entities at the same node in the same tick share a cell; `node: None` (Transit) is never engaged.
- Remote shooters by `reach.ron`: `SurfaceToOrbit { body, max_regime }` lets a land unit in a region of that body fire into nodes of that body up to `max_regime`; `Adjacent { max_dv }` lets a spacecraft fire into a node one edge away if the edge Δv ≤ `max_dv` and its `dv_stock` covers it, and the edge Δv is recorded in `dv_spent` [D: one traversal per engagement]. WS-07 owns legality and Pk per munition class; WS-08b owns the vocabulary and adjacency.
- Postures: space units initiate in Patrol (and against Attack/Strike intruders in Defend); a space combat group's ASAT uses `Strike { target: Node }` for adjacent-node attacks.
- Maneuver defense per §4.4 item 8. Detection λ_space = 1.0 (space objects are tracked); signature still drives first strike.
- Each destroyed spacecraft, and each facility loss, adds `(node, mass)` to `debris` with mass from `UnitCombatView.mass_t` (P-11-C1) or the facility's mass; WS-08b applies its §4.9.7 rule in R6b.

### 4.9 Forecast (P-07-F2)

Moment propagation through the same kernel code, written once and run with a sampler that is either "draw" or "moments":

| Draw in the stochastic kernel | Moments in `forecast` |
|---|---|
| Binomial(n, p) with beta common mode (κ) | μ = n·p, σ² = n·p(1 − p)·(1 + (n − 1)/(κ + 1)) |
| Multinomial allocation (π) | μ_t = n·π_t, σ_t² = n·π_t(1 − π_t) (covariances dropped) [D] |
| Poisson(λ) with gamma common mode | μ = λ, σ² = λ + λ²/κ |
| n_int(z) | z, with Bernoulli variance added |
| min(X, cap), max(0, X), clip(X, 0, s) | clipped-normal mean and variance of N(μ, σ²) |
| Sums | means and variances add (independence across classes and units) [D] |
| Break test | on the mean loss share [D] |

Outputs per §3.6; p_win[0] = Φ(μ_M/σ_M) with M = loss_share[1] − loss_share[0] (side 0 wins when side 1 loses a larger share). Cost ≈ one stochastic pass with no RNG.

**Fixture (salvo §10 degenerate config: A = 4 ships × 4 missiles, p = 0.7; B = 3 ships × 3 interceptors, p_z = 0.6; staying power 2; κ = ∞; simultaneous; even spread).** Monte Carlo with continuous damage, 200k trials: B survivors mean 0.512, SD 0.723, P(wipe) 0.556 (matches the salvo note). Forecast with clipped-normal moments: 0.5178. Naive expectation: 0.100 [V: computed, `prototypes/combat/fixtures.py`].

**Validation (prototype C7).** Over a Latin hypercube of ≥ 2,000 engagements drawn from WS-11 §6.4 presets (per domain pair, κ finite, layers and lots on), against 2,000-trial Monte Carlo each: |mean loss share error| ≤ 0.05 in ≥ 90% of cases and |p_win error| ≤ 0.10 in ≥ 90% [D]. If either fails for a domain pair, that pair's forecast switches to fixed-seed 16-trial Monte Carlo (OQ-C4) and the cost is re-measured.

### 4.10 Macro tier reduced form (P-7, SYS-006)

Macro polities hold no units (WS-11 §4.12), so no tracked engagement can include them. For each war with a macro participant, per tick and per domain d [D]:

```
I_X,d   = Σ macro participants' I_d (WS-11 MacroForce)  +  Σ committed high-fidelity units' I_u in d     (X = side A or B)
          committed = posture Attack, Defend, Patrol, Blockade or Strike, and not in any tracked engagement this tick
w_X     = I_X,d ^ k_dd                                      (k from WS-11 matchup_k.ron, same domain pair)
ℓ_A,d   = λ_d · w_B / (w_A + w_B)          ℓ_B,d = λ_d · w_A / (w_A + w_B)          (loss fraction this tick)
λ_d     = Land 0.02, Sea 0.03, Air 0.04, Space 0.05, Strategic 0
```

Losses: a macro participant loses `MacroLoss { dp = ℓ }` of P_d; each committed high-fidelity unit gets ds = ℓ·s. **Fronts:** for each pair of opposing belligerents sharing a Land or Strait edge where at least one is macro, with p = w_A/(w_A + w_B) for Land, the leading side takes one region per tick with probability ν·max(0, 2p − 1), ν = 0.25: the lowest-id region controlled by the trailing side that is adjacent to the leader's controlled regions (stream purpose MACRO). Fixture: I_A = 200, I_B = 100, k = 2, λ = 0.02 → ℓ_A = 0.004, ℓ_B = 0.016; Land p = 0.8 → advance probability 0.15 [V: computed].

This is the one place combat uses the potential index. WS-11 §4.13 says resolution never uses it; that holds for tracked engagements, and the macro tier has nothing else to use (OQ-C2).

### 4.11 RNG and explainability

- Tag `"cbt"`. Kernel streams: entity = engagement id, purpose = round × 16 + p with p ∈ {ALLOC, AIM, SOFT, AREA, POINT, FRAC, GROUND} (ground: sub-round in place of round). Detection: entity = war id × 2^20 + cell code, purpose DETECT. Macro: entity = war id × 2^16 + polity-pair index, purpose MACRO. No key repeats in a tick (WS-02 §3.4 check).
- Draw order inside every stream: sorted by side, then `UnitId`/`BaseId`, then class index (P-4).
- `forecast` takes no RNG and no `World`.
- Breakdown: each `UnitResult.ds` = Σ `Hit.ds` − overkill (§3.4); control changes are events naming the engagement.

### 4.12 Performance (SYS-008, WS-02 §5: R6 combat 10 ms)

| Part | Budget (ms) [D] |
|---|---|
| P0 views and working copy | 1.0 |
| P1 contacts and detection | 1.0 |
| P2–P4 salvo | 5.0 |
| P5 ground | 1.5 |
| P6 control, P7 macro, records | 0.5 |
| Margin | 1.0 |

Reference wartime load: 50 salvo engagements × 3 rounds and 20 ground engagements × 4 sub-rounds, ~30 units per engagement (salvo §10 estimate: ≈ 10⁵ draws, 5–10 ms before pooling). Levers, in order: skip empty (unit, class) cells; pool identical shooters (§4.4 item 3); R_max = 2 for engagements with < 4 units per side. RNG streams: ≈ 50·3·6 + 20·4 + detection ≈ 1,300 streams × 288 ns ≈ 0.4 ms [V: WS-02 §3.4 measured cost × count]. `forecast` ≤ 50 µs for 2 × 15 units, 3 rounds (charged to its caller's budget).

## 5. Requirements

| ID | Requirement | Acceptance criterion (testable) | Trace |
|---|---|---|---|
| CBT-001 | WS-07 reads `force` only through `combat_view`, `combat_view_as_seen`, `base_view` and `isr_coverage`, reads `space` only through `positions` and `facility_view`, and writes only `engagements` (R6) and `control` (R6b). | Grader grep: no other `force`/`space` field access in `crates/sim-core/src/combat/`; no WS-07 function returns a `ForceBlock` or `SpaceState`; ARC-024 passes with `cbt::resolve` in place of the stub. | ARC-024, P-10, SYS-009 |
| CBT-002 | Combat content loads with `deny_unknown_fields`, and its matrices are complete and in range. | The core content loads; fixtures with a missing `pk` cell, a `pk` of 1.2, a negative K entry, a `legal` entry naming an unknown target class and a munition class without `threat_class` each report their error naming file and ID, all in one run (ARC-051). | P-6, SYS-007 |
| CBT-003 | Target classes are content rows with a code-level medium; legality is content only. | A test scenario adds `tc.test_airship` (medium air) and one munition class listing it, in content only: the munition engages it and nothing else does, with no code change. The `ground_effect` fixture is legal to the AShM and AAM classes and not to `torpedo`; a `rotary` fixture is legal to MANPADS/point SAM and AAM. | P-6, WS-05 P-07a |
| CBT-010 | s, r, y and q(x) each enter the salvo kernel once, at the §3.3 parameter. | Forecast fixtures (deterministic): halving r halves expected fire and channels and leaves staying power, signature and stock unchanged; halving s halves fire and channels; y 1 → 0.5 halves an air squadron's sorties and leaves a ship's fire unchanged; y 1 → 2 changes nothing; x 0.3 → 1.0 multiplies p_hit by q(1)/q(0.3) = 1.5/1.01 below the cap. | P-07-F1, WS-11 §3.5 |
| CBT-011 | Lanchester fire uses ρ = r·g(y) and ε = q(x). | g(0.25) = 0.25, g(1.5) = 1.031606, g(2) = 1.043233 within 1e-6; a unit's expected hits scale by r·g(y)·q(x) exactly in the forecast; FRC-013's halved-readiness unit halves its expected ground fire. | P-07-F1 |
| CBT-012 | Hit and intercept probabilities are capped. | σ·p_rel·q = 1.2 and pk·q = 1.1 both yield 0.98; no probability outside [0, 1] in a 120-tick wartime run (property test). | §3.3 |
| CBT-020 | Only units on opposite sides of an active war fight, starting the tick after the war appears. | Fixture: allies and neutrals in one cell never get records; a war added by the WS-06 stub in tick t gives its first record in tick t + 1; a polity in two wars fights in the lower war id only. | §4.2.1 |
| CBT-021 | Presence and active cells follow §4.2.2. | An air squadron with `op_cell` r is hit only in r; a missile brigade in Strike on r fires into r and is hit only at its location; a spacecraft in Transit appears in no record; a Garrison air squadron appears in none. | §4.2.2 |
| CBT-022 | Postures initiate and fire per §4.2.3. | One fixture per table row: Defend vs Defend ships → no record; Patrol vs a detected Transit ship → record; Patrol never targets a ground unit; Garrison units fire layers only; Recon units never fire mounts. | WS-11 §4.7.3 |
| CBT-023 | Detection follows §4.2.4. | S = 2, signature 1, λ = 0.5: detection frequency over 10⁴ draws = 0.63212 ± 0.01; ground units in one region are always detected; bases and `ground_fixed` units always detected; a unit detected once is detected in all its engagements that tick. | §4.2.4, P-2 |
| CBT-024 | Submarines are found only by ASW-capable searchers, at a low rate. | S = 2 of ASW-capable searchers, signature 0.25: contact frequency over 10⁴ ticks = 0.14786 ± 0.01; with only non-ASW searchers, 0 contacts in 10⁴ ticks. | salvo §8.5 |
| CBT-025 | Fire reach follows the band table. | `area` reaches the littoral land region and not a land region two edges away; `extended` reaches a neighbor at 550 km and not one at 650 km; `theater` reaches 2,900 km and not 3,100 km; an out-of-reach Strike fires nothing and emits `StrikeOutOfReach`. | §4.2.6 |
| CBT-026 | Space engagements follow WS-08b §4.9.8. | WLD-098(a) fixtures produce records accordingly; an `Adjacent` shooter with `dv_stock` below the edge Δv fires nothing; one that fires records `dv_spent` = edge Δv; a destroyed spacecraft adds (node, mass_t) to `debris`. | WS-08b P-07a |
| CBT-027 | Evasion follows §4.2.5. | A faster Patrol ship that saw the initiator and has p_win < 0.4 evades (`evaded = true`, ds = 0); the same ship 1 kn slower, or with p_win 0.45, fights; a ground unit and a Defend ship never evade. | §4.2.5 |
| CBT-028 | Engagements resolve in phase order on one working copy. | Fixture: AShM stock spent in P3 is unavailable to the same ship in P4; record ids increase in P0–P7 order; for every unit, Σ ds ≤ its R6-start s within 1e-12 and each `s_before` equals s after its earlier records. | §4.1, §3.4 |
| CBT-030 | The salvo kernel reproduces the Armstrong degenerate case. | The §4.9 config, 200k trials: B survivors mean 0.512 ± 0.01, SD 0.723 ± 0.01, P(wipe) 0.556 ± 0.01. | salvo §10 |
| CBT-031 | First strike orders outcomes. | Equal forces, 10⁴ trials each: mean loss of side A when A strikes first ≤ simultaneous ≤ A strikes second. | Armstrong 2014 |
| CBT-032 | Layers saturate. | One area layer with 8 channels: mean leakers vs inbound salvo size is flat (≤ 0.5) for salvo ≤ 8 and rises with slope ≥ 0.9 per extra threat above 8 (stock unlimited, pk = 0.9). | Armstrong 2014 BMD |
| CBT-033 | Common mode raises variance only. | κ = 5 vs κ = ∞: mean loss equal within 2 SE; SD of loss higher by ≥ 20%. | salvo M-5 |
| CBT-034 | Layers apply in order, and penetrating platforms are exposed. | Soft → area → point order in the record's `leakers`; with AShM stock 0, a strike squadron uses glide bombs per its preference list and loses aircraft to the area layer (expected loss > 0); with AShM stock it loses none to that layer. | salvo M-2, M-9, §7.2 |
| CBT-035 | Lots fire by doctrine and are recorded per lot. | Holder with lots (old p_rel 0.6, new 0.8): `best_first` spends the 0.8 lot first; `oldest_first` the 0.6 lot; `spent` lists both lots when one runs out mid-salvo; no lot field changes (bit-identical before/after). | salvo §7.4, FRC-063 |
| CBT-036 | Munitions and countermeasures are conserved. | Over a 120-tick wartime run, per holder and class: spent ≤ stock at R6 start; aircraft fired + returned = loadout drawn; CM spent ≤ cm_stock; WS-11 FRC-061 passes on the resulting records. | salvo §10, FRC-061 |
| CBT-037 | Soft kill, decoys and maneuver follow §4.4. | With cm_stock 0 the soft layer kills nothing; decoys absorb channels (leakers of real threats rise when decoys are added at equal real count); a spacecraft's soft layer spends Δv, not CM, and stops when `dv_stock` is exhausted. | salvo §6, WS-08b §4.9.8 |
| CBT-038 | Salvo engagements terminate per §4.4 item 9. | Fixtures end with `Rounds` at 3, `Break` when a side passes break_loss 0.4 after round 1, and `NoOffense` when both sides' legal stock is 0. | salvo §5 |
| CBT-039 | Salvo damage on ground units uses K and composition. | A target with c = c_ref takes ds = hits·leth_lot/S exactly; an all-`hard` target hit by an AP-row munition takes ds × K[w,hard]/Σ_t K[w,t]c_ref[t] (1e-12). | Lanchester §5, G-6 |
| CBT-040 | The ground kernel reproduces the square law. | Lanchester §8 square-law oracle: mean trajectory conserves αA² − βB² within 1%. | Lanchester §8 |
| CBT-041 | The ground kernel reproduces the linear law for area fire. | Lanchester §8 linear oracle: αA − βB conserved within 1%. | Lanchester §8 |
| CBT-042 | Hard/soft reduces to the scalar form. | W = T = 2, K = I: per-hit lethality equals the scalar-hardness formula exactly. | Lanchester §5 |
| CBT-043 | EW acts through acquisition time only. | A weapon class with f_acq = 0 is unchanged by any j; with f_acq = 0.5 and j = 3, m_acq = 0.5 exactly. | Lanchester §4.3 |
| CBT-044 | Frontage caps engaged fire. | Region frontage 30 km, three 15 km attacker brigades: two engage fully, the third has front_u = 0 until one is lost; total attacker fire ≤ that of two brigades. | Lanchester §4.4 |
| CBT-045 | Suppression reduces next sub-round fire and decays. | Fixture α, q_w: σ_v equals the §4.2 formula; fire in sub-round k + 1 is × (1 − σ_v); with no incoming fire in k, σ_v returns to 0 at k + 1. | Lanchester §4.2 |
| CBT-046 | Terrain, posture and crossing multipliers apply to incoming fire. | Defender in Defend on Hills takes π_terrain[Hills, Defend] × expected hits; an attacker entering via `Strait` takes × 1.5; one entering via `Land`, × 1. | Lanchester §4.1, §4.5 |
| CBT-047 | Supporting fire is not double counted. | A brigade hit in P4 starts P5 with s reduced by exactly that record's ds; removing all salvo mounts leaves P5's expected losses unchanged for a fixed start s; artillery in `o[indirect]` never appears in a salvo record. | §4.6, Lanchester §8 |
| CBT-048 | Small forces show stochastic spread. | κ_ground = 20 vs ∞: SD of loss share higher at equal mean (within 2 SE); 3 vs 3 brigades: MC mean differs from the forecast by < 0.05 and its SD > 0. | Lanchester §4.6 |
| CBT-050 | Records carry every §3.4 field. | Schema test on a P2–P7 fixture run: every record field is present and finite; each `UnitResult` satisfies Σ Hit.ds − overkill = ds within 1e-12. | P-07b, SYS-004 |
| CBT-051 | Destroyed units follow s_min. | With s_min = 0, a unit reduced to exactly 0 is `destroyed`, one at 1e-9 is not; with content s_min = 0.05 for a target class, 0.04 is `destroyed`. | salvo F-4 |
| CBT-052 | Bases and facilities take damage from hits. | A base with staying power 10 taking 4 standard hits of lethality 1 → d_damage = 0.4 (WS-11 FRC-053 fixture); a space facility destroyed adds its mass to `debris`. | salvo G-8, WS-08b §4.9.8 |
| CBT-060 | Control flips only when attackers hold and defenders are gone. | Fixtures: attackers remain, defenders destroyed → flip to the strongest attacking polity; both remain → no change; unopposed Attack entry → flip with an `Unopposed` record; region owner on the attacking side → `control = None`; sea zones never get a `ControlChange`. | OQ-F7, §4.7 |
| CBT-061 | Broken sides withdraw or are captured. | Broken defender with a friendly neighbor at 200 km and one at 300 km → `withdraw_to` the 200 km one; with no friendly neighbor → `captured_by` the strongest attacker; broken attacker → its `entered_from` region; an immobile unit → captured. | §4.7 |
| CBT-062 | A flip captures the losing side's bases in the region. | Two bases of the defender in a flipped region both get `captured_by` the new controller; a base of a third, non-belligerent polity is untouched. | §4.7, FRC-053 |
| CBT-063 | `apply_control` writes changes, then settlements, in R6b. | A tick with a flip and a WS-06 settlement returning the same region to its owner ends with `control[r] = None` and two events in that order; `controller(r)` equals the owner for any region never flipped. | §3.5, P-02-C1 |
| CBT-070 | `forecast` is pure and deterministic. | Same input twice → bit-identical output; it compiles without access to `World` or `RngFactory` (grader check); it doesn't change the state hash when called in D2 (ARC-060). | P-4, P-07-F2 |
| CBT-071 | `forecast` matches the Armstrong degenerate case. | §4.9 fixture: expected B survivors = 0.5178 ± 0.001 and within 0.01 of the CBT-030 Monte Carlo mean. | §4.9 |
| CBT-072 | The ground `forecast` matches the Lanchester ODE. | One aimed class, κ = ∞, large forces, no frontage or suppression: forecast trajectory equals the square-law closed form within 1% at each sub-round. | Lanchester §8 |
| CBT-073 | `forecast` meets its accuracy targets against Monte Carlo. | Prototype C7 and its Rust port: over ≥ 2,000 LHS engagements per domain pair, |loss-share error| ≤ 0.05 in ≥ 90% and |p_win error| ≤ 0.10 in ≥ 90%. | §4.9, WS-11 §4.13.3 |
| CBT-074 | `p_win` is symmetric. | For any input, p_win[0] + p_win[1] = 1 within 1e-12; swapping sides swaps p_win exactly. | §3.6 |
| CBT-080 | The macro reduced form follows §4.10. | Fixture I_A = 200, I_B = 100, k = 2, λ = 0.02: ℓ_A = 0.004 and ℓ_B = 0.016 within 1e-12; a high-fidelity unit already in a tracked engagement that tick contributes nothing to I and takes no macro loss. | §4.10, P-7 |
| CBT-081 | Macro fronts advance at the §4.10 rate. | Land p = 0.8, ν = 0.25: region-transfer frequency over 10⁴ ticks = 0.15 ± 0.01; at p = 0.5, none. | §4.10 |
| CBT-090 | Combat is deterministic. | ARC-060 double run of a 120-tick wartime scenario is hash-identical; reordering polities in content leaves every record identical. | SYS-002, P-4 |
| CBT-091 | RNG streams follow §4.11. | WS-07 uses only tag `"cbt"` with the listed purposes; no key repeats in a tick (WS-02 §3.4 check passes in the wartime scenario). | WS-02 §3.4 |
| CBT-092 | WS-07 meets its tick budget. | ARC-090 bench with the §4.12 reference wartime load: R6 combat ≤ 10 ms median on the reference machine; `forecast` ≤ 50 µs median for 2 × 15 units, 3 rounds. | SYS-008, WS-02 §5 |
| CBT-093 | `engagements` stays small. | In the wartime scenario, the postcard size of `engagements` ≤ 0.3 MB [D] and `control` ≤ 0.5 kB. | WS-02 §5 |

## 6. Content/data

### 6.1 Files (owner WS-07)

| File | Contents |
|---|---|
| `content/core/combat/target_classes.ron` | `TargetClassDef { id, medium, s_min }`. MVP rows: surface, subsurface, air, rotary, ground_effect, ground_mobile, ground_fixed, facility, space |
| `content/core/combat/munition_classes.ron` | `MunitionClassDef { id, role, legal_targets, threat_class, range_band, area_fire = false }` (salvo §8.4; lot stats come from WS-05 designs) |
| `content/core/combat/threat_classes.ron` | subsonic, supersonic, ballistic, hypersonic_glide, aircraft, rotary, orbital_kv, torpedo |
| `content/core/combat/pk.ron` | `pk[interceptor_class, threat_class]` ∈ [0, 1] |
| `content/core/combat/lethality_k.ron` | `K[row, composition_class]`: ground weapon rows (direct_at, direct_ap, indirect) and ground-attack munition rows; `c_ref` reference mix |
| `content/core/combat/ground.ron` | λ_w, q_w, f_acq[w], κ_ground = 20, α, η, n_sub = 4, π_cross = 1.5 |
| `content/core/combat/terrain.ron` | π_terrain[terrain, posture], frontage_km[terrain] |
| `content/core/combat/salvo_era.ron` | per era: κ, sk_max, σ_min, first_strike_margin, R_max = 3, p_cap = 0.98, dv_per_threat |
| `content/core/combat/detection.ron` | λ per medium, λ_sub = 0.02, sig_floor = 0.01, w_isr, f_post |
| `content/core/combat/reach_bands.ron` | extended_km = 600, theater_km = 3,000 |
| `content/core/combat/macro.ron` | λ_d per domain, ν = 0.25 |
| `content/scenarios/<s>/wars.ron` | stub hostility until WS-06 (M6) |

Doctrine parameters (`want`, `reserve_frac`, `spt`, `engage_threshold`, `break_loss`, lot order, `evade_below`, priorities, weapon preference lists) stay in WS-11 `doctrines.ron` (WS-11 §6.1); WS-07 defines their meaning (salvo §7.3, §4.2.5 here).

### 6.2 Seed values [D]

| Item | Values |
|---|---|
| `legal` highlights | AShM: surface, ground_effect. AAM: air, rotary, ground_effect. Point SAM / MANPADS: air, rotary (and as layers vs aircraft, rotary, subsonic, supersonic). Torpedo: surface, subsurface. Lightweight torpedo / ASW weapon: subsurface only. LACM, SRBM, HGV: facility, ground_fixed, ground_mobile, surface (HGV/ballistic anti-ship by content flag). PGM / glide bomb: ground_mobile, ground_fixed, facility, surface. DA-ASAT, co-orbital KV: space, facility (space nodes only) |
| `π_terrain` (Defend) | Plains 0.8, Steppe 0.8, Desert 0.85, Forest 0.6, Jungle 0.5, Hills 0.6, Mountain 0.4, Tundra 0.8, Ice 0.9; Attack and other postures 1.0 |
| `frontage_km` | Plains, Steppe, Desert 60; Forest, Hills, Tundra 40; Jungle 25; Mountain 20; Ice 30 |
| `K` (MVP, columns soft, hard) | direct_at (0.3, 1.0); direct_ap (1.0, 0.05); indirect (1.0, 0.2); `c_ref` = (0.7, 0.3) |

All are prototype starting points; M2(f) C8 tunes them against the historical-style cases.

## 7. Verification

- Unit and integration tests are named `cbt_NNN_*`, one or more per requirement, with fixtures in `crates/sim-core/tests/content/combat/`.
- **M2(f) combat prototype** (P-9, before M6; `prototypes/combat/PLAN.md`, ≈ 24 h [D]): C1–C3 salvo oracles and properties; C4–C5 ground oracles; C6 generator statistics; C7 forecast vs Monte Carlo; C8 historical-style sanity cases; C9 macro form; C10 performance estimate. It also supplies the mean-field forecast that WS-11's M2(e) F8 needs for `matchup_k`.
- Batch stability (WS-10): over 200 1955–2060 runs with scripted wars, no negative stock, Σ ds ≤ s for every unit and tick, no non-finite record field, and control changes only in land regions.

## 8. Edits to other documents (proposed, not made)

| ID | Document | Edit | Why |
|---|---|---|---|
| P-02-C1 | WS-02 §3.2, §3.3, §3.4 | (a) New world-level block `control: ControlState` (§3.5 here), owner WS-07, written in R6b by `cbt::apply_control`, which runs after WS-11's and WS-08's R6b functions; add it to the R6b row. (b) `EngagementRecord` takes the §3.4 schema, and `EngagementId`, `WarId`, `Cell`, `FacilityId` join `ids.rs`. (c) RNG tag `"cbt"` with the §4.11 purposes. (d) `EventKind` gains `RegionControlChanged` and `StrikeOutOfReach` | D4, §3.4 |
| P-11-C1 | WS-11 §3.2, §3.5 | `Posture::Strike { target: Cell }`; `UnitCombatView` adds `op_cell: Option<Cell>` (air operating region from `Deploy`, validated within range/2), `entered_from: Option<(RegionId, EdgeKind)>` (this tick's last movement edge), `mass_t` (spacecraft debris); new pure `combat_view_as_seen(world, viewer, u)` (§3.2); `base_view.layers` = intrinsic base defenses only (none in MVP) | §3.2, §4.2.2, §4.5, §4.8 |
| P-11-C2 | WS-11 §4.8.1 | Apply records in record order with s ← s − ds; assert `s_before` equals the current s within 1e-12; apply `withdraw_to` (set `location`, clear `path`) and `dv_spent` is WS-08's | §3.4 |
| P-11-C3 | WS-11 §3.8, §4.9, §4.10.3 | Read `controller(region)` from WS-07's `control` block (not WS-06); passability, supply sources ("every owned region") and base access use controlled regions; units homed at a captured base with status Mothballed or Refit are captured with it; others rehome per §4.10.3 | §3.5, §4.7 |
| P-11-C4 | WS-11 §4.13.3 | Fit k to logit(p_win) from `forecast` against ln(I_A/I_B) by least squares; note the macro reduced form's use of I_d and k (§4.10, OQ-C2) | §3.6, §4.10 |
| P-05-C1 | WS-05 §3.6 | `TargetClass` becomes a content index (`TargetClassIdx`, WS-07 `target_classes.ron`) with a code-level `medium`; rotary hulls → `rotary`, the ground-effect hull → `ground_effect` | §4.3, P-07a |
| P-08-C1 | WS-08b §4.9.8, §3.5 | New pure `facility_view(world, f)` (target class facility, `orbit_regime`, staying power from mass, no layers in MVP); `FacilityResult` and `debris` in records are the R6b inputs for facility damage and debris | §3.2, §4.8 |
| P-06-C1 | WS-06 (kickoff, `prompts/WS-06.md`) | Provide `wars(world)` with two sides per war; read `control` for war assessment; publish `settlements: Vec<(RegionId, PolityId)>` that WS-07 applies in R6b; call `forecast` with `combat_view_as_seen` inputs for war decisions | §3.2, §4.7 |
| P-SAL-C1 | salvo note §5, §8.1 | Mark ρ = readiness × supply and ε superseded by WS-07 §3.3; note §4.4's changes (integer counts, pooling, K-based ground lethality, maneuver soft layer) | §3.3, §4.4 |
| P-LAN-C1 | Lanchester note §10 | Mark OQ-L1–L5 closed per WS-07 §3.7 | §3.7 |

## 9. Open questions

| ID | Question | Recommendation |
|---|---|---|
| OQ-C1 | Should WS-07 own `control` (D4), rather than WS-06? | Yes: same-tick effect, one writer, and the rule is a combat outcome. WS-06 keeps war, peace and ownership |
| OQ-C2 | The macro reduced form uses the potential index and `matchup_k`, which WS-11 §4.13 reserves for ranking. Accept the exception, or promote macro polities to high fidelity when they go to war? | Accept the exception. Promotion on war could push a large war past the SYS-008 polity budget; the reduced form is consistent with the calibration by construction |
| OQ-C3 | One-tick lag between a WS-06 war declaration and the first engagement | Accept: it falls out of R6's shared stage-start view and reads as mobilization time |
| OQ-C4 | If moment propagation misses the C7 accuracy targets for a domain pair, use fixed-seed 16-trial Monte Carlo for that pair | Yes, decided per pair from C7; re-measure CBT-092 |
| OQ-C5 | Theater-band layers (ABM, long-range SAM) defend only their own cell in MVP | Yes; extending area defense to neighboring cells is a later refinement once C8 shows whether it matters |

## 10. Sources

- Salvo kernel: `docs/research/salvo-model.md` (Hughes 1995; Armstrong 2005, 2007, 2011, 2013, 2014a, 2014b; Armstrong & Powell 2005; Atkinson & Kress 2025), all [V] there.
- Ground kernel: `docs/research/lanchester-ground.md` (Taylor 1980; Bonder 1967; Taylor & Neta 2001; Kress 2020; Atkinson, Kress & MacKay 2020; Bracken 1995; Fricker 1998; Hung et al. 2005; Kursk heterogeneous fit; Kearney & Martin 2019), all [V] there.
- Fixtures marked [V: computed] are reproduced by `python prototypes/combat/fixtures.py` (2026-11-28); C1, C6, C7 and C9 re-check them at batch size.
