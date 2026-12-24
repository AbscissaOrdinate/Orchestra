# Orchestra — Concept of Operations (ConOps)

| Field | Value |
|---|---|
| Status | Baseline v0.10 (WS-01, 2026-12-24: §10 order brought to current state; text only). v0.9 (WS-01, 2026-12-15, #462: playtest order in §10, D1 decided by Sean 2026-12-10, #297). v0.8 (D-19, D-20) approved by Sean 2026-12-09 with WS-01's recommendations as defaults (POAM #354). v0.9 is a §10 text change only: no requirement, tier or scope changes |
| Owner | Sean |
| Workstream | WS-01 |
| Last updated | 2026-12-24 |

This is the top-level design document. Workstream specs (`docs/specs/`) derive from it and trace back to the `SYS-` requirements in §9. If a spec conflicts with this document, this document wins until it is formally revised (see `CLAUDE.md`).

**v0.10 (2026-12-24, WS-01, branch `claude/project-thread-9a1sqw`, POAM #710):** §10 order brought to current state, at Sean's direction (2026-12-22): PT-0 played, PT-0.1 in test, M4f–M4h merged, the 2026-12-24 response cycle (`prompts/response/README.md`, #351) replaces the crewed wave plan; records the #472 lever approval (with the R7 and R8 amendments) and its WS-03/WS-04 review; names the proposed read-only HTML views for PT-1 (P-09-R10, P-02-R8). No requirement, tier or scope changes.

**v0.9 (2026-12-15, WS-01, branch `ws01/m4-plan`, POAM #462, #490):** §10 records the playtest order from `docs/playtest-roadmap.md` §3 (Sean decided D1 on 2026-12-10, #297): PT-0/PT-1/PT-2 are inserted before M5-rest, G1 and M7. M4f–M4h do not wait on #351–#353. No other section changes.

**v0.8 (2026-12-09, WS-01 decision session #350, branch `ws01/crewed-playable`):** **D-19** thin crewed spaceflight is Core: crewed spacecraft and a crewed lander, stations and bases as crewed habitats, crewed milestones that raise the flying polity's legitimacy and drive the AI's space race, crew loss as a Critical notification (§3 space row, §6 space row; P-CON-R12). **D-20** the Core playable polities are Atlantica and Donovia; making every nation-state playable is Full (§1, §3 playable-polity row, SYS-001; P-CON-R13). SYS-010 keeps the first-crewed-landing band; P-CON-V1 (a) withdrawn, (b) applied: OQ-9 closed. Ripple P-05-R8, P-08b-R2, P-06-R6, P-04-R12, P-11-R3, P-08a-R4, P-09-R3, P-10-R3 (wave plan `prompts/response/crewed-playable.md`). Decisions are logged in `prompts/WS-01-reform.md` §6.2.

**v0.7 (2026-12-07, response cycle wave 2):** P-CON-A1 + P-CON-U2 close OQ-11 (§2, §11); P-CON-E1 (WS-03 OQ-E5) in §6; P-CON-C1 closes OQ-10 and adds break-off by re-forecast (Full); P-CON-F3 closes OQ-8 and WS-08a v0.5 D11 closes OQ-7; P-CON-S1 moves prospecting to the resources row; P-CON-U1 APP-6 via milsymbol (§3, §6, §7); P-CON-U3 and S9: the run ends on the player's polity ending (Core) or a countervalue collapse (Full) (§2); P-CON-R11 (D-17a): Core = player + 5 high-fidelity AI, SYS-008 bench at 6 HF; §10 order from here.

**v0.6 in one line:** every requirement is now tiered **Core** (needed for the M8 vertical slice) or **Full** (ported after M8); the player can delegate subsystems and advance time to an interrupt; scripted events leave Core; decolonization, thin proxy support, standing rules of engagement and two integration gates join it. The reasoning and decisions are in `prompts/WS-01-reform.md` (findings RT-1–RT-11, decisions D-1–D-18).

---

## 1. Purpose

Orchestra is a turn-based grand strategy sandbox. The player steers a polity through the space age, 1955–2060 in the MVP. The design priorities are realism through coupled, nondeterministic models, legibility of cause and effect, and achievable scope for a solo developer working about 10 hours a week with AI-assisted implementation.

**Player fantasy:** steer a state through the space age under uncertainty. You spend budget and political capital, bet on R&D whose outcome you can't know in advance, and live with the consequences.

**Differentiating core**, which the MVP builds deep:
1. **Governance and internal politics.** Factions with rational interests, and government structures that can be redesigned.
2. **Economics.** Fiscal policy (detailed taxes, bonds, debt dynamics), monetary policy and demographics.
3. **Uncertain R&D.** A nonlinear, nondeterministic tech progression, with craft design treated as R&D.
4. **Strategy and defense economics.** Force design, procurement and the defense industry, coupled to the triad through budgets, factions and R&D.

The triad (1–3) is coupled, nondeterministic and explainable; defense economics (4) is where the triad's outputs are spent. Every other system runs at the depth set in §6 behind a stable interface.

**Tiering (P-11).** Every requirement in every spec is **Core** or **Full**:
- **Core** = the M8 vertical slice (one nation-state, Atlantica or Donovia, 1955–2060, SYS-001) or a `SYS-` acceptance (including the SYS-010 gate bands) fails without it. Core rows use **SHALL**.
- **Full** = everything else, ported after M8. Full rows and ideals use **SHOULD** or **MAY**.
- **Interfaces stay whole.** Types, fields and contracts keep their full shape in Core. A Full behavior sits behind them as a documented default or stub, so porting it later needs no interface revision.
- New requirements default to Full unless the M8 slice needs them. The rules are in `docs/specs/README.md`; the first-pass list is `docs/tiering.md`.

## 2. Core loop

The game is turn-based with **monthly ticks**. It runs until the end date, until the player quits, or until the player's polity is absorbed or extinguished (P-CON-U3; WS-02 ARC-112). Continuing as an observer after that is Full. **Countervalue collapse (Full, S9, POAM #170) [D]:** the run also ends when cumulative countervalue nuclear use has destroyed a content-set share of the world's capital and population (input: the WS-03 §3.3 destruction shares; threshold in content); owned here, implemented after M8 as a further end reason, unless the WS-10 G2 plan needs it in Core.

1. **Decide.** Set the budget and tax schedule, monetary stance (if the central bank isn't independent), policies, R&D portfolio and design projects, diplomatic actions, and force posture with standing rules of engagement. **Any subsystem can be delegated** to its AI policy as an advisor (the AI proposes orders, the player accepts or edits) or on autopilot (the AI issues them) (SYS-011).
2. **Advance.** End the turn, or advance until an **interrupt** fires: the player picks interrupt kinds from a small built-in list (warning band crossed, war or crisis, project gate, election, coup or revolution, delivery). Defaults are the owners' ● kinds plus every Critical kind (WS-09 §4.5.4). Always on: every Critical notification visible to the player, and every kind registered with a `deadline` for a subsystem the player hasn't set to Auto (the WS-06 decisions). The tick cap defaults to 12, chosen from {1, 3, 6, 12, 24, 60} (WS-02 OQ-A7; P-CON-A1, P-CON-U2; SYS-011).
3. **Resolve.** R&D and design projects advance stochastically. The economy, demographics and factions update. AI polities and delegated subsystems act. Treaties are checked. Engagements are auto-resolved under the forces' standing rules of engagement; a short war can start and end inside one tick (D-8).
4. **Inform.** Reports, notifications and intel updates. Every warning from every subsystem goes through one notification contract (SYS-012). Every reported value can be decomposed into what contributed to it (SYS-004). There are no scripted events in Core (D-3).

There are no win conditions. The game is a sandbox with optional retrospective scoring dashboards (Full).

## 3. Scope

| Area | Core (M8 slice) | Full (after M8) | Out |
|---|---|---|---|
| Playable polity | Nation-state only: **Atlantica or Donovia**, the setting's `playable` list (D-20). Either choice gives the same six high-fidelity polities. The polity data model stays generic | Any other nation-state playable, starting with the high-fidelity candidates (★); a data change plus its tests (SYS-007) | Corporations, national unions, nonstate actors as playable |
| AI polities | Player + **5** high-fidelity AI + macro polities (DATE: 47 polities at start, ≤ 55 with latent colonial polities, WS-08a); `ai_high` = 5 in the setting; tests, fixtures, G1 and CI smoke use 3 (D-17a, which supersedes D-17's count of 3). Tiers can be promoted or demoted | Still at most 6 high-fidelity polities including the player; more needs a new SYS-008 bench | — |
| Player automation | Delegation per subsystem (Manual / Advisor / Auto) and advance-to-interrupt (SYS-011) | Player-edited AI intent (`Strategy` overrides) | — |
| Notifications and events | One notification contract for every subsystem's warnings and reports (SYS-012). Canon event hooks are documentation and calibration targets only | Lore popups (dynamic information presentation); a trigger → choice event framework | Freeform scripting |
| Start scenarios | 1955 only. No spec hard-codes the start date (SYS-007) | "Simulated start": AI-only run from 1955 to a chosen year on the player's seed; authored later starts (peak Cold War, information age, space age) as content | — |
| Timeframe | 1955–2060 | — | Out to 2150 |
| Corporations | AI-only defense and space contractors supplying the component and design market; cost-plus and fixed-price contracts | Further contract types, private ventures, contractor capital | Stock market, corporate bonds, corporate play |
| Nonstate actors and proxy war | Thin proxy support: a `rebel_support` order mirroring `patron_support`, feeding revolution hazard and unrest, detected and judged through treaty compliance (D-4) | Insurgency, civil war, covert action, nonstate actors as macro AI and as playable (WS-12) | — |
| Decolonization | Directly held colonial regions start as **latent subject polities** that can win independence through the existing revolution path (D-5) | — | Runtime creation of new polities |
| Earth map | Abstract region graph of about 130 regions (110 land, 22 sea) on real geography | — | Polygon or tile map |
| Space map | Solar System node graph with delta-v edges and launch windows; outposts, launches. **Thin crewed spaceflight (D-19):** crewed spacecraft and crewed lander designs; stations and bases are crewed `Habitat` facilities in orbit and on a surface; crewed firsts (orbit, station, landing, base) raise the flying polity's legitimacy and drive the AI space race; crew loss is a Critical notification and a legitimacy cost. Mechanics are body-agnostic | Debris, facility damage, skyhook (WS-08b); crew rotation, life-support detail, self-sufficient bases, EVA, named crews, an astronaut personnel class; science and resource payoffs of crewed missions; prestige effect on foreign affinity | Detailed orbital mechanics |
| Resources and commodities | Earth and off-Earth deposits, prospecting, world commodity prices, the rent hook into the economy (WS-08c; P-CON-S1) | — | Detailed trade networks |
| Governance | Parametric institutions, factions, and reform as a project | — | Freeform scripting |
| Economy | Sectoral production, quantile income distribution, full tax suite with incidence outputs, bonds, monetary policy, cohort demographics, defense procurement, shadow economy and price controls | — | Detailed trade networks, finance sector |
| R&D | World-level latent truth, polity beliefs, stochastic projects, hidden cross-field enablers; a cut first content tranche | Later content tranches | — |
| Craft design | Hull presets + component slots + derived stats; preset 2D silhouette | — | Movable external components affecting stats (OQ-3: cosmetic only) |
| Defense market | Buy, license, or arms-deal designs and components, with tracked provenance | — | — |
| Diplomacy | Alliances (overlapping, multiple types), clause-based treaties with probabilistic violation detection, crisis bargaining, a basic intel mechanic | — | Covert ops depth (Full via WS-12) |
| Force design | Data-driven formation templates (sub-unit slots + equipment slots + personnel), era presets, research-unlocked slots and doctrine choices. Design from company level; **track** BCT/brigade, ship, squadron, SOF company, spacecraft/constellation (§6.1). Groupings: squadron/fleet, wing, joint task force | — | Division/corps HQs as tracked echelons; generals and leaders; player-authored doctrine |
| Manpower & readiness | Recruitment pool from demographics; content-defined personnel classes with one training program each; conscription vs. volunteer policy; active/reserve/cadre tiers; training lag; funded readiness with decay; one experience scalar | Training programs and schools, accession policy by age/sex/education/aptitude, officer channel mix (WS-11) | Detailed personnel management |
| Basing & infrastructure | Naval, air, army, space (launch sites, ground stations) and production (shipyards, plants) facilities with capacity; overseas access by treaty | — | Base defense layouts; detailed logistics network (Core: abstract supply capacity along region edges) |
| Munitions | Stockpiles in a few aggregate classes **held per unit or base, ≤ 2 lots per class**, consumed by combat and refilled by production (WS-11 P-CON-F2) | — | Per-munition-type tracking |
| Strategic forces | Abstract: warhead stockpile, delivery systems, survivability and posture produce a deterrence-credibility value used by diplomacy and AI; nuclear use is a catastrophic escalation event; one nuclear-taboo scalar | — | Nuclear exchange modeling |
| Combat | Auto-resolved operational engagements: salvo (naval, air, space) and Lanchester (ground) on the adaptive operational subgrid with altitude bands (D-12), consuming the structured unit combat view (WS-11 `UnitCombatView`). **Standing rules of engagement** per group or posture: engage, evade if the forecast win chance is below a threshold, withdraw below a strength threshold (D-8) | Pause-and-choose contact phase; theater missile-defense overlay; break-off by re-forecast (P-CON-C1) | Any tactical layer; cyber/EW beyond a modifier |
| UI | Text-first, SVG vector, APP-6 symbols via milsymbol (P-CON-U1), ASCII fallback; maps are the only real graphics. Every spec's UI data fits a named screen (WS-09 paper design) | Data that fits no Core screen | 3D |
| Saves | Compressed disk saves; in-memory snapshot budget 16 MB (WS-02 P-02-R1/R2) | — | — |

## 4. Setting

- **Default setting:** a DATE-style world. That means fictional polities on **real Earth geography**, modeled on the U.S. Army Decisive Action Training Environment, expanded so the board has enough actors. The 1955 back-history is written in-house at low fidelity.
- **Extensibility (SYS-007):** the setting is pure data. Polities, region ownership, start conditions, start date and names live in content files, separate from the map, which is a fixed region graph. Adding, removing, or renaming nations, starting in another year, or swapping in another setting on the same map, must need no code changes.
- **Decolonization (D-5):** the DATE setting's 11 directly held `Colonial` regions [V: `content/settings/date/status.ron`] become at most 8 latent subject polities, grouped where history suggests a federation or where a region is expected to be geopolitically quiet, with confederal forms allowed; the total polity count stays ≤ 55 (D-15). A region contested by a neighbor (Sunda Baru's claim on `region.new_guinea_west`) stays `Colonial` and changes hands by cession. WS-08a owns the grouping (P-08a-R1).
- **Solar System:** a variant of ours, generated from a seed. Hypothetical moons and minor bodies can exist, and off-Earth resources are sampled per world and revealed through prospecting.
- **DATE usage (OQ-1, ADR-0003):** DATE is Distribution A (approved for public release) and a U.S. Government work in the public domain, so it may be used in this GPL repository. The README and the game's credits must carry a non-endorsement disclaimer. The 1955 back-history and canon are written in WS-08a.

## 5. Cross-cutting design principles

| ID | Principle | Consequence |
|---|---|---|
| P-1 | **Physics is per-world; knowledge is per-polity.** | At world generation, every tech, resource, and deposit gets a sampled latent truth. Each polity holds beliefs about it (estimate ± σ). Research, surveys, and espionage narrow those beliefs, and projects add execution noise. Dead ends are consistent across polities within a world. |
| P-2 | **One belief mechanic.** | The same (estimate, σ) structure serves tech uncertainty, intel and fog of war, treaty-violation detection, resource prospecting, and AI reasoning under uncertainty. |
| P-3 | **Explainability.** | Every computed state variable carries a contribution breakdown that the UI can show. The UI can always answer "why did X change?" |
| P-4 | **Determinism.** | A single seeded RNG stream (or streams derived from it) produces the same outputs from the same seed and the same inputs. No wall-clock time and no unordered-map iteration in the simulation. |
| P-5 | **Headless core.** | The simulation is a library with a CLI. The UI is a thin client. Batch Monte Carlo runs are the balancing and V&V tool. |
| P-6 | **Data-driven content.** | Techs, components, hulls, government parameters, polities, start dates and notification texts are content files, not code. (Event content is Full, D-3.) |
| P-7 | **Fidelity tiers.** | High-fidelity polities run the full models. Macro polities run reduced-form equations on a few aggregates. Polities can move between tiers. |
| P-8 | **Coupling through shared objects.** | Economic interest groups *are* political factions. R&D projects *are* how designs come to exist. Avoid duplicate parallel models. |
| P-9 | **Prototype before porting.** | Models are first sketched in Python, MATLAB, or a spreadsheet (`prototypes/`) and tuned there, then implemented in Rust against a spec. |
| P-10 | **Compose upward with one slot pattern.** | Components → craft designs → formation templates all use the same slot/derived-stat mechanism. Each tracked unit exposes a few aggregates (offense, defense, staying power, detection, mobility, upkeep) as summaries; combat consumes the structured view behind them (per-munition-class mounts and layers; ground offense by weapon class and composition by target class), with strength, readiness, supply and experience as separate parameter-level inputs. Unit potential rolls up to a bounded, opponent-independent index used for ranking and budgeting, not resolution (WS-11 P-CON-F1). |
| P-11 | **Tier every requirement.** | Core rows (SHALL) are what the M8 slice needs; Full rows (SHOULD/MAY) wait behind whole interfaces. Specs keep Core text and §3 interfaces in the main file and may move Full behavior to an annex (`docs/specs/full/`). |
| P-12 | **One order path.** | Player and AI orders are validated by the same gate (WS-02 ARC-022). A delegated player subsystem runs the same `AiPolicy` as an AI polity, on the player's own beliefs, so delegation, AI-only batches and simulated starts share one code path. |

## 6. System overview

Every model choice below is provisional until its workstream spec is approved. Depth is per row, not per spec; most specs cover several rows.

| System | MVP depth | Baseline model | WS |
|---|---|---|---|
| Macroeconomy | Deep | A few sectors with CES/Cobb-Douglas production and a tech multiplier; capital accumulation; stochastic shocks; Markov regime states; IS-curve demand gap; per-polity structural beliefs (P-1) drive the budget projection (P-CON-E1) | WS-03 |
| Taxation | Deep | Lognormal-body/Pareto-tail income and wealth distributions in about 20 quantile bins. Any schedule can be applied: progressive income, payroll (P-CON-E1), wealth, corporate, VAT/sales, capital gains, estate, tariffs, subsidies. Behavioral response comes from an elasticity of taxable income. Incidence by tax × bin is an output | WS-03 |
| Public finance | Deep | Deficits financed by bonds. Yield = f(debt/GDP, inflation, credibility, risk), so debt spirals can emerge (TNO-inspired). | WS-03 |
| Monetary | Medium | Central bank independence is a governance parameter. An independent bank follows a Taylor-type rule. Inflation comes from a simple Phillips curve. | WS-03 |
| Demographics | Medium | Cohort-component model with single-year cohorts, two sexes, stepped annually; content and every interface use 5-year bands (P-CON-E1). Fertility and mortality depend on income, tech, and policy. | WS-03 |
| Governance | Deep | Selectorate theory (S, W, public vs. private goods) plus veto players. A government type is a parameter set. Reform is a coalition-gated project with crisis risk. Colonial administrations run a macro preset and can win independence. | WS-04 |
| Factions | Deep | Interest vectors over policy space plus power weights. They drive stability and economic behavior (investment, R&D talent, labor). | WS-04 |
| R&D | Deep | P-1 latent truth; science fields vs. engineering projects; TRL-scaled lognormal cost and schedule growth; beta line viability; mixture performance; hidden enablers; funding-scaled slots (WS-05 P-CON) | WS-05 |
| Craft design | Medium | A design is an R&D project. Spec changes slip the schedule. Components carry provenance. | WS-05 |
| Defense industry | Medium | Wright's-law learning, production-rate effects, operations and support lifecycle costs; a market for buying, licensing, and arms deals (War Footing-inspired) | WS-05 |
| Diplomacy & AI | **Medium** | Hybrid AI: WS-06 `Strategy` (intent) + per-subsystem `AiPolicy` (execution), weighted by archetype × strength tier; the same policies serve player delegation (P-12). Fearon crisis bargaining with `forecast` refinement; repeated-game reputation; clause-based treaties; nuclear ladder; thin proxy support (`rebel_support`) | WS-06 |
| Intelligence | Thin | P-2 belief updates | WS-06 |
| Notifications | Thin | One contract: kind, severity, subject, tick, source and a breakdown link; each spec maps its warning bands to kinds; interrupts filter on kinds (SYS-011, SYS-012) | WS-02 (contract), every spec (emitters), WS-09 (display) |
| Force design | Medium | Formation templates (P-10); unit lifecycle (commission, refit/modernize, mothball, decommission, sell); deployment orders by theater/region with simple postures (defend, attack, patrol, blockade, strike, deter) and standing rules of engagement | WS-11 |
| Manpower & readiness | Thin | Pool drawn from WS-03 cohorts; content-defined personnel classes; conscription is a WS-04 policy; readiness decays unless funded; O&S cost per unit | WS-11 |
| Basing & munitions | Thin | Facility capacity per region; access from WS-06 treaties; munitions stockpiles × production rate | WS-11 |
| Strategic forces | Thin | Stockpile + delivery + survivability → deterrence credibility (an input to WS-06 bargaining) | WS-11, WS-06 |
| ISR assets | Thin | Satellites, patrol aircraft and SOF reconnaissance feed P-2 belief updates | WS-11, WS-06 |
| Services | Thin | Army, navy, air and space services are WS-04 interest groups competing for budget share | WS-04, WS-11 |
| Combat | Thin | One stochastic attrition kernel: Armstrong stochastic salvo (naval, air, space; sequential-fire variant for first strikes), Lanchester square/linear (ground), on the adaptive operational subgrid with altitude bands; consumes the WS-11 `UnitCombatView`, with strength, readiness, supply and experience applied at parameter level (P-07-F1); standing ROE use the deterministic `forecast` | WS-07 |
| Space | Thin | Hohmann Δv graph over orbit-regime nodes, synodic windows, launches, outposts and stations (WS-08b P-CON); crewed missions, crewed habitats and a crewed-milestone event read by WS-04 (legitimacy) and WS-06 (space race) (D-19) | WS-08b |
| Resources and commodities | Thin | Deposit truth and prospecting (P-2), world commodity prices and resource rents (WS-03 hook) (WS-08b P-CON) | WS-08c |
| Nonstate actors | Full only | Insurgency, civil war, covert action | WS-12 |
| UI | Thin | Tauri webview, SVG, APP-6 symbology via milsymbol (P-CON-U1), text-first | WS-09 |

### 6.1 Force echelons

Design granularity is not tracking granularity. Templates are built from small building blocks, but only the tracked echelon exists as an entity on the map and receives orders. This keeps entity counts in the hundreds per polity, not thousands (R-6).

| Domain | Template building blocks | Tracked unit | Groupings |
|---|---|---|---|
| Army | Company → battalion → regiment (optional) → brigade / BCT | Brigade / BCT | Joint task force (divisions and corps post-MVP) |
| Special operations | Company | Company | Joint task force |
| Navy | Ship design (WS-05) | Ship | Squadron → fleet |
| Air | Aircraft design → squadron template | Squadron | Wing → air force |
| Space | Spacecraft design | Spacecraft or constellation | Orbital group |

Variants such as marines and amphibious forces, airborne, carrier air wings, and paramilitary or gendarmerie (relevant to WS-04 internal stability) are templates, not separate systems. Space is a separate service from about the 1960s; the setting decides when. Rules of engagement are set per grouping or posture, with defaults from doctrine, never per tracked unit (R-6).

## 7. Architecture (ADR-0004 to ADR-0009; detailed in `docs/specs/WS-02-architecture.md`)

- `crates/sim-core`: pure Rust simulation library (P-4, P-5).
- `crates/cli`: headless runner, batch Monte Carlo, scenario I/O.
- `app/`: Tauri shell with an HTML/CSS/JS front end consuming sim-core (ADR-0002). APP-6 symbols via the pinned `milsymbol` JS library (MIT; WS-09 UI-080, P-CON-U1).
- `content/`: data files in RON, with prose in Markdown (ADR-0001).
- `prototypes/`: model sketches in Python or MATLAB.

## 8. Top risks

| ID | Risk | Mitigation |
|---|---|---|
| R-1 | Coupled stochastic systems are illegible, and outcomes feel arbitrary | P-3 explainability; show the σ on beliefs; telegraph uncertainty; one notification contract (SYS-012); WS-09 paper design before M7 so every spec's UI data has a screen (R-8) |
| R-2 | Runaway feedback loops (debt spirals, population blowups) | Damping terms; batch Monte Carlo stability tests; integration gates G1 and G2 (SYS-010) |
| R-3 | Content volume (techs, components, templates across about 100 years) | P-6; procedural parameter sampling; MVP timeframe limit; Core ships a cut first content tranche; event content is Full |
| R-4 | Solo developer bandwidth (~10 h/week) and Claude usage limits | Spec-first with testable acceptance criteria; Core/Full tiering (P-11) with Full annexes outside the Project sync; player delegation reuses AI policies (P-12); one chat per spec revision, the repo is the handoff; a proposal ledger (`docs/proposals.md`) so owners read only their inbound rows; mechanical multi-file edits go to Claude Code sessions; Sonnet for housekeeping, Opus for design and red-teams; the grader loop limits rework |
| R-5 | DATE licensing in a public GPL repo | Resolved: Distribution A / public domain, with a non-endorsement disclaimer (ADR-0003) |
| R-6 | Force micromanagement and entity count | Tracked echelons fixed per domain (§6.1); templates applied in bulk; ROE per grouping; subsystem delegation; AI auto-organizes forces for macro polities |
| R-7 | Cross-system loops first appear in Rust: the prototypes are coupled only pairwise (POAM #63) | Gate G1 after M5 (triad) and G2 after M6 (everything), against world-level bands, before the next milestone starts (SYS-010) |
| R-8 | The UI is the last workstream, yet every spec emits UI data and ± σ beliefs | WS-09 starts as a paper design right after this reform (D-7); data that fits no Core screen is a Full candidate |
| R-9 | Batch cost: full-length runs are minutes each, and specs ask for hundreds to thousands | CI runs small smoke batches; full bands run nightly on the dev machine; WS-10 states N per spec in polity-runs with the live subsystem set, and runs execute in parallel (D-9) |

## 9. System requirements (top level)

All `SYS-` rows are Core.

| ID | Requirement | Acceptance | Tier |
|---|---|---|---|
| SYS-001 | The player SHALL be able to play either Core playable polity (Atlantica or Donovia, D-20) from 1955 to 2060 in monthly turns. | A scripted full-length run completes without panics for each Core playable polity. | Core |
| SYS-002 | The simulation SHALL be deterministic given a seed and an input log. | Two runs with the same seed and inputs produce byte-identical state hashes. | Core |
| SYS-003 | The simulation SHALL run headless through the CLI, including batch Monte Carlo. | `cli batch --runs N` emits summary statistics. | Core |
| SYS-004 | Every displayed state variable SHALL expose a contribution breakdown. | An API returns a breakdown for any listed variable; the breakdown terms sum to the value within tolerance. | Core |
| SYS-005 | Technology truth SHALL be sampled per world; polities hold beliefs. | The same seed gives the same truth for every polity. Beliefs converge toward truth as research increases. | Core |
| SYS-006 | Polities SHALL run at high or macro fidelity and can switch tiers. | A tier switch conserves the key aggregates (GDP, population, military power) within tolerance. | Core |
| SYS-007 | The setting (polities, ownership, start state, start date) SHALL be content data, separate from the map. | A test scenario adds a polity using data files only. A test scenario with a start year other than 1955 loads and runs one tick; a CI check finds no hard-coded start year in sim code. | Core |
| SYS-008 | Performance: one monthly tick with the Core polity counts SHALL take under 100 ms on mid-range hardware (provisional). | Benchmark run in CI: player + 5 high-fidelity AI + macro polities to a total of 55, ~300 tracked units per high-fidelity polity (D-17a, P-CON-R11; WS-02 ARC-090). The 6-HF case is the gate: more high-fidelity polities need a new bench. | Core |
| SYS-009 | Forces SHALL be composed from data-driven formation templates. Only the tracked echelon per domain (§6.1) exists as a map entity, and each tracked unit exposes aggregates with breakdowns. | A new template defined only in content files can be built and deployed. A unit's aggregates equal the rollup of its sub-units and equipment, with breakdown terms that sum to the value. | Core |
| SYS-010 | Integration gates: AI-only batches SHALL fall inside world-level bands before the next milestone starts. **G1** after M5 (triad live; diplomacy and forces stubbed; the smallest polity set that tests the coupling): growth, debt-crisis frequency, coup and revolution rates by regime, tech-pace dates. **G2** after M6 (everything live, DATE setting, 1955–2060): G1's bands plus war frequency, decolonization timing, alliance reliability, and first-satellite and first-crewed-landing dates (D-19: the crewed landing is Core content, so no surrogate). | `cli batch` over the WS-10 gate scenarios; each band's statistic lies inside its range. Bands, N and runtime are set in the WS-10 gate plan [D]; specs settle before the gate runs. | Core |
| SYS-011 | The player SHALL be able to delegate any subsystem to its AI policy (Manual, Advisor or Auto) and advance time until an interrupt fires. | With every subsystem on Auto, a full run is an AI-only run and passes SYS-002. Advisor shows the AI's proposed orders without applying them. Advance stops on the first tick that raises a selected interrupt kind, on an always-on kind, or after the tick cap. Delegation changes go through the input log; replay reproduces the state hash. | Core |
| SYS-012 | Every subsystem's warnings and reports SHALL go through one notification contract. | Every warning band named in a spec maps to a notification kind; a test raises each kind once and finds it in the tick's notification list with its breakdown link. | Core |

## 10. Workstreams

| WS | Name | Kind |
|---|---|---|
| WS-01 | ConOps, requirements, tiering, MVP, prompt design | Design (this Project) |
| WS-02 | Architecture and data model, notification contract | Design → code |
| WS-03 | Macroeconomy, fiscal/monetary, demographics | Design → prototype → code |
| WS-04 | Governance and factions | Design → prototype → code |
| WS-05 | R&D uncertainty, craft design, defense industry and market | Design → prototype → code |
| WS-06 | Diplomacy, intelligence, AI (including delegation and proxy support) | Design → prototype → code |
| WS-07 | Combat | Design → prototype → code |
| WS-08a | Setting, map, canon, start data (including latent colonial polities) | Design → content |
| WS-08b | Space map and space operations | Design → prototype → code |
| WS-08c | Resources and commodities (split from WS-08b in its next revision) | Design → prototype → code |
| WS-09 | UI/UX and symbology (paper design first) | Design → code |
| WS-10 | V&V: the spec-grader workflow, tests, batch budget, integration gates | Cross-cutting |
| WS-11 | Force design, manpower, basing, munitions, strategic forces | Design → prototype → code |
| WS-12 | Nonstate actors and covert action (Full; no spec until after M8) | Design → code |

**Order from here (v0.10, 2026-12-24; D1 decided by Sean 2026-12-10, #297; roadmap `docs/playtest-roadmap.md` §3):** PT-0 (played) → **PT-0.1** (S-A played; S-B and S-C next, #466; then re-triage #467), in parallel with M4f/M4g/M4h (merged; M4h closes on the reference-machine run, #524) and the 2026-12-24 response cycle (steps 1a–1d → wave 2 → wave 3) → M2 freeze → M5-lite + M6-lite (player path) + the `orchestra play` console (read-only HTML views proposed, P-09-R10, P-02-R8) → **PT-1** → M5 rest (macro polities, AI) → G1 → M6 rest → G2 → M7 → **PT-2** → M8. WS-10 runs throughout; WS-12 starts after M8.

- **Response cycle** (#351): one prompt and one revision per spec for every open ledger row, in `prompts/response/README.md` (it replaces the D-19/D-20 crewed wave plan, now in `prompts/archive/response-2026-12/`). Step 1c (WS-03, WS-04) waits on the PT-0.1 re-triage (#467). Wave 3 is WS-10 v0.2 (#352), then the WS-10 readiness sweep (#197 part B).
- **Where things stand (2026-12-24):** PT-0 has been played (S-A in part); PT-0.1's S-A has been played, with S-B and S-C to follow before the re-triage (#467). M4f, M4g and M4h are merged (WS-02 v1.7, approved 2026-12-22, #496).
- **Tax and regulation levers:** P-03-R5–R10, P-04-R13 and P-09-R4 are approved by Sean (2026-12-22, with both amendments 2026-12-24, #472): R8's industry externality grows with the industry share only while `reg_g < r0_g`, and R7's top bracket (a rate just above 80%) starts near 21× the mean wage (1955 statute). They are applied only after a WS-03 and WS-04 review (step 1c).
- **Read-only HTML views (proposed, P-09-R10, P-02-R8):** `orchestra play --dash <dir>` writes the PT-1 screens as a self-refreshing HTML page beside the console, from the same own-and-public data the console shows. They join PT-1 only once WS-09 and WS-02 accept the rows.
- **Cost and risk (roadmap §3):** G1 moves later by the size of M6-lite. Single-polity play cannot show multi-polity loops; G1 and G2 still catch those.
- **Milestones:** PT0, PT1 and PT2 are in the POAM milestone table with their exit criteria.

## 11. Open questions

| ID | Question | Owner |
|---|---|---|
| OQ-1 | What is DATE's distribution and release status, and can its names and text be used in a public GPL repo? | **Closed:** yes, with a disclaimer (ADR-0003) |
| OQ-2 | Content file format | **Closed:** RON + Markdown (ADR-0001) |
| OQ-3 | Do movable external craft components affect stats (e.g., signature, stability), or are they cosmetic only? | **Closed:** cosmetic only |
| OQ-4 | Can the claude.ai Project sync from this repo, avoiding duplicated docs? | **Closed:** yes, for retrieval. The sync is filtered to `docs/`, `prompts/`, `.claude/`, `CLAUDE.md`, `README.md` and `.gitignore`; Full annexes go under `docs/specs/full/`, excluded from the sync once Sean adds the rule in `prompts/project-setup.md` (POAM #133). Sync is manual ("Sync now") |
| OQ-5 | Tauri vs. a pure-Rust UI (egui/iced) for a text-heavy interface | **Closed:** Tauri (ADR-0002) |
| OQ-6 | Where force state lives in the WS-02 world model | **Closed:** `force` block owned by WS-11, written in R5b and R6b; WS-07 writes `engagements` only (WS-02 §3.3, ARC-024) |
| OQ-7 | Final grouping of the colonial regions into latent polities (≤ 8, total ≤ 55; federations and confederal forms allowed; fewer where a region is expected to be quiet) | **Closed:** 8 latent colonial polities, Western New Guinea stays `Colonial` (WS-08a v0.5 D11, WLD-026) |
| OQ-8 | Size of the Core content tranche for R&D lines, components, hulls and force templates (target ≈ ⅓ of the current tranche 1 [D]) | **Closed:** WS-05 §6.3 and WS-11 §6.4 (P-CON-F3) |
| OQ-9 | Gate bands, N (in polity-runs) and runtime for G1 and G2, and the per-spec batch N | **Closed:** WS-10 v0.1 §4 (P-CON-V1 (b)); the crewed-landing band returns in WS-10 v0.2 (#352, D-19) |
| OQ-10 | Who can decline an engagement under `EvadeIf` (detection and speed rule in the engagement generator) | **Closed:** an initiator can always withhold; a target declines only if mobile (Sea, Air, Space), not surprised, it detected the initiator and it is at least as fast (WS-07 §4.2.5, CBT-027; P-CON-C1) |
| OQ-11 | Which notification kinds are always on for interrupts, and the default advance tick cap | **Closed:** every Critical kind visible to the player plus `deadline` kinds while the player's subsystem isn't Auto; defaults add the owners' ● kinds; cap 12 from {1, 3, 6, 12, 24, 60} (§2; WS-02 OQ-A7, WS-09 §4.5.4; P-CON-A1, P-CON-U2) |

## 12. Research backlog

Closed 2026-11-22. See `docs/research/m1-findings.md`.
