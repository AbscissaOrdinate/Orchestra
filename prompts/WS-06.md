# WS-06 — Diplomacy, Intelligence & AI · Phase A kickoff

Prerequisites: WS-02 v1.3 ✓; drafts of WS-03, WS-04, WS-05, WS-08b and WS-11 (all define their side of the WS-06 interfaces). WS-07 is approved (v1.0), so this can start now. AI war decisions use WS-07's `forecast`. Model: Opus, medium effort; high for the bargaining model.

```
Workstream WS-06 — Diplomacy, Intelligence & AI for Orchestra (repo AbscissaOrdinate/Orchestra, synced).

Read first:
- docs/conops.md (§3 diplomacy row, §5 P-2/P-7, §6 diplomacy/intel rows)
- docs/research/m1-findings.md (bargaining-model and reputation notes)
- The WS-06 interface sections of every spec:
  - WS-02: D2 AI orders, `PolityView`, ARC-022
  - WS-03: §2.2–2.3 trade access matrix a_ij, bailout lender, sphere anchor, credit rating
  - WS-04: §3.3, §4.11 lobbies, `IndependenceDeclared`, public noise
  - WS-05: §8 P-06a (espionage_yield, export tiers, offers, contracts, auto_design)
  - WS-08b: §8 P-06a (survey/facility/extraction-rights clauses, discovery publication)
  - WS-11: §3.8, §4.11.3, §8 P-06b/P-06c (Basing/Transit/Access clauses, hostility set, controller(region), espionage on force.intel, believed_deterrence, NuclearUse, MobilizationDeclared)
  - WS-07 (Approved v1.0): §3.5 `control` block and settlements, §4.2.8 surprise, forecast mode, and the inbound P-06-C1
  - WS-04 OQ-G12 (patron backing) and OQ-G13 (communal cleavages, PR #46 provisional rule)
- docs/specs/README.md

Objective: produce docs/specs/WS-06-diplomacy-ai.md (DIP- requirements). Thin by scope, but it is the layer that makes AI polities act.

Scope (MVP):
- Relations and alignment[j], spheres, the hostility set; overlapping alliance types
- Treaties as clause objects with enforcement checks and probabilistic violation detection. The clause library is the union of the inbound proposals (trade and sanctions, basing/transit/access, arms and licensing, survey and extraction rights, policy constraints), plus reputation effects of violations
- Intelligence: espionage and counterintelligence as Observation generators on other subsystems' subjects (P-2), with collection effort, quality and noise; the public baseline
- War and peace: a bargaining model of war (expected outcome from WS-07 forecast and believed forces, costs, credibility of commitments), escalation including nuclear thresholds (believed_deterrence, NuclearUse), and war termination
- AI framework: archetype × strength-tier utility AI producing D2 orders. Decide which decisions WS-06 makes and which it delegates to each subsystem's own AI policy rules (WS-03 budget rules, WS-05 auto_design, WS-11 force planning), and how archetypes weight them
- Macro-tier reduced form (P-7), so 40+ macro polities stay cheap
- WS-07 P-06-C1 (accept or modify): `wars` with two sides, `started` and `surprise`, updated in R1 from declaration orders; the surprise/warning rule; runtime ownership, peace terms, settlements and transfers per WS-07 §3.5; the macro force posture rule and whole-polity promotion; `forecast` run on as-seen views (beliefs), not truth
- Settle with WS-04: OQ-G12 (`patron_support` adding the patron's coercion to κ_loyal for satellites and subjects) and OQ-G13 (communal cleavages); write the results as P-04 proposals

Out of scope: covert operations depth, personalities and leaders, detailed trade negotiation, UN-style institutions beyond a stub.

Decisions to make:
1. The AI architecture: a central utility AI vs. delegated subsystem policies, and their interface (an `AiPolicy` trait?)
2. The treaty clause schema and its enforcement and violation model
3. The bargaining model's functional form and its information (beliefs, not truth)
4. The intel collection model (effort → observation quality), shared across subsystems
5. Archetype set and strength tiers, and how macro polities decide

Working method: options → trade-offs → recommendation; at most 5 questions; tag values [V]/[R]/[D]. Answer every inbound P-06 proposal explicitly (accept, modify, reject). Write changes to other specs as P-xx proposals.
Deliverables: spec on a branch with a PR; a prototype plan (prototypes/ai/) for alliance and war-frequency sanity over 1955–2060 batches; POAM updated.
Done when: every DIP- requirement is testable, every inbound P-06 is answered, and D2 order generation is defined for every subsystem that needs AI decisions.
```
