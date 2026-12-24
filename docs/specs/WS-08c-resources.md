# WS-08c — Resources & Commodities
Status: **Draft v0.5** (2026-12-24, awaiting Sean's re-approval, POAM #583; last approved: v0.4, 2026-12-10) · Parent: ConOps §3 (resources and commodities row), §4 (Solar System: off-Earth resources revealed by prospecting), §5 P-1/P-2/P-3/P-6/P-7, §6 resources row, SYS-002, SYS-004, SYS-005, SYS-006, SYS-007, SYS-008, SYS-012 · Depends on: WS-08b v0.8 (bodies and generated-body truth, `space.positions`, facilities, `extractor_view`), WS-02 v1.6, WS-03 v0.9 (§2.2–2.3, §3.1, §3.3, §3.5, §3.6, §3.10, §3.13, §6.1–6.2), WS-04 v0.8 (§3.4 `gate_orders`, §4.4, §4.6 unrest R, §6.2, §6.4), WS-05 v0.8 (§3.7, §6.3), WS-06 v0.4 (§3.4, §4.2 access a_ij, §4.3.1 clauses), WS-07 v1.2 (§3.2 `EngagementRecord.cell`), WS-11 v0.6 (§4.11.1 warheads), WS-08a v0.6 (WLD-017, WLD-035, WLD-047), WS-09 v0.3 (§4.5.5 notifications) · Last updated: 2026-12-24
Tiering: Core 27 SHALL · Full 0 SHOULD · annex: none (Full items are notes in §4.15)

Owner: WS-08c owner chat (`prompts/WS-08c.md`). Interface partner: WS-03 (rent hook, prices).

Tags: **[V]** checked against the cited source, or computed by `prototypes/ws08b-sol/sol.py` (marked "computed") · **[R]** recalled or secondary · **[D]** design choice. Every [R] and [D] number is a calibration starting point that M2(d) (§7.2) confirms or replaces.

Requirement IDs: the rows moved from WS-08b v0.5 keep their IDs (WLD-057, WLD-058, WLD-074–092; no renumbering, D-18(c)). Section numbers §4.4–§4.8, §4.10–§4.12 are kept from WS-08b v0.5, so a cross-reference "WS-08b §4.6" resolves as "WS-08c §4.6". §4.1–§4.3 and §4.9 are WS-08b's. Decision IDs D3, D4, D7 and D9 are also kept.

**v0.5 (2026-12-24; response cycle: P-08c-R1, R2, S2, S3, POAM #201):**
- **P-08c-R1 accepted:** `ResourceIncome.v_res_full`, the annuity value of a polity's deposits without the (1 − σ) factor, for WS-03's compensation and capture flows (P-03-R18) (§4.6, WLD-074).
- **P-08c-R2 applied against the proposal's interface** (WS-11 publishes its spend later): third strategic tag `fuel` on `res.hydrocarbons`, a civilian base term `units_per_gdp_base`, `gdp_demand_share` 0.2 (§4.5, §4.13; WLD-075, 120, 121).
- **P-08c-S2 accepted with changes:** generated reserves scale as median × D · min(D, D_c)² with D_c = 1.5 km, linear above. The suggested law (D_c ≈ 10 km, surface area above) fails the proposal's own consistency test: Psyche comes out ≈ 2,500× its `by_body` median and Ceres ≈ 4,400× [V: computed] (§4.4, WLD-078, 122).
- **P-08c-S3 accepted:** distance-aware D50 in `surveys.ron` (§4.8, WLD-057).
- **#201:** the date was wrong (a 1947 capability found the North Sea from 1956). Its two tags take a new `harsh` qualifier that needs `cap.arctic` (1972 technology) instead of `cap.offshore` (§4.4, §4.8, WLD-091).
- **Fixed:** §4.7 and WLD-121 said the price recursion ratio is 1 − 2/τ_p. That holds only if all demand is price-elastic; with inelastic tagged demand (already true for `critical` in v0.4) it is 1 − (1 + g)/τ_p, g the elastic share. Still stable and monotone. WLD-081 now says its fixture has g = 1. The WLD-078 load error for an over-bound candidate count, specified since v0.4, is now implemented.
- **Outbound:** P-02-K3, P-05-K3, P-11-K2 (§8.5). Core count unchanged (27 SHALL).

**v0.4 (2026-12-10; P-08c-S1 from WS-08b v0.8, approved by Sean and applied in WS-08b's PR #100 at his request so it resolves on merge):**
- `body_deposits.ron`: `max_candidates` 85 → 100; `by_body` `res.volatiles` rules for the new canonical centaurs `body.chiron` and `body.chariklo` (p_exists 1.0, median 5000, sigma_ln 0.5, cost_ratio 2.0, as Rhea and Iapetus) [D]; n_body 30 → 32.
- WS-08b's generation cap is now Σ max 34 (main belt in three zones; Hilda and Jupiter-irregular means 1.0). The §4.4 bound is therefore 32 + 2 × 34 = **100**, exactly `max_candidates`, with no headroom: content that adds a class or raises a max must raise `max_candidates` through a proposal first.
- WLD-057: Chiron (discovered 1977) and Chariklo (1997) begin unknown like Charon. WLD-078/079 and §4.12 numbers are updated: deposits ≤ 182, subjects ≤ 282, beliefs ≈ 1.24 MB at the bound.
- Still open for the WS-08c owner: P-08c-S2 (reserve scaling, binding before `res.pgm` pricing reaches gameplay; #257) and P-08c-S3 (telescopic detection thresholds; #258).
- Core count unchanged (27 SHALL).

**v0.3 (owner revision, 2026-12-09; approved by Sean 2026-12-10 with the updates below, #453; input: the realism review, Project doc `claude/WS-08c-v0.3-brief.md`; POAM #450):**
- **Sean's 2026-12-10 updates (applied in this PR):** (1) stockpiling: only high-fidelity polities' AI stockpiles in Core, preemptively where they import and longer after a shortfall; macro polities never; the player can always pay (§4.8.1). (2) Tagged demand has two terms per tag: **program spend** (fissile: weapons, reactors, production) and an **industrial-base** term, GDP × the number of tagged techs the polity has fielded (critical minerals' tech-level proxy; fissile's reactor fleet) (§4.13); `gdp_demand_share` only sets the 1955 split (fissile 0.2, critical 0.1). (3) `res.critical` is also off Earth: lunar KREEP rare earths and Psyche's cobalt-nickel (§6). Off-Earth hydrocarbons stay out: Titan's methane is propellant feedstock, carried by `res.volatiles` (D3). (4) Stockpile releases are Core (thin): stock above target is sold to the world market over `stock_release_months`, adding to world supply and lowering the price (SPR analog) (§4.13). (5) Display names "Rare earths" (`res.critical`) and "Noble metals" (`res.pgm`); He-3 becomes the broader "fusion fuels" note (Full, §4.15). (6) Content, schema and tests landed with the spec (#452 folded in); WS-08b content: a Centaur class in `gen_rules.ron` and verified Psyche sources in `bodies.ron` (P-08b-K2, accepted by Sean).
- **Diagnosis (agreed with Sean):** in v0.2 every price move came from the economy (f_g, depletion, discovery, war damage); fissile was the only strategic channel and counted owned production only (no imports, allies or colonial supply); off-Earth metals were valued in copper-equivalent, so platinum-group asteroid mining could not exist. The rent hook (D4), belief-priced prospecting and the capacity-based price loop are kept.
- **R1 applied:** `NuclearFeed` becomes `StrategicFeed { tag }` (§4.13). Supply = own production + an access-weighted share of other polities' exportable supply (WS-06 a_ij) + stockpile draw; demand = tagged spend of WS-05 and WS-11. Changed from the brief: other polities' surplus is **allocated** pro rata to access-weighted shortfall instead of being counted in full by every importer, which would let one small exporter make the whole world self-sufficient [D]. `fissile_self_sufficiency` is retired for `strategic_self_sufficiency(world, p, tag)` (P-05-K2, P-11-K1).
- **R2 applied:** new kind `res.critical` (rare earths, battery and alloy minerals; one basket, processing simplified to deposit ownership): Rent + StrategicFeed `critical`. Its demand is mostly tagged (`gdp_demand_share` 0.1 [D], §4.5), so it is small until tagged techs run. 11 new Earth tags; the large ones sit where the real deposits are (§6).
- **R3 applied:** new kind `res.pgm` (platinum-group metals; shown as "Noble metals"), on and off Earth, `t_per_unit` 1e3 (kt), price ≈ 2,700 × copper per tonne in 1955 [R]. Its world market is small (≈ 250 t/yr mine output in 1985 [V: USGS Minerals Yearbook 1985]), so a large asteroid supply lowers its own price through the existing scarcity term. 5 new Earth tags, one real-body rule (Psyche), one composition rule (Metallic). `res.critical` (shown as "Rare earths") adds two real-body rules (Moon, Psyche).
- **R4 not applied; S1 applied instead (Sean, 2026-12-09):** no per-kind exogenous price term. Each Earth deposit carries a monthly outage hazard raised by its owner's unrest (WS-04) and by fighting in its region (WS-07), which cuts capacity for a drawn fraction and duration (§4.14). Outages are exogenous to price, so the price loop's stability (§4.7) is unchanged; they hit the right polities and are notified (`wld.supply_disruption`).
- **S2 applied (Core, thin):** strategic stockpile per tag, `SetStockpileTarget { tag, months }`, bought at world price on a new WS-03 line `strategic_stockpile`, drawn automatically when supply falls short (§4.13).
- **S3–S5, He-3, producer quotas, OQ-S6: Full notes** (§4.15). The industrial-capacity source of S3 is a reserved field `industrial` on the `StrategicFeed` content type, `None` in Core content.
- **Rejected in the review (recorded, not reopened):** a rare-earth rent line, splitting metals, gold (monetary, WS-03, out), water on Earth (no environment model), antimatter (not a deposit), other exotics (WS-05 tech, not deposits).
- **New Core rows** WLD-120–124 (strategic feeds, tagged demand, PGM, outages, stockpile; IDs reserved to avoid the WS-08b crewed wave); reworded WLD-075, 076, 078, 079, 107. Two new `wld.*` kinds (§3.7). Header: Core 27 · Full 0.
- **Budget (§4.12):** 6 kinds (5 priced), ≤ 182 deposits (82 Earth + 100 off Earth, v0.4), ≤ 282 subjects, beliefs ≈ 1.24 MB at the bound, which equals the `max_candidates` ceiling (v0.3: 152, 222, 0.98 MB).
- **Content and code (#452, folded into this PR on 2026-12-10):** `kinds.ron`, `size_classes.ron`, `body_deposits.ron`, `resources.ron`, the new `strategic.ron` and `params.ron`, the `Mechanic` enum, loaders, WLD-075 validation and the M4d count tests.
- **#294 fixed:** the header now records v0.2 as approved.
- **Outbound:** P-02-K2, P-03-K2, P-04-K2, P-05-K2, P-06-K2, P-08b-K1, P-08b-K2, P-09-K1, P-11-K1, P-CON-K1 (§8.3).

**v0.2 (owner revision, 2026-12-02; POAM #142):**
- **Inbound:** P-08c-U1 (WS-09) applied: `wld.*` notification kinds (§3.7) and new Core row WLD-107. No other ledger row targets WS-08c.
- **WS-03 interface check** (§3.8): every WS-03 v0.8 input and ECO row that reads WS-08c was compared with §3.5 and §4.6–§4.7. Fixed here: the capex schedule is published as state and private shares (was one `capex_due`); `V_d` converts RC to real LCU and has T = 50 when q_d = 0 (was a division by zero); WLD-086's commodity term is n·p·e/P (as ECO-153); macro polities take e_i/P_i = 1 (rents in real RC); `extraction_va` excludes volatiles; `state_own` is read from WS-03's current value. Funding: `resource_development` and `exploration` had no funded-fraction rule, and WS-04 §3.4's gate text assumed WS-08c checks funds. Now underfunding slows progress and never rejects an order (§4.6, §4.8). Outbound P-03-K1, P-04-K1.
- **Core content gap** (answers the WS-08c half of P-08b-T1): WS-05 v0.5's Core tranche grants only `cap.isru`, so in Core content no polity could develop or discover an offshore deposit (9 of the 66 Earth tags, 6 of them unknown in 1955, incl. the North Sea of WS-03's S23 [V: computed from `resources.ron`]), discover a generated body or survey an off-Earth body, and the Core ISRU chain had no deposit to draw on. Outbound P-05-K1 asks for `cap.offshore`, `cap.orbital_spectrometry` and `cap.observatory.1` in the Core tranche (`cap.arctic` recommended alongside offshore); `cap.observatory.2/3` and `cap.lander` stay Full content (§4.8, §6).
- **Tiering pass:** all 21 rows rechecked against the Core test; all stay Core (§5 tier notes). New WLD-107 (notifications) is Core. WLD-078/WLD-079 merge considered and not made. Header: Core 22 · Full 0.
- **OQ-RC1:** no answer in #143 yet; the default (holder takes the whole rent) stays. `ExtractionRights` with `Body` scope never covers Earth deposits (P-06-K1).
- **Outbound:** P-02-K1 (register `wld.*` kinds), P-03-K1, P-04-K1, P-05-K1, P-06-K1 (§8.2).

**v0.1 (split from WS-08b v0.5, 2026-11-30; P-08b-R1, D-18(c)):**
- Moved here from WS-08b v0.5: §4.4–§4.8 (taxonomy and deposits, prices, production and the rent hook, commodity channels, prospecting), G-8 (deposit IDs), decisions D3, D4, D7, D9, the resources parts of §3, §4.10–§4.12, §6, §7, §9 and §10, and requirements WLD-057, WLD-058, WLD-074–092. Model text is unchanged except as listed below.
- WLD-057 (body visibility) moved too: discoveries are written in R2 into `resources` (WS-08b v0.5 §3.3), so their writer is this spec.
- **P-08b-A1 applied** (WS-02 §3.4, POAM #98): worldgen draws are `WorldgenRng::stream` with tag `"wld"`; the public start observation is drawn once and copied (ARC-035). WS-02 is asked to list `"wld"` as WS-08c's tag (P-02-S1).
- **P-08b-D1 applied, resources part** (WS-06 v0.2, POAM #108): `Survey` abroad needs `SurveyAccess`; `ExtractionRights` names the deposit's owner on and off Earth (§4.6); `SharedDiscovery` publishes body discoveries to parties at once and shares survey observations at σ × √2 (§4.8); `deposit_npv` is the pure function WS-06 calls (§3.6); the AI rule for `Survey` and `DevelopDeposit` is §4.8.1, called by WS-08b's `space::ai_orders`. OQ-S6 stays None (§9).
- **#119 resolved:** 63 is the derived per-world bound on off-Earth candidates (27 real-body rules + 2 × 18 generated); `max_candidates` (85) is a content-load ceiling on that bound (WLD-078).
- Explicit state: `ResourceState` gains `surveys` (running surveys and space-survey presence counters) and `body_discoveries`; v0.5 implied both. Deposit `owner` off Earth is derived in R2 from `space.facilities`, so WS-08b's R6b no longer writes it (single writer).
- Polity count ≤ 55 (ConOps v0.6, D-15) in the budget figures.

---

## 1. Purpose & scope

WS-08c owns the resource model on and off Earth: the taxonomy and deposit truth, a world commodity price per kind, the rent hook into the economy, commodity channels to every polity, and prospecting (surveys, discoveries and deposit beliefs through the one belief mechanic). WS-08b owns the bodies, the Δv graph and space operations; off-Earth production runs through WS-08b's extractor facilities.

**In (MVP):** a six-kind resource taxonomy, the `resource_tags` vocabulary and per-world deposit truth; a world commodity price block that loads on WS-03's `f_g`, with demand from GDP and from tagged programs (v0.3); the rent hook (production, depletion, rent, and its split into royalty, SOE take, private income and diverted rents); resource equity and extraction value added for WS-03 and WS-04; commodity net positions; prospecting and body discovery; strategic feeds per tag (fissile, critical minerals, fuel (v0.5)) with imports through WS-06 access and a thin strategic stockpile (v0.3, replaces the fissile-only index); per-deposit supply outages (v0.3); `wld.*` notifications.

**Full (notes, §4.15):** industrial strategic sources such as electronics (S3), civilian sector exposure to strategic shortfalls (S4), embargo premia on fungible commodities (S5), He-3 as a tech-gated kind, producer quotas and cartels, concessions (OQ-S6).

**Out:** bilateral commodity trade (one world market per kind feeds WS-03's trade stub, §4.7; strategic imports use the access matrix only for the dependency index, §4.13); input–output tables, processing-stage facilities and per-good tariffs; an environment or conservation model (a WS-04 axis hook is reserved); arable land, water on Earth, gold and exotics (D3).

## 2. Decisions

Kept from WS-08b v0.5 with their IDs; D10 is new in v0.1, D11–D13 in v0.3.

| # | Decision | Options | Trade-offs | Recommendation |
|---|---|---|---|---|
| D3 | Resource taxonomy | (a) one generic "resource rent" scalar; (b) four kinds, each driving a named mechanic (v0.2); (c) 8–12 kinds (coal, rare earths, He-3, arable land, ...); **(d) six kinds, each driving a named mechanic (v0.3)** | (a) can't express that fissile ore matters for bombs and ice matters for propellant. (b) has no strategic input but fissile and values every off-Earth metal as copper, so PGM asteroid mining can't exist. (c) adds kinds with no mechanic (He-3 needs fusion; arable land would recalibrate WS-03 agriculture). | **(d)** [D] (v0.3, Sean 2026-12-09): `hydrocarbons` (rent, commodity factor), `metals` (rent, commodity factor; on and off Earth), `fissile` (rent, strategic feed `fissile`), `critical` (rent, strategic feed `critical`; mostly tagged demand; on and off Earth), `pgm` (rent, commodity factor; on and off Earth, own small market), `volatiles` (in-space propellant only; includes Titan's methane and ethane as methalox feedstock). Hydrocarbons stay Earth-only: methane returned to Earth is worth ≈ 1.9 RC bn per Gboe, far below any return cost, so off Earth it only matters as propellant, which `volatiles` already models [D]. Validation requires each kind to list ≥ 1 mechanic (WLD-075). Deposits: Earth, one per region tag (82); off Earth, ≤ 70 candidates per world [V: computed, §4.4]. Rejected: rare-earth rent line, split metals, gold, water on Earth, antimatter, exotics (§1 Out). |
| D4 | Rent hook form | (a) a TFP multiplier on agriculture & extraction; (b) a natural-resource factor inside the sector CES; (c) **an additive rent term outside the CES, computed per deposit as quantity × (price − unit cost)** | (a) splits rent by factor shares, so there is no royalty or SOE take and no rentier effect. (b) changes ECO-010's CES and its calibration. (c) is the World Bank rent definition [V: WDI method, "difference between the price of a commodity and the average cost of producing it"], leaves ECO-010/011 untouched, and splits cleanly by owner. | **(c)** [D]. Rent = Σ_d q_d·(p_k g_d − c_k δ_d). It enters agriculture & extraction value added as an additive term (normal factor returns are already in the CES), then splits into royalty, SOE take, private capital income and diverted rents (§4.6). WS-03 §6.1 stability is argued in §4.7 and tested in M2(d) (WLD-089). |
| D7 | Belief subjects for deposits | (a) three subjects (size, grade, difficulty); (b) **size for every deposit, plus a cost-ratio subject off Earth only**; (c) size only | (a) costs ~450 subjects per polity. (c) hides off-Earth economics that real missions do discover. | **(b)** [D]: ≤ 222 subjects (v0.3; v0.2: 192) [V: computed], ≈ 0.98 MB of beliefs at 55 polities (§4.12). Earth cost ratios become known to the owner at discovery (conventional geology), a stated simplification. |
| D9 | Commodity prices | (a) price = exp(η·f_g) only; (b) **one world market per kind: f_g loading plus a scarcity term (demand vs. capacity) with partial adjustment**; (c) bilateral trade with clearing | (a) can't produce depletion-driven price rises or a glut after big discoveries. (c) is out of scope. | **(b)** [D]. A linear-stable loop (spectral radius 1 − (1 + g)/τ_p, g the price-elastic share of demand: 0.83–0.92 at τ_p = 12 months, §4.7). v0.3: supply shocks enter through capacity (D12), never as a price term, so the loop is unchanged. |
| D10 | Split boundary with WS-08b (D-18(c)) | (a) keep one spec; (b) **split at the world-state blocks: `resources` (R1 orders, R2) here, `space` (R1 orders, R5b, R6b) in WS-08b**; (c) keep prospecting in WS-08b | (a) leaves one ~600-line spec with two interface partners (WS-03, WS-07/WS-11). (c) splits one belief mechanic across two writers. (b) keeps one writer per block; off-Earth production couples through one read-only function each way. | **(b)** [D]. WS-08c reads WS-08b's `extractor_view` and `space.positions` (one tick old); WS-08b reads `resources.deposits[d].output` in R5b (same tick) for ISRU depots. |
| D11 | Strategic inputs (v0.3, R1) | (a) fissile-only index counting owned production (v0.2); (b) **one `StrategicFeed` per tag: own production + access-weighted allocation of other polities' surplus + stockpile draw, ÷ tagged demand**; (c) bilateral flows per tag | (a) ignores imports, allies and colonial supply (the UK and US drew on Congo, Canada and South Africa; France on Gabon and Niger [R]). (c) is a trade network (Out). In (b), counting each exporter's whole surplus for every importer would double-count; pro-rata allocation conserves units. | **(b)** [D]. One mechanism for fissile and critical minerals; an embargo works through WS-06's existing a_ij. Industrial sources (electronics) are a reserved field, Full (S3). |
| D12 | Supply shocks (v0.3) | (a) none (v0.2); (b) a per-kind exogenous term in ln p_k (R4); (c) **per-deposit outage hazard cutting capacity (S1)**; (d) (b) and a small (c) | (b) moves every producer's price at once with no cause and no place. (c) is geographic, caused (unrest, war), notifiable, and exogenous to price, so stability holds; price spikes follow from lost capacity. | **(c)** [D] (Sean, 2026-12-09: S1 replaces R4). |
| D13 | Stockpiles (v0.3, S2) | (a) none; (b) **target in months of tagged demand per tag, bought at world price on a budget line, drawn automatically on shortfall, and stock above target released to the world market**; (c) a full reserve market with auctions, swaps and release policy | (a) leaves the player no lever against an embargo or a price spike. (c) is more than the slice needs. | **(b)** [D], thin Core (Sean 2026-12-10: releases included). Lowering the target is the release order. US National Defense Stockpile and Strategic Petroleum Reserve analogs [R]. AI: HF only (§4.8.1); AI release on price spikes is Full. |

## 3. Interfaces

### 3.1 Content layout

```
content/maps/earth/resources.ron          [(RegionId, [tag])]   Earth resource layer (OQ-S1, accepted)
content/core/resources/kinds.ron          [ResourceKind]        taxonomy, prices, costs, rates
content/core/resources/size_classes.ron   SizeClasses           deposit priors and qualifiers
content/core/resources/body_deposits.ron  BodyDeposits          off-Earth candidates
content/core/resources/surveys.ron        [Survey]              prospecting survey types (incl. telescopic)
content/core/resources/strategic.ron      [StrategicFeed]       strategic tags: cost multiplier, units per RC of tagged spend, stockpile limits (v0.3)
content/core/resources/params.ron         ResourceParams        outage modulation, stockpile fill, AI and band constants (v0.3)
content/settings/<s>/deposit_start.ron    [(DepositId, dev)]    start development levels (OQ-S5: WS-08a owns the file and the WLD-035 header; M2(d) proposes values)
```

Map files hold physical data only and never mention polities (ARC-052).

### 3.2 Data model (sketch; Rust types are the schema, ADR-0001)

```rust
// Truth (worldgen only; immutable, ARC-011)
pub struct DepositTruth { pub size: f64, pub grade: f64, pub difficulty: f64 }          // size in kind units; barren = dry
// World state; WS-08c is the only writer (R1 order fields, R2)
pub struct ResourceState {
    pub price: Vec<Tracked>,                     // per kind, RC per unit
    pub scarcity: Vec<f64>,                      // ζ_k
    pub deposits: Vec<DepositState>,             // per deposit, dense DepositId
    pub by_polity: Vec<ResourceIncome>,          // per polity, this tick
    pub surveys: Vec<SurveyRun>,                 // running Earth surveys and space-survey presence counters (v0.1: explicit)
    pub body_discoveries: Vec<BodyDiscovery>,    // generated and late template bodies only; others are public
    pub strategic: Vec<StrategicState>,          // v0.3: per (polity, tag), dense polity-major
}
pub struct StrategicState { pub self_sufficiency: Tracked /* terms: own, imports by source polity, stockpile */,
                            pub demand: f64, pub own: f64, pub imports: f64, pub drawn: f64 /* kind units this month */,
                            pub stock: f64 /* kind units */, pub target_months: f64, pub bought: f64, pub released: f64 /* units this month */ }
pub struct DepositState { pub cum_produced: f64, pub dev: f64, pub output: Tracked, pub owner: Option<PolityId>,
                          pub dev_plan: Option<DevPlan> /* v0.2: capex in progress */,
                          pub outage: Option<Outage> /* v0.3: active supply outage, §4.14 */ }
pub struct Outage { pub cut: f64 /* share of capacity lost, 0..1 */, pub months_left: u16, pub cause: OutageCause /* hazard terms at onset */ }
pub struct DevPlan { pub capex_rc_month: f64 /* RC per funded month */, pub progress: f64 /* funded months, 0..dev_months */ }
pub struct ResourceIncome { pub rent: Tracked, pub royalty: f64, pub soe: f64, pub private: f64, pub diverted: f64, pub v_res: Tracked, pub v_res_full: Tracked /* v0.5: without (1 − σ) */, pub extraction_va: Tracked,
                            pub net_position: Vec<f64> /* per kind, units */,
                            pub capex_state: f64, pub capex_private: f64 /* v0.2: real LCU demanded this month (was capex_due) */,
                            pub exploration_due: f64 /* v0.2: real LCU demanded this month by running surveys */,
                            pub stockpile_due: f64 /* v0.3: real LCU, stockpile units delivered this month × price */,
                            pub stockpile_sales: f64 /* v0.3: real LCU, released units × price (revenue) */ }
pub struct SurveyRun { pub polity: PolityId, pub survey: usize, pub target: SurveyTarget /* Region | Deposit | Sky | Body */,
                       pub progress: f64 /* v0.2: funded months (was months_done: u16); presence months for space surveys */ }
pub struct BodyDiscovery { pub body: BodyId, pub polity: PolityId, pub tick: Tick }

// Pure functions other subsystems call
pub fn deposit_npv(view: &PolityView, d: DepositId) -> f64;            // believed NPV (§3.6); WS-06 Resources aims, AI DevelopDeposit
pub fn strategic_self_sufficiency(world: &World, p: PolityId, tag: TagIdx) -> f64;   // v0.3, replaces fissile_self_sufficiency; WS-05 P-05-K2, WS-11 P-11-K1
pub fn strategic_sources(world: &World, p: PolityId, tag: TagIdx) -> Breakdown;    // v0.3: public aggregate (own, imports by source, stock); WS-09, WS-06 Full reader
pub fn knows_body(world: &World, p: PolityId, b: BodyId) -> bool;      // WS-08b order validation, WS-09
```

WS-08b provides (read-only, WS-08b §3.2): `extractor_view(world, d) -> Option<ExtractorView { facility, owner, rate_units, c_ret }>` and `space.positions`.

`TagIdx` is the dense index of `strategic.ron` (sorted by tag ID). Content types (v0.3; §6): the `Mechanic` enum becomes `Rent | CommodityFactor | StrategicFeed { tag } | Propellant`; the tag names a `StrategicFeed { tag, name, k_cost, units_per_rc, units_per_gdp, units_per_gdp_base /* v0.5 */, stock_max_months, industrial: Option<IndustrialSource> }` entry. `industrial` is reserved for S3 (Full, §4.15): Core content must leave it `None` (load error otherwise), so porting S3 needs no interface change.

### 3.3 Stage placement (WS-02 §3.3)

| Stage | WS-08c function | Writes | Reads (stage-start) |
|---|---|---|---|
| R1 | `wld::apply_resource_order` | `resources` order fields (survey runs, development schedule, stockpile targets) | orders, `gate_orders` results |
| R2 | `wld::resources` | `resources` (prices, production, rents, discoveries, survey and capex progress); `wld.*` notifications (§3.7) | `econ.shock.f_g`, `agg.gdp`, FX, price level, funded fractions of `resource_development`, `exploration` and `strategic_stockpile` (P-03-K1, P-03-K2), ownership, clauses and access a_ij (WS-06), `rnd` capability flags and tagged spend (WS-05, P-05-K2), WS-11 tagged spend (P-11-K1), unrest R (WS-04), last tick's `engagements` cells (WS-07), `space` positions and facilities via `extractor_view` (all one tick old) |
| I1 | — | — | WS-08c pushes `Observation`s from R2; I1 applies them |

Lags: R2 uses last month's `f_g`, GDP and FX, so commodity prices respond to the global factor one month late. WS-03 R3 sees this month's rents. Space surveys count presence from last tick's positions, so an arrival in tick t counts from tick t + 1. Off-Earth capacity uses last tick's extractor state; WS-08b's R5b reads this tick's `output` for depots. Funding (v0.2): WS-03 R4 of tick t pays the demand WS-08c published in R2 of tick t, and WS-08c advances capex and survey progress by that funded fraction in R2 of tick t + 1, so progress lags payment by one month. v0.3: stockpile purchases follow the same lag (bought in t + 1 at φ_stk of tick t). Tagged demand, unrest and fighting are read one tick old, so an embargo or a war shows in self-sufficiency and outage hazards one month later.

### 3.4 Orders (WS-08c variants of `OrderKind`)

| Order | Effect | Rejected (event) when |
|---|---|---|
| `Survey { kind, target }` | Starts an Earth survey (geological, drilling) or an observatory campaign | A region of another polity without WS-06 `SurveyAccess` (P-08b-D1); capability missing; already running |
| `DevelopDeposit { deposit }` | Schedules capex with WS-03, then ramps `dev` over `dev_months` | Not the deposit's owner (§4.6, incl. `ExtractionRights`); no belief; offshore/harsh/arctic capability missing; already developed |
| `SetStockpileTarget { tag, months }` (v0.3) | Sets the polity's stock target for a strategic tag in months of its tagged demand; 0 stops buying (the stock is kept) | months < 0 or > the tag's `stock_max_months`; unknown tag; macro polity |

AI polities issue the same orders through the §4.8.1 rule. Macro polities issue none.

**Gating.** `Survey`, `DevelopDeposit` and `SetStockpileTarget` (v0.3, P-04-K2) commit budget money (the `exploration` and `resource_development` lines), so they pass through WS-04's pure `gate_orders` in R1 like every WS-03 order (WS-04 GOV-064), and WS-08c adds only range validation (P-04d).

**Funding (v0.2, P-03-K1).** No order is rejected for lack of money. Each running survey and development plan adds its monthly cost to WS-08c's demand on its line; WS-03 pays min(appropriation, demand) and publishes the funded fraction φ (as for the WS-05 lines, P-03b); progress advances by φ per month (§4.6, §4.8). An unfunded line stalls progress and raises `wld.development_stalled` (§3.7). WS-04's gate text is aligned by P-04-K1. v0.3: stockpile purchases bill `stockpile_due` on the `strategic_stockpile` line (P-03-K2) on delivery, and φ_stk scales next month's purchases (§4.13).

### 3.5 What flows to and from other workstreams

| Direction | Item | Notes |
|---|---|---|
| WS-03 → WS-08c | `f_g` (R2 draw), GDP, price level, FX `e_i`, royalty rate, WS-03's current `state_own` of agriculture & extraction (start value from WS-08a `economy.system`), corruption K, r_real + eq_premium; funded fractions φ_dev, φ_exp of `resource_development` and `exploration` (P-03-K1); φ_stk of `strategic_stockpile` (v0.3, P-03-K2) | read one tick old. Macro polities: e_i/P_i = 1 (rents in real RC, P-03-K1) |
| WS-08c → WS-03 | `ResourceIncome` per polity: rent (real), royalty, SOE take, private, diverted; private resource equity `V_res` and `V_res_full` (v0.5); extraction value added; commodity net positions (units, value); capex demand split `capex_state` / `capex_private` and survey demand `exploration_due` (real LCU per month); `stockpile_due` (v0.3) | P-03a–k (applied, WS-03 v0.4); split and funding P-03-K1 (v0.2); stockpile line and the reserved S4 hook P-03-K2 (v0.3) |
| WS-04 → WS-08c | `shocks.capital_loss` (coups, revolutions); `gate_orders` results for `Survey`, `DevelopDeposit` and `SetStockpileTarget` (P-04-K2); unrest R per polity (v0.3, outage hazard; read-only, already published, WS-04 §4.6) | WS-04 §3.4, §4.6, WS-03 §2.3 |
| WS-08c → WS-04 | diverted resource rents, inside WS-03's corruption-rents amount (`rents` channel); policy-map rows for the royalty rate and two budget lines | P-04a–c (applied) |
| WS-05 → WS-08c | capability flags (`cap.offshore`, `cap.arctic`, `cap.observatory.{1,2,3}`, `cap.orbital_spectrometry`, `cap.lander`); tagged spend per (polity, strategic tag), real RC per month, and the count of fielded techs carrying the tag (v0.3) | WS-05 §3.7. Core content needs `cap.offshore`, `cap.orbital_spectrometry`, `cap.observatory.1` (P-05-K1). Tagged spend: P-05-K2 |
| WS-11 → WS-08c | tagged spend per (polity, tag), real RC per month: warhead production (v0.3); O&S spend as `fuel` (v0.5, not yet published, so 0 until then) | P-11-K1, P-11-K2 |
| WS-07 → WS-08c | last tick's `EngagementRecord.cell` (fighting in a land region raises its deposits' outage hazard, v0.3) | read-only, already published (WS-07 §3.2); no proposal |
| WS-08c → WS-02/WS-09 | `wld.*` notification kinds (§3.7); `SetStockpileTarget` order; strategic feed breakdowns (v0.3) | P-08c-U1 applied; registration P-02-K1; v0.3 P-02-K2, P-09-K1 |
| WS-08c → WS-05/WS-11 | `strategic_self_sufficiency` per (polity, tag) (v0.3; replaces `fissile_self_sufficiency`) and the tag's `k_cost` from `strategic.ron` | P-05b (applied, WS-05 §3.7, RND-094); generalized by P-05-K2, P-11-K1 |
| WS-06 ↔ WS-08c | `SurveyAccess`, `ExtractionRights`, `SharedDiscovery` (`has_clause`, `extraction_rights`); `owner(world, r)`; `deposit_npv` for `Resources` aims; access a_ij (v0.3, strategic imports, §4.13); `strategic_sources` for the AI's use of export controls (Full) | P-06a, P-08b-D1; P-06-K2 (v0.3) |
| WS-08b ↔ WS-08c | WS-08b → WS-08c: bodies and generated-body truth (size, composition), `extractor_view`, `space.positions` (presence for space surveys). WS-08c → WS-08b: `resources.deposits[d].output` (volatiles to depots), `knows_body` | D10 |
| WS-08a → WS-08c | regions (coastal attachment), `deposit_start.ron` | WLD-017, WLD-035, WLD-047 |

### 3.6 `deposit_npv` (for WS-06, P-08b-D1)

`deposit_npv(view, d)` = max(0, 12·q̂·m)·a(T, r) − capex_remaining, all from the viewer's beliefs: S = belief mean of ln S (exp), g = 1, δ = qualifier difficulty (Earth) or the believed cost ratio (off Earth), current price p_k, dev = 1, q̂ and m per §4.6, T = S/(12 q̂) capped at 50 years, a(T, r) as in §4.6, and capex_remaining per §4.6 Development (0 if developed). No belief → 0 [D]. It reads only `PolityView`, so it is safe for the AI (WS-02 P-02-D2).

### 3.7 Notifications (v0.2, P-08c-U1; SYS-012, WS-02 P-02-R4)

WS-08c raises notifications only through the WS-02 contract (kind, severity, subject, audience, tick, source `"wld"`, breakdown link or same-tick event); display text is WS-09 content. This table is the registration request to WS-02 (P-02-K1; the two v0.3 kinds: P-02-K2). Bands are edge-triggered and re-arm after the value leaves the band by the hysteresis shown [D]. Kinds about deposits or surveys are batched: one notification per kind, polity and tick, whose payload lists the subjects. Macro polities raise none; they still receive the public kind.

| Kind | Raised when (for polity x) | Severity | Audience | Breakdown link or event | Interrupt default | Tier |
|---|---|---|---|---|---|---|
| `wld.survey_completed` | a survey of x completes and pushes its observations (§4.8), incl. a space survey's 6th presence month | Info | Own | the deposit belief's new mean and σ | selectable | Core |
| `wld.deposit_discovered` | a survey of x (or a `SharedDiscovery` party's) creates x's first belief on a deposit | Info | Own | the new belief | ● selectable | Core |
| `wld.body_discovered` | a body enters x's `knows_body` set by x's telescopic discovery or a `SharedDiscovery` party's (not by publication or date) | Info | Own | `BodyDiscovery` entry | selectable | Core |
| `wld.development_completed` | a deposit of x reaches dev = 1 | Info | Own | the deposit's `output` | selectable | Core |
| `wld.development_stalled` | the funded fraction of x's `resource_development` or `exploration` line falls below 0.5 while x has a plan or survey running (re-arm at 0.6) | Warning | Own | the line's funded fraction (WS-03) | ● selectable (D-2 "warning bands") | Core |
| `wld.price_band` | the world price p_k of a kind rises above 1.5 p̄_k or falls below 0.67 p̄_k (re-arm at 1.4 and 0.72) | Warning if x is a net importer of k on a rise or a net exporter on a fall, else Info | Public | p_k breakdown (base, global factor, scarcity) | ● selectable | Core |
| `wld.order_rejected` | a `Survey`, `DevelopDeposit` or `SetStockpileTarget` of x is rejected (ARC-022) | Warning | Own | the binding constraint | — | Core |
| `wld.supply_disruption` (v0.3) | an outage starts on a deposit x owns (§4.14) | Warning | Own; and Public when the outages starting this tick remove ≥ 5% of world capacity Ŝ_k of a kind [D] | the outage (cut, months, hazard terms) and Ŝ_k's `outage` term | ● selectable (D-2 "warning bands") | Core |
| `wld.strategic_shortfall` (v0.3) | x's self-sufficiency for a tag with demand > 0 falls below 0.5 (re-arm at 0.6) [D] | Warning | Own | the tag's self-sufficiency breakdown (own, imports by source, stock) | ● selectable | Core |

WS-08c has no Critical kind. ● = suggested on by default (WS-09 owns defaults). Every warning band in this spec maps to a kind above (WLD-107).

### 3.8 WS-03 interface check (v0.2)

Every WS-03 v0.8 input row (§2.2–2.3) and ECO row that reads WS-08c, against this spec. "OK" = same formula, units and stage.

| Item | WS-03 v0.8 | WS-08c | Result |
|---|---|---|---|
| Rent term in Y_ext | §3.1, ECO-150: Y_ext = Y*_CES,ext(1 + gap) + ρ_i, per-kind breakdown | §4.6: ρ_i real LCU, per-kind and per-deposit breakdown (WLD-083) | OK |
| `resource_royalty` | §3.5, ECO-151: ρ·τ·(1 − c_div K), firm-level, outside the panel | §4.6 split, c_div = 0.4 = c_leak | OK |
| SOE take | §3.6 `soe_resource_take`, ECO-151 | §4.6: ρ(1 − τ)σ(1 − c_div K); σ = WS-03's current `state_own` | OK; v0.2 names the line and the σ source. WS-03's ordinary SOE profit on agriculture & extraction must use Y*_CES only, or the rent is booked twice (ECO-151 tests it; M2(d) item 6) |
| Diverted rents | §3.6, ECO-155: `resource_diversion` = `ResourceIncome.diverted` | §4.6 | OK |
| Private rent | ECO-151 capital income; §3.5 payout in Ret_g | §4.6 | OK |
| `V_res` | §3.5, ECO-152: W_hh += P·V_res, real; r = r_real + eq_premium | §4.6 | **Fixed v0.2:** V_d now converts RC to real LCU (e_i/P_i) and sets T = 50 years when q_d = 0 (was a division by zero) |
| `extraction_share` | §2.2, ECO-155: min(1, extraction_va / Y_ext) | §4.6, WLD-058 | OK; v0.2 states volatiles are excluded (no price) |
| NX and reserves | §3.10, ECO-153: NX_comm = Σ n_k p_k e_i/P_i in NX and FX reserves | §4.7, WLD-086 | **Fixed v0.2:** WLD-086's term read n·p; now n·p·e/P as ECO-153 |
| Import prices | §3.4: c_m and w_k from net imports | §4.7 publishes n_k in units and value | OK (WS-03 derives c_m, w_k) |
| Capex | §2.3: "capex schedule (state and private shares)"; §3.1 private share = investment, state share = `resource_development` | v0.1 published one `capex_due` | **Fixed v0.2:** `capex_state` = σ share, `capex_private` = 1 − σ (§4.6). No funded-fraction rule existed for `resource_development` or `exploration` → **P-03-K1** |
| Macro rents | §3.13, ECO-154: y = y_nr + ρ_i; pb includes (royalty + SOE)/y | ρ_i used e_i/P_i, which macro polities don't carry | **Fixed v0.2:** macro e_i/P_i = 1 (real RC); WS-03 confirms in **P-03-K1** |
| `f_g` | §3.3, ECO-023: no direct loading | §4.5, §4.7 | OK |
| Capital loss | §3.1: dev falls in the same tick | §4.6 | OK |
| Archetype D, S11/S22/S23, world-rent band | §6.1 rows, §6.2 S22/S23 | §7.2, WLD-089 | OK; S23's North Sea type needs `cap.arctic` in Core content since v0.5 (granted, WS-05 v0.6) |
| Stub | §6.0: WS-08c rents from the archetype D stub (0 for A–C) in "economy alone" | WLD-089 runs with resources live (M2(d)) | OK: different batches |

## 4. Model

§4.1–§4.3 (world generation, Δv edges, windows) and §4.9 (space operations) are in WS-08b.

### 4.4 Resources: taxonomy, tags, deposits

| Kind | On / off Earth | Mechanics | Unit |
|---|---|---|---|
| `res.hydrocarbons` | on | Rent; CommodityFactor; StrategicFeed `fuel` (v0.5) | Gboe |
| `res.metals` | on, off | Rent; CommodityFactor | Mt Cu-eq |
| `res.fissile` | on, off | Rent; StrategicFeed `fissile` (§4.13; v0.2 NuclearFeed) | kt U |
| `res.critical` (v0.3; shown as "Rare earths") | on, off | Rent; StrategicFeed `critical` (rare earths, battery and alloy minerals as one basket; processing concentration simplified to deposit ownership) | kt REO-eq (rare-earth-oxide-equivalent value) |
| `res.pgm` (v0.3; shown as "Noble metals") | on, off | Rent; CommodityFactor (own small market, so a large off-Earth supply lowers its own price, §4.5) | kt |
| `res.volatiles` | off | Propellant (ISRU: depot stock, WS-08b §4.9.4) | Mt |

**Tag grammar** (the vocabulary of WS-08a's resource layer): `<kind>.<size class>[.<qualifier>]*`, kind without the `res.` prefix. Size classes come from `size_classes.ron` per kind (hydrocarbons: minor, major, giant, supergiant; metals, fissile, critical and pgm: minor, major, giant). Qualifiers: location (`offshore`, `arctic`, `harsh` (v0.5: rough water far offshore), `easy`), which set the base difficulty and the WS-05 capability needed; and knowledge (`suspected`, `unknown`; default known), which sets the 1955 public belief (§4.8). Unknown kinds, size classes or qualifiers are load errors. Offshore fields attach to the coastal land region, because sea zones are never owned (WLD-010).

**Deposits and IDs (WS-08b v0.5 G-8).** One deposit per Earth tag and one per matching off-Earth rule. Truth comes from `WorldgenRng::stream("wld", deposit_id, purpose)` (P-08b-A1). Deposit IDs are built from content text, never from list positions, so reordering or inserting tags or rules re-keys nothing (SYS-007). Earth: `deposit.<region stem>.<tag>` (e.g. `deposit.arabia_gulf.hydrocarbons.giant.offshore`); if the same tag repeats within a region, the 2nd and later copies get `#2`, `#3`, … in file order. Off Earth: `deposit.<body stem>.<kind stem>` (one rule per body and kind). Generated bodies: `deposit.<generated body stem>.<kind stem>`, one per `by_composition` rule matching the body's composition (at most 2 per composition in the default content).

**Deposit truth.** With probability p_dry the deposit is barren (size = 0.001 × median); otherwise ln S ~ N(ln median, σ). Grade g ~ LogNormal(0, grade_sigma). Difficulty δ = Π qualifier difficulty × LogNormal(0, 0.2). Off-Earth: exists with p_exists, S as above, and the cost ratio ln(δ/g) ~ N(ln cost_ratio, 0.5).

**Reserve size of generated bodies (v0.5, P-08c-S2).** A `by_composition` median is for a 1 km body. For diameter D (from WS-08b's generated-body truth) it is multiplied by D · min(D, D_c)², D_c = `composition_knee_km` = 1.5 [D]: the whole volume of a small body, then linearly with D, because only a shrinking share of a large body is worth extracting. A 60 km metallic body gets 13.5 kt of noble metals (v0.4: 21,600 kt) against Psyche's `by_body` 20 kt. Check (WLD-078): every composition rule at a real body's diameter is within 10× of that body's `by_body` median [V: computed; `arc_m4d.rs` checks D_c = 1.5, and the passing range computed from the same content is ≈ 1.1–1.9 km]. Rocky bodies are left out of the check (the Moon is 47× and Mars 92× over): their `by_body` medians are crustal deposits of a planet-sized body, and the only Rocky bodies generated are vulcanoids of at most 5.7 km.

**Candidate bound.** Off-Earth candidates per world ≤ n_body + m × Σ_classes max, where n_body is the number of `by_body` rules, m the most `by_composition` rules matching one composition, and Σ max the WS-08b generation cap: 32 + 2 × 34 = 100 for the v0.4 content (v0.3: 30 + 2 × 20 = 70; v0.2: 27 + 2 × 18 = 63) [V: computed, `sol.py`]. v0.3 added three real-body rules (Psyche pgm and critical, Moon critical); Metallic matches 2 composition rules (metals, pgm), as Carbonaceous does, so m stays 2. v0.4 adds the Chiron and Chariklo volatiles rules (P-08c-S1), and WS-08b v0.8 raised Σ max to 34. A Metallic critical (cobalt) rule was left out so m stays 2 [D]. Content whose bound exceeds `max_candidates` (100 since v0.4; the default content sits exactly at it) fails to load, which keeps beliefs inside the §4.12 budget whatever content adds (#119).

### 4.5 World commodity price (per kind with `CommodityFactor` or `Rent`)

```
D_k,i(t) = θ_k · exp(−h_k·years) · ι_i Y_i(t−1) · (p_k(t−1)/p̄_k)^(−ε_k)          GDP demand of polity i
          + T_k,i(t−1) + B_k,i(t−1)                                                tagged demand and stockpile purchases (v0.3, §4.13; v0.5: incl. civilian base demand)
Ŝ_k, S_k  += Σ_i rel_k,i(t−1)                                                stockpile releases add to world capacity and supply (v0.3)
D_k(t)   = Σ_i D_k,i(t);   θ_k set at worldgen so Σ_i GDP demand_k,i(0) = s_k · Ŝ_k(0), s_k = `gdp_demand_share` (v0.3)
Ŝ_k(t)  = Σ_d q̂_d                                                                  capacity (u = 1), deposits with an owner
ζ*_k    = (1/ε_k) · ln(D_k / Ŝ_k)
ζ_k(t)  = ζ_k(t−1) + (ζ*_k − ζ_k(t−1)) / τ_p                                       τ_p = 12 months [D]
ln p_k  = ln p̄_k + η_k · f_g(t−1) + 2·tanh(ζ_k / 2)                                soft bound: scarcity moves p by at most ×e²
```

Breakdown of p_k: base, global factor, scarcity. ι_i is a content intensity multiplier per archetype (default 1). Scarcity is measured against capacity, not realized output, so shut-ins (low u) don't feed back into the price. D_k and Ŝ_k carry breakdowns: D_k by GDP, tagged and stockpile terms; Ŝ_k by deposit with one `outage` term for capacity lost to outages (§4.14) and one `stock release` term.

**Tagged demand (v0.3).** T_k,i is polity i's demand dem_i for the strategic tag carried by kind k, in kind units (§4.13; one kind per tag, WLD-075); kinds without a tag have T = 0. s_k = 1 for metals and pgm, so their demand is as in v0.2. Fissile s = 0.2 and critical s = 0.1 [D]: s only sets the 1955 split; afterwards fissile demand is driven by programs and the fielded reactor fleet, and critical demand by the industrial base (GDP × fielded tagged techs), so rare-earth demand stays small until magnet-era and other tagged techs are fielded (NdFeB ≈ 1983 [R]) (§4.13). If tagged demand at tick 0 differs from (1 − s_k)Ŝ_k(0), ζ starts away from its target and converges at the §4.7 rate; M2(d) sets s_k so the 1955 transient is small (§7.2 item 9). **Civilian base demand (v0.5, P-08c-R2).** A tag with `units_per_gdp_base` > 0 (fuel) counts most civilian use inside dem_i, so the GDP term carries only the rest, and nothing is counted twice. It follows the GDP term's law (same intensity decline and price elasticity), so the price response of civilian demand is as in v0.4: base_civ in month t uses that month's p_k (set earlier in R2, §4.5) and Y_i one tick old, and D_k(t) takes T_k,i(t−1), so price reaches demand with the GDP term's one-tick lag. For such a kind θ_k is set so that Σ_i GDP demand_k,i(0) = max(s_k · Ŝ_k(0), Ŝ_k(0) − Σ_i base_i(0)), with s = 0.2 for hydrocarbons [D]: θ takes up the seed's capacity draw, so ζ starts at 0 unless the base alone exceeds 0.8 Ŝ. The size of the start transient, with program fuel added, is checked at M2(d) (§7.2 item 12). B_k,i is i's stockpile purchase (§4.13). Both enter D_k,i, so the §4.7 allocation and Σ n = 0 hold unchanged.

### 4.6 Production and the rent hook

**Owner.** Deposit d's owner i is the region owner on Earth (WS-06 `owner(world, r)`) and the owner of the extractor holding it off Earth (WS-08b `extractor_view`). Where WS-06 `extraction_rights(world, d)` names a holder, the holder is the owner instead, on or off Earth (P-08b-D1) [D]: on Earth the holder takes the whole rent and its own split, the share-1 case of the post-MVP concession (OQ-S6; OQ-RC1 keeps this default in v0.2). A clause with `Body` scope covers only that body's off-Earth deposits; a `Body` scope never names an Earth deposit (P-06-K1). WS-08c writes `owner` in R2; an owner change takes effect from the tick after it happens.

Per deposit d of kind k with owner i, monthly:

```
q̂_d = (r_k/12) · (S_d − cum_d) · dev_d · (1 − cut_d)          capacity; off Earth also ≤ the extractor's rate_units (WS-08b §4.9.4); cut_d = active outage share, else 0 (v0.3, §4.14)
m_d = p_k · g_d − c_k · δ_d − c_ret,d                           unit margin; c_ret = return-logistics cost off Earth (WS-08b `extractor_view`)
u_d = σ(m_d / (0.25 · c_k · δ_d))                               smooth shut-in (logistic)
q_d = u_d · q̂_d;   cum_d += q_d                                 depletion: cum_d ≤ S_d always
ρ_d = q_d · m_d                                                 rent (RC); breakdown: volume × margin per deposit
ρ_i = Σ_{d∈i} ρ_d · e_i / P_i                                   real LCU for WS-03; macro polities: e_i/P_i = 1 (real RC, v0.2, P-03-K1)
```

Kinds without `Rent` (volatiles) produce q_d = q̂_d with no margin, rent or shut-in; WS-08b adds 0.9 × q_d of propellant to the extractor's depot in R5b.

**Split** (τ = royalty rate, a WS-03 tax; σ = WS-03's current `state_own` of agriculture & extraction, one tick old; K = corruption; c_div = 0.4 [D], the same as WS-03's c_leak):

| Flow | Amount | Goes to |
|---|---|---|
| Royalty | ρ·τ·(1 − c_div K) | WS-03 revenue line `resource_royalty` |
| SOE take | ρ·(1 − τ)·σ·(1 − c_div K) | WS-03 revenue line `soe_resource_take` |
| Diverted | ρ·(τ + (1 − τ)σ)·c_div K | WS-03 corruption-rents amount → WS-04 private goods (`rents`) |
| Private | ρ·(1 − τ)(1 − σ) | business-equity income of households: WS-03 adds it to the capital income of the panel households holding equity in agriculture & extraction (then taxes it per household), and to the equity return of the five wealth groups (P-03j) |

The four flows sum to ρ exactly. In WS-03, agriculture & extraction output becomes Y_ext = Y*_CES,ext·(1 + gap) + ρ_i (only the above-normal return is added; unit costs pay the factors already in the CES). Effects: exporters gain GDP, revenue and FX reserves when f_g > 0; in autocracies diverted rents buy coalition loyalty without leaking public spending (the rentier effect, through WS-04's existing selectorate mechanics); revenue becomes procyclical with f_g (a resource-curse channel); a price collapse turns into deficits and, through WS-03 §3.7, into slowly building debt pressure.

**Extraction value added (for WS-04 OQ-G11).** WS-08c publishes extraction_va_i = Σ_{d∈i} p_k g_d q_d · e_i/P_i (real LCU, per-kind breakdown) over kinds with a price (volatiles excluded, v0.2): the deposit's full output value, both the rent and the unit costs that pay CES factors. WS-03 publishes `extraction_share` = min(1, extraction_va / Y_ext) to WS-04, which uses it to split agriculture & extraction owners between Landowners and Industrialists. The diverted-rents part of WS-04's Rents is `ResourceIncome.diverted` (P-04b), already published.

**Resource equity.** Private rent is a return on business equity, so its capitalized value belongs in household wealth. Per deposit, V_d = max(0, (1 − τ)(1 − σ) · 12 ρ_d · e_i/P_i) · a(T_d, r) (real LCU; the e_i/P_i factor is explicit since v0.2), with annuity factor a(T, r) = (1 − e^(−rT))/r, r = WS-03's r_real + eq_premium, and T_d = (S_d − cum_d)/(12 q_d) years, capped at 50 [D]; T_d = 50 when q_d = 0 (then ρ_d = 0 and V_d = 0, so the cap only avoids a division by zero, v0.2). WS-08c publishes V_res,i = Σ_{d∈i} V_d (real LCU, with a per-deposit breakdown). Applied in WS-03 v0.4 (P-03j): V_res is a separate equity line in W_hh, earning its payout (the private rent flow) rather than r_E, held through the groups' equity shares e_g, with ΔV_res counted in Gain_g, and subject to the same offshore share φ_off. An `f_g` windfall then makes top, equity-heavy groups richer through asset-price gains, and resource oligarchs gain clout through WS-04's wealth-weighted institutions, with no new WS-04 rule. Unowned or state-owned rents add nothing (σ = 1 → V = 0).

**Full-value equity (v0.5, P-08c-R1).** WS-08c also publishes V_res_full,i = Σ_{d∈i} max(0, (1 − τ) · 12 ρ_d · e_i/P_i) · a(T_d, r), the same annuity value without the (1 − σ) factor, with a per-deposit breakdown, so V_res = (1 − σ) · V_res_full per polity. WS-03 uses it to value what a change in the state share moves (P-03-R18).

**Development.** `DevelopDeposit` charges capex = capex_months × (believed monthly output at u = 1) × p̄_k (RC), priced on the polity's **belief** of S, not the truth, so a bad estimate wastes money (P-1). It is fixed at the order and spread over `dev_months` funded months: `DevPlan.capex_rc_month` = capex / dev_months. Each month WS-08c publishes the demand in real LCU at the current e_i/P_i: `capex_state` = σ × that amount (budget line `resource_development`) and `capex_private` = (1 − σ) × it (agriculture & extraction investment, always funded [D]). Progress advances by φ = σ·φ_dev + (1 − σ) per month, where φ_dev is last month's funded fraction of `resource_development` (P-03-K1); capex is complete when progress reaches `dev_months` (v0.2). Then dev ramps linearly to 1 over `dev_months`. Start levels come from the setting (`deposit_start.ron`, OQ-S5; default 0). Conquest transfers a deposit with its `dev`; a `DevPlan` still in progress is cancelled and its paid capex is lost [D] (v0.2). A WS-04 `capital_loss` shock in polity i multiplies the `dev` of every deposit i owns by (1 − capital_loss), in the same R2 tick that WS-03 destroys that share of sector capital: extraction capacity is capital too.

**Strategic self-sufficiency (v0.3).** v0.2's fissile index (owned production ÷ program demand) is generalized per tag, with imports and stockpiles, in §4.13. WS-05 and WS-11 apply it as a cost multiplier 1 + k_cost(1 − self-sufficiency), k_cost = 1.0 for fissile as before (P-05b, RND-094, FRC-100; P-05-K2, P-11-K1).

### 4.7 Commodity channels to every polity, and stability

Each polity's consumption is allocated from actual world supply: C_k,i = S_k · D_k,i / D_k. Net position n_k,i = q_k,i − C_k,i (Σ_i n = 0 exactly). v0.3: D_k,i includes tagged demand and stockpile purchases (§4.5), so a stockpile purchase is an import in NX; a release enters the seller's q (n_k,i = q_k,i + rel_k,i − C_k,i), an export. The world pool ignores access; access acts only on the strategic dependency index (§4.13), a stated simplification [D] (embargo premia on prices are Full, S5). WS-03 receives n·p_k as commodity exports or imports. They enter NX (the §3.2 gap) and FX reserves (§3.10), and the import price enters the §3.4 import-price term with weight equal to the commodity share of imports. So an `f_g` shock reaches:

- **exporters:** rents (GDP, revenue, private income, diverted rents), NX and reserves up;
- **importers:** NX down (demand), import-price pass-through (cost push), reserves down.

Decided in WS-03 v0.4 (P-03f, OQ-S2): `f_g` has **no direct loading**, and reaches economies only through the channels above (WS-03 ECO-023). World comovement that isn't about commodities comes from a **separate non-commodity world factor `f_w`, with λ_w = 0.3** on ε_π and ε_d; its innovations correlate with `f_g`'s at ρ_gw = 0.3 (WS-03 §3.3, ECO-022). M2(d) tunes λ_w and ρ_gw against total comovement.

**Stability (R-2).** (1) Price loop: with capacity independent of price and g the price-elastic share of D_k, ζ* = c − gζ near equilibrium (linear regime), so ζ(t+1) = ζ(t)(1 − (1 + g)/τ_p) + const. That is monotone and stable for any τ_p ≥ 2 (0.833 at 12 with g = 1; 0.908 with g = 0.1), and the tanh bound only lowers the gain. Using realized output instead would put the logistic supply response inside the loop, with gains around −26 near shut-in, which oscillates unless τ_p > 13. Capacity is used for that reason. (2) Rents are bounded by capacity and depletion; the price by the soft bound. (3) The new WS-03 terms are additive and bounded, so ECO-012's Solow identity and the §3.14 damping still hold. (4) v0.3 terms: outages change Ŝ_k exogenously (they don't depend on p_k), program demand doesn't depend on p_k (it only lowers g), civilian base demand is the price-elastic part of T (v0.5), and stockpile purchases enter D_k one tick old and are bounded by the target gap ÷ `stock_fill_months`, so the price recursion keeps its coefficient 1 − (1 + g)/τ_p; outages and purchases are inputs to it, not feedback. Purchases do respond to price through the funded fraction φ_stk (budget cost), which can only lower them. Releases depend on stock and target only, so they are exogenous inputs too. (5) The residual risk is debt spirals in exporters after a price collapse. That is intended behavior (WS-03 §0), but it must stay inside §6.1, so M2(d) adds exporter-archetype rows (P-03h). WLD-089 requires every WS-03 §6.1 row to pass with resources on.

### 4.8 Prospecting and discovery (P-2)

**Subjects.** One `ln S` subject (scale `Log`) per deposit; one `ln(δ/g)` subject (scale `Linear`) per off-Earth deposit. `SubjectIdx` is assigned at worldgen in deposit-ID order.

**Prior.** A two-component mixture: the barren component (weight p_dry or 1 − p_exists, at the dry size) and the size distribution. It is the same distribution truth is drawn from, so beliefs are calibrated.

**Start (tick 0).** Known Earth deposits: every polity gets the prior plus one public observation (σ = 0.3). The observation is drawn once from `WorldgenRng::stream("wld", deposit_id, P_PUBLIC)` and copied to every polity, never re-drawn (ARC-035, P-08b-A1). Suspected: prior only. Unknown: `None` for everyone. Off Earth: `None`.

**Body visibility.** Template bodies are public at start unless `discovered` is later than the start (WS-08b G-1a); those, and every generated body, start unknown to every polity. A polity knows a body once it is in `body_discoveries` for that polity, 12 months after anyone's discovery (publication) [D], or from January of a template body's `discovered` year. With a WS-06 `SharedDiscovery` clause, the discoverer's parties get their own entry in the same tick (P-08b-D1). `knows_body` evaluates these rules.

**Surveys** (`surveys.ron`). Each completed survey pushes one `Observation` per covered subject: value = truth × exp(N(0, σ)) in natural units, noise σ on the belief's scale (WS-02 P-02e). Noise draws use stream `{tag: "wld", entity: polity << 16 | deposit, purpose}`. With `SharedDiscovery`, each party also receives the same observation value with noise σ × √2 (no new draw) (WS-06 §4.3.1).

| Survey | Covers | σ size / cost | Discovery | Prerequisite |
|---|---|---|---|---|
| Geological | every deposit in a region | 0.8 / — | p 0.5 per unknown deposit | own region, or WS-06 `SurveyAccess` from the owner; offshore/harsh/arctic need the capability |
| Drilling | one deposit | 0.3 / — | — | belief exists; same access rule |
| Telescopic | the sky, per year | — | generated and late template bodies: p = 1 − exp(−(D/D50)²), D50 by observatory tier, distance, composition and class (below) | `cap.observatory` |
| Orbital | every candidate on a body | 0.9 / 0.8 | p 0.8 per candidate (creates the belief) | a spacecraft with a survey sensor at the body's hub for 6 consecutive months; the body known |
| In situ | one deposit | 0.4 / 0.3 | — | a lander at the Surface node for 3 months |
| Sample | one deposit | 0.15 / 0.1 | — | an outpost on the deposit, or a sample-return mission |

**Telescopic detection (v0.5, P-08c-S3).** Reflected flux ∝ D² / (r² Δ²), so

```
D50 = d50[tier] · c_comp · c_class · (r Δ) / (r_ref (r_ref − 1)),   Δ = max(|r − 1|, Δ_min)
```

with r the semimajor axis in AU (the parent's for a moon) and, from `survey.telescopic.detection` [D]: d50 = 55, 14, 3.5 km for tiers 1–3 (3 magnitudes per tier); r_ref 2.7; Δ_min 0.5; c_comp Stony 0.85, Carbonaceous 1.5, others 1; c_class vulcanoid 100 (glare), Jupiter and Saturn irregulars 0.25 (targeted searches of a planet's surroundings), Mars moonlet 3 (glare of the planet), others 1. At tier 1 a 10 km body at 2.3 AU has ≈ 10% per year if Stony and ≈ 3% if Carbonaceous, and a 60 km one is found most years; Chiron has ≈ 1.0% and Chariklo ≈ 0.8%, so one survey a year from 1955 finds them over 10 years early with probability ≈ 12% and ≈ 23% [V: computed]. One telescopic campaign per polity runs at a time (§3.4 "already running"), and the AI runs none (§4.8.1). Known simplification: bodies inside 1 AU other than vulcanoids are too easy.

**Offshore dates (v0.5, #201).** `cap.offshore` is a 1947 capability, which let a geological survey find the North Sea from 1956 (historically gas 1965, oil 1969). Its two tags are `harsh`: they need `cap.arctic` (`civ.offshore.g2`, 1972 technology, researchable earlier), at the same difficulty as `offshore`. A player surveying yearly finds them within about two years of holding it. An AI owner surveys once a decade (§4.8.1) and so finds them later, which M2(d) watches.

Space surveys run automatically while a qualifying spacecraft stays at the node: no order is needed. WS-08c counts presence in `surveys` from stage-start `space.positions` (WS-08b). Deposit beliefs stay private except through `SharedDiscovery`. Nothing here writes `Truth` (ARC-011).

**Funding (v0.2, P-03-K1).** Earth and telescopic surveys cost `cost` (RC, `surveys.ron`) spread over `months`; each month WS-08c adds cost/months at the current e_i/P_i to `exploration_due`, and `SurveyRun.progress` advances by last month's funded fraction φ_exp of the `exploration` line. A survey completes when progress reaches `months`. Space surveys cost nothing here (the mission pays) and advance by presence months.

**Capability flags in Core content (v0.2, P-05-K1).** The survey and development rules above are Core code. Which flags a Core-content world can grant is WS-05's Core tranche: with P-05-K1, offshore development and discovery, telescopic discovery at observatory tier 1 and orbital surveys run in the slice. `cap.observatory.2/3` and `cap.lander` are Full content: until a Full line grants them, D50 uses tier 1 and the in-situ survey is never available; sample surveys still run from an outpost. If WS-05 declines a flag, its rows stay Core (tested on fixture content) and that path is inert in Core content.

**4.8.1 AI rule (D2, P-08b-D1).** `resources::ai_orders(view, ctx)` is called by WS-08b's `space::ai_orders` (WS-06's `"spc"` entry) and returns WS-06 §4.9.4's default: a geological `Survey` of each own region once per 10 years; `DevelopDeposit` when `deposit_npv` > 0 and the funded `resource_development` line allows it [D], i.e. last month's φ_dev ≥ 0.9 and the new plan's state share fits inside the line's unspent appropriation (v0.2). v0.3 (Sean, 2026-12-10): only high-fidelity polities' AI stockpiles; macro polities never do, which keeps poor states out (§4.10). Target per tag = `ai_stock_months_shock` (12 [D]) if self-sufficiency fell below the shortfall band's low edge (0.5) in the last `ai_shock_window` months (60 [D]); else `ai_stock_months` (6 [D]) if self-sufficiency computed without the stock was below `ai_stock_below` (0.8 [D]) in any of the last 12 months; else 0. The AI never lowers a target it has set (no AI releases in Core); affordability acts through φ_stk, since an underfunded line buys less. Issued only when the target changes. Releasing into price spikes and weighing embargo risk by relations are Full (§4.15, P-06-K2 (b)).

### 4.10 Macro tier (P-7, SYS-006)

Deposits, prices and rents run per deposit regardless of tier (they are world state), so resource endowment needs no reduced form. Macro polities issue no `Survey`, `DevelopDeposit` or `SetStockpileTarget` orders; their deposits keep producing at their current `dev` and have outages like any deposit (v0.3; unrest R is published for macro polities, WS-04 §4.6). Their strategic state is computed (own production is exported through the allocation, §4.13); their program term is whatever WS-05's macro form publishes (0 if none), their industrial-base term uses their GDP and fielded-tech count where WS-05 publishes one, and their stock stays 0. Macro polities' deposit beliefs follow WS-02's macro belief rules; WS-08c adds none.

### 4.11 Explainability and RNG

- `Tracked`: prices (world), world demand and capacity (world), deposit output (`Owner::Deposit`), rent per polity with per-kind and per-deposit terms, `V_res`, `V_res_full` (v0.5), `extraction_va`.
- v0.3 `Tracked`: per (polity, tag) self-sufficiency (terms own, imports by source polity, stockpile); world D_k and Ŝ_k with their v0.3 terms; the outage hazard per deposit is `Lazy` (base, unrest, war).
- Worldgen: `WorldgenRng::stream("wld", deposit_id, purpose)` with purposes `P_TRUTH_SIZE, P_TRUTH_GRADE, P_TRUTH_DIFF, P_PUBLIC` (P-08b-A1). Runtime: tag `"wld"` (discoveries, survey noise; v0.3 outages with purposes `P_OUTAGE_ONSET, P_OUTAGE_CUT, P_OUTAGE_LEN`, entity = deposit index). Every key includes the entity and, through the factory, the tick. WS-08b uses tag `"spc"` (P-02-S1 makes `"wld"` WS-08c's in `TAGS`).

### 4.12 Performance and memory (SYS-008, ARC-091)

WS-08c's R2 shares WS-08's 5 ms per tick (WS-02 §5); WLD-099 (WS-08b) checks the WS-08 total.

| Work | Estimate [D] |
|---|---|
| R2 resources: ≤ 182 deposits (v0.4) × ~40 flops (v0.3: outage draw), 5 price kinds × ≤ 55 polities, ≤ 100 survey runs; strategic allocation 3 tags × 55 × 55 ≈ 9,100 flops | ≪ 0.1 ms |

Snapshot: `resources` ≈ 115 kB (v0.2: ≈ 80 kB): 5 prices + 10 world demand/capacity, ≤ 182 deposit outputs (v0.4; the 115 kB figure was computed for 152 and is not recomputed) with cum, dev, owner and `DevPlan` (16 B) and `Outage` (16 B), 55 × {rent, V_res, extraction_va} as `Tracked` at ≈ 240 B, 55 × 3 `StrategicState` (≈ 290 B each with its `Tracked`), 55 `V_res_full` (v0.5: ≈ 29 kB more in all, so ≈ 144 kB; P-02-K3), plus plain split fields, survey runs and discoveries [D: computed]. Deposit truth ≈ 17 kB lives in `Truth`.

Beliefs: ≤ 282 subjects (82 Earth + 2 × 100 off Earth) × 55 polities × ~80 B ≈ 1.24 MB [D: computed] (v0.4; v0.3: 222, 0.98 MB; v0.2: 192, 0.84 MB). The bound equals the `max_candidates` ceiling. WS-02's memory row is updated by P-02-K2 and P-02-S3; P-02-S4 (non-binding) would store off-Earth beliefs for the 6 high-fidelity polities only.

### 4.13 Strategic feeds and stockpiles (v0.3; R1, R2, S2)

A **strategic tag** g (`strategic.ron`) is carried by exactly one kind (`StrategicFeed { tag }`; Core content: `fissile` on `res.fissile`, `critical` on `res.critical`, `fuel` on `res.hydrocarbons` (v0.5)). Per tag and polity, each month in R2, after production q_d (§4.6):

```
own_i   = Σ_{d∈i, kind carries g} q_d                                kind units this month
dem_i   = units_per_rc_g · (spend5_i,g + spend11_i,g)                program term: tagged spend of WS-05 and WS-11, real RC, one tick old
        + units_per_gdp_g · Y_i · n_i,g                              industrial-base term: GDP (real RC bn, annual rate) × fielded techs carrying g (WS-05)
        + base_civ_i,g                                               v0.5 civilian base: units_per_gdp_base_g · exp(−h_k·years) · ι_i Y_i · (p_k/p̄_k)^(−ε_k)
gap_i   = max(0, target_months_i · dem_i − stock_i)
want_i  = φ_stk,i · gap_i / stock_fill_months                        stockpile request; φ_stk one tick old (P-03-K2); fill 12 months [D]
base_i  = min(own_i, dem_i)                                          own output covers own demand first
dom_i   = min(own_i, dem_i + want_i)                                 ... then own stock purchases
x_i     = own_i − dom_i                                              exportable surplus
req_i   = dem_i + want_i − dom_i                                     request abroad
f_j     = min(1, x_j / Σ_m a_mj · req_m)    (0 if the sum is 0)      share of requests j can serve
imp_ij  = a_ij · req_i · f_j                                         allocation: Σ_i imp_ij ≤ x_j
imp_i   = min(req_i, Σ_j imp_ij)
use_i   = min(dem_i − base_i, imp_i)                                 imports cover current demand before the stock
bought_i = (dom_i − base_i) + (imp_i − use_i)                        units into the stock
draw_i  = min(stock_i, dem_i − base_i − use_i)                       automatic draw on shortfall
rel_i   = max(0, stock_i − target_months_i · dem_i) / stock_release_months      release of stock above target (3 months [D])
stock_i += bought_i − draw_i − rel_i
ss_i    = (base_i + use_i + draw_i) / dem_i;   ss_i = 1 when dem_i = 0
```

a_ij is WS-06's access (§4.2 there; one tick old): an `Embargo` by j makes a_ij = 0, so j's surplus no longer reaches i, and a `TradePreference` raises it. The allocation is one pass: surplus left unallocated by the `min` caps is not redistributed [D]. ss_i ∈ [0, 1] by construction. It is `Tracked` with the terms own (base/dem), imports by source polity j (use_i × imp_ij / Σ_j imp_ij ÷ dem) and stockpile (draw/dem), which sum exactly. With no imports and no stock this is v0.2's fissile index exactly (WLD-120). The colonial and allied supply of the brief's diagnosis follows: a colony's own deposits are its metropole's while it holds the region; a latent colonial polity or an ally is a source j through a_ij.

**Two demand terms (Sean, 2026-12-10).** Programs (weapons, reactors in development and production, magnet lines) are spend; the installed base (a fielded reactor fleet, an economy using magnets, superalloys and batteries) scales with GDP and the number of tagged techs the polity has fielded, a tech-level proxy for the industrial base. Each tag sets both coefficients (fissile both; critical mostly the industrial term) [D, content; M2(d) item 11]. WS-05 and WS-11 publish spend and counts, not units (P-05-K2, P-11-K1).

**Fuel (v0.5, P-08c-R2).** The tag `fuel` on `res.hydrocarbons` gives oil the same imports, stockpile and index, so an embargoed or blockaded importer runs short, which the world pool alone never does (§4.7). Its demand is WS-11's O&S spend published as tagged spend (`units_per_rc` 0.01 Gboe per RC bn: fuel ≈ 2–3% of O&S at ≈ 2.5 RC bn per Gboe refined [D]; 0 until WS-11 publishes) plus the civilian base (`units_per_gdp_base` 2e-4 Gboe per month per RC bn of annual GDP, ≈ 0.55 of 1955 capacity at a world GDP near 1,300 RC bn [R]; M2(d) tunes it). `units_per_gdp` = 0 and `k_cost` = 0: no tech or warhead carries the tag, and its effect is WS-11's cap on the fuel forces can draw, min(1, ss_fuel / 0.3) of need (WS-11's rule, P-11-R5 and P-11-K2). `stock_max_months` 12 [D]. A kind whose tag has a base term needs `gdp_demand_share` < 1 (load error otherwise, WLD-075). The civilian economy is not cut by a low ss_fuel in Core (S4 is Full).

**Units and money.** dem_i enters world demand as T_k,i, bought_i as B_k,i and rel_i as world supply (§4.5), so purchases raise the world price one month later and count as imports in NX (§4.7). WS-08c publishes `stockpile_due_i` = bought_i · p_k · e_i/P_i (real LCU) on the `strategic_stockpile` line; it is billed on delivery and WS-03 pays min(appropriation, demand) as for the other WS-08c lines (P-03b rule, P-03-K2). An underfunded month lowers φ_stk and so next month's purchases; no order is rejected for money. Releases earn `stockpile_sales_i` = rel_i · p_k · e_i/P_i, which WS-03 books as non-tax revenue (P-03-K2). rel_i also counts in i's exportable surplus x_i for the strategic allocation.

**Stock rules [D].** The stock is in kind units and has no carrying cost. Lowering the target is the release order: the excess is sold over `stock_release_months` (the SPR case: release into a price spike to lower it). A fall in demand also makes stock exceed target and releases it, as governments sold surplus stockpile material [R]. A target of 0 sells the whole stock. A conquered region moves no stock; a polity that dies (WS-02 R7) loses its stock.

**Cost multiplier.** WS-05 multiplies the dev and unit cost of techs and components carrying tag g by 1 + k_cost,g · (1 − ss_i,g); WS-11 does the same for warheads. k_cost comes from `strategic.ron` (fissile 1.0, as P-05b's k_fis; critical 0.5 [D]) (P-05-K2, P-11-K1).

**Readers.** `strategic_self_sufficiency(world, p, g)` returns ss; `strategic_sources(world, p, g)` returns the public breakdown (own, imports by source, stock), which WS-09 shows and WS-06's Full export-control rule reads (P-06-K2). The industrial source of a tag (S3) is the reserved `industrial` field: `None` in Core content, so own_i counts deposits only.

### 4.14 Supply outages (v0.3; S1, replaces R4)

Each Earth deposit with dev > 0 and an `outage` rule for its kind can suffer an outage (strike, flood, accident, unrest). In R2, before production:

```
λ_d  = λ0_k · (1 + k_R · R_o) · (1 + k_W · W_r)          monthly hazard; o = owner, r = the deposit's region
W_r  = 1 if any of last tick's EngagementRecords (WS-07) has cell r or a control change in r, else 0
onset ~ Bernoulli(1 − e^(−λ_d))                           only if no outage is active
cut  ~ Beta(α_k, β_k);   len = clamp(round(exp(N(ln L_k, σ_L,k))), 1, len_cap) months
```

R_o is the owner's unrest (WS-04 §4.6, ∈ [0, 1], one tick old). While active, the outage multiplies q̂_d by (1 − cut) (§4.6); `months_left` counts down after each month's production and the outage ends at 0. Draws use stream `{tag: "wld", entity: deposit index, purpose: P_OUTAGE_ONSET | P_OUTAGE_CUT | P_OUTAGE_LEN}` and nothing else, so prices and orders never change the draws (SYS-002). Off-Earth deposits have no outages in Core [D] (WS-08b's `supply_fraction` already scales their output). Defaults [D]: λ0 = 0.002 per month for hydrocarbons and fissile, 0.004 for metals, critical and pgm (mining strikes are more frequent); cut Beta(2, 3), mean 0.4; L = 3 months, σ_L = 0.8; k_R = 4 (unrest 0.6 → hazard × 3.4); k_W = 9 (fighting in the region → × 10); len_cap = 36. M2(d) item 10 calibrates them.

Lost capacity lowers Ŝ_k, so the scarcity term raises p_k: a 1979-style price spike now comes from a revolution's unrest hitting a supergiant field, and the price breakdown shows it through Ŝ_k's `outage` term. Because outages don't depend on p_k, the §4.7 stability argument is unchanged. Each onset raises `wld.supply_disruption` (§3.7).

### 4.15 Full notes (v0.3; no requirement rows)

Ported after M8 behind the v0.3 interfaces; Core defaults in brackets.

- **S3 Industrial strategic sources.** A tag's supply may include industrial capacity: first tag `electronics` (WS-05 Compute capability lines), supply = own capacity + access-weighted foreign capacity, through the same §4.13 allocation. Higher-order goods are differentiated and learning-curve-driven, so they enter as a dependency index, never as a price block. [Core: `industrial: None`, a load error if set.]
- **S4 Civilian exposure.** WS-03 sector TFP × (1 − k_s(1 − ss_g)), intensity rising by content over time. [Core: WS-03's reserved hook reads k_s = 0, P-03-K2 (b).]
- **S5 Embargo premium for fungible commodities (oil).** Importer price × (1 + premium × share of its supply from embargoing producers), decaying as cargoes reroute. [Core: one world price per kind.]
- **AI use of export controls on strategic tags** (P-06-K2 (b)): the AI weighs a target's dependence on its own exports (`strategic_sources`) when setting trade policy. [Core: WS-06's existing policy rule.]
- **Fusion fuels** (Sean, 2026-12-10: broader than He-3) as a tech-gated-demand kind: He-3 from lunar regolith and giant-planet atmospheres, zero demand unless a fusion line that burns it is `Proven` in the world; deuterium is abundant in seawater and needs no deposit. Atmospheric mining of the giant planets comes with it. **Producer quotas and cartels:** `SetOutputCap` plus a WS-06 clause. **AI stockpile releases into price spikes.** **Several kinds per tag.** **Concessions and nationalization** (OQ-S6).

## 5. Requirements

Verification: **P** = prototype check in `prototypes/ws08b-sol/sol.py`; **M2** = M2(d) batch run (§7.2); **M4** = `sim-core` test named `wld_NNN_*`; **R** = grader review. Determinism, explainability and the WS-08 time budget are WLD-099 (WS-08b).

| ID | Requirement | Acceptance criterion (testable) | Trace | Ver. | Tier |
|---|---|---|---|---|---|
| **Discovery and body visibility** ||||||
| WLD-057 | Generated bodies, and template bodies discovered after the start, SHALL begin unknown; other template bodies SHALL be public. | At tick 0, every polity's view lists every template body except Charon, Chiron and Chariklo, and no generated body. A generated body appears in a polity's view only after a telescopic discovery, a `SharedDiscovery` partner's discovery (same tick) or the 12-month publication lag. With no survey at all, Charon appears in every view in 1978-01, Chiron in 1977-01 and Chariklo in 1997-01 (v0.4). v0.5: telescopic discovery follows §4.8 (D50 within 1e-12 of the formula; p falls with distance and rises with size and tier), and with one tier-1 survey a year from 1955 each Sun-orbiting late template body is found over 10 years early with probability ≤ 0.25. | P-1, P-2, WS-08b G-1a | M4 | Core |
| **Resources** ||||||
| WLD-075 | The taxonomy SHALL have exactly the six kinds, each with ≥ 1 mechanic; every `StrategicFeed` mechanic SHALL name a `strategic.ron` tag carried by no other kind; the code SHALL name no kind or tag (v0.3). | Default content: 6 kinds, 3 strategic tags (v0.5). A tag with `units_per_gdp_base` > 0 on a kind with `gdp_demand_share` ≥ 1 is one error. Fixtures each rejected with one error: a kind with `mechanics: []`; `StrategicFeed { tag: "unobtainium" }`; two kinds carrying one tag; a `StrategicFeed` entry with `industrial: Some(..)` (reserved, §4.15). CI grep finds no `res.` ID and no `strategic.ron` tag as a string literal in `crates/*/src/` (ARC-010). | D3, D11, P-6 | M4 | Core |
| WLD-076 | Resource tags SHALL follow the grammar. | The 82 default tags load (v0.3: 66 + 11 critical + 5 pgm). A fixture with `oil.giant`, `metals.supergiant` and `hydrocarbons.major.underwater` reports exactly 3 errors naming kind, size class and qualifier. A tag on a sea zone is rejected (WLD-010). | §4.4 | M4 | Core |
| WLD-077 | Earth deposit truth SHALL follow the prior. | 10⁴ seeds, `hydrocarbons.giant`: barren share within p_dry ± 0.01; among the rest, mean ln S within 0.02 and σ within 3% of content. Deposit truth depends only on (seed, deposit ID) (ARC-034 pattern). Reordering the tags of a region, or inserting a new tag before existing ones, leaves every existing deposit's ID and truth bit-identical. | P-1, SYS-005, SYS-007 | M4 | Core |
| WLD-078 | Off-Earth candidates SHALL follow `body_deposits.ron` within the content bound. | Every real-body rule creates one candidate; a generated Metallic body gets a metals and a pgm candidate with medians = content × D · min(D, D_c)² (v0.5). Every composition rule at a real non-Rocky body's diameter is within 10× of that body's `by_body` median. Over 10⁴ seeds, candidates per world ≤ the §4.4 bound (100 for default content, v0.4; v0.3: 70). A fixture whose bound exceeds `max_candidates` fails to load with one error naming both numbers. | §4.4, #119 | M4 | Core |
| WLD-079 | Belief subjects SHALL stay within budget. | Default content, any seed: deposits ≤ 182 (82 + 100) and subjects ≤ 282 (82 + 2 × 100) (v0.4; v0.3: 152 and 222). | §4.12, WS-02 §5 | P, M4 | Core |
| WLD-080 | Start beliefs SHALL follow knowledge qualifiers. | At tick 0: a `known` deposit has `Some` for every polity with an identical belief (one `P_PUBLIC` draw, ARC-035); a `suspected` one has the prior for all; an `unknown` one (West Siberia) is `None` for all; every off-Earth subject is `None`. | §4.8 | M4 | Core |
| **Price and rent hook** ||||||
| WLD-058 | Extraction value added SHALL be published per polity for WS-03's `extraction_share`. | Unit: extraction_va_i = Σ p_k g_d q_d e_i/P_i within 1e-12, with per-kind terms summing exactly (ARC-041); a polity with no producing deposit has 0; extraction_va ≥ ρ_i whenever every margin is ≥ 0. | §4.6, WS-04 OQ-G11 | M4 | Core |
| WLD-074 | Private resource equity SHALL be published per polity and match the annuity formula. | Unit: V_d equals max(0, (1 − τ)(1 − σ)·12ρ_d·e_i/P_i)·a(T_d, r) within 1e-12, with T capped at 50 and T = 50 at q_d = 0 (no NaN, ARC NaN guard); σ = 1 → V_res = 0 and V_res_full unchanged; V_res,i = Σ V_d within 1e-9 rel (ARC-041 breakdown). v0.5: V_res = (1 − σ) · V_res_full within 1e-9 rel, and V_res_full has the same breakdown. Two-polity exporter test (WLD-085 setup): f_g +2σ held 24 months raises the exporter's V_res vs. f_g = 0. | §4.6, WS-03 §3.5 | M4 | Core |
| WLD-081 | The price SHALL follow §4.5, with breakdown base + global factor + scarcity summing exactly. | Unit: given inputs, ln p within 1e-12; ARC-041 sum check. f_g = 0 and D = Ŝ held: p = p̄ for 120 months. Spectral check: with all demand price-elastic (g = 1), a step in D converges monotonically with ratio 1 − 2/τ_p ± 1e-9 per month (linear regime; 1 − (1 + g)/τ_p in general, v0.5). | §4.5, P-3 | M4 | Core |
| WLD-082 | Production SHALL obey capacity, shut-in and depletion. | Unit: q = σ(m/(0.25cδ))·q̂ within 1e-12; over a 1,260-tick run, cum_d ≤ S_d and S_d − cum_d never negative; with m = 0, u = 0.5. | §4.6 | M4 | Core |
| WLD-083 | Rent per deposit and per polity SHALL be q·margin, with breakdowns. | ρ_i = Σ ρ_d · e_i/P_i within 1e-9 rel; the polity rent breakdown has one term per owned producing deposit and sums exactly (ARC-041). | §4.6, SYS-004 | M4 | Core |
| WLD-084 | The rent split SHALL be exact. | 10⁴ random (τ, σ, K): royalty + SOE + diverted + private = ρ within 1e-12 rel; K = 0 → diverted = 0; σ = 1, τ = 0 → private = 0. | §4.6 | M4 | Core |
| WLD-085 | A positive f_g SHALL be a windfall for exporters and a loss for importers. | Two-polity world (exporter: one `hydrocarbons.giant.easy` at dev 1; importer: none), shocks off except f_g held at +2σ for 24 months vs f_g = 0, same seed: the exporter's rent, GDP, treasury revenue and FX reserves are all higher; the importer's NX and reserves are lower and its π is higher. Signs hold in 200/200 seeds with shocks on. | §4.7, WS-03 §3.3 | M2, M4 | Core |
| WLD-086 | Commodity flows SHALL conserve and reach WS-03. | Σ_i n_k,i = 0 within 1e-9 rel every month; WS-03's NX and reserve breakdowns contain a commodity term equal to n·p·e/P per polity within 1e-9 rel (ECO-153; v0.2 fixed the unit). | §4.7, WS-03 ECO-153 | M4 | Core |
| WLD-087 | Development SHALL ramp after funded capex, priced on belief, gated by capability. | `DevelopDeposit` on an offshore deposit without `cap.offshore` is rejected; with it, dev = 0 until capex completes, then rises linearly to 1 over `dev_months`; capex equals the formula using the belief mean of S (not truth) within 1e-9; `capex_state` + `capex_private` = capex/dev_months × e/P each month, split σ : 1 − σ (1e-12). Funding (P-03-K1): with σ = 1 and φ_dev = 0.5 held, capex completes after 2 × `dev_months`; with φ_dev = 0 it never completes, no order is rejected and `wld.development_stalled` is raised once. | §4.6, P-1, WS-03 §2.3 | M4 | Core |
| WLD-088 | Ownership changes, extraction rights and capital-loss shocks SHALL move rents and capacity. | A region transferred at tick t: from t + 1 its deposits' rents go to the new owner, with `dev` unchanged. Unowned regions produce 0. An `ExtractionRights` clause naming j on deposit d at tick t: from t + 1, d's rent and split are j's and the region owner's `DevelopDeposit` on d is rejected (P-08b-D1). A WS-04 `capital_loss` of 0.3 at tick t gives every deposit of that polity `dev` × 0.7 at t (within 1e-12), and no other polity's deposits change. | §4.6, WS-04 §3.3, WS-06 §4.3.1 | M4 | Core |
| WLD-089 | WS-03 stability SHALL hold with resources on. | M2(d): every WS-03 §6.1 row passes for archetypes A, B, C with the default Earth tags, plus the exporter archetype D rows (P-03h); zero `ClampHit`. | R-2, ECO-130 | M2 | Core |
| **Prospecting** ||||||
| WLD-090 | Surveys SHALL push observations with the content σ, and beliefs SHALL converge. | A drilling survey pushes one observation with noise_sigma = 0.3; with a `SharedDiscovery` clause, the party receives the same value with noise_sigma = 0.3·√2. 20 successive drilling surveys on one deposit: belief σ(ln S) < 0.1 and \|mean − ln S_true\| < 3σ in ≥ 95% of 500 seeds. A barren deposit's dry-component weight exceeds 0.9 after 3 drilling surveys in ≥ 90% of seeds. | P-2, ARC-013 | M4 | Core |
| WLD-091 | Discovery SHALL create beliefs and never touch truth; surveys abroad SHALL need access. | A geological survey of the British Isles by its owner with `cap.arctic` discovers its unknown `harsh` deposit (v0.5) with frequency 0.5 ± 0.03 over 2,000 seeds; with only `cap.offshore`, or neither, 0. The same survey ordered by another polity is rejected without `SurveyAccess` and accepted with it (DIP-022). `blake3(truth)` is identical before and after (ARC-011). | P-1, WS-06 DIP-022 | M4 | Core |
| WLD-092 | Space surveys SHALL run by presence. | A spacecraft with an orbital sensor at `node.moon.low` for 6 consecutive months creates Moon candidate beliefs (p 0.8 each) and pushes observations with σ (0.9, 0.8); leaving after 5 months pushes none. | §4.8 | M4 | Core |
| **Strategic feeds, outages and stockpiles (v0.3)** ||||||
| WLD-120 | Strategic self-sufficiency SHALL follow §4.13 per (polity, tag), with other polities' surplus allocated through WS-06 access. | Unit: every §4.13 line within 1e-12; ss ∈ [0, 1]; the breakdown (own, imports by source, stock) sums to ss exactly (ARC-041); Σ_i imp_ij ≤ x_j within 1e-12. Three-polity fixture, all a = 1: A own 10 and dem 0, B and C own 0 and dem 10 → ss_B = ss_C = 0.5 (not 1). A embargoes B (a_BA = 0) at tick t → from t + 1 ss_B = 0 and ss_C = 1. dem = 0 → ss = 1. With no imports and no stock, ss = min(1, own/dem), v0.2's fissile index, within 1e-12. dem = `units_per_rc` × tagged spend + `units_per_gdp` × Y × n_fielded + civilian base (v0.5, §4.13) within 1e-12; fielding one more tagged tech raises dem by `units_per_gdp` × Y. | D11, R1, WS-06 DIP-014 | M4 | Core |
| WLD-121 | Tagged demand and stockpile purchases SHALL enter world demand and the commodity allocation (§4.5, §4.7). | Unit: θ_k gives Σ_i GDP demand_k,i(0) = s_k · Ŝ_k(0), or max(s_k · Ŝ_k(0), Ŝ_k(0) − Σ_i base_i(0)) for a kind with a base term (v0.5), within 1e-12; D_k's breakdown (GDP, tagged, stockpile) sums exactly. Fixture: `res.critical` tagged spend 0 for 300 months, then a step: shocks off: before the step the scarcity term is ≤ 0 every month; after it p rises monotonically, and the month-on-month ratio of Δζ is 1 − (1 + g)/τ_p ± 1e-6 as ζ → 0 (g = elastic share of D_k; v0.5). Σ_i n_k,i = 0 within 1e-9 rel every month with purchases on, and a purchase lowers the buyer's n by the bought units. | R2, D9 | M4 | Core |
| WLD-122 | Platinum-group metals SHALL be a kind of their own on and off Earth, so an off-Earth supply moves only its own price. | A generated Metallic body has a `res.pgm` candidate with median = content × D · min(D, D_c)² (v0.5). Fixture at steady state, shocks off: adding a developed off-Earth pgm deposit with capacity 50% of Earth pgm capacity and margin > 0 lowers p_pgm after 60 months by ≥ 15% vs. a control run on the same seed, and leaves p_metals bit-identical. Its return cost uses `t_per_unit` 1e3 (WS-08b `extractor_view`). | R3, D3 | M4 | Core |
| WLD-123 | Supply outages SHALL follow §4.14. | Unit: λ_d and its terms (base, unrest, war) within 1e-12. 10⁴ deposit-months at R = 0, W = 0: onset frequency within 3 s.e. of 1 − e^(−λ0); at R = 0.5 the frequency ratio matches (1 + 0.5 k_R) within 3 s.e.; a fixture engagement in the region gives (1 + k_W). During an outage q̂ = (1 − cut) × the no-outage q̂ within 1e-12; it ends after `len` months; no onset while active; off-Earth deposits never have one. Same seed → identical outage sequence; changing p_k or any order leaves every draw unchanged. WLD-081's spectral check passes with outages on. Ŝ_k's breakdown carries the `outage` term. | D12, S1, SYS-002 | M4 | Core |
| WLD-124 | Strategic stockpiles SHALL fill toward target, bill on delivery and draw on shortfall (§4.13); the AI SHALL use the §4.8.1 rule. | `SetStockpileTarget { critical, 12 }` with dem 1/month, ample own surplus, φ_stk = 1: stock after 12 months = 12·(1 − (11/12)^12) within 1e-9; `stockpile_due` = bought · p · e/P within 1e-12; φ_stk = 0.5 held halves purchases. An embargo removing every import with stock S and shortfall h per month keeps ss = 1 for ⌊S/h⌋ months, then the draw empties the stock. Release: stock 12, target lowered to 0 → rel = 4 per month for 3 months (`stock_release_months` 3), Ŝ_k and S_k rise by rel, the seller's n rises by rel and `stockpile_sales` = rel · p · e/P, all within 1e-12; p_k falls vs. a control run. months > `stock_max_months` or a macro polity → `wld.order_rejected`. AI fixtures: an HF polity with ss without stock 0.7 in the last 12 months → one order with `ai_stock_months`; after ss < 0.5 within 60 months → `ai_stock_months_shock`; a macro polity never orders; the AI never lowers its own target. | D13, S2, P-03-K2 | M4 | Core |
| **Notifications** ||||||
| WLD-107 | WS-08c SHALL raise the §3.7 `wld.*` notifications through the WS-02 contract, edge-triggered with hysteresis (new v0.2, P-08c-U1). | Fixtures: a completed drilling survey raises one `wld.survey_completed` for its owner; two discoveries in one tick raise one batched `wld.deposit_discovered` listing both; p_k crossing 1.5 p̄ raises `wld.price_band` once (Warning for a net importer, Info for an exporter), not again until p_k < 1.4 p̄ and back above 1.5 p̄; a rejected `DevelopDeposit` raises `wld.order_rejected`; v0.3: two outages starting in one tick on deposits of one owner raise one batched `wld.supply_disruption`, and one removing ≥ 5% of Ŝ_k also raises the Public one; ss for a tag falling 0.55 → 0.45 → 0.55 → 0.45 raises one `wld.strategic_shortfall` (re-arm at 0.6); macro polities raise none; every kind carries source `"wld"` and a breakdown link or event. | P-08c-U1, SYS-012, ARC-027 | M4 | Core |

Tier notes (v0.2, owner pass against README § Tiering): all 22 rows are Core. v0.3: the five new rows are Core (Sean, 2026-12-09: R1–R3 Core, S1 Core, S2 Core thin); all 27 rows Core.
- **Rent hook and prices (WLD-058, 074, 081–086, 089):** the slice's WS-03 archetypes, the archetype D rows and S22/S23 (WS-03 §6.1–6.2) and the G1/G2 world-rent band fail without them; WLD-058 and WLD-074 feed Core WS-03 and WS-04 rows with computed values (README rule 3).
- **Taxonomy, tags, truth, start beliefs (WLD-075–077, 080):** worldgen of every Earth deposit; no cheaper surrogate passes WLD-085/089.
- **Off-Earth (WLD-078, 079, 092):** ConOps §3 puts off-Earth deposits and prospecting in Core, and WS-08b's Core extractors and ISRU depots (WLD-096) read deposit beliefs and `output`, with `cap.isru` in WS-05's Core tranche. A surrogate (no off-Earth candidates) would leave the Core ISRU chain with nothing to extract. WLD-092's path needs `cap.orbital_spectrometry` in Core content (P-05-K1). WLD-079 stays a separate row: it is the SYS-008 budget check and already has an M4d test; merging it into WLD-078 was considered and not done.
- **Body discovery (WLD-057):** `knows_body` gates WS-08b's Core `BuildFacility` validation, and WS-08b generates bodies in Core (WLD-052–056); without discovery they would be dead weight. The telescopic path needs `cap.observatory.1` in Core content (P-05-K1); tiers 2–3 are Full content.
- **Development, ownership, prospecting (WLD-087, 088, 090, 091):** S23 (discovery windfall) and the P-2 belief mechanic need them; `ExtractionRights` comes from WS-06's Core `Resources` war aim (DIP-057).
- **Notifications (WLD-107, new):** Core like the other owners' notification rows (SYS-012; WS-09 §3.2 marks the WS-08c notification gap Core).
- **v0.3 rows (WLD-120–124):** WLD-120 replaces the Core fissile index that RND-094 and FRC-100 already read, so it can't be cheaper than Core; WLD-121 and WLD-122 keep the price block conserving and stable (WLD-086, WLD-089) with the two new kinds in Core content; WLD-123 is the only Core source of supply shocks for M2(d)'s S11 and the G2 commodity rows; WLD-124 is the player's one lever against an embargo, and without it WLD-120's embargo path has no Core counterplay. Cheaper surrogates considered: a per-kind price term (R4, rejected by Sean in favor of S1); no stockpile (fails the counterplay test).

## 6. Content/data

| File | Schema (`deny_unknown_fields`) | Draft entries |
|---|---|---|
| `maps/earth/resources.ron` | `[(RegionId, [tag])]` | 51 regions, 82 tags (v0.3: +5 regions, +16 tags) |
| `core/resources/kinds.ron` | `ResourceKind { id, name, unit, mechanics, on_earth, off_earth, price_ref, cost_ref, fg_loading, demand_elasticity, intensity_decline, extraction_rate, dev_months, capex_months, t_per_unit: Option<f64>, gdp_demand_share, outage: Option<OutageRule { hazard, cut_alpha, cut_beta, len_median, len_sigma }> }` (`t_per_unit` required: tonnes per kind unit, `None` where there is no off-Earth use; v0.3 adds the last two, both required; `mechanics` uses `StrategicFeed { tag }` in place of `NuclearFeed`) | 6 |
| `core/resources/size_classes.ron` | `SizeClasses { classes: [SizeClass { kind, id, median, sigma_ln, p_dry, grade_sigma }], dry_fraction, qualifiers: [Qualifier { id, difficulty, requires }], knowledge }` | 16 classes, 4 location qualifiers (v0.5: `harsh`) |
| `core/resources/body_deposits.ron` | `BodyDeposits { by_body, by_composition, composition_knee_km, max_candidates }` (v0.5) | 32 + 7 rules (v0.4) |
| `core/resources/strategic.ron` (v0.3) | `[StrategicFeed { tag, name, k_cost, units_per_rc, units_per_gdp, units_per_gdp_base, stock_max_months, industrial: Option<IndustrialSource { capability }> }]` | 3 (v0.5) |
| `core/resources/params.ron` (v0.3) | `ResourceParams { outage_k_unrest, outage_k_war, outage_len_cap, stock_fill_months, stock_release_months, ai_stock_months, ai_stock_months_shock, ai_shock_window, ai_stock_below, shortfall_band: (f64, f64), disruption_public_share }` | 1 |
| `core/resources/surveys.ron` | `Survey { id, target: Region\|Deposit\|Sky\|Body, requires, months, cost, sigma_size, sigma_cost, p_discover, detection: Option<Detection { d50_km, ref_au, min_delta_au, composition, by_class }>, note }` (v0.5: `detection`, required for Sky only) | 6 |
| `settings/<s>/deposit_start.ron` | `[(DepositId, dev)]`; first 6 lines carry the setting's disclaimer and a `Provenance tags:` line (WS-08a WLD-035); values tagged `Orchestra`, plus [R] where they follow real 1955 production; WS-08a WLD-017 validates it (deposit exists, dev ∈ [0, 1], one entry per deposit, no `unknown` deposits, unlisted = 0) | — (WS-08a commits; M2(d) proposes values) |

All defaults live in content; the code holds formulas only (ARC-010). `prototypes/ws08b-sol/schema.py` checks these files with WS-08b's. **Core content:** all entries (6 kinds, 82 tags, 39 body rules, 6 surveys, 3 strategic tags). The flags these entries require come from WS-05's Core tranche: `cap.offshore`, `cap.orbital_spectrometry` and `cap.observatory.1` are asked for there (P-05-K1); `cap.arctic` (recommended then, granted since WS-05 v0.6) is needed by the `arctic` and `harsh` tags; `cap.observatory.2/3` and `cap.lander` are Full content, so the in-situ survey is inert in Core content (§4.8).

**v0.3 content** (committed in this PR, #452; values [D] unless tagged; M2(d) tunes them, §7.2):

| Kind | unit | price_ref (RC bn/unit) | cost_ref | fg_loading | ε | h | r | dev / capex months | t_per_unit | gdp_demand_share | outage (λ0, Beta, L, σ_L) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hydrocarbons | Gboe | 1.9 | 0.6 | 1.0 | 0.25 | 0.010 | 0.02 | 36 / 24 | None | 0.2 (v0.5) | 0.002, (2, 3), 3, 0.8 |
| metals | Mt-eq | 0.95 | 0.6 | 0.6 | 0.4 | 0.008 | 0.025 | 48 / 30 | 1e6 | 1.0 | 0.004, (2, 3), 3, 0.8 |
| fissile | kt U | 0.02 | 0.012 | 0.2 | 0.3 | 0.0 | 0.03 | 36 / 24 | 1e3 | 0.2 | 0.002, (2, 3), 3, 0.8 |
| critical ("Rare earths") | kt REO-eq | 0.005 (≈ $5/kg [D]) | 0.003 | 0.3 | 0.3 | 0.0 | 0.03 | 48 / 30 | 1e3 | 0.1 | 0.004, (2, 3), 3, 0.8 |
| pgm ("Noble metals") | kt | 2.6 (Pt ≈ $80/troy oz, 1955 [R]; ≈ 2,700 × copper per tonne) | 1.6 | 0.5 | 0.5 | 0.0 | 0.02 | 48 / 30 | 1e3 | 1.0 | 0.004, (2, 3), 3, 0.8 |
| volatiles | Mt | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 0 | 1e6 | 1.0 | None |

The first three rows keep their v0.2 values; only `mechanics` (fissile: `StrategicFeed { tag: "fissile" }`), `gdp_demand_share` and `outage` are new for them. Size classes: critical minor 50, major 500, giant 5,000 kt (China's reserves ≈ 44 Mt REO, mostly Bayan Obo-type [V: USGS MCS 2026 as tabulated by Light Metal Age; the attribution to Bayan Obo is R]); pgm minor 0.5, major 5, giant 50 kt (Bushveld holds most world reserves [R]); σ_ln and p_dry as metals; grade_sigma 0.40 for critical (as fissile: basket grades vary widely) and 0.30 for pgm.

New Earth tags (`resources.ron`; knowledge from the real discovery history [R]): `mongolian_plateau` critical.giant (Bayan Obo); `south_china` critical.major.unknown (ionic clays, 1969); `pacific_cordillera` critical.major (Mountain Pass, 1949) and pgm.minor.unknown (Stillwater); `australia_west` critical.major.unknown (Mount Weld, 1988); `brazilian_highlands` critical.major (Araxá); `karelia_kola` critical.major (Lovozero); `carnatic` critical.minor (monazite sands); `malay_north` critical.minor (tin tailings); `congo_basin` critical.giant (Katanga cobalt); `andes` critical.giant.suspected (lithium salars); `greenland_iceland` critical.major.arctic.suspected (Ilímaussaq); `cape` pgm.giant (Bushveld); `east_siberia` pgm.giant.arctic.suspected (Norilsk–Talnakh, 1960); `zambezi` pgm.major.suspected (Great Dyke); `canadian_shield` pgm.minor (Sudbury). Which polity owns each region is setting content (WS-08a); the DATE geography already puts the giant critical tags in one polity's sphere.

Off Earth: `by_body` gains `("body.psyche", "res.pgm", Rule(p_exists: 0.7, median: 20.0, sigma_ln: 1.0, cost_ratio: 3.0))`, `("body.psyche", "res.critical", Rule(p_exists: 0.7, median: 2000.0, sigma_ln: 1.0, cost_ratio: 3.0))` (cobalt-nickel in metal; Psyche's bulk density 3.9 g/cm³ implies 30–60 vol% metal [V: Siltala & Granvik 2021; Elkins-Tanton et al. 2020]) and `("body.moon", "res.critical", Rule(p_exists: 0.6, median: 500.0, sigma_ln: 1.0, cost_ratio: 8.0))` (KREEP rare earths, as the fissile KREEP rule [R]); `by_composition` gains `(Metallic, "res.pgm", Rule(p_exists: 0.9, median: 0.1, sigma_ln: 1.0, cost_ratio: 1.5))` (0.1 kt × D · min(D, 1.5)², i.e. ≈ 100 t extractable from a 1 km metallic body, about 40% of the 1985 world mine output [D, against ≈ 249 t, V: USGS 1985]).

`strategic.ron`: `fissile` (k_cost 1.0, as P-05b; units_per_rc 5.0, units_per_gdp 3e-4) and `critical` (k_cost 0.5; units_per_rc 1.0, units_per_gdp 3e-4): stock_max_months 60, `industrial: None` for both; the demand coefficients are order-of-magnitude placeholders for M2(d) item 11 [D]. v0.5: `fuel` (k_cost 0; units_per_rc 0.01; units_per_gdp 0; units_per_gdp_base 2e-4; stock_max_months 12) [D, §4.13]; the other two have units_per_gdp_base 0. `params.ron`: k_R 4, k_W 9, len_cap 36, stock_fill_months 12, stock_release_months 3, ai_stock_months 6, ai_stock_months_shock 12, ai_shock_window 60, ai_stock_below 0.8, shortfall band (0.5, 0.6), disruption_public_share 0.05.

**Schema freeze (WS-08b v0.5 §6.1, carried over).** Field names, types, enum variants and required/optional status are frozen; values are tuned freely. v0.3 is a deliberate schema change (new fields, files and the `StrategicFeed` variant), approved with this revision and frozen again from then. v0.5 is another (`units_per_gdp_base`, `composition_knee_km` for `composition_scale`, `Survey.detection`), pending re-approval. Saves made with older content are rejected by content hash; the save format is unchanged.

| File and fields | Status | Waits on |
|---|---|---|
| `kinds.ron`: price_ref, cost_ref, fg_loading, demand_elasticity, intensity_decline, extraction_rate, dev_months, capex_months; v0.3 gdp_demand_share, outage | provisional | M2(d) (WLD-085, WLD-089; world rents 1–8% of GDP; §7.2 items 9–10) |
| `strategic.ron`, `params.ron` (v0.3) | provisional | M2(d) item 11; WS-05 tagged lines (P-05-K2) |
| `size_classes.ron`: median, sigma_ln, p_dry, grade_sigma, qualifier difficulty, dry_fraction | provisional | M2(d) (1955 output near 5.6 Gboe/yr) |
| `body_deposits.ron`, `surveys.ron`: medians, cost_ratio, cost, sigma_size | provisional | M2(d), sanity only (off-Earth rents are small before 2000) |
| `settings/date/deposit_start.ron` | not drafted | M2(d) proposes; WS-08a commits (WLD-017) |
| `resources.ron` | final for v0.2 tags; v0.3 tags provisional | M2(d) (1955 output and REE/PGM shares) |

## 7. Verification

### 7.1 Prototype results (`python prototypes/ws08b-sol/sol.py`) [V: computed]

| Check | Result |
|---|---|
| Candidates and subjects (v0.2 content) | Earth 66 tags; real off-Earth candidates 27; generated ≤ 36 (2 × 18); subjects ≤ 192 |
| v0.3 content, `sol.py` 2026-12-10 (2,000 seeds) | Earth 82 tags; real off-Earth candidates 30; generated ≤ 40 (2 rules per composition × Σ max 20); off-Earth bound 70 (≤ `max_candidates` 85); deposits ≤ 152; subjects ≤ 222. With centaurs: generated bodies mean 11.24, max 19; bodies max 51, nodes max 72, directed edges max 940 (WS-08b WLD-056's bodies ≤ 50 needs P-08b-K2) |
| v0.4 content, `sol.py` 2026-12-10 (2,000 seeds) | Earth 82 tags; real off-Earth candidates 32; generated ≤ 68 (2 × Σ max 34); off-Earth bound 100 = `max_candidates` 100; deposits ≤ 182; subjects ≤ 282 |

### 7.2 M2(d) plan: rent hook and price block

`prototypes/ws08b-sol/README.md` §2 (POAM #25). In short: add `resources.py` to the M2(a) economy prototype (vectorized over runs), run WS-03 §6.1 with resources on, add exporter archetype D, and run three scenarios: S11 (oil shocks 1973 and 1979, via p_k), S22 (price collapse 1986) and S23 (discovery windfall: North Sea type). Exit: WLD-085 and WLD-089 pass, and world rents/GDP stay inside the World Bank historical band of ≈ 1–8% [R]. Estimate 14 h [D] (+≈ 2 h for items 6–8, +≈ 4 h for items 9–11 below). Batch N: M2(d) runs WS-03's archetype D rows at WS-03 §6.0's N in polity-runs, so it needs no batch table of its own (P-10-R1).

**What M2(d) must confirm (v0.2 interface check, §3.8; POAM #25):**
1. `kinds.ron` price and cost values: 1955 world oil output near 5.6 Gboe/yr [R] with `deposit_start.ron` (proposed to WS-08a), mid-1950s posted crude ≈ $1.9/bbl [R].
2. World rents/GDP in [1%, 8%] every year (WS-03 §6.1) and archetype D's run-median rents/GDP in [10%, 45%], growth σ and debt rows.
3. WLD-085 signs in 200/200 seeds; WLD-089 every WS-03 §6.1 row with resources on, zero `ClampHit`; S11, S22, S23 (WS-03 §6.2).
4. λ_w = 0.3 and ρ_gw = 0.3 against total comovement (WS-03 §3.3).
5. V_res: its share of W_hh for archetype D, and that the jump to V_d = 0 at shut-in (q_d = 0) doesn't make W_hh or the wealth groups oscillate near the shut-in margin; if it does, use capacity q̂_d in T_d and V_d (a WS-08c edit).
6. Rent booked once: WS-03's ordinary SOE profit on agriculture & extraction excludes ρ (ECO-151), checked by summing every booking of ρ_i.
7. Funding (P-03-K1): a budget squeeze in archetype D stalls `resource_development` without a feedback loop (lower φ_dev → slower dev → lower rent → lower revenue → lower φ_dev); report the month-on-month gain of that loop at the squeeze.
8. Macro rents in real RC (e_i/P_i = 1): a macro exporter's y and pb match the same deposits under a high-fidelity polity within 5% at tick 0.

**v0.3 additions (≈ +4 h [D]):**
9. `gdp_demand_share` for fissile and critical: the 1955 scarcity transient (ζ starting away from its target) stays below 0.3 and decays within 3 years; 2025 REE output near 390 kt REO with the largest owner ≈ 69% [V: USGS MCS 2026; EBC via Yahoo Finance] under the DATE ownership, as an order-of-magnitude check only.
10. Outage defaults: world outage-months per year and the size of the largest single-year capacity loss per kind against recorded disruptions [R]; S11 re-run with the 1973 and 1979 shocks produced by outages (high unrest on Gulf owners) rather than by forcing p_k, reported side by side with the forced run. Forcing p_k stays available as a scenario input.
11. `units_per_rc` and `units_per_gdp`: tagged fissile demand of a 1955 nuclear power against its own production, and reactor-fleet fuel demand in the 1970s–2000s; critical demand near zero before tagged techs are fielded and near 390 kt REO/yr world demand by 2025 [V: USGS MCS 2026]; stockpile purchases at the AI rule's 6 months don't move world prices by more than the scarcity bound allows.

**v0.5 additions (+2 h [D]):**

12. Fuel: the 1955 transient from the base and program terms stays below |ζ| 0.3 in 95% of seeds; ss_fuel at start for the main importers and exporters; military fuel against world output (history ≈ 5–8% [R]); S11 re-run with Gulf owners embargoing importers, reporting ss_fuel and the share of fuel need forces get, beside the forced-p_k run (whose civilian price response is unchanged from v0.4).
13. Harsh-water discovery dates (North Sea) over seeds, for player-like and AI survey cadence, against 1965–69 [R] and WS-03 S23's 1969 giant (`cap.arctic` is 1972 technology unless researched early).

### 7.3 M4

Tests named `wld_0NN_*` in `sim-core`, one or more per requirement (POAM #114).

## 8. Proposals to other specs

Outbound proposals for the resource model were issued by WS-08b v0.5 and keep their ledger rows (From = WS-08b): P-03a–k and P-04a–e applied, P-08a1/2 applied, P-05b applied (WS-05 §3.7), P-06a applied (WS-06 v0.2). The reference renames the split causes (P-02-S1, P-03-S1, P-04-S1, P-05-S1, P-06-S1, P-08a-S1, P-11-S1, P-CON-S1) are issued in WS-08b v0.6 §8 (P-03-S1, P-04-S1, P-08a-S1, P-11-S1 applied; the rest open).

### 8.1 Inbound answered (v0.2)

| ID | From | Answer | Where |
|---|---|---|---|
| P-08c-U1 | WS-09 | **Applied:** seven `wld.*` kinds (the three asked for, plus body discovery, funding stall, a public price band and order rejection); new Core WLD-107 | §3.7, WLD-107 |
| P-08b-T1 (WS-08c half; To = WS-08b) | WS-05 | Answered by P-05-K1: the WS-08c Core rows need `cap.offshore`, `cap.orbital_spectrometry`, `cap.observatory.1` | §4.8, §6 |

v0.3 inbound: no ledger row targets WS-08c. The input is the 2026-12-09 realism review (Project doc `claude/WS-08c-v0.3-brief.md`) with Sean's decisions: R1–R3 applied (R1 with the allocation change in D11), R4 not applied (S1 replaces it), S1 and S2 applied, S3–S5 kept as Full notes (§4.15). #294 (stale header) fixed.

### 8.2 Outbound (v0.2)

| ID | To | Change | Why |
|---|---|---|---|
| P-02-K1 | WS-02 §3.3, §3.4 (notifications) | Register the seven `wld.*` kinds (§3.7; none Critical, all Core), source `"wld"` | P-08c-U1, SYS-012 |
| P-03-K1 | WS-03 §2.2, §2.3, §3.6, §3.13 | (a) `resource_development` and `exploration` pay min(appropriation, WS-08c demand) and publish their funded fractions φ_dev, φ_exp to WS-08c (as P-03b); (b) the capex input is two monthly demands, `capex_state` (the line) and `capex_private` (agriculture & extraction investment), plus `exploration_due`, all real LCU; (c) macro polities: rents arrive in real RC (e_i/P_i = 1), confirm in §3.13; (d) text: σ is WS-03's current `state_own`, and the SOE revenue line is `soe_resource_take` | §3.8: no funding rule existed; capex shares; macro units |
| P-04-K1 | WS-04 §3.4 (`gate_orders` row for `Survey`, `DevelopDeposit`) | Text: WS-08c checks ownership and capability; it does not check funds. An underfunded line slows progress (WS-08c §3.4 Funding) | Current text says WS-08b/WS-08c "check … funds themselves" |
| P-05-K1 | WS-05 §6.3 Core tranche (closure rule), answers P-08b-T1's WS-08c half | Add to the Core tranche the lines granting `cap.offshore` (9 Earth tags, S23, the 1955–2060 offshore oil path), `cap.orbital_spectrometry` (the only discovery path for off-Earth deposits, which Core `cap.isru` depends on) and `cap.observatory.1` (the only discovery path for generated bodies). Recommended: the offshore line also grants `cap.arctic` at a later generation (3 tags incl. Alaska). `cap.observatory.2/3` and `cap.lander` stay Full. Also confirm that a Core spacecraft hull (`hull.sc.isr`) can carry a `survey_sensor` | §4.8, §6, tier notes |
| P-06-K1 | WS-06 §3.4, §4.3.1 (`ExtractionRights`) | `extraction_rights(world, d)` ignores a `Body`-scope clause for Earth deposits (`Body` scope is off-Earth only; Earth rights are per deposit, as `Resources(Vec<DepositId>)` aims already produce); text only | §4.6; avoids a `Body(earth)` clause handing over every Earth deposit |

| What each workstream needs to do | Status |
|---|---|
| WS-03 | Run M2(d) with WS-08c (#25, the §7.2 list); P-03-K1 |
| WS-06 | `deposit_npv` and `extraction_rights` as named in §3.2 and §3.6 (P-06-S1); P-06-K1 |
| WS-08a | Commit `deposit_start.ron` when M2(d) proposes values |
| WS-05 | P-05-K1 (Core tranche flags) |

### 8.3 Outbound (v0.3, 2026-12-09)

| ID | To | Change | Why |
|---|---|---|---|
| P-02-K2 | WS-02 §3.3 (kind index, orders), §5 (memory), ARC-090 | Register `wld.supply_disruption` and `wld.strategic_shortfall` (§3.7; Warning, Core, source `"wld"`); add the `SetStockpileTarget { tag, months }` order variant (WS-08c, same subsystem as `Survey`); `wld.deposits` memory row 0.84 → 0.98 MB (1.11 MB at the ceiling, §4.12); ARC-090's bench scenario ≤ 129 → ≤ 152 deposits and ≤ 52 bodies (with P-08b-K2) | SYS-012; §3.4; §4.12 |
| P-03-K2 | WS-03 §2.2, §2.3, §3.6, §3.1 | (a) New budget line `strategic_stockpile`: demand-billed (P-03b rule), pays min(appropriation, `stockpile_due`), publishes φ_stk to WS-08c; a public-goods-neutral line for WS-04's classification; `stockpile_sales` (releases) booked as non-tax revenue. (b) Reserve the S4 hook: sector TFP × (1 − k_s(1 − ss_g)) with k_s = 0 in Core content (Full behavior, §4.15). (c) Text: stockpile purchases appear in n_k (NX imports) and as government purchases on the line; tagged demand enters D_k | §4.13, D13; S4 reserved |
| P-04-K2 | WS-04 §3.4 (`gate_orders`), §6.4 policy map | `SetStockpileTarget` passes `gate_orders` like `DevelopDeposit` (commits money on `strategic_stockpile`); a policy-map row for the new line. Text: WS-08c reads unrest R (one tick old) for outage hazards | §3.4, §4.14 |
| P-05-K2 | WS-05 §3.7, P-05b text, RND-094, content tags | (a) P-05b per tag: techs and components carrying a `strategic.ron` tag get cost × (1 + k_cost,g(1 − ss_g)), k_cost from `strategic.ron` (fissile 1.0 keeps RND-094); read `strategic_self_sufficiency(world, p, tag)`. (b) Publish per (polity, tag): tagged spend, real RC per month (dev and production spend on items carrying the tag), and the count of fielded techs carrying the tag (the industrial-base term, Sean 2026-12-10); macro form: 0 unless WS-05 has one. (c) Content: tag the Core lines that use critical inputs (at least the permanent-magnet line, NdFeB ≈ 1983 [R]; the owner decides on superalloys, batteries and electronics) and the reactor lines that burn fissile fuel. (d) Reserve the Compute capability as the S3 industrial source (Full, no Core change) | R1, R2; D11 |
| P-06-K2 | WS-06 §4.2, §4.9.4 | (a) Text: a_ij is the access WS-08c uses for strategic imports, so `Embargo` and `JointSanction` cut them (§4.13). (b) Full: the AI's trade-policy rule MAY weigh a target's dependence on its exports (`strategic_sources`) on strategic tags. (c) Text: the `spc` default rule's resources part (WS-08c §4.8.1) now also issues `SetStockpileTarget` | §4.13, §4.8.1 |
| P-08b-K1 | WS-08b §4.9.4 | Text: "Metals and fissile are returned to Earth" → "every kind with `Rent` (metals, fissile, critical, pgm) is returned to Earth"; no formula change (`rate_units` and c_ret already use `t_per_unit`) | R3 |
| P-08b-K2 (accepted by Sean 2026-12-10; content applied in this PR) | WS-08b §4.1 G-3/G-4, WLD-053, WLD-056, §6, §8 | (a) Centaur class `gen.centaur` (max 2, mean 1.2; a 10–30 AU, e < 0.48 so q ≥ 5.2 AU; i Rayleigh 8°; D 20–250 km; Icy/Carbonaceous): Σ max 18 → 20, bodies ≤ 50 → 52 (prototype max 51), nodes ≤ 80 and edges ≤ 1,000 unchanged (72, 940). (b) Psyche: gm 1.528 and radius 111.0 km with sources (Siltala & Granvik 2021; Shepard et al. 2021), density note. (c) Owner's call, recommended for fidelity: Chiron (1977) and Chariklo (1997) as canonical late-discovered template bodies; a Jupiter-family comet class (volatile-rich, q ≈ 1–5 AU); a Hungaria class (E-type, a 1.78–2.0 AU, high i, Mars-accessible). Kuiper belt stays out | Sean's request; §4.4 bound |
| P-09-K1 | WS-09 §4.5.5, resources displays | Display the two new `wld.*` kinds; show the strategic self-sufficiency breakdown (own, imports by source, stock) and the `SetStockpileTarget` control on the screen that shows commodity prices (owner's choice); show outages in the deposit and price breakdowns | §3.7, §4.13–4.14 |
| P-11-K1 | WS-11 §4.11.1, FRC-100 | Warhead cost reads `strategic_self_sufficiency` for the warhead's tag (`fissile` in content) instead of `fissile_self_sufficiency`; WS-11 publishes warhead-production spend as tagged spend on that tag. FRC-100's acceptance is unchanged (× 2 at ss = 0, k_cost 1) | R1 |
| P-CON-K1 | ConOps §3 and §6 resources rows | Text: add "strategic inputs (fissile, critical minerals) with import dependence and stockpiles; supply outages" to the Core cell of §3 and the §6 model column | scope wording |

| What each workstream needs to do (v0.3) | Status |
|---|---|
| WS-02, WS-03, WS-04, WS-05, WS-06, WS-08b (K1; K2 text: WLD-053/056, §4.1), WS-09, WS-11, WS-01 | answer their K row at their next revision (#451) |
| Claude Code (this PR) | content, schema, loaders, WLD-075 validation, M4d count tests, prototypes (#452 done) | done |
| M2(d) | items 9–11 (#25) |

### 8.4 Inbound answered (v0.4, 2026-12-10)

| ID | Target here | Disposition | Source |
|---|---|---|---|
| P-08c-S1 | §4.4, §4.12, WLD-057, WLD-078/079; `body_deposits.ron` | **Applied (v0.4)** by the WS-08b session in PR #100 at Sean's request; bound 100 rather than the proposal's first figure of 92, because WS-08b's Σ max rose to 34 | WS-08b v0.8 §8 |
| P-08c-S2 | §4.4 reserve calibration | Answered in v0.5 (§8.5) | WS-08b v0.8 §8 |
| P-08c-S3 | §4.8, `surveys.ron` | Answered in v0.5 (§8.5) | WS-08b v0.8 §8 |

### 8.5 Inbound answered and outbound (v0.5, 2026-12-24)

| ID | From | Answer | Where |
|---|---|---|---|
| P-08c-R1 | WS-01 | **Applied:** `v_res_full`, keeping the (1 − τ) factor | §4.6, WLD-074 |
| P-08c-R2 | WS-01 | **Applied against the proposal's interface:** `fuel` tag, `units_per_gdp_base`, s = 0.2; the base term is price-elastic and θ takes up the rest of civilian demand | §4.5, §4.13, WLD-075/120/121 |
| P-08c-S2 | WS-08b | **Accepted with changes:** linear above D_c = 1.5 km, not surface area above ≈ 10 km, which fails the requested test | §4.4, WLD-078 |
| P-08c-S3 | WS-08b | **Accepted** | §4.8, WLD-057 |

| ID | To | Change | Why |
|---|---|---|---|
| P-02-K3 | WS-02 §5, ARC-090 | Three strategic tags, not two (one more `Tracked` per polity; synthetic world's feed variables 2 → 3) and a `v_res_full` `Tracked` per polity: `resources` snapshot ≈ 115 → 144 kB. FYI: this PR renames the synthetic unit variable `fuel` to `fuel_state`, which ARC-010 read as the strategic tag | §4.12 |
| P-05-K3 | WS-05 §6.3 flag table (text) | `cap.offshore` gates 7 offshore tags (was 9); `cap.arctic` also gates the 2 `harsh` (North Sea) tags, so it gates 5 tags (the flag table says 3). No grant changes | §4.8, #201 |
| P-11-K2 | WS-11 (supply, with P-11-R5) | (a) `units_per_rc` assumes the tagged spend is **all** O&S spend; if WS-11 publishes fuel purchases only, it becomes ≈ 0.4. (b) Code may not name the tag (ARC-010), so WS-11's content names it (e.g. a `fuel_tag` parameter). (c) The cap min(1, ss_fuel / 0.3) is WS-11's to state | §4.13 |

## 9. Open questions

Closed 2026-11-27 (Sean, in WS-08b v0.2): OQ-S1 (separate Earth resource layer `maps/earth/resources.ron`), OQ-S2 (explicit commodity channels plus `f_w`, λ_w = 0.3), OQ-S5 (setting file for 1955 development). Text in WS-08b v0.5 §9.

| ID | Open question (non-blocking) | Default until decided |
|---|---|---|
| OQ-S6 | **Foreign concessions.** In 1955 much Gulf oil was foreign-held, and the 1950s–70s nationalizations are a major historical lever. Should a deposit carry an optional concession holder and share, set per setting (in `deposit_start.ron`)? That share of the private rent and of V_d would go to the holder country. A `Nationalize { deposit }` order would raise the state share, with WS-06 relations and WS-04 consequences. It needs a host-side outflow line from WS-03, a WS-04 policy-map row and a WS-06 reaction. | **None in the MVP** (WS-06 v0.2 agrees). Post-MVP path: WS-06's `Concession { deposit, holder, share }` clause plus `Nationalize`. `ExtractionRights` on an Earth deposit is the share-1 case already (§4.6) |
| OQ-RC1 | **Earth `ExtractionRights` semantics.** §4.6 makes the holder the deposit's owner (whole rent, holder's own split). Alternative: the host keeps the royalty at its rate and the holder gets the rest. | Holder takes all [D]; revisit with OQ-S6. v0.2: not answered in #143 yet; default kept |

## 10. Sources

- World Bank WDI, *Total natural resources rents (% of GDP)*, method: price minus average cost, times quantity. https://data.worldbank.org/indicator/NY.GDP.TOTL.RT.ZS; method text via Our World in Data, https://archive.ourworldindata.org/20260304-094028/grapher/natural-resource-rents.html [V]
- USGS, *Mineral Commodity Summaries 2026: Rare earths*: 2025 world mine production ≈ 390,000 t REO. https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-rare-earths.pdf [V]; China 270 kt (69.2%) per EBC Financial Group via Yahoo Finance, https://finance.yahoo.com/markets/commodities/articles/china-rare-earth-export-pause-123614106.html [V]; country reserves (China ≈ 44 Mt REO) as tabulated by Light Metal Age, https://www.lightmetalage.com/?p=31110 [V]
- U.S. Bureau of Mines, *Minerals Yearbook 1985*, Platinum-group metals: world mine production 8.0 Moz (≈ 249 t), 94% from the U.S.S.R. and South Africa. https://search.library.wisc.edu/digital/APHC27J5PWAPMF8W/text/A2TMGOLNROJPLT82 [V]
- Review facts carried from the brief (sources named there, not re-checked here): China > 85% of rare-earth processing and > 90% of permanent magnets (US Commerce via S&P Global); the April 2025 controls disrupted allied defense supply chains (CSIS); antimatter (CERN total < 10 ng) [V per the brief].
- Recalled, to verify in M2(d) [R]: mid-1950s Gulf posted crude ≈ $1.9/bbl; copper ≈ $0.43/lb; platinum ≈ $80/troy oz (1955); NdFeB magnets ≈ 1983; real discovery dates of the v0.3 tags (§6); 1955 world oil output ≈ 5.6 Gboe/yr; North Sea discovery 1969 and first oil 1975; lunar north-pole ice ≈ 6e8 t; world resource rents ≈ 1–8% of GDP historically.
