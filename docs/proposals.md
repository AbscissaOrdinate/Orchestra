# Proposal ledger

Proposal ledger. One row per proposal (P-xx) across specs, notes and prompts. Status: proposed / accepted / applied / rejected / superseded. Owners update their rows when they revise.

Open rows by target: `awk -F'|' '$4 ~ /WS-NN/ && $6 ~ /^ *(proposed|accepted)/' docs/proposals.md`. The 2026-12 response cycle routes every open row to a session: `prompts/response/README.md`. New IDs: `P-<target>-<issuer letter><n>`, continuing the issuer's numbering (letters in `prompts/response/README.md` §3).

Rows are keyed by (ID, From): several issuers reuse the same ID for different proposals (see Conflicts, ID reuse). Summaries are paraphrased from the source row; status is the most advanced status the sources state.

| ID | From | To | Summary | Status | Source | POAM # |
|---|---|---|---|---|---|---|
| P-03-A1 | WS-02 | WS-03 §3.11 (truth) | Read worldgen_stream as WorldgenRng::stream with tag "eco" | applied (WS-03 v0.8) | `docs/specs/WS-02-architecture.md` §9 Proposals to other specs (v1.4); still proposed at WS-02 v1.5 (§9.2); applied: WS-03 v0.8 §3.11, ECO-100 | #98, #123 |
| P-04-A1 | WS-02 | WS-04 (truth draws) | Same worldgen stream namespace, tag "gov" | applied (WS-04 v0.6 §4.13, text: no worldgen draws) | `docs/specs/WS-02-architecture.md` §9 Proposals to other specs (v1.4); still proposed at WS-02 v1.5 (§9.2) | #98, #124 |
| P-05-A1 | WS-02 | WS-05 §4.1.2, §4.11 | Same worldgen stream namespace, tag "rnd" | applied (WS-05 v0.5) | `docs/specs/WS-02-architecture.md` §9 Proposals to other specs (v1.4); applied: WS-05 v0.5 §4.1.2, §4.11 | #98, #125 |
| P-08b-A1 | WS-02 | WS-08b §4.1 G-2/G-3, §4.11; WS-08c §4.4, §4.8, §4.11 | Same worldgen stream namespace, tag "wld"; public start observation drawn once | applied (WS-08b v0.6, with change: Sol worldgen uses tag "spc" so each tag has one owner; WS-08c v0.1 uses "wld") | `docs/specs/WS-02-architecture.md` §9 Proposals to other specs (v1.4) | #98, #129 |
| P-11-A1 | WS-02 | WS-11 FRC-141 | Extend memory/time bench to wartime variant with force-promoted macro polities | applied (WS-11 v0.5, FRC-141: wartime variant, `force` ≤ 3.3 MB) | `docs/specs/WS-02-architecture.md` §9 Proposals to other specs (v1.4); still proposed at WS-02 v1.5 (§9.2) | #99, #130 |
| P-02a | WS-05 | WS-02 §3.2, §5 | Assign subject index ranges per subsystem at worldgen in a fixed order | applied (WS-02 v1.3) | `docs/specs/WS-05-rnd.md` §8 Edits to other documents; applied: WS-02 §3.2 subject ranges (v1.3); status also: WS-02 v1.5 §9.1 |  |
| P-02b | WS-05 | WS-02 §3.2, §5 | Add second WS-05 subject range rnd.repeatable after the tech range | applied | `docs/specs/WS-05-rnd.md` §8 Edits to other documents; status also: prompts/M4.md item 1 (WS-02 v1.4) |  |
| P-03a | WS-05 | WS-03 §2.3, §3.1 | M_s becomes relative to world mean; g_front stays the world trend | applied (WS-03 v0.5) | `docs/specs/WS-05-rnd.md` §8 Edits to other documents; applied: WS-03 v0.5 header |  |
| P-03b | WS-05 | WS-03 §3.6 | R&D, space, procurement lines pay min(appropriation, demand) and report funded fraction | applied (WS-03 v0.5) | `docs/specs/WS-05-rnd.md` §8 Edits to other documents; applied: WS-03 v0.5 header |  |
| P-03c | WS-05 | WS-03 §2.2–2.3 | Add skill-bias index to WS-05 inputs row | applied (WS-03 v0.5) | `docs/specs/WS-05-rnd.md` §8 Edits to other documents; applied: WS-03 v0.5 header |  |
| P-03d | WS-05 | WS-03 §3.1, §3.6 | Contractor capital flows count in defense and space-sector profits | applied (WS-03 v0.5) | `docs/specs/WS-05-rnd.md` §8 Edits to other documents; applied: WS-03 v0.5 header |  |
| P-04a | WS-05 | WS-04 §3.4, §6.4 | gate_orders covers acquisition, offer, response and export-policy orders | applied (WS-04 v0.5) | `docs/specs/WS-05-rnd.md` §8 Edits to other documents; applied: WS-04 v0.5 header |  |
| P-06a | WS-05 | WS-06 | Use rnd::espionage_yield; set AI export policy tiers by alignment | applied (WS-06 v0.2) | `docs/specs/WS-05-rnd.md` §8 Edits to other documents; status also: WS-06 §8.1 Inbound proposals answered; status also: WS-06 v0.3 §8.1 |  |
| P-11a | WS-05 | WS-11 | Build unit aggregates from DesignStats.achieved; consume deliveries; pay non-personnel O&S | applied (WS-11 v0.4 §3.6; marked v0.5) | `docs/specs/WS-05-rnd.md` §8 Edits to other documents; status also: WS-11 §8 inbound proposals closed |  |
| P-SAL | WS-05 | salvo note §8 | DesignStats field names source the salvo note unit inputs; ground units add GroundStats | applied (WS-07 v1.0, salvo note v0.4) | `docs/specs/WS-05-rnd.md` §8 Edits to other documents; applied: WS-07 §3 (P-SAL accepted); WS-05 v0.5 §8 |  |
| P-08b | WS-05 | WS-08b §8 | Mark P-05a/b accepted with the §3.7 forms | applied (WS-08b v0.6) | `docs/specs/WS-05-rnd.md` §8 Edits to other documents; applied: WS-08b v0.5 §8 status line |  |
| P-02c | WS-05 | WS-02 §5 memory mix | Update WS-02 memory mix: tech beliefs about 0.49 MB | applied | `docs/specs/WS-05-rnd.md` §8 Edits to other documents; status also: prompts/M4.md item 1 (WS-02 v1.4) |  |
| P-07a | WS-05 | WS-07, salvo note §8 | Define target classes and kernels for rotary hulls | applied (closed by WS-07 v1.0) | `docs/specs/WS-05-rnd.md` §8 Edits to other documents; status also: WS-05 header v0.4.2 (closed by WS-07 v1.0); WS-05 v0.5 §8 |  |
| P-08c | WS-05 | WS-08b | Skyhook tech grants cap.skyhook; WS-08b owns its launch-cost effect | applied | `docs/specs/WS-05-rnd.md` §8 Edits to other documents; status also: WS-08b header v0.5, §8 status line |  |
| P-11b | WS-05 | WS-11 | Track rotary units as squadrons or flights; add craft.rotary required-stat rows | applied (WS-11 v0.4 §3.6; Core rotary templates v0.5 §6.4) | `docs/specs/WS-05-rnd.md` §8 Edits to other documents; status also: WS-11 §8 inbound proposals closed |  |
| P-CON | WS-05 | ConOps §6 R&D row | Update ConOps §6 R&D row to match WS-05 design | applied (ConOps v0.6) | `docs/specs/WS-05-rnd.md` §8 Edits to other documents |  |
| P-02-T1 | WS-05 | WS-02 (with P-02-R4) | Register the WS-05 `rnd.*` notification kinds (§3.11; 23 kinds, 2 Full); severity info/warning/critical or WS-02's enum; suggested interrupt defaults | applied (WS-02 v1.6 §3.3 kind index; kinds registered by the WS-05 increment) | `docs/specs/WS-05-rnd.md` §8 (v0.5) | #122 |
| P-11-T1 | WS-05 | WS-11 §3.5, §4.3, §4.4, FRC-019 | Per-class `GroundStats.firepower` (template weapon share drops out); Core force templates use only the 26 Core hulls; `age_months` on second-hand deliveries; `crew_by_class` by `ClassIdx`; ship lines name their Shipyard in `Procure.site` | applied (WS-11 v0.5 §3.6, §4.2.1, §6.4, FRC-019; `age_months` and yard limit Full) | `docs/specs/WS-05-rnd.md` §8 (v0.5) | #148, #130 |
| P-08b-T1 | WS-05 | WS-08b §4.9.1, §8 | #93 answered (cap.skyhook confirmed; c_LEO = unit_cost_ref / payload_leo, both > 0; skyhook line Full content); name any P-05a flag a WS-08b/08c Core row needs, since Core content grants only cap.isru; v0.6: WS-05 side complete, WS-08b Core rows need only `cap.aerocapture` (added, `spc.reentry.g2`), WS-08c half answered by P-05-K1 (applied) v0.7 (WS-08b): closed. WS-08b Core rows (WLD-052–073, 093–099) read only `cap.aerocapture` (WLD-067), granted by `spc.reentry.g2` (WS-05 v0.6 §6.3); `cap.isru` and `cap.lander` gate no WS-08b Core row; #93 was already closed; WS-05 text fix is P-05-S2 | applied (WS-08b v0.7 §3.5; WS-05 side complete v0.6) | `docs/specs/WS-05-rnd.md` §8 (v0.5) | #129, #149 |
| P-02-D1 | WS-06 | WS-02 §3.2, §3.3, §3.4, §5 | Add world-level dip: DipState, TreatyId, CrisisId and WS-06 order kinds | applied (WS-02 v1.5) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 Edits to other documents; status also: WS-02 v1.5 §9.1 | #122 |
| P-02-D3 | WS-06 | WS-02 §3.2, §3.3 R7, §3.8 | Polity death: R7 sets alive = false for absorbed polities | applied (WS-02 v1.5) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 Edits to other documents; status also: WS-02 v1.5 §9.1 | #122 |
| P-02-D2 | WS-06 | WS-02 §3.8, ARC-012 | PolityView exposes other polities' economics but not military_power or orbital assets | applied (WS-02 v1.5) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 Edits to other documents; status also: WS-02 v1.5 §9.1 | #122 |
| P-03-D1 | WS-06 | WS-03 §2.2, §2.3, §3.6, §3.13 | New intelligence budget line; macro def_share scales with macro_posture | applied with changes (WS-03 v0.8: Fund rate = population-weighted mean policy rate of high-fidelity polities) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 Edits to other documents; applied: WS-03 v0.8 §3.6, §3.7, §3.11, §3.13, ECO-095–097, ECO-123 | #106 |
| P-03-D2 | WS-06 | WS-03 new §3.x | Host econ::ai_orders with the §4.9.4 budget rule | applied (WS-03 v0.8) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 Edits to other documents; applied: WS-03 v0.8 §3.17, ECO-160 | #106 |
| P-03-D4 | WS-06 | WS-03 §3.9, §3.13 | On ownership transfer, move region's share of population and capital | applied (WS-03 v0.8) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 Edits to other documents; applied: WS-03 v0.8 §3.18, ECO-161, ECO-162 | #106 |
| P-04-D1 | WS-06 | WS-04 §4.6, §4.12, §3.3 (OQ-G12) | Read capped patron_support_i from WS-06 into WS-04 | applied (WS-04 v0.6 §4.6, §4.12, GOV-047; OQ-G12 closed) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 Edits to other documents | #124 |
| P-04-D2 | WS-06 | WS-04 §8 | Close OQ-G13 for MVP: economic-status proxies only | applied (WS-04 v0.6, OQ-G13 closed) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 Edits to other documents | #124 |
| P-04-D3 | WS-06 | WS-04 §3.3, §3.4, §6.4 | Host gov::ai_orders; gate_orders covers DeclareWar and JoinWar | applied with changes (WS-04 v0.6: `war` veto scope per preset, ΔU^war, back-down cap 0.15, won war +0.03, Unity intensity 1; §3.6, GOV-068, 069, 082) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 Edits to other documents | #124 |
| P-04-D4 | WS-06 | WS-04 §3.3, §4.6, §4.9, §4.12 | Regime-change contract: read dip.regime_changes in R5, apply Impose and Restore | applied (WS-04 v0.6 §4.6, GOV-048) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 Edits to other documents | #124 |
| P-04-D5 | WS-06 | WS-04 §4.6 | Annexation unrest raises the absorbing polity's unrest, decaying over time | applied (WS-04 v0.6 §4.6, GOV-049) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 Edits to other documents | #124 |
| P-05-D1 | WS-06 | WS-05 §3.10, §4.8 | Host rnd::ai_orders; confirm intel_q is per observer and fielder | applied (WS-05 v0.5, with changes) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 Edits to other documents; applied: WS-05 v0.5 §3.1, §3.5, RND-092, RND-108; ReverseEngineer branch Full |  |
| P-07-D1 | WS-06 | WS-07 §3.2, §3.5 | controller() reads WS-06 ownership; joiners enter in R1 and fight that tick | applied (WS-07 v1.1 §3.1, §3.2, §3.5, §4.10.1, CBT-020) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 Edits to other documents | #108 |
| P-08a-D1 | WS-06 | WS-08a §3.6 | Note alliance-to-treaty conversion, dynamic claims and optional settings files | applied (WS-08a v0.5) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 Edits to other documents; status also: WS-08a §3.6, §8.2 (v0.5) | #108 |
| P-08a-D2 | WS-06 | WS-08a settings/date/claims.ron, canon §160 claims list, WLD-012 | Add Sunda Baru irredentist claim on Patani to claims.ron | applied (WS-08a v0.5) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 Edits to other documents; status also: WS-08a §8.2, claims.ron (v0.5) | #108 |
| P-08b-D1 | WS-06 | WS-08b §3.4, §4.9.5–4.9.6, §8; WS-08c §3.4, §3.6, §4.6, §4.8 | Survey abroad needs SurveyAccess; ExtractionRights override first-extractor; SharedDiscovery publishes | applied (WS-08b v0.6 space part; WS-08c v0.1 resource part: Earth ExtractionRights make the holder the owner, OQ-RC1) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 Edits to other documents |  |
| P-11-D1 | WS-06 | WS-11 §3.8, §4.10.3, §4.11, §4.8 | On absorption, remove absorbed polity's units as captures | applied (WS-11 v0.5 §3.8, §4.8.4, §4.14.2, §4.15; FRC-066, 092, 111) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 Edits to other documents | #108, #130 |
| P-02-D4 | WS-06 | WS-02 §3.3, §3.4, notification contract | Amended v0.4 (matches P-06-A1): delegation stays in WS-02's `header.delegation`, applied by WS-02 (the v0.3 `dip.delegation` clause withdrawn); D2 calls `ai::decide(view, set)` with `SubsystemSet` (ALL for AI polities; the player's Auto set when any entry is non-Manual); `advise` returns `ai::advise` (`Vec<Order>`, purpose ADVISE); SetRebelSupport order; dip.* notification kinds and always-on interrupts (OQ-11); RNG purpose SIGHT | applied (WS-02 v1.6 §3.2, §3.3, §3.4: as amended in WS-06 v0.4; always-on via the new `deadline` flag; P-06-A2 for `dip.war_declared`) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 (v0.3; amended v0.4) | #122, #141, #211 |
| P-04-D6 | WS-06 | WS-04 §4.6, §4.12, §3.3 | Form for P-04-R1: rebel_support in revolution logit (+2·rs), R* (+0.1·rs), macro success ×(1 + 0.5·rs); pure revolution_odds for the AI; backed flag on the regime-change event | applied with changes (WS-04 v0.6: HF revolution success also × (1 + 0.5·rs); GOV-047, GOV-083) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 (v0.3) | #124 |
| P-05-D2 | WS-06 | WS-05 §4.5.5, rnd::ai_orders content | Host S-12 triage in rnd::ai_orders: θ_kill 0.30, always pause on Penalty (M_pause 2), start at m_sci ≥ 0.67; values in WS-05 AI content | applied (WS-05 v0.6 §3.5, RND-108; values in `ai.ron`) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 (v0.3) | #125 |
| P-10-D1 | WS-06 | WS-10 gate plan | WS-06 batch table: G2 nightly 200 world-runs × 1,260 ticks, player all-Auto; amended v0.4 (D-17a): Core content player + 5 HF AI + macro, smoke at `ai_high` 3; CI smoke 8 × 240 ticks; per-band units | applied (WS-10 v0.1 §4.2, §4.5, D-V4) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 (v0.3; amended v0.4) | #132 |
| S-12 | WS-05 (M2(b)) | WS-06 §4.9.4 | θ_kill and M_pause as AI defaults; home in the R&D AiPolicy (rnd::ai_orders) | applied (WS-06 v0.3 §4.9.4; values to WS-05 via P-05-D2) | prototypes/rnd/FINDINGS.md S-12; POAM #34 item 3 | #34, #126 |
| P-02-C1 | WS-07 | WS-02 §3.2, §3.3, §3.4 | New world-level control block, WS-07 owner, written in R6b | applied | `docs/specs/WS-07-combat.md` §8 Edits to other documents; status also: prompts/M4.md item 1 (WS-02 v1.4) |  |
| P-11-C1 | WS-07 | WS-11 §3.2, §3.5 | Add Posture::Strike and combat-view fields (group, mass_t) | applied | `docs/specs/WS-07-combat.md` §8 Edits to other documents; status also: WS-11 header v0.4 changes |  |
| P-11-C2 | WS-07 | WS-11 §4.8.1 | Apply engagement records in order with s_before check; apply withdraw_to | applied | `docs/specs/WS-07-combat.md` §8 Edits to other documents; status also: WS-11 header v0.4 changes |  |
| P-11-C3 | WS-07 | WS-11 §3.8, §4.9, §4.10.3 | Read controller(region) from WS-07 control block, not WS-06 | applied | `docs/specs/WS-07-combat.md` §8 Edits to other documents; status also: WS-11 header v0.4 changes |  |
| P-11-C4 | WS-07 | WS-11 §4.13.3 | Fit k to logit(p_win) from forecast by least squares | applied | `docs/specs/WS-07-combat.md` §8 Edits to other documents; status also: WS-11 header v0.4 changes |  |
| P-05-C1 | WS-07 | WS-05 §3.6 | TargetClass becomes content index TargetClassIdx; rotary hulls map to rotary | applied | `docs/specs/WS-07-combat.md` §8 Edits to other documents; status also: WS-05 header v0.4.2 |  |
| P-08-C1 | WS-07 | WS-08b §4.9.8, §3.5 | New pure facility_view(world, f) and FacilityResult for facility targets | applied | `docs/specs/WS-07-combat.md` §8 Edits to other documents; status also: WS-08b header v0.5 |  |
| P-06-C1 | WS-07 | WS-06 (kickoff, prompts/WS-06.md) | Provide wars(world) with sides, started and surprise; own surprise rule | applied (WS-06 v0.2) | `docs/specs/WS-07-combat.md` §8 Edits to other documents; status also: WS-06 §8.1 Inbound proposals answered; status also: WS-06 v0.3 §8.1 |  |
| P-05-C2 | WS-07 | WS-05 §3.6, §6.3, RND-106 | Make target_class optional; None exactly for munition designs | applied (WS-05 v0.5) | `docs/specs/WS-07-combat.md` §8 Edits to other documents; applied: WS-05 v0.5 §3.6, §6.3, RND-106 |  |
| P-08a-C1 | WS-07 | WS-08a §3.2, regions.ron | Add region attribute area_km2, written once by the content tool | applied (WS-08a v0.4) | `docs/specs/WS-07-combat.md` §8 Edits to other documents; status also: WS-08a header v0.4 |  |
| P-11-C6 | WS-07 | WS-11 §3.2, §3.3 | Optional Base.subcell and aew flag in combat view | applied | `docs/specs/WS-07-combat.md` §8 Edits to other documents; status also: WS-11 header v0.4 changes |  |
| P-02-C2 | WS-07 | WS-02 §3.8 | Allow force-only promotion of a macro polity's force block | applied | `docs/specs/WS-07-combat.md` §8 Edits to other documents; status also: prompts/M4.md item 1 (WS-02 v1.4) |  |
| P-11-C5 | WS-07 | WS-11 §4.12 | Expose promotion and demotion as a force-only operation | applied | `docs/specs/WS-07-combat.md` §8 Edits to other documents; status also: WS-11 header v0.4 changes |  |
| P-SAL-C1 | WS-07 | salvo note §5, §8.1 | Mark salvo note readiness/supply/ε hooks superseded by WS-07 §3.3 | applied | `docs/specs/WS-07-combat.md` §8 Edits to other documents; status also: docs/research/salvo-model.md status line |  |
| P-LAN-C1 | WS-07 | Lanchester note §10 | Mark Lanchester note OQ-L1–L5 closed per WS-07 §3.7 | applied | `docs/specs/WS-07-combat.md` §8 Edits to other documents; status also: docs/research/lanchester-ground.md status line |  |
| P-07-W1 | WS-08a | WS-07 §4.2.9, CBT-015 | Update WS-07 region and sub-cell counts to generated areas | applied (WS-07 v1.1 §4.2.9, §4.4 item 5, CBT-015) | `docs/specs/WS-08a-setting-map.md` §8.1 Outbound proposals | #90 |
| P-07-W2 | WS-08a | WS-07 §4.4 | frontage(r) uses region attribute when set, else terrain default | applied (WS-07 v1.1 §4.5) | `docs/specs/WS-08a-setting-map.md` §8.1 Outbound proposals | #90 |
| P-11-W1 | WS-08a | WS-11 §8 | Mark P-08e accepted; frontage optional, km, land regions only | applied (WS-11 v0.5 §3.9: P-08e accepted) | `docs/specs/WS-08a-setting-map.md` §8.1 Outbound proposals | #91 |
| P-04-W1 | WS-08a | WS-04 §6.1b, gov_start.ron | independence_constitution (and `federal` overlay for Temasir, Outremer) for the 8 latent colonial polities; colonial count 8 → 16 | applied with changes (WS-04 v0.6 §6.1a–b: Outremer `confederal` overlay; Mwenela min_bin 16; content in #87) | `docs/specs/WS-08a-setting-map.md` §8.1 Outbound proposals (v0.5) | #151 |
| P-06-W1 | WS-08a | WS-06 DIP-068, §4.7.7, §4.7.9 | Unification pairs gain Sunda → Temasir and Ellisia → Kordana; latent polities covered by independence and Patronage | applied (WS-06 v0.4 DIP-068, §4.7.9) | `docs/specs/WS-08a-setting-map.md` §8.1 Outbound proposals (v0.5) | #152 |
| P-10-W1 | WS-08a | WS-10 gate plan (G2) | Canon §6 G2 column: three `band` aggregates and four `freq` hooks as G2 calibration targets | applied (WS-10 v0.1 §4.5 G2-12, G2-13, G2-15; freq hooks as diagnostics) | `docs/specs/WS-08a-setting-map.md` §8.1 Outbound proposals (v0.5) | #132 |
| P-02-W3 | WS-08a | WS-02 §6, §3.6 (content hash) | Register the UI-only files (`display.geojson`, `flags/*`, `offices.ron`); asset bytes out of the content hash; `Polity.flag` and `Polity.color` skipped in the canonical form | applied (WS-02 v1.6 §3.6, §6, ARC-055) | `docs/specs/WS-08a-setting-map.md` §8.1 Outbound proposals (v0.6) | #263 |
| P-02-W4 | WS-08a | WS-02 §3.9, ARC-070, worldgen | `ai_high` override on worldgen and `--ai-high` on `run`, `batch`, `bench`, so tests, G1 and CI smoke run the shipped DATE content at 3 (D-17a) | applied with change (WS-02 v1.6 §6, ARC-056: `Scenario.overrides` `AiHigh(n)`, WS-08a's alternative, not a CLI flag; P-08a-A1) | `docs/specs/WS-08a-setting-map.md` §8.1 Outbound proposals (v0.6) | #263 |
| P-09-W5 | WS-08a | WS-09 §3.2, §4.6.5–4.6.6, §4.8.1, §6.1, UI-074, UI-112, UI-116 | Geometry file `display.geojson` with generated-cell fallback; `Flag { asset, source, distribution }` for the credits; `Polity.color` format and neighbour definition; `offices.ron` Full; adjacency from `edges.ron` | applied (WS-09 v0.3 §4.6.5–4.6.6, §4.8.1, UI-112, UI-116) | `docs/specs/WS-08a-setting-map.md` §8.1 Outbound proposals (v0.6) | #264 |
| P-02a | WS-08b | WS-02 §3.2 | sol becomes Sol { bodies, graph }; add NodeId | applied | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-02b | WS-08b | WS-02 §3.2 | World gains world-level resources and space state | applied | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-02c | WS-08b | WS-02 §3.3 | Pipeline: R2 adds resources; R5b and R6b add space | applied | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-02d | WS-08b | WS-02 §3.5 | Owner gains Deposit, Facility and Node variants | applied | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-02e | WS-08b | WS-02 §3.2 / ADR-0008 | State Observation.value is natural units, noise_sigma on belief scale | applied | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-02f | WS-08b | WS-02 §6 | Add §3.1 content files; test setting gets a moon and small body | applied | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-02g | WS-08b | WS-02 §3.8 | Optional Aggregates.orbital_assets (Tracked) | applied | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-03a | WS-08b | WS-03 §3.1 | Y_ext gains additive rent term with per-kind breakdown | applied (WS-03 v0.4) | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-03b | WS-08b | WS-03 §3.5, §5 | Add resource_royalty tax kind with ResourceRent base | applied (WS-03 v0.4) | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-03c | WS-08b | WS-03 §3.6 | Add royalty and SOE revenue lines; resource_development and exploration spending lines | applied (WS-03 v0.4) | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-03d | WS-08b | WS-03 §3.6, §2.2 | Diverted resource rents join corruption-rents amount exported to WS-04 | applied (WS-03 v0.4) | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-03e | WS-08b | WS-03 §3.10, §3.4 | Commodity net positions enter NX and FX reserves | applied (WS-03 v0.4) | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-03f | WS-08b | WS-03 §3.3 | f_g stays a WS-03 draw; separate non-commodity factor f_w carries the rest | applied (WS-03 v0.4) | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-03g | WS-08b | WS-03 §3.13 | Macro ln y applies to non-resource output; y includes rent | applied (WS-03 v0.4) | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-03h | WS-08b | WS-03 §6.1, §6.2 | Add exporter archetype D rows, S11 via p_k and new S22 | applied (WS-03 v0.4) | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-03i | WS-08b | WS-03 §2.3 | Inputs table gains WS-08 row (ResourceIncome, V_res, positions, capex) | applied (WS-03 v0.4) | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-03j | WS-08b | WS-03 §3.5 | Add V_res to household wealth as an equity line | applied (WS-03 v0.4) | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-03k | WS-08b | WS-03 §3.5 | resource_royalty is a firm-level tax outside the household panel | applied (WS-03 v0.4) | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-04a | WS-08b | WS-04 §6.4, policy_map.ron | Add three policy_map rows (GOV-021), including royalty rate | applied | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-04b | WS-08b | WS-04 §4.4 | Label resource-diversion part of Rents separately in the breakdown | applied | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-04c | WS-08b | WS-04 §6.2 | Industrialists include Capital keys of agriculture and extraction | applied | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-04d | WS-08b | WS-04 §3.4 | gate_orders covers Survey and DevelopDeposit (ethics-box limits only) | applied | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-04e | WS-08b | WS-04 §7, OQ-G8 | Keep Space axis earthbound/expansionist, answering OQ-G8 | applied | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-05a | WS-08b | WS-05 | Add capability flags (cap.offshore, cap.isru etc.) and propulsion hooks | applied (WS-05 §3.7; confirmed v0.5) | `docs/specs/WS-08b-space.md` §8 Edits to other documents; status also: WS-08b §8 status line; applied: WS-05 v0.5 §3.7 |  |
| P-05b | WS-08b | WS-05 / WS-11 | Use fissile self-sufficiency index as nuclear-program cost multiplier | applied (WS-05 §3.7; confirmed v0.5; WS-11 §4.11.1, cites WS-08c §4.6 since v0.5) | `docs/specs/WS-08b-space.md` §8 Edits to other documents; status also: WS-08b §8 status line; applied: WS-05 v0.5 §3.7, RND-094 |  |
| P-06a | WS-08b | WS-06 | Add treaty clauses: survey access, facility access, extraction rights, discovery publication | applied (WS-06 v0.2) | `docs/specs/WS-08b-space.md` §8 Edits to other documents; status also: WS-06 §8.1 Inbound proposals answered; status also: WS-06 v0.3 §8.1 |  |
| P-07a | WS-08b | WS-07 | Engagement generator uses space.positions, co-location rule and adjacency Δv | applied (WS-07 v1.0 §4.8; marked v1.1) | `docs/specs/WS-08b-space.md` §8 Edits to other documents; status also: WS-08b §8 status line (closed by WS-07 v1.0) |  |
| P-11a | WS-08b | WS-11 | Launch sites expose pads, cadence, max vehicle class, latitude; add ground stations | applied (WS-11 v0.4 §3.9; marked v0.5) | `docs/specs/WS-08b-space.md` §8 Edits to other documents; status also: WS-08b §8 status line; WS-11 §3.9 and §8 inbound closed |  |
| P-11b | WS-08b | WS-11 | Spacecraft position and Δv stock are WS-08 state | applied (WS-11 v0.4 §3.9; marked v0.5) | `docs/specs/WS-08b-space.md` §8 Edits to other documents; status also: WS-08b §8 status line; WS-11 §3.9 and §8 inbound closed |  |
| P-11c | WS-08b | WS-11 | Spacecraft reload at depot via shared resupply_flows | applied (WS-11 v0.4 §3.9; marked v0.5) | `docs/specs/WS-08b-space.md` §8 Edits to other documents; status also: WS-08b §8 status line; WS-11 §3.9 and §8 inbound closed |  |
| P-11d | WS-08b | WS-11 | Macro promotion creates stub constellations; R6b applies space.hazards | applied (WS-11 v0.4 §3.9; hazards Full on WS-08b's side) | `docs/specs/WS-08b-space.md` §8 Edits to other documents; status also: WS-08b §8 status line; WS-11 §3.9 and §8 inbound closed |  |
| P-11e | WS-08b | WS-11 | Expose staying_power in combat_view for debris hazard hits | applied (WS-11 v0.5: `staying_power` already in `combat_view`, §3.5; hazards Full, WLD-105) | `docs/specs/WS-08b-space.md` §8 Edits to other documents | #94, #130 |
| P-08a1 | WS-08b | WS-08a §3.2, WLD-047 | resource_tags uses WS-08b vocabulary; reserved field removable if OQ-S1 accepted | applied (WS-08a v0.3) | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-08a2 | WS-08b | WS-08a content | Add settings/date/deposit_start.ron (1955 development levels) | applied | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-SAL | WS-08b | salvo note §8.1, §7.2, §11 | orbit_regime is WS-08b OrbitRegime; spacecraft refill per §4.9.6 | applied (salvo note v0.5, 2026-12-07; WS-07 §3.7) | `docs/specs/WS-08b-space.md` §8 Edits to other documents | #195 (WS-07 owns the salvo note) |
| P-CON | WS-08b | ConOps §6 space row | Update ConOps §6 space row to the Δv-graph and resource model | applied (ConOps v0.6) | `docs/specs/WS-08b-space.md` §8 Edits to other documents |  |
| P-CON-F1 | WS-11 | ConOps §5 P-10, §6 Combat row | Reword ConOps P-10: tracked units expose a few aggregates | applied | `docs/specs/WS-11-force-design.md` §8 Edits to other documents | #58 |
| P-CON-F2 | WS-11 | ConOps §3 Munitions row | ConOps §3 Munitions row: aggregate classes held per unit or base, ≤ 2 lots | applied | `docs/specs/WS-11-force-design.md` §8 Edits to other documents | #58 |
| P-02h | WS-11 | WS-02 §3.2, §5 | New force.intel subject range, 6 subjects per polity | applied | `docs/specs/WS-11-force-design.md` §8 Edits to other documents; status also: prompts/M4.md item 1 (WS-02 v1.4) | #51, #59, #76 |
| P-02i | WS-11 | WS-02 §3.2, §3.5 | Add BaseId, GroupId, ClassIdx and Owner::Base to ids.rs | applied | `docs/specs/WS-11-force-design.md` §8 Edits to other documents; status also: prompts/M4.md item 1 (WS-02 v1.4) | #51, #59, #76 |
| P-03l | WS-11 | WS-03 §3.6 | defense_procurement line prorates between WS-05 and WS-11 demand | applied (WS-03 v0.8) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents; applied: WS-03 v0.8 §3.6, ECO-093 | #51, #59 |
| P-03m | WS-11 | WS-03 §3.6 | internal_security line pays min(appropriation, WS-11 demand) and exports funded fraction | applied with changes (WS-03 v0.8: pro rata between units and non-unit policing) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents; applied: WS-03 v0.8 §3.6, ECO-093 | #51, #59 |
| P-03n | WS-11 | WS-03 §3.3 | Countervalue NuclearUse destroys capital and population by content; accept captures | applied (WS-03 v0.8) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents; applied: WS-03 v0.8 §3.3, §3.9, ECO-024, ECO-086 | #51, #59 |
| P-04f | WS-11 | WS-04 §3.4 | gate_orders covers general Mobilize, NuclearTest and NuclearRelease | applied with changes (WS-04 v0.6: `BlockReason::LawForbids`; release PC 0; GOV-068, 069) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents | #51, #59 |
| P-04g | WS-11 | WS-04 §4.4 | Service factions' interest reads WS-11 per-service spend | applied (WS-04 v0.6 §4.4) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents | #51, #59 |
| P-04h | WS-11 | WS-04 §3.2, §6.3 | Expose conscription term and draft age band beside conscription law | applied with changes (WS-04 v0.6: new order `SetConscriptionTerms`; GOV-084) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents | #51, #59 |
| P-03o | WS-11 | WS-03 §3.9 | Publish educational attainment by sex and 5-year band | applied with changes (WS-03 v0.8: shape Core from content; dynamics Full, driven by education spending per student) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents; applied: WS-03 v0.8 §3.9, annex §E, ECO-087 | #60 |
| P-05c | WS-11 | WS-05 §4.8.4 | SellUnit sale delivers the design to buyer; listing and unit removed | applied (WS-05 v0.5, Full) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents; applied: WS-05 v0.5 §3.6, annex §E, RND-096 | #51, #59 |
| P-05d | WS-11 | WS-05 §3.2, §4.7 | ProductionLine.site uses WS-11 BaseId; ship rate limited by shipyard | applied (WS-05 v0.5, with changes) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents; applied: WS-05 v0.5 §3.2, §3.3, §4.7; separate delivery destination; yard limit Full (annex §I, RND-072) | #51, #59 |
| P-05e | WS-11 | WS-05 §3.6, §4.6.3 | DesignStats gains air_capacity, troop_capacity, flight_deck and yard flags | applied (WS-05 v0.5) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents; applied: WS-05 v0.5 §3.6, §4.6.3, §4.7.3, RND-052/057/069 | #51, #59 |
| P-05f | WS-11 | WS-05 §3.6 GroundStats | Ground designs publish per-weapon-class firepower; drop protection | applied (WS-05 v0.5) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents; applied: WS-05 v0.5 §3.6, RND-057 | #51, #59 |
| P-06b | WS-11 | WS-06 | Supply Basing, Transit, Access clauses, wars and runtime ownership; own espionage | applied (WS-06 v0.2) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents; status also: WS-06 §8.1 Inbound proposals answered; status also: WS-06 v0.3 §8.1 | #55 |
| P-06c | WS-11 | WS-06 | React to NuclearUse and MobilizationDeclared | applied (WS-06 v0.2) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents; status also: WS-06 §8.1 Inbound proposals answered; status also: WS-06 v0.3 §8.1 | #55 |
| P-07b | WS-11 | WS-07, WS-02 §3.2 | EngagementRecord per unit: strength loss, captures, munitions spent | applied (WS-07 v1.0 §3.4, with additions; marked v1.1) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents; WS-02 part: no change needed, schema is WS-07 §3.4 (WS-02 v1.5 §9.1) |  |
| P-07-F1 | WS-11 | WS-07; salvo note §8.1; Lanchester note §4.1 | Parameter-level readiness, supply and experience hooks in the kernels | applied (WS-07 v1.0 §3.3; marked v1.1) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents |  |
| P-07-F2 | WS-11 | WS-07 | Provide deterministic expected-value forecast mode for both kernels | applied (WS-07 v1.0 §3.6, §4.9; marked v1.1) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents |  |
| P-08d | WS-11 | WS-08b §8 | Mark P-11a–d accepted with the §3.9 forms | applied (WS-08b v0.6; Launch checks max_class) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents | #51, #59 |
| P-08e | WS-11 | WS-08a §3.2 | Optional region frontage (km), defaulted by terrain | applied (WS-08a v0.4; marked accepted in WS-11 v0.5 via P-11-W1) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents; status also: WS-08a header v0.4 (WLD-047, D10); WS-08a §8.2 (v0.5) | #51, #59, #91 |
| P-05g | WS-11 | WS-05 §3.6 DesignStats.flags | Design flag aew, read by WS-11 for the combat view | applied (WS-05 v0.5) | `docs/specs/WS-11-force-design.md` §8 Edits to other documents; applied: WS-05 v0.5 §3.6, RND-057 | #51 |
| P-11-L1 | Lanchester note | WS-11 §3.5 GroundStats, §4.3.2–4.3.3 | GroundStats: firepower to o[w], protection to c[t], add frontage | applied (WS-11 v0.2 §3.5, §4.3.2; per-class firepower v0.5) | `docs/research/lanchester-ground.md` §11 Proposals |  |
| P-07-L1 | Lanchester note | WS-07 kickoff (prompts/WS-07.md, POAM #52) | WS-07 reads this note; WS-07 owns K, λ, q, f_acq, π | applied (WS-07 v1.0 §3.7; marked v1.1) | `docs/research/lanchester-ground.md` §11 Proposals | #52 |
| P-WS11-MSC | Project doc "Manpower as content-defined specialty classes" | WS-11 | Personnel classes become content-defined specialty rows, not an enum | applied | Project doc `claude/P-xx_ws11_manpower_specialty_classes.md`; applied in WS-11 v0.2 §4.5, PR #35 |  |
| P-WS11-FPI | Project doc "Bounded force-potential index" | WS-11, ConOps P-10 via P-CON-F1 | Bounded, opponent-independent force-potential index replaces opponent-dependent military power | applied | Project doc `claude/P-xx_ws11_force_potential_index.md`; applied in WS-11 §4.13 |  |

## Reform proposals (2026-11-30)

From the WS-01 reform pass (`prompts/WS-01-reform.md`). P-CON-R* are applied in ConOps v0.6.

| ID | From | To | Summary | Status | Source | POAM # |
|---|---|---|---|---|---|---|
| P-CON-R1 | WS-01 | ConOps | Core/Full tiering (P-11), scope table with Core/Full/Out columns, depth per row | applied | ConOps v0.6 §1, §3, §5, §6 |  |
| P-CON-R2 | WS-01 | ConOps | Delegation and advance-to-interrupt in the core loop; P-12 one order path; SYS-011 | applied | ConOps v0.6 §2, §5, §9 |  |
| P-CON-R3 | WS-01 | ConOps | No scripted events in Core; one notification contract; SYS-012 | applied | ConOps v0.6 §2, §3, §6, §9 |  |
| P-CON-R4 | WS-01 | ConOps | Thin proxy support (rebel_support) in Core; nonstate actors Full in WS-12 | applied | ConOps v0.6 §3, §6, §10 |  |
| P-CON-R5 | WS-01 | ConOps | Decolonization: ≤ 8 latent colonial polities, total ≤ 55 | applied | ConOps v0.6 §3, §4 |  |
| P-CON-R6 | WS-01 | ConOps | Standing rules of engagement per grouping; subgrid and altitude bands stay Core | applied | ConOps v0.6 §3, §6, §6.1 |  |
| P-CON-R7 | WS-01 | ConOps | 1955 only Core start; no hard-coded start date (SYS-007 acceptance) | applied | ConOps v0.6 §3, §4, §9 |  |
| P-CON-R8 | WS-01 | ConOps | Integration gates G1 (after M5) and G2 (after M6); SYS-010 | applied | ConOps v0.6 §8, §9 |  |
| P-CON-R9 | WS-01 | ConOps | Workstream map: WS-08a/b/c, WS-12 placeholder; order from here | applied | ConOps v0.6 §10 |  |
| P-CON-R10 | WS-01 | ConOps | Risks R-1–R-4 mitigations updated; new R-7 to R-9 | applied | ConOps v0.6 §8 |  |
| P-02-R1 | WS-01 | WS-02 | Snapshot budget 8 → 16 MB; memory table and bench at ≤ 55 polities, 3 high-fidelity AI | applied (WS-02 v1.5) | prompts/WS-01-reform.md §3.5, §6; WS-02 v1.5 §9.1 | #122 |
| P-02-R2 | WS-01 | WS-02 | Compressed disk saves via allowlisted pure-Rust codec; hash on uncompressed bytes | applied with changes (WS-02 v1.5: codec field Core, compression Full ARC-064) | prompts/WS-01-reform.md §3.5; WS-02 v1.5 §9.1 | #122 |
| P-02-R3 | WS-01 | WS-02 | SetDelegation/SetInterrupts orders; log only SetDelegation; D2 runs delegated player subsystems | applied with changes (WS-02 v1.5: interrupt set is a session setting, not an order) | prompts/WS-01-reform.md §3.6, §6.2 D-18(f); WS-02 v1.5 §9.1 | #122 |
| P-02-R4 | WS-01 | WS-02 | Notification contract for every subsystem; drop scripted events from R2 | applied with changes (WS-02 v1.5: + audience field) | ConOps SYS-012, D-3; WS-02 v1.5 §9.1 | #122 |
| P-02-R5 | WS-01 | WS-02 | Start year from content; CI check against hard-coded years in sim code | applied (WS-02 v1.5) | ConOps SYS-007, D-11; WS-02 v1.5 §9.1 | #122 |
| P-06-A1 | WS-02 | WS-06 §3.7 | ai::decide takes a SubsystemSet (AI polity: all; player: Auto set in D2; advise: one subsystem); player Strategy from player beliefs when any subsystem is non-Manual | applied (WS-06 v0.4 §3.7, §3.8, DIP-110; accepted with one clarification: macro narrowing to `dip` inside `ai::decide`; P-02-D4 amended to match) | `docs/specs/WS-02-architecture.md` §9.2 (v1.5) | #126, #141 |
| P-CON-A1 | WS-02 | ConOps §11 | Close OQ-11: always-on interrupts = every Critical notification visible to the player, plus (v1.6) kinds registered with `deadline: Some(s)` while the player's s is not Auto; advance cap default 12 ticks, set {1, 3, 6, 12, 24, 60} | applied (ConOps v0.7 §2, §11; with the v1.6 amendment) | `docs/specs/WS-02-architecture.md` §9.2 (v1.5), OQ-A7 | #137 |
| P-03-R1 | WS-01 | WS-03, WS-10 | §6.1 batch N restated in polity-runs with live subsystems and runtime | applied (WS-03 v0.8 §6.0; WS-10 part via P-10-E1) | prompts/WS-01-reform.md §6.1; applied: WS-03 v0.8 §6.0, ECO-130/131 | #123 |
| P-03-R2 | WS-01 | WS-03 | Structural-belief memory at ≤ 55 polities; lazy beliefs for latent colonies if cheaper | applied (WS-03 v0.8: 1.45 MB, eager allocation; lazy declined) | ConOps §4, D-15; applied: WS-03 v0.8 §3.11 | #123 |
| P-03-G1 | WS-04 (M2(c)) | WS-03 | Per-run tax schedules in prototypes/economy/distribution.py (prototype only) | accepted (prototype only; WS-03 v0.8 §8.1) | prototypes/governance/FINDINGS.md G-34 | #111, #166 |
| P-03-G2 | WS-04 (M2(c)) | WS-03 | Pass tau_e/tau_w from ctrl to wealth_groups.step (prototype only) | accepted (prototype only; WS-03 v0.8 §8.1) | prototypes/governance/FINDINGS.md G-34 | #111, #166 |
| P-04-R1 | WS-01 | WS-04 | rebel_support into revolution hazard and unrest; colonial path covers latent and grouped polities | applied (WS-04 v0.6 with the P-04-D6 form; §4.12 coverage; GOV-047, GOV-055) | D-4, D-5, D-15 | #124 |
| P-06-R1 | WS-01 | WS-06 | Player delegation in Core (reopens OQ-D5); player Strategy from player beliefs | applied (WS-06 v0.3, accepted with changes: §3.8, DIP-110–114) | D-2, D-18(f); WS-06 v0.3 §8.1 | #126 |
| P-06-R2 | WS-01 | WS-06 | rebel_support order mirroring patron_support; detection and reputation via compliance | applied (WS-06 v0.3, accepted with changes: §4.14, DIP-120–123) | D-4; WS-06 v0.3 §8.1 | #126 |
| P-06-R3 | WS-01 | WS-06, WS-10 | §7.2 batch N in polity-runs with live subsystems and runtime | applied (WS-06 v0.3 §7.2); WS-10 part via P-10-D1 | D-9; WS-06 v0.3 §8.1 | #126, #132 |
| P-07-R1 | WS-01 | WS-07 | Standing ROE semantics (Engage, EvadeIf, WithdrawIf) and decline-engagement rule | applied with changes (WS-07 v1.1 §3.8, §4.2.5, §4.4 item 10, §4.5; two thresholds per P-07-F3; break-off by forecast Full, CBT-066; CBT-013, 027, 065) | D-8, D-18(e) | #127 |
| P-08a-R1 | WS-01 | WS-08a | ≤ 8 latent colonial polities, total ≤ 55; grouping; close OQ-W5 | applied with changes (WS-08a v0.5: 8 polities, Sahel + Madagascar also merged; D11, WLD-026) | D-5, D-15; WS-08a §8.2 | #128 |
| P-08a-R2 | WS-01 | WS-08a | Canon §6 hooks as documentation and G2 calibration targets, not runtime events | applied (WS-08a v0.5, D12, WLD-033, canon §6 G2 column) | D-3, D-16; WS-08a §8.2 | #128 |
| P-08b-R1 | WS-01 | WS-08b | Split resources (§4.4–4.8) into WS-08c; debris, facility damage, skyhook Full | applied (WS-08b v0.6, WS-08c v0.1; WLD-057 moved too; Full text in docs/specs/full/WS-08b-full.md) | D-18(c), §3.1 | #129 |
| P-11-R1 | WS-01 | WS-11 | ROE field on groupings/postures with doctrine defaults; SetRoe order | applied with changes (WS-11 v0.5: `Roe` = two optional thresholds on groups and posture defaults; resolved in `UnitCombatView.roe`; FRC-073) | D-8, D-18(e) | #130 |
| P-10-R1 | WS-01 | WS-10 | Batch budget (smoke vs nightly, N in polity-runs) and gate bands for G1, G2 | applied (WS-10 v0.1 §4) | D-6, D-9, D-16 | #132 |
| P-CON-R11 | WS-01 | ConOps §3 AI polities row, SYS-008 | D-17a: Core = player + 5 high-fidelity AI (6 HF, the benched maximum); tests, G1 and CI smoke at `ai_high` = 3; Full ceiling stays 6 until a bench rerun | applied (ConOps v0.7 §3, SYS-008) | `prompts/WS-01-reform.md` D-17a (Sean, 2026-12-02) | #199 |
| P-02-R6 | WS-01 | WS-02 §5 (target, ARC-090, snapshot mix) | Core counts become player + 5 HF AI: the 6-HF case that `bench` reported for information becomes the SYS-008 gate; re-check ≤ 100 ms and the 16 MB snapshot with the v1.6 additions | applied (WS-02 v1.6 §5, ARC-090: 6 HF is the SYS-008 gate; ≈ 8.1 / 9.8 MB) | `prompts/WS-01-reform.md` D-17a (Sean, 2026-12-02) | #199 |
| P-03-R3 | WS-01 | WS-03 header, §6 budget, ECO-132 | Core counts player + 5 HF AI in the R2–R4 budget and the ECO-132 bench | applied (WS-03 v0.9) | `prompts/WS-01-reform.md` D-17a (Sean, 2026-12-02) | #199 |
| P-05-R1 | WS-01 | WS-05 header, RND-012, §7 batch examples | Text: Core HF polities are player + 5; batch sizes stay in polity-runs (D-9), so only the examples change | applied (WS-05 v0.6 header, RND-012, §7; text only) | `prompts/WS-01-reform.md` D-17a (Sean, 2026-12-02) | #199 |
| P-06-R4 | WS-01 | WS-06 DIP-083, DIP-091, §4 memory, §4.13, §7.2, OQ-D4; prototypes/ai/PLAN.md | Core `n_high_max` 4 → 6 (= Full); budgets and G2 nightly at player + 5, smoke at 3. Consequence: no promotion headroom at the Core start, so DIP-083 promotes only after a demotion or a polity's end [owner confirms, or proposes 7 with a WS-02 bench] | applied (WS-06 v0.4: `n_high_max` 6, no seventh slot; §3.6, §4.11, §4.13, §7.2, DIP-071, 083, 091, 092, OQ-D4; PLAN.md) | `prompts/WS-01-reform.md` D-17a (Sean, 2026-12-02) | #199 |
| P-08a-R3 | WS-01 | WS-08a D13, WLD-004, WLD-005, §3.2, `setting.ron` | `ai_high` default 3 → 5 (cap ≤ 5 unchanged); `default_high` priority Donovia, Ariana, Olvana, Himaldesh, Atlantica, Hesperia, Hinode, Lorande [Sean's order; the owner may reorder with a reason]; test scenarios set `ai_high` = 3; canon §2 line updated | applied (WS-08a v0.6: D13, WLD-004, WLD-005, canon §4.1; content and tests move with the code, #153) | `prompts/WS-01-reform.md` D-17a (Sean, 2026-12-02) | #199 |
| P-09-R1 | WS-01 | WS-09 latency targets, UI-101, UI-102 | Core counts player + 5 HF for the snapshot and latency benches | applied (WS-09 v0.3 §3.3, UI-101, UI-102) | `prompts/WS-01-reform.md` D-17a (Sean, 2026-12-02) | #199 |
| P-09-C1 | WS-07 | WS-09 §3.2, UI-086 | Text only: use `report_as_seen` (WS-07 §3.4a) for engagement reports and drop the pre-U1 fallback; no unit count without a contact entry; records older than 3 ticks show public fields only; UI-130 reads `own_units` | applied (WS-09 v0.3 UI-086, UI-130) | `docs/specs/WS-07-combat.md` §8.1a (v1.2) | #271 |
| P-10-R2 | WS-01 | WS-10 gate plan | Batch budget and G2 nightly at player + 5 HF AI (state the per-tick cost increase); G1, CI smoke and fixtures at `ai_high` = 3 | applied (WS-10 v0.1 D-V3, §4.1: +20 ms/tick, +26%) | `prompts/WS-01-reform.md` D-17a (Sean, 2026-12-02) | #199 |
| P-CON-E1 | WS-03 | ConOps | OQ-E5 ConOps §6 edits (single-year cohorts, payroll tax, IS-curve gap) | applied (ConOps v0.7 §6; WS-03 approved, S1) | docs/specs/WS-03-economy.md §9 OQ-E5; WS-03 v0.8 §7 OQ-E5, §8.2 | #168 |
| P-02-E1 | WS-03 | WS-02 §3.8, ARC-012 | D2 sees the economy as official statistics only: `PolityView::econ() -> EconView`; `gdp` in `own()`/`other()` reads `gdp_official`; compile_fail test (F-37) | applied (WS-02 v1.6 §3.8, ARC-012: `econ()`, `own()` → `OwnAggregates`, `gdp` reads `gdp_official`) | `docs/specs/WS-03-economy.md` §8.2 (v0.8) | #167 |
| P-04-E1 | WS-03 | WS-04 §4.4 | `shortage` term in the material breakdown (Δln(1 + o) from the shortage index), not the residual (F-36) | applied (WS-04 v0.6, GOV-038) | `docs/specs/WS-03-economy.md` §8.2 (v0.8); WS-04 v0.6 §9 | — |
| P-10-E1 | WS-03 | WS-10 gate plan | WS-03 batch table: N in polity-runs, live set "economy alone", runtime, CI smoke 32 vs. nightly 4,000 + 2,600 polity-runs | applied (WS-10 v0.1 §4.2) | `docs/specs/WS-03-economy.md` §6.0, §8.2 (v0.8) | #132, #169 |
| P-02-S1 | WS-08b | WS-02 §3.2, §3.3, §3.4, §5, §6 | Split: resources written by WS-08c, space by WS-08b; TAGS ("wld", "WS-08c"); wld.deposits range, memory rows and content list cite WS-08c | applied (WS-02 v1.6, text; code rename with #135) | `docs/specs/WS-08b-space.md` §8 (v0.6) | #122 |
| P-03-S1 | WS-08b | WS-03 | Resource-model references (§4.4–4.8, WLD-058, WLD-089) read WS-08c; text only | applied (WS-03 v0.8) | `docs/specs/WS-08b-space.md` §8 (v0.6); applied: WS-03 v0.8 §2.2, §2.3, §3.1, §3.5, §3.6 | #123 |
| P-04-S1 | WS-08b | WS-04 | Resource references (diverted rents, extraction_share source, OQ-G8 note) read WS-08c; text only | applied (WS-04 v0.6, text) | `docs/specs/WS-08b-space.md` §8 (v0.6) | #124 |
| P-05-S1 | WS-08b | WS-05 §3.7, §8 | Resource capability flags, fissile index and the deposit subject range cite WS-08c; text only | applied (WS-05 v0.6 §3.7, §8 P-02a row; text only) | `docs/specs/WS-08b-space.md` §8 (v0.6) | #125 |
| P-06-S1 | WS-08b | WS-06 §3.4, §4.7.5, §4.9.4 | extraction_rights/SurveyAccess consumers WS-08c (and WS-08b for extractors); believed NPV = WS-08c deposit_npv; "spc" policy hosted by WS-08b calls WS-08c's rule; text only | applied (WS-06 v0.4, text: §3.4, §3.5, §3.7, §4.3.1, §4.6.1, §4.9.4) | `docs/specs/WS-08b-space.md` §8 (v0.6) | #126 |
| P-08a-S1 | WS-08b | WS-08a §3.2, WLD-017, WLD-047 | Resource layer, deposit IDs and deposit_start.ron cite WS-08c; text only | applied (WS-08a v0.5, text only) | `docs/specs/WS-08b-space.md` §8 (v0.6); status also: WS-08a §8.2 (v0.5) | #128 |
| P-11-S1 | WS-08b | WS-11 §3.9, §4.11 | Fissile index cites WS-08c §4.6; text only | applied (WS-11 v0.5, text: §3.9, §4.11.1, FRC-100) | `docs/specs/WS-08b-space.md` §8 (v0.6) | #130 |
| P-CON-S1 | WS-08b | ConOps §3 space map row | Move "prospecting" from the space map row to the resources row (WS-08c) | applied (ConOps v0.7 §3) | `docs/specs/WS-08b-space.md` §8 (v0.6) | #134 |
| P-02-S2 | WS-08b | WS-02 §3.3, §3.4 (notifications) | Register the six `spc.*` kinds (WS-08b §3.6; none Critical, all Core), owner tag `spc`: `spc.launch`, `spc.mission_arrived`, `spc.facility_completed` (Info); `spc.mission_lost`, `spc.supply_low`, `spc.facility_abandoned` (Warning); suggested interrupts on the three Warnings | applied (WS-02 v1.6 §3.3 kind index) | `docs/specs/WS-08b-space.md` §8 (v0.7) | #251 |
| P-05-S2 | WS-08b | WS-05 §3.7 (flag list), §6.3 (flag table) | Text only: `cap.isru` has no Core reader (no WS-08b Core row gates on it); `cap.lander` is read by WS-08c's `survey.in_situ`, not WS-08b; WS-08b's Core rows read only `cap.aerocapture`; flags stay granted, no content or RND-059 change | applied (WS-05 v0.8 §3.7, §6.3 flag table; text) | `docs/specs/WS-08b-space.md` §8 (v0.7) | #252 |

## UI direction proposals (2026-12-01)

From the WS-09 pre-kickoff (`docs/design/WS-09-ui-direction.md` §11).

| ID | From | To | Summary | Status | Source | POAM # |
|---|---|---|---|---|---|---|
| P-CON-U1 | WS-09 | ConOps §3, §6, §7 | Symbology is APP-6 via milsymbol (was MIL-STD-2525) | applied (ConOps v0.7 §3, §6, §7; S10) | `docs/design/WS-09-ui-direction.md` §8, §11 | #157 |
| P-04-U1 | WS-09 | WS-04 §6 | Faction display fields `color` (hex) and `glyph` (one letter), unique per polity, validated | applied as Full (WS-04 v0.6 GOV-017) | `docs/design/WS-09-ui-direction.md` §6, §11 | #156 |
| P-08a-U1 | WS-09 | WS-08a | (a) Natural Earth admin-1 display geometry merged to regions; (b) optional `Polity.flag` asset path, DATE flags as content; (c) optional `offices.ron` curated office names (Full); (d) optional `Polity.color` identity color (added in WS-09 v0.1) | applied with changes (WS-08a v0.6: (a) display geometry, display only, `area_km2` unchanged, D14, WLD-027; (b) `Flag { asset, source, distribution }`, WLD-018; (c) Full, WLD-028; (d) WLD-019; content and code pending: #261, #262, #154) | `docs/design/WS-09-ui-direction.md` §3, §4, §8, §11; `docs/specs/WS-09-ui.md` §8 (v0.1) | #155, #261, #262 |

## WS-09 v0.1 proposals (2026-12-01)

From the WS-09 Draft v0.1 (`docs/specs/WS-09-ui.md` §8). "Full candidate" rows ask the owner only to note that the screen is Full; the data stays as tiered. **Sean concurred with all as recommended (WS-09 v0.2, 2026-12-02)**; owners apply them in their next revisions. v0.2 amends P-02-U3 and P-11-U1 and adds P-02-U5, P-06-U2 and P-CON-U3.

| ID | From | To | Summary | Status | Source | POAM # |
|---|---|---|---|---|---|---|
| P-02-U1 | WS-09 | WS-02 §3.2, §3.3 I1 | Keep this tick's applied `Observation`s in `World` (with `tick`) so the ring holds evidence for belief annexes | applied with change (WS-02 v1.6 §3.2, ARC-017: `World.observations`; no `tick` field, the snapshot dates it) | `docs/specs/WS-09-ui.md` §8 (v0.1) | #180 |
| P-02-U2 | WS-09 | WS-02 §3.3 | Define `TickReport` (player's D2 orders with gate results, rejected orders) and a pure `validate_orders` (D1 validator + `gate_orders` in log order) | applied (WS-02 v1.6 §3.3, ARC-110; with P-02-G2) | `docs/specs/WS-09-ui.md` §8 (v0.1) | #180 |
| P-02-U3 | WS-09 | WS-02 §3.3 I2, §3.5 | Define `Recorder`: whole-run series of player-visible headline and chart keys, outside `World` and the hash; `series` query. **v0.2:** also the player-visible notification log (cable archive) | applied (WS-02 v1.6 §3.5, §3.7, ARC-111: in `History` and saves, outside `World` and the hash) | `docs/specs/WS-09-ui.md` §8 (v0.1) | #180 |
| P-02-U4 | WS-09 | WS-02 §3.1 | Dependency allowlist rows for the front end: milsymbol (MIT, runtime), Playwright (dev-only), bundled OFL fonts | applied (WS-02 v1.6 §3.1, ARC-005) | `docs/specs/WS-09-ui.md` §8 (v0.1) | #180 |
| P-03-U1 | WS-09 | WS-03 §3.16 | Full candidate: detailed incidence table and cohort pyramid screens (S-TRS-6 in v0.1; S-TRS-7 from v0.3, P-03-U2); data and ECO-045 stay Core (D-18(b)) | applied (WS-03 v0.9 §3.16) | `docs/specs/WS-09-ui.md` §8 (v0.1) | #181 |
| P-04-U2 | WS-09 | WS-04 §3.4 | Pure `gate_preview`: per-order gate plus each vetoing institution's margin, ethics slack per axis, PC cost | applied with changes (WS-04 v0.7 §3.4, GOV-100: `vetoes` lists every institution whose scope covers the order, signed; `Veto` names the smallest margin; Core, new row) | `docs/specs/WS-09-ui.md` §8 (v0.1) | #181 |
| P-04-U3 | WS-09 | WS-04 §3.5, §4.1 | `Institutions.preset: Option<PresetId>` (preset last applied; `None` if custom); shape only, for office names | applied (WS-04 v0.7 §3.5, §4.1; start overrides keep their base preset) | `docs/specs/WS-09-ui.md` §8 (v0.1) | #181 |
| P-05-U1 | WS-09 | WS-05 §3.10 | `believed_stats_band(view, design)`: p10 and p90 `DesignStats` under the viewer's beliefs | applied (WS-05 v0.6 §3.10, RND-055; deterministic p10/p90 band) | `docs/specs/WS-09-ui.md` §8 (v0.1) | #181 |
| P-05-U2 | WS-09 | WS-05 annex §F | Full candidate: contractor register screen | applied (WS-05 v0.6 annex §F) | `docs/specs/WS-09-ui.md` §8 (v0.1) | #181 |
| P-06-U1 | WS-09 | WS-06 §3.8 | (a) Text: align `ai::advise` return type with WS-02 `advise`; (b) Full: per-order utility breakdown for Advisor memos | applied (WS-06 v0.4: (a) text §3.7, §3.8, DIP-112; (b) Full DIP-115, annex §A3) | `docs/specs/WS-09-ui.md` §8 (v0.1) | #181 |
| P-07-U1 | WS-09 | WS-07 §3.4 | Pure `report_as_seen(world, record, viewer)`: own side exact, other sides as observations | applied with changes (WS-07 v1.2 §3.4a, CBT-095; `UnitResult.owner`; no unit count without a contact entry) | `docs/specs/WS-09-ui.md` §8 (v0.1) | #181 |
| P-07-U2 | WS-09 | WS-07 §3.4 | Full candidate: hits, leakers, overkill in the engagement annex | applied (WS-07 v1.2 §3.4a, note only: already Core record fields; the annex is WS-09 UI-130) | `docs/specs/WS-09-ui.md` §8 (v0.1) | #181 |
| P-08b-U1 | WS-09 | WS-08b §3 | Register `spc.*` notification kinds (supply below `abandon_below`, abandoned, mission arrived, launch, facility completed) | applied with changes (WS-08b v0.7 §3.6, new Core WLD-108: six `spc.*` kinds, none Critical; `spc.mission_lost` (Warning) covers a failed launch and any later failed maneuver, so `spc.launch` is Info only; audience Own for all six, since other polities see launches through I1 observations; registration P-02-S2) | `docs/specs/WS-09-ui.md` §8 (v0.1) | #181, #250 |
| P-08c-U1 | WS-09 | WS-08c §3 | Register `wld.*` notification kinds (survey completed, deposit discovered, development completed, any price band) | applied (WS-08c v0.2 §3.7, WLD-107: seven kinds incl. body discovered, development stalled, public price band, order rejected) | `docs/specs/WS-09-ui.md` §8 (v0.1); WS-08c v0.2 §8.1 | #181, #142 |
| P-11-U1 | WS-09 | WS-11 §3.5, §4.14 | Pure `contacts(world, viewer)`: foreign units detected this tick or carried from earlier detections, by region; detection rule is WS-11's. **v0.2 (Sean):** a per-polity contact log (region, domain, echelon and owner estimates, source engagement/ISR/intelligence, month seen) kept 3 ticks; display age is a UI setting | applied with changes (WS-11 v0.6 §4.14.3, FRC-093: `cell: Cell` not region; same-key reports merged with `count`; cap 2,048; high-fidelity polities only; detection = WS-07 §4.2.4 formula drawn by WS-11) | `docs/specs/WS-09-ui.md` §8 (v0.2) | #181 |
| P-02-U5 | WS-09 | WS-02 §3.3 | `Stop::EndOfRun(EndReason)` with `EndDate` and `PlayerPolityEnded`; `step`/`advance` refuse past it; end date from the scenario, default 2060-12 | applied (WS-02 v1.6 §3.3, §6, ARC-112; `header.end`) | `docs/specs/WS-09-ui.md` §8 (v0.2) | #180 |
| P-06-U2 | WS-09 | WS-06 §4 (intelligence) | Intelligence collection yields `Sighting`s of the target's units into the collector's contact log (P-11-U1); rate and accuracy from Q_ij | applied (WS-06 v0.4 §4.5.4, DIP-045 Core; WS-11 side P-11-D2) | `docs/specs/WS-09-ui.md` §8 (v0.2) | #181 |
| P-CON-U3 | WS-09 | ConOps §2 | The run also ends when the player's polity is absorbed or extinguished; observer mode is Full | applied (ConOps v0.7 §2; observer mode Full; with S9 countervalue end, Full) | `docs/specs/WS-09-ui.md` §8 (v0.2) | #185 |
| P-CON-U2 | WS-09 | ConOps OQ-11 | Close OQ-11's WS-09 half: default interrupts = owners' ● marks + every Critical; WS-06 deadline kinds locked on unless `dip` is Auto | applied (ConOps v0.7 §2, §11) | `docs/specs/WS-09-ui.md` §8 (v0.1) | #137 |
| P-05-U3 | WS-09 | WS-05 §3.10 | `estimate(draft, base?)` returns χ, revision effort and months; `market_quotes(Item::Variant)` returns the seller's price P with its interval before the request is filed. The UI shows them and computes neither | proposed | `docs/specs/WS-09-ui.md` §8 (v0.3) | #302 |
| P-03-U2 | WS-09 | WS-03 §3.16 | Text: the screen for P-03-U1 is S-TRS-7 after the Treasury split (OQ-UI-8) | proposed | `docs/specs/WS-09-ui.md` §8 (v0.3) | #302 |
| P-CON-U4 | WS-09 | ConOps §4 (screen and Core list) | Text: Core adds S-RND-5 Requirements and splits the Treasury bulletin and budget into S-TRS-1–3 (v0.3, D18, D19) | proposed | `docs/specs/WS-09-ui.md` §8 (v0.3) | #302 |

## WS-04 v0.6 proposals (2026-12-01)

From the WS-04 owner revision (`docs/specs/WS-04-governance.md` §9.2).

| ID | From | To | Summary | Status | Source | POAM # |
|---|---|---|---|---|---|---|
| P-02-G1 | WS-04 | WS-02 §3.3, §3.4 | Register the 15 `gov.*` notification kinds (WS-04 §3.7); `SetConscriptionTerms` is `Subsystem::Gov`; `BlockReason::LawForbids` in the gate type | applied (WS-02 v1.6 §3.3: kind index, subsystem rule, `LawForbids` re-exported) | `docs/specs/WS-04-governance.md` §9.2 (v0.6) | #160 |
| P-03-G3 | WS-04 | WS-03 §2.4 | `real_disp_income` and `disp_growth_12m` are net of `inflation_loss` (G-33, GOV-037) | applied (WS-03 v0.8 §2.4) | `docs/specs/WS-04-governance.md` §9.2 (v0.6); `prototypes/governance/FINDINGS.md` G-33 | #161 |
| P-06-G1 | WS-04 | WS-06 §3.4, §4.9.4, §4.14.4 | Text alignment: AI Unity intensity 1; `revolution_odds` signature; `JoinWar` gate; `elected_executive` rule | applied (WS-06 v0.4, text: §3.3, §3.5, §4.9.4, §4.14.4) | `docs/specs/WS-04-governance.md` §9.2 (v0.6) | #162 |
| P-11-G1 | WS-04 | WS-11 §3.7, §4.5 | Conscription term and draft band via `SetConscriptionTerms`; ordered `WomensStatus` enum | applied (WS-11 v0.5 §3.7, §4.5.4; FRC-030, FRC-032) | `docs/specs/WS-04-governance.md` §9.2 (v0.6) | #163 |
| P-10-G1 | WS-04 | WS-10 gate plan | WS-04 §7.2 batch table (polity-runs, smoke vs. nightly) and per-preset coup/revolution bands for G1/G2 | applied (WS-10 v0.1 §4.2, §4.4 G1-04/05, widened per D-V9) | `docs/specs/WS-04-governance.md` §9.2 (v0.6) | #132 |

## WS-04 v0.7 proposals (2026-12-04)

From the WS-04 response session (`docs/specs/WS-04-governance.md` §9.2).

| ID | From | To | Summary | Status | Source | POAM # |
|---|---|---|---|---|---|---|
| P-02-G2 | WS-04 | WS-02 §3.3 (with P-02-U2) | Surface `gate_preview` and `GatePreview` to the front end: re-export with `Gate` and `BlockReason`; `validate_orders` returns each player order's `GatePreview`; own polity only; placement (session call on `&World` or a player `PolityView` accessor) is WS-02's call | applied (WS-02 v1.6 §3.3, ARC-110: `validate_orders` returns `GatePreview`; session call on `&World`) | `docs/specs/WS-04-governance.md` §9.2 (v0.7) | #241 |

## WS-04 v0.8 proposals (2026-12-05)

From the WS-04 factions and institutions revision (`docs/specs/WS-04-governance.md` §9.2).

| ID | From | To | Summary | Status | Source | POAM # |
|---|---|---|---|---|---|---|
| P-02-G3 | WS-04 | WS-02 §3.3, §3.5 (D2 memory) | Register six `gov.*` kinds: `gov.coalition_fragile`, `gov.opposition_mobilized`, `gov.floor_crossing`, `gov.institution_resists` (Warning), `gov.no_confidence` (Critical), `gov.demand` (Info); WS-04 breakdowns ≈ 160 → ≈ 230 `Tracked` per HF polity (≈ 85 KB), ideals `Lazy` | applied (WS-02 v1.6 §3.3 kind index, §5 breakdown estimate) | `docs/specs/WS-04-governance.md` §9.2 (v0.8) | #244 |
| P-09-G1 | WS-04 | WS-09 Government desk | Show blocs, N_eff, agenda, negative-majority and divided-government flags, institutional α_eff and morale, climate and window; labels if GOV-029 is promoted. Display only | applied (WS-09 v0.3 UI-076; labels stay Full) | `docs/specs/WS-04-governance.md` §9.2 (v0.8) | #245 |

## WS-11 v0.5 proposals (2026-12-01)

From the WS-11 owner revision (`docs/specs/WS-11-force-design.md` §8.1).

| ID | From | To | Summary | Status | Source | POAM # |
|---|---|---|---|---|---|---|
| P-02-F1 | WS-11 | WS-02 §3.3, §3.4 | Register the 13 `frc.*` kinds (WS-11 §3.10; `frc.intake_capped` Full); `SetRoe` is `Subsystem::Force`; `EventKind` gains `ForcesAbsorbed`, `BaseInactive`; R5b reads this tick's `dip.absorbed` | applied (WS-02 v1.6 §3.3) | `docs/specs/WS-11-force-design.md` §8.1 (v0.5) | #173 |
| P-02-F2 | WS-11 | WS-02 §3.2, §5 | Text: `World.force` comment adds contact logs; §5 snapshot `force` row + ≤ 0.13 MB at 4 HF (≈ 1.4 / 2.8 MB), + ≤ 0.20 MB at D-17a's 6 (WS-11 §4.14.3); no range, stage, tag or `PolityView` change | applied (WS-02 v1.6 §3.2, §5, text) | `docs/specs/WS-11-force-design.md` §8.1 (v0.6) | #231 |
| P-07-F3 | WS-11 | WS-07 (with P-07-R1) | Read standing ROE only as resolved `UnitCombatView.roe` (as-seen: doctrine default); `Roe` is two optional thresholds (`evade_below`, `withdraw_below`), not a three-variant enum; withdrawal via `withdraw_to` | applied (WS-07 v1.1 §3.2, §3.8, CBT-013) | `docs/specs/WS-11-force-design.md` §8.1 (v0.5) | #127 |
| P-02-C3 | WS-07 | WS-02 §3.3, §3.4 (notifications) | Register the five `cbt.*` notification kinds (WS-07 §3.9; none Critical, all Core) | applied (WS-02 v1.6 §3.3 kind index) | `docs/specs/WS-07-combat.md` §8.1 (v1.1) | #175 |
| P-10-C1 | WS-07 | WS-10 gate plan | Decide whether C11 CSIS/RAND outcome bands become G2 gates (else Full-tier verification); add the WS-07 §7 combat batch check to the G2 batch | applied (WS-10 v0.1 D-V6: C11 Full-tier, VV-050; §7 check in G2-I) | `docs/specs/WS-07-combat.md` §8.1 (v1.1) | #132 |
| P-02-V1 | WS-10 | WS-02 §3.9, ARC-071 | New `orchestra gate` command (cli crate only): run-level reducers over each tick's events, world notifications (all audiences) and listed vars; band verdict JSON; exit 1 on a gate fail; thread-independent output | proposed | `docs/specs/WS-10-vv.md` §8.2 (v0.1) | #321 |
| P-CON-V1 | WS-10 | ConOps §9 SYS-010, §11 OQ-9 | SYS-010 G2: first heavy-launch date as the Core surrogate for the first crewed landing (Full once content has a crewed lander); close OQ-9 with WS-10 v0.1 §4. Sean decides | (a) withdrawn (Sean 2026-12-09, D-19: crewed lander, stations, bases in Core; re-confirmed WS-01 #350); (b) applied (ConOps v0.8 §11 OQ-9) | `docs/specs/WS-10-vv.md` §8.2, D-V7 (v0.1) | #322 |
| P-05-V1 | WS-10 | WS-05 §7 | Text: batch stability runs in the gate batches (800 HF polity-runs in G1, 1,200 in G2); its rows are G1-07 | proposed | `docs/specs/WS-10-vv.md` §8.2 (v0.1) | #323 |
| P-06-V1 | WS-10 | WS-06 §7.2 | Text: four rows are G2 gate bands (war onsets, casus foederis, NuclearUse, relations health); the rest are calibration bands | proposed | `docs/specs/WS-10-vv.md` §8.2 (v0.1) | #323 |
| P-07-V1 | WS-10 | WS-07 §7 | Text: the combat batch check runs on G2's AI-only world-runs with ≥ 1 war, not scripted wars | proposed | `docs/specs/WS-10-vv.md` §8.2 (v0.1) | #323 |
| P-08a-V1 | WS-10 | WS-08a canon §6, `settings/date/` | Confirm the polity IDs of G2's decolonization set and nuclear start set; note WS-10 sets the widths | proposed | `docs/specs/WS-10-vv.md` §8.2 (v0.1) | #323 |
| P-08b-V1 | WS-10 | WS-08b §3.3, §4.9.1–4.9.2 | State the launch event's fields (polity, site, vehicle, payload kind, ok) for the first-satellite and heavy-lift reducers | proposed | `docs/specs/WS-10-vv.md` §8.2 (v0.1) | #323 |
| P-11-V1 | WS-10 | WS-11 §7 | Text: "1,000 AI runs" → ≥ 1,000 HF polity-runs, measured in G2 | proposed | `docs/specs/WS-10-vv.md` §8.2 (v0.1) | #323 |
| P-11-C7 | WS-07 | WS-11 §4.7.4 | Text: evade_below declines before an engagement (break-off Full, CBT-066); withdraw_below relocates only ground units; ROE exits never capture | applied (WS-11 v0.6 §4.7.4, text) | `docs/specs/WS-07-combat.md` §8.1 (v1.1) | #176 |
| P-CON-C1 | WS-07 | ConOps §3 Combat row, OQ-10 | Close OQ-10 with WS-07 §4.2.5 (decline rule); add break-off by re-forecast to the Combat row's Full column | applied (ConOps v0.7 §3, §11) | `docs/specs/WS-07-combat.md` §8.1 (v1.1) | #177 |
| P-CON-F3 | WS-11 | ConOps §11 | Close OQ-8: Core content tranches are WS-05 v0.5 §6.3 and WS-11 v0.5 §6.4 | applied (ConOps v0.7 §11) | `docs/specs/WS-11-force-design.md` §8.1 (v0.5) | #134 |

## WS-08c v0.2 proposals (2026-12-02)

From the WS-08c owner revision (`docs/specs/WS-08c-resources.md` §8.2).

| ID | From | To | Summary | Status | Source | POAM # |
|---|---|---|---|---|---|---|
| P-02-K1 | WS-08c | WS-02 §3.3, §3.4 (notifications) | Register the seven `wld.*` kinds (WS-08c §3.7; none Critical, all Core), source `"wld"` | applied (WS-02 v1.6 §3.3 kind index) | `docs/specs/WS-08c-resources.md` §8.2 (v0.2) | #189 |
| P-03-K1 | WS-08c | WS-03 §2.2, §2.3, §3.6, §3.13 | `resource_development` and `exploration` pay min(appropriation, WS-08c demand) and publish funded fractions; capex input split `capex_state`/`capex_private` plus `exploration_due`; macro rents in real RC (e/P = 1); text: σ = current `state_own`, line `soe_resource_take` | applied (WS-03 v0.9) | `docs/specs/WS-08c-resources.md` §8.2 (v0.2); WS-03 v0.9 §2.2, §2.3, §3.1, §3.6, §3.13, ECO-093, ECO-154 | #190 |
| P-04-K1 | WS-08c | WS-04 §3.4 (`Survey`, `DevelopDeposit` gate row) | Text: WS-08c checks ownership and capability, not funds; underfunding slows progress | applied (WS-04 v0.7 §3.4 gate row, text) | `docs/specs/WS-08c-resources.md` §8.2 (v0.2) | #190 |
| P-04-R2 | WS-01 | WS-04 §4.2, §6.2 | Three new blocs: Dependents (Transfer), Urban Masses, Financiers (sound-money term); unrepresented share ≤ 15% | applied (WS-04 v0.8, accepted with one change: snd_f via A_f only; §4.4, §6.2, GOV-018, GOV-019) | `docs/proposals/P-04-R2-R10_factions_institutions.md` | #290 |
| P-04-R3 | WS-01 | WS-04 §4.2, §4.4, GOV-016 | Salience on 2–8 axes; Overton window with drift driven by economic climate (12-month, 10-year gap, crisis persistence) | applied (WS-04 v0.8 §4.3a, §4.4; GOV-016 amended, GOV-023, GOV-024; OQ-G14 amended) | `docs/proposals/P-04-R2-R10_factions_institutions.md` | #290 |
| P-04-R4 | WS-01 | WS-04 §4.5, §4.10, §3.6, §3.7 | Faction agency: bloc cohesion, departure, mobilization, campaign, demands, AI responsiveness | applied (WS-04 v0.8, accepted with changes: two-sided campaign term, budget-line demands published only; §3.6, §4.5, §4.14, GOV-041/043/082 amended, GOV-102–104) | `docs/proposals/P-04-R2-R10_factions_institutions.md` | #290 |
| P-04-R5 | WS-01 | WS-04 §6 | Auto-labels for coalition and blocs (Full, MVP-eligible) | applied (WS-04 v0.8 as Full, MVP-eligible: annex §A, GOV-029) | `docs/proposals/P-04-R2-R10_factions_institutions.md` | #290 |
| P-04-R6 | WS-01 | WS-04 §6, axes.ron | Environment and Sovereignty axes (Full) | applied (WS-04 v0.8 as Full content: annex §B; GOV-020 reworded) | `docs/proposals/P-04-R2-R10_factions_institutions.md` | #290 |
| P-04-R7 | WS-01 | WS-04 §4.2, §4.6, §4.7 | Institutional autonomy α_i, corporate stake in vetoes, autonomous share out of clout pool, institutional morale | applied (WS-04 v0.8, option (c) with party-state subordination and §6a regions; no regional κ_B; §4.2, §4.7, §4.15, GOV-109–112) | `docs/proposals/P-04-R2-R10_factions_institutions.md` | #290 |
| P-04-R8 | WS-01 | WS-04 §4.2, §6.1 | Career judiciary share ι per preset (inquisitorial vs. adversarial) | applied (WS-04 v0.8 §4.1, §4.2, §6.1, GOV-113) | `docs/proposals/P-04-R2-R10_factions_institutions.md` | #290 |
| P-04-R9 | WS-01 | WS-04 §4.5 | Opposition blocs: partition by cohesion, negative majority, constructive no-confidence, floor-crossing | applied (WS-04 v0.8, accepted with changes: seed by expected opposition vote, greedy negative-majority test; §4.5, §4.14, annex §C, GOV-101, GOV-105–107) | `docs/proposals/P-04-R2-R10_factions_institutions.md` | #290 |
| P-04-R10 | WS-01 | WS-04 §7.2 | Calibration batches S12–S16 (cohesion, financial crisis vs. recession, Depression persistence, trade shock, boom) | applied (WS-04 v0.8 §7.2, GOV-108; orderings Core, magnitudes [D]; runs in #291) | `docs/proposals/P-04-R2-R10_factions_institutions.md` | #290 |
| P-04-R11 | WS-01 | WS-04 §4.4, §4.6 | Media exposure: rents × media autonomy lower L*, add an opposition outrage term and corruption capacity | applied (WS-04 v0.8 §4.4, §4.6, GOV-039) | `docs/proposals/P-04-R2-R10_factions_institutions.md` | #290 |
| P-03-R4 | WS-01 | WS-03 §3.8 | Banking-distress warning band when the financial sector is modeled (Full); confirm stress inputs read-only | proposed | `docs/proposals/P-04-R2-R10_factions_institutions.md` | #290; #246 (WS-03 answers; noted in WS-04 v0.8 §9.2) |
| P-05-K1 | WS-08c | WS-05 §6.3 Core tranche | Core lines granting `cap.offshore`, `cap.orbital_spectrometry`, `cap.observatory.1` (recommended: `cap.arctic` with offshore); confirm a Core spacecraft hull carries `survey_sensor`; answers P-08b-T1's WS-08c half | applied (WS-05 v0.6 §6.3 flag table: `civ.offshore` g1/g2, `sen.eoir` g1/g2, `comp.sat.survey_sensor` on `hull.sc.isr`) | `docs/specs/WS-08c-resources.md` §8.2 (v0.2) | #191 |
| P-06-K1 | WS-08c | WS-06 §3.4, §4.3.1 | `extraction_rights` ignores `Body`-scope clauses for Earth deposits; text only | applied (WS-06 v0.4, text: §3.4, §4.3.1, §4.7.5) | `docs/specs/WS-08c-resources.md` §8.2 (v0.2) | #192 |

## WS-06 v0.4 proposals (2026-12-04)

From the WS-06 response session (`docs/specs/WS-06-diplomacy-ai.md` §8.2). P-02-D4 and P-10-D1 are amended in place above.

| ID | From | To | Summary | Status | Source | POAM # |
|---|---|---|---|---|---|---|
| P-02-D5 | WS-06 | WS-02 §3.8 `PolityView`, ARC-012 | `PolityView` shows from `dip.rebel` only the viewer's own ops (as supporter) and from `dip.sightings` only the viewer's own; `dip.delegation` no longer exists | applied (WS-02 v1.6 §3.8, ARC-012) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 (v0.4) | #211 |
| P-11-D2 | WS-06 | WS-11 §3.5, §4.14 (contact log) | Pure `sighting_truth(world, j)` (tracked units' region, domain, echelon, sorted by unit id); contact log reads `dip.sightings` at R6b as `source: Intel` with `q` | applied (WS-11 v0.6 §3.8, §4.14.3, FRC-093; echelon ladder for the degraded step defined there) | `docs/specs/WS-06-diplomacy-ai.md` §8.2 (v0.4) | #212 |

## WS-01 design-variant proposals (2026-12-06)

From WS-01 (`docs/proposals/P-05-R3-R7_design_variants.md`). P-05-R2 and its companions were drafted 2026-12-04 as a Project doc; their rows were added here on 2026-12-06 while WS-05 v0.7's own rows sat on the stranded branch. On landing v0.7 (2026-12-07, #330) the duplicates were dropped: the rows are in § P-05-R2 capability requirements below.

| ID | From | To | Summary | Status | Source | POAM # |
|---|---|---|---|---|---|---|
| P-05-R3 | WS-01 | WS-05 §4.6.3 item 5, §3.2 | Revision development effort ∝ max(0.1, χ), months × max(0.25, √χ); RND-130 | applied (WS-05 v0.8 §4.6.3 item 5, RND-130; χ_min and √χ [D], OQ-R12) | `docs/proposals/P-05-R3-R7_design_variants.md` | #296, #301 |
| P-05-R4 | WS-01 | WS-05 §4.6.1, §4.6.3, §4.7.3, §6.3 | Hull options (`opt.stretch`, `opt.bay`, once each; absorbs `opt.naval`) and sibling hulls (`derivable_to`); refits only within hull and options; RND-131, RND-132 | applied (WS-05 v0.8 §4.6.7, §4.7.3, §6.3, RND-131, RND-132; `opt.naval` folded in; OQ-R13 siblings among Core hulls only) | `docs/proposals/P-05-R3-R7_design_variants.md` | #296, #301 |
| P-05-R5 | WS-01 | WS-05 §3.2, §3.3, §4.8.1–4.8.2 | Buyer-funded export variants: `Item::Variant`, `Sponsor::Buyer`, fixed price paid by buyer, seller owns and may adopt (F-15SA/QA → EX); RND-133 | applied with changes (WS-05 v0.8 §4.8.2a, RND-133: `RequestAcquisition` only, no `Variant` offers; state bureau runs it as `Arsenal`, seller government bears the overrun; `NoContractor` refusal; OQ-R14 seller adopts freely, `exclusivity_months` Full, annex §Q) | `docs/proposals/P-05-R3-R7_design_variants.md` | #296, #301 |
| P-05-R6 | WS-01 | WS-05 §4.8.1–4.8.3 | Licensee revisions; royalty on unchanged share; re-export needs licensor's tier; RND-134 | applied (WS-05 v0.8 §4.8.1, §4.8.2b, RND-134; χ_cum = 1 − Π(1 − χ_k)) | `docs/proposals/P-05-R3-R7_design_variants.md` | #296, #301 |
| P-05-R7 | WS-01 | WS-05 §3.3 (with P-05-R2 §9) | Revisions inherit the base requirement by default (P-05-R2 OQ-3); RND-135; B11 batch RND-136 | applied with one change (WS-05 v0.8 §3.3, §4.13.6, RND-135: the order may name another requirement or `None`; a buyer-attached requirement on a `Variant` is Full; B11 batch RND-136) | `docs/proposals/P-05-R3-R7_design_variants.md` | #296, #301 |

## WS-02 v1.6 proposals (2026-12-07)

| ID | From | To | Summary | Status | Source | POAM # |
|---|---|---|---|---|---|---|
| P-05-A2 | WS-02 | WS-05 §3.11 | Confirm `rnd.dead_end_consensus` and `rnd.delivery_halted` as Critical (always on), or raise them as Warning with ● | applied (WS-05 v0.8 §3.11: both kinds stay Critical; text) | `docs/specs/WS-02-architecture.md` §9.2 (v1.6) | #281 |
| P-06-A2 | WS-02 | WS-06 §3.9 | `dip.war_declared` Critical only for principals (Warning for other allies); register the three deadline kinds with `deadline: Some(Dip)` | proposed | `docs/specs/WS-02-architecture.md` §9.2 (v1.6) | #282 |
| P-08a-A1 | WS-02 | WS-08a §3.1, §6 | Ship a DATE scenario with `overrides: [AiHigh(3)]` for tests, G1 and CI smoke (answer to P-02-W4) | proposed | `docs/specs/WS-02-architecture.md` §9.2 (v1.6) | #283 |
| P-09-A1 | WS-02 | WS-09 §3.3 | IPC aligned to v1.6: `validate`/`gate_preview` → `validate_orders`; `TickReport`s from `sign`; observations without `tick`; `record`/`series`/`notification_log`; `EndOfRun` | applied (WS-09 v0.3 §3.3) | `docs/specs/WS-02-architecture.md` §9.2 (v1.6) | #284 |
| P-11-A2 | WS-02 | WS-11 FRC-141 | Bench at 6 HF and wartime; `force` share from that bench (WS-02 estimate ≈ 3.6 MB wartime > 3.3 MB; suggests ≤ 4.0 MB) | proposed | `docs/specs/WS-02-architecture.md` §9.2 (v1.6) | #232 |

## P-05-R2 capability requirements (2026-12-04)

Issued by the owner session (WS-01, letter R) and committed by WS-05 v0.7 with its design doc.

| ID | From | To | Summary | Status | Source | POAM # |
|---|---|---|---|---|---|---|
| P-05-R2 | WS-01 | WS-05 §3.2, §3.3, §3.10, §3.11, §4.5.3, §4.6.3, §4.7, §4.8.5, §5, §6, §7, annex §N | Capability requirements, competition, verification, quantity commitments, contractor draws, six derived stats, hull options | applied (WS-05 v0.7 §4.13, RND-110–127; multiyear commitments moved to Full, annex §Q; §18 answered as OQ-R7–R11, none left open in v0.8) | `docs/design/P-05-R2-capability-requirements.md` §17 | #330, #301 |
| P-06-R5 | WS-01 | WS-06 §4.9.4 | Requirement-path design rule: issue staff draft on trigger, best-value award, relax-and-reissue once, develop the most-named `needs`; at-risk and missed-KPP defaults (WS-05 §4.13.8). Multiyear branch is Full | proposed (WS-06 v0.4 ran without it; next WS-06 revision) | `docs/design/P-05-R2-capability-requirements.md` §17 | #333 |
| P-09-R2 | WS-01 | WS-09 | Requirement editor, proposal comparison, KPP ticks on S-RND-4 plates and S-RND-2 cards, the six new `rnd.*` kinds; display units for km/h-stored speeds (knots at sea, Mach for air; WS-05 OQ-R8) | applied (WS-09 v0.3 §4.12, UI-093–098, D19, D20: new Core desk S-RND-5; approved by Sean 2026-12-08, #302) | `docs/design/P-05-R2-capability-requirements.md` §17 | #331, #196 |
| P-11-R2 | WS-01 | WS-11 | (a) fixed-wing basing on `flight_deck` ships only with `carrier_capable` or `no_runway`; (b) pure `role_demand(view, hull) -> (u32, u32)` for staff drafts; (c) Full: `availability` scales equipment fill, `combat_radius` limits air reach | proposed (WS-11 v0.6 ran without it; next WS-11 revision) | `docs/design/P-05-R2-capability-requirements.md` §17 | #334 |
| P-02-T2 | WS-05 | WS-02 (kind index) | Register 6 more `rnd.*` kinds (5 Core, `rnd.multiyear_liability` Full); WS-05 total 29 kinds, 3 Full | proposed (WS-02 v1.6 ran without it; next WS-02 revision) | `docs/specs/WS-05-rnd.md` §8 (v0.7) | #335 |

## WS-05 v0.8 proposals (2026-12-07)

Issued by WS-05 v0.8 (letter T) on applying P-05-R3–R7.

| ID | From | To | Summary | Status | Source | POAM # |
|---|---|---|---|---|---|---|
| P-09-T1 | WS-05 | WS-09 (Design bureau, Procurement) | UI for the v0.8 orders: hull options and sibling hull in the design/revision editor with χ, revision effort and months shown first; the `ReviseDesign` requirement choice (inherit, another, none); `Variant` requests with the seller's price and the adoption note; licensee revision and the `LicensorRefused` reason. Fold into P-09-R2 | applied (WS-09 v0.3 §4.12.4, UI-099; folded into P-09-R2; needs P-05-U3) | `docs/specs/WS-05-rnd.md` §8 (v0.8) | #337 |

## WS-01 crewed space and playable set (2026-12-09, decision session #350)

Decisions D-19 and D-20 (`prompts/WS-01-reform.md` §6.2). Wave plan and session prompts: `prompts/response/crewed-playable.md`.

| ID | From | To | Summary | Status | Source | POAM # |
|---|---|---|---|---|---|---|
| P-CON-R12 | WS-01 | ConOps §3 space row, §6 space row, SYS-010, §11 OQ-9 | D-19: thin crewed spaceflight in Core (crewed spacecraft and lander, stations and bases as crewed habitats, crewed milestones → legitimacy and the AI race, crew loss); SYS-010 keeps the crewed-landing band; OQ-9 closed | applied (ConOps v0.8) | `prompts/WS-01-reform.md` D-19 | #350 |
| P-CON-R13 | WS-01 | ConOps §1, §3 playable-polity row, SYS-001 | D-20: Core playable = Atlantica, Donovia (`Setting.playable`); others Full; SYS-001 acceptance runs both | applied (ConOps v0.8) | D-20 | #350 |
| P-05-R8 | WS-01 | WS-05 §6.3, §4.6.8, RND-059, RND-061, RND-137/138, §3.6 crew | Move `hull.sc.crewed` (capsule) and `hull.sc.lander` from Full to the Core tranche (26 → 28 hulls; objectives and requirement rows); slots for crew cabin with `comp.sat.life_support`, `comp.sat.heatshield` (crewed), descent/ascent propulsion (lander); hull content `crew: [(aircrew, n)]`; gate both structure lines on Core `spc.life_support` (and `spc.reentry` for the capsule) [D]; ≥ 2 references each for RND-137/138, e.g. capsule Vostok and Mercury (1961), Soyuz 7K-OK or Apollo CSM; lander Apollo LM and LK [R; owner verifies]; `cap.lander` stays Full (no Core reader except WS-08c's inert in-situ survey). Expected Core change: content rows only, RND rows reworded | proposed | D-19 (c), (d) | #355 |
| P-08b-R2 | WS-01 | WS-08b §3.2, §3.4, §3.6, §4.9.2, §4.9.4, §6, §8 | Crewed missions (payload spacecraft whose design has crew > 0; no new mission type); habitat occupancy = a crewed spacecraft of the owner at the habitat's node (no crew stock on facilities; supply need uses the docked crew); station = `Habitat` off-surface, base = `Habitat` on a surface off Earth; `CrewedMilestone { polity, kind: Orbit \| Station \| Landing \| Base, world_first }` event in R5b (public, I1 observation); crew-loss event on a lost crewed mission or an occupied habitat abandoned with no return vehicle; kinds `spc.crew_lost` (Critical, Own) and `spc.crewed_milestone` (Info; world-firsts audience all) with a P-02 registration row; host the WS-06 crewed ladder in `space::ai_orders`; orbital and surface habitat templates in `facilities.ron` with masses anchored on Salyut 1 and Skylab [owner verifies] | proposed | D-19 (a), (b) | #356 |
| P-06-R6 | WS-01 | WS-06 §4.9.3, §4.9.4 (spc rule), §3.7 | (a) The spc default rule gains a crewed ladder: when `space_priority` ≥ θ_crew (0.4 [D]) pursue the next rung (crewed orbit → station → landing → base), issuing the hull requirement through the P-06-R5 path and the missions once a design is fielded; landing waits for a fielded `hull.lv.heavy`. (b) The existing prestige rule names `CrewedMilestone { world_first: true }` of a rival as a "space milestone" (+0.1 `space_priority`, 60 months). (c) Prestige → affinity is Full. Check the Atlantica and Donovia archetypes reach θ_crew by the 1960s | proposed | D-19 (a) | #357 |
| P-04-R12 | WS-01 | WS-04 §4.6 (foreign-policy legitimacy events), §3 inputs | Read `CrewedMilestone` as a labeled L impulse: world-first +0.03, national-first +0.01; crew loss −0.02 [D]; one breakdown label per kind | proposed | D-19 (a) | #357 |
| P-11-R3 | WS-01 | WS-11 §4.5, §3.6 (text) | Crewed spacecraft draw crew from `aircrew` through `crew_by_class` like any unit; crew killed in a WS-08b crew-loss event are casualties of that class; an astronaut class is a Full candidate. Expected Core change: none | proposed | D-19 (d) | #355 |
| P-08a-R4 | WS-01 | WS-08a WLD-004, WLD-005, §3.2 `setting.ron`, canon §4.1, §6 | (a) New Core row: `Setting.playable: [PolityId]` = [Atlantica, Donovia]; worldgen rejects a player not on it. (b) WLD-005's "every nation-state playable" becomes Full (a data change plus its test); its AI-High-set rule stays Core. (c) Canon §4.1 wording. (d) Canon §6: HK-28 first crewed orbital flight (band, 1959–1966), HK-29 first crewed landing on another body (band, 1965–1985), HK-30 first occupied station (freq, 1968–1980), HK-31 first occupied surface base (freq, ≥ 1990, may not occur by 2060) [D, windows owner's] | proposed | D-19 (e), D-20 | #355 |
| P-09-R3 | WS-01 | WS-09 S-SYS-0 (§4.11.7), space screens, §4.5.5 kinds | New game lists only `Setting.playable` (the register of all polities stays, others marked not playable in Core); display `spc.crew_lost` and `spc.crewed_milestone`; crewed designs and occupied habitats in the existing space screens (no new screen) | proposed | D-19, D-20 | #358 |
| P-10-R3 | WS-01 | WS-10 v0.2 (#352) | VV-051 → Core: first-crewed-landing band (retire D-V7; G2-14 heavy lift becomes a diagnostic or is dropped); add the first crewed orbital flight as a band or diagnostic (owner's call) and first station and base as diagnostics; G2 alternates the all-Auto player Atlantica/Donovia by seed parity (OQ-V1); SYS-001 run for each playable polity; restate the batch cost only if > 1% | proposed | D-19, D-20 | #352 |
| P-05-R9 | WS-01 | WS-05 §4.4, annex (Full, MVP-eligible) | Gated-project spillover ("spin-offs"): while a project runs on a gated tech whose enabler hint is known (incl. `Blocked` and unpaid-penalty cases), a share s_spill ≈ 0.1–0.2 [D] of its monthly spend counts as science effort in each hinted enabler field; one labeled field-effort breakdown term; speeds knowledge of the enabler (discovery, precision, hints), not its engineering. Full: tune against G1 tech-pace bands in M2(b) before any move to Core. Science from exploration itself stays Full | proposed | Sean 2026-12-09 (#350 follow-up) | #355 |

## WS-08c v0.3 proposals (2026-12-09)

From the WS-08c owner revision v0.3 (`docs/specs/WS-08c-resources.md` §8.3; realism review brief, Project doc `claude/WS-08c-v0.3-brief.md`).

| ID | From | To | Summary | Status | Source | POAM # |
|---|---|---|---|---|---|---|
| P-02-K2 | WS-08c | WS-02 §3.3 (kind index, orders), §5 (memory) | Register `wld.supply_disruption`, `wld.strategic_shortfall` (Warning, Core, source `"wld"`); `SetStockpileTarget { tag, months }` order variant; `wld.deposits` memory row 0.84 → 0.92 MB (1.11 MB at the ceiling) | proposed | `docs/specs/WS-08c-resources.md` §8.3 (v0.3) | #451 |
| P-03-K2 | WS-08c | WS-03 §2.2, §2.3, §3.1, §3.6 | (a) New demand-billed budget line `strategic_stockpile` (P-03b rule), φ_stk to WS-08c; (b) reserve the S4 hook, sector TFP × (1 − k_s(1 − ss_g)), k_s = 0 in Core; (c) text: purchases in n_k and on the line; tagged demand in D_k | proposed | `docs/specs/WS-08c-resources.md` §8.3 (v0.3) | #451 |
| P-04-K2 | WS-08c | WS-04 §3.4, §6.4 | `SetStockpileTarget` through `gate_orders` like `DevelopDeposit`; policy-map row for `strategic_stockpile`; text: WS-08c reads unrest R for outage hazards | proposed | `docs/specs/WS-08c-resources.md` §8.3 (v0.3) | #451 |
| P-05-K2 | WS-08c | WS-05 §3.7, P-05b, RND-094, content | P-05b per strategic tag (k_cost from `strategic.ron`; fissile 1.0 keeps RND-094) reading `strategic_self_sufficiency`; publish tagged spend per (polity, tag); tag Core lines using critical inputs (permanent magnets at least); Compute reserved as the S3 source (Full) | proposed | `docs/specs/WS-08c-resources.md` §8.3 (v0.3) | #451 |
| P-06-K2 | WS-08c | WS-06 §4.2, §4.9.4 | (a) Text: a_ij is the access for strategic imports; (b) Full: AI trade policy may weigh targets' dependence on its strategic exports (`strategic_sources`); (c) text: the `spc` rule's resources part issues `SetStockpileTarget` | proposed | `docs/specs/WS-08c-resources.md` §8.3 (v0.3) | #451 |
| P-08b-K1 | WS-08c | WS-08b §4.9.4 | Text: every `Rent` kind (metals, fissile, pgm) is returned to Earth; no formula change | proposed | `docs/specs/WS-08c-resources.md` §8.3 (v0.3) | #451 |
| P-09-K1 | WS-08c | WS-09 §4.5.5, resources displays | Display the two new `wld.*` kinds, the strategic self-sufficiency breakdown, the `SetStockpileTarget` control and outages in deposit and price breakdowns | proposed | `docs/specs/WS-08c-resources.md` §8.3 (v0.3) | #451 |
| P-11-K1 | WS-08c | WS-11 §4.11.1, FRC-100 | Warhead cost reads `strategic_self_sufficiency` for the warhead's tag; warhead-production spend published as tagged spend; FRC-100 acceptance unchanged | proposed | `docs/specs/WS-08c-resources.md` §8.3 (v0.3) | #451 |
| P-CON-K1 | WS-08c | ConOps §3, §6 resources rows | Text: add strategic inputs with import dependence and stockpiles, and supply outages, to the resources rows | proposed | `docs/specs/WS-08c-resources.md` §8.3 (v0.3) | #451 |

## Conflicts

### Different statuses for the same (ID, From)

Status used is the most advanced. Rows whose own source still says proposed lag the later documents named here; owners update their rows. Reconciled 2026-12-07 (ConOps v0.7, #134): rows whose issuer now records the target's status were dropped; the three left were WS-05 §8 rows that said accepted where the target says applied; WS-05 v0.8 set them to applied (2026-12-07, #295), so none remain.

### ID reuse (same ID, different issuers; kept as separate rows)

| ID | Issued by |
|---|---|
| P-02a | WS-05, WS-08b |
| P-02b | WS-05, WS-08b |
| P-03a | WS-05, WS-08b |
| P-03b | WS-05, WS-08b |
| P-03c | WS-05, WS-08b |
| P-03d | WS-05, WS-08b |
| P-04a | WS-05, WS-08b |
| P-06a | WS-05, WS-08b |
| P-11a | WS-05, WS-08b |
| P-SAL | WS-05, WS-08b |
| P-02c | WS-05, WS-08b |
| P-07a | WS-05, WS-08b |
| P-11b | WS-05, WS-08b |
| P-CON | WS-05, WS-08b |
| P-03-R1 | Resolved (WS-01 ConOps v0.7): the 2026-12-05 banking-distress row is renumbered **P-03-R4**; WS-04 v0.8's "P-03-R1 noted" refers to it |
