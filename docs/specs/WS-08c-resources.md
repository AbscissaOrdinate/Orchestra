# WS-08c — Resources & Commodities
Status: Draft v0.2 · Parent: ConOps §3 (resources and commodities row), §4 (Solar System: off-Earth resources revealed by prospecting), §5 P-1/P-2/P-3/P-6/P-7, §6 resources row, SYS-002, SYS-004, SYS-005, SYS-006, SYS-007, SYS-008, SYS-012 · Depends on: WS-08b v0.6 (bodies and generated-body truth, `space.positions`, facilities, `extractor_view`), WS-02 v1.5, WS-03 v0.8 (§2.2–2.3, §3.1, §3.3, §3.5, §3.6, §3.10, §3.13, §6.1–6.2), WS-04 v0.6 (§3.4 `gate_orders`, §4.4, §6.2, §6.4), WS-05 v0.5 (§3.7, §6.3), WS-06 v0.3 (§3.4, §4.3.1 clauses), WS-08a v0.5 (WLD-017, WLD-035, WLD-047), WS-09 v0.2 (§3.2 notifications) · Last updated: 2026-12-02
Tiering: Core 22 SHALL · Full 0 SHOULD · annex: none

Owner: WS-08c owner chat (`prompts/WS-08c.md`). Interface partner: WS-03 (rent hook, prices).

Tags: **[V]** checked against the cited source, or computed by `prototypes/ws08b-sol/sol.py` (marked "computed") · **[R]** recalled or secondary · **[D]** design choice. Every [R] and [D] number is a calibration starting point that M2(d) (§7.2) confirms or replaces.

Requirement IDs: the rows moved from WS-08b v0.5 keep their IDs (WLD-057, WLD-058, WLD-074–092; no renumbering, D-18(c)). Section numbers §4.4–§4.8, §4.10–§4.12 are kept from WS-08b v0.5, so a cross-reference "WS-08b §4.6" resolves as "WS-08c §4.6". §4.1–§4.3 and §4.9 are WS-08b's. Decision IDs D3, D4, D7 and D9 are also kept.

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

**In (MVP):** a four-kind resource taxonomy, the `resource_tags` vocabulary and per-world deposit truth; a world commodity price block that loads on WS-03's `f_g`; the rent hook (production, depletion, rent, and its split into royalty, SOE take, private income and diverted rents); resource equity and extraction value added for WS-03 and WS-04; commodity net positions; prospecting and body discovery; the fissile self-sufficiency index (WS-05, WS-11); `wld.*` notifications (v0.2).

**Out:** bilateral commodity trade (one world market per kind feeds WS-03's trade stub, §4.7); an environment or conservation model (a WS-04 axis hook is reserved); foreign concessions (OQ-S6); supply chains for rare earths, He-3 or arable land (D3).

## 2. Decisions

Kept from WS-08b v0.5 with their IDs; D10 is new.

| # | Decision | Options | Trade-offs | Recommendation |
|---|---|---|---|---|
| D3 | Resource taxonomy | (a) one generic "resource rent" scalar; (b) **four kinds, each driving a named mechanic**; (c) 8–12 kinds (coal, rare earths, He-3, arable land, ...) | (a) can't express that fissile ore matters for bombs and ice matters for propellant. (c) adds kinds with no mechanic (He-3 needs fusion; arable land would recalibrate WS-03 agriculture; rare earths need supply chains). | **(b)** [D]: `hydrocarbons` (rent, commodity factor), `metals` (rent, commodity factor; on and off Earth), `fissile` (rent, nuclear feed index), `volatiles` (in-space propellant only). Validation requires each kind to list ≥ 1 mechanic (WLD-075). Deposits: Earth, one per region tag (66 in the draft); off Earth, ≤ 63 candidates per world [V: computed]. |
| D4 | Rent hook form | (a) a TFP multiplier on agriculture & extraction; (b) a natural-resource factor inside the sector CES; (c) **an additive rent term outside the CES, computed per deposit as quantity × (price − unit cost)** | (a) splits rent by factor shares, so there is no royalty or SOE take and no rentier effect. (b) changes ECO-010's CES and its calibration. (c) is the World Bank rent definition [V: WDI method, "difference between the price of a commodity and the average cost of producing it"], leaves ECO-010/011 untouched, and splits cleanly by owner. | **(c)** [D]. Rent = Σ_d q_d·(p_k g_d − c_k δ_d). It enters agriculture & extraction value added as an additive term (normal factor returns are already in the CES), then splits into royalty, SOE take, private capital income and diverted rents (§4.6). WS-03 §6.1 stability is argued in §4.7 and tested in M2(d) (WLD-089). |
| D7 | Belief subjects for deposits | (a) three subjects (size, grade, difficulty); (b) **size for every deposit, plus a cost-ratio subject off Earth only**; (c) size only | (a) costs ~450 subjects per polity. (c) hides off-Earth economics that real missions do discover. | **(b)** [D]: ≤ 192 subjects [V: computed], ≈ 0.84 MB of beliefs at 55 polities (§4.12). Earth cost ratios become known to the owner at discovery (conventional geology), a stated simplification. |
| D9 | Commodity prices | (a) price = exp(η·f_g) only; (b) **one world market per kind: f_g loading plus a scarcity term (demand vs. capacity) with partial adjustment**; (c) bilateral trade with clearing | (a) can't produce depletion-driven price rises or a glut after big discoveries. (c) is out of scope. | **(b)** [D]. A linear-stable loop (spectral radius 1 − 2/τ_p = 0.83 at τ_p = 12 months, §4.7). |
| D10 | Split boundary with WS-08b (D-18(c)) | (a) keep one spec; (b) **split at the world-state blocks: `resources` (R1 orders, R2) here, `space` (R1 orders, R5b, R6b) in WS-08b**; (c) keep prospecting in WS-08b | (a) leaves one ~600-line spec with two interface partners (WS-03, WS-07/WS-11). (c) splits one belief mechanic across two writers. (b) keeps one writer per block; off-Earth production couples through one read-only function each way. | **(b)** [D]. WS-08c reads WS-08b's `extractor_view` and `space.positions` (one tick old); WS-08b reads `resources.deposits[d].output` in R5b (same tick) for ISRU depots. |

## 3. Interfaces

### 3.1 Content layout

```
content/maps/earth/resources.ron          [(RegionId, [tag])]   Earth resource layer (OQ-S1, accepted)
content/core/resources/kinds.ron          [ResourceKind]        taxonomy, prices, costs, rates
content/core/resources/size_classes.ron   SizeClasses           deposit priors and qualifiers
content/core/resources/body_deposits.ron  BodyDeposits          off-Earth candidates
content/core/resources/surveys.ron        [Survey]              prospecting survey types (incl. telescopic)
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
}
pub struct DepositState { pub cum_produced: f64, pub dev: f64, pub output: Tracked, pub owner: Option<PolityId>,
                          pub dev_plan: Option<DevPlan> /* v0.2: capex in progress */ }
pub struct DevPlan { pub capex_rc_month: f64 /* RC per funded month */, pub progress: f64 /* funded months, 0..dev_months */ }
pub struct ResourceIncome { pub rent: Tracked, pub royalty: f64, pub soe: f64, pub private: f64, pub diverted: f64, pub v_res: Tracked, pub extraction_va: Tracked,
                            pub net_position: Vec<f64> /* per kind, units */,
                            pub capex_state: f64, pub capex_private: f64 /* v0.2: real LCU demanded this month (was capex_due) */,
                            pub exploration_due: f64 /* v0.2: real LCU demanded this month by running surveys */ }
pub struct SurveyRun { pub polity: PolityId, pub survey: usize, pub target: SurveyTarget /* Region | Deposit | Sky | Body */,
                       pub progress: f64 /* v0.2: funded months (was months_done: u16); presence months for space surveys */ }
pub struct BodyDiscovery { pub body: BodyId, pub polity: PolityId, pub tick: Tick }

// Pure functions other subsystems call
pub fn deposit_npv(view: &PolityView, d: DepositId) -> f64;            // believed NPV (§3.6); WS-06 Resources aims, AI DevelopDeposit
pub fn fissile_self_sufficiency(world: &World, p: PolityId) -> f64;    // WS-05 P-05b, WS-11
pub fn knows_body(world: &World, p: PolityId, b: BodyId) -> bool;      // WS-08b order validation, WS-09
```

WS-08b provides (read-only, WS-08b §3.2): `extractor_view(world, d) -> Option<ExtractorView { facility, owner, rate_units, c_ret }>` and `space.positions`.

### 3.3 Stage placement (WS-02 §3.3)

| Stage | WS-08c function | Writes | Reads (stage-start) |
|---|---|---|---|
| R1 | `wld::apply_resource_order` | `resources` order fields (survey runs, development schedule) | orders, `gate_orders` results |
| R2 | `wld::resources` | `resources` (prices, production, rents, discoveries, survey and capex progress); `wld.*` notifications (§3.7) | `econ.shock.f_g`, `agg.gdp`, FX, price level, funded fractions of `resource_development` and `exploration` (P-03-K1), ownership and clauses (WS-06), `rnd` capability flags, `space` positions and facilities via `extractor_view` (all one tick old) |
| I1 | — | — | WS-08c pushes `Observation`s from R2; I1 applies them |

Lags: R2 uses last month's `f_g`, GDP and FX, so commodity prices respond to the global factor one month late. WS-03 R3 sees this month's rents. Space surveys count presence from last tick's positions, so an arrival in tick t counts from tick t + 1. Off-Earth capacity uses last tick's extractor state; WS-08b's R5b reads this tick's `output` for depots. Funding (v0.2): WS-03 R4 of tick t pays the demand WS-08c published in R2 of tick t, and WS-08c advances capex and survey progress by that funded fraction in R2 of tick t + 1, so progress lags payment by one month.

### 3.4 Orders (WS-08c variants of `OrderKind`)

| Order | Effect | Rejected (event) when |
|---|---|---|
| `Survey { kind, target }` | Starts an Earth survey (geological, drilling) or an observatory campaign | A region of another polity without WS-06 `SurveyAccess` (P-08b-D1); capability missing; already running |
| `DevelopDeposit { deposit }` | Schedules capex with WS-03, then ramps `dev` over `dev_months` | Not the deposit's owner (§4.6, incl. `ExtractionRights`); no belief; offshore/arctic capability missing; already developed |

AI polities issue the same orders through the §4.8.1 rule. Macro polities issue none.

**Gating.** `Survey` and `DevelopDeposit` commit budget money (the `exploration` and `resource_development` lines), so they pass through WS-04's pure `gate_orders` in R1 like every WS-03 order (WS-04 GOV-064), and WS-08c adds only range validation (P-04d).

**Funding (v0.2, P-03-K1).** Neither order is rejected for lack of money. Each running survey and development plan adds its monthly cost to WS-08c's demand on its line; WS-03 pays min(appropriation, demand) and publishes the funded fraction φ (as for the WS-05 lines, P-03b); progress advances by φ per month (§4.6, §4.8). An unfunded line stalls progress and raises `wld.development_stalled` (§3.7). WS-04's gate text is aligned by P-04-K1.

### 3.5 What flows to and from other workstreams

| Direction | Item | Notes |
|---|---|---|
| WS-03 → WS-08c | `f_g` (R2 draw), GDP, price level, FX `e_i`, royalty rate, WS-03's current `state_own` of agriculture & extraction (start value from WS-08a `economy.system`), corruption K, r_real + eq_premium; funded fractions φ_dev, φ_exp of `resource_development` and `exploration` (P-03-K1) | read one tick old. Macro polities: e_i/P_i = 1 (rents in real RC, P-03-K1) |
| WS-08c → WS-03 | `ResourceIncome` per polity: rent (real), royalty, SOE take, private, diverted; private resource equity `V_res`; extraction value added; commodity net positions (units, value); capex demand split `capex_state` / `capex_private` and survey demand `exploration_due` (real LCU per month) | P-03a–k (applied, WS-03 v0.4); split and funding P-03-K1 (v0.2) |
| WS-04 → WS-08c | `shocks.capital_loss` (coups, revolutions); `gate_orders` results for `Survey` and `DevelopDeposit` | WS-04 §3.4, WS-03 §2.3 |
| WS-08c → WS-04 | diverted resource rents, inside WS-03's corruption-rents amount (`rents` channel); policy-map rows for the royalty rate and two budget lines | P-04a–c (applied) |
| WS-05 → WS-08c | capability flags (`cap.offshore`, `cap.arctic`, `cap.observatory.{1,2,3}`, `cap.orbital_spectrometry`, `cap.lander`) | WS-05 §3.7. Core content needs `cap.offshore`, `cap.orbital_spectrometry`, `cap.observatory.1` (P-05-K1) |
| WS-08c → WS-02/WS-09 | `wld.*` notification kinds (§3.7) | P-08c-U1 applied; registration P-02-K1 |
| WS-08c → WS-05/WS-11 | `fissile_self_sufficiency` per polity | P-05b (applied, WS-05 §3.7, RND-094) |
| WS-06 ↔ WS-08c | `SurveyAccess`, `ExtractionRights`, `SharedDiscovery` (`has_clause`, `extraction_rights`); `owner(world, r)`; `deposit_npv` for `Resources` aims | P-06a, P-08b-D1 |
| WS-08b ↔ WS-08c | WS-08b → WS-08c: bodies and generated-body truth (size, composition), `extractor_view`, `space.positions` (presence for space surveys). WS-08c → WS-08b: `resources.deposits[d].output` (volatiles to depots), `knows_body` | D10 |
| WS-08a → WS-08c | regions (coastal attachment), `deposit_start.ron` | WLD-017, WLD-035, WLD-047 |

### 3.6 `deposit_npv` (for WS-06, P-08b-D1)

`deposit_npv(view, d)` = max(0, 12·q̂·m)·a(T, r) − capex_remaining, all from the viewer's beliefs: S = belief mean of ln S (exp), g = 1, δ = qualifier difficulty (Earth) or the believed cost ratio (off Earth), current price p_k, dev = 1, q̂ and m per §4.6, T = S/(12 q̂) capped at 50 years, a(T, r) as in §4.6, and capex_remaining per §4.6 Development (0 if developed). No belief → 0 [D]. It reads only `PolityView`, so it is safe for the AI (WS-02 P-02-D2).

### 3.7 Notifications (v0.2, P-08c-U1; SYS-012, WS-02 P-02-R4)

WS-08c raises notifications only through the WS-02 contract (kind, severity, subject, audience, tick, source `"wld"`, breakdown link or same-tick event); display text is WS-09 content. This table is the registration request to WS-02 (P-02-K1). Bands are edge-triggered and re-arm after the value leaves the band by the hysteresis shown [D]. Kinds about deposits or surveys are batched: one notification per kind, polity and tick, whose payload lists the subjects. Macro polities raise none; they still receive the public kind.

| Kind | Raised when (for polity x) | Severity | Audience | Breakdown link or event | Interrupt default | Tier |
|---|---|---|---|---|---|---|
| `wld.survey_completed` | a survey of x completes and pushes its observations (§4.8), incl. a space survey's 6th presence month | Info | Own | the deposit belief's new mean and σ | selectable | Core |
| `wld.deposit_discovered` | a survey of x (or a `SharedDiscovery` party's) creates x's first belief on a deposit | Info | Own | the new belief | ● selectable | Core |
| `wld.body_discovered` | a body enters x's `knows_body` set by x's telescopic discovery or a `SharedDiscovery` party's (not by publication or date) | Info | Own | `BodyDiscovery` entry | selectable | Core |
| `wld.development_completed` | a deposit of x reaches dev = 1 | Info | Own | the deposit's `output` | selectable | Core |
| `wld.development_stalled` | the funded fraction of x's `resource_development` or `exploration` line falls below 0.5 while x has a plan or survey running (re-arm at 0.6) | Warning | Own | the line's funded fraction (WS-03) | ● selectable (D-2 "warning bands") | Core |
| `wld.price_band` | the world price p_k of a kind rises above 1.5 p̄_k or falls below 0.67 p̄_k (re-arm at 1.4 and 0.72) | Warning if x is a net importer of k on a rise or a net exporter on a fall, else Info | Public | p_k breakdown (base, global factor, scarcity) | ● selectable | Core |
| `wld.order_rejected` | a `Survey` or `DevelopDeposit` of x is rejected (ARC-022) | Warning | Own | the binding constraint | — | Core |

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
| Archetype D, S11/S22/S23, world-rent band | §6.1 rows, §6.2 S22/S23 | §7.2, WLD-089 | OK; S23 needs `cap.offshore` in Core content (**P-05-K1**) |
| Stub | §6.0: WS-08c rents from the archetype D stub (0 for A–C) in "economy alone" | WLD-089 runs with resources live (M2(d)) | OK: different batches |

## 4. Model

§4.1–§4.3 (world generation, Δv edges, windows) and §4.9 (space operations) are in WS-08b.

### 4.4 Resources: taxonomy, tags, deposits

| Kind | On / off Earth | Mechanics | Unit |
|---|---|---|---|
| `res.hydrocarbons` | on | Rent; CommodityFactor | Gboe |
| `res.metals` | on, off | Rent; CommodityFactor | Mt Cu-eq |
| `res.fissile` | on, off | Rent; NuclearFeed (self-sufficiency = owned production ÷ program demand, to WS-05/WS-11) | kt U |
| `res.volatiles` | off | Propellant (ISRU: depot stock, WS-08b §4.9.4) | Mt |

**Tag grammar** (the vocabulary of WS-08a's resource layer): `<kind>.<size class>[.<qualifier>]*`, kind without the `res.` prefix. Size classes come from `size_classes.ron` per kind (hydrocarbons: minor, major, giant, supergiant; metals and fissile: minor, major, giant). Qualifiers: location (`offshore`, `arctic`, `easy`), which set the base difficulty and the WS-05 capability needed; and knowledge (`suspected`, `unknown`; default known), which sets the 1955 public belief (§4.8). Unknown kinds, size classes or qualifiers are load errors. Offshore fields attach to the coastal land region, because sea zones are never owned (WLD-010).

**Deposits and IDs (WS-08b v0.5 G-8).** One deposit per Earth tag and one per matching off-Earth rule. Truth comes from `WorldgenRng::stream("wld", deposit_id, purpose)` (P-08b-A1). Deposit IDs are built from content text, never from list positions, so reordering or inserting tags or rules re-keys nothing (SYS-007). Earth: `deposit.<region stem>.<tag>` (e.g. `deposit.arabia_gulf.hydrocarbons.giant.offshore`); if the same tag repeats within a region, the 2nd and later copies get `#2`, `#3`, … in file order. Off Earth: `deposit.<body stem>.<kind stem>` (one rule per body and kind). Generated bodies: `deposit.<generated body stem>.<kind stem>`, one per `by_composition` rule matching the body's composition (at most 2 per composition in the default content).

**Deposit truth.** With probability p_dry the deposit is barren (size = 0.001 × median); otherwise ln S ~ N(ln median, σ). Grade g ~ LogNormal(0, grade_sigma). Difficulty δ = Π qualifier difficulty × LogNormal(0, 0.2). Off-Earth: exists with p_exists, S as above (generated bodies scale the median by D³, from WS-08b's generated-body truth), and the cost ratio ln(δ/g) ~ N(ln cost_ratio, 0.5).

**Candidate bound.** Off-Earth candidates per world ≤ n_body + m × Σ_classes max, where n_body is the number of `by_body` rules, m the most `by_composition` rules matching one composition, and Σ max the WS-08b generation cap: 27 + 2 × 18 = 63 for the default content [V: computed]. Content whose bound exceeds `max_candidates` (85) fails to load, which keeps beliefs inside the §4.12 budget whatever content adds (#119).

### 4.5 World commodity price (per kind with `CommodityFactor` or `Rent`)

```
D_k(t)  = θ_k · exp(−h_k·years) · Σ_i ι_i Y_i(t−1) · (p_k(t−1)/p̄_k)^(−ε_k)      demand; θ_k set at worldgen so D_k(0) = S_k(0)
Ŝ_k(t)  = Σ_d q̂_d                                                                  capacity (u = 1), deposits with an owner
ζ*_k    = (1/ε_k) · ln(D_k / Ŝ_k)
ζ_k(t)  = ζ_k(t−1) + (ζ*_k − ζ_k(t−1)) / τ_p                                       τ_p = 12 months [D]
ln p_k  = ln p̄_k + η_k · f_g(t−1) + 2·tanh(ζ_k / 2)                                soft bound: scarcity moves p by at most ×e²
```

Breakdown of p_k: base, global factor, scarcity. ι_i is a content intensity multiplier per archetype (default 1). Scarcity is measured against capacity, not realized output, so shut-ins (low u) don't feed back into the price.

### 4.6 Production and the rent hook

**Owner.** Deposit d's owner i is the region owner on Earth (WS-06 `owner(world, r)`) and the owner of the extractor holding it off Earth (WS-08b `extractor_view`). Where WS-06 `extraction_rights(world, d)` names a holder, the holder is the owner instead, on or off Earth (P-08b-D1) [D]: on Earth the holder takes the whole rent and its own split, the share-1 case of the post-MVP concession (OQ-S6; OQ-RC1 keeps this default in v0.2). A clause with `Body` scope covers only that body's off-Earth deposits; a `Body` scope never names an Earth deposit (P-06-K1). WS-08c writes `owner` in R2; an owner change takes effect from the tick after it happens.

Per deposit d of kind k with owner i, monthly:

```
q̂_d = (r_k/12) · (S_d − cum_d) · dev_d                        capacity; off Earth also ≤ the extractor's rate_units (WS-08b §4.9.4)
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

**Development.** `DevelopDeposit` charges capex = capex_months × (believed monthly output at u = 1) × p̄_k (RC), priced on the polity's **belief** of S, not the truth, so a bad estimate wastes money (P-1). It is fixed at the order and spread over `dev_months` funded months: `DevPlan.capex_rc_month` = capex / dev_months. Each month WS-08c publishes the demand in real LCU at the current e_i/P_i: `capex_state` = σ × that amount (budget line `resource_development`) and `capex_private` = (1 − σ) × it (agriculture & extraction investment, always funded [D]). Progress advances by φ = σ·φ_dev + (1 − σ) per month, where φ_dev is last month's funded fraction of `resource_development` (P-03-K1); capex is complete when progress reaches `dev_months` (v0.2). Then dev ramps linearly to 1 over `dev_months`. Start levels come from the setting (`deposit_start.ron`, OQ-S5; default 0). Conquest transfers a deposit with its `dev`; a `DevPlan` still in progress is cancelled and its paid capex is lost [D] (v0.2). A WS-04 `capital_loss` shock in polity i multiplies the `dev` of every deposit i owns by (1 − capital_loss), in the same R2 tick that WS-03 destroys that share of sector capital: extraction capacity is capital too.

**Fissile self-sufficiency.** fissile_self_sufficiency_i = min(1, Σ_{d∈i, fissile} q_d ÷ program demand_i), program demand from WS-05/WS-11 in kind units per month; 1 when demand is 0 [D]. WS-05 applies it as a cost multiplier (P-05b, k_fis = 1.0).

### 4.7 Commodity channels to every polity, and stability

Each polity's consumption is allocated from actual world supply: C_k,i = S_k · D_k,i / D_k. Net position n_k,i = q_k,i − C_k,i (Σ_i n = 0 exactly). WS-03 receives n·p_k as commodity exports or imports. They enter NX (the §3.2 gap) and FX reserves (§3.10), and the import price enters the §3.4 import-price term with weight equal to the commodity share of imports. So an `f_g` shock reaches:

- **exporters:** rents (GDP, revenue, private income, diverted rents), NX and reserves up;
- **importers:** NX down (demand), import-price pass-through (cost push), reserves down.

Decided in WS-03 v0.4 (P-03f, OQ-S2): `f_g` has **no direct loading**, and reaches economies only through the channels above (WS-03 ECO-023). World comovement that isn't about commodities comes from a **separate non-commodity world factor `f_w`, with λ_w = 0.3** on ε_π and ε_d; its innovations correlate with `f_g`'s at ρ_gw = 0.3 (WS-03 §3.3, ECO-022). M2(d) tunes λ_w and ρ_gw against total comovement.

**Stability (R-2).** (1) Price loop: with capacity independent of price, ζ* = c − ζ, so ζ(t+1) = ζ(t)(1 − 2/τ_p) + const. That is monotone and stable for any τ_p ≥ 2 (0.833 at 12), and the tanh bound only lowers the gain. Using realized output instead would put the logistic supply response inside the loop, with gains around −26 near shut-in, which oscillates unless τ_p > 13. Capacity is used for that reason. (2) Rents are bounded by capacity and depletion; the price by the soft bound. (3) The new WS-03 terms are additive and bounded, so ECO-012's Solow identity and the §3.14 damping still hold. (4) The residual risk is debt spirals in exporters after a price collapse. That is intended behavior (WS-03 §0), but it must stay inside §6.1, so M2(d) adds exporter-archetype rows (P-03h). WLD-089 requires every WS-03 §6.1 row to pass with resources on.

### 4.8 Prospecting and discovery (P-2)

**Subjects.** One `ln S` subject (scale `Log`) per deposit; one `ln(δ/g)` subject (scale `Linear`) per off-Earth deposit. `SubjectIdx` is assigned at worldgen in deposit-ID order.

**Prior.** A two-component mixture: the barren component (weight p_dry or 1 − p_exists, at the dry size) and the size distribution. It is the same distribution truth is drawn from, so beliefs are calibrated.

**Start (tick 0).** Known Earth deposits: every polity gets the prior plus one public observation (σ = 0.3). The observation is drawn once from `WorldgenRng::stream("wld", deposit_id, P_PUBLIC)` and copied to every polity, never re-drawn (ARC-035, P-08b-A1). Suspected: prior only. Unknown: `None` for everyone. Off Earth: `None`.

**Body visibility.** Template bodies are public at start unless `discovered` is later than the start (WS-08b G-1a); those, and every generated body, start unknown to every polity. A polity knows a body once it is in `body_discoveries` for that polity, 12 months after anyone's discovery (publication) [D], or from January of a template body's `discovered` year. With a WS-06 `SharedDiscovery` clause, the discoverer's parties get their own entry in the same tick (P-08b-D1). `knows_body` evaluates these rules.

**Surveys** (`surveys.ron`). Each completed survey pushes one `Observation` per covered subject: value = truth × exp(N(0, σ)) in natural units, noise σ on the belief's scale (WS-02 P-02e). Noise draws use stream `{tag: "wld", entity: polity << 16 | deposit, purpose}`. With `SharedDiscovery`, each party also receives the same observation value with noise σ × √2 (no new draw) (WS-06 §4.3.1).

| Survey | Covers | σ size / cost | Discovery | Prerequisite |
|---|---|---|---|---|
| Geological | every deposit in a region | 0.8 / — | p 0.5 per unknown deposit | own region, or WS-06 `SurveyAccess` from the owner; offshore/arctic need the capability |
| Drilling | one deposit | 0.3 / — | — | belief exists; same access rule |
| Telescopic | the sky, per year | — | generated and late template bodies: p = 1 − exp(−(D/D50)²), D50 by observatory tier and class [D] | `cap.observatory` |
| Orbital | every candidate on a body | 0.9 / 0.8 | p 0.8 per candidate (creates the belief) | a spacecraft with a survey sensor at the body's hub for 6 consecutive months; the body known |
| In situ | one deposit | 0.4 / 0.3 | — | a lander at the Surface node for 3 months |
| Sample | one deposit | 0.15 / 0.1 | — | an outpost on the deposit, or a sample-return mission |

Space surveys run automatically while a qualifying spacecraft stays at the node: no order is needed. WS-08c counts presence in `surveys` from stage-start `space.positions` (WS-08b). Deposit beliefs stay private except through `SharedDiscovery`. Nothing here writes `Truth` (ARC-011).

**Funding (v0.2, P-03-K1).** Earth and telescopic surveys cost `cost` (RC, `surveys.ron`) spread over `months`; each month WS-08c adds cost/months at the current e_i/P_i to `exploration_due`, and `SurveyRun.progress` advances by last month's funded fraction φ_exp of the `exploration` line. A survey completes when progress reaches `months`. Space surveys cost nothing here (the mission pays) and advance by presence months.

**Capability flags in Core content (v0.2, P-05-K1).** The survey and development rules above are Core code. Which flags a Core-content world can grant is WS-05's Core tranche: with P-05-K1, offshore development and discovery, telescopic discovery at observatory tier 1 and orbital surveys run in the slice. `cap.observatory.2/3` and `cap.lander` are Full content: until a Full line grants them, D50 uses tier 1 and the in-situ survey is never available; sample surveys still run from an outpost. If WS-05 declines a flag, its rows stay Core (tested on fixture content) and that path is inert in Core content.

**4.8.1 AI rule (D2, P-08b-D1).** `resources::ai_orders(view, ctx)` is called by WS-08b's `space::ai_orders` (WS-06's `"spc"` entry) and returns WS-06 §4.9.4's default: a geological `Survey` of each own region once per 10 years; `DevelopDeposit` when `deposit_npv` > 0 and the funded `resource_development` line allows it [D], i.e. last month's φ_dev ≥ 0.9 and the new plan's state share fits inside the line's unspent appropriation (v0.2).

### 4.10 Macro tier (P-7, SYS-006)

Deposits, prices and rents run per deposit regardless of tier (they are world state), so resource endowment needs no reduced form. Macro polities issue no `Survey` or `DevelopDeposit` orders; their deposits keep producing at their current `dev`. Macro polities' deposit beliefs follow WS-02's macro belief rules; WS-08c adds none.

### 4.11 Explainability and RNG

- `Tracked`: prices (world), world demand and capacity (world), deposit output (`Owner::Deposit`), rent per polity with per-kind and per-deposit terms, `V_res`, `extraction_va`.
- Worldgen: `WorldgenRng::stream("wld", deposit_id, purpose)` with purposes `P_TRUTH_SIZE, P_TRUTH_GRADE, P_TRUTH_DIFF, P_PUBLIC` (P-08b-A1). Runtime: tag `"wld"` (discoveries, survey noise). Every key includes the entity and, through the factory, the tick. WS-08b uses tag `"spc"` (P-02-S1 makes `"wld"` WS-08c's in `TAGS`).

### 4.12 Performance and memory (SYS-008, ARC-091)

WS-08c's R2 shares WS-08's 5 ms per tick (WS-02 §5); WLD-099 (WS-08b) checks the WS-08 total.

| Work | Estimate [D] |
|---|---|
| R2 resources: ≤ 129 deposits × ~30 flops, 3 price kinds × ≤ 55 polities, ≤ 100 survey runs | ≪ 0.1 ms |

Snapshot: `resources` ≈ 80 kB (3 prices + 6 world demand/capacity, ≤ 129 deposit outputs with cum, dev and owner, 55 × {rent, V_res, extraction_va} as `Tracked` at ≈ 240 B, plus plain split fields, survey runs and discoveries; v0.2's `DevPlan` adds ≤ 129 × 16 B) [D: computed]. Deposit truth ≈ 15 kB lives in `Truth`.

Beliefs: ≤ 192 subjects × 55 polities × ~80 B ≈ 0.84 MB [D: computed]; at the `max_candidates` ceiling (66 + 2 × 85 = 236 subjects) ≈ 1.04 MB.

## 5. Requirements

Verification: **P** = prototype check in `prototypes/ws08b-sol/sol.py`; **M2** = M2(d) batch run (§7.2); **M4** = `sim-core` test named `wld_NNN_*`; **R** = grader review. Determinism, explainability and the WS-08 time budget are WLD-099 (WS-08b).

| ID | Requirement | Acceptance criterion (testable) | Trace | Ver. | Tier |
|---|---|---|---|---|---|
| **Discovery and body visibility** ||||||
| WLD-057 | Generated bodies, and template bodies discovered after the start, SHALL begin unknown; other template bodies SHALL be public. | At tick 0, every polity's view lists every template body except Charon and no generated body. A generated body appears in a polity's view only after a telescopic discovery, a `SharedDiscovery` partner's discovery (same tick) or the 12-month publication lag. With no survey at all, Charon appears in every view in 1978-01. | P-1, P-2, WS-08b G-1a | M4 | Core |
| **Resources** ||||||
| WLD-075 | The taxonomy SHALL have exactly the four kinds, each with ≥ 1 mechanic, and the code SHALL name no kind. | Default content: 4 kinds. A fixture kind with `mechanics: []` is rejected. CI grep finds no `res.` ID in `crates/*/src/` (ARC-010). | D3, P-6 | M4 | Core |
| WLD-076 | Resource tags SHALL follow the grammar. | The 66 default tags load. A fixture with `oil.giant`, `metals.supergiant` and `hydrocarbons.major.underwater` reports exactly 3 errors naming kind, size class and qualifier. A tag on a sea zone is rejected (WLD-010). | §4.4 | M4 | Core |
| WLD-077 | Earth deposit truth SHALL follow the prior. | 10⁴ seeds, `hydrocarbons.giant`: barren share within p_dry ± 0.01; among the rest, mean ln S within 0.02 and σ within 3% of content. Deposit truth depends only on (seed, deposit ID) (ARC-034 pattern). Reordering the tags of a region, or inserting a new tag before existing ones, leaves every existing deposit's ID and truth bit-identical. | P-1, SYS-005, SYS-007 | M4 | Core |
| WLD-078 | Off-Earth candidates SHALL follow `body_deposits.ron` within the content bound. | Every real-body rule creates one candidate; a generated Metallic body gets a metals candidate whose median scales with D³. Over 10⁴ seeds, candidates per world ≤ the §4.4 bound (63 for default content). A fixture whose bound exceeds `max_candidates` fails to load with one error naming both numbers. | §4.4, #119 | M4 | Core |
| WLD-079 | Belief subjects SHALL stay within budget. | Default content, any seed: deposits ≤ 129 (66 + 63) and subjects ≤ 192 (66 + 2 × 63). | §4.12, WS-02 §5 | P, M4 | Core |
| WLD-080 | Start beliefs SHALL follow knowledge qualifiers. | At tick 0: a `known` deposit has `Some` for every polity with an identical belief (one `P_PUBLIC` draw, ARC-035); a `suspected` one has the prior for all; an `unknown` one (West Siberia) is `None` for all; every off-Earth subject is `None`. | §4.8 | M4 | Core |
| **Price and rent hook** ||||||
| WLD-058 | Extraction value added SHALL be published per polity for WS-03's `extraction_share`. | Unit: extraction_va_i = Σ p_k g_d q_d e_i/P_i within 1e-12, with per-kind terms summing exactly (ARC-041); a polity with no producing deposit has 0; extraction_va ≥ ρ_i whenever every margin is ≥ 0. | §4.6, WS-04 OQ-G11 | M4 | Core |
| WLD-074 | Private resource equity SHALL be published per polity and match the annuity formula. | Unit: V_d equals max(0, (1 − τ)(1 − σ)·12ρ_d·e_i/P_i)·a(T_d, r) within 1e-12, with T capped at 50 and T = 50 at q_d = 0 (no NaN, ARC NaN guard); σ = 1 → V_res = 0; V_res,i = Σ V_d within 1e-9 rel (ARC-041 breakdown). Two-polity exporter test (WLD-085 setup): f_g +2σ held 24 months raises the exporter's V_res vs. f_g = 0. | §4.6, WS-03 §3.5 | M4 | Core |
| WLD-081 | The price SHALL follow §4.5, with breakdown base + global factor + scarcity summing exactly. | Unit: given inputs, ln p within 1e-12; ARC-041 sum check. f_g = 0 and D = Ŝ held: p = p̄ for 120 months. Spectral check: a step in D converges monotonically with ratio 1 − 2/τ_p ± 1e-9 per month (linear regime). | §4.5, P-3 | M4 | Core |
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
| WLD-091 | Discovery SHALL create beliefs and never touch truth; surveys abroad SHALL need access. | A geological survey of the British Isles by its owner with `cap.offshore` discovers its unknown deposit with frequency 0.5 ± 0.03 over 2,000 seeds; without the capability, 0. The same survey ordered by another polity is rejected without `SurveyAccess` and accepted with it (DIP-022). `blake3(truth)` is identical before and after (ARC-011). | P-1, WS-06 DIP-022 | M4 | Core |
| WLD-092 | Space surveys SHALL run by presence. | A spacecraft with an orbital sensor at `node.moon.low` for 6 consecutive months creates Moon candidate beliefs (p 0.8 each) and pushes observations with σ (0.9, 0.8); leaving after 5 months pushes none. | §4.8 | M4 | Core |
| **Notifications** ||||||
| WLD-107 | WS-08c SHALL raise the §3.7 `wld.*` notifications through the WS-02 contract, edge-triggered with hysteresis (new v0.2, P-08c-U1). | Fixtures: a completed drilling survey raises one `wld.survey_completed` for its owner; two discoveries in one tick raise one batched `wld.deposit_discovered` listing both; p_k crossing 1.5 p̄ raises `wld.price_band` once (Warning for a net importer, Info for an exporter), not again until p_k < 1.4 p̄ and back above 1.5 p̄; a rejected `DevelopDeposit` raises `wld.order_rejected`; macro polities raise none; every kind carries source `"wld"` and a breakdown link or event. | P-08c-U1, SYS-012, ARC-027 | M4 | Core |

Tier notes (v0.2, owner pass against README § Tiering): all 22 rows are Core.
- **Rent hook and prices (WLD-058, 074, 081–086, 089):** the slice's WS-03 archetypes, the archetype D rows and S22/S23 (WS-03 §6.1–6.2) and the G1/G2 world-rent band fail without them; WLD-058 and WLD-074 feed Core WS-03 and WS-04 rows with computed values (README rule 3).
- **Taxonomy, tags, truth, start beliefs (WLD-075–077, 080):** worldgen of every Earth deposit; no cheaper surrogate passes WLD-085/089.
- **Off-Earth (WLD-078, 079, 092):** ConOps §3 puts off-Earth deposits and prospecting in Core, and WS-08b's Core extractors and ISRU depots (WLD-096) read deposit beliefs and `output`, with `cap.isru` in WS-05's Core tranche. A surrogate (no off-Earth candidates) would leave the Core ISRU chain with nothing to extract. WLD-092's path needs `cap.orbital_spectrometry` in Core content (P-05-K1). WLD-079 stays a separate row: it is the SYS-008 budget check and already has an M4d test; merging it into WLD-078 was considered and not done.
- **Body discovery (WLD-057):** `knows_body` gates WS-08b's Core `BuildFacility` validation, and WS-08b generates bodies in Core (WLD-052–056); without discovery they would be dead weight. The telescopic path needs `cap.observatory.1` in Core content (P-05-K1); tiers 2–3 are Full content.
- **Development, ownership, prospecting (WLD-087, 088, 090, 091):** S23 (discovery windfall) and the P-2 belief mechanic need them; `ExtractionRights` comes from WS-06's Core `Resources` war aim (DIP-057).
- **Notifications (WLD-107, new):** Core like the other owners' notification rows (SYS-012; WS-09 §3.2 marks the WS-08c notification gap Core).

## 6. Content/data

| File | Schema (`deny_unknown_fields`) | Draft entries |
|---|---|---|
| `maps/earth/resources.ron` | `[(RegionId, [tag])]` | 46 regions, 66 tags |
| `core/resources/kinds.ron` | `ResourceKind { id, name, unit, mechanics, on_earth, off_earth, price_ref, cost_ref, fg_loading, demand_elasticity, intensity_decline, extraction_rate, dev_months, capex_months, t_per_unit: Option<f64> }` (`t_per_unit` required: tonnes per kind unit, `None` where there is no off-Earth use) | 4 |
| `core/resources/size_classes.ron` | `SizeClasses { classes: [SizeClass { kind, id, median, sigma_ln, p_dry, grade_sigma }], dry_fraction, qualifiers: [Qualifier { id, difficulty, requires }], knowledge }` | 10 classes, 3 location qualifiers |
| `core/resources/body_deposits.ron` | `BodyDeposits { by_body, by_composition, composition_scale, max_candidates }` | 27 + 6 rules |
| `core/resources/surveys.ron` | `Survey { id, target: Region\|Deposit\|Sky\|Body, requires, months, cost, sigma_size, sigma_cost, p_discover, note }` | 6 |
| `settings/<s>/deposit_start.ron` | `[(DepositId, dev)]`; first 6 lines carry the setting's disclaimer and a `Provenance tags:` line (WS-08a WLD-035); values tagged `Orchestra`, plus [R] where they follow real 1955 production; WS-08a WLD-017 validates it (deposit exists, dev ∈ [0, 1], one entry per deposit, no `unknown` deposits, unlisted = 0) | — (WS-08a commits; M2(d) proposes values) |

All defaults live in content; the code holds formulas only (ARC-010). `prototypes/ws08b-sol/schema.py` checks these files with WS-08b's. **Core content:** all entries (4 kinds, 66 tags, 33 body rules, 6 surveys). The flags these entries require come from WS-05's Core tranche: `cap.offshore`, `cap.orbital_spectrometry` and `cap.observatory.1` are asked for there (P-05-K1); `cap.arctic` is recommended with offshore; `cap.observatory.2/3` and `cap.lander` are Full content, so the in-situ survey is inert in Core content (§4.8).

**Schema freeze (WS-08b v0.5 §6.1, carried over).** Field names, types, enum variants and required/optional status are frozen; values are tuned freely.

| File and fields | Status | Waits on |
|---|---|---|
| `kinds.ron`: price_ref, cost_ref, fg_loading, demand_elasticity, intensity_decline, extraction_rate, dev_months, capex_months | provisional | M2(d) (WLD-085, WLD-089; world rents 1–8% of GDP) |
| `size_classes.ron`: median, sigma_ln, p_dry, grade_sigma, qualifier difficulty, dry_fraction | provisional | M2(d) (1955 output near 5.6 Gboe/yr) |
| `body_deposits.ron`, `surveys.ron`: medians, cost_ratio, cost, sigma_size | provisional | M2(d), sanity only (off-Earth rents are small before 2000) |
| `settings/date/deposit_start.ron` | not drafted | M2(d) proposes; WS-08a commits (WLD-017) |
| `resources.ron` | final | — |

## 7. Verification

### 7.1 Prototype results (`python prototypes/ws08b-sol/sol.py`) [V: computed]

| Check | Result |
|---|---|
| Candidates and subjects | Earth 66 tags; real off-Earth candidates 27; generated ≤ 36 (2 × 18); subjects ≤ 192 |

### 7.2 M2(d) plan: rent hook and price block

`prototypes/ws08b-sol/README.md` §2 (POAM #25). In short: add `resources.py` to the M2(a) economy prototype (vectorized over runs), run WS-03 §6.1 with resources on, add exporter archetype D, and run three scenarios: S11 (oil shocks 1973 and 1979, via p_k), S22 (price collapse 1986) and S23 (discovery windfall: North Sea type). Exit: WLD-085 and WLD-089 pass, and world rents/GDP stay inside the World Bank historical band of ≈ 1–8% [R]. Estimate 14 h [D] (+≈ 2 h for items 6–8 below). Batch N: M2(d) runs WS-03's archetype D rows at WS-03 §6.0's N in polity-runs, so it needs no batch table of its own (P-10-R1).

**What M2(d) must confirm (v0.2 interface check, §3.8; POAM #25):**
1. `kinds.ron` price and cost values: 1955 world oil output near 5.6 Gboe/yr [R] with `deposit_start.ron` (proposed to WS-08a), mid-1950s posted crude ≈ $1.9/bbl [R].
2. World rents/GDP in [1%, 8%] every year (WS-03 §6.1) and archetype D's run-median rents/GDP in [10%, 45%], growth σ and debt rows.
3. WLD-085 signs in 200/200 seeds; WLD-089 every WS-03 §6.1 row with resources on, zero `ClampHit`; S11, S22, S23 (WS-03 §6.2).
4. λ_w = 0.3 and ρ_gw = 0.3 against total comovement (WS-03 §3.3).
5. V_res: its share of W_hh for archetype D, and that the jump to V_d = 0 at shut-in (q_d = 0) doesn't make W_hh or the wealth groups oscillate near the shut-in margin; if it does, use capacity q̂_d in T_d and V_d (a WS-08c edit).
6. Rent booked once: WS-03's ordinary SOE profit on agriculture & extraction excludes ρ (ECO-151), checked by summing every booking of ρ_i.
7. Funding (P-03-K1): a budget squeeze in archetype D stalls `resource_development` without a feedback loop (lower φ_dev → slower dev → lower rent → lower revenue → lower φ_dev); report the month-on-month gain of that loop at the squeeze.
8. Macro rents in real RC (e_i/P_i = 1): a macro exporter's y and pb match the same deposits under a high-fidelity polity within 5% at tick 0.

### 7.3 M4

Tests named `wld_0NN_*` in `sim-core`, one or more per requirement (POAM #114).

## 8. Proposals to other specs

Outbound proposals for the resource model were issued by WS-08b v0.5 and keep their ledger rows (From = WS-08b): P-03a–k and P-04a–e applied, P-08a1/2 applied, P-05b applied (WS-05 §3.7), P-06a applied (WS-06 v0.2). The reference renames the split causes (P-02-S1, P-03-S1, P-04-S1, P-05-S1, P-06-S1, P-08a-S1, P-11-S1, P-CON-S1) are issued in WS-08b v0.6 §8 (P-03-S1, P-04-S1, P-08a-S1, P-11-S1 applied; the rest open).

### 8.1 Inbound answered (v0.2)

| ID | From | Answer | Where |
|---|---|---|---|
| P-08c-U1 | WS-09 | **Applied:** seven `wld.*` kinds (the three asked for, plus body discovery, funding stall, a public price band and order rejection); new Core WLD-107 | §3.7, WLD-107 |
| P-08b-T1 (WS-08c half; To = WS-08b) | WS-05 | Answered by P-05-K1: the WS-08c Core rows need `cap.offshore`, `cap.orbital_spectrometry`, `cap.observatory.1` | §4.8, §6 |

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

## 9. Open questions

Closed 2026-11-27 (Sean, in WS-08b v0.2): OQ-S1 (separate Earth resource layer `maps/earth/resources.ron`), OQ-S2 (explicit commodity channels plus `f_w`, λ_w = 0.3), OQ-S5 (setting file for 1955 development). Text in WS-08b v0.5 §9.

| ID | Open question (non-blocking) | Default until decided |
|---|---|---|
| OQ-S6 | **Foreign concessions.** In 1955 much Gulf oil was foreign-held, and the 1950s–70s nationalizations are a major historical lever. Should a deposit carry an optional concession holder and share, set per setting (in `deposit_start.ron`)? That share of the private rent and of V_d would go to the holder country. A `Nationalize { deposit }` order would raise the state share, with WS-06 relations and WS-04 consequences. It needs a host-side outflow line from WS-03, a WS-04 policy-map row and a WS-06 reaction. | **None in the MVP** (WS-06 v0.2 agrees). Post-MVP path: WS-06's `Concession { deposit, holder, share }` clause plus `Nationalize`. `ExtractionRights` on an Earth deposit is the share-1 case already (§4.6) |
| OQ-RC1 | **Earth `ExtractionRights` semantics.** §4.6 makes the holder the deposit's owner (whole rent, holder's own split). Alternative: the host keeps the royalty at its rate and the holder gets the rest. | Holder takes all [D]; revisit with OQ-S6. v0.2: not answered in #143 yet; default kept |

## 10. Sources

- World Bank WDI, *Total natural resources rents (% of GDP)*, method: price minus average cost, times quantity. https://data.worldbank.org/indicator/NY.GDP.TOTL.RT.ZS; method text via Our World in Data, https://archive.ourworldindata.org/20260304-094028/grapher/natural-resource-rents.html [V]
- Recalled, to verify in M2(d) [R]: mid-1950s Gulf posted crude ≈ $1.9/bbl; copper ≈ $0.43/lb; 1955 world oil output ≈ 5.6 Gboe/yr; North Sea discovery 1969 and first oil 1975; lunar north-pole ice ≈ 6e8 t; world resource rents ≈ 1–8% of GDP historically.
