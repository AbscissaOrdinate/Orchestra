# WS-10 — Verification & validation: batch budget and integration gates
Status: Approved v0.1 (Sean, 2026-12-09; POAM #320) · Parent: ConOps §8 (R-2, R-7, R-9), §9 SYS-003, SYS-008, SYS-010; D-6, D-9, D-16, D-17a · Last updated: 2026-12-08
Tiering: Core 16 SHALL · Full 2 SHOULD · annex: none

**Approval (Sean, 2026-12-09):** v0.1 approved as drafted, with two directions for the next revision, both to be re-confirmed by WS-01 (#350): (1) OQ-V2 takes the alternative: a thin crewed space capability (crewed lander, stations, bases) is Core, so P-CON-V1 (a) is withdrawn and v0.2 restores the first-crewed-landing band (VV-051 to Core; D-V7 and G2-14 retired). (2) Core playable polities are Atlantica and Donovia only (others from the high-fidelity candidates in Full), which settles OQ-V1: v0.2 alternates the G2 player between the two (same 6-HF set either way). Until v0.2, the v0.1 rows stand.

**v0.1 (2026-12-08, response cycle 2026-12 wave 3, branch `ws10/vv-v0.1`):** first version. It answers P-10-R1 (the budget and the G1/G2 bands), P-10-E1 (WS-03 §6.0), P-10-G1 (WS-04 §7.2), P-10-D1 (WS-06 §7.2), P-10-W1 (canon §6), P-10-C1 (WS-07 C11) and P-10-R2 (D-17a), and decides S9 (#170): G2 does not need a countervalue end condition. It closes ConOps OQ-9 (P-CON-V1). Outbound: P-02-V1, P-CON-V1, P-05-V1, P-06-V1, P-07-V1, P-08a-V1, P-08b-V1, P-11-V1 (§8.2). `prompts/WS-10.md` is still the PR-review and spec-readiness prompt. This spec covers the batch and gate layer only.

## 1. Purpose & scope

**In scope (Core).** (a) The **batch budget**: every spec's batch, with N in polity-runs, the live subsystem set, the runtime estimate and its per-tick cost assumption, and the lane it runs in (CI smoke on every PR, or nightly on the reference machine). (b) The **integration gates** G1 (after M5) and G2 (after M6) of SYS-010: scenario, N, seeds, bands with their anchors, the CLI that runs them, and what a failed band blocks. (c) Which owner bands ride along in the gate batches, and how they differ from gate bands.

**Not in scope.** Unit tests and the spec-grader loop. Owners write their own `*_NNN_*` tests, and `prompts/WS-10.md` reviews them. The owners' prototype batches in M2 are also out: they run in `prototypes/`, at the owners' N, before the Rust port. The model behind each band belongs to its owner. WS-10 owns only the band widths, N and the verdict.

## 2. Decisions

| ID | Decision | Why |
|---|---|---|
| D-V1 | **Two lanes.** CI smoke checks only invariants (finiteness, determinism, conservation, no panics, rejection rates), never a band. Bands run nightly on the reference machine (WS-02 §5: Ryzen 7 5800H, 8 cores, 16 GB). | R-9, D-9. A shared CI runner can't afford N = 200 full-length runs, and statistics on 8 runs can't fail fairly |
| D-V2 | **Unit.** A *polity-run* is one high-fidelity (HF) polity simulated 1955–2060 (1,260 ticks), as in WS-03 §6.0. A multi-polity batch is counted in *world-runs*, with its HF polity-runs alongside (world-runs × HF count). Macro polities are counted separately when a band pools them. | RT-9, P-03-R1. Archetype N was ambiguous |
| D-V3 | **Polity counts (P-10-R2, D-17a).** G2, and every nightly batch that runs after M6, uses Core content: player all-Auto + 5 HF AI + macro polities (6 HF, ≤ 55 polities). G1, CI smoke and fixtures use the `AiHigh(3)` scenario (WS-02 ARC-056, P-08a-A1): player all-Auto + 3 HF AI (4 HF). The player is `polity.atlantica`, on Auto in every subsystem, so the run goes through the delegation path (ConOps P-12, D-18(h)). | D-17a. Running the player on Auto exercises SYS-011 for free |
| D-V4 | **Gate bands vs. calibration bands.** *Gate bands* are the SYS-010 list plus the invariants and two R-2 guards. A miss blocks the next milestone. *Calibration bands* are the other owner bands carried in the gate batch. A miss opens an owner POAM row and blocks nothing unless Sean promotes the band. Canon `freq` hooks are diagnostics only. | Gating on every owner row would make M7 hostage to second-order tuning. SYS-010 names the bands that matter |
| D-V5 | **No countervalue end condition in G2 (S9, #170, #293).** G2 keeps running after a countervalue collapse. WS-06 already bounds countervalue use at ≤ 2% of runs (a calibration band here). At that rate a post-collapse tail moves no gate median by more than ≈ 1 run in 50. The Full run end (ConOps §2, #293) stays Full. | Default kept. Promoting it would need a WS-02 `EndReason` and WS-01 content before M6 for no gate benefit |
| D-V6 | **C11 (P-10-C1): Full-tier verification.** The CSIS/RAND comparisons stay in M2(f) and WS-07 annex §D, reported but not gated (VV-050). WS-07's §7 combat batch check joins G2 as a gate invariant (VV-022). | The C11 games are 2020s scenarios with real orders of battle. An AI-only DATE run from 1955 can't reproduce their setups, so a gate on them would test the scenario rather than the model |
| D-V7 | **First crewed landing (SYS-010): a Core surrogate.** Core content has no crewed spacecraft hull and no `cap.lander` (WS-05 §6.3), so no Core run can land a crew. The Core band uses the **first heavy-launch-vehicle launch** (`hull.lv.heavy`), the capability a landing needs. The crewed-landing band itself is Full (VV-051), and it ports when Full content adds a crewed lander. ConOps text: P-CON-V1. | Tiering rule 1 (a cheaper surrogate that passes the same check is Core). The alternative, adding a crewed lander, `cap.lander` and an AI goal to Core content, is in §9 OQ-V2 |
| D-V8 | **Seeds.** Owners tune on the nightly rolling base (derived from the date). The gate verdict uses **two fixed, held-out seed bases** per gate, recorded in the gate file. Both must pass. Owners never tune on the held-out bases. A held-out base is replaced only by a WS-10 revision. | A single base can pass by luck, and tuning on the gate seeds overfits |
| D-V9 | **Band widths.** Each anchor is a real-world value tagged [V] or [R], then widened for a fictional world with different polities [D]. Owner bands are copied from the owner spec. Where a coupled gate band differs from the owner's single-subsystem band, it is widened by ×0.5 on the lower bound and ×1.5 on the upper bound [D], because coupling and endogenous policy shift rates. | SYS-010: bands are wide and anchored |

## 3. Interfaces

**Consumed.**
- WS-02: `orchestra batch` (§3.9) and the new `orchestra gate` (P-02-V1). The seed rule is §3.5: run *i* uses `derive_key("orchestra batch v1", base ‖ i)`. Also used: the `AiHigh(n)` override (ARC-056), `--player`, the per-tick `TickReport` events and the world notification list for all audiences (§3.3), and `bench` (ARC-090).
- Owners' metric definitions, which WS-10 reads and does not restate:
  - WS-03 `eco.fiscal_crisis` onsets and the §6.1 growth and population rows.
  - WS-04 coup attempts and revolutions per polity-year by preset at the time (§7.2, GOV-057; transition and consolidation months excluded) and `IndependenceDeclared`.
  - WS-05 tech proof events and the §7 batch-stability rows.
  - WS-06 `WarDeclared`, `CasusFoederis` with its honored flag, `NuclearUse` (§7.2 units).
  - WS-07 §7 combat invariants.
  - WS-08b launch events (P-08b-V1).
  - WS-11 `NuclearTest` and `tested` (§4.11.3), and the unit count per HF polity.
- WS-08a: the `date_1955` scenario and its `AiHigh(3)` twin (`date_1955_ai3`, P-08a-A1), plus canon §6 hooks (P-10-W1).

**Provided.**
- `content/gates/g1.ron`, `content/gates/g2.ron`: the gate plans (§6), read by `orchestra gate`.
- `ci/nightly` (script): runs the nightly lane in the order in §4.3, writes one JSON per batch and a summary with wall times, and exits non-zero on any gate-band or invariant fail.
- The CI smoke job list (§4.2), added to the WS-02 CI workflow.
- Verdicts: the gate JSON (per band: statistic, range, value, pass, and the seed base) and a POAM row per failed band, with the owner named.

## 4. Model

### 4.1 Per-tick cost assumed [D]

The runtime basis is the WS-02 §5 stage budget at 6 HF: **100 ms/tick** (the SYS-008 ceiling, release build, reference machine). It is split into a part that scales with the HF count and a fixed part:

| Stage (WS-02 §5) | Budget at 6 HF (ms) | Per HF [D] | Fixed [D] |
|---|---|---|---|
| WS-03 R2–R4 | 20 | 3 (P-03-R3) | 2 |
| WS-04 R5 | 10 | 1.5 | 1 |
| WS-05 R3 | 15 | 2 | 3 |
| D2 AI + R6 diplomacy (WS-06) | 20 | 2.5 | 5 |
| WS-11 R5b/R6b | 5 | 0.67 | 1 |
| I1/I2/R7 | 5 | 0.5 | 2 |
| WS-07, WS-08b/c, pipeline, margin | 25 | — | 25 |
| **Total** | **100** | **10.2** | **39** |

| Configuration | Live set | HF | Cost per tick (ms) |
|---|---|---|---|
| G2, nightly after M6 | everything | 6 (player + 5) | **100** (ceiling) |
| Same at `ai_high` 3 | everything | 4 | 80 |
| G1, nightly M5→M6 | triad (WS-03, 04, 05; D2 triad policies), `dip`/`force`/`cbt`/`spc` stubbed | 4 (player + 3) | **55** |
| Spec batches | per owner (WS-03 1.3–6.3 s per polity-run; WS-04 ≈ 1 ms per HF polity-tick, ceiling 10) | 1 | owner's figure |

**P-10-R2 cost increase.** Going from 4 HF (`ai_high` 3 + player) to 6 HF (player + 5) adds about 20 ms/tick at the ceiling, which is **+26%** (80 → 100 ms). A G2 nightly run goes from 5.6 h to 7.0 h serial, or from 56 to 70 min on 8 cores. The macro polities' share is < 1 ms (ECO-120) and does not change.

**Parallel efficiency** on the reference machine: 8 runs at once on 8 cores at 0.75 efficiency [D] (laptop all-core clocks; SMT not counted). That is ≈ 6 core-equivalents. Memory per run is ≈ (12 + 1) × ≤ 10 MB ring + ≤ 8 MB `Recorder` ≈ 140 MB, so ≈ 1.1 GB for 8 runs (WS-02 §5), well inside 16 GB. CI runners are taken as 2× slower than the reference machine per core (WS-02 ARC-090: CI threshold 10 ms vs. 5 ms) and 4 vCPU [R].

These figures are planning values. The M5 and M6 entry benches replace them (VV-004).

### 4.2 Batch budget (P-10-R1, P-10-E1, P-10-G1, P-10-D1)

| Batch | Owner rows | Live set | N | Runtime [D] | Lane |
|---|---|---|---|---|---|
| WS-03 baseline | §6.1, archetypes A–D | economy alone (WS-03 §6.0) | 4,000 polity-runs | 1.4–7 h serial; **14–70 min** | nightly |
| WS-03 failure modes | §6.2 | economy alone; S04/S09/S16 as 3-HF worlds | ≈ 2,600 polity-runs | 0.9–4.6 h serial; **9–46 min** | nightly |
| WS-04 S1 bands | GOV-057, 058 | `gov`; stubs | 6,600 × 1,260 | 2.3 h serial; **23 min** (ceiling: 3.9 h) | nightly |
| WS-04 macro, elections, reform, S12–S16 | GOV-092, 044, 076/078, 108 | `gov` (+ `econ_m2a` for S12–S16) | WS-04 §7.2 | ≈ 45 min serial; **8 min** | nightly |
| WS-05 batch stability | WS-05 §7 | triad, then everything | 800 (G1), 1,200 (G2) HF polity-runs | in the gate batch | nightly (P-05-V1) |
| WS-06 G2 bands | §7.2 | everything | the G2 batch | in the gate batch | nightly |
| WS-07 combat invariants | §7 | everything | the G2 batch | in the gate batch | nightly (P-07-V1) |
| WS-11 unit count | §7 | everything | 1,200 HF polity-runs in G2 | in the gate batch | nightly (P-11-V1) |
| WS-08c rent rows | §7.2 | WS-03's archetype D rows | in WS-03 | — | nightly |
| **G1** | §4.4 | triad (D-V3) | 200 world-runs × 1,260 = 800 HF + ≈ 10,200 macro polity-runs | 3.9 h serial; **39 min** | nightly, M5 → M6 |
| **G2** | §4.5 | everything, Core content | 200 world-runs × 1,260 = 1,200 HF + ≈ 9,800 macro polity-runs (≈ 11,000, WS-06) | 7.0 h serial; **70 min** | nightly, after M6 |
| CI: WS-03 smoke | finiteness, 0 `ClampHit`, ECO-133 hash | economy alone | 32 polity-runs | 1–3.5 min, one core | every PR |
| CI: WS-04 smoke | GOV-057/058/092 invariants | `gov`; stubs | 88 × 240 | ≈ 21 s | every PR |
| CI: integrated smoke | no non-finite values, no panic, DIP-007 rejection rate, relations health, DIP-090 determinism, ARC-060 hash | everything built so far (triad + stubs until M6) at `date_1955_ai3`, 4 HF | 8 world-runs × 240 ticks | ≈ 5 min serial on CI (≈ 3 min before M6); ≈ 1.5 min on 4 vCPU | every PR |

Runtimes in bold are wall time on the reference machine at ≈ 6 core-equivalents (§4.1). WS-03's per-polity-run range is its own (WS-03 §6.0). Batches that are "in the gate batch" add reducers, not runs.

**CI total:** ≈ 6–9 min serial, ≈ 3 min wall on 4 vCPU. Budget ≤ 10 min wall (VV-002).

### 4.3 Nightly schedule (one night) [D]

The night window is 8 h. The runner budget is **6 h**, leaving 2 h margin for thermal throttling and the night's rebuild. Before M6 the gate batch is G1. After M6 it is G2, which re-measures G1's bands, so G1 stops. The gate batch runs first, so a long night cuts spec batches, never the gate.

| Lane period | Order | Wall time, normal night | Gate-decision night (second held-out base) |
|---|---|---|---|
| until M5 | WS-03, WS-04 batches as they land | 0.9–2.5 h | — |
| M5 → M6 | G1 (rolling base), WS-03, WS-04 | 93–186 min (1.6–3.1 h) | + 39 min → **2.2–3.7 h** |
| after M6 | G2 (rolling base), WS-03, WS-04 | 124–217 min (2.1–3.6 h) | + 70 min → **3.2–4.8 h** |

Everything fits one night at the planning costs. If a measured night exceeds 6 h, the runner rotates: the gate batch runs every night, and each spec batch runs at least every other night. VV-004 restates the table when that happens.

### 4.4 Gate G1 (after M5; M5g)

**Scenario.** `date_1955_ai3` (DATE, 1955-01 to 2060-12): `AiHigh(3)`, player `polity.atlantica` all-Auto, so the HF set is Atlantica, Donovia, Ariana and Olvana (`default_high` order, D-17a). The triad is live: WS-03, WS-04, WS-05, with their D2 policies. WS-06, WS-07, WS-08b and WS-11 are stubbed as each owner's stub states (WS-03 §6.0 stub list). Trade is live. N = 200 world-runs × 1,260 ticks per seed base, at held-out bases G1-A and G1-B (D-V8). The verdict needs both to pass.

| Band | Statistic | Range | Anchor | Owner of metric |
|---|---|---|---|---|
| G1-01 Growth | real GDP per capita growth, 1955–2060 mean, per HF polity-run | ≥ 90% of polity-runs in [0.5%, 4.5%]/yr; world (all polities, GDP-weighted) 1955–2000 median over runs in [1.5%, 4.0%]/yr | [R] Maddison: world per-capita growth ≈ 2.9%/yr 1950–73 and ≈ 1.5% after; WS-03 §6.1 (95% relaxed to 90% for coupling [D]) | WS-03 |
| G1-02 No runaway (R-2) | HF polity-runs with debt/GDP > 250% for > 24 consecutive months, or population ×(2060/1955) outside WS-03 §6.1's archetype range | ≤ 2% of HF polity-runs | [D]; WS-03 §6.1 debt and population rows | WS-03 |
| G1-03 Debt-crisis frequency | `eco.fiscal_crisis` onsets per HF polity-year, pooled | [0.3%, 3%]; share of HF polity-runs with ≥ 1 crisis in [10%, 80%] | 74 sovereign debt crises in 1970–2017 [V: Laeven & Valencia 2018]; over ≈ 150–190 countries [R] ≈ 0.8–1.0% per country-year | WS-03 |
| G1-04 Coup attempts by regime | attempts per polity-year by preset group at the time, HF and macro pooled (WS-04 §7.2) | democracies < 0.45%; single/hegemonic party 0.25–4.5%; other autocracies 0.5–7.5%; junta 2–18% | WS-04 §7.2 bands widened by D-V9 | WS-04 |
| G1-05 Revolutions by regime | as G1-04 | democracies < 0.15%; party 0.05–0.75%; other autocracies 0.1–1.5%; junta 0.15–2.25% | as G1-04 | WS-04 |
| G1-06 World coup rate | attempts per polity-year, all polities, 1955–2010 | [2%, 9%] | 457 attempts in 1950–2010 [V: Powell & Thyne via WS-04 §7.2] over ≈ 8,500 country-years [R] ≈ 5% | WS-04 |
| G1-07 Tech pace | WS-05 §7 batch-stability rows on the Core tranche | median over runs: ≥ 60% of non-dead-end techs with D ≤ 2040 proven by some polity by 2060; median proof date of funded Established techs within ±6 years of D | [D] WS-05; D dates are content, anchored per tech | WS-05 |
| G1-I Invariants | every run | 100% finite; 0 `ClampHit` (WS-03); 0 panics; per-run state hash reproducible (SYS-002) | ARC-023, R-2 | all |

**Calibration bands carried (D-V4):** WS-03 §6.1's other rows in coupled form, and WS-04's duration bands.

### 4.5 Gate G2 (after M6; M6g)

**Scenario.** `date_1955` with Core content: player `polity.atlantica` all-Auto + 5 HF AI (Donovia, Ariana, Olvana, Himaldesh, Hesperia) + macro polities. Everything is live, 1955-01 to 2060-12. N = 200 world-runs × 1,260 ticks per seed base, at held-out bases G2-A and G2-B. Both must pass. G2 re-measures G1-01 … G1-07 and G1-I at this scenario (same ranges) and adds:

| Band | Statistic | Range | Anchor | Owner of metric |
|---|---|---|---|---|
| G2-10 War frequency | interstate war onsets per world-run (`WarDeclared`) | median 15–85; ≥ 95% of runs in [5, 120] | 95 COW interstate wars in 1816–2007 ≈ 0.49/yr [V: Reiter, Stam & Horowitz 2016, via WS-06 §7.2] | WS-06 |
| G2-11 Alliance reliability | casus foederis honored, per trigger, pooled | 0.60–0.90 | ≈ 0.75 [V: Leeds et al. 2000; Leeds 2003, via WS-06 §7.2] | WS-06 |
| G2-12 Decolonization timing | set D = the 8 latent colonial polities + the subject polities in HK-05, HK-10, HK-21, HK-25 (IDs in `g2.ron`, P-08a-V1); per run, the median year of `IndependenceDeclared` over D (a member never independent counts as > 2060) | median over runs in [1958, 1985]; share of D independent by 1960 ≤ 50% in ≥ 90% of runs; runs with no member independent by 1970 ≤ 10% | 17 African states independent in 1960 [V: Year of Africa]; last formal African independences 1974–1990 [V: Postcolonial Africa]; canon windows 1956–2005 | WS-04 (mechanism), WS-08a (set) |
| G2-13 First satellite | year of the first launch that puts a spacecraft payload in orbit, any polity (P-08b-V1) | median over runs in [1956, 1966]; ≥ 90% of runs by 1975 | Sputnik 1, 1957-10-04 [V: Britannica]; canon HK-06 1957–1962 | WS-08b, WS-05 |
| G2-14 Heavy lift (Core surrogate for the first crewed landing, D-V7) | year of the first launch of a `hull.lv.heavy` vehicle, any polity | median over runs in [1962, 1982]; ≥ 80% of runs by 1995 | Apollo 11 landing 1969-07-20 [V: Britannica]; Saturn V first flight 1967 [R] | WS-08b, WS-05 |
| G2-15 Nuclear club | polities with `tested` = true at 1975-01 (3 at start: Atlantica, Donovia, Hesperia) | median over runs in [4, 7]; P(still 3) ≤ 15%; P(≥ 10) ≤ 5% | 6 states had tested by 1974 (US 1945, USSR 1949, UK 1952, France 1960, China 1964, India 1974) [V: Arms Control Association]; canon HK-08, HK-22, HK-26 | WS-11, WS-05 |
| G2-16 Nuclear use (R-2) | runs with any `NuclearUse`; with countervalue | ≤ 10%; ≤ 2% | [D] WS-06 §7.2 | WS-06 |
| G2-17 Relations health (R-2) | share of pairs with \|aff\| > 0.95, every decade; non-finite affinity | < 10%; none | WS-06 §7.2 | WS-06 |
| G2-I Invariants | every run | G1-I; WS-07 §7 combat check (no negative stock; Σ ds ≤ s per unit and tick; finite engagement records; control changes only in land regions) over runs with ≥ 1 war; ≤ 400 tracked units per HF polity (R-6) | WS-07 §7, WS-11 §7 | WS-07, WS-11 |

**Calibration bands carried (D-V4):** WS-06 §7.2 crises per war, nuclear-armed dyads, democratic dyads, imposed regime changes, annexations, active Defense treaties, war duration; WS-04 duration bands; WS-03 §6.1 other rows; WS-05 dead-end spending share. **Diagnostics:** canon `freq` hooks HK-09, HK-11, HK-13, HK-15, each reported as the share of runs where the event happens inside its canon window, with no pass or fail.

### 4.6 What a fail blocks

| Fail | Blocks | Who acts |
|---|---|---|
| CI smoke invariant | the PR's merge | the PR's session |
| Nightly spec batch or calibration band | nothing; a POAM row for the owner, opened by the next WS-10 review | owner |
| G1 gate band or G1-I, at either held-out base | **M5g stays ☐, so no M6 code increment merges** (milestone order, ConOps §10). M5 bug fixes and tuning continue. | metric owner(s) diagnose with `explain`; tuning inside spec ranges is a text change; a model change is a spec revision |
| G2 gate band or G2-I | **M6g stays ☐, so M7 does not start** | as G1 |
| A band that is wrong rather than missed | nothing until a WS-10 revision (Sean approves) widens or re-anchors it with a stated reason. A band is never edited to fit a result in the same PR that reports the result. | WS-10, Sean |

### 4.7 Statistics

N = 200 world-runs puts the standard error of a share at ≤ 3.5 pp and of a median at ≈ 1.25σ/√200 ≈ 0.09σ (WS-03 §6.0's arithmetic). For pooled polity-year rates the counts are large: G1-04 has ≈ 200 × 55 × 105 ≈ 1.2 M polity-years in total. A thin preset group (for example juntas in a quiet run set) with < 300 polity-years at a base is reported as **insufficient**, not as a fail. Two consecutive insufficient gate attempts make it a calibration finding for WS-04. Ranges are inclusive. The gate compares the point estimate with the range. Requiring a pass at both held-out bases is the guard against a borderline pass (D-V8).

## 5. Requirements

| ID | Requirement | Acceptance criterion (testable) | Trace | Tier |
|---|---|---|---|---|
| VV-001 | Every batch in §4.2 SHALL run in its stated lane with its stated N and live set. | `ci/nightly --dry-run` lists each §4.2 nightly batch with scenario, N, ticks and live set exactly as in §4.2; the CI workflow lists the three smoke jobs; a diff against §4.2 is empty. | SYS-003, D-9, R-9 | Core |
| VV-002 | The nightly lane SHALL finish within 6 h on the reference machine, and CI smoke within 10 min wall. | `ci/nightly` writes per-batch and total wall times; three consecutive nights after each lane change (M5, M6) total ≤ 6 h; the CI smoke step's logged time ≤ 10 min on 5 consecutive PRs. Overruns trigger the §4.3 rotation and VV-004. | R-9, D-9 | Core |
| VV-003 | Gate output SHALL be deterministic in the seed base and independent of the thread count. | `orchestra gate` on `g1.ron` with `--runs 8 --ticks 120` gives byte-identical JSON with `--threads 1` and `--threads 4`, and again on a rerun; changing the base changes the per-run statistics. | SYS-002, ARC-071 | Core |
| VV-004 | At M5 entry and M6 entry, the per-tick costs in §4.1 SHALL be re-measured and §4.1–4.3 restated if off by > 25%. | `orchestra bench` on `date_1955_ai3` (G1 live set) and `date_1955` (6 HF): if a median differs from §4.1 by > 25%, a WS-10 text revision updates §4.1–4.3 before the gate's first held-out run; the POAM logs the measured values. | SYS-008, R-9 | Core |
| VV-010 | G1 SHALL run `date_1955_ai3` with player `polity.atlantica` all-Auto, the triad live and the rest stubbed, 200 world-runs × 1,260 ticks at held-out bases G1-A and G1-B. | `g1.ron` names that scenario, player, live set, N, ticks and both bases; the gate JSON reports 800 HF polity-runs per base. | SYS-010, D-16, D-17a | Core |
| VV-011 | G1 SHALL pass when every G1 band (G1-01 … G1-07, G1-I) holds at both held-out bases. | The gate JSON shows pass for every band at G1-A and G1-B; any fail or a missing statistic gives exit code 1. | SYS-010 | Core |
| VV-012 | M5g SHALL be marked done only after a VV-011 pass. No M6 code increment merges before that. | The POAM M5g row cites the passing gate JSON (commit, bases); the WS-10 PR review (`prompts/WS-10.md`) rejects an M6 increment while M5g is ☐. | SYS-010, R-7 | Core |
| VV-020 | G2 SHALL run `date_1955` on Core content with player `polity.atlantica` all-Auto + 5 HF AI + macro polities, everything live, 200 world-runs × 1,260 ticks at held-out bases G2-A and G2-B. | `g2.ron` names that scenario, player, N, ticks and bases; the gate JSON reports 1,200 HF polity-runs per base. | SYS-010, D-17a | Core |
| VV-021 | G2 SHALL pass when G1-01 … G1-07 and G2-10 … G2-17 hold at both held-out bases. | Gate JSON per band and base; exit code 1 on any fail. G2-14 measures the heavy-lift surrogate (D-V7, pending P-CON-V1). | SYS-010 | Core |
| VV-022 | Every G2 run SHALL satisfy the G2-I invariants. | The gate JSON counts violations per invariant; any non-zero count fails the gate and names the first run, tick and entity. | R-2, R-6, WS-07 §7, WS-11 §7 | Core |
| VV-023 | G1 and G2 SHALL report the §4.4/§4.5 calibration bands and diagnostics without gating on them. | They appear in the gate JSON under `calibration` and `diagnostic`, with pass flags where a range exists; the exit code ignores them. | D-V4 | Core |
| VV-024 | M6g SHALL be marked done only after a VV-021 and VV-022 pass. M7 does not start before that. | As VV-012, for M6g and M7. | SYS-010, R-7 | Core |
| VV-030 | The gate SHALL run through `orchestra gate` (P-02-V1) and exit non-zero on any gate-band or invariant fail. | A fixture plan with one band that the stub world passes and one it fails: exit code 1, both bands in the JSON with value and range; with the failing band removed, exit code 0. | SYS-003, SYS-010 | Core |
| VV-031 | Gate scenarios, N, seed bases, reducers and ranges SHALL be content (`content/gates/*.ron`), not code. | A CI `grep` finds no band constant in `crates/`; editing a range in `g1.ron` changes the verdict with no rebuild. | P-6, ARC-010 | Core |
| VV-032 | Every reducer `orchestra gate` offers SHALL be checked against a known distribution. | Stub metrics with known laws (Bernoulli p = 0.1 events per tick, uniform first-time): `Count`, `First`, `RatePerPolityYear`, `Share`, `Median`, `Growth` and `ValueAt` match their analytic values within 3 standard errors over 1,000 runs. | SYS-003 | Core |
| VV-040 | CI smoke SHALL run the three §4.2 smoke jobs on every PR and check invariants only. | The CI log shows the three jobs; a planted NaN in a stub metric fails the job; no band range appears in a smoke job's configuration. | D-V1, D-9 | Core |
| VV-050 | WS-07 C11 (CSIS/RAND) comparisons SHOULD be run in M2(f) and reported as Full-tier verification. | M2(f)'s report lists each C11 case with the outcome against its published range (WS-07 annex §D); no gate reads it. | P-10-C1, D-V6 | Full |
| VV-051 | Once Full content has a crewed lander, G2 SHOULD add a first-crewed-landing band. | Year of the first crewed spacecraft `Arrived` at a surface node of a body other than Earth: median over runs in [1964, 1990], ≥ 50% of runs by 2000; anchor Apollo 11, 1969 [V]. | SYS-010, D-V7, P-CON-V1 | Full |

## 6. Content/data

| File | Schema [D] | Core entries |
|---|---|---|
| `content/gates/g1.ron`, `content/gates/g2.ron` | `GatePlan { id, scenario, player: Option<PolityId>, ai_high_override: Option<u8> /* informational; the scenario carries AiHigh */, live: [Subsystem], runs: u32, ticks: u32, held_out_bases: [u64; 2], bands: [Band], calibration: [Band], diagnostics: [Diagnostic], sets: { name: [PolityId] } }` | both files |
| (in the plan) | `Band { id, statistic: Reducer, range: Range, min_count: Option<u32>, anchor: String /* tag + source, for the JSON */ }`. `Reducer` ∈ `Count { kind, filter }`, `First { kind, filter }`, `RatePerPolityYear { kind, group_by: Preset \| None, from, to }`, `Share { of: Reducer, pred }`, `Median { of }`, `Growth { var, from, to, weight: None \| Gdp }`, `ValueAt { var, date }`, `Invariant { check }`. `Range` = `{ lo: Option<f64>, hi: Option<f64>, over: Runs \| PolityRuns \| Pooled, quantile: Option<f64> }` | G1-01 … G2-17, G2-I |
| `ci/nightly` | shell script: build release, run the lane's batches in §4.3 order with `--threads 8`, write `nightly/<date>/*.json` and `summary.json` with wall times | — |

The polity sets (decolonization set D, nuclear start set) are listed by ID in `g2.ron` and reviewed by WS-08a (P-08a-V1).

## 7. Verification

- VV-003, VV-030 and VV-032 are Rust tests in `crates/cli/tests/` named `vv_0NN_*`. They run on the WS-02 test setting with stub subsystems, so they can land before M5.
- VV-001, VV-002, VV-004, VV-012 and VV-024 are process checks. `prompts/WS-10.md` reviews them at each milestone PR, and the POAM records the evidence.
- The first G1 attempt is a **dry gate** on the rolling base. Its misses are triaged as tuning (owner), model (spec revision) or band (WS-10 revision, §4.6) before the held-out bases run. The same applies to G2.

## 8. Proposals

### 8.1 Inbound (answered in v0.1)

| ID | From | Answer |
|---|---|---|
| P-10-R1 | WS-01 (D-6, D-9, D-16) | **Accepted: this spec.** Budget §4.1–4.3; G1 §4.4; G2 §4.5; N, seeds, runtime, CLI (P-02-V1) and what a fail blocks (§4.6). Closes ConOps OQ-9 (P-CON-V1) |
| P-10-E1 | WS-03 §6.0 (v0.8) | **Accepted into the budget (§4.2).** CI smoke 32 polity-runs; nightly 4,000 + ≈ 2,600 polity-runs, live set "economy alone". Runtime restated at 0.75 parallel efficiency: 14–70 and 9–46 min. Closes #169 |
| P-10-G1 | WS-04 §7.2 (v0.6) | **Accepted.** The batch table is in §4.2. The per-preset coup and revolution bands are the source of G1-04/G1-05, widened per D-V9 for coupled runs; duration bands are calibration (D-V4). Insufficient-count rule §4.7 |
| P-10-D1 | WS-06 §7.2 (v0.3, amended v0.4) | **Accepted.** G2 nightly 200 world-runs × 1,260 ticks, player all-Auto + 5 HF + macro (≈ 11,000 polity-runs); CI smoke 8 × 240 at `ai_high` 3; WS-06's units per band. War onsets, casus foederis, nuclear use and relations health are gate bands (G2-10, 11, 16, 17); the other rows are calibration (D-V4; text in WS-06: P-06-V1) |
| P-10-W1 | WS-08a canon §6 (v0.5) | **Accepted.** The three `band` aggregates become G2-12 (decolonization timing), G2-15 (nuclear club) and G2-13 (first satellite), with widths set here. The four `freq` hooks are diagnostics. Polity IDs per set: P-08a-V1 |
| P-10-C1 | WS-07 §8.1 (v1.1) | **Accepted as recommended.** C11 is Full-tier verification (VV-050, D-V6); the WS-07 §7 batch check is a G2 invariant (G2-I, VV-022), run on G2's AI-only runs, not on scripted wars (P-07-V1) |
| P-10-R2 | WS-01 (D-17a) | **Accepted.** Nightly G2 and the post-M6 budget at player + 5 (6 HF); G1, CI smoke and fixtures at `ai_high` 3. Cost increase: +20 ms/tick at the ceiling (+26%, 80 → 100 ms); G2 nightly 56 → 70 min (§4.1) |
| S9 / #170, #293 | WS-01 | **Decided: no.** G2 needs no countervalue end condition (D-V5); the Full run end stays Full |

### 8.2 Outbound

| ID | To | Change | Why |
|---|---|---|---|
| P-02-V1 | WS-02 §3.9, ARC-071 | New CLI command `gate --plan <file> [--base <u64> \| --held-out] [--runs N] [--ticks n] [--threads t] --out <file.json>`, in the `cli` crate only (sim-core unchanged). It runs the plan's scenario like `batch` and, after each tick, feeds that tick's events and world notifications (all audiences, not the player filter of `Recorder`) and the plan's listed vars into run-level reducers (§6 `Reducer`). It then evaluates the bands and writes the JSON (per band: value, range, pass, base). Exit code 1 on a gate-band or invariant fail, 0 otherwise. Output byte-identical for any `--threads` (ARC-071's rule). `batch` stays as is. Core | VV-003, VV-030, VV-032 |
| P-CON-V1 | ConOps §9 SYS-010, §11 OQ-9 | (a) SYS-010 G2 list: "first-satellite and first-crewed-landing dates" becomes "first-satellite and first heavy-launch dates (the first-crewed-landing date once Full content has a crewed lander)". (b) Close OQ-9 with "WS-10 v0.1 §4". **Sean decides (a)**; the alternative is OQ-V2 | D-V7 |
| P-05-V1 | WS-05 §7 | Text: the batch-stability check runs in the gate batches, 800 HF polity-runs in G1 (triad live) and 1,200 in G2 (everything live), replacing "e.g. 100 worlds × 6 … or 200 × 3"; its two rows are G1-07 | §4.2, §4.4 |
| P-06-V1 | WS-06 §7.2 | Text: "Every band below is a G2 band" becomes "WS-10 §4.5 uses war onsets, casus foederis honored, NuclearUse and relations health as G2 gate bands; the other rows are G2 calibration bands (WS-10 D-V4)" | D-V4 |
| P-07-V1 | WS-07 §7 | Text: the batch-stability bullet runs on the G2 AI-only world-runs (200 per base), counting the runs with ≥ 1 war, in place of "200 1955–2060 runs with scripted wars" | P-10-C1, §4.5 G2-I |
| P-08a-V1 | WS-08a (canon §6, `settings/date/`) | Confirm the polity IDs for G2's sets: decolonization set D (the 8 latent colonial polities of D11 and the subject polities named in HK-05, HK-10, HK-21, HK-25) and the nuclear start set (Atlantica, Donovia, Hesperia); note in canon §6 that WS-10 v0.1 §4.5 sets the widths | G2-12, G2-15 |
| P-08b-V1 | WS-08b §3.3, §4.9.1–4.9.2 | Text and shape: state the launch event's fields, `{ polity, site, vehicle: Option<DesignId>, payload: Spacecraft(UnitId) \| Cargo, ok: bool }`, so a reducer can find the first successful launch of a spacecraft payload (first satellite) and the first launch of a `hull.lv.heavy` vehicle | G2-13, G2-14 |
| P-11-V1 | WS-11 §7 | Text: "1,000 AI runs" becomes "≥ 1,000 HF polity-runs, measured in the G2 batch (1,200 per base)" | §4.2, G2-I |

## 9. Open questions

| ID | Question | Default until decided |
|---|---|---|
| OQ-V1 | *(Sean 2026-12-09: Core playable = Atlantica, Donovia; v0.2 alternates the player, pending WS-01 #350.)* Should the gate rotate the player polity across `default_high` by run index instead of fixing Atlantica? | Fixed `polity.atlantica`. Rotation changes the HF set between runs and mixes two effects in one band |
| OQ-V2 | *(Sean 2026-12-09: alternative chosen, crewed lander, stations and bases in Core, pending WS-01 #350.)* Instead of the heavy-lift surrogate (D-V7), add a crewed spacecraft hull, `cap.lander` and an AI prestige goal to Core content so G2 can measure the crewed landing itself? | No (surrogate, P-CON-V1). Adding them costs WS-05 content, WS-08b crewed missions and a WS-06/WS-08b AI goal before M6 |
| OQ-V3 | Night window and runner budget (8 h, 6 h) | As stated. Sean can change them; §4.3 shows the headroom |

## 10. Sources

- Sovereign debt crises: [Laeven & Valencia 2018, *Systemic Banking Crises Revisited*, IMF WP/18/206](https://www.imf.org/en/publications/wp/issues/2018/09/14/systemic-banking-crises-revisited-46232) (151 banking, 236 currency, 74 sovereign crises, 1970–2017).
- First satellite and first crewed landing: [Britannica, Space exploration: major milestones](https://www.britannica.com/topic/space-exploration/Major-milestones).
- First nuclear tests by state: [Arms Control Association, The Nuclear Testing Tally](https://www.armscontrol.org/factsheets/nuclear-testing-tally).
- Decolonization: [Wikipedia, Year of Africa](https://en.wikipedia.org/wiki/Year_of_Africa); [Wikipedia, Postcolonial Africa](https://en.wikipedia.org/wiki/Postcolonial_Africa).
- Via owner specs (sources there): coups (Powell & Thyne, WS-04 §7.2), wars (Reiter, Stam & Horowitz 2016, WS-06 §10), alliance reliability (Leeds et al. 2000, Leeds 2003, WS-06 §10).
- [R] not checked here: Maddison growth rates; country-year denominators; Saturn V first flight 1967; CI runner size.
