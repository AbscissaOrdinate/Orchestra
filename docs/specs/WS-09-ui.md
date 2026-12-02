# WS-09 — UI/UX and Symbology
Status: Approved v0.2 (Sean, 2026-12-02; revises Draft v0.1; paper design, D-7; POAM #131, #179) · Parent: ConOps v0.6 §2, §3 UI and notifications rows, §5 (P-2, P-3, P-5, P-6, P-11, P-12), §6 UI and Notifications rows, R-1, R-8, SYS-004, SYS-011, SYS-012 · Depends on: WS-02 v1.5 (§3.3 notifications, delegation, advance; §3.5 explain API; §3.7 saves), ADR-0002 · Built on: `docs/design/WS-09-ui-direction.md`, `docs/design/WS-09-ui-structure.md` (agreed 2026-12-01) · Last updated: 2026-12-02 (Series 2 note)
Tiering: Core 80 SHALL · Full 17 SHOULD · annex: none

Tags: **[V]** verified (source linked, or computed and reproducible) · **[R]** recalled, not checked · **[D]** design choice.

Requirement prefix: `UI`. Mockups: Design canvas "Orchestra UI concept mockups" (link in the direction doc), boards 1–10. Screens are described here in text and ASCII wireframes; the boards are illustrations, and where they differ this spec wins.

**v0.2 (approved, Sean, 2026-12-02).** v0.1 approved with its recommendations and defaults, except: (1) OQ-UI-1: contacts keep the last known position of foreign units, from engagements or intelligence, for up to 3 months; the player chooses how many months the map shows (D14, P-11-U1 amended, P-06-U2); (2) OQ-UI-3: the monarchy head-of-government title is "Their Majesty, the Sovereign" (§4.6.2); (3) diegetic flavor text is allowed in front-facing official documents and kept out of technical, military and intelligence products (D15, UI-016). Also: the color system (D16: contrast scope, pine as a fourth deep accent, a validated 12-color faction palette, identity tints, an alignment map layer); Full graphical views (UI-135); and a Core gap review that adds title and new-game, end-of-administration, deadlines, navigation history, a staff glossary, grave-order confirmation, empty and loading states, and a cable archive (D17, §4.11). Design system and the first example series: #158, #184. The design system is the claude.ai artifact "Orchestra" (tokens, fonts, 13 components; tokens mirrored in `docs/design/WS-09-tokens.json`); Series 1 is the Design canvas "Orchestra UI — Series 1 (M7 slice)" (title and new game, the thin client with Desk, Treasury, Government, Map and Intelligence screens, end of administration). The design system previews use Tinos in place of Liberation Serif, which no reachable package carries; the app still bundles Liberation Serif (D7).

**v0.1 (first draft).** Turns the agreed direction and structure into requirements. Settled decisions are not reopened (§2.1). New in this draft: screen inventory (§4.1), data-to-screen matrix (§3.2), the shared patterns as requirements (§4.3), severity → precedence and bundling (§4.5), the `offices.ron` schema (§4.6), symbology and map rules (§4.7–4.8), craft plates (§4.9), frame, keyboard and accessibility (§4.10), the thin-client IPC contract (§3.3). Verified: milsymbol license and APP-6 revisions, the ICD 203 estimative bands, the bundled font licenses (§2.2). Outbound: P-02-U1–U4, P-03-U1, P-04-U2, P-04-U3, P-05-U1, P-05-U2, P-06-U1, P-07-U1, P-07-U2, P-08a-U1(d), P-08b-U1, P-08c-U1, P-11-U1, P-CON-U2 (§8).

---

## 1. Purpose & scope

WS-09 specifies the M7 thin client (Tauri webview, ADR-0002): what the head of government sees and does each month, and how every UI-facing output of every spec reaches a named screen (ConOps R-8, D-7).

**Core (M8 slice):** the frame (header, headline strip, department rail, workspace, annex drawer, directive tray, console); the eight departments and their Core desks (§4.1); document genres and tone; the shared patterns (figure, breakdown annex, belief readout L0–L3, edit control, order lifecycle and directive tray, register, staff recommendation, Auto report); cable traffic from the WS-02 notification contract with precedence, bundling and interrupt settings; deterministic office names, generated seals, DATE and generated flags; APP-6 symbols; the Earth region map and the Sol node graph; recognition plates per hull class; keyboard access, contrast and font stack; the IPC contract; settings, save/load, credits.

**Full (after M8):** polity-archetype and era skins; curated office names and seals for the 9 high-fidelity candidates; dithered textures and pixel icons; headline pins; the detailed incidence screen and cohort pyramid; map layers beyond the Core set; per-design profile variation; Advisor rationale; engagement hit detail; contractor detail; halt during advance; user-arranged side-by-side documents; scoring dashboards; screens for Full rows of other specs.

**Not in scope:** 3D; portraits; event art; scripted events (D-3); any display of world truth to the player (P-2). The UI never computes simulation values: it formats what sim-core returns.

## 2. Decisions

### 2.1 Settled before this draft (not reopened)

State paperwork as the concept; manila internal documents, off-white official publications, deep muted accents; Times for official text, Courier for internal, Plex Mono for tables, VT323 only in the header strip; terse formal tone with no game-explaining asides; the head of government is the player; classification banners are flavor except on intelligence products and anything derived from them; one monthly directive with an add-order menu and editable orders; APP-6 (P-CON-U1); Natural Earth geometry (P-08a-U1); faction color plus glyph (P-04-U1, applied as Full GOV-017); box-and-whisker only for uncertainty; skins, curated seals and dithered textures are Full.

### 2.2 Decided in v0.1

| # | Question (source) | Decision | Rationale |
|---|---|---|---|
| D1 | Severity → precedence (direction §12.1) | Critical → IMMEDIATE, Warning → PRIORITY, Info → ROUTINE; content flags raise a kind to FLASH (`flash`) or by one step, at least to IMMEDIATE (`action`: the player must answer by a deadline) (§4.5) [D] | Severity is the owners' call (WS-02 §3.3); precedence adds only what the display needs: survival and nuclear events above other Criticals, deadlines above other Warnings |
| D2 | Default interrupts and the WS-06 deadline kinds (direction §12.1; WS-06 §3.9 vs WS-02 §3.3) | Defaults are the owners' ● marks. Every Critical is locked on (WS-02). `dip.casus_foederis`, `dip.crisis_demand` and `dip.peace_offered` are locked on while `dip` is not Auto [D] | WS-02 lets WS-09 change defaults without a revision, so WS-06's always-on deadline kinds need no WS-02 change; the lock is a session setting, as WS-02 requires |
| D3 | Headline strip figures (structure §9.1) | Fixed six in Core: GDP (official), treasury (months of spending), debt/GDP, stability (net support Σ), legitimacy L, political capital P; each with monthly change; plus the directive count. Player pins: Full (UI-123) [D] | WS-08a's `stability` start band maps to Σ (WS-04 §4.12); these six move every month and each has a breakdown |
| D4 | Side-by-side documents (structure §9.2) | Core: one primary document plus the annex drawer, except four fixed two-panel desks: Treasury › Bulletin and budget (bulletin + budget editor), Design bureau (plate + slots), Country studies (study + relations), Map (map + region card). User-arranged layouts: Full (UI-134) [D] | Keeps 1920×1080 readable without a layout manager in M7 |
| D5 | Sol graph layout (structure §9.3) | Schematic: bodies on a horizontal log-distance axis; each body's nodes as a vertical ladder by regime; moons below their primary (§4.8.2) [D] | Deterministic from content; Δv edges read as short vertical steps and long horizontal legs |
| D6 | Delegation screen (structure §9.4) | Desk › Delegation: one row per `Subsystem`, mode as a three-position control that adds `SetDelegation` to the directive; Auto offices file a monthly report (§4.3.8) [D] | One order path (P-12): the mode change is an order like any other |
| D7 | Bundled fonts (direction §2) | Liberation Serif (Times New Roman metrics) and Courier Prime (Courier metrics), with IBM Plex Mono and VT323: all SIL OFL 1.1 [V, below]. Tinos and Cousine (Apache-2.0) are the alternates [D] | One license family for every bundled font; both are GPL-3.0 compatible. Sean may still change the serif (direction §2) |
| D8 | Data with no desk in the structure doc | New Core desks: Treasury › Regulation and industry, Treasury › Resources, Foreign affairs › Crises and wars, Intelligence › Covert action. Space-program orders live on Map › Sol [D] | WS-03 regulation/industry orders, WS-08c deposits, WS-06 crises and wars, and WS-06 rebel support are Core and had no home (§3.2) |
| D9 | Estimative language | ICD 203 words, always printed with their band at L0: "LIKELY (55–80%)" [D, from V below] | Readers match the intended band 66% of the time when the range is bracketed in text, against 32% with no guideline [V: [Wintle et al. 2019, PLOS ONE](https://pmc.ncbi.nlm.nih.gov/articles/PMC6469752/)] |
| D10 | Polity identity color | Optional content `Polity.color` (P-08a-U1(d)); else a deterministic greedy coloring of the polity adjacency graph from a 12-color muted palette, in content-ID order, so neighbors differ [D] | No WS-08a dependency for M7 |
| D11 | Office family when the government is custom | `Institutions.preset` when set (P-04-U3); else the preset nearest by L1 distance over the ten institution weights, ties by preset ID [D] | WS-04 allows custom parameter sets (§4.1 there) |
| D12 | Test harness | Front-end tests run in a headless browser (Playwright, dev-only) against a mock IPC that replays JSON exported from fixture saves (§7) [D] | Scripted UI tests without a display server; the fixtures are real sim output |
| D13 | Text on the desk ground | Only ink, oxblood and navy (and pine, v0.2) may sit directly on the desk ground `#C9BC95`; muted, forest and ochre fall below 4.5:1 there (§4.10.3) [V: computed] | The agreed palette passes on manila and off-white but not on the desk ground |
| D14 | Foreign contacts (OQ-UI-1, Sean) | The sim keeps each polity's contact log: last known region, domain, estimated echelon and owner, source (engagement, ISR, intelligence) and month seen, for up to 3 months (P-11-U1, P-06-U2). The map shows contacts up to the player's chosen age (0–3 months, default 3; S-SYS-1), aged contacts as Anticipated with their age ("−2 mo") [D] | Fixed memory in the sim keeps the state hash independent of a display setting |
| D15 | Diegetic flavor text (Sean) | Allowed in front-facing official documents: Desk memoranda and cables from civil offices, Treasury and Government publications, Foreign affairs communiqués, the head-of-government letterhead. Never in R&D, Forces, Intelligence, Map, combat or engagement documents, breakdown annexes, registers or edit controls. Flavor is content (`flavor` lines in `cables.ron` and `genres.ron`), never carries a number, and never explains the game [D] | Atmosphere where officials would write for an audience; precision where readers act on data |
| D16 | Color system (Sean's contrast question) | 4.5:1 applies to text only (WCAG 1.4.3); marks, map fills and swatches need 3:1 where they alone carry meaning (1.4.11); color blindness is handled by never using hue alone (1.4.1) and by lightness separation checked under simulated CVD. Adds pine `#1F4A35` beside navy and oxblood; a 12-color faction palette fixed per archetype with glyphs; 12 identity tints for map fills; a navy ↔ rust alignment scale for a new Core map layer (§4.10.2–4.10.4) [D, checks V computed] | Lets the map and factions use more colors without weakening text legibility |
| D17 | Core gaps (Sean's request) | Adds S-SYS-0 Title and new game, S-SYS-5 End of administration, a deadlines register on the Desk, a register of all polities on Country studies, back/forward navigation, a staff glossary, confirmation of grave orders, empty and loading states, and a cable archive (§4.11, UI-026–029, UI-047, UI-048, UI-067, UI-114, UI-115) [D] | Each is needed to start, play or finish the M8 slice without outside explanation |

**Verified items.**

| Item | Finding | Source |
|---|---|---|
| milsymbol | MIT license (compatible with the repo's GPL-3.0); supports MIL-STD-2525C/D/E, FM 1-02.2 and STANAG APP-6 B, D, E; since v3.0 renders as close as possible to 2525E / APP-6 E / FM 1-02.2 [V] | [yarn package readme](https://classic.yarnpkg.com/en/package/milsymbol); [Cesium blog (MIT)](https://cesium.com/blog/2016/07/20/cesium-and-milsymbol); `docs/research/m1-findings.md` §5 |
| APP-6 revision used | APP-6 D numeric SIDCs, rendered by milsymbol in the APP-6 E style [D on V above] | — |
| ICD 203 bands | almost no chance 01–05% · very unlikely 05–20% · unlikely 20–45% · roughly even chance 45–55% · likely 55–80% · very likely 80–95% · almost certain 95–99%; second row of synonyms (remote, highly improbable, improbable, roughly even odds, probable, highly probable, nearly certain); analysts should not mix rows. ICD 203 §D.6.e.(2)(a), signed 2 January 2015, technical amendment 21 January 2022 [V] | [ICD 203 (FAS mirror)](https://irp.fas.org/dni/icd/icd-203.pdf); dni.gov copy redirects to archive.dni.gov |
| Liberation Serif | SIL OFL 1.1 (Liberation 2.00 onward) [V] | [Font Squirrel license page](https://www.fontsquirrel.com/license/liberation-serif) |
| Tinos, Cousine | Apache License 2.0 in the older releases [V: [Tinos](https://www.fontsquirrel.com/license/tinos), [Cousine](https://www.fontsquirrel.com/license/cousine)]; the current Tinos release (googlefonts/tinos, Fontsource 5.3.0) ships under SIL OFL 1.1 [V: package `LICENSE`, v0.2] | Fontsource `@fontsource/tinos@5.3.0` |
| Courier Prime | SIL OFL 1.1, © 2013 Quote-Unquote Apps, Reserved Font Name "Courier Prime" [V] | [Font Squirrel license page](https://www.fontsquirrel.com/license/courier-prime) |
| VT323 | SIL OFL 1.1, © 2011 The VT323 Project Authors [V] | [Font Squirrel license page](https://www.fontsquirrel.com/license/vt323) |
| IBM Plex Mono | SIL OFL 1.1, © 2017 IBM Corp., Reserved Font Name "Plex" [V] | [Font Squirrel license page](https://www.fontsquirrel.com/license/ibm-plex) |

OFL fonts may be bundled with software if each copy carries the copyright notice and license; Apache-2.0 is compatible with GPL-3.0 [R]. The app ships each font's license file next to it (UI-013).

### 2.3 Conflicts flagged (not changed here)

| With | Conflict | Handling |
|---|---|---|
| ConOps §3 UI row, §6 UI row, §7; POAM M7 exit "map (graph + 2525)" | Say MIL-STD-2525 | P-CON-U1 (proposed, #157) |
| ConOps OQ-11 | WS-09 half (default interrupts) is answered by D2 and §4.5 | P-CON-U2 (with #137) |
| WS-06 §3.8 `ai::advise(view, subsystem) -> Vec<OrderKind>` vs WS-02 §3.3 `advise(world, subsystem) -> Vec<Order>` | Signature differs | Text alignment in P-06-U1 |
| WS-08b, WS-08c | No notification kinds, though WS-08b has a supply band (`abandon_below`) and both have delivery-like events | P-08b-U1, P-08c-U1 (SYS-012) |
| WS-02 §3.3 I2 names a `Recorder` that no spec defines | 36-month small multiples need it | P-02-U3 |

## 3. Interfaces

### 3.1 What the client reads (summary)

The client reads one per-tick snapshot and makes on-demand queries (§3.3). Everything it shows is the **player's polity's knowledge**: its own state, its own beliefs, and public information, through `PolityView` and the polity's own blocks (ARC-012, P-2). It never reads `Truth`, another polity's detail block, or another polity's `military_power` or orbital assets (UI-020). Own design stats are shown as `achieved` only after acceptance (WS-05 §4.6.4).

### 3.2 Data-to-screen matrix

Every UI-facing output of every spec, mapped to a screen (§4.1 IDs) and a pattern: **F** figure (with basis footnote and breakdown annex), **B** breakdown annex, **Bel** belief readout, **R** register, **E** edit control (order form), **C** cable, **Ch** chart (§4.2 vocabulary), **M** map or graph, **P** plate. "→ P-xx" marks a proposal: a Full candidate sent to its owner, or missing data a Core screen needs.

**WS-02 Architecture**

| Output | Screen | Pattern | Tier | Note |
|---|---|---|---|---|
| `header.date()`, tick, player, `content_hash`, `sim_core` version | Frame header; S-SYS-3 Credits | F | Core | |
| `Notification` (kind, severity, subject, audience, tick, source, link) | S-DSK-1 Cable traffic | C → B | Core | §4.5 |
| `Event`s (this tick) | Annex of a cable without link; S-DSK-1 "Events" register | R | Core | `AiDecision` opens its utility breakdown |
| `explain`, `explain_at`, `explain_many`, `explain_change`, `list_vars` | Annex drawer; console | B | Core | §4.3.2 |
| `Belief` (scale, components), `BeliefBlock::get` | Every belief readout | Bel | Core | Evidence on file needs observations kept → **P-02-U1** |
| Time series for small multiples | Treasury, Government, Forces charts | Ch | Core | `Recorder` undefined → **P-02-U3** |
| `Delegation`, `SetDelegation`, `advise` | S-DSK-3, S-DSK-4 | E, memo | Core | |
| Orders issued by Auto subsystems and their gate results; pure validation of a draft directive | S-DSK-4 Auto report; directive tray | R | Core | Not exposed → **P-02-U2** |
| `InterruptSet`, `History::advance`, `Stop` | Header "Advance"; S-SYS-1 Settings | E | Core | §4.5.4 |
| `HistoryConfig` | S-SYS-1 | E | Core | |
| Save, load, replay errors, `io_errors()` | S-SYS-2 | R | Core | #121 save-name sequence |
| Notification log over the run | S-DSK-1 cable archive | R | Core | → **P-02-U3** (amended v0.2) |
| End of run (end date, player's polity ended) | S-SYS-5 | report | Core | `Stop` has no end variant → **P-02-U5** |

**WS-03 Economy** (summary and detail sets, §3.16 there; bands §3.8)

| Output | Screen | Pattern | Tier | Note |
|---|---|---|---|---|
| Real GDP growth, inflation, unemployment (official, rounded) | Headline strip (GDP); S-TRS-1 | F, Ch | Core | Footnote "Official" (ECO-103, 104) |
| Debt/GDP, deficit/GDP, interest/revenue, treasury months | Headline; S-TRS-1 | F, Ch | Core | Currency and % GDP together |
| 10-yr yield, spread, rating | S-TRS-3 | F, B | Core | Yield breakdown (ECO-060) |
| Projection fan (debt/GDP, inflation; mid/low/high) | S-TRS-1, S-TRS-3; budget editor projection | Ch (box per year) | Core | `econ::project` |
| Active warning bands | S-TRS-1 band marks; cables `eco.*` | F, C | Core | |
| Budget by line with leakage; funded fraction of WS-05 lines | S-TRS-1 | R, B, E (`EnactBudget`, `Supplemental`) | Core | |
| Tax schedule editor; effective average and marginal rates by vigintile | S-TRS-2 | E (`EnactBudget` taxes, `AdjustTax`), Ch | Core | |
| Pre/post Gini, top 10/1/0.1% and bottom 50% shares (measured, true, augmented); five wealth groups with flow breakdown; income and wealth by vigintile | S-TRS-1 distribution panel | F, Ch (bars by vigintile), B | Core | |
| Incidence table (bin × tax) | S-TRS-6 Incidence (detail) | R | **Full** | Data stays Core (ECO-045, D-18(b)) → **P-03-U1** |
| Cohort pyramid (5-year bands) | S-TRS-6 | Ch | **Full** | → **P-03-U1**; draft band shown on S-FRC-6 from WS-04/WS-11 |
| Debt-change breakdown | S-TRS-3 | B | Core | ECO-054 |
| Sector table (output, capital, utilization) | S-TRS-4 | R | Core | |
| Structural beliefs with σ (six per polity) | S-TRS-3 (own); S-FOR-1, S-INT-1 (others) | Bel | Core | |
| Policy rate, CBI, FX, reserves, arrears, bailout offer | S-TRS-3 | F, E (`SetMonetary`, `SetDebtRule`, `DrawBailout`) | Core | `SetMonetary` shows its (1 − CBI) weight |
| Regulation, price controls, wage grid, LTV cap, investment directives; `IndustrialConversion`; `PublicInvestment` | S-TRS-4 | E | Core | LTV cap and mortgage deductibility fields hidden in Core (effect Full, ECO-148) [D] |
| Resource income (rents by kind, royalty, SOE take, diverted) | S-TRS-1 annex; S-TRS-5 | B | Core | |
| Reparations owed and received | S-TRS-3; S-FOR-2 | F | Core | |
| `EconOutcomes` per key | S-GOV-3 (factions' material term) | B | Core | |

**WS-04 Governance**

| Output | Screen | Pattern | Tier | Note |
|---|---|---|---|---|
| L, R, K, P, Σ, ρ, regime age, crisis flags | Headline (Σ, L, P); S-GOV-1 | F, Ch, B | Core | |
| Coup probability per coercive faction; revolution probability (annualized) | S-GOV-1 | F (model probability + estimative word), B | Core | Own model value, footnote "Model" |
| Eight policy axes; coalition ideal; ethics box | S-GOV-1 (rulers); S-GOV-2 | Ch (ruler), F | Core | |
| Institutions: weight, control shares, s̄, veto scopes, effects | S-GOV-2 | R, Ch (100% stacked bar), B | Core | §5 of the structure doc |
| Laws and options | S-GOV-2 | R, E (`SetLaw`, `AuthorizeOverride`) | Core | |
| Factions: clout, vote clout, coercion, U terms, approval, loyalty, color + glyph | S-GOV-3 | R, Ch (donut for clout only; diverging bar for approval), B | Core | Faction color/glyph fields Full (GOV-017); Core uses the §4.10.2 default palette by faction index |
| Coalition, θ, minority status, elections schedule and results | S-GOV-3, S-GOV-1 | F, E (`FormCoalition`, `SetRentAllocation`, `SetSpoils`) | Core | |
| Reform projects: support, π, transition | S-GOV-4 | R, E (`ProposeReform`, `CancelReform`, `DecreeReform`) | Core | |
| Unity intensity and effect | S-GOV-5 | F, E (`SetUnity`) | Core | |
| `gate_orders` verdict, PC cost, block reason | Every edit control; directive tray | gate line | Core | Margins per vetoing institution and ethics slack missing → **P-04-U2** |
| Preset applied | Office names (§4.6) | — | Core | Not stored → **P-04-U3** (fallback D11) |
| Lobby pressures; patron and rebel support; annexation unrest | S-GOV-1 and S-GOV-3 annexes | B | Core | Breakdown terms, no own screen |
| `SetConscriptionTerms` | S-FRC-6 Manpower | E | Core | `Subsystem::Gov` |
| `gov.*` notifications | S-DSK-1 | C | Core | |

**WS-05 R&D**

| Output | Screen | Pattern | Tier | Note |
|---|---|---|---|---|
| `TechState` (status, m_sci, priority); viability, perf, cost beliefs; `p_works` bands; gate hints; Boost edges | S-RND-1 Register | R, Bel (L3 Core) | Core | p_works < 0.10 and < 0.02 labels (§4.2.3 there) |
| Projects: progress, EAC, BAC, tests, review, funding, contractor, contract type | S-RND-2 | R, F, B, E (`StartDevelopment`, `StartDesign`, `ReviseDesign`, `SetProjectFunding`, `CancelProject`, `ChangeSpec`) | Core | |
| `estimate()` P50/P80 cost and months | S-RND-2, S-RND-4 order forms | Ch (box), F | Core | |
| Science allocation, priority, classification | S-RND-3 | E (`SetRndAllocation`, `SetResearchPriority`, `SetClassification`) | Core | |
| Designs: slot fills, `specified`/`achieved` `DesignStats`, `believed_stats` | S-RND-4 Design bureau | P, R | Core | Intervals for believed stats missing → **P-05-U1** |
| `auto_design` | S-RND-4 "Staff draft" | E | Core | |
| Production lines, deliveries, unit cost, `n_cum` | S-FRC-2 | R, F, E (`Procure`, `SetRate`, `StopProduction`) | Core | |
| `market_quotes`, offers, contracts, deals | S-FRC-2; S-FOR-5 | R, E (`RequestAcquisition`, `OfferAcquisition`, `RespondOffer`, `SetExportPolicy`) | Core | |
| Contractors (competence by domain, capital, distress) | S-RND-2 (name, contract only) | R | Core shape; detail **Full** | → **P-05-U2** |
| Civil TFP multipliers `M_s` | S-TRS-4 annex | B | Core | |
| `MacroRnd.level` of macro polities | S-FOR-1 | F (Estimate) | Core | |
| Full orders (`AdoptVenture`, `BailoutContractor`, `ReverseEngineer`) | hidden in Core | — | Full | |
| `rnd.*` notifications | S-DSK-1 | C | Core | |

**WS-06 Diplomacy, intelligence, AI**

| Output | Screen | Pattern | Tier | Note |
|---|---|---|---|---|
| Relations (affinity, alignment, threat) with breakdowns; reputation; strength tier | S-FOR-1 | F, B, R | Core | |
| Spheres, access `a_ij`, trade policy, alliances | S-FOR-4; Map alliance hatching; Map Blocs layer | R, E (`SetTradePolicy`), M | Core | |
| Alignment and threat toward the player (public relations and the player's beliefs) | S-MAP-1 Alignment layer; S-FOR-1 register | M, R | Core | D16 |
| Treaties and clauses; compliance beliefs `dip.compliance` | S-FOR-3 | R, Bel, E (`ProposeTreaty`, `RespondTreaty`, `WithdrawTreaty`) | Core | |
| Crises (aims, V_y, deadlines), wars (sides, aims, war burden), peace offers | S-FOR-2 | Sitrep, E (`IssueDemand`, `RespondDemand`, `ResolveCrisis`, `DeclareWar`, `JoinWar`, `LeaveWar`, `OfferPeace`, `RespondPeace`) | Core | |
| `dip.polity` beliefs (L, R, Σ of others) | S-INT-1, S-FOR-1 | Bel | Core | |
| Q_ij, CI_j, intel priority, espionage operations | S-INT-2 | F, B, E (`SetIntelPriority`, `SetEspionage`) | Core | |
| `rebel_support` operations | S-INT-4 | R, E (`SetRebelSupport`) | Core | |
| `AiDecision` (utility breakdown, runner-up) | Annex from cables and S-FOR-2 | B | Core | Public decisions only for foreign polities |
| `Strategy` of the player when delegated | S-DSK-4 (read-only) | R | Core | Player edits: Full (DIP-114, UI-128) |
| `ai::advise` | S-DSK-3 | memo | Core | Rationale per order → **P-06-U1** (Full) |
| `dip.*` notifications | S-DSK-1 | C | Core | |

**WS-07 Combat**

| Output | Screen | Pattern | Tier | Note |
|---|---|---|---|---|
| `EngagementRecord` (own units' ds, destroyed, captured, evaded, withdrew, munitions spent) | S-FRC-1 unit card history; Map engagements layer; `cbt.engagements` cable annex | R, M | Core | As-seen report → **P-07-U1** |
| Hits, leakers, overkill per unit | Engagement annex | R | **Full** | → **P-07-U2** |
| `control`, `controller()` | Map control layer; region card | M | Core | |
| `forecast` (p_win, loss shares) | `Deploy` with Attack posture in S-FRC-1 | Ch (box), F | Core | As-seen inputs (FRC-007) |
| ROE (resolved) | S-FRC-1 group card | F, E (`SetRoe`, WS-11 order) | Core | |
| `cbt.*` notifications | S-DSK-1 | C | Core | |

**WS-08a Setting and map**

| Output | Screen | Pattern | Tier | Note |
|---|---|---|---|---|
| Regions (name, terrain, lat/lon, area, island), edges, chokepoints | S-MAP-1 | M, region card | Core | Geometry P-08a-U1(a); fallback the generated map |
| `region_names` aliases | Map labels, region card | — | Core | |
| Polities (name, short name, adjective, provenance, capital); `default_high` | Everywhere; S-FOR-1; S-SYS-0 polity choice | — | Core | Provenance in the polity card |
| Alliances, subjects, claims | S-FOR-4; S-FOR-1; Map | M, R | Core (claims layer Full) | |
| `setting.disclaimer` | S-SYS-3 | text | Core | WLD-036 |
| Flags | Letterheads, country studies, map legend | — | Core | P-08a-U1(b); generated fallback |
| Identity color | Map fills, seals | — | Core | **P-08a-U1(d)**, fallback D10 |

**WS-08b Space**

| Output | Screen | Pattern | Tier | Note |
|---|---|---|---|---|
| Bodies, nodes, transfers (Δv, months, windows) known to the player (`knows_body`) | S-MAP-2 | M | Core | |
| Missions, spacecraft positions, launch-vehicle stock | S-MAP-2 | R, M, E (`Launch` with `plan_path`) | Core | |
| Facilities (built mass, supply fraction, stock, assignment) | S-MAP-2 | R, E (`BuildFacility`, `SetFacility`, `Abandon`) | Core | |
| Own `orbital_assets` by regime | S-MAP-2; S-FRC-7 | F | Core | Others' orbital assets are private (ARC-012) |
| Notifications | — | C | Core | None defined → **P-08b-U1** |

**WS-08c Resources**

| Output | Screen | Pattern | Tier | Note |
|---|---|---|---|---|
| Deposits known to the player: size and quality beliefs, `deposit_npv`, development state | S-TRS-5 | R, Bel, E (`Survey`, `DevelopDeposit`) | Core | |
| World commodity prices; net positions | S-TRS-5 | F, Ch | Core | |
| Fissile self-sufficiency | S-FRC-7 | F | Core | |
| Resource layer on the map | S-MAP-1 | M | **Full** | UI-125 |
| Notifications | — | C | Core | None defined → **P-08c-U1** |

**WS-11 Forces**

| Output | Screen | Pattern | Tier | Note |
|---|---|---|---|---|
| Units (template, version, status, s, r, y, experience, location, posture, path, home base); headline scalars; potential index by domain | S-FRC-1 | R, card, B (Lazy) | Core | |
| Groups, ROE, deployment | S-FRC-1 | E (`FormGroup`, `EditGroup`, `DisbandGroup`, `Deploy`, `SetRoe`, `SetUnitStatus`, `Mobilize`, `Demobilize`, `Decommission`) | Core | |
| Templates and versions, doctrine | S-FRC-3 | R, E (`DefineTemplate`, `RetireTemplate`, `RaiseUnit`, `RefitUnit`, `SetDoctrine`) | Core | |
| Bases (kind, level, capacity, host, active) | S-FRC-4; Map | R, M, E (`BuildBase`, `CloseBase`, `Rebase`) | Core | |
| Munitions lots by holder | S-FRC-5 | R, E (`TransferMunitions`) | Core | |
| Manpower: class stocks vs demand, pipeline, readiness by service, priorities | S-FRC-6 | F, Ch, B, E (`SetClassPriority`, `SetServicePriority`) | Core | Training and accession orders Full (locked in Core: hidden) |
| Warheads, second strike, production | S-FRC-7 | F, E (`SetWarheadProduction`, `NuclearTest`, `NuclearRelease`) | Core | |
| `isr_coverage` | S-INT-3 | F, M | Core | |
| `force.intel` beliefs of others (6 subjects) | S-INT-1, S-FOR-1 | Bel | Core | |
| Foreign unit picture on the map: contact log, last known positions ≤ 3 months | S-MAP-1; S-FRC-1 contacts register | M (APP-6 Suspect/Anticipated, age label) | Core | → **P-11-U1** (amended v0.2), intel sightings **P-06-U2** |
| Depot stock | S-FRC-2 | R | Core | |
| `frc.*` notifications | S-DSK-1 | C | Core | |

**ConOps / other**

| Output | Screen | Tier |
|---|---|---|
| Retrospective scoring dashboards (ConOps §2) | S-SYS-4 | Full (UI-127) |
| Lore popups, trigger → choice events (D-3) | consume notifications | Full (UI-133) |

### 3.3 IPC contract (ADR-0002, WS-02 §3.5, §3.7)

The client is a Tauri 2 webview with plain JS and SVG (ADR-0002: no framework until complexity forces one). `app/src-tauri` (WS-09) owns the IPC layer; it links `sim-core` and holds the `History`. The surface is coarse: one snapshot per tick plus on-demand queries [D].

```rust
// app/src-tauri, serialized with serde (JSON) [D]
pub struct PlayerSnapshot {
    pub tick: Tick, pub date: YearMonth, pub player: PolityId,
    pub family: OfficeFamilyId, pub delegation: [Delegation; SUBSYSTEMS],
    pub headline: Vec<Figure>,                 // D3
    pub notifications: Vec<CableItem>,         // visible to the player since the last stop (§4.5)
    pub sheets: Sheets,                        // per department: the L0/L1 data of every Core desk (§3.2)
    pub map: MapState,                         // owner, controller per region; own and allied units; bases; contacts (P-11-U1)
    pub sol: SolState,                         // known bodies, nodes, own missions and facilities
}
pub struct Figure { pub key: Option<VarKey>, pub label: String, pub value: f64, pub unit: Unit,
                    pub basis: Basis, pub change: Option<f64>, pub band: Option<BandState> }
pub enum Basis { Observed, Official, Model, Estimate { p10: f64, p90: f64 } }
pub struct CableItem { pub n: Notification, pub tick: Tick, pub precedence: Precedence }
```

`Sheets` holds one struct per department whose fields are exactly the Core rows of §3.2 for that department; adding a screen field is a WS-09 change, not a sim-core change.

**Commands and queries** (Tauri commands; all pure except the four marked *state*):

| Call | Returns | Source | Latency target [D] |
|---|---|---|---|
| `new_game(scenario, seed, player)` *state*, `load(path)` *state*, `save(name)` *state* | snapshot / ok | WS-02 §3.7 | load ≤ 2 s |
| `sign(orders, mode)` *state*, mode = `Step` or `Advance(InterruptSet)` | `(Stop, PlayerSnapshot)` | `History::step` / `advance` | tick time + ≤ 150 ms |
| `snapshot()` | `PlayerSnapshot` | built from `PolityView` + own blocks | build ≤ 50 ms, ≤ 2 MB JSON at Core counts |
| `explain(key, tick)`, `explain_change(key, tick)` | `Breakdown` | `explain_at`, `explain_change` | ≤ 50 ms from the ring; else "Recomputing" shown after 200 ms |
| `series(keys, months)` | values per tick | `Recorder` (P-02-U3); fallback: ring | ≤ 50 ms |
| `belief(subject)` | `BeliefReadout { mean, sigma, p10, p50, p90, p_true?, comps, prior, evidence }` | `BeliefBlock::get`, content prior, kept observations (P-02-U1) | ≤ 50 ms |
| `validate(orders)` | per order: rejection or gate with margins | P-02-U2, `gate_orders` + P-04-U2 | ≤ 100 ms |
| `gate_preview(order)` | as above, one order, in tray context | P-04-U2 | ≤ 100 ms |
| `project(draft)` | `Projection` | WS-03 `econ::project` | ≤ 100 ms |
| `estimate(draft)`, `market_quotes(item)`, `believed_stats(design)`, `auto_design(hull, objective)` | per WS-05 §3.10 (+ P-05-U1) | WS-05 | ≤ 100 ms |
| `forecast(input)` | `Forecast` | WS-07 §3.6 on as-seen views | ≤ 100 ms |
| `plan_path(...)` | path, Δv, months | WS-08b | ≤ 100 ms |
| `advise(subsystem)` | orders (+ rationale, P-06-U1) | WS-02 `advise` / WS-06 `ai::advise` | ≤ 200 ms each |
| `engagements(tick)` | as-seen reports | P-07-U1 | ≤ 50 ms |
| `list_vars()` | `VarKey`s the player may open | `list_vars` filtered to own and public | ≤ 50 ms |

**Rules [D].**
- The snapshot builder takes `&PolityView` and the player's own blocks only; it has no parameter through which `&Truth` can reach it (UI-020).
- Results for a committed tick are immutable, so the client caches them by `(tick, call, args)` in an LRU of 2,000 entries; draft-dependent calls (`project`, `estimate`, `gate_preview`, `validate`) are not cached across edits. A new tick clears nothing older; loading a save clears everything.
- The simulation runs off the UI thread (`spawn_blocking`); the UI accepts input within 100 ms during a tick and shows "Month in progress" (UI-104).
- The latency targets are for a release build at the Core counts (1 player + 3 HF AI + macro polities to 55) on the dev machine, measured by a bench test (UI-102).

## 4. Design

### 4.1 Screen inventory

Departments are fixed (F1–F8); desks list the decision screen first. Genres per direction §2. Board = canvas board number.

| ID | Department › Desk | Purpose; decisions served | Genre | Board | Tier |
|---|---|---|---|---|---|
| S-DSK-1 | Desk › Cable traffic | Read the month's notifications by precedence; decide where to act; deadlines register (every pending answer with its deadline); cable archive | Cable list + cable | 1 | Core |
| S-DSK-2 | Desk › Pending directive | Review, edit, reorder, validate, sign the month's orders | Directive | 1, 3 | Core |
| S-DSK-3 | Desk › Staff recommendations | Concur / Non-concur / See me on Advisor memoranda | Memorandum | 1 | Core |
| S-DSK-4 | Desk › Delegation | Set Manual / Advisor / Auto per subsystem; read Auto reports; player strategy (read-only) | Register + report | — | Core |
| S-TRS-1 | Treasury › Bulletin and budget | Fiscal position; enact the annual budget; supplementals | Bulletin + Directive editor (two-panel) | 3 | Core |
| S-TRS-2 | Treasury › Taxes | Tax schedule; monthly discretionary changes within the band | Bulletin | 3 | Core |
| S-TRS-3 | Treasury › Debt and monetary | Yields, rating, reserves, FX, own structural beliefs; monetary stance, debt rule, bailout | Bulletin + Estimate | — | Core |
| S-TRS-4 | Treasury › Regulation and industry | Regulation, price controls, wage grid, investment directives; public investment; industrial conversion; sector table | Bulletin | — | Core (D8) |
| S-TRS-5 | Treasury › Resources | Deposit register, surveys, development, world prices, rents | Register | — | Core (D8) |
| S-TRS-6 | Treasury › Incidence (detail) | Incidence table, cohort pyramid | Bulletin | — | Full |
| S-GOV-1 | Government › Situation report | Legitimacy, unrest, net support, corruption, PC, coup and revolution risk, axes, elections | Situation report | 4 | Core |
| S-GOV-2 | Government › Institutions and laws | Institution weights, vetoes, control, effects, ethics box; laws | Register | 4 | Core |
| S-GOV-3 | Government › Coalition | Factions by clout; approval; coalition; rents and spoils | Register + donut | 4 | Core |
| S-GOV-4 | Government › Reform projects | Propose, cancel or decree reforms | Register + Memorandum | — | Core |
| S-GOV-5 | Government › Unity program | Unity intensity | Bulletin | — | Core |
| S-RND-1 | Research and design › Register | Domain × generation register with beliefs and redactions | Register | 2 | Core |
| S-RND-2 | Research and design › Projects | Start, fund, change, cancel projects; P50/P80 | Register + Estimate | 2 | Core |
| S-RND-3 | Research and design › Science | Science allocation, priority, classification | Bulletin | — | Core |
| S-RND-4 | Research and design › Design bureau | Recognition plate, slots, staff draft; start or revise designs | Plate (two-panel) | 6 | Core |
| S-FRC-1 | Forces › Order of battle | Units and groups; deploy, posture, ROE, status, mobilization | Register + card | 5 | Core |
| S-FRC-2 | Forces › Procurement | Lines, deliveries, catalogue and quotes, offers, depot | Register | 7 | Core |
| S-FRC-3 | Forces › Templates | Templates and versions; raise, refit, doctrine | Register | — | Core |
| S-FRC-4 | Forces › Basing | Bases; build, close, rebase | Register | — | Core |
| S-FRC-5 | Forces › Munitions | Lots by holder; transfers | Register | — | Core |
| S-FRC-6 | Forces › Manpower | Class stocks vs demand, readiness, priorities, conscription terms | Bulletin | — | Core |
| S-FRC-7 | Forces › Strategic forces | Warheads, second strike, production, tests, release | Situation report | — | Core |
| S-MAP-1 | Map › Earth | Region map with layers; region card | Map (two-panel) | 10 | Core |
| S-MAP-2 | Map › Sol | Sol node graph; launches, missions, facilities | Map + register | — | Core (D8) |
| S-FOR-1 | Foreign affairs › Country studies | Register of all known polities (sortable by strength tier, relation, alignment), then per polity: public data, our estimates, relations, treaties | Estimate (two-panel) | 8 | Core |
| S-FOR-2 | Foreign affairs › Crises and wars | Demands, deadlines, wars, peace | Situation report | — | Core (D8) |
| S-FOR-3 | Foreign affairs › Treaties | Treaties, clauses, compliance | Register | 8 | Core |
| S-FOR-4 | Foreign affairs › Blocs | Alliances, spheres, access, trade policy | Register | 8 | Core |
| S-FOR-5 | Foreign affairs › Arms exports | Export policy, offers, requests, deals | Register | — | Core |
| S-INT-1 | Intelligence › Estimates | Key judgments per target with estimative words and confidence | Estimate | 9 | Core |
| S-INT-2 | Intelligence › Collection | Collection quality, CI, priorities, espionage | Register | 9 | Core |
| S-INT-3 | Intelligence › Coverage | ISR coverage by target | Register + map inset | — | Core |
| S-INT-4 | Intelligence › Covert action | Rebel-support operations | Register | — | Core (D8) |
| S-SYS-0 | System › Title and new game | Continue, load, new game (setting, scenario, polity with its provenance card, seed, delegation defaults), credits, quit | Official publication | — | Core (D17) |
| S-SYS-1 | System › Settings | Interrupts and cap, delegation defaults, contact age shown, history ring, accessibility | Form | — | Core |
| S-SYS-2 | System › Save/load | Saves, autosaves, load errors | Register | — | Core |
| S-SYS-3 | System › Credits and disclaimer | Disclaimer (WLD-036), attributions | Official publication | — | Core |
| S-SYS-4 | System › Scoring | Retrospective dashboards | Bulletin | — | Full |
| S-SYS-5 | System › End of administration | The run's end (end date, quit, or the player's polity absorbed or extinguished): a closing report of the polity's figures over the run, final save, return to title | Official publication | — | Core (D17) |

**Order kinds by department** (the add-order menu, UI-042). Every Core `OrderKind` appears in exactly one department's menu [D]:

| Department | Order kinds |
|---|---|
| Desk | `SetDelegation` |
| Treasury | `EnactBudget`, `AdjustTax`, `Supplemental`, `PublicInvestment`, `SetRegulation`, `IndustrialConversion`, `SetMonetary`, `SetDebtRule`, `DrawBailout`, `Survey`, `DevelopDeposit` |
| Government | `SetLaw`, `FormCoalition`, `SetRentAllocation`, `SetSpoils`, `SetUnity`, `AuthorizeOverride`, `ProposeReform`, `CancelReform`, `DecreeReform` |
| Research and design | `SetRndAllocation`, `SetResearchPriority`, `SetClassification`, `StartDevelopment`, `StartDesign`, `ReviseDesign`, `ChangeSpec`, `SetProjectFunding`, `CancelProject` |
| Forces | `Procure`, `SetRate`, `StopProduction`, `RequestAcquisition`, `RespondOffer` (as buyer), `DefineTemplate`, `RetireTemplate`, `RaiseUnit`, `RefitUnit`, `SetUnitStatus`, `Decommission`, `Mobilize`, `Demobilize`, `SetClassPriority`, `SetServicePriority`, `FormGroup`, `EditGroup`, `DisbandGroup`, `SetRoe`, `Deploy`, `Rebase`, `BuildBase`, `CloseBase`, `TransferMunitions`, `SetDoctrine`, `SetWarheadProduction`, `NuclearTest`, `NuclearRelease`, `SetConscriptionTerms` |
| Map (Sol) | `Launch`, `BuildFacility`, `SetFacility`, `Abandon` |
| Foreign affairs | `IssueDemand`, `RespondDemand`, `ResolveCrisis`, `DeclareWar`, `JoinWar`, `LeaveWar`, `OfferPeace`, `RespondPeace`, `ProposeTreaty`, `RespondTreaty`, `WithdrawTreaty`, `SetTradePolicy`, `SetExportPolicy`, `OfferAcquisition`, `RespondOffer` (as seller) |
| Intelligence | `SetIntelPriority`, `SetEspionage`, `SetRebelSupport` |

Hidden in Core (Full or rejected in Core): `AdoptVenture`, `BailoutContractor`, `ReverseEngineer`, `SellUnit`, `SellEquipment`, `SetTrainingProgram`, `SetAccessionPolicy`, player `SetStrategy`, `SetTier`. The menu's department follows the screen where the decision is made, not `OrderKind::subsystem()`; delegation still follows `subsystem()` (UI-042).

### 4.2 Documents, genres and tone

- **Letterhead** (official publications, memoranda): seal, office name in Times small caps, polity name, date, serial "<YYYY-MM>/<nnn>". **Internal documents**: Courier, a header block (FROM, TO, SUBJECT, DATE), numbered paragraphs, bottom line first.
- **Classification banner**: top and bottom of each document. Flavor text ("INTERNAL", "RESTRICTED") on every genre except intelligence products and anything derived from them, where the banner states the source reliability (§4.4.5).
- **Tables and figures**: numbered captions ("Table 3", "Figure 2"), units in every column head, tabular numerals in Plex Mono.
- **Tone (UI-014)**: terse and formal; numbered paragraphs; no rhetorical questions; no second person in documents; no explanatory asides about the game; units and dates in every figure. Display text is content (P-6).
- **Flavor (UI-016, D15)**: front-facing official documents may carry one or two diegetic lines in the voice of the office (a Treasury bulletin's preamble, a minister's closing line in a memorandum, a communiqué's formula). Flavor sits outside numbered paragraphs, carries no figure, and is chosen deterministically from content by (kind, tick). Technical, military and intelligence products carry none.
- **Chart vocabulary** per the structure doc §4: small multiples (36 months), 100% stacked bars, donut only for the top-level clout split, bars by vigintile, box = 80% interval with a tick at the point estimate, rulers for axes, breakdown tables or text waterfalls. Box-and-whisker is never used for exact compositions.

Wireframe, the Desk (S-DSK-1), 1920×1080:

```
┌ ORCHESTRA ▸ Desk ▸ Cable traffic ─────────────── JAN 1956 · T+12 ── [A] Advance ── [Ctrl+Enter] Sign ┐
│ GDP 41.2 bn ▲0.3% │ TREAS 2.5 mo ▼0.1 │ DEBT 61% ▲0.4 │ STAB +0.12 │ LEGIT 0.58 │ PC 34 ▲4 │ DIR 3  │
├────────┬──────────────────────────────────────────────┬──────────────────────────────────────────────┤
│▣ F1 Dsk│ FLASH  010000Z JAN 56  FM DEFENSE            │  [ seal ]  ATLANTICAN DEPARTMENT OF DEFENSE   │
│  Cables│   SUBJ: WAR DECLARED BY DONOVIA         ▸    │  MEMORANDUM FOR THE PRESIDENT                │
│  Direct│ IMMED  010000Z JAN 56  FM FOREIGN AFFAIRS    │  SUBJECT: War declared by Donovia            │
│  Recom.│   SUBJ: DEMAND RECEIVED (DEADLINE 3 MO) ▸    │  1. (BLUF) Donovia declared war ...          │
│  Deleg.│ PRIORITY  FM TREASURY  DEFICIT ABOVE 6%  ▸   │  2. Aims: ...                    ¹ Annex A   │
│▢ F2 Trs│ ROUTINE  (7)  DELIVERIES               ▸    │  [Open crisis desk]  [Add order]             │
│▢ F3 Gov│ ...                                          │                                              │
├────────┴──────────────────────────────────────────────┴──────────────── annex drawer (right) ───────┤
```

### 4.3 Shared patterns

**4.3.1 Figure.** Value, unit, basis footnote and monthly change. Basis: *Observed* (own state known exactly), *Official* (official statistic, ECO-103), *Model* (own model probability, e.g. coup risk), *Estimate* (a belief; shown with its 80% interval). Fiscal figures show currency and % GDP together. Rounding per WS-03 §3.16 for summary figures; detail unrounded to 3 significant figures. Selecting a figure (click or `B`) opens its breakdown (UI-022).

**4.3.2 Breakdown annex.** Opens in the right drawer: terms that sum to the value (a "Rounding" line if display rounding leaves a gap), each linked term opens the linked breakdown (two deep, breadcrumb, `Esc` closes the top one), a "Change since last month" column from `explain_change`, and a 36-month small multiple from `series`. For a tick outside the ring the annex shows "Recomputing" and never a stale value (UI-024). Discrete variables (control, status) show their event record instead.

```
ANNEX B-1  Debt/GDP, Jan 1956 = 61.2 %          Change since Dec: +0.4 pp
 Term                         Value     Δ
 Previous                     60.8 %
 Interest–growth differential  +0.3     +0.1
 Primary deficit               +0.5     +0.2
 Inflation erosion             −0.3     −0.1
 FX valuation                  −0.1      0.0
 Stock-flow adjustment          0.0      0.0
 Total                        61.2 %   +0.4    ▁▂▃▃▄▅▅▆ (36 mo)
```

**4.3.3 Belief readout (P-2).** Four depths [D, direction §5]:

| Depth | Shows | Where |
|---|---|---|
| L0 | Word or figure in the document: a point estimate with its 80% interval, an estimative word with its band, a block histogram for a multimodal belief, or a redaction bar for an unknown subject | Inline |
| L1 | Footnote: basis (Estimate), interval or band, last observation date | Footnote |
| L2 | Annex: interval box, histogram, change since last month (belief at t−1 vs t from the ring), evidence on file (observations, P-02-U1) | Drawer |
| L3 | Statistical basis: prior, components (weight, μ, σ on the belief's scale), each observation's noise σ and, for binary evidence, its likelihood ratio from |ln LR| = 2/(σ_o² + σ_c²), sign from the observed value (WS-05 §4.2.3 inverted); posterior | Drawer, "Annex C-1"; Core for R&D and intelligence beliefs, Full elsewhere |

Rules [D]:
- **Interval:** p10–p90 of the belief's mixture on its natural scale, computed in `app/src-tauri` from the components by bisection on the CDF (no sim-core change). Symmetric Normal beliefs on a linear scale may print "μ ± half-width".
- **Multimodal:** a block histogram (16 bins over p1–p99, eight block heights ▁–█) when ≥ 2 components each have weight ≥ 0.1 and their means differ by more than the larger σ.
- **Probabilities** (p_works, violation, coup and revolution risk) print as an ICD 203 word with its band. Assignment is half-open so each p maps to one word: [0, 0.05) almost no chance · [0.05, 0.20) very unlikely · [0.20, 0.45) unlikely · [0.45, 0.55] roughly even chance · (0.55, 0.80] likely · (0.80, 0.95] very likely · (0.95, 1] almost certain. p < 0.01 and p > 0.99 keep the end words; the numeric band is never shown beyond 1–99% [D on V].
- **Unknown subjects** show a fixed-width redaction bar (eight blocks) whatever the name length.
- **R&D labels:** WS-05's p_works bands label the register: "likely dead end" (< 0.10), "consensus dead end" (< 0.02).

**4.3.4 Edit control.** Every continuous order parameter is a slider plus a number field that stay equal, with bounds and step from the order's validation range (content). Discrete parameters use steppers or option lists. While the value changes (debounced 150 ms) the control shows:
- the live projection where the owner supplies one: WS-03 `project` (amount, % GDP, change against last year, 60-month fan), WS-05 `estimate` (P50/P80), WS-07 `forecast` (p_win box), WS-08b `plan_path` (Δv, months), WS-08c `deposit_npv`;
- the gates, from `gate_preview` in the context of the current tray: ethics (pass, or the axis and its slack), each vetoing institution's verdict and margin (P-04-U2; until applied, the verdict only), the PC cost and PC remaining after the tray, and any validation rejection.

Nothing applies until "Save to directive". Wireframe (budget line):

```
 DEFENSE (line 07)          [■■■■■■■■■■■■■■■■□□□□□□]  [  4.10 ] bn RC   3.2 % GDP   +0.4 vs 1955
 Projection 1960: debt/GDP  ├──[■■■■|■■■]──┤ 58–66 %   deficit 2.1 % ± 0.6
 Gates  Ethics: PASS   Legislature (budget): APPROVES  margin +0.011   PC 0   PC after tray 22
                                                           [Save to directive]  [Reset]
```

**4.3.5 Order lifecycle and directive tray.** Draft → saved to directive → validated → signed → executed (R1) → reported. The tray (`D`, or S-DSK-2 in full) lists every order with its department, a one-line summary, its source (player, Advisor memo), and its gate line. The player may edit (reopens the editor prefilled), remove and reorder; order matters because PC accumulates in log order (WS-04 §3.4), so the tray shows PC remaining after each line. **Validate** runs `validate` on the whole tray and shows every block and cost together. **Sign** (`Ctrl+Enter`) submits the tray as player orders, in tray order, for the current tick, then steps or advances (§4.5.4). Orders for a subsystem on Auto are greyed "Delegated" and cannot be signed (WS-02 D1 rule). Next month each executed order's effect cable links back to it, and a rejected order raises the owner's `*.order_rejected` cable.

**4.3.6 Register.** Sortable, filterable table with search; the default sort serves the decision (clout, weight, relation, price, EAC); arrow keys move, `Enter` opens the row's document in the pane; columns carry units; belief columns use L0 readouts.

**4.3.7 Staff recommendation (Advisor).** At month open, for each subsystem on Advisor, the client calls `advise(subsystem)` once and files a memorandum: "MEMORANDUM FOR THE <head-of-government title> / FROM: <office head> / SUBJECT: Recommended orders, <Month YYYY>", paragraph 1 the bottom line, then one numbered paragraph per order with its projection and gate line. **Concur** adds every order to the tray marked "Advisor"; **Non-concur** files the memo; **See me** opens the editors prefilled. Kept orders are ordinary player orders and enter the input log (WS-02 §3.3).

**4.3.8 Auto report.** For each subsystem on Auto, a monthly "REPORT OF ORDERS ISSUED" from its office: each order the D2 policy issued for the player, with its gate result and, next month, its effect cable (P-02-U2). Until P-02-U2 is applied the report lists the subsystem's `*.order_rejected` cables only [D].

### 4.4 Uncertainty and intelligence products

**4.4.1** Intelligence estimates (S-INT-1) follow the ICD 203 form: key judgments first, each with an estimative word and band, then the analytic confidence and the basis. Words come from the first ICD 203 row only; rows are never mixed (UI-030).

**4.4.2 Analytic confidence [D]:** High, Moderate or Low, from the relative width of the 80% interval for continuous judgments (< 0.2, < 0.5, else Low, width ÷ |median|) and from the source's collection quality Q for binary judgments (Q ≥ 4 High, 1 ≤ Q < 4 Moderate, else Low).

**4.4.3** Probabilities the polity computes about itself (its own coup or revolution risk) are *Model*, not estimates: printed as a percentage plus the word, footnote "Model".

**4.4.4** Country studies (S-FOR-1) show public aggregates (`PublicAggregates`) as Observed and every belief as Estimate with its box.

**4.4.5 Reliability marking [D, scale R]:** intelligence banners carry a source reliability letter on the NATO Admiralty scale: B "usually reliable" Q ≥ 4, C "fairly reliable" 1 ≤ Q < 4, D "not usually reliable" 0 < Q < 1, F "cannot be judged" public baseline only.

### 4.5 Notifications (SYS-012)

**4.5.1 Precedence [D].**

| Severity (WS-02) | Precedence | Display |
|---|---|---|
| Critical | IMMEDIATE; FLASH if the kind's `flash` flag is set | Expanded at the top; never bundled; stops advance (always on) |
| Warning | PRIORITY; IMMEDIATE if the kind's `action` flag is set | Listed; bundled by (kind, subject) |
| Info | ROUTINE | Bundled by kind per month |

Content flags [D]: `flash` on `dip.war_declared` (player a principal), `dip.nuclear_use`, `gov.coup` and `gov.revolution` when Critical, `gov.extrication`, `dip.regime_imposed` and `dip.polity_absorbed` when the player is the target. `action` on `dip.casus_foederis`, `dip.crisis_demand`, `dip.peace_offered`, `dip.treaty_proposed`, `rnd.offer_received`. Sort: precedence, then tick (newest first), then kind.

**4.5.2 Cable.** Content `content/core/ui/cables.ron` holds one row per registered kind (§6.1): originator role, subject and body templates with named slots filled from the notification's subject, payload and link, the two flags, and the interrupt group. Date-time group: `DD0000Z MON YY` from `header.date()` with day 01 [D]. A cable with a `link` opens its breakdown; a cable without one opens its event record (WS-02 allows `None` only for a discrete fact with an event).

**4.5.3 Bundling [D].** Over the period since the last stop: ROUTINE items of one kind form one cable listing each subject with its tick; PRIORITY items of one (kind, subject) form one cable with a count and the latest values; IMMEDIATE and FLASH are never bundled. Every bundled item stays reachable from its cable.

**4.5.4 Interrupts and advance.** S-SYS-1 edits the session's `InterruptSet` (WS-02 §3.3): kinds grouped by ConOps D-2 categories (warning band crossed, war or crisis, project gate, election, coup or revolution, delivery), each group expandable to its kinds. Defaults: the owners' ● marks. Every Critical kind is shown locked on (WS-02). The three WS-06 deadline kinds are locked on while `dip` is not Auto (D2). Cap: {1, 3, 6, 12, 24, 60}, default 12. The interrupt set is a session setting saved with user settings, not in `World` (WS-02). **Advance** (`A`) signs the directive and calls `History::advance`; the stop shows the triggering cables first.

### 4.6 Office names, seals and flags

**4.6.1 Rule [D].** `office(role, family, adjective)` is a pure function of content: no RNG, same inputs, same string. Family from the preset (P-04-U3) or the nearest preset (D11). Families per direction §3: presidential, parliamentary, single-party, junta, personalist, monarchy, theocracy, oligarchic, colonial. Roles: treasury, statistics, interior, foreign affairs, defense, research and engineering, space, intelligence, chief of staff, central bank (only when `cbi` > 0.5 [D]).

**4.6.2 Schema** (`content/core/ui/offices.ron`, owned by WS-09):

```rust
struct OfficeTable { families: Vec<Family>, roles: Vec<Role>, overrides: Vec<RoleOverride> }
struct Family { id: String, presets: Vec<String>,            // WS-04 §6.1 preset IDs; each preset in exactly one family
                body: String, head: String,                  // e.g. "Ministry", "Minister"
                hog_title: String,                           // "Prime Minister"; memoranda address "FOR THE PRIME MINISTER"
                hog_office: String }                         // "Office of the Prime Minister"
struct Role { id: String, domain: String,                    // default domain, e.g. "Finance"
              body_pattern: String,                          // default "{adj} {body} of {domain}"
              head_pattern: String,                          // default "{head} of {domain}"
              emblem: Emblem }                               // seal center (§4.6.4)
struct RoleOverride { role: String, family: String, domain: Option<String>,
                      body_pattern: Option<String>, head_pattern: Option<String> }
// e.g. (treasury, presidential): domain "the Treasury"; (central_bank, *): body_pattern "{adj} State Bank"
```

Placeholders: `{adj}` the polity adjective (WS-08a), `{body}`, `{head}`, `{domain}`. Validation: every WS-04 preset is in exactly one family; every (role, family) resolves to a non-empty body and head. Monarchy `hog_title`: "Their Majesty, the Sovereign" (Sean, v0.2); memoranda read "MEMORANDUM FOR THEIR MAJESTY, THE SOVEREIGN". Per-polity curated names: optional `content/settings/<s>/offices.ron` with the same `RoleOverride` rows keyed also by polity (Full, P-08a-U1(c), UI-121).

**4.6.3 Rename cable [D].** When the player's family changes between ticks, the `gov.regime_changed` cable gains a paragraph listing each office's old and new name; no new notification kind is needed. Letterheads switch from that tick.

**4.6.4 Seals [D].** Generated SVG, 2-color (identity color on paper): outer ring text = office name in capitals; inner ring text = polity name; center emblem from `Role.emblem` ∈ {scales, key, shield, star, wheel, laurel}, or by family for the head of government's seal; ring ornament (0, 3, 5 or 7 stars; plain or beaded divider) chosen by FNV-1a 32-bit of `polity content ID ‖ role` [D]. Inputs only: content ID, role, office name, polity name, identity color. No real-world seal or emblem is drawn. Curated seals: Full (UI-121).

**4.6.5 Flags [D].** If `Polity.flag` is set (P-08a-U1(b)), the asset is shown and the credits list its source and distribution statement (#154). Otherwise a generated flag: layout from FNV-1a of the content ID ∈ {vertical tricolor, horizontal tricolor, field with canton emblem, bicolor with emblem}, colors from the identity color and two palette neighbors, emblem from {star, wheel, laurel}. Generated flags are drawn only for polities without a content flag.

**4.6.6 Identity colors.** `Polity.color` if set (P-08a-U1(d)); else D10's greedy coloring over the 12 identity tints (§4.10.2): each polity takes the first tint, in palette order, whose CVD ΔE to every already-colored neighbor is ≥ 8, else the first with ≥ 6 (borders and labels then carry the difference), else the best available.

### 4.7 Symbology

- **Library:** milsymbol, pinned version, bundled with the app (no network). APP-6 D numeric SIDCs (D, §2.2).
- **SIDC mapping:** content `content/core/ui/app6.ron`: per WS-11 template line (and per Core hull class for single-hull units) the symbol set and entity code; echelon amplifier from WS-11 §4.1 echelons; mobility and modifiers optional. Validation: every Core template and hull class has a row (UI-080).
- **Standard identity [D, codes R]:** own units Friend; units of a polity with a Defense treaty with the player Friend; at war with the player (`wars()`, public) Hostile; a polity whose believed threat toward the player exceeds the WS-06 hostile-posture threshold and is not at war Suspect; other polities Neutral; a contact whose owner is not identified Unknown.
- **Status [D]:** Present for own and allied units and for contacts observed this tick; Anticipated (dashed frame) with an age label ("−1 mo" to "−3 mo") for contacts from the contact log not observed this tick (D14, P-11-U1). Contacts older than the player's chosen age are not drawn. Intelligence-sourced contacts carry the reliability letter of their source (§4.4.5).
- **Reserved colors:** APP-6 affiliation fills are used for nothing else (UI-082). Allied relations on the map use border hatching, not fills (direction §6).
- **Installations:** bases as APP-6 installation symbols by base kind (mapping in `app6.ron`).

### 4.8 Map

**4.8.1 Earth (S-MAP-1).** Stylized region map in the manner of a Diplomacy board: flat fills, bold borders, unit symbols on region centers. Geometry from Natural Earth admin-1 merged to the WS-08a regions (P-08a-U1(a), #155); until applied, the generated region geometry of `docs/setting/date/map-1955.svg` is the fallback.

| Layer | Content | Tier |
|---|---|---|
| Political | Owner fill in identity color; capitals; polity labels | Core |
| Control | Occupation hatching in the controller's color | Core |
| Alliances | Border hatching per alliance with legend | Core |
| Units | APP-6 symbols: own and allied units; contacts (P-11-U1); up to three per region, then "+n" | Core |
| Bases | Installation symbols | Core |
| Lanes and chokepoints | SeaLane edges, chokepoint markers, strait crossings | Core |
| Alignment | Polity fills on the alignment scale toward the player: navy (aligned) through neutral gray to rust (hostile), from WS-06 alignment and threat beliefs; at-war polities rust with hatching; legend with the band values | Core (D16) |
| Blocs | Polity fills by alliance or sphere, faction-palette slots in bloc order, glyph at each capital | Core (D16) |
| Engagements | This month's engagement cells, linked to reports | Core |
| Terrain, resources, ISR coverage, supply, claims | Shading and markers | Full (UI-125) |

Region card (right panel): owner, controller, terrain, area, units and bases present, edges with kind and cost, claims. Keyboard: arrow keys move the focus to the neighbor nearest that bearing; `Enter` opens the card.

**4.8.2 Sol (S-MAP-2) [D].** Bodies the player knows (`knows_body`) on a horizontal axis at x ∝ log₁₀(heliocentric semi-major axis); moons below their primary at x of the primary, ordered by orbital radius; each body's nodes as a vertical ladder Surface → Low → Medium → Synchronous → High → Lagrange (bottom to top); transfer edges drawn with their Δv label; heliocentric legs as long horizontal edges with transit months in the annex. Own missions as movement arrows; facilities as installation marks with supply fraction. The layout is computed from content only, so it is identical for every run.

### 4.9 Recognition plates

- **Profile [D]:** one 1-bit pixel profile per Core hull class that is not a munition (content `content/core/ui/plates/<hull_class>.ron`: a bitmap of rows of `#` and `.`, at most 160 × 64, plus anchor points per slot index). Rendered as SVG `<rect>`s with `shape-rendering: crispEdges` at an integer scale on a dark plate inside the manila document.
- **Callouts:** one leader line per filled slot from its anchor to a label: slot name, component name, and its key assessed performance with interval.
- **Stats block:** WS-05 `DesignStats` headline fields and WS-11's six headline scalars (§4.3.3 there).
- **Basis:** own accepted designs show `achieved` (Observed); own designs in development show `specified` with intervals from the polity's beliefs (Estimate); foreign designs show `believed_stats` with intervals (Estimate, P-05-U1; until applied, the point value with footnote "Estimate, interval not assessed"). Placement is cosmetic (OQ-3).
- **Thumbnails** (one-third scale) in Procurement and the order of battle link to the plate in the Design bureau (UI-092). Per-design profile variation: Full (UI-126).

### 4.10 Frame, keyboard, accessibility

**4.10.1 Frame** per the structure doc §1: header bar, headline strip (D3), department rail (230 px expanded, 52 px collapsed, state remembered), workspace (D4), annex drawer (right, two deep), directive tray, console. Target 1920×1080; 1366×768 usable (no clipped controls; documents may scroll).

**4.10.2 Tokens [D, values from the direction doc; pine and palettes v0.2].** Frame `#1E2320`, frame text `#C9D6A3`; manila `#EADFC0`; off-white `#F1ECDD`; desk ground `#C9BC95`; ink `#22201B`; muted `#5A5244`; oxblood `#7A231B`; navy `#1F3F6B`; pine `#1F4A35`; forest `#2F5D46`; ochre `#7A5A10`. All colors are CSS variables in one token file (UI-010); the design system (#158) is the browsable reference.

| Palette | Values | Use | Check [V: computed with the dataviz validator, Machado 2009 CVD, OKLab ΔE ×100] |
|---|---|---|---|
| Faction (12, fixed per WS-04 archetype, with glyph) | Landowners `#A15594` L · Rural Masses `#877003` R · Industrialists `#912E4F` I · Organized Labor `#028BA1` U · Professionals `#BC523A` P · Technocrats `#005E95` T · Traditionalists `#00894A` C · State Apparatus `#5968C7` S · Military `#814C08` M · Navy `#0A8F83` N · Aerospace `#6A3F98` A · Disarmament `#4A6100` D | Donut, bars, swatches on manila or off-white; never on the desk ground (min 2.1:1 there) | On manila: lightness band, chroma floor pass; worst adjacent CVD ΔE 13.0, normal 20.0; all ≥ 3:1. Glyphs always shown (adjacency in a clout-sorted donut differs from palette order) |
| Identity tints (12) | `#FCD1DC` `#CFA69E` `#E0C0A7` `#EBDDB9` `#ADB693` `#B1D1B7` `#BBE9DF` `#8CBAC3` `#ABCCE5` `#D2DDFD` `#B6AACD` `#DBBCD7` | Political map fills (D10, §4.6.6) | Ink labels ≥ 7.4:1 on every tint; neighbors separated by the greedy rule plus bold borders |
| Alignment (diverging, 7) | `#7195C3` `#95B0D4` `#BCCCE2` · `#D7D7D7` · `#E2C3B5` `#D4A089` `#C37F61` | Alignment layer (aligned → hostile) | Two hues (navy, rust) and a gray midpoint; ink labels ≥ 5.1:1 on every step |
| Precedence | FLASH oxblood "Z" · IMMEDIATE ochre "O" · PRIORITY navy "P" · ROUTINE muted "R" | Cable list | Letter prosign always printed [R: ACP 121 prosigns] |
| APP-6 affiliation | milsymbol defaults | Unit symbols only (UI-082) | — |

**4.10.3 Contrast [V: computed, WCAG 2 relative luminance].**

| Text \ ground | Manila | Off-white | Desk ground | Frame |
|---|---|---|---|---|
| Ink | 12.3 | 13.8 | 8.6 | — |
| Muted | 5.8 | 6.5 | **4.1** | — |
| Oxblood | 7.6 | 8.5 | 5.3 | — |
| Navy | 8.0 | 9.0 | 5.6 | — |
| Forest | 5.7 | 6.4 | **4.0** | — |
| Ochre | 4.8 | 5.4 | **3.4** | — |
| Pine (v0.2) | 7.6 | 8.5 | 5.3 | — |
| Frame text | — | — | — | 10.4 |

Hence D13 (pine joins ink, oxblood and navy on the desk ground).

**4.10.4 What the thresholds are for (D16).** WCAG 1.4.3 sets 4.5:1 for normal text and 3:1 for large text; 1.4.11 sets 3:1 for graphical objects and controls needed to understand content; 1.4.1 forbids color as the only means of conveying information [V: [W3C Understanding 1.4.3](https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum), [1.4.11](https://www.w3.org/WAI/WCAG21/Understanding/non-text-contrast)]. The 4.5:1 ratio protects low-vision legibility, not color-blind readers; for those, palettes are checked under simulated protanopia and deuteranopia and every colored mark has a second channel (glyph, letter, pattern, border, label). Map fills and swatches therefore need not reach 4.5:1 against each other; text drawn on them must reach 4.5:1 against the fill. Meaning is never carried by hue alone: faction glyphs, APP-6 frame shapes, hatching patterns, band letters, and position carry it (UI-012).

**4.10.5 Fonts.** `font-family` stacks: official `"Times New Roman", "Liberation Serif", serif`; internal `"Courier New", "Courier Prime", monospace`; tables `"IBM Plex Mono", monospace`; header strip `"VT323"` only. Liberation Serif, Courier Prime, IBM Plex Mono and VT323 are bundled with their OFL license files (D7).

**4.10.6 Keyboard map.**

| Key | Action |
|---|---|
| `F1`–`F8` | Departments (Desk, Treasury, Government, Research and design, Forces, Map, Foreign affairs, Intelligence) |
| `Tab` / `Shift+Tab` | Next / previous desk |
| arrows, `Enter` | Move in registers and on the map; open |
| `/` | Console: jump to a screen, entity or figure; add an order by name; "why <figure>" opens its breakdown |
| `D` | Directive tray |
| `B` | Breakdown of the focused figure |
| `Esc` | Close the top annex or overlay |
| `S` | Save the open editor to the directive |
| `V` | Validate the directive |
| `Ctrl+Enter` | Sign and end the month |
| `A` | Sign and advance to interrupt |
| `Ctrl+S` / `Ctrl+O` | Save / load |
| `F10` | System menu |
| `Alt+←` / `Alt+→` | Back / forward through visited screens and annexes (§4.11) |
| `?` | Keyboard map overlay |
| `G` | Staff glossary entry for the focused term |
| `+` / `-`, `Shift`+arrows | Map zoom and pan |

Every control is reachable by keyboard with a visible focus ring; no action requires a pointer (UI-006). Text scale 100–150% (S-SYS-1); layouts hold at 125% at 1920×1080 (UI-113). Reduce-motion turns off drawer slides.

### 4.11 Navigation, help and run boundaries (v0.2, D17)

**4.11.1 Navigation history.** Opening a desk, an entity's document, a cross-link, a console jump or an annex pushes the view onto a history (100 entries). `Alt+←` / `Alt+→` move back and forward; the header shows a breadcrumb of department › desk › document › annex. `Esc` still closes only the top annex. Back from an annex reopens the document under it with its scroll position.

**4.11.2 Staff glossary.** Content `content/core/ui/glossary.ron` holds one entry per figure label, belief subject, order kind, institution and law group, estimative word and APP-6 term: the term, a definition of one to three sentences in the voice of a staff handbook (third person, no address to the reader), the breakdown formula where one exists, and see-also links. Labels with an entry carry a dotted underline; `G` or a click opens the entry in the annex drawer; the console takes "/def <term>". The glossary is reference, not a tutorial: no hints on what to do.

**4.11.3 Grave orders.** Order kinds flagged `grave` in content (`NuclearRelease`, `NuclearTest`, `DeclareWar`, `LeaveWar`, `DecreeReform`, `AuthorizeOverride`, `WithdrawTreaty`, `CancelProject`, `Decommission`, `Abandon` [D]) are listed on a confirmation sheet at signing: the order, its gate line and the projected consequence the owner supplies. Signing then needs a second keystroke (`Y`); `NuclearRelease` also needs the target polity's name typed. The sheet changes nothing in the order or the log.

**4.11.4 Empty, loading and fault states.** An empty register prints "NO <ITEMS> ON FILE." in muted text; a query past 200 ms shows "PREPARING" in the pane it fills (static when reduce-motion is set); an IPC error files an internal memo "TRANSMISSION FAULT" with the error text and a Retry control. No screen is ever blank.

**4.11.5 Deadlines register (Desk).** Every answer the player owes, with months remaining: crisis demands, peace offers, treaty proposals, acquisition offers, casus foederis, and scheduled elections (for information). Sorted by deadline; each row opens its document; the header shows the count due this month beside the directive count.

**4.11.6 Cable archive (Desk).** Every cable since the run began, filterable by month, department, precedence and kind, with search; from the `Recorder`'s notification log (P-02-U3 as amended). Before P-02-U3, the ring's months only.

**4.11.7 Title and new game (S-SYS-0).** Continue (latest save), Load, New game, Settings, Credits, Quit. New game: setting → scenario → polity (a register of the scenario's polities with tier, government and the WS-08a provenance card, the four `default_high` candidates first) → seed (shown and editable) and delegation defaults → Begin, which runs `new_game` and opens the Desk on the first month.

**4.11.8 End of administration (S-SYS-5).** When `History` reports the end of the run (P-02-U5: end date reached, or the player's polity absorbed or extinguished), the client shows a closing report: the polity's headline figures at the start and end with 12-month small multiples over the run, wars, reforms, treaties, and losses of territory; then Save and Return to title. Core has no observer mode (UI-136, Full).

**4.11.9 Hover and focus.** Hover reveals only what keyboard focus also reveals: the L1 footnote of a figure, the glossary underline, and a link's destination. No information is hover-only.

## 5. Requirements

| ID | Requirement | Acceptance criterion (testable) | Trace | Tier |
|---|---|---|---|---|
| **Frame and navigation** |||||
| UI-001 | Every screen SHALL show the frame regions of §4.10.1. | Scripted test visits every Core desk (§4.1) on fixture F1 and finds the header, headline strip, rail, workspace and tray handle; screenshot checklist at 1920×1080 per department. | structure §1 | Core |
| UI-002 | The client SHALL provide every Core desk of §4.1, reachable by `F1`–`F8` and `Tab`. | Scripted keyboard walk reaches each Core desk ID exactly once; the desk list equals §4.1's Core rows. | D-7, R-8 | Core |
| UI-003 | At 1920×1080 no Core desk SHALL need scrolling for its first decision; at 1366×768 no control SHALL be clipped. | Screenshot checklist at both sizes: the first editable control of each desk is in the viewport at 1920×1080; a DOM check finds no control with a clipped bounding box at 1366×768. | structure §4 | Core |
| UI-004 | The headline strip SHALL show D3's six figures with monthly change and the directive count; each SHALL open its breakdown. | Fixture F1: six figures with unit, basis and change present; activating each opens an annex whose total equals the figure within display rounding. | SYS-004, D3 | Core |
| UI-005 | The console SHALL jump to any desk, entity or listed variable and add any Core order kind by name. | Script: "/debt" focuses debt/GDP; "/donovia" opens Donovia's country study; "/order SetUnity" opens its editor; "/why debt" opens the debt breakdown. | structure §1 | Core |
| UI-006 | Every action SHALL be keyboard-reachable (§4.10.6). | Scripted run with no pointer events: open the budget, change a line, save, validate, sign, advance, open a breakdown, close it; a focus-order audit finds no unreachable control. | direction §7 | Core |
| UI-007 | Each object SHALL have one home screen, and every other appearance SHALL link to it. | Fixture F2: a design thumbnail in Procurement and in the order of battle opens S-RND-4 for that design; a polity link in an estimate opens its S-FOR-1 study. | structure §2 | Core |
| **Paper, type, tone** |||||
| UI-010 | All colors SHALL come from the token file; no other file SHALL contain a color literal. | Lint over `app/src`: color literals only in `tokens.css` (APP-6 colors are milsymbol's). | direction §2 | Core |
| UI-011 | Every text/ground pair in use SHALL have contrast ≥ 4.5:1, and only ink, oxblood, navy and pine SHALL sit on the desk ground. | Script computes WCAG ratios for every (text token, ground token) pair used in the CSS; all ≥ 4.5; no muted, forest or ochre text on the desk ground (§4.10.3). | direction §6, D13 | Core |
| UI-012 | No meaning SHALL be carried by hue alone. | Screenshot checklist in grayscale for S-GOV-3, S-MAP-1, S-FRC-1 and S-DSK-1: factions, affiliations, alliances and precedences stay distinguishable by glyph, frame, pattern or text. | direction §6 | Core |
| UI-013 | The font stacks SHALL be §4.10.5's, the bundled fonts SHALL ship with their license files, and VT323 SHALL appear only in the header strip. | Build check: each bundled font file has its OFL text beside it; CSS lint finds `VT323` only under the header-strip selector. | D7 | Core |
| UI-014 | Documents SHALL follow §4.2: letterhead or header block, numbered paragraphs, units and dates on figures, and the tone rules. | Lint over `content/core/ui/*.ron` text templates: no "you", "your", "?" or "!" in document text; screenshot checklist of one document per genre against §4.2. | direction §2 | Core |
| UI-015 | Classification banners SHALL be flavor, except on intelligence products and derived documents, where they SHALL state the source reliability (§4.4.5). | Fixture F2: every S-INT-1 estimate and any document quoting one carries a reliability letter matching its Q band; other documents carry a flavor banner. | direction §7 | Core |
| UI-016 | Flavor text SHALL appear only in the front-facing genres of D15, outside numbered paragraphs, without figures, chosen deterministically by (kind, tick). | Lint over `cables.ron` and `genres.ron`: `flavor` only on allowed originators and genres; no digit in any flavor line; two runs of F2 render identical flavor. | D15 | Core |
| **Knowledge (P-2)** |||||
| UI-020 | The client SHALL show only the player polity's knowledge: own state, own beliefs, public information. | `compile_fail` doc test: the snapshot builder cannot be passed `&Truth`; fixture test: changing only another polity's truth (structural parameters, force truth) leaves the serialized snapshot and every query result byte-identical. | P-2, ARC-012 | Core |
| UI-021 | Own design stats SHALL show `achieved` only after acceptance; before it, `specified` with intervals. | Fixture with one design in development and one accepted: the plates show Estimate and Observed bases respectively. | WS-05 §4.6.4 | Core |
| **Figures and breakdowns** |||||
| UI-022 | Every displayed number SHALL be a figure (§4.3.1) with unit and basis; fiscal figures SHALL show currency and % GDP. | DOM test over every Core desk on F1: each numeric cell has a unit and a basis attribute; every WS-03 money figure has its % GDP sibling. | P-3, structure §4 | Core |
| UI-023 | Every figure backed by a `VarKey` SHALL open a breakdown annex whose terms sum to the value, with linked drill-down two deep and change since last month. | For every `VarKey` shown on a Core desk in F2: annex total = figure within display rounding; Σ terms = total within ARC-041 tolerance; the Δ column equals `explain_change`; a third drill replaces the oldest annex. | SYS-004, P-3 | Core |
| UI-024 | A breakdown outside the ring SHALL show "Recomputing" and then the replayed value, never a stale one. | F2 with ring 3: opening a 6-month-old Lazy breakdown shows the recomputing state, then a total equal to `explain_at`. | WS-02 §3.5 | Core |
| UI-025 | Small multiples SHALL show 36 months where the history exists. | F2 (24 months): every small multiple shows 24 points; with P-02-U3 applied, a 48-month fixture shows 36. Before P-02-U3, the ring length. | structure §4 | Core |
| UI-026 | The client SHALL keep a navigation history per §4.11.1 with back, forward and a breadcrumb. | Script: Desk → cable → breakdown → linked term → Back ×3 returns to the Desk cable with scroll kept; Forward restores the annex. | D17 | Core |
| UI-027 | Every label, belief subject, order kind, institution, law group, estimative word and APP-6 term shown on a Core desk SHALL have a glossary entry. | Coverage test: the set of label keys rendered on F2 ⊆ `glossary.ron` keys; lint: no "you" or imperative hints in entries. | D17, P-6 | Core |
| UI-028 | Empty, loading and fault states SHALL follow §4.11.4. | Fixture with no projects: "NO PROJECTS ON FILE."; a mock IPC delay of 500 ms shows "PREPARING"; a mock IPC error files the fault memo with Retry. | D17 | Core |
| UI-029 | No information SHALL be available on hover only. | DOM audit: every element with hover content exposes the same content on focus. | accessibility | Core |
| **Beliefs** |||||
| UI-030 | Probabilities SHALL print as ICD 203 first-row words with their bands, per §4.3.3's half-open assignment. | Unit test at p = 0, 0.0499, 0.05, 0.1999, 0.2, 0.4499, 0.45, 0.55, 0.5501, 0.8, 0.8001, 0.95, 0.9501, 1: words and bands as in §4.3.3; no second-row word in any template. | P-2, direction §5 | Core |
| UI-031 | Continuous estimates SHALL show a point and the 80% interval; box-and-whisker SHALL be used only for beliefs and estimates. | Interval test: for 1,000 random 1–3 component beliefs, the printed p10/p90 match a 10⁶-draw Monte Carlo within 0.5% of the range; chart lint: box marks only on Estimate figures. | P-2, structure §4 | Core |
| UI-032 | Multimodal beliefs SHALL show the block histogram (§4.3.3 rule). | Fixture beliefs: a two-component mixture (0.5/0.5, separated means) shows a histogram; a single Normal does not. | direction §5 | Core |
| UI-033 | Unknown subjects SHALL show a fixed-width redaction. | Register fixture: every unknown tech's cell is eight blocks wide; no tooltip or DOM attribute carries its name. | P-2 | Core |
| UI-034 | L2 SHALL show change since last month and evidence on file; L3 SHALL show prior, components, observation noise and likelihood ratios, for R&D and intelligence beliefs. | Fixture with a tech after one failed test: L2 lists the test observation; L3's LR reproduces WS-05 §4.2.3's value within 1e-9; the Δ column equals the ring difference. (Evidence needs P-02-U1.) | P-2, direction §5 | Core |
| UI-035 | Intelligence judgments SHALL carry analytic confidence per §4.4.2. | Fixture estimates at Q = 0.5, 2, 5 print Low, Moderate, High for binary judgments; interval widths 0.1, 0.3, 0.8 print High, Moderate, Low. | ICD 203 | Core |
| **Orders** |||||
| UI-040 | Every continuous order parameter SHALL have a slider and a number field that stay equal within the validated bounds, and nothing SHALL apply before "Save to directive". | Scripted: setting the number updates the slider and vice versa; out-of-bound entry clamps with a note; closing without saving leaves the tray unchanged. | direction §7 | Core |
| UI-041 | Edit controls SHALL show the live projection and gates (ethics, each veto verdict and margin, PC cost, PC after tray) within 250 ms of the last change. | Bench on F1: 100 random edits to the defense line: 95th percentile from last keystroke to updated gates ≤ 250 ms; verdicts equal `gate_orders` on the same tray. Margins after P-04-U2. | GOV-064, structure §3 | Core |
| UI-042 | The add-order menu SHALL list every Core order kind in §4.1's department table; unavailable kinds SHALL be greyed with the validation reason; Full kinds SHALL be hidden; kinds of an Auto subsystem SHALL be greyed "Delegated". | Inventory test: menu entries = §4.1 table = the Core `OrderKind` list; fixture with `Rnd` on Auto greys every WS-05 kind; a locked template shows its lock reason. | P-12, ARC-022 | Core |
| UI-043 | The directive tray SHALL support edit, remove, reorder, validate and sign, and SHALL show PC remaining after each line. | Script: three orders whose PC sum exceeds P; reordering changes which one shows `NoPoliticalCapital`, matching `gate_orders` in that order. | WS-04 §3.4, ARC-022 | Core |
| UI-044 | Signing SHALL submit the tray as player orders, in tray order, for the current tick. | Scripted 12-month session saved and replayed: replay reproduces the state hash; the input log's orders equal the trays in order. | SYS-003, ARC-061 | Core |
| UI-045 | Each order SHALL carry its lifecycle status, and the next month's effect or rejection cable SHALL link back to it. | F2: an executed order shows "executed T+n" with a link from its cable; a rejected order shows the rejection reason. | structure §3 | Core |
| UI-046 | Registers SHALL sort, filter, search and open rows by keyboard, with a decision-serving default sort. | Each Core register: default sort as listed in §4.1 purpose; arrow/Enter open the row; filter by text reduces rows. | structure §3 | Core |
| UI-047 | Signing a directive with grave orders (§4.11.3) SHALL require the confirmation sheet and a second keystroke, and `NuclearRelease` SHALL require the target's name. | Script: tray with `DeclareWar` → `Ctrl+Enter` shows the sheet; without `Y` nothing is signed; with `Y` the log equals the tray. | D17 | Core |
| UI-048 | The Desk SHALL keep a deadlines register per §4.11.5. | F2 with an open demand and a peace offer: both rows with months remaining equal to their deadlines; header count matches. | D17, SYS-012 | Core |
| **Delegation** |||||
| UI-050 | S-DSK-4 SHALL set each subsystem's mode by adding `SetDelegation` to the directive and show when it takes effect. | Script sets `Eco` to Auto: tray holds `SetDelegation{Eco, Auto}`; after signing, the next tick's snapshot shows Auto. | SYS-011, ARC-028 | Core |
| UI-051 | For each Advisor subsystem the client SHALL file one memorandum per month from `advise`; Concur SHALL add its orders to the tray as player orders. | F2 with `Eco` on Advisor: memo orders equal `advise(Eco)`; Concur → tray contains them marked Advisor; the input log after signing contains them. | SYS-011, P-12 | Core |
| UI-052 | For each Auto subsystem the client SHALL file a monthly report of the orders issued and their gate results. | F2 with `Rnd` on Auto: the report lists exactly the player's D2 `Rnd` orders of the last tick with gate results (P-02-U2); before P-02-U2, the rejections only. | SYS-011 | Core |
| **Notifications** |||||
| UI-060 | `cables.ron` SHALL hold one row for every registered notification kind and no other. | Test: the set of `cables.ron` kinds equals `notify::KINDS`; each row has originator, templates and interrupt group. | SYS-012, WS-02 §3.3 | Core |
| UI-061 | Precedence SHALL follow §4.5.1. | Table test: every kind × severity combination in `KINDS` maps as specified; the flagged kinds map to FLASH or IMMEDIATE. | SYS-012 | Core |
| UI-062 | Cable traffic SHALL list every notification visible to the player since the last stop, sorted per §4.5.1, with FLASH and IMMEDIATE expanded. | Fixture raising each registered kind once (the owners' SYS-012 tests): all player-visible ones appear exactly once; none with `Audience::Polity(other)`. | SYS-012, P-2 | Core |
| UI-063 | Cables SHALL bundle per §4.5.3. | Fixture: 7 `rnd.delivery` in one month → one ROUTINE cable listing 7; two `frc.supply` for one unit over a 3-month advance → one cable, count 2; two `dip.war_declared` → two cables. | direction §7 | Core |
| UI-064 | A cable with a link SHALL open that breakdown; one without SHALL open its event record. | For each kind in the fixture: activation opens `explain(link)` or the event. | SYS-004, SYS-012 | Core |
| UI-065 | Interrupt settings SHALL follow §4.5.4: grouped kinds, owners' defaults, Critical locked on, WS-06 deadline kinds locked on unless `dip` is Auto, cap set and default 12. | Settings test: defaults equal the owners' ● set ∪ Critical; with `dip` Auto the three deadline kinds unlock; the saved `World` hash is unchanged by any setting. | SYS-011, D2 | Core |
| UI-066 | Advance SHALL sign the tray, run `History::advance` with the session's set, and open on the stopping cables. | F1 scripted: advance with the default set stops on the first tick raising a selected kind; the Desk lists that tick's stopping cables first. | SYS-011 | Core |
| UI-067 | The Desk SHALL keep a cable archive of the whole run per §4.11.6. | 48-month fixture: archive holds every player-visible notification of the run (after P-02-U3), filters by month, department, precedence and kind. | SYS-012 | Core |
| **Offices, seals, flags** |||||
| UI-070 | Office names SHALL be the pure function of §4.6, and every (role, family) SHALL resolve. | Table test over all WS-04 presets × roles × three adjectives: non-empty body and head; two runs give identical strings; `offices.ron` validation rejects a preset in two families. | direction §3 | Core |
| UI-071 | The family SHALL come from the preset (P-04-U3) or else the nearest preset (D11). | A custom institution set at L1 distance 0.02 from `military_junta` gets the junta family; ties break by preset ID. | D11 | Core |
| UI-072 | A family change SHALL add the rename paragraph to that tick's `gov.regime_changed` cable and switch letterheads. | Fixture: junta → presidential reform; the cable lists every office old → new; the next letterhead uses the new names. | direction §3 | Core |
| UI-073 | Seals SHALL be generated per §4.6.4 from the listed inputs only. | Two runs produce byte-identical SVG for every (polity, role); changing the polity name changes only the inner ring text. | direction §4 | Core |
| UI-074 | Flags SHALL use `Polity.flag` when set, with source and distribution statement in the credits, else the §4.6.5 generated flag. | Fixture with one content flag and one without: the first shows its asset and credits line; the second is identical across runs. | direction §4, ADR-0003 | Core |
| UI-075 | Memoranda SHALL be addressed to the head-of-government title of the player's family. | Fixture per family: the first line reads "MEMORANDUM FOR THE <hog_title>". | direction §3 | Core |
| **Symbology and map** |||||
| UI-080 | Unit and base symbols SHALL be APP-6 via the pinned milsymbol, with SIDCs from `app6.ron`; every Core template, hull class and base kind SHALL have a row. | Content test against WS-11 §6.4 and WS-05 §6.3 Core lists; snapshot test: each Core template renders a valid symbol (milsymbol `isValid`). | P-CON-U1 | Core |
| UI-081 | Standard identity and status SHALL follow §4.7. | Fixture: own, allied, at-war, suspect, neutral and unidentified units render with the expected identity; a belief-only contact renders Anticipated. | P-2, direction §8 | Core |
| UI-082 | APP-6 affiliation colors SHALL be used for nothing else. | Lint: the four affiliation colors appear only in milsymbol output. | direction §6 | Core |
| UI-083 | The Earth map SHALL draw the Core layers of §4.8.1, each toggleable. | Screenshot checklist on F2 with each layer on and off; region fills match `owner`, hatching matches `controller`. | ConOps §3 UI row | Core |
| UI-084 | Selecting a region SHALL open its card; arrow keys SHALL move between neighbors. | Script: focus a region, press each arrow, the focus moves to a graph neighbor; the card's edges equal the region's edges. | ARC-015 | Core |
| UI-085 | The Sol graph SHALL use the §4.8.2 layout and show only known bodies. | Layout test: node coordinates identical across runs; a body unknown to the player has no node in the DOM. | WS-08b, WLD-057 | Core |
| UI-086 | Engagement reports SHALL show own units' results exactly and other sides only as the player's observations. | Fixture war: own `UnitResult`s match the records; no opposing `ds` appears (P-07-U1; before it, opposing units are listed without values). | P-2 | Core |
| UI-087 | The Earth map SHALL offer the Alignment and Blocs layers (§4.8.1). | F2: each polity's alignment fill matches its band; at-war polities hatched; bloc fills follow alliance membership. | D16 | Core |
| UI-088 | Contacts SHALL be drawn from the contact log up to the player's chosen age (0–3 months, default 3), aged ones Anticipated with an age label. | Fixture with contacts aged 0–3: setting 1 draws ages 0–1 only; the state hash is identical for settings 0 and 3. | D14 | Core |
| **Plates** |||||
| UI-090 | Each Core non-munition hull class SHALL have a plate, drawn crisp at integer scale, with one callout per filled slot. | Content test: a plate file per Core hull class; render test: every filled slot has a callout whose anchor is inside the bitmap. | direction §8 | Core |
| UI-091 | Plates SHALL show achieved, specified or believed values per §4.9. | Fixture own-accepted, own-in-development and foreign designs: bases Observed, Estimate, Estimate; foreign intervals after P-05-U1. | P-2, WS-05 §4.6.4 | Core |
| UI-092 | Thumbnails in Procurement and the order of battle SHALL link to the plate. | As UI-007 for designs. | structure §2 | Core |
| **IPC** |||||
| UI-100 | The IPC surface SHALL be the commands and queries of §3.3. | The Tauri handler list equals §3.3's table; no command returns a `World` or `Truth` type. | ADR-0002 | Core |
| UI-101 | The snapshot SHALL be built in ≤ 50 ms and serialize to ≤ 2 MB at the Core counts. | Bench on the M6 Core start (55 polities, player + 3 HF) at tick 0 and 120: median build ≤ 50 ms, size ≤ 2 MB. | SYS-008 | Core |
| UI-102 | Queries SHALL meet the §3.3 latency targets. | Bench: 95th percentile per call class within its target; ring breakdowns ≤ 50 ms. | SYS-008 | Core |
| UI-103 | Query results for committed ticks SHALL be cached per §3.3; draft-dependent results SHALL not be reused across edits. | Instrumented test: a second `explain(key, t)` makes no IPC call; a `project` after an edit makes one. | ADR-0002 | Core |
| UI-104 | The simulation SHALL run off the UI thread, and the UI SHALL accept input within 100 ms during a tick. | During a scripted 60-tick advance, synthetic key events are acknowledged within 100 ms (95th percentile). | ADR-0002 | Core |
| **System** |||||
| UI-110 | Settings SHALL cover interrupts and cap, delegation defaults for new games, `HistoryConfig`, text scale and reduce motion, stored per user outside saves. | Changing each setting persists across restarts; the state hash of a run is unchanged by any setting. | WS-02 §3.3, §3.5 | Core |
| UI-111 | Save/load SHALL list user saves and autosaves, show load errors from WS-02, and never overwrite a user save made at the same tick. | Two saves at one tick give two files (#121); a content-hash mismatch shows WS-02's message. | WS-02 §3.7 | Core |
| UI-112 | The credits SHALL show `setting.disclaimer` verbatim and attribute fonts, milsymbol, Natural Earth and each content flag. | String equality with `setting.ron`'s disclaimer (WLD-036); attribution list check. | WLD-036, ADR-0003 | Core |
| UI-113 | Layouts SHALL hold at 125% text scale at 1920×1080. | Screenshot checklist at 125%: no overlapping text on any Core desk. | accessibility | Core |
| UI-114 | The client SHALL open on S-SYS-0 and start a game per §4.11.7. | Script: New game → DATE → Atlantica → seed 42 → Begin; the snapshot equals `new_game(DATE, 42, Atlantica)` tick 0. | D17 | Core |
| UI-115 | When the run ends (P-02-U5) the client SHALL show the closing report of §4.11.8 and offer save and return to title. | Fixture absorbing the player's polity and one reaching the end date: both show S-SYS-5 with start/end figures equal to the recorded series. | D17 | Core |
| UI-116 | Faction, identity and alignment palettes SHALL pass the §4.10.2 checks in CI. | Script runs the palette validator: faction adjacent CVD ΔE ≥ 8, normal ≥ 15, contrast ≥ 3:1 on manila and off-white; ink on every tint and alignment step ≥ 4.5:1; greedy identity coloring on the DATE adjacency graph gives every neighbor pair ΔE ≥ 6. | D16 | Core |
| **Full** |||||
| UI-120 | The client SHOULD offer polity-archetype and era skins through theme variables. | Switching skin changes only token values; UI-011 holds for each skin. | direction §2 | Full |
| UI-121 | Curated office names and seals SHOULD override the generated ones for the 9 HF candidates. | A setting `offices.ron` row replaces exactly that polity's name; seals load from content. | P-08a-U1(c) | Full |
| UI-122 | Dithered textures and pixel icons MAY be added. | Screenshot checklist; UI-011 holds. | direction §2 | Full |
| UI-123 | The player SHOULD be able to pin up to two more headline figures. | Pinned figures persist per save session and open their breakdowns. | structure §1 | Full |
| UI-124 | S-TRS-6 SHOULD show the incidence table (bin × tax) and the cohort pyramid. | Table totals equal WS-03's revenue by tax; pyramid sums to population. | P-03-U1, D-18(b) | Full |
| UI-125 | The Earth map SHOULD add terrain, resource, ISR coverage, supply and claims layers. | Each layer matches its source query on a fixture. | direction §10 | Full |
| UI-126 | Plates SHOULD vary per design (component-dependent sprites). | Two designs of one hull with different main weapons render different callout sprites. | direction §10 | Full |
| UI-127 | Retrospective scoring dashboards SHOULD be offered. | Dashboard values equal the recorded series. | ConOps §2 | Full |
| UI-128 | A strategy editor SHOULD let the player pin `Strategy` fields (DIP-114). | Pinned fields persist through refreshes. | DIP-114 | Full |
| UI-129 | Advisor memoranda SHOULD state each order's rationale from the policy's utility terms. | Memo paragraph terms equal P-06-U1's breakdown. | P-06-U1 | Full |
| UI-130 | Engagement annexes SHOULD show hits, leakers and overkill for own units. | Annex Σ hit ds − overkill = ds. | P-07-U2 | Full |
| UI-131 | A contractor register SHOULD show competence, capital and distress. | Values equal WS-05's contractor state. | P-05-U2 | Full |
| UI-132 | The player SHOULD be able to halt an advance after the current tick. | Halt stops at the next tick boundary; replay hash unaffected. | SYS-011 | Full |
| UI-133 | Lore popups SHOULD consume notifications without a new stage. | A popup is keyed by notification kind; no `World` change. | ConOps §3 | Full |
| UI-134 | The player SHOULD be able to arrange up to three documents side by side. | Layout persists per desk; UI-003 holds. | D4 | Full |
| UI-135 | Desks SHOULD offer graphical views beside their documents: institution and veto diagram, tech graph, supply and transfer networks, order-of-battle tree, budget flow. | Each view shows the same values as its document; keyboard reachable; not part of the scripted test set. | Sean v0.2 | Full |
| UI-136 | After the player's polity ends, the player SHOULD be able to continue as an observer of public information. | Observer view exposes only public data; replay hash unaffected. | D17 | Full |

Count: Core 80 (UI-001–007, 010–016, 020–029, 030–035, 040–048, 050–052, 060–067, 070–075, 080–088, 090–092, 100–104, 110–116), Full 17 (UI-120–136). ID gaps are reserved per group.

### 5.1 M7 slice (structure doc §8)

| Step | Screens | Rows |
|---|---|---|
| 0 | Title and new game, end of administration | UI-114, 115 |
| 1 | Frame, headline strip, rail, annex drawer, directive tray, console, navigation history, glossary, states | UI-001–006, 010–014, 016, 020, 022–029, 040, 043–047, 100–104, 116 |
| 2 | Desk: cable traffic, deadlines, archive, recommendations, delegation | UI-048, 050–052, 060–067 |
| 3 | Treasury bulletin and budget editor | S-TRS-1–3; UI-041, 042 |
| 4 | Government situation report | S-GOV-1–3; UI-030, 070–075 |
| 5 | R&D register and projects | S-RND-1–3; UI-031–034 |
| 6 | Map (Earth) with APP-6 units, contacts and the alignment layer; order of battle | S-MAP-1, S-FRC-1; UI-080–084, 087, 088 |
| 7 | Procurement, Design bureau, Foreign affairs, Intelligence; remaining Core desks | the rest of §4.1 Core; UI-007, 015, 021, 035, 085, 086, 090–092, 110–113 |

Steps 0–6 are the ConOps M7 exit set (budget/tax, R&D, factions, map); step 7 completes Core for M8.

## 6. Content/data

### 6.1 Files (owner WS-09)

| File | Schema | Validation |
|---|---|---|
| `content/core/ui/offices.ron` | §4.6.2 `OfficeTable` | Every WS-04 preset in one family; every (role, family) resolves (UI-070) |
| `content/core/ui/cables.ron` | `[Cable { kind, originator: RoleId, subject: String, body: String, flash: bool = false, action: bool = false, group: InterruptGroup, flavor: Vec<String> = [] /* D15 originators only */ }]`; templates use named slots `{subject}`, `{value}`, `{deadline}`, … from the notification and its event payload | Kinds = `notify::KINDS` (UI-060); every slot used exists for that kind |
| `content/core/ui/app6.ron` | `[Sidc { template_or_hull_or_base: String, symbol_set: u8, entity: u32, modifier1: u8 = 0, modifier2: u8 = 0 }]` | Every Core template, hull class, base kind (UI-080) |
| `content/core/ui/plates/<hull_class>.ron` | `Plate { hull: String, rows: Vec<String> /* '#', '.' */, anchors: Vec<(u8 /* slot */, u16, u16)> }` | ≤ 160 × 64; every slot of the hull has an anchor inside the bitmap (UI-090) |
| `content/core/ui/glossary.ron` (v0.2) | `[Entry { key, term, definition, formula: Option<String>, see: Vec<String> }]` | Covers every rendered label key (UI-027) |
| `content/core/ui/genres.ron` (v0.2) | `[Genre { id, banner, flavor_allowed: bool, flavor: Vec<String> }]` | `flavor_allowed` only for D15 genres; no digits in flavor (UI-016) |
| `content/core/ui/orders.ron` (v0.2) | `[OrderUi { kind, department, grave: bool }]` | Every Core `OrderKind` once (UI-042); `grave` per §4.11.3 (UI-047) |
| `content/core/ui/palette.ron` | identity tints (12), faction (12 + glyphs, by archetype), alignment (7), tokens (§4.10.2) | Contrast pairs (UI-011); palettes disjoint from APP-6 colors |
| `content/settings/<s>/offices.ron` | per-polity `RoleOverride` rows | Full (UI-121) |
| `app/src/fonts/` | Liberation Serif, Courier Prime, IBM Plex Mono, VT323 with `OFL.txt` each | UI-013 |

These are WS-09 content, loaded by `app/src-tauri` with `deny_unknown_fields` like sim content (ADR-0001). They never enter `World` or the content hash, since they change no simulated value [D].

### 6.2 Core content

All rows of `offices.ron` (9 families × 10 roles), one `cables.ron` row per registered kind (≈ 85 kinds across `eco`, `gov`, `rnd`, `dip`, `cbt`, `frc`, plus P-08b-U1/P-08c-U1 when applied), `app6.ron` rows for the WS-11 §6.4 Core tranche and WS-05 §6.3 Core hulls, one plate per Core non-munition hull class.

## 7. Verification

- **Harness (D12).** `app/src-tauri` gains a test binary `export_fixture` that loads a save and writes the snapshot plus every query result a desk issues as JSON. Front-end tests run in headless Chromium with Playwright (dev dependency, P-02-U4) against a mock IPC that serves those files. Screenshot checklists are reviewed by Sean against §4 at each M7 step.
- **Fixtures** (built in the M7 session from `orchestra run`, DATE, player Atlantica, committed under `app/tests/fixtures/`): **F1** tick 0 (1955-01); **F2** tick 24 with `Eco` on Advisor and `Rnd` on Auto, one active project with a failed test, one accepted and one in-development design, a foreign fielded design, an open crisis and one war with engagements; ring 3 for UI-024. Fixtures are regenerated when the save format bumps (WS-02 §3.7).
- **Benches:** UI-041, UI-101, UI-102, UI-104 on the release build.
- **Rust tests** in `app/src-tauri`: UI-020 (`compile_fail` and truth-perturbation), UI-030, UI-031, UI-060, UI-061, UI-070, UI-071, UI-073, UI-080, UI-090, named after the requirement (`ui_030_estimative_bands`).
- **Spec-grader:** run after each M7 step per CLAUDE.md.

## 8. Proposals to other specs

| ID | To | Summary | Status |
|---|---|---|---|
| P-02-U1 | WS-02 §3.2, §3.3 I1 | Keep the observations applied in I1 for the current tick in `World` (like `events`; `Observation` gains `tick`), so the ring holds "evidence on file" for belief annexes (UI-034). Memory: ≈ 2,000 × 48 B ≈ 0.1 MB per snapshot [D: estimate], inside the 16 MB budget | proposed |
| P-02-U2 | WS-02 §3.3 | Define `TickReport` (returned by `step`, and per tick by `advance`): the player's D2 orders by subsystem with their gate results, and the tick's rejected orders; add a pure `validate_orders(world, &[Order]) -> Vec<Result<Gate, Rejection>>` that runs the D1 validator and `gate_orders` in log order (UI-043, UI-052) | proposed |
| P-02-U3 | WS-02 §3.3 I2, §3.5 | Define `Recorder`: per-tick values of the player-visible headline and chart keys (≈ 300 keys) for the whole run, outside `World` and the hash, written with saves or rebuilt on replay; `series(keys, months)` query (UI-025). ≈ 1,260 months × 300 × 8 B ≈ 3 MB. **v0.2:** also the player-visible notification log for the run (cable archive, UI-067), ≈ 50 per month × 64 B ≈ 4 MB over a full run | proposed (amended v0.2) |
| P-02-U4 | WS-02 §3.1 (dependency allowlist) | Add the front-end rows: `milsymbol` (MIT, pinned, runtime) and Playwright (Apache-2.0 [R], dev-only, `app/` tests); the bundled OFL fonts as assets | proposed |
| P-03-U1 | WS-03 §3.16 | Full candidates for the UI: the detailed incidence table (bin × tax) and the cohort pyramid get a Full screen (S-TRS-6, UI-124). The data and ECO-045 stay Core (D-18(b)); no WS-03 change needed beyond noting it | proposed |
| P-04-U2 | WS-04 §3.4 | Pure `gate_preview(world, orders) -> Vec<GatePreview { gate: Gate, vetoes: Vec<(InstIdx, f64 /* Σ_f q(ΔU+…) + τ_i */)>, ethics: Vec<(AxisIdx, f64 /* slack */)>, pc_cost: f64 }>` with the same arithmetic as `gate_orders` (UI-041) | proposed |
| P-04-U3 | WS-04 §3.5, §4.1 | `Institutions.preset: Option<PresetId>`: the preset last applied (start, reform target, `Impose`, extrication, independence); `None` after a custom change. Shape only (office names, UI-071) | proposed |
| P-05-U1 | WS-05 §3.10 | `believed_stats_band(view, design) -> (DesignStats, DesignStats)`: the p10 and p90 of each stat under the viewer's beliefs (plates and Procurement, UI-091) | proposed |
| P-05-U2 | WS-05 (annex §F) | Full candidate: a contractor register (competence by domain, capital, distress) for S-RND-2 (UI-131) | proposed |
| P-06-U1 | WS-06 §3.8 | (a) Text: align `ai::advise` with WS-02 `advise` (return `Vec<Order>` or say WS-02 wraps the kinds). (b) Full: `advise` returns, per order, the policy's utility terms as a `Breakdown` for the memo rationale (UI-129) | proposed |
| P-07-U1 | WS-07 §3.4 | Pure `report_as_seen(world, record, viewer)`: the viewer's own units and bases exact; other sides as the observations pushed for this engagement (or unit count only if none) (UI-086) | proposed |
| P-07-U2 | WS-07 §3.4 | Full candidate: hits, leakers and overkill shown in the engagement annex for own units (UI-130) | proposed |
| P-08a-U1 (amended) | WS-08a | Adds (d): optional `Polity.color` (hex, muted, validated distinct among neighbors). (a)–(c) unchanged | proposed |
| P-08b-U1 | WS-08b §3 | Register `spc.*` notification kinds: at least facility supply below `abandon_below` (Warning), facility abandoned (Warning), mission arrived (Info), launch completed or failed (Info / Warning), facility completed (Info) (SYS-012) | proposed |
| P-08c-U1 | WS-08c §3 | Register `wld.*` kinds: survey completed (Info), deposit discovered (Info), development completed (Info), and any commodity price band the owner defines (SYS-012) | proposed |
| P-11-U1 | WS-11 §3.5, §4.14 | Pure `contacts(world, viewer) -> Vec<Contact { region, domain, echelon, owner: Option<PolityId>, observed: bool }>`: foreign units the viewer detects this tick (ISR coverage, shared cells, engagements) and those carried from earlier detections. A rule for detection is the owner's (map units, UI-081). **v0.2 (Sean, OQ-UI-1):** a per-polity contact log in the polity's private block: `Contact { region, domain, echelon_est, owner_est: Option<PolityId>, source: Engagement \| Isr \| Intel, seen: Tick }`, refreshed each tick from engagements (own units' opponents), ISR and intelligence sightings (P-06-U2), entries dropped 3 ticks after `seen` [D]; no true unit IDs exposed. The display age is a UI setting (D14), not a sim input | proposed (amended v0.2) |
| P-06-U2 | WS-06 §4 (intelligence) | Intelligence collection yields `Sighting`s (region, domain, echelon estimate, owner estimate, source reliability) for the target's units, written to the collector's contact log (P-11-U1); rate and accuracy from Q_ij [D owner] | proposed |
| P-02-U5 | WS-02 §3.3 | `Stop` gains `EndOfRun(EndReason)`, `EndReason ∈ {EndDate, PlayerPolityEnded}`; `step`/`advance` refuse past it; end date from the scenario (WS-08a), default the ConOps Core timeframe end (2060-12) [D] (UI-115) | proposed |
| P-CON-U3 | ConOps §2 (line "runs until the end date or until the player quits") | Add: "or until the player's polity is absorbed or extinguished"; observer mode is Full | proposed |
| P-CON-U2 | ConOps OQ-11 | Close OQ-11's WS-09 half: default interrupts are the owners' ● marks plus every Critical, with the WS-06 deadline kinds locked on while `dip` is not Auto (WS-09 §4.5.4); with P-CON-A1 (#137) | proposed |

Still open from the pre-kickoff: P-CON-U1 (#157), P-08a-U1 (#155). P-04-U1 is applied as Full GOV-017.

## 9. Open questions

v0.1's OQ-UI-1 to OQ-UI-5 are closed (v0.2): contacts per D14; Liberation Serif kept; monarchy title "Their Majesty, the Sovereign"; S-TRS-4 and S-TRS-5 stay separate desks; the design system is built (#158).

| ID | Question | Default until answered |
|---|---|---|
| OQ-UI-6 | Which polity pairs the Blocs layer colors when a polity is in two alliances | The alliance with the most members; the other shown by border hatching |
| OQ-UI-7 | Whether the grave-order list (§4.11.3) should include `SetUnity` at high intensity and `SetEspionage` against allies | Not included |
| OQ-UI-8 | Series 2 splits S-TRS-1 into two desks, Bulletin and Budget, and moves the distribution panel to S-TRS-2 as "Taxes and distribution". This drops the Treasury two-panel exception in D4 and puts tax rates beside the vigintile bars they act on. Adopt it in v0.3? | Adopt: S-TRS-1 Bulletin, S-TRS-2 Budget, S-TRS-3 Taxes and distribution, then renumber; D4 keeps three two-panel desks |
