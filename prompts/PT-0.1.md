# PT-0.1: legibility and fiscal-control pass on the PT-0 harness

POAM #464–#467 (reservation 460–469). It follows the S-A triage (`prototypes/playtest/FINDINGS.md`, #461) and Sean's feedback of 2026-12-10.

## Why

The S-A session felt right: uncertainty, debt spirals, and reactions that felt natural and earned (spending for growth ran up debt; austerity to service it raised unrest). Two things block further testing:

1. **Opacity.**
   - Headline figures had no numbers behind them: distribution, development, income groups.
   - Levers had no unit or money value.
   - A change's effect on the deficit was invisible until after `next`.
   - Revenue, spending and debt service were never shown.
   - R&D showed only ids and budgets.
   - Sean needed outside chats to explain lines. Information should be plentiful and easy to understand, even where it is wrong or miscalibrated (a belief).
2. **Too few fiscal levers.**
   - The only working revenue lever was the top rate.
   - The harness needs a working corporate tax and VAT, control over the income brackets, and a revenue estimate for each change.

Plus the harness gaps 9–14 from the triage.

## Decisions (Sean, 2026-12-10)

| # | Decision | Answer |
|---|---|---|
| T1 | WS-04 v0.8 in the prototype | **Full POAM #291 first**, in its own session (G below). The PT-0.1 harness is built on top of it |
| T2 | Budget timing | **Annual budget plus `supplemental`**: lines and tax rates enact at the fiscal-year rollover (WS-03); a `supplemental` order changes spending mid-year (WS-03 `Supplemental`, political cost per WS-04) |
| T3 | Tax levers | **Full schedule**: corporate, VAT and payroll rates, plus every income bracket's rate and threshold, each with a revenue estimate before commit |
| T4 | R&D content | **WS-05 §6.3 Core tranche** (125 named nodes) with a one-line effect text per line [D]. This is not POAM #35 (full content authoring) |

WS-03 is current enough: the M2(a) P3 economy was written back into WS-03 v0.8, and v0.9 added no mechanism. Use WS-03 v0.9 as the reference for labels and bands.

## Order

1. **Session G** (POAM #464): WS-04 v0.8 in `prototypes/governance` (#291), plus the `gate_preview` seam the harness needs. One PR, graded.
2. **Session H** (POAM #465): the PT-0.1 harness on G's branch. One PR. No grader pass: throwaway, as for PT-0.
3. **Play** (POAM #466, Sean):
   - Replay **S-A in full first**, to 1975 with the end survey.
   - Then S-B and S-C.
   - Then 2–5 more sessions until the answers stop moving: repeats, other seeds, `auto` and `next 4`+ deliberately.
   - Some issues will be from first-play inexperience. Repeats separate those from real ones.
4. **Re-triage** (POAM #467): second pass of #461 on all PT-0.1 logs; only then answer Q1–Q8 and file P-xx rows.

## Session G prompt (Claude Code, Opus @ high)

```
POAM #464 = #291: implement WS-04 v0.8 in prototypes/governance (M2(c) follow-up), so the PT-0.1 playtest harness runs the approved governance spec. Branch off main; one PR.

Read first, cheapest first: CLAUDE.md; docs/poam.md rows #112, #240, #290, #291, #464; prompts/PT-0.1.md (why, T1); docs/specs/WS-04-governance.md v0.8 (the v0.8 change list at the top, §3.4 gate_preview GOV-100, §3.7 notifications, §4, §6.2 factions, §7); docs/proposals/P-04-R2-R10_factions_institutions.md (Sean's binding decisions); prototypes/governance/PLAN.md and FINDINGS.md (§E, §F); prototypes/governance/{presets,gov,econ_m2a,scenarios}.py.

Scope:
1. P-04-R2–R4, R7–R9, R11 as in #291: 15 factions (Dependents, Urban Masses, Financiers with their selectors), multi-axis salience and climate-driven Overton drift (R7 option (c), drift_cap), faction agency, opposition blocs and coalition quality Q_C, constructive no-confidence, career judiciary, party-state subordination, regions as far as WS-04 v0.8 makes them Core, media exposure; demands (§4.14).
2. The v0.8 notification kinds, computed in the prototype as flags the harness can read (gov.coalition_fragile, gov.opposition_mobilized, gov.no_confidence, gov.floor_crossing, gov.institution_resists, gov.demand), plus the v0.6 kinds already there.
3. A pure `gate_preview(x_old, x_new)` (GOV-100): per changed line, the PC cost (§4.7, with the veto multiplier), each institution's signed margin and each faction's projected approval change. The PT-0.1 harness calls it before an order is committed, so the player sees who supports and who opposes a change.
4. Rerun S1–S4 and S11, run S12–S16 per #291 (GOV-108 orderings at > 3 SE; set m0 so mean M over S1 is 1; check the s = 0.5 added-axis default and drift_cap). Report effect sizes in FINDINGS.md.

Out of scope: #112 (the coup retune waits for the M2(a) P5 freeze), #113, #164. If a v0.8 rule cannot run stably in the prototype, record it as a numbered finding (§G) for the WS-04 owner; do not edit the spec.

Rules: CLAUDE.md conventions (vectorized over runs, helpers at the bottom, params only in params.py); keep econ_m2a's interface; existing tests stay green or are updated with a reason; new tests named after GOV IDs. Determinism: seeded RNG only.

Before coding, post a short plan: the changes per module, the runtime of the reruns, and any spec ambiguity. When done: pytest passes, report.py output committed, run spec-grader on the GOV IDs touched and fix every FAIL, update POAM #291/#464 and the change log, open a draft PR citing #291 and the GOV IDs.
```

## Session H prompt (Claude Code, Sonnet @ high)

```
POAM #465: build PT-0.1, the legibility and fiscal-control pass on the PT-0 harness. Branch off Session G's branch (#464; off main if it has merged). One PR. No grader pass (throwaway harness).

Read first: CLAUDE.md; prompts/PT-0.1.md (all: why, decisions T1–T4, the requirement list below); prototypes/playtest/README.md and FINDINGS.md (§1 gaps 1–14, §2, §6, §7); docs/playtest-roadmap.md §1, §4; docs/specs/WS-09-ui.md (D3 headline strip, the §3 output-to-screen table: S-TRS-1–4, S-GOV-1–4, S-RND-1–4); docs/specs/WS-03-economy.md §3.5–3.8 (taxes, budget, Supplemental, debt, warning bands); docs/specs/WS-04-governance.md §3.4 (gate_preview), §3.7, §4.7 (PC); docs/specs/WS-05-rnd.md §6.3 (Core tranche table); prototypes/economy/model.py (revenue_share, finance, enact_budget, ces_breakdown), distribution.py; prototypes/governance/econ_m2a.py; play.py.

Build the H-items below. Prefer harness wrappers. A small seam in econ_m2a.py or the economy is allowed when there is no other way; test it, and list it in README "Harness gaps" with the reason. Keep the log-is-the-save replay exact (the hash test). The help text, units and labels are part of the deliverable: a new player should not need an outside chat to understand any line.

Before coding, post a plan: each H-item, the module it touches, and the open questions. When done: pytest passes; README (commands, units, [D] table, gaps) and FINDINGS §1 (mark gaps closed) updated; a scripted smoke run of S-A, S-B and S-C to the end with no orders, with the end states in the PR; update POAM #465 and the change log; draft PR citing #465.
```

### H-items (Session H requirements)

Tags as elsewhere: [V] checked, [R] recalled, [D] design choice.

**Units and money**
- **H-01.** Every lever, figure and estimate shows its unit:
  - spending lines as % of GDP **and** money per year;
  - tax rates as a statutory rate, with the base named (wages, profits, consumption, bracket income).
  - Money is shown in $bn at 1955 prices, scaled from model units by a `GDP_1955_BN` constant [D] (≈ 425 for a US-analog polity [R], tagged as an assumption), plus current prices.
- **H-02.** `levers` gains columns: value, unit, default, money/yr, enacted vs pending, and the line's estimated deficit effect.

**Fiscal view and preview**
- **H-03.** Headline strip after every command, not only after `next` (WS-09 D3 plus):
  - GDP and real growth, inflation, unemployment;
  - **revenue, spending, deficit** (% GDP and $bn), interest and interest/revenue, debt/GDP;
  - Σ, L, PC, months to election.
  - Pending changes are shown beside the enacted figures.
- **H-04.** `budget` (S-TRS-1/2):
  - revenue by source: income tax by bracket, payroll, corporate, VAT, SOE;
  - spending by line: discretionary lines, pensions, benefits, interest;
  - the primary and overall balance, debt service and financing (bonds, money, reserves);
  - enacted and pending columns, with the date the pending budget takes effect.
- **H-05.** Preview: before `next`, a static estimate of each pending change's effect on revenue, spending and the deficit over the next 12 months, from the model's own formulas at current GDP. It is labelled "static estimate, no behavioural response". Use the model's projection where one exists. `next` warns if the pending budget raises the deficit above `eco.deficit_high`.
- **H-06.** Timing (T2):
  - Lines and tax rates enact at the fiscal-year rollover.
  - `supplemental <line> <value>` changes spending at once, charges PC per WS-04, and shows its cost first.
  - The status line counts down to the next budget.

**Taxes (T3)**
- **H-07.** Wire `corp`, `vat` and `payroll` into revenue (`st["tax"]`, enacted annually). The incidence follows WS-03 §3.5 as far as the prototype allows: VAT through consumption by bin, corporate through capital income (as `distribution.evaluate` already does), payroll through wages. Gap 4 closes.
- **H-08.** `tax` (S-TRS-3) shows the income schedule: brackets with thresholds in $ per year and as multiples of the mean wage, rates, taxpayers and revenue per bracket. `tax bracket <i> rate <r>` and `tax bracket <i> threshold <t>` edit the pending schedule. Every tax change prints its estimated revenue change ($bn and % GDP) and its incidence by income bin.
- **H-09.** `regulation` is either wired to a documented economic effect or marked "political only" with the reason. `strategic` is read by the forces stub or marked likewise.

**Society and politics**
- **H-10.** `society` (S-TRS-3 distribution panel, S-GOV-1):
  - Gini before and after tax;
  - top 10 %, top 1 % and bottom 50 % shares of income and wealth;
  - disposable income and tax burden by income bin and by the five wealth groups;
  - unemployment, and a development proxy (GDP per head, its growth, the education and health lines as % of GDP).
- **H-11.** `factions` (S-GOV-3), on the v0.8 model from G:
  - clout, approval with its terms, coalition or opposition bloc, stance on each axis;
  - the lines each faction cares about (line-interest terms);
  - its current demand.
- **H-12.** `institutions` (S-GOV-2): each institution's controlling factions, veto power and autonomy.
- **H-13.** Order preview: every `set`, `tax` and `supplemental` prints the `gate_preview` result (PC cost; institutions' margins; factions' approval change) before it is committed. A `confirm` step is required when an order is blocked or costs more than a set share of the PC available.

**R&D (T4)**
- **H-14.** Replace the synthetic content with the WS-05 §6.3 Core tranche:
  - 47 lines and 6 singletons, with domain, generations, first date, step and class, held in a harness data file copied from the spec table.
  - Civil or military by domain [D].
  - One line of plain text per line on what proving it does in the harness (its growth or q effect, which domains it unlocks).
  - Truth and belief still come from the rnd prototype's model.
- **H-15.** `rnd list` shows name, domain, generation, status, P50/P80 cost in $bn and months, and the effect text. `rnd info <tech>` shows the full card. Project events print what changed: slot freed, newly startable techs, EAC against BAC (gap 13 (i)).

**Explanation and help**
- **H-16.** `why` covers every headline figure, and each breakdown's terms sum to its headline (SYS-004):
  - growth, via `ces_breakdown` or the sector growth terms;
  - inflation (expectations, gap, cost push, money);
  - unemployment;
  - revenue and spending by source;
  - deficit, debt (by source), yield (fixes gap 9);
  - support Σ, L, unrest, coup odds.
  - A test checks each breakdown's sum.
- **H-17.** `help`:
  - `help <command>`, `help <line>` (what it is, unit, what it affects, enacted when), and `help <figure>`;
  - a short glossary (Σ, L, θ, PC, Q_C, P50/P80, EAC, BAC, spread);
  - unknown commands suggest the nearest valid one.

**Harness gaps from the triage**
- **H-18.** Warnings and crises follow the spec bands: WS-03 §3.8 `eco.*` and WS-04 §3.7 `gov.*`, including the v0.8 kinds from G. Their thresholds come from the specs and are listed in the README. Gap 10 closes.
- **H-19.** PC is charged per WS-04 §4.7 for every order, through G's gates (gap 11).
- **H-20.** The log records the `why` text and each turn's fiscal figures: revenue by source, spending by line, deficit, yield (gap 12).
- **H-21.** Input safety: a value more than 3× its default, or out of bounds, asks for confirmation. Unknown line names are rejected with a suggestion. The start survey asks only after `help` has been offered (gap 13).
- **H-22.** `turn.secs` is split into active time and idle time over 120 s [D] (gap 14).

## Play checklist for Sean (#466)

- **S-A in full** (1955–1975), then `end`. Use `next 4` or more at least twice and `auto` on at least one line.
- **S-B and S-C**, each to `end`.
- **2–5 more sessions.** At least one should repeat S-A with a different plan (e.g. tax-led instead of cut-led consolidation), and one should run on a non-default seed.
- **Notes.** Tag notes with Q1–Q8. Tag "I don't get it" notes with Q2 even when `help` answered them, so the help gaps can be counted.
