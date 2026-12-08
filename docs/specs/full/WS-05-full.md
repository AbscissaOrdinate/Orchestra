# WS-05 Full annex — R&D, craft design, defense industry and market
Owner: WS-05 · Main file: `docs/specs/WS-05-rnd.md` (Approved v0.4.2 → v0.5) · Last updated: 2026-11-30

Full-tier behavior and reference text moved out of the main file (D-14, `docs/specs/README.md` § Tiering). The main file keeps every requirement row, §1, §3 interfaces in full shape and the Core model. Section numbers here match the main file. This annex is excluded from the Project sync; Claude Code sessions porting Full behavior read it.

## A. Change history (v0.2–v0.7, moved verbatim)

**v0.7 (P-05-R2, 2026-12-04; POAM #330; Core row count changed, so re-approval).** Applies the owner's capability-requirements proposal (`docs/design/P-05-R2-capability-requirements.md`, committed here; owner decisions: no component requirements in Core, competition in Core, the derived stats, requirements as the default design path).
- **New §4.13:** capability requirements (threshold/objective, KPP/KSA, ≤ 8 parameters, mandatory sustainment and cost parameters), staff drafts, contractor competition with bids, priced trades, at-risk notices, requirement changes, verification and waivers. Requirements are the default design path; `StartDesign` with a hand draft stays as sole source.
- **Elsewhere:** six derived stats (§4.6.3 item 7); design-margin and know-how terms in u (§4.5.3); APUC and PAUC (§4.7.5); contractor draws (§4.8.5); hull options with `opt.naval` (§4.6.7); orders, types, pure functions and five `rnd.*` kinds (§3.2, §3.3, §3.10, §3.11); AI rule pending P-06-R5 (§3.5).
- **Trimmed to Full (P-05-R2 §14 order, first item):** multiyear commitments and their liability (annex §Q, RND-127). APUC and PAUC stay Core. Philosophy draws and the margin term stay Core: they are cheap and carry B10 V1(b) and the "just fits" lesson.
- **§18 questions answered (§9, OQ-R7–R11):** IB reads the start-state GDP at worldgen (no P-03 row); one global speed unit, km/h; revisions re-verify by default; rivals aff < 0 with fallback to all; bid cap 3 kept.
- **Fix on applying:** RND-115 tests the pre-clamp competence draw (the 1.5 clamp biases the post-clamp IB shift by ≈ 0.003 [V: computed]).
- **Tiering:** Core 82 → 99 (+17: RND-110–126), Full 10 → 11 (RND-127). 110 rows.

**v0.6 (response revision, 2026-12-02; POAM #200; Core content changed, so a light re-approval).**
- **Core tranche (P-05-K1, P-08b-T1):** new line `civ.offshore` (2 generations: `cap.offshore`, then `cap.arctic`); `sen.eoir` grants `cap.observatory.1` (g1) and `cap.orbital_spectrometry` (g2) and carries the new `comp.sat.survey_sensor`; `spc.reentry.g2` grants `cap.aerocapture` (WS-08b WLD-067). Now 47 lines, 6 singletons, 125 nodes, 45 components (§6.3). `cap.lander` and `cap.observatory.2/3` stay Full.
- **AI triage (P-05-D2, S-12):** θ_kill 0.30, always pause on `Penalty`, start at m_sci ≥ 0.67, in `ai.ron` (§3.5, RND-108). Closes the WS-05 part of #141.
- **Sean S7 (#193):** S-11, a science gate hint is conclusive viability evidence (§4.4, RND-026); S-13, paused and `Blocked` projects hold no slot (§4.5.1, RND-030).
- **Text and shape:** `believed_stats_band` (P-05-U1, §3.10, RND-055); contractor register is Full (P-05-U2, annex §F); WS-08c citations (P-05-S1, §3.7); Core = player + 5 HF AI (P-05-R1, D-17a). Tiering unchanged: Core 82 · Full 10.

**v0.5 (owner revision, 2026-11-30; POAM #125; re-approved 2026-12-02, #145).**
- **Tiering (P-11, D-13, D-14).** Every row has a Tier. Full: contract types beyond `Arsenal`/`CostPlus`/`FixedPrice`, contractor capital beyond fixed-price outcomes and fees, distress and bailout (new RND-046), competence evolution, private ventures, reverse engineering, `SciBoost`, niche craft, second-hand sales (new RND-096), shipyard capacity (new RND-072); each keeps its interface shape with a Core default (§3.2). RND-066 merged into RND-065. `Arsenal` stays Core: cost-plus at zero fee for state bureaus, emitted by the WS-06 AI rule, no extra code path.
- **Core content tranche (OQ-8, D-17)** by ID in §6.3: 123 of 339 nodes; POAM #35 authors only it.
- **Annex** `docs/specs/full/WS-05-full.md`: Full behavior, Full-row criteria, §0 and §2.1, calibration evidence, full content lists, change history, closed §8/§9 text.
- **Inbound applied** (§8): P-05-C2, P-05c–g, P-05-D1, P-05-A1; P-05a/b marked applied. **#93** answered (§3.7); **#120** noted (§6.2). Notifications mapped to `rnd.*` kinds (§3.11, RND-107); AI policy hosted (§3.5, RND-108).
- Not here: M2(b) tuned values and S-11–S-13 (POAM #34). Batch sizes in polity-runs (D-9); Core high-fidelity polities: player + 3 AI (D-17; player + 5 from v0.6, D-17a).


**v0.4.2 (WS-07 P-05-C1, 2026-11-29):** `TargetClass` is a WS-07 content index (`TargetClassIdx`, `content/core/combat/target_classes.ron`) carrying a code-level medium; every hull names one, rotary hulls `rotary` and the ground-effect hull `ground_effect` (§3.6, §6.3, RND-106). P-07a is closed by WS-07 v1.0. Structure and interfaces are frozen for approval; tuned §4 values follow in v1.x once M2(b) is done (POAM #34).

**v0.4.1 (owner review of v0.4, 2026-11-28):** §4.2.8 states what basis science observes; §4.2.9 notes that basis members show Fringe at discovery; RND-028's proof clause is pinned to its fixture state. From M2(b) on tranche-1 content: RND-004's Longshot share clauses use 3 SE, and RND-012 checks basis members with world-clustered SE on ≥ 2,000 worlds. Arithmetic checked: hard 31.0, soft 64.1, ratio 2.07; label thresholds are the stated midpoints [V: computed].

**v0.4 changes (tech-tree expansion, Sean 2026-11-28; for review; built on v0.3):**
- **Rotary-wing is its own craft domain** (8 craft domains, 57 hull classes): scout, utility/transport, ASW and attack helicopters replace the single helicopter hull. A `lift` slot on air and rotary hulls takes wing, rotor, tiltrotor, tailsitter and lift-fan components. A ground-effect craft joins the air domain with a `sea_only` flag (§4.6.1, §4.6.6, §6.3).
- **Longshot class** for physics long shots (≈ 7% work, heavier gating) (§4.1.2–4.1.3).
- **Physics bases:** lines built on one uncertain physical premise share one hidden switch. Science on the premise and any member's success move every member's odds through an exact factored update (§4.1.5, §4.2.8).
- **Per-generation gating schedules:** early generations can work but be impractical, later ones mature (VTOL in 1957 vs. 1985), without touching the line's hard-dead correlation. The maturity label players see comes from current belief, so it drifts as evidence accrues (§4.1.3, §4.2.9).
- **`SciBoost`** for science infrastructure such as colliders: it buys information, not engineering (§4.3).
- **Tranche-1 content, +39 nodes (339 total):** niche craft, speculative computing and materials, long shots, a skyhook, a collider. Tranche 2 (≈ 75 nodes) is listed for after M2(b) (§6.3).
- **Believability rules in content validation:** capability tags on every prerequisite, gate candidate and Boost edge; a `precedent` per line; date, Longshot and niche-dominance checks; a gate report for audits (§6.4).
- New RND-009, 027, 028, 029, 060, 061, 062; RND-004, 006, 050 amended; OQ-R6 opened and closed (soft/hard band 2–3). Edits P-02c, P-07a, P-08c, P-11b proposed (§8). §4.2.8 is consistent with v0.3's S-2 counts rule and S-3 gate evidence.

**v0.3 changes (M2(b) part 1 findings S-1–S-8, approved by Sean 2026-11-28; WS-10 review of PR #32):**
- **Gate events are viability evidence** (S-3): a `Blocked` or `FeasibilityFinding` can only occur for a tech that works, so it proves viability (§0, §4.4, RND-023).
- **Cross-generation inference is exact** (S-2): a generation's viability prior comes from its line's counts of proven and dead generations; the LR 3 / 1/3 heuristic is gone (§4.2.5, RND-016).
- **`estimate()` uses a committed Sobol point set** (S-1, §4.5.7, RND-038); repeatable gains are clipped at 2× and the bound restated (S-4, §4.1.4, RND-008); edge count criterion uses valid pairs (S-5, RND-005); the dead-end recognition criterion is a stated design intent with margin (S-6, RND-013); phase variance shares tuned to (0.5, 0.30, 0.20) (S-7, §4.5.4); growth fit cited to `scenarios.b3_growth` (S-8, §4.5.3).
- **Repeatable subject is level-bound** (WS-10 F1): observations are computed for the receiver's bound level and the subject resets in I1 (§4.1.4, RND-105).

**v0.2.1 (WS-10 interface review, 2026-11-28):** repeatable levels are a counter on their line, not `TechIdx` entities, with zero-padded IDs and one belief subject per line in a separate range (§4.1.4, P-02b, RND-105); singleton `Tech` schema added (§6.2). The S-1–S-8 findings from M2(b) are not applied here; they wait on POAM #39.

**v0.2 changes (Sean's review of v0.1, 2026-11-27):**
- **Soft dead ends outnumber hard ones** (≈ 52 vs. ≈ 21 per world): a soft dead end works physically but is gated by hidden enablers, either blocking (`Requires`) or making it achievable at a steep cost and performance penalty (`Penalty`) (§4.1.2–4.1.3, §4.4).
- **Repeatable techs:** ≈ 12 incremental lines with up to 30 levels each and decaying gains, on top of the 300-node baseline (§4.1.4).
- **GAO anchors take priority over ACAT** in the growth fit; OQ-R1–R5 are closed (§9).
- **`M_s` is bounded and zero-sum** across high-fidelity polities, so no feedback spiral is possible (§4.9).
- **Macro polities** run domain levels only and mostly buy or license their equipment (§4.8.8).
- **Contracting** now has five contract types with risk trade-offs (§4.8.5). Contractors also get a capital memo account and stochastic private-venture innovation (§4.8.6), and an `auto_design` function (§3.10).
- **Seller offers**, including military-aid grants (§4.8.2).

## B. §2.1 Options and trade-offs (condensed, moved verbatim)

**D1 — Granularity.**

| Option | For | Against |
|---|---|---|
| ~100 nodes, coarse (Civilization-like) | Cheap to author; fast | One node per decade per domain: too few decisions; dead ends become catastrophic, not interesting |
| **~300 nodes in lines and generations** | Matches the WS-02 ARC-090 bench (300 techs) and ADR-0008's ~1,000 subjects per polity; about 3 nodes per domain per decade, so roughly one decision per domain every few years; authoring is ~75 line templates, not 300 entries (R-3) | Generations inside a line look alike unless the procedural steps vary; mitigated by sampled truth |
| ~800+ nodes (one per component variant, HOI4/Stellaris-like) | Fine-grained | Authoring and balancing beyond a 10 h/week budget; belief memory ×3; the UI turns into a list |

**D2 — Beliefs.** A simple σ decay (σ ← σ(1 − k·effort), mean drifts to truth) is cheaper but deterministic: the mean can't be wrong, so there is nothing to learn and no surprise. It is also a second mechanic, against P-2. Exact Bayesian updates with ADR-0008 mixtures keep one mechanic, are calibrated by construction when truth is drawn from the prior, and support bimodal "works or dead end" beliefs. The cost is observation volume, which pooling solves: n Gaussian observations of the same subject combine exactly into one with summed precision [V: standard conjugate result], so emitting at most one observation per subject per quarter loses nothing.

**D3 — Dead ends.**

| Option | For | Against |
|---|---|---|
| Independent Bernoulli per tech | Simplest | Every generation is a fresh coin; no "this whole approach is a lemon" worlds |
| Line-level Beta for hard failure only | Lines are correlated; legible class priors | Real dead ends are mostly "not yet feasible" (jet engines waited on alloys, laser weapons on solid-state power), not "impossible" |
| Dead ends only through hidden enablers | No hard failure | Never "it just doesn't work"; muddles the lesson |
| **Both: line-level Beta for hard failure, plus per-generation soft gates by class (chosen, Sean 2026-11-27)** | Soft outnumber hard ≈ 2.5:1; "possible but premature" becomes a decision (wait or pay); enablers come from authored candidates, so they are plausible | More truth per tech; candidate lists to author; needs a cross-generation inference rule (§4.2.5) |

Gates deliberately do **not** fail tests. A `Requires` gate raises a distinct `Blocked` event, and a `Penalty` gate raises a `FeasibilityFinding`, each naming the field of the missing enabler. Only a tech that works can be gated, so either event **proves viability** (ln LR = ln 10⁴, as an acceptance pass): the UI reads "not a dead end; needs <field>". M2(b) showed that ignoring the events leaves techs that always work at a mean `p_works` of 0.72 (RND-012 gap 29 pp) [V: computed, `prototypes/rnd/RESULTS.md`]. The lesson is the right one: a gated tech is premature, not impossible.

**D4 — Derived stats.**

| Option | For | Against |
|---|---|---|
| Pure additive (Stellaris-like) | Trivially legible | No trade-offs: bigger is always better; no range/payload physics, which WS-08b needs (Δv, payload to LEO) |
| **Budgeted sums + 4 laws** | Real trade-offs (fuel vs. payload vs. armor); WS-08b's Tsiolkovsky needs come free; one code path for 8 domains; each law has a textbook form a reviewer can check | Laws are code, not content (acceptable: like WS-03's CES); constants per domain still need tuning |
| Per-domain engineering models | Most realistic | 7 bespoke models; illegible; out of scope |

**D5 — Pricing.** Auctions or supply-demand clearing are heavy and opaque with ~6 sellers. Fixed list prices ignore learning and capacity. Cost-plus at the seller's current marginal cost passes learning through to buyers (exports lower the seller's own costs, as in real arms markets [R]), and the utilization surcharge makes scarce capacity expensive. War Footing's ordering holds: an arms deal is cheaper per unit than a spot buy but slower [V: m1-findings §3.4].

## C. §4.3 Science infrastructure (`SciBoost`), RND-027 (Full)

Core default: `sci_boost` is parsed and stored; the multiplier is 1 until this behavior is ported.

**Science infrastructure (`SciBoost`).** A tech may carry `sci_boost: [(field, [s per generation])]`. Once it is `Proven` by a polity, that polity's information rate Δτ_k and its discovery and hint hazards (§4.4) in the field are multiplied by 1 + Σ s over its proven boost techs, capped at 2 [D]. Δm_sci is unchanged: infrastructure buys knowledge, not engineering. The multiplier is a term in the field-effort breakdown. Defaults: collider generations s = 0.15, 0.20, 0.25 on nuclear physics and 0.05 each on physics [D]; a boost tech may also `grants: [cap.collider.k]`.

## D. §4.6.6 Lift, roles and niche craft (v0.4.2 text, moved verbatim), RND-062 (Full)

Core keeps the lift slot and rotary role-slot rule (main §4.6.6). Niche components are Full content; RND-062's check runs on whatever `niche`-tagged components are loaded.

**4.6.6 Lift, roles and niche craft.** Air and rotary hulls have one `lift` slot [D]. Fixed-wing hulls take wing components (straight, swept, delta, variable sweep) and the VTOL family (vectored thrust, lift fan, tailsitter); rotary hulls take rotor, compound and tiltrotor components. Lift components act through ordinary contributions: a tailsitter sets the `no_runway` flag and costs payload and reliability; a tiltrotor beats a rotor on speed and range and loses on unit cost and O&S. Each rotary hull has ≥ 2 role slots: scout (EO/IR, datalink), utility (cargo, troops), ASW (dipping sonar, torpedo), attack (gun, ATGM, armor) (RND-060). Niche craft come out of the same trade-offs, not special rules: hydrofoil and air-cushion hull-form components on small surface hulls (speed against sea state and range), a parasite bay on bomber and transport hulls (it carries aircraft hardpoints), a supercruise engine from the SST line. Every component tagged `niche` must lose to an incumbent of its slot kind on at least one objective stat (RND-062), so niche kit wins only for some objectives. The ground-effect hull is an air-domain hull with `sea_only` (it can't operate over land) and uses `LogMassRatio` with a high L/D [D].

## E. §4.8.4 Second-hand sales, RND-096 (Full; P-05c applied v0.5)

**4.8.4 Second-hand.** WS-11 `Sell` lists units at A(N_ref) × (remaining life share) × 0.6 [D] as spot listings.

v0.5 (P-05c): a sale delivers the design to the buyer as a spot-buy `Delivery` with `age_months` = the unit's age (§3.6); WS-05 removes the listing in the same R3 and WS-11 removes the unit in R5b. The buyer's O&S for that delivery starts at age `age_months` (§4.7.4). Core default: `SellUnit` listings are rejected (no second-hand market) and `Delivery.age_months` is 0.

## F. §4.8.5 Contract types beyond cost-plus and fixed-price; contractor capital; distress (Full)

Rows RND-040 (Full part), RND-042, RND-043, RND-046, RND-086. Core keeps `Arsenal`, `CostPlus` and `FixedPrice` (main §4.8.5); the two variants below are enum shapes that Core never produces (orders naming them are rejected).

| Type | Government pays | Overrun borne by | Execution effect [D] | Eligibility and other effects | Anchor |
|---|---|---|---|---|---|
| `SpecialAccess` | actual cost + 10% fee | government | (m_G − 1) × 0.6; CV × 0.8; schedule excess × 0.5 | Competence ≥ 1.2; funding ≤ 0.3·B_slot/12 per month (a small team); classified: never published, espionage yield halved; one per contractor at a time | U-2: design approved 9 Dec 1954, first flight 1 Aug 1955, with 25 engineers and 81 people in all [V] |
| `CommercialMilestone` | fixed milestone payments = 0.5 × point estimate; the contractor co-invests the rest | contractor | base effort × 0.6, and (m_G − 1) × 0.6 | Market economy only (not `state_owned`); domains with commercial demand (launch vehicles, spacecraft, transport aircraft); contractor keeps the IP, sells to anyone its home policy allows, and the sponsor buys at unit price; if capital runs out, the project stalls and payments made are sunk | NASA's NAFCOM: Falcon 9 ≈ $4.0B the traditional way vs. a revised $1.4B (NASA) against $443M (commercial) [V]. The 0.6 factor is conservative relative to those ratios |

**Capital (memo account).** capital' = capital + fees and margins (cost-plus and special-access fees; fixed-price P minus actual cost; 10% of export and commercial sales) − venture spending − co-investment − 10%/year dividends [D]. State bureaus accrue no capital; they get an initiative fund of 3% of the home `defense_rnd` paid amount instead [D]. Capital < −0.25 × 12-month revenue raises `ContractorDistress`. The home government may `BailoutContractor` (cf. the 1971 Lockheed loan guarantee [R]); otherwise the firm is restructured: competence −0.3 (floor 0.5), capital → 0, and an open fixed-price project converts to cost-plus at +10% (cf. Rolls-Royce's 1971 collapse on the RB211 [R]). P-03d asks WS-03 to treat contractor capital spending as defense/space-sector investment so it is not free money.

**Contractor register screen (P-05-U2, WS-09 UI-131, Full; v0.6).** A register listing each contractor's competence by domain, capital and distress state is a Full screen. Core shows a contractor only as a name and contract type on the project card (WS-09 S-RND-2); the Core values it would show already exist (competence constant, capital per RND-041), so the screen needs no new WS-05 state.

**Competence evolution (RND-086, Full).** c_d += 0.05 per completed project in d, and decays 1%/year toward 0.5 without any project in d [D]: design teams atrophy. Core default: competence is constant at its content start value (1.0; 0.9 for state organizations).

## G. §4.8.6 Private ventures, RND-044 (Full)

Core default: no ventures start; `AdoptVenture` is rejected; `Sponsor::PrivateVenture` is never produced.

**4.8.6 Private ventures.** A contractor without a running venture starts one each year with probability

```
h_pv = 1 − exp(−κ_pv · (capital / c_ref) · c_d,best · IB),   κ_pv = 0.5/yr [D]
IB   = clamp((defense + space sector capacity / GDP) / 0.03, 0, 2)     (home industrial base strength)
```

(state bureaus use the initiative fund in place of capital). The venture is a design (80%) or a tech development (20%) [D]. The domain is the contractor's domain with the highest 3-year export demand (deals plus macro imports). A design venture is `auto_design` on that domain's best hull class with home-`Proven` components; a tech venture is the most promising `Known` tech in its fields (highest p_works × perf mean). It is a normal project (truth, growth, tests) with `sponsor: PrivateVenture`, outside government slots, funded from capital at x = 1 until capital is exhausted, after which it slows. Results: a tech becomes `Proven` for the home polity; a design joins the catalog as exportable and can be adopted at home with `AdoptVenture` (a recoupment of 50% of venture cost from the first lots). Real-world pattern: the self-funded Boeing 367-80 that became the 707 and KC-135, and Northrop's N-156 that became the export F-5 [R].

## H. §4.8.7 Reverse engineering, RND-087 (Full)

Core default: `ReverseEngineer` is rejected; holdings that would make a design eligible (captures, absorption per P-05-D1) are still recorded in `rnd.reverse_eligible` so porting needs no interface change.

**4.8.7 Reverse engineering.** `ReverseEngineer` (≥ 1 unit held) is a project with effort 0.5 × the original design effort (0.25 with stolen blueprints), u from the polity's own TRLs; the result is a domestic copy, and the techs inside get strong observations (perf precision 100).

## I. §4.7.2 Shipyard capacity, RND-072 (Full; P-05d applied v0.5)

A line whose hull domain is surface or subsurface names a WS-11 `Shipyard` base as `site`. Concurrent tonnes building at a base = Σ over its lines of rate × lead months × hull tonnes; `Procure` or `SetRate` that would push it above WS-11 `site_capacity(base)` is rejected with the capacity named, and a capacity drop (damage, capture) halts the newest lines first (`DeliveryHalted { reason: Yard }`) until it fits [D]. Core default: `site` is recorded and ships are delivered there (WS-11 §3.9), but no capacity limit applies.

## J. §6.3 Full content: tranche 1 by domain, tranche 2, full hull list (moved verbatim from v0.4.2)

The Core tranche (main §6.3) is a subset of tranche 1; everything else below is Full content.

| Engineering domain | Nodes | Example lines (**v0.3 tranche 1** in bold: gens, class) |
|---|---|---|
| Air-breathing propulsion | 22 | piston (hist.), turbojet, turbofan, turboshaft, ramjet/scramjet; **nuclear ramjet (2, F, `fissile`)** |
| Rocketry and space propulsion | 28 | solid, storable, cryogenic, staged combustion, NTR, electric, reusability |
| Aerostructures and aerodynamics | 37 | airframe gens, swept/delta, VTOL, rotorcraft (rotary structure line), low observability, hypersonic glide; **tiltrotor (3, P), tailsitter (2, S), SST (3, P), ground effect (3, S), airborne carrier/parasite fighter (2, F)** |
| Naval architecture | 31 | hull forms, steam, gas turbine, naval reactor, AIP, quieting, VLS; **hydrofoil (3, P), air cushion (2, P)** |
| Ground vehicles | 20 | armor, composite armor, engines, fire control, active protection |
| Sensors and EW | 32 | radar, phased array, sonar, EO/IR, ESM, ECM; **quantum sensing (2, S, `basis.quantum_coherence`)** |
| Computing and communications | 35 | transistor, IC, microprocessor, networks, satellite comms, autonomy, crypto; **organic semiconductors (2, S), quantum computing (3, S, `basis.quantum_coherence`), superconducting logic (2, S, `basis.high_tc`)** |
| Weapons and guidance | 34 | inertial, radar seeker, IR seeker, GPS-class nav, warheads, guns, DEW; **railgun (2, S)** |
| Nuclear | 19 | fission weapon, thermonuclear, MIRV, naval and civil reactors, fusion; **cold fusion (1, Longshot)** |
| Space systems | 27 | satellite bus, life support, reentry, ISRU, survey instruments, docking; **skyhook (1, F; P-08c)** |
| Materials and manufacturing | 27 | alloys, superalloys, composites, ceramics, automation, additive; **warm superconductor (2, S, `basis.high_tc`), ambient superconductor (1, Longshot)** |
| Civil and biomedical | 27 | green revolution, antibiotics/vaccines, contraception, containerization, energy; **collider (3, E, `SciBoost`)** |
| **Total** | **339** | plus ≈ 12 repeatable lines (§4.1.4), not counted |

Tranche 1 adds one exemplar per mechanism (niche craft, basis members, Longshot singletons, `SciBoost`) plus the lift components the rotary split needs. Bases: `basis.quantum_coherence` p 0.8 (physics), `basis.high_tc` p 0.6 (materials science) [D]. Every tranche-1 line has its first generation after 1955, so RND-003 doesn't force it to work. Helicopter roles need no new techs: rotorcraft, turboshaft, sonar, EO/IR and weapon lines already supply the components.

**Tranche 2** (≈ 75 nodes, after M2(b) fixes the class mix; within the ≈ 600-node ceiling): compound rotor, seaplane, airship, low-boom; rotating detonation, variable cycle, combined cycle; spaceplane, nuclear pulse, fusion rocket, beamed propulsion, MPD thruster; SWATH, supercavitating torpedo, liquid-metal reactor, large UUV; hybrid drive, ETC gun, UGV; OTH radar, passive coherent location, hyperspectral; photonic and neuromorphic computing; particle beam, X-ray laser, orbital kinetic; inertial fusion, breeder/thorium, microreactor; space station, orbital solar, space elevator (Longshot), lunar mass driver; nanotube/graphene, metamaterial stealth.

Hull classes (57): **air** 9 (fighter, strike, bomber, AEW&C, maritime patrol, transport/tanker, reconnaissance, UAV, ground-effect craft) · **rotary** 4 (scout, utility/transport, ASW, attack) · **surface** 9 (patrol/corvette, frigate, destroyer, cruiser, carrier, amphibious, mine warfare, replenishment, fast attack craft) · **subsurface** 3 (SSK, SSN, SSBN/SSGN) · **ground** 6 (MBT, IFV, APC, self-propelled artillery, air-defense vehicle, TEL) · **munition** 14 (the salvo §8.4 classes plus ICBM/SLBM) · **launch vehicle** 4 (small, medium, heavy, super-heavy) · **spacecraft** 8 (comsat, ISR, navigation, early warning, survey probe, crewed, lander, tug).

Authoring: ≈ 90 lines (each with 2–5 gate candidates) + 23 singletons + 12 repeatables + 2 bases + 112 components + 57 hulls + 57 objectives + 40 Boost edges + 10 fields ≈ 403 entries. More depth is welcome: the schema and budget allow ≈ 600 nodes (§4.12); 339 (tranche 1) is the baseline the prototypes tune against. A content-check test (like WS-08a's) validates references, dates, cycles, the domain node counts and the §6.4 rules.

## K. §8 Edits to other documents: full text of v0.4.2 rows (moved verbatim; statuses are in main §8)

| ID | Document | Edit | Why |
|---|---|---|---|
| P-02a | WS-02 §3.2, §5 | Subject index ranges are assigned per subsystem at worldgen in a fixed order (WS-03 structural, WS-05 tech, WS-08b deposits). A macro polity's `BeliefBlock` may omit a subsystem's range (lookup returns `None`). Memory mix: tech beliefs ≈ 0.43 MB | §4.10, §4.12 |
| P-02b | WS-02 §3.2, §5 | WS-05 holds a second subject range, `rnd.repeatable` (1 subject per repeatable line), placed after the tech range: order WS-03, WS-05 tech, WS-05 repeatable, WS-08b. Tech range stays 3 per tech (`tech_base + 3·t + k`). Macro polities omit both WS-05 ranges. The repeatable subject is level-bound: WS-05 re-binds and re-initializes it in I1 **after** that tick's observations are applied, so WS-02 provides a post-observation hook in I1 (RND-105). Memory: + 12 lines × 6 high-fidelity polities ≈ 72 subjects ≈ 6 KB (tech beliefs ≈ 0.43 → ≈ 0.44 MB). Rejected alternative: one subject per level (360 per polity, ≈ 0.17 MB more, all but one always `None`) | §4.1.4, RND-105 |
| P-03a | WS-03 §2.3, §3.1 | `M_s` is relative to the world mean (≈ 1 on average); `g_front` stays the world trend (if OQ-R1 is accepted) | §4.9 |
| P-03b | WS-03 §3.6 | R&D, space and procurement lines pay min(appropriation, WS-05 demand) and report a funded fraction, like the WS-11 lines. The space-program line prorates between WS-05 (projects, hardware) and WS-08 (operations) demand | §3.4 |
| P-03c | WS-03 §2.2–2.3 | Add the skill-bias index to the WS-05 inputs row (WS-03 §3.5 already reads it); note that WS-05 doesn't read the skilled-labor pool | §3.4 |
| P-03d | WS-03 §3.1, §3.6 | Contractor capital flows (fees and margins in; private-venture and co-investment spending out) are part of defense/space-sector profits and investment, not extra money; `BailoutContractor` is a `Supplemental` on `defense_procurement` | §4.8.5–4.8.6 |
| P-04a | WS-04 §3.4, §6.4 | `gate_orders` covers `RequestAcquisition`, `OfferAcquisition`, `RespondOffer` and `SetExportPolicy` (ethics-box limits only, PC 0); a policy-map row for export openness and military aid (channel `none`; axis to WS-04's choice) | GOV-021, GOV-064 |
| P-06a | WS-06 | Use `rnd::espionage_yield`; set AI export policy tiers (suggested: alignment ≥ 0.8 `License`, ≥ 0.5 `Sensitive`, ≥ 0 `Standard`, ≥ −0.2 `Surplus`, else `None`); supply `intel_q`; decide AI `RespondOffer` and AI offers (including military aid as an influence tool) and their relations effects; pick AI contract types and use `auto_design`; read `DesignFielded`, `ArmsDeal`, `LicenseGranted`, `DeliveryHalted`, `ContractorDistress` | §3.5, §4.8.2 |
| P-11a | WS-11 | Build unit aggregates from `DesignStats.achieved`; consume `deliveries`; pay non-personnel O&S from §4.7.4 with the foreign share and embargo flag; refit = `ReviseDesign`; `Sell` → spot listing; macro equipment quality from `MacroRnd.level` | §3.6 |
| P-SAL | salvo note §8 | `DesignStats` field names (§3.6) are the source of §8.1–8.4 unit inputs; ground units add `GroundStats` (G-6) | §3.6 |
| P-08b | WS-08b §8 | Mark P-05a/b as accepted with the §3.7 forms | §3.7 |
| P-02c | WS-02 §5 memory mix | Tech beliefs ≈ 0.49 MB (≈ 1,020 subjects per high-fidelity polity: 339 techs × 3 + bases), up from 0.43 MB; the ARC-090 bench may stay at 300 techs, since cost is linear in nodes (§4.12) | §4.12 |
| P-07a | WS-07, salvo note §8 | **Closed by WS-07 v1.0** (§4.3, P-05-C1). Target classes and kernels for rotary hulls (attack: Lanchester support fires against ground units; ASW: salvo shooter against subsurface; scout and utility: staying power only) and for the ground-effect craft (surface target in naval salvo, air target to fighters) | §4.6.6, RND-060 |
| P-08c | WS-08b | Skyhook (tranche 2: space elevator): the tech grants `cap.skyhook`; WS-08b owns its effect on launch cost or Δv to LEO for a polity holding it | §6.3 |
| P-11b | WS-11 | Rotary units tracked as squadrons or flights, like air (army aviation and ship flights as templates); required-stat rows for `craft.rotary`; basing reads the new design flags `no_runway`, `sea_only` and `ship_capable` (helicopters and tailsitters can use any ship with a flight deck and unprepared ground) | §4.6.6, RND-060 |
| P-CON | ConOps §6 R&D row | "P-1 latent truth; science fields vs. engineering projects; TRL-scaled lognormal cost and schedule growth; beta line viability; mixture performance; hidden enablers; funding-scaled slots" | §2 |

## L. §9 Closed open questions (moved verbatim)

| ID | Question | Resolution |
|---|---|---|
| OQ-R1 | Civil tech effects on WS-03: relative to the world mean, or absolute? | **Closed: relative**, with a guard against feedback spirals: the mean is over adoption shares (no M → mean → M loop), zero-sum across high-fidelity polities, tanh-bounded at L_max = 0.15 and lagged 12 months (§4.9, RND-091, RND-104). Fallback if B5 diverges: no civil effects in `M_s`. |
| OQ-R2 | Macro polities: domain levels only, no per-tech beliefs? | **Closed: levels only.** Their kit is mostly imported or license-built (§4.8.8). |
| OQ-R3 | The ACAT triple (mean 1.36, CV 0.80, p85 3.1) is internally inconsistent under a lognormal. | **Closed: GAO governs.** The GAO split sets the means; the CV is fitted to ACAT's 0.80; the ACAT mean and p85 are reported, not targeted (§4.5.3). |
| OQ-R4 | Contractors: catalogs only, or more? | **Closed: more.** Contractors get a capital memo account, five contract types with real-world trade-offs (§4.8.5), and stochastic private ventures driven by capital and home industrial-base strength (§4.8.6). |
| OQ-R5 | Player as seller: automatic by export policy? | **Closed: automatic**, with notifications. Sellers can also make offers, including grant aid (§4.8.2); AI responses to offers are WS-06's (P-06a). |
| OQ-R6 | Tranche 1 puts the expected soft/hard ratio at ≈ 2.1, near RND-006's floor of 2. Raise soft gating, or lower the floor? | **Closed 2026-11-28 (Sean): keep the floor; band 2–3.** It is more plausible that a tech eventually works than that it never can (Clarke's first law). M2(b) B1 measures the ratio; if it falls outside [2, 3], tune by moving outcomes from hard to soft (raise Speculative s_c 0.56 → 0.65, then the Speculative and Fringe Beta α) before touching the class mix. |

## M. Calibration notes and derivations (moved from main §4 in v0.5, verbatim)

**§4.1.2 expected dead ends, tranche 1.** With the full tranche-1 class mix (≈ 45 historical, 131 Established, 87 Promising, 54 Speculative, 20 Fringe, 2 Longshot; 9 of the Speculative techs are basis members at p_b 0.8 and 0.6): hard ≈ 31, soft ≈ 65 per world, ratio ≈ 2.1 [D: arithmetic; v0.2's 300-node mix gave 21 and 52].

**§4.2.5 calibration.** This replaces v0.2's LR 3 and 1/3, which miscalibrated `p_works` by 8.5–10.5 pp; the counts rule gives 1.5–2.3 pp [V: computed, M2(b) seeds 101/202/303].

**§4.2.8 fixture (same as RND-028).** - Fixture: p_b = 0.2, two members with own priors 0.8 and 0.6; member 1 passes, fails and passes a test with P(pass | works) = 0.9 and LR 13.6. Exact enumeration and the factored update both give p_works 0.7905 and 0.4803: the untested member 2 rose from 0.12 to 0.48 on member 1's evidence alone.

**§4.2.9 example.** A VTOL generation discovered at its Promising prior moves up once tests and others' fielding raise p_works, and every member of a basis moves together when the premise is proven or discredited.

**§4.5.3 fit.** Fitted in M2(b) and checked by `prototypes/rnd/scenarios.py::b3_growth` (10⁴ projects × 3 seeds, belief σ included: mature 1.03, immature 1.34–1.35, CV 0.74–0.78) to a start mix of 16% fully mature (GAO-07-406SP [V]) and 84% with TRL_min ~ U[3, 5.5] [D]: mature mean growth 1.030 (GAO 1.026–1.048 [V]), immature 1.345 (GAO 1.323–1.349 [V]), overall mean 1.295 and CV 0.789 (ACAT I: 1.36 and 0.80 [V, m1-findings]); schedule mean 1.19 (RAND 1971: ≈ 15% slip [V]). The GAO split and the ACAT mean can't both be met exactly.

**§4.5.4 CPI stability evidence.** , and 39% of projects end with CPI more than 10% from CPI at 20% (0.6/0.25/0.15 gave 66%; CPI stability rule [R: Christensen])

**§4.5.7 M2(b) coverage.** M2(b): over 20 candidate sets P50 coverage 49–51%, P80 20–21%; 256 plain random draws fail RND-038 for 9 of 20 streams.

**§4.7.1 flattening motivation.** [D form; motivation: the flattening effect and Boone's diminishing-rate curve, which fits 169 DoD end items better than Wright [V: Elshaw et al., AFIT-AM-20-161]; Boone's own functional form was not checked]

**§4.5.3 estimation error.** The fit below assumed a typical belief log-σ of 0.10 + 0.25u at project start; B3 refits G with the belief σ the simulation actually produces.

## N. §0 Design intent: what the system should teach (moved in v0.5)

Innovation should feel uncertain, and the uncertainty should have causes the player can learn to manage. Each lesson below comes out of a mechanism; none is scripted.

| Lesson (SE / OR) | Mechanism | § |
|---|---|---|
| Mature technology before you commit to a design (knowledge-based acquisition) | Cost and schedule growth scale with the immaturity of the least mature critical technology. Calibrated to GAO: 4.8% vs. 34.9% RDT&E growth for mature vs. immature starts [V] | 4.5 |
| Requirements churn is expensive | `ChangeSpec` destroys completed work in proportion to the changed share and costs more after design freeze; production changes reset part of the learning curve | 4.5.6, 4.7 |
| Point estimates are optimistic; budget at a confidence level | The engineering estimate is the belief mean. The risk-adjusted P50/P80 comes from the belief plus the public growth distribution | 4.5.7 |
| Value of information | Science and tests are paid for in money and time, and they buy σ reduction before commitment | 4.2, 4.3 |
| Bayesian updating under ambiguous evidence; when to kill a program (sunk cost) | Test failures happen to working technologies too. A dead end is never confirmed with certainty, only made improbable | 4.2.3, 4.5.5 |
| "Possible" is not "feasible": wait for enablers or pay to be early | Most dead ends are soft. A design review reveals the missing field and the premium; the player chooses between waiting and paying | 4.1.3, 4.4 |
| Long shots mostly fail, and shared physics moves the odds | A physics basis is one hidden switch for every line built on it; basis science and any member's success update all members exactly; Longshot singletons carry their own doubt | 4.1.5, 4.2.8 |
| Basic-science infrastructure pays off indirectly (Full) | `SciBoost` techs (colliders) speed up information in a field, not engineering | 4.3 |
| Contract type allocates risk | Cost-plus and fixed-price contracts trade price, risk bearer and incentive (KC-46 as anchor); special-access and commercial-milestone (U-2, COTS) are Full | 4.8.5 |
| Earned value management | Spending, earned value and CPI are explicit; EAC = AC + (BAC − EV)/CPI with a cause breakdown | 4.5.4 |
| Brooks's law and stretch-outs | Funding above the efficient rate has log returns; funding below it pays standing-army overhead | 4.5.2 |
| Learning curves, rate effects and the unit-cost death spiral | Wright cumulative-average curve with flattening; a rate term; quantity cuts raise unit cost | 4.7 |
| Lifecycle cost: O&S dominates | O&S per unit-year grows with age; it is about two thirds of 30-year lifecycle cost at default values | 4.7.4 |
| Make, license or buy; supply-chain dependency | Four acquisition paths trade cost, lead time and dependency; component provenance carries embargo risk | 4.8 |
| Fast-follower advantage | Fielding a design is public; everyone else learns that its technologies work | 4.2.4 |
| Industrial base atrophy; a strong base creates options (Full) | Contractor competence decays without work; capital-rich firms with a strong home industrial base innovate privately | 4.8.5, 4.8.6 |
| State the capability, not the solution (v0.7) | Requirements name `DesignStats` values and flags; contractors choose components; mandated components shrink the trade space and bids show the cost | main §4.13.1, §4.13.3 |
| Threshold vs. objective; no gold plating | Value is linear from threshold to objective and flat above it | §4.13.4 |
| The trade space is priced | Every bid quotes the cost and months saved by relaxing each binding KPP | §4.13.4 |
| Hard requirements cost money and time through technology risk | A threshold past `Proven` forces immature components → higher u → §4.5.3 growth; beyond any `Known` generation → a no-bid naming the tech to develop | §4.13.3, §4.5.3 |
| Design margin | Drafts that use nearly all mass or power carry extra growth (ATF's takeoff-weight goal rose from 50,000 to 60,000 lb [V]) | §4.5.3 |
| More KPPs, fewer feasible designs | Each KPP constrains the bid search; cost comes from the constraints, not a penalty term | §4.13.3 |
| Requirements creep after award | `ChangeRequirement` prices the needed `ChangeSpec`s; ×2 after design freeze | §4.13.5 |
| Verification and waivers; contract type allocates performance risk | `achieved` is tested per threshold; a missed KPP is waived or revised, at the contractor's expense under fixed price (KC-46) | §4.13.6 |
| Quantity and unit cost; the death spiral | Cost caps are APUC at a planned quantity; cuts raise APUC and PAUC (F-22: 750 planned, 187 bought [V]) | §4.7.5 |
| Sustainment is a requirement | Availability and O&S are mandatory parameters (JCIDS Sustainment KPP [V]); maintainability is a design stat | §4.13.1, §4.6.3 |
| Competition and industrial base | Contractor competence, specialties, capital and philosophy are drawn; a strong base gives better bids | §4.8.5 |
| Multiyear commitment trades flexibility for price (Full) | Discount vs. termination liability | annex §Q |

## O. Sources for Full text (moved from main §10 in v0.5)

- NASA, *Falcon 9 Launch Vehicle NAFCOM Cost Estimates* (Aug 2011) and the Scientific American summary: $4.0B traditional-approach estimate; revised $1.4B (NASA approach) vs. $443M (commercial). https://www.nasa.gov/wp-content/uploads/2015/01/586023main_8-3-11_NAFCOM.pdf; https://www.scientificamerican.com/blog/observations/nasa-figures-show-that-commercial-spaceflight-costs-half-as-much-as-government-run-effort-would/ [V]
- U-2: design approved 9 Dec 1954 with 25 engineers among 81 staff; first flight 1 Aug 1955. https://www.cia.gov/stories/story/area-51-and-the-accidental-test-flight; https://www.everand.com/book/402300279 [V]

## P. Acceptance criteria of the Full rows (moved from main §5 in v0.5; rows stay in the main file)

| ID | Acceptance criterion (testable) |
|---|---|
| RND-027 | Fixture: collider g1 (s 0.15) `Proven` → nuclear-physics Δτ and discovery and hint hazards × 1.15, Δm_sci unchanged (1e-12); boost techs summing past 1 are capped at × 2; the field-effort breakdown has a boost term. |
| RND-042 | Contractor competence 1.1 → rejected; funding above the cap → clamped; its science and test observations are never published; espionage yield on its techs is halved. |
| RND-043 | Fixture: the resulting design is listed in the contractor's catalog and sold to a third polity under the home policy; when capital runs out mid-project, progress stops and milestone payments made stay sunk; rejected for state bureaus and for non-commercial domains; effort × 0.6 (moved from RND-040). |
| RND-044 | 10⁵ contractor-years: start frequency within 3 SE of h_pv; IB = 0 → no ventures; a venture uses no government slot; `AdoptVenture` procures without development cost and pays the 50% recoupment from the first lots. |
| RND-046 | Capital < −0.25 × 12-month revenue raises `ContractorDistress`; `BailoutContractor` restores capital to 0 from `defense_procurement`; without it, restructuring sets competence −0.3 (floor 0.5) and capital 0 and converts an open fixed-price project to cost-plus at +10%; each memo-account flow in annex §F moves capital by its stated amount (1e-12). (Split from RND-041.) |
| RND-062 | Content check: for every component tagged `niche`, an untagged component of the same slot kind with D within ±10 years beats it on ≥ 1 stat that has nonzero weight in some hull objective; default content passes. |
| RND-072 | Fixture Shipyard base with capacity 40k t and lead 36 months: a 0.1/month line of 8,000 t hulls (28.8k t building) is accepted; a second identical line is rejected with the capacity named; a capacity drop to 20k t halts the newest line (`DeliveryHalted { reason: Yard }`). |
| RND-086 | c = 1.5 → mean excess and CV ÷ 1.5 (1e-12); +0.05 per completed project; 10 idle years → c decays by 1%/yr to the 0.5 floor. |
| RND-087 | Requires a design in `reverse_eligible` (else rejected); effort 0.5 × (0.25 with blueprints); result has domestic provenance. |
| RND-096 | Fixture: a WS-11 `SellUnit` listing priced A(N_ref) × remaining life share × 0.6; on sale the buyer receives one `Delivery` with `age_months` = the unit's age and its O&S starts at that age; the listing is gone the same tick. Core: `SellUnit` listings are rejected. |
| RND-127 | With Full enabled: `Multiyear` lot cost × 0.93 and stopping a line short of the commitment pays L = 0.07 × commitment value from `defense_procurement` to contractor capital (`rnd.multiyear_liability`); each other §Q item, when implemented, leaves the Core §4.13 types and orders unchanged (Core fixtures RND-110–126 still pass). |

## Q. §4.13 Full: commitments and requirement extensions (v0.7, P-05-R2; v0.8 variant items, P-05-R3–R7), RND-127

Rationale and anchors: `docs/design/P-05-R2-capability-requirements.md` §5.4, §16.

**Multiyear commitments** (moved from the proposal's Core on applying; first item of its §14 trim order). `ProductionLine.commitment = Multiyear { quantity, months }`: lot cost × (1 − d_MY), d_MY = 0.07 [D; CRS R41909: estimates mostly 5–10% [V]]. If the line stops, or a `SetRate` makes the commitment unreachable in its window, the government pays a termination liability L = d_MY × the commitment's value at contract prices (it gives the discount back) [D], from `defense_procurement` to the contractor's capital, with `rnd.multiyear_liability`. Anchors: GAO-06-991T, F-22 multiyear savings ≈ $225M (2.7%) vs. cancellation costs up to $201M [V]; FAR 49.202 pays for work done and preparations, not anticipated profit [V]. AI: `Multiyear` in Peace or Tension when the design is its only one in the hull class [D].

**Other Full extensions** (each keeps the Core `Requirement`, `Bid` and order shapes):
- mission-level requirements across hull classes;
- competitive prototyping (fly-off) and bid and proposal costs (ATF teams spent ≈ $650–675M of their own money in Dem/Val [V, secondary]);
- award and incentive fees for exceeding objectives;
- variant families and commonality (validation case V5, JSF-like: planned ≈ 80% common parts, ≈ 20% by 2017 [V, secondary]);
- joint multi-service requirements (V6, TFX-like [R]);
- subsystem (component) targets;
- contractor competence and know-how evolution (know-how gained on wins and lost in idle years, alongside annex §F's competence rule);
- battle-damage repairability;
- WS-07 and WS-11 use of `availability` and `combat_radius` (P-11-R2(c)).
- **Buyer exclusivity on funded variants (v0.8, P-05-R5, OQ-R14):** `Variant { base, draft, exclusivity_months }`; the seller may not `Procure` the variant for itself, nor sell it to a third polity, until that many months after acceptance [D]. Core has no field and the seller adopts freely.
- **Buyer-attached requirement on a variant (v0.8, P-05-R7):** the buyer names one of its requirements; the seller's project is verified against it at acceptance; a missed KPP blocks deliveries to the buyer (not the seller's own `Procure`) until the buyer waives it or a fixed-price revision passes, by the §4.13.6 rules.

