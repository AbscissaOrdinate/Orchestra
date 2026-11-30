# Tier list (first pass)

First-pass Core/Full tier list (WS-01 reform, 2026-11-30). Owners confirm in their next revision.

| Spec | Requirement rows |
|---|---|
| WS-02 | 49 |
| WS-03 | 87 |
| WS-04 | 74 |
| WS-05 | 88 |
| WS-06 | 68 |
| WS-07 | 61 |
| WS-08a | 41 |
| WS-08b | 56 |
| WS-11 | 76 |
| **Total** | **600** |

## WS-02

49 rows.

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| ARC-001 | 4. Requirements | The repo is a Cargo workspace with `crates/sim-core`, `crates/cli`, and `app/src-tauri` (package `or |  |  |
| ARC-002 | 4. Requirements | `sim-core` has no UI, async-runtime, or I/O-framework dependency. |  |  |
| ARC-003 | 4. Requirements | Third-party dependencies are limited to the table in §3.1; RNG crates pinned with `=`; `Cargo.lock`  |  |  |
| ARC-004 | 4. Requirements | Banned in `sim-core`: `HashMap`/`HashSet`, `SystemTime`, `Instant`, thread-local/OS RNG, `unsafe`. |  |  |
| ARC-010 | 4. Requirements | Polities are a single generic type with `kind` and `tier` fields; no polity, tech, region or name is |  |  |
| ARC-011 | 4. Requirements | World truth is immutable after world generation. |  |  |
| ARC-012 | 4. Requirements | Decide-stage code sees a polity's own state, its beliefs and public information only. |  |  |
| ARC-013 | 4. Requirements | `Belief` supports 1–3 Gaussian components on a linear, log or logit scale, with moment-matched mean  |  |  |
| ARC-014 | 4. Requirements | All belief updates go through `Observation`s applied in stage I1. |  |  |
| ARC-015 | 4. Requirements | The region graph and the Sol node graph support neighbor queries and minimum-cost paths. |  |  |
| ARC-016 | 4. Requirements | `SubjectIdx` ranges are assigned in the fixed order of §3.2, and a polity may omit a range. |  |  |
| ARC-020 | 4. Requirements | Each tick runs stages D1, D2, R1–R5, R5b, R6, R6b, R7, I1, I2 in that order. |  |  |
| ARC-021 | 4. Requirements | Within a stage, every subsystem reads the stage-start state; blocks commit at stage end; each block  |  |  |
| ARC-022 | 4. Requirements | Player (D1) and AI (D2) orders are validated the same way before application; invalid orders are rej |  |  |
| ARC-023 | 4. Requirements | All state `f64`s are finite after every stage in debug and test builds. |  |  |
| ARC-024 | 4. Requirements | Combat losses reach `force` and aggregates in the same tick, and only WS-11 functions write `force`. |  |  |
| ARC-025 | 4. Requirements | I1 runs post-observation hooks after all of the tick's observations, and hooks touch only their own  |  |  |
| ARC-026 | 4. Requirements | Only WS-07 writes `control`, only in R6b, and every change emits `RegionControlChanged`. |  |  |
| ARC-030 | 4. Requirements | All randomness comes from `RngFactory::stream` or `WorldgenRng::stream`, as specified in §3.4. |  |  |
| ARC-031 | 4. Requirements | RNG golden values are pinned. |  |  |
| ARC-032 | 4. Requirements | Streams are independent of other subsystems' draw counts. |  |  |
| ARC-033 | 4. Requirements | A stream key is never issued twice within a tick. |  |  |
| ARC-034 | 4. Requirements | World truth for an entity depends only on (seed, tag, content ID, purpose). |  |  |
| ARC-035 | 4. Requirements | Every RNG tag is registered, and no worldgen key is drawn twice. |  |  |
| ARC-040 | 4. Requirements | Every displayed variable is a `Tracked`, settable only with a `Breakdown`. |  |  |
| ARC-041 | 4. Requirements | Breakdown terms sum to the value. |  |  |
| ARC-042 | 4. Requirements | `list_vars` lists every `Tracked` and `Lazy` variable, and each one is explainable at the current ti |  |  |
| ARC-043 | 4. Requirements | `explain_at` returns breakdowns for past ticks via the §3.5 resolution order. |  |  |
| ARC-044 | 4. Requirements | `Lazy` breakdowns rebuilt on query equal what inline storage would have held. |  |  |
| ARC-045 | 4. Requirements | `explain_change` decomposes a variable's change since the previous tick. |  |  |
| ARC-046 | 4. Requirements | History settings are user-adjustable, bounded, and never affect simulation results. |  |  |
| ARC-050 | 4. Requirements | Content deserializes into Rust types with unknown fields rejected. |  |  |
| ARC-051 | 4. Requirements | Validation reports all errors in one pass. |  |  |
| ARC-052 | 4. Requirements | Setting and map are separate; a polity can be added with data only. |  |  |
| ARC-053 | 4. Requirements | Content indices are deterministic. |  |  |
| ARC-060 | 4. Requirements | Two runs with the same seed, scenario and input log produce identical state hashes at every tick. |  |  |
| ARC-061 | 4. Requirements | Save → load → continue equals an uninterrupted run. |  |  |
| ARC-062 | 4. Requirements | Saves carry a versioned header and are rejected on mismatch. |  |  |
| ARC-063 | 4. Requirements | Replay detects divergence. |  |  |
| ARC-070 | 4. Requirements | `orchestra run` and `validate` work as in §3.9. |  |  |
| ARC-071 | 4. Requirements | `orchestra batch` emits the summary statistics of §3.9 as JSON, and the result doesn't depend on thr |  |  |
| ARC-072 | 4. Requirements | `export` writes valid JSON of the world or of selected variables with breakdowns. |  |  |
| ARC-080 | 4. Requirements | Every polity exposes `Aggregates` regardless of tier. |  |  |
| ARC-081 | 4. Requirements | A tier switch conserves aggregates. |  |  |
| ARC-082 | 4. Requirements | Tier switches happen only in R7 and only by order. |  |  |
| ARC-083 | 4. Requirements | A macro polity's `force` block can be promoted and demoted alone, in R7, conserving each domain pote |  |  |
| ARC-090 | 4. Requirements | Pipeline overhead (stubs that touch every tracked variable) is ≤ 5 ms/tick at MVP scale. |  |  |
| ARC-091 | 4. Requirements | Per-subsystem budgets sum to the SYS-008 total. |  |  |
| ARC-100 | 4. Requirements | The Tauri app builds and calls sim-core. |  |  |

## WS-03

87 rows.

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| ECO-001 | 4. Requirements | `EconBlock` has sub-blocks `shock`, `prod`, `fin`, `dist`, `demo` (high fidelity) or `macro` (macro  |  |  |
| ECO-002 | 4. Requirements | WS-03 runs in R2 (shocks), R3 (production) and R4 (finance, monetary, distribution, demographics) on |  |  |
| ECO-003 | 4. Requirements | All WS-03 randomness uses `"eco"` streams with enumerated purposes; the global factor uses entity `u |  |  |
| ECO-004 | 4. Requirements | `Aggregates` gains `gov_debt` and `treasury` in reference currency (closes OQ-A4). |  |  |
| ECO-010 | 4. Requirements | Sector output follows CES with labor-augmenting tech, public capital and the WS-05 multiplier; σ = 1 |  |  |
| ECO-011 | 4. Requirements | Output growth has a breakdown into capital, labor, h, TFP, public capital and interaction terms that |  |  |
| ECO-012 | 4. Requirements | Capital converges to the Solow steady state. |  |  |
| ECO-013 | 4. Requirements | Sector reallocation produces structural transformation. |  |  |
| ECO-014 | 4. Requirements | Labor-augmenting tech catches up to the frontier at a speed set by absorptive capacity. |  |  |
| ECO-015 | 4. Requirements | Defense and space output = min(capacity, demand); capacity and utilization are exposed to WS-05. |  |  |
| ECO-016 | 4. Requirements | Industrial conversion moves capital with loss c_conv over T_conv months. |  |  |
| ECO-017 | 4. Requirements | Inflation above π_thr reduces TFP growth. |  |  |
| ECO-020 | 4. Requirements | Regimes follow the content Markov matrix, with stress raising the exit from Expansion. |  |  |
| ECO-021 | 4. Requirements | Shock distributions match spec. |  |  |
| ECO-022 | 4. Requirements | Polity shocks share the non-commodity world factor with loading λ_w (v0.4). |  |  |
| ECO-023 | 4. Requirements | `f_g` reaches economies only through WS-08b channels. |  |  |
| ECO-030 | 4. Requirements | The IS gap responds to discretionary spending with multiplier m_G. |  |  |
| ECO-031 | 4. Requirements | Expectations anchoring depends on CBI and monetary credibility. |  |  |
| ECO-032 | 4. Requirements | The policy rate follows the blended Taylor rule with smoothing and the floor. |  |  |
| ECO-033 | 4. Requirements | Hyperinflation emerges from monetary financing beyond the seigniorage maximum. |  |  |
| ECO-034 | 4. Requirements | Price controls suppress measured inflation, accumulate overhang and release it. |  |  |
| ECO-035 | 4. Requirements | Unemployment follows Okun's law. |  |  |
| ECO-040 | 4. Requirements | Labor income and wealth marginals are lognormal-body/Pareto-tail (wealth with a zero-wealth mass p0) |  |  |
| ECO-041 | 4. Requirements | Shape parameters move by partial adjustment toward bounded targets. |  |  |
| ECO-042 | 4. Requirements | Every tax is content-defined and computed per panel household; revenue = Σ households = Σ bins. |  |  |
| ECO-048 | 4. Requirements | The household panel is deterministic, adds nothing to the save, and has exact weighted marginals. |  |  |
| ECO-049 | 4. Requirements | The joint income–wealth profile matches the US calibration. |  |  |
| ECO-043 | 4. Requirements | Reported income responds to marginal rates with the ETI; Laffer behavior emerges. |  |  |
| ECO-044 | 4. Requirements | Non-indexed brackets produce bracket creep. |  |  |
| ECO-045 | 4. Requirements | Incidence outputs exist and are consistent. |  |  |
| ECO-046 | 4. Requirements | The shadow-economy share follows its function and bounds. |  |  |
| ECO-047 | 4. Requirements | Corruption leaks discretionary spending into rents. |  |  |
| ECO-050 | 4. Requirements | The annual budget takes effect at fiscal-year start; a failed budget continues last year's. |  |  |
| ECO-051 | 4. Requirements | Monthly tax adjustments are limited to the discretion band. |  |  |
| ECO-052 | 4. Requirements | Mandatory lines follow their formulas. |  |  |
| ECO-053 | 4. Requirements | The budget and financing identity holds every month. |  |  |
| ECO-054 | 4. Requirements | The debt-change breakdown sums exactly. |  |  |
| ECO-055 | 4. Requirements | Effective interest rates converge to the market yield with time constant M. |  |  |
| ECO-056 | 4. Requirements | Reserves and auto-repay behave per the debt rule. |  |  |
| ECO-060 | 4. Requirements | The yield has the components in §3.7, each in the breakdown. |  |  |
| ECO-061 | 4. Requirements | The nonlinear spread is zero at d = 0, monotone, saturating, and steep near the limit. |  |  |
| ECO-062 | 4. Requirements | Credibility moves asymmetrically toward its target. |  |  |
| ECO-063 | 4. Requirements | The rating is a monotone map of the spread. |  |  |
| ECO-064 | 4. Requirements | Issuance beyond market capacity raises the marginal yield continuously. |  |  |
| ECO-065 | 4. Requirements | Financing gaps resolve continuously with no hard default. |  |  |
| ECO-066 | 4. Requirements | Warning bands emit events with hysteresis and never change equations. |  |  |
| ECO-067 | 4. Requirements | The bailout facility raises conditionality continuously. |  |  |
| ECO-070 | 4. Requirements | Trade flows use the WS-06 access matrix. |  |  |
| ECO-071 | 4. Requirements | FX rates follow PPP plus a spread term; foreign purchases are paid from FX reserves. |  |  |
| ECO-080 | 4. Requirements | Single-year, two-sex cohort component, stepped annually; accounting exact. |  |  |
| ECO-081 | 4. Requirements | Interfaces use 5-year bands. |  |  |
| ECO-082 | 4. Requirements | Mortality hits the target life expectancy. |  |  |
| ECO-083 | 4. Requirements | Fertility is bounded and falls with income. |  |  |
| ECO-084 | 4. Requirements | The recruitment pool goes to WS-11 and the manpower draw comes back. |  |  |
| ECO-085 | 4. Requirements | Aging raises mandatory spending. |  |  |
| ECO-140 | 4. Requirements | Group wealth follows the stock-flow identity and the national-accounts anchor. |  |  |
| ECO-141 | 4. Requirements | Group means stay ordered and shares stay bounded. |  |  |
| ECO-142 | 4. Requirements | The wealth marginal reproduces the five group means exactly. |  |  |
| ECO-143 | 4. Requirements | Each policy channel moves wealth in the documented direction. |  |  |
| ECO-144 | 4. Requirements | The US and UK paths reproduce the direction and size of the historical change. |  |  |
| ECO-145 | 4. Requirements | The same tax-transfer system yields NL-like and BE-like wealth outcomes from pensions and housing al |  |  |
| ECO-146 | 4. Requirements | Measured and true wealth diverge under high estate taxes. |  |  |
| ECO-147 | 4. Requirements | Transitions take decades, not centuries. |  |  |
| ECO-150 | 4. Requirements | Rents enter agriculture & extraction output additively, with a per-kind breakdown. |  |  |
| ECO-151 | 4. Requirements | The rent split is booked once and only once. |  |  |
| ECO-152 | 4. Requirements | Resource equity enters wealth without double counting. |  |  |
| ECO-153 | 4. Requirements | Commodity net positions reach NX, reserves and import prices. |  |  |
| ECO-155 | 4. Requirements | `extraction_share` and the rents split are published for WS-04. |  |  |
| ECO-154 | 4. Requirements | Macro polities carry rents. |  |  |
| ECO-090 | 4. Requirements | WS-04 inputs (cbi, corruption, stat_bias, behavior) are consumed; `EconOutcomes` are published for e |  |  |
| ECO-091 | 4. Requirements | Behavior is projected onto keys by membership. |  |  |
| ECO-092 | 4. Requirements | The WS-05 interface is complete in both directions. |  |  |
| ECO-093 | 4. Requirements | WS-11 upkeep is funded up to appropriation. |  |  |
| ECO-094 | 4. Requirements | WS-06 receives the public rating, RER and trade dependence; WS-06 bailout availability gates `DrawBa |  |  |
| ECO-100 | 4. Requirements | Structural parameters are per-polity truth with polity beliefs that narrow with observation. |  |  |
| ECO-101 | 4. Requirements | `project()` uses only `PolityView`. |  |  |
| ECO-102 | 4. Requirements | The projection is exact when beliefs equal truth and shocks are off, and degrades with belief error. |  |  |
| ECO-103 | 4. Requirements | Official statistics carry bias and noise. |  |  |
| ECO-110 | 4. Requirements | The summary view exposes rounded headline numbers; the detail view exposes the incidence table; both |  |  |
| ECO-111 | 4. Requirements | Every WS-03 displayed variable is `Tracked` with a breakdown. |  |  |
| ECO-120 | 4. Requirements | Macro polities run the §3.13 reduced form. |  |  |
| ECO-121 | 4. Requirements | Tier switches conserve gdp, population, gov_debt and treasury. |  |  |
| ECO-122 | 4. Requirements | Macro and high-fidelity versions of the same polity agree statistically. |  |  |
| ECO-130 | 4. Requirements | Baseline batch runs meet every §6.1 criterion. |  |  |
| ECO-131 | 4. Requirements | Each failure mode is reachable by policy, on a plausible timescale. |  |  |
| ECO-132 | 4. Requirements | WS-03 stays within its time budget. |  |  |
| ECO-133 | 4. Requirements | WS-03 is deterministic. |  |  |

## WS-04

74 rows.

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| GOV-001 | 5. Requirements | A government type is the §4.1 parameter set, loaded from content; presets are data. |  |  |
| GOV-002 | 5. Requirements | Institution parameters are validated for range and consistency, all errors in one pass. |  |  |
| GOV-003 | 5. Requirements | Any valid parameter set is playable. |  |  |
| GOV-004 | 5. Requirements | S_people, W_people and ρ are derived and displayed. |  |  |
| GOV-005 | 5. Requirements | `cbi` changes only through reform, coup or revolution, and reaches WS-03 the next tick. |  |  |
| GOV-006 | 5. Requirements | Institution control follows the §4.2 rules, including law overrides. |  |  |
| GOV-007 | 5. Requirements | Clout is Σ_i W_i·q_fi, with executive control computed in a second pass. |  |  |
| GOV-008 | 5. Requirements | Institutions with no active controllers spread their weight pro rata. |  |  |
| GOV-009 | 5. Requirements | The `regions` institution follows the `Territorial` rule, and the federal overlay applies to any pre |  |  |
| GOV-010 | 5. Requirements | Factions, membership selectors and activation conditions are content. |  |  |
| GOV-011 | 5. Requirements | Membership allows split shares, conserves headcount, and is published to WS-03. |  |  |
| GOV-012 | 5. Requirements | Navy and Aerospace activate and deactivate on personnel share with hysteresis. |  |  |
| GOV-013 | 5. Requirements | Power responds to the economy's distribution. |  |  |
| GOV-014 | 5. Requirements | Coercion comes from WS-11 personnel × readiness × weight. |  |  |
| GOV-015 | 5. Requirements | Ideal drift and Unity pull are bounded and follow §4.2/§4.8. |  |  |
| GOV-016 | 5. Requirements | Each faction has 2–3 salient axes. |  |  |
| GOV-020 | 5. Requirements | Eight content-defined axes computed as p_a = tanh(Σ M(x − x⁰)). |  |  |
| GOV-021 | 5. Requirements | Every instrument (budget line, tax and regulation value, law option, Spoils, institution parameter)  |  |  |
| GOV-022 | 5. Requirements | Axis breakdowns have one term per contributing instrument. |  |  |
| GOV-030 | 5. Requirements | U_f is the sum of the §4.4 terms, each a labeled breakdown term. |  |  |
| GOV-031 | 5. Requirements | The material term comes from `EconOutcomes` and decomposes exactly. |  |  |
| GOV-032 | 5. Requirements | Expectations adapt as specified. |  |  |
| GOV-033 | 5. Requirements | Rents dilute with W and reach only the coalition. |  |  |
| GOV-034 | 5. Requirements | Loyalty secures only (1 − ρ) of private goods. |  |  |
| GOV-035 | 5. Requirements | The rents/public-goods trade-off emerges by regime (revised v0.5, G-15). |  |  |
| GOV-036 | 5. Requirements | A, Λ, axes and probabilities use the squash rule. |  |  |
| GOV-040 | 5. Requirements | Coalition formation is validated (θ on c⁻, Λ ≥ −0.1, PC). |  |  |
| GOV-041 | 5. Requirements | Members leave after 3 ticks below −0.3. |  |  |
| GOV-042 | 5. Requirements | Minority governments trigger the §4.5 consequences. |  |  |
| GOV-043 | 5. Requirements | Elections follow §4.5 and form opposition coalitions deterministically. |  |  |
| GOV-044 | 5. Requirements | Unhappier electorates remove incumbents more often. |  |  |
| GOV-045 | 5. Requirements | Succession events occur at 1/μ with the window multiplier. |  |  |
| GOV-046 | 5. Requirements | Presets with an `extrication_constitution` exit by the §4.6 negotiated hazard (v0.5). |  |  |
| GOV-050 | 5. Requirements | Legitimacy is a stock driven by the weighted sources. |  |  |
| GOV-051 | 5. Requirements | Unrest is a stock; repression works only through loyal security. |  |  |
| GOV-052 | 5. Requirements | Corruption moves toward max(target, floor) and is exported. |  |  |
| GOV-053 | 5. Requirements | Coup and revolution hazards are logistic in the §4.6 terms, displayed as monthly probabilities with  |  |  |
| GOV-054 | 5. Requirements | Coup outcomes follow §4.6. |  |  |
| GOV-055 | 5. Requirements | Revolution outcomes follow §4.6, including colonial independence. |  |  |
| GOV-056 | 5. Requirements | Past coups raise coup risk. |  |  |
| GOV-057 | 5. Requirements | Baseline crisis rates fall in the §7.2 bands. |  |  |
| GOV-058 | 5. Requirements | Governance dynamics stay bounded. |  |  |
| GOV-059 | 5. Requirements | At most one irregular regime change per polity per tick, in a fixed order. |  |  |
| GOV-060 | 5. Requirements | PC accrues and is spent per §4.7; overdrafts are blocked. |  |  |
| GOV-061 | 5. Requirements | Ethics bounds policy. |  |  |
| GOV-062 | 5. Requirements | Institutional vetoes follow §4.7; overrides need `decree_powers`. |  |  |
| GOV-063 | 5. Requirements | More vetoing institutions means fewer accepted changes. |  |  |
| GOV-064 | 5. Requirements | WS-03, WS-05, WS-08b and WS-04 apply identical gates. |  |  |
| GOV-065 | 5. Requirements | `EnactBudget` is scored with `econ::project`; a block keeps last year's budget. |  |  |
| GOV-066 | 5. Requirements | The discretion band scales with executive weight. |  |  |
| GOV-067 | 5. Requirements | The Unity program follows §4.8. |  |  |
| GOV-070 | 5. Requirements | A reform is a target `Institutions` with distance D and PC cost. |  |  |
| GOV-071 | 5. Requirements | Deliberation uses support under the target rules. |  |  |
| GOV-072 | 5. Requirements | Reforms fail by stall or veto with §4.9 penalties. |  |  |
| GOV-073 | 5. Requirements | Ratified reforms apply with transition effects. |  |  |
| GOV-074 | 5. Requirements | Decree reforms apply at once with the extraconstitutional penalties. |  |  |
| GOV-075 | 5. Requirements | A player can build a custom government from parameters. |  |  |
| GOV-076 | 5. Requirements | Reform success falls with vetoing institutions and with distance along one direction (reworded v0.5, |  |  |
| GOV-077 | 5. Requirements | Reform support rises with incumbent strength and threat (v0.5, G-16). |  |  |
| GOV-078 | 5. Requirements | Gradual reform is safer than rapid reform (v0.5, G-16). |  |  |
| GOV-080 | 5. Requirements | Affinities and lobby formation follow §4.11. |  |  |
| GOV-081 | 5. Requirements | Lobby pressure reaches WS-06 and alignment feeds back. |  |  |
| GOV-085 | 5. Requirements | WS-03 inputs are read same-tick. |  |  |
| GOV-086 | 5. Requirements | WS-04 outputs to WS-03 match §3.2 and §4.10 and are read next tick. |  |  |
| GOV-087 | 5. Requirements | WS-11 exchange per §3.3. |  |  |
| GOV-088 | 5. Requirements | WS-06 exchange per §3.3. |  |  |
| GOV-089 | 5. Requirements | WS-08a start fields map completely. |  |  |
| GOV-090 | 5. Requirements | Macro polities run the §4.12 reduced form. |  |  |
| GOV-091 | 5. Requirements | Tier switches conserve the governance state. |  |  |
| GOV-092 | 5. Requirements | Macro and high-fidelity crisis rates agree. |  |  |
| GOV-095 | 5. Requirements | Governance is deterministic and draws only from §4.13 streams. |  |  |
| GOV-096 | 5. Requirements | Every §4.13 variable is listed and explainable. |  |  |
| GOV-097 | 5. Requirements | R5 fits its budget. |  |  |
| GOV-098 | 5. Requirements | No faction, axis, institution, law, preset or status group is hard-coded. |  |  |

## WS-05

88 rows.

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| RND-001 | 5. Requirements | Tech lines expand into generation techs with deterministic IDs, dense indices, dates and costs. |  |  |
| RND-002 | 5. Requirements | Truth per tech depends only on (seed, content ID) and is identical for every polity. |  |  |
| RND-003 | 5. Requirements | Historical techs (D ≤ scenario start) always work and have nominal-mode performance. |  |  |
| RND-004 | 5. Requirements | Viability, gate and performance truth follow the content priors. |  |  |
| RND-005 | 5. Requirements | Boost edges follow §4.1.2. |  |  |
| RND-006 | 5. Requirements | Dead-end frequency matches the content class mix, and soft outnumber hard. |  |  |
| RND-007 | 5. Requirements | Soft gates are drawn per §4.1.3 from authored candidates only, and can't form cycles. |  |  |
| RND-008 | 5. Requirements | Repeatable lines follow §4.1.4. |  |  |
| RND-009 | 5. Requirements | Physics bases and gating schedules follow §4.1.3 and §4.1.5. |  |  |
| RND-010 | 5. Requirements | Each known tech has the three §4.2.1 subjects with priors equal to the sampling distributions; unkno |  |  |
| RND-011 | 5. Requirements | Binary evidence reproduces the exact Bernoulli posterior. |  |  |
| RND-012 | 5. Requirements | Beliefs are calibrated. |  |  |
| RND-013 | 5. Requirements | Beliefs converge toward truth as research increases. |  |  |
| RND-014 | 5. Requirements | Observations are pooled: at most one per subject per quarter (plus one per test), with precision equ |  |  |
| RND-015 | 5. Requirements | Fielding is public. |  |  |
| RND-016 | 5. Requirements | Cross-generation inference follows §4.2.5. |  |  |
| RND-017 | 5. Requirements | Espionage never makes the thief more certain than the target. |  |  |
| RND-018 | 5. Requirements | Science from unclassified civil lines is published with σ×√2; defense and classified science is not. |  |  |
| RND-019 | 5. Requirements | Decide-stage code can't read truth or hidden project draws. |  |  |
| RND-028 | 5. Requirements | Basis updates are exact (§4.2.8). |  |  |
| RND-029 | 5. Requirements | The maturity label follows §4.2.9. |  |  |
| RND-020 | 5. Requirements | Field effort is split by priority and converts to maturity and precision per §4.3. |  |  |
| RND-021 | 5. Requirements | Premature work costs exp(Δyears/τ_p). |  |  |
| RND-022 | 5. Requirements | Discovery follows the hazard in §4.4 and needs known prerequisites. |  |  |
| RND-023 | 5. Requirements | `Requires` gates block at progress 0.7 with field hints, and gate events prove viability. |  |  |
| RND-025 | 5. Requirements | `Penalty` gates follow §4.4. |  |  |
| RND-026 | 5. Requirements | Science reveals gate hints per §4.4. |  |  |
| RND-024 | 5. Requirements | Boost edges cut effort and are revealed per §4.4. |  |  |
| RND-027 | 5. Requirements | `SciBoost` follows §4.3. |  |  |
| RND-030 | 5. Requirements | Slots = clamp(round(√(B/B_slot)), 1, 20); new projects beyond slots are rejected. |  |  |
| RND-031 | 5. Requirements | The funding response follows §4.5.2. |  |  |
| RND-032 | 5. Requirements | Execution growth uses the §4.5.3 distributions, drawn once at start from the project stream. |  |  |
| RND-033 | 5. Requirements | Cost growth is calibrated to the anchors. |  |  |
| RND-034 | 5. Requirements | EVM quantities and the EAC breakdown are exact. |  |  |
| RND-035 | 5. Requirements | Tests follow §4.5.5; dead-end projects never complete. |  |  |
| RND-036 | 5. Requirements | Completion proves the tech and unlocks its consequences. |  |  |
| RND-037 | 5. Requirements | Spec changes rework per §4.5.6. |  |  |
| RND-038 | 5. Requirements | `estimate()` is calibrated. |  |  |
| RND-039 | 5. Requirements | Cancelling a project refunds nothing; evidence already gained stays. |  |  |
| RND-040 | 5. Requirements | Contract types apply the §4.8.5 payments, fees and execution modifiers. |  |  |
| RND-041 | 5. Requirements | Fixed-price risk falls on the contractor, and acceptance follows the expected-loss rule. |  |  |
| RND-042 | 5. Requirements | Special-access eligibility and effects follow §4.8.5. |  |  |
| RND-043 | 5. Requirements | Commercial-milestone projects keep IP with the contractor and can stall. |  |  |
| RND-044 | 5. Requirements | Private ventures start and run per §4.8.6. |  |  |
| RND-045 | 5. Requirements | `auto_design` returns a deterministic feasible draft. |  |  |
| RND-050 | 5. Requirements | Designs are built from 57 hull classes in 8 domains with typed slots. |  |  |
| RND-051 | 5. Requirements | Feasibility rejects drafts that break slot, mass or power limits and names the binding constraint. |  |  |
| RND-052 | 5. Requirements | Derived stats follow §4.6.3 ops and laws with exact breakdowns. |  |  |
| RND-053 | 5. Requirements | Component stats scale with the true performance and cost of their tech. |  |  |
| RND-054 | 5. Requirements | Specified stats use the owner's beliefs; achieved stats use truth and are revealed at acceptance. |  |  |
| RND-055 | 5. Requirements | `believed_stats` for another polity's design uses only the viewer's beliefs. |  |  |
| RND-056 | 5. Requirements | Stored design stats equal a fresh recomputation, and placement never affects them. |  |  |
| RND-057 | 5. Requirements | `DesignStats` fill every field WS-11 needs for the salvo and Lanchester inputs. |  |  |
| RND-058 | 5. Requirements | Munition deliveries carry the delivering design's stats as a lot. |  |  |
| RND-059 | 5. Requirements | Launch vehicles and spacecraft publish the WS-08b fields; capability flags and v_e follow §3.7. |  |  |
| RND-060 | 5. Requirements | Rotary-wing is a craft domain with four role hulls. |  |  |
| RND-061 | 5. Requirements | Tech content passes the believability rules (§6.4). |  |  |
| RND-062 | 5. Requirements | Niche components lose on at least one objective stat. |  |  |
| RND-065 | 5. Requirements | Lot costs follow §4.7.1. |  |  |
| RND-066 | 5. Requirements | Rate effects scale lot cost by (r/r_ref)^b_r. |  |  |
| RND-067 | 5. Requirements | Deliveries respect lead time and WS-03 capacity. |  |  |
| RND-068 | 5. Requirements | Producibility is drawn once and revealed at the first lot. |  |  |
| RND-069 | 5. Requirements | Revisions reset learning per §4.7.3. |  |  |
| RND-070 | 5. Requirements | O&S follows §4.7.4. |  |  |
| RND-071 | 5. Requirements | A quantity cut raises unit cost (death spiral reachable). |  |  |
| RND-080 | 5. Requirements | Quotes follow §4.8.1 prices, leads and dependency scores. |  |  |
| RND-081 | 5. Requirements | Sellers accept by policy tier, embargo and capacity per §4.8.2. |  |  |
| RND-082 | 5. Requirements | Arms deals deliver from the seller's line, pay through WS-03 FX, raise the seller's N and emit `Arms |  |  |
| RND-083 | 5. Requirements | Licenses run a setup project, then domestic production with royalties and tech transfer. |  |  |
| RND-084 | 5. Requirements | Provenance is tracked per slot and drives embargo effects. |  |  |
| RND-085 | 5. Requirements | `arms_dependency[j]` is the 12-month value share dependent on j. |  |  |
| RND-086 | 5. Requirements | Contractor competence scales growth and evolves per §4.8.5. |  |  |
| RND-087 | 5. Requirements | Reverse engineering works per §4.8.7. |  |  |
| RND-088 | 5. Requirements | Macro procurement splits and allocates per §4.8.8. |  |  |
| RND-089 | 5. Requirements | Offers follow §4.8.2. |  |  |
| RND-090 | 5. Requirements | WS-03 line demand and funding follow §3.4. |  |  |
| RND-091 | 5. Requirements | `M_s` and indices are relative and bounded per §4.9. |  |  |
| RND-092 | 5. Requirements | Espionage yield follows §4.2.6 and transfers maturity on the next R3. |  |  |
| RND-093 | 5. Requirements | Deliveries reach WS-11 and WS-08 in the same tick. |  |  |
| RND-094 | 5. Requirements | The fissile multiplier follows P-05b. |  |  |
| RND-095 | 5. Requirements | WS-08a `tech.level` and `tech.nuclear` map per §3.9. |  |  |
| RND-100 | 5. Requirements | Macro polities run §4.10 and hold no tech belief subjects. |  |  |
| RND-101 | 5. Requirements | Every WS-05 `Tracked` variable has a breakdown. |  |  |
| RND-102 | 5. Requirements | WS-05 is deterministic and order-independent. |  |  |
| RND-103 | 5. Requirements | WS-05 stays within its time and memory budgets. |  |  |
| RND-104 | 5. Requirements | `M_s` can't spiral. |  |  |
| RND-105 | 5. Requirements | Repeatable levels are a per-line counter with zero-padded IDs and one belief subject per line. |  |  |
| RND-106 | 5. Requirements | Every hull names a WS-07 target class (P-05-C1). |  |  |

## WS-06

68 rows.

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| DIP-001 | 5. Requirements | `dip` is world-level, owned by WS-06, written only in R1 and R6. |  |  |
| DIP-002 | 5. Requirements | `wars(world)` returns active wars with WS-07's fields; hostility is opposite sides of an active war. |  |  |
| DIP-003 | 5. Requirements | Runtime ownership is WS-06's; tick 0 equals `ownership.ron`. |  |  |
| DIP-004 | 5. Requirements | Settlements and transfers follow WS-07 §3.5 and are this tick's only. |  |  |
| DIP-005 | 5. Requirements | No AI decision outside D2; WS-06 starts no war in R6. |  |  |
| DIP-006 | 5. Requirements | D2 code uses `PolityView` only. |  |  |
| DIP-007 | 5. Requirements | Invalid AI orders are rejected like player orders. |  |  |
| DIP-010 | 5. Requirements | Affinity follows §4.1.1–4.1.2. |  |  |
| DIP-011 | 5. Requirements | Affinity breakdown terms sum to the value. |  |  |
| DIP-012 | 5. Requirements | Threat uses beliefs, not truth. |  |  |
| DIP-013 | 5. Requirements | Sphere anchor rules and hysteresis. |  |  |
| DIP-014 | 5. Requirements | Access matrix rules. |  |  |
| DIP-015 | 5. Requirements | Bailout availability. |  |  |
| DIP-020 | 5. Requirements | Treaty clauses follow §4.3.1. |  |  |
| DIP-021 | 5. Requirements | Tick-0 treaties are legal and complete. |  |  |
| DIP-022 | 5. Requirements | Permission clauses gate other subsystems' orders. |  |  |
| DIP-023 | 5. Requirements | Treaty lifecycle. |  |  |
| DIP-024 | 5. Requirements | Obligations are never enforced by order rejection. |  |  |
| DIP-030 | 5. Requirements | Compliance evidence is exact under the observer's model. |  |  |
| DIP-031 | 5. Requirements | Detection rises with effort and magnitude. |  |  |
| DIP-032 | 5. Requirements | Allegations and false alarms. |  |  |
| DIP-033 | 5. Requirements | Reputation is a decaying Beta mean. |  |  |
| DIP-034 | 5. Requirements | AI breach is deliberate and explained. |  |  |
| DIP-040 | 5. Requirements | Intel quality and counterintelligence follow §4.5.1. |  |  |
| DIP-041 | 5. Requirements | Observation noise follows §4.5.2. |  |  |
| DIP-042 | 5. Requirements | Beliefs converge with effort. |  |  |
| DIP-043 | 5. Requirements | Espionage uses WS-05 and its hazards. |  |  |
| DIP-044 | 5. Requirements | `intel_q` for WS-05 is Q_ij. |  |  |
| DIP-050 | 5. Requirements | Win probability blends screen and forecast on as-seen views. |  |  |
| DIP-051 | 5. Requirements | Costs follow §4.6.3. |  |  |
| DIP-052 | 5. Requirements | Crisis protocol over typed aims. |  |  |
| DIP-053 | 5. Requirements | Mutual optimism drives war. |  |  |
| DIP-054 | 5. Requirements | Preventive term. |  |  |
| DIP-055 | 5. Requirements | Surprise follows the warning rule. |  |  |
| DIP-056 | 5. Requirements | Casus foederis joining. |  |  |
| DIP-057 | 5. Requirements | War termination and terms. |  |  |
| DIP-063 | 5. Requirements | Aim values follow §4.6.1. |  |  |
| DIP-064 | 5. Requirements | Indivisible aims raise war odds. |  |  |
| DIP-065 | 5. Requirements | Alignment bundles and locks. |  |  |
| DIP-066 | 5. Requirements | Regime-change contract with WS-04. |  |  |
| DIP-067 | 5. Requirements | Annexation difficulty. |  |  |
| DIP-068 | 5. Requirements | Unification pairs are data. |  |  |
| DIP-069 | 5. Requirements | Absorption. |  |  |
| DIP-058 | 5. Requirements | Frozen conflicts end. |  |  |
| DIP-059 | 5. Requirements | War burden for WS-04. |  |  |
| DIP-060 | 5. Requirements | Nuclear ladder. |  |  |
| DIP-061 | 5. Requirements | Reactions to `NuclearUse` and `MobilizationDeclared`. |  |  |
| DIP-062 | 5. Requirements | Nuclear dyads rarely fight. |  |  |
| DIP-070 | 5. Requirements | Strategy cadence and triggers. |  |  |
| DIP-071 | 5. Requirements | Every AI-relevant subsystem gets orders from its policy. |  |  |
| DIP-072 | 5. Requirements | Archetype weights are content and rule-assigned. |  |  |
| DIP-073 | 5. Requirements | Strength tiers and hysteresis. |  |  |
| DIP-074 | 5. Requirements | Choice determinism and explanation. |  |  |
| DIP-075 | 5. Requirements | Export tiers per P-06a. |  |  |
| DIP-076 | 5. Requirements | Default subsystem rules. |  |  |
| DIP-080 | 5. Requirements | Macro AI is reduced and cheap. |  |  |
| DIP-081 | 5. Requirements | Macro posture feeds WS-03. |  |  |
| DIP-082 | 5. Requirements | Macro force posture rule. |  |  |
| DIP-083 | 5. Requirements | Whole-polity promotion. |  |  |
| DIP-090 | 5. Requirements | Determinism. |  |  |
| DIP-091 | 5. Requirements | Performance. |  |  |
| DIP-092 | 5. Requirements | Memory. |  |  |
| DIP-100 | 5. Requirements | War frequency band. |  |  |
| DIP-101 | 5. Requirements | Alliance reliability band. |  |  |
| DIP-102 | 5. Requirements | Alliance structure is stable but not frozen. |  |  |
| DIP-103 | 5. Requirements | Nuclear-use frequency band. |  |  |
| DIP-105 | 5. Requirements | Regime-change and annexation frequency bands. |  |  |
| DIP-104 | 5. Requirements | Information mechanisms are load-bearing. |  |  |

## WS-07

61 rows.

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| CBT-001 | 5. Requirements | WS-07 reads `force` only through `combat_view`, `combat_view_as_seen`, `base_view` and `isr_coverage |  |  |
| CBT-002 | 5. Requirements | Combat content loads with `deny_unknown_fields`, and its matrices are complete and in range. |  |  |
| CBT-003 | 5. Requirements | Target classes are content rows with a code-level medium; legality is content only. |  |  |
| CBT-010 | 5. Requirements | s, r, y and q(x) each enter the salvo kernel once, at the §3.3 parameter. |  |  |
| CBT-011 | 5. Requirements | Lanchester fire uses ρ = r·g(y) and ε = q(x). |  |  |
| CBT-012 | 5. Requirements | Hit and intercept probabilities are capped. |  |  |
| CBT-015 | 5. Requirements | The subgrid size follows the region area. |  |  |
| CBT-016 | 5. Requirements | Sub-cell positions are ephemeral and follow the rules table. |  |  |
| CBT-017 | 5. Requirements | Layers and fixed mounts cover by sub-cell distance and altitude band. |  |  |
| CBT-018 | 5. Requirements | Theater layers defend other regions against ballistic, glide and orbital threats only, with shared c |  |  |
| CBT-019 | 5. Requirements | Surprise applies only on a war's first tick and only to defender units not on alert. |  |  |
| CBT-020 | 5. Requirements | Only units on opposite sides of an active war fight; declared wars fight the same tick, R6-started w |  |  |
| CBT-021 | 5. Requirements | Presence and active cells follow §4.2.2. |  |  |
| CBT-022 | 5. Requirements | Postures initiate and fire per §4.2.3. |  |  |
| CBT-023 | 5. Requirements | Detection follows §4.2.4. |  |  |
| CBT-024 | 5. Requirements | Submarines are found only by ASW-capable searchers, at a low rate. |  |  |
| CBT-025 | 5. Requirements | Fire reach follows the band table. |  |  |
| CBT-026 | 5. Requirements | Space engagements follow WS-08b §4.9.8. |  |  |
| CBT-027 | 5. Requirements | Evasion follows §4.2.5. |  |  |
| CBT-028 | 5. Requirements | Engagements resolve in phase order on one working copy. |  |  |
| CBT-029 | 5. Requirements | A cell splits into one salvo engagement per contact group, and area layers pool only within a format |  |  |
| CBT-030 | 5. Requirements | The salvo kernel reproduces the Armstrong degenerate case. |  |  |
| CBT-031 | 5. Requirements | First strike orders outcomes. |  |  |
| CBT-032 | 5. Requirements | Layers saturate. |  |  |
| CBT-033 | 5. Requirements | Common mode raises variance only. |  |  |
| CBT-034 | 5. Requirements | Layers apply in order, and penetrating platforms are exposed. |  |  |
| CBT-035 | 5. Requirements | Lots fire by doctrine and are recorded per lot. |  |  |
| CBT-036 | 5. Requirements | Munitions and countermeasures are conserved. |  |  |
| CBT-037 | 5. Requirements | Soft kill, decoys and maneuver follow §4.4. |  |  |
| CBT-038 | 5. Requirements | Salvo engagements terminate per §4.4 item 9. |  |  |
| CBT-039 | 5. Requirements | Salvo damage on ground units uses K and composition. |  |  |
| CBT-040 | 5. Requirements | The ground kernel reproduces the square law. |  |  |
| CBT-041 | 5. Requirements | The ground kernel reproduces the linear law for area fire. |  |  |
| CBT-042 | 5. Requirements | Hard/soft reduces to the scalar form. |  |  |
| CBT-043 | 5. Requirements | EW acts through acquisition time only. |  |  |
| CBT-044 | 5. Requirements | Frontage caps engaged fire. |  |  |
| CBT-045 | 5. Requirements | Suppression reduces next sub-round fire and decays. |  |  |
| CBT-046 | 5. Requirements | Terrain, posture and crossing multipliers apply to incoming fire. |  |  |
| CBT-047 | 5. Requirements | Supporting fire is not double counted. |  |  |
| CBT-048 | 5. Requirements | Small forces show stochastic spread. |  |  |
| CBT-050 | 5. Requirements | Records carry every §3.4 field. |  |  |
| CBT-051 | 5. Requirements | Destroyed units follow s_min. |  |  |
| CBT-052 | 5. Requirements | Bases and facilities take damage from hits. |  |  |
| CBT-060 | 5. Requirements | Control flips only when attackers hold and defenders are gone. |  |  |
| CBT-061 | 5. Requirements | Broken sides withdraw or are captured. |  |  |
| CBT-062 | 5. Requirements | A flip captures the losing side's bases in the region. |  |  |
| CBT-063 | 5. Requirements | `apply_control` writes changes, then settlements, in R6b. |  |  |
| CBT-064 | 5. Requirements | Occupation is temporary and ownership is WS-06's. |  |  |
| CBT-070 | 5. Requirements | `forecast` is pure and deterministic. |  |  |
| CBT-071 | 5. Requirements | `forecast` matches the Armstrong degenerate case. |  |  |
| CBT-072 | 5. Requirements | The ground `forecast` matches the Lanchester ODE. |  |  |
| CBT-073 | 5. Requirements | `forecast` meets its accuracy targets against Monte Carlo. |  |  |
| CBT-074 | 5. Requirements | `p_win` is symmetric. |  |  |
| CBT-080 | 5. Requirements | The macro reduced form follows §4.10.2. |  |  |
| CBT-081 | 5. Requirements | Macro fronts advance at the §4.10 rate. |  |  |
| CBT-082 | 5. Requirements | A macro polity in contact with a high-fidelity enemy fights with promoted forces. |  |  |
| CBT-083 | 5. Requirements | The force-promotion cap holds, and the overflow uses the reduced form. |  |  |
| CBT-090 | 5. Requirements | Combat is deterministic. |  |  |
| CBT-091 | 5. Requirements | RNG streams follow §4.11. |  |  |
| CBT-092 | 5. Requirements | WS-07 meets its tick budget. |  |  |
| CBT-093 | 5. Requirements | `engagements` stays small. |  |  |

## WS-08a

41 rows.

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| WLD-001 | 5. Requirements | The default scenario `date_1955` selects map `earth` and setting `date`, runs 1955-01 to 2060-12, an |  |  |
| WLD-002 | 5. Requirements | The roster has 40–50 polities and includes all 29 DATE OE polities under their DATE names with prove |  |  |
| WLD-003 | 5. Requirements | Each polity is one file, `polities/<stem>.ron`, with `id = "polity.<stem>"` and every §3.3 field. |  |  |
| WLD-004 | 5. Requirements | Exactly the nine user-chosen polities are high-fidelity candidates. `default_high` is Atlantica, Don |  |  |
| WLD-005 | 5. Requirements | Every nation-state is playable. The player's chosen polity starts at High tier; the AI High set is ` |  |  |
| WLD-006 | 5. Requirements | No polity `name` or `short_name` contains the name of a real sovereign state as a whole word or phra |  |  |
| WLD-007 | 5. Requirements | Each polity's capital is a land region it owns, and each polity owns at least one region. |  |  |
| WLD-010 | 5. Requirements | Every land region has exactly one owner or is `Unowned`; sea zones have no owner; all references res |  |  |
| WLD-011 | 5. Requirements | `Colonial`, `Occupied` and `Trust` apply only to regions held directly by a non-subject polity; `Uno |  |  |
| WLD-012 | 5. Requirements | Claims reference known land regions and polities, never claim one's own region, and are unique. The  |  |  |
| WLD-013 | 5. Requirements | Subject relations obey §4 rule 3. |  |  |
| WLD-014 | 5. Requirements | The default setting makes Atropia, Gorgas, Limaria and Pirtuni constituent republics of Donovia, has |  |  |
| WLD-015 | 5. Requirements | Alliances have unique `alliance.<snake>` IDs and ≥ 2 distinct known members, and use the `AllianceKi |  |  |
| WLD-016 | 5. Requirements | The default setting has the 11 alliances in canon §4.3, including the Northern Compact, the Union Bl |  |  |
| WLD-017 | 5. Requirements | `deposit_start.ron` is optional; a deposit not listed starts at dev 0. Each entry names an Earth dep |  |  |
| WLD-020 | 5. Requirements | Each polity has exactly one `StartState`, and there are no entries for unknown polities. |  |  |
| WLD-021 | 5. Requirements | `StartState` has exactly the §3.4 fields and holds enums only: no numeric values. |  |  |
| WLD-022 | 5. Requirements | Each start-state field has exactly one primary owning workstream that maps it to numbers (§3.5). |  |  |
| WLD-023 | 5. Requirements | Start state matches subject status: constituent republics are `SingleParty` with `Minimal` forces; c |  |  |
| WLD-024 | 5. Requirements | Nuclear status at 1955-01: only Atlantica, Donovia and Hesperia are `Tested` or above; only Arnland  |  |  |
| WLD-025 | 5. Requirements | Bands, `Nuclear` and `Stance` are totally ordered, so consumers can map them monotonically. |  |  |
| WLD-030 | 5. Requirements | Every timeline item (canon §3) and event hook (§6) carries exactly one of [DATE], [DATE-legacy] or [ |  |  |
| WLD-031 | 5. Requirements | Canon has an entry for every polity in the setting, keyed by its ID. |  |  |
| WLD-032 | 5. Requirements | Canon explains every alliance and every subject relation. |  |  |
| WLD-033 | 5. Requirements | Canon §6 lists ≥ 15 event hooks, each with a non-empty window, hook text, effect and provenance tag. |  |  |
| WLD-034 | 5. Requirements | Every polity and alliance entry carries a `provenance` value from the vocabulary. |  |  |
| WLD-035 | 5. Requirements | Every file of a setting begins (within its first 6 lines) with a comment header that contains the se |  |  |
| WLD-036 | 5. Requirements | `setting.disclaimer` equals the ADR-0003 text exactly; the README carries the same text; the WS-09 c |  |  |
| WLD-037 | 5. Requirements | IDs follow `region.<snake>`, `polity.<snake>` and `alliance.<snake>`. Default region names and IDs a |  |  |
| WLD-038 | 5. Requirements | DATE polity names are spelled as DATE spells them; original names are provisional and changeable by  |  |  |
| WLD-039 | 5. Requirements | Every region has `area_km2` (u32, km²): land area for land regions, water area for sea zones. Each i |  |  |
| WLD-040 | 5. Requirements | The map has 100 ± 12 land regions and 18–26 sea zones. |  |  |
| WLD-041 | 5. Requirements | Terrain uses the §3.2 vocabulary; sea terrain marks sea zones; sea zones are never islands. |  |  |
| WLD-042 | 5. Requirements | Edges use `Land`/`Strait` (land–land), `Coast` (land–sea) and `SeaLane` (sea–sea) only, with no self |  |  |
| WLD-043 | 5. Requirements | Edge `cost` equals the great-circle distance between centroids in km, ±1. |  |  |
| WLD-044 | 5. Requirements | The graph is connected; every sea zone and every island has ≥ 1 Coast edge. |  |  |
| WLD-045 | 5. Requirements | Chokepoints name land regions. The default map has these chokepoints: the Turkish Straits, Suez, Gib |  |  |
| WLD-046 | 5. Requirements | No map file contains a polity ID. |  |  |
| WLD-047 | 5. Requirements | The reserved region attributes (`frontage`, `pop_weight`, `port_class`, `airfield_class`) are option |  |  |
| WLD-048 | 5. Requirements | Adding, renaming or replacing a polity, or adding a region display alias, needs data edits only, and |  |  |
| WLD-049 | 5. Requirements | A second setting on the same map, chosen only by a scenario file, loads alongside the default settin |  |  |

## WS-08b

56 rows.

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| WLD-050 | 5. Requirements | Sol content loads and validates: every parent exists; gm > 0, radius > 0, a > 0; exactly one hub per |  |  |
| WLD-051 | 5. Requirements | Template values equal their cited sources. |  |  |
| WLD-052 | 5. Requirements | The same seed gives an identical Sol variant, independent of unrelated content. |  |  |
| WLD-053 | 5. Requirements | Generated-body counts follow content. |  |  |
| WLD-054 | 5. Requirements | Generated moons are plausible. |  |  |
| WLD-055 | 5. Requirements | Generated asteroids are plausible and follow the real populations. |  |  |
| WLD-056 | 5. Requirements | Graph size stays within the bench. |  |  |
| WLD-057 | 5. Requirements | Generated bodies, and template bodies discovered after the start, begin unknown; other template bodi |  |  |
| WLD-058 | 5. Requirements | Extraction value added is published per polity for WS-03's `extraction_share`. |  |  |
| WLD-060 | 5. Requirements | One `OrbitRegime` enum (Surface, Low, Medium, Synchronous, High, Lagrange, Transit) serves nodes, po |  |  |
| WLD-061 | 5. Requirements | Orbit-change edges are Hohmann (circular) or one periapsis burn (ellipse). |  |  |
| WLD-062 | 5. Requirements | Heliocentric edges use Hohmann v∞ with Oberth burns at both ends. |  |  |
| WLD-063 | 5. Requirements | Moon edges follow §4.2. |  |  |
| WLD-064 | 5. Requirements | Surface edges use the override or the loss formula. |  |  |
| WLD-065 | 5. Requirements | Overrides replace or add edges. |  |  |
| WLD-066 | 5. Requirements | `shortest_dv` matches a hand calculation and is deterministic. |  |  |
| WLD-067 | 5. Requirements | The planner weighs time, and aerocapture by capability. |  |  |
| WLD-068 | 5. Requirements | Relative inclination above 2° costs Δv at the cheaper end. |  |  |
| WLD-069 | 5. Requirements | The launch-site latitude penalty applies to Synchronous targets only. |  |  |
| WLD-070 | 5. Requirements | Windows reproduce the real Earth–Mars cadence. |  |  |
| WLD-071 | 5. Requirements | The window penalty is quadratic, and departures wait outside windows. |  |  |
| WLD-072 | 5. Requirements | Transit time is ⌈T_H⌉ months; planetocentric legs finish in the tick. |  |  |
| WLD-073 | 5. Requirements | Windows are a pure function of truth and tick. |  |  |
| WLD-074 | 5. Requirements | Private resource equity is published per polity and matches the annuity formula. |  |  |
| WLD-075 | 5. Requirements | The taxonomy has exactly the four kinds, each with ≥ 1 mechanic, and the code names no kind. |  |  |
| WLD-076 | 5. Requirements | Resource tags follow the grammar. |  |  |
| WLD-077 | 5. Requirements | Earth deposit truth follows the prior. |  |  |
| WLD-078 | 5. Requirements | Off-Earth candidates follow `body_deposits.ron`. |  |  |
| WLD-079 | 5. Requirements | Belief subjects stay within budget. |  |  |
| WLD-080 | 5. Requirements | Start beliefs follow knowledge qualifiers. |  |  |
| WLD-081 | 5. Requirements | The price follows §4.5, with breakdown base + global factor + scarcity summing exactly. |  |  |
| WLD-082 | 5. Requirements | Production obeys capacity, shut-in and depletion. |  |  |
| WLD-083 | 5. Requirements | Rent per deposit and per polity is q·margin, with breakdowns. |  |  |
| WLD-084 | 5. Requirements | The rent split is exact. |  |  |
| WLD-085 | 5. Requirements | A positive f_g is a windfall for exporters and a loss for importers. |  |  |
| WLD-086 | 5. Requirements | Commodity flows conserve and reach WS-03. |  |  |
| WLD-087 | 5. Requirements | Development ramps after capex, priced on belief, gated by capability. |  |  |
| WLD-088 | 5. Requirements | Ownership changes and capital-loss shocks move rents and capacity. |  |  |
| WLD-089 | 5. Requirements | WS-03 stability holds with resources on. |  |  |
| WLD-090 | 5. Requirements | Surveys push observations with the content σ, and beliefs converge. |  |  |
| WLD-091 | 5. Requirements | Discovery creates beliefs and never touches truth. |  |  |
| WLD-092 | 5. Requirements | Space surveys run by presence. |  |  |
| WLD-093 | 5. Requirements | Launches are limited by pads, cadence and stock. |  |  |
| WLD-094 | 5. Requirements | Missions are feasible, wait for windows, and draw failures. |  |  |
| WLD-095 | 5. Requirements | Logistics follows the mass ratio, and depots split the path. |  |  |
| WLD-096 | 5. Requirements | Facilities build, need supply, and are abandoned when unsupplied. |  |  |
| WLD-097 | 5. Requirements | The spacecraft resupply rule holds, with one writer per block. |  |  |
| WLD-098 | 5. Requirements | Engagement inputs, debris and the macro tier follow §4.9.8, §4.9.7 and §4.10. |  |  |
| WLD-099 | 5. Requirements | WS-08b is deterministic, explainable and within budget. |  |  |
| WLD-100 | 5. Requirements | `facility_view` is pure and follows §4.9.9. |  |  |
| WLD-101 | 5. Requirements | Facility results apply in record order, and WS-08b has one R6b input path. |  |  |
| WLD-102 | 5. Requirements | Partial damage scales functions, and destruction releases state. |  |  |
| WLD-103 | 5. Requirements | Repair follows §4.9.9 and runs in R6b after damage. |  |  |
| WLD-104 | 5. Requirements | Debris follows §4.9.7. |  |  |
| WLD-105 | 5. Requirements | Hazards hit units and facilities, and debris kills feed debris. |  |  |
| WLD-106 | 5. Requirements | The skyhook lift follows §4.9.1. |  |  |

## WS-11

76 rows.

| ID | Section | Requirement (first 100 chars) | Tier | Note |
|---|---|---|---|---|
| FRC-001 | 5. Requirements | Templates, elements, classes, doctrines, services and base kinds load from content with `deny_unknow |  |  |
| FRC-002 | 5. Requirements | Template trees are acyclic, ≤ 4 deep, and only `root: true` templates can be raised. |  |  |
| FRC-003 | 5. Requirements | Flattening multiplies counts down the tree and sums by role and by class. |  |  |
| FRC-004 | 5. Requirements | A template version is usable only when its `requires` hold; the year is advisory. |  |  |
| FRC-005 | 5. Requirements | Custom templates are validated before use and stored in state. |  |  |
| FRC-006 | 5. Requirements | A new template defined only in content can be built and deployed (SYS-009). |  |  |
| FRC-007 | 5. Requirements | `combat_view_as_seen` uses the viewer's beliefs and nominal state. |  |  |
| FRC-010 | 5. Requirements | The rollup applies the §4.3.2 operators. |  |  |
| FRC-011 | 5. Requirements | Every aggregate has a breakdown whose terms sum to the value, one term per contributing role plus do |  |  |
| FRC-012 | 5. Requirements | Unit aggregates equal the rollup of sub-units and equipment. |  |  |
| FRC-013 | 5. Requirements | Aggregates exclude s, readiness, supply and experience; WS-07 receives them separately. |  |  |
| FRC-014 | 5. Requirements | Aggregates are a cache with no effect on state or hash. |  |  |
| FRC-015 | 5. Requirements | Ship staying power follows the cube-root anchor. |  |  |
| FRC-016 | 5. Requirements | Headline scalars follow §4.3.3 and link to the structured fields. |  |  |
| FRC-017 | 5. Requirements | `UnitCombatView` fills every WS-07 §3.2 field (and `ground` for land units) with no NaN. |  |  |
| FRC-018 | 5. Requirements | s is the minimum of value-weighted equipment fill and softmin manning. |  |  |
| FRC-019 | 5. Requirements | `GroundStats` follows P-11-L1. |  |  |
| FRC-020 | 5. Requirements | `RaiseUnit` creates an empty unit that replacement fills. |  |  |
| FRC-021 | 5. Requirements | Each delivered ship hull or spacecraft becomes one tracked unit the same tick; vehicles and aircraft |  |  |
| FRC-022 | 5. Requirements | Refit swaps designs, returns old equipment and partially resets experience. |  |  |
| FRC-023 | 5. Requirements | Decommission and sale remove the unit and route personnel and equipment. |  |  |
| FRC-024 | 5. Requirements | Training programs change lag, yield, cost and graduate experience for new intake only. |  |  |
| FRC-025 | 5. Requirements | Schools cap pipeline seats per class. |  |  |
| FRC-026 | 5. Requirements | Deployed units neither train nor recover. |  |  |
| FRC-027 | 5. Requirements | Accession follows national policy: age band, sex, education and aptitude per channel. |  |  |
| FRC-028 | 5. Requirements | Doctrine personnel modifiers compose with programs. |  |  |
| FRC-030 | 5. Requirements | The pool, per-class eligibility and ceiling follow §4.5.2. |  |  |
| FRC-031 | 5. Requirements | Volunteer intake follows the elasticity formula and is allocated by need. |  |  |
| FRC-032 | 5. Requirements | Conscription follows the law and term and never fills a non-conscript class. |  |  |
| FRC-033 | 5. Requirements | Pipelines delay qualification by class lag and scale it by yield, per channel. |  |  |
| FRC-034 | 5. Requirements | Manpower draws and casualties reach WS-03 by sex and band, conserving counts. |  |  |
| FRC-035 | 5. Requirements | Status transitions follow §4.5.5. |  |  |
| FRC-036 | 5. Requirements | General mobilization activates reserves within the lag, per class, and is public. |  |  |
| FRC-037 | 5. Requirements | Class stocks are conserved, and a class can be added by content alone. |  |  |
| FRC-038 | 5. Requirements | Transfer classes draw from eligible donor stock and stop when the donor is short. |  |  |
| FRC-039 | 5. Requirements | Manning follows the softmin over critical classes. |  |  |
| FRC-040 | 5. Requirements | O&S and personnel demand follow §4.6.1 and §4.5.7, billed to the right lines. |  |  |
| FRC-041 | 5. Requirements | Readiness moves toward its funded target with asymmetric time constants. |  |  |
| FRC-042 | 5. Requirements | An embargo unfunds the foreign O&S share. |  |  |
| FRC-043 | 5. Requirements | Rationing follows service priority weights. |  |  |
| FRC-044 | 5. Requirements | Experience follows §4.5.9, is bounded, and dilutes with new personnel. |  |  |
| FRC-045 | 5. Requirements | Doctrine change applies an experience penalty and changes doctrine terms. |  |  |
| FRC-050 | 5. Requirements | Bases enforce kind capacity, map caps and access. |  |  |
| FRC-051 | 5. Requirements | Over-capacity crowding lowers readiness targets. |  |  |
| FRC-052 | 5. Requirements | Launch sites and ground stations expose the WS-08b fields. |  |  |
| FRC-053 | 5. Requirements | Base damage and capture apply in R6b. |  |  |
| FRC-054 | 5. Requirements | Stored munitions are lost only through base damage and holder destruction or capture. |  |  |
| FRC-060 | 5. Requirements | Combat losses apply proportionally and reach aggregates the same tick (ARC-024). |  |  |
| FRC-061 | 5. Requirements | Munition stocks are conserved and never negative. |  |  |
| FRC-062 | 5. Requirements | Lots follow option C. |  |  |
| FRC-063 | 5. Requirements | New munition designs never change existing stock. |  |  |
| FRC-064 | 5. Requirements | Reload rules follow §4.8.3. |  |  |
| FRC-065 | 5. Requirements | Records apply in order, with the `s_before` check, withdrawal and capture. |  |  |
| FRC-070 | 5. Requirements | Movement follows passability by control and reach. |  |  |
| FRC-071 | 5. Requirements | Postures are checked for legality per domain. |  |  |
| FRC-072 | 5. Requirements | Group orders reach every member. |  |  |
| FRC-080 | 5. Requirements | Supply follows §4.9 over controlled regions and saturates. |  |  |
| FRC-081 | 5. Requirements | Blockades interdict sea lanes. |  |  |
| FRC-090 | 5. Requirements | ISR coverage generates observations whose noise falls with coverage. |  |  |
| FRC-091 | 5. Requirements | ISR uses the WS-02 `force.intel` subject range, omitted by macro observers. |  |  |
| FRC-100 | 5. Requirements | Warhead production respects tech, capacity and fissile cost. |  |  |
| FRC-101 | 5. Requirements | Second strike and deterrence follow §4.11.2. |  |  |
| FRC-102 | 5. Requirements | Believed deterrence uses the viewer's belief, not truth. |  |  |
| FRC-103 | 5. Requirements | Tests and use are events, not modeled exchanges. |  |  |
| FRC-104 | 5. Requirements | The strategic share of defense spending is published. |  |  |
| FRC-110 | 5. Requirements | Per-service outputs reach WS-04. |  |  |
| FRC-120 | 5. Requirements | `military_power` is the potential index rollup and is Tracked. |  |  |
| FRC-121 | 5. Requirements | Macro forces follow §4.12. |  |  |
| FRC-122 | 5. Requirements | A tier switch conserves the potential and its domain split (ARC-081). |  |  |
| FRC-123 | 5. Requirements | The index's gates are bounded and complementary. |  |  |
| FRC-124 | 5. Requirements | `matchup_odds` is the calibrated logistic in log-index, fitted to forecast p_win. |  |  |
| FRC-125 | 5. Requirements | Force-only promotion and demotion conserve the domain potential. |  |  |
| FRC-130 | 5. Requirements | Start state follows the WS-08a bands (§6.3). |  |  |
| FRC-140 | 5. Requirements | Determinism and RNG streams. |  |  |
| FRC-141 | 5. Requirements | WS-11 meets its share of the tick and memory budgets. |  |  |
| FRC-142 | 5. Requirements | Unit-level variables are `Lazy` and explainable on query. |  |  |

