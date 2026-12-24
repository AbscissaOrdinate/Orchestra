# Playtest roadmap: core triad + force design

| Field | Value |
|---|---|
| Status | Proposed (WS-01, 2026-12-07). Sean decides in POAM #297; until then it does not change the ConOps §10 order |
| Owner | Sean (player and judge); WS-01 (plan) |
| Scope | One player polity: economy (WS-03), governance (WS-04), R&D and craft design (WS-05), force design (WS-11) |
| Out | Other polities as actors (AI, diplomacy, intelligence), combat, space, resources beyond a fixed price path, the map screen |

Tags: [V] checked in the repo, [R] recalled, [D] design choice.

## 1. Why playtest before the full slice

The current order (ConOps §10) reaches a human-playable build only at M7–M8, after every AI, macro and multi-polity path is built and gated. Until then, nobody has played. A playtest earlier tests the decision surface: what you decide, how often, what you see, and whether cause and effect read. The design can still change cheaply at that point, before M5/M6 code and the AI policies copy the player's decisions (ConOps P-12).

The playtest answers these questions. Each is something a batch run can't tell you:

| # | Question | Evidence to log |
|---|---|---|
| Q1 | **Decision load.** How many decisions per turn are interesting, and how many are chores? | Orders per turn, time per turn, orders left at default |
| Q2 | **Legibility.** Can you explain why GDP, legitimacy or a project's cost moved, using the breakdowns? | `why` queries per turn; your "I don't get it" notes |
| Q3 | **Real trade-offs.** Do guns vs. butter vs. research vs. debt feel like dilemmas, with no dominant budget? | Budget shares over time; your notes on "obvious" moves |
| Q4 | **Uncertainty.** Is R&D variance exciting or arbitrary? Do you trust the P50/P80 estimates? | Project overruns vs. your expectation; cancellations |
| Q5 | **Pacing.** Monthly turns or advance-to-interrupt? Which interrupts fire too often or too rarely? | Ticks per advance, interrupts by kind, cap hits |
| Q6 | **Delegation.** What do you hand to Auto first? That subsystem is the slog candidate | `SetDelegation` orders with tick and subsystem |
| Q7 | **Failure.** Do debt crises, unrest and coups feel earned and foreseeable? | Warning notifications before each crisis; your notes |
| Q8 | **Force design.** Does designing and buying forces under a budget, with no war, still matter? | Force potential vs. threat; your notes |

## 2. Phases

| Phase | What | Built from | Turn | Throwaway? |
|---|---|---|---|---|
| **PT-0** | Prototype playtest: a text harness over the coupled Python models | `prototypes/economy` + `prototypes/governance` (coupled in `run_coupled.py` [V]), `prototypes/rnd`, a forces budget stub | Quarter or year [D] | Yes (the findings stay) |
| **PT-1** | Rust single-polity sandbox with a text console: the real playtest | sim-core after M4f/M4g, the player-path parts of M5 and M6, `orchestra play` | Month, with advance-to-interrupt | No: everything except the stubs and the console is M5/M6 code |
| **PT-2** | The same scripts on the M7 UI (in-scope screens only) | M7 subset | Month | No |

PT-0 is cheap and early, and it tests the loops: are the fiscal and political dilemmas interesting at all? PT-1 tests the actual design, including the R&D projects, templates, interrupts and delegation. PT-2 tests whether the UI makes the same game legible. Skip PT-0 if the M2 prototypes are judged too far from the specs to be worth playing. The cost is that the first feel signal comes only after M5-lite.

## 3. Steps

### PT-0: prototype playtest (now, parallel to WS-09 and WS-10)

1. **Decide the playtest plan** (#297: D1–D5 in §5).
2. **Harness session** (Claude Code, #299). Build `prototypes/playtest/play.py`:
   - It calls the coupled economy and governance step and the R&D belief/project model once per turn.
   - Forces stub [D]: force potential = f(cumulative procurement, O&S funding) against an exogenous threat curve, enough to make the defense line a real claim on the budget.
   - Commands: `budget`, `tax`, `rnd fund <domain>`, `buy <n>`, `why <var>` (the prototypes' contribution terms), `next [n]`, `note <text>`.
   - It logs every turn to `prototypes/playtest/out/<session>.jsonl`. No new dependencies beyond NumPy.
3. **Play** three scripts (§4), about 1–2 h each, and fill in the end-of-session survey.
4. **Triage** (WS-01 chat): turn the notes into findings, and the findings into P-xx rows on WS-03/04/05/11 or a WS-09 note. Write it up in `prototypes/playtest/FINDINGS.md`.

### PT-1: Rust single-polity sandbox

5. **Settle specs.** Finish the current wave work that touches scope:
   - WS-05 lands v0.7 and applies v0.8 (`prompts/archive/response-2026-12/WS-05-variants.md`).
   - WS-04 review (optional, `prompts/archive/response-2026-12/WS-04-review.md`).
   - WS-09 v0.3.

   PT-1 does **not** wait for the WS-10 G1/G2 plan, because no gate applies to a single-polity build.
6. **M4f/M4g** (#135, #30): notifications, delegation, run end and recorder. These are prerequisites for interrupts, `why` and logging.
7. **Playtest setting and stubs** [D] (#299 follow-up, WS-01 with owner sign-off). Add `content/settings/playtest/`:
   - **Polity and regions:** one polity on a handful of regions, enough for bases and demography. This is a pure data setting (SYS-007). The polity uses **Atlantica**'s 1955 start data (a Core playable polity, ConOps D-20); a second script may use Donovia's. Crewed space (D-19) stays out of PT-1 with the rest of space.
   - **Rest-of-world stub:** a scenario input series for what the in-scope specs read from other polities and WS-06/07/08c. That covers partner demand, import and commodity prices (WS-03 §3.10), `threat[j]` and alignment (WS-04 §3.2), and stance (WS-11). It goes through the existing stub layer (`crates/sim-core/src/stubs.rs` [V]).
   - **Owner sign-off:** each owner confirms its stubbed inputs by grep of §3. The WS-04 review step 4 does this for WS-04.
   - **Alternative:** one macro "rest of world" polity, used only once the macro path exists (later).
8. **Content subset**:
   - #35, the Core R&D tranche (WS-05 §6.3).
   - #54, the Core force tranche (WS-11 §6.4). The playtest needs only the 1955–1980 rows.
9. **M5-lite, player path** (one PR per spec, graded):
   - **WS-03:** the high-fidelity economy for one polity.
   - **WS-04:** factions, institutions, elections, reform and coups.
   - **WS-05:** science, projects, design, domestic production and contractors.
   - **Deferred to full M5:** macro polities, the AI policies (`AiPolicy`), and the market, licensing and export paths.
   - **Delegation in PT-1:** Manual and Advisor only, unless an `AiPolicy` already exists for that subsystem.
10. **M6-lite, forces player path** (WS-11):
    - **In:** templates and versions, procurement lines and deliveries, manpower and readiness, basing capacity, munitions stocks, strategic forces as stockpile and credibility.
    - **Out:** deployment beyond posture, combat and consumption.
11. **Text console**:
    - **Command:** `orchestra play <scenario>` in `crates/cli`, with no new dependencies. It renders the in-scope WS-09 Core screens as text tables:
      - S-DSK-1, 2 and 4;
      - S-TRS-1 to 4;
      - S-GOV-1 to 4;
      - S-RND-1 to 4;
      - S-FRC-2, 3, 6 and 7.
    - **Commands:** `show <screen>`, order entry, `why <var>` (explain API, SYS-004), `advance [n | interrupt]`, `delegate`, `note`, `save`.
    - **Logging:** the Recorder (ARC-111) plus the `note` stream give the §1 evidence.
    - **Sign-off:** WS-09 signs off the text mapping as one P-09 row.
11a. **Read-only HTML views** (proposed 2026-12-24 at Sean's request; P-09-R10, P-02-R8; POAM #711–#714). `orchestra play --dash <dir>` writes the console's screens as one self-refreshing HTML page beside the terminal, from the same own-and-public data, with no orders taken from the page. Tier A (headline strip, S-TRS-1 with series, S-GOV-1, S-DSK-1, S-DSK-2, breakdown annex) is the PT-1 target; Tier B adds S-TRS-2/3, S-GOV-3, S-RND-1/2, S-DSK-4. Reason: in PT-0, orders and state stayed in the terminal and were hard to read (`prototypes/playtest/FINDINGS.md` Q2). Applies only once WS-09 and WS-02 accept the rows.
12. **Play** the three scripts again, plus one 1955–2000 long run with delegation allowed. Then survey and triage, as in steps 3–4.

### PT-2: UI playtest

13. After the M7 subset of the same screens, replay the scripts and compare the logs with PT-1. Only legibility and load should change.

**Proposed order** (#297 D1). The ConOps today runs: response waves → WS-10 gates → M4f/M4g → M2 → M5 → G1 → M6 → G2 → M7 → M8. Proposed:

response waves → PT-0 (parallel with the WS-10 gates) → M4f/M4g → M2 freeze → M5-lite + M6-lite (player path) + console → **PT-1** → M5 rest (macro, AI) → G1 → M6 rest → G2 → M7 → **PT-2** → M8

- **Cost:** G1 moves later by the size of M6-lite, which is forces before the triad gate.
- **Gain:** playtest findings change the specs before the AI and macro paths copy them.
- **Risk:** single-polity play can't show multi-polity loops, but G1/G2 still catch those.

## 4. Session scripts

Every script uses the playtest setting, starts in 1955 with a fixed seed, and ends at the year shown or at a collapse.

| Script | Start state [D] | Goal you play for | Stresses |
|---|---|---|---|
| S-A Steady state | Median democracy, debt 40% of GDP, flat threat | Reach 1975 with growth ≥ trend and no crisis | Q1, Q2, Q5 |
| S-B Fiscal stress | Debt 90%, inflation 8%, fragile coalition | Stabilize without losing power by 1970 | Q3, Q7 |
| S-C Buildup | Threat rising from 1960 | Match the threat by 1975 within a 6% defense share, using your own designs | Q4, Q8, Q6 |

**End-of-session survey** (1–5, plus one line each): fun · understood why things happened · decisions mattered · time well spent · would play another 20 years. Also: the most annoying moment, the most interesting decision, and the first thing you'd delegate.

## 5. Decisions for Sean (#297)

| # | Decision | Recommendation |
|---|---|---|
| D1 | Adopt the phases and the order change in §3 | Adopt. Record it in ConOps §10 and add POAM milestones PT0, PT1 and PT2 |
| D2 | Run PT-0 | Yes, if you can spare one harness session and three play sessions; it is the cheapest signal |
| D3 | P-05-R2 requirements and competition in PT-1, or the sole-source `StartDesign` path first | Sole-source first; requirements in a PT-1b. They are a large Core block, and the playtest can tell whether the full path earns its decision load |
| D4 | PT-0 turn length | Quarterly: monthly is too fine for the prototypes' outputs, and yearly hides the political dynamics |
| D5 | Rest of world | Exogenous series through the stub layer (no macro code). Switch to a macro polity when M5's macro path exists |

## 6. Your checklist

- [ ] Merge PR #93 (ConOps v0.7) and the PR carrying this roadmap.
- [ ] Decide #297 (D1–D5).
- [ ] Run `prompts/archive/response-2026-12/WS-05-variants.md` (lands your approved v0.7 and applies P-05-R3–R7), then approve v0.8.
- [ ] Optional: run `prompts/archive/response-2026-12/WS-04-review.md`.
- [ ] PT-0: run the harness session (#299), play S-A, S-B and S-C, and fill in the surveys.
- [ ] WS-01 triage chat on the PT-0 notes, and approve the resulting P-xx rows.
- [ ] WS-09 v0.3, then M4f/M4g.
- [ ] Approve the playtest setting and stub list (step 7).
- [ ] M5-lite, M6-lite and the console (graded PRs). You review each grader report.
- [ ] PT-1: play the scripts and the long run, then triage.
