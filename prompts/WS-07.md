# WS-07 — Combat · Phase A kickoff

Prerequisites: WS-02 v1.3 ✓; salvo note v0.3 ✓; WS-11 Draft v0.3 (the contract side); WS-05 Draft v0.4 (`DesignStats`). **Before starting, commit the Lanchester note to `docs/research/lanchester-model.md`.** WS-11 cites it (P-11-L1, §4.1, §7), but it isn't in the repo yet. Model: Opus, high effort for the kernel derivations; medium otherwise.

```
Workstream WS-07 — Combat for Orchestra (repo AbscissaOrdinate/Orchestra, synced).

Read first:
- docs/conops.md (§3 combat/munitions rows, §5 P-4/P-10, §6 combat row, SYS-009)
- docs/research/salvo-model.md (all) and docs/research/lanchester-model.md
- docs/specs/WS-11-force-design.md (§3.5 combat contract, §4.7.3 postures, §4.8 losses in R6b, §4.13 potential index and matchup_k, §8 P-07b/P-07-F1/P-07-F2, OQ-F7)
- docs/specs/WS-05-rnd.md (§3.6 DesignStats, §4.6.6, §8 P-07a, P-SAL)
- docs/specs/WS-08b-space.md (§4.9.6–4.9.8 positions, co-location, reach, Δv maneuver, §8 P-07a)
- docs/specs/WS-02-architecture.md (§3.3 R6/R6b, ARC-024, §5 budget)
- docs/specs/README.md

Objective: produce docs/specs/WS-07-combat.md (CBT- requirements). It turns the two research notes into one spec. Combat is auto-resolved and operational; there is no tactical layer.

Agree, and pin down as requirements:
1. Input contract: WS-07 consumes only `combat_view`/`UnitCombatView`, `base_view` and `isr_coverage` (P-07b). Salvo fields come from salvo §8.1–8.5; ground fields from `GroundStats { o[w], c[t], mobility, frontage }`.
2. Parameter-level hooks (P-07-F1): s = N only; r = employable fraction; y → magazine depth and sortie rate (salvo) and fire rate g(y) ≤ 1.05 (Lanchester); q(x) → hit, intercept and kill efficiency. This replaces salvo §8.1's ρ = readiness × supply.
3. Engagement generation from postures (WS-11 §4.7.3) and positions: Earth regions and edges (WS-08a), space co-location and Transit rules (WS-08b P-07a). Covers the cross-domain cases (air vs. ship, missile battery vs. aircraft, spacecraft vs. facility), and which kernel each pairing uses.
4. Kernels: stochastic salvo with hard and soft kills, munition classes and lots (≤ 2 per class, ConOps v0.5), slim EW, subsurface; Lanchester square/linear for ground; rotary and ground-effect target classes (WS-05 P-07a).
5. Outputs: `EngagementRecord` per unit (Δs, destroyed, captured_by, munitions spent by class and lot, CM spent, hits) and per base (Δdamage, captured_by), plus region control changes (P-07b). WS-07 writes `engagements` only (ARC-024).
6. Region control (OQ-F7): who decides `controller(region)`, and how.
7. A deterministic mean-field `forecast` mode of both kernels (P-07-F2), for WS-11 `matchup_k` calibration and AI forecasting.
8. Content matrices WS-07 owns (salvo §8.6), the performance budget against WS-02 §5, and a macro-tier reduced form.

Decisions to make:
1. Round structure and time step within a monthly tick (how many salvo rounds, how ground combat is paced)
2. The engagement generator: who meets whom, and when combat is joined vs. avoided
3. Cross-domain pairing rules and kernel selection
4. Region control rule (OQ-F7)
5. The forecast fidelity vs. cost trade-off, and how it's validated against the stochastic kernel

Working method: options → trade-offs → recommendation; at most 5 questions; tag values [V]/[R]/[D]; keep it thin per ConOps. Write changes to other specs as P-xx proposals (WS-02, WS-11, WS-05, WS-08b, both notes); don't edit them.
Deliverables: spec on a branch with a PR; a prototype plan (prototypes/combat/) covering kernel checks against the Armstrong closed forms, forecast-vs-stochastic error, and historical-style sanity cases; POAM updated.
Done when: every CBT- requirement is testable, and WS-11 can confirm P-07b/F1/F2 with no open contract items.
```
