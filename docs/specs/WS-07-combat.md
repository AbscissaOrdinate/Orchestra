# WS-07 — Combat
Status: Draft v1.2 (WS-07 owner response, 2026-12-07; one Core row added, awaiting Sean's re-approval, POAM #270; revises Approved v1.1 of 2026-12-01) · Parent: ConOps v0.6 §3 (Combat, Munitions rows), §5 (P-2, P-3, P-4, P-6, P-7, P-9, P-10, P-11), §6 Combat row, OQ-10, SYS-002, SYS-004, SYS-006, SYS-008, SYS-009, SYS-012 · Depends on: WS-02 v1.5 (§3.2, §3.3 R6/R6b, §3.4, §3.5, notifications, ARC-024, ARC-026, ARC-027, §5), WS-11 v0.5 (§3.2, §3.5 incl. `roe`, §4.3, §4.7.3, §4.7.4, §4.8, §4.10, §4.12–4.14, FRC-073), WS-06 v0.3 (§3.2 `wars`, `owner`, `JoinWar`, §4.10.2, DIP-002, DIP-005), WS-05 v0.5 (§3.6, §4.6.4, §4.6.6), WS-08a v0.5 (§3.2 `area_km2`, `frontage`, WLD-039, WLD-047), WS-08b v0.7 (§3.2 `FacilityCombatView`, `OrbitRegime`, §4.9.6–4.9.8, WLD-060, WLD-100–105), WS-09 v0.2 (§3.2, UI-086), salvo note v0.5 (`docs/research/salvo-model.md`), Lanchester note v0.1 (`docs/research/lanchester-ground.md`) · Last updated: 2026-12-07
Tiering: Core 64 SHALL · Full 3 SHOULD · annex: `docs/specs/full/WS-07-full.md`

Tags: **[V]** verified (source linked, or computed and reproducible) · **[R]** recalled, not checked · **[D]** design choice (tuned in the M2(f) combat prototype, `prototypes/combat/PLAN.md`).

Requirement prefix: `CBT`.

**v1.2 (draft, WS-07 response session, 2026-12-07; POAM #181, #270; one Core row, so re-approval).** Inbound answered in §3.7.
- **`report_as_seen` (P-07-U1, WS-09; accepted with changes).** New §3.4a: pure `report_as_seen(world, record, viewer) -> SeenReport`. The viewer's own units and bases are exact; every other side is only what the viewer's WS-11 contact log holds for that cell and tick (source Engagement), or nothing. Change from the proposal: no "unit count only if none", since a count of unseen units is hidden truth; the report then gives public metadata only (sides, kind, cell, rounds, end reason). `UnitResult` gains `owner: PolityId` so a destroyed or captured unit is still attributable after R7. New CBT-095 (Core).
- **P-07-U2 (WS-09; accepted, note only).** `hits`, `leakers` and `overkill` are already in the Core records (Σ Hit.ds − overkill = ds, §3.4); showing them in the engagement annex is WS-09's Full row UI-130. No WS-07 row changes.
- **P-SAL (WS-08b → salvo note; accepted, applied to the note, v0.5).** `orbit_regime` is WS-08b's `OrbitRegime` (WLD-060); spacecraft refill is WS-08b §4.9.6 (`resupply_flows`, WS-11 magazines, WS-08 depot stocks). Salvo-note T-1/T-2 are closed (ConOps v0.6, P-CON-F2 and P-CON-F1).
- **Verification (#174).** M2(f) plan updated: `fixtures.py` region sizes from `area_km2`, C6 ROE cases, C10 ROE forecasts (§7).
- Outbound: P-09-C1 (§8.1a). No other Core row changes; counts Core 64 · Full 3.

**v1.1 (approved, Sean, 2026-12-01; owner revision, POAM #127; WS-01 reform D-8, D-12, D-13, D-18(e)).** Defaults confirmed: the §4.2.5 decline rule; ships, aircraft and spacecraft withdraw in place (no relocation); break-off by forecast Full; main file ≈ 110 KB accepted (Full text already in the annex).
- **Standing rules of engagement (P-07-R1 with WS-11's P-07-F3, accepted with changes).** WS-07 reads the resolved `UnitCombatView.roe` (two optional thresholds) and owns its meaning: `evade_below` declines an engagement before it starts (initiators withhold initiative; targets evade under the detection-and-speed rule, which answers ConOps OQ-10); `withdraw_below` takes a unit out of an engagement once its s falls below the threshold, through `withdraw_to` for ground units. Break-off by re-forecast inside an engagement is Full. AI and player units use the same fields (§3.8, §4.2.5, §4.4 item 10, §4.5). New CBT-013, CBT-065 (Core), CBT-066 (Full); CBT-027 rewritten. `UnitResult` gains `withdrew`.
- **Tiering (D-18(a)).** Tier column, SHALL/SHOULD wording. Full: CBT-018 (theater missile-defense overlay), new CBT-053 (space facility targets and debris mass from `FacilityCombatView.mass_t` and `UnitCombatView.mass_t`, with WS-08b WLD-100–105; #94), new CBT-066. CBT-052 keeps Earth bases only; CBT-026 loses its debris clause to CBT-053. The CSIS/RAND comparisons (C11) are Full-tier verification unless WS-10 adopts them as G2 bands (P-10-C1). Subgrid and altitude bands stay Core (D-12). Full text moved to the annex (§4.2.10, facility targets and debris, break-off, C11). No merges; no IDs retired.
- **P-07-W1, P-07-W2 (WS-08a; #90) applied.** Subgrid counts from the generated `area_km2`: 44 / 26 / 62 regions at n = 1 / 2 / 3; the §4.4 coverage figures re-derived (the conclusions hold); `frontage(r)` is the region attribute when set.
- **P-07-D1 (WS-06; #108) applied.** `controller()` reads WS-06's `owner(world, r)`; joiners enter by `JoinWar` in R1 and fight that tick without surprise; the §4.10.1 posture stub is the fallback for WS-06's macro force rule. `wars.ron` retires when DIP-002 passes (#109).
- **Notifications (ARC-027, SYS-012).** New §3.9 `cbt.*` kinds and CBT-094 (Core); registration is P-02-C3.
- Stale inbound rows marked applied at v1.0: P-07a (WS-08b), P-07b, P-07-F1, P-07-F2, P-07-L1. Outbound: P-02-C3, P-10-C1, P-11-C7, P-CON-C1 (§8.1).

**v1.0.1 (2026-11-29, clarification, answering WS-05).** Munitions have no target class: in flight they are threats, engaged only through `threat_class` and `pk`; in storage they are base or unit inventory, lost only through base damage and unit destruction. P-05-C2 asks WS-05 to make `target_class` optional, `None` exactly for munition designs, in place of the `air` placeholder. CBT-003 extended.

**v1.0 (approved, Sean, 2026-11-28).** OQ-C7 closed: altitude bands confirmed. The band set is content (`subgrid.ron`), default two (`low`, `high`), so a third band can be added without code changes (§4.2.9).

**v0.3 changes (Sean, 2026-11-28).** v0.2 concurred, including OQ-C2 (force promotion).
- **Operational subgrid (OQ-C5 reworked, Sean's proposal).** Each region gets an adaptive n × n horizontal grid (n = 1, 2 or 3 by size) × 2 altitude bands, used only inside engagements. Positions on it are ephemeral and assigned by rule each tick, never ordered or stored, so it stays an operational abstraction, not a tactical layer (ConOps §3). Layer and fixed-launcher ranges in km now matter inside a region (§4.2.9, D6).
- **Theater missile-defense overlay.** Theater-band interceptors defend against ballistic, hypersonic-glide and orbital threats in other regions within their reach, sharing channels and stock across engagements (§4.2.10).
- New CBT-015–018; CBT-029 revised; P-08a-C1 and P-11-C6 proposed; OQ-C2 and OQ-C5 closed; OQ-C7 opened.

**v0.2 changes (Sean's review, 2026-11-28).** Decisions D1–D5 concurred.
- **Several engagements per cell and tick.** A cell's hostile units split into **contact groups** (connected components of who detected whom, by formation), each resolved as its own engagement. Area layers pool within a formation, not across the whole cell (§4.2.7).
- **OQ-C1 closed:** WS-07's `control` is temporary military occupation. WS-06 owns peace terms and actual ownership, through an explicit contract (§3.5).
- **OQ-C2 revised:** macro-vs-macro wars keep the reduced form; a macro polity in contact with a high-fidelity enemy gets its **force block promoted** and fights with the real kernels, up to a cap (§4.10, P-02-C2, P-11-C5).
- **OQ-C3 closed:** wars declared by order take effect in R1 and fight the same tick; only wars WS-06 starts in R6 lag a tick. A `surprise` flag on a war's first tick degrades the defender's units that weren't on alert (§4.2.8).
- **OQ-C4 closed:** fallback accepted.
- **OQ-C5 closed** by the coverage analysis in §4.4 item 5: real area-defense ranges cover a few percent of a median region, so layers defend their formation and sites, and theater-band layers also defend their side's sites in their cell.
- **Validation against open-source wargames** (CSIS, RAND) added to the prototype plan (C11) and to §7.
- New CBT-019, 029, 064, 082, 083; CBT-020, 080 and 092 revised.

This spec turns the two research notes into one contract. Where it says "salvo §n" or "Lanchester §n" it adopts that section as written, except for the changes listed here; the notes stay the derivation record.

---

## 0. Design intent: what the system should teach

1. **The force you built is the force you fight with.** Combat consumes the structured unit view and nothing else. There are no combat bonuses that aren't in templates, designs, doctrine, readiness, supply or experience.
2. **Magazines and channels are strategy.** Saturation, running out of anti-ship missiles, and interceptors that cost more than the threats they kill come out of inventory state, not scripts (salvo §7).
3. **Seeing first wins.** Detection decides who fires first, so ISR, signature and EW matter more than raw firepower in naval, air and space fights (Armstrong 2014, salvo M-8).
4. **Ground is held, not scored.** Territory changes only when ground units take a region and nobody is left to hold it. Air and missile power shape the ground fight; they don't occupy.
5. **Outcomes are uncertain but explainable.** Every loss traces to a shooter, a munition class and a hit count (P-3), and the same kernels give the AI a deterministic forecast to reason with (P-2).

## 1. Purpose & scope

WS-07 resolves engagements between hostile forces once per monthly tick, in stage R6, and applies region control in R6b. It owns the engagement generator, two stochastic kernels (salvo for naval, air, space, air/missile defense and strikes; Lanchester for ground maneuver), their deterministic `forecast` mode, a macro-tier reduced form, the combat content matrices and the per-region `control` block.

**In (MVP):** salvo kernel with hard and soft kills, munition classes and lots (≤ 2 per class), slim EW and subsurface (salvo §5–§8); Lanchester square/linear with weapon × composition lethality, fires, suppression, acquisition-time EW and frontage (Lanchester §4–§6); cross-domain pairings; space engagements per WS-08b §4.9.8; region control and capture; standing rules of engagement (decline and withdraw, §3.8); `EngagementRecord`s; `forecast`; macro reduced form; `cbt.*` notifications.

**Full (after M8, annex):** theater missile-defense overlay across regions (CBT-018); space facilities as targets and debris mass in records (CBT-053); break-off by re-forecast inside an engagement (CBT-066); the pause-and-choose contact phase (ConOps §3, not specified here).

**Out:** any tactical layer (positions inside a region, ranges in km within an engagement, maneuver beyond withdrawal); nuclear exchanges (WS-11 §4.11.3: use is an event); cyber, ESM and DEW beyond the salvo §6 terms; orbital bombardment of Earth targets (no `OrbitToSurface` reach in WS-08b); imperfect BDA (salvo G-4); area-fire salvo variants (salvo G-9); aircraft destroyed on the ground; entrenchment over time; insurgency (Lanchester GL-6); deciding wars, peace or ownership transfer (WS-06).

## 2. Decisions

| # | Decision | Recommendation |
|---|---|---|
| D1 | Round structure inside a monthly tick | **Fixed phases per tick: space → sea → land salvo → land ground → control. Salvo engagements run `R_max = 3` rounds (salvo F-3); ground engagements run `n_sub = 4` sub-rounds (≈ weekly, Lanchester OQ-L5). A cell can hold several salvo engagements per tick, one per contact group (§4.2.7); ground fighting is one engagement per (war, land region), because frontage is shared. Each unit fires in at most one cell and one engagement per tick.** |
| D2 | Engagement generator | **Cells are land regions, sea zones and Sol nodes. Units are hostile only across sides of an active WS-06 war. A cell's engagement is joined when an initiator (by posture, §4.2.3) detects a legal target (search draw, §4.2.4). Initiators may withhold and fast, warned targets may evade under their standing ROE (D7). Ground units always meet in a contested region.** |
| D3 | Cross-domain pairing and kernel selection | **Anything fired from a mount, and anything intercepted by a layer, is salvo. Only ground maneuver fire (`GroundStats.o[w]`) is Lanchester. Salvo hits on ground units convert through the shared lethality matrix K and staying power before the ground phase (G-6). Target classes become content rows with a fixed `medium`; legality is content (§4.3).** |
| D4 | Region control (OQ-F7) | **WS-07 decides and owns it: a new world-level `control` block written in R6b. A land region flips when attacking ground units remain at the end of the ground phase and no defending ground units do. Sea zones are never controlled. WS-06 owns ownership transfer at peace.** |
| D6 | Ranges inside a region (OQ-C5) | **Adaptive operational subgrid: n × n sub-cells per region (n = clamp(round(L/400 km), 1, 3), L = side of the equal-area square) × 2 altitude bands (low, high). Ephemeral positions by rule; mobile initiators close on their targets; static assets (bases, defenders, fixed launchers) keep assigned sub-cells. Layers defend, and fixed launchers reach, by sub-cell center distance in km.** |
| D7 | Standing ROE (D-8, D-18(e), P-07-R1, ConOps OQ-10) | **The player's accept / evade / withdraw choice is made in advance and read from the resolved `UnitCombatView.roe`. `evade_below` acts once, before the engagement: an initiator below it withholds initiative; a target below it evades only if it saw the threat coming and is fast enough (§4.2.5). `withdraw_below` acts after every round or sub-round, per unit (§4.4 item 10, §4.5). Ground units never decline; they leave only by withdrawing or breaking.** |
| D5 | Forecast fidelity vs. cost | **Moment propagation through the same kernel code (mean and variance per count, clipped-normal moments at every min/clip), not naive expectation. Same cost as one stochastic pass, no RNG. Output includes p_win = Φ(μ/σ) of the loss-share margin. Validated against Monte Carlo over a Latin hypercube; a fixed-seed 16-trial fallback is kept in reserve (OQ-C4).** |

### 2.1 Options and trade-offs (condensed)

**D1 — Time step.**
(a) One engagement per pairing per tick, fixed rounds. Cheap and legible; a month of fighting compresses into a few pulses.
(b) Sub-ticks for the whole theater (e.g., weekly phases, each re-running the generator and movement). More faithful to tempo; 4× generator cost and it re-opens movement, which WS-11 owns in R5b.
(c) Event-driven continuous time. Out of scope for a thin system.
→ (a), with a fixed domain order. Sea control before strikes ashore, and air and missile strikes before the ground fight, reproduce the dependence of ground attrition on air sorties that Fricker found in the Ardennes data [V: Lanchester §2]. Aircraft re-strike within a tick through `sortie_rate`, which is already per engagement (salvo §8.2). Ground pacing is n_sub = 4 sub-rounds; sustained campaigns emerge from consecutive ticks, with the break rule ending a lost battle inside the month.
Several separate fights in one cell are normal: sea zones have a median equivalent radius of ≈ 1,740 km and the largest ≈ 4,730 km (§4.4 item 5), so a carrier group and a convoy far apart in the same zone shouldn't share air defenses or one battle. Contact groups give that without positions inside a cell. Repeated pulses of the whole generator within one tick are deferred (OQ-C6).
The "fires in at most one cell" rule removes a per-unit round budget across engagements: a unit's **active cell** (where its mounts fire) is its Strike target or air operating region if set, else its location (§4.2.2).

**D2 — Who meets whom.**
(a) Everything hostile in a cell fights every tick. Submarines fight as often as surface ships, which the salvo note flags as wrong (§8.5), and nothing ever avoids battle.
(b) **Posture initiative × detection draw.** Initiative comes from postures WS-11 already has; detection is a search-theory rate in total sweep over signature. Submarines appear rarely, ISR buys contacts, and garrisons don't sortie.
(c) Full search-and-evasion game. Too heavy.
→ (b). Evasion is allowed only to mobile non-ground units that saw the initiator first and are at least as fast, and only when their side's forecast falls below their standing ROE threshold (§4.2.5, D7). Ground units can't evade: holding ground is the point, and they leave only by breaking (§4.7).

**D3 — Pairing and kernels.**
(a) Pairing table hard-coded per (domain, domain). Brittle against content (P-6).
(b) **Kernel by mechanism:** mounts and layers → salvo; ground maneuver offense → Lanchester. Which targets a munition can hit is the content `legal` matrix; which medium a target class lives in (surface, subsurface, air, ground, space, facility) drives detection and reach in code.
→ (b). Every cross-domain case in §4.3 falls out of it. WS-05 P-07a's rotary attack hulls deliver "Lanchester support fires against ground units" as salvo supporting fire into the ground step, which is how the Lanchester note already handles CAS (L-2, Taylor 1980 additive supporting fire). The effect is the one P-07a asks for; the mechanism adds the air-defense exposure that a Lanchester `o[w]` term wouldn't have.

**D4 — Region control.**
(a) WS-06 decides control from war outcomes. WS-06 doesn't exist yet, and control would lag combat by a tick and need a second model of who is winning.
(b) WS-11 decides. It owns units, not territory.
(c) **WS-07 decides from the ground engagement it just ran, and owns a small `control` block written in R6b.** One writer, same-tick effect, and the rule is a direct consequence of combat. WS-02's one-writer-per-block-per-stage rule holds; WS-07 gains an R6b function (P-02-C1).
→ (c). WS-06 keeps everything political: who is at war, peace terms, and ownership transfer, which it hands to WS-07 as settlements (P-06-C1).

**D6 — Ranges inside a region.**
(a) v0.2 rule: area layers defend their formation and linked sites anywhere in the cell. Simple, but range-blind: a 40 km PAC-3 battery and a 250 km S-400 defend the same targets.
(b) Persistent sub-cell positions that units move between by order. Faithful, but it is a tactical layer (ConOps §3 out), adds state per unit and micromanagement (R-6).
(c) **Ephemeral adaptive subgrid (Sean's proposal, as specified here).** Positions come from posture and basing rules each tick, so the player still orders only region and posture. The key observation that keeps it thin: over a month, any ship or aircraft can reach any point of its region (15 kn ≈ 12,000 km per tick, WS-11 §4.7.2), so a mobile attacker's position is wherever its target is. What position really decides is **which static defenses cover what is attacked**, and how far fixed launchers reach. Cost is one distance lookup per (layer or mount, target sub-cell).
(d) Continuous coordinates inside a region. More precise, but it needs geometry that WS-08a doesn't have (regions are centroids plus edges) and gives the player nothing to act on.
→ (c). Fixed 3 × 3 everywhere was considered; adaptive n avoids 177 km sub-cells in the smallest regions and leaves those as single cells, which is the "non-small regions only" rule made automatic. The vertical × 2 is read as two altitude bands, because low flight under the radar horizon is the main reason short-range ranges matter at sea (OQ-C7 confirms the reading).

**D5 — Forecast.**
(a) Closed forms only (Armstrong single-salvo normal approximations, Lanchester ODE). Cheapest, but neither covers layers, lots, multiple rounds or frontage.
(b) Naive mean-field: replace each draw by its mean. Same code path, but wrong where it matters: the Armstrong degenerate case gives 0.100 expected survivors against a Monte Carlo 0.512 [V: computed, §4.9], because min/clip at staying power is where battles are decided.
(c) **Moment propagation:** carry (μ, σ²) for each count and use clipped-normal moments at each min/clip. Same case: 0.518 vs 0.512 [V: computed]. It is Armstrong's own approximation, generalized to the full kernel.
(d) Fixed-seed small Monte Carlo (16 trials). Deterministic and accurate, 16× the cost.
(e) Learned surrogate. Opaque, needs retraining whenever content changes.
→ (c), with (d) as the fallback if the prototype's accuracy targets fail (OQ-C4).

**D7 — Standing ROE.**
(a) Pause-and-choose at contact: needs a contact phase that splits the tick; Full (ConOps §3, D-8).
(b) **Standing thresholds read from the unit view.** WS-11 stores them on groups and posture defaults and resolves them (FRC-073); WS-07 only interprets `roe.evade_below` and `roe.withdraw_below`. Deterministic, replay-safe, and the AI uses the same fields.
Who may decline (ConOps OQ-10): if any unit below its threshold could simply leave, `evade_below` would make every weak force untouchable and every search draw meaningless. Declining therefore follows the physical rule v1.0 already had for evasion: the attacker can always choose not to attack; a target can get away only if it detected the threat first and is at least as fast. Ground units hold ground and can't decline (D2); fixed sites and units in port (Garrison) can't move away.
Break-off inside an engagement by re-forecast is Full: it costs a forecast per round, and the side-level `break_loss` and per-unit `withdraw_below` already end lost fights inside the tick.
→ (b), with decline before the engagement and withdrawal after each round.

## 3. Interfaces

### 3.1 Stage placement (WS-02 §3.3)

| Stage | WS-07 function | Writes | Reads (stage-start unless noted) |
|---|---|---|---|
| R6 External | `cbt::resolve` | `engagements` (this tick only) | `force` via `combat_view`, `combat_view_as_seen`, `base_view`, `isr_coverage` (R5b-committed); `space.positions` (R5b-committed); `facility_view` (WS-08b; Full); WS-06 `wars` and `owner`; `control`; map; content |
| R6b Losses | `cbt::apply_control` (new, P-02-C1) | `control` | `engagements` (R6), WS-06 `settlements` (stage start) |
| D1/D2 | `cbt::forecast` (pure, no RNG, no `World`) | nothing | caller-supplied views |

War declarations are orders (D1 player, D2 AI), applied by WS-06 in R1, so a declared war fights in the same tick's R6. Joiners enter by `JoinWar` orders in R1 and fight that tick, never with surprise (P-07-D1; WS-06 §3.4). WS-06 starts no war in R6 (DIP-005: alliance cascades are `JoinWar` orders in the next D2); the rule that a war started in R6 is invisible to WS-07 until tick t + 1, because every R6 function sees the same stage-start `World`, stays as a guard [D]. Surprise is a property of a war's first tick (§4.2.8). WS-11 (`force`) and WS-08 (`space`) apply the records in R6b; WS-07 runs its R6b function after theirs (P-02-C1), so captured bases and withdrawals are already applied when control changes are written.

### 3.2 Input contract (P-07b, accepted)

WS-07 reads `force` only through these WS-11 pure functions, `space` only through `positions` and `facility_view`, and never writes either block (ARC-024).

| Source | What WS-07 uses | Notes |
|---|---|---|
| `combat_view(world, u) -> UnitCombatView` (WS-11 §3.5) | every field; `ground` for land units; `roe` (§3.8) | Adopted as written, plus the additions in P-11-C1 and `roe: Roe` (WS-11 v0.5, P-07-F3) |
| `combat_view_as_seen(world, viewer, u)` (P-11-C1) | ROE decline and Measured-doctrine forecasts | Same rollup with the viewer's `believed_stats` (WS-05 §4.6.4); s as true (perfect BDA, salvo G-4); r = 1, y = 1, x = 0.3 (nominal) [D]; `roe` = the owner's doctrine default for the unit's service and posture (WS-11 §3.5) |
| `base_view(world, b) -> BaseCombatView` | facility targets on Earth | P-11-C1: `layers` hold intrinsic base defenses only (none in MVP); co-located batteries defend through their own unit layers, so nothing is counted twice |
| `isr_coverage(world, p, r)` | detection effort (§4.2.4), Lanchester `j_side` | As WS-11 §4.14.1; for Sol nodes, WS-07 uses the observer's spacecraft sensor sum at that node [D] |
| `space.positions` | node per spacecraft, `dv_stock` | WS-08b §3.2; `node: None` (Transit) is never engaged |
| `facility_view(world, f) -> FacilityCombatView` (WS-08b §3.2, P-08-C1) | space facilities as targets: **Full** (CBT-053) | `target_class` facility, `orbit_regime`, s, `staying_power`, `mass_t`, no layers in MVP. Core doesn't call it (annex §B) |
| WS-06 `wars(world) -> Vec<War { id, sides: [Vec<PolityId>; 2], started: Tick, surprise: bool }>` | hostility, surprise | Updated in R1 from declaration and `JoinWar` orders (DIP-002). Until the WS-06 increment (M6), a stub reads scenario content `wars.ron` [D]; the stub is retired when DIP-002 passes (POAM #109) |
| WS-06 `owner(world, r)` | `controller()` (§3.5) | Runtime ownership (`dip.owner`, P-07-D1); until the WS-06 increment, the tick-0 `ownership.ron` value (WS-02 §3.2 as built) |
| WS-08a map | region terrain, edges (kind, km), centroids, `area_km2` (WLD-039), optional `frontage` (km, WLD-047; unset in the MVP) | `owner` is no longer read from the map (P-07-D1) |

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
    pub sides: [Vec<PolityId>; 2], pub first_strike: Option<u8>, pub surprise: bool, pub rounds: u8, pub end: EndReason,
    pub units: Vec<UnitResult>,          // sorted by UnitId
    pub bases: Vec<BaseResult>,          // WS-11 bases
    pub facilities: Vec<FacilityResult>, // WS-08b space facilities; Full (CBT-053), always empty in Core
    pub control: Vec<ControlChange>,     // filled only on Ground records and Macro front records
    pub macro_losses: Vec<MacroLoss>,    // Macro records only
    pub debris: Vec<(NodeId, f64 /* t */)>, // Full (CBT-053), always empty in Core
}
pub struct UnitResult {
    pub unit: UnitId, pub owner: PolityId,              // owner at resolution, so reports outlive R7's removal (v1.2)
    pub s_before: f64, pub ds: f64,   // 0 ≤ ds ≤ s_before; s_before = s after earlier records this tick
    pub destroyed: bool, pub captured_by: Option<PolityId>, pub withdraw_to: Option<RegionId>,
    pub spent: Vec<Spent>,                               // munitions by (holder, class, lot)
    pub cm_spent: u32, pub dv_spent: f64,                // dv: spacecraft maneuver and co-orbital attack
    pub hits: Vec<Hit>,                                  // received, by (attacker, class)
    pub overkill: f64, pub leakers: Vec<(u8 /* layer index */, u32)>,
    pub evaded: bool,                                    // declined under `evade_below` (§4.2.5); ds = 0
    pub withdrew: bool,                                  // left under `withdraw_below` (§4.4 item 10, §4.5); v1.1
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
- **Withdrawal and capture** are WS-07 decisions that WS-11 applies: `withdraw_to` sets `location` and clears `path`; `captured_by` follows FRC-053/§4.8.1 there. `evaded` and `withdrew` are explanatory only; WS-11 acts on `withdraw_to` alone (FRC-065), so an ROE exit without `withdraw_to` (salvo units) leaves the unit where it is.
- **Explainability.** For each `UnitResult`, Σ_hits `Hit.ds` − overkill = ds exactly (within 1e-12). WS-11's `Lazy` s breakdown gets one term per record, labeled with the engagement and linked to it; the per-hit split is rebuilt by capture replay (WS-02 §3.5).

### 3.4a As-seen report: `report_as_seen` (P-07-U1, v1.2)

```rust
pub struct SeenReport {
    pub id: EngagementId, pub kind: EngKind, pub war: WarId, pub cell: Cell, pub tick: Tick,
    pub sides: [Vec<PolityId>; 2], pub rounds: u8, pub end: EndReason, pub surprise: bool,   // public metadata
    pub own_units: Vec<UnitResult>,      // owner == viewer, exact
    pub own_bases: Vec<BaseResult>,      // base owner == viewer, exact
    pub seen: Vec<Contact>,              // the viewer's contacts at `cell` with source Engagement and seen == tick (WS-11 §4.14.3); no unit IDs, no ds
    pub control: Vec<ControlChange>,     // public: occupation is observable
}
pub fn report_as_seen(world: &World, record: &EngagementRecord, viewer: PolityId) -> SeenReport
```

- **Pure** (reads `world` and `record`, writes nothing, draws no RNG), callable from the UI thread on any ring snapshot that holds the record (WS-09 §3.3).
- **Own side exact.** `own_units` is every `UnitResult` with `owner == viewer`, `own_bases` every `BaseResult` whose base the viewer owns, all fields as recorded, in record order. Allies' units are not own.
- **Other sides only as observations.** `seen` is read from the viewer's contact log, which WS-11 refreshes in R6b from this tick's engagements; nothing about opposing units comes from the record. If the log has no entry (the viewer was not in contact, the log is older than 3 ticks, or the viewer is a macro polity), `seen` is empty and the report shows only the public fields. No count of unseen units is given (change from P-07-U1's "unit count only if none": the count is hidden truth).
- **Not exposed to any viewer except the owner:** `s_before`, `ds`, `spent`, `hits`, `leakers`, `overkill`, `dv_spent`, `cm_spent`, `evaded`, `withdrew`, `first_strike`, and `macro_losses` of other polities. `end` is public (who broke off is observable).
- **Full (P-07-U2):** the engagement annex's hits, leakers and overkill for own units (WS-09 UI-130) read `own_units` directly; they are already in the Core record, so no WS-07 Full row is added.

### 3.5 `control` block: temporary occupation (OQ-F7, OQ-C1; P-02-C1, P-06-C1)

```rust
pub struct ControlState { pub controller: Vec<Option<PolityId>> }   // per region; None = the owner controls. Sea zones always None.
pub fn controller(world: &World, r: RegionId) -> PolityId;          // control[r].unwrap_or(owner(world, r)) for land; panics for sea zones
```

`owner(world, r)` is WS-06's runtime ownership (P-07-D1); before the WS-06 increment it returns the tick-0 `ownership.ron` value.

`control` records **military occupation only**. It is temporary by definition: it never changes ownership, and it ends when the owner's side retakes the region, when WS-06 settles it, or when WS-06 transfers ownership.

| Who | Owns | Interface |
|---|---|---|
| WS-07 | Occupation: who holds a land region militarily now, and the rule that changes it (§4.7) | Writes `control` in R6b; emits `RegionControlChanged`; publishes `controller(world, r)` |
| WS-06 | War and peace: `wars`, surprise, war termination, peace terms, settlements, and **runtime ownership** (the start-state `ownership.ron` is WS-08a's tick-0 value) | Reads `control` and the events to assess war progress; publishes `settlements` (region → controller to restore or install) and ownership transfers, both read by WS-07 at R6b stage start |
| Rule at transfer | When WS-06 transfers a region's ownership to polity p, WS-07 clears `control[r]` if it equals p (occupier annexes) or leaves it set otherwise (still occupied by someone else) | CBT-064 |
| Rule at peace | With no settlement for a region, occupation persists after the war ends (status quo post bellum) until WS-06 settles or transfers it [D] | CBT-064 |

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

Callers choose the inputs: WS-11's `matchup_k` calibration passes true views of preset compositions; WS-06 AI and WS-07's own evasion and Measured doctrine pass `combat_view_as_seen` views (P-2). WS-11 fits k to logit(p_win) against ln(I_A/I_B) by least squares, not to binary outcomes (deterministic outcomes would make the logistic fit degenerate) (P-11-C4). `forecast` ignores ROE exits on both sides (it predicts the fight as if everyone stays) [D]: it is the input to the ROE decision, and modeling the opponent's exits would need its private ROE.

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
| P-07-R1 | WS-01 (D-8, D-18(e)) | **v1.1, accepted with changes:** §3.8, §4.2.5, §4.4 item 10, §4.5. Engage / EvadeIf / WithdrawIf become the two thresholds of P-07-F3; `EvadeIf` declines before the engagement (break-off inside it is Full, CBT-066); the decline rule answers ConOps OQ-10; AI uses the same fields |
| P-07-F3 | WS-11 §8.1 (v0.5) | **v1.1, accepted:** WS-07 reads only the resolved `UnitCombatView.roe` (the enemy's from `combat_view_as_seen`), never groups or polity defaults |
| P-07-W1 | WS-08a §8.1 | **v1.1, applied:** CBT-015 counts 44 / 26 / 62 and sub-cell sides from `area_km2`; §4.4 item 5 coverage re-derived [V: computed] |
| P-07-W2 | WS-08a §8.1 | **v1.1, applied:** `frontage(r)` is the region attribute when set (§4.5) |
| P-07-U1 | WS-09 §8 (v0.1) | **v1.2, accepted with changes:** §3.4a `report_as_seen`; `UnitResult.owner` added; no unit count when the viewer has no contact entry; CBT-095 (Core) |
| P-07-U2 | WS-09 §8 (v0.1) | **v1.2, accepted, note only:** hits, leakers and overkill are Core record fields; the annex that shows them is WS-09's Full row UI-130 (§3.4a) |
| P-SAL | WS-08b §8 | **v1.2, accepted, applied to the salvo note (v0.5):** `orbit_regime` is WS-08b's `OrbitRegime` (WLD-060); spacecraft refill per WS-08b §4.9.6; G-7 closed by §4.9.7–4.9.8 |
| P-07-D1 | WS-06 §8.2 | **v1.1, applied:** `owner(world, r)` in `controller()` (§3.5); joiners in R1 without surprise (§3.1); §4.10.1 stub is the fallback for WS-06's rule |

### 3.8 Standing rules of engagement (P-07-R1, P-07-F3; D-8, D-18(e))

```rust
// WS-11 §3.2, resolved per unit by WS-11 §4.7.4 and passed in UnitCombatView.roe
pub struct Roe { pub evade_below: Option<f32>, pub withdraw_below: Option<f32> }   // both None = Engage
```

| ConOps name | Field | Meaning in WS-07 | Where |
|---|---|---|---|
| Engage | both `None` | Fights every engagement it is part of until the rounds end, its side breaks, or it is destroyed | — |
| EvadeIf { p_win_below } | `evade_below: Some(p)` | **Decline before the engagement** when its polity's `forecast` p_win < p: an initiator withholds initiative; a target evades if the detection-and-speed rule allows it | §4.2.5 |
| WithdrawIf { s_below } | `withdraw_below: Some(s)` | **Leave the engagement** after any round or sub-round that ends with the unit's s < s (or at the start if already below): ground units through `withdraw_to`; others disengage in place | §4.4 item 10, §4.5 |

Rules:
- WS-07 reads ROE only from `combat_view(world, u).roe` for its own decisions about u, and from `combat_view_as_seen` for the other side (which shows the doctrine default, never a private override). It never reads groups or polity defaults and stores no ROE (CBT-013).
- Thresholds are in (0, 1) (WS-11 validates `SetRoe`). Both may be set; Core doctrine defaults are WS-11's (Patrol, Recon, Transit → evade below 0.3; else Engage).
- AI polities and the player's Auto delegation use the same fields; WS-07 has no AI-specific path (D-18(e)).
- An ROE exit never causes capture: a ground unit with no route keeps fighting; capture follows only a broken side (§4.7 item 1).
- Exits are explained in the record: `evaded`, `withdrew`, `withdraw_to`, and a `cbt.roe_exit` notification (§3.9).

### 3.9 Notifications (P-02-R4, ARC-027, SYS-012)

WS-07 raises notifications only through the WS-02 contract (kind, severity, subject, audience, tick, source `"cbt"`, breakdown link or same-tick event); display text is WS-09 content. This table is the registration request to WS-02 (P-02-C3). Kinds are batched: one notification per kind, polity and tick, whose payload lists the engagements, regions or units. "Own" = audience is the subject polity. WS-07 has no Critical kind: war declarations are WS-06's (`dip.war_declared`) and unit losses WS-11's (`frc.unit_lost`).

| Kind | Raised when (for polity x) | Severity | Audience | Breakdown link or event | Interrupt default | Tier |
|---|---|---|---|---|---|---|
| `cbt.engagements` | units or bases of x were in at least one engagement this tick | Info | Own | the records (engagement ids) | selectable | Core |
| `cbt.region_lost` | control of a region x owns or controlled passes to an enemy | Warning | Own | `RegionControlChanged` | ● selectable (D-2 "war or crisis") | Core |
| `cbt.region_taken` | x's side takes or liberates a region (x is the new controller, or the owner regaining it) | Info | Own | `RegionControlChanged` | selectable | Core |
| `cbt.roe_exit` | a unit of x evaded or withdrew under its ROE | Info | Own | the record's `UnitResult` (`evaded`, `withdrew`, `withdraw_to`) | selectable | Core |
| `cbt.strike_out_of_reach` | a Strike order of x fired nothing because the target was out of reach | Warning | Own | `StrikeOutOfReach` | selectable | Core |

● = suggested on by default (WS-09 owns defaults).

## 4. Model

### 4.1 Tick phases (R6, `cbt::resolve`)

| Phase | Work | Order |
|---|---|---|
| P0 Build | Views for every alive unit of high-fidelity polities with a cell; bases; space positions. A working copy holds s, stock lots, CM, Δv and sorties left, and is updated after each engagement | units by `UnitId` |
| P1 Contacts | Hostile pairs per (war, cell); initiators; detection draws (§4.2.4); contact groups (§4.2.7); surprise (§4.2.8); ROE declines: initiators, regroup once, then target evasion (§4.2.5) | wars by id, cells by code, groups by lowest `UnitId`, polities by `PolityId` |
| P2 Space | Salvo engagements at Sol nodes (§4.8), one per contact group | node id, then group |
| P3 Sea | Salvo engagements in sea zones, one per contact group | region id, then group |
| P4 Land salvo | Salvo engagements in land regions, one per contact group: air-to-air, air and missile defense, strikes on bases and units, CAS and attack helicopters, naval fire support | region id |
| P5 Land ground | Lanchester engagements in contested land regions, starting from P4's working s (§4.5–4.6) | region id |
| P6 Control | Control decisions (§4.7); written to `ControlChange` on the region's Ground record | region id |
| P7 Macro | Reduced form for fronts with macro participants (§4.10) | war id, then polity pair |

Engagement ids are assigned in this order. Cell code: Region r → r; Node n → 65,536 + n.

### 4.2 Engagement generator

**4.2.1 Hostility.** Units of polities i and j are hostile iff i and j are on opposite sides of an active war in WS-06 `wars` (stage start). A unit whose owner is in two wars that both reach the cell fights in the lower war id only [D].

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

**4.2.5 Declining an engagement (EvadeIf; P-07-R1, ConOps OQ-10).** Applies to salvo engagements only; ground units never decline (D2). Done in P1 after contact groups and surprise, in three steps [D]:

1. **Decision forecast.** For each polity p with a unit in a contact group whose `roe.evade_below` is set: one `forecast` per (p, group), Salvo kind, with p's side as its own present units' `combat_view` and the other side as the enemy units p's side **detected**, through `combat_view_as_seen(p, ·)`; bases and sites as `base_view`; `first_strike: Auto`. The forecast is computed only when some unit of p needs it, and is reused in steps 2 and 3.
2. **Initiators withhold.** An initiator whose p_win < its `evade_below` withholds initiative: it doesn't initiate, so it creates no link of its own in the §4.2.7 graph. Contact groups are rebuilt once from the remaining initiators (no second round of withholding); a group left with no initiator produces no engagement. An initiator can always withhold; it can still be engaged if the other side initiates against it, and then step 3 applies to it like any target.
3. **Targets evade.** A unit in a rebuilt group evades it if all hold:
   - it is mobile: domain Sea, Air or Space; not `ground_fixed`; posture not Garrison (alongside or on the ground); not a base or facility;
   - it saw the threat: its side detected at least one opposing initiator in the group (§4.2.4);
   - it is fast enough: its `speed` ≥ the fastest such detected initiator's `speed` (for Space units, `speed` as rolled up by WS-11 §4.3.2) [D];
   - it isn't surprised: no evasion by the defending side on a war's surprise tick (§4.2.8);
   - its polity's p_win (step 1, recomputed on the rebuilt group if it changed) < its `evade_below`.
   Evaders get a `UnitResult` with `evaded = true`, ds = 0 and no fire, and are removed from the group before the engagement runs. A group in which one side has no non-evading units left ends with `EndReason::Evaded` and no rounds.

Evasion can't cascade: removing evaders doesn't re-run steps 2–3 [D]. Defaults (WS-11 doctrine): Patrol, Recon and Transit evade below 0.3, so a patrol that meets a superior force it saw coming slips away, while one surprised, outrun or blind fights. Units in Defend evade only if the player or doctrine sets a threshold, and then only by this physical rule.

**4.2.6 Reach of fire (Earth).** A mount can fire into its active cell from its location only if the munition's range band allows it [D]:

| Band | Reach from `location` |
|---|---|
| `point` | same cell |
| `area` | same cell, or the littoral pair (a sea zone and a land region joined by a `Coast` edge) |
| `extended` | any region one edge away with edge `cost` ≤ `extended_km` = 600 |
| `theater` | haversine(centroids) ≤ `theater_km` = 3,000 |

Band-to-km values live in `combat/reach_bands.ron`. A Strike order out of reach fires nothing and emits `StrikeOutOfReach`. Space reach follows WS-08b `reach.ron` (§4.8).

**4.2.7 Contact groups (several engagements per cell).** Within a (war, cell), salvo fighting is split into separate engagements:
1. **Formations.** Each unit belongs to one formation: its lowest tactical WS-11 group (`UnitCombatView.group`: squadron, wing, orbital group; else its JTF; P-11-C1), or itself if it has none. Bases and space facilities are their own nodes.
2. **Links.** Formation X (side A) links to formation or site Y (side B) if a unit of X detected a unit of Y (or Y is a fixed site in X's active cell) and X or Y holds an initiator with a legal target there. A remote shooter links into the cell like any formation. **Site defense:** a friendly formation links to a friendly base it can defend under the subgrid ranges (§4.2.9), so strikes on that base join its engagement. Theater overlay defenders (§4.2.10, Full) don't link; they serve engagements without merging them. Initiators that withhold under ROE (§4.2.5) create no links.
3. **Engagements.** Each connected component of this graph (union-find, deterministic order) is one salvo engagement. A unit therefore appears in at most one salvo engagement per cell per tick, and two fights far apart in one sea zone stay separate unless one side's search draws put them in contact.
4. **Ground** is unchanged: one Lanchester engagement per (war, land region), with every ground unit of both sides present, because they share the region's frontage.

**4.2.8 Surprise (OQ-C3).** A war's first tick may carry `surprise` (WS-06 sets it when the declarer chose a surprise attack and the defender had no warning by WS-06's rule, P-06-C1). For that tick only, in every engagement of that war [D]:
- the attacking side wins round 1 of every salvo engagement (one-sided first strike, salvo M-8), without the detection contest;
- defender units that were **not on alert** (posture Garrison, Transit, Recon or Deter) have r × f_surprise for mounts and layers, f_surprise = 0.3, and defender ground units in Garrison get no Defend π;
- defender units already in Defend, Patrol, Blockade, Attack or Strike are on alert and are unaffected, so a defender that read the warning signs and changed posture blunts the surprise. That is the intended lesson: warning is worth little unless it changes posture.
- defender units can't evade (§4.2.5); joiners never carry surprise (WS-06 DIP-055).
Historical shape: annex §D (C11).

**4.2.9 Operational subgrid (D6).** Used only inside salvo engagements; ground (Lanchester) engagements stay region-wide.
- **Grid.** Region area A (WS-08a attribute `area_km2`, P-08a-C1), L = √A, n = clamp(round(L / L_sub), 1, 3) with L_sub = 400 km; content may override n per region. The region is treated as a north-up square of side L split into n × n sub-cells of side L/n; sub-cell centers are 0, L/n or L/n·√2 apart (and 2L/n, … for n = 3). Altitude bands are an ordered content list (`subgrid.ron`), each with the target and threat classes it holds and an optional reach cap for surface- and ground-based layers. Default two [D]: `low` (surface, subsurface, ground, ground-effect, rotary, and threats with a `low` profile: subsonic sea-skimmers, cruise missiles, torpedoes; reach cap `horizon_km`) and `high` (everything else; no cap). Candidates for a third band, to be tested in C6/C8 rather than assumed: a medium band where short-range air defense (MANPADS, guns) can't reach, or an exo-atmospheric band, which the theater overlay (§4.2.10) already covers. On the current map (`area_km2`, WS-08a v0.5) with L_sub = 400 km: 44 regions are 1 × 1, 26 are 2 × 2 and 62 are 3 × 3; sub-cell sides are 32–595 km, 313–494 km and 340–2,794 km respectively [V: computed from `regions.ron`, 2026-12-01; P-07-W1]. Land regions are land-only areas, so most coastal and island regions are 1 × 1 or 2 × 2, and 19 of the 22 sea zones are 3 × 3.
- **Positions (ephemeral, by rule, every tick):**

| Entity | Sub-cell |
|---|---|
| Base | its `subcell` (P-11-C6) if set; else coastal kinds (Naval, Shipyard) in the boundary sub-cell toward the region's first `Coast` neighbor (lowest edge cost), others in the center sub-cell (n = 3) or the sub-cell nearest the region centroid |
| Unit in Garrison | its home base's sub-cell (or the center sub-cell if homed elsewhere) |
| Static defender: Defend posture, `ground_fixed`, or any unit with area/theater layers in Defend | the sub-cell of the friendly base it is nearest to by the rule above; land formations in Defend without a base face the threat: the boundary sub-cell toward the region they were last attacked from, else toward the nearest hostile-controlled neighbor |
| Mobile initiator (Attack, Patrol, Blockade, Strike by aircraft) and its formation | the sub-cell of its highest-priority detected target; a formation attacking targets in several sub-cells splits by target, ties by lowest sub-cell index |
| Remote shooter (fixed launcher firing into a region) | outside the grid; its reach is measured to sub-cell centers from its own position (its base's sub-cell, or for another region the centroid distance plus the target sub-cell's offset) |
| Patrol or Transit units with no target | their formation's centroid sub-cell (center, or the one nearest the sea lane they entered by) |

- **Ranges.** Band km (content): point 20, area 150, extended 600, theater 3,000 [D]. A layer defends a target in its own sub-cell always; in another sub-cell when the center distance ≤ its band km. A mount in a fixed position reaches a target sub-cell when distance ≤ its munition band km. Inside one sub-cell, the v0.2 rule applies (area layers pool within a formation and defend it and its linked sites).
- **Radar horizon (altitude).** Against `low` threats and targets, a surface- or ground-based layer's reach is min(band km, `horizon_km` = 30) [V: computed from d ≈ 4.12(√h₁ + √h₂) km for a 25 m antenna and a 5 m target; the formula is the standard 4/3-Earth radar horizon, R], so it defends only its own sub-cell. If its side has an airborne early-warning or networked sensor unit (`sensor` from an air unit with the `aew` flag, P-11-C1) present in the engagement, the reach is the full band km. This is the cooperative-engagement lesson in one rule: AEW lets area defense cover beyond the horizon.

**4.2.10 Theater missile-defense overlay (Full, CBT-018; annex §A).** In Full, theater-band layers also defend other cells within their band km against `ballistic`, `hypersonic_glide` and `orbital_kv` threats, as remote defenders sharing channels and stock across engagements. **Core default:** a theater-band layer is an ordinary layer in its own cell, covering sub-cells by its band km (so its whole region); the overlay flag and the overlay threat-class list are content that Core doesn't read.

### 4.3 Pairing and kernel selection

`TargetClass` becomes a content row with a code-level `medium` ∈ {surface, subsurface, air, ground, space, facility} (P-05-C1). Code uses the medium for detection and cells; content `legal[munition_class, target_class]` decides what can hit what; `pk[interceptor_class, threat_class]` decides what can stop what. Munition designs carry no target class (P-05-C2): a munition is never a unit or a site, so it never appears in a target list; it is engaged only as a threat. Loitering munitions and expendable drones count as munitions; reusable uncrewed aircraft are aircraft units with an ordinary target class.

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
| Spacecraft vs space facility | salvo | Facility target from `facility_view` (Full, CBT-053) |
| Ground-effect craft | salvo | Detected as surface; legal targets of anti-ship and anti-air classes per content |
| SSBN, strategic legs | — | Not engaged as strategic forces; an SSBN at sea is an ordinary subsurface target if found (WS-11 §4.11) |

### 4.4 Salvo kernel

Salvo §5 steps 1–9, §6 and §7 are adopted with these changes [D unless noted]:

1. **Hooks** per §3.3. Fire plan: `fire[u,w] = min( n_int(rate·s·r), Σ lots available − reserve_frac·cap, want )`. Aircraft: ready = aircraft·s·r, sorties = sortie_rate·min(1, y), per-sortie loadout from base stock (salvo §7.2).
2. **Integer counts.** `n_int(z) = floor(z) + Bernoulli(z − floor(z))` (stream purpose FRAC), so small units still fire in expectation. The forecast uses z directly.
3. **Pooling.** Shooters of one side with identical (munition class, lot, p_hit) fire as one binomial. This is exact (sums of independent binomials with the same p) and is the main performance lever (§4.12).
4. **Lots.** Firing draws lots per the doctrine's `best_first` (default) or `oldest_first` (Conserve). Spent counts are recorded per (holder, class, lot). Lot stats are read, never written (FRC-063).
5. **Layer coverage** follows the subgrid (§4.2.9): within its sub-cell an area layer pools within its formation and defends that formation and its linked sites; across sub-cells it defends targets within its band km (horizon-limited against low threats unless AEW is present). Point layers defend their own unit. Theater-band layers add the cross-region overlay in Full (§4.2.10). Why (the coverage analysis behind OQ-C5, re-derived in v1.1 from WS-08a `area_km2`, P-07-W1): the equivalent radius √(A/π) is 18–1,873 km for land regions (median 416; smallest the Marianas, Ryukyu, Palawan and Hawaii, 18–80 km; largest Antarctica) and 331–4,728 km for sea zones (median 1,742) [V: computed from `regions.ron`, 2026-12-01]. Land regions are now land-only, so the v1.0 Voronoi overstatement of coastal and island regions is gone. Real defensive ranges are 40 km and up for PAC-3, 150–200 km for THAAD, 80–250 km for the S-400's 48N6DM, an official 240 km for SM-6, and about 1,200 km for SM-3 Block IIA [V: secondary sources in §10]. One 40–250 km battery therefore covers about 1–36% of a median land region's area, and a 250 km battery covers all of only 22 of the 110 land regions (mostly small islands and the Caucasus) [V: computed]. The v0.1 rule (area layers protect everything in the cell) still overstates area defense severalfold in a median region, so area defense stays tied to sub-cells and formations. A 1,200 km theater interceptor covers a whole median land region (104 of 110 entirely), and 63% of land/strait edges are ≤ 1,200 km long (93% ≤ 2,500) [V: computed; edges unchanged], which is the case for the Full overlay. `prototypes/combat/fixtures.py` still computes the v1.0 Voronoi figures; M2(f) switches it to `area_km2` (POAM #174).
6. **Damage vs ground units.** `leth_eff = leth_lot[ground] × (Σ_t K[w,t]·c_v[t]) / (Σ_t K[w,t]·c_ref[t])`. The reference mix gets the lot's design lethality exactly; composition shifts it by the K row. Δs = hits·leth_eff / S_v, as for any target.
7. **Detection margin** per salvo §6 plus the scouting term: margin_A = sensor_best_A + ln q(x of that unit) + w_isr·ln(1 + isr_A) − signature_mean_B − ew_mean_B. Round 1 is one-sided when |margin_A − margin_B| > `first_strike_margin`.
8. **Space maneuver.** For spacecraft, the soft layer is maneuver: it consumes `dv_per_threat` from `dv_stock` instead of CM while Δv lasts (WS-08b §4.9.8 item 3); spent Δv goes to `dv_spent`.
9. **Termination** per salvo §5 step 9: `R_max`, a side's staying-power-weighted loss share > its `break_loss` (staying-power-weighted mean of its units' doctrine values), or no legal offensive stock left. Units that left under ROE (item 10) count in the loss share with their losses at exit.
10. **WithdrawIf (P-07-R1).** A unit with `roe.withdraw_below = Some(t)` whose working s < t at the engagement start or at the end of any round leaves the engagement: it fires no further rounds, its layers stop defending, and it is no longer a target in this engagement [D]. It gets `withdrew = true` and `withdraw_to = None` (ships, aircraft and spacecraft disengage within their cell; aircraft return to base as usual). Ground units hit by salvo fire in P4 are checked again at the start of P5 (§4.5). Bases, facilities, `ground_fixed` units and units in Garrison never withdraw. Break-off by re-forecast inside an engagement (`evade_below` after round 1) is Full: CBT-066, annex §C; Core default none.

### 4.5 Ground kernel

Lanchester §4.1–4.6 are adopted with ρ = r·g(y) and ε = q(x) (§3.3), and these rules [D]:

- **Who fights.** A ground engagement runs in land region r for war w when a side has ground units (`ground: Some`) present in r in Attack posture, and the other side has ground units present. The **defender** is the side containing `controller(r)`; the other is the attacker. Defender units in Attack posture (a counterattack) don't get the Defend π.
- **Incoming-fire multiplier:** π_v = π_terrain[terrain(r), posture_v] × π_cross, with π_cross = 1.5 for attacker units that entered r via a `Strait` or `Coast` edge this tick (P-11-C1 `entered_from`), else 1.
- **Frontage.** Each side may engage up to `frontage(r)` km: the region attribute `frontage` when set (WS-08a WLD-047, P-07-W2; unset in the MVP content), else `frontage_km[terrain]` from WS-07 content. Units are ordered Attack/Defend first, then by `UnitId`; the last unit that fits partly gets `front_u` ∈ (0, 1].
- **Common mode:** g ~ Gamma(κ_ground, 1/κ_ground) per (side, weapon class, sub-round), κ_ground = 20.
- **Break.** After each sub-round, a side whose staying-power-weighted loss share since the engagement start exceeds its `break_loss` breaks; the engagement ends (§4.7 applies).
- **WithdrawIf (P-07-R1).** At the start of P5 and after each sub-round (before the break test), a mobile ground unit (`mobility` > 0) with `roe.withdraw_below = Some(t)` and working s < t leaves the engagement if it has a route: `withdraw_to` = the §4.7 item 1 destination (attackers try `entered_from` first). It gets `withdrew = true`, stops firing, frees its frontage for the next unit in order, and no longer counts as present for the break test or for §4.7. With no route, it stays and fights; ROE never causes capture [D]. Its losses so far count toward its side's loss share.

### 4.6 Coupling salvo and ground (G-6)

P4 and P5 run on one working copy. Salvo hits on ground units in P4 reduce s before P5 starts, so CAS and missile fires shape the ground fight in the same tick, and the two kernels never count the same weapon: WS-11's rollup puts unguided tube and rocket artillery in `o[indirect]` and guided fires in mounts (WS-11 §4.3.2), and WS-07 uses `o[w]` only in P5 and mounts only in P2–P4. Air-defense brigades are both: their layers act in P4 and their `GroundStats` (mostly `soft`) make them targets in P5.

### 4.7 Region control (OQ-F7)

Evaluated in P6 for every land region with a Ground record this tick, and for every land region where a side has ground units in Attack posture and the controller's side has none (an unopposed entry, recorded as a Ground record with `rounds = 0` and `end = Unopposed`).

1. **Withdrawal of a broken side.** Each of its ground units in r gets `withdraw_to`: the adjacent land region (Land or Strait edge) controlled by its side with the lowest edge cost, ties by `RegionId`. A broken attacker tries its `entered_from` region first. A unit with no such region is `captured_by` the strongest polity of the other side present in r (largest Σ s·staying power; ties by `PolityId`). Immobile ground units (`mobility` = 0) in r are captured instead of withdrawing.
2. **Flip.** If attacking ground units with s > s_min remain in r and no defending ground units do (destroyed, broken, withdrawn under ROE, or absent), control passes to the attacking polity with the largest Σ s·staying power in r. If the region's owner is on the attacking side, control returns to the owner (liberation, `control[r] = None`).
3. **Captured on flip.** Bases in r owned by a polity of the losing side get `captured_by` the new controller (WS-11 FRC-053). Units homed at such a base with status Mothballed or Refit are WS-11's to capture with it (P-11-C3).
4. **Otherwise** the region is contested and control stays as it is.
5. **Settlements and transfers.** In R6b, `apply_control` first writes this tick's `ControlChange`s, then applies WS-06 `settlements` and ownership transfers (stage start) per the §3.5 contract: a settlement `(region, to)` sets the controller (`None` if `to` is the owner); a transfer to p clears the entry if it equals p. With neither, occupation persists after a war ends [D].
6. Sea zones are never controlled. Air and missile units never take control.

### 4.8 Space engagements (WS-08b P-07a)

- Presence by `space.positions`: entities at the same node in the same tick share a cell; `node: None` (Transit) is never engaged.
- Remote shooters by `reach.ron`: `SurfaceToOrbit { body, max_regime }` lets a land unit in a region of that body fire into nodes of that body up to `max_regime`; `Adjacent { max_dv }` lets a spacecraft fire into a node one edge away if the edge Δv ≤ `max_dv` and its `dv_stock` covers it, and the edge Δv is recorded in `dv_spent` [D: one traversal per engagement]. WS-07 owns legality and Pk per munition class; WS-08b owns the vocabulary and adjacency.
- Postures: space units initiate in Patrol (and against Attack/Strike intruders in Defend); a space combat group's ASAT uses `Strike { target: Node }` for adjacent-node attacks.
- Maneuver defense per §4.4 item 8. Detection λ_space = 1.0 (space objects are tracked); signature still drives first strike.
- **Facility targets and debris are Full** (CBT-053, annex §B; #94, with WS-08b WLD-100–105). Core default: space facilities are not targets and `facilities` and `debris` stay empty. In Full, each destroyed spacecraft adds `(node, UnitCombatView.mass_t)` and each facility loss `(node, FacilityCombatView.mass_t)`-based mass to `debris`; WS-08b applies its §4.9.7 rule in R6b.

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

### 4.10 Macro tier (P-7, SYS-006)

Macro polities hold no units (WS-11 §4.12), so no tracked engagement can include them. Two cases [D]:

| Case | Resolution |
|---|---|
| Macro vs macro (no high-fidelity polity in contact) | Reduced form (§4.10.2) |
| Macro in **contact** with a high-fidelity enemy: they share a Land or Strait edge, or the enemy's units are present in, or strike into, a region the macro polity controls or a sea zone adjacent to one | **Force promotion** (§4.10.1), up to a cap; above the cap, reduced form |

**4.10.1 Force promotion.** The macro polity's `force` block is promoted to detail while its economy, governance and R&D stay macro (P-02-C2). WS-11 builds its units with the §4.12 promotion recipe (era preset mix scaled so Σ V·s = P_d per domain, conserving I_d; P-11-C5), at its owned bases. From the next tick its units fight with the real kernels like any others. Their postures come from WS-06's macro force rule (WS-06 §4.10.2, which adopts this stub with aims-limited Attack); the stub stays as the fallback when WS-06's rule is absent (before the M6 increment) [D] (P-07-D1): land units split across front regions (owned regions adjacent to enemy-controlled ones) in proportion to adjacent enemy ground strength, in Defend, switching to Attack where the as-seen forecast gives p_win > 0.6; ships Patrol the adjacent sea zones; air squadrons Defend over front regions; strategic units Deter. When the polity's last war with a high-fidelity enemy ends, the force block is demoted, conserving I_d (WS-11 FRC-122). Cap: at most `n_force_promo` = 4 macro force blocks promoted at once [D], chosen by largest I in contact, ties by `PolityId`, because each adds up to ≈ 300 units to the SYS-008 load. Over the cap, the reduced form applies to that polity. Whole-polity promotion (WS-02 §3.8) remains available to WS-06 when a macro polity becomes strategically central; force promotion is the cheap default.

**4.10.2 Reduced form.** For each war with an unpromoted macro participant, per tick and per domain d [D]:

```
I_X,d   = Σ macro participants' I_d (WS-11 MacroForce)  +  Σ committed high-fidelity units' I_u in d     (X = side A or B)
          committed = posture Attack, Defend, Patrol, Blockade or Strike, and not in any tracked engagement this tick
w_X     = I_X,d ^ k_dd                                      (k from WS-11 matchup_k.ron, same domain pair)
ℓ_A,d   = λ_d · w_B / (w_A + w_B)          ℓ_B,d = λ_d · w_A / (w_A + w_B)          (loss fraction this tick)
λ_d     = Land 0.02, Sea 0.03, Air 0.04, Space 0.05, Strategic 0
```

Losses: a macro participant loses `MacroLoss { dp = ℓ }` of P_d; each committed high-fidelity unit gets ds = ℓ·s. **Fronts:** for each pair of opposing belligerents sharing a Land or Strait edge where at least one is macro, with p = w_A/(w_A + w_B) for Land, the leading side takes one region per tick with probability ν·max(0, 2p − 1), ν = 0.25: the lowest-id region controlled by the trailing side that is adjacent to the leader's controlled regions (stream purpose MACRO). Fixture: I_A = 200, I_B = 100, k = 2, λ = 0.02 → ℓ_A = 0.004, ℓ_B = 0.016; Land p = 0.8 → advance probability 0.15 [V: computed].

This is the one place combat uses the potential index. WS-11 §4.13 says resolution never uses it; that holds for tracked engagements, and an unpromoted macro polity has nothing else to use. Force promotion keeps every fight that involves a high-fidelity polity's forces on the real kernels unless the cap binds (OQ-C2).

### 4.11 RNG and explainability

- Tag `"cbt"`. Kernel streams: entity = engagement id, purpose = round × 16 + p with p ∈ {ALLOC, AIM, SOFT, AREA, POINT, FRAC, GROUND} (ground: sub-round in place of round). Detection: entity = war id × 2^20 + cell code, purpose DETECT. Macro: entity = war id × 2^16 + polity-pair index, purpose MACRO. No key repeats in a tick (WS-02 §3.4 check).
- Draw order inside every stream: sorted by side, then `UnitId`/`BaseId`, then class index (P-4).
- `forecast` takes no RNG and no `World`.
- Breakdown: each `UnitResult.ds` = Σ `Hit.ds` − overkill (§3.4); control changes are events naming the engagement.

### 4.12 Performance (SYS-008, WS-02 §5: R6 combat 10 ms)

| Part | Budget (ms) [D] |
|---|---|
| P0 views and working copy | 1.0 |
| P1 contacts, detection and ROE decision forecasts | 1.5 |
| P2–P4 salvo | 5.0 |
| P5 ground | 1.5 |
| P6 control, P7 macro, records | 0.5 |
| Margin | 0.5 |

Reference wartime load: 50 salvo engagements × 3 rounds and 20 ground engagements × 4 sub-rounds, ~30 units per engagement (salvo §10 estimate: ≈ 10⁵ draws, 5–10 ms before pooling). Contact groups reduce cost: an engagement's draws scale with its own units, not the cell's. Force promotion adds up to 4 × 300 units, which the CBT-092 bench must include. Levers, in order: skip empty (unit, class) cells; pool identical shooters (§4.4 item 3); R_max = 2 for engagements with < 4 units per side. RNG streams: ≈ 50·3·6 + 20·4 + detection ≈ 1,300 streams × 288 ns ≈ 0.4 ms [V: WS-02 §3.4 measured cost × count]. `forecast` ≤ 50 µs for 2 × 15 units, 3 rounds (charged to its caller's budget; WS-07's own ROE decision forecasts are charged to P1: at most one per (polity, contact group) with an `evade_below` set, ≈ 20 in the reference load ≈ 1 ms worst case [D]).

## 5. Requirements

| ID | Requirement | Acceptance criterion (testable) | Trace | Tier |
|---|---|---|---|---|
| CBT-001 | WS-07 SHALL read `force` only through `combat_view`, `combat_view_as_seen`, `base_view` and `isr_coverage`, read `space` only through `positions` and `facility_view`, and write only `engagements` (R6) and `control` (R6b). | Grader grep: no other `force`/`space` field access in `crates/sim-core/src/combat/`; no WS-07 function returns a `ForceBlock` or `SpaceState`; ARC-024 passes with `cbt::resolve` in place of the stub. | ARC-024, P-10, SYS-009 | Core |
| CBT-002 | Combat content SHALL load with `deny_unknown_fields`, and its matrices SHALL be complete and in range. | The core content loads; fixtures with a missing `pk` cell, a `pk` of 1.2, a negative K entry, a `legal` entry naming an unknown target class and a munition class without `threat_class` each report their error naming file and ID, all in one run (ARC-051). | P-6, SYS-007 | Core |
| CBT-003 | Target classes SHALL be content rows with a code-level medium; legality SHALL be content only. | A test scenario adds `tc.test_airship` (medium air) and one munition class listing it, in content only: the munition engages it and nothing else does, with no code change. The `ground_effect` fixture is legal to the AShM and AAM classes and not to `torpedo`; a `rotary` fixture is legal to MANPADS/point SAM and AAM; no munition design has a target class, and content validation rejects a `legal` or `lethality` entry that would only matter if one did. | P-6, WS-05 P-07a | Core |
| CBT-010 | s, r, y and q(x) SHALL each enter the salvo kernel once, at the §3.3 parameter. | Forecast fixtures (deterministic): halving r halves expected fire and channels and leaves staying power, signature and stock unchanged; halving s halves fire and channels; y 1 → 0.5 halves an air squadron's sorties and leaves a ship's fire unchanged; y 1 → 2 changes nothing; x 0.3 → 1.0 multiplies p_hit by q(1)/q(0.3) = 1.5/1.01 below the cap. | P-07-F1, WS-11 §3.5 | Core |
| CBT-011 | Lanchester fire SHALL use ρ = r·g(y) and ε = q(x). | g(0.25) = 0.25, g(1.5) = 1.031606, g(2) = 1.043233 within 1e-6; a unit's expected hits scale by r·g(y)·q(x) exactly in the forecast; FRC-013's halved-readiness unit halves its expected ground fire. | P-07-F1 | Core |
| CBT-012 | Hit and intercept probabilities SHALL be capped. | σ·p_rel·q = 1.2 and pk·q = 1.1 both yield 0.98; no probability outside [0, 1] in a 120-tick wartime run (property test). | §3.3 | Core |
| CBT-013 | WS-07 SHALL read standing ROE only from the resolved `UnitCombatView.roe` (the other side's from `combat_view_as_seen`), treat both thresholds `None` as Engage, and apply the same rules to AI and player units. | Grader grep: no read of group or polity ROE fields in `crates/sim-core/src/combat/`, and no ROE stored in `engagements` or `control`; two scenarios differing only in whether polity p is player-controlled or AI give identical records for the same views; a unit whose group overrides its doctrine default is forecast by the enemy with the default (as-seen) and decides with the override. | §3.8, P-07-F3, D-18(e), WS-11 FRC-073 | Core |
| CBT-015 | The subgrid size SHALL follow the region area. | With L_sub = 400 km: a region of area 0.16M km² → n = 1; 0.81M km² → n = 2 (L = 900); 1.44M km² → n = 3; 25M km² → n = 3; a content override n = 1 wins; the current map's counts are 44 / 26 / 62 from the `area_km2` the content tool writes (WLD-039). | §4.2.9, P-07-W1 | Core |
| CBT-016 | Sub-cell positions SHALL be ephemeral and follow the rules table. | Fixture region n = 3: a Naval base sits in the boundary sub-cell toward its first Coast neighbor; a Garrison ship at that base shares it; a Patrol destroyer attacking a target in sub-cell 8 resolves in sub-cell 8; `force` and `space` hashes are unchanged by positions (no state written); two runs give identical positions. | §4.2.9, ConOps §3 | Core |
| CBT-017 | Layers and fixed mounts SHALL cover by sub-cell distance and altitude band. | n = 3, sub-cell side 400 km: an area layer (150 km) defends only its sub-cell; an extended layer (600 km) defends orthogonal and diagonal neighbors (400, 566 km) and not the far corner (1,131 km); against a `low` sea-skimmer, the extended layer defends only its own sub-cell, unless an `aew` air unit of its side is in the engagement, in which case it covers the neighbors again; a coastal battery with a 150 km munition can't reach a target two sub-cells away; a test scenario adding a third band (`medium`, cap 5 km for a point layer class) in content only changes coverage accordingly with no code change. | §4.2.9 | Core |
| CBT-018 | Theater layers SHOULD defend other regions against ballistic, glide and orbital threats only, with shared channels (annex §A; Core default: own cell only). | Fixture: a theater layer with 4 channels and 1,200 km reach, two engagements in regions at 800 and 1,500 km: it engages ballistic threats in the 800 km one and not the 1,500 km one; it never engages cruise missiles or aircraft there; total threats it engages per round across its own cell and the remote engagement ≤ 4, own cell first; its spending appears in the record where it fired. | §4.2.10 | Full |
| CBT-019 | Surprise SHALL apply only on a war's first tick and only to defender units not on alert. | Fixture war with `surprise` declared by order at tick t: at t, the attacker fires round 1 alone in every salvo engagement; a defender Garrison destroyer has channels × 0.3 × r; a defender Patrol destroyer is unaffected; a Garrison brigade gets π = 1 on Plains instead of 0.8. At t + 1 none of this applies. | §4.2.8, OQ-C3 | Core |
| CBT-020 | Only units on opposite sides of an active war SHALL fight; declared wars and joiners SHALL fight the same tick, R6-started wars the next. | Fixture: allies and neutrals in one cell never get records; a war declared by order in tick t gives records in tick t; a `JoinWar` joiner in tick t fights in tick t, with `surprise` false for its units; a war the WS-06 stub adds in R6 of tick t gives its first record in t + 1; a polity in two wars fights in the lower war id only. | §3.1, §4.2.1 | Core |
| CBT-021 | Presence and active cells SHALL follow §4.2.2. | An air squadron with `op_cell` r is hit only in r; a missile brigade in Strike on r fires into r and is hit only at its location; a spacecraft in Transit appears in no record; a Garrison air squadron appears in none. | §4.2.2 | Core |
| CBT-022 | Postures SHALL initiate and fire per §4.2.3. | One fixture per table row: Defend vs Defend ships → no record; Patrol vs a detected Transit ship → record; Patrol never targets a ground unit; Garrison units fire layers only; Recon units never fire mounts. | WS-11 §4.7.3 | Core |
| CBT-023 | Detection SHALL follow §4.2.4. | S = 2, signature 1, λ = 0.5: detection frequency over 10⁴ draws = 0.63212 ± 0.01; ground units in one region are always detected; bases and `ground_fixed` units always detected; a unit detected once is detected in all its engagements that tick. | §4.2.4, P-2 | Core |
| CBT-024 | Submarines SHALL be found only by ASW-capable searchers, at a low rate. | S = 2 of ASW-capable searchers, signature 0.25: contact frequency over 10⁴ ticks = 0.14786 ± 0.01; with only non-ASW searchers, 0 contacts in 10⁴ ticks. | salvo §8.5 | Core |
| CBT-025 | Fire reach SHALL follow the band table. | `area` reaches the littoral land region and not a land region two edges away; `extended` reaches a neighbor at 550 km and not one at 650 km; `theater` reaches 2,900 km and not 3,100 km; an out-of-reach Strike fires nothing and emits `StrikeOutOfReach`. | §4.2.6 | Core |
| CBT-026 | Space engagements SHALL follow WS-08b §4.9.8. | WLD-098(a) fixtures produce records accordingly; an `Adjacent` shooter with `dv_stock` below the edge Δv fires nothing; one that fires records `dv_spent` = edge Δv; in Core no record has `facilities` or `debris` entries (debris: CBT-053). | WS-08b P-07a | Core |
| CBT-027 | Declining an engagement under `evade_below` SHALL follow §4.2.5: initiators may withhold; targets evade only if mobile, not surprised, aware of the threat and at least as fast. | Fixtures with `roe.evade_below` 0.3 and a forecast p_win of 0.2: a Patrol destroyer faster than the initiator that detected it evades (`evaded = true`, ds = 0, no fire); the same ship 1 kn slower, or undetecting, or with p_win 0.35, or on the defender side of a surprise tick, fights; a Garrison ship, a ground brigade, a base and a `ground_fixed` battery never evade at any threshold; an Attack squadron with p_win 0.2 below its 0.3 threshold withholds, and with no other initiator the group produces no record; a group whose side B all evade ends `Evaded` with no rounds; the decision forecast uses only enemy units its side detected, via `combat_view_as_seen`; at most two forecasts per (polity, group): one before and, if membership changed, one after the rebuild. | §4.2.5, D7, P-07-R1, ConOps OQ-10 | Core |
| CBT-028 | Engagements SHALL resolve in phase order on one working copy. | Fixture: AShM stock spent in P3 is unavailable to the same ship in P4; record ids increase in P0–P7 order; for every unit, Σ ds ≤ its R6-start s within 1e-12 and each `s_before` equals s after its earlier records. | §4.1, §3.4 | Core |
| CBT-029 | A cell SHALL split into one salvo engagement per contact group, and area layers SHALL pool only within a formation inside a sub-cell. | Sea-zone fixture: hostile task groups A1–B1 in contact and A2–B2 in contact, with no cross-detections → 2 records; A1's escorts' area layer engages only threats aimed at A1; adding one B1 detection of A2 merges them into 1 record. A SAM brigade (150 km) in Defend links to a friendly base in its own sub-cell and not to one two sub-cells away, so only strikes on the first base join its engagement. Each unit appears in ≤ 1 salvo record per cell. | §4.2.7, §4.4 | Core |
| CBT-030 | The salvo kernel SHALL reproduce the Armstrong degenerate case. | The §4.9 config, 200k trials: B survivors mean 0.512 ± 0.01, SD 0.723 ± 0.01, P(wipe) 0.556 ± 0.01. | salvo §10 | Core |
| CBT-031 | First strike SHALL order outcomes. | Equal forces, 10⁴ trials each: mean loss of side A when A strikes first ≤ simultaneous ≤ A strikes second. | Armstrong 2014 | Core |
| CBT-032 | Layers SHALL saturate. | One area layer with 8 channels: mean leakers vs inbound salvo size is flat (≤ 0.5) for salvo ≤ 8 and rises with slope ≥ 0.9 per extra threat above 8 (stock unlimited, pk = 0.9). | Armstrong 2014 BMD | Core |
| CBT-033 | Common mode SHALL raise variance only. | κ = 5 vs κ = ∞: mean loss equal within 2 SE; SD of loss higher by ≥ 20%. | salvo M-5 | Core |
| CBT-034 | Layers SHALL apply in order, and penetrating platforms SHALL be exposed. | Soft → area → point order in the record's `leakers`; with AShM stock 0, a strike squadron uses glide bombs per its preference list and loses aircraft to the area layer (expected loss > 0); with AShM stock it loses none to that layer. | salvo M-2, M-9, §7.2 | Core |
| CBT-035 | Lots SHALL fire by doctrine and be recorded per lot. | Holder with lots (old p_rel 0.6, new 0.8): `best_first` spends the 0.8 lot first; `oldest_first` the 0.6 lot; `spent` lists both lots when one runs out mid-salvo; no lot field changes (bit-identical before/after). | salvo §7.4, FRC-063 | Core |
| CBT-036 | Munitions and countermeasures SHALL be conserved. | Over a 120-tick wartime run, per holder and class: spent ≤ stock at R6 start; aircraft fired + returned = loadout drawn; CM spent ≤ cm_stock; WS-11 FRC-061 passes on the resulting records. | salvo §10, FRC-061 | Core |
| CBT-037 | Soft kill, decoys and maneuver SHALL follow §4.4. | With cm_stock 0 the soft layer kills nothing; decoys absorb channels (leakers of real threats rise when decoys are added at equal real count); a spacecraft's soft layer spends Δv, not CM, and stops when `dv_stock` is exhausted. | salvo §6, WS-08b §4.9.8 | Core |
| CBT-038 | Salvo engagements SHALL terminate per §4.4 item 9. | Fixtures end with `Rounds` at 3, `Break` when a side passes break_loss 0.4 after round 1, and `NoOffense` when both sides' legal stock is 0. | salvo §5 | Core |
| CBT-039 | Salvo damage on ground units SHALL use K and composition. | A target with c = c_ref takes ds = hits·leth_lot/S exactly; an all-`hard` target hit by an AP-row munition takes ds × K[w,hard]/Σ_t K[w,t]c_ref[t] (1e-12). | Lanchester §5, G-6 | Core |
| CBT-040 | The ground kernel SHALL reproduce the square law. | Lanchester §8 square-law oracle: mean trajectory conserves αA² − βB² within 1%. | Lanchester §8 | Core |
| CBT-041 | The ground kernel SHALL reproduce the linear law for area fire. | Lanchester §8 linear oracle: αA − βB conserved within 1%. | Lanchester §8 | Core |
| CBT-042 | Hard/soft SHALL reduce to the scalar form. | W = T = 2, K = I: per-hit lethality equals the scalar-hardness formula exactly. | Lanchester §5 | Core |
| CBT-043 | EW SHALL act through acquisition time only. | A weapon class with f_acq = 0 is unchanged by any j; with f_acq = 0.5 and j = 3, m_acq = 0.5 exactly. | Lanchester §4.3 | Core |
| CBT-044 | Frontage SHALL cap engaged fire. | Region frontage 30 km, three 15 km attacker brigades: two engage fully, the third has front_u = 0 until one is lost; total attacker fire ≤ that of two brigades. | Lanchester §4.4 | Core |
| CBT-045 | Suppression SHALL reduce next sub-round fire and decay. | Fixture α, q_w: σ_v equals the §4.2 formula; fire in sub-round k + 1 is × (1 − σ_v); with no incoming fire in k, σ_v returns to 0 at k + 1. | Lanchester §4.2 | Core |
| CBT-046 | Terrain, posture and crossing multipliers SHALL apply to incoming fire. | Defender in Defend on Hills takes π_terrain[Hills, Defend] × expected hits; an attacker entering via `Strait` takes × 1.5; one entering via `Land`, × 1. | Lanchester §4.1, §4.5 | Core |
| CBT-047 | Supporting fire SHALL NOT be double counted. | A brigade hit in P4 starts P5 with s reduced by exactly that record's ds; removing all salvo mounts leaves P5's expected losses unchanged for a fixed start s; artillery in `o[indirect]` never appears in a salvo record. | §4.6, Lanchester §8 | Core |
| CBT-048 | Small forces SHALL show stochastic spread. | κ_ground = 20 vs ∞: SD of loss share higher at equal mean (within 2 SE); 3 vs 3 brigades: MC mean differs from the forecast by < 0.05 and its SD > 0. | Lanchester §4.6 | Core |
| CBT-050 | Records SHALL carry every §3.4 field. | Schema test on a P2–P7 fixture run: every record field is present and finite; each `UnitResult` satisfies Σ Hit.ds − overkill = ds within 1e-12. | P-07b, SYS-004 | Core |
| CBT-051 | Destroyed units SHALL follow s_min. | With s_min = 0, a unit reduced to exactly 0 is `destroyed`, one at 1e-9 is not; with content s_min = 0.05 for a target class, 0.04 is `destroyed`. | salvo F-4 | Core |
| CBT-052 | Earth bases SHALL take damage from hits (space facilities: CBT-053). | A base with staying power 10 taking 4 standard hits of lethality 1 → d_damage = 0.4 (WS-11 FRC-053 fixture); in Core, a space facility at a node with hostile spacecraft in Patrol is never targeted and no record lists it. | salvo G-8, WS-08b §4.9.8 | Core |
| CBT-053 | Space facilities SHOULD be salvo targets read through `facility_view`, and records SHOULD carry debris mass from `UnitCombatView.mass_t` and `FacilityCombatView.mass_t` (annex §B; #94, with WS-08b WLD-100–105; Core default: no facility targets, `facilities` and `debris` empty). | A co-orbital KV in Strike on an adjacent node's 10 t facility (staying power 2.0) scoring 1 hit of lethality 1 gives `FacilityResult.d_damage` = 0.5 and `debris` (node, 5.0); a destroyed spacecraft of `mass_t` 3 adds (node, 3.0); WS-07 reads no facility or unit mass outside the two views (grader grep). | §4.8, WS-08b §4.9.7–4.9.9, #94 | Full |
| CBT-060 | Control SHALL flip only when attackers hold and defenders are gone. | Fixtures: attackers remain, defenders destroyed → flip to the strongest attacking polity; both remain → no change; unopposed Attack entry → flip with an `Unopposed` record; region owner on the attacking side → `control = None`; sea zones never get a `ControlChange`. | OQ-F7, §4.7 | Core |
| CBT-061 | Broken sides SHALL withdraw or be captured. | Broken defender with a friendly neighbor at 200 km and one at 300 km → `withdraw_to` the 200 km one; with no friendly neighbor → `captured_by` the strongest attacker; broken attacker → its `entered_from` region; an immobile unit → captured. | §4.7 | Core |
| CBT-062 | A flip SHALL capture the losing side's bases in the region. | Two bases of the defender in a flipped region both get `captured_by` the new controller; a base of a third, non-belligerent polity is untouched. | §4.7, FRC-053 | Core |
| CBT-063 | `apply_control` SHALL write changes, then settlements, in R6b. | A tick with a flip and a WS-06 settlement returning the same region to its owner ends with `control[r] = None` and two events in that order; `controller(r)` equals the owner for any region never flipped. | §3.5, P-02-C1 | Core |
| CBT-064 | Occupation SHALL be temporary, and ownership SHALL be WS-06's. | No WS-07 function writes ownership (grader grep); a WS-06 transfer of an occupied region to its occupier clears `control[r]`; a transfer to a third polity leaves it set; ending a war with no settlement leaves occupations in place; the owner's side retaking the region sets `control[r] = None`. | §3.5, OQ-C1 | Core |
| CBT-065 | A unit SHALL leave an engagement under `withdraw_below` per §4.4 item 10 and §4.5: ground units through `withdraw_to`, others in place; an ROE exit SHALL never cause capture. | `withdraw_below` 0.5: a destroyer at s 0.45 after round 1 fires no round 2 and isn't targeted in it (`withdrew = true`, `withdraw_to = None`); a brigade at s 0.6 that drops to 0.45 in sub-round 2 withdraws to the adjacent friendly region with the lowest edge cost, frees its frontage to the next brigade, and its losses count toward its side's loss share; an attacker withdraws to its `entered_from` region; a defender brigade with no friendly neighbor stays and fights, and is not `captured_by` unless its side breaks; when every defender withdraws, the region flips (CBT-060); a brigade already at s 0.4 when P5 starts withdraws before sub-round 1; Garrison units, bases and immobile units never withdraw. | §3.8, §4.4, §4.5, §4.7, P-07-R1 | Core |
| CBT-066 | A unit with `evade_below` set MAY break off a salvo engagement after a round when its polity's re-forecast p_win falls below the threshold (annex §C; Core default: no break-off by forecast). | Fixture: a Patrol group (evade below 0.3) that starts at p_win 0.5 and loses half its strength in round 1 (re-forecast p_win 0.15) leaves before round 2 with `evaded = true` and its round-1 losses; with the re-forecast at 0.35 it stays; Garrison units and ground units never break off this way; the CBT-092 bench includes the re-forecasts. | §4.2.5, annex §C, P-07-R1 | Full |
| CBT-070 | `forecast` SHALL be pure and deterministic. | Same input twice → bit-identical output; it compiles without access to `World` or `RngFactory` (grader check); it doesn't change the state hash when called in D2 (ARC-060). | P-4, P-07-F2 | Core |
| CBT-071 | `forecast` SHALL match the Armstrong degenerate case. | §4.9 fixture: expected B survivors = 0.5178 ± 0.001 and within 0.01 of the CBT-030 Monte Carlo mean. | §4.9 | Core |
| CBT-072 | The ground `forecast` SHALL match the Lanchester ODE. | One aimed class, κ = ∞, large forces, no frontage or suppression: forecast trajectory equals the square-law closed form within 1% at each sub-round. | Lanchester §8 | Core |
| CBT-073 | `forecast` SHALL meet its accuracy targets against Monte Carlo. | Prototype C7 and its Rust port: over ≥ 2,000 LHS engagements per domain pair, \|loss-share error\| ≤ 0.05 in ≥ 90% and \|p_win error\| ≤ 0.10 in ≥ 90%. | §4.9, WS-11 §4.13.3 | Core |
| CBT-074 | `p_win` SHALL be symmetric. | For any input, p_win[0] + p_win[1] = 1 within 1e-12; swapping sides swaps p_win exactly. | §3.6 | Core |
| CBT-080 | The macro reduced form SHALL follow §4.10.2. | Fixture I_A = 200, I_B = 100, k = 2, λ = 0.02: ℓ_A = 0.004 and ℓ_B = 0.016 within 1e-12; a high-fidelity unit already in a tracked engagement that tick contributes nothing to I and takes no macro loss. | §4.10, P-7 | Core |
| CBT-081 | Macro fronts SHALL advance at the §4.10 rate. | Land p = 0.8, ν = 0.25: region-transfer frequency over 10⁴ ticks = 0.15 ± 0.01; at p = 0.5, none. | §4.10 | Core |
| CBT-082 | A macro polity in contact with a high-fidelity enemy SHALL fight with promoted forces. | Fixture: macro polity M shares a Land edge with high-fidelity H at war: next tick, M's force block is detailed, its Σ V·s per domain equals P_d within 1e-6, and its units appear in tracked records; its economy stays macro; at peace it is demoted with I_d conserved within 1e-6 (FRC-122). | §4.10.1, P-7 | Core |
| CBT-083 | The force-promotion cap SHALL hold, and the overflow SHALL use the reduced form. | Six macro polities in contact with high-fidelity enemies: exactly 4 are promoted (the largest I in contact); the other 2 get `Macro` records; no unit appears in both a tracked and a macro record in a tick. | §4.10.1, SYS-008 | Core |
| CBT-090 | Combat SHALL be deterministic. | ARC-060 double run of a 120-tick wartime scenario is hash-identical; reordering polities in content leaves every record identical. | SYS-002, P-4 | Core |
| CBT-091 | RNG streams SHALL follow §4.11. | WS-07 uses only tag `"cbt"` with the listed purposes; no key repeats in a tick (WS-02 §3.4 check passes in the wartime scenario). | WS-02 §3.4 | Core |
| CBT-092 | WS-07 SHALL meet its tick budget. | ARC-090 bench with the §4.12 reference wartime load plus 4 promoted macro force blocks: R6 combat ≤ 10 ms median on the reference machine; `forecast` ≤ 50 µs median for 2 × 15 units, 3 rounds. | SYS-008, WS-02 §5 | Core |
| CBT-093 | `engagements` SHALL stay small. | In the wartime scenario, the postcard size of `engagements` ≤ 0.3 MB [D] and `control` ≤ 0.5 kB. | WS-02 §5 | Core |
| CBT-094 | WS-07's warnings and reports SHALL be `Notification`s of the §3.9 `cbt.*` kinds. | Wartime fixture: a flip raises `cbt.region_lost` for the loser and `cbt.region_taken` for the new controller, each linked to its `RegionControlChanged`; an evasion and a withdrawal each raise one batched `cbt.roe_exit` for the owner; an out-of-reach Strike raises `cbt.strike_out_of_reach` with its `StrikeOutOfReach` event; every kind is registered with prefix `cbt.` and source `"cbt"` (WS-02 ARC-027); no `cbt.*` kind is Critical. | §3.9, ARC-027, SYS-012 | Core |
| CBT-095 | `report_as_seen` SHALL be pure, show the viewer's own units and bases exactly, and show other sides only as the viewer's contact-log entries (§3.4a). | Fixture war (two polities A, B; B's brigade seen by A, B's frigate unseen): for viewer A, `own_units` equals A's `UnitResult`s field for field and `seen` holds exactly the A-log entry for B's brigade (count, `echelon_est`, no unit ID); for viewer B, B's units are exact and A's appear only if B's log holds them; no `ds`, `hits`, `spent` or `s_before` of another polity appears anywhere in the output (serialization scan); a viewer with an empty log gets `seen == []` and the public fields; a unit destroyed this tick and removed in R7 still appears in its owner's `own_units` (via `owner`); a third-party viewer sees no `own_*`; calling it twice leaves `world` hash-identical (ARC-060) and the function takes `&World`. | P-07-U1, UI-086, FRC-093, P-2 | Core |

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
| `content/core/combat/salvo_era.ron` | per era: κ, sk_max, σ_min, first_strike_margin, R_max = 3, p_cap = 0.98, dv_per_threat, f_surprise = 0.3 |
| `content/core/combat/detection.ron` | λ per medium, λ_sub = 0.02, sig_floor = 0.01, w_isr, f_post |
| `content/core/combat/reach_bands.ron` | point_km = 20, area_km = 150, extended_km = 600, theater_km = 3,000, horizon_km = 30; overlay threat classes (ballistic, hypersonic_glide, orbital_kv) |
| `content/core/combat/subgrid.ron` | L_sub = 400 km, n_max = 3, per-region n overrides; ordered altitude bands (default `low`, `high`) with their target and threat classes and reach caps |
| `content/core/combat/macro.ron` | λ_d per domain, ν = 0.25, n_force_promo = 4, stub posture thresholds |
| `content/scenarios/<s>/wars.ron` | stub hostility until the WS-06 increment (M6); retired, with its loader, when DIP-002 passes (POAM #109) |

Doctrine parameters (`want`, `reserve_frac`, `spt`, `engage_threshold`, `break_loss`, lot order, priorities, weapon preference lists) and the ROE defaults per posture stay in WS-11 `doctrines.ron` (WS-11 §4.2.4, §6.1); WS-07 defines their meaning (salvo §7.3; §3.8 here). v1.0's doctrine `evade_below` (default 0.4) is replaced by `Roe.evade_below` (WS-11 Core default 0.3 for Patrol, Recon and Transit).

**Core content.** Every file above is Core. Read only by Full behavior: the theater overlay flag in `munition_classes.ron` and the overlay threat-class list in `reach_bands.ron` (CBT-018); the `facility` legality entries for space nodes (CBT-053).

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
- **M2(f) combat prototype** (P-9, before M6; `prototypes/combat/PLAN.md`, ≈ 24 h [D]): C1–C3 salvo oracles and properties; C4–C5 ground oracles; C6 generator statistics; C7 forecast vs Monte Carlo; C8 historical-style sanity cases; C9 macro form; C10 performance estimate. C11 compares campaign- and engagement-scale outcomes with open-source wargames from CSIS and RAND (below). It also supplies the forecast that WS-11's M2(e) F8 needs for `matchup_k`.
- **Open-source wargame comparisons (C11): Full-tier verification** (annex §D). Outcome bands from CSIS and RAND games are a sanity check, not ground truth; they become gates only if WS-10 adopts some as G2 bands (P-10-C1). Until then M2(f) runs C11 and reports, and no Core row depends on it.
- **ROE fixtures (v1.1; plan updated v1.2, POAM #174).** `prototypes/combat/PLAN.md` C6 adds the CBT-027 and CBT-065 cases (generator statistics: evasion frequency vs. speed ratio and detection; withdrawal vs. threshold) and the Core-doctrine patrol check; C10 includes the ROE decision forecasts in P1; `fixtures.py` takes region sizes from `area_km2` (§4.2.9). M2(f) runs them (#71).
- Batch stability (WS-10): over 200 1955–2060 runs with scripted wars, no negative stock, Σ ds ≤ s for every unit and tick, no non-finite record field, and control changes only in land regions.

## 8. Edits to other documents

### 8.1 Outbound in v1.1 (proposed, not made)

| ID | Document | Edit | Why |
|---|---|---|---|
| P-02-C3 | WS-02 §3.3, §3.4 (notifications) | Register the five `cbt.*` kinds of §3.9 in `notify::KINDS` (severities, audiences and interrupt defaults as listed; none Critical, all Core). `UnitResult.withdrew` is in WS-07's record schema (§3.4); no WS-02 type change | §3.9, ARC-027, SYS-012 |
| P-10-C1 | WS-10 gate plan (#132) | Decide whether any C11 CSIS/RAND outcome bands (`prototypes/combat/PLAN.md` §4.2) become G2 gate bands; until then they are Full-tier verification. Add the §7 combat batch check (no negative stock, Σ ds ≤ s, finite records, control only on land) to the G2 batch | §7, D-16 |
| P-11-C7 | WS-11 §4.7.4 | Text only: `evade_below` declines before an engagement (WS-07 §4.2.5); break-off by re-forecast inside one is Full (CBT-066). `withdraw_below` gives `withdraw_to` only for ground units; ships, aircraft and spacecraft disengage in place (`withdrew`, no relocation). An ROE exit never causes capture | §3.8, P-07-R1 |
| P-CON-C1 | ConOps §3 Combat row, OQ-10 | Close OQ-10: an initiator can always withhold; a target declines only if mobile (Sea, Air, Space; not Garrison or fixed), not surprised, it detected an opposing initiator and it is at least as fast (WS-07 §4.2.5, CBT-027). The Combat row's Full column already lists the theater overlay; add "break-off by re-forecast" there | §4.2.5, D7 |

### 8.1a Outbound in v1.2 (proposed, not made)

| ID | Document | Edit | Why |
|---|---|---|---|
| P-09-C1 | WS-09 §3.2, UI-086, §8 | Text only. P-07-U1 and P-07-U2 are answered (WS-07 §3.7): call `report_as_seen` (§3.4a) for engagement reports and drop the "before it, opposing units are listed without values" fallback; opposing sides come from the viewer's contact-log entries, with no count when there are none; reports for records older than 3 ticks show public fields only; UI-130 reads `own_units` | §3.4a, CBT-095 |

### 8.2 Outbound in v1.0 (all applied; see `docs/proposals.md`)

| ID | Document | Edit | Why |
|---|---|---|---|
| P-02-C1 | WS-02 §3.2, §3.3, §3.4 | (a) New world-level block `control: ControlState` (§3.5 here), owner WS-07, written in R6b by `cbt::apply_control`, which runs after WS-11's and WS-08's R6b functions; add it to the R6b row. (b) `EngagementRecord` takes the §3.4 schema, and `EngagementId`, `WarId`, `Cell`, `FacilityId` join `ids.rs`. (c) RNG tag `"cbt"` with the §4.11 purposes. (d) `EventKind` gains `RegionControlChanged` and `StrikeOutOfReach` | D4, §3.4 |
| P-11-C1 | WS-11 §3.2, §3.5 | `Posture::Strike { target: Cell }`; `UnitCombatView.group` is the unit's lowest tactical group (squadron, wing, orbital group; else JTF) for formations (§4.2.7); `UnitCombatView` adds `op_cell: Option<Cell>` (air operating region from `Deploy`, validated within range/2), `entered_from: Option<(RegionId, EdgeKind)>` (this tick's last movement edge), `mass_t` (spacecraft debris); new pure `combat_view_as_seen(world, viewer, u)` (§3.2); `base_view.layers` = intrinsic base defenses only (none in MVP) | §3.2, §4.2.2, §4.5, §4.8 |
| P-11-C2 | WS-11 §4.8.1 | Apply records in record order with s ← s − ds; assert `s_before` equals the current s within 1e-12; apply `withdraw_to` (set `location`, clear `path`) and `dv_spent` is WS-08's | §3.4 |
| P-11-C3 | WS-11 §3.8, §4.9, §4.10.3 | Read `controller(region)` from WS-07's `control` block (not WS-06); passability, supply sources ("every owned region") and base access use controlled regions; units homed at a captured base with status Mothballed or Refit are captured with it; others rehome per §4.10.3 | §3.5, §4.7 |
| P-11-C4 | WS-11 §4.13.3 | Fit k to logit(p_win) from `forecast` against ln(I_A/I_B) by least squares; note the macro reduced form's use of I_d and k (§4.10, OQ-C2) | §3.6, §4.10 |
| P-05-C1 | WS-05 §3.6 | `TargetClass` becomes a content index (`TargetClassIdx`, WS-07 `target_classes.ron`) with a code-level `medium`; rotary hulls → `rotary`, the ground-effect hull → `ground_effect` | §4.3, P-07a |
| P-08-C1 | WS-08b §4.9.8, §3.5 | New pure `facility_view(world, f)` (target class facility, `orbit_regime`, staying power from mass, no layers in MVP); `FacilityResult` and `debris` in records are the R6b inputs for facility damage and debris | §3.2, §4.8 |
| P-06-C1 | WS-06 (kickoff, `prompts/WS-06.md`) | Provide `wars(world)` with two sides, `started` and `surprise` per war, updated in R1 from declaration orders; own the surprise rule (warning from beliefs of mobilization and posture) and runtime ownership; read `control` for war assessment; publish `settlements` and ownership transfers per the §3.5 contract; provide the macro force posture rule (§4.10.1) and decide whole-polity promotions; call `forecast` with `combat_view_as_seen` inputs for war decisions | §3.1, §3.5, §4.2.8, §4.10 |
| P-05-C2 | WS-05 §3.6, §6.3, RND-106 | `HullClass.target_class` and `DesignStats.target_class` become `Option<TargetClassIdx>`: `None` exactly for munition designs (`munition: Some`), required for every other hull. RND-106 validation: a munition hull that names a target class, or a non-munition hull that doesn't, is rejected with the hull ID. Replaces the `air` placeholder, which a future reader filtering designs by medium (detection, domain rollups, completeness checks) would silently count as an aircraft | §4.3 |
| P-08a-C1 | WS-08a §3.2, `regions.ron` | Region attribute `area_km2`, written once by the content tool (spherical Voronoi of centroids, `prototypes/combat/fixtures.py`, with land/sea clipping refined by hand where coastal regions absorb ocean) and checked at load; no runtime geometry | §4.2.9 |
| P-11-C6 | WS-11 §3.2, §3.3 | Optional `Base.subcell: Option<u8>` (set by `BuildBase { subcell }` or `forces_start.ron`; default per WS-07 §4.2.9); `aew` capability flag on air units' views (from WS-05 design flags) | §4.2.9 |
| P-02-C2 | WS-02 §3.8 | Allow a macro polity's `force` block to be promoted to detail independently of its other blocks (force promotion), with the same conservation rule (ARC-081) per domain; R7 executes it on WS-07's contact list | §4.10.1 |
| P-11-C5 | WS-11 §4.12 | Expose the §4.12 promotion and demotion as a force-only operation for force promotion; promoted units are created at the polity's owned bases; macro posture comes from WS-06 (stub per WS-07 §4.10.1) | §4.10.1 |
| P-SAL-C1 | salvo note §5, §8.1 | Mark ρ = readiness × supply and ε superseded by WS-07 §3.3; note §4.4's changes (integer counts, pooling, K-based ground lethality, maneuver soft layer) | §3.3, §4.4 |
| P-LAN-C1 | Lanchester note §10 | Mark OQ-L1–L5 closed per WS-07 §3.7 | §3.7 |

## 9. Open questions

| ID | Question | Recommendation |
|---|---|---|
| OQ-C1 | Should WS-07 own `control`? | **Closed (Sean, 2026-11-28):** yes, as temporary occupation, with the §3.5 contract giving WS-06 peace terms and ownership |
| OQ-C2 | How do macro polities fight high-fidelity ones? | **Closed (Sean, 2026-11-28):** force promotion in contact, capped at 4; reduced form for macro-vs-macro and for overflow (§4.10) |
| OQ-C3 | War-start lag | **Closed (Sean):** declared wars fight the same tick (orders apply in R1); R6-started wars lag one tick; surprise per §4.2.8 |
| OQ-C4 | Forecast fallback | **Closed (Sean):** fixed-seed 16-trial Monte Carlo for any domain pair that misses the C7 targets |
| OQ-C5 | Layer coverage vs. region size | **Closed (v0.3, Sean's proposal):** adaptive operational subgrid with ephemeral positions (§4.2.9) and the theater missile-defense overlay (§4.2.10) |
| OQ-C7 | Reading of the subgrid's "× 2" | **Closed (Sean, 2026-11-28):** altitude bands, not fixed at two: the band list is content, default `low`/`high` (§4.2.9) |
| OQ-C6 | Should a tick run several generator pulses (re-detect with survivors, fight again)? | Not in MVP: `R_max` rounds and sorties already give re-strikes inside a tick. Revisit if C11 shows monthly outcomes too lumpy |
| ConOps OQ-10 | Who can decline an engagement under `EvadeIf`? | **Answered in v1.1 (§4.2.5, D7):** initiators can always withhold; targets only by the mobility, warning, detection and speed rule. Closing the ConOps row is P-CON-C1 |

## 10. Sources

- Open-source wargames (§7, C11): [CSIS, The First Battle of the Next War](https://www.csis.org/analysis/first-battle-next-war-wargaming-chinese-invasion-taiwan) (2023); [CSIS, Lights Out? Wargaming a Chinese Blockade of Taiwan](https://www.csis.org/analysis/lights-out-wargaming-chinese-blockade-taiwan) (2025); [CSIS munitions-usage slides to the House Select Committee](https://chinaselectcommittee.house.gov/sites/evo-subsites/selectcommitteeontheccp.house.gov/files/evo-media-document/CSIS%20Simulation%20Results.pdf); [CSIS–MIT, Confronting Armageddon](https://www.csis.org/events/confronting-armageddon-wargaming-nuclear-deterrence-and-its-failures-us-china-conflict-over) (2024); [RAND RR-1253, Reinforcing Deterrence on NATO's Eastern Flank](https://www.rand.org/pubs/research_reports/RR1253.html) (2016); [War on the Rocks, In Defense of a Wargame](https://warontherocks.com/2016/06/in-defense-of-a-wargame-bolstering-deterrence-on-natos-eastern-flank/) (2016); [RAND RR-392, The U.S.-China Military Scorecard](https://apps.dtic.mil/sti/pdfs/ADA621618.pdf) (2015).
- Defensive ranges (§4.4 item 5): [Comparison of anti-ballistic missile systems](https://en.wikipedia.org/wiki/Comparison_of_anti-ballistic_missile_systems); [RIM-174 SM-6](https://en.wikipedia.org/wiki/SM-6_Standard_ERAM); [RIM-161 SM-3](https://en.wikipedia.org/wiki/RIM-161_Standard_Missile_3); [aerocorner air-defense table](https://aerocorner.com/blog/best-air-defense-systems/) (THAAD). Secondary sources: the [V] tag covers the cited figure, not the systems' true performance.

- Salvo kernel: `docs/research/salvo-model.md` (Hughes 1995; Armstrong 2005, 2007, 2011, 2013, 2014a, 2014b; Armstrong & Powell 2005; Atkinson & Kress 2025), all [V] there.
- Ground kernel: `docs/research/lanchester-ground.md` (Taylor 1980; Bonder 1967; Taylor & Neta 2001; Kress 2020; Atkinson, Kress & MacKay 2020; Bracken 1995; Fricker 1998; Hung et al. 2005; Kursk heterogeneous fit; Kearney & Martin 2019), all [V] there.
- Fixtures marked [V: computed] are reproduced by `python prototypes/combat/fixtures.py` (2026-11-28), including the region-size and coverage figures (read from `content/maps/earth/`); C1, C6, C7 and C9 re-check them at batch size.
