# Natural Earth admin-1 on the WS-08a regions: feasibility (P-08a-U1(a), POAM #155)

Question: can WS-09's region map use Natural Earth admin-1 geometry and still match the WS-08a regions and `map-1955.svg`? Answer: yes, with a hybrid rule. Nothing in `content/` or the spec changes. Tags: [V] computed here, [R] recalled, [D] design choice.

## Rule [D]
An admin-1 unit goes whole to a region when that region's current nearest-centroid cell (`render_map.landmass_cells`) covers at least τ of the unit. Other units stay on the current cells, so they keep today's boundary. τ = 0.8.

## Results [V]
Sampled with 1.5M equal-area points against `region_areas.py`'s own cell rule; NE 1:10m admin-1 (4,596 units) and 1:50m land.

| τ | units snapped | units left on cells | land that changes region | regions >5% area shift | >10% | >25% |
|---|---|---|---|---|---|---|
| plurality, no split | all | 0 | 13.6% | 59 | 36 | 14 |
| 0.7 | 3,505 | 248 | 2.9% | 21 | 6 | 0 |
| **0.8** | 3,403 | 350 | 1.5% (1.97M km²) | 7 | 1 | 0 |
| 0.9 | 3,278 | 475 | 0.6% | 3 | 1 | 0 |

- Largest shift at τ = 0.8: Khuzestan −13%, then Kartli −8%, Hellas −7%.
- 99.7% of land lies inside an admin-1 unit; the remaining 424k km² (Greenland, Patagonia, Alaska…) is a 10m/50m coastline mismatch and stays on the cells.
- Land edges more than 60 km apart: 5 in the current cells (Arabia West–Levant, Far East–Korean Peninsula, Ganges–Irrawaddy, Inner Asia–North China, Scandes–Karelia/Kola), 6 with the hybrid (adds Anatolia West–Hellas, 73 km, Thrace). The 5 are not caused by Natural Earth.
- Antarctica has no admin-1; the Marianas centroid lies outside every unit. Both use the land polygon.
- The 1:50m admin-1 file covers 9 countries only (AUS, BRA, CAN, CHN, IDN, IND, RUS, USA, ZAF); the 1:10m file is needed (40.7 MB raw, simplify before the UI).
- Licence: public domain, attribution not required ([terms of use](https://www.naturalearthdata.com/about/terms-of-use/)).

## Decisions for the owner
1. **`area_km2` (D9, WLD-039):** keep as generated. The merged geometry is display only; a ≤13% shift would otherwise reach WS-07's subgrid counts. Proposed check: display area within ±15% of `area_km2`.
2. **Big units stay cut along cell lines** (Siberia, Nunavut, Xinjiang, Amazonas…). Removing the straight cuts needs another source, e.g. Natural Earth physical regions (not tested) [R].
3. **Anatolia West–Hellas** needs a one-unit override if `Land` adjacency is drawn from the geometry.

## Reproduce
```
python prototypes/ws08a-map-render/ne_admin1_feasibility.py . <admin1_10m.geojson> <land50.geojson>   # table above (~80 s)
python prototypes/ws08a-map-render/ne_admin1_hybrid.py content <land50.geojson> <admin1_10m.geojson> docs/setting/date/map-1955-admin1.svg
```
Needs `shapely`, `numpy`, `scipy`. Demo output: `docs/setting/date/map-1955-admin1.svg` (derived picture, regenerate after content changes).
