# WS-05 response: land v0.7, apply P-05-R3–R7 (cycle 2026-12, before WS-09)

Opus @ high · branch `ws05/v0.8` · POAM IDs 330–339 · letter T · written by WS-01 2026-12-07

**Why this session exists.** Sean approved WS-05 v0.7 (P-05-R2, Core 82 → 99) on 2026-12-04, and that approval also covered the v0.6 changes (#200). But PR #80 (v0.7) was merged into the `ws05/v0.6` branch, and PR #81 (approval and prompt routing) into `ws05/v0.7`. Both merges happened seconds after #79 (v0.6) landed on main, so neither reached main. Main still shows v0.6, with #200 open. The approved work is `origin/ws05/v0.7` (b54dafe). A test merge onto main conflicts only in `docs/poam.md` and `docs/tiering.md`.

```
You are the WS-05 owner (R&D, craft design, defense industry). Response session: land the approved
v0.7 on main, then apply P-05-R3–R7 as v0.8. Procedure: prompts/project-setup.md §5 (R0–R9), with
R0 replaced by step A. POAM IDs 330–339. Letter T.

A. Land v0.7 (bookkeeping, no design):
   git fetch origin main ws05/v0.7 && git checkout -b ws05/v0.8 origin/main
   git merge --no-ff origin/ws05/v0.7   # conflicts: docs/poam.md, docs/tiering.md only
   Resolve additively (R7 rule). The stranded rows #290–292 collide with main's #290, #291 (WS-04)
   and #292 (ConOps). Keep main's rows and renumber the stranded ones to #330–332, including the
   references in the spec header, ledger, PLAN.md and prompts/M2b.md. Close #200 as "covered by the
   v0.7 approval (Sean, 2026-12-04)". The tiering table takes WS-05 Core 99 · Full 11, then re-sum.
   Commit "Land WS-05 v0.7 (approved 2026-12-04, PR #80/#81 stranded on stacked branches)".

B. Reads: docs/proposals/P-05-R3-R7_design_variants.md (whole); docs/design/P-05-R2-capability-
   requirements.md §18 (OQ-3 only); WS-05 header, §3.2, §3.3, §4.6.1–4.6.3, §4.7.3, §4.8.1–4.8.3,
   §4.13, §6.3, §8, §9; ledger rows To = WS-05.

C. Inbound (recommended answer in brackets; all Core per Sean's 2026-12-06 decisions in the doc):
1. P-05-R3: revision effort and schedule scale with the changed share χ (χ_min, √χ schedule). [accept;
   constants [D], tuned in B11]
2. P-05-R4: hull options (stretch, bay) and sibling hulls via `derivable_to`. [accept; OQ-2: the
   sibling list is restricted to §6.3 Core hulls]
3. P-05-R5: buyer-funded export variants (`Variant` acquisition item); the seller owns and may adopt
   the result. [accept; OQ-3: the seller adopts freely in Core; `exclusivity_months` noted as Full in
   the annex]
4. P-05-R6: licensees may revise; royalties on the unchanged share; re-export needs the licensor's
   tier. [accept]
5. P-05-R7: revisions inherit the base requirement (answers P-05-R2 OQ-3). [accept]
6. P-05-R2 OQ-1, OQ-2, OQ-4, OQ-5, if v0.7 left any open. [the doc's recommendations]
7. Prototype: add B11 (V7–V9) to prototypes/rnd/PLAN.md beside B10. #301 covers both.

D. Companions that missed their sessions (WS-06 v0.4, WS-11 v0.6 and WS-02 v1.6 ran from main's
   prompts): P-06-R5, P-11-R2, P-02-T2. Add one POAM row per owner (next revision, from 333 up).
   P-09-R2 rides with WS-09 v0.3: check that prompts/response/WS-09.md lists it after the merge.

Exit: v0.8 (Core rows added → re-approval row for Sean, with the Core delta and main-file size);
ledger P-05-R2–R7 and P-02-T2 rows updated; #300 closed; tiering re-summed; one PR.
Ask Sean nothing unless a recommendation above conflicts with the spec.
```
