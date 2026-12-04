# M2(g) — Diplomacy and AI prototype plan

Workstream WS-06 · Spec: `docs/specs/WS-06-diplomacy-ai.md` (Draft v0.4; v0.3 approved) · Language: Python 3 + NumPy (+ matplotlib) · Same conventions as `prototypes/combat/PLAN.md`: vectorized over a leading `runs` axis where possible, PCG64 generators per (run, purpose), every [D] constant in `params.py` with its spec section, helper functions at the bottom of each script.

**v0.4 update (2026-12-04, POAM #140):** rebel support and `Subversion` detection (spec §4.14, DIP-120–123); the player as an all-Auto polity in A2 (DIP-113); Core scale player + 5 high-fidelity AI with every other polity on the Core macro rules (D-17a; tests and smoke at `ai_high` 3); a DIP-102 check that the Core macro default (no macro treaty initiative, no `Align` aims) doesn't freeze alliances; sightings as a unit oracle (§4.5.4, DIP-045); scenarios mapped to the spec §7.2 batch table. The v0.2 base case (all 47 polities on high-fidelity rules) is now the upper-bound scenario A5.

## 1. Goal

Show that the WS-06 rules give a plausible world over 1955–2060: wars that are neither constant nor absent, alliances that hold most of the time and sometimes fail, nuclear powers that avoid fighting each other, and crises that mostly end without war. Show that the information mechanisms (beliefs, crisis signaling) are what drive war, then tune the §4 [D] constants before the Rust port (P-9).

Exit criteria:
1. Every §7.2 band in the spec holds over N = 200 runs at three base seeds in A2 (the Core configuration), or each miss is explained and a parameter is retuned (written back with tags) or recorded in spec §9.
2. Ablations A6 pass (DIP-104): without crisis signaling war onsets rise ≥ 20%; with perfect beliefs they fall ≥ 30%.
3. Unit oracles pass for DIP-010, 030, 033, 040, 041, 045, 051, 055, 059, 120 and 121 (exact formulas, or rates within 3 SE).
4. DIP-102 holds in A2 with the Core macro default; A5c (macro treaty initiative on, annex §A2) is reported beside it (§4).
5. One 105-year run takes under 60 s in Python, so the 200-run batch fits a working session.

## 2. Model scope (what is stubbed)

The prototype runs WS-06 at full rule depth on stubbed neighbors. It is a diplomacy sandbox, not a coupled world.

| Neighbor | Stub | Source of the stub's numbers |
|---|---|---|
| Polities, map, alliances, claims, subjects, stance | read from `content/settings/date/` and `content/maps/earth/` (a 30-line RON reader for these files): 55 polities incl. the 8 latent colonial polities (WS-08a v0.5, WLD-026), 20 claims, `default_high` order | WS-08a |
| Economy (WS-03) | GDP per polity: log random walk with drift 3%/yr, σ 2%/yr; war costs subtract §4.6.3 shares; trade dependence from a fixed gravity matrix (GDP product / distance²); `intelligence` line = 3% of defense plus the planned rebel-support spend (§4.9.4) | WS-03 §6.1 bands |
| Governance (WS-04) | imposed regimes per P-04-D4 (preset swap, L 0.2, counterswing via the macro coup hazard); regime type from `start.ron` (`elected_executive`); legitimacy and unrest random walks; coups and revolutions by the WS-04 §4.12 macro hazards with per-preset intercepts; **rebel support as applied in WS-04 v0.6 (GOV-047): revolution logit + 2·rs, R* + 0.1·rs, success × (1 + 0.5·rs)**; `revolution_odds` = the macro hazard on believed L̂, R̂, Σ̂ (GOV-083); a successful revolution in a latent colonial polity emits `IndependenceDeclared`; ethics center fixed per preset | WS-04 §4.6, §4.12 |
| Forces (WS-11) | per-domain potential I_d = def_share × GDP accumulated with WS-11 §4.12 macro depreciation; warheads from `tech.nuclear` and a production rule; second strike C from the WS-11 §4.11.2 formula with fixed leg shares; no tracked units (sightings are unit-tested on a synthetic list, A1) | WS-11 §4.11–4.13 |
| Combat (WS-07) | every war resolves by the WS-07 §4.10.2 macro reduced form (losses and front advances on I_d with `matchup_k` k = 2); no tracked engagements, no `forecast` refinement (p = p⁰) | WS-07 §4.10.2 |
| Beliefs (WS-02) | log-normal belief per (observer, target, subject) with exact Gaussian updates on the log scale; compliance (Strategic, Presence, `Subversion`) as the WS-05 binary mixture | ADR-0008, WS-05 §4.2.3 |

**Fidelity split (A2, the Core configuration).** Six high-fidelity polities: the first five `default_high` AI polities (D-17a) plus a player polity run all-Auto. By DIP-113 an all-Auto player is the same code path as an AI polity, so the prototype runs it as a sixth HF polity, chosen per run from the rest of `default_high` (Atlantica, Hesperia, Hinode, Lorande; seeded), and only tags it. The other 49 run the Core macro rules (§4.10.1): `Regions` and unification `Annex` aims only, no treaty initiative, answers to proposals by §4.9.3, no espionage or rebel support. Promotion (§4.11) is on with `n_high_max` 6, so it fires only after a high-fidelity polity is absorbed.

## 3. Layout

```
prototypes/ai/
  PLAN.md         this file
  params.py       every [D] constant of spec §4 (one dict per section)
  setting.py      RON reader for the DATE files; map adjacency; tick-0 treaties (spec §4.3.1, DIP-021); fidelity split
  stubs.py        economy, governance (incl. rebel support, revolution_odds) and force stubs of §2
  beliefs.py      log-normal and binary-mixture beliefs, observation updates
  relations.py    §4.1 affinity, memory, threat; §4.2 anchors and access
  treaties.py     clause objects, lifecycle, compliance truth, detection incl. Subversion, reputation (§4.3–4.4, §4.14.3)
  intel.py        §4.5 quality, baseline, collection, espionage hazards; §4.5.4 sighting draw (unit-tested only)
  bargaining.py   §4.6 stakes, p, costs, crisis protocol, surprise option
  war.py          §4.7 declaration, joining, warning, assessment, termination, armistice; §4.8 ladder; macro reduced form
  rebels.py       §4.14 RebelOp, reach cap, funding from the intelligence line, outcome crediting
  ai.py           §4.9 tiers, archetypes, strategy, option scoring and softmax (incl. the §4.14.4 rebel option); §4.10 macro rules; §4.11 promotion
  sim.py          monthly loop in WS-02 stage order (D2 → R1 → R5 stub → R6), one function per stage
  scenarios.py    A1–A9
  run_batch.py    CLI: python run_batch.py A2 --runs 200 --seed 101 --out out/A2.npz
  report.py       band table (pass/fail), war, alliance and decolonization timelines, ablation bars
  test_ai.py      unit oracles (exit criterion 3)
```

## 4. Scenarios

| ID | Scenario | Pass criterion |
|---|---|---|
| A1 | Unit oracles: affinity relaxation, memory decay, compliance posterior, reputation, Q and CI, observation σ, costs, warning probabilities, war burden; rebel support (e = s·reach·f, funding cut to collection effort, Subversion hit rate at CI 0 and 0.5, allegation weights); sightings on a synthetic 300-unit list at Q = 0, 1, 4 | DIP-010, 030, 033, 040, 041, 045, 051, 055, 059, 120, 121 exact (1e-9) or within 3 SE |
| A2 | Baseline, Core configuration (§2): DATE 1955–2060, all rules on, 6 HF (player all-Auto + 5) and 49 macro, 200 runs × 3 seeds | every §7.2 band (DIP-100–103, DIP-105) |
| A3 | Alliance stress: a 1960 war between a Northern Compact and a Union Bloc minor member; measure casus-foederis honoring, cascades, and whether nuclear deterrence caps escalation | honored share 0.60–0.90; no countervalue in ≥ 98% of runs |
| A4 | Two-polity Fearon fixture: equal forces, belief σ ∈ {0, 0.3, 0.6}; and a power-shift case (one side growing 8%/yr) | DIP-053 monotone; DIP-054 preventive war only with the term |
| A5 | Fidelity bounds: (a) all 55 polities on HF rules (the v0.2 base case, an upper bound on decision quality); (b) test scale, `ai_high` 3 (4 HF, 51 macro; the smoke configuration); (c) A2 with macro treaty initiative and `Align` aims on (annex §A2, DIP-086) | (a), (b): war onsets within ×1.5 of A2; macro dyads per tick ≤ 5 per polity (DIP-080). (c): reported beside A2's DIP-102 bands; if A2 misses DIP-102 and (c) passes, propose moving the annex §A2 joining rule to Core (annex §A2 risk note) |
| A6 | Ablations: (a) no crisis signaling; (b) perfect beliefs (σ → 0); (c) no reputation (ρ fixed 0.8); (d) no nuclear cost term; (e) no rebel support | DIP-104 for (a) and (b); (c)–(e) are reported, not judged |
| A7 | Sensitivity: one-at-a-time ±50% on the 12 most influential constants (b weights, τ_a, θ_dem, risk, α_aud, K_nuc 50, detection k, p_fp) plus k_reb and k0_S | report elasticities of war onsets, honored share and backed revolutions; flag any constant whose ±50% leaves a band |
| A8 | Aims: (a) indivisibility fixture (DIP-064); (b) puppet and forced-bloc locks with breakaways; (c) imposed regimes with the WS-04 counterswing stub (coup hazard in the window); (d) annexation on the six DATE unification pairs (incl. Sunda → Temasir, Ellisia → Kordana, P-06-W1) vs. other pairs | DIP-064, DIP-065, DIP-067, DIP-068; §7.2 regime-change and annexation bands (DIP-105) |
| A9 | Rebel support in A2's runs: ops started per HF polity, targets (rivals vs. colonial administrations), allegation lag, share of successful revolutions that were backed, independence dates of the 8 latent colonies, Sunda–Temasir outcome (canon HK-13) | DIP-123 option rule (≤ 2 ops, none from macro polities); reported against WS-08a's decolonization hooks (G2 `band`/`freq` targets, P-10-W1); a ≥ ×2 shift in revolution counts vs. A6(e) is flagged for WS-04 (#164) |

**Batch mapping (spec §7.2).** A2 is the M2(g) row of the spec's batch table (200 world-runs × 3 base seeds); its band units are the spec's (world-run counts, dyad-years, casus-foederis triggers). The Rust smoke (8 × 240 ticks at `ai_high` 3) has no prototype twin beyond A5(b); the Rust nightly (200 × 1,260 ticks, player + 5) is what A2 forecasts. Ablations stay here until after M8 (DIP-104 is Full).

## 5. Outputs written back to the spec

- Tuned values for §4.1.1 weights, §4.6 thresholds (θ_dem 0.2, α_aud), §4.6.3 cost shares, §4.4.2 k and p_fp, §4.9.2 archetype risk/tau, §4.14 k_reb and k0_S, with [D] → [D, tuned M2(g)] tags.
- The DIP-032 allegation-rate band (computed in A1).
- The DIP-102 verdict on the Core macro default (A2 vs. A5(c)).
- A findings file `prototypes/ai/FINDINGS.md` (H-1, H-2, …) with proposed spec edits, for Sean's decision before write-back, as for M2(b) and M2(c).

## 6. Not covered yet

- Tracked combat, tracked units and `forecast` refinement (needs M2(f), M2(e)); sightings are a unit oracle only; the Rust batch checks the rest.
- Coupling to the M2(a) economy and M2(c) governance prototypes (a later rerun, as with #63 and #84); the governance side of rebel support is #164.
- Espionage effects on R&D (needs M2(b)'s tech beliefs); A1 checks only the hazards.
- Space clauses (`ExtractionRights`, `SharedDiscovery`): unit fixtures only.
- Delegation modes other than all-Auto (Advisor, mixed): Rust tests DIP-110–112 cover them; the prototype has no player input.

Estimated effort: ≈ 31 h (aims and absorption 3, setting and stubs 5.5, relations/treaties/intel 6.5, bargaining and war 7, AI, macro and promotion 3.5, rebel support 2, batches and report 3.5). v0.2's estimate was 27 h; v0.3/v0.4 add rebel support and Subversion (+2), the fidelity split and A5(b)/(c) (+1), sightings and the rebel oracles (+0.5), A9 reporting (+0.5).
