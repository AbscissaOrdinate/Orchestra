# WS-07 Full annex — Combat
Owner: WS-07 · Main spec: `docs/specs/WS-07-combat.md` Approved v1.1 · Last updated: 2026-12-01

Full behavior and reference text (ConOps P-11, D-14). Every requirement row, the interfaces (§3) and the Core model stay in the main spec; this file holds the text a post-M8 session ports. Excluded from the Project sync. Tags as in the main spec.

## A. Theater missile-defense overlay (CBT-018; main §4.2.10)

Core default (main §4.2.10): a theater-band layer acts like any other layer, inside its own cell only, with the theater band km applied to sub-cell distances (so it covers its whole region). The `theater` overlay flag in `munition_classes.ron` and the overlay threat-class list in `reach_bands.ron` are Core content shapes that Core code doesn't read.

Full behavior (v0.3 text, unchanged). Theater-band layers (content flag on the interceptor class) also defend against threats of classes `ballistic`, `hypersonic_glide` and `orbital_kv` aimed at friendly targets in other cells within their band km (centroid distance plus sub-cell offset) [D]. Mechanics:
- The layer joins each such engagement as a remote defender: it engages only those threat classes and is never itself a target there.
- Its channels per round and its stock are shared across every engagement it covers this tick, consumed in resolution order (main §4.1), its own cell's engagements first [D]. Doctrine `engage_threshold` still filters threats.
- Its spending is recorded in the record of the engagement where it fired, with `Spent.holder` = the layer's unit.
- Overlay defenders don't link formations in the contact-group graph (main §4.2.7 item 2); they serve engagements without merging them.

Why: a theater interceptor with 1,200 km reach covers a whole median land region (main §4.4 item 5), and 63% of land/strait edges are ≤ 1,200 km long (93% ≤ 2,500) [V: computed, `prototypes/combat/fixtures.py`], so theater-band layers matter beyond their own region exactly against ballistic, glide and orbital threats. Aircraft and cruise missiles still need local defenses. Cost: one centroid-distance check per (theater layer, remote engagement) and a shared channel counter; the CBT-092 bench must include it when ported.

## B. Space facility targets and debris (CBT-053; main §4.8)

Core default (main §4.8): space facilities are not targets; `EngagementRecord.facilities` and `debris` are always empty; `facility_view` is not called. WS-08b's Core ignores both fields (WS-08b §4.9.7, §4.9.8 item 5).

Full behavior (#94, with WS-08b WLD-100–105):
- Space facilities at a node are `facility` targets read through `facility_view(world, f) -> FacilityCombatView` (WS-08b §3.2, P-08-C1): `target_class` facility, `orbit_regime`, `s`, `staying_power`, `signature`, `mass_t` (= mass_full × s), no layers. They are always detected (fixed sites, main §4.2.3) and are legal targets of the DA-ASAT and co-orbital KV classes (main §6.2) and of any class content lists. Damage is Δs = hits·leth / staying_power, reported as `FacilityResult { d_damage, destroyed }`; WS-08b applies it in R6b (WLD-101).
- **Debris mass.** Each destroyed spacecraft adds `(node, UnitCombatView.mass_t)` to `debris`; each facility hit adds `(node, FacilityCombatView.mass_t × d_damage)` and a destroyed facility its remaining `mass_t` [D]. WS-07 reads the masses only from the views (#94); WS-08b owns the debris model (§4.9.7 and WLD-104 there).
- Hazards are WS-08b's (`HazardRecord`, WLD-105); WS-07 neither draws nor applies them.

## C. Break-off by forecast (CBT-066; main §4.2.5)

Core default: `evade_below` is evaluated once, before an engagement (decline, main §4.2.5); inside an engagement only the side-level `break_loss` and per-unit `withdraw_below` act.

Full behavior: after each salvo round r < R_max, each polity on a side re-runs `forecast` from the working copy (own units `combat_view` with current s and stock, detected enemies `combat_view_as_seen`), with `R_max − r` rounds left. Its units that hold an `evade_below` above the new p_win and pass the mobility test of main §4.2.5 (not Garrison, not ground, not a fixed site; no speed test once engaged, since contact is already made) leave the engagement for the remaining rounds with `evaded = true` and their losses so far [D]. Cost: up to one forecast per polity per round per engagement; the CBT-092 bench must include it, and the lever if it overruns is to re-forecast only when the round's loss share exceeded half of `break_loss` [D].

## D. Open-source wargame comparisons (verification; main §7)

Verification text for M2(f) C11, Full tier unless WS-10 adopts bands from it as G2 gates (P-10-C1).

These are outcome bands from published games, not ground truth: the games are themselves models, and their assumptions are contested (Kofman's critique of the RAND Baltics game is the standard example; RAND's authors replied in War on the Rocks, 2016 [V]). Sources [V]: CSIS *The First Battle of the Next War* (Jan 2023; 24 iterations); CSIS *Lights Out?* blockade games (Jul 2025; 26 iterations); CSIS–MIT *Confronting Armageddon* (Dec 2024; 15 iterations; nuclear, so out of scope beyond use as an event); RAND *Reinforcing Deterrence on NATO's Eastern Flank* (RR-1253, 2016); RAND *U.S.-China Military Scorecard* (RR-392, 2015; ten scorecards, including air base attack, anti-surface warfare and counterspace, at four snapshot years). Bands are in `prototypes/combat/PLAN.md` §4.2; links in main §10.

Historical shape used by the surprise rule (main §4.2.8): an opening bombardment that destroys most of a defender's navy and air force in the first hours, as the CSIS Taiwan game reports for Taiwan [V: CSIS 2023 via NZ Herald summary].
