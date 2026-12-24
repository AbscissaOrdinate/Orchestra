# WS-08b — Solar System & Space Operations
Status: Draft v0.9 (2026-12-24; re-approval #570; v0.8 approved by Sean 2026-12-10, #254) · Parent: ConOps §3 (space map row), §4 (Solar System), §5 P-1/P-2/P-4/P-7/P-10, §6 space row, SYS-002, SYS-004, SYS-005, SYS-006, SYS-008, SYS-010 · Depends on: WS-02 v1.7 (§3.3 events and notification contract), WS-05 v0.8 (§3.7, §6.3 flag table), WS-06 v0.4 (§3.4 clauses, §4.9.3, §4.9.4), WS-07 v1.2 (§3.2, §4.8), WS-11 v0.6 (§3.9), WS-08c v0.4 (resources; §3.7 is the notification pattern), WS-09 v0.2 (§4.5 bundling), `docs/research/salvo-model.md` · Last updated: 2026-12-24
Tiering: Core 33 SHALL · Full 7 SHOULD · annex: docs/specs/full/WS-08b-full.md

Tags: **[V]** checked against the cited source this session, or computed by `prototypes/ws08b-sol/sol.py` (marked "computed") · **[R]** recalled or secondary, not checked against a primary source · **[D]** design choice. Every [R] and [D] number is a calibration starting point that a prototype or scenario confirms or replaces.
Requirement IDs WLD-050–056, WLD-060–073, WLD-093–106 and WLD-108–112 (WLD-059 reserved; WLD-107 is WS-08c's). WLD-057, WLD-058 and WLD-074–092 moved to WS-08c with their IDs (v0.6). Nothing here edits another document; proposed edits are listed in §8.

**v0.9 (response revision, cycle 2026-12-24; answers P-08b-R2, P-08b-K1, P-08b-V1):**
- **P-08b-R2 (D-19) applied with changes:** new §4.9.10 and four Core rows, WLD-109 (crewed missions), WLD-110 (habitat occupancy), WLD-111 (`CrewedMilestone`), WLD-112 (crew loss). WLD-094, WLD-098 and WLD-108 changed; Full WLD-102 reworded (facilities hold no crew). No new order, mission type or content field. The changes against the row:
  - **Launch-vehicle injection (§4.9.2, WLD-094), needed for the G2 landing band.** A spacecraft had to cover its whole path beyond LEO from its own Δv stock. The Moon's surface is 5.790 km/s away and an Apollo LM carries 4.69, so no reference lander could land and the band would have failed in every run [V: computed, §7.1]. The vehicle's spare LEO capacity now gives Δv through the §4.9.3 formula. A round trip then needs a vehicle of ≈ 62–79 t to LEO, so "landing waits for a heavy vehicle" follows from the physics.
  - **Crews come home.** Nothing in v0.8 ends a flight, so an old capsule left in LEO would have occupied any station built there later. A crewed spacecraft with no habitat at its node now returns in the tick it arrives, if it kept enough Δv; otherwise the crew is lost.
  - **"Return vehicle" defined.** Occupancy already means that a crewed spacecraft is docked, so the test is whether that spacecraft still has the Δv to get home.
  - **Public means a public event, not an `Observation`.** An `Observation` needs a belief subject and WS-08b has none (§4.12), so §3.3 and §3.6 now say that launches, milestones and crew losses are public entries in `World.events`.
  - **Shared world-firsts:** two polities reaching a milestone in the same tick are both world-first, so polity order never decides a race.
- **OQ-S9 idea rejected for the MVP** (first visit to each kind of body): neither the G2 band nor SYS-001 needs it, most visits would be uncrewed, and twelve body classes would let one polity collect the impulse repeatedly. Annex note only.
- **P-08b-K1 applied (text):** §4.9.4, every `Rent` kind is returned to Earth.
- **P-08b-V1 applied (text):** §4.9.1 states the `SpaceLaunch` event's fields.
- **Content:** `facilities.ron` habitats anchored on Salyut 1 and Skylab (station crew 6 → 3, plus a 10 t depot so that one cargo flight lasts more than a month); extractors' crew 2 → 0, because a facility holds no crew. Schema unchanged.
- **Outbound:** P-02-S5, P-05-S3, P-07-S1, P-11-S2. Every older outbound row in §8 now carries its answer (P-CON-S1 applied, ConOps v0.7).

**v0.8 (response revision, cycle 2026-12, 2026-12-10; answers P-08b-K2, WS-08c §8.3):**
- **Part 1 applied as accepted:** (a) G-4 now carries the centaur rule that `gen_rules.ron` implements and drops "Centaurs and the Kuiper belt are not generated"; the Kuiper belt stays out. (b) WLD-053, WLD-056, §4.12 and §6 use fresh `sol.py` numbers (§7.1), not the ledger's. (c) Psyche's sources are in §10 and in the `bodies.ron` comment trail.
- **Part 2, Sean 2026-12-10:** (d) **Chiron (1977) and Chariklo (1997) accepted** as canonical template bodies: 34 templates, 55 nodes. (e) Jupiter-family comet class **dropped**: in a trial run its Δv and transit time matched the Hildas (≈ 8.4 km/s, ≈ 93 months), so it adds a name, not a choice [D: trial, not in `sol.py`]. (f) Hungaria class **dropped**: in a trial the plane change made it dearer than Ceres (≈ 11–12 km/s vs. 10.16, depending on inclination) and the 1955 sample is thin [D: trial, not in `sol.py`]. Kuiper belt: out.
- **Changed against the P-08b-K2 row:** Σ max is **34, not 20** (30 at the first push, 32 after the belt split, 34 after OQ-S10), and bodies ≤ **68**, nodes ≤ **89**, edges ≤ **1,934**, not 52/72/940. Sean asked for the highest ceiling that keeps a proportionate class mix; each class max is now the smallest value with P(N > max) ≤ 5%, so truncation keeps ≈ 97% of the mean mix (96.6% [V: computed, printed by `sol.py`]; 87% under v0.7's maxes; the weakest class keeps 86%). Final class maxes: vulcanoid 2, NEA 8, Mars trojan 1, belt inner 2 / middle 3 / outer 3, Hilda 3, Jupiter trojan 3, Jupiter irregular 3, Saturn irregular 2, Mars moonlet 1, centaur 3. Means are unchanged except the belt's 3.0 split 0.8 / 1.0 / 1.2 and Hilda 0.5 → 1.0, Jupiter irregular 0.7 → 1.0 (OQ-S10). The binding limit is WS-08c's belief memory (`max_candidates`), not CPU or snapshot size (§4.12, §7.1).
- **P-08c-S1 applied in this PR** at Sean's request (2026-12-10), so it resolves on merge: `body_deposits.ron` gets `max_candidates` 100 and `by_body` volatiles rules for Chiron and Chariklo; WS-08c's text moves to v0.4 (§4.4, §4.12, WLD-057, WLD-079, §7.1). With Σ max 34 the candidate bound is 32 + 2 × 34 = **100 = `max_candidates`**: no headroom is left, so any new class or larger max needs a WS-08c proposal first.
- **Psyche gm flagged.** The `bodies.ron` comment cited a mass of (2.29 ± 0.14)e19 kg to Siltala & Granvik; that paper gives GM 1.482 ± 0.052 km³/s² and no kg value. gm 1.528 is neither it nor JPL's current 1.601 ± 0.017 (Farnocchia et al. 2024). **Resolved (Sean, 2026-12-10): gm = 1.601 ± 0.017 [V: Farnocchia et al. 2024 via JPL SBDB]**; implied bulk density 4.19 g/cm³ at radius 111 km, against JPL's 4.17.
- **PR #100 review fixes (2026-12-10, second push):**
  - **Main belt split into three classes** (Sean): `gen.belt_inner` (2.1–2.5 AU, mean 0.8, max 2), `gen.belt_middle` (2.5–2.82 AU, 1.0, 3), `gen.belt_outer` (2.82–3.3 AU, 1.2, 3), bounded by the 3:1 and 5:2 Kirkwood gaps [R]. Total mean 3.0 as before; the outer zone gets the most because it holds more large bodies and its dark C-types were the least complete in 1955 [R], weights [D]. One S-to-C composition gradient spans all three. Σ max 30 → 32; with P-08c-S1 the candidate bound is 32 + 2 × 32 = 96 ≤ 100.
  - **Centaur wording:** Chiron and Chariklo are not "the two largest known centaurs". ALMA gives 2002 GZ32 237 km, Chariklo 241, Chiron 210, Bienor 199 [V: Lellouch et al. 2017, A&A 608, A45, Table 2]. 2002 GZ32 was found on 2002-04-13 [V: JPL SBDB], which supports the generated range D 20–250 km.
  - **Reachability guard:** Chariklo is reachable with 3 months to spare (237 of 240). WLD-051 now requires a path from LEO to Chiron and Chariklo under the default `time_weight` and `max_transfer_months`; `sol.py` asserts it; the Rust test waits for #114.
  - **Eccentricity:** G-4 says a generated body's eccentricity feeds only the plausibility checks (centaurs: q ≥ 5.2 AU) in the MVP.
  - **Psyche gm:** unchanged; #254 now recommends 1.601 ± 0.017 [V: Farnocchia et al. 2024 via JPL SBDB].
  - **Outbound:** P-08c-S2 amended to binding before noble-metals pricing reaches gameplay; new P-08c-S3 (telescopic detection thresholds) and P-02-S4 (belief storage for 6 high-fidelity polities, non-binding). P-02-S3 and P-08c-S1 numbers updated for Σ max 32.
  - **Open questions for Sean (#254):** centaur range 10–23 AU, centaur reward, class means (§9 OQ-S8–S10).
- **Sean's decisions (2026-12-10, third push; v0.8 approved, #254 closed):**
  - **P-08c-S1** applied here (above). Correction: WLD-057's tick-0 exception list does change. Chiron and Chariklo are discovered after 1955, so they begin unknown like Charon. The earlier P-08c-S1 text said the list could stay, and that was wrong.
  - **Psyche gm 1.601** [V] (above).
  - **OQ-S8, centaurs a ∈ [10, 23] AU**: every generated centaur is now reachable (0 of 2,274 unreachable) [V: computed].
  - **OQ-S9, no centaur reward in the MVP.** A "first visit to a kind of body" prestige impulse, reusing the crewed-milestone mechanism, is noted as an input for the `prompts/response/crewed-playable.md` session and is not decided here.
  - **OQ-S10, Hilda and Jupiter-irregular means 1.0** (max 3 each at the 5% tail): 7.0 of 12 classes present per world (was 6.6) [V: computed]. Σ max 32 → 34; bounds 68 / 89 / 1,934.
  - P-02-S3 and P-02-S4 amended to the final bound (282 subjects, 1.24 MB; 0.78 MB saving).
- **Outbound:** P-02-S3 (WS-02 ARC-090 and §5), P-02-S4, P-08c-S1, P-08c-S2, P-08c-S3.
- **Verification:** `sol.py` now prints the worst-case graph, a Dijkstra timing, the centaur unreachable share (0 after OQ-S8), classes present per world, the Chiron and Chariklo reachability guard (WLD-051), centaur plausibility violations (counted with the rest: 0) and a `max_candidates` warning. WLD-051 gets the Chiron and Chariklo assertions and the 34-body count in `wld_051_template_values_and_sources`. The Rust tests of WLD-053, WLD-055 and WLD-056 stay with the M4 test work (#114); `sol.py` is their prototype check.
- Core count stays 29 SHALL · 7 SHOULD, so `docs/tiering.md`'s counts are unchanged (its status column now reads approved v0.8).

**v0.7 (response revision, cycle 2026-12, 2026-12-07):**
- **Approval:** Sean re-approved v0.6 on 2026-12-02 (#193 S6, #143). v0.7 adds one Core row (WLD-108), so it needs a light re-approval (#250). Every other edit is text.
- **P-08b-U1 (WS-09) applied with changes:** new §3.6 registers six `spc.*` kinds (none Critical, all Core) and new Core row WLD-108. Change: `spc.mission_lost` (Warning) covers any failed maneuver draw, the launch included, so P-08b-U1's "launch failed" and a failed capture or landing share one kind; `spc.launch` is Info only. Audience is Own for all six: other polities see launches and facilities through the I1 observations (§3.3). Outbound P-02-S2.
- **P-08b-T1 (WS-05) closed, applied:** WS-05 v0.6 §6.3 grants `cap.aerocapture` (`spc.reentry.g2`), the only flag a WS-08b Core row reads (WLD-067). `cap.isru` and `cap.lander` gate no WS-08b Core row (§3.5 corrected; `cap.lander` is WS-08c's in-situ survey). WS-05's text still lists WLD-096 as a `cap.isru` reader, so P-05-S2 (text only) fixes it. #93 was already closed.
- Header dependencies now name the versions whose text v0.7 cites (WS-02 v1.5, WS-05 v0.6, WS-08c v0.2, WS-09 v0.2).

**v0.6 (owner revision: tiering, WS-08c split, inbound proposals, 2026-11-30):**
- **P-08b-R1 applied (D-18(c)): resources split into `docs/specs/WS-08c-resources.md`** (Draft v0.1): §4.4–§4.8 (taxonomy and deposits, prices, production and rent hook, commodity channels, prospecting), G-8, decisions D3, D4, D7, D9, and WLD-057, WLD-058, WLD-074–092 with their schemas, verification and open questions. WS-08c keeps the section numbers and IDs. WLD-057 went too, because body discoveries are written into `resources` in R2. WS-08b keeps world generation, Δv edges, windows, space operations and the macro tier, and writes only `space`.
- **Tiering (D-1):** Core 28, Full 7 (WLD-100–106: facility damage, debris, skyhook). Full text is in the annex; §4.9 keeps a pointer and the Core default for each. Merge: WLD-098(b) (debris) into WLD-104; WLD-098 now has clauses (a) engagement inputs and (b) the macro tier.
- **P-08d applied** (WS-11 v0.4 §3.9, POAM #51, #94): P-11a–d accepted in WS-11's forms; launch sites are WS-11 `Base` kind `LaunchSite` (`pads = level`, `cadence`, `max_class`, latitude = region centroid); `Launch` checks `max_class` (WLD-093).
- **P-08b (WS-05) applied** (POAM #33): P-05a/b accepted in WS-05 §3.7's forms; the resource-side flags and the fissile index now concern WS-08c.
- **P-08b-A1 applied with a change** (POAM #98): Sol worldgen (G-2, G-3) uses `WorldgenRng::stream` with tag `"spc"`, not `"wld"`, so each tag has one owner: `"spc"` WS-08b, `"wld"` WS-08c (P-02-S1). No Sol draws exist in code yet, so nothing re-keys. The deposit half (G-8, §4.8) is applied in WS-08c with `"wld"`.
- **P-08b-D1 applied, space part** (WS-06 v0.2, POAM #108): the resupply access clause is WS-06 `Access`; `ExtractionRights` overrides first-extractor (§4.9.5); WS-08b hosts `space::ai_orders` (§3.4); launches and facilities stay public, with no space intel model. The survey, discovery and NPV parts are in WS-08c.
- **#118 resolved:** WLD-051's source-tag clause accepts a group-header tag (the M4d check). **#119** moved with WLD-078 to WS-08c and is resolved there.
- Polity count ≤ 55 (ConOps v0.6, D-15) in the budget figures. Outbound: P-02-S1, P-03-S1, P-04-S1, P-05-S1, P-06-S1, P-08a-S1, P-11-S1, P-CON-S1 (reference renames for the split, §8).

Earlier change notes (v0.2–v0.5): see git history of this file (v0.5 at commit b0fdb17).

---

## 1. Purpose & scope

WS-08b owns the seeded Solar System and a thin space-operations layer (missions, launch, logistics, facilities and stations). It gives WS-07 what its engagement generator needs for orbital combat. The resource model (deposits, prices, the rent hook, prospecting and discovery) is WS-08c's; WS-08b exposes off-Earth extractors to it.

**In (MVP, Core):** a seeded Sol variant (34 canonical template bodies plus up to 34 generated bodies, sampled into `Truth`); a delta-v graph over orbit-regime nodes with Hohmann edges, synodic launch windows at monthly resolution and transit times; one `OrbitRegime` enum shared with the salvo model; missions, launch capacity, delta-v × mass logistics, facilities, the spacecraft resupply rule, and engagement inputs; thin crewed spaceflight (crewed missions, occupied habitats, milestones, crew loss; D-19); a macro-tier reduced form.

**Full (annex):** facility strength, damage and repair; debris and hazards; the skyhook lift; crewed detail (§4.9.10: rotation, simulated return flights, life support, EVA, crewed spacecraft as targets).

**Out:** n-body and patched-conic trajectories (gravity assists, Lambert porkchops, low thrust); detailed station design (facilities are templates, not WS-05 slot designs); Venus and gas-giant surfaces; interplanetary interception (combat happens only at nodes).

## 2. Decisions

Each decision lists options, trade-offs and the recommendation. D1–D5 answer the kickoff's five questions; D6–D9 follow from them. D3, D4, D7 and D9 moved to WS-08c with their IDs (v0.6).

| # | Decision | Options | Trade-offs | Recommendation |
|---|---|---|---|---|
| D1 | Node granularity and graph size | (a) one node per body (~45); (b) **nodes per orbit regime where a regime drives a mechanic**; (c) fine altitude bands and every Lagrange point | (a) can't distinguish LEO from GEO, which ASAT reach, early warning and comms depend on. (c) multiplies nodes with no extra mechanic and needs n-body data for L-points. | **(b)** [D]. Earth: Surface, Low (300 km), Medium (20,200 km), Synchronous (35,786 km), High (Molniya-type ellipse) and one Lagrange point (EML1, the cislunar depot site). Other bodies: Surface (if landable) and Low; small bodies a single Surface node; giant planets a single High capture ellipse (periapsis 1.5 R, apoapsis 100 R) as hub. Template: 34 bodies, 55 nodes, 306 directed edges; worst case (every class at max, every body reachable) 68 bodies, 89 nodes, 1,934 edges, sampled max over 2,000 seeds 58 / 79 / 1,502 [V: computed]. That is the WLD-056 bound (ARC-090 bench, P-02-S3). |
| D2 | Hypothetical bodies | (a) none; (b) **a sample of the notable, plausibly-undiscovered-in-1955 tail of each real small-body population, with that population's orbits, sizes and composition**; (c) freely generated planets and large moons | (a) leaves nothing to discover. (c) breaks plausibility: anything large would have been catalogued before 1955. A full census is impossible at this entity budget, so the counts are a gameplay sample. | **(b)** [D], accepted. Twelve classes (mean, max; v0.8): vulcanoids (0.5, 2), near-Earth asteroids (4.5, 8), Mars trojans (0.3, 1), main belt inner, middle and outer (0.8, 2; 1.0, 3; 1.2, 3), Hildas (1.0, 3), Jupiter trojans (1.2, 3), irregular moons of Jupiter (1.0, 3) and Saturn (0.7, 2), a Mars moonlet (0.3, 1), centaurs (1.2, 3). Mean 13.3 per world, max 24; 7.0 of 12 classes present per world [V: computed]. Canonical minor bodies are template bodies, present in every world. Small-body phases are sampled per world (OQ-S4, closed); trojans keep their ±60° lock to the host. |
| D5 | Launch windows and the minimum facility | Windows: (a) none; (b) **closed-form optimal departure instants per heliocentric edge, a ±1-month open window, quadratic Δv penalty**; (c) porkchop tables. Facilities: (a) none; (b) **one `Facility` entity with template functions (habitat, extract, depot, resupply, sensor)**; (c) modular WS-05 designs | Windows (a) is unrealistic; (c) needs Lambert solvers and real ephemerides. Facilities (a) has nowhere to put ISRU or a lunar base; (c) is out of MVP scope. | Windows **(b)** [D]: with real J2000 phases, all seven historical Mars launch months 1960–75 fall inside an open window, the worst within 1.36 months of the optimum [V: computed, §7.1]. Planetocentric legs (Earth–Moon, moons of a planet) are always open and finish within the tick. Facilities **(b)** [D], with templates in content; WS-05 slot designs post-MVP. |
| D6 | Where space state lives, and stage placement | (a) WS-11 owns everything, including positions; (b) **WS-08b owns positions, Δv stocks, missions, facilities, launch-vehicle stock and debris; WS-11 owns everything else about a unit** | (a) forces WS-11 to implement orbital movement. (b) needs a clear split, but each block keeps one writer. | **(b)**. One world-level `space` block written by WS-08b in R1 (orders), R5b (movement, logistics, resupply) and R6b (applying engagement results). Resources run in R2 (WS-08c). WS-08 does nothing in R6, so WS-07 sees this tick's positions (WS-02 edit P-02c). |
| D8 | Logistics abstraction | (a) count missions only; (b) **rocket-equation mass ratio: delivering m needs m·exp(Δv/v_e) of LEO mass, with depots splitting the path**; (c) propellant-tracked trajectories | (a) makes ISRU worthless. (c) is out of scope. | **(b)** [D]: one formula, legible, and it gives volatiles and nuclear-thermal propulsion (higher v_e) their real value. |

## 3. Interfaces

### 3.1 Content layout

```
content/maps/sol/bodies.ron           [Body]            template bodies and their nodes (real data, cited)
content/maps/sol/transfers.ron        [Edge]            overrides and Lagrange edges; all other edges are derived
content/maps/sol/gen_rules.ron        GenRules          hypothetical-body classes
content/core/space/facilities.ron     [FacilityTemplate]   facility templates (§4.9.4)
content/core/space/reach.ron          [ReachRule]       engagement reach vocabulary (WS-07 fills Pk; §4.9.8)
content/core/space/params.ron         SpaceParams       every §4 default that is not a physical constant (graph, windows, logistics, facilities, debris, lift)
```

Resource files (`maps/earth/resources.ron`, `core/resources/*.ron`, `settings/<s>/deposit_start.ron`) are WS-08c §3.1. Map files hold physical data only and never mention polities (ARC-052).

### 3.2 Data model (sketch; Rust types are the schema, ADR-0001)

```rust
pub enum OrbitRegime { Surface, Low, Medium, Synchronous, High, Lagrange, Transit }   // shared with salvo `orbit_regime`
// Transit is a position state only (in a heliocentric leg); no node has it and nothing at Transit can be engaged.
pub struct NodeId(pub u16);                     // dense; node IDs "node.<body stem>.<regime snake>[_<label>]"
pub struct SolNode { pub body: BodyId, pub regime: OrbitRegime, pub r_peri_km: f64, pub r_apo_km: f64, pub hub: bool }
pub struct Transfer { pub dv: f64 /* km/s */, pub dv_arrival: f64, pub aero_ok: bool, pub months: u16,
                      pub kind: TransferKind /* Ascent | Descent | OrbitChange | Moon | Helio | Override */ }
pub struct Sol { pub bodies: Vec<Body>, pub graph: Graph<SolNode, Transfer> }   // replaces WS-02 `Graph<Body, Transfer>` (P-02a)

// Truth (worldgen only; immutable, ARC-011). DepositTruth is WS-08c's.
pub struct BodyTruth { pub mean_lon0_rad: f64, pub generated: Option<GenOrbit> }       // phase; generated orbit and size
// World state, WS-08b is the only writer. ResourceState is WS-08c's.
pub struct SpaceState {                          // R1 order fields, R5b, R6b
    pub positions: BTreeMap<UnitId, SpacePos>,   // spacecraft only; absent = on the ground (WS-11)
    pub missions: Vec<Mission>, pub facilities: Vec<Facility>,
    pub lv_stock: BTreeMap<(BaseId, DesignId), u32>, pub debris: Vec<Tracked> /* per node; Full, 0 in Core */,
    pub hazards: Vec<HazardRecord>,              // Full: debris hits drawn in R5b, applied in R6b; empty in Core
    pub lift_used: BTreeMap<BaseId, f64>,        // Full (P-08c): tonnes lifted this tick per launch site; cleared in R1
    pub orbital_assets: Vec<[f64; 4]>,           // per polity, both tiers: Low, Medium, Synchronous, High (§4.10)
    pub macro_assets: Vec<Option<MacroSpace>>,   // per polity, macro tier only (launch state)
    pub crewed_firsts: BTreeMap<(PolityId, CrewedKind), Tick>,   // v0.9: each polity's first per kind (§4.9.10)
    pub lost_units: Vec<UnitId>,                 // v0.9: spacecraft lost in this R5b; WS-11 removes them in R6b (P-11-S2); rewritten each R5b
}
pub struct SpacePos { pub node: Option<NodeId> /* None = Transit */, pub dv_stock: Lazy, pub mission: Option<MissionId>,
                      pub crew: u32 /* v0.9: design crew × spacecraft in the unit; > 0 = crewed */ }
pub struct Facility { pub id: FacilityId, pub template: usize, pub owner: PolityId, pub node: NodeId,
                      pub deposit: Option<DepositId>,          // an Extract facility holds its deposit (OQ-S3, §4.9.5)
                      pub built_t: f64,                        // delivered construction mass; complete at ≥ template mass_t
                      pub strength: Tracked,                   // Full: s ∈ [0, 1], damage and repair (annex §4.9.9); 1 in Core
                      pub supply_fraction: Tracked, pub low_ticks: u8,   // EMA of met ÷ need; consecutive ticks below abandon_below
                      pub stock: Stocks }                      // propellant_t, munitions_t, cargo_t (Depot function)
pub enum HazardTarget { Unit(UnitId), Facility(FacilityId) }
pub struct HazardRecord { pub target: HazardTarget, pub node: NodeId, pub ds: f64, pub mass_t: f64 }   // ds in strength units
// P-08-C1: the only WS-08b function WS-07 calls. Pure; reads stage-start state. Full behavior (annex §4.9.9).
pub struct FacilityCombatView { pub facility: FacilityId, pub owner: PolityId, pub node: NodeId, pub orbit_regime: OrbitRegime,
                                pub target_class: TargetClassIdx /* content id "facility" */, pub s: f64,
                                pub mass_t: f64 /* mass_full × s */, pub staying_power: f64, pub signature: f64,
                                pub layers: Vec<LayerView> /* empty in the MVP */ }
pub fn facility_view(world: &World, f: FacilityId) -> FacilityCombatView;
// v0.6: the only WS-08b function WS-08c calls (WS-08c D10). Pure; stage-start state.
pub struct ExtractorView { pub facility: FacilityId, pub owner: PolityId, pub rate_units: f64 /* kind units per month, §4.9.4 */,
                           pub c_ret: f64 /* RC per kind unit, §4.9.3; 0 for volatiles */ }
pub fn extractor_view(world: &World, d: DepositId) -> Option<ExtractorView>;   // the completed extractor holding d, if any
// v0.9: public events (`EventKind` payloads; P-08b-V1, P-08b-R2). `Launch` is the order, `SpaceLaunch` the outcome.
pub enum LaunchPayload { Spacecraft(UnitId), Cargo }
pub enum CrewedKind { Orbit, Station, Landing, Base }
pub enum CrewLossCause { Mission, Stranded }
SpaceLaunch { polity: PolityId, site: BaseId, vehicle: Option<DesignId> /* None = skyhook */, payload: LaunchPayload, ok: bool }
CrewedMilestone { polity: PolityId, kind: CrewedKind, world_first: bool }
CrewLost { polity: PolityId, unit: UnitId, crew: u32, node: NodeId, cause: CrewLossCause }
// v0.9: public information, for WS-06's space race (P-06-R6); the world-first tick is the minimum over polities.
pub fn crewed_first(world: &World, p: PolityId, kind: CrewedKind) -> Option<Tick>;
```

### 3.3 Stage placement (WS-02 §3.3; edit P-02c)

| Stage | WS-08b function | Writes | Reads (stage-start) |
|---|---|---|---|
| R1 | `wld::apply_space_order` | `space` order fields | orders |
| R5b | `wld::space_ops` | `space` (launches and lifts, legs, arrivals, logistics, facility supply, ISRU into depots, resupply flows, debris hazards drawn from stage-start D; crewed returns, milestones and losses, §4.9.10); `spc.*` notifications (§3.6); the public events of §3.2 | `force` (units, launch sites), `rnd` (deliveries, v_e), `resources.deposits[].output` (this tick's R2, WS-08c), WS-06 clauses |
| R6b | `wld::space_losses` | `space` (Δv spent, dead units' positions dropped; Full: facilities damaged or destroyed, hazard damage to facilities, then facility repair, debris D(t+1)) | `engagements`, `space.hazards` |
| I1 | — | — | None (v0.9): WS-08b has no belief subjects, so it pushes no `Observation`. Launches, milestones and crew losses are public events, readable by every polity |

**R5b order (v0.9).** (1) Launches, legs, arrivals; (2) cargo deliveries and completions; (3) facility supply, with this tick's docked crew; (4) abandonment; (5) crewed milestones; (6) crewed returns and strandings (§4.9.10).

Lags: WS-04's R5 runs before R5b, so it applies a milestone or crew loss in the next tick (v0.9). A spacecraft arriving at a node in R5b can fight in R6 of the same tick. `wld::space_losses` reads only `engagements` and its own `hazards` (not WS-11's R6b result) and runs before WS-07's R6b function (P-02-C1). A unit WS-11 delivers in R5b (a new spacecraft at its launch site, a stub constellation on promotion) is not in WS-08b's stage-start view, so it gets its `positions` entry, and can launch or fight, from the next tick. WS-08c's R2 (resources) runs before R5b and reads `space` one tick old.

### 3.4 Orders (WS-08b variants of `OrderKind`)

| Order | Effect | Rejected (event) when |
|---|---|---|
| `Launch { site, vehicle: Option<DesignId>, payload, plan }` | `Some`: uses one vehicle from stock and one pad slot; creates a mission. `None`: skyhook lift (Full, annex §4.9.1), no vehicle or pad slot | No stock; vehicle class above the site's `max_class` (P-08d); pads exhausted this month; payload too heavy; plan infeasible (§4.9.2; crewed: also §4.9.10 item 2); `None` in Core content (no `cap.skyhook`), or per the annex |
| `BuildFacility { template, node }` | Creates a facility under construction; cargo missions deliver its mass | Node regime not allowed by template; extractor without a believed deposit (WS-08c), on an unknown body (`knows_body`), on a deposit held by another polity's extractor without the orderer holding `ExtractionRights` on it, or on a deposit under another polity's `ExtractionRights` (§4.9.5) |
| `SetFacility { facility, assignment }` | Sets an extractor's output to depot or Earth return; depot sharing | Not owner |
| `Abandon { facility }` | Removes the facility; its docked crew returns or is lost by §4.9.10 | Not owner |

`Survey` and `DevelopDeposit` are WS-08c orders (WS-08c §3.4).

**AI (P-08b-D1).** WS-08b hosts `space::ai_orders`, WS-06's `"spc"` entry in `AI_POLICIES`, quarterly. It emits `Launch` and `BuildFacility` per WS-06 §4.9.4's default (keep ISR and early-warning constellations sized to `domain_weights[Space]` × space budget; deep-space missions only if `space_priority` ≥ 0.5), then appends WS-08c's `resources::ai_orders` (`Survey`, `DevelopDeposit`; WS-08c §4.8.1). Macro polities issue none; their space activity is the §4.10 reduced form.

**Crewed ladder (v0.9, P-06-R6).** `space::ai_orders` hosts it. The rung order, θ_crew and the race bump are WS-06's rule; WS-08b says what each rung emits and when it is done:

| Rung | Orders | Done when |
|---|---|---|
| Orbit | `Launch` a crewed spacecraft to the homeworld's `Low` node | `crewed_first(Orbit)` |
| Station | `BuildFacility` an off-surface habitat at that node, its cargo, then a crewed `Launch` there | `crewed_first(Station)` |
| Landing | `Launch` a crewed lander to the known off-homeworld `Surface` node with the lowest `plan_path` cost | `crewed_first(Landing)` |
| Base | `BuildFacility` a surface habitat at that node, its cargo, then a crewed `Launch` there | `crewed_first(Base)` |

A rung waits until its launch is feasible, so the landing waits for a heavy vehicle without a separate test. The policy launches a crew only with a round-trip plan (§4.9.10 item 2), even to a habitat, and sends cargo to an own occupied habitat when its `supply_fraction` < 0.5 [D]. The Moon is the cheapest template target (5.79, then Mars 6.56 and Eros 7.01, in km/s plus 0.02 per month) [V: computed]; a discovered near-Earth asteroid can beat it, as one does in ≈ 41% of worlds [V: computed, 500 seeds], and landing there counts.

**Gating.** Launches, facilities and missions are paid for from the existing space-program line, which the annual budget already gates; their orders are validated by WS-08b alone.

### 3.5 What flows to and from other workstreams

| Direction | Item | Notes |
|---|---|---|
| WS-05 → WS-08b | capability flags (Core: `cap.aerocapture` only, WLD-067; `cap.skyhook` Full; `cap.lander` and `cap.isru` gate no WS-08b row), best v_e, launch-vehicle and spacecraft `DesignStats.space` (payload to LEO, dry mass, Δv, reliability, survey sensor class), deliveries to the site | P-05a (accepted, WS-05 §3.7), P-08b-T1 (closed v0.7: WS-05 v0.6 §6.3 grants `cap.aerocapture` from `spc.reentry.g2`) |
| WS-05, WS-11 → WS-08b (v0.9) | design `crew`, `mass`, Δv, the `lander` flag; the vehicle's `payload_leo`. WS-08b → WS-11: `space.lost_units` | P-05-R8, P-05-S3, P-11-S2 |
| WS-08b → WS-04, WS-06, WS-10 (v0.9) | `CrewedMilestone`, `CrewLost`, `crewed_first`, `SpaceLaunch` | P-04-R12, P-06-R6, P-10-R3, P-08b-V1 |
| WS-06 ↔ WS-08b | `Access` (allied resupply), `ExtractionRights` (`has_clause`, `extraction_rights`); `NoOrbitalWeapons`; launches and facilities are public events | P-06a (accepted), P-08b-D1 |
| WS-08b → WS-07 | positions, co-location groups, reach rules, Δv stocks, adjacency with Δv; `facility_view` (Full: facility targets); debris and facility losses come back via `engagements` (`facilities`, `debris`, Full) | P-07a, P-08-C1 |
| WS-11 ↔ WS-08b | `LaunchSite` bases (`pads = level`, `cadence`, `max_class`, latitude), `GroundStation` bases, spacecraft units; resupply flows (shared pure function); macro promotion stubs; hazards (Full) | P-11a–d (accepted, WS-11 §3.9), P-11e |
| WS-08b → WS-02, WS-09 | `spc.*` notification kinds (§3.6) | P-08b-U1 applied; registration P-02-S2, P-02-S5 |
| WS-08b ↔ WS-08c | WS-08b → WS-08c: bodies and generated-body truth, `extractor_view`, `space.positions`. WS-08c → WS-08b: `resources.deposits[d].output` (volatiles to depots), `knows_body`, deposit beliefs for `BuildFacility` | WS-08c D10 |

### 3.6 Notifications (v0.7, P-08b-U1; SYS-012, WS-02 §3.3 notification contract)

WS-08b raises notifications only through the WS-02 contract (kind, severity, subject, audience, tick, source `"spc"`, breakdown link or same-tick event); display text is WS-09 content. All eight are raised in R5b (§3.3). This table is the registration request to WS-02 (P-02-S2, P-02-S5); the owner tag `spc` is WS-08b's (P-02-S1). Audience is Own, `Audience::Polity(owner)`, except for a world-first `spc.crewed_milestone`, which is `Public`. Launches and facilities are public (WS-06), but other polities learn of them through the public events of §3.2, not a notification, so a busy launch year does not flood every player [D]. Macro polities have no missions or facilities and raise none. WS-08b does not batch: one notification per occurrence (the struct has one subject); WS-09 §4.5 bundles (Info by kind per month, Warning by kind and subject).

| Kind | Raised when (for polity x) | Severity | Subject | Breakdown link or event | Interrupt default | Tier |
|---|---|---|---|---|---|---|
| `spc.launch` | the launch maneuver of a mission of x succeeds (§4.9.2) | Info | `Base(site)` | the launch event | selectable | Core |
| `spc.mission_arrived` | a mission of x reaches `Arrived`: a spacecraft or cargo is at its destination node | Info | `Node(destination)` | the arrival event | selectable | Core |
| `spc.mission_lost` | any maneuver draw of a mission of x fails (launch, departure, capture, landing) and the mission becomes `Lost` | Warning | `Node(node of the maneuver)` | the loss event, naming the maneuver | ● selectable | Core |
| `spc.facility_completed` | delivered mass of a facility of x reaches its template mass (§4.9.4) | Info | `Facility(f)` | the completion event | selectable | Core |
| `spc.supply_low` | a facility's `supply_fraction` falls below `abandon_below`, on the tick `low_ticks` becomes 1; it re-arms when the fraction is back at or above `abandon_below` | Warning | `Facility(f)` | the `supply_fraction` breakdown (§3.2) | ● selectable (D-2 "warning bands") | Core |
| `spc.facility_abandoned` | a facility of x is abandoned by the §4.9.4 rule, after `abandon_months` consecutive ticks below `abandon_below` | Warning | `Facility(f)` | the abandonment event | ● selectable | Core |
| `spc.crewed_milestone` (v0.9) | x reaches a `CrewedKind` for the first time (§4.9.10); audience `Public` if world-first, else Own | Info | `Node(node where it happened)` | the `CrewedMilestone` event | selectable | Core |
| `spc.crew_lost` (v0.9) | a crewed spacecraft of x is lost with its crew (§4.9.10) | **Critical** | `Node(node of the loss)` | the `CrewLost` event | always on (`Critical`) | Core |

`spc.crew_lost` is the only Critical kind, so it always stops `advance` for its owner. It comes on top of `spc.mission_lost` or `spc.facility_abandoned`, which are raised as before. ● = suggested on by default (WS-09 owns defaults). An owner's own `Abandon` order raises nothing (the owner knows), unless it costs a crew. Order rejections stay events (§3.4); they reach the player through the tick's rejected-order report (WS-09 P-02-U2), not a notification. A foreign extractor cleared by `ExtractionRights` (§4.9.5) also stays an event: it is not a band [D]. Every warning band in this spec maps to a kind above (WLD-108).

## 4. Model

### 4.1 World generation (P-1)

| Rule | Content |
|---|---|
| G-1 | Template bodies come from `bodies.ron` with cited real values (§10 sources). Every node and derived edge is a pure function of the template plus `BodyTruth`. |
| G-1a | Every template body is **canonical**: present in every world with its real values. The canonical minor bodies are Ceres, Pallas, Juno, Vesta, Hygiea, Psyche, Eros, Pluto, Charon, Chiron and Chariklo. A template body is public at start unless `discovered` is later than the scenario start (Charon, 1978 [R]; Chiron, 1977 [V: Tiscareno & Malhotra 2003, citing Kowal 1989]; Chariklo, 1997-02-15 [V: JPL SBDB]). Such a body starts unknown, is found by surveys like a generated body (WS-08c §4.8), and is published to everyone no later than January of its `discovered` year [D], so the canonical timeline holds roughly (WLD-057, WS-08c). Pluto and Charon get no heliocentric edge within the 240-month cap, so they are isolated in the MVP. Chiron (9.50 km/s from LEO, 208 months) and Chariklo (9.87 km/s, 237 months) are reachable, Chariklo by 3 months [V: computed, w_t = 0.02]; they use the elements of `bodies.ron` (osculating, JPL SBDB epoch 2026-06-09), a representative state because centaur orbits are chaotic [D]. Each gets one `res.volatiles` rule in WS-08c (P-08c-S1). |
| G-2 | Planets keep their real J2000 mean longitude and rate [V: JPL approximate positions, Table 1]. Bodies with `mean_lon: None` (moons, asteroids) get a phase from `WorldgenRng::stream("spc", body_id, P_PHASE)` (P-08b-A1). Moon phases don't matter at monthly resolution (G-7). |
| G-3 | Each `GenClass` draws a count ~ Poisson(count_mean), truncated at `max`, from `WorldgenRng::stream("spc", class_id, P_COUNT)`. Body k uses `WorldgenRng::stream("spc", "<class_id>#<k>", purpose)`. Adding a class never changes another class's bodies (WLD-052). |
| G-4 | Populations follow the real ones; only the counts are a sample. Orbit rules by class: **Vulcanoids**: a ∈ [0.08, 0.21] AU, inside the stable zone (limit ≈ 0.21 AU [V: Stern & Durda]) and outside the evaporation zone (≈ 0.07–0.08 AU [V: Steffl et al.]); D ≤ 5.7 km, because a STEREO search rules out larger vulcanoids at 3σ [V: Steffl et al.]; near-circular. **NEAs**: group drawn by the debiased shares Amor 39.4%, Apollo 54.4%, Aten 3.5%, Atira 1.2% plus Vatira 0.3% (folded into Atira) [V: Granvik et al. 2018]; (a, e) drawn inside the group's definition (Amor 1.017 < q ≤ 1.3 AU; Apollo a > 1, q < 1.017; Aten a < 1, Q > 0.983; Atira Q < 0.983) and inside the NEO definition q < 1.3 AU, a < 4.2 AU [V: Granvik et al.]. **Trojans** (Mars, Jupiter): a = host's a, mean longitude = host's ± 60° plus a libration offset; Jupiter L4:L5 = 1.6:1 [V: Szabó et al. 2007, via Li et al. 2023]. **Main belt**, three classes split at the 3:1 (2.50 AU) and 5:2 (2.82 AU) gaps: inner a ∈ [2.1, 2.5], middle [2.5, 2.82], outer [2.82, 3.3] AU, each outside the 3:1, 5:2, 7:3 and 2:1 Kirkwood gaps [R]; means 0.8 / 1.0 / 1.2 [D], more outward because the outer belt holds more large bodies and its dark C-types were the least complete in 1955 [R]; one composition gradient spans all three, in which S-types dominate the inner belt and C/D-types the outer [V: arXiv:2506.02721] (P(stony) 0.7 → 0.2 across the belt, P(metallic) 0.1 [D]). **Hildas**: a ∈ [3.7, 4.2] AU, e < 0.3, i < 20° [R: secondary], primitive composition. **Moons**: in [lo, hi] × the parent's Hill radius r_H = a·(μ_p/3μ_☉)^(1/3), outside `roche_factor` × 2.44 R_p (fluid Roche limit), and ≥ `min_rel_spacing` from every other moon of the parent in semimajor axis. Sizes follow a truncated power law N(>D) ∝ D^−slope within the class's undiscovered-in-1955 range (Jupiter trojans up to 80 km, since only 14 were known even in 1961 [V: Wikipedia, secondary]). Draws violating a rule are rejected and redrawn (≤ 100 tries; a failure is a content error). **Centaurs**: a ∈ [10, 23] AU (OQ-S8) with e < 0.48 (so q ≥ 5.2 AU at a = 10 AU, the MPC bound q > 5.2 AU, a < 30.1 AU [V: as stated in Wood et al. 2022; the MPC page was not retrievable]; JPL's class CEN is 5.5 < a < 30.1 AU [V: JPL SBDB filter documentation]), i ~ Rayleigh(8°), D 20–250 km, Icy or Carbonaceous, at most 3, mean 1.2 [D]. Tiscareno & Malhotra's 53 known centaurs have median e 0.483 and median i 9.4° [V: their sample uses q < a_Neptune, wider than the MPC's, so this guides the calibration and does not fit it]; the Rayleigh scale 0.3 gives a post-cut median e of 0.28 [V: computed]. Chiron (D 210 km) and Chariklo (241 km) are canonical bodies (G-1a). They are among the largest known centaurs, with 2002 GZ32 (237 km) and Bienor (199 km) [V: Lellouch et al. 2017, Table 2]; 2002 GZ32 was found only in 2002 [V: JPL SBDB], so an undiscovered centaur near 250 km is plausible in 1955, which supports D 20–250 km. a stops at 23 AU because beyond ≈ 23.2 AU a centaur has no edge within the 240-month cap; with the cap every generated centaur is reachable (2,274 over 2,000 seeds, 0 unreachable) [V: computed]. Real centaurs out to 30.1 AU exist but are not generated in the MVP [D]. **Eccentricity:** the graph uses circular orbits (G-6), so in the MVP a generated body's eccentricity feeds only the plausibility checks (for centaurs, q ≥ 5.2 AU). **The Kuiper belt is not generated.** 2,000 seeds: 0 violations; NEA groups 40.2/55.0/3.5/1.3%; Jupiter-trojan L4 share 0.609 (target 0.615); belt stony share 0.64 inside 2.5 AU vs. 0.30 beyond 2.82 AU [V: computed]. |
| G-5 | Generated bodies have one Surface hub node, a composition drawn from the class rule and GM from D and density. They start undiscovered by every polity (WLD-057, WS-08c). Eccentricity is drawn and kept in truth for the plausibility rules, but the Δv model ignores it (G-6). |
| G-6 | Heliocentric orbits are treated as circular at a, with inclination only entering the plane-change term (§4.2). Eccentricity is ignored [D]. This is the largest physics simplification and is why windows are approximate (§7.1). |
| G-7 | Planetocentric legs ignore moon phase and inclination (Triton's retrograde orbit included) [D]. |
| G-8 | Deposits and their IDs: WS-08c §4.4 (moved in v0.6). WS-08c reads generated-body truth (diameter, composition) to place off-Earth candidates. |

### 4.2 Delta-v edges

All μ in km³/s², radii in km, results in km/s. vis-viva: v(r, a) = √(μ(2/r − 1/a)).

| Edge | Formula | Notes |
|---|---|---|
| Surface ↔ hub | ascent = override, else v_c(r_hub)·(1 + loss_atm); descent = override, else 0.1·v_c if aerocapture, else ascent | loss_atm: airless 0.14 (fits Moon 1.87 [R]), thin 0.16, thick 0.60 [D]. Earth 9.4 up / 0.1 down; Mars 4.1 / 0.7 [R: Wikipedia Δv budget] |
| Orbit change, same body | circular ↔ circular: Hohmann; circular ↔ ellipse with the same periapsis: one periapsis burn | LEO→GEO 3.8926 = hand calculation [V: computed] |
| Moon ↔ parent hub | one burn at the hub apse that puts the other apse at the moon's a_m; v∞ = \|v_transfer(a_m) − √(μ_p/a_m)\|; capture into the moon's hub by an Oberth burn (or v∞ itself for a small body) | LEO→LLO = 3.106 TLI + 0.821 LOI = 3.928 vs 4.04 in the literature [V: computed; R: Wikipedia] |
| Heliocentric hub ↔ hub | Hohmann v∞ at each end; each end Δv = √(v∞² + 2μ/r_p) − v_hub(r_p) (Oberth), or v∞ for a small body | LEO→LMO 3.590 + 2.091 = 5.681 [V: computed] |
| Plane change (helio) | Δi_eff = max(0, \|i_a − i_b\| − 2°); add v_☉(r)·Δi_eff in quadrature to v∞ at whichever end is cheaper | 2° free: launch timing absorbs it [D]. Pallas (34.8°) costs 16.0 km/s from LEO [V: computed] |
| Aerocapture | where the target body has an atmosphere and the polity has `cap.aerocapture`, the arrival part `dv_arrival` is replaced by 0.15 km/s of trim [D] | LEO→LMO 3.74 with aerocapture |
| Override | `transfers.ron` entries replace or add an edge (both directions unless `one_way`) | EML1 edges [R/V] |
| Pruning | heliocentric edges with T_H > 240 months are not built [D] | Neptune unreachable in the MVP (gravity assists are post-MVP) |
| Launch-site latitude | going to a Synchronous node from a Surface launch at latitude φ adds √(v_a² + v_s² − 2 v_a v_s cos φ) − (v_s − v_a) (combined plane change at apogee) | 0° +0, 5.2° +0.014, 28.5° +0.363, 45.9° +0.804, 62.9° +1.278 [V: computed]. Equatorial sites matter, as they did historically. |

**Path query.** `plan_path(from, to, tech) -> Path` runs Dijkstra on the cost dv + w_t·months (w_t = 0.02 km/s per month [D]) over edges the polity may use (aerocapture by capability). Ties break by node ID. With w_t = 0, LEO→Ceres goes via a Jupiter capture orbit (9.71 km/s, 81 months); with w_t = 0.02 it goes direct (10.16 km/s, 16 months) [V: computed]. `shortest_dv(from, to)` (w_t = 0) is the ARC-015 query.

### 4.3 Windows and transit time

For heliocentric edge A→B: n_X = √(μ_☉/a_X³); T_H = π√(((a_A + a_B)/2)³/μ_☉); required phase φ_req = π − n_B·T_H; phase φ(t) = L_B(t) − L_A(t). Optimal departures t*_j are the roots of φ(t) − φ_req (mod 2π) where the relative phase falls through zero, found in closed form from the linear L(t) (the prototype root-finds at 0.1-month steps). Ticks are mean Gregorian months from 1955-01-01 (JD 2435108.5).

- Month m is **open** for A→B if \|m + 0.5 − t*_j\| ≤ 1.5 for some j (the optimum month ± 1).
- Δv in an open month = edge Δv · (1 + 0.15·((m + 0.5 − t*_j)/1.5)²) [D]. Closed months: departure is not allowed (the mission waits).
- Transit time = ⌈T_H in months⌉: Earth→Mars T_H = 8.51 → 9 months; synodic period 25.62 months [V: computed].
- Planetocentric and override edges are always open and complete within the tick (`months = 0`); a chain of such legs completes in one R5b.
- Windows are a pure function of `Truth` and the tick: computed on demand, never stored.

### 4.4–4.8 Resources and prospecting

Moved to WS-08c with the same section numbers (v0.6).

### 4.9 Space operations (thin)

**4.9.1 Launch.** Launch sites are WS-11 `Base` kind `LaunchSite` with `pads = level`, `cadence` (launches per pad per month), `max_class` (the largest vehicle class) and a latitude (the region centroid) (WS-11 §3.9, P-08d). Launch vehicles are WS-05 designs (payload to LEO, reliability, unit cost) delivered into `lv_stock` at a site. A `Launch` uses one vehicle and one pad slot: monthly launches per site ≤ pads × cadence, and ≤ stock; the vehicle's class must not exceed `max_class`. The space-industry capacity limit (WS-03 ECO-015) bites through vehicle production, so it is not counted twice here. Every launch draw, successful or not, emits the public event `SpaceLaunch { polity, site, vehicle, payload, ok }` (§3.2; P-08b-V1): `vehicle` is the design (its hull class tells a heavy vehicle), `payload` is `Spacecraft(unit)` or `Cargo`, `ok` is the draw. A rejected order emits none.

**Skyhook lift (Full; annex §4.9.1, WLD-106).** Core default: no Core content grants `cap.skyhook`, so `Launch { vehicle: None }` is always rejected and `lift_used` stays empty.

**4.9.2 Missions.** A mission carries a payload: a spacecraft (a WS-11 unit with design Δv capacity and mass) or cargo (mass for supply, construction, propellant or munitions). The plan is a path from `plan_path`. Feasibility: a spacecraft's path Δv beyond LEO, including the latitude penalty, must not exceed the vehicle's injection Δv plus its own Δv stock (refuelled at depots on the path); cargo must not exceed the delivered-mass capacity (§4.9.3). State machine: `Planned(depart) → Underway{leg, arrive} → Arrived | Lost`. Each heliocentric leg waits for an open month. Each launch, interplanetary departure, capture and landing draws success with the design's reliability (stream `{tag: "spc", entity: mission, purpose: leg}`). Arrival sets `positions[u].node`. A lost mission's spacecraft leaves `positions` and is listed in `space.lost_units`.

*Injection (v0.9).* The launch vehicle's spare LEO capacity acts as a departure stage: Δv_inj = v_e·ln(max(1, `payload_leo`·(1 − f_tug)/m)), which is §4.9.3 solved for Δv, with m the spacecraft's mass. It is spent first, any excess is lost on arrival, and the stock falls by max(0, path Δv − Δv_inj). A skyhook lift gives none. Without it no reference lander reaches the Moon (§7.1). Check: 129.2 t to LEO [V: NASA SP-4012] gives 53.3 t to escape at v_e 4.1, against 45.35 t published [V: same], so the formula is ≈ 18% generous because it ignores the stage's leftover mass; accepted [D].

**4.9.3 Logistics (Δv × mass).** Delivering cargo of mass m to node n needs LEO mass M = m·exp(Δv/v_e)/(1 − f_tug), with Δv measured from the nearest propellant source on the path, v_e the polity's best propulsion (WS-05: about 3.1 storable, 4.4 hydrolox, 8–9 nuclear thermal km/s [R]) and f_tug = 0.1 [D]. LEO is a source with unlimited propellant, fed by launches. A depot with stock is also a source: the part of the path beyond it draws propellant m·(exp(Δv_beyond/v_e) − 1) from depot stock.

**4.9.4 Facilities.** A facility is a template instance at a node: functions `Habitat{crew}`, `Extract{rate}`, `Depot{capacity}`, `Resupply`, `Sensor{survey_class}`. It is built when delivered construction mass ≥ the template mass. Monthly supply need = `upkeep_frac` × full template mass (0.5% by default) + `supply_t_per_crew` (0.1 t) per docked crew (§4.9.10) [D/R]; damage does not reduce it. It is met first by local ISRU, then by cargo (this tick's deliveries, then the depot's `cargo_t`). `supply_fraction` (Tracked) starts at 1 when the facility completes and is the EMA of met ÷ need with α = `supply_ema_alpha` (0.5). Output and readiness scale with supply_fraction × strength (strength is 1 in Core; annex §4.9.9). An Extract facility's rate in kind units = `rate_t` × s × supply_fraction ÷ the kind's `t_per_unit` per month (2,000 t/month of metals = 0.002 Mt-eq); a kind with `t_per_unit: None` cannot be extracted off Earth. When it is below `abandon_below` (0.25) for `abandon_months` (6) consecutive ticks, the facility is abandoned (event; docked crew returns or is lost by §4.9.10). `extractor_view` reports `rate_units` and c_ret to WS-08c, which computes the deposit's output in R2 (WS-08c §4.6). Volatiles: in R5b WS-08b adds 0.9 × that output (propellant per water mass [D]) to the depot at the extractor's node. Every kind with the `Rent` mechanic (metals, fissile, critical, pgm) is returned to Earth (P-08b-K1); c_ret = return-logistics cost per kind unit via §4.9.3, with Earth aerobraking.

**4.9.5 Ownership off Earth.** A deposit is held by the first extractor established on it; later extractor orders for the same deposit are rejected, and the holder loses it only by destruction or by treaty (OQ-S3). WS-06 `ExtractionRights { holder, scope: Deposit | Body }` overrides first-extractor (P-08b-D1): while it names a holder, only the holder may build an extractor on the scope, and another polity's extractor there stops producing (its `deposit` link is cleared at the next R5b, event) and stays a non-producing facility. WS-08c derives the deposit's `owner` from `extractor_view` and the clause (WS-08c §4.6).

**4.9.6 Spacecraft resupply (closes the salvo note's deferral, §7.2/F-6).** A spacecraft refills its magazine and its Δv stock only while it is at the same node as a facility with the `Resupply` function that is owned by its polity, or by a polity granting it WS-06 `Access` (P-08b-D1), and that holds stock. Per tick it refills min(`reload_per_tick`, depot stock) (× s, which is 1 in Core). Depots are stocked by cargo missions (munitions, propellant) or by ISRU (propellant). One pure function, `resupply_flows(world) -> Vec<Flow>`, computes the flows from stage-start state. WS-11 applies them to magazines and WS-08 to depot stocks and Δv, both in R5b, so each block keeps its one writer. Spacecraft with no such facility never refill (the salvo default).

**4.9.7 Debris (Full; annex §4.9.7, WLD-104, WLD-105).** Core default: `debris` stays 0 at every node, no hazards are drawn (`hazards` is empty), and WS-07's `debris` entries are ignored. The field shapes are Core, so porting the annex needs no interface change.

**4.9.8 Engagement-generator inputs (to WS-07, salvo F-3).**
1. **Co-location:** engagements happen only between entities at the same node in the same tick; `Transit` entities can't be engaged, nor, in Core, can a crewed spacecraft (`SpacePos.crew` > 0; P-07-S1).
2. **Reach rules** (`reach.ron`): `SameNode`; `SurfaceToOrbit { body, max_regime }` (direct-ascent ASAT from a ground battery: Earth Surface→Low early, →Medium as tech allows); `Adjacent { max_dv }` (co-orbital kill vehicle against a node one edge away, spending the attacker's Δv stock). WS-07 owns legality and Pk per munition class; WS-08b owns the vocabulary and adjacency.
3. **Maneuver as defense** (salvo G-7): the soft layer spends `dv_stock` (recorded in `engagements`; WS-08 applies it in R6b).
4. **Windows** don't constrain engagements: every planetocentric edge is always open.
5. **Facilities** are targets of class `facility` in Full (annex §4.9.9): WS-07 reads `facility_view` (§3.2, P-08-C1) and returns `FacilityResult` and `debris` in its records; WS-08b applies them in R6b. Core default: WS-07's Core generator does not target space facilities (WS-07 CBT-052 tier note), facility `strength` stays 1, and any `FacilityResult` for a space facility is ignored.

**4.9.9 Facility strength, damage and repair (Full; annex §4.9.9, WLD-100–103).** Core default: `strength` is 1 for every completed facility, `facility_view` returns s = 1 and the staying power from the annex formula, and no damage or repair is applied.

**4.9.10 Crewed spaceflight (v0.9; D-19, P-08b-R2).** Body-agnostic: "homeworld" is the body with `homeworld: true`, and no body is named in code.
1. **Crewed** means `SpacePos.crew` > 0, set at launch from the design. Crewed missions use the ordinary `Launch` order and mission states. A crewed plan that ends on a `Surface` node off the homeworld also needs the design flag `lander` (P-05-S3).
2. **Round trip.** dv_home(n) is the least Δv from node n to the homeworld's `Surface` node, with the burn that captures into homeworld orbit replaced by `aerocapture_trim_dv`, because a crewed hull carries a heat shield (P-05-R8) [D]. It is 0.1 km/s from LEO and 2.933 from the Moon's surface [V: computed]. A crewed `Launch` is feasible only if the stock left on arrival is ≥ dv_home(destination), unless the owner has a completed habitat there, in which case a one-way flight is allowed.
3. **Occupancy.** Facilities hold no crew. A spacecraft is docked while it is at a node with no active mission and its owner has a completed habitat there. Its crew fills the owner's habitats at the node in `FacilityId` order, each up to its `Habitat { crew }`; crew beyond that draws no supply [D]. `docked_crew(f)` is the result, and f is occupied if it is > 0. A **station** is a habitat off-surface; a **base** is one on a `Surface` node off the homeworld.
4. **Milestones.** `Orbit`: a crewed launch succeeds. `Landing`: a crewed spacecraft arrives at a `Surface` node off the homeworld. `Station`, `Base`: the polity's first such habitat becomes occupied. The first time per polity and kind, WS-08b writes `crewed_firsts` and emits `CrewedMilestone`, with `world_first` true if no polity had that kind before this tick (so ties share it). WS-04 owns the legitimacy effect, WS-06 the race.
5. **Coming home.** At the end of R5b, each crewed spacecraft with no active mission and no completed own habitat at its node goes home if its stock is ≥ dv_home: its entry reverts to that of a newly delivered spacecraft (on the ground at its launch site, stock full). The return has no draw, transit time or window, and the capsule is reusable [D]. Otherwise it is lost with its crew, cause `Stranded`. This covers an abandoned habitat and one that was abandoned while the crew was on its way.
6. **Crew loss.** A crewed spacecraft lost with its mission (cause `Mission`) or stranded (item 5) emits one `CrewLost` per spacecraft, raises `spc.crew_lost`, and is listed in `space.lost_units`. WS-11 books the casualties in its own classes (P-11-R3).

Full (annex §4.9.10): crew rotation, simulated return flights, life-support detail, self-sufficient bases, EVA, named crews, science and resource payoffs, and crewed spacecraft as combat targets.

### 4.10 Macro tier (P-7, SYS-006)

Resources run per deposit regardless of tier (WS-08c §4.10). Missions and facilities of a demoted polity persist and run deterministically, but macro polities issue no new space orders. Earth-orbit activity is reduced to `MacroSpace { assets: [f64; 4] /* Low, Medium, Synchronous, High */ }`:

```
launches = space_program_real · φ_launch / c_launch(tech)
assets_r(t+1) = assets_r · (1 − 1/(12 L_r)) + launches · w_r(era)        L_r: Low 5 yr, others 10 yr [D]
```

Promotion: WS-11 creates stub constellation units per regime whose strength fractions sum to `assets_r`; WS-08 places them at `node.earth.<regime>`. Demotion: assets_r = Σ s_u over the polity's spacecraft at Earth-orbit nodes of that regime. Both are conserved within 1e-6 (ARC-081). The `space` block keeps per-regime Earth-orbit assets for **every** polity (`orbital_assets: [f64; 4]`, ≤ 55 polities): for macro polities this is the state above; for high-fidelity polities WS-08 recomputes it each R5b as Σ s_u of the polity's spacecraft per regime. `Aggregates.orbital_assets` (Tracked) is their sum, so WS-06 compares space presence the same way across tiers (P-02g).

### 4.11 Explainability and RNG

- `Tracked`: debris per node (world; Full), facility supply fraction and strength (`Owner::Facility`; strength Full), macro assets. `Lazy`: spacecraft Δv stock (`Owner::Unit`). Resource `Tracked` values are WS-08c §4.11.
- Worldgen: `WorldgenRng::stream("spc", id, purpose)` with purposes `P_PHASE, P_COUNT, P_ORBIT, P_SIZE, P_COMP` (P-08b-A1, with the tag change). Runtime: tag `"spc"` (launch and leg outcomes; Full: lift outcomes, debris hits). Every key includes the entity and, through the factory, the tick. Tag `"wld"` is WS-08c's (P-02-S1).

### 4.12 Performance and memory (SYS-008, ARC-091)

WS-08's budget is 5 ms per tick (WS-02 §5, shared with WS-08a events and WS-08c's R2).

| Work | Estimate [D] |
|---|---|
| R2 resources (WS-08c §4.12) | ≪ 0.1 ms |
| R5b: ≤ 200 missions, ≤ 100 facilities, ≤ 500 positions; `plan_path` memoized per (from, to, capability set) per tick; Dijkstra on ≤ 89 nodes / 1,934 edges ≈ 19 µs [D: scaled from 10 µs at the v0.7 worst case; Python measures ≈ 1–2 ms, varying run to run] | ≤ 1.5 ms |
| R6b: engagement records touching space | ≪ 0.1 ms |
| **Total WS-08b + WS-08c** | **≤ 2 ms**, leaving ≥ 3 ms for WS-08a events |

Snapshot size for WS-02 §5 (postcard; `Tracked` ≈ 6 terms × 40 B ≈ 240 B) [D]: `space` ≈ 125 kB (≤ 500 positions, Lazy value only; ≤ 200 missions with paths ≤ 12 nodes; ≤ 100 facilities with Tracked supply and strength plus stocks; ≤ 70 debris Tracked; launch-vehicle stock; per-tick hazards; 55 × 4 orbital assets). With WS-08c's `resources` (≈ 80 kB) the WS-08 total is ≈ 0.21 MB. The static `Sol` graph (≈ 30 kB) lives in `Truth`. WS-08b adds no belief subjects; deposit beliefs are WS-08c §4.12.

## 5. Requirements

Verification: **P** = prototype check in `prototypes/ws08b-sol/sol.py` (now); **M2** = batch run; **M4** = `sim-core` test named `wld_NNN_*`; **R** = grader review. WLD-057, WLD-058 and WLD-074–092 are in WS-08c.

| ID | Requirement | Acceptance criterion (testable) | Trace | Ver. | Tier |
|---|---|---|---|---|---|
| **Sol generation** ||||||
| WLD-050 | Sol content SHALL load and validate: every parent exists; gm > 0, radius > 0, a > 0; exactly one hub per body with nodes; node regimes are legal for the body (no Surface without a landable body; no `Transit` node); overrides reference existing nodes. | The default content loads. A fixture with a missing parent, two hubs on Mars, a `Transit` node and an override to `node.mars.medium` reports exactly those 4 errors (ARC-051). | ARC-050, ARC-051 | M4 | Core |
| WLD-051 | Template values SHALL equal their cited sources. | Golden test: Earth gm = 398600.436, Mars a = 1.52371034 AU and L0 = −4.55343205°, Moon gm = 4902.800, Callisto a = 1,882,700 km, Ceres i = 10.59°, Pluto radius = 1188.3 km (exact), Chiron a = 13.684 AU and `discovered` = 1977, Chariklo a = 15.734 AU and `discovered` = 1997; Chiron and Chariklo each have a path from LEO under the default `time_weight` and `max_transfer_months` (Chariklo's margin is 3 months; P now, M4 with #114). The canonical minor bodies (G-1a) are all present in every world, 34 template bodies in all. Every `bodies.ron` entry with a number traces to a source tag: in its own line's comment, or in the nearest comment-only line above it that carries a tag (a group header, e.g. "Moons of the giant planets: … [JPL-SP]"); the test lists untagged entries and expects none (#118). | ConOps §4, #118 | M4, R | Core |
| WLD-052 | The same seed SHALL give an identical Sol variant, independent of unrelated content. | Two worldgens with seed 42: blake3 of the serialized Sol truth and graph equal. Adding a gen class `gen.test` leaves every other generated body, phase and deposit bit-identical (ARC-034 pattern). | P-1, SYS-002 | M4 | Core |
| WLD-053 | Generated-body counts SHALL follow content. | Over 10⁴ seeds, each class's mean count is within 3 standard errors of E[min(Poisson(λ), max)], and no world exceeds Σ max = 34 (each class max is the 5% Poisson tail, so the truncated mean keeps ≈ 97% of Σ λ (96.6%)). Prototype (2,000 seeds): mean 13.28, max 24. | §4.1 G-3 | P, M4 | Core |
| WLD-054 | Generated moons SHALL be plausible. | 10⁴ seeds: every generated moon has a within [lo, hi] × r_H, a > roche_factor × 2.44 R_p, and \|a − a_j\|/a_j ≥ min_rel_spacing for every other moon of its parent. Zero violations. | §4.1 G-4 | P, M4 | Core |
| WLD-055 | Generated asteroids SHALL be plausible and follow the real populations. | 10⁴ seeds, zero violations of: every NEA lies in its drawn group's definition and has q < 1.3, a < 4.2 AU; vulcanoids have a ∈ [0.08, 0.21] AU and D ≤ 5.7 km; each belt class's bodies lie in its zone (inner [2.1, 2.5], middle [2.5, 2.82], outer [2.82, 3.3] AU) outside every gap band; Hildas have a ∈ [3.7, 4.2], e < 0.3, i ≤ 20°; trojans' mean longitude is within libration_deg of host ± 60°; centaurs have a ∈ [10, 23] AU, q ≥ 5.2 AU, e < 0.48 and D ∈ [20, 250] km; every diameter lies in its class range. Distributions: NEA group shares within 0.02 of content; Jupiter-trojan L4 share within 0.02 of 0.615; belt stony share inside 2.5 AU exceeds that beyond 2.82 AU by ≥ 0.2. | §4.1 G-4 | P, M4 | Core |
| WLD-056 | The graph SHALL stay within the bench size. | For 2,000 seeds: bodies ≤ 68, nodes ≤ 89, directed edges ≤ 1,934. Prototype: sampled max 58 / 79 / 1,502; worst case (every class at max, every body reachable) 68 / 89 / 1,934 [V: computed], so the bound holds by construction. | ARC-090, SYS-008 | P, M4 | Core |
| **Graph and windows** ||||||
| WLD-060 | One `OrbitRegime` enum (Surface, Low, Medium, Synchronous, High, Lagrange, Transit) SHALL serve nodes, positions and the salvo `orbit_regime`; node IDs SHALL follow `node.<body>.<regime>[_<label>]`. | Compile: WS-07's target type uses `OrbitRegime`. Test: Earth's nodes are exactly {surface, low, medium, synchronous, high, lagrange_eml1}; no node has `Transit`. | salvo §8.1 | M4 | Core |
| WLD-061 | Orbit-change edges SHALL be Hohmann (circular) or one periapsis burn (ellipse). | LEO(300 km)→GEO = 3.8926 ± 0.0005 km/s, equal to the closed-form Hohmann value; LEO→HEO equals the single-burn formula within 1e-9. | §4.2 | P, M4 | Core |
| WLD-062 | Heliocentric edges SHALL use Hohmann v∞ with Oberth burns at both ends. | LEO→LMO = 5.681 ± 0.002 km/s (3.590 departure + 2.091 capture); Earth→Mars months = 9. | §4.2 | P, M4 | Core |
| WLD-063 | Moon edges SHALL follow §4.2. | LEO→LLO = 3.928 ± 0.002 km/s (TLI 3.106, LOI 0.821), within 5% of the 4.04 literature value. | §4.2 | P, M4 | Core |
| WLD-064 | Surface edges SHALL use the override or the loss formula. | Earth surface→LEO = 9.4 (override); Moon surface→LLO = 1.862 ± 0.002 (formula), within 2% of 1.87; with an override removed, the edge uses the formula. | §4.2 | P, M4 | Core |
| WLD-065 | Overrides SHALL replace or add edges. | EML1 edges equal the `transfers.ron` values in both directions; an override on a derived edge replaces it, and a `one_way` override leaves the reverse derived. | §4.2 | M4 | Core |
| WLD-066 | `shortest_dv` SHALL match a hand calculation and be deterministic. | Earth surface→Moon surface = 9.4 + 3.106 + 0.821 + 1.862 = 15.190 ± 0.003 km/s via earth.low and moon.low; Earth surface→Mars surface = 15.781 ± 0.003 (descent override 0.7). Results are identical when edge input order is shuffled. | ARC-015 | P, M4 | Core |
| WLD-067 | The planner SHALL weigh time, and aerocapture by capability. | `plan_path(LEO, Ceres)`: w_t = 0 → via jupiter.high (9.706 km/s, 81 months); w_t = 0.02 → direct (10.158, 16). With `cap.aerocapture`, LEO→LMO = 3.740 ± 0.002; without it, 5.681. | §4.2 | P, M4 | Core |
| WLD-068 | Relative inclination above 2° SHALL cost Δv at the cheaper end. | Earth↔Mars (1.85°): no plane-change term. LEO→Pallas ≥ 15 km/s (prototype 16.03). The term equals v_☉·Δi_eff added in quadrature within 1e-9 in a unit test. | §4.2 | P, M4 | Core |
| WLD-069 | The launch-site latitude penalty SHALL apply to Synchronous targets only. | Penalty at 0° = 0 (within 1e-12); 28.5° = 0.363 ± 0.002; 45.9° = 0.804 ± 0.002 km/s; a Surface→Low→Medium plan gets no penalty. | §4.2 | P, M4 | Core |
| WLD-070 | Windows SHALL reproduce the real Earth–Mars cadence. | With template phases, every month in {1960-10, 1962-11, 1964-11, 1969-02, 1971-05, 1973-07, 1975-08} [V: NASA/JPL launch dates; R: 1960-10 and 1973-07] is an open Earth→Mars month, and the optimum lies within ±1.5 months of each. The mean gap between optima = the synodic period 25.62 ± 0.05 months. | §4.3 | P, M4 | Core |
| WLD-071 | The window penalty SHALL be quadratic, and departures SHALL wait outside windows. | Unit: Δv(m) equals the §4.3 formula within 1e-12 in the 3 open months; a mission planned in a closed month departs in the next open month, and its arrival = departure + months. | §4.3 | M4 | Core |
| WLD-072 | Transit time SHALL be ⌈T_H⌉ months; planetocentric legs SHALL finish in the tick. | Earth→Mars 9, Earth→Jupiter 33 months; a LEO→LLO→Moon surface mission launched at tick t has `Arrived` at t. | §4.3 | P, M4 | Core |
| WLD-073 | Windows SHALL be a pure function of truth and tick. | `window(edge, t)` evaluated twice, and after a save/load, returns identical values; no window data is stored in `World`. | P-4, ARC-061 | M4 | Core |
| **Space operations** ||||||
| WLD-093 | Launches SHALL be limited by pads, cadence, stock and the site's `max_class`. | A site with 2 pads × 1/month and 5 vehicles in stock: the 3rd launch order in a month is rejected with an event; after 3 months the stock is 0 and further orders are rejected. A vehicle whose class exceeds the site's `max_class` is rejected (P-08d). | §4.9.1, P-08d | M4 | Core |
| WLD-094 | Missions SHALL be feasible, wait for windows, and draw failures. | On a vehicle whose `payload_leo` equals the spacecraft's mass (no injection), a spacecraft with Δv stock 5.0 ordered to LMO (needs 5.681) is rejected; with 6.0 it launches, departs in an open month and arrives 9 months later, with stock reduced by the path Δv. Injection (v0.9): 15 t on `payload_leo` 120 t at v_e 3.1 gets 6.120 ± 0.001 km/s, so the 5.0 spacecraft arrives at LMO with 5.0 left. With reliability 0.9 per maneuver, the success frequency of a 3-maneuver mission over 10⁴ seeds = 0.729 ± 0.01. | §4.9.2 | M4 | Core |
| WLD-095 | Logistics SHALL follow the mass ratio, and depots SHALL split the path. | Cargo of 1 t to LLO with v_e = 4.4 on the direct path: LEO mass = exp(3.928/4.4)/0.9 within 1e-9 rel; on the path via a stocked depot at EML1, LEO mass = exp(3.77/4.4)/0.9 and the depot loses exp(0.64/4.4) − 1 t of propellant. | §4.9.3, D8 | M4 | Core |
| WLD-096 | Facilities SHALL build, need supply, and be abandoned when unsupplied; extractors SHALL respect first-extractor and `ExtractionRights`. | A template of 20 t completes the tick delivered mass reaches 20 t, with supply_fraction = 1. With 0 deliveries and no ISRU (α = 0.5), supply_fraction is 0.5, 0.25, 0.125, … on ticks 1, 2, 3, …: it is below 0.25 first at tick 3, and the facility is abandoned at tick 8, the 6th consecutive tick below, with an event. An extractor on a volatiles deposit adds 0.9 × the deposit's R2 output (WS-08c) to its depot each month. A second extractor order on a deposit held by another polity's extractor is rejected (OQ-S3); with `ExtractionRights` on it, the order is accepted and the other extractor stops producing (event) (P-08b-D1, DIP-022). | §4.9.4, §4.9.5, P-08b-D1 | M4 | Core |
| WLD-097 | The spacecraft resupply rule SHALL hold, with one writer per block. | A spacecraft at a node with an allied `Resupply` depot (WS-06 `Access`) refills min(reload_per_tick, stock) and the depot loses the same amount within 1e-12. With no `Access` clause, or the depot at another node, nothing moves. WS-11's magazine delta equals WS-08's depot delta. | §4.9.6, salvo §7.2, P-08b-D1 | M4 | Core |
| WLD-098 | Engagement inputs SHALL follow §4.9.8 and the macro tier §4.10. | (a) Two hostile spacecraft at `node.earth.low` form one co-location group; a Transit unit and a crewed spacecraft form none (v0.9, P-07-S1); a ground DA-ASAT battery gets `node.earth.low` in reach and not `node.earth.synchronous` without the tech. (b) Promote then demote a macro polity: assets per regime conserved within 1e-6 (ARC-081). (v0.6: the debris clause merged into WLD-104.) | §4.9.8, §4.10, P-7, SYS-006 | M4 | Core |
| WLD-099 | WS-08b and WS-08c SHALL be deterministic, explainable and within the WS-08 budget. | Two 1,260-tick runs with the same seed and inputs give identical hashes (ARC-060). Every WS-08b and WS-08c `Tracked`/`Lazy` passes the ARC-041 sum check over a 120-tick run. `bench`: WS-08c R2 + WS-08b R5b + R6b median ≤ 2 ms on the reference machine. | SYS-002, SYS-004, SYS-008 | M4 | Core |
| WLD-108 | WS-08b SHALL raise the §3.6 `spc.*` notifications through the WS-02 contract, edge-triggered where §3.6 says so (new v0.7, P-08b-U1). | Fixtures (reusing WLD-096 and WLD-094): a 20 t template completes the tick delivered mass reaches 20 t and raises one `spc.facility_completed` that tick for its owner, none before. With 0 deliveries and no ISRU, `spc.supply_low` is raised once at tick 3 (supply_fraction 0.125, the first value below 0.25; tick 2's 0.25 is not below) and not on ticks 4–8, and `spc.facility_abandoned` once at tick 8. With full supply on tick 4 (s = 0.5625) and none after, s = 0.28125 on tick 5 (no notification) and 0.140625 on tick 6: a second `spc.supply_low` is raised at tick 6 and the facility is not abandoned (`low_ticks` restarted). A 3-maneuver mission whose draws all pass raises `spc.launch` at launch and `spc.mission_arrived` on arrival and no `spc.mission_lost`; one whose launch draw fails raises `spc.mission_lost` and no `spc.launch`; one whose capture draw fails raises `spc.launch`, then `spc.mission_lost` at the capture tick, and never `spc.mission_arrived`. An owner `Abandon` order raises none unless a crew is lost. Every notification has audience `Polity(owner)`, except a world-first `spc.crewed_milestone` (`Public`), and source `"spc"`, and a breakdown link or a same-tick event; no other polity's list holds an Own one; a macro polity raises none. `spc.crew_lost` is `Critical` and stops `advance` with an empty interrupt set (v0.9; fixtures in WLD-111, WLD-112). `notify::KINDS` holds the eight kinds with owner tag `spc` (ARC-027 (a)). | P-08b-U1, P-08b-R2, SYS-012, ARC-027 | M4 | Core |
| **Crewed spaceflight (v0.9, D-19)** ||||||
| WLD-109 | Crewed missions SHALL use the ordinary `Launch` order, need a round-trip plan or a habitat at the destination, and come home. | Lander of 15 t, crew 2, stock 3.0, v_e 3.1, to the Moon's surface (path 5.790, dv_home 2.933 ± 0.003): `payload_leo` 120 t is accepted, `Landing` is recorded, and the spacecraft is back on the ground at its launch site with full stock at the end of the same tick; 60 t is rejected (1.18 left), but accepted with a completed own habitat on that node; 20 t is rejected either way. Without the `lander` flag, all are rejected. A crewed flight to `node.earth.low` with stock 0.1 is accepted. No code names a body: the homeworld is read from `bodies.ron` (grader, ARC-010). | §4.9.2, §4.9.10, SYS-010 | P, M4, R | Core |
| WLD-110 | A habitat SHALL be occupied only by the crew of its owner's docked spacecraft, and supply need SHALL count the docked crew. | Station template (20 t, crew 3): need 0.1 t/month empty; 0.4 with a docked crew of 3; 0.4 with a crew of 5; unchanged by another polity's crewed spacecraft or an uncrewed one. Two such stations at one node with a docked crew of 4 hold 3 and 1. A crewed spacecraft waiting at the node for a departure window is not docked. No facility stores crew (grader). | §4.9.4, §4.9.10 | M4, R | Core |
| WLD-111 | `CrewedMilestone` SHALL be emitted once per polity and kind, with world-firsts marked. | A reaches `Orbit` at tick 10 and B at 12: A's event has `world_first` true and its notification is `Public`; B's is false and Own; A's second flight emits nothing. A and B landing in the same tick are both world-first. A habitat completed under a docked crew and a crew arriving at a completed habitat each give `Station` (off-surface) or `Base` (surface) that tick; a habitat on the homeworld's surface gives neither. `crewed_first` returns the same ticks after save and load. | §4.9.10, P-04-R12, P-06-R6, SYS-010 | M4 | Core |
| WLD-112 | Crew loss SHALL be reported for a lost crewed mission and for a crew that cannot return. | A crewed mission whose landing draw fails emits `CrewLost { cause: Mission }` with the design's crew and raises `spc.mission_lost` and `spc.crew_lost`; its unit is in `space.lost_units` that tick only and has no position. An uncrewed loss lists the unit and emits no `CrewLost`. An unsupplied Moon base (WLD-096 timing) with a docked spacecraft at stock 0 is abandoned at tick 8 with one `CrewLost { cause: Stranded }`; at stock 3.0 the spacecraft goes home and nothing is lost; with a second completed own habitat at the node it stays. An `Abandon` order gives the same outcomes. | §4.9.10, P-11-S2 | M4 | Core |
| **Facility damage, debris and lift (Full; annex)** ||||||
| WLD-100 | `facility_view` SHOULD be pure and follow annex §4.9.9. | A 10 t facility at s = 1 → `staying_power` = 2.0; a 40 t one → 2·√4 = 4.0 (1e-12); `mass_t` = mass_full·s; `orbit_regime` = the node's regime; `target_class` = `facility`; `layers` empty. Two calls on one world return equal views, and the signature takes `&World` (compile check). A facility under construction is not a target. | P-08-C1, CBT-052 | M4 | Full |
| WLD-101 | Facility results SHOULD apply in record order, through one R6b input path. | A facility at s = 1 with records d_damage 0.3 then 0.5 → s = 0.2 (1e-12); a third record of 0.2 → destroyed (removed, event). A record after destruction is ignored, and s never goes below 0. The `strength` breakdown has a `combat` term = Σ d_damage (ARC-041 sum check). Grader grep: `wld::space_losses` reads only `engagements` and `space.hazards`. | §4.9.9, ARC-024 | M4, R | Full |
| WLD-102 | Partial damage SHOULD scale functions, and destruction SHOULD release state. | At supply_fraction = 1: Extract rate_t 500 at s = 0.6 → 300 t/month; metals rate_t 2,000 at s = 1 → 0.002 Mt-eq/month (`t_per_unit` 1e6). Depot capacity 100 t with stock 90 t at s = 0.6 → stock 60 t, with 30 t lost in the event. Habitat capacity 6 at s = 0.5 → 3; docked crew above it draws no supply and none is lost (v0.9). `Resupply` refill = s × min(reload_per_tick, stock). Supply need is unchanged by damage. A destroyed extractor leaves `space.facilities`, so its deposit has no `owner` from the next WS-08c R2; it loses its stock, its docked crew follows §4.9.10, and a cargo mission bound for it ends `Lost`. | §4.9.9, OQ-S3 | M4 | Full |
| WLD-103 | Repair SHOULD follow annex §4.9.9 and run in R6b after damage. | s = 0.5, supply_fraction = 1: after 3 undamaged ticks s = 0.56 (1e-12); supply_fraction = 0 → 0.5; a facility damaged in tick t's R6b gets no repair in tick t and repairs again from tick t + 1; s never exceeds 1. The `repair` term sums with the others (ARC-041). | §4.9.9 | M4 | Full |
| WLD-104 | Debris SHOULD follow annex §4.9.7. | D_Low = 10 with record debris [(low, 5), (low, 3)] and k_debris = 0.2 → D(t+1) = 10·e^(−1/240) + 1.6 = 11.55842 (1e-5). A node with no entries only decays; the Medium node's value is unchanged by Low entries; a `Surface` node has β = 0. Over 10⁴ draws at β·D = 0.1 the hazard frequency = 1 − e^(−0.1) ± 0.01 With no kills, D in Low halves in 240·ln 2 months (merged from WLD-098(b), v0.6). | §4.9.7 | M4 | Full |
| WLD-105 | Hazards SHOULD hit units and facilities, and debris kills SHOULD feed debris. | A unit (s = 1, staying power 2, mass 5 t) at a node with β·D = 0.1: a hit writes `HazardRecord` ds = 0.5, mass_t = 5, and D(t+1) rises by 0.2·5·0.5 = 0.5. A facility (S_f = 4) hit loses ds = 0.25. A Transit unit and a facility at a `Surface` node draw nothing. The same seed gives identical hazards (ARC-060). | §4.9.7 | M4 | Full |
| WLD-106 | The skyhook lift SHOULD follow annex §4.9.1. | Without `cap.skyhook`, `Launch { vehicle: None }` is rejected. With it, a site at 28.5° is rejected; at 0° with 2 pads (capacity 80 t/month) four 20 t orders are accepted and a fifth rejected (events); a 25 t order is rejected (`max_order_t` 20). A lift uses no vehicle stock and no pad slot, and the payload is at `node.earth.low` in the same tick. Cost: designs with (`unit_cost_ref`, `payload_leo`) = (200, 20) and (300, 20) give c_LEO = 10, so a 20 t lift costs 0.1 × 20 × 10 = 20 (1e-12); with no vehicle design, rejected. Loss frequency over 10⁵ seeds = 0.001 ± 0.0003; a failed lift loses the payload, still charges 20, still uses 20 t of capacity, and raises an event. | §4.9.1, P-08c | M4 | Full |

WLD-059 is reserved.

**Tier notes (v0.6).** First-pass tiers confirmed. WLD-055 stays Core: the class rules are the generator, so a Full tier would save no code. WLD-095 stays Core: a depot is the same mass-ratio formula from a second propellant source, and WLD-097's resupply needs depot stock. WLD-097 stays Core because WS-11 accepted P-11c as Core shape and the rule is one pure function. WLD-098 lost its debris clause to WLD-104 (merge, README rule 6). WLD-100–106 are Full with the §4.9 Core defaults (rule 2); WS-07 CBT-052 is Core for Earth bases only.

**Tier note (v0.7).** WLD-108 is Core: ARC-027 requires every warning band to map to a registered kind, and WS-08c's WLD-107 sets the precedent. Core 29 · Full 7.

**Tier note (v0.9).** WLD-109–112 are Core under D-19 (ConOps §3). The G2 landing band fails without WLD-109 (a flight that can land) and WLD-111 (what the band and WS-06's ladder read); the ladder's station and base rungs need WLD-110; crew loss (WLD-112) is Core scope in ConOps §3. Core 33 · Full 7.

## 6. Content/data

| File | Schema (`deny_unknown_fields`) | Draft entries |
|---|---|---|
| `maps/sol/bodies.ron` | `Body { id, name, parent: Option, class: Star\|Planet\|DwarfPlanet\|Moon\|Asteroid, gm, radius_km, orbit: Option<Orbit { a: Au(f64)\|Km(f64), inc_deg, mean_lon: Option<(f64, f64)> }>, composition: Rocky\|Icy\|Gas\|Carbonaceous\|Stony\|Metallic, atmosphere: Airless\|Thin\|Thick, aerocapture: bool = false, homeworld: bool = false, discovered: Option<i32> = None, nodes: [Node { regime, alt_km = 0, apo_alt_km: Option, hub = false, label: Option, ascent_dv: Option, descent_dv: Option }] }` | 34 bodies, 55 nodes |
| `maps/sol/transfers.ron` | `Edge { from, to, dv, months, source, one_way = false }` | 3 (EML1) |
| `maps/sol/gen_rules.ron` | `GenRules { classes: [GenClass { id, max, count_mean, parent, class, orbit: Belt { a_au, gaps_au, ecc_rayleigh, ecc_max?, inc_max_deg? } \| NeoGroups([(group, share)]) \| Trojan { of, l4_share, libration_deg } \| Moon { hill_fraction, roche_factor, min_rel_spacing }, inc_rayleigh_deg, diameter_km, size_slope, composition: Fixed([(Composition, w)]) \| Gradient { a_au, stony, metallic } }], densities_g_cm3 }` | 12 classes, Σ max 34 |
| `core/space/facilities.ron` | `FacilityTemplate { id, name, regimes: [OrbitRegime], mass_t, crew /* = its Habitat crew; 0 without one (v0.9) */, upkeep_frac, functions: [Habitat { crew } \| Extract { kind, rate_t } \| Depot { capacity_t } \| Resupply \| Sensor { survey_class }] }` | 5, of which 2 habitats: `fac.station_crewed` (orbital, 20 t, crew 3; Salyut 1 was 18.4 t, Skylab 76.5 t, both crew 3 [V, secondary]) and `fac.outpost` (surface, 30 t, crew 4 [D]) |
| `core/space/reach.ron` | `ReachRule { munition_class, rule: SameNode\|SurfaceToOrbit { body, max_regime }\|Adjacent { max_dv } }`; `munition_class` must name a WS-07 `munition_classes.ron` row (checked once that file exists); regime order Low < Medium < Synchronous < High < Lagrange | 4 [D] |
| `core/space/params.ron` | `SpaceParams { graph: GraphParams { loss_atm: { airless, thin, thick }, descent_aero_frac, aerocapture_trim_dv, plane_free_deg, max_transfer_months, time_weight }, windows: WindowParams { half_width_months, penalty_k }, logistics: LogisticsParams { f_tug, propellant_per_water }, facilities: FacilityParams { supply_t_per_crew, supply_ema_alpha, abandon_below, abandon_months, repair_per_month, stay_s0, stay_m0_t, stay_exp, signature }, debris: DebrisParams { k_debris, by_regime: [DebrisRegime { regime, tau_months, beta }] }, lift: LiftParams { capability, max_site_lat_deg, t_per_pad_month, max_order_t, cost_vs_vehicle, reliability } }` | 1 |

Resource files are WS-08c §6. All §4 defaults live in content (`params.ron` for those with no file of their own); the code holds formulas only (ARC-010). `prototypes/ws08b-sol/schema.py` checks every file above and WS-08c's against these schemas (required and optional fields, no unknown fields) and the cross-references M4d ports: reach bodies exist, Extract kinds have `t_per_unit`, `by_regime` covers every regime but Transit, Habitat crew ≤ template crew. Current result: 10 files (6 here, 4 in WS-08c §6 plus `resources.ron`), 0 errors.

**Core content:** all of `bodies.ron`, `transfers.ron`, `gen_rules.ron`, `facilities.ron` and `reach.ron`; in `params.ron` the `lift` block and `debris` values are read only by Full behavior.

### 6.1 Schema freeze (v0.5)

For M4d (POAM #45): **field names, types, enum variants and required/optional status are frozen** at v0.5. Adding or renaming a field needs a spec version bump and a re-port. Values are tuned freely without a schema change. Optional fields (`= default` in the table) are `#[serde(default)]`; every other field is required (`deny_unknown_fields`). Values that still wait on a calibration:

| File and fields | Status | Waits on |
|---|---|---|
| `params.ron`: facilities.repair_per_month, stay_*, debris.k_debris and beta, lift.t_per_pad_month (Full) | provisional | M2(f) C-series (WS-11 staying-power scale), the first space-war scenario, WS-05's skyhook line |
| `facilities.ron`: mass_t, crew, rate_t, capacity_t | provisional | first outpost and depot scenarios (M6) |
| `reach.ron`: munition_class names, max_dv | provisional | WS-07 `munition_classes.ron` |
| `bodies.ron`, `transfers.ron`, `gen_rules.ron`; `params.ron` graph, windows, logistics | final | cited or settled by `sol.py` |

## 7. Verification

### 7.1 Prototype results (`python prototypes/ws08b-sol/sol.py`, 2026-12-24) [V: computed]

| Check | Result |
|---|---|
| Template graph | 34 bodies, 55 nodes, 306 directed edges |
| LEO→GEO | 3.8926 (equals the hand Hohmann value) |
| LEO→LLO / Moon surface→LLO | 3.928 (TLI 3.106 + LOI 0.821) / 1.862 |
| Earth surface→Moon surface | 15.190 |
| LEO→LMO | 5.681 (3.590 + 2.091); Earth–Mars T_H 8.51 months, synodic 25.62 |
| LEO→Ceres | direct 10.158 / 16 mo; via Jupiter 9.706 / 81 mo |
| Latitude penalty (0, 5.2, 28.5, 45.9, 62.9°) | 0, 0.014, 0.363, 0.804, 1.278 |
| Mars windows vs. 7 launches 1960–75 | all inside open months; max offset 1.36 months (Mars 1960A) |
| 2,000 seeds | generated mean 13.28, max 24 (12 classes, Σ max 34); 6.99 of 12 classes present per world; 0 violations; max 58 bodies, 79 nodes, 1,502 edges; NEA groups 40.2/55.0/3.5/1.3%; Jupiter-trojan L4 share 0.609; belt stony share 0.64 (inner) vs. 0.30 (outer) |
| Worst-case graph (every class at max, all reachable) | 68 bodies, 89 nodes, 1,934 edges; Python Dijkstra ≈ 1–2 ms/query (varies run to run) (spec figure ≈ 19 µs [D]); the graph is static `Truth` and generated bodies are Surface-only, so the snapshot is unchanged |
| Canonical late-discovered | LEO→Chiron 9.50 km/s, 208 months; LEO→Chariklo 9.87 km/s, 237 months (3 inside the cap); Charon isolated; WLD-051 guard passes: both reachable at `time_weight` 0.02, `max_transfer_months` 240 |
| Centaurs | 2,274 over 2,000 seeds, a ≤ 23.00 AU: 0 unreachable from LEO; 0 plausibility violations |
| Resource candidates | Earth tags 82; real off-Earth 32 (P-08c-S1 applied); generated ≤ 68; bound 100 = `max_candidates` 100 (no headroom); deposits ≤ 182; subjects ≤ 282 (≈ 1.24 MB at the bound) |
| Crewed Moon landing (v0.9) | LEO→surface 5.790, home 2.933 (Earth arrival 3.106 → 0.15 trim). Apollo LM (15.2 t, 4.69 km/s [V, secondary]): cannot land without injection; at v_e 3.1 it needs `payload_leo` ≥ 24 t one-way, ≥ 62 t round trip (31 and 79 t as a single stage). Saturn IB lifts ≈ 21 t [V, secondary] and Saturn V 129 t [V] |
| Landing targets (v0.9) | cheapest template bodies by `plan_path` cost: Moon 5.79, Mars 6.56, Eros 7.01; a generated near-Earth asteroid is cheaper than the Moon in ≈ 41% of 500 worlds, once discovered (one-off run, not printed by `sol.py`) |
| Canonical | Pluto–Charon edges internal only (isolated); LEO→a sample Jupiter trojan 11.97 km/s, 33 months |
| Schema (`python prototypes/ws08b-sol/schema.py`) | 12 files, 0 errors; a fixture with an unknown field and an off-Earth kind without `t_per_unit` reports exactly those 2 |
| Fixtures (computed) | staying power 10 t → 2.0, 40 t → 4.0; D = 10·e^(−1/240) + 0.2 × 8 = 11.55842 (WLD-104) |

`sol.py` reads its graph and window constants from `params.ron`, so the content file is the single source (results unchanged). The prototype uses PCG64; the Rust port must match the formulas exactly and the distributions statistically (the same convention as WS-03's M2(a)). The window check uses circular orbits (G-6), so the real 1–1.4-month offsets come from eccentricity and from launch periods that spread across several weeks.

### 7.2 M2(d)

The rent-hook and price-block plan moved to WS-08c §7.2.

### 7.3 M4

Tests named `wld_0NN_*` in `sim-core`, one or more per requirement (POAM #114). The test setting (WS-02 §6) needs ≥ 1 moon and 1 small body for WLD-063/066; proposed in P-02f.

## 8. Edits to other documents (proposals to other specs)

**v0.9 status (2026-12-24).** Inbound: P-08b-R2 applied with changes, P-08b-K1 and P-08b-V1 applied; none open. Outbound: every row below is answered except **P-08c-S2** and **P-08c-S3** (WS-08c) and the new **P-02-S5**, **P-05-S3**, **P-07-S1** and **P-11-S2**. The resource rows (P-03a–k, P-04a–e, P-05b, P-08a1/2 and the resource clauses of P-06a) concern WS-08c since the v0.6 split; their ledger rows keep From = WS-08b, and their references to §4.4–§4.8 point to WS-08c. Earlier inbound rows (P-08d, P-08b, P-08b-A1, P-08b-D1, P-08b-R1, P-08-C1, P-08c, P-08b-U1, P-08b-T1, P-08b-K2) are all applied; see the change notes and the ledger.

| ID | Document | Edit | Why |
|---|---|---|---|
| P-02a | WS-02 §3.2 | **Applied (WS-02 v1.2).** `sol: Graph<Body, Transfer>` → `sol: Sol { bodies, graph: Graph<SolNode, Transfer> }`; add `NodeId` | Nodes are (body, regime), not bodies (D1) |
| P-02b | WS-02 §3.2 | **Applied (WS-02 v1.2).** `World` gains `resources: ResourceState` and `space: SpaceState` (world-level, WS-08 writer) | D6 |
| P-02c | WS-02 §3.3 | **Applied (WS-02 v1.2).** R2 adds WS-08 `resources`; R5b and R6b add WS-08 `space`; R6 drops "space ops (WS-08)". Budget row unchanged | Combat sees this tick's positions (D6) |
| P-02d | WS-02 §3.5 | **Applied (WS-02 v1.2).** `Owner` gains `Deposit(DepositId)`, `Facility(FacilityId)`, `Node(NodeId)` | §4.11 |
| P-02e | WS-02 §3.2 / ADR-0008 | **Applied (WS-02 v1.2).** State that `Observation.value` is in natural units and `noise_sigma` is on the belief's scale | §4.8 relies on it |
| P-02f | WS-02 §6 | **Applied (WS-02 v1.2).** Add the §3.1 content files; the test setting's 4 bodies include a moon and a small body | WLD-063/066 |
| P-02g | WS-02 §3.8 | **Applied (WS-02 v1.2).** Optional `Aggregates.orbital_assets` (Tracked) | Cross-tier comparison of space presence (§4.10) |
| P-03a | WS-03 §3.1 | **Applied (WS-03 v0.4).** Y_ext gains an additive rent term ρ_i with per-kind breakdown terms | D4 |
| P-03b | WS-03 §3.5, §5 | **Applied (WS-03 v0.4).** `TaxKind resource_royalty` with base `ResourceRent`; SOE take uses `state_ownership` of agriculture & extraction | §4.6 split |
| P-03c | WS-03 §3.6 | **Applied (WS-03 v0.4).** Revenue lines: royalty, SOE resource take; spending lines `resource_development` (capex) and `exploration` (surveys) | §3.4, §4.6 |
| P-03d | WS-03 §3.6, §2.2 | **Applied (WS-03 v0.4).** Diverted resource rents are added to the corruption-rents amount exported to WS-04, never to key income | Rentier channel, no double count |
| P-03e | WS-03 §3.10, §3.4 | **Applied (WS-03 v0.4).** Commodity net positions n·p enter NX and FX reserves; the import-price term weights commodity prices by their import share | §4.7 |
| P-03f | WS-03 §3.3 | **Applied (WS-03 v0.4), with a change:** `f_g` stays a WS-03 draw with no direct loading; a separate non-commodity world factor `f_w` loads λ_w = 0.3 (ρ_gw = 0.3 with `f_g`), tuned in M2(d) | Avoids double counting (OQ-S2) |
| P-03g | WS-03 §3.13 | **Applied (WS-03 v0.4).** The macro ln y equation applies to non-resource output; y = y_nr + rent; pb includes the state's take | Macro rents |
| P-03h | WS-03 §6.1, §6.2 | **Applied (WS-03 v0.4).** Exporter archetype D rows; S11 via p_k; new S22 (1986 price collapse: exporter deficit widens ≥ 3 pp of GDP within 2 years in ≥ 70% of runs) and S23 (discovery windfall) | WLD-085, WLD-089 |
| P-03i | WS-03 §2.3 | **Applied (WS-03 v0.4).** Inputs table gains the WS-08 row (`ResourceIncome`, `V_res`, net positions, capex) | Interface completeness |
| P-03j | WS-03 §3.5 | **Applied (WS-03 v0.4).** Add WS-08b's `V_res` to W_hh as an equity line, held through the groups' equity shares e_g, with ΔV_res in Gain_g and the private rent flow in the panel's capital income for agriculture & extraction equity holders; φ_off applies. Decided: separate line; it earns its payout, not r_E, and its revaluation, not Δln q_E, enters Gain_g (WS-03 ECO-152) | §4.6; private rents reach the v0.3 wealth model |
| P-03k | WS-03 §3.5 | **Applied (WS-03 v0.4).** `resource_royalty` is a firm-level tax on the rent base, outside the per-household panel (like the SOE line); the monthly discretion band (WS-04 GOV-066) applies to it like any tax | v0.3 taxes are per household |
| P-04a | WS-04 §6.4, `policy_map.ron` | **Applied (WS-04 v0.4).** Three rows (GOV-021): royalty rate (tax) → `incidence`, Economy +● (a higher state take is the cooperative pole, like state ownership); `resource_development` line → `incidence`, Economy +●; `exploration` line → channel `none`, Economy +● (WS-04's change: survey payoffs already reach factions through rents and royalty, so a public-good channel would count them twice). Missions, launches and facilities add no instrument: they are paid from the existing space-program line (Space +●●●) | GOV-021 validation |
| P-04b | WS-04 §4.4 | **Applied (WS-04 v0.4).** The private-goods breakdown labels the resource-diversion part of Rents separately | Legibility (P-3) |
| P-04c | WS-04 §6.2 | **Applied (WS-04 v0.4).** Industrialists' membership includes Capital keys of agriculture & extraction (WS-04's refinement: those owners split between Landowners and Industrialists by `extraction_share`, fed by WLD-058) | Resource owners, P-8 |
| P-04d | WS-04 §3.4 | **Applied (WS-04 v0.4).** `gate_orders` also covers WS-08b's `Survey` and `DevelopDeposit`: constitutional (ethics-box) limits only, PC cost 0 by default; WS-08b checks ownership, capability and funds | One gate (GOV-064) |
| P-04e | WS-04 §7, OQ-G8 | **Applied (WS-04 v0.4).** OQ-G8 asked to revisit the Space axis when WS-08b adds resources. WS-08b's answer: keep **earthbound / expansionist**. WS-08b adds rents but no environment state, so an extraction/ecocentric axis would still have nothing to act on. Resource politics already reaches factions through incidence (rents, royalty), Spoils (diverted rents) and wealth clout (V_res). Revisit with a future environment model | Closes the revisit |
| P-05a | WS-05 | **Applied (WS-05 v0.5 §3.7).** Capability flags (`cap.offshore`, `cap.arctic`, `cap.observatory` tiers, `cap.orbital_spectrometry`, `cap.lander`, `cap.aerocapture`, `cap.isru`); propulsion v_e by tech; launch-vehicle and spacecraft design stats (payload to LEO, reliability, Δv capacity, dry mass, survey sensor class); deliveries to sites | §4.9; WS-08c §4.8 |
| P-05b | WS-05 / WS-11 | **Applied (WS-05 v0.5 §3.7; WS-11 §4.11.1).** Use the fissile self-sufficiency index as a nuclear-program cost multiplier (now WS-08c §4.6) | NuclearFeed mechanic |
| P-06a | WS-06 | **Applied, with modifications (WS-06 v0.2).** Treaty clauses: survey access, facility access (allied resupply), off-Earth extraction rights; discovery publication. No space intel model (launches and facilities are public) | §4.9; WS-08c §4.8 |
| P-07a | WS-07 | **Closed (WS-07 v1.0).** The engagement generator uses `space.positions`, the co-location rule, `reach.ron` and adjacency Δv; Transit is never engaged; maneuver spends Δv stock; kills and facility losses report `(node, mass_t)` in `debris`; space facilities are `facility` targets with `orbit_regime` | §4.9.8, salvo F-3, G-7 |
| P-11a | WS-11 | **Applied (WS-11 v0.4 §3.9).** Launch sites expose pads, cadence, max vehicle class and latitude; ground stations | §4.9.1 |
| P-11b | WS-11 | **Applied (WS-11 v0.4 §3.9).** A spacecraft's position and Δv stock are WS-08 state; WS-11 owns the rest of the unit; a delivered spacecraft sits at its launch site | D6 |
| P-11c | WS-11 | **Applied (WS-11 v0.4 §3.9).** Spacecraft `reload: at_depot` per §4.9.6, through the shared `resupply_flows` | Salvo §7.2 |
| P-11d | WS-11 | **Applied (WS-11 v0.4 §3.9).** Macro promotion creates stub constellations conserving `MacroSpace.assets`; R6b applies `space.hazards` like engagement losses | §4.9.7, §4.10 |
| P-11e | WS-11 | **Applied (WS-11 v0.5 §3.5; hazards Full).** Expose `staying_power` (as well as `mass_t`, P-11-C1) in `combat_view`, so a debris hazard hit is ds = min(s, 1/staying_power) (§4.9.7, WLD-105). New in v0.5. | §4.9.7 |
| P-08a1 | WS-08a §3.2, WLD-047 | **Applied (WS-08a v0.3).** `resource_tags`: "WS-03 vocabulary" → "WS-08b vocabulary (WS-08b §4.4)". If OQ-S1 is accepted, remove the reserved field in favor of `maps/earth/resources.ron` | The vocabulary lives here |
| P-08a2 | WS-08a content | **Applied (WS-08a v0.3).** Add `settings/date/deposit_start.ron` (1955 development levels of known deposits). WS-08a commits it with the WLD-035 header and reviews values against canon (e.g. Khuzestan after the 1951–53 crisis; Absheron mature); new WS-08a WLD-017 validates it | OQ-S5 |
| P-SAL | salvo note §8.1, §7.2, §11 | **Applied (salvo note v0.5).** `orbit_regime` = WS-08b `OrbitRegime`; spacecraft refill = WS-08b §4.9.6; G-7 closed by §4.9.7–4.9.8 | Shared vocabulary |
| P-CON | ConOps §6 space row | **Applied (ConOps v0.6).** "Hohmann Δv graph over orbit-regime nodes, synodic windows, world commodity prices and resource rents (WS-03 hook), prospecting (P-2), outposts and stations" | Reflects D1, D4, D9 |
| P-02-S1 | WS-02 §3.2, §3.3, §3.4, §5, §6 | **Applied (WS-02 v1.6).** New in v0.6 (split). `resources` is written by WS-08c (R1 order fields, R2) and `space` by WS-08b (R1, R5b, R6b); subject range `wld.deposits` and the `resources` snapshot and belief rows cite WS-08c; `DepositId` is WS-08c's; `TAGS`: `("wld", "WS-08c")`, `("spc", "WS-08b")`; the §6 resource content list cites WS-08c §3.1. No type change; `ResourceState` gains the sketch fields `surveys` and `body_discoveries` (WS-08c §3.2) | D-18(c) |
| P-03-S1 | WS-03 | **Applied (WS-03 v0.8).** New in v0.6. References to WS-08b's resource model (§4.4–§4.8, WLD-058, WLD-089, `ResourceIncome`, `V_res`, net positions, capex) read WS-08c, same sections and IDs. Text only | D-18(c) |
| P-04-S1 | WS-04 | **Applied (WS-04 v0.6).** New in v0.6. Resource references (diverted rents, `extraction_share` source, OQ-G8 note) read WS-08c. Text only | D-18(c) |
| P-05-S1 | WS-05 §3.7, §8 | **Applied (WS-05 v0.6).** New in v0.6. The resource capability flags (`cap.offshore`, `cap.arctic`, `cap.observatory.*`, `cap.orbital_spectrometry`) and the fissile index are WS-08c's interface; the subject-range order names WS-08c deposits. Text only | D-18(c) |
| P-06-S1 | WS-06 §3.4, §4.9.4, §4.7.5 | **Applied (WS-06 v0.4).** New in v0.6. `extraction_rights` and `SurveyAccess` consumers are WS-08c (and WS-08b for extractors); the believed-NPV function is WS-08c `deposit_npv` (WS-08c §3.6); the `"spc"` policy is hosted by WS-08b and calls WS-08c's resource rule. Text only | D-18(c), P-08b-D1 |
| P-08a-S1 | WS-08a §3.2, WLD-017, WLD-047 | **Applied (WS-08a v0.5).** New in v0.6. The resource layer, deposit IDs and `deposit_start.ron` values cite WS-08c (§3.1, §4.4). Text only | D-18(c) |
| P-11-S1 | WS-11 §3.9, §4.11 | **Applied (WS-11 v0.5).** New in v0.6. The fissile index cites WS-08c §4.6 (P-05b). Text only | D-18(c) |
| P-CON-S1 | ConOps §3 space map row | **Applied (ConOps v0.7 §3).** New in v0.6. Move "prospecting" from the space map row's Core column to the resources row (WS-08c); the space row keeps launches, outposts and the Δv graph | D-18(c) |
| P-02-S2 | WS-02 §3.3, §3.4 (notifications) | **Applied (WS-02 v1.6).** New in v0.7. Register the six `spc.*` kinds of §3.6 in `notify::KINDS` with owner tag `spc` (none Critical, all Core): `spc.launch`, `spc.mission_arrived`, `spc.facility_completed` (Info); `spc.mission_lost`, `spc.supply_low`, `spc.facility_abandoned` (Warning); suggested interrupts ● on the three Warnings | P-08b-U1, SYS-012, ARC-027 |
| P-05-S2 | WS-05 §3.7 (flag list), §6.3 (flag table) | **Applied (WS-05 v0.8).** New in v0.7. Text only: `cap.isru` has no Core reader (no WS-08b Core row gates on it; the Extract and ISRU mechanics of §4.9.4 need no capability flag), and `cap.lander` is read by WS-08c's `survey.in_situ`, not WS-08b. WS-08b's Core rows read only `cap.aerocapture` (WLD-067). The flags stay granted, no content or RND-059 change | P-08b-T1 |
| P-08b-K2 | WS-08b §4.1, WLD-051/053/055/056 | **Applied (v0.8), with changes:** centaur rule in G-4; Σ max 34 after the belt split and OQ-S10 (row: 20); bounds 68 bodies / 89 nodes / 1,934 edges (row: 52 / 72 / 940); Chiron and Chariklo canonical (d accepted); Jupiter-family comets (e) and Hungarias (f) dropped; Psyche sources in §10 | WS-08c §8.3, Sean 2026-12-10 |
| P-02-S3 | WS-02 ARC-090, §5 memory table (`wld.deposits`) | **Applied (WS-02 v1.7).** New in v0.8. ARC-090: "Sol node graph (≤ 70 nodes, ≤ 129 deposits)" becomes bodies ≤ 68, nodes ≤ 89, directed edges ≤ 1,934, deposits ≤ 182 (the v0.7 "≤ 70 nodes" was already below the 72 measured). §5: `wld.deposits` at the belief bound, 282 subjects × 55 polities × 80 B ≈ 1.24 MB (amended 2026-12-10 for the belt split and OQ-S10; was 1.17, then 1.21); this supersedes P-02-K2's 0.98 MB and 1.11 MB figures. The extra ≈ 0.26 MB comes out of the 1.4 MB unassigned belief reserve. The Space map snapshot is unchanged | P-08b-K2, WLD-056, Sean 2026-12-10 |
| P-08c-S1 | WS-08c §4.4, §4.12, WLD-057, WLD-078/079; `body_deposits.ron` | **Applied in this PR (WS-08c v0.4, Sean 2026-12-10).** `max_candidates` 85 → 100; `by_body` `res.volatiles` rules for `body.chiron` and `body.chariklo` (p_exists 1.0, median 5000, sigma_ln 0.5, cost_ratio 2.0, as Rhea and Iapetus) [D], n_body 30 → 32; WLD-057's tick-0 list excludes Charon, Chiron and Chariklo; bounds: candidates ≤ 32 + 2 × 34 = 100, subjects ≤ 282, deposits ≤ 182 | P-08b-K2, Sean 2026-12-10 |
| P-08c-S2 | WS-08c §4.4 (reserve calibration), `body_deposits.ron` `composition_scale` | New in v0.8; **amended 2026-12-10 from non-binding to binding before `res.pgm` pricing reaches gameplay.** Generated reserves scale as median × D³: a 60 km metallic belt body gets 0.1 × 60³ = 21,600 kt of noble metals against Psyche's `by_body` median of 20 kt [V: computed from `body_deposits.ron`] and world mine output of ≈ 250 t/yr (1985) [V: USGS, as cited in WS-08c v0.3]; a 210 km centaur gets 2.0 × 210³ ≈ 1.85e7 Mt of volatiles against 5,000 proposed for Chiron (P-08c-S1). (1) Add a consistency test: apply each `by_composition` rule at a real body's diameter and composition (Psyche, Ceres, Vesta, Chiron, …) and require the result within one order of magnitude of that body's `by_body` median. (2) Suggested law [D]: volume scaling up to D_c ≈ 10 km, surface-area scaling (∝ D²) above it, since extractable reserves are near-surface | P-08b-K2 calibration check; PR #100 review |
| P-08c-S3 | WS-08c §4.8 (telescopic survey), `surveys.ron` | New in v0.8. `survey.telescopic` has no detection size threshold, so any class is found at the same rate. Add a 50% detection diameter D50 per class and observatory tier, distance-aware: reflected flux ∝ D² / (r² Δ²) at equal albedo and phase. At opposition a body at r = 15 AU is (15·14)² / (2.7·1.7)² ≈ 2,100× fainter than the same body at r = 2.7 AU; a 210 km centaur against a 30 km belt body is ≈ 43× fainter, the review's ≈ 50× [V: computed; the size pairing is [D]]. Calibrate so that Chiron (210 km, found 1977) and Chariklo (1997) are unlikely to be found much earlier at tier 1 [D] | PR #100 review; G-1a timeline |
| P-02-S4 | WS-02 §5 memory table (`wld.deposits`), non-binding | **Rejected (WS-02 v1.7 §9.1: headroom is ample; reopen if the 6-HF `World` exceeds 12 MB).** New in v0.8. Size off-Earth belief storage for the 6 high-fidelity polities, not 55: macro polities issue no `Survey` (WS-08c §4.8.1). At the P-02-S3 bound: off-Earth 200 subjects × 49 polities × 80 B ≈ 0.78 MB saved, so `wld.deposits` ≈ 1.24 → 0.46 MB [V: computed from the subject formula]. Bodies published to everyone (G-1a) then need one public belief record rather than one per macro polity [D] | WS-08c §4.8.1; P-02-S3 |
| P-08b-R2 | WS-08b §3.2–3.6, §4.9.2, §4.9.4, §4.9.10, §6 | **Applied (v0.9), with changes** (change notes): injection, coming home, return test by Δv, public events, shared world-firsts | D-19 |
| P-08b-K1 | WS-08b §4.9.4 | **Applied (v0.9), text** | WS-08c §8.3 |
| P-08b-V1 | WS-08b §3.2, §4.9.1 | **Applied (v0.9), text:** event `SpaceLaunch` with the requested fields | WS-10 §8.2 |
| P-02-S5 | WS-02 §3.3 (kind index, events), §3.2 | New in v0.9. Register `spc.crew_lost` (Critical, Own, no `deadline`) and `spc.crewed_milestone` (Info; `Public` if world-first, else Own), both Core, tag `spc`: the `spc` row goes 6 → 8 kinds. Add WS-08b's events `SpaceLaunch`, `CrewedMilestone`, `CrewLost` to the event list (payloads in §3.2). `SpaceState` gains `crewed_firsts` and `lost_units`, and `SpacePos` gains `crew` (≈ 4 kB at the bound [D]) | P-08b-R2, P-08b-V1 |
| P-05-S3 | WS-05 §3.6 (`flags`), §6.3; with P-05-R8 | New in v0.9. (a) `hull.sc.lander` grants a design flag `lander`. (b) One unit flies the whole trip, so both crewed hulls need `comp.sat.heatshield`. (c) Size the lander for a stock ≥ 3.0 km/s: it must keep 2.93 on the Moon to get home. (d) A round trip at ≈ 15 t needs `payload_leo` ≥ ≈ 62–79 t, so a mature `hull.lv.heavy` design should reach ≥ 80 t (Saturn V: 129 t [V]) | WLD-109, SYS-010 |
| P-07-S1 | WS-07 §4.2.2, §4.8, CBT-021 | New in v0.9, text. In Core a spacecraft with `SpacePos.crew` > 0 is never engaged, like one in Transit; crewed targets are Full. Otherwise a combat kill would bypass `CrewLost` | WLD-098, D-19 |
| P-11-S2 | WS-11 §3.3 (R6b), §4.8 | New in v0.9. R6b also removes the units in `space.lost_units` (spacecraft lost in this tick's R5b, crewed or not) and books their crew as casualties by `crew_by_class`. No rule removes the unit of a lost mission today | WLD-112, P-11-R3 |

### 8.1 What each workstream needs to do (as of WS-08b v0.9)

| Workstream | Remaining |
|---|---|
| WS-02 | P-02-S5 (#571) |
| WS-04 | For P-04-R12: read `CrewedMilestone` and `CrewLost` from the previous tick's events in R5; one `CrewLost` per spacecraft |
| WS-05 | P-05-S3 with P-05-R8 (#572) |
| WS-06 | For P-06-R6: §3.4 lists each rung's orders; `crewed_first` gives a rival's world-first tick, so the 60-month window needs no state. A separate test for a heavy vehicle is optional |
| WS-07, WS-11 | P-07-S1 and P-11-S2 (#573) |
| WS-08c | P-08c-S2, binding before noble-metals pricing reaches gameplay (#257); P-08c-S3 (#258) |
| WS-09 | Display the two new kinds (P-09-R3); the six earlier `spc.*` kinds (#253) |
| WS-10 | For P-10-R3: the landing band reads the earliest `CrewedMilestone { kind: Landing }`, the first satellite the earliest `SpaceLaunch` with `ok` and a `Spacecraft` payload |

v0.9 waits for Sean's re-approval (#570).

## 9. Open questions

Closed 2026-11-27 (Sean: accept the recommendations). OQ-S1, OQ-S2, OQ-S5 and OQ-S6 (resources) moved to WS-08c §9.

| ID | Question | Resolution |
|---|---|---|
| OQ-S3 | Off-Earth extraction rights: first extractor holds the deposit (contested by force or treaty), or a claims registry? | **Closed: First extractor**; WS-06 `ExtractionRights` overrides it (§4.9.5, P-08b-D1). |
| OQ-S4 | Small-body phases: sample per world (real a and i, seeded phase), or real ephemerides for every body? | **Closed: Sample.** It makes asteroid timing part of the variant; planets keep real phases, so Mars and Venus windows stay historical. |
| OQ-S8 | (v0.8, PR #100 review) Narrow the centaur orbit range from 10–30 AU to 10–23 AU? 33.6% of draws are unreachable before 2060 (a ≳ 23.2 AU) but still use candidate and belief slots. | **Closed (Sean, 2026-12-10): 10–23 AU.** Every generated centaur is reachable. |
| OQ-S9 | (v0.8) Centaurs yield only volatiles and their transfers are long (Chiron 208 months, Chariklo 237), so they carry no reward in the MVP. Defer their endgame role to Full (2150, faster transfers), or add a reward hook (a WS-05/WS-04 proposal)? | **Closed (Sean, 2026-12-10): no reward in the MVP.** Idea for the crewed-playable session (`prompts/response/crewed-playable.md`, not yet run): reuse the crewed-milestone prestige impulse for the first visit to each kind of body. **Idea rejected for the MVP (v0.9):** no gate needs it, and it would pay out many times per polity; noted in the annex. |
| OQ-S10 | (v0.8) v0.8 raised class maxes but not means: a world gets 12.4 generated bodies and shows 6.6 of 12 classes (5.66 of 10 before the belt split) [V: computed]. Raise the Hilda and Jupiter-irregular means toward 1.0? Vulcanoids stay rare: none has been found [V: Steffl et al.]. | **Closed (Sean, 2026-12-10): Hilda and Jupiter-irregular means 1.0, max 3.** 7.0 of 12 classes present per world [V: computed]. |

**Defaults taken (no question needed):** aerocapture trim 0.15 km/s; the launch-site latitude penalty is in the MVP; Neptune is unreachable (the 240-month cap; gravity assists are post-MVP); Venus has no surface node; facilities are templates, not designs; macro polities run no deep-space missions; `cap.skyhook` is a vehicle-free lift at equatorial sites, not a buildable anchor or a tether (Full); facility damage has no population effect (Full).

## 10. Sources

- JPL SSD, *Approximate Positions of the Planets*, Table 1 (1800–2050): planet a, I, L, L-rate. https://ssd.jpl.nasa.gov/planets/approx_pos.html [V]
- JPL SSD, *Planetary Physical Parameters*: radii, masses (GM = mass × G, CODATA 2018, as NSSDC notes). https://ssd.jpl.nasa.gov/planets/phys_par.html [V]
- JPL SSD, *Planetary Satellite Physical Parameters*: satellite GM and radius; planet GM. https://ssd.jpl.nasa.gov/sats/phys_par [V]
- JPL SSD, *Planetary Satellite Mean Elements*: satellite a and i. https://ssd.jpl.nasa.gov/sats/elem/sep.html [V]
- NASA NSSDC, *Asteroid Fact Sheet*: Ceres, Pallas, Vesta a, i, mass, dimensions. https://nssdc.gsfc.nasa.gov/planetary/factsheet/asteroidfact.html [V]
- IMCCE, *Orbital parameters of the brightest asteroids*: Psyche a, i. https://promenade.imcce.fr/en/pages5/570.html [V]
- PDS Small Bodies Node, 433 Eros: a, e, i, mass. https://arcnav.psi.edu/urn:nasa:pds:context:target:asteroid.433_eros [V]
- Wikipedia, *Delta-v budget*: Earth–Moon high-thrust table; Earth and Mars ascent. https://en.wikipedia.org/wiki/Delta-v_budget [R, secondary]
- NASA SP-4012, *NASA Historical Data Book III*, Table 1.24: Saturn V payload 129,248 kg to a 195 km orbit, 45,350 kg to escape. https://www.nasa.gov/wp-content/uploads/static/history/SP-4012/vol3/table1.24.htm [V]
- Wikipedia, *Salyut 1* (18,425 kg, crew 3), *Skylab* (76,540 kg without the CSM, crews of 3), *Saturn IB* (≈ 21 t to LEO), *Apollo Lunar Module* (launch mass 15,200 kg, dry 4,280 kg; Δv 4,690 m/s in the 2014 revision archived by UNT). https://en.wikipedia.org/wiki/Salyut_1, https://en.wikipedia.org/wiki/Skylab, https://en.wikipedia.org/wiki/Saturn_IB, https://en.wikipedia.org/wiki/Apollo_Lunar_Module [V, secondary]
- Rodrigues et al., *Connecting Earth and Moon via the L1 Lagrangian point*, arXiv:2502.11694: EML1→LLO 0.648 km/s. https://arxiv.org/pdf/2502.11694 [V]
- NASA JPL, *NASA's legacy of Mars exploration*: Mars 1 (1962-11-01), Mariner 4 (1964-11-28), Mariner 9 (1971-05-30). https://www.jpl.nasa.gov/news/nasas-legacy-of-mars-exploration/ [V]
- NASA, Viking 1 launch 1975-08-20. https://www.nasa.gov/?p=168404 [V]; NASA science, Mariner 6 launch 1969-02-25. https://science.nasa.gov/mission/mariner-program [V]
- Steffl et al., *A Search for Vulcanoids with the STEREO Heliospheric Imager*, arXiv:1301.3804: no vulcanoids > 5.7 km (3σ). https://arxiv.org/pdf/1301.3804 [V]
- Stern & Durda, *Collisional evolution in the Vulcanoid region*, arXiv:astro-ph/9911249: stability limit near 0.21 AU. https://arxiv.org/pdf/astro-ph/9911249 [V]
- Granvik et al., *Debiased orbit and absolute-magnitude distributions for near-Earth objects*, Icarus 312 (2018), arXiv:1804.10265: NEO group shares, NEO definition. https://ar5iv.labs.arxiv.org/html/1804.10265 [V]
- Li et al., *Asymmetry in the number of L4 and L5 Jupiter Trojans driven by jumping Jupiter*, A&A 2023 (citing Szabó et al. 2007, N4/N5 = 1.6 ± 0.1). https://www.aanda.org/10.1051/0004-6361/202244443 [V]
- *Clues for Solar System Formation from Meteorites and their Parent Bodies*, arXiv:2506.02721: S/E-types dominate the inner belt, C/D-types further out. https://arxiv.org/pdf/2506.02721 [V]
- Wikipedia, *Jupiter trojan* (14 known in 1961) and *Hilda asteroid* (a 3.7–4.2 AU, e < 0.3, i < 20°). https://Wikipedia.com/wiki/Jupiter_trojan, https://Www.Wikipedia.org/wiki/Hilda_group [R, secondary]
- Siltala & Granvik, *Mass and density of asteroid (16) Psyche*, ApJL 909, L14 (2021), arXiv:2103.01707, doi:10.3847/2041-8213/abe948: GM 1.482 ± 0.052 km³/s² (mass (1.117 ± 0.039)e-11 M☉), bulk density 3.88 ± 0.25 g/cm³. https://arxiv.org/abs/2103.01707 [V]
- Shepard et al., *Asteroid 16 Psyche: Shape, Features, and Global Map*, PSJ 2, 125 (2021), arXiv:2110.03635, doi:10.3847/PSJ/abfdba: 278 × 238 × 171 km, D_eff 222 (−1/+4) km. https://arxiv.org/abs/2110.03635 [V]
- Elkins-Tanton et al., *Observations, Meteorites, and Models: A Preflight Assessment of the Composition and Formation of (16) Psyche*, JGR Planets 125(3), e2019JE006296 (2020), doi:10.1029/2019JE006296: ≈ 30–60 vol% metal. [V]
- JPL SBDB API, 16 Psyche (queried 2026-12-10): GM 1.601 ± 0.017 km³/s², bulk density 4.172 ± 0.145 g/cm³ (Farnocchia et al. 2024, AJ 168, 21). https://ssd-api.jpl.nasa.gov/sbdb.api [V]
- JPL SBDB API, 2060 Chiron and 10199 Chariklo: osculating a, i at epoch JD 2461200.5 (2026-06-09); Chariklo discovered 1997-02-15 (Spacewatch, Kitt Peak). https://ssd-api.jpl.nasa.gov/sbdb.api [V]
- JPL SBDB, *Small-Body Database Query API*, filter documentation: class CEN is 5.5 AU < a < 30.1 AU. https://ssd-api.jpl.nasa.gov/doc/sbdb_filter.html [V]
- Wood et al., ApJ 929, 157 (2022): MPC centaur definition q > 5.2 AU, a < 30.1 AU, as stated there (the MPC list page was not retrievable). [V, secondary]
- Tiscareno & Malhotra, *The Dynamics of Known Centaurs*, AJ 126, 3122 (2003), arXiv:astro-ph/0211076: 53 centaurs from the MPC list of 2002-05-01, median e 0.483, median i 9.4°; Chiron discovered 1977 (citing Kowal 1989). https://arxiv.org/abs/astro-ph/0211076 [V]
- Braga-Ribas et al., Chiron occultations 2018–19 (2023), arXiv:2308.10042: R_vol 98 ± 17 km, mass (4.8 ± 2.3)e18 kg. https://arxiv.org/abs/2308.10042 [V]
- Lellouch et al., *The thermal emission of Centaurs and Trans-Neptunian objects at millimeter wavelengths from ALMA observations*, A&A 608, A45 (2017), doi:10.1051/0004-6361/201731676, Table 2 (spherical NEATM): 2002 GZ32 237 km, Chariklo 241, Chiron 210, Bienor 199. https://www.aanda.org/articles/aa/full_html/2017/12/aa31676-17/T2.html [V]
- JPL SBDB API, 95626 (2002 GZ32): discovered 2002-04-13, Mauna Kea; class CEN, a ≈ 23 AU. https://ssd-api.jpl.nasa.gov/sbdb.api [V]
- Leiva et al., Chariklo, AJ 154, 159 (2017), arXiv:1708.08934: sphere R 129 ± 3 km; Maclaurin density 970 (+300/−180) kg/m³. https://arxiv.org/abs/1708.08934 [V]
- Recalled, to verify [R]: Pluto mean elements (older JPL table); Charon a 19,591 km and discovery 1978; Hygiea mass and radius; GM_☉ 1.32712440018e11; CODATA 2018 G; Molniya apogee 39,700 km; NTR v_e 8–9 km/s; space-elevator cost claims of 1–2 orders below rockets (`lift.cost_vs_vehicle`); Kirkwood gap locations; the CNEOS NEO definition.
