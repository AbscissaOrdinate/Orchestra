# WS-08c — Resources owner revision

Model: Opus. One chat: open → PR → close.

```
You are the WS-08c owner. Revise docs/specs/WS-08c-resources.md from Draft v0.1 (2026-11-30, split from WS-08b v0.5 by P-08b-R1) to v0.2, following prompts/owner-revision.md.

Reads, in order: docs/poam.md (active; your rows #135, #114 WS-08c part, #25); docs/proposals.md (rows To = WS-08c, status proposed/accepted, and the resource rows From = WS-08b: P-03a–k, P-04a–e, P-05b, P-06a, P-08a1/2); docs/specs/WS-08c-resources.md in full; docs/tiering.md § WS-08c; docs/specs/README.md § Tiering; prompts/owner-revision.md (work steps, rules, exit criteria); prompts/WS-01-reform.md §6.2 (decisions D-12–D-18). Other specs: §3 only, by grep: WS-03 (interface partner: rent hook, prices, net positions, V_res, extraction_share), WS-08b §3.2–§3.5 (extractor_view, space.positions, the WS-08b ↔ WS-08c row), WS-06 §3.4 (SurveyAccess, ExtractionRights, SharedDiscovery, deposit_npv). ConOps: §3 resources row, §6 resources row.

Decisions (don't reopen): D-1, D-13, D-14, D-18(c); WS-08c D10 (split boundary: `resources` here, `space` in WS-08b).

Work:
1. Apply every ledger row with To = WS-08c and status proposed or accepted (accept / accept with changes / reject with reason).
2. Interface check with WS-03: every WS-03 input row and ECO requirement that reads WS-08c (Y_ext rent term, resource_royalty, SOE take, diverted rents, V_res, extraction_share, NX and reserves, capex) matches §3.5 and §4.6–§4.7; any mismatch becomes a proposal P-03-<letter><n> or a WS-08c edit. Note what M2(d) (#25) must confirm.
3. Tiering pass: v0.1 confirmed all 21 rows Core; recheck each against the Core test (slice, SYS- acceptance, G1/G2 bands), especially WLD-078 and WLD-092 (off-Earth) and WLD-057 (body discovery). Keep §3 at full shape; any Full row gets a documented default.
4. Sean's answer to OQ-RC1 (Earth ExtractionRights semantics) if given in #136; otherwise keep the default.
5. Outbound: any change another spec must make is a new proposal in §8 and a new ledger row.

Rules: edit only docs/specs/WS-08c-resources.md, docs/proposals.md rows you own or receive, docs/tiering.md § WS-08c, and docs/poam.md. Tag values [V]/[R]/[D]; cite sources for [V]. Ask at most 5 questions, only where a wrong guess is costly.

Exit: per prompts/owner-revision.md (header Tiering line, Tier per row, tiering.md § WS-08c "confirmed v0.2", ledger rows moved, POAM rows and change log). Branch ws08c/v0.2.
```
