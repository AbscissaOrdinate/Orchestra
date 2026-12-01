# WS-08a — Setting, Canon & Earth Map
Status: Draft v0.5 (owner revision of Approved v0.4, 2026-11-30, D-13; for approval) · Parent: ConOps §3, §4, P-6, P-7, P-11, SYS-006, SYS-007, SYS-010; ADR-0003; WS-02 §3.6, §6, ARC-050–052 · Related: WS-08b v0.6 (§4.6); WS-08c v0.1 (§3.1, §4.4, G-8); WS-07 v1.0 (§4.2.9, P-08a-C1); WS-11 v0.4 (P-08e); WS-06 v0.2 (§4.7.7, §4.7.9); WS-04 v0.5 (§4.12, §6.1a) · Last updated: 2026-11-30
Tiering: Core 41 SHALL · Full 0 SHOULD · annex: none

Tags: **[V]** verified (source given) · **[R]** recalled or secondary source, not checked against DATE primary material · **[D]** design choice.
**v0.3 (WS-08b P-08a1/2, 2026-11-27):** the reserved `Region.resource_tags` field is removed; Earth resource tags live in the resource layer `maps/earth/resources.ron`, now owned by WS-08c (WLD-047). WS-08a now owns `settings/<s>/deposit_start.ron`, the start development level of each deposit, validated by new WLD-017. Its values come from the M2(d) run (WS-08c) and are reviewed against the canon before commit.

**v0.4 (2026-11-28):** WS-07's P-08a-C1 applied: every region carries `area_km2` (new WLD-039). It is generated once by `prototypes/ws08a-map-render/region_areas.py` and checked at load. WS-11's P-08e accepted as an optional, reserved `frontage` (WLD-047, D10). §3.7 freezes the content schemas for M4d. Facts tagged [R] stay [R] until the ODIN check (OQ-W3); that check is a content-only update.

**v0.5 (2026-11-30, owner revision; WS-01 reform D-3, D-5, D-11, D-15, D-17):** tiering pass (every row Core; WLD-038 merged into WLD-002 and WLD-048, ID retired). P-08a-R1: the 11 directly held colonial regions become **8 latent colonial polities** (D11, §4 rule 6, new WLD-026), so the roster is 55 and WLD-002's range is 40–55; Western New Guinea stays `Colonial` (Sunda's claim, by cession); OQ-W5 and ConOps OQ-7 closed. P-08a-R2: canon §6 hooks are documentation and calibration targets with a G2 column, never runtime events (D12, WLD-033). P-08a-D1 (§3.6 note), P-08a-D2 (Sunda's claim on Patani, claims 19 → 20) and P-08a-S1 (WS-08c reference renames) applied. D-17: three AI high-fidelity polities at start, taken from `default_high` in priority order, with a new optional `Setting.ai_high` (D13, WLD-004/005; additive under §3.7). D-11: no field is defined "at 1955-01"; WLD-049's second setting starts in 1970. Content and canon v0.2 updated in the same PR; the sim-core WLD tests pass (65).

The companion canon document is `docs/setting/date/canon.md`. Draft content lives in `content/maps/earth/`, `content/settings/date/` and `content/scenarios/date_1955.ron`. Until M4 it is validated by the prototype `prototypes/ws08a-content-check/`.

> Orchestra uses material adapted from the U.S. Army Decisive Action Training Environment (DATE), a public-domain U.S. Government work. Orchestra is not affiliated with, sponsored by, or endorsed by the U.S. Army, the Department of Defense, or the U.S. Government.

---

## 1. Purpose & scope

WS-08a defines the default setting: an expanded DATE world on real Earth geography from 1955 to 2060. It covers the polity roster, the 1945–1955 back-history (the canon), each polity's qualitative start state, the Earth region graph, the 1955 ownership map, and the rules that keep setting and map pure data (SYS-007).

**In scope (MVP):** the roster of 55 polities (47 plus 8 latent colonial polities, D11) and the high-fidelity candidate pool; canon with provenance tags; the start-state schema in qualitative bands; the region graph (110 land regions, 22 sea zones, 366 edges) with terrain, edge kinds and chokepoints; ownership, subjects, claims, region status and alliances at 1955-01; disclaimer placement; extensibility checks; a list of event hooks, as documentation and calibration targets (D12).

**Out of scope:** the Solar System and resources (WS-08b, WS-08c); any event system (hooks are listed in canon §6 only; a trigger → choice framework is Full, ConOps D-3); polygon map art (WS-09); the numbers behind the start-state bands (WS-03, WS-04, WS-05, WS-06, WS-11); creating polities at runtime (post-MVP, D2).

## 2. Decisions

| # | Decision | Options considered | Trade-offs | Choice |
|---|---|---|---|---|
| D1 | Polity count and high-fidelity pool | (a) 29 DATE only; (b) ~35 with heavy merging; (c) ~47: all 29 DATE plus originals for the gaps | (a) leaves no North America, Western Europe, Japan, Arab world or Latin America, so there is no Western bloc. (b) drops DATE micro-states that are cheap as macro polities. (c) fills the board and stays close to the WS-02 bench (46). | **(c) 47 polities**: 29 DATE, 5 legacy-OE names, 13 originals. High-fidelity candidates (user-chosen): Atlantica, Donovia, Olvana, Himaldesh, Ariana, Sunda Baru, Hesperia, Lorande, Hinode. Default AI high-fidelity list: Atlantica, Donovia, Olvana, Himaldesh, in priority order (D13). v0.5 adds 8 latent colonial polities (D11), for 55. |
| D2 | Projecting DATE's near-present framing back to 1955 | (a) DATE borders at 1955; (b) back-cast with every polity present at t0, many as subjects; (c) back-cast with runtime spawning | (a) has no decolonization or bloc formation and is anachronistic. (c) is the most faithful but needs runtime polity creation, which is new WS-02 machinery. (b) keeps play while independence is only a change of relation. | **(b)** (user). DATE events dated after 1955 (Gabal 1977, Sunda Baru 1985 [V]) become event hooks. |
| D3 | Region granularity | Uniform-area grid vs. strategy-weighted regions | A uniform grid wastes regions on Siberia, the Sahara and open ocean. | **Strategy-weighted, ~100 land + ~20 sea** (user). Regions are concentrated in the Caucasus (5), the Black Sea rim, the central European front, Luzon and the Southeast Asian straits (18), the Gulf and the chokepoints. Siberia, the Sahara, Antarctica and the oceans are merged. |
| D4 | Naming and provenance | Originals only vs. reuse of legacy OE names | Legacy names are recognisable and keep DATE's flavour; originals have cleaner provenance. | **Legacy OE names where the role fits, originals elsewhere** (user). DATE names are used verbatim. Regions take real physical-geography names. Three provenance tags (`Date`, `DateLegacy`, `Orchestra`) apply in data and in canon. |
| D5 | Start-state schema | Numeric values now vs. qualitative bands | Numbers now would pre-empt WS-03, WS-04, WS-05 and WS-11 and need rework. | **Qualitative enums and 5-level bands.** Each field names the workstream that maps it to numbers (§3.5). |
| D6 | Torbia footprint | Keep DATE's Luzon placement vs. move Torbia to Korea | Moving it departs from DATE's geography. | **Keep Luzon** (user). Korea goes to the original polity Kyeran. Olvana holds all of mainland Olvana, and an island rump (the Republic of Olvana) holds Formosa. |
| D7 | Air movement | Explicit `Air` edges vs. reach derived from distance | Explicit edges would explode combinatorially or be arbitrary. | **Derived.** No `Air` edge kind; air reach = great-circle distance between centroids against range (WS-07, WS-11). |
| D8 | Validator before M4 | Defer "loads under the validator" to M4 vs. a prototype loader now | Deferring leaves the schema untested. | **Prototype loader** in `prototypes/` (Rust, not the Python/MATLAB default, because the Rust types are the schema per ADR-0001). M4 ports the types and tests into `sim-core`. |
| D9 | Region area for WS-07's subgrid (P-08a-C1) | (a) Raw spherical Voronoi cell of all 132 centroids (`prototypes/combat/fixtures.py`) with land/sea corrections by hand; (b) the same Voronoi clipped to land for land regions and to water for sea zones, with hand corrections only where a landmass has no centroid | (a) lets a coastal or island region absorb ocean that sea zones own, and needs a hand fix for every island and coastal region (Hawaii's cell is mostly sea). (b) tiles the sphere exactly, is a one-line check at load (sum = 510.1M km² ±1%), and needs one correction (Arctic archipelago). | **(b)**, written once into `regions.ron` by `region_areas.py`. It is the P-08a-C1 clipping done by rule, not by hand. The subgrid counts change (§3.6). |
| D10 | Region `frontage` (P-08e) | (a) Decline: WS-07 keeps `frontage_km[terrain]` only; (b) accept as an optional km attribute, defaulting to WS-07's terrain value, left unset in the MVP; (c) accept and fill it for narrow regions now | (a) cannot express a narrow isthmus or peninsula, whose front is far shorter than its terrain default. (c) would hard-code km values before WS-07's M2(f) tunes `frontage_km[terrain]`, and the overrides would drift from that scale. (b) fixes the contract, costs one optional field, and is additive. | **(b)**: `frontage: Option<f64>` (km, > 0, land regions only), reserved like `port_class`. Values come after M2(f); likely overrides are the Korean Peninsula, the Central American Isthmus and the Malay Peninsula [D]. |
| D11 | Directly held colonies (P-08a-R1, D-5, D-15; closes OQ-W5) | (a) Keep 11 `Colonial` regions with no independence path; (b) one latent polity per region (58 polities); (c) group into ≤ 8 latent polities (≤ 55) | (a) leaves decolonization, a Core G2 band, impossible without runtime polity creation. (b) costs most: structural beliefs scale with polities² (47² → 58² ≈ +52%, WS-01 §3.2) and makes quiet territories into separate actors. (c) keeps the path for every colony at ≤ 55² and groups by history and expected quiet. | **(c) 8 polities, 10 regions** [D]: Temasir (Southern Malay Peninsula + North Borneo, a federation), Serendra (Ceylon), Akwapa (Guinea Coast), Kordana (Upper Nile), Mwenela (Zambezi Basin) under Hesperia; Tamazra (Maghreb), Outremer (Sahara and Sahel + Madagascar, a confederal community expected to be quiet), Kasaira (Congo Basin and Bie Plateau) under Lorande. Patron = the region's 1955 owner; kind `Colony`; government `ColonialAdministration`; macro tier (WS-04 §4.12). Western New Guinea stays `Colonial`: Sunda contests it and it changes hands by cession (HK-09). Federal and confederal forms are a WS-04 overlay, not a WS-08a field (P-04-W1). Alternative kept for review: fold Kasaira into Outremer (7, total 54). |
| D12 | Canon event hooks (P-08a-R2, D-3) | (a) Runtime scripted events; (b) documentation only; (c) documentation plus calibration targets | (a) is Full (ConOps D-3). (b) wastes the dated DATE facts that G2 can check. | **(c)**: no hook fires; each outcome must emerge from the model. Canon §6 marks each hook `band` (feeds an aggregate G2 band: decolonization timing, nuclear club, first satellite), `freq` (single event whose frequency in its window WS-10 reports, e.g. Gabal 1977, Sunda Baru 1985) or `—`. WS-10 owns the band widths (P-10-W1). |
| D13 | AI high-fidelity polities at start (ConOps §3, D-17) | (a) `default_high` is the AI set (4 today); (b) trim `default_high` to 3; (c) ordered `default_high`, first `ai_high` entries other than the player | (a) gives 4 AI high-fidelity polities when the player picks outside the list, against D-17's 3. (b) gives only 2 when the player picks one of the 3. (c) always gives 3 and keeps 6 (WS-06 `n_high_max`) reachable by content. | **(c)**: `default_high` in priority order Atlantica, Donovia, Olvana, Himaldesh [D]; `Setting.ai_high: u8 = 3` (≤ 5). Raising it is Full content. |

## 3. Interfaces

### 3.1 Content layout (extends WS-02 §6)

```
content/scenarios/date_1955.ron         Scenario { id, map: "earth", setting: "date", start: (1955,1), end: (2060,12), overrides }
content/maps/earth/regions.ron          [Region]                       — geography only, incl. area_km2 (WLD-039)
content/maps/earth/edges.ron            [(from, to, RegionEdge)]       — geography only
content/settings/date/setting.ron       Setting manifest
content/settings/date/polities/<stem>.ron   one Polity per file; id = "polity.<stem>"
content/settings/date/ownership.ron     [(region, polity)]             (WS-02 shape)
content/settings/date/status.ron        [(region, RegionStatus)]       directly held regions only (§4 rule 2)
content/settings/date/claims.ron        [(region, claimant, ClaimKind)]
content/settings/date/subjects.ron      [(subject, overlord, SubjectKind)]
content/settings/date/alliances.ron     [Alliance]
content/settings/date/start.ron         [StartState]                   (keyed by `polity`)
content/settings/date/region_names.ron  [(region, display name, Provenance)]  setting-level aliases
content/settings/date/deposit_start.ron [(DepositId, dev)]   start development per deposit (WLD-017; optional, absent = all 0)
content/maps/earth/resources.ron        [(region, [tag])]      resource layer, owned by WS-08c (§4.4); read here only to resolve DepositIds
```

Load order and validation follow WS-02 §3.6. Setting files reference map region IDs and never define geography. Map files never mention polities (ARC-052).

### 3.2 Map schema

```rust
enum Terrain { Plains, Forest, Jungle, Desert, Steppe, Hills, Mountain, Tundra, Ice,   // land
               Ocean, Littoral, IceSea }                                             // sea
struct Region { id, name, lat: f64, lon: f64, terrain: Terrain, island: bool = false,
                area_km2: u32,                  // required (WLD-039): land area, or water area for a sea zone
                // reserved, unset in MVP draft (WLD-047):
                frontage: Option<f64>,          // WS-07, km: absent = WS-07 frontage_km[terrain]
                pop_weight: Option<f64>,        // WS-03: share of owner's population
                port_class: Option<u8>,         // WS-11
                airfield_class: Option<u8> }    // WS-11
enum EdgeKind { Land, Strait, Coast, SeaLane }  // no Air (D7)
struct RegionEdge { kind: EdgeKind, cost: u32 /* km */, chokepoint: Vec<RegionId> = [] }
```

Edge semantics [D]:

| Kind | Joins | Meaning for consumers |
|---|---|---|
| `Land` | land–land | Ground movement and supply |
| `Strait` | land–land across narrow water | Ground crossing with an amphibious or bridging penalty (WS-07/11) |
| `Coast` | land–sea | Port access and naval support; landings |
| `SeaLane` | sea–sea | Naval movement and trade routes. `chokepoint` lists the land regions whose owners can contest passage. |

A region is a sea zone if and only if its terrain is `Ocean`, `Littoral` or `IceSea`. `cost` is the great-circle distance between centroids in km.

**`area_km2` (D9).** A land region's land area, or a sea zone's water area, so the 132 values tile the sphere (510.1M km², R = 6371 km). Generator: sample the sphere with 3M equal-area points; a land point goes to the nearest land-region centroid on its landmass (nearest overall if the landmass has no centroid), a sea point to the nearest sea-region centroid, with great-circle distances; counts are rounded to 1,000 km². Land is Natural Earth 1:50m [V: public domain], so lakes count as land and Antarctica is grounded land only (11.0M km²; ice shelves count as sea). One hand correction (`area_overrides.csv`): the Canadian Arctic Archipelago, 889,000 km², moves from `greenland_iceland` to `canadian_shield`, because the nearest-centroid rule gave it to Greenland (Greenland + Iceland = 2.27M km² [R]). Smallest is the Marianas, at the 1,000 km² rounding floor; largest is the South Pacific, 70.2M km² [V: computed]. The generator is a prototype script run by hand, not part of CI; WLD-039 checks its output. Movement multipliers by kind and terrain belong to WS-07 and WS-11.

### 3.3 Setting schema

```rust
struct Setting  { id, name, version, map: String, disclaimer: String,
                  default_high: Vec<PolityId>,   // priority order (D13)
                  ai_high: u8 = 3 }              // v0.5, additive: AI high-fidelity polities at start, ≤ 5 (D13)
// region_names.ron: [(RegionId, display name, Provenance)]
struct Polity   { id, name, short_name, adjective, provenance: Provenance, analog_role: String,
                  kind: PolityKind /* NationState */, capital: RegionId, hf_candidate: bool = false }
enum Provenance { Date, DateLegacy, Orchestra }
enum RegionStatus { Colonial, Occupied, Trust, Unowned }      // for directly held regions only
enum ClaimKind { Contested, Irredentist }
enum SubjectKind { ConstituentRepublic, Colony, Protectorate, TrustTerritory, Condominium, Commonwealth }
struct Alliance { id, name, kind: AllianceKind /* Defense | Bloc | Association */, provenance, members }
```

`analog_role` is a design note for authors and the AI archetype (WS-06) and is never shown as a real-world mapping. `region_names` lets a setting rename map regions for display without touching the map.

### 3.4 Start-state schema (D5)

```rust
enum Band { VeryLow, Low, Medium, High, VeryHigh }          // totally ordered
struct StartState {
    polity: PolityId,
    government: Government,   // SingleParty | Personalist | MilitaryJunta | AbsoluteMonarchy |
                              // ConstitutionalMonarchy | PresidentialRepublic | ParliamentaryRepublic |
                              // ColonialAdministration
    economy: Economy { size: Band, development: Band, system: EconSystem /* Market | Mixed | Planned */ },
    tech:    Tech    { level: Band, nuclear: Nuclear /* NoProgram < Program < Tested < Arsenal */ },
    forces:  Forces  { size: Band, navy: Band, air: Band, posture: Posture
                       /* Defensive | Deterrent | Expeditionary | Internal | Minimal */ },
    stance:  Stance,          // StrongWest < West < Neutral < East < StrongEast
    stability: Band,
}
```

### 3.5 Field ownership: who turns bands into numbers

Each field has exactly one **primary** owner, who defines the band → number mapping. Other workstreams may *consume* the result but don't redefine it.

| Field | Meaning at the scenario start (D-11) | Primary owner (consumers) | Consumer obligation |
|---|---|---|---|
| `government` | Institutional archetype | **WS-04**: archetype → government-type content ID (selectorate S/W, veto players) | Every variant maps to exactly one gov type |
| `economy.size` | Share of world GDP | **WS-03** | Monotone band → GDP range; world total matches WS-03's 1955 calibration |
| `economy.development` | GDP per capita | **WS-03** | Monotone band → per-capita range; with `size`, implies population |
| `economy.system` | Market, mixed or planned | **WS-03** (WS-04) | Sets state-sector share and planning flags |
| `tech.level` | General technological standing | **WS-05** | Band → initial known techs and belief σ |
| `tech.nuclear` | Weapons status | **WS-11** (WS-05 runs `Program` as an R&D project) | `Program` = a running R&D project; `Tested` = a small stockpile |
| `forces.size`, `navy`, `air` | Relative force scale | **WS-11** | Band → count of era-preset templates (§6.1 echelons) |
| `forces.posture` | Default deployment stance | **WS-11** (WS-06 uses it as an AI prior) | Maps to WS-11 posture orders |
| `stance` | Bloc alignment lean | **WS-06** | AI alignment prior; alliance data is authoritative |
| `stability` | Regime stability | **WS-04** | Band → initial stability and faction tension |

A band never carries a hidden number in content (WLD-021). Two polities in the same band start with identical values unless a consuming workstream adds per-polity overrides in its own content.

### 3.6 Outputs to other workstreams

- **WS-02/M4:** the schema types above move into `sim-core::content`. The WLD tests move with them, keeping their names.
- **WS-04:** the subject relations are the first use of a polity-to-polity hierarchy, and independence is a change of relation. Constituent republics have `SingleParty` government and `Minimal` forces. The eight latent colonial polities (D11) are `Colony` subjects with `ColonialAdministration`, macro tier, and win independence through WS-04's revolution path (`IndependenceDeclared`, GOV-055). Their `independence_constitution` and any `federal` overlay are WS-04 content (P-04-W1).
- **WS-06:** alliances, claims, chokepoints and `stance`. A chokepoint owner's access policy is a WS-06 treaty or AI concern. WS-06 converts alliances to tick-0 treaties by kind and subjects to `Patronage` treaties, treats `claims.ron` as the start of a dynamic claim list, and adds the optional WS-06-owned `settings/<s>/ai.ron` and `treaties.ron` (P-08a-D1). A claim on another polity's capital makes a unification pair (WS-06 §4.7.9): at the start these include Sunda → Patani Baru (P-08a-D2), Sunda → Temasir and Ellisia → Kordana (P-06-W1).
- **WS-03:** on an ownership transfer WS-03 moves the region's share of population and capital, 1/n_land(owner) by default (P-03-D4); `pop_weight` stays the optional override. A latent colonial polity owns 1–2 regions (D11), so the default split is coarse for Temasir and Outremer. Content-only follow-up if M2(a) shows it matters; no change in v0.5.
- **WS-10:** canon §6 hooks marked `band` or `freq` are G2 calibration targets (D12, P-10-W1).
- **WS-07 / WS-11:** edge kinds, terrain classes, `cost` in km, derived air reach (D7), and `area_km2` for WS-07's operational subgrid (§4.2.9). `frontage`, `port_class` and `airfield_class` are reserved. Under the generated areas the subgrid counts are 44 regions at n = 1, 26 at n = 2 and 62 at n = 3 (was 19 / 34 / 79 on raw Voronoi cells) [V: computed]; proposal P-07-W1 (§8.1).
- **WS-09:** `setting.disclaimer` on the credits screen; `region_names` as display aliases; provenance shown in a polity tooltip.

### 3.7 Schema freeze for M4d

On approval of v0.4, the types in §3.2–3.4 are frozen for the M4d port (v0.5 adds only the optional `Setting.ai_high`, an additive change): `Scenario`, `Region`, `RegionEdge`, `Setting`, `Polity`, `Alliance`, `StartState` with its band enums, the file layout of §3.1 (including `deposit_start.ron`), and WLD-001–049 as written. `deny_unknown_fields` applies to every type (ARC-050). Changes after approval go through a numbered proposal. Two kinds of change need no schema edit:

- **Content-only:** corrections from the ODIN check (OQ-W3), any polity, region name, alliance or start-state edit (WLD-048), `deposit_start.ron` values, and populating a reserved attribute.
- **Additive:** a new optional field with a default is compatible with every existing file, and tests that load the default content keep passing.

Anything that removes or renames a field, changes an enum, or changes an ID rule is a breaking change and needs the M4d owner to agree.

## 4. Model

There is no time-stepped model. WS-08a supplies initial conditions and a static graph. Rules [D]:

1. **Projection (D2).** Every polity exists at tick 0 and owns at least one region. A subject polity owns its own regions; its overlord relation is a separate fact. A future event ends a relation and never creates a polity.
2. **Ownership.** Each land region has exactly one owner at start, or is `Unowned` (Antarctica only). Sea zones are never owned. A colony is a subject polity (rule 6). A region stays held directly by the metropole, flagged `Colonial`, only where a neighbor contests it and it is expected to change hands by cession, not independence (Western New Guinea).
3. **Subjects.** An overlord is never itself a subject, so there are no chains or cycles in the MVP. Only a `Condominium` has more than one overlord, and it needs at least two.
4. **Edge cost.** `cost = round(haversine(centroid_a, centroid_b))`, with R = 6371 km.
5. **Air reach.** `air_distance(a, b) = haversine(centroid_a, centroid_b)`. WS-07 and WS-11 compare it to aircraft range; no graph search is used.
6. **Latent colonial polities (D11).** Each is a `Colony` subject of its regions' 1955 owner, with `ColonialAdministration` and `Minimal`-scale forces. Regions are grouped into one polity where history suggests a federation or the territory is expected to be quiet; at most 8 such polities, and the roster stays ≤ 55. A grouped polity's regions need not be adjacent (Temasir, Outremer).
7. **Hooks (D12).** Canon §6 hooks never fire. A setting may tag hooks as G2 targets; the simulation must reach them, if at all, through its own mechanics.

## 5. Requirements

Verification column: **C** = content-check test named `wld_NNN_*` (in `crates/sim-core/tests/wld_ws08a.rs` since M4d); **M4** = sim-core test that needs worldgen; **R** = grader review. **Tier** per `docs/specs/README.md` § Tiering: every row is Core (the 1955 start, SYS-006/007 and the G2 decolonization band need it); interfaces stay whole.

| ID | Requirement | Acceptance criterion (testable) | Trace | Ver. | Tier |
|---|---|---|---|---|---|
| **Setting & roster** ||||||
| WLD-001 | The default scenario `date_1955` SHALL select map `earth` and setting `date`, run 1955-01 to 2060-12, and load with no errors. | `load(content, "date_1955")` returns Ok; the setting's map equals the scenario's map; start = (1955,1) and end = (2060,12). | SYS-001, SYS-007 | C | Core |
| WLD-002 | The roster SHALL have 40–55 polities and include all 29 DATE OE polities under their DATE names, spelled as DATE spells them, with provenance `Date`. Original names are provisional (WLD-048). | Polity count ∈ [40, 55]; the set of DATE-name values of `Date` polities equals the 29-name list in §5.1. Sunda Baru's DATE name is checked by ID because its 1955 short name is "Sunda". | ConOps §3, ADR-0003, D-15 | C | Core |
| WLD-003 | Each polity SHALL be one file, `polities/<stem>.ron`, with `id = "polity.<stem>"` and every §3.3 field. | A fixture whose ID differs from its file name fails with "does not match file name"; a missing field fails to parse. | WS-02 §6, ARC-050 | C | Core |
| WLD-004 | Exactly the nine user-chosen polities SHALL be high-fidelity candidates. `default_high` SHALL list only candidates, at most 5, in priority order; the default is Atlantica, Donovia, Olvana, Himaldesh. | The `hf_candidate` set equals the D1 list; `default_high` is that 4-entry list; a non-candidate in `default_high` and a sixth entry are each an error. | P-7, SYS-006, ConOps §3, D13 | C | Core |
| WLD-005 | Every nation-state SHALL be playable. The player's polity starts at High tier, and the AI High set SHALL be the first `ai_high` entries of `default_high` that are not the player (`ai_high` = 3 by default, D-17, D13). | M4: with `ai_high` = 3, the player choices Atlantica, Himaldesh and Ziwa give AI High sets {Donovia, Olvana, Himaldesh}, {Atlantica, Donovia, Olvana} and {Atlantica, Donovia, Olvana}, 4 High polities each; every other polity is Macro. | SYS-001, SYS-006, D-17 | M4 | Core |
| WLD-006 | No polity `name` or `short_name` SHALL contain the name of a real sovereign state as a whole word or phrase. | Checked against `tests/real_state_names.txt` (UN members plus major 1945–60 states); no matches. | ConOps §4, canon §7 | C | Core |
| WLD-007 | Each polity's capital SHALL be a land region it owns, and each polity SHALL own at least one region. | A fixture that reassigns Lusora's only region reports both "capital … is not owned" and "owns no region". | SYS-007 | C | Core |
| **Ownership & relations** ||||||
| WLD-010 | Every land region SHALL have exactly one owner or be `Unowned`; sea zones SHALL have no owner; all references SHALL resolve. | A fixture adding a sea zone and a second owner for Crimea reports "is not a land region" and "owned more than once"; a land region with no owner and no `Unowned` status is an error. | WS-02 §3.6 | C | Core |
| WLD-011 | `Colonial`, `Occupied` and `Trust` SHALL apply only to regions held directly by a non-subject polity; `Unowned` regions SHALL have no owner. | A fixture marking a subject's region `Colonial` reports "held by subject"; a fixture giving Antarctica an owner reports "Unowned but has an owner". | §4 rule 2 | C | Core |
| WLD-012 | Claims SHALL reference known land regions and polities, never claim one's own region, and be unique. The default setting has ≥ 12 claims, including Kashmir (Daryastan), the Eastern Lesser Caucasus (Limaria), Formosa (Olvana), the mutual Torbian claims and the Northern Malay Peninsula (Sunda, P-08a-D2). | The default content passes and has those claims; a fixture where Himaldesh claims Kashmir reports "claims its own region". | ConOps §3, DATE [V] | C | Core |
| WLD-013 | Subject relations SHALL obey §4 rule 3. | A fixture with an overlord that is itself a subject, and a non-condominium with 2 overlords, reports both errors. | §4 | C | Core |
| WLD-014 | The default setting SHALL make Atropia, Gorgas, Limaria and Pirtuni constituent republics of Donovia, have ≥ 9 other subject relations, and make Gabal a two-power condominium. | Set and count assertions on the default content. | D2, canon §4.2 | C | Core |
| WLD-015 | Alliances SHALL have unique `alliance.<snake>` IDs and ≥ 2 distinct known members, and use the `AllianceKind` vocabulary. | A fixture with an unknown member reports "unknown member"; a duplicate ID is reported. | WS-06 interface | C | Core |
| WLD-016 | The default setting SHALL have the 11 alliances in canon §4.3, including the Northern Compact, the Union Bloc, the Pacific Compact and the Donovia–Olvana treaty. | ID set and count assertions. | canon §3 | C | Core |
| WLD-026 | *(v0.5)* In the default setting, colonies SHALL start as latent colonial polities (§4 rule 6): at most 8, each a `Colony` subject of its regions' 1955 owner with `ColonialAdministration`, and the only directly held `Colonial` regions SHALL be ones another polity claims. | Default content: the `Colonial` set is {Western New Guinea}, which has a claim; the 8 D11 polities each have exactly one overlord (Hesperia or Lorande, `Colony`), a `ColonialAdministration` start entry and exactly their D11 regions; the polity count is ≤ 55. | D-5, D-15, D11, ConOps §4 | C | Core |
| **Start state** ||||||
| WLD-017 | `deposit_start.ron` SHALL be optional; a deposit not listed starts at dev 0. Each entry names an Earth deposit derived from the map's resource layer by WS-08c's rule (`deposit.<region stem>.<tag>`, `#2`, `#3` on a repeated tag; WS-08c G-8), has dev ∈ [0, 1], appears at most once, and is not a deposit whose tag carries the `unknown` qualifier (found after the start date). The file follows WLD-035; values are tagged `Orchestra`, with [R] where they follow real production at the start date. | Default content (no file yet) loads. A fixture with 2 valid rows loads. A fixture with an unknown deposit, dev 1.5, a duplicate and an `unknown`-tagged deposit reports exactly those 4 errors. A headerless file reports the WLD-035 error. A unit test checks the ID rule, including `#2`. | WS-08c OQ-S5, P-08a2 | C | Core |
| WLD-020 | Each polity SHALL have exactly one `StartState`, with no entries for unknown polities. | A fixture deleting Ziwa's entry reports "no entry for polity.ziwa"; duplicates and unknown polities are reported. | WS-02 §6 | C | Core |
| WLD-021 | `StartState` SHALL have exactly the §3.4 fields and hold enums only: no numeric values. | A fixture adding `morale` fails in start.ron naming the field; a fixture with `stability: 0.5` fails to parse. | D5, ARC-050 | C | Core |
| WLD-022 | Each start-state field SHALL have exactly one primary owning workstream that maps it to numbers (§3.5). | R: the §3.5 table lists every §3.4 field with exactly one primary owner. Later, each owning spec (WS-03, 04, 05, 06, 11) cites the field it maps; that half is checked when those specs are graded. | D5 | R | Core |
| WLD-023 | Start state SHALL match subject status: constituent republics are `SingleParty` with `Minimal` forces; colonies, protectorates, trust territories and condominium subjects are `ColonialAdministration`. | A fixture setting Ziwa to `SingleParty` reports "inconsistent with Colony". | §3.6 WS-04 | C | Core |
| WLD-024 | In the default setting at 1955-01, only Atlantica, Donovia and Hesperia SHALL be `Tested` or above, and only Arnland and Lorande at `Program`. | Set assertions on the default content. | canon §3 | C | Core |
| WLD-025 | Bands, `Nuclear` and `Stance` SHALL be totally ordered, so consumers can map them monotonically. | A unit test checks VeryLow < Low < Medium < High < VeryHigh; M4 consumers test that their mapping is monotone. | D5 | C, M4 | Core |
| **Canon & provenance** ||||||
| WLD-030 | Every timeline item (canon §3) and event hook (§6) SHALL carry exactly one of [DATE], [DATE-legacy] or [ORIG]. Per ADR-0003 all 1945–1955 back-history is [ORIG], and an item that projects a DATE fact cites it (F-n in canon §1). A hook is [DATE] only if DATE dates it. | A parser test over canon.md finds ≥ 30 items, each with exactly one tag, and no [DATE] tag in §3. | ADR-0003 provenance | C | Core |
| WLD-031 | Canon SHALL have an entry for every polity in the setting, keyed by its ID. | Every `polity.<id>` appears in canon.md in backticks. | ADR-0003 | C | Core |
| WLD-032 | Canon SHALL explain every alliance and every subject relation. | Every `alliance.<id>` appears; each subject → overlord pair appears on one line of canon §4. | canon §3–4 | C | Core |
| WLD-033 | Canon §6 SHALL list ≥ 15 event hooks as documentation and calibration targets, never runtime events (D12). Each has a non-empty window, hook text, effect, provenance tag and G2 use (`band`, `freq` or `—`). It includes the DATE-dated Gabal independence (1977) and Sunda Baru federation (1985) as [DATE] hooks, and neither event is in the start state. | Parser test on canon §6; WLD-014 shows Gabal is still a subject at start, and the Southern Malay Peninsula is not Sunda's. | D2, D12, D-3 | C | Core |
| WLD-034 | Every polity and alliance entry SHALL carry a `provenance` value from the vocabulary. | A fixture with `provenance: Fictional` fails to parse. | ADR-0003 | C | Core |
| **Disclaimer & naming** ||||||
| WLD-035 | Every file of a setting SHALL begin (within its first 6 lines) with a comment header that contains the setting's own `disclaimer` text verbatim and a provenance-legend line (`Provenance tags:`). The scenario file carries the disclaimer, and so does canon.md. For `date` the disclaimer is the ADR-0003 text (WLD-036); other settings supply their own. | A fixture with the header stripped from claims.ron reports "missing disclaimer/provenance header"; a fixture without the disclaimer in date_1955.ron reports "missing disclaimer header"; a test checks canon.md contains the disclaimer; the `testworld` fixture (WLD-049) passes with its own disclaimer. | ADR-0003 | C | Core |
| WLD-036 | `setting.disclaimer` SHALL equal the ADR-0003 text exactly; the README carries the same text; the WS-09 credits screen displays `setting.disclaimer`. | Test: string equality with the README and ADR-0003. WS-09: a credits-screen test checks for the string. | ADR-0003 | C, WS-09 | Core |
| WLD-037 | IDs SHALL follow `region.<snake>`, `polity.<snake>` and `alliance.<snake>`. Default region names and IDs are physical geography: they contain no polity short name and no real-state name from the WLD-006 deny list, except standard feature names in the carve-out (Congo, Guinea, Madagascar, Ceylon, Iceland, Australia, China, Japan, Mexico). | A fixture with `alliance.UnionBloc` is rejected. Tests over the default content find no region name containing a polity short name, and no region name or ID word sequence matching a deny-list entry outside the carve-out. | P-6, canon §7 | C | Core |
| WLD-038 | *Merged in v0.5:* DATE spelling into WLD-002, renaming by data into WLD-048. ID retired. | — | — | — | — |
| **Earth map** ||||||
| WLD-039 | Every region SHALL have `area_km2` (u32, km²): land area for land regions, water area for sea zones. Each is > 0 and ≤ Earth's surface, and the regions tile the sphere: the sum is within ±1% of 4π·6371² = 510.06M km². The sum is checked only when every area passes. | The default content loads; the areas sum to within 1% of 510.06M [V: 510.07M]; a fixture with one area = 0 reports exactly one error ("outside (0, Earth surface]"); a fixture with Alaska × 10 reports exactly one error ("area_km2 sums to"); a fixture without `area_km2` fails to parse. | WS-07 P-08a-C1, §4.2.9 | C | Core |
| WLD-040 | The map SHALL have 100 ± 12 land regions and 18–26 sea zones. | Count assertion (draft: 110 land, 22 sea). | ConOps §3, D3 | C | Core |
| WLD-041 | Terrain SHALL use the §3.2 vocabulary; sea terrain marks sea zones; sea zones are never islands. | An unknown terrain fails to parse; a fixture with an island sea zone is rejected. | WS-07 interface | C | Core |
| WLD-042 | Edges SHALL use `Land`/`Strait` (land–land), `Coast` (land–sea) and `SeaLane` (sea–sea) only, with no self-loops or duplicate pairs. There is no `Air` kind; air reach is derived (§4 rule 5). | A fixture turning a Coast edge into Land reports "wrong region domains"; the `EdgeKind` enum has no `Air` variant. | D7 | C | Core |
| WLD-043 | Edge `cost` SHALL equal the great-circle distance between centroids in km, ±1. | haversine((0,0),(0,90)) = 10 007.5 ± 1; a fixture with a corrupted cost is reported. | §4 rule 4 | C | Core |
| WLD-044 | The graph SHALL be connected; every sea zone and every island SHALL have ≥ 1 Coast edge. | A fixture that removes Hawaii's edges reports "has no Coast edge" and "unreachable". | ARC-015 | C | Core |
| WLD-045 | Chokepoints SHALL name land regions. The default map has these chokepoints: the Turkish Straits, Suez, Gibraltar, Bab-el-Mandeb, Hormuz, Malacca, the Danish straits, the Luzon Strait, Tsushima and Panama. | A non-land chokepoint is an error; a set assertion covers the 10 listed. | WS-06, WS-07 | C | Core |
| WLD-046 | No map file SHALL contain a polity ID. | A fixture adding "polity.donovia" to regions.ron reports "map file references a polity ID". | ARC-052 | C | Core |
| WLD-047 | The reserved region attributes (`frontage`, `pop_weight`, `port_class`, `airfield_class`) SHALL be optional and accepted whether absent or present; their meaning belongs to WS-07 (`frontage`), WS-03 and WS-11. A set `frontage` is finite and > 0 km and sits on a land region. Resource tags are not a region attribute: they live in `maps/<map>/resources.ron` (WS-08c §4.4). | The default content omits them and loads; a fixture setting all four loads; a fixture with `frontage` −5 on a land region and 30 on a sea zone reports two errors; a fixture with `resource_tags` on a region fails to parse. | §3.2, WS-08c (P-08a1), WS-11 P-08e | C | Core |
| **Extensibility (SYS-007)** ||||||
| WLD-048 | Adding, renaming or replacing a polity, or adding a region display alias, SHALL need data edits only, with the map untouched. | Three fixtures load with no code change: (a) a new polity file plus an ownership change plus a start entry gives N+1 polities; (b) a changed name plus a `region_names` alias loads, the ID is unchanged and the map bytes are identical; (c) deleting Pontara, reassigning its regions, alliance seat and start entry loads without it. | SYS-007, ARC-052 | C | Core |
| WLD-049 | A second setting on the same map, chosen only by a scenario file, SHALL load alongside the default setting, with a start date other than 1955 (D-11). | Fixture `testworld` (3 polities, written as data only, start (1970, 1)) loads with 3 polities, and `date_1955` still loads from the same content tree. Running one tick on it is WS-02's SYS-007 check. | SYS-007, D-11 | C | Core |

### 5.1 DATE OE names (29) [V: date.army.gov.au region pages; secondary: Wikipedia "DATE World"]
Eurasia: Ariana, Atropia, Donovia, Gorgas, Limaria, Pirtuni. Indo-Pacific: Bagansait, Belesia, Fanu Rai, Gabal, Himaldesh, Khorathidin, North Torbia, Olvana, Patani Baru, Puller Islands, South Torbia, Sunda Baru, Sungzon, Volcani Tura. Europe (legacy DATE): Arnland, Bothnia, Framland, Otso, Torrike. Africa: Amari, Kujenga, Nyumba, Ziwa.

DATE facts used as constraints, with confidence: South Torbia holds most of southern Luzon [V]; Gabal emerged from the joint rule of two Western European countries in 1977 [V]; the Sunda Baru Federation formed in 1985 from Indonesia plus Malayan provinces and calls Patani Baru illegitimate [V]; Volcani Tura holds eastern New Guinea [V]; each Torbia claims the other and the Song family has ruled North Torbia since its founding [V: DATE MNF-OBA JIPOE]; Olvana is a communist would-be regional hegemon with the region's largest military and disputes territory with South Torbia [V: DATE Indo-Pacific overview; MNF-OBA JIPOE]; Himaldesh is a nonaligned, nuclear-armed democracy [V]; Bagansait is junta-led [V]; Belesia's independence from colonial rule was turbulent [V]; Donovia was its region's dominant power until about two decades before DATE's present [V]; Olvana covers eastern and south-central China, Arnland, Framland and Torrike share Sweden's footprint, and South Torbia ranks among the wealthiest economies [R: secondary summaries].

## 6. Content/data

The draft files listed in §3.1 are complete for the MVP start state:

| File | Entries |
|---|---|
| `maps/earth/regions.ron` | 132 (110 land, 22 sea), each with `area_km2` (WLD-039); no `frontage` set |
| `maps/earth/edges.ron` | 366 (Land, Strait, Coast, SeaLane; 19 with chokepoints) |
| `settings/date/polities/*.ron` | 55 (29 `Date`, 5 `DateLegacy`, 21 `Orchestra`, of which 8 latent colonial polities) |
| `settings/date/ownership.ron` | 109 land regions owned; Antarctica `Unowned` |
| `settings/date/subjects.ron` | 22 rows (21 subjects; Gabal has 2 overlords) |
| `settings/date/claims.ron` | 20 |
| `settings/date/alliances.ron` | 11 |
| `settings/date/start.ron` | 55 |
| `settings/date/status.ron` | 4 (Western New Guinea `Colonial`, Ryukyus `Occupied`, Marianas `Trust`, Antarctica `Unowned`) |
| `settings/date/region_names.ron` | 1 (Pineland, `DateLegacy`) |
| `settings/date/setting.ron` | `default_high` in D13 priority order; `ai_high` added with the code change (POAM #153), default 3 meanwhile |
| `settings/date/deposit_start.ron` | Not yet committed: values come from M2(d) (WS-08c) and are reviewed against canon (e.g. Khuzestan after the 1951–53 crisis, Absheron mature) |

**Area generator:** `prototypes/ws08a-map-render/region_areas.py <map_dir> <land.geojson> [--write]` prints the table and asserts the ±1% tiling, and with `--write` sets `area_km2` on every region line (idempotent). It runs once per map change; hand corrections are in `area_overrides.csv` (signed transfers, so the sum stays 510.1M km²). It stays a Python script: M4's `crates/cli` need not port it, because the loader only checks the result (WLD-039).

**Derived maps:** `docs/setting/date/map-1955.svg` (the start state) and `docs/setting/date/map-decolonization.svg` (1955 above, c. 1980 below), rendered from the content by `prototypes/ws08a-map-render/render_map.py` (Voronoi cells per landmass on Natural Earth 1:50m land, public domain; `python render_map.py content <land.geojson> docs/setting/date/map-1955.svg [map.html]`; the script also writes `map-1980.svg`, not committed, and the HTML page toggles the two states). They are pictures of the data, not data: regenerate them after content changes. The c. 1980 panel is derived, not stored: it ends every subject relation that a canon §6 hook ends (HK-05, HK-10, HK-11, HK-21, HK-25: the 8 latent polities, Patani Baru, Amari, Kujenga, Ziwa, Puller Islands, Belesia, Gabal, Fanu Rai), applies the HK-09 transfer of Western New Guinea to Sunda and clears that claim, and leaves Volcani Tura (no hook) and the four Donovian republics (HK-15, 1985–95) as subjects. Newly independent polities are outlined in gold. Since D12 no hook fires in the model, so the second panel shows where the hooks point and is not a second start state.

**Disclaimer placement (ADR-0003):** README (already present); `setting.ron` `disclaimer` field, which WS-09 shows on the credits screen; the header of every setting and scenario file; and the header of canon.md and of this spec. Map files contain only real geography and carry no DATE material.

## 7. Verification

- Since M4d the schema types and tests live in `sim-core` under the same names: `cargo test -p sim-core --test wld_ws08a` runs 65 tests (v0.5: 64 + `wld_026_latent_colonial_polities`), covering every WLD requirement marked C plus ARC-051 (exact error count; no cascade after a polity or setting.ron parse failure). WLD-005 is in `arc_m4d.rs`.
- `cargo clippy --all-targets -- -D warnings` and `cargo fmt --check` pass.

## 8. Open questions

### 8.1 Outbound proposals

Cite by P-ID. Owners apply them in their own specs; WS-08a does not edit another spec.

| ID | To | Change | Why |
|---|---|---|---|
| P-07-W1 | WS-07 §4.2.9, CBT-015 | Update the counts to the generated areas: 44 regions at n = 1, 26 at n = 2, 62 at n = 3 (was 19 / 34 / 79), sub-cell sides 32–595, 313–494 and 340–2,794 km [V: computed from `regions.ron`]. Land regions are now land-only, so most coastal and island regions drop to n = 1 or 2 and most sea zones are n = 3. Check that the layer-coverage figures in §4.2.9 and `prototypes/combat/fixtures.py` still hold, or re-derive them from `area_km2` | `area_km2` replaces the raw Voronoi estimate (D9) |
| P-07-W2 | WS-07 §4.4 | `frontage(r)` is the region attribute when set, else `frontage_km[terrain]`; the attribute exists now (D10) and is unset in the MVP draft | P-08e accepted |
| P-11-W1 | WS-11 §8 | Mark P-08e Accepted (WS-08a v0.4, WLD-047); `frontage` is optional, km, > 0, land regions only | P-08e |
| P-04-W1 | WS-04 §6.1b, `settings/date/gov_start.ron` | *(v0.5)* Give the 8 latent colonial polities (D11) their `independence_constitution` and confirm `colonial_administration` covers them (with P-04-R1). Suggested [R/D]: Temasir constitutional monarchy + `federal`; Serendra, Akwapa, Kordana and Kasaira parliamentary republic; Mwenela parliamentary republic with a narrow franchise (settler-led); Tamazra single party; Outremer presidential republic + `federal` as its confederal form (D-15). Correct the "eight colonies" count in §6.1 (now 16 `ColonialAdministration` polities) | D11, D-5, D-15 |
| P-06-W1 | WS-06 DIP-068, §4.7.7, §4.7.9 | *(v0.5)* At the start the unification pairs gain Sunda → Temasir (claim on `region.malay_south`, Temasir's capital) and Ellisia → Kordana (claim on `region.nile_upper`), besides Sunda → Patani Baru (P-08a-D2); update DIP-068's exact pair list. HK-13 (Sunda Baru 1985) is expected through that path. §4.7.7 independence and tick-0 `Patronage` cover the latent polities unchanged; `rebel_support` (P-06-R2) can target them | D11, P-08a-D2 |
| P-10-W1 | WS-10 gate plan (G2) | *(v0.5)* Canon §6 G2 column: `band` hooks feed three aggregates (decolonization timing: HK-05, HK-10, HK-21, HK-25; nuclear club: HK-08, HK-22, HK-26; first satellite: HK-06); `freq` hooks (HK-09, HK-11, HK-13, HK-15) are reported as frequency within their window across seeds, not pass/fail. WS-10 sets widths and N | D12, SYS-010 |

### 8.2 Inbound proposals answered (v0.5)

| ID | From | Answer |
|---|---|---|
| P-08a-R1 | WS-01 | **Accepted with changes:** 8 polities for 10 of the 11 regions (D11, §4 rule 6, WLD-026); the starting proposal's merge (Southern Malay Peninsula + North Borneo) and Western New Guinea kept; also merged the Sahara and Sahel with Madagascar (Outremer). Applied in content; OQ-W5 closed |
| P-08a-R2 | WS-01 | **Accepted:** D12, §4 rule 7, WLD-033, canon §6 G2 column; outbound P-10-W1 |
| P-08a-D1 | WS-06 | **Accepted:** §3.6 WS-06 note |
| P-08a-D2 | WS-06 | **Accepted:** claim added (claims 20), WLD-012, canon §4.4 |
| P-08e | WS-11 | Applied in v0.4 (D10, WLD-047) |
| P-08a-C1 | WS-07 | Applied in v0.4 (D9, WLD-039) |
| P-08a1, P-08a2 | WS-08b | Applied in v0.3 (WLD-047, WLD-017) |
| P-08a-S1 | WS-08b | **Applied (v0.5, text only):** the resource layer, deposit IDs and `deposit_start.ron` cite WS-08c (§3.2, WLD-017, WLD-047, §6) |


### 8.3 Open questions

| ID | Question | Proposed resolution |
|---|---|---|
| OQ-W1 | **Closed (accepted 2026-11-27):** ConOps v0.4 allows ~20–45 macro polities; ARC-090 bench updated to 47 polities and 132 regions (WS-02 v1.1). Original question: the ARC-090 bench uses 46 polities and 100 regions; the draft has 47 polities and 132 regions (110 land, 22 sea). With the player and 4 high-fidelity AI, 42 polities are macro, above ConOps §3's "~20–40". | Accept 42 macro polities, since macro polities cost little per tick [D], and update the ARC-090 synthetic scenario to 47 polities and 132 regions (a WS-02 edit and a ConOps note, approved in the Project). Alternative: fold 2–4 DATE micro-states (Puller Islands, Fanu Rai, Gabal, Patani Baru) into their overlords. |
| OQ-W2 | **Closed (accepted):** added to WS-02 §6 in v1.1. Original question: `RegionEdge` gains an optional `chokepoint` field beyond the WS-02 §6 `{ kind, cost }` shape. | Treat it as a compatible extension (default empty) and note it in WS-02 §6 at the next revision. |
| OQ-W3 | **Open (POAM #28, with Sean).** ODIN is reachable only through the Internet Archive, which Claude's web tools cannot fetch; Sean to attach saved pages. Facts tagged [R] (European footprints, Bothnia's analog, Gabal on Palawan) were not checked against ODIN, which was unreachable from this session. | Verify when ODIN is reachable and adjust canon §5; data changes only. |
| OQ-W4 | **Closed (accepted):** names kept. Legacy OE names (Atlantica, Krasnovia, Centralia, Attica, Ellisia, Pineland) come from training environments whose release status is less clearly documented than DATE's Distribution A [R]. | Only names are used. Keep them unless review says otherwise; the swap is a data edit (WLD-048). |
| OQ-W5 | **Closed (v0.5, D-5, D-15; ConOps OQ-7):** directly held colonies are pre-created as 8 latent colonial polities (D11, WLD-026). Original question: directly held colonies (e.g. Hesperia's Guinea Coast) cannot become independent without runtime polity creation. | — |
| OQ-W6 | **Closed (accepted):** Rust exception for content-schema prototypes. The prototype is Rust; CLAUDE.md names Python or MATLAB for prototypes. | Accept the exception for content-schema prototypes, because the Rust types are the schema (ADR-0001), or move the crate to `crates/` in M4. |
