# PT-0 findings

Status: **skeleton.** Filled in by Sean's play sessions (POAM #454) and the WS-01 triage chat (#455). Each session's evidence is in `out/<session>.jsonl`; the harness is `play.py` (see `README.md`).

Question scope (POAM #299): **primary** Q1, Q2, Q3, Q5, Q7; **directional** Q4, Q6, Q8. Q numbers are `docs/playtest-roadmap.md` §1.

## 1. Harness gaps

Seams the prototypes lacked, wrapped in `play.py` (no prototype module was edited). **Findings caused by these gaps are excluded from P-xx rows** (#455). Gaps 3 and 4 may deserve a note to the economy and governance prototype owners.

| # | Gap | What the harness does | Switch |
|---|---|---|---|
| 1 | `EconM2a.step` discards `finance()`'s flows, debt terms and yield parts, so `why debt`, `deficit`, `spread` had nothing to read | wraps `econ_m2a.M.step` to keep the last output | none |
| 2 | `EconM2a` has no start-debt argument | the econ factory sets `st["D_d"]` before the first step | none |
| 3 | **Suspected prototype bug: the budget clock.** `EconM2a.ctrl` sends `disc_share` and the tax `schedule` when Gov's `t % 12 == 0`, but the economy consumes them when its own `st["t"] % 12 == 0`. Gov's init step puts the clocks one month apart, so the override is never consumed: every discretionary line (defense, education, health, infrastructure, subsidies, admin, int_security, space, civil_rnd) and the top-rate schedule had **no fiscal effect** (a +6 pp defense line left debt unchanged). Not checked: whether the coupled S2/S5 findings depended on it | wraps `ctrl` to use the economy's clock; spending lines are taken relative to the start, so untouched levers leave the default path alone. The budget then has no fiscal rule (the economy's Bohn rule is bypassed) | `PARAMS["wire_fiscal"]` |
| 4 | No revenue lever: `vat` is not wired in `econ_m2a` (its docstring says so), and `top_rate` only reshaped key incomes. `regulation` and `strategic` have no economic reader | the top rate goes through `m2a`'s existing `top_rate_path` seam (start rate + your change) and its immediate incidence is held at the start value to avoid double counting. `vat`, `regulation`, `strategic` stay political only, and `levers` says so | `PARAMS["wire_fiscal"]` |
| 5 | `franchise` and `fairness` are overwritten from the regime in `gov.axes()` | `set` says "no effect" | none |
| 6 | No breakdown is exposed for GDP and growth, inflation, unemployment, unrest, or coup odds, and none for science progress. `economy/model.py` has `ces_breakdown` but the step never calls it | `why` prints "no breakdown" and logs `why_miss`. This is Q2 evidence, not a bug to fix here | none |
| 7 | The R&D prototype has no civil/military tag, no link between its money units and GDP, and no player path (`ai_start` is the only starter) | domains 0, 2, 3, 5, 7 are military [D]; money = `GDP_SCALE` × GDP index / cost index; the player starts projects through `start_projects` with the same slot rule; no AI kill rule, gate-paused projects wait for the player; the space line is not in the R&D pool | PARAMS |
| 8 | No forces prototype exists (`prototypes/forces/PLAN.md` only) | the stub in `README.md` (V, r, q, threat, odds) | PARAMS |

### Suspected prototype issues (logged, not tuned)

- **Start transient.** In 5 of 6 seeds a coalition member leaves at month 3 and an early election follows within two quarters, without any player input (plain `Gov`, seeds 1, 2, 101, 202, 303; not seed 3). The S-A "steady state" is not steady for the first two quarters.
- **Coup rates.** Retune pending (#112). An S-A austerity run (transfers, health, education and internal security to zero, top rate 0.5, `civmil` 2) reached coup odds of 47 %/yr, a coup attempt at turn 3 and eight lost elections in 100 turns, with the unwired economy giving 70 %/yr and a collapse inside 11 turns. Note any coup or collapse that feels too early or too easy as a finding, not a P-xx.
- **Default S-B.** Before gap 3 was wrapped, the S-B defaults stabilised by themselves (debt 90 % → 60 % by 1970: inflation erodes it, the rule balances the budget). With the wiring on, the no-orders defaults reach debt 149 % by 1970 and a bond-spread crisis (3.2 %) at turn 46, warned 45 turns earlier.
- **Forgiving economy.** Before gap 3 was wrapped no spending choice could stress the economy; check whether the wired economy feels forgiving or brittle in play.

## 2. Evidence by question

Fill each from the log (record kinds in `README.md`) and the notes. **P** = primary, **D** = directional.

| Q | Scope | Evidence source | Observations | Verdict |
|---|---|---|---|---|
| Q1 Decision load | P | `turn.orders`, `turn.secs`, `turn.n_default` of `n_lines`, `turn.n_auto`; pulse and end survey (time well spent) | | |
| Q2 Legibility | P | `why` records (`hit`, `why_miss`), `turn.why`; notes tagged Q2; survey (understood why) | | |
| Q3 Real trade-offs | P | `turn.budget` and `turn.split` over time; notes on "obvious" moves; survey (decisions mattered) | | |
| Q4 Uncertainty | D | `rnd_start` estimate versus `rnd_event`/`rnd_cancel` (`cost_vs_p50`, `months_vs_p50`), cancellations; survey (trusted the estimates) | | |
| Q5 Pacing | P | `advance` (turns per advance, `stop`: interrupt or cap), `turn.interrupts` by kind; pulses | | |
| Q6 Delegation | D | `delegate` records (line, subsystem, tick); survey (first thing to delegate) | | |
| Q7 Failure | P | `warning` then `crisis` (`lead_turns`, null = unwarned); notes; survey (earned and foreseeable) | | |
| Q8 Force design | D | `turn.state` (`I`, `threat`, `deterrence`), `turn.split`; survey (forces mattered) | | |

## 3. Sessions

| Session | Script | Seed | Turns | Ended | Notes |
|---|---|---|---|---|---|
| | | | | | |

## 4. Notes digest

Group the `note` records by question once the sessions are in.

## 5. Survey answers

Start expectation versus outcome, the pulse series, the end-of-session scores and the open answers, per session.

## 6. Candidate P-xx

*(empty: filled by the WS-01 triage chat, #455. Findings caused by the gaps in section 1 are excluded.)*
