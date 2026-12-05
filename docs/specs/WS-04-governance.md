# WS-04 — Governance & Factions
Status: Draft v0.7 (response revision, 2026-12-04; **v0.6 approved by Sean 2026-12-02, #193 S2, main-file size ≈ 134 KB accepted**; v0.7 adds one Core row, GOV-100, and needs re-approval for that row only, POAM #240) · Parent: ConOps v0.6 §3 (governance, nonstate, decolonization rows), §4, §5 (P-3, P-4, P-6, P-7, P-8, P-11, P-12), §6 governance/factions/services rows, SYS-002, SYS-004, SYS-006, SYS-007, SYS-008, SYS-010, SYS-011, SYS-012 · Depends on: WS-02 v1.5 (notification contract, delegation), WS-03 Draft v0.7 (§2.4 contract, ECO-155), WS-05 v0.5 (P-04a), WS-06 v0.3 (P-04-D1–D6), WS-08a v0.5 (§3.5 field ownership, WLD-026), WS-08b v0.6 / WS-08c v0.2 (P-04a–e, P-04-S1, P-04-K1), WS-09 v0.2 (P-04-U1–U3), WS-11 v0.4 (P-04f–h) · Last updated: 2026-12-04
Tiering: Core 84 SHALL · Full 2 SHOULD · annex: none (v0.7: +GOV-100)

Tags: **[V]** verified (source linked) · **[R]** recalled, not checked · **[D]** design choice (to be tuned in the M2(c) prototype).
Prototype plan: `prototypes/governance/PLAN.md`. M2(c) results: `prototypes/governance/RESULTS.md`, findings G-0–G-34: `FINDINGS.md`.

**v0.7 changes (response session, #195 wave 1; Sean's S2 answer recorded):**
- **P-04-U2 (WS-09), accepted with changes.** New pure `gate_preview` beside `gate_orders` (§3.4, new Core GOV-100): per order the same `Gate`, plus a signed margin for **every** institution whose veto scope covers the order (not only the ones that block, so the budget editor can show headroom), the ethics slack per axis the order moves, and the PC cost. The `gate` names the institution with the smallest margin when several veto (ties: lowest `InstIdx`) [D]. It is Core because the M7 budget editor shows the live gate. This is the only changed requirement; the rest is text or shape.
- **P-04-U3 (WS-09), accepted.** `Institutions.preset: Option<PresetId>` (§4.1, §3.5): the preset last applied, `None` after a custom change. Shape only: no requirement row, no behavior (office names read it, WS-09 UI-071).
- **P-04-K1 (WS-08c), accepted (text).** The `Survey`/`DevelopDeposit` gate row says WS-08b/WS-08c check ownership and capability, not funds; an underfunded line slows progress (§3.4).
- **Header.** v0.6 marked approved (Sean, 2026-12-02, #193 S2). Tiering Core 84 · Full 2.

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

---

## 1. Purpose & scope

WS-04 turns the economy's population into political actors and turns institutions into numbers the player can change. Each tick it works out the following:
- who holds which institutions and how much power that gives each faction;
- how satisfied each faction is;
- whether the government keeps its coalition;
- whether trouble ends in an election loss, a coup or a revolution.

It also gates policy changes (institutional vetoes, ethics, political capital), sets corruption and other inputs WS-03 needs, and runs reform of the government itself as a project.

**In scope (MVP):** government type as a parameter set; institutions with archetype weights and faction control; data-driven factions over WS-03 `EconKey`s; eight policy axes; selectorate mechanics (public goods vs. corruption rents, loyalty, challenger risk); legitimacy, unrest and corruption; elections, coups and revolutions; political capital; a Unity program; reform as a staged project, including composing a custom government; foreign-policy lobbies (WS-06); foreign patron and rebel support as inputs to crisis resolution (WS-06, D-4); regime change imposed by war and annexation unrest (WS-06 contracts); decolonization through the colonial revolution path (D-5); a macro-tier reduced form; the WS-08a start-state mapping; `gov.*` notifications.

**Out of scope:** characters, leaders and dynasties (succession is an abstract hazard); parties and detailed elections (factions vote as blocs); civil war and secession; scripted events (D-3); insurgency, covert action and foreign backing of specific factions (Full, WS-12); communal identity (OQ-G13); player-authored laws; playable colonies (colonial administrations run macro tier only).

**Player stance (OQ-G4 closed).** The player always steers the state. Losing an election or suffering a coup changes the coalition and the institutions the player governs through, but it never ends the game.

## 2. Decisions

| # | Decision | Recommendation |
|---|---|---|
| 1 | Policy space | **Eight axes after Terra Invicta's priorities**: Economy, Welfare, Knowledge, Government, Oppression, Military, Nuclear, Space. Each faction sets an ideal on 2–3 of them. **Unity** is a discretionary program, not a position. Every instrument maps onto axes through one content table. Money effects come straight from WS-03 `EconOutcomes`, not from the axes. |
| 2 | Faction set | **A data-driven schema with 12 default archetypes** (§6.2), dormant factions that activate on conditions, and bounded drift of ideal points. Factions are never spawned at runtime. |
| 3 | Power | **Nine institutions** (executive, legislature, judiciary, bureaucracy, security, media, industry, oligarchs, clergy). Each government archetype gives every institution a weight. Each institution's control is shared among factions by a content rule. A faction's clout is Σ weight × control. Institutions with a constitutional veto scope are the veto players. |
| 4 | Stability & crises | **Stocks** (legitimacy, unrest, corruption, political capital) **plus logistic monthly hazards** for coup and revolution. Coalition loss and elections are threshold rules. |
| 5 | Reform | **A reform is a diff of institution parameters.** It moves through Deliberation (progress ∝ support under the *new* rules), Ratification (institutional vetoes) and Transition. It can fail by stalling, by veto or through backlash. A decree path also exists. |
| 6 | WS-03 contract | WS-03 §2.4 as written. WS-04 asks for one field (`wealth` in `KeyOutcome`), one ownership fix (CBI) and one clarification (rents are never key income) (§3.2, OQ-G7). |
| 7 | Federalism (v0.5) | **An overlay, not an archetype.** A `regions` institution (weight 0 in unitary states) plus a federal overlay that moves weight into it and gives it a reform veto (§6.1a). Federalism cuts across regime type: DATE's federations span presidential, parliamentary, monarchic, single-party and hegemonic presets, so federal twins of each archetype would double the preset table and add no new mechanic. |

### 2.1 Options and trade-offs (condensed)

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

## 3. Interfaces

### 3.1 Stage placement and lags

| What | Stage | Reads | Lag |
|---|---|---|---|
| Order gating (budget, tax band, laws, coalition, reform, Spoils, Unity) | R1 | stage-start world + this tick's orders; `econ::project` for `EnactBudget` | none |
| Factions, institutions, approval, coalition, elections, corruption, hazards, reform, lobbies | R5 | R4-committed `econ` (this tick); `force`, WS-06 relations (previous tick) | economy → politics same tick; forces/diplomacy → politics 1 tick |
| WS-03 consumes WS-04 outputs | R2–R4 | committed `gov` | 1 tick (WS-03 §2.1) |
| WS-11 consumes conscription, coup loyalty | R5b | R5-committed `gov` | same tick |
| WS-06 consumes summaries, lobbies, crisis events | D2, R6 | committed `gov` | D2: 1 tick; R6: same tick |
| WS-06 inputs: `patron_support`, `rebel_support`, alignment, threat, war burden | R5 | stage-start `dip` | previous tick |
| WS-06 this-tick lists: `regime_changes`, `absorbed`, war/peace and back-down events | R5 | `dip` written in R1 this tick | same tick (P-04-D4, P-04-D5) |
| `gov::ai_orders` (AI polities; the player's `gov` when `Auto`) | D2 | `PolityView` | 1 tick (§3.6) |
| `gov.*` notifications | R1 (gate blocks), R5 (everything else) | — | same tick (§3.7) |

### 3.2 WS-03 contract (conforms to WS-03 §2.4)

**WS-03 → WS-04** (read in R5): `EconOutcomes` per `EconKey { bin, sector, role }` (pop_share, real_disp_income, disp_growth_12m, eff_tax_rate, transfers, unemp_exposure, inflation_loss); spending per budget line; **corruption rents** (the leakage amount); stress indicators (spread, rating band, inflation, real growth, shortage index, arrears, conditionality index, warning-band events); `project()` incidence per key for a draft budget.

**WS-04 → WS-03** (read next tick):

| Field | Range | Rule (§) |
|---|---|---|
| `cbi` | [0, 1] | Institution parameter (§4.1) |
| `corruption` | [0, 1] | Corruption stock K (§4.6) |
| `stat_bias` | [0, 0.3] | 0.3·(1 − accountability) (§4.10) |
| `FactionEconBehavior { membership, invest_sentiment, labor_militancy, flight_propensity, compliance }` | per WS-03 §2.4 | §4.10 |
| Budget enactment result | allowed / blocked(reason) | `gate_orders` (§3.4) |
| Monthly discretion band | pp per tax per fiscal year | 2 pp × clamp(W_exec / 0.2, 0.5, 2) [D] (answers WS-03 OQ-E3) |
| Price-control legality | bool | false if the ethics box forbids `price_controls` |
| Laws: conscription, pension age, women's status | law options | §6.3 (conscription term and draft band, and the ordered women's-status enum, are §3.3 WS-11 fields) |
| `shocks` (coup, revolution) | capital_loss, output_loss ∈ [0, 0.5] | §4.6; WS-03 applies them in R2 via its event-capital-destruction input |

**Requested WS-03 edits (OQ-G7; WS-04 does not change WS-03):**
1. ~~Add `wealth: f64` to `KeyOutcome`.~~ **Done (2026-11-27):** WS-03 §2.4; since WS-03 v0.2, key wealth comes from the household panel (§3.5), and since v0.3 it evolves through five-group wealth dynamics (ECO-090). Transfer and Public keys carry no sector, so there are at most 240 keys.
2. ~~CBI ownership.~~ **Done (2026-11-27, WS-03 v0.2):** WS-03 reads `cbi` only from WS-04, has no default, and keeps per-polity numbers out of `start.ron` (WS-03 §5.1).
4. **Key wealth method (WS-03 v0.2 §3.5):** wealth per key now comes from a synthetic household panel calibrated to Fed DFA, WIR and SCF 2022 data, replacing the linear rule. The `KeyOutcome` fields are unchanged. ECO-090 now requires monotonicity only for bins pooled across roles; Transfer keys can be wealthier than their incomes imply.
5. **WS-03 v0.3 (pending WS-04 action):** four new WS-03 instruments need `policy_map.ron` rows and a channel each (GOV-021): mortgage LTV cap and mortgage-interest deductibility (`SetRegulation`), pension funded share (`EnactBudget`), and a social housing line. Suggested: Welfare axis, channel `incidence`. Wealth now evolves through five-group dynamics, and WS-03 also publishes measured, true and pension-augmented top shares. `KeyOutcome.wealth` remains marketable true wealth (offshore included).
3. **Done (2026-11-27, WS-03 §2.4 note).** Rents: WS-04 assumes corruption rents are *not* added to any key's `real_disp_income`. WS-03 §3.6 says WS-04 allocates them, so WS-04 counts them as private goods. WS-03 should state this, so rents are never counted twice.
6. **Inflation incidence (v0.6, G-33; P-03-G3).** WS-04 assumes `real_disp_income` and `disp_growth_12m` are net of `inflation_loss` (the loss on net nominal assets), so the §4.4 material breakdown's inflation term is part of the total, not added to it. M2(c) found that this channel carries inflation's political bite (1970s cost-push: creditor factions lose approval, incumbents lose more elections; GOV-037). WS-03 should state it in §2.4.

### 3.3 WS-06, WS-11, WS-05, WS-08a contracts

| Direction | Field | Notes |
|---|---|---|
| WS-06 → WS-04 | `alignment[j]` ∈ [−1, 1], `war_burden`, `war_started_tick`, `threat[j]` (from beliefs, P-2) | previous tick |
| WS-06 → WS-04 | `patron_support(world, i)` ∈ [0, cap ≤ 1] (P-04-D1); `rebel_support(world, i)` ∈ [0, 1] (WS-06 §4.14, P-04-R1, P-04-D6) | previous tick; §4.6 |
| WS-06 → WS-04 | `regime_changes: [RegimeChange { polity, kind: Impose { preset } \| Restore, by }]`; `absorbed: [(y, x)]`; `BackDown`, `Cession` and peace events with the loser's value share (P-04-D3–D5) | this tick (written in R1, read in R5); §4.6, §4.9 |
| WS-04 → WS-06 | `GovSummary` (public): institutions, weights and controllers, ethics, regime age, coalition ideal, crisis events, **`elected_executive: bool`** (v0.6, P-04-D3: `Elected` succession, universal franchise and φ ≥ 0.7 [D]), **`prior: bool`** (a pre-imposition snapshot exists, so `Restore` is valid) | via `PolityView` |
| WS-04 → WS-06 | stability, legitimacy (truth) + `public_noise_sigma` = 0.05 + 0.20·(1 + p_Opp)/2 [D] | WS-06 intel pushes `Observation`s |
| WS-04 → WS-06 | `lobbies: [(j, Π_j, members)]`; `IndependenceDeclared { subject }` event; `RegimeChanged { polity, cause, backed }` event (v0.6: cause ∈ {Coup, Revolution, Extrication, Reform, Decree, Impose, Restore, Independence}; `backed` = rebel_support > 0 at a successful revolution); `PatronIntervened { patron, client }` event | §4.11; §4.6, §4.12 |
| WS-04 → WS-06 | `pub fn revolution_odds(b: &GovBelief, rebel_support: f64) -> f64` (v0.6, P-04-D6): monthly revolution probability from an observer's believed L, R, Σ and preset, pure | WS-06 §4.14.4 AI option; §4.6 |
| WS-11 → WS-04 | personnel and readiness per service (army, navy, air, space, internal security), strategic share of defense spending; **`service_spend[s]`** (v0.6, P-04g); `NuclearTest`, `NuclearUse` events | previous tick |
| WS-04 → WS-11 | conscription and nuclear-posture law options; **conscription `term_months` (6–36, default 24) and draft band `(min_age, max_age)` within 17–27, default 18–20**; **women's status as `WomensStatus { Restricted < Partial < Equal }` (`Ord`)** (v0.6, P-04h); `coercion_loyalty[faction]` ∈ [−1, 1]; gate results for `Mobilize { General }`, `NuclearTest`, `NuclearRelease` (P-04f) | WS-11 decides how units follow a coup; WS-11 compares each class's `female_min_status` with the enum |
| WS-05 ↔ WS-04 | in: `arms_dependency[j]`; out: `rnd_morale` = 1 + 0.1·A_Technocrats [D] | R&D efficiency multiplier |
| WS-08a → WS-04 | `start.government` (8 variants), `start.stability` (5 bands), subject relations | §4.12, `archetype_map.ron` |
| WS-03/WS-08c → WS-04 | Rents split into `{ leakage, resource_diversion }` (sum = the WS-03 corruption-rents amount; the diversion part comes from WS-08c's resource rents, P-04-S1); `extraction_share` ∈ [0, 1] = extraction's share of agriculture-and-extraction value added (WS-03 ECO-155) | OQ-G11; §4.4, §4.2 |
| WS-04 → WS-08b/WS-08c | `gate_orders` results for `Survey`, `DevelopDeposit`; `shocks.capital_loss` | §3.4, §4.6 |
| WS-04 → WS-09 | faction display fields `color`, `glyph` (v0.6, P-04-U1, Full GOV-017) | content, §6 |

### 3.4 Orders and the gate

WS-04 adds these `OrderKind` variants: `SetLaw { group, option }` · `SetConscriptionTerms { term_months, min_age, max_age }` (v0.6, P-04h) · `FormCoalition { factions }` · `SetRentAllocation { shares }` · `SetSpoils { level }` · `SetUnity { intensity }` · `AuthorizeOverride { institution }` · `ProposeReform { target }` · `CancelReform` · `DecreeReform { target }`. All are `Subsystem::Gov` for delegation (WS-02 §3.3).

`SetConscriptionTerms` is valid only for 6 ≤ term ≤ 36 and 17 ≤ min_age ≤ max_age ≤ 27 (else `InvalidTarget`); it costs PC 5 [D], is gated by the ethics box and the `law` veto scope like `SetLaw`, and has no effect while the conscription law is `none`.

WS-03, WS-05, WS-06, WS-08b and WS-11 orders that commit budget, force or the state are gated by one pure function, which every caller uses in R1:

```rust
pub fn gate_orders(world: &World, orders: &[Order]) -> Vec<Gate>;   // one per order, in log order
pub enum Gate { Allowed { pc_cost: f64 }, Blocked { reason: BlockReason } }
pub enum BlockReason { Unconstitutional { axis: AxisIdx }, Veto { institution: InstIdx, overridable: bool },
                       NoPoliticalCapital, OutOfBand, InvalidTarget(String),
                       LawForbids { group: LawGroupIdx } }   // v0.6 (P-04f): e.g. nuclear posture `no program`

/// v0.7 (P-04-U2): the gate plus the numbers behind it, for the budget editor (WS-09 §4.3.4) and `validate`.
pub fn gate_preview(world: &World, orders: &[Order]) -> Vec<GatePreview>;   // one per order, in log order
pub struct GatePreview {
    pub gate: Gate,                      // equal to gate_orders(world, orders)[i]
    pub vetoes: Vec<(InstIdx, f64)>,     // margin m_i for every institution whose veto_scope covers the order; ascending InstIdx
    pub ethics: Vec<(AxisIdx, f64)>,     // slack per axis the order moves; ascending AxisIdx
    pub pc_cost: f64,                    // PC the order charges if allowed (§4.7), also when it is blocked
}
```

**`gate_preview` (v0.7, P-04-U2, GOV-100).** It takes the same inputs as `gate_orders` and shares its arithmetic; the two never diverge, and the preview changes no state and draws no randomness. For each order:
- `gate` is `gate_orders`' element, whichever check it reports. When several institutions veto, `Veto` names the one with the smallest margin (ties: lowest `InstIdx`) [D].
- `vetoes` holds m_i = Σ_f q_fi·(ΔU_f + λ_i·1[f∈C]·Λ_f·u_s) + τ_i (§4.7) for every institution whose scope covers the order's kind (`budget`, `law`, `reform`, `war`; none for ungated orders). m_i ≥ 0 means i approves, m_i < 0 means it vetoes, so the editor can show headroom as well as blocks. `EnactBudget` calls `econ::project` exactly as `gate_orders` does.
- `ethics` holds h_a − |p'_a − e_a| for each axis a the order moves (p' is the position after the order); negative means the order is unconstitutional on a. A forbidden instrument or law option has no axis; `gate` reports it as in `gate_orders`.
- `pc_cost` includes the (1 + 0.25·n_veto) multiplier (§4.7). PC spent by earlier allowed orders in the list is deducted first (the log-order rule below).
- Vetoes and ethics are computed for every order whatever `gate` says, except that an order with an invalid target has empty lists and `pc_cost` 0.
- The preview of the player's tray equals R1's gate for the same orders: AI and delegated orders enter the queue after the player's (D1 before D2), so they cannot change the player's PC or the state before them.

`veto_scope` (§4.1) gains a fourth scope, **`war`** (v0.6, P-04-D3): presets give it to the institution that must consent to war [D, R]: the legislature in `parliamentary_republic`, `presidential_republic` and `semi_presidential` (parliamentary consent, U.S. Article I [R]), security in `military_junta`. No other preset has a `war` scope, so the executive decides alone there. The veto rule is §4.7's, with ΔU_f^war = 0.05 − 0.1·ω_war,f − 0.03·φ_fj (rally, the expected burden of a short war, and the faction's lobby stance toward target j) [D].

| WS-03 order | Gate |
|---|---|
| `EnactBudget` | Ethics box; then every institution with `budget` veto scope scores the draft with `econ::project` (material) plus the axis change (ideology). Blocked → WS-03 keeps last year's budget |
| `AdjustTax` | Ethics box and the discretion band only (the band is the executive's own latitude) |
| `Supplemental` | PC cost 5 per 1% of GDP [D] |
| `SetRegulation`, `PublicInvestment`, `IndustrialConversion` | Ethics box; `law` veto scope |
| `SetMonetary` | None (WS-03 scales it by 1 − CBI) |
| `Survey`, `DevelopDeposit` (WS-08b §3.4, WS-08c) | Ethics box (forbidden instruments may include `resource_development` or `exploration`); PC cost 0 by default [D]. The money was already appropriated, and vetted, in the annual budget. WS-08b/WS-08c check ownership and capability (and range) and **not funds**: neither order is rejected for lack of money, and an underfunded `resource_development` or `exploration` line slows progress (WS-08c §3.4 Funding; v0.7, P-04-K1) |
| `RequestAcquisition`, `OfferAcquisition`, `RespondOffer`, `SetExportPolicy` (WS-05 §4.8, P-04a; v0.5) | Ethics box only (content may forbid instruments such as arms exports to a tier); PC cost 0 [D]. WS-05 checks the seller's catalog, tier and funds. A sale or grant moves the export-openness axis row (§6.4) and the buyer's procurement line |
| `DeclareWar` (WS-06 §3.3; v0.6, P-04-D3) | Ethics box; every institution with `war` scope approves (§4.7); PC 10 [D]. `JoinWar` honoring a casus foederis: ethics box only, PC 0 (the treaty was ratified); any other `JoinWar` as `DeclareWar` |
| `Mobilize { General }` (WS-11 §3 orders; v0.6, P-04f) | Ethics box; PC 10 [D]; moves the Military axis (§6.4 WS-11 rows). `Demobilize` and unit- or service-scope mobilization are ungated |
| `NuclearTest`, `NuclearRelease` (WS-11 §4.11.3; v0.6, P-04f) | `LawForbids { nuclear posture }` under `no program`; ethics box (content may forbid `nuclear_release` kinds, e.g. countervalue). PC: test 5, release 0 [D] (release authority is the executive's alone [R]; a PC block must never stop retaliation). No veto scope applies |

PC accumulates in log order within a tick. Every subsystem calls the same function on the same inputs, so they always agree (GOV-064); `gate_preview` returns the same gates (GOV-100).

### 3.5 Block layout

```rust
pub struct GovBlock {
    pub inst: Institutions,              // all tiers; public (v0.7, P-04-U3: carries `preset: Option<PresetId>`, §4.1)
    pub laws: Vec<LawOption>,            // all tiers
    pub summary: GovSummary,             // all tiers: L, R, K, Σ, rho, regime_age, coup_history,
                                         // coalition_ideal[8], crisis flags (Tracked)
    pub out: GovOutputs,                 // all tiers: §3.2 / §3.3 outputs
    pub prior: Option<Box<(Institutions, Vec<LawOption>)>>,  // all tiers (v0.6, P-04-D4): pre-imposition snapshot
    pub annex_unrest: f64,               // all tiers (v0.6, P-04-D5): decaying R* term, Tracked
    pub detail: Option<Box<GovDetail>>,  // High only: factions, control matrix, coalition, PC, reform, lobbies
}
```

### 3.6 AI policy `gov::ai_orders` (v0.6, P-04-D3; WS-06 §4.9.4)

WS-04 hosts the governance entry of WS-06's `AI_POLICIES`. It runs in D2 for high-fidelity AI polities and for the player when `gov` is delegated (`Auto`); macro polities run only `dip` (WS-06 §3.7). It reads only `PolityView` and the WS-06 `Strategy` (`stance`, `warhead_target`). The default rule, which WS-04 may refine without a WS-06 change [D]:
- `FormCoalition`: after each election, and whenever C is short of θ, the minimal winning set ordered by ideal distance from the current coalition ideal (ties by content ID), restricted to factions that pass the §4.5 formation rule.
- `SetLaw` conscription: `universal` if stance ≥ War; `selective` if Tension and WS-11 reports a manning shortfall; else the preset default. `SetConscriptionTerms` stays at the default.
- `SetLaw` nuclear posture: `minimal deterrence` if `warhead_target` > 0 and the posture is `no program`.
- `SetUnity`: intensity 1 while L < 0.4 and P ≥ 10, else 0 (WS-06's "0.5" is rounded up to the lowest intensity step).
- `SetSpoils`: hold the content default K target per preset.
- No `ProposeReform` or `DecreeReform` in the MVP; AI regime change comes from the hazards, extrication and WS-06 (§4.6).

`advise` (WS-02 §3.3) runs the same rule for the player's Advisor.

### 3.7 Notifications (v0.6, P-02-R4, SYS-012; interrupts P-02-R3, D-2)

WS-04 raises notifications only through the WS-02 contract (kind, severity, subject, audience, tick, source `"gov"`, breakdown link); display text is WS-09 content. Each kind is registered in `notify::KINDS` (P-02-T1's pattern; this table is the request, applied by the WS-02 owner). Bands are **edge-triggered** on entering a band; a band re-arms after the value leaves it by the hysteresis shown [D]. "Own" means audience = the subject polity; "Public" means every polity. Macro polities raise only the Public kinds. Severity `Critical` is always on for the player (WS-02 OQ-A7), so it is used only where the player's own government or rules change without the player's order.

| Kind | Raised when (subject x) | Severity | Audience | Breakdown link | Interrupt default |
|---|---|---|---|---|---|
| `gov.unrest` | R enters ≥ 0.3 or ≥ 0.6 (re-arm 0.05 below) | Warning | Own | R and its R* terms (incl. rebel support, annexation) | ● selectable |
| `gov.legitimacy` | L falls below 0.4 or 0.25 (re-arm 0.05 above) | Warning | Own | L and its L* sources | ● selectable |
| `gov.coup_risk` | annualized coup probability 1 − Π_f(1 − p_f)^12 enters ≥ 5% or ≥ 20% (re-arm at 0.8×) | Warning | Own | each coercive faction's logit | ● selectable |
| `gov.revolution_risk` | annualized revolution probability enters ≥ 2% or ≥ 10% (re-arm at 0.8×) | Warning | Own | revolution logit | ● selectable |
| `gov.coalition` | a member departs (§4.5), or C falls below θ (minority, early election scheduled, or regime crisis) | Warning | Own | coalition clout vs. θ | ● selectable |
| `gov.budget_blocked` | `EnactBudget` blocked by a veto or the ethics box (last year's budget stays; the only budget-failure notification, since WS-03 v0.8 drops `eco.budget_failed`) | Warning | Own | the blocking institution's ΣqΔU | ● selectable |
| `gov.election` | an election is held in x; payload outcome via the event | Warning if C loses, else Info | Own; Public for the result | V, V_rep, θ | ● selectable (D-2 "elections") |
| `gov.succession` | a succession event opens the window (§4.5) | Warning | Own | coup logits in the window | selectable |
| `gov.coup` | a coup is attempted in x | **Critical** if it succeeds, Warning if it fails | Own | P_success terms | always on when Critical |
| `gov.revolution` | a revolution is attempted in x | **Critical** if it succeeds, Warning if it fails | Own | P terms (incl. rebel and patron support) | always on when Critical |
| `gov.extrication` | x's regime exits by negotiated extrication (§4.6) | **Critical** | Own | ℓ_ext terms | always on |
| `gov.regime_changed` | any regime change anywhere (coup, revolution, extrication, decree, ratified reform, Impose, Restore, independence) | Info | Public | `RegimeChanged` event | selectable (D-2 "coups") |
| `gov.independence` | `IndependenceDeclared` for a subject of x (or x itself) | Warning (patron); Info (others) | Own (patron and subject); Public via `gov.regime_changed` | revolution terms | ● selectable |
| `gov.reform` | x's reform ratifies, fails (stall, veto) or suffers backlash | Info (ratified), Warning (failed) | Own | Sup, π, the vetoing institution | ● selectable |
| `gov.faction_activated` | a dormant faction activates or deactivates (Navy, Aerospace, Disarmament) | Info | Own | activation condition | selectable |

The player's own regime imposed by a peace (`Impose`) is WS-06's `dip.regime_imposed` (Critical for the target), so WS-04 raises only `gov.regime_changed` for it (no duplicate Critical). ● = suggested on by default (WS-09 owns defaults, WS-02 §3.3). Warning bands in this spec that have no kind: none (GOV-099).

## 4. Model

All quantities are per polity per monthly tick. Indices: k EconKey, f faction, i institution, a axis, j foreign polity.

### 4.1 Institutions (the government parameter set)

| Parameter | Type / range | Meaning |
|---|---|---|
| `franchise` | `Universal` · `Property { min_bin }` · `Restricted { roles, min_bin }` · `None` | Formal voice: v_k ∈ [0, 1] per key; S_people = Σ_k pop_k·v_k |
| `coalition_share` ρ = W/S | (0, 1] | W_people = ρ·S_people |
| `institutions[i]` | weight W_i ≥ 0 (Σ = 1); `veto_scope` ⊆ {budget, law, reform, war} (`war` v0.6, §3.4); tolerance τ_i; discipline λ_i ∈ [0, 1]; optional control-rule override | §4.2, §4.7 |
| `coalition_threshold` θ | [0.3, 0.8] | Non-executive clout a coalition needs |
| `succession` | `Elected { period_months, fairness φ }` · `Hereditary` · `Appointed { mu_months, window_mult }` | §4.5 |
| `legitimacy_weights` | simplex over {electoral, performance, traditional, ideological} | §4.6 |
| `ethics` | center e ∈ [−1, 1]^8, half-widths h ∈ (0, 2]^8, forbidden instruments/law options | Constitutional policy box |
| `cbi` | [0, 1] | Output to WS-03 |
| `decree_powers` | bool | Vetoes are constitutionally overridable |
| `amendment_threshold` θ_r | [0.5, 0.8] | Reform support needed |
| `macro_military_share` | [0, 1] | Security-control proxy for macro polities |
| `early_elections` (v0.5, G-7) | bool | Losing the legislative majority triggers an early election. False for fixed-term presidential systems, which instead govern in minority |
| `party_discipline` λ_C (v0.5, G-16) | [0, 1] | How far coalition members back the leadership's reform against their own clout loss (§4.9). Default 0; 0.8 for `single_party` and `hegemonic_party` [D] |
| `extrication_constitution` (v0.5, G-13) | preset ID or none | Target of a negotiated exit (§4.6). `military_junta`: `presidential_republic` |
| `independence_constitution` (v0.6, P-04-W1) | `{ preset, overlays }` or none | What a colonial administration adopts on `IndependenceDeclared` (§4.12). `colonial_administration` default: `parliamentary_republic`, no overlay [D]; per-polity overrides in `gov_start.ron` (§6.1b) |
| `preset` (v0.7, P-04-U3) | `Option<PresetId>` | The preset last applied, or `None` if the set is custom. A field of the `Institutions` value, so it moves with every assignment of one: start (the `archetype_map.ron` preset, or the preset a §6.1b override names or tweaks: Khorathidin stays `military_junta` [D]), a reform target built from a preset, `Impose`, `Restore` (the `prior` set's own value), extrication and independence. A target that matches no preset carries `None`. Overlays (§6.1a) don't change it. Shape only: nothing in WS-04 reads it; WS-09 reads it for office names (UI-071) |

Presets (§6.1) are named parameter sets. A custom government is any valid set.

### 4.2 Keys, membership, institution control, clout

**Wealth concept.** `KeyOutcome.wealth` is WS-03's *true* marketable wealth, offshore holdings included. Oligarch control therefore survives capital flight: moving wealth abroad shelters it from tax without giving up domestic influence [D]. WS-03's *measured* (excluding offshore) and *pension-augmented* top shares are in its distribution summary; WS-04 doesn't use them in the MVP (OQ-G10, closed v0.6).

**Keys.** At most 240 `EconKey`s per polity (20 bins × 5 sectors × Wage/Capital, plus 20 Transfer and 20 Public keys without a sector; empty keys are omitted). Each carries income, tax, transfer, unemployment, inflation and wealth fields, and the player never sees them directly.

**Membership.** Content gives each faction an affinity a_fk ∈ [0, 1] over `EconKey` selectors (bin ranges, sectors, roles). Military factions' affinity on `Role::Public` keys equals each service's personnel ÷ public employment (WS-11 counts). An affinity may also be scaled by a published scalar input (`scale_by`), e.g., `extraction_share` for the agriculture-and-extraction sector (§6.2). Shares m_fk = a_fk / max(1, Σ_f a_fk); the remainder is apolitical; a key can split across factions (WS-03 §2.4, V3 precedent). WS-04 publishes m_fk as `FactionEconBehavior.membership`. A faction's population share is h_f = Σ_k m_fk·pop_k; its *core weight* on key k is w_fk ∝ m_fk·pop_k·real_disp_income_k (normalized; the politically relevant members).

**Control rules** (content per institution; laws may override). Each gives control shares q_fi ≥ 0 with Σ_f q_fi = 1:

| Rule | Basis per faction | Default institution |
|---|---|---|
| `Votes` | Σ_k m_fk·pop_k·v_k, mixed with coalition share by election fairness: φ·votes + (1 − φ)·coalition | legislature |
| `Keys { selector, by: Pop · Income · Wealth }` | Σ_{k ∈ selector} m_fk·pop_k·{1, income_k, wealth_k} | bureaucracy (Public, non-military, by income); media under free press (bins ≥ 10, services, by income); industry (Capital role in industry, defense, space, by income); oligarchs (bins ≥ 18, by wealth) |
| `Coercion` | Σ_service m_f,service·personnel·readiness·coercion_weight | security |
| `Tag { tag }` | membership of factions carrying the tag | clergy (Traditionalists) |
| `Lagged { of, tau }` | EMA of another institution's shares | judiciary = EMA of executive with τ = 120 months (independent) or 12 (captured) by the judicial-independence law |
| `Coalition` | f ∈ C: share of C's non-executive clout | executive |
| `Territorial { overweight γ }` (v0.5) | Σ_k m_fk·pop_k·(1 + γ·1[sector = agriculture & extraction]), mixed with coalition share by election fairness like `Votes` | regions. γ = 1 [D] stands in for malapportionment: equal seats per state over-represent rural members (the U.S. Senate, Brazil [R]). With φ = 0, regional posts are patronage (a Soviet-type federation) |

Law overrides: under restricted press, media = 0.5·`Keys` + 0.5·`Coalition`; under censorship, media = `Coalition`. Under corruption K, bureaucracy = (1 − K)·`Keys` + K·`Coalition` (patronage politicizes the civil service). If an institution has no active controllers, its weight is spread pro rata over the rest.

v0.5 rules from M2(c):
- **Lag (G-3).** Every `Coalition` mix uses the previous tick's c⁻, so there is no fixed point within a tick.
- **Frozen seats (G-4).** Under `Elected` succession the legislature's `Votes` basis is frozen at the last election's result, and it updates only at elections. Without the freeze, monthly membership noise moved control between elections and forced early elections every few months.
- **Internal security (G-8).** The State Apparatus's internal-security coercion weight is set by the internal-security law: 0.3 / 0.8 / 1.2 for civilian police / gendarmerie / secret police [D]. This keeps the State Apparatus from out-coercing the army in democracies.
- **Caretaker (G-23).** If C is empty, the executive and every `Coalition` mix use the c⁻ shares of all active factions until a coalition forms, so Σ_f c_f = 1 always holds. Control shares that lose mass in a mix are renormalized.

**Clout.** Non-executive clout c⁻_f = Σ_{i ≠ exec} W_i·q_fi / (1 − W_exec). Then executive control q_f,exec = 1[f∈C]·c⁻_f / Σ_{g∈C} c⁻_g, and clout c_f = Σ_i W_i·q_fi. This is two passes, with no fixed point to solve. **Coercion** κ_f = q_f,security. **Vote clout** c^v_f = the `Votes` basis share before the fairness mix.

**Drift.** If A_f < 0 and f is **outside** the coalition (G-5), f's ideals on its salient axes move away from current policy at δ·(−A_f) per month (δ = 0.002 [D]). If A_f > 0.3, they relax toward the content default at δ/2. Ideals stay within ±0.5 of the content default (G-11) and within [−1, 1]. The Unity program (§4.8) adds a pull toward the coalition ideal. Without these limits, unhappy coalition members radicalized until they left, and drift ran to the ±1 bound in a few decades.

**Service factions.** Navy (or Aerospace) is active while its service holds ≥ 15% of military personnel. It deactivates below 10% (hysteresis), and its members return to Military.

### 4.3 Policy axes

p_a = tanh(Σ_x M_ax·(x − x⁰)) over instruments x: budget lines as shares of GDP, WS-03 tax and regulation values, law options (one-hot), Spoils/corruption, and institution parameters (Government axis). M, x⁰ and the scale are content (`policy_map.ron`). Every instrument also has one **channel** tag: `public` (value weight v_l), `incidence` (its effect arrives through `EconOutcomes`), `rents`, or `none`. Validation fails if any instrument lacks a map row or a channel (GOV-021).

### 4.4 Utility, approval, loyalty (selectorate mechanics)

Units are a fraction of the faction's core income per month. Ē[·] is an EMA with τ_E = 36 months [D].

| Term | Formula | Default |
|---|---|---|
| Material | mat_f = Σ_k w_fk·disp_growth_12m_k (WS-03). Breakdown: 12-month changes of the faction's core-weighted eff_tax_rate, transfers, inflation_loss and unemp_exposure; a **shortage** term −[ln(1 + o_t) − ln(1 + o_{t−12})] with o the WS-03 shortage index (v0.6, P-04-E1: under price controls WS-03 deflates every key's `real_disp_income` by (1 + O/Y), WS-03 §2.4, §3.12); plus a residual "market income and membership change" term. The terms sum exactly. WS-04 keeps a 12-month ring of each faction's 5 core-weighted fields (≈ 720 values per polity) and of o (12 values). | fully adaptive (12-month window) |
| Public goods | pub_f = β_f·G_pc / y_f, G_pc = Σ_{l∈public} v_l·spend_l / population | β_f content, default 2 [D] |
| Private goods | x_f = 1[f∈C]·Rents·r_f / (W_people·κ^C_f·y_f), where Rents is the WS-03 corruption-rents amount (spending leakage plus WS-08c's diverted resource rents (P-04-S1), two labeled breakdown terms), r_f the player's allocation and κ^C_f f's share of coalition clout. prv_f = p_max·x_f/(h + x_f) (G-1: the linear form made a 20-member junta's rents worth hundreds of times income) | default r_f = κ^C_f; p_max 0.5, h 10 [D] |
| Adapted level | X̃_f = X_f − κ·Ē[X_f] for X ∈ {pub, prv} | κ = 0.7 [D]: a permanent change keeps 30% of its effect |
| Ideology | ide_f = −Σ_{a ∈ salient(f)} ω_fa·((p_a − i_fa)² − r²) | 2–3 salient axes per faction (GOV-016); ω default 0.03, r = 0.5 [D] |
| Line interest | lin_f = Σ_l λ_fl·ln(spend_l / Ē[spend_l]) | service factions read WS-11's `service_spend[s]` (v0.6, P-04g): Military on army, Navy on navy, Aerospace on air + space; other factions read WS-03 budget lines |
| Foreign | for_f = 0.03·Σ_{j: f in a lobby on j} φ_fj·alignment_j | §4.11 |
| War | war_f = −ω_war,f·war_burden + 0.05·exp(−months at war / 6) | short rally [R] |
| Grievance | event-driven (purge, clout lost in a reform), decays with τ = 24 | §4.6, §4.9 |
| Baseline | b_f (content), plus the start-state shift (§4.12) | |

U_f = mat + pũb + prṽ + ide + lin + for + war + grv + b. **Approval** A_f = tanh(U_f / u_s), u_s = 0.15 [D, G-12: at 0.10 approvals pinned at ±1]. **Loyalty** for coalition members: Λ_f = tanh((U_f − ρ·prṽ_f) / u_s). For everyone else, Λ_f = A_f. **Support** s_f = (1 + Λ_f)/2. **Stability index** Σ = Σ_f c_f·A_f.

The ρ discount is the selectorate mechanic as a game rule (m1-findings §2.2 [V]). A challenger can promise the same rents, and a defector has probability ρ of joining the next coalition, so only (1 − ρ) of private goods is secured by staying loyal. In Orchestra the private good is **corruption rents**, and rents leak from public spending (WS-03 §3.6). Tolerating corruption therefore buys coalition loyalty at the cost of public goods and growth, which is the core BdM trade-off with no separate patronage line.

**Where rents win (v0.5, G-15; replaces v0.4's analytic ratio, which was off by 2–4 orders of magnitude).** The trade-off depends on four effects the simple ratio leaves out: leakage (each unit of rents costs about 0.5 units of public-goods value), the Government-axis ideology of Spoils, saturation, and unequal incomes. M2(c) S3 finds that rents beat public goods only when the winning coalition is about 0.03–0.5% of the population. Above that, rents are spread too thin; below it, the coalition is already sated. At K = 0.05, rents win for `single_party`, `personalist` and `military_junta`, and public goods win for the democracies. Absolute monarchy and oligarchy don't favor rents, because their coalitions include poor or very rich members (GOV-035).

**Breakdowns: the squash rule.** For any monotone transform y = g(x) with x = x₀ + Σ t_i, set term_i = t_i·(g(x) − g(x₀))/(x − x₀) (0 if x = x₀) and add a base term g(x₀). The terms sum exactly to y and keep their sign and labels. This applies to A, Λ, the axes and every probability.

### 4.5 Coalition, elections, succession

- **Formation (OQ-G1 closed: the player picks).** C is valid if Σ_{f∈C} c⁻_f ≥ θ. Every joining faction must have Λ_f ≥ −0.1 (evaluated as if joined) on **every** formation path: `FormCoalition`, election winners and post-coup coalitions (G-9). If θ can't be reached with willing factions, the rule relaxes for opposition formation after an election and for post-coup formation. `FormCoalition` costs PC. In electoral systems an election result replaces C; between elections the player may re-form it. A winner whose retained coalition is short of θ re-forms it at once.
- **Departure.** A member with Λ_f < −0.3 for 3 consecutive ticks leaves (event).
- **Minority.** If Σ_{f∈C} c⁻_f < θ: electoral systems with `early_elections` hold an early election 3 ticks later unless C is re-formed. Fixed-term systems (`presidential_republic`, `hegemonic_party`) govern in minority until the scheduled election (G-7). Other systems enter regime crisis (coup and revolution logits + ln 3; PC income 0) until re-formed.
- **Elections.** Held every `period_months`, or early. π_f = σ(3·A_f + 0.5·(2·1[f∈C] − 1)); V = Σ_f c^v_f·π_f + ε, ε ~ N(0, 0.04) [D]; reported V_rep = φ·V + (1 − φ)·max(V, θ + 0.1). If V_rep < θ, the opposition forms C. It seeds with the faction with the largest c^v_f·(1 − π_f), then adds factions in order of ideal distance on the union of their salient axes (ties by content ID) until the formation rule holds. φ < 1 models hegemonic parties (Mexico's PRI [R]).
- **Succession** (`Hereditary` μ = 300; `Appointed` μ per preset). Leader-change hazard is 1/μ per month. Each event opens a 3-tick window: coup logits + ln(window_mult) (default 3; personalist 5), and coalition members with Λ < 0 leave. Juntas are least durable [V: [Geddes, Frantz & Wright 2014](https://bpb-us-e1.wpmucdn.com/sites.psu.edu/dist/0/12570/files/2014/06/GeddesFrantzWrightAR.pdf)]. Single-party and monarchic regimes institutionalize succession while military and personalist ones don't [V: [Frantz](https://bpb-us-e1.wpmucdn.com/sites.psu.edu/dist/0/12570/files/2014/06/FrantzCPL.pdf)], which μ and window_mult encode.

### 4.6 Legitimacy, unrest, corruption, crises

**Legitimacy** L ∈ [0, 1]: L ← L + (L* − L)/24 + events + Unity. L* = Σ_src w_src·D_src:
- D_elec = φ·√S_share if `Elected` and the last election was on schedule, else 0.
- D_perf = σ(4·(g − ḡ) − 3·(π − π̄) − 2·(u − ū) − 3·shortage), using WS-03 stress indicators with EMAs (τ = 60).
- D_trad = (1 − exp(−age/240))·(0.5 + 0.5·s̄_clergy), where s̄_i = Σ_f q_fi·s_f.
- D_ideo = 1 − Σ_f c_f·‖i_f − e‖_salient / (2·√(n_salient)).

**Unrest** R ∈ [0, 1]: R ← R + (R* − R)/6. R* = clamp((1 − ψ)·(1 − 0.5·L)·Σ_f h_f·μ_f·max(0, −A_f) + 0.1·rs + X_ann, 0, 1), where rs = `rebel_support` (previous tick, P-04-D6) and X_ann the annexation term below; each is a labeled breakdown term. Repression is ψ = min(0.6, ψ_law + 0.1·(internal security/GDP)/0.01)·s̄_security [D]: repression works only through a loyal security apparatus.

**Corruption** K ∈ [0, 1] (output to WS-03): K ← K + (max(K_target, K_floor) − K)/36. K_target is set by `SetSpoils`. K_floor = 0.6·(1 − capacity), capacity = clamp(0.4·(enforcement/GDP)/0.01 + 0.3·judicial independence + 0.3·s̄_bureaucracy·(1 − q_C,bureaucracy), 0, 1) [D]. The player can raise corruption at will but lower it only as fast as state capacity allows. When rents fall, coalition factions lose prṽ through the adaptation term, which mirrors TI's elite unhappiness when spoils fall below corruption [V: [TI wiki, CP](https://hoodedhorse.com/wiki/Terra_Invicta/CP)].

**Coup hazard** for each faction with κ_f > 0 that isn't purged (G-10):
ℓ_f = −10 + 3·(−Λ_f) + 6·κ_f + 2·R + 2·(1 − L) + 0.5·H − 4·χ + crisis terms   (constants tuned in M2(c), G-14; retune against the coupled economy after M2(a) freezes, G-31, POAM #112)
H counts past coups, each decaying with τ = 120 months: the coup trap [V: [Wikipedia, Coup d'état](https://wikipedia.com/wiki/Coup)]. χ ∈ {0, 0.5, 1} is the civil-military law. *Crisis terms* are the active additive shifts: regime crisis + ln 3; succession window + ln(window_mult) (coups only); **transition and consolidation** + ln(1 + (D/D_g)²)·e^(−t_c/τ_c) (v0.5, below); decree aftermath + ln(1 + 2D). Factions are evaluated in content-ID order, and at most one coup happens per tick.

**Transition risk is convex in D (v0.5, G-16).** During a reform's transition (t_c = 0), the shift is ln(1 + (D/D_g)²) with D_g = 0.7 [D]. For the following 3τ_c months (τ_c = 60 [D]) it decays as e^(−t_c/τ_c), where t_c counts months since the transition ended. This **consolidation window** follows every ratified reform, decree reform and extrication. A coup that succeeds inside the window restores the previous rules instead of installing the default `coup_constitution`: the counterswing. Convexity makes gradual change cheaper: three steps of D/3 add far less hazard than one step of D. The anchors are that partial democracies are the most volatile regime category [V: [Epstein et al. 2006](https://www.hks.harvard.edu/centers/cid/publications/faculty-working-papers/democratic-transitions)], and that reversal risk is concentrated early and has been underestimated [V: [Svolik 2008](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/E3963766F74CC6CF2AEE2F5B883139F4/S0003055408080143a.pdf/authoritarian_reversals_and_democratic_consolidation.pdf)]. In M2(c) S10, a forced hegemonic-to-parliamentary reform done in one step (D = 0.88) is reversed in 54% of runs within 20 years, against 29% for three steps of 0.29 (G-27).

**Coup resolution.** The plotters are the initiator plus every coercive faction with Λ < 0. P_success = K_p^1.5 / (K_p^1.5 + (K_l + 0.5·ps + 0.8·L)^1.5) (0.8 tuned, G-14), where K_p and K_l are the plotters' and loyalists' coercion and ps = `patron_support` (v0.6, P-04-D1: the patron's forces back the regime; ps = 0 without a `Patronage` clause). The target is about half of attempts succeeding [V: 457 attempts 1950–2010, about half successful, [Wikipedia citing Powell & Thyne](https://wikipedia.com/wiki/Coup)].
- Success → institutions := the plotter faction's `coup_constitution` (default `military_junta`), or the previous rules inside a consolidation window. C is re-formed from the plotters plus factions with Λ > 0. L := 0.25; H += 1; age := 0; plotters get a honeymoon of grv +0.3 (decays τ = 24; G-6, which stops coup cascades); shock {output_loss 0.02}.
- Failure → plotters are **purged** for 24 ticks: coercion × 0.5, they can't plot, and their grievance is set to min(grv, −0.3), which doesn't stack (G-10). H += 1; L += 0.02. Failed coups tend to strengthen autocrats [V: same source].

**Negotiated extrication (v0.5, G-13).** A preset with an `extrication_constitution` has a monthly hazard of a negotiated exit (for juntas, a return to the barracks):
ℓ_ext = −8.5 + 2·(1 − e^(−age/60)) + 1.5·(1 − D_perf) + 1·(1 − L)   [D]
The age ramp is the officer corps' growing factionalization. Military regimes, unlike personalist dictators, mostly end in democratization, and their transitions trace to splits within the military [V: [Geddes, Frantz & Wright 2014](https://bpb-us-e1.wpmucdn.com/sites.psu.edu/dist/0/12570/files/2014/06/GeddesFrantzWrightAR.pdf); [Geddes 1999](https://edisciplinas.usp.br/mod/resource/view.php?id=2516605)]. An exit applies the target as a ratified reform with D = the preset distance (§4.9 step 3): elections seat the new legislature and form the government, and the consolidation window follows, so a later coup can restore the junta. Extrication is drawn after coups and revolutions, and only if neither happened that tick. A coup within a junta that installs another junta is a leadership change, not a regime change: the duration band (§7.2) counts regime spells, and about 45% of autocratic leadership changes since 1946 changed the regime [V: [Geddes & Wright, Autocratic Breakdown and Regime Transitions](https://www.vanderbilt.edu/csdi/events/Geddes927.pdf)].

**Revolution hazard:** ℓ_rev = −9.2 + 6·R + 2·(1 − L) − 3·κ_loyal + 2·rs + crisis terms (−9.2 tuned, G-14), where κ_loyal = Σ_f κ_f·1[Λ_f ≥ 0] + 0.5·ps. Success P = min(1, (1 + 0.5·rs)·R / (R + κ_loyal + 0.1)).

**Foreign backing (v0.6; P-04-D1, P-04-R1 with the P-04-D6 form) [D].** `patron_support` ps (WS-06: the patron's choice up to the `Patronage` cap; colonial administrations and other subjects get it from their start `Patronage`) adds the patron's coercion to the loyal side, so it both deters and defeats coups and revolutions. `rebel_support` rs (WS-06 §4.14: summed over supporters, capped at 1) is its mirror: it feeds unrest (+0.1·rs), the revolution logit (+2·rs) and revolution success (×(1 + 0.5·rs)). At rs = 1 the logit term equals +0.33 unrest (the 6·R coefficient) and multiplies a small attempt hazard by e² ≈ 7.4 [V: computed]; with success × 1.5 a full program raises a small revolution probability about elevenfold. At the neutral baseline (e^−9.2 ≈ 1·10⁻⁴ a month) that is still rare, so rebel support pays only against regimes already in trouble, which is the intended reading of D-4. A failed coup or revolution while ps > 0 emits `PatronIntervened { patron, client }` (WS-06 relations −0.1). A successful revolution emits `RegimeChanged { cause: Revolution, backed: rs > 0 }`; in a colonial administration it is `IndependenceDeclared` (§4.12). Both supports are `Tracked` with one term per supporter or patron.

**`revolution_odds` (v0.6, P-04-D6).** A pure function for the WS-06 AI (§3.3): the §4.12 macro revolution hazard on an observer's believed (L̂, R̂, Σ̂) and the target's public preset (its macro intercept), with κ_loyal := `macro_military_share`·1[Σ̂ ≥ 0] + 0.5·ps and the given rs; it returns the monthly probability. It draws nothing and reads no truth.

**Foreign-policy legitimacy (v0.6, P-04-D3, P-04f) [D].** L impulses, each a labeled `events` term: backing down in a crisis (WS-06 `BackDown` or a missed deadline) L −= min(0.15, a_x) with a_x WS-06's audience cost; ceding territory L −= 0.1 × the ceded share of region value; a lost war (a peace that cedes territory or accepts `Regime`/`Align` terms) L −= 0.05 more; a won war (the other side cedes) L += 0.03. `NuclearUse` by x: L_x −= 0.05·(1 + 1[`elected_executive`]); any `NuclearTest` or `NuclearUse` activates the Disarmament Movement (§6.2).

**Imposed regime change (v0.6, P-04-D4; WS-06 §4.7.8).** WS-04 reads `dip.regime_changes` in R5 of the tick WS-06 wrote them and applies each as a forced reform, like a coup:
- `Impose { preset }`: `prior` := current institutions and laws (one snapshot; a later imposition overwrites it); institutions := the preset; C := the minimal winning set of factions ordered by distance from the imposer's public ethics center (the collaborators); L := 0.2, no honeymoon; age := 0; the transition shift with D = the preset distance, then the consolidation window. A successful coup inside the window restores `prior` (the counterswing), and the imposer's `Patronage` gives ps against it. Macro: institutions := the preset, Σ := −0.3, L := 0.2.
- `Restore`: institutions and laws := `prior`; L := 0.5; the coalition nearest `prior`'s coalition ideal forms and gets the honeymoon (+0.3); `prior` is cleared. With no snapshot it is a no-op (WS-06 rejects such a term first).
- Each emits `RegimeChanged { cause: Impose | Restore }`. At most one irregular change per polity per tick (GOV-059): an imposition is applied before the hazards are drawn and suppresses them that tick.

**Annexation unrest (v0.6, P-04-D5; WS-06 §4.7.9).** On `absorbed` (y, x): X_ann,x += k·pop_y / pop_x,new with k = 0.2 for a unification pair and 0.5 otherwise [D]; X_ann decays as e^(−1/120) per month and is stored in `annex_unrest`. Macro: R* gains the same term.
- Success → the revolutionary faction is argmax_f h_f·μ_f·max(0, −A_f); institutions := its `revolution_constitution`; C is formed from the factions nearest its ideal; the revolutionaries get the honeymoon; L := 0.4; age := 0; shock {capital_loss 0.10, output_loss 0.08, decay 12} [D].
- Failure → R × 0.5, L − 0.1, grv −0.2 for factions with A < 0.

Coups and revolutions are forced reforms (§4.9).

### 4.7 Institution effects, political capital, ethics, vetoes

| Institution | Effect (TI-style), scaled by weight W_i and controllers' support s̄_i |
|---|---|
| Executive | PC income; discretion band (§3.2); decree if `decree_powers` |
| Legislature | budget/law veto where scoped; vote clout for elections |
| Judiciary | reform/law veto where scoped (constitutional review enforces the ethics box); capacity term in K_floor via judicial independence |
| Bureaucracy | corruption capacity (§4.6); compliance (§4.10) |
| Security | coercion in coups and revolutions; repression effectiveness |
| Media | legitimacy; Unity effectiveness; `stat_bias`; intel noise |
| Industry | power; budget/law veto in corporatist presets |
| Oligarchs | power; flight amplification (§4.10); veto in oligarchic presets |
| Clergy | traditional legitimacy; law veto in theocracies |

**Political capital** P ∈ [0, 100]: income 4·(Σ_{f∈C} c_f·s_f / θ)·(0.5 + L)·(0.5 + W_exec/0.4) per month [D]. Costs [D]: law change 10 per option step; `FormCoalition` 15; `ProposeReform` 10·D + 1 per month; `AuthorizeOverride` 20 and L − 0.05; `SetUnity` 2 per intensity per month; `Supplemental` 5 per 1% of GDP; v0.6: `DeclareWar` 10, `Mobilize { General }` 10, `NuclearTest` 5, `SetConscriptionTerms` 5, `JoinWar` under casus foederis and `NuclearRelease` 0. Every cost is multiplied by (1 + 0.25·n_veto). Tax changes inside the band and the annual budget cost no PC: they are gated by ethics and vetoes and move approval directly (OQ-G3 closed).

**Ethics.** An order is *unconstitutional* if it would push any axis outside [e_a − h_a, e_a + h_a] or use a forbidden instrument or law option. Changing ethics requires a reform. The ruling class is whoever controls the vetoing institutions.

**Vetoes.** Institution i with scope s approves a change iff Σ_f q_fi·(ΔU_f + λ_i·1[f∈C]·Λ_f·u_s) ≥ −τ_i, with τ_i = 0.005 by default (G-19: at the earlier scale vetoes never bound). ΔU_f is the ideology change from the proposed axes, plus the projected material change for `EnactBudget` (from `econ::project`), plus ΔU^ref for reforms, plus ΔU^war for `DeclareWar` (§3.4, v0.6). λ_i is party discipline: 1.0 for parliamentary legislatures, 0.6 for semi-presidential and 0.3 for presidential ones [D] (the Linz contrast [R]). The party-state bureaucracy of `single_party` and `hegemonic_party` has λ = 0.8 on its reform veto (v0.5). A block names the institution. An override needs `decree_powers`.

### 4.8 Unity program

`SetUnity { intensity ∈ {0, 1, 2, 3} }` costs 2·intensity PC per month. With media effectiveness m = 0.3 + 0.7·q_C,media (state media amplifies, a free press damps):
- L* += 0.05·intensity·m;
- R* × (1 − 0.1·intensity·m);
- each faction's salient ideals move toward the coalition ideal at 0.001·intensity·m per month.

This is "consolidation of factions and legitimacy" as an action with a running cost.

### 4.9 Reform

The target is a full `Institutions` value. Distance D = Σ_j weight_j·|z_j^new − z_j| / range_j, with content weights; institution weight vectors count by L1/2.

1. **Deliberation.** Progress starts at π = 0 and moves by π += 0.08·(Sup − θ_r)/max(D, 0.25) per tick. Sup = Σ_f c_f·σ(3·ΔU^ref_f/u_s), where
   ΔU^ref_f = 0.1·ln((ĉ_f + ε)/(c_f + ε)) + Δide_f + k_s·1[f∈C]·ΔH + λ_C·1[f∈C]·Λ_f·u_s,   ε = 0.01 (G-17).
   - **ĉ_f** is the *expected* clout under the target rules on the current keys, so factions that would lose power oppose. If the target is `Elected`, the coalition keeps the executive only with probability p_keep = Φ((V̂ − θ_new)/σ_w). Here V̂ = Σ_f c^v_f·π_f is the expected vote under the new franchise at current approvals and σ_w = 0.10 [D]. With probability 1 − p_keep the executive passes to the opposition in proportion to its c⁻. This is the "strength to concede" term: a coalition that expects to keep winning loses little by democratizing.
   - **ΔH** is the survival term: the annual probability of an irregular exit (coups plus revolution) now, minus the same probability with legitimacy at the target's steady state L* and the target's civil-military law. k_s = 0.5 [D]. It's the Acemoglu–Robinson motive, reform to avoid removal. It's small at baseline hazards and large under threat.
   - **λ_C** is the preset's `party_discipline`. A disciplined party whose members are loyal (Λ > 0) follows its leadership's reform even when it costs them clout. A weak party (Λ < 0) resists, Slater and Wong's "embittered autocrats".

   A backlash hazard σ(−5 + 3R) per tick sets π −= 0.1.
2. **Ratification** at π ≥ 1: every institution with `reform` scope must approve (§4.7).
3. **Transition** lasts T = ⌈6 + 12·D⌉ ticks. The parameters apply at the end of the ratifying tick's R5, and elections under the new rules re-seat the legislature. L −= 0.15·D; age ← age·(1 − min(1, D)); losers get grv = 0.4·ln(c_new/c_old). The convex transition shift applies for T ticks, then the consolidation window (§4.6).

**Taiwan check (G-16) [V].** Sean asked to test the reform model against Taiwan. The KMT democratized from strength, not weakness. Its leaders expected to keep winning, conceded because there was "no real threat to the party's political dominance", and kept winning elections afterwards [V: [Slater & Wong via Democracy Paradox](https://democracyparadox.com/2022/05/26/the-democratization-of-taiwan); [Princeton UP](https://press.princeton.edu/ideas/making-democracy-with-autocrats-east-asias-past-chinas-future)]. The party's domestic strength was matched by international weakness [V: [Chin & Rector 2025](https://public-pages-files-2025.frontiersin.org/journals/political-science/articles/10.3389/fpos.2025.1631545/pdf)]: the U.S. broke relations in December 1978, after the UN seat was lost in 1971 [R] [V: [Taipei Times](https://www.taipeitimes.com/News/local/archives/1999/12/31/0000017830)]. The change was **staged over a decade** [V: [Queen's CSDD timeline](https://queensu.ca/csdd/sites/csddwww/files/uploaded_files/publications/wps/Democratization_Taiwan_Bckgrnd_Research.pdf)]:
- the Kaohsiung Incident (1979) unified the opposition;
- the DPP was founded in 1986 and tolerated;
- martial law was lifted in 1987;
- the first comprehensive National Assembly elections were held in 1991;
- full legislative elections followed in 1992 and the first direct presidential election in 1996 [R].

**How the model maps it:**
- strength → p_keep and λ_C;
- derecognition → low L, which raises ΔH;
- staging → laws first (press, assembly, internal security are §6.3 laws, not reforms), then small institution steps. Each step loses the party apparatus little, and the convex transition risk rewards the sequence.

**What M2(c) S10 shows** (hegemonic party → parliamentary republic):
- One step (D = 0.88) gets support 0.38 at a Medium start and 0.47 at a High start, below θ_r = 0.6.
- In three steps from a High start, support is 0.63, and 19% of runs ratify the first step within 12 years.
- Natural democratization of an oligarchy still stalls, in ≥ 99% of S4 runs. Oligarchies concede under threat (ΔH), which the neutral baseline rarely produces. A persistent legitimacy shock adds little support (0.38 → 0.39), because coup-prone members leave the coalition as hazards rise. This is the intended reading: peaceful reform is possible for strong, disciplined regimes that go step by step, and otherwise it needs the player, decree or a crisis.

Failure modes: **stall** (π ≤ 0 after ≥ 6 ticks, or Sup < θ_r for 12 consecutive ticks) and **veto** both end in collapse with L −= 0.03·D and the PC lost. **Backlash** causes setbacks and raised hazards.

**Decree reform** applies immediately: L −= 0.2 + 0.2·D; controllers of institutions that would have blocked get grv −0.2; logits + ln(1 + 2D) for 24 ticks; age := 0. The consolidation window starts at once.

**Custom governments.** Any `Institutions` value that passes validation (GOV-002) can be a target. The player composes a government parameter by parameter (franchise, ρ, institution weights and vetoes, succession, ethics, CBI). Presets are only starting points.

### 4.10 Outputs to WS-03 [D]

- `invest_sentiment_f` = clamp(A_f − 0.5·R, −1, 1)
- `labor_militancy_f` = max(0, −A_f)·μ_f·u_law, with u_law = 1 / 0.6 / 0.2 for free / regulated / banned unions (banning moves Oppression and raises R*)
- `flight_propensity_f` = clamp(0.5·max(0, −A_f) + 2·p_rev,12m + 0.3·1[transition], 0, 1)·(0.5 + W_oligarchs/0.2·0.5)
- `compliance_f` = clamp(0.5·A_f + 0.5·(2L − 1), −1, 1)·(0.5 + 0.5·s̄_bureaucracy)
- `stat_bias` = 0.3·(1 − accountability), accountability = 0.4·φ_eff + 0.3·(1 − q_C,media) + 0.3·judicial independence, with φ_eff = φ if `Elected`, else 0
- `cbi`, `corruption` = K, band, price-control legality, laws, shocks as in §3.2

### 4.11 Lobbies (link to WS-06)

φ_fj = clamp(φ⁰_fj + 0.8·(0.5 − d_fj) + 0.5·arms_fj·1[military or Industry-controlling f] − 0.8·threat_j, −1, 1). Here d_fj is the normalized distance between f's salient ideals and j's public ethics center, and φ⁰ is setting content. A pro-lobby forms from factions with φ ≥ 0.4 and an anti-lobby from factions with φ ≤ −0.4; a lobby exists if its members' clout ≥ 0.1. Its pressure is Π_j = Σ_members c_f·φ_fj. At most 5 lobbies per polity (largest |Π_j|) [D]. WS-06 reads Π_j, and alignment feeds back through for_f (V3 lobby precedent [V: m1-findings §2.1]).

### 4.12 Macro tier and start state

**Macro.** `GovSummary` carries institutions, laws, L, R, K, Σ, H, age, coalition ideal and ρ for every tier. Σ ← Σ + (Σ* − Σ)/12 + N(0, 0.02), where Σ* = clamp(0.2 + 3·(g − ḡ) − 2·(π − π̄) + 0.4·(L − 0.5) − 0.5·1[war] − 0.3·K, −0.95, 0.95) [D]. L, R and K follow §4.6 with Σ in place of the faction sum (R* uses 0.8·max(0, −Σ)). The coup hazard uses Λ := Σ and κ := `macro_military_share`, plus a **per-preset intercept** on the coup and revolution logits and a per-preset coup success probability. These are fitted to the high-fidelity S1 rates (G-18, `macro_offsets.ron`; GOV-092). Incumbents lose elections if σ(3Σ) + ε < θ. Macro polities change regime only through coups, revolutions, extrication (the same hazard as high fidelity) and WS-06 impositions (OQ-G6 closed; extrication added in v0.5, impositions in v0.6). Macro foreign backing (v0.6): coup and revolution success × (1 − 0.5·ps); revolution success × (1 + 0.5·rs), capped at 1; the revolution logit + 2·rs; R* + 0.1·rs + X_ann.

**Colonial administrations** (WS-08a subjects) run macro only. A successful revolution emits `IndependenceDeclared`; WS-06/WS-08a change the relation, and the polity adopts its `independence_constitution` (§4.1: preset plus overlays, then the consolidation window) at L := 0.4 like any revolution. **Coverage (v0.6, P-04-R1, P-08a-R1, D-5, D-15):** this path is the same for all 16 `ColonialAdministration` polities in DATE [V: `content/settings/date/start.ron`, 16 of 55], the 8 latent colonial polities of WLD-026 included. A grouped latent polity (Temasir, Outremer) is one polity with one hazard, so it wins independence whole; its federal or confederal form is an overlay in its `independence_constitution` (§6.1a, §6.1b), applied only at independence, because a macro colonial administration has no use for a regions institution. Patron and rebel support act on colonial revolutions as above: the metropole's `Patronage` props the administration, and a rival's rebel support is the Core proxy-war path to decolonization (D-4). No new mechanic is needed.

**Tier switch.** Demotion copies the summary. Promotion builds factions from the content template and keys from WS-03 `disaggregate`. It then adds one uniform shift Δ to every U_f, found by bisection, so that Σ_f c_f·tanh((U_f + Δ)/0.10) equals the macro Σ within 1e-9, and forms C greedily. L, R, K, Σ and H are conserved within 1e-6; institutions and laws exactly; `prior` and `annex_unrest` are all-tier fields and carry over unchanged (v0.6).

**Start state (WS-08a §3.5: WS-04 is primary owner of `government` and `stability`).** `archetype_map.ron` maps each of the 8 `Government` variants to exactly one preset. `stability` bands VeryLow…VeryHigh map to L₀ ∈ {0.20, 0.35, 0.50, 0.65, 0.80} and Σ₀ ∈ {−0.4, −0.2, 0, 0.2, 0.4} [D]. Σ₀ is applied by the same uniform-shift solve. A preset's content may add per-polity overrides in WS-04's own content (WLD-021).

### 4.13 Tracked variables and RNG

**Tracked:** per faction: clout, vote clout, coercion, U (all terms), A, Λ. Per institution: weight, control shares, s̄_i. Per polity: eight axes, L, R, K, P, Σ, ρ, S_people, W_people, coalition clout, coup probability per coercive faction, revolution probability, reform progress, lobby pressures, the four behavior outputs per faction. v0.6: patron support, rebel support (one term per supporter), annexation unrest. That is ≈ 160 `Tracked` values per high-fidelity polity with ≈ 10 terms each ≈ 65 KB [D], inside the WS-02 budget.

**RNG:** tag `"gov"`, entity = polity ID; purposes: election noise, succession, coup (base + faction index), coup resolution, revolution, revolution resolution, reform backlash, macro Σ noise, extrication (v0.5; a new purpose, so the existing streams are unchanged). v0.6 adds no purpose: foreign backing changes probabilities, not draws; impositions are deterministic. **Worldgen (P-04-A1):** WS-04 makes no worldgen draws (the start state is the deterministic §4.12 mapping and shift solve); if one is ever added, it uses `WorldgenRng::stream` with tag `"gov"` (WS-02 §3.4).

## 5. Requirements

Tier per `docs/specs/README.md` § Tiering: Core rows SHALL, Full rows SHOULD. Core 84 · Full 2 (GOV-017, GOV-078). Merged in v0.6: GOV-063 into GOV-076 (ID retired). New in v0.6: GOV-017, 037, 038, 047–049, 068, 069, 082–084, 099. New in v0.7: GOV-100 (Core, `gate_preview`).

| ID | Requirement | Acceptance criterion (testable) | Trace | Tier |
|---|---|---|---|---|
| **Institutions & government type** ||||
| GOV-001 | A government type SHALL be the §4.1 parameter set, loaded from content; presets SHALL be data. | A content-only government type not among the presets loads and runs 12 ticks; CI grep finds no preset or institution ID in `crates/*/src/`. | P-6, SYS-007 | Core |
| GOV-002 | Institution parameters SHALL be validated for range and consistency, reporting all errors in one pass. | Fixture with exactly 5 errors (ρ = 0; institution weights sum 0.9; legitimacy weights sum 0.9; `Elected` with franchise `None`; a veto scope on a zero-weight institution) reports exactly those 5, naming file and field. | P-6, ARC-051 | Core |
| GOV-003 | Any valid parameter set SHALL be playable. | Property test: 1,000 seeded random valid `Institutions` each run 120 ticks on the test scenario with the econ stub: no panic, every gov `f64` finite, Σ_f c_f = 1 ± 1e-9 and Σ_f q_fi = 1 ± 1e-9 every tick. | SYS-001, R-2 | Core |
| GOV-004 | S_people, W_people and ρ SHALL be derived and displayed. | 3-key fixture: values equal closed forms within 1e-12 for each franchise variant. | P-3 | Core |
| GOV-005 | `cbi` SHALL change only through reform, coup, revolution or imposition, and SHALL reach WS-03 the next tick. | No other order changes it; after a ratified reform the econ stub sees the target value at t + 1. | §3.2 | Core |
| GOV-006 | Institution control SHALL follow the §4.2 rules, including law overrides. | Fixture with one faction per rule: q matches hand values within 1e-12; switching the press law from free to censored makes media control equal coalition control; K = 0.5 mixes bureaucracy 50/50. | P-8, SYS-004 | Core |
| GOV-007 | Clout SHALL be Σ_i W_i·q_fi, with executive control computed in a second pass. | Fixture: c⁻, executive shares and c match the formulas within 1e-12; removing a faction from C moves exactly W_exec of clout. | P-3 | Core |
| GOV-008 | Institutions with no active controllers SHALL spread their weight pro rata. | Fixture with no clergy-tagged faction: the clergy weight is spread and Σ c_f = 1 within 1e-12. | R-2 | Core |
| GOV-009 | The `regions` institution SHALL follow the `Territorial` rule, and the `federal` and `confederal` overlays SHALL apply to any preset (v0.5; confederal v0.6). | Fixture: regions control matches Σ m·pop·(1 + γ·1[agri]) within 1e-12, mixed with coalition share by φ; overlay on each preset moves exactly w from executive and legislature pro rata and adds a regions reform veto; a unitary preset has W_regions = 0 and identical results to v0.4 rules. Batch (S11): federal parliamentary and presidential presets stay in the democracy band. `confederal` (v0.6) moves 0.30 and adds `budget` and `reform` scopes for regions. | Sean v0.5, P-6 | Core |
| **Factions** ||||
| GOV-010 | Factions, membership selectors and activation conditions SHALL be content. | Adding a faction file adds a faction with no code change; a dormant faction is zero-membership until the first tick its condition holds. | P-6, P-8 | Core |
| GOV-011 | Membership SHALL allow split shares, conserve headcount, and be published to WS-03. | Property test: m_fk ∈ [0, 1], Σ_f m_fk ≤ 1, Σ_f h_f + apolitical = 1 within 1e-12; `FactionEconBehavior.membership` equals m_fk exactly. | P-8, WS-03 §2.4 | Core |
| GOV-012 | Navy and Aerospace SHALL activate and deactivate on personnel share with hysteresis. | Stub personnel ramp: Navy appears the first tick its share ≥ 0.15, persists down to 0.10, disappears below; its members return to Military; headcount is conserved throughout. | OQ-G2 | Core |
| GOV-013 | Oligarch control SHALL follow who sits in the economy's top bins (reworded v0.6, G-32). | Under `oligarchic_republic` with the econ stub: shifting top-bin (≥ 18) income from Capital to Wage keys, bin totals fixed, strictly lowers Industrialists' oligarch control and raises Professionals' and Technocrats' (M2(c) G-32: 0.41 → 0.39); raising the top-decile wealth share 0.3 → 0.5 at fixed composition moves any faction's oligarch control by < 0.01 (G-24); with W_oligarchs = 0, neither change moves clout except through income-based bases. | P-8 | Core |
| GOV-014 | Coercion SHALL come from WS-11 personnel × readiness × weight. | Fixture: κ_f equals the hand computation within 1e-12; Σ κ_f = 1 when any personnel > 0. | §3.3 | Core |
| GOV-015 | Ideal drift and Unity pull SHALL be bounded and follow §4.2/§4.8. | A faction held at A = −0.5 for 240 ticks moves monotonically away at δ·0.5 per tick until clamped; with Unity intensity 3 and m = 1, a faction at A = 0 moves toward the coalition ideal at 0.003 per tick; all ideals stay in [−1, 1]. | P-3 | Core |
| GOV-016 | Each faction SHALL have 2–3 salient axes. | Validation rejects a faction with 1 or 4 salient axes; ideology terms are nonzero only on salient axes. | Sean v0.2 | Core |
| GOV-017 | Factions SHOULD carry display fields `color` (hex) and `glyph` (one letter), unique per polity (v0.6, P-04-U1). | Validation rejects a duplicate color or glyph among one polity's possible factions and a glyph that isn't one letter; absent fields default to palette order by content ID and the first unused letter of the name. | WS-09 §6 | Full |
| **Policy space** ||||
| GOV-020 | There SHALL be eight content-defined axes computed as p_a = tanh(Σ M(x − x⁰)). | Fixture map: each axis equals the closed form within 1e-12; axis count and names come from `axes.ron`. | P-6 | Core |
| GOV-021 | Every instrument (budget line, tax and regulation value, law option, Spoils, institution parameter) SHALL have a map row and a channel. | Fixture missing one row and one channel reports exactly 2 errors naming them. | P-8 | Core |
| GOV-022 | Axis breakdowns SHALL have one term per contributing instrument. | ARC-041 tolerance via the squash rule; every nonzero M_ax·(x − x⁰) appears, labeled. | SYS-004 | Core |
| **Utility & selectorate** ||||
| GOV-030 | U_f SHALL be the sum of the §4.4 terms, each a labeled breakdown term. | Hand fixture: every term and the total match within 1e-12. | SYS-004 | Core |
| GOV-031 | The material term SHALL come from `EconOutcomes` and decompose exactly. | Stub raising one key's eff_tax_rate changes mat only for factions with core weight on that key; the "tax" term equals the core-weighted change; Σ terms = mat within 1e-12. | P-8, WS-03 §2.4 | Core |
| GOV-032 | Expectations SHALL adapt as specified. | A permanent public-goods step gives pũb at 360 months = 0.3 × the initial jump within 1%. | R-2 | Core |
| GOV-033 | Rents SHALL dilute with W and reach only the coalition. | Doubling ρ halves prv_f for every coalition faction within 1e-12; non-coalition prv = 0; rents never appear in mat. | m1 §2.2, §3.2 | Core |
| GOV-034 | Loyalty SHALL secure only (1 − ρ) of private goods. | Fixture with every other term zero (ω = 0, b = 0): atanh(Λ_f)·0.10 = (1 − ρ)·prṽ_f within 1e-12. | m1 §2.2 | Core |
| GOV-035 | The rents/public-goods trade-off SHALL emerge by regime (revised v0.5, G-15). | At each preset's default start with K = 0.05, add 0.1% of GDP as rents vs. as public spending. Survival support (non-electoral: Σ_C c_f·s_f; electoral: expected V) rises more from rents for `single_party`, `personalist`, `military_junta`, and more from public goods for `parliamentary_republic`, `presidential_republic`, `constitutional_monarchy`. A coalition-size sweep (S3) shows a W band in which rents win (`gov_035_selectorate_tradeoff_small_W`). | m1 §2.2, P-8 | Core |
| GOV-036 | A, Λ, axes and probabilities SHALL use the squash rule. | ARC-041 tolerance for each after 120 ticks; term signs equal the underlying term signs. | SYS-004 | Core |
| GOV-037 | Inflation incidence SHALL reach factions through WS-03's `inflation_loss`, counted once inside `real_disp_income` (v0.6, G-33). | Stub raising `inflation_loss` on bins 6–14 by 5% of disposable income (with `real_disp_income` lower by the same, §3.2 item 6) lowers mat for factions with core weight there by exactly the core-weighted change, as the `inflation` breakdown term, with Σ terms = mat within 1e-12; keys with `inflation_loss` 0 are unchanged (port of the M2(c) `g24_inflation_incidence_reaches_keys` check). | G-33, WS-03 §2.4 | Core |
| GOV-038 | Shortage under price controls SHALL appear as its own material term (v0.6, WS-03 P-04-E1). | Stub with the shortage index o rising 0 → 0.10 over 12 months and every key's `real_disp_income` deflated by (1 + o): each faction's `shortage` term equals −ln(1.10) within 1e-12, the residual term is unchanged from the o = 0 run, and Σ terms = mat within 1e-12. | WS-03 §2.4, §3.12, F-36 | Core |
| **Coalition, elections, succession** ||||
| GOV-040 | Coalition formation SHALL be validated (θ on c⁻, Λ ≥ −0.1, PC). | `FormCoalition` failing each check gives a rejection event and no state change; a valid one costs exactly the PC in §4.7. | ARC-022 | Core |
| GOV-041 | Members SHALL leave after 3 ticks below −0.3. | Departure event at tick 3, not before; a recovery at tick 2 resets the count. | P-3 | Core |
| GOV-042 | Minority governments SHALL trigger the §4.5 consequences. | Electoral with `early_elections`: early election 3 ticks after falling below θ; without it, no early election. Non-electoral: logits + ln 3 and PC income 0 until re-formed. | §4.5 | Core |
| GOV-043 | Elections SHALL follow §4.5 and form opposition coalitions deterministically. | With σ_ε = 0 (test override): V matches within 1e-12; new C equals the hand-built greedy result; φ = 0 never loses; ties by content ID. | P-4 | Core |
| GOV-044 | Unhappier electorates SHALL remove incumbents more often. | Batch 500 runs × 4 elections at mean approval −0.3, 0, +0.3: P(loss) strictly decreasing, adjacent levels > 3 SE apart. | §4.5 | Core |
| GOV-045 | Succession events SHALL occur at 1/μ with the window multiplier. | 10,000 seeded draws: mean interval within 3 SE of μ; logits in the window exceed baseline by ln(window_mult) exactly. | §4.5 | Core |
| GOV-046 | Presets with an `extrication_constitution` SHALL exit by the §4.6 negotiated hazard (v0.5). | Analytic fixture: ℓ_ext matches within 1e-12; an exit applies the target with D = preset distance, transition and consolidation; no extrication in a tick with a coup or revolution; a preset without the field never extricates. | G-13 | Core |
| GOV-047 | Patron and rebel support SHALL enter coup and revolution hazards, success and unrest per §4.6 and §4.12 (v0.6, P-04-D1, P-04-R1). | Analytic fixture at ps = 0.4, rs = 0.5: ℓ_rev, κ_loyal, R*, coup and revolution P_success (high fidelity and macro) match the formulas within 1e-12, each with a labeled term; ps = rs = 0 reproduces the v0.5 values exactly; a forced failure with ps > 0 emits `PatronIntervened`; a forced success with rs > 0 emits `RegimeChanged { backed: true }`, and in a colonial administration `IndependenceDeclared`. | D-4, WS-06 §4.14 | Core |
| GOV-048 | WS-06 `Impose` and `Restore` regime changes SHALL apply in R5 of the same tick as forced reforms with a `prior` snapshot (v0.6, P-04-D4). | Fixture: `Impose { military_junta }` at tick t sets `prior`, the institutions, the hand-built collaborator coalition, L = 0.2 and age 0 at the end of R5 of t, and no coup or revolution is drawn that tick; a forced successful coup inside the consolidation window restores `prior`; `Restore` restores institutions and laws, sets L = 0.5 and clears `prior`; `Restore` with no snapshot changes nothing; macro: Σ = −0.3, L = 0.2. | WS-06 §4.7.8, OQ-D2 | Core |
| GOV-049 | Annexation SHALL raise the annexer's unrest by the §4.6 decaying term (v0.6, P-04-D5). | Absorbing a polity of 20% of the annexer's new population gives X_ann = 0.10 (0.04 for a unification pair) at the tick and × e^(−n/120) after n ticks within 1e-12, labeled `annexation` in R*. | WS-06 §4.7.9 | Core |
| **Legitimacy, unrest, corruption, crises** ||||
| GOV-050 | Legitimacy SHALL be a stock driven by the weighted sources. | Each single source weight = 1 converges to D_src within 1e-3 after 240 ticks; `stock` breakdown with one flow per source plus events and Unity. | SYS-004 | Core |
| GOV-051 | Unrest SHALL be a stock; repression SHALL work only through loyal security. | ψ_law 0.6 with s̄_security = 1 scales R* by 0.4 within 1e-12; with s̄_security = 0.5, by 0.7; the repression law changes p_Opp by its map entry. | §4.6 | Core |
| GOV-052 | Corruption SHALL move toward max(target, floor) and be exported. | Fixture: K follows the stock law within 1e-12; a target below the floor converges to the floor; raising enforcement lowers the floor per formula; WS-03 stub sees K at t + 1. | §3.2, §4.6 | Core |
| GOV-053 | Coup and revolution hazards SHALL be logistic in the §4.6 terms, displayed as monthly probabilities with breakdowns. | Analytic fixture matches each logit within 1e-12; 100,000 draws at p = 0.02 give a frequency within 3 SE. | SYS-004 | Core |
| GOV-054 | Coup outcomes SHALL follow §4.6. | Forced success (test override P = 1): plotter preset applied (or the previous rules inside a consolidation window), L = 0.25, H + 1, plotters' honeymoon +0.3, shock emitted; forced failure: purged factions have coercion × 0.5, can't plot for 24 ticks, and a second failure doesn't lower grievance below −0.3. | §4.6 | Core |
| GOV-055 | Revolution outcomes SHALL follow §4.6, including colonial independence for every colonial administration (latent ones included, v0.6). | Forced success: argmax faction's preset; shock; for a colonial macro polity, `IndependenceDeclared` emitted and the independence preset applied; forced failure: R halved, L − 0.1. Each of the 16 DATE colonial administrations (the 8 latent ones included), forced to succeed, emits `IndependenceDeclared` and applies its `independence_constitution` with overlays (Temasir `federal`, Outremer `confederal`); one without an override adopts `parliamentary_republic`. | §4.6, §4.12 | Core |
| GOV-056 | Past coups SHALL raise coup risk. | States differing only in H = 0 vs. 2 differ in coup logit by exactly 1.0. | §4.6 | Core |
| GOV-057 | Baseline crisis rates SHALL fall in the §7.2 bands. | Batch per preset (nightly, §7.2 batch table: 200 runs × 1,260 ticks × seeds 1/101/202 per high-fidelity preset, 6,600 polity-runs; neutral policy, econ stub): attempted coups and revolutions per polity-year in band (outside transition and consolidation windows; for the democracy band, in runs that start in the preset); **median spell of the start regime** (Kaplan–Meier, a same-preset coup doesn't end a spell) in band; pooled coup success in [0.35, 0.65]. CI smoke (8 runs × 240 ticks per preset) checks finiteness and determinism only. | R-1, R-2 | Core |
| GOV-058 | Governance dynamics SHALL stay bounded. | Same batch: all finite; share of run-months with R > 0.9 < 5% per preset; no faction's A pinned at ±0.99 for > 120 consecutive ticks in > 5% of runs; K never pinned at 1 under neutral policy in > 5% of runs. | R-2, ARC-023 | Core |
| GOV-059 | There SHALL be at most one irregular regime change per polity per tick, in a fixed order. | Coup and revolution logits both +20: exactly one change (coups first, content-ID order). | P-4 | Core |
| **Gating, PC, Unity** ||||
| GOV-060 | PC SHALL accrue and be spent per §4.7; overdrafts SHALL be blocked. | Income matches within 1e-12; two orders affordable alone but not together: the second is `NoPoliticalCapital`. | §3.4 | Core |
| GOV-061 | Ethics SHALL bound policy. | An order moving p_Mil outside the box → `Unconstitutional{Military}`; a forbidden instrument (`price_controls`) → rejected and exported as illegal. | §4.7 | Core |
| GOV-062 | Institutional vetoes SHALL follow §4.7; overrides SHALL need `decree_powers`. | ΔU = −τ_i − 0.01 is blocked naming i; with `AuthorizeOverride` and `decree_powers` it passes and charges PC and L; without `decree_powers` it stays blocked; λ_i = 1 vs. 0.3 changes the outcome in a fixture where coalition loyalty is pivotal. | §4.7 | Core |
| GOV-063 | *Merged in v0.6 into GOV-076* (both: more vetoing institutions, fewer accepted changes). ID retired. | — | — | — |
| GOV-064 | WS-03, WS-05, WS-06, WS-08b/WS-08c, WS-11 and WS-04 SHALL apply identical gates. | For 1,000 random order lists including `Survey`, `DevelopDeposit`, `RequestAcquisition`, `OfferAcquisition`, `RespondOffer`, `SetExportPolicy`, `DeclareWar`, `JoinWar`, `Mobilize { General }`, `NuclearTest` and `NuclearRelease`, the set each owning subsystem rejects equals the set `gate_orders` blocks, and PC charged equals Σ `pc_cost` of allowed orders. | P-4, §3.4 | Core |
| GOV-065 | `EnactBudget` SHALL be scored with `econ::project`; a block SHALL keep last year's budget. | Stub `project` returning a 5% income cut for the legislature's majority faction blocks the draft; the WS-03 stub keeps the old schedule (ECO-050 path). | WS-03 §2.5 | Core |
| GOV-066 | The discretion band SHALL scale with executive weight. | W_exec = 0.1, 0.2, 0.4, 0.8 → band 1, 2, 4, 4 pp; out-of-band `AdjustTax` → `OutOfBand`. | WS-03 OQ-E3 | Core |
| GOV-067 | The Unity program SHALL follow §4.8. | Intensity 2 with censored media (m = 1): L* + 0.1, R* × 0.8, PC −4/month; with free press (q_C,media = 0): m = 0.3. | Sean v0.2 | Core |
| GOV-068 | War, general-mobilization and nuclear orders SHALL be gated per §3.4 (v0.6, P-04-D3, P-04f). | Fixtures: `DeclareWar` with a legislature `war` scope and ΔU^war below −τ is `Veto { legislature }`; the same order under `personalist` passes at PC 10; `JoinWar` honoring a casus foederis costs 0 and ignores `war` vetoes; `NuclearTest` under posture `no program` is `LawForbids`; `NuclearRelease` is never blocked for PC; `Mobilize { General }` costs 10. | WS-06 §3.3, WS-11 §4.11.3 | Core |
| GOV-069 | Crisis and war outcomes and nuclear use SHALL move legitimacy per §4.6 (v0.6, P-04-D3, P-04f). | Fixture: `BackDown` with a_x = 0.08 → L − 0.08, with a_x = 0.3 → L − 0.15; ceding 25% of region value → L − 0.025, plus 0.05 for the lost war; a won war → L + 0.03; `NuclearUse` by an `elected_executive` polity → L − 0.10; each is a labeled `events` term; `elected_executive` is true exactly for presets with `Elected` succession, universal franchise and φ ≥ 0.7. | WS-06 §4.6.4 | Core |
| **Reform & custom government** ||||
| GOV-070 | A reform SHALL be a target `Institutions` with distance D and PC cost. | D matches the hand value within 1e-12; proposal charges 10·D; invalid target → `InvalidTarget`. | §4.9 | Core |
| GOV-071 | Deliberation SHALL use support under the target rules. | ĉ equals clout recomputed under the target (p_keep = 1 for a non-elected target); π increments match within 1e-12; with k_s = λ_C = 0, halving a faction's clout gives it ΔU^ref = 0.1·ln((0.5c + ε)/(c + ε)) + Δide. | §4.9, P-8 | Core |
| GOV-072 | Reforms SHALL fail by stall or veto with §4.9 penalties. | Each failure collapses at the specified tick; L − 0.03·D; PC not refunded. | §4.9 | Core |
| GOV-073 | Ratified reforms SHALL apply with transition effects. | Parameters change at the end of the ratifying R5; L − 0.15·D; + ln(1 + (D/D_g)²) for exactly T ticks, then × e^(−t/τ_c) for 3τ_c ticks; a coup succeeding in that window restores the previous preset; loser grievance as specified. | §4.9 | Core |
| GOV-074 | Decree reforms SHALL apply at once with the extraconstitutional penalties. | Same-tick change; L − (0.2 + 0.2·D); age = 0; + ln(1 + 2D) for 24 ticks. | §4.9 | Core |
| GOV-075 | A player SHALL be able to build a custom government from parameters. | End-to-end: an input log proposes a target equal to no preset (property franchise bin ≥ 16, ρ = 0.4, institution weights exec .2 / leg .3 / jud .1 / bur .1 / sec .1 / med .1 / ind .1, legislature budget veto, `Elected{60, 0.9}`, cbi 0.9). With support forced above θ_r it ratifies, runs 60 ticks, saves, loads and continues to a hash identical to an uninterrupted run. | SYS-002, P-6 | Core |
| GOV-076 | Accepted changes and reform success SHALL fall with vetoing institutions, and reform success with distance along one direction (reworded v0.5, G-20; GOV-063 merged v0.6). | Batch: reform success non-increasing in reform-veto count (0–3), and non-increasing in D along one reform direction (franchise extension by bins); 10,000 random law and budget proposals at the test start with 0–3 vetoing institutions have a non-increasing acceptance rate (from GOV-063). | §4.9 | Core |
| GOV-077 | Reform support SHALL rise with incumbent strength and threat (v0.5, G-16). | S10: with everything else fixed, support for an elected target is higher from a High than a Medium start (p_keep and λ_C); raising the current irregular-exit hazard raises coalition support by k_s·ΔH within 1e-12 in a fixture; λ_C = 0 removes the discipline term. | G-16 | Core |
| GOV-078 | Gradual reform SHOULD be safer than rapid reform in batch (v0.5, G-16; Full v0.6: the convex shift itself is Core in GOV-073). | S10, forced ratification (test override), 400 runs: three steps of D/3 have a lower 20-year reversal share than one step of D, > 3 SE apart; with D_g → ∞ the difference vanishes within 3 SE. | G-16 | Full |
| **Lobbies** ||||
| GOV-080 | Affinities and lobby formation SHALL follow §4.11. | φ within 1e-12; a 0.09-clout bloc forms no lobby, 0.10 does; ≤ 5 retained, ranked by \|Π\|. | §4.11 | Core |
| GOV-081 | Lobby pressure SHALL reach WS-06 and alignment SHALL feed back. | Π_j = Σ c_f·φ_fj; stub alignment 0 → +1 changes each member's for_f by 0.03·φ_fj. | §3.3, P-8 | Core |
| GOV-082 | `gov::ai_orders` SHALL emit the §3.6 default rule from `PolityView` and the WS-06 `Strategy` only (v0.6, P-04-D3). | Fixtures per rule: after an election the hand-built minimal winning coalition; stance War → universal conscription; `warhead_target` > 0 under `no program` → minimal deterrence; L 0.35 and P 20 → Unity 1; no reform orders; compile-fail doc test for `&Truth`; a delegated player `gov` in the same state emits the same orders as an AI polity. | WS-06 §4.9.4, SYS-011 | Core |
| GOV-083 | `revolution_odds` SHALL be a pure function of an observer's beliefs and rebel support (v0.6, P-04-D6). | Equals the §4.12 macro revolution hazard at fixture beliefs within 1e-12; strictly increasing in rs and in R̂; takes no `&World`; calling it leaves every state hash unchanged. | WS-06 §4.14.4, P-2 | Core |
| GOV-084 | Conscription term, draft band and an ordered women's-status option SHALL be exposed to WS-11 per §3.3 (v0.6, P-04h). | `SetConscriptionTerms` outside 6–36 months or 17–27 years → `InvalidTarget`; a valid change is visible to the R5b stub the same tick; defaults 24 months and 18–20; `WomensStatus::Restricted < Partial < Equal`. | WS-11 §4.5.2 | Core |
| **Interfaces** ||||
| GOV-085 | WS-03 inputs SHALL be read same-tick. | A tax order at tick t changes mat at tick t. | §3.1 | Core |
| GOV-086 | WS-04 outputs to WS-03 SHALL match §3.2 and §4.10 and be read next tick. | Each output equals its formula within 1e-12 and stays in range over 120 ticks; the econ stub sees tick-t values at t + 1. | WS-03 §2.4, ECO-090 | Core |
| GOV-087 | The WS-11 exchange SHALL follow §3.3. | Coercion uses previous-tick personnel; conscription, nuclear posture and `coercion_loyalty` appear in outputs read by the R5b stub the same tick. Service factions' `lin_f` reads `service_spend[s]` (v0.6, P-04g): doubling the stub's navy spend against its EMA changes Navy's lin_f by λ·ln 2 within 1e-12. | §3.1 | Core |
| GOV-088 | The WS-06 exchange SHALL follow §3.3. | `GovSummary` is reachable through `PolityView` for another polity; truth stability and legitimacy are not (compile-fail doc test); `public_noise_sigma` matches its formula. `elected_executive` and the `prior` flag are readable through `PolityView`; `patron_support` and `rebel_support` are read at previous-tick values. | ARC-012, P-2 | Core |
| GOV-089 | WS-08a start fields SHALL map completely. | Validation fails if any `Government` variant lacks a preset in `archetype_map.ron`; loading `date_1955` gives every polity its mapped preset, or its §6.1b override from `gov_start.ron`, L₀ per band, and Σ = Σ₀ within 1e-9 at tick 0. Every `independence_constitution` in `gov_start.ron` names a valid preset and overlays. | WS-08a §3.5, WLD-022 | Core |
| **Macro tier** ||||
| GOV-090 | Macro polities SHALL run the §4.12 reduced form. | A macro polity is finite for 1,260 ticks; Σ* matches within 1e-12 at fixture inputs. | P-7, SYS-006 | Core |
| GOV-091 | Tier switches SHALL conserve the governance state. | Promote then demote: L, R, K, Σ, H within 1e-6 (absolute at 0); institutions and laws equal. | SYS-006, ARC-081 | Core |
| GOV-092 | Macro and high-fidelity crisis rates SHALL agree. | Batch per preset: macro annual coup and revolution rates within a factor 1.5 of high-fidelity rates from the same start. | P-7 | Core |
| **Cross-cutting** ||||
| GOV-095 | Governance SHALL be deterministic and draw only from §4.13 streams. | Two 120-tick runs give identical gov hashes every tick; adding a faction to polity A leaves polity B bit-identical; ARC-033 never fires. | SYS-002, P-4 | Core |
| GOV-096 | Every §4.13 variable SHALL be listed and explainable. | `list_vars` contains each; ARC-041 tolerance after 120 ticks. | SYS-004 | Core |
| GOV-097 | R5 SHALL fit its budget. | `orchestra bench` on the ARC-090 scenario with 12 factions × 9 institutions per high-fidelity polity: R5 median ≤ 10 ms (CI 20 ms). | SYS-008, ARC-091 | Core |
| GOV-098 | No faction, axis, institution, law, preset or status group SHALL be hard-coded. | CI grep for every governance content ID in `crates/*/src/` returns nothing. | P-6, ARC-010 | Core |
| GOV-099 | Every §3.7 warning band and crisis event SHALL raise its registered `gov.*` notification (v0.6, P-02-R4). | A stub-driven fixture raises each §3.7 kind once with its severity, audience and a link for which `explain` returns `Some`; R oscillating 0.29 ↔ 0.31 raises one `gov.unrest` until R falls below 0.25; a successful coup in the player's polity stops `advance` with an empty selected set and a failed one doesn't; macro polities raise only Public kinds; grep finds no `gov.` kind outside `notify::KINDS`. | SYS-012, ARC-027, D-2 | Core |
| GOV-100 | `gate_preview` SHALL return `gate_orders`' gates with the veto margins, ethics slacks and PC cost behind them, and change nothing (v0.7, P-04-U2). | (a) For 1,000 random order lists (the GOV-064 generator): `gate_preview(..)[i].gate == gate_orders(..)[i]` for every i, `pc_cost` equals the `Allowed` cost where allowed, and a counting RNG stub sees 0 draws. (b) Hand fixture, `parliamentary_republic`, a `SetLaw` order (the legislature and judiciary both hold `law` scope): legislature m = +0.004 and judiciary m = −0.002 give `vetoes` = [(leg, +0.004), (jud, −0.002)] within 1e-12 and gate `Veto { jud }`; two vetoes at −0.003 and −0.001 name the −0.003 one; equal margins name the lower `InstIdx`; with `decree_powers`, `overridable` is true. An ungated order (`SetMonetary`) gives an empty `vetoes`. (c) With e_Mil = 0.2, h_Mil = 0.5: an order moving p_Mil to 0.6 gives slack 0.1 and passes; to 0.8 gives −0.1 and `Unconstitutional { Military }`; an order moving no axis gives an empty `ethics`. (d) Two orders affordable alone but not together: the second keeps its own `pc_cost` and its gate is `NoPoliticalCapital`; an `InvalidTarget` order has empty lists and `pc_cost` 0. (e) The world's state hash is identical before and after the call. (f) Median ≤ 5 ms for a 20-order tray on the GOV-097 scenario, excluding `econ::project` [D]. | §3.4, §4.7, UI-041, GOV-064 | Core |

## 6. Content/data

```
content/core/gov/axes.ron           [Axis { id, name, neg_label, pos_label }]                      // 8
content/core/gov/policy_map.ron     [Row { instrument, channel, value_weight?, x0, terms: [(axis, M)] }]
content/core/gov/institutions.ron   [Institution { id, name, default_rule: ControlRule, effects }]  // 10 (v0.5: + regions)
content/core/gov/laws.ron           [LawGroup { id, options: [LawOption { id, effects, rule_overrides }] }]
content/core/gov/factions.ron       [Faction { id, affinity: [KeySelector], tags, salient: [(axis, ideal, weight)],
                                               beta_public, mobilization, line_interest, war_weight, baseline,
                                               activation?, coup_constitution, revolution_constitution,
                                               color?, glyph? }]                                 // display, v0.6 (Full GOV-017)
content/core/gov/gov_types.ron      [Institutions { id, ... §4.1 ... }]
content/core/gov/archetype_map.ron  [(Government variant, gov_type id)]; stability band → (L0, Sigma0)
content/core/gov/overlays.ron       [Overlay { id, regions_weight, regions_veto: [scope], regions_lambda }]   // v0.5: "federal"; v0.6: "confederal"
content/core/gov/params.ron         every [D] constant in §4
content/core/gov/macro_offsets.ron  per-preset macro intercepts (G-18), regenerated by the calibration script
content/settings/<s>/gov_start.ron  optional per-polity overrides: preset, overlays, preset fields (succession, legitimacy
                                    weights, franchise, extrication), coalition, laws, K, H, age, lobby seeds φ⁰,
                                    independence_constitution { preset, overlays } (subjects; v0.6 table in §6.1b)
```

### 6.1 Presets [D]

Institution weights (exec, leg, jud, bur, sec, med, ind, oli, clg); **bold** = has a veto scope. The tenth institution, `regions`, has weight 0 in every preset; the federal overlay (§6.1a) adds it.

| Preset | WS-08a variant | Franchise | ρ | Weights | Vetoes | Succession | Legitimacy (el, perf, trad, ideo) | cbi | Reference [R] |
|---|---|---|---|---|---|---|---|---|---|
| `parliamentary_republic` | ParliamentaryRepublic | Universal | 0.5 | .15 **.30** **.10** .10 .05 .10 .10 .05 .05 | leg budget/law/war λ 1; jud reform/law | Elected 48, φ 1 | .5 .3 .1 .1 | 0.7 | postwar W. Germany |
| `presidential_republic` | PresidentialRepublic | Universal | 0.5 | .25 **.25** **.10** .10 .05 .10 .10 .05 0 | leg budget/law/war λ 0.3; jud reform/law; no early elections | Elected 48, φ 1 | .5 .3 .1 .1 | 0.7 | U.S. |
| `constitutional_monarchy` | ConstitutionalMonarchy | Universal | 0.5 | .10 **.30** **.10** .10 .05 .10 .10 .05 .10 | leg budget/law λ 1; jud reform | Elected 48, φ 1 | .4 .3 .2 .1 | 0.6 | UK, Sweden |
| `absolute_monarchy` | AbsoluteMonarchy | Restricted (elite bins ≥ 19) | 0.2 | .35 0 .05 .10 .20 .05 .05 .10 .10 | none; decree | Hereditary | 0 .2 .6 .2 | 0 | Saudi Arabia |
| `single_party` | SingleParty | Restricted (party: Public role) | 0.02 | .25 .05 .05 **.25** .20 .10 .10 0 0 | bur reform λ 0.8; party discipline 0.8 | Appointed μ 120, ×3 | 0 .4 .2 .4 | 0 | USSR |
| `personalist` | Personalist | Restricted (elite) | 0.02 | .40 0 0 .10 .25 .10 .05 .10 0 | none; decree | Appointed μ 180, ×5 | 0 .5 .1 .4 | 0 | Trujillo's DR |
| `military_junta` | MilitaryJunta | Restricted (officers) | 0.1 | .20 0 .05 .15 **.45** .05 .05 .05 0 | sec budget/law/reform/war | Appointed μ 72, ×3; extrication → `presidential_republic` | 0 .6 .1 .3 | 0.2 | Argentina 1976 |
| `colonial_administration` | ColonialAdministration | None | 1 | .40 0 .05 .25 .30 0 0 0 0 | none | Appointed μ 60; independence → `parliamentary_republic` unless overridden (§6.1b) | 0 .5 .5 0 | 0 | macro only; all 16 DATE colonies, latent included |
| `hegemonic_party` | — (reform/revolution target; Centralia start, §6.1b) | Universal | 0.05 | .25 .15 .05 **.20** .15 .10 .10 0 0 | bur reform λ 0.8; party discipline 0.8; no early elections | Elected 72, φ 0.3 | .2 .4 .2 .2 | 0.2 | Mexico (PRI) |
| `oligarchic_republic` | — | Property (bin ≥ 18) | 0.5 | .15 **.25** .05 .10 .05 .05 .15 **.20** 0 | leg budget/law λ 0.5; oli budget | Elected 48, φ 0.7 | .3 .3 .3 .1 | 0.5 | Prussian three-class era |
| `theocracy` | — | Universal | 0.1 | .20 .10 .10 .10 .15 .05 .05 .05 **.20** | clg law/reform | Appointed μ 120, ×3 | .1 .2 .3 .4 | 0.1 | Iran post-1979 |
| `semi_presidential` (v0.5) | — (Otso start, §6.1b; reform target) | Universal | 0.5 | .25 **.25** **.10** .10 .05 .10 .10 .05 0 | leg budget/law/war λ 0.6; jud reform/law | Elected 60, φ 1 | .5 .3 .1 .1 | 0.7 | France 1958, Finland [R] |

v0.6: the `war` scope (§3.4) is on the legislature of the three elected republican presets and on security in the junta [D, R: parliamentary consent to deployments, U.S. Article I]. Constitutional monarchies keep war as executive (prerogative) power [R].

v0.5 notes: theocracy clergy weight .20, as v0.2 intended; v0.4 printed .15 and the weights summed to 0.95 (G-0). Weight vectors differ from `presidential_republic` only in the veto discipline and term, which encode the dual executive: the president is elected for a longer fixed term, while the cabinet answers to a legislature that can be dissolved.

### 6.1a Federal overlay (v0.5) [D]

`federal` applies to any preset. It sets W_regions = 0.15, taken from the executive and legislature in proportion to their weights, and gives `regions` a `reform` veto with λ = 0.5. Amendments then need the regions' assent, as with U.S. Article V ratification by the states or the German Bundesrat [R]. Control follows the `Territorial` rule (§4.2), with γ = 1 rural overweight and the coalition mix set by election fairness. In a single-party federation (φ = 0) the regions are therefore party patronage, and the overlay changes nothing until elections become fair. That's the Soviet case: a federation in form, centralized in practice, whose republics' formal right to secede becomes live only when the center weakens (HK-15) [R].

**`confederal` (v0.6, P-04-W1, D-15) [D].** The same schema with W_regions = 0.30 and a regions veto over `budget` and `reform`, λ = 0.3: the member territories hold the purse and the constitution, as in a confederation or a community of states (the French Community of 1958 and the short-lived Mali Federation [R]). It is the D-15 "confederal form" for grouped latent colonial polities that are expected to stay quiet. Like `federal`, it is applied at independence through `independence_constitution` (§4.12), never to a colonial administration.

Why an overlay and not twin archetypes:
- The federations in the DATE start span five presets: Atlantica and Guaranda (presidential), Westmark, Himaldesh and Daryastan (parliamentary), Meridia (constitutional monarchy), Donovia (single party) and Centralia (hegemonic). Belesia, Sunda Baru and Patani Baru become federations through event hooks.
- What federalism adds in the MVP is one more veto player, controlled by a territorially weighted electorate. Fiscal federalism (a regional budget) and secession are out of scope; WS-03 has one national budget.
- M2(c) S11: federal parliamentary and presidential presets stay inside the democracy band (coup attempts 0.21% and 0.23%/yr; revolutions 0.03% and 0.09%/yr). The regions' veto doesn't make reform uniformly harder; it depends on who controls the regions. On the oligarchic test case, rural overweight made the regions favor franchise extension, so that reform ratified more often (0.58 → 0.73), while a weight shift from the oligarchs was unchanged (0.60 vs. 0.62). A reform that centralizes power would face the regions' veto (G-28).

### 6.1b DATE start-state review (v0.5) [D]

Sean asked whether the institutions and archetypes can represent every DATE polity and its real-world inspiration. All 55 (v0.6: 47 plus the 8 latent colonial polities of WS-08a v0.5, WLD-026) map to a preset through `archetype_map.ron`. Their WS-08a variants [V: `content/settings/date/start.ron`]: ColonialAdministration 16, SingleParty 10, ParliamentaryRepublic 10, ConstitutionalMonarchy 6, PresidentialRepublic 6, AbsoluteMonarchy 3, MilitaryJunta 2, Personalist 2. The variant is a coarse label, and several polities need a WS-04 override in `content/settings/date/gov_start.ron`. WS-04 owns `government` (WS-08a §3.5), so none of these changes WS-08a content. Real-world parallels are inspiration only (canon §1) and tagged [R].

| Polity (variant) | Override | Why |
|---|---|---|
| Otso (ParliamentaryRepublic) | `semi_presidential` | A neutral republic on Donovia's border; the inspiration is Finland's strong presidency [R] |
| North Torbia (SingleParty) | `single_party` with `Hereditary` succession | The Song family has ruled since its founding (canon F-4 [V: DATE]) |
| Republic of Olvana (Personalist) | `single_party` with Appointed μ 180, ×5 (personalist succession window), party discipline 0.8 | A Leninist party under a strongman, as with the KMT on Formosa [R]. It's the G-16 test case: strength plus staged reform can democratize it |
| Centralia (PresidentialRepublic) | `hegemonic_party` + `federal` | Its Mexican core is a PRI-style hegemonic federation [R] |
| Drakensia (ParliamentaryRepublic) | Franchise `Property { min_bin: 14 }`, φ 1 | A minority-ruled dominion. Keys have no ethnicity, so an income-bin franchise stands in for a racial one (limitation OQ-G13) |
| Khorathidin (MilitaryJunta) | Legitimacy (0, .5, .3, .2); extrication → `constitutional_monarchy` | A military-dominated monarchy: the crown lends traditional legitimacy, and juntas hand back to a palace-sanctioned constitution [R] |
| Ellisia (MilitaryJunta) | Extrication → `single_party` | Revolutionary officers tend to civilianize into a mass party rather than return to the barracks (Egypt's 1950s path [R]) |
| Atlantica, Guaranda, Westmark, Himaldesh, Daryastan, Meridia, Donovia | `federal` overlay | Federations at the start [R] (canon: United Provinces, Federal Republic, Guarandan federation) |

Without changes, the rest map well:
- Hesperia, Arnland, Framland, Torrike and Hinode as constitutional monarchies.
- Westmark, Ausonia, Pontara, Lorande, Bagansait and Sunda as parliamentary republics, with low stability where history was unstable. Lorande is the Fourth-Republic analog, and `semi_presidential` is its natural reform target.
- Atlantica, South Torbia, Kyeran, Belesia and Guaranda as presidential republics.
- Ariana, Attica and Nyumba as absolute monarchies; Lusora as personalist.
- Donovia, Olvana, Sungzon, Bothnia, Krasnovia and the four constituent republics as single-party states.
- The 16 colonies as colonial administrations (macro only): the 8 existing colonial subjects and the 8 latent colonial polities (v0.6).

**Independence constitutions for the latent colonial polities (v0.6, P-04-W1 accepted with one change) [D; parallels R].** Content in `gov_start.ron` (authored with #87). The change from WS-08a's suggestion: Outremer gets the new `confederal` overlay rather than `federal` standing in for a confederation (D-15).

| Latent polity (WS-08a D11) | `independence_constitution` | Real-world parallel [R] |
|---|---|---|
| Temasir (Southern Malay Peninsula + North Borneo) | `constitutional_monarchy` + `federal` | Malaya 1957, Malaysia 1963 |
| Serendra (Ceylon) | `parliamentary_republic` | Ceylon 1948 (dominion) |
| Akwapa (Guinea Coast) | `parliamentary_republic` | Ghana 1957 |
| Kordana (Upper Nile) | `parliamentary_republic` | Sudan 1956 |
| Kasaira (Congo Basin and Bié Plateau) | `parliamentary_republic` | Congo 1960 |
| Mwenela (Zambezi Basin) | `parliamentary_republic` with franchise `Property { min_bin: 16 }` (settler-led) | Rhodesia; income bins stand in for a racial franchise (OQ-G13) |
| Tamazra (Maghreb) | `single_party` | Algeria 1962 (FLN) |
| Outremer (Sahara and Sahel + Madagascar) | `presidential_republic` + `confederal` | French Community 1958, Mali Federation |

The 8 existing colonial subjects keep the preset default (`parliamentary_republic`) until their owner adds overrides.

**Remaining gaps, not closed in the MVP:**
- (a) ~~**Patron backing.**~~ **Closed v0.6 (P-04-D1):** Bothnia, Krasnovia and the constituent republics survive revolts because the patron intervenes (1953, 1956, 1968 [R]); `patron_support` now adds the patron's coercion to the loyal side (§4.6).
- (b) **Communal cleavages.** Ethnic, religious and regional cleavages drive Drakensia, Daryastan's two wings, Bagansait's insurgency and Nyumba's failure. Keys carry no group identity (OQ-G13, closed for the MVP v0.6: economic-status proxies only).
- (c) Civil war and secession stay out of scope (§1).

### 6.2 Default factions [D] (2–3 salient axes each; ideal in [−1, 1])

| Faction | Members (EconKey selectors) | Salient axes: ideal | Real-world family [R] |
|---|---|---|---|
| Landowners | Capital, agriculture & extraction, bins ≥ 15, scaled by 1 − `extraction_share` | Welfare −0.6, Knowledge −0.5, Oppression +0.3 | landed conservatives |
| Rural Masses | Wage, agriculture, bins ≤ 10 | Welfare +0.5, Economy +0.4, Knowledge −0.3 | agrarian/peasant parties |
| Industrialists | Capital, industry/defense/space; Capital, agriculture & extraction, bins ≥ 15, scaled by `extraction_share` (mine and oil owners) | Economy −0.6, Welfare −0.5, Government +0.2 | business liberals |
| Organized Labor | Wage, industry/defense, bins 5–15 | Welfare +0.7, Economy +0.5, Oppression −0.4 | trade unions, social democrats |
| Professionals | Wage, services, bins ≥ 12 | Oppression −0.6, Government +0.5, Economy −0.3 | urban liberals |
| Technocrats | Wage, space/defense + services bins ≥ 15 (tag: research) | Knowledge +0.7, Space +0.6, Government +0.3 | scientific-technical intelligentsia |
| Traditionalists (tag: clergy) | All roles, weighted to agriculture and bins ≤ 12 | Knowledge −0.7, Oppression +0.3, Welfare +0.2 | religious conservatives |
| State Apparatus | Public, non-military, + internal security | Government −0.5, Oppression +0.6, Economy +0.4 | nomenklatura, bureaucratic elites |
| Military | Public, army + inactive services | Military +0.7, Oppression +0.3, Nuclear +0.2 | officer corps |
| Navy (dormant < 15%) | Public, navy | Military +0.6, Nuclear +0.3 | naval establishment |
| Aerospace (dormant < 15%) | Public, air + space forces | Military +0.5, Space +0.5, Nuclear +0.5 | air and space forces |
| Disarmament Movement (dormant until a nuclear test anywhere) | Wage, services, bins 8–18 | Nuclear −0.8, Military −0.4 | peace movements (UK's CND, 1958) |

### 6.3 Laws (MVP) [D]

Conscription (none / selective / universal; with `term_months` and draft band, §3.4, v0.6) · Press (free / restricted / censored) · Assembly & labor (free unions / regulated / banned) · Internal security (civilian police / gendarmerie / secret police) · Civil-military relations (civilian control / autonomous / praetorian) · Judicial independence (independent / captured) · Religion & state (secular / established / theocratic) · Nuclear posture (no program / minimal deterrence / assured destruction) · Pension age (55 / 60 / 65) · Women's status (restricted < partial < equal, ordered, §3.3, v0.6) · Price controls (banned / permitted). State ownership, regulation and capital controls are WS-03 `SetRegulation` instruments, not laws.

### 6.4 Default policy map [D]

Every instrument has exactly one channel and a sparse row of axis weights (GOV-021). Weights: ●●● strong (1.0), ●● moderate (0.5), ● weak (0.2), each applied to (x − x⁰) in the instrument's own content scale; the sign gives the pole. `incidence` means the money effect reaches factions through WS-03 `EconOutcomes` and the axis row carries only ideology.

| Instrument (owner) | Channel | Axis row |
|---|---|---|
| **Budget lines (WS-03 §3.6), as share of GDP** ||
| Defense personnel, O&S, procurement, defense R&D (conventional part) | incidence | Military +●●● |
| Strategic share of defense spending (WS-11 tag, OQ-G9) | incidence | Nuclear +●●●, Military −● |
| Space program | incidence | Space +●●● |
| Civil R&D | public (v 0.5) | Knowledge +●●● |
| Education | public (v 1.0) | Knowledge +●●, Welfare +● |
| Health | public (v 1.0) | Welfare +●● |
| Pensions, welfare transfers, unemployment benefits | incidence | Welfare +●●● |
| **Social housing** (WS-03 v0.3) | incidence | Welfare +●●● |
| Infrastructure / `PublicInvestment` | public (v 0.8) | Economy +● |
| Administration & enforcement | none (acts through K_floor, §4.6, and WS-03 compliance) | Government +●● |
| Internal security | public (v 0.2) | Oppression +●● |
| Subsidies | incidence | Economy +●● |
| Interest | none | — |
| **Taxes (WS-03 §3.5)** ||
| Personal income tax progressivity index | incidence | Welfare +●●● |
| Payroll | incidence | Welfare +● |
| Corporate | incidence | Economy +●, Welfare +● |
| Capital gains, wealth, estate | incidence | Welfare +●● |
| VAT/sales | incidence | Welfare −● (regressive) |
| Tariffs | incidence | Economy +●● |
| **Regulation (`SetRegulation`) and budget fields** ||
| Regulation level, price controls, capital controls, investment directives, state ownership | incidence | Economy +●● |
| **Mortgage LTV cap** (tightness = 1 − cap; WS-03 v0.3) | incidence | Economy +● |
| **Mortgage-interest deductibility** (WS-03 v0.3) | incidence | Welfare −●● |
| **Pension funded share** (`EnactBudget`; WS-03 v0.3) | incidence | Economy −●● |
| Monetary financing share (`SetMonetary`) | incidence | Economy +● |
| Debt rule, `DrawBailout`, `IndustrialConversion` | none | — |
| **WS-05 instruments (P-04a, v0.5)** ||
| Export openness (`SetExportPolicy` tier, default and per buyer: share of the catalog sellable) | none | Military +●, Economy −● (open arms markets are the competitive pole) |
| Military aid (grant sales, `price_factor` 0, as share of GDP) | incidence (paid from the seller's procurement line) | Military +● |
| Acquisitions (`RequestAcquisition`, `RespondOffer`) | — (paid from procurement lines, Military +●●●) | — |
| **WS-08b/WS-08c instruments (resources moved to WS-08c, P-04-S1)** ||
| Resource royalty rate (tax on the rent base; WS-03 band applies) | incidence | Economy +● (a higher state take is the cooperative pole) |
| `resource_development` line | incidence | Economy +● |
| `exploration` line | none | Economy +● |
| Missions, launches, facilities | — (paid from the space-program line, Space +●●●) | — |
| **WS-11 instruments (v0.6, P-04f, P-04h)** ||
| General mobilization (`Mobilize { General }`, on/off) | none (costs arrive through WS-03 and WS-11) | Military +●● |
| Conscription term (months above the 24-month default, per 12) | none | Military +● |
| `NuclearTest`, `NuclearRelease` | — (events, not instruments: §4.6 legitimacy and Disarmament activation) | — |
| **WS-04 instruments** ||
| Spoils / corruption K | rents | Government −●●● |
| Institution parameters: franchise breadth, election fairness, judicial independence | none | Government +●● each |
| Laws (§6.3) | none | conscription Military +●●; press, assembly, internal security, civil-military Oppression +●● (toward the restrictive option); religion & state Knowledge −●●; nuclear posture Nuclear +●●●; pension age (lower) Welfare +●; women's status (equal) Knowledge +●●; price controls (permitted) Economy +● |

**Core note (WS-03 v0.8, ECO-148 Full):** the mortgage LTV cap, deductibility, pension funded share and social housing orders are accepted in Core, but homeownership and the funded share stay at archetype values, so these four rows move only ideology (axes) in Core and have no material incidence until ECO-148 is ported. The rows and channels stay as below.

Three of WS-03's four new instruments map differently from its suggestion (all to Welfare):
- **The LTV cap goes to Economy.** It's macroprudential regulation, the same family as the other `SetRegulation` levers. Its distributional effect (renters priced out of ownership) already reaches factions through incidence.
- **Deductibility is Welfare −, the elite-serving pole.** The subsidy rises with the marginal rate and the size of the mortgage, so its value goes mostly to upper-middle and upper homeowners [R].
- **The funded pension share goes to Economy −, the competitive pole.** It shifts pension provision from state pay-as-you-go to market funds (the Chile 1981 model [R]). Its effect on measured wealth shares is WS-03's concern.

For WS-08b's `exploration` line, the channel is **`none`** instead of the suggested `public (v 0.5)`. Survey spending isn't a service citizens consume. Its payoff (discovered deposits) already reaches factions later through rents, royalty and incidence. Valuing it as a public good would count it twice and turn surveys into a way to buy approval.

## 7. Verification

### 7.1 Tests and stubs
- Tests named `gov_NNN_*` on the WS-02 test scenario plus a governance fixture (3 polities: parliamentary, junta, single-party; 12 factions; 9 institutions).
- Stubs: an `econ` stub implementing the WS-03 §2.4 types (`EconKey`, `KeyOutcome` with `wealth` and `inflation_loss`, rents, budget lines, a linear `project`), plus `force` (personnel, readiness, `service_spend`) and `dip` stubs (alignment, threat, `patron_support`, `rebel_support`, scripted `regime_changes` and `absorbed`). The Python prototype uses the same fields.
- Batch tests (GOV-044, 057, 058, 076, 078, 092) run as a CI smoke and in full nightly; sizes in §7.2.

### 7.2 Batches and calibration bands (GOV-057) [D, anchored on [V]]

**Batches (v0.6, P-10-R1, D-9; WS-10's gate plan owns final N and runtime, POAM #132).** N is in **polity-runs**: one polity simulated for the stated ticks with the live subsystems listed. WS-04's batches are single-polity runs (the other polity's state doesn't enter governance except through stubbed WS-06 inputs), so they parallelize trivially. Runtime is at the Rust estimate of ≈ 1 ms per high-fidelity polity-tick for R5 plus stubs [D; §7.3 estimates ≪ 1 ms for R5 alone], with the GOV-097 ceiling (10 ms) in brackets. Reference: the M2(c) prototype runs S1 (2,000 runs × 1,260 ticks) in about 12 CPU-minutes [V: `prototypes/governance/RESULTS.md`].

| Batch | Rows | Live subsystems | N (polity-runs) × ticks | Runtime [D] |
|---|---|---|---|---|
| CI smoke, every PR | GOV-057, 058, 092 checks only (finite, conservation, determinism; no bands) | `gov`; econ, force, dip stubs | 11 high-fidelity presets (colonial is macro only) × 8 runs = 88 × 240 | ≈ 21 s serial [≈ 3.5 min] |
| Nightly S1 bands | GOV-057, 058 | same | 11 presets × 200 runs × 3 seeds = 6,600 × 1,260 | ≈ 2.3 h serial, ≈ 17 min on 8 cores [23 h; 2.9 h on 8 cores] |
| Nightly macro agreement | GOV-092 | macro `gov`; stubs | 12 presets × 200 = 2,400 macro × 1,260 | minutes (macro is ≈ 1% of HF) |
| Nightly elections | GOV-044 | `gov`; stubs | 3 approval levels × 500 = 1,500 × 192 (4 elections) | ≈ 5 min serial |
| Nightly reform | GOV-076, GOV-078 (Full) | `gov`; stubs | GOV-076: 4 veto counts × 200 = 800 × 240; GOV-078: 2 arms × 400 = 800 × 240 | ≈ 6 min serial |
| S2 fiscal squeeze (prototype check, G-21, G-30) | — (PLAN S2 pass test) | `gov` coupled to the M2(a) economy | 2 regimes × 3 arms × **800 runs** = 4,800 × 192 | prototype only |
| G1 / G2 gates (SYS-010) | the band table below, as world-level bands | G1: triad live; G2: everything, DATE | WS-10: G2 nightly 200 world-runs × ≤ 55 polities ≈ 11,000 polity-runs × 1,260 | WS-10 |

**S2 sized by power (G-30).** On the coupled economy the oligarchy's irregular-exit rate is ≈ 1.5–2% per 5 years and the democracy's 0, so the S2 pass test (oligarchy > democracy by > 3 SE in every arm) needs ≈ 800 runs per regime: at 200 it gives 1.75–2.0 SE, at 800 it gives 3.1–4.2 SE [V: `prototypes/governance/FINDINGS.md` G-30]. Turnover is reported, not tested (G-21; on the coupled economy it runs the other way in arm (a)).

**In the gates.** G1 and G2 read this table's coup and revolution rates per polity-year, pooled over polities by their preset at the time (transition and consolidation months excluded, as in GOV-057). G2's decolonization-timing band (SYS-010) is WS-10's, from WS-08a's canon hooks; WS-04 supplies the mechanism (§4.12) and no separate band.

Anchors: 457 coup attempts worldwide 1950–2010, about half successful [V: [Wikipedia citing Powell & Thyne](https://wikipedia.com/wiki/Coup)]. Over roughly 8,500 country-years [R], that is about 5% per country-year, concentrated in a minority of states. Military regimes are the least durable type [V: [Geddes, Frantz & Wright 2014](https://bpb-us-e1.wpmucdn.com/sites.psu.edu/dist/0/12570/files/2014/06/GeddesFrantzWrightAR.pdf)].

| Preset (neutral policy, stub growth 3% ± 2%) | Coup attempts / polity-year | Revolutions / polity-year | Median start-regime spell (v0.5) |
|---|---|---|---|
| parliamentary, presidential, constitutional monarchy, semi_presidential | < 0.3% | < 0.1% | > 100 years (more than half survive the 105-year run) |
| single_party, hegemonic_party | 0.5–3% | 0.1–0.5% | 35–230 years |
| absolute_monarchy, oligarchic_republic, theocracy, personalist | 1–5% | 0.2–1% | 25–120 years |
| military_junta | 4–12% | 0.3–1.5% | 5–15 years |

**Duration bands (v0.5, G-13; Sean: "median lifespan is 5–15 yr").** The metric is the Kaplan–Meier median of the start regime's spell. A coup that keeps the same preset is a leadership change and doesn't end the spell. Under a neutral policy, duration follows the identity 1/(irregular exit rate) to within 2%, so v0.4's bands contradicted its own coup bands. The fix differs by type:
- **Juntas:** the 5–15-year band is kept and met through the new extrication hazard. Negotiated exits are most of how military regimes really end.
- **Other autocracies:** their bands are derived from the coup and revolution bands by the identity, at success 0.5 and median = ln 2 × mean.
- **Democracies (G-29):** coup and revolution rates are measured on runs that **start** in the preset. About 1,450 junta extrications per batch feed `presidential_republic`, and those post-military democracies carry the coup trap H: pooled, they show 0.31–0.39% coups per year. That is right in kind [R], so pooled rates are reported apart. Transition and consolidation months are excluded from every rate.
- **Historical comparison:** real party and personalist regimes end sooner [R: Geddes 1999's averages are roughly 23 and 15 years]. The gap is negotiated and leader-driven exits that the neutral script doesn't take. WS-06 AI reform behavior and the G-16 terms supply some of them.

### 7.3 Performance
Estimated R5 cost per high-fidelity polity: 12 factions × ~240 keys membership, 9 institution rules, ~50 instruments × 8 axes, hazards ≈ 5·10⁴ flops ≪ 1 ms [D]. GOV-097 uses the WS-02 budget (10 ms).

## 8. Open questions

| ID | Question | Default if unanswered |
|---|---|---|
| OQ-G1 | Player-picked coalition? | **Closed (2026-11-27): yes** |
| OQ-G2 | Services as factions | **Closed: one Military faction, plus Navy and Aerospace (air + space) when their service is large** (§4.2) |
| OQ-G3 | PC only for laws, coalitions, reforms, overrides, Unity, supplementals | **Closed: yes** |
| OQ-G4 | The player always keeps the state | **Closed: yes** |
| OQ-G5 | WS-03 contract | **Closed: WS-04 conforms to WS-03 §2.4**; remaining asks moved to OQ-G7 |
| OQ-G6 | Macro polities reform only by coup or revolution | **Closed: yes** |
| OQ-G7 | WS-03 edits requested (§3.2): `wealth` in `KeyOutcome`; CBI owned by WS-04 (drop or demote WS-03's `cbi_default`); rents never added to key incomes | **Closed (2026-11-27).** Wealth, the rents note and CBI ownership are all done in WS-03 (v0.2 for CBI and the panel-based key wealth) |
| OQ-G8 | Space axis poles: earthbound/expansionist (recommended) vs. extraction/ecocentric | **Closed (2026-11-27): earthbound/expansionist.** WS-08b v0.3 (P-04e) confirmed it (resources now WS-08c, P-04-S1): resources add rents but no environment state, and resource politics already reaches factions through incidence, Spoils (diverted rents) and wealth clout. Revisit only with a future environment model |
| OQ-G9 | WS-11 must expose a strategic (nuclear) share of defense spending for the Nuclear axis | **Accepted (2026-11-27)**; a WS-11 kickoff input. Until then the Nuclear axis reads only the posture law |
| OQ-G10 | Should anything react to *measured* rather than true inequality, e.g., ideological legitimacy or the media falling as the measured top-10% share rises, while power follows true wealth? | **Closed (Sean, 2026-12-01, with OQ-G14 (a)): not in the MVP.** The coupled rerun found no bite from the level of inequality (G-32); revisit with M2(a) P5's W_hh identity |
| OQ-G11 | `extraction_share` for the Landowners/Industrialists split | **Closed (2026-11-28): WS-03 publishes it (ECO-155)**; the 0.3 fallback applies only when it's absent |
| OQ-G12 | Patron backing: should a WS-06 `patron_support ∈ [0, 1]` add the patron's coercion to κ_loyal in coup and revolution resolution for satellites and subjects (§6.1b gap a)? | **Closed (v0.6, WS-06 P-04-D1): yes** (§4.6): + 0.5·ps to the loyalists in coups and to κ_loyal in revolutions; macro success × (1 − 0.5·ps) |
| OQ-G13 | Communal cleavages (ethnicity, religion, region) as key attributes, so franchise and factions can be communal (§6.1b gap b) | **Closed for the MVP (v0.6, WS-06 P-04-D2; Sean's provisional rule of 2026-11-29): economic status only.** Communal franchises and cleavages are proxied by income bins and sectors (Drakensia's and Mwenela's property franchises); communal identity and foreign backing of communal factions are post-MVP (WS-12, with covert action) |
| OQ-G14 | Should a slow rise in inequality cost the regime anything? A faction's material utility is 12-month income growth, fully adaptive, so a 45-year drift barely registers (G-32). Options: (a) leave it to crises (inflation, squeeze); (b) a relative-income term vs. a ~10-year EMA; (c) ideological legitimacy falls with the measured top-10% share | **Closed (Sean, 2026-12-01): (a).** Inequality bites through crises, not levels; G-33 shows the crisis channel works (GOV-037). Revisit with M2(a) P5's W_hh identity |

## 9. Proposals (v0.7)

### 9.1 Inbound, answered

| ID | From | Answer | Where |
|---|---|---|---|
| P-04-U2 | WS-09 | **Accepted with changes (v0.7):** pure `gate_preview(world, orders)` with the same inputs and arithmetic as `gate_orders`; `vetoes` lists the signed margin of **every** institution whose scope covers the order (not only the blocking ones), so the editor shows headroom; `Veto` names the smallest margin when several veto (ties: lowest `InstIdx`) [D]; ethics slack per axis the order moves; `pc_cost` also for blocked orders. Core (new GOV-100) because the M7 budget editor shows the live gate | §3.4, GOV-100 |
| P-04-U3 | WS-09 | **Accepted (v0.7), shape only:** `Institutions.preset: Option<PresetId>`; no requirement row, nothing in WS-04 reads it | §3.5, §4.1 |
| P-04-K1 | WS-08c | **Applied (v0.7, text):** WS-08b/WS-08c check ownership and capability, not funds; an underfunded line slows progress | §3.4 |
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

### 9.2 Outbound

| ID | To | Proposal | Why |
|---|---|---|---|
| P-02-G1 | WS-02 §3.3, §3.4 | Register the 15 `gov.*` kinds of §3.7 in `notify::KINDS` (severities and audiences as listed; suggested interrupt defaults ●); `SetConscriptionTerms` is `Subsystem::Gov`; `BlockReason::LawForbids { group }` joins the gate type WS-02 re-exports | SYS-012, §3.4, §3.7 |
| P-03-G3 | WS-03 §2.4 | (Accepted in WS-03 v0.8.) State that `real_disp_income` and `disp_growth_12m` are net of `inflation_loss` (WS-04 §3.2 item 6, GOV-037) | G-33 |
| P-06-G1 | WS-06 §3.4, §4.9.4, §4.14.4 | Text alignment: (a) the AI's Unity step is intensity 1 (integer); (b) `revolution_odds(b: &GovBelief, rs)` takes believed L, R, Σ and the target's public preset; (c) `JoinWar` under casus foederis is PC 0 and outside `war` vetoes, other `JoinWar` as `DeclareWar`; (d) `elected_executive` = `Elected`, universal franchise, φ ≥ 0.7 | P-04-D3, P-04-D6 |
| P-11-G1 | WS-11 §3.7, §4.5 | Term and draft band arrive through WS-04's `SetConscriptionTerms` (bounds 6–36 months, 17–27 years); women's status is the ordered `WomensStatus` enum | P-04h |
| P-02-G2 | WS-02 §3.3 (with P-02-U2, v1.6) | Surface `gate_preview` and `GatePreview` (§3.4) to the front end: re-export them with `Gate` and `BlockReason`; P-02-U2's `validate_orders` returns each player order's `GatePreview` in place of the bare `Gate`, so WS-09's `validate` and `gate_preview` are one call. The call is for the player's own polity only: margins and slacks are own-polity truth and never reach another polity's `PolityView`. WS-04 recommends a session call on `&World`, like `gate_orders`; a `PolityView` accessor on the player's own view is acceptable if WS-02 prefers it, and the placement is WS-02's decision | P-04-U2, GOV-100, UI-041 |
| P-10-G1 | WS-10 gate plan | Take WS-04's §7.2 batch table (N in polity-runs, smoke vs. nightly, runtimes) into the G1/G2 plan; WS-04 coup and revolution bands are read per polity-year by current preset | P-10-R1, D-9 |
