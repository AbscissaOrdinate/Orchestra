# Proposals P-05-R11 to R13, P-11-R7, P-03-R26, P-09-R9 and P-10-R6: tooled capacity, shipyards and the industrial base

**Status:** proposed 2026-12-23, at Sean's request (tooled capacity, thin shipyard tonnage, a link to the industrial base and firms). Issuer: WS-01 (letter R). Targets: the owners named below; no spec is edited here.
**Order:** built on PR #113 (`ws01/operational-logistics`); merge after it. Nothing here depends on its content.
**Check:** `python prototypes/rnd/capacity.py` prints or asserts every computed number below (cases C1–C6).
**Tags:** [V] verified (source, repo or script) · [R] recalled · [D] design choice, to be tuned in M2(b).

## 1. Gap

WS-05 §4.7.2 delivers r·φ, where φ is WS-03's defense-sector fill rate. Total output is therefore capped by the industrial base, but nothing limits one line or one yard:

- `SetRate` can triple a line next month if the sector has slack. Tooling is billed only at setup.
- Core has no yard limit (RND-072 is Full), so a level-1 yard builds as much as a level-5 yard.
- §4.8.2 lets a seller accept a deal only with "spare rate", which is never defined.
- A line doesn't record which firm builds it.
- §4.7.2 doesn't say what an underfunded procurement line delivers.

## 2. How the pieces fit

| Level | Question it answers | Source | Player's lever |
|---|---|---|---|
| Industrial base | How much can the country build in total? | WS-03 defense-sector capacity (exists) | `IndustrialConversion`, investment |
| Firm | How fast can this line expand? | Builder's competence (exists; stronger bases draw better firms, §4.8.5) | Whom you award the design to |
| Line | How many of this product per month? | **New:** tooled capacity | Buy capacity, early or late |
| Yard | How many tonnes can this port build at once? | WS-11 Shipyard levels (exist, unused in Core) | `BuildBase`, site choice |

```
output per month = min(rate, tooled capacity) × yard share × fill
```

The yard share applies only to surface and subsurface hulls, which must be built at a Shipyard (P-05d). For every other line (aircraft, ground vehicles, munitions, launch vehicles and spacecraft) the yard share is 1: those lines are limited by their own tooled capacity and by WS-03 sector fill. `Plant` sites carry no capacity of their own.

## 3. P-05-R11 → WS-05 §3.2, §3.3, §3.10, §4.7.2, §4.8.2: tooled capacity (Core)

**State.** `ProductionLine` gains `capacity: Tracked` (units/month), `tooling: Vec<Tranche { size, months_left }>` and `builder: ContractorId`.

**Orders.** No new order. `Procure` and `SetRate` gain `capacity: Option<f64>`. The target is max(rate, capacity); `None` keeps the capacity already installed or on order, raised to the rate if needed. So today's orders, including the AI's, keep working.
- Target above the installed and ordered total: a tranche of the difference starts.
- Target below it: the newest tranches are cancelled first, then capacity is scrapped, with no refund.
- `StopProduction` scraps the line's capacity, as today.

**Tooling.** A tranche costs 6·c1·size, today's setup rule, billed as it progresses. Each month it advances by fill × √c, where c is the builder's competence in the domain, and it arrives whole when the domain's lead time L is used up. A new line is simply a line with zero capacity and one tranche, so with c = 1 and fill = 1 it behaves exactly as §4.7.2 does today [V: C1].

**Idle capacity** costs 0.25% of its tooling value per month (3% a year) [D].

**Fill** = min(WS-03 sector fill rate, funded fraction of `defense_procurement`). This settles the underfunding question in §1.

**Builder.** The contractor that developed the design. For a licensed design, the home contractor with the highest competence in the domain, ties by ID. State bureaus work the same way.

**Exports.** Spare rate in §4.8.2 = capacity × yard share − rate. An order beyond it starts when a tranche on order would cover it, within the existing 12-month rule. Exports then carry idle capacity for the home country, which is a reason to sell.

**Explainability.** Pure `line_output(view, line)` returns rate, capacity, yard share, fill, output, and which one binds.

**What it teaches** [V: C2, C3]. A munitions line tooled for 10 a month is ordered up to 30. Bought cold, the increase arrives after 24 months: 600 units in three years against 1,080 for a line that already had the capacity. That insurance costs 120 first-unit costs plus 3.6 a year. Half-filled industry doubles the wait to 48 months. A weak firm (c = 0.5) takes 34 and a strong one (1.5) takes 20.

| Proposed row (WS-05 assigns IDs) | Acceptance | Tier |
|---|---|---|
| Line output SHALL be min(rate, capacity) × yard share × fill, naming the binding limit | Rate 30, capacity 10, share 1, fill 0.5 → 5; binding limit `Tooling`. With one limit binding at a time, each of the four is named correctly | Core |
| Capacity SHALL arrive by tranche after L / (fill × √c) | C2–C3: 24, 48, 34 and 20 months; tranche spend = 6·c1·size (1e-9) | Core |
| Re-ordering SHALL NOT beat the delay | C4: ordering 300 and cutting to 30 at month 6 gives no unit above 10 a month before month 24 | Core |
| Idle capacity SHALL cost upkeep | Capacity 30, rate 10, c1 = 1: 0.3 a month (1e-12) | Core |

RND-067 changes in text only: "start + lead time" holds at c = 1 and fill = 1. `apuc` and `pauc` (§4.7.5) take tooling at the capacity target instead of the rate.

## 4. P-05-R12 → WS-05 §4.7.2, annex §I, RND-072 (Full → Core, reworded): shipyard share

Tonnes in the building dock at yard b, where b_build = 0.6 · L is the part of the lead time a hull spends there; the rest is long-lead material and design work, which occupy no dock [D]:

```
load_b  = Σ over its lines of min(rate, capacity) × b_build × hull tonnes      (refit lots × χ)
share_b = min(1, site_capacity(b) / load_b)
```

Every line at the yard is scaled by the same share. This **replaces** the annex's rule (reject the order, halt the newest line first). It needs no rejection, no halt order and no new state; bomb damage slows a yard gradually; and the player sees "yard at 230%" rather than a refused order. `HaltReason::Yard` goes.

Example [V: C5]: two lines of 8,000 t hulls at 0.1 a month (35 months each in the dock) load a level-2 yard (40,000 t) with 56,080 t. The share is 0.71, or about 1.7 ships a year instead of 2.4. Level 3 clears it, and one line alone fits (28,040 t).

| Proposed row | Acceptance | Tier |
|---|---|---|
| RND-072: ship lines at one yard SHALL share its tonnage pro rata | C5: share 0.713 (1e-3), 1.000 at level 3, 0.357 at level 2 with 50% damage; scaled load equals the yard's capacity (1e-9) | Core |

## 5. P-05-R13 → WS-05 §4.7.1 lead-time table (Core content; needed by R12)

**Defect found.** Ship lead time is 36 + 0.004·tonnes months. A 100,000 t carrier takes 436 months, and building one every five years would fill 726,667 t of yard, more than the largest yard (600,000 t). `hull.surface.carrier` is a Core hull, so under R12 large carriers could never be built at a sensible rate.

**Proposed:** L = 45 + 0.15·√tonnes [D] [V: C6].

| Ship | Today | Proposed (in the dock) | Anchor |
|---|---|---|---|
| Frigate, 3,000 t | 48 | 53 (32) | none checked |
| Destroyer, 9,000 t | 72 | 59 (36) | 5–6 years in the 2000s; 9–10 now [V: CBO] |
| SSBN, 20,800 t | 119 | 67 (40) | submarines 5–6 years in the 2000s [V: CBO] |
| Forrestal, 82,000 t | 364 | 88 (53) | ordered July 1951, laid down July 1952, launched December 1954, commissioned October 1955: 51 months order to commissioning, 29 keel to launch [V: [Wikipedia](https://en.wikipedia.org/wiki/USS_Forrestal)]. The ratio (0.57) supports the 0.6 dock share; the totals show 1955 yards building faster than the formula, so an era factor is left to M2(b) |
| Carrier, 100,000 t | 436 | 92 (55) | Nimitz 7–8 years, Ford 10–11 [V: CBO] |

**Munitions: 12 → 24 months** [D]. U.S. 155 mm output rose from 14,000 a month in early 2022 to 36,000 as of March 2026, by the inspector general's count, and DoD's goal of 100,000 a month by October 2025 was missed [V: DOWIG-2026-095; [Defense News](https://www.defensenews.com/news/your-military/2026/07/14/manufacturing-woes-hamper-us-155-mm-ammo-production/)]: a 2.6-fold rise in about four years. Javelin's ramp began in 2023 and targets 3,960 a year by late 2026 [V: Lockheed Martin]. 24 months at full fill, and longer with a strained base, fits both better than 18. All anchors are modern. 1955 yards and plants may have been faster, so M2(b) should test both constants.

## 6. Companions

- **P-11-R7 → WS-11 §3.6, §4.10.1, annex §F (Core).** `site_capacity(world, base)` returns the §4.10.1 Shipyard tonnage for the base's level × (1 − damage), and 0 while inactive, instead of +∞. Second-hand age stays Full. Acceptance: levels 1–5 return 10k, 40k, 120k, 300k, 600k; damage 0.5 halves them; an inactive base returns 0.
- **P-03-R26 → WS-03 §3.1, §3.6 (text).** Tooling and idle upkeep are part of WS-05's `defense_procurement` demand and of defense-sector demand (ECO-015), so a surge competes with deliveries for the same industry. Launch vehicles and spacecraft use `space_program` and the space sector in the same way. No new equation. Link for the WS-03 and WS-04 review of P-03-R8: defense follows the industry regulation group there, so industry regulation drag lowers defense-sector fill and therefore slows tooling tranches.
- **P-09-R9 → WS-09 S-FRC-2.** Per line: rate against capacity, the binding limit, the next tranche's arrival month, and the builder. Per yard: load against capacity. The order form previews tooling cost and arrival.
- **P-10-R6 → WS-10 §7.** Nightly fixtures C1–C5, and one batch check: polities that hold spare munitions capacity before a war deliver more in its first 12 months than those that don't.

WS-06 needs no change: AI polities buy no spare capacity in Core. WS-02 needs none either, as production lines aren't in the code yet.

## 7. Left in Full

Firms overloaded by too many programs, second sources, competence lost on cold lines, supplier tiers, strike damage to non-ship plants, and AI surge planning.

## 8. Decisions for Sean

| # | Question | Default |
|---|---|---|
| 1 | Should 1955 polities start with warm production lines? The specs define none, so nothing would be delivered for the first year or more | Yes: WS-05 adds optional start lines to `rnd_start.ron` (design, capacity, units built) |
| 2 | Pro-rata yard sharing, or let the player rank lines at a yard? | Pro rata; the player can already set each line's rate |

## 9. Sources

- CBO, *Challenges Facing the Navy's and Coast Guard's Shipbuilding Programs* (2026): https://www.cbo.gov/publication/62375
- Defense News, 155 mm production and the inspector general report (2026-07-14): https://www.defensenews.com/news/your-military/2026/07/14/manufacturing-woes-hamper-us-155-mm-ammo-production/
- Wikipedia, USS Forrestal (order, keel, launch and commissioning dates): https://en.wikipedia.org/wiki/USS_Forrestal
- DoW Inspector General, DOWIG-2026-095: https://www.oversight.gov/sites/default/files/documents/reports/2026-07/DOWIG-2026-095%20155-mm_Redacted_Secure.pdf
- Lockheed Martin, Javelin contract release (2024-08-29): https://news.lockheedmartin.com/2024-8-29-us-army-awards-the-javelin-joint-venture-contract
