# Proposals P-11-R4 to R6, P-CON-R14, P-03-R25, P-06-R10, P-07-R2, P-08c-R2, P-09-R8 and P-10-R5: operational logistics

**Status:** proposed 2026-12-23. Sean approved the note's recommendations and defaults the same day, and asked for lift sharing between allies (P-11-R5). Issuer: WS-01 (letter R). Targets: the owners named below; no spec is edited here.
**Basis:** `docs/research/operational-logistics.md` v0.2 (sources, gaps G-1 to G-6, results) and `prototypes/logistics/`.
**Constants:** starting points from the prototype. The target owners set final values.
**Tags:** [V] verified (repo or prototype run) · [R] recalled · [D] design choice.

## 1. P-CON-R14 → WS-01 ConOps §3 (text)
Confirm that the model below is "abstract supply capacity along region edges" (Basing row, Core): regional nodes, monthly flows, pooled lift, no routing orders, no convoys or trucks as entities. "Detailed logistics network" stays Out.

## 2. P-11-R4 → WS-11 §3.3, §4.7.2, §4.8.3, §4.9: multimodal flow (Core)

**Network.** Regions are nodes. Arcs are the map's edges plus air arcs derived each tick between a polity's usable airfields within loaded range (no new `EdgeKind`, WLD-042 holds). Each arc draws on shared resources:

| Resource | Capacity [D] |
|---|---|
| Edge | today's `c_kind` × `terrain_factor`. The Coast bonus of +20 per naval-base level goes, because port handling replaces it. The prototype leaves terrain out |
| Port, per region | 5, 10, 25, 60, 120, 200 SP/month for levels 0–5 (0 is an open beach) × (1 − damage), **plus lighterage** committed there, at most 50 SP/month per region (`CommitLighterage` clamps at 50). Each SP/month of lighterage ties up 1,000 SP·km of the sealift pool. Anchor: in the last week of June 1944 Omaha averaged 13,500 tons a day and Utah 7,000, about 54 and 28 SP/month [V: [National WWII Museum](https://www.nationalww2museum.org/war/articles/over-shore-logistics-d-day)] |
| Airfield, per region | 0, 2, 5, 10, 15, 20 SP/month × (1 − damage) |
| Sealift pool (SP·km) | content coefficient × national-flag merchant tonnage (P-03-R25) + the cargo capacity of military sealift ships (a WS-11 hull content field; add one if the hull template lacks it). Not seaborne trade: most trade moves in foreign hulls, and the US has only 190 U.S.-flag oceangoing merchant ships of 1,000 GT or more [V: [MARAD, Aug 2026](https://www.maritime.dot.gov/data-reports/us-flag-fleet-current)]. Seaborne trade is the fallback only for force-promoted polities, which run the flow without a detailed economy (OQ-LG3) |
| Airlift pool (SP·km) | Σ Transport squadrons: aircraft × s × r × `payload` × monthly km |
| Truck pool (SP·km) | `truck_reach` × brigades in captured regions. `truck_reach` is the distance of full supply at tempo 1; divide by tempo for others (500 km is 312 km at Attack) |

**Railheads.** A captured region's land legs run by truck until rail is rebuilt over 6 months. A leg counts the mean truck share of its two ends. This is what makes an offensive culminate, and it replaces the `exp(−km/1,500)` decay. `truck_reach` belongs to the service doctrine (§9 issue 1).

**Interdiction is cargo lost, not capacity.** Today's rule caps interdiction at 0.9 of a 200-SP lane, so 20 SP always gets through: enough for 20 defending brigades [V: computed]. A blockade can therefore never starve a normal garrison. New rule: entering a contested region or zone loses a share of the cargo, by mode (sea, air, land), = min(0.9, strength / 10). A route that would deliver less than half of what it ships isn't used [D].

**Claims on the network, in order, by theater rank:** unit needs, then unit movement; then base stocks cover what units still lack; then stocks refill from home. Only home regions and bases connected to them receive supply; forward bases hold a stock with a target in months.

**Commodities.** Sustainment (food, water, unguided ammunition, parts), fuel, guided munitions and unit movement. A unit's need n_u splits into fuel (share 0.5 [D]; a Marine landing force plans 46%) and sustainment; y is the lower of the two ratios. Fuel can fly; heavy units can't. A force short on shared trucks, ships or handling gets both at the same share; a class short at its own source (national fuel, home stock) keeps what it got without dragging the other down. Below the national fuel threshold, forces get ss_fuel ÷ 0.3 of their fuel need, and base refills the same share of their fuel gaps (P-08c-R2); the shortfall is named "national fuel". Ammunition stays in sustainment until combat intensity can raise its share (WS-07 coupling).

**Allocation.** Each demand fills its cheapest open path, then the next, so several routes and modes serve it together. Path cost = km × mode weight + λ·Σ(use ÷ capacity left), per SP that arrives. Within a rank, commodities that can't fly go first. A rank that falls short is served again with its short demands first, at most twice, and the better result stands. No RNG; ties by ID.

**Explainability.** Each shortfall names the resource that ran out ("trucks", "port of …").

**Orders.** `SetTheaterRank { jtf, rank }`, `SetStockTarget { base, months }`, `CommitLighterage { region, sp }` (until changed; the AI commits it where it lands forces with no port).

| Proposed row | Acceptance | Tier |
|---|---|---|
| Supply SHALL be allocated over the multimodal network by theater rank (replaces FRC-080) | `flow.py` L0 table reproduced to 0.1 SP; conservation with losses and every capacity hold | Core |
| Interdiction SHALL remove cargo in transit by mode (replaces FRC-081) | L1: garrison holds while its stock lasts, is below y = 0.5 within 3 months after, back to 0.9 within 4 of reopening | Core |
| Bases SHALL hold stocks refilled only from home | L1; a base with no route home gains nothing | Core |
| Movement SHALL use the same capacity as supply | L5: a smaller sealift pool lengthens deployment; with a pool below the needs of units ashore, nothing moves | Core |
| Fuel SHALL flow as its own commodity, and y SHALL be the lower of the sustainment and fuel ratios | L6: a fuel cut-off with ample sustainment drops y below 0.5 by month 3, a 6-month stockpile delays that by 5–7 months; with only fuel short, sustainment still arrives in full, and the reverse; a base waiting to refill can't lift the force above the cap; L2 still names trucks as the limit | Core |
| Captured regions SHALL be supplied by truck until rail is rebuilt | L2: the offensive waits, names trucks, and resumes as rail advances | Core |
| Lighterage SHALL add beach handling and draw on the sealift pool | L3: full lighterage sustains at least 5× a bare beach with ample sealift (38 vs 3 brigades); with sealift for 60 SP it sustains fewer than a level-3 port (23 vs 30) | Core |

## 3. P-11-R5 → WS-11 §3.3: pledged lift between allies (Core, thin; Sean's request)

`PledgeLift { partner, share }`, share ≤ 0.5 of both the sealift and airlift pools, until changed. Legal toward an alliance partner or a co-belligerent. It works in peace, so a polity can support an ally's war without joining it.

- All pledges settle at once from start-of-month pools, before anyone allocates. The total is conserved, order doesn't matter, and borrowed lift can't be lent on in the same month.
- The partner's own ports, airfields and access still apply. The donor's trucks and squadrons stay under its command.
- Prototype L9: a 25% pledge lifts a struggling ally from y 0.50 to 0.88 at no cost to a donor with spare lift; at 50% the ally reaches 1.00 and the donor's own force falls to 0.75.

**Rejected [D]:** one merged coalition network. It needs one ranking across several players and AIs, ties polities' calculations together within the tick, and hides who paid. **Full:** giving supplies as well as lift. In Core, `Access` already lets a partner draw on host bases.

| Proposed row | Acceptance | Tier |
|---|---|---|
| Allies SHALL be able to pledge a share of lift | Pools sum to the same total within 1e-9; the L9 ordering holds; chained pledges among three polities give the same pools in any order | Core |

## 3a. Full: tanker-extended airlift (Sean, 2026-12-23)
Aerial refueling stays Full. With tanker squadrons assigned to an air corridor, transport air legs may exceed the 4,000 km loaded range; the tankers' own fuel and sorties come off the airlift and fuel pools. Core keeps airfield-to-airfield hops within 4,000 km, and no spec has a tanker unit yet (WS-05 would need a tanker hull, WS-11 a squadron role).

## 4. P-11-R6 → WS-11 §4.7.1: campaign fields on the JTF (Core)
Objective region, theater rank, halt condition (forecast y below x). The `Deploy` preview shows forecast supply at the objective and the limiting resource: one extra allocation with the force placed there. The forecast can't foresee losses. Its accuracy is untested: with no surprises it is exact by construction.

## 5. P-06-R10 → WS-06 §4.2, §4.9.4, §4.1.2 (Core)
(a) Sea-access factor in a_ij: min(..., sea_i, sea_j), where sea_i is the best share of cargo that survives from i's ports to open ocean, published by WS-11, one tick old. Landlocked or land-connected pairs use the better of land and sea. It multiplies a_ij **after** the `TradePreference` floor of 0.9; otherwise a trade treaty would cancel a blockade. So: a_ij = (today's value, floor included) × sea access. (b) AI use of `PledgeLift`: when an ally's forces are short of lift and the AI's own aren't. (c) Relations: a pledge gives the partner the grant-aid impulse, and the partner's enemies a negative one. (d) AI use of `CommitLighterage`: full lighterage where it lands or sustains forces in a region with no port of level ≥ 2, released when a port there reaches level 2.

## 6. P-07-R2 → WS-07 §4.2.3 (text, Core)
An air unit in Blockade over a land region interdicts its land arcs (WS-11) and initiates nothing against ground units. Defenders already react to Blockade. Hostile Patrol or Defend air units set the air loss share. Transports in Transit are in no cell and can't be hit; losing them in flight is Full. **The subgrid and altitude bands don't change.**

## 7. P-08c-R2 → WS-08c §4.7, §4.13, `strategic.ron` (Core; approved in principle by Sean 2026-12-23)
Add the strategic tag `fuel` on `res.hydrocarbons`, which gives it access-weighted imports, a stockpile and a self-sufficiency index. **It needs a demand driver.** §4.13 computes demand from tagged WS-05/WS-11 spend and fielded tagged techs, and sets the index to 1 when demand is 0, so a bare tag would make a blockade do nothing. Proposed: (1) WS-11 publishes its O&S spend as tagged `fuel` spend; (2) one new `strategic.ron` field, `units_per_gdp_base`, for civilian demand that doesn't depend on a tech. Also to settle: `gdp_demand_share` below 1 so demand isn't counted twice; WLD-075's "2 strategic tags" becomes 3; recheck M2(d) and S11. WS-11 caps the fuel commodity available to forces at min(1, ss_fuel / 0.3) of their need, and to base refills at the same share of their fuel gaps: forces have first call on fuel [D]. Prototype L6, with the index stubbed: a 6-month stockpile delays the collapse by 7 months.

## 8. Smaller rows
- **P-03-R25 → WS-03 §3.10:** publish national-flag merchant tonnage for the sealift pool: a start value per polity from setting content, grown by transport-sector investment and cut by sea losses (Full: by ships sunk). Also publish seaborne trade volume (exports + imports, RC) as the fallback for macro polities. Requisition that costs trade is Full.
- **P-09-R8 → WS-09:** Forces screens show theater ranks, y with its limiting resource, stock in months, pledged lift, committed lighterage, sustainment and fuel shown separately, and forecast supply in the `Deploy` box.
- **P-10-R5 → WS-10:** nightly plan gains L1–L3 as fixtures, and a check that wars don't last longer with logistics on than off by more than WS-06's war bands allow.

## 9. Known issues for the WS-11 owner

1. **`truck_reach` decides overland wars, and it is coarse.** Regions are about 600 km across. In L2 at reach 500 km an attacker takes three regions with one 5-month pause; at 400 km it stops after two, at 230–300 km after one, and at 150 km it never starts with a halt condition of 0.6. A rail-dependent army with 145 km of reach on the attack is `truck_reach` ≈ 230. Start at 300–500 by doctrine, let the player set the halt condition, and calibrate before the Rust port.
2. **The lowest rank loses out in overload.** At about three times a realistic load, rank 3 gets 0.55 of the LP optimum at the 10th percentile. Ranks 1 and 2 hold. Accepted here: it is the theater the player ranked last.
3. **Cost.** In Rust one allocation takes 0.33 ms (median, 45 demands), so 2.6 ms for FRC-141's 8 polities (4 high-fidelity, 4 force-promoted) and 3.3 ms at 6 high-fidelity plus 4. **That misses the 2 ms target.** Splitting fuel out doubles each unit's claims, and a second allocation runs whenever one class took shared capacity first, so that timing is now optimistic; a Rust fill that serves a unit's classes in proportion would avoid the second allocation. Stock and refill passes and building the network come on top, untimed, and FRC-141 allows 5 ms for all of R5b and R6b. Levers: skip the search when nothing is congested, group demand by region, let promoted polities run every third month.
4. **y above 1** no longer arises, since demands stop at need. WS-07's bonus of up to 5% above y = 1 goes unused unless the owner lets units overstock.
5. **Overreach is punished too lightly.** An attacker that ignores the forecast and advances every month only drops to y 0.67, against 0.83 for one that waits. Low supply has to cost fights (WS-07) before culmination matters. Check this when the combat prototype is coupled.
