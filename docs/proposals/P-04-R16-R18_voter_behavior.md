# Proposals P-04-R16 to P-04-R18, P-03-R15 and P-09-R6: voter turnout, economic news and the governance gap review

**Status:** approved by Sean 2026-12-21 (R16 and R17 Core, R18 Full; Atlantica starts `restricted`). The targeted form of `restricted` (§3) answers his follow-up the same day and is confirmed by merging this PR. Issuer: WS-01 (letter R, continuing after P-04-R15, P-03-R14, P-09-R5). Targets: WS-04 owner (R16–R18), WS-03 owner (P-03-R15), WS-09 owner (P-09-R6), at their next revision. POAM #510–#513 (block 510–519).
**Origin:** Sean's question (2026-12-21): do we model low-information or apathetic voters, or do factions always act in full rational self-interest? Then: review the specs for other governance gaps and add to Core only what the MVP needs.
**Tags:** [V] verified (repo, prototype run or linked source) · [R] recalled · [D] design choice. Every constant is a placeholder for M2(c).

## 1. What the repo does today [V: WS-04 v0.8]

- **Not pure self-interest.** U_f adds an ideology term to the material term (§4.4), so a faction can back a policy that costs it money.
- **Everyone votes.** `Votes` = Σ_k m_fk·pop_k·v_k (§4.2). There is no turnout. The campaign term (§4.5) says the cohesive side "turns out more reliably", but it only shifts support π_f.
- **Everyone is fully informed.** mat_f reads true `EconOutcomes`. `stat_bias` misleads the regime's own decide-stage view and foreign observers (WS-03 §3.11), never its voters.
- **Passivity exists only in unrest** (μ_f, §4.6).

## 2. Gap review

**Test [D], from ConOps P-11 (new rows default to Full).** A gap is Core only if (1) the M8 slice or a `SYS-` acceptance fails without it, or (2) a Core dilemma of the governance pillar (ConOps §1, "Deep" in §6) is wrong in kind for Atlantica or Donovia **and** no existing mechanic stands in for it. No gap below meets (1). The two Core rows rest on (2).

| # | Gap | Stand-in today | Verdict |
|---|---|---|---|
| 1 | Turnout, and a law that changes who votes | None; franchise changes only by reform | **Core: R16** |
| 2 | Voters' information about the economy | None for voters | **Core: R17** |
| 3 | `Territorial` ignores the franchise (§4.2): people without the vote count toward who controls the regions | None; looks unintended | **Core text fix, in R16** |
| 4 | Dissent inside a bloc (values voters, "against group interest") | Ideology term; split membership (poor keys partly in Traditionalists) | Full: R18 |
| 5 | Migration policy. WS-03 §3.9's net-migration stub reads "policy", but no order, law or content field sets it | Constant rate | Text: P-03-R15. Lever Full: R18 |
| 6 | Player-called early election | `early_elections`, no-confidence. Atlantica is fixed-term, so it could not use one | Full: R18 |
| 7 | Emergency powers or a one-off crackdown | Internal-security law, Unity, decree reform | Full: R18 |
| 8 | Domestic lobbying per instrument | Oligarch and industry institutions | Full already (P-04-R15) |
| 9 | Communal identity, sovereignty, environment | Income and sector proxies | Full already (OQ-G13, annex §B) |
| 10 | Parties, electoral thresholds, leaders, fiscal federalism, secession | Blocs, succession hazard, `regions` | Out of scope already (§1) |
| 11 | War weariness, retrospective voting, coup-proofing, pre-election spending | `war_burden`, 12-month material term, civil-military law and rents, election timing | None needed |

**Known defects, not new gaps.** The v0.8 prototype (PR #103) filed G-35 to G-43 for the WS-04 owner. G-35 (no-confidence thrashes) and G-36 (steady growth reads as a boom) matter more to realism than anything here and should be answered first or in the same revision.

**Why 4 and 5 stay Full.** A migration lever without a political cost is free labor and growth. The cost needs the Sovereignty axis or identity, which Sean closed until after the MVP (2026-12-04). The three belong in one package.

## 3. P-04-R16 → WS-04 §4.2, §4.5, §6.3, §6.4: turnout and voting access (Core)

**Turnout.** For key k in income bin b (r_b = (b + 0.5)/20):

t_k = clamp(m + s·(r_b − 0.5), 0.05, 1)

- `Votes` becomes Σ_k m_fk·pop_k·v_k·**t_k**. Vote clout c^v_f, the frozen seats, V and the reform's V̂ all follow from it.
- Turnout T = Σ pop·v·t / Σ pop·v is `Tracked` and shown with each election.
- S_people, W_people, ρ and D_elec keep using v_k: turnout is not the selectorate.
- **The campaign term stays as it is.** The first sketch moved it into turnout. That would reopen GOV-043 and the S12 calibration for no new behavior.
- Deterministic. No new RNG purpose, order kind or notification kind.

**Law group `voting_access`** (via `SetLaw`; `law` scope). It sets (m, s):

| Option | m | s | Bottom / top quarter turnout | Reference |
|---|---|---|---|---|
| `restricted` | 0.70 | 0.30 | as `open`, except the covered keys (below) | poll taxes and literacy tests, US South before 1965 [V: Cascio & Washington] |
| `open` (default) | 0.70 | 0.30 | 59% / 81% | US 2020: about 65% low-income vs. 88% high-income [V: Equitable Growth, from Census data] |
| `compulsory` | 0.92 | 0.05 | 90% / 94% | Australia |

**`restricted` is targeted, not a flat penalty on the poor (Sean, 2026-12-21).** Real restrictions were pretexts aimed at specific groups. The option carries a list `suppress: [(key selector, factor)]`; t_k is multiplied by the factor for every key a selector covers, and every other key votes as under `open`.
- **By economic key, not by faction.** It reuses the §4.2 selector language (role, sector, bins), so there is no new mechanism. Naming a faction directly would let any player switch off the opposition, and factions are only weighted sets of keys anyway.
- **Default list, also Atlantica's [D]:** farm wage earners in bins ≤ 7 at × 0.35; service wage earners in bins ≤ 4 at × 0.6. A polity can override the list in `gov_start.ron`.
- **Effect in 1955 [V: run]:** Rural Masses' turnout falls from 63% to 33% and their vote share from 11.3% to 6.6%. Traditionalists lose some turnout (68% → 57%) through their poorer farm members. Organized Labor, Dependents, Professionals and owners are untouched, so their shares rise.
- **It fades as farm work shrinks:** covered farm keys fall from 12.7% of people in 1955 to 8.3% in 2005. Restrictions tied to a vanishing sector lose their point, unless the content list changes.
- **The covered group is not silenced.** It keeps its full weight in unrest (h_f·μ_f, §4.6). Repeal to `open` restores its votes at the next election.
- **Limit:** keys have no ethnicity or region, so this also covers poor white farm workers and is national rather than Southern. That is the same proxy as Drakensia's property franchise (OQ-G13).
- **Player-chosen targets are Full** (R18 e). In Core the player picks the option, not the victims.

- **Policy map:** Government +● toward `open` and `compulsory`; `restricted` also has Oppression +●. Channel `none`.
- **Judiciary:** a step toward `restricted` counts as lowering the franchise in ν_i (§4.15), so an independent court resists it.
- **Not a reform:** franchise says who may vote, this law says who does.

**`Territorial` fix.** Use pop_k·v_k·t_k in place of pop_k. Otherwise a property-franchise federation's regions speak for people who cannot vote. This touches a published result: in the S11 federal arm, franchise extension ratifies in 0.76 of runs with v_k against 0.82 without, and regional vetoes rise from 2.5% to 6.5% (200 runs, seed 11; the ratification change is about 1.3 SE, not significant) [V: run]. If counting everyone was intended, the owner should say so in §4.2.

**Evidence that it matters [V: runs, §6].**
- Under `open`, factions of the better-off (Landowners, Industrialists, Professionals, Technocrats, Financiers) rise from 22.6% to 25.7% of votes in 2005.
- In `presidential_republic` they hold 18.7% of legislature control with no turnout, 21.5% under `open` and 23.3% under targeted `restricted`. Their share of the governing coalition goes 56.3% → 58.4% → 61.3% (SE ≈ 0.9).
- Election losses barely change (15.9%, 16.1%, 14.7%). Turnout moves **who governs** more than how often governments fall.
- Cascio & Washington (2014): after the Voting Rights Act ended literacy tests, state transfers to counties rose about one-for-one with turnout. M2(c) can use this as a direction check: after repeal, coalition demands should shift toward the re-enfranchised group.
- Fowler (2013): compulsory voting raised Australian turnout by 24 points and the Labor vote by 7–10 points. `open` → `compulsory` here is +22 points and moves about 3 points between the two groups. The income gradient alone is therefore conservative.

**Acceptance.**
- m = 1, s = 0 reproduces v0.8 exactly.
- 3-key fixture: t_k, c^v_f and T match closed forms within 1e-12 for each option.
- Changing the law between elections leaves the legislature's seats unchanged until the next election (G-4).
- Under `restricted`, keys outside every selector have the same t_k as under `open` within 1e-12; an empty list equals `open` exactly; a selector that matches no key fails validation.
- `restricted` against an independent judiciary shows the ν_i term in `gate_preview`.
- `Territorial` with a property franchise gives zero weight to keys with v_k = 0.

## 4. P-04-R17 → WS-04 §4.4: economic news (Core)

**Mechanism.** Voters judge the economy partly by their own income and partly by what they hear about the country's:

mat_f = `mat_scale`·[ (1 − λ_f)·own_f + λ_f·N ],  N = ĝ + h·c_med·max(0, ḡ − ĝ)

- own_f is today's 12-month material term, with all its breakdown parts.
- ĝ is 12-month growth of aggregate real disposable income (from `EconOutcomes`); ḡ is its EMA, τ = 60.
- c_med is the press law's existing coalition mix weight (§4.2): free 0, restricted 0.5, censored 1. h = 0.8 [D].
- λ_f is a content field `news_weight`: 0.4 for Rural Masses, Organized Labor, Traditionalists, Dependents, Urban Masses and Disarmament; 0.1 for the rest [D].
- Breakdown: own-income parts × (1 − λ_f), then `economic_news` and `news_concealment`.

**Bounds.** Censorship can hide a shortfall but never invent a boom, because N ≤ max(ĝ, ḡ). It is worth nothing in normal times, and it wears off as ḡ adapts. At λ_f ≤ 0.4, most of the judgment stays with people's own income.

**What keeps using true own income:**
- **Drift:** the climate g_f (§4.3a). A hidden slump still radicalizes; it just takes longer to show in approval.
- **Gates:** `EnactBudget` vetoes. Legislators and officials read the budget.
- **Legitimacy:** D_perf.

**Why it is not `stat_bias`.** `stat_bias` scales the level of reported GDP. A constant level bias cancels out of growth, so it could not do this job.

**Evidence that it matters [V: runs, §6].**
- **Targeted cut** (transfers −20%, parliamentary, first year): Dependents' approval falls 0.31 instead of 0.57. A bloc can lose while the country does well and still partly back the government. This is the case Sean asked about.
- **Slump under a censored press** (−7 pp growth for 2 years): the rise in unrest is a third smaller in `parliamentary_republic` (0.027 vs. 0.040) and a sixth smaller in `single_party` (0.050 vs. 0.059, SE 0.002).
- **Slump under a free press:** no change, as intended.
- **Irregular-exit attempts** in `single_party` after the slump: 0.102 vs. 0.165 per run (SE ≈ 0.024 each, about 1.9 SE; suggestive only).

**Sources.** Own self-interest predicts policy views and votes weakly, against strong effects of symbolic attitudes (Sears et al. 1980; replicated on 1972–2004 ANES data, 2009) [V: abstracts]. Modern autocrats survive by convincing the public that they are competent, with a perceptions gap between masses and elite (Guriev & Treisman 2019) [V: abstract]; that gap is the λ_f split. Russian state TV blames bad economic news on foreign officials and credits good news to domestic ones (Rozenas & Stukal 2019) [V: as summarized in arXiv 1808.09386].

**Least certain part.** The sources support the direction, not λ = 0.4. It sets how cheap targeted cuts are, so M2(c) should sweep 0.2–0.5, and PT-1 should check that welfare cuts still hurt.

**Acceptance.**
- λ ≡ 0 reproduces v0.8 exactly. GOV-031, GOV-037 and GOV-038 fixtures run at λ = 0, plus one fixture each at λ = 0.4.
- Terms sum to mat_f within 1e-12; `news_concealment` = 0 under a free press or when ĝ ≥ ḡ.
- Batch: after the same slump, unrest rises less under a censored than a free press with λ on, and the difference is > 3 SE larger than with λ ≡ 0.

## 5. Full and text rows

- **P-04-R18 → WS-04 annex (Full).** One package after the MVP, with OQ-G13 and annex §B:
  - (a) **Dissent share** per bloc: a content fraction that scores only the ideology term, so part of a bloc votes values over income.
  - (b) **Migration law** (closed / selective / open), with a Sovereignty row and labor-market incidence through WS-03.
  - (c) `CallElection` for presets with `early_elections`.
  - (d) A time-limited emergency decree: more repression and PC, at a legitimacy cost and with an Oppression row.
  - (e) Player-chosen `suppress` targets, with a grievance cost for the covered factions.
- **P-03-R15 → WS-03 §3.9 (Core, text).** Name the "policy" input of net migration: a content constant per archetype in Core, a WS-04 law in Full (R18 b).
- **P-09-R6 → WS-09 S-GOV-2, S-GOV-3 (Core).** Show turnout T and the voting-access law; list `economic_news` and `news_concealment` in the approval breakdown. The player sees the concealment term: it is their own government's doing.

## 6. Runs [V]

A scratch copy of `prototypes/governance` from PR #103's branch (`claude/ws04-v08-prototype-291`) with the patch below. Stub economy. The patch is not committed to the prototype.

| Run | Setup |
|---|---|
| Vote shares | `stubs.pop_shares` at 1955, 2005, 2060 |
| Who governs | `presidential_republic`, turnout off, `open` and targeted `restricted`, 300 runs × 50 years, seed 21 |
| Targeted cut | `parliamentary_republic`, 200 runs, transfers × 0.8 from year 10, seed 5 |
| Slump | 2 presets × press free or censored × λ on or off × shock or control, 400 runs × 20 years, seed 77; means over the 5 years from the shock, net of control |
| S1 check | 11 presets, 100 runs × 105 years, seed 1, both terms on vs. off |

**S1 check: no retune needed.** Coup attempts over the batch, off → on: single party 136 → 126, theocracy 115 → 100, personalist 123 → 124, junta 1,279 → 1,277, parliamentary 14 → 16, presidential 10 → 11. The junta's median spell goes from 5.8 to 5.1 years, still in its 5–15 band but close to the edge. One seed only; #291's rerun should confirm it.

```python
# power(): turnout; r = (KB + 0.5)/20
votes = (mp * (v * np.clip(m + s*(r - 0.5), 0.05, 1))[:, None]).sum(2)
# terms(): economic news; gbar is the tau = 60 EMA of g
wy = pop[None] * y;  g = (wy * g12).sum(1) / wy.sum(1)
news = g + h * np.clip(press/2, 0, 1) * np.maximum(0, gbar - g)
mat = ((1 - lam) * mat_raw + lam * news[:, None]) * MAT_SCALE
```

## 7. Decisions (#513)

1. R16 and R17 are Core, R18 is Full (Sean, 2026-12-21).
2. Atlantica starts in 1955 with `voting_access: restricted` (Sean, 2026-12-21), using the targeted list in §3. Every other elected polity starts `open` unless its owner overrides it.
3. The targeted form in §3 is WS-01's recommendation. Merging this PR confirms it.

No ConOps edit is needed. "Factions with rational interests" (§1) still holds: blocs keep their interests, but not everyone votes, and voters judge with imperfect information (in the spirit of P-1 and P-2).

## 8. Sources

- Equitable Growth, "Evidence from the 2020 election shows how to close the income voting divide": https://equitablegrowth.org/evidence-from-the-2020-election-shows-how-to-close-the-income-voting-divide/
- Fowler 2013, *Quarterly Journal of Political Science* 8(2): 159–182: https://ideas.repec.org/a/now/jlqjps/100.00012055.html
- Cascio & Washington 2014, "Valuing the Vote", *Quarterly Journal of Economics* 129(1): 379–433: https://www.nber.org/papers/w17776
- Sears, Lau, Tyler & Allen 1980, *American Political Science Review* 74(3): 670–684: https://econpapers.repec.org/RePEc:cup:apsrev:v:74:y:1980:i:03:p:670-684_16
- "Self-Interest, Symbolic Attitudes, and Support for Public Policy: A Multilevel Analysis", *Political Psychology* (2009): https://works.bepress.com/caroline_heldman/3
- Guriev & Treisman 2019, "Informational Autocrats", *Journal of Economic Perspectives* 33(4): 100–127: https://www.aeaweb.org/doi/10.1257/jep.33.4.100
- Rozenas & Stukal 2019, "How Autocrats Manipulate Economic News": https://www.journals.uchicago.edu/doi/10.1086/703208 ; summarized in https://arxiv.org/pdf/1808.09386
