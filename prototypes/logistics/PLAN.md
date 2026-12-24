# M2(h) — Operational logistics prototype plan

Workstream WS-11 (with WS-01) · Note: `docs/research/operational-logistics.md` (v0.2) · Language: Python 3 + NumPy + SciPy (HiGHS, offline benchmark only) · Conventions as `prototypes/forces/PLAN.md`

## 1. Goal
Show that a priority flow over land, sea and air gives sensible campaigns, stays close to the exact optimum and fits the tick budget, before any WS-11 text changes (P-9).

Exit criteria:
1. L1–L6 pass.
2. L7 gives a defensible estimate that WS-11 stays under 5 ms (FRC-141).
3. Every [D] constant has a tuned value or a confirmed default, written back to the note.

## 2. Layout
```
prototypes/logistics/
  PLAN.md      this file
  flow.py      network, priority flow, LP benchmark; runs L0, L4 and the unit-scale check (about 45 s)
  campaign.py  monthly loop: base stocks, railheads, movement, fuel as its own commodity, pledged lift, supply forecast
  cases.py     L1-L3, L5, L6, L8, L9 on the real map (test fixtures, never setting content; about 3 min)
```

## 3. Scenarios

| ID | Scenario | Pass criterion [D] | Status |
|---|---|---|---|
| L0 | One demand, several modes | Sea and air both deliver under partial loss; only air when convoys stop; conservation and capacity hold | ☑ |
| L1 | **Island blockade.** 4 brigades with 3 months of stock; the lanes are cut, then reopened | y stays ≥ 0.9 while stock lasts, falls below 0.5 within 3 months after, and recovers within 4 months of reopening | ☑ |
| L2 | **Overland offensive.** 10 brigades advance 3 regions from the railhead | The advance stalls on supply, not on a scripted limit, and resumes | ☑ at truck reach 500 km only (L8). The first plan's 15% forecast-accuracy test is **dropped**: it can't fail without combat or losses |
| L3 | **Port capture.** The same landing with and without a port, and over a beach with full lighterage | Sustained brigades ashore at least double with the port; striking it reverses the gain; full lighterage multiplies a bare beach at least fivefold, and with tight sealift still sustains fewer than a level-3 port | ☑ |
| L4 | **Gap to the LP**, 200 networks | 10th percentile ≥ 0.95 / 0.90 / 0.70 of optimum for ranks 1–3, and rank 1 never below 0.90 | ☑ at 120 SP; **at 360 SP rank 3 fails (0.55)**, ranks 1–2 pass |
| L5 | **Deployment vs. sustainment.** Move 6 brigades overseas while supplying 6 there | A larger sealift pool shortens deployment | ☑ |
| L6 | **Fuel cut-off.** An oil importer is blockaded, with and without a 6-month stockpile | Stockpile delays the loss of y by 5–7 months | ☑ (fuel index stubbed) |
| L7 | **Cost.** FRC-141's wartime bench, 8 polities | Extrapolated R5b flow ≤ 2 ms total | **✗** main pass alone 2.6 ms in Rust; stock passes and network building not timed |
| L8 | **Sensitivity.** 20 constants ± 50% | No L1–L6 or L9 outcome flips on one constant | **✗** truck reach flips L2 both ways; supply lag × 1.5 flips L1 and L6; military fuel share × 0.5 flips L6; port capacities × 0.5 and lighterage sealift cost × 0.5 flip L3. 7 constants have no effect in these cases |
| L9 | **Allied lift.** A partner pledges 0, 25 or 50% of its lift | The ally's y rises with the pledge; 25% costs a donor with spare lift nothing, 50% costs it something; total lift conserved; pledge order doesn't matter | ☑ |

## 4. Left to do
1. L8: calibrate truck reach by doctrine against two or three historical offensives, and test softer region entry (OQ-LG4).
2. L7: time the whole step, then skip searches when nothing is congested.
3. Couple to `prototypes/forces/` and `prototypes/combat/` when they exist, so low supply loses fights and overreach costs something.
4. Cases that exercise the constants L8 lists as having no effect.
