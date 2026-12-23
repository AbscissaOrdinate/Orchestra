# M2(h) — Operational logistics prototype plan

Workstream WS-11 (with WS-01) · Note: `docs/research/operational-logistics.md` (Draft v0.1) · Language: Python 3 + NumPy + SciPy (HiGHS, offline benchmark only) · Conventions as `prototypes/forces/PLAN.md`

## 1. Goal
Show that a priority flow over land, sea and air gives sensible campaigns, stays close to the exact optimum and fits the tick budget, before any WS-11 text changes (P-9).

Exit criteria:
1. L1–L6 pass.
2. L7 gives a defensible estimate that WS-11 stays under 5 ms (FRC-141).
3. Every [D] constant has a tuned value or a confirmed default, written back to the note.

## 2. Layout
```
prototypes/logistics/
  PLAN.md     this file
  flow.py     spike, done: network, priority flow, LP benchmark, island case, Berlin scale check
  campaign.py months loop: base stocks, transit lag, interdiction, repair, unit supply y (next)
  cases.py    L1–L3 and L5–L6 set-ups on the real map (test fixtures, never setting content)
```

## 3. Scenarios

| ID | Scenario | Pass criterion [D] | Status |
|---|---|---|---|
| L0 | One demand, several modes | Sea and air both deliver at 90% interdiction; only air when the sea is closed; conservation and capacity hold | ☑ `flow.py` |
| L1 | **Island blockade.** 4 brigades with 3 months of stock; the lanes are cut, then reopened | y stays ≥ 0.9 while stock lasts, falls below 0.5 within 3 months after, and recovers within 4 months of reopening | ☐ |
| L2 | **Overland offensive.** 10 brigades advance 3 regions from the railhead | Supply forecast at order time is within 15% of the realized y; the advance stalls on supply, not on a scripted limit | ☐ |
| L3 | **Port capture.** The same landing with and without a port | Sustained brigades ashore at least double with the port; striking it reverses the gain | ☐ |
| L4 | **Gap to the LP**, 200 held-out networks | 10th percentile ≥ 0.95 / 0.90 / 0.70 of optimum for ranks 1–3, and rank 1 never below 0.90 | ◐ percentiles met; **rank 1 worst case 0.73 fails** |
| L5 | **Deployment vs. sustainment.** Move 6 brigades overseas while supplying 6 there | Doubling the airlift or sealift pool changes closure time; supply to the first 6 doesn't collapse silently | ☐ |
| L6 | **Fuel cut-off.** An oil importer is blockaded, with and without a 6-month stockpile | Stockpile delays the loss of y by 5–7 months | ☐ (needs the WS-08c fuel stub) |
| L7 | **Cost.** Six wartime polities, demand grouped by region | Extrapolated R5b flow ≤ 2 ms total | ☐ |
| L8 | **Sensitivity.** Scarcity price, mode weights, handling caps ± 50% | No L1–L3 outcome flips on one constant | ☐ |

L4's worst case comes first: it decides whether the flow needs a repair pass, for example rerouting one earlier delivery when a demand is blocked.

## 4. Effort
About 14 h [D]: L4 repair 3 h, `campaign.py` 4 h, L1–L3 3 h, L5–L6 2 h, L7–L8 2 h.
