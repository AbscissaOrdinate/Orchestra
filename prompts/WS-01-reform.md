# WS-01 reform brief: achievability pass (2026-11-29)

Input for the new WS-01 chat. It records a red-team of the repo at `main` @ 0832789 (PR #59) and Sean's decisions on it. The repo stays the source of truth. Commit this file as `prompts/WS-01-reform.md` in the first PR.

**Goal:** make the MVP achievable for one developer at ~10 h/week (R-4) without losing the core: the coupled, nondeterministic, explainable triad (economy, governance, R&D) plus defense economics (force design).

> **Committed 2026-11-30 with §6 appended** (Phase 1 review against `main` @ cb2c5a0 and Sean's answers, D-12–D-18). §1–§5 are verbatim; where §6 differs, §6 wins.

---

## 1. Findings (red-team, abridged)

Tags: [V] checked in the repo · [R] recalled · [D] design judgment.

| ID | Finding | Evidence |
|---|---|---|
| RT-1 | Scope creep. About 600 requirement rows across 9 specs (WS-02 49, WS-03 87, WS-04 74, WS-05 88, WS-06 68, WS-07 61, WS-08a 41, WS-08b 56, WS-11 76) [V: counted] and ~890 KB of spec text. Judged per CONOPS row, not per spec (most specs bundle several rows; resources moved into WS-08b): WS-03 covers 5 rows, WS-04 3, WS-05 4, WS-06 3 + the AI framework for every subsystem, WS-08b 3 (space map, resources/commodities, space ops), WS-11 6. On that lens, **WS-07** (one "thin" row, 89 KB: adaptive subgrid, altitude bands, theater missile-defense overlay, CSIS/RAND band comparisons) and **WS-08b space operations** (debris, facility damage, skyhook) are the clearest overshoots. WS-11's size is mostly justified (6 rows and the defense-economics focus), but its v0.3 manpower detail (training programs, schools, accession policy by age/sex/education/aptitude, officer channel mix) reads as Full. WS-06 should be restated as Medium, not Thin. | spec headers, §1 scopes, CONOPS §6 |
| RT-2 | 1,260 monthly turns with 7 decision categories and ~300 tracked units per high-fidelity polity, and no player automation (WS-06 OQ-D5 deferred). The per-subsystem AI policies already exist and their orders are validated like player orders (WS-02 ARC-022), so delegation is cheap. | WS-06 §3.7, §4.9; CONOPS §2 |
| RT-3 | No event owner: WS-02 R2 lists "scripted events", WS-04 excludes them, canon §6 hooks are documentation only. Warning bands exist per spec (e.g. WS-03 §3.8) but no single notification contract. | WS-02 §3.3, WS-04 §1, canon §6 |
| RT-4 | Proxy war, insurgency, covert action and civil war are all out (WS-07, WS-06, WS-04), and the CONOPS §3 "nonstate actors: macro AI" row has no owner. | spec §1 scopes |
| RT-5 | Directly held `Colonial` regions (11 in `content/settings/date/status.ron`) can't become independent; subject polities can (WS-04 §4.12, WS-06 §4.7.7). | [V] content, WS-08a OQ-W5 |
| RT-6 | Prototypes are coupled only pairwise (M2(a) + M2(c)); M2(b), (e), (f), (g) run against stubs. Cross-system loops first appear in Rust. | POAM #63 |
| RT-7 | The UI workstream (WS-09) hasn't started, yet every spec emits UI data and ± σ beliefs. Victoria 3 drew launch criticism for economic opacity [R]. | POAM |
| RT-8 | A short war (e.g. six days) starts and ends inside one monthly tick; the player has no decision between declaration and outcome. | WS-07 §4.1 |
| RT-9 | One full DATE run ≈ 1,260 × 100 ms ≈ 2 min; WS-03 asks 1,000 runs per archetype, WS-06 200 runs: ≈ 35 h and ≈ 7 h single-core [D: computed]. CI can't run these. | WS-03 §6.1, WS-06 §7.2 |
| RT-10 | Wartime snapshot 7.8 of 8 MB before WS-06's P-02-D1 belief ranges and WS-04's beliefs, which both claim the 1.2 MB reserve. | WS-02 §5 |
| RT-11 | Token cost. Mandatory reads (CONOPS ≈ 5k tokens, POAM 64 KB ≈ 16k) plus 1–3 specs (25–35k each) cost 50–100k tokens before work, re-carried every turn. Project knowledge is 1.44 of 2.0 MB [V: project_info] because the sync includes `prototypes/`, `content/`, `crates/` and PNGs. | project_info, file sizes |

What holds up: the money flows (pay min(appropriation, demand), report a funded fraction), tier-switch conservation on every block, the single order gate and the tick pipeline are coherent, and no two subsystems write the same block.

## 2. Decisions (Sean, 2026-11-29)

| ID | Decision |
|---|---|
| D-1 | **Core / Full tiering.** Every requirement gets a tier. Core = needed for the M8 vertical slice; Full = ported after M8. Use RFC 2119 wording: Core rows are **SHALL**; ideals and Full rows are **SHOULD** (or MAY). Prune or merge requirements where they duplicate or over-specify. Splitting a spec is allowed where it helps (§4.3). |
| D-2 | **Delegation and interrupts in the MVP.** The player can hand any subsystem to its AI policy (advisor or autopilot), and can advance time until an interrupt fires. Interrupt conditions are player-set from a small built-in list (warning bands, war or crisis events, project gates, elections or coups, deliveries). Keep it minimal. |
| D-3 | **No scripted events in Core.** Remove "scripted events" from WS-02 R2 and the CONOPS core loop. Core gets one notification contract that unifies every spec's warnings. Lore popups (dynamic information presentation) and a trigger→choice event framework are Full. |
| D-4 | **Thin proxy support in Core:** a `rebel_support` order (WS-06) that mirrors P-04-D1's `patron_support`, feeding WS-04's revolution hazard and unrest, with detection and reputation through WS-06's compliance machinery. Insurgency, covert action, civil war and playable nonstate actors are Full, in a new nonstate workstream (§4.3). The CONOPS nonstate row is restated accordingly. |
| D-5 | **Decolonization in Core.** Directly held colonial regions become latent subject polities (§3.2). |
| D-6 | **Integration gate.** After M6: AI-only 1955–2060 batches against world-level bands (war frequency, debt crises, coup rate, tech-pace dates such as the first satellite and a crewed landing) before M7 starts. Specs settle first. |
| D-7 | **WS-09** (text-first UI) starts after the repo reforms and the new WS-01 setup, as a paper design: each spec's UI data must fit a named screen; anything that doesn't is a Full candidate. Maps are the only real graphics; no design tooling is needed for the spec. |
| D-8 | **Short wars** resolve inside one tick in the MVP (accepted). Add the TI-style choice as standing rules, not a pause (§3.4). |
| D-9 | **Batch budget.** CI runs small smoke batches; full bands run nightly on the dev machine. WS-10 states per-spec N and runtime. |
| D-10 | **Snapshot and save size.** Raise the headroom and compress saves (§3.5). Reference points [R]: HOI4 saves can reach tens of MB; Stellaris keeps them small by compression. |
| D-11 | **Start scenarios.** 1955 is the only Core start. Later starts ("peak Cold War", "information age", "space age", Terra Invicta-style) are Full, and the architecture must allow them as content (§3.3). |

## 3. Design notes for the decisions (recommendations; settle in the discussion turns)

### 3.1 Tiering method (D-1)
- **Core test:** a requirement is Core if the M8 slice (one nation-state, 1955–2060, SYS-001) or a SYS-00x acceptance fails without it, or if a Core requirement's interface depends on it. Otherwise Full.
- **Interfaces stay whole.** Keep structs, enums and contracts at full shape and let Full behavior sit behind them as defaults or stubs. This avoids a second interface revision later (the pattern WS-02 already uses).
- **Prune candidates [D]:** WS-07 subgrid → single cell per region in Core, subgrid Full; theater missile-defense overlay Full; WS-08b debris, facility damage and skyhook Full; WS-11 training programs, schools and accession detail Full (Core: one program per class, national pool); WS-05 contract types beyond cost-plus and fixed-price, private ventures and contractor capital Full; WS-03 shadow economy and price controls kept (archetype B needs them) but the tax × bin incidence table Full; WS-06 nuclear taboo kept (one scalar).
- **Spec headers** gain `Core: n SHALL · Full: m SHOULD`.

### 3.2 Decolonization (D-5) — which specs change
- **WS-08a:** add latent subject polities for the colonial regions. Group the 11 regions into fewer polities where history suggests (fewer polities is cheaper: the economy's structural beliefs scale with polities², 47² → 58² ≈ +52% on ≈ 1.06 MB). Patron = current owner; government = WS-04 colonial preset; WLD test. Close OQ-W5.
- **WS-04:** confirm colonial administrations' macro preset and the `IndependenceDeclared` path covers them (no new mechanics expected).
- **WS-06:** tick-0 `Patronage` treaties already derive from subjects; check that `rebel_support` (D-4) can target colonial administrations.
- **WS-02:** ARC-090 bench polity count and the §5 memory table.

### 3.3 Start scenarios (D-11)
- Content shape already exists (`content/scenarios/date_1955.ron`, SYS-007). A later authored start needs, per date, WS-08a bands for every polity, WS-05 tech state (WS-05 §3.9 maps `tech.level` bands; later starts need per-line TRL/`Proven` sets), WS-11 force mix, WS-04 governments and WS-03 debt/distribution. That's mostly content and calibration, not mechanics.
- **Cheap Full option:** a "simulated start" that runs AI-only from 1955 to the chosen year on the player's seed (free once D-2 exists; history diverges from canon). Authored starts follow later.
- **Core obligation:** no spec may hard-code 1955 (ARC-010 style check on dates).

### 3.4 Combat choices (D-8)
A real pause-and-choose needs a contact phase that splits the tick; that's costly. **Recommend standing rules of engagement** per unit or group (Core): `Engage`, `EvadeIf { p_win_below }` using WS-07's `forecast`, `WithdrawIf { s_below }` using the existing `withdraw_to` (P-11-C2). The player makes the TI-style accept/retreat/regroup choice in advance; deterministic and replay-safe. The pause version is Full.

### 3.5 Snapshot and saves (D-10)
- Raise the in-memory snapshot budget from 8 to 16 MB [D] (ring at 24 × 16 MB ≈ 400 MB, fine on 16 GB).
- Disk saves compressed with a pure-Rust codec (e.g. `lz4_flex` or `miniz_oxide`), added through the WS-02 dependency allowlist. `state_hash` stays on uncompressed bytes, so determinism is untouched.
- These are WS-02 proposals (P-02-R1, P-02-R2).

### 3.6 Delegation and interrupts (D-2)
- Delegation per subsystem: `SetDelegation { subsystem, mode: Manual | Advisor | Auto }`. In Auto, D2 runs the subsystem's `AiPolicy` for the player and its orders go in the input log like player orders (replay-safe). Advisor shows the AI's proposed orders.
- Interrupts: `SetInterrupts { kinds }` over notification kinds from D-3's contract. The UI's "advance" runs ticks until one fires. No sim change beyond the contract.
- Owners: WS-06 (AI framework, closes OQ-D5 as Core), WS-02 (order kinds, input-log rule), WS-09 (UI).

## 4. Work for the new WS-01

### 4.1 Discussion turns (before any edits; 1–2 turns)
Bring Sean's attention to: the tiering test and prune list (§3.1), the spec-split proposal (§4.3), the colonial grouping (§3.2), standing ROE vs. pause (§3.4), and anything in this brief that conflicts with the repo. Ask at most 5 questions.

### 4.2 Deliverables (one PR, or a few small ones)
1. **CONOPS v0.6:** scope table restated with Core/Full columns; CONOPS §6 depth by row (WS-06 Medium); core loop with delegation and interrupts; D-3, D-4, D-5, D-8, D-11 rows; integration gate (new SYS-010) and delegation requirement (SYS-011); revised workstream map (§4.3); R-4 mitigations updated; OQ list refreshed.
2. **Tiering standard:** `docs/specs/README.md` gains the Core/Full and SHALL/SHOULD rules and the header line. A first-pass tier list per spec (IDs only, with prune/merge suggestions) in `docs/tiering.md`; the owners confirm it in their next revision. Extract requirement rows with a script (grep the `| XXX-nnn |` rows) rather than reading whole specs.
3. **POAM split:** `docs/poam.md` (milestones + open next actions, < 15 KB) and `docs/poam-archive.md` (done rows and the change log, verbatim). Keep every existing next-action ID; fix the duplicate #103 (the M7 save-name row becomes #114) and stale rows (#17 belongs to M4d; #103's OQs are closed).
4. **Proposal ledger:** `docs/proposals.md`, one row per P-xx across all specs and notes: ID, from, to, one-line summary, status (proposed / accepted / applied / rejected), POAM #. New proposals from this reform get IDs too (P-CON-R*, P-02-R*, P-06-R*, P-08a-R*, …).
5. **Pending decisions list** in the active POAM (not decided here): M2(c) G-30–G-34 and OQ-G14 (#110), M2(a) F-26–F-39 (#88), WS-03 OQ-E1–E8 (#14), F-37's `PolityView` question, M2(b) S-11–S-13 (when M2b-1 lands), and the Tier 1 approvals (WS-05 v0.4.2, WS-11 v0.4, WS-08a v0.4, WS-08b v0.5, WS-06 v0.2), now gated on tiering.
6. **Project setup text** for Sean to paste: new Project instructions (§5) and the sync filter (`docs/`, `prompts/`, `CLAUDE.md`, `README.md`; exclude `prototypes/`, `content/`, `crates/`, `app/`, `ci/`, images).
7. **Prompts for the next generation:** `prompts/owner-revision.md` (a template: spec, version, inbound proposal IDs from the ledger, Sean's decisions, tiering pass, reads, exit criteria), plus filled-in prompts for each owner's next revision (WS-02, 03, 04, 05, 06, 07, 08a, 08b, 11), the WS-09 paper-design kickoff, and the integration-gate plan for WS-10. Retire superseded kickoff prompts to `prompts/archive/`.

### 4.3 Workstream map (proposal; settle in discussion)
Split only where a separate owner chat saves tokens and the interface is already clean:
- **WS-08b → WS-08b space + WS-08c resources and commodities** (resources were folded in; they couple to WS-03, not to space ops).
- **WS-12 nonstate actors and covert action** (Full): insurgency, civil war, covert ops. Core `rebel_support` stays in WS-06 and WS-04.
- **WS-05:** consider **WS-05b defense industry and market** (production, Wright learning, contractors, acquisition paths) if its tiering pass doesn't bring it under ~100 KB.
- Keep WS-11 whole (defense economics is a core focus); prune by tiering instead.

## 5. Efficiency rules for this chat and the next generation
- One chat per spec revision: open → PR → close. No compaction summaries; the repo is the handoff.
- Mandatory reads: active POAM, `docs/proposals.md`, the target spec in full, and only §3 (interfaces) of other specs. CONOPS in full only for WS-01.
- Mechanical multi-file edits (POAM split, ledger extraction, tier lists) go to Claude Code sessions that grep the repo.
- Model tiering: Sonnet for applying accepted proposals and housekeeping; Opus for design decisions, tiering judgment and red-teams.
- Proposed Project instructions (replacing the current ones):

```
Follow systems engineering, operations research and industrial design practices, scoped to the MVP's Core tier.

- The repo (AbscissaOrdinate/Orchestra) is the source of truth. Read docs/poam.md (active), docs/proposals.md and the target spec before answering design questions; read other specs' §3 only, and docs/conops.md when scope is at stake. Don't rely on chat history.
- Each workstream chat edits only its own spec. Changes to another spec are numbered proposals (P-xx) logged in docs/proposals.md and applied by that spec's owner.
- Every requirement is tiered Core (SHALL) or Full (SHOULD/MAY). New requirements default to Full unless the M8 slice needs them.
- Tag parameters and claims [V] verified, [R] recalled or [D] design choice; cite sources for [V].
- End every session by updating the active POAM and the ledger, and opening a PR. One chat per spec revision.
- Ask at most 5 questions, and only when a wrong guess would be costly; otherwise state the assumption and proceed.
```

---

## 6. Phase 1 outcomes (WS-01, 2026-11-30)

### 6.1 Corrections to §1–§4 (checked against `main` @ cb2c5a0, PR #60; PR #61 also merged) [V]
- §4.2 item 3: #114–#120 already exist (added by M4d), so the M7 save-name row becomes **#121**. The duplicate #103 row was fused onto #102's line. #17 was already done (M4d). #103's OQs (OQ-D1–D8) are all closed in WS-06 v0.2 §9; the row is now an approval.
- RT-11 / §4.2 item 6: the sync filter was already narrowed (`docs/`, `.claude/`, `prompts/`, `CLAUDE.md`, `README.md`, `.gitignore`); knowledge is 1.23 of 2.0 MB, of which the specs are ≈ 845 KB. The POAM was 71.5 KB, not 64 KB.
- RT-3: WS-02's R2 row names "WS-08 events", but WS-08a §1 excludes any event system. CONOPS P-6 and R-3 also mentioned events. Conclusion unchanged.
- RT-9: WS-03's N = 1,000 is per archetype (a polity type); a DATE world holds several polities per archetype and the economy batch can run with other subsystems stubbed, so N is restated in polity-runs with the live subsystem set (P-03-R1, P-10-R1). Runs are independent and parallelize.
- The spec template in `docs/specs/README.md` put Interfaces in §2; every spec uses §3. Fixed in the tiering standard.
- Both Project docs `P-xx_ws11_*` were already applied in WS-11 (v0.2 §4.5; §4.13); logged as applied in the ledger.

### 6.2 Decisions added (Sean, 2026-11-30)
| ID | Decision |
|---|---|
| D-12 | WS-07's adaptive operational subgrid and altitude bands **stay Core** (minimum realism). §3.1's WS-07 subgrid prune is withdrawn. |
| D-13 | **Approve now:** WS-05 v0.4.2, WS-06 v0.2, WS-08a v0.4, WS-08b v0.5 and WS-11 v0.4 are approved as of 2026-11-30. Tiering and refinement follow in each owner's next revision (tiering only relabels rows and may move Full text to an annex, so it doesn't invalidate an approval). §4.2 item 5's "gated on tiering" is withdrawn. |
| D-14 | **Full annexes allowed:** `docs/specs/full/WS-NN-full.md`, same owner, excluded from the Project sync. No WS-05b split; WS-11 stays whole with an annex. |
| D-15 | **Latent colonial polities:** at most 8 (total polities ≤ 55). Group where history suggests a federation, allow larger federations and confederal forms, and use fewer where a region is expected to be homogeneous or geopolitically quiet. Starting proposal: merge `malay_south` + `borneo_north`; `new_guinea_west` stays `Colonial` (Sunda Baru's contested claim, transferred by cession). |
| D-16 | **Two gates:** G1 after M5 (triad live, diplomacy and forces stubbed) and G2 after M6 (D-6). Both are SYS-010. |
| D-17 | **Core content scope:** 3 high-fidelity AI polities (6 is Full); a cut first content tranche (≈ ⅓ [D]). Multi-polity runs matter only once diplomacy and conflict are live, so G1 and smoke batches use the smallest polity set that tests the coupling. |
| D-17a | **Core high-fidelity count amended (Sean, 2026-12-02, #193 S5):** Core = player + **5** high-fidelity AI (6 HF, the WS-02-benched maximum; `ai_high` = 5). Tests, fixtures, G1 and CI smoke use `ai_high` = 3. `default_high` priority: Donovia, Ariana, Olvana, Himaldesh, Atlantica, Hesperia, Hinode, Lorande (Sunda stays a ★ candidate). Supersedes D-17's first clause; its content-tranche clause stands. Ripple: P-CON-R11, P-02-R6, P-03-R3, P-05-R1, P-06-R4, P-08a-R3, P-09-R1, P-10-R2 (POAM #199). |
| D-18 | **Phase 1 recommendations accepted:** (a) Core test amended: interface *shape* is Core, behavior behind it may be Full with a default; the SYS-010 bands are part of the test; content is tiered. (b) WS-03 incidence by tax × bin stays Core (ECO-045); only its detailed screen is a WS-09 Full candidate. (c) WS-08c split, done by the WS-08b owner. (d) WS-12 is a ConOps placeholder only until after M8. (e) ROE are set per grouping or posture with doctrine defaults; `EvadeIf` needs a decline-engagement rule in the WS-07 generator; AI polities use the same fields. (f) Delegation logs only `SetDelegation`; D2 runs delegated player subsystems on the player's `PolityView`, and WS-06 computes the player's `Strategy` from the player's beliefs whenever anything is delegated. This supersedes §3.6's "its orders go in the input log". (g) A few interrupt kinds are always on, and advance has a tick cap. (h) The delegation path doubles as the AI-only batch and simulated-start path (ConOps P-12). |
| D-19 | **Thin crewed spaceflight is Core** (Sean 2026-12-09; re-confirmed with recommendations in WS-01 #350). (a) **Payoff:** WS-08b emits a `CrewedMilestone { polity, kind, world_first }` event for the first crewed orbital flight, first occupied station, first crewed landing on another body and first occupied base, world-first and national-first. WS-04 reads it as a labeled legitimacy impulse (world-first +0.03, the size of a won war; national-first +0.01 [D]); crew loss costs −0.02 [D]. The AI flies because WS-06's space rule gains a crewed ladder gated on `space_priority`, and a rival's world-first already raises `space_priority` (WS-06 §4.9.3). Legitimacy is the in-world reason, the ladder is the behavior; neither alone makes the AI land. Prestige → foreign affinity and science or resource payoffs are Full. (b) **Scope:** a crewed spacecraft is a design whose hull carries crew; a station is a `Habitat` at an off-surface node, a base a `Habitat` at a surface node of a body other than Earth; a habitat is occupied while a crewed spacecraft of its owner is at its node (the spacecraft is crew vehicle and lifeboat, so facilities hold no crew stock); crew loss = a lost crewed mission, or an occupied habitat abandoned with no return vehicle; mechanics body-agnostic. Full: crew rotation, life-support detail, self-sufficient bases, EVA, named crews. (c) **Content:** `hull.sc.crewed` and `hull.sc.lander` move from Full to Core (26 → 28 hulls), each with ≥ 2 RND-137/138 references; no station hull (a facility template, WS-08b D5); `spc.life_support`, `comp.sat.life_support` and `comp.sat.heatshield` are already Core; `cap.lander` stays Full, since it gates only WS-08c's in-situ survey, which stays inert. (d) **Crew:** hull content `crew: [(aircrew, n)]`; no astronaut class in Core. (e) **Canon:** `band` hooks for the first crewed flight and first crewed landing, `freq` hooks for the first station and base. Ripple: P-CON-R12, P-05-R8, P-08b-R2, P-06-R6, P-04-R12, P-11-R3, P-08a-R4, P-09-R3, P-10-R3 (POAM #351, #352). |
| D-20 | **Core playable polities: Atlantica and Donovia** (Sean 2026-12-09; re-confirmed in WS-01 #350). A content list `Setting.playable` names them and the player must be on it; every other nation-state playable is Full and a data change (SYS-007). `ai_high` and `default_high` are unchanged, so either player gives the same six high-fidelity polities (Atlantica, Donovia, Ariana, Olvana, Himaldesh, Hesperia). No balance requirement beyond both passing SYS-001. G2 alternates the all-Auto player by seed parity, which exercises both start paths at no cost (an all-Auto player runs the AI path, P-12). The pair is also the space-race pair, so D-19 and D-20 reinforce each other. Ripple: P-CON-R13, P-08a-R4, P-09-R3, P-10-R3; PT-1 uses Atlantica's start data. |

### 6.3 Where it landed
ConOps v0.6; `docs/specs/README.md` (tiering standard); `docs/tiering.md` (first pass); `docs/proposals.md` (ledger, reform proposals P-*-R*); `docs/poam.md` + `docs/poam-archive.md`; `prompts/owner-revision.md` and the per-workstream prompts; `prompts/project-setup.md`.
