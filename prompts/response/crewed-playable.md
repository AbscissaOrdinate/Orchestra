# D-19 / D-20 ripple: wave plan and session prompts (POAM #351, #352)

Written by WS-01 (#350, 2026-12-09). Decisions: `prompts/WS-01-reform.md` §6.2 D-19, D-20; ConOps v0.8. Procedure for every session: `prompts/project-setup.md` §5 (R0–R9). Reservations: `README.md` §3 (360–449).

## Order

| Wave | Sessions (parallel within a wave) | Why this order | POAM |
|---|---|---|---|
| 1 | WS-05, WS-08b, WS-08a, WS-11, WS-04, WS-06, WS-09 | D-19 fixes the shared shapes (`CrewedMilestone { polity, kind, world_first }`, the two `spc.*` kind names, hull IDs, `Setting.playable`), so no session waits on another | #355–#358 |
| 2 | WS-02 | registers the `spc.*` kinds from WS-08b's settled table | #358 |
| 3 | WS-10 v0.2 | needs the settled specs and the new hooks | #352 |
| then | #197 part B (readiness sweep), WS-01 #359 (tiering totals, ConOps check) | reads the revised specs | #353, #359 |

Merge wave 1 PRs in the order listed; conflicts in `docs/poam.md` and `docs/proposals.md` are additive. Model: Opus @ high for WS-08b and WS-06 (new behavior), Sonnet @ medium for the rest.

Scope guard for every session (MVP): add Core rows only where the G2 crewed-landing band or SYS-001 fails without them. Crew rotation, EVA, named crews, life-support detail, self-sufficient bases, an astronaut class, science or resource payoffs of crewed missions, prestige → affinity and crewed spacecraft as combat targets are Full; put them in the annex or leave them out.

> **Input from WS-08b v0.8 (OQ-S9, Sean 2026-12-10).** Centaurs have no reward in the MVP. An idea for this wave, not a decision: reuse the `CrewedMilestone` prestige impulse for the first visit to each *kind* of body (e.g. first centaur, first Jupiter trojan), not only for the existing milestone kinds. WS-08b and WS-04 may take it up or reject it in their sessions; if taken up, it is a new `kind` value and a WS-04 weight.

## WS-05 (Sonnet @ medium, branch `ws05/crewed`, IDs 360–369, letter T)
```
Apply P-05-R8 (D-19 (c), (d)). Read §3.6 crew fields, §4.6.8, §6.3, RND-059/061/137/138.
- Move hull.sc.crewed and hull.sc.lander from the Full list to the §6.3 Core tranche (26 → 28);
  one objectives.ron and one requirements.ron row each. Slots: crew cabin (comp.sat.life_support),
  heat shield (comp.sat.heatshield, capsule), propulsion (descent/ascent stages, lander).
  Gate their structure lines on Core spc.life_support (and spc.reentry for the capsule) [D].
- Hull content crew: [(aircrew, n)]. No new class, line or component expected; say so if one is.
- RND-137/138: ≥ 2 references each with [V] stats (e.g. Vostok, Mercury; Apollo LM, LK). Extend #338.
- cap.lander stays Full (only reader is WS-08c's inert in-situ survey): no change to RND-061 text
  beyond the hull count.
Also P-05-R9 (Full, annex only): gated-project spillover into the hinted enabler fields; no Core row.
Exit: version per R5 (Core content changes → draft, re-approval row from your block).
```

## WS-08b (Opus @ high, branch `ws08b/crewed`, IDs 370–379, letter S)
```
Apply P-08b-R2 (D-19 (a), (b)). Read §3.2, §3.4, §3.6, §4.9.2, §4.9.4, §6, §8.
- Crewed = a spacecraft payload whose design has crew > 0. No new mission type or order.
- Habitat occupancy: occupied while a crewed spacecraft of the owner is at the habitat's node.
  Facilities hold no crew stock; supply need counts the docked crew. Station = Habitat at an
  off-surface node; base = Habitat at a surface node of a body other than Earth. Body-agnostic.
- Event CrewedMilestone { polity, kind: Orbit | Station | Landing | Base, world_first } in R5b,
  public (I1 observation); first occurrence per polity and kind, world_first for the first overall.
- Crew loss: a lost mission carrying a crewed spacecraft, or an occupied habitat abandoned with no
  return vehicle. Event + kind spc.crew_lost (Critical, Own). Kind spc.crewed_milestone (Info;
  world-firsts audience all). Outbound P-02-S<n> to register both (wave 2).
- Host WS-06's crewed ladder (P-06-R6) in space::ai_orders.
- facilities.ron: one orbital and one surface habitat template; anchor masses on Salyut 1 and
  Skylab [verify]. Macro tier: no crewed activity (reduced form unchanged) unless G2 needs it.
Expect ≈ 3–5 Core rows. Exit per R5.
```

## WS-08a (Sonnet @ medium, branch `ws08a/playable`, IDs 380–389, letter W)
```
Apply P-08a-R4 (D-20, D-19 (e)). Read WLD-004, WLD-005, §3.2 setting.ron, canon §4.1, §6.
- New Core row: Setting.playable: [PolityId] = [polity.atlantica, polity.donovia]; worldgen
  rejects a player not on it (if the check sits in WS-02's worldgen, file a P-02-W row instead).
- WLD-005: the AI-High-set rule stays Core; "every nation-state playable" becomes a Full row.
- Canon §4.1: Core playable = Atlantica, Donovia; others ★ candidates for Full.
- Canon §6: HK-28 first crewed orbital flight (band), HK-29 first crewed landing on another body
  (band), HK-30 first occupied station (freq), HK-31 first occupied base (freq). Windows yours [D];
  WS-01 suggests 1959–1966, 1965–1985, 1968–1980, ≥ 1990.
Also answer P-08a-V1 if still open. Exit per R5.
```

## WS-11 (Sonnet @ medium, branch `ws11/crew`, IDs 390–399, letter F)
```
Apply P-11-R3 (text). Crewed spacecraft draw crew from aircrew through crew_by_class like any
unit; crew killed in a WS-08b crew-loss event are aircrew casualties. Name an astronaut class as
a Full candidate (annex). Expected Core change: none → vX.Y.Z. Answer P-11-V1 if still open.
```

## WS-04 (Sonnet @ medium, branch `ws04/prestige`, IDs 400–409, letter G)
```
Apply P-04-R12. In §4.6 foreign-policy legitimacy events, read WS-08b CrewedMilestone as a
labeled L impulse: world-first +0.03, national-first +0.01; crew loss −0.02 [D]. One breakdown
label per kind. Add the input to §3. Check: a world-first moves L by less than a won war plus a
crisis back-down, so prestige can't stabilize a failing regime on its own. Exit per R5.
```

## WS-06 (Opus @ high, branch `ws06/crewed`, IDs 410–419, letter D)
```
Apply P-06-R6. Read §4.9.2 archetypes, §4.9.3 prestige rule, §4.9.4 spc rule, P-06-R5 path.
- Crewed ladder in the spc default: when space_priority ≥ θ_crew (0.4 [D]), pursue the next rung
  (crewed orbit → station → landing → base): issue the hull requirement through the P-06-R5 path,
  then missions once a design is fielded; landing waits for a fielded hull.lv.heavy.
- Prestige rule: a rival's CrewedMilestone with world_first = true is a "space milestone"
  (+0.1 space_priority for 60 months).
- Prestige → affinity is Full.
- Show the Atlantica and Donovia archetypes reach θ_crew in the 1960s with the race bump, and
  that small polities don't (prototype check in prototypes/ai/). Exit per R5.
```

## WS-09 (Sonnet @ medium, branch `ws09/crewed-playable`, IDs 420–429, letter U)
```
Apply P-09-R3. S-SYS-0 new game: only Setting.playable is selectable in Core (the register still
lists every polity, others marked not playable). §4.5.5: cables.ron rows for spc.crew_lost
(Critical) and spc.crewed_milestone (Info). Space screens show crewed designs and occupied
habitats: fields in existing screens, no new screen. Exit per R5.
```

## WS-02 (Sonnet @ medium, wave 2, branch `ws02/spc-crew`, IDs 430–439, letter A)
```
Register WS-08b's two new spc.* kinds from its §3.6 (inbound P-02-S<n>) in the §3.3 kind index.
Text-only unless a new audience or severity value is needed.
```

## WS-10 v0.2 (Opus @ high, wave 3, branch `ws10/vv-v0.2`, IDs 440–449, letter V) — POAM #352
```
Apply P-10-R3 and Sean's two approval directions. VV-051 → Core: first-crewed-landing band
(median [1964, 1990], ≥ 50% of runs by 2000, or restate); retire D-V7; G2-14 heavy lift becomes a
diagnostic or goes. First crewed orbital flight: band or diagnostic, your call with HK-28. First
station and base: diagnostics. OQ-V1: alternate the all-Auto player Atlantica/Donovia by seed
parity (same 6-HF set either way). SYS-001: one full run per playable polity. Restate the batch
budget only if the per-tick cost moves > 1%. Close OQ-V2. Exit per R5.
```
