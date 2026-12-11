# PT-0.1 player's guide and manual

For the person playing. `README.md` is the reference (every constant, band and wiring choice). This guide is what you need to play well and to report useful evidence.

## 1. What this is, and what it is not

- **It is** a text game over the design prototypes. You run one democracy, Atlantica-like, from 1955.
  - Its economy (WS-03), politics (WS-04 v0.8: 15 factions, coalitions, institutions) and R&D (WS-05 Core tranche) are the real prototype models.
  - Forces are a small stub: deterrence odds against an outside threat.
- **It is not** the game.
  - Numbers are calibrated roughly, there is no map, war, diplomacy or AI rival, and some mechanics are crude stand-ins.
  - You are testing whether the **decisions** are interesting, legible and well paced (roadmap Q1–Q8). Balance is not the test.
- **Expect** some wrong-looking numbers. §8 lists the known ones, so you don't spend time on them. Anything outside §8 that feels wrong is worth a `note`.

## 2. Setup

```bash
git fetch origin claude/pt-0.1-legibility-465 && git checkout claude/pt-0.1-legibility-465
```
```bash
pip install numpy scipy pytest
```
```bash
cd prototypes/playtest && python play.py --script S-A
```

- **Quit and save:** quit with Ctrl-D at any time.
- **Resume:** `python play.py --resume <session name>` replays your inputs and picks up where you stopped. The name is the log file in `out/` without `.jsonl`.
- **Commit your logs** (`out/*.jsonl`): they are the evidence.

## 3. Your first ten minutes

1. Answer the start question ("what do you expect to happen?") in one honest line.
2. `help`, then `help glossary`.
3. `budget`: where the money comes from and goes.
4. `tax`: the income brackets and the other taxes.
5. `levers`: every line with its unit, default and $ per year.
6. `factions`, then `institutions`: who holds power and who can veto you.
7. `society`: who earns what and who pays.
8. `rnd list`: what you can research.
9. Make two or three small changes. Read the preview each one prints, then `pending`, then `next`.

## 4. How a turn works

- **One turn is 3 months.** `next` advances one turn; `next 4` advances a year but stops early at any interrupt (a warning, election, budget, R&D event or crisis). `next 4 all` ignores interrupts.
- **The budget is annual.**
  - Spending lines and all taxes are **pending** until the next budget, in December (shown as "Dec 1955 (FY 1956)").
  - They then enact **together** as one budget, which the legislature can veto. If it is blocked, last year's budget stays and your pending changes are dropped.
  - The strip always shows when the next budget is.
- **`supplemental <line> <value>`** changes spending now, for the rest of the fiscal year only. It costs political capital.
- **Laws** (`levers all`), `regulation` and `spoils` take effect next month.
- **`revert`** drops a pending change. **`pending`** shows everything queued, with its estimated effect and who supports or opposes it.

## 5. Reading the screen

After every command you get a four-line strip:

| Line | What it says |
|---|---|
| Economy | GDP index (1.00 = the model start, a year before turn 0) and $bn/yr; real growth; inflation; unemployment |
| Fiscal | Revenue, spending and deficit, as % of GDP and $bn; interest, and interest as a share of revenue; debt/GDP |
| Pending | Only if something is pending: the same figures with your changes, as a **static estimate** |
| Polity | Σ (net support), L (legitimacy), PC (political capital), months to the election, date of the next budget |

**Units.** Spending lines are **% of GDP**. In 1955, 1 % of GDP ≈ **$4.3bn a year** (1955 prices; the $ scale assumes a US-size economy). Tax rates are statutory rates on a named base: profits, wages, consumption, or income in a bracket. `transfers` is an index of pension and benefit cover. The money shown for it is the real outlay.

**Static estimates.** Every estimate is arithmetic at today's GDP. It ignores behaviour (growth, evasion, incomes) and the interest on new debt. Real outcomes will differ, often by a lot in a crisis.

**`why <figure>`** breaks a figure into terms that add up to it. It works for growth, inflation, unemployment, revenue, spending, deficit, debt, spread (the whole bond yield), support, legitimacy, unrest, coup odds, deterrence, or a tech id. Use it whenever a number surprises you. `help <figure>` and `help <line>` say what a thing is and what moves it.

## 6. The levers

**Spending** (`set <line> <value>`, e.g. `set defense 4.5%`). Lines: `defense`, `space`, `civil_rnd`, `education`, `health`, `transfers`, `infrastructure`, `admin`, `int_security`, `subsidies`, `strategic`.
- Each change prints its deficit effect and each faction's approval change.
- Values above 3× the default, or outside a line's usual range, ask for `confirm`.

**Taxes** (`tax …`):

| Command | Base | Rough size in 1955 (static) |
|---|---|---|
| `tax vat 7%` | consumption | +1 point ≈ +0.5 % of GDP; hits the bottom 20 % hardest as a share of income |
| `tax corp 0.22` | profits | +1 point ≈ +0.26 % of GDP; capital owners and the Industrialists, Landowners and Financiers factions dislike it |
| `tax payroll 0.05` | wages | broad, mildly regressive |
| `tax bracket <i> rate <r>` | income in bracket i | the top bracket (5× the mean wage) holds about 1 % of adults |
| `tax bracket <i> threshold <x>` | moves a bracket's start | in multiples of the mean wage, or `$6000` |

Every tax change prints its revenue estimate and who pays, by income group.

**Other levers.**
- `regulation`: higher means a larger shadow economy and less revenue.
- `spoils`: corruption rents to the coalition.
- Laws (`levers all`): press, assembly, judicial independence, civil-military relations and so on. They cost 10 PC per step.

**Delegation.** `auto <line>` holds a line at its default from now on. Use it on whatever feels like a chore. That is evidence for Q6.

## 7. Politics in one page

- **The coalition** is the set of factions governing you. It needs clout ≥ θ (shown as "needs 0.50"). Below that you face early elections or a **no-confidence vote**: a constructive replacement by another coalition. Your orders then serve different masters.
- **Σ (net support)** is clout-weighted approval across factions. It is your best early warning, so watch it.
- **L (legitimacy)** moves slowly. When it is low, coups and unrest become possible.
- **The gate.** Institutions with a veto (here the legislature) approve or block each budget and law. The preview shows each institution's margin (≥ 0 approves) before you commit.
- **Political capital (PC).** It regenerates over time. Laws and supplementals spend it; budgets and taxes cost none.
- **Factions.** `factions <name>` shows why one faction likes or dislikes you, and what each budget line does to it. Each faction may show a **demand**.

## 8. Known quirks: don't report these as findings

| Quirk | Why |
|---|---|
| A government change can happen with no order from you | The coalition rules are new and twitchy (G-35 stabilizer on). A warm-up year before turn 0 absorbs the worst of it |
| Coalition factions dislike their own government's policies at the start | Policy positions sit at the ends of the axes in the prototype (G-37) |
| Income is very concentrated for 1955 (top 1 % ≈ 20 % of income) | Economy calibration; postwar compression is not modelled yet |
| Every R&D project shows the same schedule (61 / 101 months), and every 1955 project is "ahead of its time" at 1.3–8× | R&D prototype estimate model; judge cost estimates, not schedules |
| A debt crisis can carry little political cost (unpaid bills quietly cut spending) | Weak economy-to-politics coupling; note how it *feels* |
| `gov.opposition_mobilized` never fires | Calibration makes it unreachable (G-42) |
| GDP shows about 1.05× at turn 0 | The index starts at the warm-up |
| No fiscal rule; no war; the threat is a curve | Harness scope |

## 9. Scripts and goals

| Script | Start | Goal |
|---|---|---|
| **S-A** steady state | debt 40 %, flat threat | reach 1975 with growth at or above trend and no crisis |
| **S-B** fiscal stress | debt 90 %, inflation about 8 %, thin coalition | stabilize without losing power by 1970 |
| **S-C** buildup | threat rising from 1960 | match the threat by 1975 within a 6 % defense share, using your own R&D |

## 10. How to test well

- **Play to the end and run `end`.** The end survey is the most valuable record. Answer the pulse question every 20 turns honestly.
- **Write notes** as you play. `note Q2 why growth fell after the tax rise is unclear`. Tag a note with a question number:

  | Tag | Question |
  |---|---|
  | Q1 | load: chore or interesting? |
  | Q2 | did you understand why? |
  | Q3 | was it a real trade-off? |
  | Q4 | R&D estimates |
  | Q5 | pacing and interrupts |
  | Q6 | what you'd delegate |
  | Q7 | did failure feel earned and foreseeable? |
  | Q8 | did forces matter? |

  Tag an "I didn't get it" note **Q2 even if `help` answered it**, so the help gaps can be counted.
- **Try each mechanism at least once per session:** `next 4` or more twice, `auto` on one line, `supplemental` once, a tax change, an R&D start, and a `why` whenever surprised.
- **Separate inexperience from design.** If a result surprises you, note whether you think you misplayed. Repeat sessions sort that out.
- **Session plan for PT-0.1:**
  1. S-A in full.
  2. S-B.
  3. S-C.
  4. 2–5 more sessions: repeat S-A with a different strategy (tax-led instead of cut-led), and try another seed (`--seed 7`).
