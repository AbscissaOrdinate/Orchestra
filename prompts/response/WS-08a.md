# WS-08a response: playable polities, crewed hooks

Step 1a · branch `ws08a/v0.7` · POAM IDs 560–569 · letter W · 3 rows

```
Model: Sonnet @ medium. Follow prompts/project-setup.md §5. Branch ws08a/v0.7. POAM IDs 560–569,
letter W. Spec: docs/specs/WS-08a (v0.6). Decisions D-19 and D-20 stand.

Scope guard (MVP): add Core rows only where the G2 crewed-landing band or SYS-001 fails without
them. Crew rotation, EVA, named crews, life-support detail, self-sufficient bases, an astronaut
class, science or resource payoffs of crewed missions, prestige → affinity and crewed spacecraft
as combat targets are Full: annex or omit. Crewed work is not a PT-1 prerequisite.

Rows:
1. P-08a-R4 (D-20, D-19 (e)). Accept.
   - New Core row: Setting.playable: [PolityId] = [polity.atlantica, polity.donovia]; worldgen
     rejects a player not on it (if the check sits in WS-02's worldgen, file P-02-W6 instead).
   - WLD-005: the AI-High-set rule stays Core; "every nation-state playable" becomes a Full row.
   - Canon §4.1: Core playable = Atlantica, Donovia; others ★ candidates for Full.
   - Canon §6: HK-28 first crewed orbital flight (band), HK-29 first crewed landing on another
     body (band), HK-30 first occupied station (freq), HK-31 first occupied base (freq, may not
     occur by 2060). Windows are yours [D]; suggested 1959–66, 1965–85, 1968–80, ≥ 1990.
2. P-08a-A1: ship a DATE scenario with overrides: [AiHigh(3)] for tests, G1 and CI smoke. Accept.
3. P-08a-V1: confirm the polity IDs of G2's decolonization set (8 latent colonies plus HK-05/10/21/25
   subjects) and nuclear start set (Atlantica, Donovia, Hesperia); WS-10 sets the widths. Confirm
   or correct in §6.
POAM, do the extra tasks in each: #283 #323 #355; #92 waits on M2(f) (#71).
Already applied, leave for close-out: #59 #108 #144.

Reads:
- P-08a-R4: prompts/WS-01-reform.md §6.2 D-19, D-20; canon docs/setting/date/canon.md §4.1, §6;
  spec WLD-004, WLD-005, §3.2 setting.ron.
- P-08a-A1: docs/specs/WS-02-architecture.md §9.2 (v1.6).
- P-08a-V1: docs/specs/WS-10-vv.md §8.2 (v0.1).

Exit: version per §5 R5 (Core rows added → next draft, re-approval row for Sean), ledger rows,
POAM, PR.
```
