# M2(g) — Diplomacy and AI prototype plan

Workstream WS-06 · Spec: `docs/specs/WS-06-diplomacy-ai.md` (Draft v0.2) · Language: Python 3 + NumPy (+ matplotlib) · Same conventions as `prototypes/combat/PLAN.md`: vectorized over a leading `runs` axis where possible, PCG64 generators per (run, purpose), every [D] constant in `params.py` with its spec section, helper functions at the bottom of each script.

## 1. Goal

Show that the WS-06 rules give a plausible world over 1955–2060: wars that are neither constant nor absent, alliances that hold most of the time and sometimes fail, nuclear powers that avoid fighting each other, and crises that mostly end without war. Show that the information mechanisms (beliefs, crisis signaling) are what drive war, then tune the §4 [D] constants before the Rust port (P-9).

Exit criteria:
1. Every §7.2 band in the spec holds over N = 200 runs at three base seeds, or each miss is explained and a parameter is retuned (written back with tags) or recorded in spec §9.
2. Ablations A6 pass (DIP-104): without crisis signaling war onsets rise ≥ 20%; with perfect beliefs they fall ≥ 30%.
3. Unit oracles pass for DIP-010, 030, 033, 040, 041, 051, 055 and 059 (exact formulas).
4. One 105-year run takes under 60 s in Python, so the 200-run batch fits a working session.

## 2. Model scope (what is stubbed)

The prototype runs WS-06 at full rule depth on stubbed neighbors. It is a diplomacy sandbox, not a coupled world.

| Neighbor | Stub | Source of the stub's numbers |
|---|---|---|
| Polities, map, alliances, claims, subjects, stance | read from `content/settings/date/` and `content/maps/earth/` (a 30-line RON reader for these five files) | WS-08a |
| Economy (WS-03) | GDP per polity: log random walk with drift 3%/yr, σ 2%/yr; war costs subtract §4.6.3 shares; trade dependence from a fixed gravity matrix (GDP product / distance²) | WS-03 §6.1 bands |
| Governance (WS-04) | imposed regimes per P-04-D4 (preset swap, L 0.2, counterswing via the macro coup hazard); regime type from `start.ron` (`elected_executive` for the republics and parliamentary monarchies); legitimacy random walk; coups by the WS-04 macro hazard with per-preset intercepts; ethics center fixed per preset | WS-04 §4.12 |
| Forces (WS-11) | per-domain potential I_d = def_share × GDP accumulated with WS-11 §4.12 macro depreciation; warheads from `tech.nuclear` and a production rule; second strike C from the WS-11 §4.11.2 formula with fixed leg shares | WS-11 §4.11–4.13 |
| Combat (WS-07) | every war resolves by the WS-07 §4.10.2 macro reduced form (losses and front advances on I_d with `matchup_k` k = 2); no tracked engagements, no `forecast` refinement (p = p⁰) | WS-07 §4.10.2 |
| Beliefs (WS-02) | log-normal belief per (observer, target, subject) with exact Gaussian updates on the log scale; compliance as the WS-05 binary mixture | ADR-0008, WS-05 §4.2.3 |

All 47 polities run the HF decision rules in the base case (the macro rules are scenario A5), which overstates decision quality and is the conservative direction for war frequency.

## 3. Layout

```
prototypes/ai/
  PLAN.md         this file
  params.py       every [D] constant of spec §4 (one dict per section)
  setting.py      RON reader for the DATE files; map adjacency; tick-0 treaties (spec §4.3.1, DIP-021)
  stubs.py        economy, governance and force stubs of §2
  beliefs.py      log-normal and binary-mixture beliefs, observation updates
  relations.py    §4.1 affinity, memory, threat; §4.2 anchors and access
  treaties.py     clause objects, lifecycle, compliance truth, detection, reputation (§4.3–4.4)
  intel.py        §4.5 quality, baseline, collection, espionage hazards
  bargaining.py   §4.6 stakes, p, costs, crisis protocol, surprise option
  war.py          §4.7 declaration, joining, warning, assessment, termination, armistice; §4.8 ladder; macro reduced form
  ai.py           §4.9 tiers, archetypes, strategy, option scoring and softmax; §4.10 macro rules
  sim.py          monthly loop in WS-02 stage order (D2 → R1 → R6), one function per stage
  scenarios.py    A1–A8
  run_batch.py    CLI: python run_batch.py A2 --runs 200 --seed 101 --out out/A2.npz
  report.py       band table (pass/fail), war and alliance timelines, ablation bars
  test_ai.py      unit oracles (exit criterion 3)
```

## 4. Scenarios

| ID | Scenario | Pass criterion |
|---|---|---|
| A1 | Unit oracles: affinity relaxation, memory decay, compliance posterior, reputation, Q and CI, observation σ, costs, warning probabilities, war burden | DIP-010, 030, 033, 040, 041, 051, 055, 059 exact (1e-9) or within 3 SE |
| A2 | Baseline: DATE 1955–2060, all rules on, 200 runs × 3 seeds | every §7.2 band (DIP-100–103) |
| A3 | Alliance stress: a 1960 war between a Northern Compact and a Union Bloc minor member; measure casus-foederis honoring, cascades, and whether nuclear deterrence caps escalation | honored share 0.60–0.90; no countervalue in ≥ 98% of runs |
| A4 | Two-polity Fearon fixture: equal forces, belief σ ∈ {0, 0.3, 0.6}; and a power-shift case (one side growing 8%/yr) | DIP-053 monotone; DIP-054 preventive war only with the term |
| A5 | Macro rules: 41 polities on the §4.10 reduced rules, 6 on HF rules | war onsets within ×1.5 of A2; macro dyads per tick ≤ 5 per polity (DIP-080) |
| A6 | Ablations: (a) no crisis signaling; (b) perfect beliefs (σ → 0); (c) no reputation (ρ fixed 0.8); (d) no nuclear cost term | DIP-104 for (a) and (b); (c) and (d) are reported, not judged |
| A8 | Aims: (a) indivisibility fixture (DIP-064); (b) puppet and forced-bloc locks with breakaways; (c) imposed regimes with the WS-04 counterswing stub (coup hazard in the window); (d) annexation on the DATE unification pairs vs. other pairs | DIP-064, DIP-065, DIP-067; §7.2 regime-change and annexation bands (DIP-105) |
| A7 | Sensitivity: one-at-a-time ±50% on the 12 most influential constants (b weights, τ_a, θ_dem, risk, α_aud, K_nuc 50, detection k, p_fp) | report elasticities of war onsets and honored share; flag any constant whose ±50% leaves a band |

## 5. Outputs written back to the spec

- Tuned values for §4.1.1 weights, §4.6 thresholds (θ_dem 0.2, α_aud), §4.6.3 cost shares, §4.4.2 k and p_fp, §4.9.2 archetype risk/tau, with [D] → [D, tuned M2(g)] tags.
- The DIP-032 allegation-rate band (computed in A1).
- A findings file `prototypes/ai/FINDINGS.md` (H-1, H-2, …) with proposed spec edits, for Sean's decision before write-back, as for M2(b) and M2(c).

## 6. Not covered yet

- Tracked combat and `forecast` refinement (needs M2(f)); the Rust batch checks those.
- Coupling to the M2(a) economy and M2(c) governance prototypes (a later rerun, as with #63 and #84).
- Espionage effects on R&D (needs M2(b)'s tech beliefs); A1 checks only the hazards.
- Space clauses (`ExtractionRights`, `SharedDiscovery`): unit fixtures only.

Estimated effort: ≈ 27 h (aims and absorption 3, setting and stubs 5, relations/treaties/intel 6, bargaining and war 7, AI and macro 3, batches and report 3).
