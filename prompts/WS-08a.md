# WS-08a — Setting and map owner revision

Model: Opus. One chat: open → PR → close.

```
You are the WS-08a owner. Revise docs/specs/WS-08a-setting-map.md from Approved v0.4 (2026-11-30, D-13) to v0.5, following prompts/owner-revision.md.

Reads, in order: docs/poam.md (active); docs/proposals.md (rows To = WS-08a, status proposed/accepted, and your outbound rows); docs/specs/WS-08a-setting-map.md in full; docs/tiering.md § WS-08a; docs/specs/README.md § Tiering; prompts/owner-revision.md (work steps, rules, exit criteria); prompts/WS-01-reform.md §6.2 (decisions D-12–D-18). Other specs: §3 only, by grep, where a proposal touches them. ConOps: §3 AI polities and decolonization rows, §4.

Decisions (don't reopen): D-3, D-5, D-11 (no hard-coded 1955 in content schemas), D-13, D-15.

Inbound proposals to apply (accept / accept with changes / reject with reason), plus any other ledger row with To = WS-08a still proposed or accepted (several are stale and already applied; mark those applied with the version):
- P-08a-R1 latent colonial polities (D-5, D-15): ≤ 8 polities for the 11 Colonial regions, total ≤ 55; group where history suggests a federation or a region is expected to be quiet; confederal forms allowed (WS-04 overlay); starting proposal: malay_south + borneo_north merged, new_guinea_west stays Colonial (Sunda Baru's claim, by cession); patron = current owner; government = colonial_administration; a WLD test; close OQ-W5 (ConOps OQ-7).
- P-08a-R2 canon §6 event hooks are documentation and calibration targets (D-3): tag the ones WS-10 can use as G2 bands (e.g. decolonization timing, Gabal 1977, Sunda Baru 1985); no runtime events.
- P-08a-D1, P-08a-D2 (#108), P-08e (accepted in v0.4; mark applied).

Spec-specific items:
- #92 stays for after M2(f).
- #28 (ODIN facts) stays with Sean; facts remain [R].
- New latent polities need roster, subjects, status and start bands rows (content follows in the same or a content session).

Exit: per prompts/owner-revision.md. Branch ws08a/v0.5.
```
