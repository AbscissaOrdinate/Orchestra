# Proposals P-04-R2 to P-04-R11 → WS-04: factions, opposition blocs, institutions, climate-driven Overton drift, media exposure

**Status:** proposed (2026-12-05). Issuer WS-01 (letter R, continuing after P-04-R1). Target: WS-04 owner, applied on PR #85 (branch `ws04/v0.7`, becoming v0.8) or the next revision. Prompt: `prompts/response/WS-04-factions.md`. POAM #290, #291.
**Tags:** [V] verified (repo run or linked source), [R] recalled, [D] design choice. Every constant is a placeholder tuned in M2(c).

**Sean's decisions (2026-12-04, 2026-12-05), binding:** R7 option (c); the partial OQ-G14 (b) (10-year gap for drift only); R11 added.
- Factions stay economic interest blocs. Close the coverage gaps with three blocs: transfer recipients, urban masses, financiers.
- Factions and institutions get self-interest and basic agency, driven by coalition and opposition size and cohesion. Oppositions may form several blocs, by cohesion.
- Salience on multiple axes. Ideals drift toward an Overton window, and the drift reacts to the economy: hard times push away from the window, good times pull toward it. Prototypes should reproduce historical patterns (the Great Depression, 2016).
- Out of scope: per-setting and per-era faction content, the Economy axis split. Environment and Sovereignty axes are Full. OQ-G13 stays closed until after the MVP. Auto-labels may be MVP.
- Institutional independence may run through the State Apparatus faction, at WS-04's discretion. Inquisitorial judiciaries should be at least partly civil service.

| ID | Tier | Summary |
|---|---|---|
| R2 | Core | Three new blocs: Dependents, Urban Masses, Financiers (with a sound-money term) |
| R3 | Core | Salience on 2–8 axes; Overton window with drift driven by an economic climate index |
| R4 | Core | Faction agency: cohesion, departure, mobilization, campaign, demands, responsiveness |
| R5 | Full (MVP-eligible) | Auto-labels for factions, coalition and blocs |
| R6 | Full | Environment and Sovereignty axes |
| R7 | Core | Institutional autonomy α_i and corporate interest (checks and balances) |
| R8 | Core | Career judiciary share ι (inquisitorial vs. adversarial) |
| R9 | Core | Opposition blocs, negative majorities, no-confidence and floor-crossing |
| R10 | Core (batches) | Calibration scenarios S12–S16 against historical patterns |
| R11 | Core | Media exposure: a free press makes corruption rents cost legitimacy, opposition approval and corruption capacity |

## 1. P-04-R2: three new blocs (Core)

**Problem [V].** Running the prototype's own selectors (`prototypes/governance/presets.py`) on its population stub (`stubs.pop_shares`) leaves 33.5% of people in no faction in 1955, rising to 42.2% by 2060. These are stub numbers, not final content. Unrepresented people cast no votes and add nothing to unrest, and finance-sector capital is missing from the oligarch basis.

**Change [D].** 12 → 15 default factions. Selectors use the §4.2 key language (sectors: 0 agriculture and extraction, 1 industry, 2 services, 3 defense, 4 space).

| Faction | Members | Salient axes (ideal, relative salience s) | μ_f |
|---|---|---|---|
| Dependents | Transfer role, all bins: the unemployed on benefits, veterans, retirees. Drop the Traditionalists' 0.4 Transfer term | Welfare +0.8 (3), Economy +0.3 (1), Government +0.2 (1) | 0.4 |
| Urban Masses | Wage, services, bins ≤ 11 (1.0); Wage, industry/defense, bins ≤ 4 (0.5); Capital, services, bins ≤ 8 (0.5) | Economy +0.5 (3), Welfare +0.6 (2), Government +0.3 (1), Oppression −0.3 (1) | 1.1 |
| Financiers | Capital, services, bins ≥ 14 | Economy −0.6 (3), Welfare −0.4 (2), Government +0.4 (2) | 0.4 |

**Financiers' sound-money term [D].** snd_f = −κ_y·Δ₁₂(spread)/100 bp − κ_π·max(0, π − π̄), with κ_y = 0.02 and κ_π = 0.5. Both inputs are WS-03 stress indicators WS-04 already reads (§3.2). Financiers' material term is scaled by `mat_scale` = 0.5 (content field, default 1): they weigh stability over growth. Their `invest_sentiment` and `flight_propensity` (§4.10) also read snd_f.

**Result [V, same stub].** The unrepresented share falls to 9.1% in 1955, 7.4% in 2005 and 5.8% in 2060.
- Dependents hold 20% of the population throughout (the stub's Transfer share).
- Urban Masses grow from 8% to 19%; Financiers from 4% to 7%.
- Traditionalists fall from 22% to between 10% and 15%.
- Service-sector capital in bins ≥ 18 is fully inside the oligarch basis.
- Remaining holes: skilled industry wage earners in bins > 15 (2.5%; widen Organized Labor to bin 19) and service capital in bins 9–13 (0.9%).

**Tests.** New Core row: the unrepresented share is ≤ 15% at every tick of the 1955–2060 stub run. GOV-011 still conserves headcount.

## 2. P-04-R3: multi-axis salience and Overton drift (Core)

**Salience.** GOV-016 now allows 2–8 axes per faction (previously 2–3), each with a relative salience s_fa. The ideology term becomes a salience-weighted mean:

ide_f = −Ω_f·Σ_a s_fa·((p_a − i_fa)² − r²) / Σ_a s_fa

- For existing factions, Ω_f = 0.03 × their v0.6 axis count and s_fa = 1, so they reproduce v0.6 exactly (regression test).
- New default Ω = 0.09.
- Proposed axes are in §10.

**Window.** Per polity and axis, the window center o_a is an EMA of the polity's own p_a (τ_O = 240 months) and its half-width is w. **Hard times widen it:** w = w₀·(1 + max(0, −g_pol)), with w₀ = 0.35.

**Economic climate (amended per Sean).** Each faction has a climate g_f ∈ [−1, 1]:

g_f = tanh( k₁·Ē₁₂[mat_f] + k₂·(ln Y_f − ln Ē₁₂₀[Y_f]) − k₃·Z )

- Y_f is the faction's core-weighted real disposable income.
- The second term is the gap from a 10-year expectation, which captures slow stagnation (2016).
- Z is a crisis-persistence stock. It rises by 1/12 per month while any of `eco.fiscal_crisis`, `eco.debt_critical`, `eco.hyperinflation` or `eco.shortages` is active (WS-03 §3.8) and decays with τ = 24 months.
- Placeholders: k₁ = 2, k₂ = 3, k₃ = 0.5.
- The polity climate is g_pol = Σ_f h_f·g_f (population-weighted: "most people").

**Drift.** Each month, on salient axes:
- **Pull:** toward the window at δ_O·(1 + g_f)/2·s_fa/max s, with δ_O = 0.001. Good times converge faster.
- **Push:** away from the window center at δ_P·max(0, −g_f)·(1 + 0.5·1[f ∉ C])·D_cap·s_fa/max s, with δ_P = 0.003. The direction is sign(i_fa − o_a), or sign(default − o_a) when |i − o| < 0.05.
- **Democratic capital:** D_cap = 1 − 0.5·(1 − e^(−age/360)) for elected regimes and 1 otherwise. Older democracies radicalize less (de Bromhead et al., below).
- The existing opposition-only drift (G-5) stays, and so does the ±0.5 cap around the content default (G-11), which becomes a parameter `drift_cap`. S14 decides whether it must widen.

**OQ-G14 decision for Sean.** Using the 10-year gap here partly adopts option (b), but only for drift. Approval stays (a): inequality bites through crises. The 2016 scenario (S15) fails without it, which is the test that the term is needed. Default if unanswered: adopt it for drift only.

**Tests.**
- Climate and drift fixtures within 1e-12.
- At g ≡ +1 every ideal converges to within w of o_a. At g ≡ −1, ideals spread monotonically until the cap.
- No run drifts to ±1 (the v0.4 failure).

## 3. P-04-R4: faction agency (Core; deterministic, no new RNG purpose)

Group statistics are computed per **bloc** (R9): the coalition C is one bloc, and the opposition splits into several.
- Size σ_B = Σ_{f∈B} c⁻_f.
- Cohesion Q_B = (1 − Δ_B)·(1 − 0.5·sd_B(A)), where Δ_B is the clout-weighted mean salience-weighted ideal distance to the bloc centroid, normalized like D_ideo, and sd_B(A) is the clout-weighted standard deviation of approval.
- A member is pivotal if σ_C − c⁻_f < θ.

Behaviors:
1. **Departure.** A member leaves when Λ_f < −0.3 − 0.2·(Q_C − 0.5) for 3 ticks: cohesive coalitions hold. A leaving faction joins its nearest bloc (R9).
2. **Mobilization.** M = 0.5 + Q_j* multiplies the opposition term of R*, `labor_militancy` and revolution success. Here j* is the aggrieved bloc (mean A < 0) with the largest σ_j·Q_j. Mean M is recalibrated to 1 over the S1 batch.
3. **Campaign.** In elections, π_f gains ±0.5·(Q_own bloc − Q_C) in the logit: the more cohesive side turns out more reliably.
4. **Demands.** Each faction with Λ_f < −0.1 posts one agenda item: the salient axis or budget line (via `line_interest`) with the largest salience-weighted gap. Coalition members add a rent claim ∝ κ^C_f·(1 + 1[pivotal]). Each opposition bloc posts its clout-weighted top demand. The agenda (clout × unhappiness, top 3 per side) is published in `GovSummary`.
5. **Responsiveness.** `gov::ai_orders` and the Advisor allocate rents by claim and, at most once per election cycle, move one law toward the top coalition demand when the gate and PC allow. The player keeps full control.

**Self-interest without double counting.** Rent exclusion is already priced through prv, and clout loss through grievance and the reform term ĉ_f. No separate power term.

**Notifications.**
- `gov.demand` (Info).
- `gov.coalition_fragile` (Warning): Q_C < 0.35, or a pivotal member has Λ < 0.
- `gov.opposition_mobilized` (Warning): M > 1.2 and σ_j* > θ/2.
- `gov.no_confidence`, `gov.floor_crossing` (R9).
- `gov.institution_resists` (R7).

## 4. P-04-R5: auto-labels (Full, MVP-eligible)

A pure display function. It takes the nearest prototype in the 8-axis space (content `labels.ron`, 8–10 labels such as Conservative, Social-democratic, Developmental, Technocratic, Militarist, Populist) to the clout-weighted mean ideal of C and of each bloc, and adds a size word: minimal winning, grand, minority, negative majority. It writes nothing back to the simulation. Promote to Core if Sean wants it in the MVP.

## 5. P-04-R6: Environment and Sovereignty axes (Full)

Add both to `axes.ron` as Full content (the axis count is already content, GOV-020). Each needs instrument rows and channels (GOV-021) once an environment model (WS-03/08) and sovereignty instruments (WS-06) exist. Core stays at eight axes.

## 6. P-04-R7: institutional autonomy and corporate interest (Core)

**Why this mechanism.** Today an institution is only a mixture of faction shares, so "independent" means captured by whoever staffed it. Checks and balances need the institution to defend its own power ("ambition must be made to counteract ambition", Federalist 51 [R]), and independence needs a share of its decisions to be insulated from factions.

**Alternatives considered:**
- (a) **Route independence through the State Apparatus faction.** No new state, but an "independent" court would vote the State Apparatus' ideals (Government −0.5, Oppression +0.6): nomenklatura, not rule of law. Use the State Apparatus for **staffing** (R8), not for the decision rule.
- (b) **A non-faction controller** that removes control share. This breaks Σ_f c_f = 1.
- (c) **Recommended: autonomy α_i weights an institutional corporate stake in its decisions, and removes the autonomous share from the clout pool.** Factions keep 100% of control, so Σ_f c_f = 1 holds.

**Autonomy α_i [D], read each tick from laws and parameters:**

| Institution | α_i |
|---|---|
| Judiciary | judicial independence: independent 0.7 / captured 0.1 |
| Bureaucracy | 0.6·(1 − K) (merit civil service, eroded by patronage) |
| Security | civil-military relations: civilian control 0.2 / autonomous 0.5 / praetorian 0.8 |
| Media | press: free 0.5 / restricted 0.2 / censored 0 |
| Legislature | 0.3·φ_eff (institutional ambition; φ_eff = φ if `Elected`, else 0: an appointed or rubber-stamp chamber defends nothing) |
| Regions | 0.3·φ_eff + 0.3·(1 − φ_eff)·max(0, 0.5 − L)/0.5 (see §6a) |
| Clergy | 0.3 |
| Executive, industry, oligarchs | 0 |

`cbi` stays as it is (WS-03 contract unchanged); the central bank is not one of the nine institutions.

**Party-state subordination.** Under a preset with `party_discipline` λ_C > 0, a loyal disciplined party subordinates the state's corporate interests: α_i,eff = α_i·(1 − λ_C·s̄_C), where s̄_C is the coalition's clout-weighted support. This applies to every institution except the executive. While the party is loyal, the apparatus follows the leadership. As loyalty falls, the institutions reassert their corporate interest and block reforms that cut them: Slater and Wong's "embittered autocrats" (already cited in §4.9) and the party apparatus resisting Gorbachev [R]. This keeps the G-16 Taiwan result, where strength plus discipline lets staged reform pass.

| Typical α_eff at start [D] | `single_party` | `hegemonic_party` | `parliamentary_republic` |
|---|---|---|---|
| Judiciary (captured / independent) | 0.1 → ≈ 0.04 | 0.1 → ≈ 0.04 | 0.7 |
| Bureaucracy (K 0.05) | 0.57 → ≈ 0.2 | 0.57 → ≈ 0.2 | 0.57 |
| Security (civilian control) | 0.2 → ≈ 0.07 | 0.2 → ≈ 0.07 | 0.2 |
| Media (censored / restricted / free) | 0 | 0.2 → ≈ 0.07 | 0.5 |
| Legislature | 0 (appointed) | 0.09 (φ 0.3) → ≈ 0.03 | 0.3 |

(Arrows assume λ_C = 0.8 and s̄_C ≈ 0.8.) Party-states keep almost the whole clout pool, so their v0.7 calibration barely moves. A loyalty crisis raises α and turns the apparatus into a veto player. `military_junta` (praetorian security α 0.8, no discipline) defends its 0.45 weight against player-proposed civilianization. Extrication is a hazard, not a gated reform, so it is unaffected, which is the "exit guarantees" reading [R].

**Corporate stake** of a change: ΔV_i = κ_W·ln(W_i′/W_i) + κ_A·(α_i′ − α_i) + κ_B·ln(B_i′/B_i) + ν_i.
- B_i is the institution's own budget line: administration and enforcement for the bureaucracy and judiciary; defense plus internal security for security.
- ν_i is a norm term. For the judiciary, ν = −0.05 if the change breaches the ethics box or lowers φ, the franchise or judicial independence (rule of law). It is 0 elsewhere.
- κ_W = 0.05, κ_A = 0.05, κ_B = 0.02.

**Veto (amends §4.7):** m_i = (1 − α_i)·Σ_f q_fi·(ΔU_f + λ_i·1[f∈C]·Λ_f·u_s) + α_i·ΔV_i + τ_i. Approve iff m_i ≥ 0. `gate_preview` (GOV-100) reports m_i as before.

**Clout (amends §4.2):** for clout only, W̃_i = W_i·(1 − α_i)/Σ_j W_j·(1 − α_j). Vetoes and effects still use W_i. An independent court is a check, not spoils.

**Institutional morale M_i ∈ [−1, 1].**
- EMA (τ = 24) of corporate shocks: −0.5 per override against i; ΔV_i of every enacted decree or reform that touched i; and any enacted budget that cut B_i by more than 5%.
- Effects use s̄_i,eff = (1 − α_i)·s̄_i + α_i·(1 + M_i)/2. A slighted bureaucracy lowers compliance; a slighted security service represses less.

**Corporate coup motive.** Each coercive faction's coup logit gains + 3·α_sec·max(0, −M_sec): officers defend the corps (Nordlinger [R]).

**Overrides and capture.**
- `AuthorizeOverride` against i costs PC 20·(1 + α_i) and L −0.05·(1 + 2α_i), and emits `gov.institution_resists`.
- A law cutting α_i is scored by i itself (κ_A), so independent courts block their own capture. Capture then needs override, decree or reform: the Peru 1992 and court-packing paths [R].

**Link to blocs (R9).** For each veto institution, publish the bloc shares of its faction-controlled part. **Divided government**: an opposition bloc holds > 50% of a veto institution's faction share. Strategic obstruction near elections is Full.

**Tests.**
- With α ≡ 0, v0.6 is reproduced exactly.
- Veto margin fixture within 1e-12.
- Σ_f c_f = 1 with α > 0.
- An independent judiciary vetoes a "captured" law under any controlling faction mix within the fixture range.
- An override drops M_i by 0.5 and raises the coup logit by the formula.

**Calibration.** α changes clout under every preset, so S1–S4 are rerun (with #112).

### 6a. Regions under the new factions and autonomy

- **Control.** The `Territorial` basis counts every member of every faction, so the three new blocs enter it. Urban Masses and Dependents now carry regional weight that the unrepresented population lacked. Financiers carry almost none. Rural overweight (γ = 1) still favors Rural Masses, Landowners and Traditionalists, but against a larger urban base. Rerun S11 (G-28): the oligarchic case where rural overweight favored franchise extension may weaken.
- **Corporate stake.** ΔV_regions = κ_W·ln(W′/W) + κ_A·Δα, plus, under `confederal`, κ_B on the budget veto it already holds. There is no regional budget in the MVP (fiscal federalism is out of scope), so the stake is defending its weight and veto: federations block centralizing reforms whoever controls them, as with Article V and the Bundesrat [R].
- **Dormant federalism.** With φ = 0 (a Soviet-type federation), regions are party patronage and α ≈ 0 while the center is legitimate. As L falls below 0.5, α rises to 0.3, so the republics' veto comes alive as the center weakens: the 1989–91 "parade of sovereignties" [R], the HK-15 reading already in §6.1a. Secession itself stays out of scope.
- **Blocs.** Regions report bloc shares like any veto institution, so an opposition bloc that wins the regions produces divided government (R7).
- **Media exposure.** It doesn't touch regions.

**Test.** In a `single_party` + `federal` fixture, α_regions = 0 at L ≥ 0.5 and 0.3 at L = 0 within 1e-12. A reform cutting W_regions is vetoed under every faction mix in the `federal` fixture at φ = 1.

## 7. P-04-R8: career judiciary share ι (Core)

Inquisitorial and civil-law systems staff courts with career magistrates who are civil servants. Adversarial and common-law systems appoint judges from the bar, by the executive and legislature. This is a legal tradition, not a regime type.

**Judiciary rule (amends §4.2):** q_f,jud = (1 − ι)·`Lagged{exec, τ}` + ι·`Keys{Public non-military, by income}`. The Keys part is mostly the State Apparatus. Under a captured judiciary, the Keys part is mixed toward the coalition by (1 − α_jud), like the bureaucracy under K.

**Preset defaults (`career_judiciary` ι) [D, R]:**

| ι | Presets |
|---|---|
| 0.2 | `presidential_republic` (U.S.) |
| 0.4 | `constitutional_monarchy` (UK and Sweden mixed) |
| 0.7 | `parliamentary_republic` (W. Germany), `semi_presidential` (France), `military_junta`, `personalist`, `oligarchic_republic`, `hegemonic_party` |
| 0.9 | `single_party` (socialist procuracy), `colonial_administration` |
| 0.5 | `absolute_monarchy`, `theocracy` (clergy-appointed courts) |

Per-polity overrides use the existing `gov_start.ron` preset-field mechanism; no new content kind.

**Effect.** Career courts follow the civil service's interests and lag the executive less sharply. Combined with α, they are independent of factions but not of the state, which is the intended inquisitorial reading.

**Test.** At ι = 0 the v0.6 judiciary is reproduced exactly; at ι = 1 the judiciary equals the Keys basis within 1e-12.

## 8. P-04-R9: opposition blocs (Core; deterministic)

**Partition.** Each tick, the active factions outside C are grouped by average-linkage clustering on salience-weighted ideal distance (over the union of salient axes). Merging stops at d_b = 0.4 [D]; ties break by content ID. C is its own bloc. Each bloc has σ_j, Q_j, a centroid and a mean approval A_j.

**Uses:**
1. **Alternative government.** After an election loss, opposition formation seeds with the largest bloc and adds blocs in order of centroid distance until the §4.5 formation rule holds. This replaces the seed-by-c^v(1 − π) rule.
2. **Negative majority.** If aggrieved blocs (A_j < 0) together reach σ ≥ θ but no union of them passes the formation rule, the flag `negative_majority` is set. Effects:
   - The coalition's PC income × 0.5.
   - Coup and revolution logits + ln 1.5.
   - `gov.coalition_fragile`.
   Weimar 1932 is the reference [R]: enough votes to bring the government down, no majority that can govern.
3. **Constructive no-confidence** (presets with `early_elections`). Checked monthly, deterministically. If a set of blocs plus coalition defectors reaches θ, has a clout-weighted Q ≥ 0.5 and passes the formation rule, it replaces C without an election, at L −0.02, and emits `gov.no_confidence`. Presidential and fixed-term systems don't have this.
4. **Floor-crossing.** A departing coalition member (R4) joins the nearest bloc. If that bloc then reaches θ, the no-confidence check runs that tick and `gov.floor_crossing` is emitted.
5. **Threat.** R4's mobilization uses the strongest aggrieved bloc, so a fragmented opposition is less dangerous ("divide and rule"). Publish the effective number of blocs N_eff = 1/Σ_j (σ_j/σ_O)².
6. **Revolution.** The revolutionary faction's bloc supplies the new coalition first, and the bloc's κ adds to the revolutionaries.
7. **Full option.** In non-electoral regimes, split C into hardliner and softliner sub-blocs when Q_C < 0.35. The softliners (the more accountable side of the Government axis) raise reform and extrication support (O'Donnell–Schmitter [R]).

**Tests.**
- The partition is deterministic and permutation-invariant over input order.
- No-confidence fires exactly when the rule holds.
- With d_b = 0 (every faction its own bloc) the election rule reduces to the v0.6 behavior on the fixture.

## 9. P-04-R10: calibration scenarios (M2(c) batches; Core acceptance bands)

| Scenario | Shock (coupled `econ_m2a`) | Target [source] |
|---|---|---|
| S12 cohesion sweep | Q forced over [0, 1] | Departure, revolution and no-confidence rates monotone in Q [D] |
| S13 crisis vs. recession | Fiscal crisis plus spread > 500 bp plus output −8% over 2 years, vs. the same output loss with no crisis band | Clout share of factions outside the pre-shock window rises by roughly a third in 5 years (band 15–60%); coalition clout shrinks, N_eff rises; the recession control gets < ⅓ of that rise. [V: Funke, Schularick & Trebesch 2016, far-right vote +~30% after financial crises, not after normal recessions; majorities shrink and parliaments fragment] |
| S14 Depression persistence | Output −25% and unemployment 25% over 3 years; persistence 2 vs. 6 years × regime age 5 vs. 50 years | Radicalization rises with persistence and is larger in young democracies; irregular exits (coup, revolution, decree) more likely there. [V: de Bromhead, Eichengreen & O'Rourke 2013, effects strongest where hard times persisted and democracy was young] Orderings are the pass criterion; magnitudes [D] |
| S15 trade shock / stagnation (2016) | Industry wage keys lose 10% relative over 10 years, 12-month growth ≈ 0, no crisis band | Exposed factions (Organized Labor, Urban Masses) move away from the window in their own direction, the coalition's centrist members lose vote clout, N_eff rises. Must fail with k₂ = 0. [V: Autor, Dorn, Hanson & Majlesi 2020, trade exposure removed moderates in both directions] |
| S16 boom (1950–73 consensus) | 4%/yr growth, no bands | Ideals converge to within w, N_eff falls, Q_C rises [R] |

**Known limits.**
- With economic blocs only, the model shows polarization both ways. It can't produce Funke's right-wing asymmetry, which needs identity or sovereignty (OQ-G13, R6, post-MVP).
- Electoral thresholds, which de Bromhead finds matter, are not modeled (no party system).
- WS-03 has no banking-distress band. Fiscal crisis and debt bands proxy for it. Outbound note P-03-R1 (below).

## 9a. P-04-R11: media exposure (Core)

A free press makes rents visible. Today corruption costs only public goods and growth, and voters never see it. Let x = α_med·(Rents/GDP)/0.01, rents in percent of GDP scaled by media autonomy (§6: free 0.5, restricted 0.2, censored 0).
- **Legitimacy:** L* gains a labeled term −k_L·x, with k_L = 0.02 per 1% of GDP at full autonomy [D].
- **Outrage:** factions outside C gain an exposure term exp_f = −k_U·x in U_f, with k_U = 0.01 [D]. Coalition factions receive the rents and see no term.
- **Capacity:** the K_floor capacity gains + 0.15·α_med (inside the clamp). A free press is part of anti-corruption capacity.
- **Agency link:** exposure raises the opposition's grievance and its blocs' mobilization (R4, R9). A coalition that buys loyalty with rents under a free press pays in legitimacy, so censorship (press law) becomes a rents-protection move with its own Oppression cost.

**Tests.**
- At α_med = 0 or Rents = 0, v0.7 is reproduced exactly.
- Fixture at rents 2% of GDP, α 0.5: ΔL* = −0.02 and exp_f = −0.01 for every non-coalition faction within 1e-12.
- GOV-035's regime ordering still holds: at K = 0.05 rents still win in `single_party`, `personalist` and `military_junta`, whose press is censored or restricted.

## 10. Proposed salience table [D]

| Faction | Salient axes (ideal) |
|---|---|
| Landowners | Welfare −0.6, Knowledge −0.5, Oppression +0.3, Government −0.3 |
| Rural Masses | Welfare +0.5, Economy +0.4, Knowledge −0.3, Space −0.4 |
| Industrialists | Economy −0.6, Welfare −0.5, Government +0.2, Military +0.3 |
| Organized Labor | Welfare +0.7, Economy +0.5, Oppression −0.4, Military −0.2 |
| Professionals | Oppression −0.6, Government +0.5, Economy −0.3, Knowledge +0.4 |
| Technocrats | Knowledge +0.7, Space +0.6, Government +0.3, Economy +0.2 |
| Traditionalists | Knowledge −0.7, Oppression +0.3, Welfare +0.2, Military +0.2 |
| State Apparatus | Oppression +0.6, Government −0.2 (was −0.5: it now staffs career institutions, R8), Economy +0.4, Military +0.2 |
| Military | Military +0.7, Oppression +0.3, Nuclear +0.2, Government −0.2 |
| Navy, Aerospace | unchanged |
| Disarmament | Nuclear −0.8, Military −0.4, Welfare +0.3, Oppression −0.3 |

## 11. Cross-spec notes
- **P-03-R1 → WS-03 (Full):** a banking-distress warning band (bank losses or a credit crunch) when the financial sector is modeled. Meanwhile, confirm that spread, inflation and the §3.8 bands are read-only WS-04 inputs.
- **WS-09:** Government desk shows blocs, cohesion, agenda, divided-government flags, institutional morale and labels.
- **WS-02:** register the new `gov.*` notification kinds with the WS-04 increment (as P-02-G1).
- **WS-06:** no change; lobbies read the larger faction set.

## 12. Sources
- Funke, Schularick & Trebesch, "Going to extremes: Politics after financial crises, 1870–2014", *European Economic Review* 88 (2016) 227–260: https://cepr.org/voxeu/columns/political-aftermath-financial-crises-going-extremes ; https://econpapers.repec.org/RePEc:lmu:muenar:43470
- de Bromhead, Eichengreen & O'Rourke, "Political Extremism in the 1920s and 1930s: Do German Lessons Generalize?", *Journal of Economic History* 73(2) (2013) 371–406: https://econpapers.repec.org/RePEc:cup:jechis:v:73:y:2013:i:02:p:371-406_00 ; https://www.nber.org/papers/w17871
- Autor, Dorn, Hanson & Majlesi, "Importing Political Polarization?", *American Economic Review* 110(10) (2020) 3139–83: https://www.aeaweb.org/doi/10.1257/aer.20170011
