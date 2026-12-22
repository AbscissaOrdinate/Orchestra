# Proposals P-03-R16 to R24, P-04-R19 to R23, P-06-R8/R9, P-08c-R1, P-09-R7 and P-10-R4: market concentration, subsidies, trade, aid, de facto power and deflation

**Status:** P-03-R16–R21, P-04-R19–R21, P-06-R8/R9, P-08c-R1, P-09-R7 and P-10-R4 approved by Sean 2026-12-22, with two changes he asked for: anger falls on the lower groups (§4), and the persistence rule was checked against history (§3). P-03-R22–R24 and P-04-R22/R23 (deflation, §12) are proposed. Issuer: WS-01 (letter R, continuing after P-03-R15, P-04-R18, P-06-R7, P-09-R6, P-10-R3). Targets: the owners of WS-03, 04, 06, 08c, 09 and 10, at their next revision. POAM #530–#539 (block 530–539).
**Constants:** WS-03 sets every final economic constant and WS-04 every political one, as in #105 and #106. Values here are starting points.
**Origin:** Sean's question (2026-12-16) on how monopoly and oligopoly reach the public, then (2026-12-22) a review of the economic and resource levers for gaps.
**Tags:** [V] verified (repo, prototype run or linked source) · [R] recalled · [D] design choice.

**Sean's direction (2026-12-22):**
- Concentration in Core is one slow index for industry and one for services, plus one national competition dial. No firms.
- Corruption weakens enforcement. Visible monopoly profits cause anger and unrest.
- The oligarchs' weight grows with concentration. Look for other ways institution weights change over time, validate against the modern US and Russia, and fix the archetype assumption where it breaks.
- Close four further gaps: subsidies, the price of resource nationalization, tariff retaliation, civil economic aid.
- Move return-free tax filing to Full.

## 1. Gap review

**Test [D], the same as `P-04-R16-R18` §2.** A gap is Core only if (1) the M8 slice or a `SYS-` acceptance fails without it, or (2) a Core dilemma of a Deep pillar (ConOps §1, §6) is wrong in kind for Atlantica or Donovia **and** nothing stands in for it. Nothing below meets (1). The Core rows rest on (2).

| # | Gap | Stand-in today | Verdict |
|---|---|---|---|
| 1 | Market power outside utilities | P-03-R11's private network markup only; #105 §10 put the rest in Full | **Core: P-03-R16** |
| 2 | Institution weights never move except by reform or regime change (WS-04 §4.1, §4.9) | None | **Core: P-04-R19** |
| 3 | The `subsidies` line has no stated effect (WS-03 §3.5 table: "—") | Ideology only (Economy +●●) | **Core: P-03-R17** |
| 4 | P-03-R12 values a transfer as q_A·P·Δσ·K, so nationalizing extraction at "full" compensation gets the resource rents free | None. A defect in an approved proposal | **Core fix: P-03-R18** |
| 5 | Tariffs: (a) no key is named as paying them; (b) no polity reacts to them (no tariff rule in WS-06) | Import prices raise inflation, but `inflation_loss` falls only on net nominal assets, so wage earners barely feel it | **Core: P-03-R19, P-06-R8** |
| 6 | Civil economic aid. Only arms can be granted (WS-05 `price_factor` 0) | Military aid, bailouts | **Core, thin: P-03-R20, P-06-R9** |
| 7 | Energy transition: hydrocarbon intensity falls 1%/yr whatever a polity researches (WS-08c §4.5), and the Core R&D tranche has no civil power line | Exogenous decline | Full, flagged for the 2020–2060 stretch of M8 |
| 8 | Oil stockpile and embargo premium. `strategic.ron` covers fissile and critical only | World price; WS-08c S5 is Full | Full already (Sean, 2026-12-09) |
| 9 | Banking and asset-price crises | `Crisis` regime; debt and arrears bands | Full already (P-03-R4; finance is Out in ConOps §3) |
| 10 | A cap on bond yields. WS-03 §3.5 describes 1945–75 "capped yields", but no order sets a cap | Dovish policy rate at low CBI | Full |
| 11 | Climate and pollution stock | `externality_loss` flow (P-03-R8) | Full already (P-04-R6) |
| 12 | Commercial space demand: space output = procurement + exports | Civil GNSS spillover (P-03-R13) | Full already (private ventures) |
| 13 | Defense-contractor mergers: two per domain cluster, fixed | Competence draws | Full already (WS-05 annex §F) |
| 14 | Breakup and merger-approval orders; employer wage-setting power | R16's dial; P-03-R10's measured job-loss curve | Full: P-03-R21 |
| 15 | More sectors (essential vs. leisure services, real estate) | §9 | Full: P-03-R21 |

**On the two open proposals.** By the same test everything in P-03-R5–R8 stays Core: each fixes a lever that is free money today. P-03-R9's `Minimum` form matters only after about 2000, so it can land after PT-1. P-03-R13's `public_filing` moves to Full (§8). Workplace protection and the weather service stay Core by Sean's choice.

## 2. P-03-R16 → WS-03 §2.5, §3.1, §3.5: market concentration (Core)

**State.** H_g ∈ [0, 1] for the **competitive** private segments of industry and services (P-03-R11's segments). Network segments keep R11's rule. Agriculture & extraction is excluded, and defense and space stay with WS-05. Two `Tracked` values per high-fidelity polity; macro polities have none.

```
a_eff = a · (1 − K) · min(1, enforcement_rel)            a: SetRegulation { kind: Competition, level }, a ∈ [0, 1]
H*_g  = (1 − a_eff) · (1 − k_O,g · open)                 open: access-weighted import share, falling with tariffs
H_g  += (H*_g − H_g) / (12 · τ_H)                        monthly
μ_g   = μ1 · H_g
```

Start values [D]: τ_H 15 years, k_O 0.5 for industry and 0 for services, μ1 0.10, a = 0.6 for Atlantica. H_g starts at H*_g. Every effect uses the change from the start, so nothing moves on day one (F-26 pattern).

- **Who pays.** The excess markup (μ_g − μ_g,0) on private segment output moves from all keys, by consumption weight, to that segment's capital owners. Deadweight loss is ½·ε·(μ_g² − μ_g,0²). Both are booked in R11's `monopoly_markup`. There is no second mechanism.
- **Investment falls while asset values rise.** P-03-R5's `MPK_net,s` divides gross MPK by (1 + μ_g) relative to the start. The markup profit is added to the return that `q_A` capitalizes. This is the pattern the IMF describes: less incentive to invest, higher shareholder value.
- **Cost of too much enforcement.** Sector TFP × exp(−c_A·max(0, a − a_0)²), c_A = 0.05 [D], the same form as P-03-R8. Without it, a = 1 would dominate.
- **How it rises.** With weak enforcement, concentration builds over decades. Tariffs add to it by removing import competition.
- **Taxes reach it.** Markup profit is capital income, so it enters P-03-R5's main bracket and P-03-R9's base.
- **Planned economies.** State output charges no private markup, so H matters in Donovia only after it privatizes.

**Prototype [V: run].** M2(a) coupled economy, archetype A, 24 runs, seed 3. Enforcement drops from 0.6 to 0.2 in 1980; differences from holding 0.6:

| 2020, vs. hold | μ1 = 0.10 | μ1 = 0.15 | Corporate rate −10 pp, for scale |
|---|---|---|---|
| Markup | +3.7 pp | +5.6 pp | — |
| Bottom-50% disposable income | −6.9% | −10.3% | +0.5% |
| Top-10% disposable income | +5.8% | +8.6% | +6.0% |
| Top-1% wealth share | +2.1 pp | +3.1 pp | +1.3 pp |
| Disposable-income Gini | +2.6 pp | +3.9 pp | +1.1 pp |
| Real GDP | −0.2% | −0.3% | not compared |

The effect is about distribution, not growth. No existing lever does this to the bottom half, which is the case for Core.

**Calibration targets.** Sources disagree on size, so WS-03 picks within the range:
- US average markup 21% above marginal cost in 1980, 61% by 2016, with the median unchanged [V: De Loecker, Eeckhout & Unger]. Treat as the upper bound.
- Advanced economies: markups up about 8% since 2000; under 2% in emerging ones; macro effects "fairly limited" so far [V: IMF 2019].
- Market power lifts the wealth of the richest 10% by 12–21% and cuts the income of the poorest 20% by 14–19%, average of the sample [V: Ennis, Gonzaga & Pike]. That is the full level, not a change; WS-03 checks it with an H = 0 run.
- DOJ antitrust cases raised employment by 5.4% in the affected industries, and raised the labor share [V: Babina et al.].

**Acceptance (new ECO rows).**
- a held at a_0 with K, enforcement and openness unchanged reproduces v0.9 plus R11 within 1e-9.
- H_g, μ_g and the transfer match the formulas within 1e-12; Σ keys' loss = owners' gain + deadweight loss.
- At K = 0.5, a_eff is half its K = 0 value.
- Batch: a 0.6 → 0.2 for 40 years lowers bottom-50% real income and raises the top-1% wealth share, each > 3 SE.

## 3. P-04-R19 → WS-04 §4.1, §4.2, §4.7: de facto institution weights (Core)

**The problem [V].** Clout is Σ W_i·q_fi, and W_i is fixed by the preset. Earlier tests (G-24, G-32) found that inequality moves clout by only +0.002 to +0.007, because richer oligarchs still share the same fixed slice. The candidate fix, `oli_scale`, multiplied the preset weight and stayed off. It also cannot work where the weight is zero: `single_party` and `hegemonic_party` have W_oligarchs = 0, so a Soviet-type state could never grow oligarchs. **That zero is the archetype assumption that needs fixing, and an additive rule fixes it without changing a preset.**

**Rule.** The preset gives the **de jure** weight W_i. Clout and institution effects use the **de facto** weight w_i:

```
w_i   = max(W_i + Δ_i, 0.5·W_i) / Σ_j max(W_j + Δ_j, 0.5·W_j)
Δ_i  += (Δ*_i − Δ_i) / 60          monthly (τ = 5 years);  Δ*_i ≤ 0.15
```

| Institution | Driver Δ*_i, relative to the start | Start k [D] | Real-world pattern |
|---|---|---|---|
| Oligarchs | k·(Q − Q_0)·(1 − λ_C·s̄_C), Q = Σ_g H_g·(1 − σ_g)·Y_g/Y: output in concentrated private hands | 0.25 | US after 1980; Russia in the 1990s |
| Industry | k·(industry + defense + space share of output − start) | 0.10 | Deindustrialization |
| Security | k·(defense + internal security share of GDP − start) | 1.0 | The military-industrial complex |
| Bureaucracy | k·(discretionary civil spending + state-owned share of output − start) | 0.2 | Growth of the administrative state |
| Executive | +0.01 per override or decree, taken from the institution overridden | — | Executive aggrandizement |

- **Not driven in Core:** legislature, judiciary, media, clergy and regions. They move only through normalization and overrides. Secularization and media technology are Full.
- **Party subordination.** (1 − λ_C·s̄_C) is §4.15's existing term. A disciplined ruling party keeps oligarchs weak while it is loyal.
- **What stays de jure:** veto scopes, reform distance D and the constitution.
- **What survives a regime change.** Reforms, negotiated exits and coups keep Δ. A successful **revolution** multiplies the oligarch and industry Δ by 0.25 [D]; it then regrows only if ownership concentrates again.
  - *Kept:* Acemoglu and Robinson's "captured democracy" [V]. After the USSR, well over half of Russia's political elite came from the late-Soviet elite [V: *BJPolS* 1999], and the new property owners often did too [V: White & Kryshtanovskaya 2005]. The class persisted more than the people: only 15% of the 1993 business elite kept their position by 2001 [V: same].
  - *Broken:* China's revolutions leveled the population in the short run, yet the pre-revolution elite's grandchildren earn 16% more today [V: Alesina et al.]. A cut that can regrow fits that better than a permanent zero.
  - *Limit:* the Soviet preset starts with no oligarch weight, so nothing of theirs carries over in 1991. What carries over is the bureaucracy's weight. Oligarchs then appear through privatization and R12's insider capture.
- **Capital flight.** `flight_propensity` (WS-04 §4.10) reads de facto w_oligarchs. Its +0.3 term applies today only during a reform's transition; extend it to the 12 months after a successful coup or revolution. Scale: Russian offshore wealth grew to about 75% of national income by 2015 [V: Novokmet, Piketty & Zucman]. Flight does not remove influence, because oligarch control counts offshore wealth (WS-04 §4.2).
- **How governments evolve.** As w moves, the factions that gained clout find it easier to pass reforms that formalize it (§4.9's ln(ĉ/c) term). No new reform rule is needed.
- **Loop check.** H does not read w, so there is no closed amplifying loop in Core. Lobbying that weakens enforcement is Full (P-04-R15).
- **Display.** `gov.power_shift` (Info) fires when ½Σ|w − W| first passes 0.08, and names the nearest preset by weights ("a presidential republic that works like an oligarchic one").

**Prototype [V: run].** The v0.8 governance prototype from PR #103 with the patch in §10.

*US-like:* `presidential_republic`, 150 runs, seed 21, enforcement loosened in 1980, means over 2006–2020.

| | Hold | Drift only | Drift + anger (§4) |
|---|---|---|---|
| Oligarchs' weight | 0.050 | 0.100 | 0.100 |
| Clout of owner factions (Landowners, Industrialists, Financiers) | 38.7% | 42.8% | 42.3% |
| Unrest R | 0.0175 | 0.0176 | 0.0185 (change SE 0.0002) |
| Elections lost per run, 1981–2020, vs. hold | — | −0.01 (SE 0.02) | +0.23 (SE 0.04) |

*Russia-like:* arithmetic on a scripted path (state ownership 0.80 → 0.35 over 1992–97, 0.55 by 2010; weak competition enforcement; regime `single_party` → `semi_presidential` 1991 → `hegemonic_party` 2003), not a full simulation.

| Oligarchs' weight | 1990 | 1997 | 2002 | 2010 | 2020 |
|---|---|---|---|---|---|
| With party subordination | 0 | 0.080 | 0.110 | 0.033 | 0.019 |
| Without it | 0 | 0.080 | 0.110 | 0.061 | 0.048 |

Ownership alone does not bring the oligarchs back down after 2003. Party subordination does, which matches the usual account that they kept their assets but lost their politics [R].

**Does it force a recalibration? No.** All 11 high-fidelity presets, 60 runs × 105 years, seed 1. Stress = every driver at once (oligarchs +0.10, security +0.05, bureaucracy and executive +0.03, industry −0.03, ramped over 30 years):

| Preset | Coups/yr, base → stress | Median spell, base → stress |
|---|---|---|
| `personalist` | 1.71% → 2.83% | 78 → 51 years |
| `military_junta` | 17.3% → 16.6% | 10 → 9 years |
| `oligarchic_republic` | 1.14% → 1.16% | 97 → 97 years |
| `single_party` | 0.79% → 0.74% | no median within 105 years |
| the other seven | changes ≤ 0.03 pp | no median within 105 years |

- `personalist` moves most and stays in its bands (1–5%/yr, 25–120 years).
- **Already out of band before this change:** `military_junta` coups (17.3% vs. 4–12%) and `single_party` revolutions (0.98% vs. 0.1–0.5%). That is a v0.8 prototype issue for the pending retune (#112), not something drift causes.

**Validation tests (P-10-R4).** Pass on ordering, not magnitude [D]:

| Test | Setup | Pass |
|---|---|---|
| VT-1 US | Atlantica preset, enforcement and top rates loosened from 1980 | w_oligarchs higher in 2016 than in 1980; owner-faction clout up > 3 SE |
| VT-2 Russia | `single_party`, reform to `semi_presidential` with fast sales at high K, then `hegemonic_party` and partial renationalization | w_oligarchs ≈ 0 before the sales, peaks within 12 years, then falls by at least half |
| VT-3 control | Same as VT-1 with enforcement held | w_oligarchs within ±0.01 of its start |

External check: V-Dem's `v2pepwrses` (power distributed by socioeconomic position), 1955–2020, compared by sign and rank. V-Dem reports a move toward less equal access to power by socioeconomic position in the United States [V: V-Dem 2018]. The series themselves still have to be pulled (#533).

**Acceptance (new GOV rows).**
- All k = 0 reproduces v0.8 plus accepted proposals exactly; Σ w_i = 1 within 1e-12.
- W_oligarchs = 0 with Q rising gives w_oligarchs > 0.
- Veto scopes and D are unchanged by Δ. After a reform or coup, W is the target's and Δ is continuous; after a revolution the oligarch and industry Δ are 0.25 of their value before it.
- `flight_propensity` gains 0.3 for exactly 12 months after a successful coup or revolution.
- λ_C = 0.8 with s̄_C = 0.8 scales the oligarch driver by 0.36.
- GOV-057 bands hold for every preset that passes them at Δ = 0, with Δ at the stress values.

## 4. P-04-R20 → WS-04 §4.4: visible profits (Core)

U_f gains a labeled `profiteering` term for the factions that pay the most relative to their income:

profit_f = −k_P·ω_f·α_med·max(0, excess markup profit / GDP)/0.01, k_P = 0.01 [D]

- **Who (Sean, 2026-12-22).** ω_f is a content field: 1 for Urban Masses, Rural Masses, Dependents and Organized Labor, 0 for everyone else. Industrialists and Financiers gain from the markup and never carry it.
- It reuses P-04-R11's shape: a free press makes it visible, censorship hides it. Unlike R11, it also applies inside the coalition, because these profits go to owners, not to the coalition.
- Unrest follows through A_f with no new channel.
- **Effect [V: run]**, at 2.5% of GDP and with weight drift on:

| Who is angry | Approval, those factions | Unrest R (hold: 0.0175) | Elections lost per run |
|---|---|---|---|
| The four lower groups (adopted) | about −0.07 | 0.0185 | +0.23 |
| Every faction that loses | about −0.05 to −0.09 | 0.0246 | +0.39 |

- **Aiming it lower makes it milder.** Unrest rises 6% instead of 40%, and the cost shows up mainly in elections. If WS-04 wants more unrest, raise k_P rather than widen the list.
- **Relation to OQ-G14.** Approval there ignores the level of inequality (option (a), Sean 2026-12-01). This term is a narrow exception for monopoly profits, not for inequality in general.

**Acceptance:** zero at start, under a censored press, for ω_f = 0, or when markup is below its start value; formula within 1e-12; appears in the approval breakdown.

## 5. P-03-R17 → WS-03 §3.5, §3.6: subsidies (Core)

**Yes, the state can direct them, and the kind matters.** The `subsidies` line becomes entries `{ sector, kind, amount }` for agriculture & extraction, industry and services. Defense and space use WS-05 procurement.

| Kind | Example | Effect |
|---|---|---|
| `Production` | Corn | Raises the sector's net return, so labor and new capital move there (§3.1 reallocation). A share 1 − H_g reaches buyers as lower prices, by consumption weight; H_g stays with owners |
| `Investment` | Chips, factories | A share 1 − H_g is extra sector investment; H_g is a windfall to owners. No TFP effect |

- **How firms respond.** There are no firm agents. Capital-owning households respond through the net return, and concentration decides how much of the money changes behavior. The evidence supports that link: a UK investment-subsidy program raised jobs and investment but not TFP, and only at small firms [V: Criscuolo et al.].
- **Agriculture has no H.** Use a content constant H_ag = 0.3 [D] for the owners' share.
- **NEA-type arts funding is not a subsidy in this sense.** It is a small public good with no measurable output channel, so it belongs with culture and parks as a `pub_f` content row (Full, P-03-R14).
- **Against `PublicInvestment`.** That order buys capital the state owns, so it should raise σ of the sector. Subsidies leave ownership private. WS-03 should state this in §2.5.
- The leak (`c_leak`·K) applies as to any discretionary line. Effects are measured from the start level.

**Acceptance:** at start levels nothing changes; paid amount = additional investment (or buyers' gain) + owners' gain + leak within 1e-9; at H_g = 1 an investment subsidy adds no capital.

## 6. P-03-R18 → WS-03 (amends P-03-R12), P-08c-R1 → WS-08c: resource value in ownership transfers (Core fix)

For agriculture & extraction, R12's value becomes

V = q_A·P·|Δσ|·K + |Δσ|·V_res^full

V_res^full is WS-08c's annuity value of the polity's deposits **without** the (1 − σ) factor; WS-08c publishes it beside `V_res` (P-08c-R1). Compensation c, the sale discount and the expropriation premium then apply to the whole V, as R12 already says.

Without this, a player nationalizes the oil sector at "full" compensation, pays only for machinery, and collects the rents through the SOE take. Selling a state oil company would raise too little for the same reason.

**Acceptance:** with no deposits R12 is unchanged; at c = 1 the wealth lost by owners equals the compensation paid within 1e-9, `V_res` included.

## 7. Trade: P-03-R19 → WS-03, P-06-R8 → WS-06 (Core)

**Tariffs do fall on consumers in reality, and the spec does not yet guarantee it.** Studies of the 2018 US tariffs found complete pass-through to import prices, with the full incidence on domestic consumers and importers [V: Amiti, Redding & Weinstein].

**P-03-R19, incidence:**
- Tariff revenue is charged to all keys by consumption weight as a `tariff` part of `eff_tax_rate`. Pass-through is 1. This gives ECO-045 a rule for the tariff column.
- Protected producers gain through R16: lower openness raises H in industry, so prices and profits rise over years.
- The import-price term in §3.4 stays (the one-off inflation).

**P-06-R8, retaliation.** Each January a high-fidelity AI j compares i's average tariff on j with its level 12 months earlier. If it rose by more than 2 pp, j raises its tariff on i by 0.8 × the rise in its next budget [D] and takes a relations impulse of −0.02 per 5 pp. It reverses when i does.
- Clients (`Patronage`, `Suzerainty`) and partners with affinity ≥ 0.8 respond at half strength [D].
- Macro polities have no tariff schedule. They respond through one scalar that lowers demand for i's exports.
- Anchor: in 2018 partners raised tariffs on targeted US exports from 7.3% to 20.4% [V: Fajgelbaum et al.].

**Acceptance:** Σ keys' tariff cost = revenue within 1e-9; a 10 pp tariff draws 8 pp back from an ordinary partner and 4 pp from a client; a rise under 2 pp draws nothing; removal ends it the next year.

## 8. Civil aid, map rows, screens and the row that moves out

**P-03-R20 → WS-03, P-06-R9 → WS-06: economic aid (Core, thin).** Order `EconomicAid { recipient, share_gdp, months }`, paid from a new discretionary line `foreign_aid`.
- **Booking** reuses the `Reparations` transfer (§3.6): donor FX out, recipient FX and revenue in.
- **Recipient.** Aid raises investment, less the leak c_leak·K, which goes to rents. WS-03 fits the size to about +0.35 pp of growth per 1% of GNI in aid, measured in low-income countries [V: Galiani et al.].
- **Relations.** The same memory impulse as grant arms (+0.05 per 0.1% of the recipient's GDP, cap +0.3, WS-06 §4.1.2), under one shared cap so the two do not stack.
- **AI.** It uses the military-aid rule (Influence-weighted, to clients and threatened friends) with a budget cap.
- **Full:** loans, conditions and tied aid.

**P-04-R21 → WS-04 §6.3, §6.4: map rows (Core).**

| Instrument | Channel | Axis |
|---|---|---|
| Competition policy a | incidence | Economy +● |
| Subsidies, per sector and kind (replaces the single row) | incidence | Economy +●● |
| `foreign_aid` line | none | Military −●, Economy +● |
| Tariffs (unchanged row) | incidence, now carried by `eff_tax_rate` | Economy +●● |

Competition policy passes the `law` veto scope like other `SetRegulation` kinds. `profiteering` and `tariff` join the material and exposure breakdowns.

**P-09-R7 → WS-09 (Core).** The competition dial goes in P-09-R4's Product group, with H and the markup beside it. The Government desk shows de jure and de facto weights side by side. The budget screen edits subsidies by sector and kind, and shows who pays a tariff.

**Moved to Full: `public_filing` (part of P-03-R13).** The `compliance` effect kind, κ_cc and `compliance_cost` go with it, because nothing else uses them. Its interest is the lobbying fight, which is Full (P-04-R15). P-04-R14 and P-09-R5 drop the matching rows. Meteorology, navigation and childcare stay Core.

## 9. P-03-R21 → WS-03 annex (Full), and the sector and household questions

**Sectors: keep five.** Merging loses something each time: agriculture & extraction carries resource rents, and defense and space carry WS-05 capacity. Splitting adds capital stocks, keys (240 today) and a recalibration of M2(a).
- **Essential vs. leisure services (Full).** What matters for politics is that essentials weigh more on the poor. Charging markups by consumption already does part of that, since the bottom bins spend about 90% of income and the top 30%.
- **Real estate (Full).** Housing wealth, house prices and mortgages already exist as portfolio items. A rent and housing-supply model belongs with ECO-148.

**Household count: do not scale it with population.** The 32,768 panel households are a statistical sample with weights that sum to the population. Accuracy depends on the sample, not on how many people it stands for: 32,768 already meets the error budget (F-4). Scaling it would cost time and change nothing. Average household *size* (people per household) falling over time is a real effect, but it touches only per-household displays: Full.

**Also Full:** breakup and merger-approval orders; employer wage-setting power; a civil-energy link from fielded power technology to hydrocarbon intensity ι_i; a bond-yield cap; oligarch pressure on enforcement (with P-04-R15).

## 10. Cost, order and method

**Cost.** Eight Core mechanics for one row moved out, so this is a net scope increase and R-4 applies. If it has to shrink, cut in this order: civil aid, then tariff retaliation. Neither can be seen in PT-1.

**Order.**
- **M5-lite (before PT-1):** P-03-R16, R17, R18 and P-04-R19–R21, with #470, #480 and #510 in one owner revision each.
- **With the AI and macro paths (M5 rest, M6):** P-03-R19, R20 and P-06-R8, R9.

**Limits of the runs.**
- The economy and governance results come from separate runs. In US-like runs the concentration path was scripted into governance, not fed back. The revolution cut and post-coup flight term (§3) were not run.
- Industry, security, bureaucracy and executive drivers were tested only as imposed shifts, not from their formulas.
- The owner share uses three factions; competition's TFP cost and openness term were not run.

```python
# economy (M2(a), distribution.evaluate): T = excess markup profit, by equity; paid by consumption weight
cap += T * eq / (wt @ eq);  yd -= (T + dwl) * cons / (wt @ cons);  invest_mod = -0.5 * mpk_gross * dmu / (1 + mu)
# governance (gov.power): de facto weights
W = np.maximum(W + delta, 0.5 * W);  W = W / W.sum(1, keepdims=True)
# governance (gov.terms): visible profits, the four lower groups
expo -= 0.01 * alpha_media * (profit_share / 0.01) * lower_four
```

## 11. Decisions (#537)

Approved by Sean 2026-12-22:
1. **OQ-G14 exception** (§4): approval may respond to monopoly profits, though not to inequality in general.
2. **Δ survives reforms and coups** (§3). The revolution cut and the post-coup flight term answer his follow-up; merging confirms them.
3. **Anger also applies inside the coalition** (§4), for the four lower groups only.
4. **Aid and arms grants share one relations cap** (§8).

## 12. Deflation and stagflation: P-04-R22/R23, P-03-R22 to R24

From a separate research chat (Sean, 2026-12-22). Everything here was rerun for this proposal unless marked. No spec or code is changed by this PR.

### 12.1 The sign bug: P-04-R22 (governance adapter), P-03-R22 (economy prototype)

WS-03 §2.4 defines `inflation_loss` = π·(bonds − mortgages)/income with no floor. Two places floor π at 0, so deflation never hurts debtors or helps creditors [V: main, and PR #103's and PT-0.1's branches]:
- **P-04-R22:** `prototypes/governance/econ_m2a.py`, `pi = np.maximum(…, 0.0)` and the matching docstring line.
- **P-03-R22:** `prototypes/economy/distribution.py`, `econ_outcomes`, `max(float(st["pi_true"][r]), 0.0)`.

The specs are right; only the prototypes change. Remove both floors and add a negative-π case to GOV-037: at π = −2%, a net debtor key loses and a net creditor key gains by the formula within 1e-12.

**Effect of the fix [V: run], coupled `presidential_republic`, 24 runs × 50 years, seed 11:**

| | Archetype A | Archetype C |
|---|---|---|
| Mean absolute approval change in deflation months | 0.04 | 0.06 |
| Largest average gain by faction | Landowners +0.11, Industrialists +0.08 | under 0.01 |
| Mean unrest, elections lost | unchanged | unchanged |

- **Loss cap.** `m2a_loss_cap` (0.9 of income) works with negative π: debtors' losses stay under it. It is one-sided, so creditors' gains have no cap (up to 0.39 of income in A). That is acceptable at the deflation rates seen, once §12.2 is fixed.
- **Rerun after the fix:** the coupled S2 and S5 batches and G-33. The numbers in §2 and §3 do not use this path.

**P-04-R23 (question):** sound money is −κ_π·max(0, π − π̄), so Financiers do not react to deflation. **Recommendation: keep it.** They are net creditors, so after R22 their gain already arrives through `inflation_loss`; a second term would count it twice. WS-04 confirms and says so in §4.4.

### 12.2 P-03-R23: too much deflation where the central bank is weak (Core calibration)

Share of years with mean true π < 0, no player orders [V: rerun]:

| Run | This rerun | Research chat |
|---|---|---|
| A, 200 runs × 105 years, seed 0 | 6.9% | 6.9% |
| B, same | 12.3% | 12.3% |
| C with the panel, same | 39.0% | 39% |
| PT-0.1 (`1e35c5a`) S-A and S-C, seeds 0–19 | 8.6% | 8.8% |
| PT-0.1 S-B, seeds 0–19 | 2.5% | 2.0% |

In C, 164 of 200 runs have a deflation spell of 10+ years and 53 have 30+ (the chat reported 144 and 40; its definition was not given). 63% of C's deflation months sit at the zero rate floor.

**The rate floor is a symptom, not the main cause [V: runs, C without the panel unless noted].**

| Change | Deflation years |
|---|---|
| None | 39.0% |
| Rate floor lowered to −10% | 35.4% |
| Government eases when π is below target | 37.4% |
| CBI 0.3 → 0.8 | 10.5% |
| *Archetype A* with CBI 0.8 → 0.3 | 6.9% → 29.4% |
| Expectations memory π̄ not allowed below 0 | 18.0% |
| Negative π halved (a stand-in for wage rigidity) | 18.6% |
| Both of the last two | 15.4% |

With a weak central bank, expectations are mostly last year's inflation (§3.4: A = CBI·C_m ≈ 0.2), and the default government rate tracks π, so nothing pulls inflation back. It wanders both ways: C also spends 8.5% of years above 10%.

- **First fix to try:** floor the expectations memory π̄ at 0 [D]. It halves C's deflation and leaves hyperinflation alone (S06 still reaches it in 100% of runs, median 1.25 years). It is not enough alone, so WS-03 combines it with a stronger pull toward target at low CBI.
- **New §6.1 limits [D], every archetype:** deflation in ≤ 10% of years; a spell of 5+ years in ≤ 10% of runs; 10+ years in ≤ 1%. A passes today (6.9%, 3%, 0%). B fails (12.3%, 30%, 1.5%) and C fails.
- **Anchor:** across 38 economies in 1870–2013, countries were in deflation about 18% of years, mostly before World War II. Only four *persistent* deflations came after it: Japan twice, China and Hong Kong [V: Borio et al.]. Their test is a price level below its peak for 5 years, close to but not the same as a spell.

### 12.3 P-03-R24: a deflation band and a stagflation test (Core, thin)

- **Band `eco.deflation`** (Warning): enter at 12-month π < −0.5%, exit at > 0.5% [D]. Same rules as §3.8: no equation changes.
- **Downward wage rigidity:** not in Core yet. Retest after R23; the stand-in above suggests it matters.

**Stagflation is not missing, but it is untested.** Inflation and output come from different equations, so they can move in opposite directions.
- **It works when pushed [V: run].** Archetype A, all other shocks off, a cost push of 1 pp a month for two years (decaying as in §3.4): inflation +5 to +6 pp, output −2.1% after two years and −3.1% after three, unemployment +0.9 pp.
- **It almost never happens by itself.** In 200 runs of A, no year has inflation above 6% with falling output. In C, 38% of runs have at least one.
- **Why:** the economy-alone batch leaves out commodity prices. The 1973-style path is WS-08c's outages and import prices (WS-08c §4.7, §4.14), which no prototype has coupled yet.
- **Test S24, in M2(d) with WS-08c live:** a 1973-size oil shock on an importing archetype A gives 12-month π ≥ 6% and negative real growth within the same 24 months in ≥ 50% of 200 runs, and in < 5% without the shock [D].
- No separate stagflation band: `eco.inflation_high` and `eco.negative_growth` already fire together.

## 13. Sources

- De Loecker, Eeckhout & Unger 2020, *QJE* 135(2): https://bse.eu/node/8940
- IMF, *World Economic Outlook*, April 2019, ch. 2: https://www.imf.org/en/blogs/articles/2019/04/03/blog-weo-ch2-how-to-keep-corporate-power-in-check
- Ennis, Gonzaga & Pike 2019, *Oxford Review of Economic Policy* 35(3): https://papers.ssrn.com/author=3565832
- Babina, Barkai, Jeffers, Karger & Volkova 2023, NBER w31597: https://www.nber.org/papers/w31597
- Acemoglu & Robinson 2008, *AER* 98(1): https://www.aeaweb.org/articles.php?doi=10.1257/aer.98.1.267
- V-Dem Annual Democracy Report 2018: https://www.v-dem.net/documents/17/dr_2018.pdf
- Guriev & Rachinsky 2005, *JEP* 19(1), background for VT-2 (a small group controlled a substantial share of Russia's economy): https://www.aeaweb.org/articles?id=10.1257/0895330053147994
- Criscuolo, Martin, Overman & Van Reenen 2019, *AER* 109(1): https://www.aeaweb.org/doi/10.1257/aer.20160034
- Amiti, Redding & Weinstein 2019, *JEP* 33(4): https://www.aeaweb.org/doi/10.1257/jep.33.4.187
- Fajgelbaum, Goldberg, Kennedy & Khandelwal 2020, *QJE* 135(1): https://www.nber.org/papers/w25638
- Galiani, Knack, Xu & Zou 2017, *Journal of Economic Growth* 22(1): https://www.nber.org/papers/w22164
- "New Top Elites for Old in Russian Politics", *British Journal of Political Science* (1999): https://doi.org/10.1017/s0007123499000149
- White & Kryshtanovskaya 2005, *Communist and Post-Communist Studies* 38(3): https://eprints.gla.ac.uk/25798
- Alesina, Seror, Yang, You & Zeng 2020, NBER w27053: https://www.nber.org/papers/w27053
- Novokmet, Piketty & Zucman 2018, *Journal of Economic Inequality* 16: https://cepr.org/article/inequality-and-property-russia-1905-2016
- Borio, Erdem, Filardo & Hofmann 2015, *BIS Quarterly Review*, March: https://www.bis.org/publ/qtrpdf/r_qt1503e.htm ; summary https://cepr.org/voxeu/columns/should-we-be-spooked-deflation-look-historical-record
