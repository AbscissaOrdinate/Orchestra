# WS-04 Full annex — Governance & Factions
Owner: WS-04 · Main spec: `docs/specs/WS-04-governance.md` v0.8 · Last updated: 2026-12-05

Full behavior and reference text (ConOps P-11, D-14). Every requirement row, the interfaces (§3) and the Core model stay in the main spec; this file holds Full behavior a post-M8 session ports (or an MVP session, where marked MVP-eligible) and the change history. Excluded from the Project sync. Tags as in the main spec: [V] verified, [R] recalled, [D] design choice.

## A. Auto-labels (v0.8, P-04-R5; Full, MVP-eligible; GOV-029)

A pure display function `gov::labels(&GovSummary) -> Labels`; it writes nothing back to the simulation and draws nothing.
- **Content** `content/core/gov/labels.ron`: `[Label { id, name, ideal: [f64; n_axes] }]`, 8–10 prototypes (Conservative, Social-democratic, Liberal, Developmental, Technocratic, Militarist, Populist, Agrarian, Theocratic [D]).
- **Rule.** For the coalition C and for each opposition bloc (main §4.14), take the clout-weighted mean ideal (current policy p_a on axes no member holds salient) and pick the nearest prototype by the salience-weighted distance of main §4.14 (ties: content order).
- **Size word** for C: `minimal winning` (removing any member drops σ_C below θ), `grand` (σ_C ≥ θ + 0.2 and not minimal), `minority` (σ_C < θ); for an opposition bloc union that reaches θ without a formable government: `negative majority` (main §4.14).
- **Promotion to Core.** If Sean wants labels in the MVP, GOV-029 becomes Core with no change to its acceptance; the Government desk (WS-09) then shows the label beside each bloc.

## B. Environment and Sovereignty axes (v0.8, P-04-R6; Full content)

Two axes added to `axes.ron` as Full content: **Environment** (extractive / conservationist) and **Sovereignty** (integrationist / sovereigntist). The axis count is already content (GOV-020), so no code changes. Core content keeps eight axes.
- Each needs instrument rows and a channel (GOV-021) before it moves: Environment once an environment model exists (WS-03/WS-08c; OQ-G8 reopens then), Sovereignty once WS-06 has sovereignty instruments (treaty pooling, conditionality acceptance). Until then p_a = tanh(0) = 0 and a faction salient on it pays a constant ideology term, which the content default ideal should set to zero.
- Factions that would hold them salient [D]: Landowners and Industrialists (Environment −), Professionals and Technocrats (Environment +); Traditionalists, Military and Dependents (Sovereignty +), Financiers and Industrialists (Sovereignty −). These give the right-populist asymmetry the economic-only blocs cannot produce (main §7.2 S13 known limits), together with OQ-G13 after the MVP.

## C. Hardliner and softliner sub-blocs (v0.8, P-04-R9 item 7; Full; GOV-107)

In a non-electoral regime (succession not `Elected`), when Q_C < 0.35 the coalition splits for display and reform scoring into two sub-blocs by the sign of each member's Government-axis ideal relative to the coalition's clout-weighted mean (ties: content ID to the hardliners). **Softliners** (the more accountable side) add +0.1·u_s to ΔU^ref for any reform that raises the Government axis or adds an `extrication_constitution` exit, and their share of coalition clout σ_soft/σ_C adds +1.0·σ_soft/σ_C to the extrication logit ℓ_ext (main §4.6) [D]. **Hardliners** gain +0.5 in their coup logit while the split holds. The split re-merges at Q_C ≥ 0.40 (hysteresis). Reference: O'Donnell and Schmitter's hardliner–softliner split as the opening of transitions [R]. Strategic obstruction (an opposition bloc holding a veto institution blocks budgets near elections to hurt the incumbent) is also Full and unspecified.

## D. Change history (v0.2–v0.6)

**v0.6 changes (owner revision, WS-01 reform D-1–D-18; Sean's #110 and #85 decisions, 2026-12-01):**
- **Tiering (P-11, D-1).** Every row has a Tier and SHALL/SHOULD wording. Core 83 · Full 2: GOV-078 (the gradualism batch; the convex shift itself stays Core in GOV-073) and new GOV-017 (faction display fields). **GOV-063 merged into GOV-076** (both: more vetoes, fewer changes); ID retired. No annex: the two Full rows have no behavior text worth moving.
- **Proxy and patron support (P-04-R1 with WS-06 P-04-D6; P-04-D1).** `rebel_support` raises the revolution logit, unrest and revolution success; `patron_support` adds the patron's coercion to the loyal side (§4.6, new GOV-047). A pure `revolution_odds` serves the WS-06 AI (new GOV-083). OQ-G12 closed.
- **Decolonization (P-04-R1, P-04-W1, D-5, D-15).** `colonial_administration` and `IndependenceDeclared` cover all 16 colonial administrations, the 8 latent ones included. Independence constitutions for the latent 8 (§6.1b); a `confederal` overlay beside `federal` (§6.1a) for grouped polities.
- **WS-06 contracts (P-04-D2–D5).** Regime change by `Impose`/`Restore` as forced reforms with a `prior` snapshot (GOV-048); annexation unrest (GOV-049); `gov::ai_orders` (§3.6, GOV-082); `DeclareWar`/`JoinWar` gated through a new `war` veto scope; back-down, territory-loss and lost-war legitimacy; `elected_executive` in `GovSummary` (GOV-068, GOV-069). OQ-G13 closed.
- **WS-11 contracts (P-04f–h).** Gates for `Mobilize { General }`, `NuclearTest`, `NuclearRelease` (new `BlockReason::LawForbids`); service factions' line interest reads `service_spend`; conscription term and draft band (new order `SetConscriptionTerms`) and an ordered women's-status enum (GOV-084).
- **Notifications (P-02-R4, SYS-012).** §3.7 maps every warning band (unrest, legitimacy, coup and revolution risk, minority, budget block) and every election, coup, revolution, extrication and independence to a `gov.*` kind (new GOV-099).
- **#110 (Sean, 2026-12-01: accept G-30–G-34; OQ-G14 option (a)).** S2 batch sized by power, 800 runs per regime (G-30, §7.2); GOV-013 reworded to top-bin composition (G-32); G-24 closed and the inflation-incidence channel is a requirement (G-33, new GOV-037; WS-03 note P-03-G3, accepted in WS-03 v0.8); the shortage index gets its own material term (WS-03 P-04-E1, new GOV-038); G-14 retune deferred to M2(a) freeze (G-31, POAM #112). OQ-G14 closed (a): slow inequality bites only through crises; OQ-G10 closed with it.
- **Batch N in polity-runs (P-10-R1, D-9).** §7.2 batch table: CI smoke vs. nightly, N in polity-runs, runtime.
- **Text-only:** P-04-A1 (WS-04 makes no worldgen draws; tag `"gov"` if it ever does, §4.13), P-04-S1 (resource references read WS-08c), P-04a marked applied (v0.5). P-04-U1 accepted as Full GOV-017.

**v0.5 changes (M2(c) write-back and Sean's review of the findings, 2026-11-28):**
- **Tuned values (G-0–G-25, all approved).** Theocracy clergy weight .20 (G-0). Private goods saturate (G-1). Coalition-based mixes use the previous tick's c⁻ (G-3). Legislature seats are frozen between elections (G-4). Drift is opposition-only (G-5) and capped at ±0.5 from the content default (G-11). Successful plotters and revolutionaries get a honeymoon (G-6). New per-preset `early_elections` flag (G-7). Internal-security coercion is set by law (G-8). Λ_join applies to every formation path (G-9). Purged factions can't plot (G-10). The approval scale is 0.15 (G-12). Coup and revolution constants are retuned (G-14). The selectorate claim and GOV-035 are revised (G-15). Reform clout uses ε (G-17). Macro intercepts are fitted per preset (G-18). Veto tolerance is 0.005 (G-19). GOV-076 is reworded (G-20). There's a caretaker executive (G-23). G-24 is held (POAM #84).
- **G-13 (junta durations).** Juntas now leave by negotiated extrication, a hazard that rises with regime age, poor performance and low legitimacy (§4.6). The §7.2 duration band is restated as the **median** spell of the start regime. The junta median is 9.4–10.4 years over three seeds, inside 5–15. A coup-logit fatigue term was also tested and isn't adopted (G-26).
- **G-16 (reform, checked against Taiwan).** There are three additions to reform support (§4.9): an expected-executive term (do the incumbents expect to win under the new rules?), a survival term (reform to lower the risk of irregular removal) and party discipline. Transition risk is now **convex** in D: ln(1 + (D/0.7)²). A consolidation window follows, during which a successful coup restores the old rules (counterswing). Gradual change is therefore safer than rapid change (G-27).
- **Federalism and the DATE review (§6.1a, §6.1b).** A tenth institution, `regions`, with a `Territorial` control rule, plus a **federal overlay** that applies to any preset, rather than separate federal archetypes. There's a new `semi_presidential` preset. Seven DATE polities get per-polity start overrides (G-28).
- **WS-05 P-04a.** `gate_orders` covers the four acquisition and export orders. §6.4 gains the export-openness and military-aid rows.
- **OQ-G11 closed.** WS-03 publishes `extraction_share` (ECO-155). There are new open questions OQ-G12 (patron backing, WS-06) and OQ-G13 (communal cleavages).
- **WS-11 P-04f–h** stay held until WS-11 is approved (POAM #51, #59, #60).

**v0.4 changes (WS-08b v0.3 requests P-04a–e, 2026-11-27):**
- §6.4 gains the royalty rate and the `resource_development` and `exploration` lines.
- §3.4 gates WS-08b's `Survey` and `DevelopDeposit`.
- §6.2 splits agriculture-and-extraction owners between Landowners and Industrialists by the sector's extraction share.
- §4.4 labels diverted resource rents separately.
- OQ-G8 records WS-08b's answer.
- New input asks to WS-03/WS-08b: OQ-G11.

**v0.3 changes (WS-03 v0.3 sync, 2026-11-27):** §6.4 adds the default policy map, one row and one channel for every WS-03 and WS-04 instrument, including WS-03 v0.3's mortgage LTV cap, mortgage-interest deductibility, pension funded share and social housing. §4.2 states which wealth concept drives oligarch control. OQ-G10 is added.

**v0.2 changes (Sean's review, 2026-11-27):** the policy space is now eight TI-inspired axes, and each faction cares about 2–3 of them. Unity is now a discretionary program rather than an axis. Faction power now comes from nine **institutions** (control points) whose weights vary by government archetype, and these institutions also replace the separate veto-player list. Services are now three factions (Military, Navy, Aerospace), and Navy and Aerospace split off only when their service is large enough. The WS-03 interface now follows the WS-03 §2.4 contract exactly: `EconKey`, `EconOutcomes`, corruption rents as private goods, `FactionEconBehavior`. Presets now cover every WS-08a `Government` variant. OQ-G1–G4 and G6 are closed.

## E. Options and trade-offs (v0.2 design history; main §2.1)

**D1 — Policy space.** Terra Invicta's national priorities include Economy, Welfare, Knowledge, Government, Unity, Oppression and Spoils [V: [TI wiki, Control Points](https://wiki.hoodedhorse.com/Terra_Invicta/Control_Points)]. They're intuitive because each names *what the state is doing*. Two cautions. First, TI priorities are effort allocations, not ideologies: in TI, Government is a democracy score that the Government priority raises and the Oppression and Spoils priorities lower [V: [TI wiki, Priorities](https://wiki.hoodedhorse.com/Terra_Invicta/Priorities)]. In Orchestra the budget and laws *are* the allocation, so the axes are read off them, and there are no separate priority sliders. Second, an axis earns its place only if it drives a mechanic. Applying that test to your proposal:

| Axis | − pole / + pole | Instruments (default map) | Mechanic it drives | Change from proposal |
|---|---|---|---|---|
| **Economy** | competitive / cooperative | tariffs, subsidies, state ownership, price controls, investment directives, capital controls, −CBI | Industrialists vs. Labor and Rural; WS-03 `SetRegulation`, tariffs, monetary | As proposed |
| **Welfare** | elite-serving / broad-based | tax progressivity, transfers, pensions and pension age, unemployment benefit, health/GDP | Redistribution conflict; WS-03 incidence | Poles reworded. *Pluralism* is political, so it moved to Government and Oppression; Welfare is about who the state's money serves |
| **Knowledge** | traditional / modern | civil R&D/GDP, education/GDP, religion-and-state law, women's-status law | Technocrats vs. Traditionalists; WS-05 funding; WS-03 human capital | As proposed |
| **Government** | patronage / accountable | corruption level (Spoils), administration & enforcement/GDP, judicial independence, election fairness, franchise breadth | **The selectorate trade-off**: rents buy loyalty but leak public spending; reform evaluation; ideological legitimacy | Takes in anti-corruption and the v0.1 Inclusion axis. TI's Spoils becomes this axis's instrument |
| **Oppression** | libertarian / authoritarian | press, assembly, internal-security and civil-military laws; internal security/GDP | Repression of unrest, coup-proofing, intel opacity (WS-06 noise) | As proposed |
| **Military** | antimilitarist / militarist | conventional defense lines/GDP (personnel, O&S, procurement, defense R&D minus strategic share), conscription | Services; WS-11 budget and manpower | Split from v0.1 Security |
| **Nuclear** | disarmament / deterrence | strategic share of defense spending (WS-11 tag), nuclear-posture law | Strategic forces and deterrence credibility (WS-11, WS-06) | Split as you asked: both "nukes instead of divisions" (the U.S. New Look, the UK's 1957 Sandys White Paper [R]) and "divisions without nukes" are real coalitions |
| **Space** | earthbound / expansionist | space program/GDP | Aerospace and Technocrats vs. Welfare constituencies; WS-05/WS-08 | Recommend this rather than extraction vs. ecocentric. An ecology axis has no mechanic until there's an environment model (post-MVP; WS-08b resources could carry "extraction vs. conservation" later) |
| ~~Unity~~ | — | — | Becomes the **Unity program** (§4.8): it spends PC to raise legitimacy, damp unrest and pull factions' ideals toward the government's | Your description (consolidating factions and legitimacy) is an action, not a stance |

Eight axes is more than v0.1's six. But each faction weighs only 2–3, so a player reading one faction sees 2–3 numbers, and every axis maps to its own mechanic. Merging Military and Nuclear would save an axis but erase a real political cleavage.

**D2 — Factions.** The options were (a) fixed archetypes in code, which violates P-6; (b) emergent clustering, which is illegible and untestable; (c) **content archetypes with membership computed from `EconKey`s each tick, dormant factions, and drift**. → (c). The defaults draw on real political families (§6.2). Services (OQ-G2 closed): one Military faction holds every service, and Navy and Aerospace (air plus space) become factions only when their service passes 15% of military personnel. Small militaries keep one faction; large ones get three.

**D3 — Power.** v0.1 weighted political strength by votes, wealth and status (the V3 precedent) and kept veto players as a separate list. TI instead gives nations control points that factions hold, with named types such as Bureaucracy and Oligarchs [V: [TI wiki, Missions](https://hoodedhorse.com/wiki/Terra_Invicta/Missions)], and their count scales with GDP [V: [TI wiki, CP](https://hoodedhorse.com/wiki/Terra_Invicta/CP)]. → **Institutions as weighted control points, with continuous control shares rather than discrete slots.** A domestic faction's grip on the media or the bureaucracy shifts gradually, and discrete slots would flip on rounding. The V3 idea survives inside the control rules: the legislature is shared by votes, the oligarchs by wealth, and security by coercion. Archetypes differ by weights: a junta's security weight is 0.45, a parliamentary republic's is 0.05. The same institutions are the veto players and carry TI-style effects (§4.7). I added judiciary and clergy to your seven: courts are the natural reform veto, and clergy are needed for theocracies and traditional monarchies.

**D4 — Stability.** Options: one stability scalar, Granovetter cascades, or **stocks plus per-actor logistic hazards** (legible, calibratable). → The last.

**D5 — Reform.** Options: instant reform, a monthly pass chance, or **a staged project scored under the proposed rules**. → Staged. Extending the franchise (the UK Reform Acts [R]), a regime voting itself out through existing veto players (Spain 1976 [R]) and a self-coup (Peru 1992 [R]) are all playable.

**D6 — S and W.** S comes from the franchise, and W = ρ·S with ρ (`coalition_share`) as a parameter. Institution control decides *which* factions the coalition needs; ρ decides how cheaply rents buy their loyalty.

## F. Inbound proposals answered in v0.5–v0.6 (main §9.1)

| ID | From | Answer | Where |
|---|---|---|---|
| P-04-R1 | WS-01 | **Accepted** with WS-06's P-04-D6 form; `colonial_administration` and `IndependenceDeclared` confirmed for all 16 colonial administrations, latent and grouped ones included (overlays at independence) | §4.6, §4.12, GOV-047, GOV-055 |
| P-04-D1 | WS-06 | **Accepted** | §4.6, §4.12, GOV-047; OQ-G12 closed |
| P-04-D2 | WS-06 | **Accepted** | OQ-G13 closed |
| P-04-D3 | WS-06 | **Accepted with changes:** `war` veto scope on the legislature of the three elected republican presets and on junta security, with a stated ΔU^war; back-down impulse capped at 0.15; a won war +0.03; `elected_executive` rule stated; the AI's `SetUnity` "0.5" becomes intensity 1 (intensity is an integer step) | §3.3, §3.4, §3.6, §4.6, GOV-068, GOV-069, GOV-082 |
| P-04-D4 | WS-06 | **Accepted;** an imposition is applied before the hazards and suppresses them that tick (GOV-059) | §4.6, GOV-048 |
| P-04-D5 | WS-06 | **Accepted** | §4.6, GOV-049 |
| P-04-D6 | WS-06 | **Accepted with one change:** high-fidelity revolution success also takes the × (1 + 0.5·rs) factor, so both tiers use one form; `revolution_odds` is the macro hazard on believed values | §4.6, GOV-047, GOV-083 |
| P-04-W1 | WS-08a | **Accepted with changes:** Outremer gets a new `confederal` overlay rather than `federal`; Mwenela's settler franchise is `Property { min_bin: 16 }`; colonial count 16; content with #87 | §6.1a, §6.1b |
| P-04f | WS-11 | **Accepted with changes:** new `BlockReason::LawForbids`; `NuclearRelease` never PC-blocked; `NuclearUse` legitimacy stated | §3.4, §4.6, GOV-068, GOV-069 |
| P-04g | WS-11 | **Accepted** | §4.4, GOV-087 |
| P-04h | WS-11 | **Accepted with change:** term and band are set by a new order `SetConscriptionTerms`, since `SetLaw` carries only an option | §3.3, §3.4, GOV-084 |
| P-04-A1 | WS-02 | **Applied (text):** WS-04 makes no worldgen draws | §4.13 |
| P-04-S1 | WS-08b | **Applied (text)** | §3.3, §4.4, §6.4, OQ-G8 |
| P-04-U1 | WS-09 | **Accepted as Full** (fields optional, defaults stated) | GOV-017, §6 |
| P-04a | WS-05 | Applied in v0.5 | §3.4, §6.4 |
| P-04-E1 | WS-03 (v0.8) | **Accepted:** `shortage` term in the material breakdown | §4.4, GOV-038 |
