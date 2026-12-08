# M2(b) — Finish the R&D prototype · code-session prompts

Finishes POAM #34 per `prototypes/rnd/PLAN.md`. Already done: B1, B3 and B2-lite (`RESULTS.md`). Run it as **four sessions, one PR each**, in order (M2b-4 added 2026-12-04 for WS-05 v0.7, POAM #332; B11 added 2026-12-07 for WS-05 v0.8; both now POAM #301). B2 → B4 sets the AI defaults that B5 and B9 use (PLAN §4).

| Session | Scope | Model | Closes |
|---|---|---|---|
| M2b-1 | `science.py`; full B2 time loop (project loop with the §4.2.5 counts rule, gate evidence, decade fans); B4 kill-policy and gate-response sweep; choose θ_kill and M_pause | Opus, medium (tuning judgment) | RND-012 (incl. the gate-evidence row, now N/A), RND-013 full, PLAN §5 steps 3–4 |
| M2b-2 | B5 portfolio (uncoupled and coupled `M_s`), `production.py` + B6, B8 spec churn; tune κ_d, τ_p, `e_ref`, B_slot | Opus, medium for B5; Sonnet for B6/B8 | RND-104, the §7 batch-stability rows, RND-065/066/069–071, RND-037 |
| M2b-3 | `market.py` + B7, `contractors.py` + B9; freeze; rerun everything on 3 new base seeds; write back to WS-05 §4; final `RESULTS.md` | Sonnet, medium | RND-080/081/084/085/088, RND-040–044, PLAN §5 step 6 |
| M2b-4 | B10 capability requirements (WS-05 v0.7 §4.13): `requirements.py`; extend `contractors.py` with the §4.8.5 draws and bid generation; V1–V4 fixtures; tune §4.6.3 item 7, the §4.5.3 margin term, the §4.8.5 draws and the §4.13.4 value weights. Then B11 design variants (WS-05 v0.8): V7–V9; tune χ_min, the √χ schedule and the option multipliers; write back to WS-05 | Opus, medium (tuning judgment) | RND-110–126 and RND-130–135 prototype checks, RND-126, RND-136 |

Grader: run spec-grader against the RND IDs each session closes (Opus grades M2b-1 and M2b-2). Each session can run in parallel with M4d, M4e and WS-06; it only touches `prototypes/rnd/` and WS-05 §4.

## Prompt (fill in `<SESSION>`, `<SCENARIOS>`, `<IDS>`)

```
Continue the M2(b) R&D prototype for Orchestra: session <SESSION>, scenarios <SCENARIOS>, requirements <IDS>.

Read first: CLAUDE.md; prototypes/rnd/PLAN.md (all, esp. §4 rows for <SCENARIOS> and §5 tuning procedure); prototypes/rnd/RESULTS.md and FINDINGS.md (what's done and decided); docs/specs/WS-05-rnd.md (current version: §4 parameters, the RND rows for <IDS>, §7 verification); the POAM rows that mention M2(b).

Before coding, post a short plan: the modules you'll add or change, the metric and pass criterion for each scenario, the runtime estimate at full batch size (200 worlds × 1,260 ticks unless the PLAN says otherwise), and any spec ambiguity. If something in the spec is ambiguous or a criterion looks unreachable, stop and ask me. Don't silently change criteria.

Rules:
- Same conventions as the existing code: vectorized over a leading worlds axis, helpers at the bottom of each script, keyed streams via `truth.keyed_u` (ARC-034 semantics), params only in `params.py`, tests in `test_rnd.py` named after RND IDs.
- Keep the stubs (`stubs.py`) as PLAN §3 defines them. Don't model WS-03/04/06 beyond that.
- Tuning: change only the parameters the PLAN §5 step names for these scenarios. Record each change with its old → new value and the evidence in FINDINGS.md.
- Write tuned values back to WS-05 §4 (tag stays [D], note "tuned M2(b)"). If a finding needs a structural change to the spec (an equation or requirement, not a value), write it as a numbered finding S-n in FINDINGS.md for the WS-05 owner instead of editing the spec.
- `report.py` regenerates RESULTS.md with a per-seed pass/fail table and the PLAN's plots for these scenarios. Commit only summary tables and plots, not `out/` data.

When done: pytest passes; report.py output is committed; run spec-grader on <IDS>; update POAM #34 (status, hours spent) and the change log; open a PR citing <IDS> and listing every tuned parameter.
```

Fill-ins:
- **M2b-1:** `<SCENARIOS>` = B2 (full), B4 · `<IDS>` = RND-012, RND-013 (plus the gate-evidence row of RND-012)
- **M2b-2:** `<SCENARIOS>` = B5, B6, B8 · `<IDS>` = RND-104, RND-065, 066, 069, 070, 071, RND-037, plus the WS-05 §7 batch-stability rows
- **M2b-3:** `<SCENARIOS>` = B7, B9, then the freeze and 3-seed rerun of B1–B9 · `<IDS>` = RND-080, 081, 084, 085, 088, RND-040–044, and every exit criterion in PLAN §1
- **M2b-4:** `<SCENARIOS>` = B10 (V1–V4 and the KPP sweep), then B11 (V7–V9) · `<IDS>` = RND-110–126 and RND-130–136 (RND-126 and RND-136 are the batch rows); the B1–B9 freeze is not reopened
