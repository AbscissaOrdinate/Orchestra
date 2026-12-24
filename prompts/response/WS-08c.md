# WS-08c response: resources

Step 1a · branch `ws08c/v0.5` · POAM IDs 580–589 · letter K · 4 rows

```
Model: Sonnet @ high. Follow prompts/project-setup.md §5. Branch ws08c/v0.5. POAM IDs 580–589,
letter K. Spec: docs/specs/WS-08c-resources.md (v0.4).

Rows:
1. P-08c-R1: publish V_res^full (annuity value without the 1 − σ factor) for P-03-R18. Accept.
2. P-08c-R2 (approved in principle, Sean 2026-12-23): strategic tag "fuel" on res.hydrocarbons with
   a demand driver (WS-11 O&S spend published as tagged fuel spend, plus strategic.ron
   units_per_gdp_base for civilian demand), gdp_demand_share < 1 so demand isn't counted twice,
   WLD-075 "2 strategic tags" → 3, recheck M2(d) and S11. WS-11 limits forces to
   min(1, ss_fuel / 0.3) of need. Accept; apply now against the proposal's interface (WS-11
   publishes the spend later, so POAM #545's "after #544" doesn't apply here).
3. P-08c-S2 (binding before res.pgm pricing reaches gameplay): reserve scaling is D³, so a 60 km
   metallic body dwarfs world output. Add a consistency test (each composition rule at a real
   body's size within 10× of its by_body median); suggested law: volume scaling to D_c ≈ 10 km,
   surface area above [D]. Accept.
4. P-08c-S3: distance-aware 50% detection diameter D50 per class and observatory tier in
   surveys.ron (flux ∝ D²/(r²Δ²)), calibrated so Chiron (1977) and Chariklo (1997) aren't found
   much earlier at tier 1 [D]. Accept.
Also handle open POAM #257 (= S2), #258 (= S3), and check #201 (cap.offshore from a 1947 tech lets
the North Sea be found from 1956; propose a change only if survey cost and odds give a bad date).

Reads:
- P-08c-R1: docs/proposals/P-03-R16-R21_concentration_trade_power.md §6.
- P-08c-R2: docs/proposals/P-11-R4-R6_operational_logistics.md §7;
  docs/research/operational-logistics.md; prototypes/logistics/.
- P-08c-S2, S3: docs/specs/WS-08b-space.md §8 (v0.8).

Exit: version per §5 R5, ledger, POAM, PR.
```
