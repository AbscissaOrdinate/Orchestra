# WS-08b — Space owner revision and WS-08c split

Model: Opus. One chat: open → PR → close.

```
You are the WS-08b owner. Revise docs/specs/WS-08b-space.md from Approved v0.5 (2026-11-30, D-13) to v0.6, following prompts/owner-revision.md.

Reads, in order: docs/poam.md (active); docs/proposals.md (rows To = WS-08b, status proposed/accepted, and your outbound rows); docs/specs/WS-08b-space.md in full; docs/tiering.md § WS-08b; docs/specs/README.md § Tiering; prompts/owner-revision.md (work steps, rules, exit criteria); prompts/WS-01-reform.md §6.2 (decisions D-12–D-18). Other specs: §3 only, by grep, where a proposal touches them. ConOps: §3 space map and resources rows, §6 space and resources rows.

Decisions (don't reopen): D-1, D-13, D-14, D-18(c).

Inbound proposals to apply (accept / accept with changes / reject with reason), plus any other ledger row with To = WS-08b still proposed or accepted (several are stale and already applied; mark those applied with the version):
- P-08b-R1 split (D-18(c)): move §4.4–§4.8 (resources, prices, production and rent hook, commodity channels, prospecting) with their WLD rows, schemas and verification into a new docs/specs/WS-08c-resources.md (Draft v0.1, same WLD IDs, no renumbering); WS-08b keeps world generation, Δv edges, windows, space operations, macro tier. Debris, facility damage and skyhook → Full (annex).
- P-08d (#51, #94), P-08b-D1 (#108), P-08b-A1 (#98), P-08b from WS-05.

Spec-specific items:
- #118 (bodies.ron source tags vs WLD-051 wording) and #119 (candidate cap 63 vs 85): resolve in the right file after the split.
- Update ledger rows whose To is WS-08b but now concern WS-08c.
- Tier both files; WS-08c's interface partner is WS-03 (rent hook, prices).

Exit: per prompts/owner-revision.md. Branch ws08b/v0.6.
```
