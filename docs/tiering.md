# Tier list (first pass)

First-pass Core/Full tier list (WS-01 reform, 2026-11-30). Owners confirm in their next revision.

| Spec | Rows | Core | Full | Status |
|---|---|---|---|---|
| WS-02 | 63 | 61 | 2 | approved v1.6 (2026-12-07); approved v1.7 (2026-12-22, #496) |
| WS-03 | 99 | 94 | 5 | approved v0.9 (2026-12-04) |
| WS-04 | 105 | 101 | 4 | approved v0.8 (2026-12-06) |
| WS-05 | 119 | 108 | 11 | approved v0.8 (2026-12-07, #336; RND-137/138 added at Sean's direction, #339) |
| WS-06 | 82 | 76 | 6 | approved v0.4 (2026-12-04) |
| WS-07 | 67 | 64 | 3 | approved v1.2 |
| WS-08a | 46 | 45 | 1 | approved v0.6 (2026-12-07) |
| WS-08b | 40 | 33 | 7 | draft v0.9 (2026-12-24, #570; v0.8 approved 2026-12-10, #254) |
| WS-08c | 27 | 27 | 0 | approved v0.4 (Sean 2026-12-10, P-08c-S1 via PR #100; v0.3 #453) |
| WS-11 | 82 | 77 | 5 | approved v0.6 (2026-12-04) |
| WS-09 | 105 | 88 | 17 | approved v0.3 (Sean, 2026-12-08) (tiered by the owner; rows in the spec) |
| WS-10 | 18 | 16 | 2 | approved v0.1 (Sean, 2026-12-09) (tiered by the owner; rows in the spec) |
| **Total** | **853** | **790** | **63** | Re-run from the spec headers 2026-12-07 (ConOps v0.7, #134); WS-05 v0.7 landed on main (#330) and v0.8 approved (#336) 2026-12-07. WS-10 v0.1 added 2026-12-08. WS-08c v0.3 +5 Core (approved 2026-12-10). WS-02 v1.7 +1 Core (ARC-073, 2026-12-15). Rows exclude retired IDs (GOV-063, WLD-038, FRC-039) |

**Expected Core growth from D-19/D-20 (WS-01 #350, 2026-12-09; estimates [D], exact counts come with each revision, recount in #359):** WS-05 0–1 (two hulls join the Core content tranche, 26 → 28; RND rows reworded); WS-08b +3 to +5 (crewed missions, habitat occupancy, `CrewedMilestone`, crew loss, two `spc.*` kinds); WS-08a +1 Core (`Setting.playable`), +1 Full (every nation-state playable, split from WLD-005); WS-04 0–1; WS-06 0–1; WS-09 0–1; WS-10 +1 to +2 (VV-051 Full → Core, crewed-flight band); WS-02 0 (registration); WS-11 0. Total about +6 to +12 Core, +1 Full. ConOps SYS rows: 12, unchanged (SYS-001 reworded).

## Method (WS-01, Opus, 2026-11-30)

Rules: `docs/specs/README.md` § Tiering. Default Core; a row is Full only where the M8 slice, a `SYS-` acceptance and the G1/G2 bands all pass without it (or with a documented default behind a whole interface). The first pass is deliberately conservative: it marks Full only the clear prunes, so owners can move more rows to Full but should rarely need to move rows back.

Why the Full share is small: most rows are interface, conservation, determinism and calibration checks the slice needs, and D-12 keeps WS-07's subgrid. The bigger achievability levers are elsewhere and are in the owner prompts: the Core **content** tranche (≈ ⅓ of tranche 1 for R&D lines, components, hulls and force templates, ConOps OQ-8), 3 high-fidelity AI polities (D-17), Full annexes (D-14), batch N in polity-runs (D-9), and delegation (D-2).

Prunes applied here: WS-02 export; WS-03 historical wealth calibrations (kept as prototype checks); WS-05 special-access, commercial-milestone, private-venture contracts, contractor capital and reverse engineering; WS-06 allegations and the ablation test; WS-07 theater missile-defense overlay; WS-08b space facility damage, debris and skyhook; WS-11 training programs, schools, accession detail and doctrine × program terms.

Merge candidates: GOV-063 + GOV-076 (merged, WS-04 v0.6); FRC-018 + FRC-039 (merged, WS-11 v0.5). WS-08c: WLD-057, WLD-058, WLD-074–092 moved with the split (P-08b-R1, WS-08b v0.6), keeping their IDs.

Owners: change Tier/Note freely in your revision, then set Status to "confirmed vX.Y" in the table below.

## WS-02

63 rows. **Confirmed v1.7** (2026-12-22, #496): one Core row added (ARC-073, `orchestra play`, P-02-R7); ARC-071 (adds `gate`, P-02-V1) ARC-082 (player tier fixed) and ARC-090 (bench bounds, P-02-S3) changed, tiers unchanged; no merges, no IDs retired. **Confirmed v1.6** (2026-12-07): seven Core rows added (ARC-005, 017, 055, 056, 110, 111, 112); no merges, no IDs retired. v1.5 (2026-11-30): first-pass tiers kept; six rows added (ARC-027, 028, 029, 054, 084 Core; ARC-064 Full).

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| ARC-001 | 4. Requirements | The repo is a Cargo workspace with `crates/sim-core`, `crates/cli`, and `app/src-tauri` (package `or | Core |  |
| ARC-002 | 4. Requirements | `sim-core` has no UI, async-runtime, or I/O-framework dependency. | Core |  |
| ARC-003 | 4. Requirements | Third-party dependencies are limited to the table in §3.1; RNG crates pinned with `=`; `Cargo.lock`  | Core |  |
| ARC-004 | 4. Requirements | Banned in `sim-core`: `HashMap`/`HashSet`, `SystemTime`, `Instant`, thread-local/OS RNG, `unsafe`. | Core |  |
| ARC-005 | 4. Requirements | The `app/` front end SHALL use only the §3.1 front-end allowlist (v1.6) | Core | P-02-U4 |
| ARC-010 | 4. Requirements | Polities are a single generic type with `kind` and `tier` fields; no polity, tech, region or name is | Core |  |
| ARC-011 | 4. Requirements | World truth is immutable after world generation. | Core |  |
| ARC-012 | 4. Requirements | Decide-stage code sees a polity's own state, its beliefs and public information only. | Core |  |
| ARC-013 | 4. Requirements | `Belief` supports 1–3 Gaussian components on a linear, log or logit scale, with moment-matched mean  | Core |  |
| ARC-014 | 4. Requirements | All belief updates go through `Observation`s applied in stage I1. | Core |  |
| ARC-015 | 4. Requirements | The region graph and the Sol node graph support neighbor queries and minimum-cost paths. | Core |  |
| ARC-016 | 4. Requirements | `SubjectIdx` ranges are assigned in the fixed order of §3.2, and a polity may omit a range. | Core |  |
| ARC-017 | 4. Requirements | `World.observations` SHALL hold this tick's applied observations (v1.6) | Core | P-02-U1 |
| ARC-020 | 4. Requirements | Each tick runs stages D1, D2, R1–R5, R5b, R6, R6b, R7, I1, I2 in that order. | Core |  |
| ARC-021 | 4. Requirements | Within a stage, every subsystem reads the stage-start state; blocks commit at stage end; each block  | Core |  |
| ARC-022 | 4. Requirements | Player (D1) and AI (D2) orders are validated the same way before application; invalid orders are rej | Core |  |
| ARC-023 | 4. Requirements | All state `f64`s are finite after every stage in debug and test builds. | Core |  |
| ARC-024 | 4. Requirements | Combat losses reach `force` and aggregates in the same tick, and only WS-11 functions write `force`. | Core |  |
| ARC-025 | 4. Requirements | I1 runs post-observation hooks after all of the tick's observations, and hooks touch only their own  | Core |  |
| ARC-026 | 4. Requirements | Only WS-07 writes `control`, only in R6b, and every change emits `RegionControlChanged`. | Core |  |
| ARC-027 | 4. Requirements | Every subsystem's warnings and reports SHALL be `Notification`s of a registered kind (v1.5) | Core | SYS-012 |
| ARC-028 | 4. Requirements | The player SHALL be able to set each subsystem to Manual, Advisor or Auto (v1.5) | Core | SYS-011 |
| ARC-029 | 4. Requirements | `History::advance` SHALL stop on a selected or always-on interrupt, or at the cap (v1.5) | Core | SYS-011 |
| ARC-030 | 4. Requirements | All randomness comes from `RngFactory::stream` or `WorldgenRng::stream`, as specified in §3.4. | Core |  |
| ARC-031 | 4. Requirements | RNG golden values are pinned. | Core |  |
| ARC-032 | 4. Requirements | Streams are independent of other subsystems' draw counts. | Core |  |
| ARC-033 | 4. Requirements | A stream key is never issued twice within a tick. | Core |  |
| ARC-034 | 4. Requirements | World truth for an entity depends only on (seed, tag, content ID, purpose). | Core |  |
| ARC-035 | 4. Requirements | Every RNG tag is registered, and no worldgen key is drawn twice. | Core |  |
| ARC-040 | 4. Requirements | Every displayed variable is a `Tracked`, settable only with a `Breakdown`. | Core |  |
| ARC-041 | 4. Requirements | Breakdown terms sum to the value. | Core |  |
| ARC-042 | 4. Requirements | `list_vars` lists every `Tracked` and `Lazy` variable, and each one is explainable at the current ti | Core |  |
| ARC-043 | 4. Requirements | `explain_at` returns breakdowns for past ticks via the §3.5 resolution order. | Core |  |
| ARC-044 | 4. Requirements | `Lazy` breakdowns rebuilt on query equal what inline storage would have held. | Core |  |
| ARC-045 | 4. Requirements | `explain_change` decomposes a variable's change since the previous tick. | Core |  |
| ARC-046 | 4. Requirements | History settings are user-adjustable, bounded, and never affect simulation results. | Core |  |
| ARC-050 | 4. Requirements | Content deserializes into Rust types with unknown fields rejected. | Core |  |
| ARC-051 | 4. Requirements | Validation reports all errors in one pass. | Core |  |
| ARC-052 | 4. Requirements | Setting and map are separate; a polity can be added with data only. | Core |  |
| ARC-053 | 4. Requirements | Content indices are deterministic. | Core |  |
| ARC-054 | 4. Requirements | The scenario start date SHALL come from content; no calendar year in sim code (v1.5) | Core | SYS-007 |
| ARC-055 | 4. Requirements | UI-only content SHALL stay outside the content hash (v1.6) | Core | P-02-W3 |
| ARC-056 | 4. Requirements | A scenario's `AiHigh(n)` override SHALL replace `Setting.ai_high` at worldgen (v1.6) | Core | P-02-W4, D-17a |
| ARC-060 | 4. Requirements | Two runs with the same seed, scenario and input log produce identical state hashes at every tick. | Core |  |
| ARC-061 | 4. Requirements | Save → load → continue equals an uninterrupted run. | Core |  |
| ARC-062 | 4. Requirements | Saves carry a versioned header and are rejected on mismatch. | Core |  |
| ARC-063 | 4. Requirements | Replay detects divergence. | Core |  |
| ARC-064 | 4. Requirements | Disk saves SHOULD be compressed with `Codec::Lz4` (v1.5) | Full | D-10; slice passes without it; `codec` header field is Core shape |
| ARC-070 | 4. Requirements | `orchestra run` and `validate` work as in §3.9. | Core |  |
| ARC-071 | 4. Requirements | `orchestra batch` emits the summary statistics of §3.9 as JSON, and the result doesn't depend on thr | Core | v1.7: adds `orchestra gate` (P-02-V1; tier per WS-10) |
| ARC-072 | 4. Requirements | `export` writes valid JSON of the world or of selected variables with breakdowns. | Full | Export for external tools; not needed for the slice; M4f has not built it (confirmed v1.5) |
| ARC-073 | 4. Requirements | `orchestra play` is a line-oriented console over the session API: hash equality with `replay`, tray, notes outside the hash, knowledge restrictions. | Core | New v1.7 (P-02-R7); PT-1 front end before M7 (ConOps v0.9 §10) |
| ARC-080 | 4. Requirements | Every polity exposes `Aggregates` regardless of tier. | Core |  |
| ARC-081 | 4. Requirements | A tier switch conserves aggregates. | Core |  |
| ARC-082 | 4. Requirements | Tier switches happen only in R7 and only by order. | Core |  |
| ARC-083 | 4. Requirements | A macro polity's `force` block can be promoted and demoted alone, in R7, conserving each domain pote | Core |  |
| ARC-084 | 4. Requirements | A polity absorbed this tick SHALL be dead from R7 on (v1.5) | Core | WS-06 P-02-D3, DIP-069 |
| ARC-110 | 4. Requirements | `step` SHALL return the player's `TickReport`; `validate_orders` previews a tray purely (v1.6) | Core | P-02-U2, P-02-G2 |
| ARC-111 | 4. Requirements | `History` SHALL record selected keys and player-visible notifications outside `World` (v1.6) | Core | P-02-U3 |
| ARC-112 | 4. Requirements | A run SHALL end at the scenario end month or the player polity's death (v1.6) | Core | P-02-U5 |
| ARC-090 | 4. Requirements | Pipeline overhead (stubs that touch every tracked variable) is ≤ 5 ms/tick at MVP scale. | Core | v1.6: bench at 1 + 5 HF (P-02-R6); v1.7: bounds 68 / 89 / 1,934 / 182 (P-02-S3) |
| ARC-091 | 4. Requirements | Per-subsystem budgets sum to the SYS-008 total. | Core |  |
| ARC-100 | 4. Requirements | The Tauri app builds and calls sim-core. | Core |  |

## WS-03

99 rows. **Confirmed v0.8** (2026-12-01): 12 new rows (ECO-024, 086, 087, 095–097, 104, 123, 148, 160–162); ECO-143 split (housing and pension channels → ECO-148, Full); no merges, no IDs retired. The spec is the source of truth.

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| ECO-001 | 4. Requirements | `EconBlock` has sub-blocks `shock`, `prod`, `fin`, `dist`, `demo` (high fidelity) or `macro` (macro  | Core |  |
| ECO-002 | 4. Requirements | WS-03 runs in R2 (shocks), R3 (production) and R4 (finance, monetary, distribution, demographics) on | Core |  |
| ECO-003 | 4. Requirements | All WS-03 randomness uses `"eco"` streams with enumerated purposes; the global factor uses entity `u | Core |  |
| ECO-004 | 4. Requirements | `Aggregates` gains `gov_debt` and `treasury` in reference currency (closes OQ-A4). | Core |  |
| ECO-010 | 4. Requirements | Sector output follows CES with labor-augmenting tech, public capital and the WS-05 multiplier; σ = 1 | Core |  |
| ECO-011 | 4. Requirements | Output growth has a breakdown into capital, labor, h, TFP, public capital and interaction terms that | Core |  |
| ECO-012 | 4. Requirements | Capital converges to the Solow steady state. | Core |  |
| ECO-013 | 4. Requirements | Sector reallocation produces structural transformation. | Core |  |
| ECO-014 | 4. Requirements | Labor-augmenting tech catches up to the frontier at a speed set by absorptive capacity. | Core |  |
| ECO-015 | 4. Requirements | Defense and space output = min(capacity, demand); capacity and utilization are exposed to WS-05. | Core |  |
| ECO-016 | 4. Requirements | Industrial conversion moves capital with loss c_conv over T_conv months. | Core |  |
| ECO-017 | 4. Requirements | Inflation above π_thr reduces TFP growth. | Core |  |
| ECO-020 | 4. Requirements | Regimes follow the content Markov matrix, with stress raising the exit from Expansion. | Core |  |
| ECO-021 | 4. Requirements | Shock distributions match spec. | Core |  |
| ECO-022 | 4. Requirements | Polity shocks share the non-commodity world factor with loading λ_w (v0.4). | Core |  |
| ECO-023 | 4. Requirements | `f_g` reaches economies only through WS-08b channels. | Core |  |
| ECO-024 | 4. Requirements | Destruction applies once per source, including countervalue nuclear use (§3.3). | Core | New v0.8 (P-03n) |
| ECO-030 | 4. Requirements | The IS gap responds to discretionary spending with multiplier m_G. | Core |  |
| ECO-031 | 4. Requirements | Expectations anchoring depends on CBI and monetary credibility. | Core |  |
| ECO-032 | 4. Requirements | The policy rate follows the blended Taylor rule with smoothing and the floor. | Core |  |
| ECO-033 | 4. Requirements | Hyperinflation emerges from monetary financing beyond the seigniorage maximum. | Core |  |
| ECO-034 | 4. Requirements | Price controls suppress measured inflation, accumulate overhang and release it. | Core | Core: archetype B |
| ECO-035 | 4. Requirements | Unemployment follows Okun's law. | Core |  |
| ECO-040 | 4. Requirements | Labor income and wealth marginals are lognormal-body/Pareto-tail (wealth with a zero-wealth mass p0) | Core |  |
| ECO-041 | 4. Requirements | Shape parameters move by partial adjustment toward bounded targets. | Core |  |
| ECO-042 | 4. Requirements | Every tax is content-defined and computed per panel household; revenue = Σ households = Σ bins. | Core |  |
| ECO-048 | 4. Requirements | The household panel is deterministic, adds nothing to the save, and has exact weighted marginals. | Core |  |
| ECO-049 | 4. Requirements | The joint income–wealth profile matches the US calibration. | Core |  |
| ECO-043 | 4. Requirements | Reported income responds to marginal rates with the ETI; Laffer behavior emerges. | Core |  |
| ECO-044 | 4. Requirements | Non-indexed brackets produce bracket creep. | Core |  |
| ECO-045 | 4. Requirements | Incidence outputs exist and are consistent. | Core | Stays Core (D-18(b)); only the detailed incidence screen is a WS-09 Full candidate |
| ECO-046 | 4. Requirements | The shadow-economy share follows its function and bounds. | Core | Core: archetype B |
| ECO-047 | 4. Requirements | Corruption leaks discretionary spending into rents. | Core |  |
| ECO-050 | 4. Requirements | The annual budget takes effect at fiscal-year start; a failed budget continues last year's. | Core |  |
| ECO-051 | 4. Requirements | Monthly tax adjustments are limited to the discretion band. | Core |  |
| ECO-052 | 4. Requirements | Mandatory lines follow their formulas. | Core |  |
| ECO-053 | 4. Requirements | The budget and financing identity holds every month. | Core |  |
| ECO-054 | 4. Requirements | The debt-change breakdown sums exactly. | Core |  |
| ECO-055 | 4. Requirements | Effective interest rates converge to the market yield with time constant M. | Core |  |
| ECO-056 | 4. Requirements | Reserves and auto-repay behave per the debt rule. | Core |  |
| ECO-060 | 4. Requirements | The yield has the components in §3.7, each in the breakdown. | Core |  |
| ECO-061 | 4. Requirements | The nonlinear spread is zero at d = 0, monotone, saturating, and steep near the limit. | Core |  |
| ECO-062 | 4. Requirements | Credibility moves asymmetrically toward its target. | Core |  |
| ECO-063 | 4. Requirements | The rating is a monotone map of the spread. | Core |  |
| ECO-064 | 4. Requirements | Issuance beyond market capacity raises the marginal yield continuously. | Core |  |
| ECO-065 | 4. Requirements | Financing gaps resolve continuously with no hard default. | Core |  |
| ECO-066 | 4. Requirements | Warning bands emit events with hysteresis and never change equations. | Core | v0.8: bands mapped to `eco.*` kinds (§3.8) |
| ECO-067 | 4. Requirements | The bailout facility raises conditionality continuously. | Core |  |
| ECO-070 | 4. Requirements | Trade flows use the WS-06 access matrix. | Core |  |
| ECO-071 | 4. Requirements | FX rates follow PPP plus a spread term; foreign purchases are paid from FX reserves. | Core |  |
| ECO-080 | 4. Requirements | Single-year, two-sex cohort component, stepped annually; accounting exact. | Core |  |
| ECO-081 | 4. Requirements | Interfaces use 5-year bands. | Core |  |
| ECO-082 | 4. Requirements | Mortality hits the target life expectancy. | Core |  |
| ECO-083 | 4. Requirements | Fertility is bounded and falls with income. | Core |  |
| ECO-084 | 4. Requirements | The recruitment pool goes to WS-11 and the manpower draw comes back. | Core |  |
| ECO-085 | 4. Requirements | Aging raises mandatory spending. | Core |  |
| ECO-086 | 4. Requirements | Captured personnel stay in the population, leave the labor force, and return when their war ends. | Core | New v0.8 (P-03n) |
| ECO-087 | 4. Requirements | Educational attainment by sex and band: cohort-embodied, driven by education spending per student. | Full | New v0.8 (P-03o); Core = content table; reader FRC-027 is Full |
| ECO-140 | 4. Requirements | Group wealth follows the stock-flow identity and the national-accounts anchor. | Core |  |
| ECO-141 | 4. Requirements | Group means stay ordered and shares stay bounded. | Core |  |
| ECO-142 | 4. Requirements | The wealth marginal reproduces the five group means exactly. | Core |  |
| ECO-143 | 4. Requirements | Each policy channel moves wealth in the documented direction. | Core | v0.8: housing and pension channels moved to ECO-148 |
| ECO-144 | 4. Requirements | The US and UK paths reproduce the direction and size of the historical change. | Full | Historical-path calibration (US/UK); keep as M2(a) prototype check |
| ECO-145 | 4. Requirements | The same tax-transfer system yields NL-like and BE-like wealth outcomes from pensions and housing al | Full | NL/BE calibration; prototype check |
| ECO-146 | 4. Requirements | Measured and true wealth diverge under high estate taxes. | Full | Measured vs true wealth under estate tax; prototype check |
| ECO-147 | 4. Requirements | Transitions take decades, not centuries. | Core |  |
| ECO-148 | 4. Requirements | Housing and pension instruments move wealth in the documented direction. | Full | New v0.8, split from ECO-143; Core holds own and f_p at archetype values |
| ECO-150 | 4. Requirements | Rents enter agriculture & extraction output additively, with a per-kind breakdown. | Core |  |
| ECO-151 | 4. Requirements | The rent split is booked once and only once. | Core |  |
| ECO-152 | 4. Requirements | Resource equity enters wealth without double counting. | Core |  |
| ECO-153 | 4. Requirements | Commodity net positions reach NX, reserves and import prices. | Core |  |
| ECO-155 | 4. Requirements | `extraction_share` and the rents split are published for WS-04. | Core |  |
| ECO-154 | 4. Requirements | Macro polities carry rents. | Core |  |
| ECO-090 | 4. Requirements | WS-04 inputs (cbi, corruption, stat_bias, behavior) are consumed; `EconOutcomes` are published for e | Core |  |
| ECO-091 | 4. Requirements | Behavior is projected onto keys by membership. | Core |  |
| ECO-092 | 4. Requirements | The WS-05 interface is complete in both directions. | Core |  |
| ECO-093 | 4. Requirements | WS-11 upkeep is funded up to appropriation. | Core |  |
| ECO-094 | 4. Requirements | WS-06 receives the public rating, RER and trade dependence; WS-06 bailout availability gates `DrawBa | Core |  |
| ECO-095 | 4. Requirements | The `intelligence` line publishes its paid amount; `structural_truth` is a pure accessor. | Core | New v0.8 (P-03-D1) |
| ECO-096 | 4. Requirements | Reparations move FX from payer to payee monthly, with public arrears. | Core | New v0.8 (P-03-D1) |
| ECO-097 | 4. Requirements | Bailout draws priced at lender rate + 100 bp; Fund rate = HF mean policy rate. | Core | New v0.8 (P-03-D1) |
| ECO-100 | 4. Requirements | Structural parameters are per-polity truth with polity beliefs that narrow with observation. | Core |  |
| ECO-101 | 4. Requirements | `project()` uses only `PolityView`. | Core |  |
| ECO-102 | 4. Requirements | The projection is exact when beliefs equal truth and shocks are off, and degrades with belief error. | Core |  |
| ECO-103 | 4. Requirements | Official statistics carry bias and noise. | Core |  |
| ECO-104 | 4. Requirements | The decide-stage economic view carries official statistics only; the CB rule uses belief r*. | Core | New v0.8 (F-37) |
| ECO-110 | 4. Requirements | The summary view exposes rounded headline numbers; the detail view exposes the incidence table; both | Core |  |
| ECO-111 | 4. Requirements | Every WS-03 displayed variable is `Tracked` with a breakdown. | Core |  |
| ECO-120 | 4. Requirements | Macro polities run the §3.13 reduced form. | Core |  |
| ECO-121 | 4. Requirements | Tier switches conserve gdp, population, gov_debt and treasury. | Core |  |
| ECO-122 | 4. Requirements | Macro and high-fidelity versions of the same polity agree statistically. | Core |  |
| ECO-123 | 4. Requirements | Macro `def_share` scales with WS-06 `macro_posture`. | Core | New v0.8 (P-03-D1) |
| ECO-130 | 4. Requirements | Baseline batch runs meet every §6.1 criterion. | Core | v0.8: §6.0 batch table (P-03-R1) |
| ECO-131 | 4. Requirements | Each failure mode is reachable by policy, on a plausible timescale. | Core |  |
| ECO-132 | 4. Requirements | WS-03 stays within its time budget. | Core |  |
| ECO-133 | 4. Requirements | WS-03 is deterministic. | Core |  |
| ECO-160 | 4. Requirements | `econ::ai_orders` follows §3.17. | Core | New v0.8 (P-03-D2) |
| ECO-161 | 4. Requirements | A territory transfer moves the region's share of population, capital and wealth. | Core | New v0.8 (P-03-D4) |
| ECO-162 | 4. Requirements | Absorption merges the absorbed economy and repudiates its debt. | Core | New v0.8 (P-03-D4) |

## WS-04

v0.8 draft (WS-04 factions revision, 2026-12-05; v0.6 approved by Sean 2026-12-02). 105 rows: Core 101 · Full 4; GOV-063 merged into GOV-076 (ID retired); v0.7 added GOV-100 (Core); v0.8 added Core GOV-018, 019, 023, 024, 039, 101–106, 108–113 and Full GOV-029, 107 (P-04-R2–R11). The spec is the source of truth.

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| GOV-001 | 5. Requirements | A government type SHALL be the §4.1 parameter set, loaded from content; presets SHALL be data. | Core |  |
| GOV-002 | 5. Requirements | Institution parameters SHALL be validated for range and consistency, reporting all errors in one pas | Core |  |
| GOV-003 | 5. Requirements | Any valid parameter set SHALL be playable. | Core |  |
| GOV-004 | 5. Requirements | S_people, W_people and ρ SHALL be derived and displayed. | Core |  |
| GOV-005 | 5. Requirements | `cbi` SHALL change only through reform, coup, revolution or imposition, and SHALL reach WS-03 the ne | Core |  |
| GOV-006 | 5. Requirements | Institution control SHALL follow the §4.2 rules, including law overrides. | Core |  |
| GOV-007 | 5. Requirements | Clout SHALL be Σ_i W_i·q_fi, with executive control computed in a second pass. | Core |  |
| GOV-008 | 5. Requirements | Institutions with no active controllers SHALL spread their weight pro rata. | Core |  |
| GOV-009 | 5. Requirements | The `regions` institution SHALL follow the `Territorial` rule, and the `federal` and `confederal` ov | Core | Core: `federal` and `confederal` overlays for grouped latent polities (D-15), applied at independence |
| GOV-010 | 5. Requirements | Factions, membership selectors and activation conditions SHALL be content. | Core |  |
| GOV-011 | 5. Requirements | Membership SHALL allow split shares, conserve headcount, and be published to WS-03. | Core |  |
| GOV-012 | 5. Requirements | Navy and Aerospace SHALL activate and deactivate on personnel share with hysteresis. | Core |  |
| GOV-013 | 5. Requirements | Oligarch control SHALL follow who sits in the economy's top bins (reworded v0.6, G-32). | Core | Reworded v0.6 (G-32) |
| GOV-014 | 5. Requirements | Coercion SHALL come from WS-11 personnel × readiness × weight. | Core |  |
| GOV-015 | 5. Requirements | Ideal drift and Unity pull SHALL be bounded and follow §4.2/§4.8 (v0.8: the cap is `drift_cap`). | Core | Amended v0.8 |
| GOV-016 | 5. Requirements | Each faction SHALL have 2–8 salient axes with relative salience s_fa > 0, and the ideology term SHAL | Core | Amended v0.8 |
| GOV-017 | 5. Requirements | Factions SHOULD carry display fields `color` (hex) and `glyph` (one letter), unique per polity (v0.6 | Full | New v0.6 (P-04-U1); fields optional with defaults |
| GOV-018 | 5. Requirements | The default faction set SHALL leave at most 15% of the population unrepresented (v0.8, P-04-R2). | Core | New v0.8 |
| GOV-019 | 5. Requirements | Factions with `sound_money` SHALL carry the §4.4 sound-money term, and `mat_scale` SHALL scale every | Core | New v0.8 |
| GOV-020 | 5. Requirements | The axes SHALL be content-defined (Core content: eight) and computed as p_a = tanh(Σ M(x − x⁰)) (rew | Core | Amended v0.8 |
| GOV-021 | 5. Requirements | Every instrument (budget line, tax and regulation value, law option, Spoils, institution parameter)  | Core |  |
| GOV-022 | 5. Requirements | Axis breakdowns SHALL have one term per contributing instrument. | Core |  |
| GOV-023 | 5. Requirements | The economic climate and Overton window SHALL follow §4.3a (v0.8, P-04-R3). | Core | New v0.8 |
| GOV-024 | 5. Requirements | Ideals SHALL drift toward the window in good times and away from it in hard times, bounded (v0.8, P- | Core | New v0.8 |
| GOV-029 | 5. Requirements | Auto-labels SHOULD name the coalition and each bloc by the nearest content prototype plus a size wor | Full | New v0.8 |
| GOV-030 | 5. Requirements | U_f SHALL be the sum of the §4.4 terms, each a labeled breakdown term. | Core |  |
| GOV-031 | 5. Requirements | The material term SHALL come from `EconOutcomes` and decompose exactly. | Core |  |
| GOV-032 | 5. Requirements | Expectations SHALL adapt as specified. | Core |  |
| GOV-033 | 5. Requirements | Rents SHALL dilute with W and reach only the coalition. | Core |  |
| GOV-034 | 5. Requirements | Loyalty SHALL secure only (1 − ρ) of private goods. | Core |  |
| GOV-035 | 5. Requirements | The rents/public-goods trade-off SHALL emerge by regime (revised v0.5, G-15). | Core |  |
| GOV-036 | 5. Requirements | A, Λ, axes and probabilities SHALL use the squash rule. | Core |  |
| GOV-037 | 5. Requirements | Inflation incidence SHALL reach factions through WS-03's `inflation_loss`, counted once inside `real | Core | New v0.6 |
| GOV-038 | 5. Requirements | Shortage under price controls SHALL appear as its own material term (v0.6, WS-03 P-04-E1). | Core | New v0.6 (P-04-E1) |
| GOV-039 | 5. Requirements | Rents under a free press SHALL cost legitimacy and non-coalition approval and add to corruption capa | Core | New v0.8 |
| GOV-040 | 5. Requirements | Coalition formation SHALL be validated (θ on c⁻, Λ ≥ −0.1, PC). | Core |  |
| GOV-041 | 5. Requirements | Members SHALL leave after 3 ticks below −0.3 − 0.2·(Q_C − 0.5) (amended v0.8, P-04-R4). | Core | Amended v0.8 |
| GOV-042 | 5. Requirements | Minority governments SHALL trigger the §4.5 consequences. | Core |  |
| GOV-043 | 5. Requirements | Elections SHALL follow §4.5, with the campaign term, and form opposition coalitions deterministicall | Core | Amended v0.8 |
| GOV-044 | 5. Requirements | Unhappier electorates SHALL remove incumbents more often. | Core |  |
| GOV-045 | 5. Requirements | Succession events SHALL occur at 1/μ with the window multiplier. | Core |  |
| GOV-046 | 5. Requirements | Presets with an `extrication_constitution` SHALL exit by the §4.6 negotiated hazard (v0.5). | Core |  |
| GOV-047 | 5. Requirements | Patron and rebel support SHALL enter coup and revolution hazards, success and unrest per §4.6 and §4 | Core | New v0.6 |
| GOV-048 | 5. Requirements | WS-06 `Impose` and `Restore` regime changes SHALL apply in R5 of the same tick as forced reforms wit | Core | New v0.6 |
| GOV-049 | 5. Requirements | Annexation SHALL raise the annexer's unrest by the §4.6 decaying term (v0.6, P-04-D5). | Core | New v0.6 |
| GOV-050 | 5. Requirements | Legitimacy SHALL be a stock driven by the weighted sources. | Core |  |
| GOV-051 | 5. Requirements | Unrest SHALL be a stock; repression SHALL work only through loyal security. | Core |  |
| GOV-052 | 5. Requirements | Corruption SHALL move toward max(target, floor) and be exported. | Core |  |
| GOV-053 | 5. Requirements | Coup and revolution hazards SHALL be logistic in the §4.6 terms, displayed as monthly probabilities  | Core |  |
| GOV-054 | 5. Requirements | Coup outcomes SHALL follow §4.6. | Core |  |
| GOV-055 | 5. Requirements | Revolution outcomes SHALL follow §4.6, including colonial independence for every colonial administra | Core | Covers all 16 colonial administrations, latent ones included (P-04-R1) |
| GOV-056 | 5. Requirements | Past coups SHALL raise coup risk. | Core |  |
| GOV-057 | 5. Requirements | Baseline crisis rates SHALL fall in the §7.2 bands. | Core | N in polity-runs, §7.2 batch table (P-10-R1) |
| GOV-058 | 5. Requirements | Governance dynamics SHALL stay bounded. | Core |  |
| GOV-059 | 5. Requirements | There SHALL be at most one irregular regime change per polity per tick, in a fixed order. | Core |  |
| GOV-060 | 5. Requirements | PC SHALL accrue and be spent per §4.7; overdrafts SHALL be blocked. | Core |  |
| GOV-061 | 5. Requirements | Ethics SHALL bound policy. | Core |  |
| GOV-062 | 5. Requirements | Institutional vetoes SHALL follow §4.7; overrides SHALL need `decree_powers`. | Core | Amended v0.8 |
| GOV-063 | 5. Requirements | *Merged in v0.6 into GOV-076* (both: more vetoing institutions, fewer accepted changes). ID retired. | — | Merged into GOV-076 (v0.6) |
| GOV-064 | 5. Requirements | WS-03, WS-05, WS-06, WS-08b/WS-08c, WS-11 and WS-04 SHALL apply identical gates. | Core |  |
| GOV-065 | 5. Requirements | `EnactBudget` SHALL be scored with `econ::project`; a block SHALL keep last year's budget. | Core |  |
| GOV-066 | 5. Requirements | The discretion band SHALL scale with executive weight. | Core |  |
| GOV-067 | 5. Requirements | The Unity program SHALL follow §4.8. | Core |  |
| GOV-068 | 5. Requirements | War, general-mobilization and nuclear orders SHALL be gated per §3.4 (v0.6, P-04-D3, P-04f). | Core | New v0.6 |
| GOV-069 | 5. Requirements | Crisis and war outcomes and nuclear use SHALL move legitimacy per §4.6 (v0.6, P-04-D3, P-04f). | Core | New v0.6 |
| GOV-070 | 5. Requirements | A reform SHALL be a target `Institutions` with distance D and PC cost. | Core |  |
| GOV-071 | 5. Requirements | Deliberation SHALL use support under the target rules. | Core |  |
| GOV-072 | 5. Requirements | Reforms SHALL fail by stall or veto with §4.9 penalties. | Core |  |
| GOV-073 | 5. Requirements | Ratified reforms SHALL apply with transition effects. | Core |  |
| GOV-074 | 5. Requirements | Decree reforms SHALL apply at once with the extraconstitutional penalties. | Core |  |
| GOV-075 | 5. Requirements | A player SHALL be able to build a custom government from parameters. | Core |  |
| GOV-076 | 5. Requirements | Accepted changes and reform success SHALL fall with vetoing institutions, and reform success with di | Core | Absorbs GOV-063 |
| GOV-077 | 5. Requirements | Reform support SHALL rise with incumbent strength and threat (v0.5, G-16). | Core |  |
| GOV-078 | 5. Requirements | Gradual reform SHOULD be safer than rapid reform in batch (v0.5, G-16; Full v0.6: the convex shift i | Full | Full: batch evidence only; the convex shift is Core in GOV-073 |
| GOV-080 | 5. Requirements | Affinities and lobby formation SHALL follow §4.11. | Core |  |
| GOV-081 | 5. Requirements | Lobby pressure SHALL reach WS-06 and alignment SHALL feed back. | Core |  |
| GOV-082 | 5. Requirements | `gov::ai_orders` SHALL emit the §3.6 default rule from `PolityView` and the WS-06 `Strategy` only (v | Core | New v0.6; Amended v0.8 |
| GOV-083 | 5. Requirements | `revolution_odds` SHALL be a pure function of an observer's beliefs and rebel support (v0.6, P-04-D6 | Core | New v0.6 |
| GOV-084 | 5. Requirements | Conscription term, draft band and an ordered women's-status option SHALL be exposed to WS-11 per §3. | Core | New v0.6 |
| GOV-085 | 5. Requirements | WS-03 inputs SHALL be read same-tick. | Core |  |
| GOV-086 | 5. Requirements | WS-04 outputs to WS-03 SHALL match §3.2 and §4.10 and be read next tick. | Core |  |
| GOV-087 | 5. Requirements | The WS-11 exchange SHALL follow §3.3. | Core |  |
| GOV-088 | 5. Requirements | The WS-06 exchange SHALL follow §3.3. | Core |  |
| GOV-089 | 5. Requirements | WS-08a start fields SHALL map completely. | Core |  |
| GOV-090 | 5. Requirements | Macro polities SHALL run the §4.12 reduced form. | Core |  |
| GOV-091 | 5. Requirements | Tier switches SHALL conserve the governance state. | Core |  |
| GOV-092 | 5. Requirements | Macro and high-fidelity crisis rates SHALL agree. | Core |  |
| GOV-095 | 5. Requirements | Governance SHALL be deterministic and draw only from §4.13 streams. | Core |  |
| GOV-096 | 5. Requirements | Every §4.13 variable SHALL be listed and explainable. | Core |  |
| GOV-097 | 5. Requirements | R5 SHALL fit its budget. | Core | Amended v0.8 |
| GOV-098 | 5. Requirements | No faction, axis, institution, law, preset or status group SHALL be hard-coded. | Core |  |
| GOV-099 | 5. Requirements | Every §3.7 warning band and crisis event SHALL raise its registered `gov.*` notification (v0.6, P-02 | Core | New v0.6 |
| GOV-100 | 5. Requirements | `gate_preview` SHALL return `gate_orders`' gates with the veto margins, ethics slacks and PC cost be | Core | New v0.7 (P-04-U2); Amended v0.8 |
| GOV-101 | 5. Requirements | Opposition blocs SHALL be partitioned per §4.14, deterministically, with N_eff and divided-governmen | Core | New v0.8 |
| GOV-102 | 5. Requirements | Bloc size, cohesion and pivotal members SHALL follow §4.14 (P-04-R4). | Core | New v0.8 |
| GOV-103 | 5. Requirements | Mobilization M SHALL scale the faction term of R*, labor militancy and revolution success (P-04-R4). | Core | New v0.8 |
| GOV-104 | 5. Requirements | Demands, rent claims and the agenda SHALL follow §4.14 and be published (P-04-R4). | Core | New v0.8 |
| GOV-105 | 5. Requirements | A negative majority SHALL be detected and SHALL halve PC income and add ln 1.5 to coup and revolutio | Core | New v0.8 |
| GOV-106 | 5. Requirements | Constructive no-confidence and floor-crossing SHALL follow §4.14 (P-04-R9). | Core | New v0.8 |
| GOV-107 | 5. Requirements | Non-electoral coalitions SHOULD split into hardliners and softliners when Q_C < 0.35 (P-04-R9 item 7 | Full | New v0.8 |
| GOV-108 | 5. Requirements | Climate-driven drift and blocs SHALL reproduce the S12–S16 orderings (P-04-R10). | Core | New v0.8 |
| GOV-109 | 5. Requirements | Effective autonomy SHALL follow §4.15, including party-state subordination and dormant federalism (P | Core | New v0.8 |
| GOV-110 | 5. Requirements | Veto margins SHALL include the corporate stake per §4.15, and α ≡ 0 SHALL reproduce v0.7 (P-04-R7). | Core | New v0.8 |
| GOV-111 | 5. Requirements | Autonomous shares SHALL leave the clout pool and Σ_f c_f SHALL stay 1 (P-04-R7). | Core | New v0.8 |
| GOV-112 | 5. Requirements | Institutional morale SHALL follow §4.15 and feed effects, override costs and the coup logit (P-04-R7 | Core | New v0.8 |
| GOV-113 | 5. Requirements | The judiciary SHALL follow the career-judiciary rule (P-04-R8). | Core | New v0.8 |

## WS-05

119 rows. **Confirmed v0.8** (2026-12-07, approved by Sean, POAM #336): Core 108, Full 11; RND-130–136 Core new (P-05-R3–R7 design variants); RND-137, RND-138 Core new (real-world replicability, added at Sean's direction, #339). **Confirmed v0.7** (2026-12-04, approved by Sean, POAM #330): Core 99, Full 11; RND-110–126 Core and RND-127 Full new (P-05-R2, multiyear commitments in RND-127). **v0.5** (2026-11-30): Core 82, Full 10; RND-066 merged into RND-065; RND-046, 072, 096, 107, 108 new. The spec is the source of truth.

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| RND-001 | 5. Requirements | Tech lines SHALL expand into generation techs with deterministic IDs, dense indices, dates and costs | Core |  |
| RND-002 | 5. Requirements | Truth per tech SHALL depend only on (seed, content ID) and be identical for every polity. | Core |  |
| RND-003 | 5. Requirements | Historical techs (D ≤ scenario start) SHALL always work and have nominal-mode performance. | Core |  |
| RND-004 | 5. Requirements | Viability, gate and performance truth SHALL follow the content priors. | Core |  |
| RND-005 | 5. Requirements | Boost edges SHALL follow §4.1.2. | Core |  |
| RND-006 | 5. Requirements | Dead-end frequency SHALL match the content class mix, with soft outnumbering hard. | Core |  |
| RND-007 | 5. Requirements | Soft gates SHALL be drawn per §4.1.3 from authored candidates only and SHALL NOT form cycles. | Core |  |
| RND-008 | 5. Requirements | Repeatable lines SHALL follow §4.1.4. | Core |  |
| RND-009 | 5. Requirements | Physics bases and gating schedules SHALL follow §4.1.3 and §4.1.5. | Core |  |
| RND-010 | 5. Requirements | Each known tech SHALL have the three §4.2.1 subjects with priors equal to the sampling distributions | Core |  |
| RND-011 | 5. Requirements | Binary evidence SHALL reproduce the exact Bernoulli posterior. | Core |  |
| RND-012 | 5. Requirements | Beliefs SHALL be calibrated. | Core | Batch in polity-runs (D-9) |
| RND-013 | 5. Requirements | Beliefs SHALL converge toward truth as research increases. | Core |  |
| RND-014 | 5. Requirements | Observations SHALL be pooled: at most one per subject per quarter (plus one per test), with precisio | Core |  |
| RND-015 | 5. Requirements | Fielding SHALL be public. | Core |  |
| RND-016 | 5. Requirements | Cross-generation inference SHALL follow §4.2.5. | Core |  |
| RND-017 | 5. Requirements | Espionage SHALL never make the thief more certain than the target. | Core |  |
| RND-018 | 5. Requirements | Science from unclassified civil lines SHALL be published with σ×√2; defense and classified science S | Core |  |
| RND-019 | 5. Requirements | Decide-stage code SHALL NOT be able to read truth or hidden project draws. | Core |  |
| RND-028 | 5. Requirements | Basis updates SHALL be exact (§4.2.8). | Core |  |
| RND-029 | 5. Requirements | The maturity label SHALL follow §4.2.9. | Core |  |
| RND-020 | 5. Requirements | Field effort SHALL be split by priority and convert to maturity and precision per §4.3. | Core |  |
| RND-021 | 5. Requirements | Premature work SHALL cost exp(Δyears/τ_p). | Core |  |
| RND-022 | 5. Requirements | Discovery SHALL follow the hazard in §4.4 and need known prerequisites. | Core |  |
| RND-023 | 5. Requirements | `Requires` gates SHALL block at progress 0.7 with field hints, and gate events SHALL prove viability | Core |  |
| RND-025 | 5. Requirements | `Penalty` gates SHALL follow §4.4. | Core |  |
| RND-026 | 5. Requirements | Science SHALL reveal gate hints per §4.4. | Core |  |
| RND-024 | 5. Requirements | Boost edges SHALL cut effort and be revealed per §4.4. | Core |  |
| RND-027 | 5. Requirements | `SciBoost` SHOULD follow annex §C. | Full | Annex §C; Core multiplier 1 |
| RND-030 | 5. Requirements | Slots SHALL be clamp(round(√(B/B_slot)), 1, 20); new projects beyond slots SHALL be rejected. | Core |  |
| RND-031 | 5. Requirements | The funding response SHALL follow §4.5.2. | Core |  |
| RND-032 | 5. Requirements | Execution growth SHALL use the §4.5.3 distributions, drawn once at start from the project stream. | Core |  |
| RND-033 | 5. Requirements | Cost growth SHALL be calibrated to the anchors. | Core |  |
| RND-034 | 5. Requirements | EVM quantities and the EAC breakdown SHALL be exact. | Core |  |
| RND-035 | 5. Requirements | Tests SHALL follow §4.5.5; dead-end projects SHALL never complete. | Core |  |
| RND-036 | 5. Requirements | Completion SHALL prove the tech and unlock its consequences. | Core |  |
| RND-037 | 5. Requirements | Spec changes SHALL rework per §4.5.6. | Core |  |
| RND-038 | 5. Requirements | `estimate()` SHALL be calibrated. | Core |  |
| RND-039 | 5. Requirements | Cancelling a project SHALL refund nothing and keep evidence already gained. | Core |  |
| RND-040 | 5. Requirements | The Core contract types (`Arsenal`, `CostPlus`, `FixedPrice`) SHALL apply the §4.8.5 payments, fees  | Core | Core types Arsenal, CostPlus, FixedPrice; SpecialAccess and CommercialMilestone are Full (RND-042/043) |
| RND-041 | 5. Requirements | Fixed-price risk SHALL fall on the contractor, and acceptance SHALL follow the expected-loss rule. | Core | Distress, bailout, restructuring split to RND-046 (Full) |
| RND-042 | 5. Requirements | Special-access eligibility and effects SHOULD follow annex §F. | Full | Annex §F |
| RND-043 | 5. Requirements | Commercial-milestone projects SHOULD keep IP with the contractor and can stall (annex §F). | Full | Annex §F |
| RND-044 | 5. Requirements | Private ventures SHOULD start and run per annex §G. | Full | Annex §G |
| RND-045 | 5. Requirements | `auto_design` SHALL return a deterministic feasible draft. | Core |  |
| RND-046 | 5. Requirements | Contractor distress, bailout, restructuring and the full capital memo account SHOULD follow annex §F | Full | New v0.5 (split from RND-041); annex §F |
| RND-050 | 5. Requirements | Designs SHALL be built from hull classes in 8 domains with typed slots (26 hulls in the Core tranche | Core | 26 Core hulls (§6.3) |
| RND-051 | 5. Requirements | Feasibility SHALL reject drafts that break slot, mass or power limits and name the binding constrain | Core |  |
| RND-052 | 5. Requirements | Derived stats SHALL follow §4.6.3 ops and laws with exact breakdowns. | Core |  |
| RND-053 | 5. Requirements | Component stats SHALL scale with the true performance and cost of their tech. | Core |  |
| RND-054 | 5. Requirements | Specified stats SHALL use the owner's beliefs; achieved stats SHALL use truth and be revealed at acc | Core |  |
| RND-055 | 5. Requirements | `believed_stats` for another polity's design SHALL use only the viewer's beliefs. | Core |  |
| RND-056 | 5. Requirements | Stored design stats SHALL equal a fresh recomputation, and placement SHALL never affect them. | Core |  |
| RND-057 | 5. Requirements | `DesignStats` SHALL fill every field WS-11 needs for the salvo and Lanchester inputs. | Core |  |
| RND-058 | 5. Requirements | Munition deliveries SHALL carry the delivering design's stats as a lot. | Core |  |
| RND-059 | 5. Requirements | Launch vehicles and spacecraft SHALL publish the WS-08b fields; capability flags and v_e SHALL follo | Core |  |
| RND-060 | 5. Requirements | Rotary-wing SHALL be a craft domain whose hulls have a lift slot and role slots. | Core | Core tranche loads utility and attack |
| RND-061 | 5. Requirements | Tech content SHALL pass the believability rules (§6.4), and the Core tranche SHALL be closed under r | Core | Core tranche closed under references |
| RND-062 | 5. Requirements | Niche components SHOULD lose on at least one objective stat. | Full | Niche craft are Full content; annex §D |
| RND-065 | 5. Requirements | Lot costs SHALL follow §4.7.1 and the §4.7.2 rate term. | Core | RND-066 merged here |
| RND-067 | 5. Requirements | Deliveries SHALL respect lead time and WS-03 capacity. | Core |  |
| RND-068 | 5. Requirements | Producibility SHALL be drawn once and revealed at the first lot. | Core |  |
| RND-069 | 5. Requirements | Revisions SHALL reset learning per §4.7.3, and refit lots SHALL be priced at the changed share. | Core |  |
| RND-070 | 5. Requirements | O&S SHALL follow §4.7.4. | Core |  |
| RND-071 | 5. Requirements | A quantity cut SHALL raise unit cost (death spiral reachable). | Core |  |
| RND-072 | 5. Requirements | Ship lines SHOULD respect shipyard capacity per annex §I. | Full | New v0.5 (P-05d); annex §I |
| RND-080 | 5. Requirements | Quotes SHALL follow §4.8.1 prices, leads and dependency scores. | Core |  |
| RND-081 | 5. Requirements | Sellers SHALL accept by policy tier, embargo and capacity per §4.8.2. | Core |  |
| RND-082 | 5. Requirements | Arms deals SHALL deliver from the seller's line, pay through WS-03 FX, raise the seller's N and emit | Core |  |
| RND-083 | 5. Requirements | Licenses SHALL run a setup project, then domestic production with royalties and tech transfer. | Core |  |
| RND-084 | 5. Requirements | Provenance SHALL be tracked per slot and drive embargo effects. | Core |  |
| RND-085 | 5. Requirements | `arms_dependency[j]` SHALL be the 12-month value share dependent on j. | Core |  |
| RND-086 | 5. Requirements | Contractor competence SHOULD scale growth and evolve per annex §F. | Full | Competence constant in Core; annex §F |
| RND-087 | 5. Requirements | Reverse engineering SHOULD work per annex §H. | Full | Annex §H |
| RND-088 | 5. Requirements | Macro procurement SHALL split and allocate per §4.8.8. | Core |  |
| RND-089 | 5. Requirements | Offers SHALL follow §4.8.2. | Core |  |
| RND-090 | 5. Requirements | WS-03 line demand and funding SHALL follow §3.4. | Core |  |
| RND-091 | 5. Requirements | `M_s` and indices SHALL be relative and bounded per §4.9. | Core |  |
| RND-092 | 5. Requirements | Espionage and absorption yield SHALL follow §4.2.6 and §3.5 and transfer maturity on the next R3. | Core |  |
| RND-093 | 5. Requirements | Deliveries SHALL reach WS-11 and WS-08 in the same tick. | Core |  |
| RND-094 | 5. Requirements | The fissile multiplier SHALL follow P-05b. | Core |  |
| RND-095 | 5. Requirements | WS-08a `tech.level` and `tech.nuclear` SHALL map per §3.9. | Core |  |
| RND-096 | 5. Requirements | Second-hand sales SHOULD follow annex §E. | Full | New v0.5 (P-05c); annex §E |
| RND-100 | 5. Requirements | Macro polities SHALL run §4.10 and hold no tech belief subjects. | Core |  |
| RND-101 | 5. Requirements | Every WS-05 `Tracked` variable SHALL have a breakdown. | Core |  |
| RND-102 | 5. Requirements | WS-05 SHALL be deterministic and order-independent. | Core |  |
| RND-103 | 5. Requirements | WS-05 SHALL stay within its time and memory budgets. | Core |  |
| RND-104 | 5. Requirements | `M_s` SHALL NOT spiral. | Core |  |
| RND-105 | 5. Requirements | Repeatable levels SHALL be a per-line counter with zero-padded IDs and one belief subject per line. | Core |  |
| RND-106 | 5. Requirements | Every non-munition hull SHALL name a WS-07 target class, and no munition hull SHALL (P-05-C1, P-05-C | Core | P-05-C2: None for munitions |
| RND-107 | 5. Requirements | Every §3.11 notification kind SHALL be raised through the WS-02 notification contract. | Core | New v0.5 (SYS-012) |
| RND-108 | 5. Requirements | `rnd::ai_orders` SHALL implement the §3.5 AI policy from `PolityView` only. | Core | New v0.5 (P-05-D1) |
| RND-110 | 5. Requirements | A requirement SHALL hold ≤ 8 parameters with threshold, objective, weight and key flag, plus quantit | Core | New v0.7 (P-05-R2) |
| RND-111 | 5. Requirements | Every requirement SHALL include the mandatory parameters (APUC; availability for manned and space hu | Core | New v0.7 (P-05-R2) |
| RND-112 | 5. Requirements | The six requirement stats SHALL follow §4.6.3 item 7 with exact breakdowns. | Core | New v0.7 (P-05-R2) |
| RND-113 | 5. Requirements | `p_meet` SHALL be the comonotone quantile probability (§4.13.4). | Core | New v0.7 (P-05-R2) |
| RND-114 | 5. Requirements | The design-margin term SHALL add to u per §4.5.3. | Core | New v0.7 (P-05-R2) |
| RND-115 | 5. Requirements | Contractor attributes SHALL be drawn once from the keyed stream per §4.8.5. | Core | New v0.7 (P-05-R2) |
| RND-116 | 5. Requirements | Bids SHALL be generated per §4.13.3, deterministically, and either meet every KPP at P(meet) ≥ 0.5 o | Core | New v0.7 (P-05-R2) |
| RND-117 | 5. Requirements | Specialty know-how SHALL lower the u a contractor's bid uses. | Core | New v0.7 (P-05-R2) |
| RND-118 | 5. Requirements | Every bid SHALL quote trades for binding KPPs per §4.13.4. | Core | New v0.7 (P-05-R2) |
| RND-119 | 5. Requirements | Bid value and the AI award SHALL follow §4.13.4; no value accrues above the objective. | Core | New v0.7 (P-05-R2) |
| RND-120 | 5. Requirements | At-risk notices SHALL fire on first crossing of 0.5 and 0.2 with priced options. | Core | New v0.7 (P-05-R2) |
| RND-121 | 5. Requirements | `ChangeRequirement` after award SHALL price rework through the `ChangeSpec` rules. | Core | New v0.7 (P-05-R2) |
| RND-122 | 5. Requirements | Acceptance SHALL verify `achieved` against each threshold; a missed KPP SHALL block production until | Core | New v0.7 (P-05-R2) |
| RND-123 | 5. Requirements | APUC and PAUC SHALL follow §4.7.5. | Core | New v0.7 (P-05-R2) |
| RND-124 | 5. Requirements | `opt.naval` SHALL apply its multipliers and grant its flag. | Core | New v0.7 (P-05-R2) |
| RND-125 | 5. Requirements | Staff drafts SHALL follow §4.13.2 (threat-based thresholds, triggers, one open draft per hull class) | Core | New v0.7 (P-05-R2) |
| RND-126 | 5. Requirements | Requirement-level lessons SHALL emerge in batch (M2(b) B10). | Core | New v0.7 (P-05-R2) |
| RND-127 | 5. Requirements | Full: multiyear commitments, mission-level requirements, competitive prototyping, bid costs, incenti | Full | New v0.7 (P-05-R2) |
| RND-130 | 5. Requirements | Revision effort and months SHALL scale with the changed share χ per §4.6.3 item 5. | Core | New v0.8 (P-05-R3) |
| RND-131 | 5. Requirements | Hull options SHALL apply per §4.6.7, at most once each. | Core | New v0.8 (P-05-R4) |
| RND-132 | 5. Requirements | Sibling-hull revisions SHALL follow §4.6.7 and §4.7.3. | Core | New v0.8 (P-05-R4) |
| RND-133 | 5. Requirements | Buyer-funded variants SHALL follow §4.8.2a. | Core | New v0.8 (P-05-R5) |
| RND-134 | 5. Requirements | Licensee revisions, royalties and re-export SHALL follow §4.8.2b. | Core | New v0.8 (P-05-R6) |
| RND-135 | 5. Requirements | A revision SHALL inherit its base's requirement unless the order names another or `None`. | Core | New v0.8 (P-05-R7) |
| RND-136 | 5. Requirements | Variant lessons SHALL emerge in batch (M2(b) B11). | Core | New v0.8 (P-05-R3–R7) |
| RND-137 | 5. Requirements | Every Core hull class SHALL let fixture drafts of its ≥ 2 reference systems fill each mission subsystem in its own slot. | Core | New v0.8 (#338, #339) |
| RND-138 | 5. Requirements | Fixture drafts of reference systems SHALL match published stats within the §4.6.8 bands. | Core | New v0.8 (#338, #339) |

## WS-06

**Confirmed v0.4** (2026-12-04): 82 rows, Core 76, Full 6 (new DIP-045 Core, DIP-115 Full). **Confirmed v0.3** (2026-11-30): 80 rows, Core 75, Full 5; annex `docs/specs/full/WS-06-full.md`. The spec is the source of truth from here; this list is kept for the record. Changes from the first pass: DIP-060 narrowed to the Core ladder steps; DIP-033 absorbs the allegation trigger (DIP-032 stays Full as a rate band); new DIP-085, 086, 114 (Full) and DIP-110–113, 120–123, 130 (Core). No merges.

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| DIP-001 | 5. Requirements | `dip` is world-level, owned by WS-06, written only in R1 and R6. | Core |  |
| DIP-002 | 5. Requirements | `wars(world)` returns active wars with WS-07's fields; hostility is opposite sides of an active war. | Core |  |
| DIP-003 | 5. Requirements | Runtime ownership is WS-06's; tick 0 equals `ownership.ron`. | Core |  |
| DIP-004 | 5. Requirements | Settlements and transfers follow WS-07 §3.5 and are this tick's only. | Core |  |
| DIP-005 | 5. Requirements | No AI decision outside D2; WS-06 starts no war in R6. | Core |  |
| DIP-006 | 5. Requirements | D2 code uses `PolityView` only. | Core |  |
| DIP-007 | 5. Requirements | Invalid AI orders are rejected like player orders. | Core |  |
| DIP-010 | 5. Requirements | Affinity follows §4.1.1–4.1.2. | Core |  |
| DIP-011 | 5. Requirements | Affinity breakdown terms sum to the value. | Core |  |
| DIP-012 | 5. Requirements | Threat uses beliefs, not truth. | Core |  |
| DIP-013 | 5. Requirements | Sphere anchor rules and hysteresis. | Core |  |
| DIP-014 | 5. Requirements | Access matrix rules. | Core |  |
| DIP-015 | 5. Requirements | Bailout availability. | Core |  |
| DIP-020 | 5. Requirements | Treaty clauses follow §4.3.1. | Core |  |
| DIP-021 | 5. Requirements | Tick-0 treaties are legal and complete. | Core |  |
| DIP-022 | 5. Requirements | Permission clauses gate other subsystems' orders. | Core |  |
| DIP-023 | 5. Requirements | Treaty lifecycle. | Core |  |
| DIP-024 | 5. Requirements | Obligations are never enforced by order rejection. | Core |  |
| DIP-030 | 5. Requirements | Compliance evidence is exact under the observer's model. | Core |  |
| DIP-031 | 5. Requirements | Detection rises with effort and magnitude. | Core |  |
| DIP-032 | 5. Requirements | Allegations and false alarms. | Full | Allegations and false alarms; Core keeps detection and reputation |
| DIP-033 | 5. Requirements | Reputation is a decaying Beta mean. | Core | Includes the allegation trigger (moved from DIP-032 v0.3) |
| DIP-034 | 5. Requirements | AI breach is deliberate and explained. | Core |  |
| DIP-040 | 5. Requirements | Intel quality and counterintelligence follow §4.5.1. | Core |  |
| DIP-041 | 5. Requirements | Observation noise follows §4.5.2. | Core |  |
| DIP-042 | 5. Requirements | Beliefs converge with effort. | Core |  |
| DIP-043 | 5. Requirements | Espionage uses WS-05 and its hazards. | Core |  |
| DIP-044 | 5. Requirements | `intel_q` for WS-05 is Q_ij. | Core |  |
| DIP-045 | 5. Requirements | Intelligence sightings into contact logs. | Core | New v0.4; P-06-U2, WS-09 UI-088 |
| DIP-050 | 5. Requirements | Win probability blends screen and forecast on as-seen views. | Core |  |
| DIP-051 | 5. Requirements | Costs follow §4.6.3. | Core |  |
| DIP-052 | 5. Requirements | Crisis protocol over typed aims. | Core |  |
| DIP-053 | 5. Requirements | Mutual optimism drives war. | Core |  |
| DIP-054 | 5. Requirements | Preventive term. | Core |  |
| DIP-055 | 5. Requirements | Surprise follows the warning rule. | Core |  |
| DIP-056 | 5. Requirements | Casus foederis joining. | Core |  |
| DIP-057 | 5. Requirements | War termination and terms. | Core |  |
| DIP-063 | 5. Requirements | Aim values follow §4.6.1. | Core |  |
| DIP-064 | 5. Requirements | Indivisible aims raise war odds. | Core |  |
| DIP-065 | 5. Requirements | Alignment bundles and locks. | Core |  |
| DIP-066 | 5. Requirements | Regime-change contract with WS-04. | Core |  |
| DIP-067 | 5. Requirements | Annexation difficulty. | Core | Core but low priority (very hard annexation, OQ-D3) |
| DIP-068 | 5. Requirements | Unification pairs are data. | Core |  |
| DIP-069 | 5. Requirements | Absorption. | Core | Core but low priority |
| DIP-058 | 5. Requirements | Frozen conflicts end. | Core |  |
| DIP-059 | 5. Requirements | War burden for WS-04. | Core |  |
| DIP-060 | 5. Requirements | Nuclear ladder. | Core | Core steps: alert, demonstration, retaliation; step 3 split to DIP-085 (v0.3) |
| DIP-061 | 5. Requirements | Reactions to `NuclearUse` and `MobilizationDeclared`. | Core |  |
| DIP-062 | 5. Requirements | Nuclear dyads rarely fight. | Core |  |
| DIP-070 | 5. Requirements | Strategy cadence and triggers. | Core |  |
| DIP-071 | 5. Requirements | Every AI-relevant subsystem gets orders from its policy. | Core |  |
| DIP-072 | 5. Requirements | Archetype weights are content and rule-assigned. | Core |  |
| DIP-073 | 5. Requirements | Strength tiers and hysteresis. | Core |  |
| DIP-074 | 5. Requirements | Choice determinism and explanation. | Core |  |
| DIP-075 | 5. Requirements | Export tiers per P-06a. | Core |  |
| DIP-076 | 5. Requirements | Default subsystem rules. | Core |  |
| DIP-080 | 5. Requirements | Macro AI is reduced and cheap. | Core | Core macro aims Regions + unification Annex; treaty initiative and Align split to DIP-086 (v0.3) |
| DIP-081 | 5. Requirements | Macro posture feeds WS-03. | Core |  |
| DIP-082 | 5. Requirements | Macro force posture rule. | Core |  |
| DIP-083 | 5. Requirements | Whole-polity promotion. | Core | n_high_max 4 in Core content (D-17), 6 Full |
| DIP-090 | 5. Requirements | Determinism. | Core |  |
| DIP-091 | 5. Requirements | Performance. | Core | Bench at Core scale (player + 3 HF, ≤ 55 polities); 6-HF variant reported only |
| DIP-092 | 5. Requirements | Memory. | Core |  |
| DIP-100 | 5. Requirements | War frequency band. | Core | G2 band (SYS-010); N in polity-runs (P-06-R3) |
| DIP-101 | 5. Requirements | Alliance reliability band. | Core | G2 band |
| DIP-102 | 5. Requirements | Alliance structure is stable but not frozen. | Core |  |
| DIP-103 | 5. Requirements | Nuclear-use frequency band. | Core |  |
| DIP-105 | 5. Requirements | Regime-change and annexation frequency bands. | Core | G2 band |
| DIP-104 | 5. Requirements | Information mechanisms are load-bearing. | Full | Ablation test; Full-tier verification |
| DIP-085 | 5. Requirements | AI-initiated counterforce (ladder step 3) SHOULD follow annex §A1. | Full | New v0.3; annex §A1 |
| DIP-086 | 5. Requirements | Macro polities SHOULD join and leave alliances and pursue `Align` aims per annex §A2. | Full | New v0.3; annex §A2; move back to Core if DIP-102 misses |
| DIP-110 | 5. Requirements | Delegation modes per subsystem, effective next D2. | Core | New v0.3; SYS-011 (P-06-R1) |
| DIP-111 | 5. Requirements | Player Strategy from the player's beliefs while delegated. | Core | New v0.3; D-18(f) |
| DIP-112 | 5. Requirements | Advisor is a pure query. | Core | New v0.3; SYS-011 |
| DIP-113 | 5. Requirements | All Auto = AI polity. | Core | New v0.3; P-12, SYS-011 |
| DIP-114 | 5. Requirements | Player Strategy overrides. | Full | New v0.3; ConOps §3 Full |
| DIP-115 | 5. Requirements | Advisor rationale per order. | Full | New v0.4; P-06-U1(b), WS-09 UI-129 (Full) |
| DIP-120 | 5. Requirements | SetRebelSupport: targets, cap, cost. | Core | New v0.3; D-4 (P-06-R2) |
| DIP-121 | 5. Requirements | Rebel support detection and reputation (Subversion). | Core | New v0.3; D-4 |
| DIP-122 | 5. Requirements | rebel_support to WS-04; credited revolutions. | Core | New v0.3; P-04-R1, P-04-D6 |
| DIP-123 | 5. Requirements | AI rebel-support option rule. | Core | New v0.3; G2 decolonization and regime-change bands |
| DIP-130 | 5. Requirements | Notification kinds and always-on interrupts. | Core | New v0.3; SYS-011, SYS-012 |

## WS-07

Approved v1.2 (WS-07 response session, Sean, 2026-12-07). 67 rows: Core 64 · Full 3. New CBT-095 (Core, `report_as_seen`, P-07-U1); v1.1's CBT-013, 065, 094 (Core) and CBT-053, 066 (Full) unchanged; no merges, no IDs retired. The spec is the source of truth.

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| CBT-001 | 5. Requirements | WS-07 reads `force` only through `combat_view`, `combat_view_as_seen`, `base_view` and `isr_coverage | Core |  |
| CBT-002 | 5. Requirements | Combat content loads with `deny_unknown_fields`, and its matrices are complete and in range. | Core |  |
| CBT-003 | 5. Requirements | Target classes are content rows with a code-level medium; legality is content only. | Core |  |
| CBT-010 | 5. Requirements | s, r, y and q(x) each enter the salvo kernel once, at the §3.3 parameter. | Core |  |
| CBT-011 | 5. Requirements | Lanchester fire uses ρ = r·g(y) and ε = q(x). | Core |  |
| CBT-012 | 5. Requirements | Hit and intercept probabilities are capped. | Core |  |
| CBT-015 | 5. Requirements | The subgrid size follows the region area. | Core | Subgrid stays Core (D-12) |
| CBT-016 | 5. Requirements | Sub-cell positions are ephemeral and follow the rules table. | Core |  |
| CBT-017 | 5. Requirements | Layers and fixed mounts cover by sub-cell distance and altitude band. | Core | Altitude bands stay Core (D-12) |
| CBT-018 | 5. Requirements | Theater layers defend other regions against ballistic, glide and orbital threats only, with shared c | Full | Theater missile-defense overlay (§3.1) |
| CBT-019 | 5. Requirements | Surprise applies only on a war's first tick and only to defender units not on alert. | Core |  |
| CBT-020 | 5. Requirements | Only units on opposite sides of an active war fight; declared wars fight the same tick, R6-started w | Core |  |
| CBT-021 | 5. Requirements | Presence and active cells follow §4.2.2. | Core |  |
| CBT-022 | 5. Requirements | Postures initiate and fire per §4.2.3. | Core |  |
| CBT-023 | 5. Requirements | Detection follows §4.2.4. | Core |  |
| CBT-024 | 5. Requirements | Submarines are found only by ASW-capable searchers, at a low rate. | Core |  |
| CBT-025 | 5. Requirements | Fire reach follows the band table. | Core |  |
| CBT-026 | 5. Requirements | Space engagements follow WS-08b §4.9.8. | Core |  |
| CBT-027 | 5. Requirements | Evasion follows §4.2.5. | Core | Rewritten v1.1 as the EvadeIf decline rule (P-07-R1) |
| CBT-028 | 5. Requirements | Engagements resolve in phase order on one working copy. | Core |  |
| CBT-029 | 5. Requirements | A cell splits into one salvo engagement per contact group, and area layers pool only within a format | Core |  |
| CBT-030 | 5. Requirements | The salvo kernel reproduces the Armstrong degenerate case. | Core |  |
| CBT-031 | 5. Requirements | First strike orders outcomes. | Core |  |
| CBT-032 | 5. Requirements | Layers saturate. | Core |  |
| CBT-033 | 5. Requirements | Common mode raises variance only. | Core |  |
| CBT-034 | 5. Requirements | Layers apply in order, and penetrating platforms are exposed. | Core |  |
| CBT-035 | 5. Requirements | Lots fire by doctrine and are recorded per lot. | Core |  |
| CBT-036 | 5. Requirements | Munitions and countermeasures are conserved. | Core |  |
| CBT-037 | 5. Requirements | Soft kill, decoys and maneuver follow §4.4. | Core |  |
| CBT-038 | 5. Requirements | Salvo engagements terminate per §4.4 item 9. | Core |  |
| CBT-039 | 5. Requirements | Salvo damage on ground units uses K and composition. | Core |  |
| CBT-040 | 5. Requirements | The ground kernel reproduces the square law. | Core |  |
| CBT-041 | 5. Requirements | The ground kernel reproduces the linear law for area fire. | Core |  |
| CBT-042 | 5. Requirements | Hard/soft reduces to the scalar form. | Core |  |
| CBT-043 | 5. Requirements | EW acts through acquisition time only. | Core |  |
| CBT-044 | 5. Requirements | Frontage caps engaged fire. | Core |  |
| CBT-045 | 5. Requirements | Suppression reduces next sub-round fire and decays. | Core |  |
| CBT-046 | 5. Requirements | Terrain, posture and crossing multipliers apply to incoming fire. | Core |  |
| CBT-047 | 5. Requirements | Supporting fire is not double counted. | Core |  |
| CBT-048 | 5. Requirements | Small forces show stochastic spread. | Core |  |
| CBT-050 | 5. Requirements | Records carry every §3.4 field. | Core |  |
| CBT-051 | 5. Requirements | Destroyed units follow s_min. | Core |  |
| CBT-052 | 5. Requirements | Bases and facilities take damage from hits. | Core | Earth bases only; space facilities and debris split to CBT-053 (Full) in v1.1 |
| CBT-060 | 5. Requirements | Control flips only when attackers hold and defenders are gone. | Core |  |
| CBT-061 | 5. Requirements | Broken sides withdraw or are captured. | Core | WithdrawIf ROE is CBT-065 (v1.1) |
| CBT-062 | 5. Requirements | A flip captures the losing side's bases in the region. | Core |  |
| CBT-063 | 5. Requirements | `apply_control` writes changes, then settlements, in R6b. | Core |  |
| CBT-064 | 5. Requirements | Occupation is temporary and ownership is WS-06's. | Core |  |
| CBT-070 | 5. Requirements | `forecast` is pure and deterministic. | Core |  |
| CBT-071 | 5. Requirements | `forecast` matches the Armstrong degenerate case. | Core |  |
| CBT-072 | 5. Requirements | The ground `forecast` matches the Lanchester ODE. | Core |  |
| CBT-073 | 5. Requirements | `forecast` meets its accuracy targets against Monte Carlo. | Core | Core: ROE and AI depend on forecast |
| CBT-074 | 5. Requirements | `p_win` is symmetric. | Core |  |
| CBT-080 | 5. Requirements | The macro reduced form follows §4.10.2. | Core |  |
| CBT-081 | 5. Requirements | Macro fronts advance at the §4.10 rate. | Core |  |
| CBT-082 | 5. Requirements | A macro polity in contact with a high-fidelity enemy fights with promoted forces. | Core |  |
| CBT-083 | 5. Requirements | The force-promotion cap holds, and the overflow uses the reduced form. | Core |  |
| CBT-090 | 5. Requirements | Combat is deterministic. | Core |  |
| CBT-091 | 5. Requirements | RNG streams follow §4.11. | Core |  |
| CBT-092 | 5. Requirements | WS-07 meets its tick budget. | Core |  |
| CBT-093 | 5. Requirements | `engagements` stays small. | Core |  |
| CBT-013 | 5. Requirements | WS-07 SHALL read standing ROE only from the resolved `UnitCombatView.roe` (new v1.1) | Core | P-07-R1, P-07-F3 |
| CBT-053 | 5. Requirements | Space facilities as targets and debris mass from the views (new v1.1, split from CBT-026/052) | Full | #94, WS-08b WLD-100–105 |
| CBT-065 | 5. Requirements | WithdrawIf per unit; ROE exits never capture (new v1.1) | Core | P-07-R1 |
| CBT-066 | 5. Requirements | Break-off by re-forecast inside an engagement (new v1.1) | Full | P-07-R1; annex §C |
| CBT-094 | 5. Requirements | `cbt.*` notification kinds (new v1.1) | Core | ARC-027 |
| CBT-095 | 5. Requirements | `report_as_seen`: own side exact, other sides only as the viewer's contact-log entries (new v1.2) | Core | P-07-U1, UI-086 |

## WS-08a

47 rows listed, 46 active. **Confirmed v0.6** (2026-12-07): 45 Core, 1 Full. New Core: WLD-018 (`Polity.flag`), WLD-019 (`Polity.color`), WLD-027 (display geometry), WLD-050 (display adjacency, Diplomacy look, Sean OQ-W7); new Full: WLD-028 (`offices.ron`, P-08a-U1(c)); WLD-004, 005 reworded for D-17a (`ai_high` 5, eight-entry `default_high`); WLD-035 limited to `.ron` files. v0.5: all Core; WLD-038 merged into WLD-002/WLD-048 (ID retired); WLD-026 added (latent colonial polities, Core).

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| WLD-001 | 5. Requirements | The default scenario `date_1955` selects map `earth` and setting `date`, runs 1955-01 to 2060-12, an | Core |  |
| WLD-002 | 5. Requirements | The roster has 40–50 polities and includes all 29 DATE OE polities under their DATE names with prove | Core | Range 40–55 (v0.5); absorbs WLD-038's DATE spelling |
| WLD-003 | 5. Requirements | Each polity is one file, `polities/<stem>.ron`, with `id = "polity.<stem>"` and every §3.3 field. | Core |  |
| WLD-004 | 5. Requirements | Exactly the nine user-chosen polities are high-fidelity candidates. `default_high` is Atlantica, Don | Core | Priority order; `ai_high` 5, eight-entry `default_high` (D-17a, P-08a-R3, v0.6) |
| WLD-005 | 5. Requirements | Every nation-state is playable. The player's chosen polity starts at High tier; the AI High set is ` | Core | Six High polities by default, tests at `ai_high` 3 (v0.6) |
| WLD-006 | 5. Requirements | No polity `name` or `short_name` contains the name of a real sovereign state as a whole word or phra | Core |  |
| WLD-007 | 5. Requirements | Each polity's capital is a land region it owns, and each polity owns at least one region. | Core |  |
| WLD-018 | 5. Requirements | `Polity.flag` is optional; when set, `asset` names an existing `.svg` or `.png` under `settings/<s>/flags/` and `source`, `distribution` are non-empty. | Core | New in v0.6 (P-08a-U1(b)) |
| WLD-019 | 5. Requirements | `Polity.color` is optional; when set it is `#RRGGBB` and neighbouring polities that both set one differ. | Core | New in v0.6 (P-08a-U1(d)) |
| WLD-010 | 5. Requirements | Every land region has exactly one owner or is `Unowned`; sea zones have no owner; all references res | Core |  |
| WLD-011 | 5. Requirements | `Colonial`, `Occupied` and `Trust` apply only to regions held directly by a non-subject polity; `Uno | Core | Unchanged: latent polities are subjects, so only Western New Guinea stays `Colonial` (WLD-026) |
| WLD-012 | 5. Requirements | Claims reference known land regions and polities, never claim one's own region, and are unique. The  | Core |  |
| WLD-013 | 5. Requirements | Subject relations obey §4 rule 3. | Core |  |
| WLD-014 | 5. Requirements | The default setting makes Atropia, Gorgas, Limaria and Pirtuni constituent republics of Donovia, has | Core |  |
| WLD-015 | 5. Requirements | Alliances have unique `alliance.<snake>` IDs and ≥ 2 distinct known members, and use the `AllianceKi | Core |  |
| WLD-016 | 5. Requirements | The default setting has the 11 alliances in canon §4.3, including the Northern Compact, the Union Bl | Core |  |
| WLD-017 | 5. Requirements | `deposit_start.ron` is optional; a deposit not listed starts at dev 0. Each entry names an Earth dep | Core |  |
| WLD-026 | 5. Requirements | In the default setting, colonies SHALL start as latent colonial polities (§4 rule 6): at most 8, each | Core | New in v0.5 (P-08a-R1) |
| WLD-020 | 5. Requirements | Each polity has exactly one `StartState`, and there are no entries for unknown polities. | Core |  |
| WLD-021 | 5. Requirements | `StartState` has exactly the §3.4 fields and holds enums only: no numeric values. | Core |  |
| WLD-022 | 5. Requirements | Each start-state field has exactly one primary owning workstream that maps it to numbers (§3.5). | Core |  |
| WLD-023 | 5. Requirements | Start state matches subject status: constituent republics are `SingleParty` with `Minimal` forces; c | Core |  |
| WLD-024 | 5. Requirements | Nuclear status at 1955-01: only Atlantica, Donovia and Hesperia are `Tested` or above; only Arnland  | Core |  |
| WLD-025 | 5. Requirements | Bands, `Nuclear` and `Stance` are totally ordered, so consumers can map them monotonically. | Core |  |
| WLD-030 | 5. Requirements | Every timeline item (canon §3) and event hook (§6) carries exactly one of [DATE], [DATE-legacy] or [ | Core |  |
| WLD-031 | 5. Requirements | Canon has an entry for every polity in the setting, keyed by its ID. | Core |  |
| WLD-032 | 5. Requirements | Canon explains every alliance and every subject relation. | Core |  |
| WLD-033 | 5. Requirements | Canon §6 lists ≥ 15 event hooks, each with a non-empty window, hook text, effect and provenance tag. | Core | Hooks are documentation and G2 calibration targets (P-08a-R2, applied v0.5) |
| WLD-034 | 5. Requirements | Every polity and alliance entry carries a `provenance` value from the vocabulary. | Core |  |
| WLD-035 | 5. Requirements | Every file of a setting begins (within its first 6 lines) with a comment header that contains the se | Core | `.ron` files only; flag assets exempt (v0.6) |
| WLD-036 | 5. Requirements | `setting.disclaimer` equals the ADR-0003 text exactly; the README carries the same text; the WS-09 c | Core |  |
| WLD-037 | 5. Requirements | IDs follow `region.<snake>`, `polity.<snake>` and `alliance.<snake>`. Default region names and IDs a | Core |  |
| WLD-038 | 5. Requirements | Merged in v0.5 into WLD-002 (DATE spelling) and WLD-048 (renaming by data); ID retired | — | Merged (v0.5) |
| WLD-039 | 5. Requirements | Every region has `area_km2` (u32, km²): land area for land regions, water area for sea zones. Each i | Core |  |
| WLD-027 | 5. Requirements | If `maps/<map>/display.geojson` exists it has one Feature per region, each land area within ±15% of `area_km2`, and `area_km2` is never derived from it. | Core | New in v0.6 (P-08a-U1(a)); checked by the generator and at M7 |
| WLD-040 | 5. Requirements | The map has 100 ± 12 land regions and 18–26 sea zones. | Core |  |
| WLD-041 | 5. Requirements | Terrain uses the §3.2 vocabulary; sea terrain marks sea zones; sea zones are never islands. | Core |  |
| WLD-042 | 5. Requirements | Edges use `Land`/`Strait` (land–land), `Coast` (land–sea) and `SeaLane` (sea–sea) only, with no self | Core |  |
| WLD-043 | 5. Requirements | Edge `cost` equals the great-circle distance between centroids in km, ±1. | Core |  |
| WLD-044 | 5. Requirements | The graph is connected; every sea zone and every island has ≥ 1 Coast edge. | Core |  |
| WLD-045 | 5. Requirements | Chokepoints name land regions. The default map has these chokepoints: the Turkish Straits, Suez, Gib | Core |  |
| WLD-046 | 5. Requirements | No map file contains a polity ID. | Core |  |
| WLD-047 | 5. Requirements | The reserved region attributes (`frontage`, `pop_weight`, `port_class`, `airfield_class`) are option | Core |  |
| WLD-048 | 5. Requirements | Adding, renaming or replacing a polity, or adding a region display alias, needs data edits only, and | Core |  |
| WLD-028 | 5. Requirements | A setting may carry `offices.ron` of curated office names (WS-09 schema, UI-121); it follows WLD-035. | Full | New in v0.6 (P-08a-U1(c)) |
| WLD-049 | 5. Requirements | A second setting on the same map, chosen only by a scenario file, loads alongside the default settin | Core |  |
| WLD-050 | 5. Requirements | Display cells share a border exactly where `edges.ron` has a `Land`, `Coast` or `SeaLane` edge; borders follow real lines. | Core | New in v0.6 (Sean OQ-W7); checked by the generator (#262) |

## WS-08b

40 rows. **v0.9 draft** (2026-12-24): new Core WLD-109–112 (crewed spaceflight, D-19); WLD-094, 098, 108 changed, tiers unchanged. Confirmed v0.6 (2026-11-30); the spec is the source of truth. WLD-057, WLD-058 and WLD-074–092 moved to WS-08c (P-08b-R1). v0.7 (2026-12-07): new WLD-108 (`spc.*` notifications, P-08b-U1) Core; tiering otherwise unchanged.

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| WLD-050 | 5. Requirements | Sol content loads and validates: every parent exists; gm > 0, radius > 0, a > 0; exactly one hub per | Core |  |
| WLD-051 | 5. Requirements | Template values equal their cited sources. | Core |  |
| WLD-052 | 5. Requirements | The same seed gives an identical Sol variant, independent of unrelated content. | Core |  |
| WLD-053 | 5. Requirements | Generated-body counts follow content. | Core |  |
| WLD-054 | 5. Requirements | Generated moons are plausible. | Core |  |
| WLD-055 | 5. Requirements | Generated asteroids are plausible and follow the real populations. | Core | Kept Core: the class rules are the generator |
| WLD-056 | 5. Requirements | Graph size stays within the bench. | Core |  |
| WLD-060 | 5. Requirements | One `OrbitRegime` enum (Surface, Low, Medium, Synchronous, High, Lagrange, Transit) serves nodes, po | Core |  |
| WLD-061 | 5. Requirements | Orbit-change edges are Hohmann (circular) or one periapsis burn (ellipse). | Core |  |
| WLD-062 | 5. Requirements | Heliocentric edges use Hohmann v∞ with Oberth burns at both ends. | Core |  |
| WLD-063 | 5. Requirements | Moon edges follow §4.2. | Core |  |
| WLD-064 | 5. Requirements | Surface edges use the override or the loss formula. | Core |  |
| WLD-065 | 5. Requirements | Overrides replace or add edges. | Core |  |
| WLD-066 | 5. Requirements | `shortest_dv` matches a hand calculation and is deterministic. | Core |  |
| WLD-067 | 5. Requirements | The planner weighs time, and aerocapture by capability. | Core |  |
| WLD-068 | 5. Requirements | Relative inclination above 2° costs Δv at the cheaper end. | Core |  |
| WLD-069 | 5. Requirements | The launch-site latitude penalty applies to Synchronous targets only. | Core |  |
| WLD-070 | 5. Requirements | Windows reproduce the real Earth–Mars cadence. | Core |  |
| WLD-071 | 5. Requirements | The window penalty is quadratic, and departures wait outside windows. | Core |  |
| WLD-072 | 5. Requirements | Transit time is ⌈T_H⌉ months; planetocentric legs finish in the tick. | Core |  |
| WLD-073 | 5. Requirements | Windows are a pure function of truth and tick. | Core |  |
| WLD-093 | 5. Requirements | Launches are limited by pads, cadence and stock. | Core |  |
| WLD-094 | 5. Requirements | Missions are feasible, wait for windows, and draw failures. | Core |  |
| WLD-095 | 5. Requirements | Logistics follows the mass ratio, and depots split the path. | Core | Kept Core: depots reuse the mass-ratio formula |
| WLD-096 | 5. Requirements | Facilities build, need supply, and are abandoned when unsupplied. | Core |  |
| WLD-097 | 5. Requirements | The spacecraft resupply rule holds, with one writer per block. | Core |  |
| WLD-098 | 5. Requirements | Engagement inputs, debris and the macro tier follow §4.9.8, §4.9.7 and §4.10. | Core | Debris clause (b) merged into WLD-104 (v0.6) |
| WLD-099 | 5. Requirements | WS-08b is deterministic, explainable and within budget. | Core |  |
| WLD-100 | 5. Requirements | `facility_view` is pure and follows §4.9.9. | Full | Space facility damage (with WLD-101–105) |
| WLD-101 | 5. Requirements | Facility results apply in record order, and WS-08b has one R6b input path. | Full | Facility damage path |
| WLD-102 | 5. Requirements | Partial damage scales functions, and destruction releases state. | Full | Facility damage |
| WLD-103 | 5. Requirements | Repair follows §4.9.9 and runs in R6b after damage. | Full | Facility repair |
| WLD-104 | 5. Requirements | Debris follows §4.9.7. | Full | Debris |
| WLD-105 | 5. Requirements | Hazards hit units and facilities, and debris kills feed debris. | Full | Debris hazards |
| WLD-106 | 5. Requirements | The skyhook lift follows §4.9.1. | Full | Skyhook |
| WLD-108 | 5. Requirements | The §3.6 `spc.*` notifications are raised through the WS-02 contract, edge-triggered where stated. | Core | New v0.7 (P-08b-U1); WLD-107 is WS-08c's; eight kinds in v0.9 |
| WLD-109 | 5. Requirements | Crewed missions use the ordinary `Launch` order, need a round-trip plan or a habitat at the destination, and come home. | Core | New v0.9 (D-19, P-08b-R2) |
| WLD-110 | 5. Requirements | A habitat is occupied while a crewed spacecraft of its owner is docked; supply need counts the docked crew. | Core | New v0.9 (D-19) |
| WLD-111 | 5. Requirements | `CrewedMilestone` is emitted once per polity and kind, with world-firsts marked. | Core | New v0.9 (D-19); G2 landing band reads it |
| WLD-112 | 5. Requirements | Crew loss is reported for a lost crewed mission and for a crew that cannot return. | Core | New v0.9 (D-19) |

## WS-08c

22 rows. Split from WS-08b v0.5 with their IDs; confirmed v0.1 (2026-11-30). Confirmed v0.2 (2026-12-02): all Core after the owner's recheck (tier notes in the spec §5); new WLD-107 (`wld.*` notifications, P-08c-U1) Core; WLD-078/079 merge considered, not made. Off-Earth and discovery rows depend on Core-content flags asked for in P-05-K1. **Confirmed v0.3 (2026-12-09):** 27 rows, all Core; new WLD-120–124 (strategic feeds, tagged demand, PGM, outages, stockpiles; Sean's R1–R3, S1, S2 as Core); WLD-075, 076, 078, 079, 107 reworded; S3–S5 are Full notes without rows (spec §4.15). The spec is the source of truth.

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| WLD-057 | 5. Requirements | Generated bodies, and template bodies discovered after the start, begin unknown; other template bodi | Core | `cap.observatory.1` in Core content (P-05-K1) |
| WLD-058 | 5. Requirements | Extraction value added is published per polity for WS-03's `extraction_share`. | Core |  |
| WLD-074 | 5. Requirements | Private resource equity is published per polity and matches the annuity formula. | Core |  |
| WLD-075 | 5. Requirements | The taxonomy has exactly the six kinds, each with ≥ 1 mechanic; strategic tags valid; the code names no kind or tag. | Core | v0.3 |
| WLD-076 | 5. Requirements | Resource tags follow the grammar. | Core |  |
| WLD-077 | 5. Requirements | Earth deposit truth follows the prior. | Core |  |
| WLD-078 | 5. Requirements | Off-Earth candidates follow `body_deposits.ron`. | Core | WS-08b Core ISRU reads it; merge with WLD-079 not made |
| WLD-079 | 5. Requirements | Belief subjects stay within budget. | Core |  |
| WLD-080 | 5. Requirements | Start beliefs follow knowledge qualifiers. | Core |  |
| WLD-081 | 5. Requirements | The price follows §4.5, with breakdown base + global factor + scarcity summing exactly. | Core |  |
| WLD-082 | 5. Requirements | Production obeys capacity, shut-in and depletion. | Core |  |
| WLD-083 | 5. Requirements | Rent per deposit and per polity is q·margin, with breakdowns. | Core |  |
| WLD-084 | 5. Requirements | The rent split is exact. | Core |  |
| WLD-085 | 5. Requirements | A positive f_g is a windfall for exporters and a loss for importers. | Core |  |
| WLD-086 | 5. Requirements | Commodity flows conserve and reach WS-03. | Core |  |
| WLD-087 | 5. Requirements | Development ramps after funded capex, priced on belief, gated by capability. | Core | Funding P-03-K1; `cap.offshore` P-05-K1 |
| WLD-088 | 5. Requirements | Ownership changes and capital-loss shocks move rents and capacity. | Core |  |
| WLD-089 | 5. Requirements | WS-03 stability holds with resources on. | Core |  |
| WLD-090 | 5. Requirements | Surveys push observations with the content σ, and beliefs converge. | Core |  |
| WLD-091 | 5. Requirements | Discovery creates beliefs and never touches truth. | Core |  |
| WLD-092 | 5. Requirements | Space surveys run by presence. | Core | `cap.orbital_spectrometry` in Core content (P-05-K1) |
| WLD-107 | 5. Requirements | WS-08c raises the §3.7 `wld.*` notifications through the WS-02 contract (new v0.2). | Core | P-08c-U1; v0.3 adds 2 kinds (P-02-K2) |
| WLD-120 | 5. Requirements | Strategic self-sufficiency follows §4.13 per (polity, tag), with surplus allocated through WS-06 access. | Core | New v0.3 (R1) |
| WLD-121 | 5. Requirements | Tagged demand and stockpile purchases enter world demand and the commodity allocation. | Core | New v0.3 (R2) |
| WLD-122 | 5. Requirements | Platinum-group metals are a kind of their own on and off Earth. | Core | New v0.3 (R3) |
| WLD-123 | 5. Requirements | Supply outages follow §4.14. | Core | New v0.3 (S1, replaces R4) |
| WLD-124 | 5. Requirements | Strategic stockpiles fill toward target, bill on delivery and draw on shortfall; AI rule. | Core | New v0.3 (S2) |

## WS-11

81 rows, confirmed v0.5 (Core 76 · Full 5). FRC-039 merged into FRC-018 (ID retired); FRC-023 split (sales → new FRC-029, Full); new FRC-066, 073, 092, 111, 143 (Core). The spec is the source of truth.

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| FRC-001 | 5. Requirements | Templates, elements, classes, doctrines, services and base kinds load from content with `deny_unknow | Core |  |
| FRC-002 | 5. Requirements | Template trees are acyclic, ≤ 4 deep, and only `root: true` templates can be raised. | Core |  |
| FRC-003 | 5. Requirements | Flattening multiplies counts down the tree and sums by role and by class. | Core |  |
| FRC-004 | 5. Requirements | A template version is usable only when its `requires` hold; the year is advisory. | Core |  |
| FRC-005 | 5. Requirements | Custom templates are validated before use and stored in state. | Core |  |
| FRC-006 | 5. Requirements | A new template defined only in content can be built and deployed (SYS-009). | Core |  |
| FRC-007 | 5. Requirements | `combat_view_as_seen` uses the viewer's beliefs and nominal state. | Core |  |
| FRC-010 | 5. Requirements | The rollup applies the §4.3.2 operators. | Core |  |
| FRC-011 | 5. Requirements | Every aggregate has a breakdown whose terms sum to the value, one term per contributing role plus do | Core |  |
| FRC-012 | 5. Requirements | Unit aggregates equal the rollup of sub-units and equipment. | Core |  |
| FRC-013 | 5. Requirements | Aggregates exclude s, readiness, supply and experience; WS-07 receives them separately. | Core |  |
| FRC-014 | 5. Requirements | Aggregates are a cache with no effect on state or hash. | Core |  |
| FRC-015 | 5. Requirements | Ship staying power follows the cube-root anchor. | Core |  |
| FRC-016 | 5. Requirements | Headline scalars follow §4.3.3 and link to the structured fields. | Core |  |
| FRC-017 | 5. Requirements | `UnitCombatView` fills every WS-07 §3.2 field (and `ground` for land units) with no NaN. | Core |  |
| FRC-018 | 5. Requirements | s is the minimum of value-weighted equipment fill and softmin manning. | Core | FRC-039 merged in (v0.5) |
| FRC-019 | 5. Requirements | `GroundStats` follows P-11-L1. | Core | Per-class firepower (P-11-T1) |
| FRC-020 | 5. Requirements | `RaiseUnit` creates an empty unit that replacement fills. | Core |  |
| FRC-021 | 5. Requirements | Each delivered ship hull or spacecraft becomes one tracked unit the same tick; vehicles and aircraft | Core |  |
| FRC-022 | 5. Requirements | Refit swaps designs, returns old equipment and partially resets experience. | Core |  |
| FRC-023 | 5. Requirements | Decommission and sale remove the unit and route personnel and equipment. | Core | Decommission only; sales split to FRC-029 (Full) |
| FRC-024 | 5. Requirements | Training programs change lag, yield, cost and graduate experience for new intake only. | Full | Training programs (Core: one program per class) |
| FRC-025 | 5. Requirements | Schools cap pipeline seats per class. | Full | Schools |
| FRC-026 | 5. Requirements | Deployed units neither train nor recover. | Core |  |
| FRC-027 | 5. Requirements | Accession follows national policy: age band, sex, education and aptitude per channel. | Full | Accession policy detail (Core: national pool) |
| FRC-028 | 5. Requirements | Doctrine personnel modifiers compose with programs. | Full | Doctrine × program composition (needs FRC-024) |
| FRC-030 | 5. Requirements | The pool, per-class eligibility and ceiling follow §4.5.2. | Core |  |
| FRC-031 | 5. Requirements | Volunteer intake follows the elasticity formula and is allocated by need. | Core |  |
| FRC-032 | 5. Requirements | Conscription follows the law and term and never fills a non-conscript class. | Core |  |
| FRC-033 | 5. Requirements | Pipelines delay qualification by class lag and scale it by yield, per channel. | Core | Content channel shares; policy officer mix Full (FRC-027) |
| FRC-034 | 5. Requirements | Manpower draws and casualties reach WS-03 by sex and band, conserving counts. | Core |  |
| FRC-035 | 5. Requirements | Status transitions follow §4.5.5. | Core |  |
| FRC-036 | 5. Requirements | General mobilization activates reserves within the lag, per class, and is public. | Core |  |
| FRC-037 | 5. Requirements | Class stocks are conserved, and a class can be added by content alone. | Core |  |
| FRC-038 | 5. Requirements | Transfer classes draw from eligible donor stock and stop when the donor is short. | Core |  |
| FRC-039 | 5. Requirements | Manning follows the softmin over critical classes. | — | Merged into FRC-018 (v0.5); ID retired |
| FRC-040 | 5. Requirements | O&S and personnel demand follow §4.6.1 and §4.5.7, billed to the right lines. | Core |  |
| FRC-041 | 5. Requirements | Readiness moves toward its funded target with asymmetric time constants. | Core |  |
| FRC-042 | 5. Requirements | An embargo unfunds the foreign O&S share. | Core |  |
| FRC-043 | 5. Requirements | Rationing follows service priority weights. | Core |  |
| FRC-044 | 5. Requirements | Experience follows §4.5.9, is bounded, and dilutes with new personnel. | Core |  |
| FRC-045 | 5. Requirements | Doctrine change applies an experience penalty and changes doctrine terms. | Core |  |
| FRC-050 | 5. Requirements | Bases enforce kind capacity, map caps and access. | Core |  |
| FRC-051 | 5. Requirements | Over-capacity crowding lowers readiness targets. | Core |  |
| FRC-052 | 5. Requirements | Launch sites and ground stations expose the WS-08b fields. | Core |  |
| FRC-053 | 5. Requirements | Base damage and capture apply in R6b. | Core |  |
| FRC-054 | 5. Requirements | Stored munitions are lost only through base damage and holder destruction or capture. | Core |  |
| FRC-060 | 5. Requirements | Combat losses apply proportionally and reach aggregates the same tick (ARC-024). | Core |  |
| FRC-061 | 5. Requirements | Munition stocks are conserved and never negative. | Core |  |
| FRC-062 | 5. Requirements | Lots follow option C. | Core |  |
| FRC-063 | 5. Requirements | New munition designs never change existing stock. | Core |  |
| FRC-064 | 5. Requirements | Reload rules follow §4.8.3. | Core |  |
| FRC-065 | 5. Requirements | Records apply in order, with the `s_before` check, withdrawal and capture. | Core |  |
| FRC-070 | 5. Requirements | Movement follows passability by control and reach. | Core |  |
| FRC-071 | 5. Requirements | Postures are checked for legality per domain. | Core |  |
| FRC-072 | 5. Requirements | Group orders reach every member. | Core | ROE in FRC-073 (P-11-R1) |
| FRC-080 | 5. Requirements | Supply follows §4.9 over controlled regions and saturates. | Core |  |
| FRC-081 | 5. Requirements | Blockades interdict sea lanes. | Core |  |
| FRC-090 | 5. Requirements | ISR coverage generates observations whose noise falls with coverage. | Core |  |
| FRC-091 | 5. Requirements | ISR uses the WS-02 `force.intel` subject range, omitted by macro observers. | Core |  |
| FRC-100 | 5. Requirements | Warhead production respects tech, capacity and fissile cost. | Core |  |
| FRC-101 | 5. Requirements | Second strike and deterrence follow §4.11.2. | Core |  |
| FRC-102 | 5. Requirements | Believed deterrence uses the viewer's belief, not truth. | Core |  |
| FRC-103 | 5. Requirements | Tests and use are events, not modeled exchanges. | Core |  |
| FRC-104 | 5. Requirements | The strategic share of defense spending is published. | Core |  |
| FRC-110 | 5. Requirements | Per-service outputs reach WS-04. | Core |  |
| FRC-120 | 5. Requirements | `military_power` is the potential index rollup and is Tracked. | Core |  |
| FRC-121 | 5. Requirements | Macro forces follow §4.12. | Core |  |
| FRC-122 | 5. Requirements | A tier switch conserves the potential and its domain split (ARC-081). | Core |  |
| FRC-123 | 5. Requirements | The index's gates are bounded and complementary. | Core |  |
| FRC-124 | 5. Requirements | `matchup_odds` is the calibrated logistic in log-index, fitted to forecast p_win. | Core |  |
| FRC-125 | 5. Requirements | Force-only promotion and demotion conserve the domain potential. | Core |  |
| FRC-130 | 5. Requirements | Start state follows the WS-08a bands (§6.3). | Core |  |
| FRC-140 | 5. Requirements | Determinism and RNG streams. | Core |  |
| FRC-141 | 5. Requirements | WS-11 meets its share of the tick and memory budgets. | Core | Wartime variant added (P-11-A1); 3.3 MB |
| FRC-142 | 5. Requirements | Unit-level variables are `Lazy` and explainable on query. | Core |  |
| FRC-029 | 5. Requirements | `SellUnit` and `SellEquipment` list units and depot stock on the WS-05 market (new v0.5) | Full | WS-05 sale side Full (RND-096) |
| FRC-066 | 5. Requirements | Absorption removes the absorbed polity's forces (new v0.5) | Core | P-11-D1, DIP-069 |
| FRC-073 | 5. Requirements | Standing ROE on groups and posture defaults, never on units (new v0.5) | Core | P-11-R1, D-18(e) |
| FRC-092 | 5. Requirements | `force_intel_truth` for WS-06 I1 (new v0.5) | Core | P-11-D1 |
| FRC-093 | 5. Requirements | Contact log refresh, retention and cap; pure `contacts` and `sighting_truth` (new v0.6) | Core | P-11-U1, P-11-D2 |
| FRC-111 | 5. Requirements | `force::ai_orders` (new v0.5) | Core | P-11-D1, SYS-011 |
| FRC-143 | 5. Requirements | `frc.*` notifications (new v0.5) | Core | P-02-R4, ARC-027 |

## WS-09

New spec, tiered at drafting (Draft v0.1, 2026-12-01; Approved v0.2, 2026-12-02): Core 80 (UI-001–116), Full 17 (UI-120–136). The spec's §5 is the list; no first-pass rows existed. v0.3 (2026-12-08, approved): Core 88, adding UI-076 and UI-093–099 (P-09-G1, P-09-R2, P-09-T1); Full unchanged.
