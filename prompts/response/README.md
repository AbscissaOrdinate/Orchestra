# Response cycle 2026-12-24: one wave plan for every open proposal

Written by WS-01 from `docs/proposals.md`, `docs/poam.md` and `docs/playtest-roadmap.md` at main `57a6acb`. It replaces `crewed-playable.md` and the other 2026-12 prompts, now in `prompts/archive/response-2026-12/` (specs that cite `prompts/response/WS-NN.md` mean those files). Every session follows `prompts/project-setup.md` §5 (R0–R9). One prompt and one revision per spec.

**State.** 97 ledger rows are open: WS-03 27, WS-04 13, WS-05 10, WS-06 9, WS-09 9, WS-11 9, WS-08c 4, WS-10 4, WS-08a 3, WS-08b 3, ConOps 3, WS-07 2, WS-02 1. This PR marks 24 of them accepted: logistics (Sean, 2026-12-23, #540), P-03-R22–R24 and P-04-R22/R23 (merge of PR #112), and the nine public-ownership rows (Sean, 2026-12-15, #484: P-03-R11–R14, P-04-R14/R15, P-05-R10, P-06-R7, P-09-R5; R12 as amended by P-03-R18, R13 with `public_filing` moved to Full). Accepted rows stay open until an owner applies them; 15 rows stay proposed until the two decisions in §2. The counts for WS-03, WS-04 and WS-09 are minimums: the #467 re-triage may file rows. Count rows with `\|` unescaped: `sed 's/\\|/¦/g' docs/proposals.md | awk …` (§6 step 1).

**Reading a row.** The ledger summary is only a summary. Each prompt's `POAM` line lists its owner rows, whose extra tasks the session does. Its `Reads` lines name the file and sections behind every inbound row. Where file and row differ, the file governs, except for later amendments and Sean's recorded decisions.

## 1. Execution order

Sessions within a wave or step run in parallel unless "Needs first" says otherwise.

| Step | Session | Model @ effort | Branch | Needs first | Rows |
|---|---|---|---|---|---|
| 1a | `WS-08a.md` | Sonnet @ medium | `ws08a/v0.7` | — | 3 |
| 1a | `WS-08b.md` | Opus @ high | `ws08b/v0.9` | — | 3 |
| 1a | `WS-08c.md` | Sonnet @ high | `ws08c/v0.5` | — | 4 |
| 1b | `WS-05.md` | Opus @ high | `ws05/v0.9` | #550 answered | 10 |
| 1c | `WS-03.md` | Opus @ high | `ws03/v0.10` | #472 and #550 answered, #467, 1a, 1b merged | ≥ 27 |
| 1c | `WS-04.md` | Opus @ high | `ws04/v0.9` | #472 answered, #467, WS-03 merged | ≥ 13 |
| 1d | `WS-11.md` | Opus @ high | `ws11/v0.7` | WS-05 merged, #541 truck reach | 9 |
| 1d | `WS-06.md` | Opus @ high | `ws06/v0.5` | WS-03, WS-11 merged | 9 |
| 1d | `WS-07.md` | Sonnet @ medium | `ws07/v1.3` | WS-11 merged | 2 |
| 2 | `WS-02.md` | Sonnet @ high | `ws02/v1.7.1` | wave 1 merged | 1 + new kinds |
| 2 | `WS-01.md` (ConOps) | Sonnet @ medium | `ws01/conops-v0.10` | wave 1 merged | 3 |
| 2 | `WS-09.md` | Sonnet @ high | `ws09/v0.4` | wave 1 merged | ≥ 9 |
| 3 | `WS-10.md` | Opus @ high | `ws10/vv-v0.2` | wave 2 merged | 4 |
| then | `WS-10.md` §B readiness sweep (#197 part B), close-out #359 | Sonnet @ medium | none | wave 3 merged | — |

**Dependency check of the order.** It holds as given. Two notes: (a) #545 says the six logistics companions wait for #544 (WS-11), but WS-08c (1a) and WS-03 (1c) can apply theirs first, because the Sean-approved proposal fixes the interface; (b) #541 (truck reach, fixtures L7/L8 fail) is a Claude Code prototype session to run before 1d. If it isn't done, WS-11 starts `truck_reach` at 300–500 km by doctrine (proposal §9).

**Sean's actions that gate steps:** play PT-0.1 (#466) so #467 can run before 1c (PT-0.1 is on branch `claude/epic-carson-0msnse`, PR #102); answer #472 and #550 (§2). PRs #101–#103 are open drafts, none merged.

## 2. Decision packet

**#472 and #550 need an explicit answer. A blank is not approval**, which overrides the blank-means-recommendation rule in `project-setup.md` §5 R2. Write the answer in the last column.

| # | Question | Recommendation | Answer |
|---|---|---|---|
| #472 | Approve P-03-R5–R10, P-04-R13, P-09-R4 (tax and regulation levers)? | **Approve with two amendments** (below) | |
| #550 | Approve P-05-R11–R13, P-11-R7, P-03-R26, P-09-R9, P-10-R6 (production capacity)? | **Approve, both defaults** (warm 1955 lines; pro-rata yard) | |

**#472.** Why not reject: the approved P-03-R11 reads R8's `reg_g`/`r0_g`, and R12, R13 and R16 read R6's `enforcement_rel`, so rejecting R6 or R8 breaks approved rows and blocks WS-03. Amendments:
1. **R8.** Keep `r0` = the start value. Keep the claim that industry externality grows by itself, so a good 1960 setting goes stale by 1985, **limited to `reg_g < r0_g`**: `X = Σ c_X·max(0, r0_g − reg_g)·Y_g/Y` grows with the industry share only below `r0_g`, and is zero at or above it. The drift marker follows the same limit.
2. **R7.** The proposal's top rate above 80% starts at 15× the mean wage, below the statute. For a single filer in 1955 the 81% rate began at $70,000 (≈ 21× the SSA average wage of $3,301.44) and the 91% rate at $200,000 (≈ 61×) ([Tax Foundation](https://files.taxfoundation.org/legacy/docs/fed_individual_rate_history_nominal.pdf), [SSA](https://www.ssa.gov/oact/cola/AWI.html)). Suggest a top threshold of about 21× for a rate just above 80%; WS-03 fits it.

Overlap, not a decision: the approved P-09-R5 extends P-09-R4's Ownership group; price controls stay. R9 (Minimum wealth tax) lands after PT-1.

**#550.** R13 fixes a real defect (a 100,000 t carrier takes 436 months; 92 with R13, rerun of `prototypes/rnd/capacity.py`). Cost: about 5 WS-05 Core rows plus P-11-R7. To trim, take R13 alone and defer R11/R12 until after PT-1. Even so the formula is slower than USS Forrestal (88 months against 51); the era factor is left to M2(b). Rejecting also drops P-11-R7, P-03-R26, P-09-R9 and P-10-R6.

## 3. Reservations

POAM IDs 560+ are unused (highest is 553). New proposals from a session continue its spec's highest ledger number.

| Session | POAM IDs | Letter |
|---|---|---|
| WS-08a | 560–569 | W |
| WS-08b | 570–579 | S |
| WS-08c | 580–589 | K |
| WS-05 | 590–599 | T |
| WS-03 | 600–609 | E |
| WS-04 | 610–619 | G |
| WS-11 | 620–629 | F |
| WS-06 | 630–639 | D |
| WS-07 | 640–649 | C |
| WS-02 | 650–659 | A |
| ConOps | 660–669 | R |
| WS-09 | 670–679 | U |
| WS-10 | 680–689 | V |
| #541 prototype session | 690–699 | — |
| WS-01 close-out | 700–709 | R |

## 4. M5-lite (playtest PT-1) marking

M5-lite is one polity's high-fidelity economy, factions and politics, and R&D (roadmap §3 step 9). Crewed work, space, combat and other polities are out. Rows outside it are still applied in the revision; they just don't block M5-lite code.

| Spec | M5-lite needs | Can wait |
|---|---|---|
| WS-03 | P-03-R5, R6, R7, R8, R10, R11, R12 (as amended by R18), R13 (without `public_filing`), R15, R16, R17, R18, R22 (prototype fix), R23 (before M2(a) freezes), R24 (band only), R26 (text) | R4, R9 (after PT-1), R14 (Full), R19, R20 (rest of M5), R21 (Full), R25, K2, G1, G2 (prototype), U2 |
| WS-04 | P-04-R13, R14, R16, R17, R19, R20, R21, R22, R23 | R12 (crewed), R15 (Full), R18 (Full), K2 |
