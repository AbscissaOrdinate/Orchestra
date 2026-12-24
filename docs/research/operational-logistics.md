# Operational Logistics: Research and Design Note

| Field | Value |
|---|---|
| Status | v0.2. Sean approved the recommendations and defaults on 2026-12-23, with lift sharing added. Prototype run; proposals filed (§8). No spec is changed until each owner applies its row |
| Feeds | WS-11 (§4.7 movement, §4.9 supply), then WS-06, WS-07, WS-08c, WS-09 |
| Parent | ConOps §3 (Basing row: "abstract supply capacity along region edges"; Combat row: no tactical layer), §5 P-3, P-4, P-8, R-6 |
| Prototype | `prototypes/logistics/` (`flow.py`, `campaign.py`, `cases.py`; status in `PLAN.md`) |
| Date | 2026-12-23 |

Tags: **[V]** checked against the linked source, the repo or a run of `flow.py`; **[R]** recalled, or known only from a summary; **[D]** design recommendation.

## 1. Summary

- WS-06 covers the strategic level of war (aims, bargaining, termination) and WS-07 the battle. The thin part is between them: moving forces to a theater and keeping them supplied there.
- **Model [D]:** each month, each polity's supply, munitions and unit movement flow over one multimodal network of land routes, shipping and airlift. A demand can be met by several arcs, routes and modes at once.
- **Solver [D]:** a deterministic priority flow, not a MILP or LP. The player ranks theaters; there is no manual routing. The LP stays offline as the yardstick.
- **Evidence [V: prototype]:** at a realistic load the flow matches the LP optimum at the 10th percentile for all three ranks. The six campaign scenarios behave as intended, with weak spots listed in §5.
- **Main open issue:** how far trucks reach decides overland wars, regions are coarse, and overreach costs too little without combat (§5).
- **Other specs:** no change to the subgrid or the altitude bands. WS-08c needs one addition, fuel as a strategic tag (§6).

## 2. Sources

| Source | What it establishes | What we take |
|---|---|---|
| [CSIS, *The First Battle of the Next War* (2023)](https://www.csis.org/analysis/first-battle-next-war-wargaming-chinese-invasion-taiwan), ch. 3 | **[V, excerpts]** 3.5-day turns. Amphibious lift is tonnage per turn, not landing waves. Supplying troops already ashore reduces the lift left for new units. Captured ports and airfields raise throughput and can be struck | Lift as pooled tonnage; sustainment competes with deployment; ports as capacity |
| [RAND RRA470-2, *Network Logistics Games* (2023)](https://www.rand.org/pubs/research_reports/RRA470-2.html) | **[V, excerpts]** Hub-and-spoke network with transit time, per-turn demand and a cap on unloading at each spoke. Mixing supply classes quickly makes a game too complex to play | Handling caps at nodes; few commodities |
| [Higgins, RAND RM-6308 (1970)](https://www.rand.org/pubs/research_memoranda/RM6308.html) | **[V, abstract]** Moving an infantry division by road takes 6–8 times the road's surge capacity that its daily combat resupply takes of steady-state capacity; by rail, 127–145 times | Movement and supply share the same capacity |
| [Ishimatsu, MIT thesis (2013)](https://dspace.mit.edu/handle/1721.1/82470), GMCNF | **[V, abstract]** LP network flow with node requirements, transformation along arcs and concurrency limits within arcs | The network's structure and the offline LP |
| [Wollmer, RAND RM-6143 (1970)](https://www.rand.org/pubs/research_memoranda/RM6143.html) | **[V, abstract]** Multicommodity flow where one limited resource is shared by several arcs, with military interdiction as an application | Pooled lift as a resource shared across arcs |
| [RAND JICM, MR-383](https://www.rand.org/pubs/monograph_reports/MR383.html) | **[V, abstract]** Strategic mobility, ground combat, interdiction and supply in one theater-to-global system | Precedent for the scope, not the detail |
| BEAM ([CSIAC webinar](https://csiac.dtic.mil/webinars/the-bilateral-enterprise-analysis-model-beam/)) | **[V, abstract]** Missions as the main entity, organized in campaign phases | Campaign order with an objective and a halt condition (§4.5) |

## 3. Gaps in the approved specs [V: repo at `9684080`]

| # | Gap | Where |
|---|---|---|
| G-1 | Any friendly Army, Naval or Air base of level ≥ 2 is a supply source with no link home and no stock, so a cut-off garrison is supplied forever | WS-11 §4.9 |
| G-2 | Each unit draws on one shortest path to its nearest source. Demand can't split across routes | WS-11 §4.9 |
| G-3 | No airlift. Transport squadrons exist, but supply and movement don't use them, and the map has no air edge by design (WS-08a D7) | WS-11 §4.7.2, §6.4 |
| G-4 | Land and sea movement is limited by distance only, not by lift or port capacity | WS-11 §4.7.2 |
| G-5 | Only sea lanes can be interdicted | WS-11 §4.9 |
| G-6 | A blockade never reaches civilian trade: a_ij has no blockade term | WS-06 §4.2 |

## 4. Proposed model [D]

The rules are in `docs/proposals/P-11-R4-R6_operational_logistics.md` §2–§4. This section gives the reasons.

### 4.1 One network, three modes
Land and sea use the map's edges. Air arcs are derived between usable airfields, so WS-08a D7 (no air edge) holds. All modes share handling capacity and pooled lift, which is the concurrency idea from GMCNF. A demand takes the cheapest open path, then the next, so **several arcs and modes can serve it at once**.

### 4.2 Four commodities (fuel split out after review)
Sustainment (food, water, unguided ammunition and parts), fuel, guided munitions (existing lots) and force movement. Heavy units can't fly; fuel can. A force needs half its SP as fuel [D]: a Marine landing force plans about 46% fuel, 39% water and 7% ammunition by weight [V: [National Academies](https://www.nationalacademies.org/read/6410/chapter/11)]. Its y is the lower of its sustainment and fuel ratios, since a force short of either can't fight. A force short on shared trucks, ships or handling gets both at the same share; a class short at its own source (national fuel, home stock) keeps what it got without dragging the other down. Below the national fuel threshold, forces get ss_fuel ÷ 0.3 of their fuel need, and base refills the same share of their fuel gaps (P-08c-R2); the shortfall is named "national fuel". Ammunition stays in sustainment; a share that rises with combat intensity waits for the WS-07 coupling. Fuel-only pipelines and tanker-extended air legs are Full.

### 4.3 Priority flow with a scarcity price
Path cost rises as a shared resource fills, so traffic spreads before a route saturates. A rank that falls short is tried again with its short demands first. The LP remains the offline yardstick.

### 4.4 Interdiction as cargo lost (changed in v0.2)
v0.1 lowered capacity, as WS-11 does today. The prototype showed that can't work: the 0.9 cap on a 200-SP lane always leaves 20 SP. Losing cargo in transit, with convoys refusing routes that deliver less than half, makes a blockade bite.

### 4.5 Trucks and railheads (new in v0.2)
Beyond the railhead a force lives on its own trucks. Rail is rebuilt behind it over 6 months. The pool scales with the force, so doubling the army doesn't double its reach.

### 4.5a Allied lift (new in v0.2, Sean's request)
An ally or co-belligerent can be pledged up to half of a polity's lift, also in peace. The pledge moves pool capacity, not units, and is taken off the top before either side allocates. A merged coalition network was rejected: it needs a ranking across several polities and hides who paid.

### 4.6 Unit scale
1 SP = 5,000 people × 50 kg/day × 30 days = **7,500 t/month** [D]. Check: the Berlin Airlift's 2.3 million short tons over 15 months is 18.5 SP/month on average, and its record day held for a month would be 47 SP [V: computed; tonnage from the [Smithsonian](https://airandspace.si.edu/stories/editorial/supplying-city-air-berlin-airlift)]. So the largest airlift of its time is worth about 19 brigades' upkeep, against 200 SP on one sea lane. Airfield handling should make about 20 SP a top-level figure.

The same scale checks beaches and sealift (v0.2, after review). Omaha averaged 13,500 tons a day in the last week of June 1944 and Utah 7,000 [V: [National WWII Museum](https://www.nationalww2museum.org/war/articles/over-shore-logistics-d-day)], about 54 and 28 SP/month, so a bare beach of 5 SP is right only without landing craft: lighterage adds up to 50 SP/month and draws on the sealift pool. The pool rests on national-flag merchant tonnage, not on trade: the US has 190 U.S.-flag oceangoing merchant ships [V: [MARAD](https://www.maritime.dot.gov/data-reports/us-flag-fleet-current)] against very large seaborne trade.

## 5. Evidence and limits [V: `prototypes/logistics/`]

**Modes (L0).** One island, demand 30 SP/month, sealift for 33 SP and airlift for 10 SP:

| Lost at sea | Arrives | By sea | By air | Limit |
|---|---|---|---|---|
| 0–20% | 30 | 30 | 0 | none |
| 40% | 30 | 25.5 | 4.5 | sealift |
| 60% (convoys stop) | 10 | 0 | 10 | airlift |

**Priority flow ÷ LP optimum (L4)**, 200 random contested networks, seeds 2000–2199:

| | 120 SP/month: median, 10th pct., worst | 360 SP/month: median, 10th pct., worst |
|---|---|---|
| Rank 1 | 1.00, 1.00, 1.00 | 1.00, 1.00, 0.94 |
| Rank 2 | 1.00, 1.00, 1.00 | 1.00, 0.91, 0.52 |
| Rank 3 | 1.00, 1.00, 0.80 | 1.00, 0.55, 0.00 |

120 SP is about 75 attacking brigades, a large wartime force; 360 SP is overload. The seeds weren't used to tune constants, but they were run a second time after the railhead rule changed. The LP ignores the rule on losing routes, so it is slightly generous.

**Campaigns:**

| Case | Result |
|---|---|
| L1 Island blockade | 3 months of stock hold y at 1.0; then 0.50, 0.25, 0.12; back above 0.9 four months after reopening |
| L2 Overland offensive | An attacker that heeds the forecast takes regions in months 0, 1 and 7, with a 5-month pause for trucks, and never falls below y 0.83. One that ignores it takes them in months 0–2 and only drops to 0.67: too light a penalty until combat is coupled |
| L3 Port capture | 3 brigades sustained over a bare beach, 38 over a beach with full lighterage (50 SP/month, about Omaha in late June 1944), 41 through a level-3 port, 12 when it is bombed. With sealift for only 60 SP, lighterage competes for ships: 23 brigades over the beach against 30 through the port |
| L5 Deployment | Six brigades close in 8, 3 or 1 months as sealift grows from 8 to 24 SP. Units ashore are protected by the claim order, not tested |
| L6 Fuel cut-off | A 6-month stockpile delays the collapse by 7 months (fuel index stubbed). The cut-off now starves only the fuel flow; y follows it because a force needs both |
| L9 Allied lift | Ally at y 0.50; 0.88 with a 25% pledge at no cost to the donor; 1.00 with 50%, and the donor drops to 0.75. Chained pledges settle the same in any order |

**Limits:**
- **Truck reach (L8).** Halving or adding half to it flips L2. A supply lag of 3 months misses L1's and L6's timing, halving the military fuel share fails L6, and halving port capacities or the sealift cost of lighterage fails L3's tight-sealift run. Seven of the 20 constants have no effect in these cases (the least acceptable yield, four mode weights and the strait and sea-lane caps), so their values are **untested**, not robust. `truck_reach` is measured at tempo 1: 500 km is 312 km on the attack. A 2021 estimate had the Russian army short of trucks [more than 90 miles (145 km) beyond supply dumps](https://warontherocks.com/2021/11/feeding-the-bear-a-closer-look-at-russian-army-logistics/) [V, excerpt]; some Allied units in 1944 were [300 miles from their dumps](https://warfarehistorynetwork.com/red-ball-express-the-legendary-lifeline/), badly short of fuel [V, excerpt]. The first figure is about 230 km at tempo 1; such an army takes one region in L2 and stops.
- **Speed (L7).** In Rust (scratch code, not committed; same totals as Python) one allocation takes 0.33 ms at 120 SP and 0.67 ms at 360 SP on the session machine, so 2.6 ms for FRC-141's 8 polities. That misses the 2 ms target, before stock passes and network building, which weren't timed. Splitting fuel out doubles each unit's claims, and a second allocation runs whenever one class took shared capacity first, so that timing is now optimistic; a Rust fill that serves a unit's classes in proportion would avoid the second allocation.
- Combat, transit time within the month and stock losses are left out. Port, airfield and movement values are [D].

## 6. What other specs need

**Subgrid and altitude bands (WS-07 §4.2.9): no change.** They exist only inside an engagement. Logistics sees their result through base damage, control and unit losses. A base's sub-cell already decides which air defenses cover a port. Two consequences:
- WS-07 needs a text row (P-07-R2) saying what Blockade means for an air unit over land. The posture is already legal for air (WS-11 §4.7.3), and defenders already react to it.
- Transport aircraft in transit are in no cell, so WS-07 can't shoot them down. For the MVP, hostile air cover costs cargo and destroys no transports. Losses in flight would be Full.

**WS-08c: one addition, fuel.** Today every polity draws hydrocarbons from the world pool and "the world pool ignores access" (WS-08c §4.7), so a blockaded or embargoed importer never runs short. WS-08c's strategic-tag mechanism already has access-weighted imports, stockpiles and a self-sufficiency index. Approved in principle by Sean, though it needs a demand driver as well as the tag (P-08c-R2): add the tag `fuel` on `res.hydrocarbons` and let WS-11 cap forces' fuel by that index. To settle with the WS-08c owner: `gdp_demand_share` must drop below 1 so demand isn't counted twice, and WLD-075's count of two tags becomes three. Other kinds need nothing.

**WS-06:** a sea-access factor in a_ij, published by WS-11. WS-03 trade and WS-08c strategic imports both read a_ij, so they inherit the blockade without changes of their own.

**Nuclear:** strikes on ports and bases arrive as base damage. No separate logistics model.

## 7. Verification targets
See `prototypes/logistics/PLAN.md` L0–L9.

## 8. Proposals
Filed 2026-12-23 in `docs/proposals/P-11-R4-R6_operational_logistics.md`: P-CON-R14, P-11-R4 to R6, P-03-R25, P-06-R10, P-07-R2, P-08c-R2, P-09-R8, P-10-R5.

## 9. Questions (closed 2026-12-23, except OQ-LG4)

| ID | Question | Decision |
|---|---|---|
| OQ-LG1 | Does requisitioning merchant ships cost trade? | Core: the pool is a fixed share of national-flag merchant tonnage (not of trade), at no cost. Full: a requisition slider that lowers trade |
| OQ-LG2 | May allies share lift and bases? | Yes (Sean): bases through `Access`, lift through `PledgeLift` (§4.5a). Giving supplies is Full |
| OQ-LG3 | Do macro polities run the flow? | No. They keep the reduced form; force-promoted ones run it |
| OQ-LG4 | Open: what truck reach per doctrine, given 600 km regions? | Start at 300–500 km with a player-set halt condition; WS-11 owner calibrates before the Rust port |
