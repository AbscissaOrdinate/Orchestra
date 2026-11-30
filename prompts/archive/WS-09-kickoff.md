# WS-09 — UI/UX & Symbology · Phase A kickoff

Prerequisites: WS-02 v1.3 ✓ (explain API, ADR-0002 Tauri IPC); core-triad specs drafted. Best started after M4f, when the CLI, export and explain API exist to design against, and after the WS-06/07 drafts so their screens are known. Model: Sonnet, medium effort (Opus for the information architecture pass, if you want).

```
Workstream WS-09 — UI/UX & Symbology for Orchestra (repo AbscissaOrdinate/Orchestra, synced).

Read first:
- docs/conops.md (§2 core loop, §3 UI row, P-3 explainability, R-1 legibility, R-6 micromanagement)
- docs/adr/0002-ui-stack.md and docs/specs/WS-02-architecture.md (§3.5 explain API, §3.7 snapshot ring, §3.10 Tauri stub, ARC-040–046, ARC-100)
- The UI-data sections of every spec (WS-03 §3.16 progressive disclosure, WS-04, WS-05, WS-08a/08b display fields incl. WLD-036 disclaimer, WS-11, WS-06/07 if drafted)
- docs/research/m1-findings.md §5 (milsymbol MIT, 2525E)

Objective: produce docs/specs/WS-09-ui.md (UI- requirements) for the M7 thin client. Text-first, SVG vector, MIL-STD-2525 symbols, ASCII fallback.

Scope (MVP):
- Information architecture: the screens the core loop needs (turn summary/inbox, budget and tax, factions and government, R&D and design, forces and basing, map (Earth region graph plus Sol graph), diplomacy, intel) and navigation between them
- "Why did X change?": every displayed value opens its breakdown (P-3), using the explain API and snapshot ring
- Progressive disclosure: summary numbers by default, with detailed panels reading the same model (WS-03 §3.16 pattern)
- Uncertainty display: beliefs shown as estimate ± σ or bands (P-2), never as truth
- Map rendering: a region graph with an SVG layout; units as 2525 symbols via milsymbol; ASCII fallback for the same views
- The IPC contract: coarse snapshots per tick plus on-demand breakdown queries (ADR-0002), serialized types, and a performance target
- Orders UI: how player orders are composed and validated (ARC-022) before end-turn
- Credits and the disclaimer (WLD-036); accessibility basics (keyboard navigation, colorblind-safe palettes)

Out of scope: 3D, animation, audio, mod tools, polygon map art.

Decisions to make:
1. Screen set and the minimum M7 slice (which screens ship first)
2. Front-end approach: plain JS + SVG (the ADR-0002 default) vs. adopting a framework, and the trigger for switching
3. The map's layout method for the region and Sol graphs
4. How uncertainty and breakdowns are visualized without clutter
5. The IPC payload shape and its caching

Working method: options → trade-offs → recommendation; at most 5 questions; low-fidelity wireframes (ASCII or SVG) in the spec are welcome. Write changes to other specs as P-xx proposals (e.g., missing UI fields).
Deliverables: spec on a branch with a PR; wireframes; POAM updated.
Done when: every UI- requirement is testable, and every screen's data needs trace to an existing spec field or a P-xx proposal.
```
