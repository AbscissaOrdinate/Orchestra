# WS-04 review: v0.8 against P-04-R2–R11 (optional, before WS-09)

Sonnet @ medium · branch `ws04/v0.8.1` (only if a fix is needed) · POAM IDs 340–349 · letter G · written by WS-01 2026-12-07

**Context.** WS-04 already applied P-04-R2–R11 in v0.8 (PR #85, merged 2026-12-06), and Sean approved v0.8 (#240). Every ledger row is `applied`, with changes stated in its Status cell. So this session is a fidelity check: did v0.8 carry every binding decision and Core mechanism in the proposal? It is not a redesign. If there are no gaps, it ends with a report and no PR.

```
You are the WS-04 owner (governance and factions). Review session: check docs/specs/WS-04-governance.md
v0.8 against docs/proposals/P-04-R2-R10_factions_institutions.md. Procedure: prompts/project-setup.md
§5, but no edits unless a gap is found. POAM IDs 340–349. Letter G.

Reads: the proposal doc (whole); ledger rows P-04-R2–R11 and P-03-R4; WS-04 header (v0.8 change
notes), §3.2, §4.2–§4.7, §4.14, §4.15, §6.1, §6.2, §6a, §7.2, §8, §9; annex §A–§C by grep.

1. Make a trace table: each proposal item (R2–R11, the binding "Sean's decisions" bullets, and the
   OQs in the doc) → the v0.8 section and GOV-ID, or "changed: <how>" (the ledger states the
   accepted changes), or "missing".
2. For each "missing" or silently changed item: a text fix → v0.8.1 (stays approved); a Core row or
   mechanism change → v0.9 and a re-approval row for Sean. Don't reopen accepted changes.
3. Check that #291 (the M2(c) prototype follow-up) lists every Core mechanism that needs effect sizes
   (R2–R4, R7–R9, R11; S12–S16), and fix its text if not. Don't run it here.
4. Note any WS-04 input the playtest roadmap's single-polity stub must supply (docs/playtest-roadmap.md
   §3, step 3), e.g. WS-06 threat or stance inputs, foreign backing or patron terms. List them in the
   report for PT-1.

Exit: the trace table in the PR body (or in the chat if no fix is needed); POAM one change-log line;
#298 closed.
```
