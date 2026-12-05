# WS-11 Full annex — Force Design, Manpower, Basing, Munitions & Strategic Forces
Owner: WS-11 · Main spec: `docs/specs/WS-11-force-design.md` v0.6 · Last updated: 2026-12-04

Full behavior and reference text (ConOps P-11, D-14). Every requirement row, the interfaces (§3) and the Core model stay in the main spec; this file holds the text a post-M8 session ports, the full preset list, the M2(e) tuning detail and the design history. Excluded from the Project sync. Tags as in the main spec.

## A. Training programs (FRC-024; main §4.5.10)

Core runs one program per class, `standard` (main §4.5.10). The `SetTrainingProgram` order, `ClassStock.program` and the per-cohort program are Core shapes; Core rejects a program other than `standard` as locked.

Each class has programs (content, in `classes.ron`); the player or AI picks one per class with `SetTrainingProgram`. A program applies multipliers to the class's base channel values [D]:

| Program | Lag | Yield | Cost per trainee | Graduate x₀ | Notes |
|---|---|---|---|---|---|
| `accelerated` | × 0.5 (round up, ≥ 1 month) | × 1.0 | × 0.7 | 0.0 | Wartime surge; graduates join less qualified |
| `standard` | × 1.0 | × 1.0 | × 1.0 | 0.15 | Default |
| `rigorous` | × 1.5 | × 0.8 | × 1.6 | 0.35 | Longer, more selective; starts units more experienced |

- Graduates enter `unassigned` at x₀ and join units by count-weighted dilution (§4.5.9), so the program shows up directly in unit q(x). Because units then converge toward x_train over about 24 months, a program's advantage is largest in the first years of a unit and in a fast-expanding force.
- Programs interact with school capacity (§B): seats are occupied for the whole lag, so throughput per seat ∝ 1/lag. Accelerated training doubles throughput; rigorous training cuts it by a third and lowers yield on top.
- Programs can carry `requires` (e.g., `rigorous` for aircrew needs a simulator tech [D]). Doctrine lag multipliers (§D) compose multiplicatively with the program's.
- Fixtures [V: computed]: `nuclear` rigorous → lag 36, yield 0.52, x₀ 0.35; `aircrew` accelerated → lag 12, yield 0.5, x₀ 0; `general` accelerated under a mass-army doctrine (×0.75) → lag ceil(4 × 0.5 × 0.75) = 2.
- The surge lesson this is meant to teach: in a long war, the army is limited by how fast officers and NCOs can be trained, not soldiers [V: RUSI argues that soldiers can be trained quickly in war, but without officers and NCOs their usefulness is limited ([RUSI commentary](https://rusi.org/explore-our-research/publications/commentary/cgs-right-uk-must-urgently-rebuild-its-capacity-expand))].

## B. Schools (FRC-025; main §4.10.1)

`School` is a base kind (subtypes in content: recruit depot, technical school, flight school, nuclear school, SOF school, academy, staff college). Capacity: trainee seats for its classes per level 1–5: depot 2k, 6k, 15k, 40k, 100k; specialist schools 0.1× those [D]. Intake cap per class: Σ pipeline_c ≤ Σ seats of the schools serving c; a class with no school can't train, and the shortfall is reported (`frc.intake_capped`, main §3.10). War Footing gates its SOF companies behind their own training facility [V: [War Footing Dev Blog #5](https://sdg-website.pages.dev/dev-blog/05-unit-templates.html)]; Orchestra generalizes that to every class. Core: no school content, so the cap never binds.

## C. Accession policy (FRC-027; main §4.5.2)

Core uses the national pool of main §4.5.2 with WS-04's conscription law, term, draft band and women's status, a fixed volunteer band 18–24 and the content channel shares. The levers below are Full; `SetAccessionPolicy` and `accession.ron` keep their shapes, and Core rejects the order (`Locked`).

Every intake is decided by national policy and doctrine. None of it is hard-coded:

| Lever | Owner | Default [D] | Bounds |
|---|---|---|---|
| Conscription regime, term, draft age band | WS-04 law (P-04h) | none / 24 months / 18–20 | term 6–36; band within 17–27 |
| Sex eligibility per class | WS-04 women's-status law vs. class `female_min_status` | §4.5.2 | — |
| Enlistment age band (volunteers) | WS-11 policy | 17–35 | min 16–18, max 25–45 |
| Education minimum per channel | class content; WS-11 policy may raise, never lower below content `floor` | enlisted: none; technical, nuclear: secondary; OCS: tertiary; academy: secondary | {none, secondary, tertiary} |
| Aptitude share per class | content | general 1.0, technical 0.6, aircrew 0.15, nuclear 0.2, officer 0.5 [D] | — |
| Officer channel mix | WS-11 policy | academy 0.3, OCS 0.7, field commission 0 | shares sum to 1; field commission needs `doctrine.*.field_commission` or `Mobilize { General }` |

Eligible pool for class c and channel k = Σ_bands(policy age band) pop(sex, band) × elig_c(sex) × fit × attain(education_min_k; sex, band) × aptitude_c, where `attain` comes from WS-03 (P-03o; secondary ⊇ tertiary). Volunteer supply (§4.5.4) is computed per class over that class's eligible pool, so a polity with few university graduates can't commission many officers through OCS. It must run an academy (48-month lag) or commission from the ranks. Field commission is a transfer channel from general/technical with tenure ≥ 36 months, lag 3 and x₀ 0.25 [D], so a wartime army can grow officers from its NCO-age soldiers.

## D. Doctrine personnel modifiers (FRC-028; main §4.2.4)

A doctrine may carry **personnel modifiers**: per-class lag multipliers on every program, a change to the training ceiling (x_train max, main §4.5.9), and a default program per class. Two examples [D]. A mass-army doctrine sets general lag ×0.75 and x_train max 0.3, and makes `accelerated` the default for general. A professional doctrine sets general and technical lag ×1.25 and x_train max 0.5. A doctrine's lag multiplier applies to new intake only and composes multiplicatively with the program's. Core doctrines carry no personnel modifiers.

## E. Sales (FRC-029; main §4.4.3)

`SellUnit` hands the unit to the WS-05 market at WS-05's price; while listed it is Mothballed; when sold it is removed (`UnitRemoved` event) and the buyer gets a delivery of that design with the unit's age (`age_months`, P-05c, P-11-T1(c)). `SellEquipment` lists depot stock the same way. WS-05's side is Full (RND-096), so Core rejects both orders (`Locked`).

## F. Shipyard capacity and second-hand age (main §3.6, §4.10.1)

A ship line's rate is limited by its Shipyard's concurrent tonnage (`site_capacity(world, base)`; WS-05 RND-072, Full on both sides, P-11-T1(e)). Second-hand deliveries carry `age_months` (WS-05 v0.5), which sets the O&S age of the delivered equipment (main §4.6.1). Core: `site_capacity` returns +∞ and every delivery has age 0.

## G. Full preset templates (main §6.4)

The main spec's §6.4 lists the Core tranche. This is the complete tranche 1 list.


Eras: **E1** 1955–69 · **E2** 1970–89 · **E3** 1990–2014 · **E4** 2015–39 · **E5** 2040–60. A cell is a template version; "—" means not available. Versions unlock by the listed techs or doctrines, not by date (§4.2.1). Real-world analogues are inspiration only [R]. The "Classes" column lists the critical classes beyond `technical` and `officer_junior`, which most templates carry.

| Service | Template line | E1 | E2 | E3 | E4 | E5 | Unlock drivers (examples) | Classes |
|---|---|---|---|---|---|---|---|---|
| Army | Infantry brigade (leg/motorized) | v1 | v2 (APCs, organic ATGM) | v3 (night vision kit) | v4 (organic UAV company) | v5 (loitering munitions) | kit lines, autonomy | — |
| Army | Mechanized brigade | v1 (APC) | v2 (IFV) | v3 | v4 (APS) | — | IFV hull, active protection | — |
| Army | Armored brigade/BCT | v1 | v2 (+aviation flight) | v3 (combined-arms battalions) | v4 | v5 (manned-unmanned teams) | rotorcraft g2, `doctrine.army.combined_arms`, autonomy | aircrew (v2+) |
| Army | Airborne / air-assault brigade | v1 (para) | v2 (air assault, helicopters) | v3 | v4 | — | rotorcraft g2 | aircrew (v2+) |
| Army | Medium (wheeled) brigade | — | — | v1 | v2 | — | wheeled vehicle line | — |
| Army | Mountain / light brigade | v1 | — | v2 | — | — | | — |
| Army | Garrison brigade (light equipment, readiness cap 0.6, cheap upkeep; War Footing's garrison battalion as inspiration [V: Dev Blog #5]) | v1 | v2 | — | — | — | | — |
| Army | Artillery brigade | v1 (tube) | v2 (SP, MLRS) | v3 (guided rockets) | v4 | — | SPA hull, guidance | — |
| Army | Air-defense brigade (battery brigade, T-4) | v1 (guns, SAM) | v2 | v3 (ABM-capable) | v4 (DEW point layer) | — | SAM, phased array, DEW | — |
| Army | Missile brigade (SRBM/GLCM, TEL) | v1 | v2 | v3 (HGV) | v4 | — | rocketry, HGV | — |
| Army | Strategic missile brigade (silo / mobile) | v1 (silo) | v2 (mobile) | v3 (MIRV) | — | — | ICBM hull, MIRV | nuclear |
| Army | Army aviation squadron (rotary: attack, utility, scout) | v1 (utility, scout) | v2 (+attack) | v3 | v4 (+UAV) | — | rotary hulls (WS-05 P-11b) | aircrew |
| SOF | Recon company | v1 | v2 | v3 | v4 (UAV) | — | | sof |
| SOF | Direct-action company | v1 | v2 | v3 | v4 | — | | sof |
| Navy | Surface combatant (patrol … cruiser) | v1 | v2 (+helicopter flight) | v3 (VLS) | v4 (unmanned escorts) | — | rotary, VLS line | aircrew (flight) |
| Navy | Carrier (with air capacity) | v1 | v2 | v3 | v4 | — | carrier hull | nuclear (nuclear hulls) |
| Navy | Amphibious ship (troop capacity) | v1 | v2 (+helicopters) | v3 | — | — | | aircrew (v2+) |
| Navy | Submarine (SSK/SSN/SSGN) | v1 | v2 | v3 | v4 (UUV bay) | — | naval reactor, quieting | nuclear (SSN/SSGN) |
| Navy | SSBN (strategic; 2 crews) | v1 | v2 | v3 | — | — | SLBM, MIRV | nuclear |
| Navy | Auxiliary (replenishment, mine warfare) | v1 | v2 | — | — | — | | — |
| Navy | Marine brigade | v1 | v2 | v3 | v4 | — | amphibious vehicles | — |
| Air | Fighter squadron | v1 | v2 | v3 | v4 (LO) | v5 | airframe gens, LO | aircrew |
| Air | Strike squadron | v1 | v2 | v3 (PGM) | v4 | — | guidance | aircrew |
| Air | Bomber squadron (strategic) | v1 | v2 | v3 | — | — | | aircrew, nuclear (strategic role) |
| Air | AEW&C / recon / MPA squadron | v1 (recon, MPA) | v2 (+AEW) | v3 | v4 | — | radar, sonar | aircrew |
| Air | Transport / tanker squadron | v1 | v2 | v3 | — | — | | aircrew |
| Air | UAV squadron | — | — | v1 | v2 | v3 (autonomous) | autonomy | aircrew |
| Space | Constellation (comsat, ISR, nav, early warning) | v1 (ISR, comsat; late E1) | v2 (+early warning, nav) | v3 | v4 (proliferated LEO) | v5 | satellite bus, launch | — |
| Space | Space combat group (ASAT, co-orbital) | — | v1 | v2 | v3 | v4 | ASAT, docking | — |
| Internal security | Gendarmerie / border guard / militia brigade | v1 ×3 | v2 ×3 | — | — | — | | — |

Count: 31 template lines and 80 versions. Content also includes ≈ 40 elements: tank, mech infantry, motorized infantry, light infantry, para, air-assault, mountain, recon, engineer, SP artillery, towed artillery, MLRS, gun AD, SAM, ABM, TEL, silo group, HQ, support, signals, EW, aviation flights ×3, UAV, SOF ×2, gendarmerie, border guard, militia, marine, naval flights ×2, aircrew and maintenance blocks, a constellation block and an ASAT block. Plus 7 classes and 12 doctrines [D]: army attrition, combined arms, networked maneuver and distributed; navy sea control, sea denial and distributed lethality; air "air superiority first", strike-centric and integrated; space support and contested. Authoring is ≈ 170 entries, sized for one content session.

Full tranche lines need the Full WS-05 hulls (air-defense vehicle, TEL, APC, amphibious, replenishment, mine warfare, UAV, maritime patrol, ASAT and the rest of WS-05 annex §J).

## H. Options and trade-offs (design history, v0.1–v0.4)


**D1 — Template structure.**
(a) Flat HOI4-style: a brigade is a list of battalion types. Simple, but "design from company level" fails, and the battalion is the only lever.
(b) **Tree of element types and sub-templates, roles at the leaves.** Company-level building blocks, battalion and regiment sub-templates, brigade root. Matches ConOps §6.1, and legibility is kept by rolling up by role rather than by tree node. War Footing itself treats battalions as the primary unit of maneuver, with brigades for larger commitments and companies recently added for finer options [V: [War Footing Dev Blog #2](https://sdg-website.pages.dev/dev-blog/02-how-war-footing-plays.html)]; Orchestra tracks the brigade and designs from the company.
(c) Equipment-level free composition (each vehicle placed by the player). Maximum freedom; thousands of decisions; R-6 fails.
→ (b). A tank company is "14 of role `hull.ground.mbt` + 56 technical + 4 junior officers"; a battalion is "3 tank companies + 1 HQ company". The tree defines authorized counts; after flattening, the unit holds one fill per role (≈ 6–10 per brigade) and one per class (≤ 7), so the state and the breakdown stay small.

**D1b — What a slot references.** A slot names a **role** (a WS-05 hull class, e.g. `hull.ground.mbt`, or a kit class), not a design. The concrete design is chosen per unit at raise or refit. This matches HOI4's equipment-variant split [R], keeps templates valid across decades, and makes "refit" mean "change the design in a role".

**D1c — Rollup operators.** One general expression language was rejected: illegible and untestable. Five operators cover every field in salvo §8 and Lanchester §7 (table in §4.3). Each produces a `Breakdown` with one term per role, plus doctrine and template-rule terms, so every aggregate answers "why" in ≤ 12 terms.

**D3 — Offense and defense as scalars or structures.** The salvo kernel needs per-munition-class mounts and ordered defensive layers (salvo §8.2–8.3, T-2); the Lanchester step needs offense by weapon class and composition by target class (Lanchester §5). Scalars would force WS-07 to re-derive them. → The structured view is the contract; the scalars are labeled summaries (§4.3.3).

**D4 — Manpower granularity.**
(a) One scalar per polity. Can't express pilots versus riflemen, or conscript terms.
(b) Three fixed classes (v0.1). Can't represent nuclear operators, submariners, SOF or officers: they share aircrew's lag but can't substitute for it, and they differ in yield, source and conscript eligibility.
(c) **Classes as content rows (v0.2).** Code is identical for every service and era; only content grows. Officers, SOF and nuclear specialties are rows, not mechanisms.
(d) Cohort-tracked personnel per unit. Heavy, and WS-03 already tracks cohorts.
→ (c). Class count stays ≤ 10 in presets so manning stays legible (R-6). Submariners need no class of their own: a submarine's non-nuclear crew is technical and general; its reactor department is nuclear.

**D4b — Manning rule.** (a) Weighted average of class fills: a ship 100% manned in general and 40% in nuclear would read 70% manned, which is wrong. (b) Exact minimum (Leontief): correct, but knife-edged. (c) **Softmin, the weighted power mean M_p with p = −20 [D], over critical classes plus the average of non-critical classes.** That ship reads 0.414 manned [V: computed]. M_p is homogeneous of degree 1, so proportional losses keep s exact (FRC-060).

**D5 — `military_power` (v0.2).** A combat-model score depends on the opponent, because salvo matchups are pairwise and can be non-transitive. That argues for narrowing what the scalar does, not for an unbounded product. The v0.1 product (value × s × readiness × supply × experience) had unit elasticity of substitution: doubled supply offset halved readiness, and surplus supply kept adding power. → **Gates in [0, 1] multiply** (all must hold); only q > 1, and it is bounded. The index is used to rank and budget. Combat uses its own parameter hooks, and "who wins" uses a calibrated logistic in log-index (§4.13). Elo was considered and rejected: it is transitive only, and compositions have no persistent identity to rate.

**D6 — Equipment storage (OQ-F2, accepted).** National equipment depot; munitions stored per base, because the salvo note needs base stock for aircraft sorties (§7.2).

**D7 — Warheads (OQ-F4, accepted).** A WS-11 production abstraction at a `NuclearComplex` base, gated by WS-05 weapon techs and costed with WS-08b's fissile index (P-05b). Delivery systems (missiles, SSBNs, bombers) remain WS-05 designs.

## I. Change history (v0.2–v0.5)

**v0.5 changes (owner revision, 2026-12-01; `prompts/WS-11.md`, decisions D-1, D-8, D-13, D-14, D-17, D-18(e)).** Earlier notes follow; the §2 options are in §H.
- **Tiering.** Tier column; Core rows SHALL, Full rows SHOULD. Full: training programs (FRC-024), schools (FRC-025), accession policy by age, education and aptitude with the officer channel mix (FRC-027), doctrine personnel modifiers (FRC-028), and unit and equipment sales (new FRC-029, split from FRC-023 because WS-05's sale side is Full, RND-096). Core keeps one training program per class (`standard`) and the national pool (§4.5.2). **FRC-039 is merged into FRC-018** (both defined softmin manning); its ID is retired.
- **Rules of engagement (P-11-R1, accepted with changes).** `Roe` (two optional thresholds: evade below a forecast p_win, withdraw below a strength) is stored on groups and as per-service posture defaults from doctrine, never on a unit (D-18(e)); new order `SetRoe`; the resolved value reaches WS-07 in `UnitCombatView.roe` (§3.2, §3.5, §4.7.4). New FRC-073.
- **Absorption, intel truth and the AI rule (P-11-D1, accepted).** Absorbed polities' forces become captures (§4.8.4); pure `force_intel_truth`; clauses through `dip::has_clause`; no rejection on obligation grounds; WS-11 hosts `force::ai_orders` (§4.15). New FRC-066, FRC-092, FRC-111.
- **Notifications (P-02-R4).** `frc.*` kinds, including deliveries as commissioned and formed units and readiness, manning, supply and basing warnings (§3.10). New FRC-143.
- **Core content tranche (ConOps OQ-8, P-11-T1(b)).** 18 template lines and 22 versions on WS-05's 26 Core hulls; the full list moves to annex §G (§6.4).
- **Other inbound:** P-11-T1 (ground firepower per weapon class, `crew_by_class`, `Procure.site`; age and yard limit Full), P-11-G1 (`SetConscriptionTerms`, `WomensStatus`), P-11-A1 (wartime bench, FRC-141), P-11-S1 (WS-08c citation), P-11-W1 (`frontage` optional, P-08e accepted), P-11e (staying power already in the view; hazards Full on WS-08b's side). Outbound: P-02-F1, P-07-F3, P-CON-F3 (§8).


**v0.4 changes (2026-11-29, for approval, POAM #50, #66).**
- **WS-07 closed WS-11's outbound proposals.** P-07b, P-07-F1 and P-07-F2 are accepted in WS-07 §3.7; the §3.5 contract now points to WS-07 §3.2–3.6 rather than restating it.
- **P-11-C1 applied.** `Posture::Strike { target: Cell }`; the combat view gains `op_cell`, `entered_from` and `mass_t`; `group` is the lowest tactical group; new pure `combat_view_as_seen`; `base_view.layers` hold intrinsic defenses only (none in the MVP).
- **P-11-C2 applied.** Records are applied in record order with s ← s − ds and an `s_before` check; `withdraw_to` is applied; `dv_spent` stays WS-08's (§4.8.1).
- **P-11-C3 applied.** `controller(region)` comes from WS-07's `control` block. Passability, supply sources and base access use controlled regions. Captures happen at bases on a control flip, and Mothballed or Refit units homed there are captured with them (§4.7.2, §4.9, §4.10.4).
- **P-11-C4, C5 and C6 applied** (POAM #66): k is fitted to logit(p_win) by least squares (§4.13.3); force-only promotion and demotion for macro polities in contact (§4.12.1); `Base.subcell` and the `aew` view flag.
- **Munitions in storage** are lost only through base damage and unit destruction, per WS-07 v1.0.1 (§4.8.2). `target_class` is the WS-05 v0.4.2 `TargetClassIdx`.
- **Open questions:** every one is closed or explicitly deferred (§9). Every §8 proposal names its owner. §7.1 lists the parameters M2(e) must tune.
- **New requirements:** FRC-007 (as-seen view), FRC-054 (base munition loss), FRC-065 (record order and withdrawal), FRC-125 (force-only promotion). FRC-017, 053, 060, 061, 070 and 080 are revised.

**v0.3 changes (Sean, 2026-11-28).**
- **Training programs per class.** Accelerated, standard and rigorous programs trade pipeline length against yield, cost and graduates' starting experience x₀ (§4.5.10). Doctrines can also change lags and training ceilings (§4.2.4).
- **Schools.** A new base kind, `School`, caps how many trainees each class can have in the pipeline. War Footing gates its SOF companies behind their own training facility [V: [War Footing Dev Blog #5](https://sdg-website.pages.dev/dev-blog/05-unit-templates.html)]; Orchestra generalizes that to every class (§4.10.1).
- **Deployed units don't train or recover.** War Footing's deployed units can dig in but can't train or recover [V: [Dev Blog #2](https://sdg-website.pages.dev/dev-blog/02-how-war-footing-plays.html)]. Here, units away from home in active postures get no training gain and no readiness recovery (§4.5.9).
- **Accession is national policy.** Enlistment, conscription and commissioning are set by policy: age bands, sex eligibility (WS-04 law), the education minimum per channel (from a WS-03 attainment input, P-03o), an aptitude share, and the officer channel mix (academy, OCS or field commission). See §4.5.2 and the `SetAccessionPolicy` order.
- **New requirements:** FRC-024–028.

**v0.2 changes (Sean's review, 2026-11-28).**
- **OQ-F1 revised:** `military_power` is now a bounded, opponent-independent **potential index**, I = V·s·r·σ(y)·q(x). Its gates lie in [0, 1], and q is bounded to [0.8, 1.5]. It is published per domain. Combat resolution never uses it: readiness, supply and experience enter the salvo and Lanchester kernels at parameter level (§4.13, P-07-F1). An offline-calibrated logistic `matchup_odds` replaces any Elo idea. Source: Project proposal `claude/P-xx_ws11_force_potential_index.md`.
- **Manpower:** personnel classes are now content rows, not an enum. Seven MVP rows: general, technical, aircrew, nuclear operator, SOF, officer junior, officer senior. Each row has its own lag, yield, separation, source (civilian or a transfer from another class), conscript eligibility and a reversible-idle flag. Unit manning follows a limiting-factor rule (softmin over critical classes), and strength becomes s = min(equipment fill, manning) (§4.5). Source: Project proposal `claude/P-xx_ws11_manpower_specialty_classes.md`. The verified lag and yield values are retagged [V].
- **Ground combat:** the Lanchester note's P-11-L1 is accepted. `GroundStats` becomes weapon-class offense `o[w]`, target-class composition `c[t]` (sums to 1), `mobility` and `frontage`. `protection` folds into staying power and posture (§3.5, §4.3).
- **Experience** is now a bounded skill level x ∈ [0, 1] with q(x) = 0.8 + 0.7x. **Supply** is now a sufficiency ratio y ∈ [0, 2] that can exceed need; it gives no index bonus above need and at most a 5% fire bonus in combat.
- **Open questions:** OQ-F2–F7 are closed at their defaults. The ConOps edits P-CON-F1/F2 are accepted and wait for the ConOps owner. The new requirements are FRC-019, FRC-037–039, FRC-123 and FRC-124; FRC-018, 022, 030–036, 044, 080 and 120–122 are revised.

## J. M2(e) verification and tuning (main §7)

Section references are to the main spec.

- **M2(e) forces prototype** (P-9, before M6; Python, `prototypes/forces/`, ≈ 20 h [D]):
  1. Rollup of every §6.4 preset against hand tables, including `GroundStats` (FRC-019).
  2. A 1955–2060 batch (N = 200) for one high-fidelity polity with WS-03/04 stubs: personnel within the pool; per-class stocks conserved; specialist shortfalls appearing when intake is cut (nuclear and aircrew recover only after their lags); readiness bounded; no negative stocks; O&S at 30–50% of defense spending [R band]; a volunteer force sustaining 1–2% of population under 3% of GDP [R].
  3. Supply and ISR fixtures.
  4. The deterrence fixture, and the sensitivity of C to W_j and σ_leg.
  5. Calibration of `matchup_k` per domain pair against WS-07's `forecast` (§4.13.3, P-11-C4), with residual diagnostics. Until M2(f) delivers the forecast, a stand-in built from WS-07 §4.9's equations.
  6. A Falklands-scale salvo check of k = 0.1 with WS-07's prototype (salvo G-11).
  7. Softmin sharpness: sensitivity of unit manning to p ∈ {−8, −20, −∞}.
  8. (Full, post-M8; annex §A–§B) Training programs and schools: a mobilization surge under accelerated vs. standard vs. rigorous programs, with fixed school seats (officer and NCO-class bottleneck; unit q(x) over time).
  9. Force-only promotion round trip and the reduced-form hand-off (FRC-125), plus the R6b record fixtures (FRC-065) against WS-07 §3.4 example records.

### J.1 Parameters M2(e) must tune

Every value below is [D] or [R] in §4. M2(e) tunes them against the stated targets and writes the results back into §4 before the Rust port (P-9). Scenarios refer to `prototypes/forces/PLAN.md`.

| Group | Parameters (current value) | § | Target or check | Scenario |
|---|---|---|---|---|
| Manning | softmin p (−20); class criticality defaults (all but general) | §4.3.5 | manning legible (≤ 0.05 above exact min for 1 short class); p ∈ {−8, −20, −∞} sensitivity | F1, F3 |
| Classes | yields, separations and [R] lags (§4.5.1 table); fit 0.7; aptitude shares | §4.5.1–4.5.2 | steady-state class mix matches template demand; officer share 8–15% [R] | F2, F3 |
| Programs, schools (Full) | multipliers, x₀, seats (annex §A–§B) | annex | surge ordering; seats ≈ 1.2× steady intake | F4 |
| Transfers | monthly draw cap (2% of eligible); tenure minimums (24, 96 months) | §4.5.4 | SOF and senior-officer stocks stable at template demand | F2 |
| Volunteers | b_vol (0.0008/month), η_p (1.0), η_u (0.3), war factors (1.5, 0.8), overshoot cap (1.05) | §4.5.4 | volunteer force of 1–2% of population at ≤ 3% of GDP [R] | F2, F5 |
| Conscription | selective share (0.25), universal share (0.9), term (24) | §4.5.4 | conscript force 2–4% of population; reserve pool ≈ 5–8 cohorts [R] | F5 |
| Pay | pay multiples per class; conscript 0.25; trainee 0.5; reservist 0.1 | §4.5.7 | personnel ≈ 30–45% of defense spending in volunteer forces [R] | F2, F5 |
| Status | lags, readiness caps, kept shares, k_status (§4.5.5, §4.6.1) | §4.5.5 | reserve brigades combat-usable within 1–3 months of call-up [R] | F4 |
| Readiness | τ_up (6), τ_down (4), supply cap y/0.5 | §4.5.9 | a 40% O&S cut halves readiness within ~12 months [D target] | F6 |
| Experience | x_max (0.4), rate (1/24), combat gain (0.05), conscript penalty (0.25), reservist x (0.1) | §4.5.9 | x ∈ [0, 1] always; veteran units reach q ≈ 1.3 after 12 engaged months | F4, F6 |
| Replacement | absorption 25% of auth per tick | §4.5.3 | brigade rebuild from 0.5 to 0.9 s in 2–3 months with stock | F4 |
| O&S | tempo factors (1.0–1.6) | §4.6.1 | O&S 30–50% of defense spending [R band] | F2, F6 |
| Supply | c_kind (100/40/60/200); source capacities (50 × level; 0.5 per region); decay km (1,500); τ (2); interdiction scale (10, cap 0.9) | §4.9 | an operational front 600–1,000 km from depots supports 0.5 < y < 1 [D target] | F7 |
| Movement | land reach (600 km), sea utilization (0.6) | §4.7.2 | strategic redeployment across a continent in 2–4 months [R] | F7 |
| Basing | capacity per level; repair (0.05/month); rehoming rule | §4.10 | — (fixtures) | F2, F6 |
| Ground | w_inf (0.002 standard hits per soldier) | §4.3.2 | infantry share of brigade staying power 10–30% [D target]; with M2(f) Lanchester fixtures | F1, F8 |
| ISR | σ₀ (1.0); coverage weights | §4.14 | belief error halves with ≈ 3 ISR assets on a target [D target] | fixture |
| Deterrence | σ_leg, W_j scale (100), a by posture | §4.11.2 | sensitivity report only | once |
| Macro | δ_d, proc_share (0.3), e_d τ (6), q₀ | §4.12 | macro I_d tracks a high-fidelity twin within ×1.5 over 50 years | F8 |
| Index | k per domain pair (default 2) | §4.13.2 | fitted to forecast p_win; residual diagnostics | F8 |
| Force promotion | funding split, replacement rule, P_pending | §4.12.1 | round trip conserves I_d (FRC-125) | F9 |
