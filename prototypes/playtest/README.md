# PT-0 playtest harness

A throwaway text game over the coupled Python prototypes (POAM #299, `docs/playtest-roadmap.md` §3 step 2). You play one polity from 1955. The **findings are the deliverable**, not the code: log evidence for roadmap §1 Q1–Q8, then triage it in `FINDINGS.md`.

Python 3 + NumPy for the harness itself. The prototypes it drives need SciPy (`pip install numpy scipy`, as they already do).

## Run

```bash
cd prototypes/playtest
python play.py --script S-A            # new session; log in out/<script>-<time>.jsonl
python play.py --resume S-A-20261211-0900   # replay the logged inputs, then carry on
python play.py --script S-A --headless 2000 --no-survey   # no orders, print the end state
python -m pytest -q                    # 9 tests, about 20 s
```

Options: `--session NAME`, `--seed N` (the script's own seed is the default, so sessions are comparable), `--no-survey`, `--out DIR`. Commit your `out/*.jsonl` logs: they are the evidence.

**The log is the save.** Every line you type (commands and survey answers) is logged. `--resume` replays them silently through the same code, so the state comes back exactly (the test checks the hash). Wall-clock time is only logged, never used by the simulation. Quit with Ctrl-D any time; resume later.

## What you play

One turn = 3 monthly steps (#297 D4). Each month the governance model, the M2(a) economy and the R&D model advance, then the forces stub.

| Command | What it does |
|---|---|
| `status` | One screen: economy, polity, forces, R&D |
| `levers [all]` | Every budget, tax and forces line: value now, default, subsystem, notes. `all` adds the institutional lines |
| `set <line> <value>` | Any governance `INSTR` line: `set defense 5%`, `set transfers 0.1`, `set top_rate 0.2`, `set civil_rnd 1%` |
| `split <proc> <O&S> <R&D>` | Split the defense line (any positive numbers; normalised) |
| `rnd list` / `rnd start <tech>` / `rnd cancel <tech>` | Projects. `list` shows P50 / P80 cost and months from `estimate()`, as % of a year's R&D budget. `start` on a paused project resumes it. `<tech>` is the id from the list or a unique part of it |
| `why <var>` | The contribution terms the prototypes already compute: `debt`, `deficit`, `spread`, `support`, `legitimacy`, `deterrence`, or a tech id. Anything else prints `no breakdown` and is logged as `why_miss` (Q2 evidence) |
| `auto <line\|split>` | Hold a line at its preset default from now on. Logged as a delegation (Q6) |
| `next [n] [all]` | Advance n turns (default 1). Stops early at an **interrupt**: a warning, a crisis, an election, a coup or revolution attempt, an R&D event. `all` ignores interrupts |
| `note <text>` | Free-text evidence. Prefix with `Q1`..`Q8` if it belongs to one |
| `end` | Final survey, then the session closes |
| `help` | Command list |

Warnings print and are logged when debt (> 80 % of GDP), inflation (> 6 %), unrest (R > 0.10), coup odds (> 1 %/yr) or deterrence odds (< 40 %) cross their threshold. A crisis record (debt spread ≥ 300 bp or financing arrears, inflation ≥ 15 %, deterrence < 25 %, a coup or revolution attempt, an election lost) carries `lead_turns`: turns since the live warning of its kind, or null if it was unwarned (Q7). A coup or revolution that succeeds **ends the run** ("collapse"); an election loss does not.

The forces stub: `V` is procurement stock (depreciated over a 20-year life), `r = min(1, O&S paid / O&S required)` with O&S required = 6 %/yr of `V`, `q` is quality (×1.05 per proven military tech, ≤ 1.5), `I = V r q`, and deterrence odds = 1 / (1 + (I_T / I)²) (k = 2, WS-11 §4.13.2). `I_T` is the script's threat. There is no war: odds are the only consequence. Gates `s` and `σ` of §4.13.1 are not modelled.

### Things the levers do not do (read before judging "no dilemma")

`levers` prints these per line. `vat` and `regulation` are **not wired** to the economy (political only), `strategic` is not read by the forces stub, and `franchise` and `fairness` are overwritten by the regime. The budget has **no fiscal rule**: the discretionary share is whatever your lines say (start = the economy's 18 % of GDP), plus the top rate through the tax schedule. See FINDINGS "Harness gaps" 3–4 for why this needed a wrapper.

## Scripts (roadmap §4)

| Script | Seed | To | Start state |
|---|---|---|---|
| S-A steady state | 101 | 1975 | `parliamentary_republic`, debt 40 % of GDP, flat threat (I_T = I_0) |
| S-B fiscal stress | 202 | 1970 | the same polity, debt 90 %, cost push, thin coalition, flat threat |
| S-C buildup | 303 | 1975 | as S-A; threat flat to 1960, then I_T rises to 2.6 × I_0 by 1975 (≈ 6.6 %/yr) |

Goals are the roadmap's. Start-state approximations (where the prototypes cannot be set to the roadmap's words, and what was done):

- **"Median democracy"** = the `parliamentary_republic` preset, Medium band (the prototypes have no "median" polity). Same preset in all three.
- **Debt.** `econ_m2a.EconM2a` has no start-debt argument; the factory sets `D_d` (0.40, 0.90) before the first step. Archetype A's own start is 0.60.
- **S-B inflation ≈ 8 %.** Set through `econ.cost_push = 0.004` at the start, halving every 5 years [D]. Measured path (with the budget wiring): 3.6 % in the first turn, about 8 % in years 2–3, a peak of 12 %, 5–7 % to 1963 and under 3 % from 1965 in a no-orders run. Expectations are anchored by central-bank credibility, so patching the start expectations barely moved it; the lever is the cost push only.
- **S-B "coalition near its losing threshold".** The harness sets θ to at most `clout − 0.02` (`margin_B`). In the prototype the initial coalition already holds 0.513 against θ = 0.50 (a 0.013 margin, in S-A too), so this is a no-op. S-A and S-B therefore share a thin coalition; S-B differs in its fiscal start.
- **S-C threat.** `I_T / I_0` is a [D] series calibrated against the stub: at q = 1, a 6 % defense share with a procurement-heavy split reaches I/I_0 ≈ 2.25–2.36 by 1975, the 4 % default 1.32. A threat of 2.6 therefore needs a heavy build **and** some military-tech quality (q ≈ 1.1–1.2), and costs debt (82–112 % of GDP at 6 %). At defaults deterrence odds are 21 % by 1975.
- **Start transient (not removed).** In 5 of 6 seeds tried, one coalition member leaves at month 3, the coalition drops below θ and an early election follows within the first two quarters. It happens in plain `Gov` runs with no harness hook. Logged in FINDINGS as a suspected prototype issue; not tuned.
- **Ends.** At the script's year (`next` says so; you can keep playing) or at a collapse.

## The [D] table

All harness constants are in `PARAMS` at the top of `play.py`. Tags: [V] checked in the repo, [R] recalled, [D] design choice.

| Constant | Value | Tag | Note |
|---|---|---|---|
| Turn length | 3 months | D | #297 D4 (quarterly) |
| Start year | 1955 | V | ConOps §3 |
| R&D pool (`budget_dev`) | Y × (civil_rnd + defense × R&D share of the split) | D | Y = `GDP_SCALE` × GDP index / cost index (rnd stubs, V); default split puts 37.5 % in R&D, the rnd stub's 1.5 % of GDP at a 4 % defense line |
| Science funding | what the projects do not spend of the pool | D | the b2 loop gave civil money to science and unused defense money; one pool avoids counting civil money twice. Many projects starve science |
| Civil tech effect | +0.05 %/yr to `econ.extra_g` per proven civil tech | D | |
| Military tech effect | q × 1.05 per proven military tech | D | |
| q cap | 1.5 | V | WS-11 FRC-123 |
| Military domains | rnd domains 0, 2, 3, 5, 7 | D | rnd content has no civil/military tag; guessed from the tranche-1 lines |
| Procurement life | 20 years | D | |
| O&S required | 6 %/yr of V | D | |
| Matchup exponent k | 2 | V | WS-11 §4.13.2 |
| Default split | proc 28.4 / O&S 34.1 / R&D 37.5 % | D | O&S = 1.2 × procurement (6 % × 20 y) keeps r = 1 at the default, R&D from the rnd stub |
| Start V | steady state of the default budget (0.227 GDP-years) | D | I_0 = V_0, so even odds at I_T = I_0 |
| Warning thresholds | debt 80 %, inflation 6 %, unrest 0.10, coup 1 %/yr, deterrence 40 % | D | re-arm at 10 % back inside |
| Crisis thresholds | spread 300 bp or arrears, inflation 15 %, deterrence 25 %, coup or revolution attempt, election lost | D | 300 bp is the economy's stress-index knee (V) |
| Pulse | every 20 turns (5 game years) | D | |
| Interrupt kinds | warning, crisis, election, regime attempt, R&D event | D | roadmap Q5 |
| `wire_fiscal` | True | D | the budget-clock and top-rate wrappers (FINDINGS gaps 3–4); False runs the prototypes as coupled |
| `margin_B` | 0.02 | D | S-B coalition margin |
| Content seed | 1 | D | the same tech ids in every session |
| Script seeds, S-B cost push, S-C threat ramp | 101 / 202 / 303; 0.004 half-life 5 y; ×2.6 by 1975 | D | as above |

## Survey

Replaces the survey text of roadmap §4. Answers are logged (`survey` records).

- **At start:** "What do you expect to happen?" (one line).
- **Pulse, every 20 turns:** engaged right now, 1–5, plus an optional word (Q1, Q5).
- **At `end`**, 1–5 plus one line each: fun · understood why things happened (Q2) · decisions mattered (Q3) · time well spent (Q1, Q5) · would play another 20 years · failures felt foreseeable and earned (Q7) · trusted the R&D estimates (Q4) · force planning mattered without a war (Q8).
- **Open:** most annoying moment · most interesting decision · first thing you'd delegate (Q6) · did the outcome match your start expectation?

## Log records (`out/<session>.jsonl`)

One JSON object per line, `k` = kind: `start`, `in` (every typed line), `order` (set, split, auto, rnd start/cancel), `turn` (tick, `secs` decision time, orders, `n_default` of `n_lines` levers at default, `n_auto`, `why` count, headline state, budget lines, split, interrupts), `advance` (turns advanced, requested, stop reason `interrupt | cap | end | collapse`), `why` (`hit`, `why_miss`), `warning`, `crisis` (`lead_turns`), `delegate`, `rnd_start`, `rnd_event`, `rnd_cancel` (estimate versus actual cost and months), `note`, `survey`, `end`.

`FINDINGS.md` maps each of Q1–Q8 to the records that carry its evidence.

## Files

`play.py` (PARAMS, wiring and wrappers, forces and R&D stubs, session, commands; general helpers at the bottom) · `test_play.py` · `pytest.ini` · `FINDINGS.md` · `out/`.
