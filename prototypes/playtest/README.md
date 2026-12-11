# PT-0.1 playtest harness

A throwaway text game over the coupled Python prototypes (POAM #299 PT-0, #465 PT-0.1; `docs/playtest-roadmap.md` §3 step 2; plan `prompts/PT-0.1.md`). You play one polity from 1955. The **findings are the deliverable**, not the code: log evidence for roadmap §1 Q1–Q8, then triage it in `FINDINGS.md`.

PT-0.1 is built on Session G's WS-04 v0.8 governance prototype (15 factions, gates, `gate_preview`, the `gov.*` flags). It adds money and units, an annual budget with `supplemental`, a full tax schedule, explanations for every headline figure, the WS-05 §6.3 Core R&D content, the spec warning bands, and input safety.

**New player? Read `GUIDE.md` first** (how to play, units, known quirks, how to test).

Python 3 + NumPy for the harness itself. The prototypes it drives need SciPy (`pip install numpy scipy pytest`).

## Run

```bash
cd prototypes/playtest
python play.py --script S-A            # new session; log in out/<script>-<time>.jsonl
python play.py --resume S-A-20261211-0900   # replay the logged inputs, then carry on
python play.py --script S-A --headless 1975 --no-survey   # no orders, print the end state
python -m pytest -q                    # 20 tests, about a minute
```

Options: `--session NAME`, `--seed N` (the script's own seed is the default, so sessions are comparable), `--no-survey`, `--out DIR`. Commit your `out/*.jsonl` logs: they are the evidence.

**The log is the save.** Every line you type (commands, `confirm`, survey answers) is logged. `--resume` replays them silently through the same code, so the state comes back exactly (the test checks the hash). Wall-clock time is only logged, never used by the simulation. Quit with Ctrl-D any time; resume later.

**The PT-0 log does not replay.** `out/S-A-20261210-134744.jsonl` was played on PT-0 (12-faction governance, immediate `set`, free political capital). Its inputs mean something else under PT-0.1 (for example `set top_rate` is now `tax bracket 4 rate`), so `--resume` of it diverges. Keep it as PT-0 evidence (`FINDINGS.md` §3); do not resume it.

## What you play

One turn = 3 monthly steps (#297 D4). Each month the governance model, the M2(a) economy and the R&D model advance, then the forces stub. **Every command ends with a four-line headline strip** (economy, public finances with the pending change beside the enacted figures, polity, the date of the next budget).

| Command | What it does |
|---|---|
| `status` | One screen: the strip plus forces and R&D |
| `levers [all]` | Every lever: value, unit, default, money per year, enacted or pending, and its pending effect on the deficit. `all` adds the laws |
| `budget` | Public accounts: revenue by source (each bracket, payroll, corporate, VAT, SOE), spending by line, primary and overall balance, debt service, financing; enacted and pending columns |
| `tax` | The income-tax schedule (thresholds in $ and × mean wage, rates, taxpayers, revenue per bracket) and the other taxes |
| `tax corp\|vat\|payroll <rate>` · `tax bracket <i> rate\|threshold <v>` | Change a tax; prints the revenue estimate and who pays by income group. Pending until the next budget |
| `set <line> <value>` | A spending line (pending until the next budget), a law (next month, 10 PC per step) or `regulation`/`spoils` (next month, no PC). Prints the gate preview first |
| `supplemental <line> <value>` | Change a spending line now, for the rest of this fiscal year only. Costs 5 PC per 1 % of GDP × (1 + 0.25 per vetoing institution) |
| `confirm` · `revert <line\|corp\|vat\|payroll\|bracket\|all>` · `pending` | Confirm a flagged order · drop pending changes · everything pending with the static 12-month estimate and the gate preview of the whole budget |
| `split <proc> <O&S> <R&D>` · `auto <line\|split>` | Split the defense line · hold a line at its preset default (delegation, logged) |
| `society` | Gini before and after tax, income and wealth shares, disposable income and tax burden by income group and wealth group, development proxy |
| `factions [name]` · `institutions` | The 15 factions (clout, approval, bloc, stance, demand; one faction's terms and what each line does to it) · the institutions (control, veto, autonomy, morale) |
| `rnd list [proven]` · `rnd info <tech>` · `rnd start\|cancel <tech>` | Projects on the WS-05 §6.3 Core tranche. `list` shows P50/P80 cost in $bn and months and what proving it does |
| `why <figure>` | Terms that sum to the figure: growth, inflation, unemployment, revenue, spending, deficit, debt, spread, support, legitimacy, unrest, coup, deterrence, or a tech id. Anything else prints `no breakdown` and is logged as `why_miss` (Q2 evidence) |
| `next [n] [all]` | Advance n turns (default 1). Stops early at an **interrupt**: a Warning or Critical band, a crisis, an election, a coup or revolution attempt, a budget enactment, an R&D event. `all` ignores them. Warns first if the pending budget would take the deficit above 6 % of GDP |
| `note <text>` · `end` · `help [topic]` | Evidence (prefix `Q1`..`Q8`) · final survey · the command list, a line (`help defense`), a figure (`help growth`), `help glossary` |

### Timing (T2)

Budget lines (`defense` … `subsidies`, `transfers`, `strategic`), the corporate, payroll and VAT rates and every bracket enact **together at the fiscal-year rollover**, as one `EnactBudget` order through the gate (WS-04 §3.4). The strip and `levers` show the date. A budget the institutions veto is **blocked**: last year's lines and taxes stay and your pending changes are dropped (`gov.budget_blocked`). A budget with nothing pending passes unchanged. `supplemental` changes spending now and reverts at the next rollover. Laws, `regulation` and `spoils` apply at the start of the next month. The economy's own fiscal year rolls over one month before the calendar year (gap 3), so the first budget is dated 1955.9.

### Gate preview and `confirm` (H-13, H-19)

Every `set`, `tax` and `supplemental` prints `gate_preview` before it is committed: allowed or blocked and by whom; political-capital cost (§4.7: budgets and taxes cost nothing, a law costs 10 per option step, a supplemental 5 per 1 % of GDP, all × (1 + 0.25 per vetoing institution)); each institution's signed margin (≥ 0 approves, < 0 vetoes); each active faction's projected approval change. `confirm` is required when the order is blocked (it is then queued anyway and will fail again at enactment, which may raise `gov.institution_resists`), costs more than 50 % of the PC available, is outside a line's usual range, or exceeds 3× its default. Anything else typed in between cancels it.

### Units

Spending lines and statutory rates are shares of GDP or of a base (profits, wages, consumption, bracket income). Money is **$bn at 1955 prices**: model share × GDP index × `GDP_1955_BN`; `now` figures also multiply by the price level. Thresholds are multiples of the mean labor income of an adult, and in $ per year at 1955 prices. `transfers` is an index (cover = line / 6 % of GDP, the 1955 reference); the money shown is the actual pensions + benefits outlay. R&D costs are the rnd prototype's money units × `GDP_1955_BN / GDP_SCALE × cost index` (one unit ≈ $2.6m at 1955 prices).

### Static estimates

Every "estimate" for a pending change is arithmetic from the economy's own formulas (`model.revenue_rate`, `distribution.evaluate`) at today's GDP over a full fiscal year, **with no behavioural response** (growth, the shadow economy, incomes) **and no interest on the added debt**. It says so wherever it is shown. The outcome after `next` differs.

### What the levers do

`regulation` is wired to the shadow economy (WS-03 §3.5: higher regulation, larger shadow economy, less revenue) and to the Economy axis; it has no growth effect. `strategic` is **political only**: it moves the Nuclear axis and the Disarmament faction, and the forces stub does not read it. `franchise` and `fairness` are overwritten by the regime (no effect). `top_rate` and `vat` are derived from the tax schedule (the governance instruments follow the statutory rate by the same points); edit them with `tax`. The budget has **no fiscal rule**: the discretionary share is `disc0 + Σ(line − preset default)`, plus the taxes you set.

The forces stub: `V` is procurement stock (depreciated over a 20-year life), `r = min(1, O&S paid / O&S required)` with O&S required = 6 %/yr of `V`, `q` is quality (×1.05 per proven military tech, ≤ 1.5), `I = V r q`, and deterrence odds = 1 / (1 + (I_T / I)²) (k = 2, WS-11 §4.13.2). There is no war: odds are the only consequence. Gates `s` and `σ` of §4.13.1 are not modelled.

## Warnings and crises (H-18)

Warnings are the spec bands, edge-triggered on entry; an exit is logged only (`band_exit`). WS-03 §3.8 `eco.*` bands are tracked in `bands.py`; WS-04 §3.7 `gov.*` kinds are read from the governance prototype's per-tick flags (`g.notes`). Info kinds print and log but do not interrupt. Severity, enter and exit levels are in `bands.KINDS` and printed in the warning record.

| Kind | Severity | Enter | Exit |
|---|---|---|---|
| `eco.negative_growth` | Warning | 12-month real growth < 0 | > 0.5 % |
| `eco.inflation_high` / `eco.inflation_critical` | Warning | π > 10 % / > 40 % | < 8 % / < 30 % |
| `eco.hyperinflation` | Critical | monthly π ≥ 50 % | < 50 % for 12 months |
| `eco.deficit_high` | Warning | deficit > 6 % of GDP (12-month mean) | < 5 % |
| `eco.debt_critical` | Critical | spread > 500 bp | < 400 bp |
| `eco.fiscal_crisis` | Critical | arrears > 0 or a bailout | both zero for 6 months |
| `eco.reserves_bloated` | Info | treasury > 6 months of spending while debt > 0 | < 4 months |
| `eco.shortages` | Warning | overhang > 10 % of GDP | < 7 % |
| `gov.unrest` | Warning | R ≥ 0.3 or 0.6 | 0.05 below |
| `gov.legitimacy` | Warning | L < 0.4 or 0.25 | 0.05 above |
| `gov.coup_risk` / `gov.revolution_risk` | Warning | annual odds ≥ 5 % or 20 % / ≥ 2 % or 10 % | below 0.8× |
| `gov.coalition`, `gov.election`, `gov.budget_blocked`, `gov.succession`, `gov.reform`, `gov.institution_resists`, `gov.floor_crossing` | Warning (election Info if won) | the event | event |
| `gov.coup`, `gov.revolution` | Critical if it succeeds, else Warning | an attempt | event |
| `gov.no_confidence`, `gov.extrication` | Critical | the event | event |
| `gov.coalition_fragile` | Warning | Q_C < 0.35, a pivotal member's Λ < 0, or a negative majority | Q_C ≥ 0.40 and none of those |
| `gov.opposition_mobilized` | Warning | M > 1.2 while σ_j* > θ/2 | M < 1.1 |
| `gov.regime_changed`, `gov.faction_activated`, `gov.demand` | Info | the event | event |
| `forces.deterrence` | Warning | odds < 40 % (**harness band, not in a spec** [D]) | > 44 % |

**Kinds that cannot fire in these scripts** (`bands.CANNOT_FIRE`, also in the log's `start` record):

- `gov.opposition_mobilized`: G-42. After the m₀ calibration M ≤ 1.07, so "M > 1.2" is unreachable (0 events over S1). The mobilisation effect on unrest is live; only the warning is dead.
- `eco.shortages`: the scripts run no price controls, so the overhang stays 0.
- `eco.hyperinflation`, `eco.inflation_critical`: need π ≥ 50 % a month / > 40 % a year; not reached by any script as designed.
- `gov.extrication`, `gov.succession`: only junta and hereditary or appointed regimes raise them; the scripts use `parliamentary_republic`.
- `gov.faction_activated`: fires once, when Disarmament activates at month 36.

A **crisis** record (Q7) is: `eco.debt_critical` or `eco.fiscal_crisis` (debt), `eco.hyperinflation` or `eco.inflation_critical` (inflation), `gov.no_confidence` (coalition), a coup or revolution attempt, an election lost, or deterrence < 25 %. It carries `lead_turns`: turns since the live warning of its lead-up kinds (`bands.WARNS_FOR`: debt ← `eco.deficit_high`, `eco.negative_growth`, `eco.debt_critical`; coup ← `gov.coup_risk`, `gov.revolution_risk`, `gov.unrest`, `gov.legitimacy`; election and coalition ← `gov.coalition`, `gov.coalition_fragile`), or null if unwarned. A band kind is live until it exits or re-arms; an event kind counts for 12 turns. A coup or revolution that succeeds **ends the run** ("collapse"); an election loss does not.

## Scripts (roadmap §4)

| Script | Seed | To | Start state |
|---|---|---|---|
| S-A steady state | 101 | 1975 | `parliamentary_republic`, debt 40 % of GDP, flat threat (I_T = I_0) |
| S-B fiscal stress | 202 | 1970 | the same polity, debt 90 %, cost push, thin coalition, flat threat |
| S-C buildup | 303 | 1975 | as S-A; threat flat to 1960, then I_T rises to 2.6 × I_0 by 1975 (≈ 6.6 %/yr) |

Goals are the roadmap's. Start-state approximations (where the prototypes cannot be set to the roadmap's words, and what was done):

- **"Median democracy"** = the `parliamentary_republic` preset, Medium band. Same preset in all three.
- **Debt.** `econ_m2a.EconM2a` has no start-debt argument; the factory sets `D_d` (0.40, 0.90) before the first step. Archetype A's own start is 0.60.
- **S-B inflation ≈ 8 %.** Set through `econ.cost_push = 0.004` at the start, halving every 5 years [D]; the test checks the mean of years 2–3 is 6–11 %.
- **S-B "coalition near its losing threshold".** The harness sets θ to at most `clout − 0.02` (`margin_B`); the test checks the margin.
- **S-C threat.** `I_T / I_0` is a [D] series calibrated against the stub: a heavy build and some military-tech quality (q ≈ 1.1–1.2) are needed to match 2.6, and cost debt. At defaults deterrence odds fall to about 20 % by 1975.
- **Start transient (absorbed by a warm-up).** Without one, the opening coalition did not hold the legislature (turn-0 budget changes were vetoed) and fell to no-confidence in the first quarter, with no player input. The model now runs `warmup_months` (12) before turn 0, so the coalition settles before you arrive and Σ, L, PC and growth are real values at turn 0. Side effects: the GDP index counts from the model start, so turn 0 shows about 1.04–1.05× ($440–445bn), log ticks start at 12, and S-B's thin coalition margin is applied after the warm-up.
- **Ends.** At the script's year (`next` says so; you can keep playing) or at a collapse.

## The [D] table

All harness constants are in `PARAMS` at the top of `play.py`. Tags: [V] checked in the repo, [R] recalled, [D] design choice.

| Constant | Value | Tag | Note |
|---|---|---|---|
| Turn length | 3 months | D | #297 D4 (quarterly) |
| Start year | 1955 | V | ConOps §3: the year you take control |
| `warmup_months` | 12 | D | the model runs from 1954 with no input; warnings and notices from the warm-up are dropped (PT-0.1 review, 2026-12-11) |
| `gdp_1955_bn` | 425 | R | 1955 GDP of a US-analog polity in $bn. **An assumption**: every money figure scales with it |
| Mean wage ($/yr) | labor share × GDP / adults | D | adults = population aged 20+; the panel's unit (mean labor income of an adult = 1) |
| R&D money → $bn | units × `GDP_1955_BN / GDP_SCALE` × cost index | D | one unit ≈ $2.6m at 1955 prices |
| R&D pool (`budget_dev`) | Y × (civil_rnd + defense × R&D share of the split) | D | Y = `GDP_SCALE` × GDP index / cost index (rnd stubs, V) |
| R&D content | WS-05 §6.3 Core tranche: 47 lines + 6 singletons = 125 nodes (21 historical; 49/30/17/7/1 E/P/S/F/L) | V | `rnd_core.py`, copied from the spec table. Gate candidates and hidden enablers are still the rnd prototype's random draws [D]; the spec's named Boost edges are text only |
| Civil or military | by domain: computing, materials and civil are civil; the other nine are military | D | |
| Civil tech effect | +0.05 %/yr to `econ.extra_g` per proven civil tech | D | |
| Military tech effect | q × 1.05 per proven military tech | D | |
| q cap | 1.5 | V | WS-11 FRC-123 |
| Procurement life, O&S required, matchup exponent k | 20 years, 6 %/yr of V, 2 | D, D, V | WS-11 §4.13.2 for k |
| Default split | proc 28.4 / O&S 34.1 / R&D 37.5 % | D | O&S = 1.2 × procurement keeps r = 1 at the default |
| Start V | steady state of the default budget (0.227 GDP-years) | D | I_0 = V_0, so even odds at I_T = I_0 |
| `confirm_pc_share` | 0.5 | D | an order costing more than half the available PC needs `confirm` |
| `confirm_x_default` | 3 | D | a value above 3× the default needs `confirm` |
| `idle_secs` | 120 | D | thinking time above this between two inputs is idle (log `secs_idle`); the rest is `secs_active` |
| `warn_deterrence`, `crisis.deterrence` | 0.40, 0.25 | D | the only harness bands; re-arm 10 % back inside |
| **`gov_nc_better`** | **True** | D | **G-35 stabilizer ON:** the no-confidence alternative must be more cohesive than the coalition. Passed to `Gov(P=...)`; `prototypes/governance/params.py` is unchanged |
| **`gov_nc_cooldown`** | **12** months | D | **G-35:** no motion within 12 months of a government forming |
| **`gov_gap_trend`** | **True** | D | **G-36 candidate ON** (Sean, 2026-12-11, for play): the climate income gap subtracts trend growth, so steady growth reads as neutral and shrinking as a bust. Sean's preferred design (drift from the growth level and median quality of life) is a WS-04 candidate, not modelled |
| `wire_fiscal` | True | D | the annual-budget, tax and regulation wiring (False = the prototypes as coupled; the budget then never reaches the economy, gap 3) |
| `margin_B` | 0.02 | D | S-B coalition margin |
| Content seed | 1 | D | the same tech ids in every session; the draws behind them follow the seed |
| Script seeds, S-B cost push, S-C threat ramp | 101 / 202 / 303; 0.004 half-life 5 y; ×2.6 by 1975 | D | as above |
| Pulse | every 20 turns (5 game years) | D | |
| Interrupt kinds | warning, critical, crisis, election, regime, budget, project | D | roadmap Q5 |

The three governance switches are printed at the start of every session and recorded in the log's `start` record (`gov_switches`).

## Survey

Replaces the survey text of roadmap §4. Answers are logged (`survey` records). The start question is asked **after `help` has been printed**; a command typed at it (such as `help`) is run as a command and the question repeats, so it is never logged as the answer.

- **At start:** "What do you expect to happen?" (one line).
- **Pulse, every 20 turns:** engaged right now, 1–5, plus an optional word (Q1, Q5).
- **At `end`**, 1–5 plus one line each: fun · understood why things happened (Q2) · decisions mattered (Q3) · time well spent (Q1, Q5) · would play another 20 years · failures felt foreseeable and earned (Q7) · trusted the R&D estimates (Q4) · force planning mattered without a war (Q8).
- **Open:** most annoying moment · most interesting decision · first thing you'd delegate (Q6) · did the outcome match your start expectation?

## Log records (`out/<session>.jsonl`)

One JSON object per line, `k` = kind: `start` (params, `gov_switches`, `cannot_fire`), `in` (every typed line), `order` (set, tax, supplemental, split, auto, revert, rnd start/cancel, with the gate result and PC), `enacted` (an immediate order after the gate at the next month's start), `budget` (the rollover: enacted or blocked, with the lines, taxes and schedule), `turn`, `advance` (turns advanced, requested, stop reason `interrupt | cap | end | collapse`), `why` (`hit`, `why_miss`, **`text`**), `warning` (`kind`, `severity`, `value`, `enter`, `why` link), `band_exit`, `crisis` (`lead_turns`), `delegate`, `rnd_start`, `rnd_event` (with the message: slot, EAC vs BAC, newly startable), `rnd_cancel`, `note`, `survey`, `end`.

The `turn` record has: `secs` (active + idle), **`secs_active`, `secs_idle`**, `orders`, `n_default` of `n_lines` levers at default, `n_auto`, `why` count and **`why_text`** (the texts read that turn), the headline `state`, `budget` lines, `split`, `interrupts`, `pending`, `months_to_budget`, and **`fiscal`**: revenue by source, spending by line, deficit (latest month and 12-month), interest, debt, yield and its parts, GDP in $bn. (Annual rates, shares of GDP.)

`FINDINGS.md` maps each of Q1–Q8 to the records that carry its evidence.

## Harness gaps (seams the harness wraps)

`FINDINGS.md` §1 lists gaps 1–14 and their status. PT-0.1 adds these wrappers; no prototype file is edited.

| Seam | Why | Where |
|---|---|---|
| `g.U` set from `g.A` before the first month | `gate_preview` reads `g.U`, which `Gov` sets only in its first step; at turn 0 the player could not preview. `A = tanh(U / u_s)` inverts exactly | `play.py` Session init |
| `econ.ctrl`, `econ.step` wrapped | the budget clock (gap 3), the enacted budget, the bracket schedule and corp/payroll/VAT at the rollover, regulation → shadow economy | `fiscal.install` |
| `econ.refresh` wrapped | VAT and payroll changes move households' disposable income (the panel's own taxes do not include them). Start rates change nothing | `fiscal.install` |
| `econ.project` wrapped | `gate_preview`'s material term sees every pending tax change (corp, payroll, VAT, the whole schedule), not only the top rate and transfers | `fiscal.install` |
| `model.ces` wrapped to record its arguments | `why growth` needs the CES inputs of two dates; `step` does not keep them | `fiscal.py` |
| Supplemental: `disc_m`, `proc_m`, `space_m`, `infra_m` rescaled | WS-03 `Supplemental` has no economy entry point in the prototype; the appropriation moves by the change and the derived purchases follow `enact_budget`'s fractions | `Session.apply_supplemental` |
| Immediate orders queued to the next hook | `gov.enact` writes `g._ev`, which `Gov.step` resets at its start; applying at the hook puts the `gov.*` events in the right tick | `Session.run_queue` |

## Files

`play.py` (PARAMS, session, commands, entry points; general helpers at the bottom) · `fiscal.py` (money, accounts, tax schedule, incidence, estimates, economy wiring) · `bands.py` (spec bands) · `explain.py` (`why`) · `helptext.py` (help, glossary, line and figure docs) · `rnd_core.py` (the WS-05 §6.3 tranche) · `test_play.py` · `pytest.ini` · `FINDINGS.md` · `out/`.
