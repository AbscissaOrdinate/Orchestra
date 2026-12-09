# WS-01 decision session: thin crewed space in Core, and the Core playable set (cycle 2026-12)

Single session, #350 · Opus @ high · branch `ws01/crewed-playable` · POAM IDs 350–359 (350–353 already filed) · letter R · needs PR #97 (WS-10 v0.1) merged

```
You are WS-01 (ConOps, tiering, prompt design). Decision session with Sean: re-confirm two
directions he gave on 2026-12-09, give your own recommendations where you disagree or see a
cheaper path, then write ConOps v0.8 and the ripple. Procedure: prompts/project-setup.md §5
(R0–R9). Branch ws01/crewed-playable. POAM IDs 354–359 free (350–353 filed). Letter R
(continue after the highest P-xx-Rn in the ledger). Decision IDs: next after D-18 (provisional
D-19, D-20); confirm none is taken.

Reads: docs/conops.md §2 (scope table: playable polity, space rows), §3, §9 SYS-001, SYS-010,
§11; WS-10 v0.1 D-V3, D-V7, §4.5 G2-13/G2-14, OQ-V1/V2, VV-051; WS-05 §6.3 (Core tranche:
hull.sc.isr and hull.sc.early_warning only; no cap.lander), §4.6.8 and RND-137/138 (≥ 2
reference systems per Core hull); WS-08b §4.9.2 (missions, landing draws), §4.9.4 (Habitat
{crew} facilities), §3.6 notifications; WS-08a WLD-004/005 (every nation-state playable, Core),
canon §4.1 default_high and §6 hooks (only HK-06 covers spaceflight); WS-11 manpower classes
(Project doc P-xx_ws11_manpower_specialty_classes.md); WS-06 §4.13 AI goals; WS-04 legitimacy
shocks; docs/playtest-roadmap.md PT-1; ledger row P-CON-V1.

Directions from Sean (2026-12-09), to re-confirm:
D-19 Thin crewed space exploration is Core: a crewed lander, stations and bases (WS-10 OQ-V2
     alternative; P-CON-V1 (a) withdrawn; SYS-010 keeps the first-crewed-landing band).
D-20 Core playable polities are Atlantica and Donovia only. Further playable polities, chosen
     from the high-fidelity candidates (★), are Full.

Questions to settle (Claude's prior recommendation in brackets; give your own):
1. Payoff. Why does an AI polity fly crews, given science yield and resource payoffs are Full?
   Without a Core reason the AI never lands and the G2 crewed-landing band fails. Options:
   (a) a thin prestige event on crewed firsts (first orbit, station, landing, base) feeding
   WS-04 legitimacy (and possibly WS-06 affinity); (b) a WS-06 AI goal with no in-world
   payoff (pure behavior); (c) a minimal science payoff moved into Core instead of prestige.
   Sean leans toward the legitimacy loop and will discuss. [(a), legitimacy only; affinity
   Full unless cheap]
2. Scope of "thin". [Core: crewed orbital flight; crewed lander; stations = orbital Habitat;
   bases = surface Habitat; crew loss as an event and a Warning/Critical notification;
   mechanics body-agnostic. Full: crew rotation, life-support detail, self-sufficient bases,
   EVA, crew as named people]
3. Content and fidelity cost. Which hulls/lines join the Core tranche (capsule, lander,
   station module, life support, cap.lander), and do RND-138's ≥ 2 references per hull apply
   (e.g. Vostok/Mercury, Soyuz/Apollo CSM, LM/LK, Salyut/Skylab)? [yes; add to #338]
4. Crew as manpower. A WS-11 specialty class (astronaut), or crew as a facility/design count
   only? [design count in Core; specialty class only if the WS-11 manpower P-xx already adds
   classes cheaply]
5. Playable set side effects. WLD-005 moves to Full; Core start screen offers two polities;
   SYS-001 wording; AI default_high unchanged (either player yields the same 6-HF set:
   Atlantica, Donovia, Ariana, Olvana, Himaldesh, Hesperia), so WS-10 v0.2 can alternate the
   G2 player. Balance obligations for the two playable sides? [accept; no balance requirement
   beyond both completing SYS-001]
6. Canon hooks. Add `band` hooks for first crewed flight and first crewed landing, and `freq`
   hooks for first station and first base? [yes, via P-08a]
7. Anything that should stay out of Core to pay for this (Core row count rises; SYS-008 cost
   is negligible: a few units and facilities per polity).

Outputs:
- ConOps v0.8: D-19, D-20 in the decision log; §2 scope rows (playable polity; space);
  SYS-001/SYS-010 wording; close OQ-9 (P-CON-V1 (b)); P-CON-V1 (a) marked withdrawn.
- Ripple P-xx rows (letter R), one per affected spec: WS-05 (Core tranche, hulls, cap.lander,
  references), WS-08b (crewed missions, stations, bases, crew loss, notifications), WS-11
  (crew), WS-06 (AI space goal; prestige reading if chosen), WS-04 (prestige → legitimacy if
  chosen), WS-08a (WLD-005 → Full, canon hooks, start screen data), WS-09 (two-polity start,
  crewed-mission display), WS-10 (v0.2, #352), WS-03 only if a budget line changes; the
  playtest roadmap PT-1 polity.
- A wave plan for #351 (owners in parallel where independent; WS-10 v0.2 last); #353 order.
- docs/tiering.md: note expected Core growth per spec (exact counts come with each revision).
- POAM: #350 ☑, #351–#353 updated, new rows from 354; change log; PR.
```
