# Operational Logistics: Research and Design Note

| Field | Value |
|---|---|
| Status | Draft v0.1 for Sean's review. Nothing here is approved, and no proposal is filed yet (§8) |
| Feeds | WS-11 (§4.7 movement, §4.9 supply), then WS-06, WS-07, WS-08c, WS-09 |
| Parent | ConOps §3 (Basing row: "abstract supply capacity along region edges"; Combat row: no tactical layer), §5 P-3, P-4, P-8, R-6 |
| Prototype | `prototypes/logistics/` (`flow.py` spike done, `PLAN.md` for the rest) |
| Date | 2026-12-23 |

Tags: **[V]** checked against the linked source, the repo or a run of `flow.py`; **[R]** recalled, or known only from a summary; **[D]** design recommendation.

## 1. Summary

- WS-06 covers the strategic level of war (aims, bargaining, termination) and WS-07 the battle. The thin part is between them: moving forces to a theater and keeping them supplied there.
- **Model [D]:** each month, each polity's supply, munitions and unit movement flow over one multimodal network of land routes, shipping and airlift. A demand can be met by several arcs, routes and modes at once.
- **Solver [D]:** a deterministic priority flow, not a MILP or LP. The player ranks theaters; there is no manual routing. The LP stays offline as the yardstick.
- **Evidence [V: `flow.py`]:** on 200 held-out random networks the priority flow delivers the LP optimum in the median case at every rank. The 10th percentile is 1.00, 0.93 and 0.70 of optimum for ranks 1 to 3. The tail is a real weakness (§5).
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

### 4.1 Network
Nodes are the existing regions. There are three modes:

| Mode | Arcs | Limited by |
|---|---|---|
| Land | existing `Land` and `Strait` edges | edge capacity |
| Sea | existing `Coast` and `SeaLane` edges | edge capacity, port handling, sealift pool (t·km) |
| Air | **derived each tick** between a polity's usable airfields within loaded range; no new `EdgeKind`, so WS-08a D7 holds | airfield handling, airlift pool (t·km) |

- **Airlift pool** = Σ over Transport squadrons of aircraft × s × r × payload × monthly km, from WS-05 `payload` and `cruise_speed`. Buying transports buys lift.
- **Sealift pool** = a content coefficient × the polity's seaborne trade volume, because Core has no cargo-ship hull (auxiliaries are Full).
- **Handling** follows base kind, level and damage, so striking or capturing a port matters without a new rule.

### 4.2 Three commodities
Sustainment (food, fuel, unguided ammunition; the existing SP), guided munitions (existing lots) and force movement. Heavy units can't fly.

### 4.3 Allocation
In rank order, each demand takes the cheapest open path up to that path's tightest limit, then the next cheapest, until it is met or nothing is open. That loop is what lets **several arcs and modes serve one demand**. Two rules make it work well:

1. **Scarcity price.** Arc cost = km × mode weight + λ·Σ(use ÷ capacity left), so traffic spreads before a route saturates.
2. **Least flexible first.** Within a rank, commodities that can't fly go before those that can.

It is deterministic (ties by ID, no RNG), and each delivery records its path. So "why is this brigade short?" has an answer: the resource that ran out (P-3).

### 4.4 Stocks and interdiction
- Bases hold sustainment stock in months. Only home regions and bases connected to them refill it. This closes G-1.
- Blockade strength lowers sea capacity as today. Air units in Blockade over a land region lower its land edges. Hostile air cover lowers air-arc capacity.
- Base damage already repairs at 0.05/month (WS-11 §4.10.4). Interdiction ends when the unit leaves.

### 4.5 Campaign order
On the existing joint task force: objective region, priority rank and halt condition (supply below x, or strength below y). The preview shows forecast supply at the objective, so culmination is visible before attacking.

### 4.6 Unit scale
1 SP = 5,000 people × 50 kg/day × 30 days = **7,500 t/month** [D]. Check: the Berlin Airlift's 2.3 million short tons over 15 months is 18.5 SP/month on average, and its record day held for a month would be 47 SP [V: computed; tonnage from the [Smithsonian](https://airandspace.si.edu/stories/editorial/supplying-city-air-berlin-airlift)]. So the largest airlift of its time is worth about 19 brigades' upkeep, against 200 SP on one sea lane. Airfield handling should make about 20 SP a top-level figure.

## 5. Evidence and limits [V: `python prototypes/logistics/flow.py`]

**One island, demand 30 SP/month, airlift worth 10 SP at that distance:**

| Sea lanes | Delivered | By sea | By air |
|---|---|---|---|
| open | 30 | 30 | 0 |
| 90% interdicted | 28 | 18 | 10 |
| closed | 10 | 0 | 10 |

**Priority flow ÷ LP optimum**, 200 random contested networks, seeds not used for tuning:

| | Median | 10th percentile | Worst |
|---|---|---|---|
| Rank 1 | 1.00 | 1.00 | 0.73 |
| Rank 2 | 1.00 | 0.93 | 0.66 |
| Rank 3 | 1.00 | 0.70 | 0.00 |
| Total | 1.00 | 0.89 | 0.65 |

Without the scarcity price the 10th percentile falls to 1.00 / 0.74 / 0.57 and the total to 0.80. The optimum is lexicographic: rank 1 first, then rank 2, then rank 3.

Limits:
- The networks are random and heavily contested. Capacities, pools and mode weights are [D], and there are no stocks or transit times yet.
- The worst cases show the greedy order can block a lower rank that the LP would have served. L4 in the plan decides whether that needs a repair pass.
- **Speed is not proven.** One polity needs about 50 path searches in this test. A rough C timing (≈ 11 µs per search, not committed) gives ≈ 0.6 ms per polity and ≈ 3.5 ms for six. That is most of WS-11's 5 ms, which also covers everything else in R5b and R6b (FRC-141). Levers: group demand by region, and skip the search when nothing is congested.

## 6. What other specs need

**Subgrid and altitude bands (WS-07 §4.2.9): no change.** They exist only inside an engagement. Logistics sees their result through base damage, control and unit losses. A base's sub-cell already decides which air defenses cover a port. Two consequences:
- WS-07 needs a text row saying what Blockade means for an air unit over land. The posture is already legal for air (WS-11 §4.7.3), and defenders already react to it.
- Transport aircraft in transit are in no cell, so WS-07 can't shoot them down. For the MVP, hostile air cover reduces airlift capacity and destroys no transports. Losses in flight would be Full.

**WS-08c: one addition, fuel.** Today every polity draws hydrocarbons from the world pool and "the world pool ignores access" (WS-08c §4.7), so a blockaded or embargoed importer never runs short. WS-08c's strategic-tag mechanism already has access-weighted imports, stockpiles and a self-sufficiency index. Recommendation: add the tag `fuel` on `res.hydrocarbons` and let WS-11 scale sustainment supply by that index. To settle with the WS-08c owner: `gdp_demand_share` must drop below 1 so demand isn't counted twice, and WLD-075's count of two tags becomes three. Other kinds need nothing.

**WS-06:** a sea-access factor in a_ij, published by WS-11. WS-03 trade and WS-08c strategic imports both read a_ij, so they inherit the blockade without changes of their own.

**Nuclear:** strikes on ports and bases arrive as base damage. No separate logistics model.

## 7. Verification targets
See `prototypes/logistics/PLAN.md` L1–L8.

## 8. Candidate proposals (not filed)
Filed in `docs/proposals.md` with final IDs once L1–L6 pass.

| Target | Change | Closes |
|---|---|---|
| WS-01 ConOps §3 | Confirm that the multimodal priority flow is within "abstract supply capacity along region edges" | scope |
| WS-11 §4.7.2, §4.9 | Network, pools, handling, base stocks, allocation; replaces FRC-080 and FRC-081 | G-1 to G-5 |
| WS-11 §3.3 | Theater rank and campaign fields on the JTF | §4.5 |
| WS-06 §4.2 | Sea-access factor in a_ij | G-6 |
| WS-07 §4.2.3 | Text: Blockade by air units over land | G-5 |
| WS-08c §4.13, `strategic.ron` | `fuel` tag on hydrocarbons | §6 |
| WS-09 | Theater ranking, supply forecast and "what ran out" on the Forces screens | P-3 |

## 9. Open questions

| ID | Question | Default |
|---|---|---|
| OQ-LG1 | Does requisitioning merchant ships cost trade? | Core: the pool is a fixed share of trade, at no cost. Full: a requisition slider that lowers trade |
| OQ-LG2 | May allies share lift and bases? | Core: bases through `Access` clauses; lift stays national |
| OQ-LG3 | Do macro polities run the flow? | No. They keep the reduced form; force-promoted ones run it |
