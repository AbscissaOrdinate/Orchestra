# WS-08b response: crewed space

Step 1a · branch `ws08b/v0.9` · POAM IDs 570–579 · letter S · 3 rows

```
Model: Opus @ high. Follow prompts/project-setup.md §5. Branch ws08b/v0.9. POAM IDs 570–579,
letter S. Spec: docs/specs/WS-08b-space.md (v0.8). D-19 and D-20 stand.

Scope guard (MVP): add Core rows only where the G2 crewed-landing band or SYS-001 fails without
them. Crew rotation, EVA, named crews, life-support detail, self-sufficient bases, an astronaut
class, science or resource payoffs of crewed missions, prestige → affinity and crewed spacecraft
as combat targets are Full: annex or omit. Crewed work is not a PT-1 prerequisite.
Note (OQ-S9, Sean 2026-12-10): centaurs have no MVP reward. An idea, not a decision: reuse the
CrewedMilestone prestige impulse for the first visit to each kind of body (first centaur, first
Jupiter trojan). Take it up or reject it; if taken up, a new kind value plus a WS-04 weight.

Rows:
1. P-08b-R2 (D-19 (a), (b)). Accept.
   - Crewed = a spacecraft payload whose design has crew > 0. No new mission type or order.
   - Habitat occupancy = a crewed spacecraft of the owner at the habitat's node. No crew stock on
     facilities; supply need counts the docked crew. Station = Habitat off-surface; base = Habitat
     on the surface of a body other than Earth. Body-agnostic.
   - Event CrewedMilestone { polity, kind: Orbit | Station | Landing | Base, world_first } in R5b,
     public (I1 observation); first per polity and kind.
   - Crew loss: a lost mission carrying a crewed spacecraft, or an occupied habitat abandoned with
     no return vehicle. Kinds spc.crew_lost (Critical, Own), spc.crewed_milestone (Info;
     world-firsts audience all). File P-02-S5 for WS-02 to register both.
   - Host WS-06's crewed ladder (P-06-R6) in space::ai_orders; the rule itself is WS-06's.
   - facilities.ron: one orbital and one surface habitat template, masses anchored on Salyut 1 and
     Skylab [verify]. Macro tier unchanged unless G2 needs it. About 3–5 Core rows.
2. P-08b-K1 (text): "metals and fissile are returned to Earth" → every kind with Rent (metals,
   fissile, critical, pgm); no formula change. Accept.
3. P-08b-V1 (text): state the launch event's fields: {polity, site, vehicle: Option<DesignId>,
   payload: Spacecraft(UnitId) | Cargo, ok}. Accept.
Also answer outbound status in §8 and mark P-CON-S1 applied.
POAM, do the extra tasks in each: #451 #323 #295 #355. Already applied: #33 #43 #51 #98 #108.

Reads:
- P-08b-R2: prompts/WS-01-reform.md §6.2 D-19; spec §3.2, §3.4, §3.6, §4.9.2, §4.9.4, §6, §8.
- P-08b-K1: docs/specs/WS-08c-resources.md §8.3, §4.13.
- P-08b-V1: docs/specs/WS-10-vv.md §8.2.

Exit: version per §5 R5, ledger, POAM, PR.
```
