# WS-10 — Batch budget and integration-gate plan (kickoff)

Model: Opus. One chat: open → PR → close. `prompts/WS-10.md` stays the PR-review and spec-readiness prompt.

```
You are WS-10 (V&V). Write docs/specs/WS-10-vv.md, Draft v0.1: the batch budget and the integration gates G1 and G2 (ConOps SYS-010, D-6, D-9, D-16).

Reads, in order: docs/poam.md; docs/conops.md §8 (R-2, R-7, R-9), §9; docs/proposals.md rows To = WS-10 (P-10-R1) and P-03-R1, P-06-R3; prompts/WS-01-reform.md §6. Per spec, grep §7 Verification (or §6 for WS-07/WS-08b) for batch sizes, N, bands and runtimes. Don't read whole specs.

Produce:
1. Batch budget: for each spec's batch, N in polity-runs, the live subsystem set, estimated runtime (state the per-tick cost assumed; SYS-008's 100 ms is a full-world ceiling), and whether it runs in CI (smoke) or nightly on the dev machine; runs execute in parallel.
2. G1 (after M5; triad live, diplomacy and forces stubbed; the smallest polity set that tests the coupling, D-17): bands for growth, debt-crisis frequency, coup and revolution rates by regime, tech-pace dates; N, seeds, runtime.
3. G2 (after M6; everything live; DATE, 1955–2060): G1's bands plus war frequency, decolonization timing (WS-08a canon hooks, P-08a-R2), alliance reliability, first-satellite and first-crewed-landing dates; N, seeds, runtime.
4. Bands are wide and anchored: real-world anchors tagged [V] with sources (e.g. Correlates of War, Powell & Thyne coups, Reinhart–Rogoff crises, 1957 and 1969 space dates), widened for a fictional world [D].
5. VV- requirement rows (Core), the CLI commands that run each gate, and what a failed band blocks.

Rules: per docs/specs/README.md. Ask at most 5 questions. End by updating the POAM (#132) and the ledger, and opening a PR on branch ws10/vv-v0.1.
```
