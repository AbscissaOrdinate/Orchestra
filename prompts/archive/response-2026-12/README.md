# Response cycle 2026-12 — closing the reform before M2–M4

> Archived 2026-12-24. Specs and the ledger that cite `prompts/response/WS-NN.md` or `README.md` for cycle 2026-12 mean the files in this folder. Current plan: `prompts/response/README.md`.

Written by WS-01 on 2026-12-02 from `docs/poam.md`, `docs/conops.md` and `docs/proposals.md` at main `e89232d` plus the unmerged WS-08c v0.2 branch. The procedure every session follows is `prompts/project-setup.md` §5; each `WS-NN.md` here holds only that workstream's rows.

**State.** Every owner revision from the reform has run except WS-10's (gate plan, #132). 54 ledger rows are open: 52 proposed and 2 accepted (P-03-G1/G2, prototype only, handled in #166). By target: WS-02 13, ConOps 8, WS-06 7, WS-10 6, WS-05 5, WS-03 4, WS-04 3, WS-07 2, WS-08b 2, WS-11 2, WS-08a 1, salvo note 1. Seven spec drafts wait on Sean (WS-03, 04, 05, 06, 08a, 08b, 08c). WS-08c v0.2 is PR #76 (open); this PR stacks on it.

## 1. Execution order

Merge the PRs in a wave in the order listed. Sessions within a wave can run in parallel: each one has its own POAM ID block and proposal letter (§3), so the only conflicts are additive POAM and ledger lines (rule in `project-setup.md` §5).

| Wave | # | Session | Prompt | Model @ effort | Needs first | Branch |
|---|---|---|---|---|---|---|
| 0 | — | Sean: merge PR #76 (WS-08c v0.2), then this PR; answer §2 (blank = default) | — | — | — | — |
| 1 | 1 | WS-05 v0.6: Core flags for WS-08c (P-05-K1, **blocks #35**), S-12 values, UI query. **Done:** PR #79; then v0.7 (P-05-R2 capability requirements, PR #80, approved 2026-12-04), whose companions P-06-R5, P-11-R2 (wave 1), P-09-R2, P-02-T2 (wave 2) are routed into those prompts | `WS-05.md` | Opus @ medium | S3, S7 | `ws05/v0.6`, `ws05/v0.7` |
| 1 | 2 | WS-06 v0.4: 7 inbound rows (SubsystemSet, sightings, unification pairs…), M2(g) plan | `WS-06.md` | Opus @ high | S4 | `ws06/v0.4` |
| 1 | 3 | WS-03 v0.9: resource funded fractions (P-03-K1), UI note | `WS-03.md` | Opus @ medium | S1 | `ws03/v0.9` |
| 1 | 4 | WS-11 v0.6: contact log (P-11-U1), ROE text (P-11-C7), M2(e) plan | `WS-11.md` | Opus @ medium | — | `ws11/v0.6` |
| 1 | 5 | WS-04 v0.7: `gate_preview`, `Institutions.preset`, gate text | `WS-04.md` | Sonnet @ high | S2 | `ws04/v0.7` |
| 1 | 6 | WS-08b v0.7: `spc.*` kinds, Core capability flags | `WS-08b.md` | Sonnet @ high | S6 | `ws08b/v0.7` |
| 1 | 7 | WS-08a v0.6: display geometry, flags, identity colors (P-08a-U1) | `WS-08a.md` | Sonnet @ high | S5 | `ws08a/v0.6` |
| 1 | 8 | WS-07 v1.2: `report_as_seen`, salvo note close-out, M2(f) plan | `WS-07.md` | Sonnet @ medium | — | `ws07/v1.2` |
| 2 | 9 | WS-02 v1.6: every P-02 row (13 open now, plus any wave 1 adds) | `WS-02.md` | Opus @ high | Wave 1 merged | `ws02/v1.6` |
| 2 | 10 | WS-01 ConOps v0.7 and housekeeping (8 P-CON rows, #134) | `WS-01.md` | Sonnet @ medium | S1, wave 1 merged | `ws01/conops-v0.7` |
| 2 | 11 | WS-09 v0.3: OQ-UI-8, answers to the U-proposals | `WS-09.md` | Sonnet @ medium | S8, wave 1 merged | `ws09/v0.3` |
| 2 | 12 | WS-08c v0.2.1: only if S6 or wave 1 changed its contract | `WS-08c.md` | Sonnet @ medium | S6, #3, #1 | `ws08c/v0.2.1` |
| 3 | 13 | WS-10 v0.1: batch budget and gates G1/G2 (6 inbound rows); the last reform pass | `WS-10.md` | Opus @ high | S1, S2, S4, wave 2 merged | `ws10/vv-v0.1` |
| 3 | 14 | WS-10 readiness sweep over every spec changed in waves 1–2 | `WS-10.md` §B | Sonnet @ medium | #13 | none (report) |

Model rule: Opus for new contracts, AI and gate design; Sonnet for text-level, registration and housekeeping. Effort: high when a session settles cross-spec interfaces, medium otherwise (`project-setup.md` §5).

**Then return to M2–M4** (in this order; the first three don't depend on each other):
1. M4f + M4g (#30, #135, #78, #82, #37): implement WS-02 v1.5 **and** v1.6 in one format bump, so the fixture is regenerated once. `prompts/M4.md`.
2. M2(b) M2b-2/M2b-3 with #146 and the WS-10 follow-ups (#34), then B10 (#332, capability requirements; after B3 and B8). `prompts/M2b.md`.
3. M2(a) P4–P5 with #166, then M2(d) (#25), then M2(c) #164, #112, #113.
4. Content: `content/core/rnd/` (#35, after P-05-K1; then #202, the v0.7 requirement content), then `content/core/force/` (#54).
5. M2(e) (#53), M2(f) (#71, #174), M2(g) (#104, #140): the plans are updated in wave 1.

M5 starts only after #77 (the M5 Phase B prompt), which needs WS-03/04/05 approved and M2(a)–(c) frozen.

## 2. Sean's decision packet: answered 2026-12-02

Owners record approvals in their spec headers ("Approved vX.Y, Sean 2026-12-02") during their wave session.

Write the answer in the last column, or say "defaults" in one message. A blank cell means the recommendation is taken.

| # | POAM | Decision | Recommendation | Answer |
|---|---|---|---|---|
| S1 | #165 | Approve WS-03 v0.8 (PR #70, merged as draft) | Approve. P-03-K1 lands as v0.9 text and doesn't reopen the approval | Recommendation (Sean, 2026-12-02) |
| S2 | #159 | Approve WS-04 v0.6; accept the ≈ 134 KB main file | Approve; accept the size (same reasoning as WS-03 and WS-11: no Full text left to move) | Recommendation (Sean, 2026-12-02) |
| S3 | #145 | Re-approve WS-05 v0.5; accept the 127 KB main file | Approve; accept the size. v0.6 adds 3–4 Core lines (P-05-K1), shown in its PR | Recommendation (Sean, 2026-12-02) |
| S4 | #139 | Approve WS-06 v0.3 (DIP-110–113, 120–123, 130; Full DIP-085, 086, 114) | Approve | Recommendation (Sean, 2026-12-02) |
| S5 | #128 | Approve WS-08a v0.5: 8 latent colonies (alternative: fold Kasaira into Outremer, 54 polities), the provisional names, `ai_high` = 3 | Approve as drafted | **Approved, except `ai_high`: Core = 5 (D-17a)**; 3 for tests and smoke; `default_high` = Donovia, Ariana, Olvana, Himaldesh, Atlantica, Hesperia, Hinode, Lorande |
| S6 | #143 | Re-approve WS-08b v0.6; approve WS-08c v0.2; OQ-RC1 (Earth `ExtractionRights`: the holder takes the whole rent, or the host keeps its royalty) | Approve both; OQ-RC1 holder takes all (the default; revisit with concessions after M8) | Recommendation (Sean, 2026-12-02) |
| S7 | #34 | M2(b) S-11: should a gate hint prove viability (LR 10⁴, like gate events) or stay ambiguous with false hints? S-13: paused or `Blocked` projects hold no slot | S-11: make it conclusive (simpler, matches S-3). S-13: hold no slot. (S-12 is settled by WS-06 v0.3; WS-05 sets the values via P-05-D2) | Recommendation (Sean, 2026-12-02) |
| S8 | #187 | OQ-UI-8: split the Treasury desk into Bulletin, Budget, and Taxes and distribution | Adopt | Recommendation (Sean, 2026-12-02) |
| S9 | #170 | Countervalue game end: owner and tier | WS-01 owns it with the run-end conditions (P-CON-U3); Full, unless WS-10 finds G2 needs it | Recommendation (Sean, 2026-12-02) |
| S10 | P-CON-U1 | Symbology: APP-6 via milsymbol instead of MIL-STD-2525 | Accept (WS-09 v0.2 is built on it) | Recommendation (Sean, 2026-12-02) |

**Sean's own actions, not blocking any wave:** #133 paste the Project instructions from `prompts/project-setup.md` §1–§2; #28 attach the ODIN pages; #154 collect DATE flags; #37 Windows hash check after M4f.

## 3. Reservations (avoid parallel collisions)

| Session | POAM IDs | Issuer letter for new proposals |
|---|---|---|
| WS-01 (this PR) | 193–199 | R |
| WS-05 | 200–209 | T |
| WS-06 | 210–219 | D |
| WS-03 | 220–229 | E |
| WS-11 | 230–239 | F |
| WS-04 | 240–249 | G |
| WS-08b | 250–259 | S |
| WS-08a | 260–269 | W |
| WS-07 | 270–279 | C |
| WS-02 | 280–289 | A |
| WS-01 ConOps | 290–299 | R |
| WS-09 | 300–309 | U |
| WS-08c | 310–319 | K |
| WS-10 | 320–329 | V |
| WS-05 v0.8 (`WS-05-variants.md`) | 330–339 | T |
| WS-04 review (`WS-04-review.md`) | 340–349 | G |
| WS-01 crewed space + playable set (`WS-01-crewed-playable.md`) | 350–359 | R |
| WS-05 crewed (`crewed-playable.md`) | 360–369 | T |
| WS-08b crewed | 370–379 | S |
| WS-08a playable + hooks | 380–389 | W |
| WS-11 crew (text) | 390–399 | F |
| WS-04 prestige | 400–409 | G |
| WS-06 crewed ladder | 410–419 | D |
| WS-09 start screen + crewed display | 420–429 | U |
| WS-02 `spc.*` registration | 430–439 | A |
| WS-10 v0.2 | 440–449 | V |
| WS-08c v0.3 (realism review; WLD-120–129 reserved too) | 450–459 | K |
| WS-01 tax levers (`P-03-R5-R10_tax_regulation_levers.md`) | 470–479 | R |
| WS-01 public ownership (`P-03-R11-R14_public_ownership.md`) | 480–489 | R |
| WS-01 M4 plan | 490–494 | R |
| WS-02 v1.7 | 495–499 | A |
| M4f/M4g/M4h code | 500–509 | — |
| WS-01 voter behavior (`P-04-R16-R18_voter_behavior.md`) | 510–519 | R |
| WS-01 operational logistics (`docs/research/operational-logistics.md`) | 540–549 | R |
| WS-01 production capacity (`docs/proposals/P-05-R11-R13_production_capacity.md`) | 550–559 | R |

Proposal IDs keep the existing pattern `P-<target>-<issuer letter><n>`, continuing after the issuer's highest number in the ledger (e.g. WS-06's next is `P-02-D5`).
