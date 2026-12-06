# Proposals P-05-R3 to P-05-R7 → WS-05: design variants, block upgrades and export variants

**Status:** proposed (2026-12-06). Issuer WS-01 (letter R, continuing after P-05-R2). Target: WS-05 owner, applied with P-05-R2 as v0.7. POAM #300, #301.
**Base:** WS-05 v0.6 (main at e4f0208): §3.2 types, §3.3 orders, §4.6.1–4.6.3, §4.7.3, §4.8.1–4.8.2; annex v0.6. P-05-R2 (capability requirements) is a Project doc that WS-05 commits with v0.7; R7 here depends on it, R3–R6 do not.
**Tags:** [V] verified (source in §8, or the repo), [R] recalled, not checked, [D] design choice (tuned in M2(b) B11). Every new constant is [D].

**Sean's decisions (2026-12-06), binding:**
- Extending production with modernized variants and upgrades SHALL be possible in every domain (Core).
- Analysis of alternatives and baseline designs inside a requirement stay Full. JSF-style variant families and commonality stay Full, if at all.
- Export variants are in scope, since licensing is Core.

| ID | Tier | Summary |
|---|---|---|
| R3 | Core | Revision development effort and schedule scale with the changed share χ |
| R4 | Core | Hull options (stretch, bay) and sibling hulls (`derivable_to`) for revisions |
| R5 | Core | Buyer-funded export variants (`Variant` acquisition item); the seller owns and may adopt the result |
| R6 | Core | Licensees may revise licensed designs; royalties on the unchanged share; re-export needs the licensor's tier |
| R7 | Core (with P-05-R2) | Revisions carry the base requirement by default (answers P-05-R2 OQ-3) |

## 1. Problem

**What works today [V: repo, WS-05 v0.6].** `ReviseDesign { base, draft }` makes a new design from a base. A line switched to it keeps N_eff = N·(1 − 0.5χ) and learns on slope b·1.2 for 0.2·N_f units (§4.7.3, RND-069). Refit lots (`refit_of`, `destination: Unit`) cost χ × the revised lot cost. Feasibility (RND-051) ends a family when mass or power runs out.

**Gaps.**
1. **Revisions are priced like new designs.** Design development effort = k_dev(domain) × c1 × (1 + 0.5 × new components) (§4.6.3 item 5). No term depends on the base, so a component swap on a running line costs about as much to develop as a clean sheet of the same c1. Lower u from proven components trims growth, not base effort. The lesson "derivatives are cheap, fast and low-risk; that is why programs run for decades" does not emerge.
2. **The hull is frozen.** A hull class fixes slots and mass capacity (§4.6.1); a revision can only change the structure generation. Lengthening a ship, adding a hangar or conformal tanks, or turning a fighter into a strike aircraft can't be represented.
3. **No export variants.** Deals and licenses deliver an existing design (§4.8.1). A buyer can't pay the seller to build a variant for it, and the seller can't then adopt that variant.
4. **Licensees can't evolve what they license**, and the re-export rule for licensed content is unstated.

## 2. Historical patterns this must cover

| Pattern | Example | Mechanism after this proposal |
|---|---|---|
| Block upgrade: same hull, component swaps on a running line | Burke Flight I → II added better sensors and communications in FY1992 [V]; F-15A → C [R] | `ReviseDesign`, effort ∝ χ (R3) |
| Hull change inside a family | Burke Flight IIA: two helicopter hangars, blast-hardened bulkheads, 505 → 509.5 ft, 90 → 96 VLS cells [V] | Hull options (R4) |
| Margin exhausted; a new design is needed | Burke Flight III with SPY-6 on a 1980s hull [V: SPY-6 is its core; R: margin limits] | Existing feasibility + P-05-R2 margin term; options apply once each (R4) |
| Role conversion to a sibling hull | F-15 → F-15E, a contractor-initiated derivative that won the 1981 Enhanced Tactical Fighter program [V] | Sibling hulls (R4) |
| Retrofit of fielded units | Burke Flight I/II modernization (ESSM) [V]; F-15C MSIP [R] | Existing refit lots (unchanged) |
| Downgraded export model | F-15S [R] | Seller revision with older components; sensitivity drops (existing §4.8.2 rule) |
| Buyer-funded variant, adopted at home | F-15SA (84 ordered 2011, first flight 2013) → F-15QA (2020) → F-15EX (first flight Feb 2021, built quickly on the active export line) [V] | `Variant` item (R5) |
| Exports keep a line warm | USAF F-15E deliveries ended 2002; exports carried the line to the EX [V] | Existing: deals raise the seller's N |
| Licensee's local variant | F-15J license production and later upgrades [R] | Licensee revisions (R6) |

Not covered, deliberately (Full or never): parallel variant families with commonality erosion (P-05-R2 V5), requirement-level AoA with baselines, cold-line restart penalties beyond the existing `n_reset`.

## 3. P-05-R3: revision effort and schedule scale with χ (Core)

For `ProjectKind::Revise { base, draft }`:

```
χ        = changed cost share of the draft's c1: components not in the same slot in the base,
           plus the structure cost if the hull class, hull options or structure generation changed
effort   = k_dev(domain) × c1_draft × max(χ_min, χ) × (1 + 0.5 × n_new)        χ_min = 0.10 [D]
months   = T̂_design × max(0.25, √χ)                                               [D]
n_new    = components in the draft that are not in the base
```

- χ_min covers integration and test: even a pure software or wiring change costs something.
- u, growth (§4.5.3), tests (§4.5.5) and the P-05-R2 margin term are unchanged. A revision with proven components gets low growth from u alone, so the existing law already supplies "low risk"; R3 supplies "cheap and fast".
- `ChangeSpec` inside a revision project uses χ of the swapped slot as today (§4.5.6).
- `design_stats` breakdown: the effort breakdown gains a `revision_share` term (ARC-041).

**Requirement (new RND-130, Core).** Revision effort and months SHALL follow R3. *Acceptance:* fixture base design, c1 = 100: a revision swapping one component worth 20 (χ = 0.2, n_new = 1) has effort = 0.2 × 1.5 × k_dev × c1 and months = T̂ × 0.447 (1e-12); a revision changing only a 2% component uses χ_min = 0.10; a revision changing every slot and the hull (χ = 1) equals a new design's effort with the same draft (1e-12).

## 4. P-05-R4: hull options and sibling hulls (Core)

**4a. Hull options.** Hull-class content gains `options: Vec<HullOption>`:

```rust
pub struct HullOption { pub id: HullOptIdx, pub capacity_mult: f64, pub add_slots: Vec<SlotSpec>,
                        pub mass_mult: f64, pub cost_mult: f64, pub os_mult: f64, pub grants: Vec<DesignFlag> }
```

`DesignDraft` and `Design` gain `options: Vec<HullOptIdx>` (sorted, each at most once). Options apply in §4.6.3 before feasibility: capacity × capacity_mult, structure mass × mass_mult, hull cost × cost_mult, O&S × os_mult. Core content per domain [D]:

| Option | Domains | Effect [D] | Analogue |
|---|---|---|---|
| `opt.stretch` | surface, subsurface, air, rotary, ground, launch vehicle | capacity × 1.10; +1 slot of a hull-listed kind; mass × 1.06; cost × 1.08 | Burke IIA lengthening [V]; launch-vehicle stretches [R] |
| `opt.bay` | surface (hangar), air (conformal or internal bay), ground (turret ring) | adds one hull-listed slot kind; mass × 1.04; cost × 1.05 | Burke IIA hangars [V]; F-15E conformal tanks [R] |

If P-05-R2 lands, its `opt.naval` becomes one more `HullOption` with the same multipliers (1.12, 1.08, 1.05) and `grants: [carrier_capable]`; no separate mechanism.

Each option applies once, so a family can grow only so far. When options are used up and margin is thin, the next requirement forces a new hull (the Flight III lesson).

**4b. Sibling hulls.** Hull-class content gains `derivable_to: Vec<HullClassIdx>` (same domain). A revision may change `hull` to a listed sibling. Every slot fill that fits the sibling's slot list carries over; the rest must be refilled. χ counts the structure cost. Target class, sensitivity tier and required stats follow the new hull. Core content [D]: fighter ↔ strike; frigate → destroyer; SSN → SSBN; utility ↔ attack rotary; IFV → SPA; ISR ↔ early-warning satellite bus.

**4c. Production and refit.** A sibling-hull or option revision may take over the base's line (N_eff by §4.7.3 with the larger χ). Refit lots stay limited to revisions with the same hull class and options as the base, since conversions across hulls were rare and costly in practice [R]; Core rejects refit lots otherwise, with the reason named.

**Requirements (new RND-131, RND-132, Core).**
- RND-131 Hull options SHALL apply per R4a and at most once each. *Acceptance:* a destroyer fixture with and without `opt.stretch`: capacity ratio 1.10, mass 1.06, cost 1.08 (1e-12) and one extra slot; a draft listing an option twice is rejected; `opt.naval` (if present) reproduces P-05-R2 RND-124.
- RND-132 Sibling-hull revisions SHALL follow R4b and R4c. *Acceptance:* fighter → strike revision: fitting fills carry over, χ includes structure, target class is the strike hull's; a hull not in `derivable_to` is rejected; a refit line from that revision is rejected with `RefitHullChanged`; the line switch gives N_eff = N(1 − 0.5χ).

## 5. P-05-R5: buyer-funded export variants (Core)

**Order shape.** `RequestAcquisition` and `OfferAcquisition` accept a new item, `Item::Variant { base: DesignId, draft: DesignDraft }`, with path `Deal` or `License`. `base` is a seller design; the draft must pass feasibility and the R4 rules.

**Seller acceptance.** As §4.8.2, using the variant's sensitivity, so a variant with older components (a downgraded export model) can pass where the base would not. No extra rule.

**On acceptance:**
1. The seller starts a `Revise` project with `sponsor: Sponsor::Buyer(buyer)` (new `Sponsor` variant) and contract `FixedPrice { price = seller's P80 × 1.10 }` (the existing fixed-price margin, §4.8.5). The buyer pays the price in FX over the project, as milestone payments by progress through WS-03 (reported as "license fees and variant development" in §3.4, so no WS-03 change). The project uses no seller government slot and no seller budget line.
2. Overruns fall on the seller's contractor capital by the existing fixed-price rule.
3. At acceptance the design belongs to the seller (`origin` = seller, `InHouse`) and is marked `sponsored_by: Some(buyer)`. Deliveries to the buyer then run under the chosen path (deal from the seller's line, or license setup).
4. **Adoption.** The seller may `Procure` the variant for itself with no development cost, on the same line (the F-15EX lesson). The buyer can't stop this in Core.
5. Events: `ArmsDeal` or `LicenseGranted` as today, with `variant: true`.

AI: AI sellers accept by the §4.8.2 rule; AI buyers in Core don't originate `Variant` requests (they buy existing designs). WS-06 may add a rule later; nothing in WS-06 changes now.

**Requirement (new RND-133, Core).** *Acceptance:* two-polity fixture: buyer requests a variant of a seller fighter swapping one sensor (χ 0.2): a `Revise` project with `Sponsor::Buyer` starts without using a seller slot; buyer FX falls by the price over the project, seller government outlay 0; a forced overrun lowers seller contractor capital; at acceptance the seller owns the design and procures it with dev cost 0; a variant whose newest tech is ≥ 5 years old is accepted under a `Standard` policy where the base (+1 tier) was refused.

## 6. P-05-R6: licensee revisions and re-export (Core)

- A licensee may `ReviseDesign` a design it holds under license. Unchanged slots keep `Licensed { licensor }` provenance; changed slots get the licensee's provenance. R3 pricing applies.
- Royalty base becomes lot cost × (1 − χ_cum), with χ_cum the cumulative changed share against the licensed original (5% royalty unchanged).
- **Re-export.** Selling any design with `Licensed` slots to a third polity also requires the licensor's `export_policy[third] ≥ sensitivity`, as a third-party transfer consent [R: US third-party transfer rules]. Refused requests name the licensor.

**Requirement (new RND-134, Core).** *Acceptance:* licensed fighter, licensee revises 30% of cost: royalty per lot = 0.05 × lot × 0.7 (1e-12); unchanged slots keep `Licensed`; a sale to a polity the licensor ranks below the design's tier is rejected with the licensor named.

## 7. P-05-R7: revisions carry the base requirement (Core, with P-05-R2)

Answers P-05-R2 OQ-3 with its recommendation: `ReviseDesign` inherits the base design's `requirement` by default and is verified against it at acceptance (P-05-R2 §9). The player may attach a different requirement or `None`. A `Variant` (R5) carries none unless the buyer attaches one.

**Requirement (new RND-135, Core).** *Acceptance:* a revision of a design built to requirement Q is checked against Q's thresholds at acceptance; with `requirement: None` attached, no check runs.

## 8. Verification (M2(b) B11, new) and sources

| Case | Fixture | Expected (pass bands [D]) |
|---|---|---|
| V7 Burke-like | Destroyer hull, 3 revisions over 30 years: component swap; `opt.stretch` + `opt.bay`; new radar | Each revision's dev effort ≤ 0.4 × clean sheet; line N carries (N_eff per §4.7.3); after the third revision no further option remains and the margin term adds ≥ 0.1 to u |
| V8 F-15-like | Fighter base; sibling strike revision; exports; buyer-funded variant; seller adopts it | Strike revision dev ≤ 0.5 × clean sheet; the seller's adopted variant has dev cost 0 and first delivery ≤ line lead time; export deals keep the line's N growing after home buys stop |
| V9 Export downgrade | Seller revises with ≥ 5-year-old components | Sensitivity drops one tier; a `Standard`-policy buyer is accepted |

**Requirement (new RND-136, Core).** B11 SHALL show the V7–V9 outcomes. *Acceptance:* B11 report in `prototypes/rnd/RESULTS.md` with each band met at 3 SE over ≥ 1,000 runs.

Sources [V]:
- U.S. Navy, Destroyers (DDG 51) fact file: Flights I/II 505 ft, IIA/III 509.5 ft; Flight III centered on SPY-6; crew 329 (IIA) vs 359 (III). https://www.navy.mil/Resources/Fact-Files/Display-FactFiles/Article/2169871/destroyers-ddg-51/
- SURFPAC, DDG class page: Flight IIA adds Kingfisher, two helicopter hangars, blast-hardened bulkheads. https://www.surfpac.navy.mil/Ships/By-Class/US-Navy-Destroyer-Ship-Class-DDG
- Wikipedia, Arleigh Burke-class destroyer: flight hull numbers; 90 vs 96 VLS cells; modernized Flight I/II carry ESSM. https://en.wikipedia.org/wiki/Arleigh_Burke-class_destroyer [V, secondary]
- Flight II in FY1992 with improved sensors and communications; original Flight III cancelled Dec 1990: War Thunder forum history post, https://forum.warthunder.com/t/arleigh-burke-class-guided-missile-destroyers-marvelous-shield-of-the-fleet/326394 [V, weak secondary]
- Wikipedia, F-15E Strike Eagle: derivative developed without official interest; exports; Advanced Eagle; EX on the export line. https://en.wikipedia.org/wiki/McDonnell_Douglas_F-15E_Strike_Eagle [V, secondary]
- Wikipedia, Boeing F-15EX Eagle II: F-15SA first flight 2013, QA 2020; EX based on QA. https://en.wikipedia.org/wiki/Boeing_F-15EX_Eagle_II [V, secondary]
- AIN, "Gulf sales spur rebirth of F-15" (2021-11-09): USAF F-15E deliveries ended 2002; EX first flight 2 Feb 2021, quick because of QA similarity. https://www.ainonline.com/aviation-news/defense/2021-11-09/gulf-sales-spur-rebirth-f-15-eagle-fighter
- The War Zone: Saudi order for 84 F-15SA in 2011. https://www.twz.com/sponsored-content/how-50-years-of-eagle-experience-has-shaped-the-advanced-f-15 [V, sponsored content]
- [R]: F-15S downgraded export; F-15C MSIP; F-15J license production; Flight III margin limits; conformal fuel tanks on the F-15E; US third-party transfer consent.

## 9. Ledger, POAM and change log (committed with this doc)

- Ledger rows P-05-R3–R7, status proposed. P-05-R2 and companions P-06-R5, P-09-R2, P-11-R2 are added as proposed rows, since they weren't in the ledger.
- POAM #300 (WS-05 owner applies P-05-R2 and P-05-R3–R7 as v0.7; P-05-R2's own #290–292 collided with WS-04 rows and are replaced by #300–301) and #301 (M2(b): B10 and B11).
- Tiering: RND-130–136 Core. WS-05 count +7 on top of P-05-R2's +17.

## 10. Open questions for WS-05

1. **χ_min and the √χ schedule.** Defaults are placeholders; B11 tunes them against V7/V8 bands.
2. **Sibling list.** The Core `derivable_to` pairs above are a first cut; add or cut by Core hulls in §6.3.
3. **Buyer veto on adoption.** Core lets the seller adopt a buyer-funded variant freely. If that reads wrong in play, a Full `exclusivity_months` field is the fix.
