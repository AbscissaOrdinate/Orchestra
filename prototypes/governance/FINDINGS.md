# M2(c) findings — proposed WS-04 edits (for Sean's decision)

Spec under test: WS-04 Draft v0.4. Every finding below is backed by a computed row in `RESULTS.md`, a test in `test_gov.py`, or the cited prototype run. Nothing here has been applied to the spec. As with M2(b), Sean decides each finding, and WS-04 v0.5 applies the approved ones.

Tags: **[D] tuned M2(c)** means a value chosen by the prototype; it is still a design choice.

Numbers in sections A and B come from diagnostic runs during tuning. Each structural fix has a switch in `params.py` (`prv_form`, `freeze_seats`, `drift_opposition_only`, `drift_cap`, `purge_blocks`, `intsec_coercion`, `join_rule_all`) or a preset flag (`early`), so setting it back reproduces the failure. Numbers in section C come from the final batches in `RESULTS.md`.

## A. Model changes the prototype needed to run stably (structural)

| ID | Spec location | Finding | Proposed edit |
|---|---|---|---|
| G-0 | §6.1 theocracy row | My v0.2 "fix" changed clergy .20 → .15, so the weights sum to 0.95, not 1. `presets.py` refuses it. | Restore clergy **.20** (sum 1.00). |
| G-1 | §4.4 private goods | Linear prv = Rents/(W·y) gives U ≈ +3 for coalition members in small-W regimes (junta W ≈ 0.07% of population). The start-state solve (§4.12) then pushes every other faction to A ≈ −1. With half-saturation 1, every autocracy's coalition is sated and rents never win (GOV-035 fails everywhere). | **prv = p_max·x/(h + x)**, x = Rents·r_f/(W·κ^C_f·y_f), with **p_max = 0.5, h = 10 [D] tuned M2(c)**. |
| G-3 | §4.2 control rules | `Votes` (fairness mix), `Keys` under corruption, and media under censorship mix in "share of C's non-executive clout", which is what they produce: circular. | State that coalition-based mixes use the **previous tick's c⁻**. |
| G-4 | §4.2 `Votes`, §4.5 | Recomputing legislature control from votes every month makes coalitions drift below θ, so there are early elections roughly every 3 months (≈ 1,000 elections per 20 runs in 20 years). | **Seats are frozen between elections**: the `Votes` basis is a snapshot taken at each election (and at the start). |
| G-5 | §4.2 drift | Drift applied to coalition members radicalizes them against their own government (A slightly below 0 → ideal moves away → A falls), a runaway that empties coalitions. | **Drift applies only to factions outside C.** Members leave first (departure rule), then radicalize. |
| G-6 | §4.6 coup/revolution outcomes | A successful coup leaves the plotters' situation unchanged (same preset, same rents, L = 0.25), so they coup again within months: chains of 5–30 coups per run. | **Honeymoon: winners get grv +0.3 (decays τ = 24)**, mirroring the failure purge. |
| G-7 | §4.5 minority | Presidential systems hold early elections whenever the legislature majority shifts (1.6 elections/yr). Presidents have fixed terms. | Preset flag **`early_elections`** (true for parliamentary and constitutional monarchy, false for presidential and hegemonic). Minority in a fixed-term system means gridlock (λ = 0.3 vetoes), not elections. |
| G-8 | §4.2 `Coercion` | Under civilian police, internal security still had coercion weight 1.2, so State Apparatus staged most coups in democracies (≈ 1.5%/yr). | Internal-security **coercion weight follows the internal-security law: 0.3 / 0.8 / 1.2** (civilian police / gendarmerie / secret police) [D]. |
| G-9 | §4.5 formation | Only `FormCoalition` required Λ ≥ −0.1. Start-state and election-winner coalitions included hostile factions, which left within 3 ticks and forced early elections. | **Every formation path uses Λ_join**, relaxing it only if θ can't be reached with willing factions. |
| G-10 | §4.6 failed coups | Purge grievance (−0.3 each time) stacks, and H grows with every failure: a runaway where one faction attempts every month (H reached 111). | **A purged faction can't plot for its 24 purge ticks; purge grievance is min(grv, −0.3), not cumulative.** The macro tier needs the same block. |
| G-11 | §4.2 drift | Unbounded drift sends 70–86% of factions' ideals to ±1 within a century. | **Drift stays within ±0.5 of the content default** [D]. |
| G-23 | §4.2 executive | With an empty coalition (after mass departures), the executive has no controllers and Σc < 1 (S8: error 0.41). | **Caretaker rule: with C empty, executive control = c⁻**; all control mixes are renormalized to sum 1. |

## B. Calibration (values changed; §7.2 bands met except where noted)

| ID | Spec location | Finding | Proposed edit |
|---|---|---|---|
| G-12 | §4.4 u_s | At u_s = 0.10, 46% of runs had a faction pinned at A < −0.99 for > 120 ticks (GOV-058 fails), mostly Professionals under autocracy. | **u_s = 0.15** [D] tuned M2(c): pinning in 0.1–0.3% of runs (three seeds). |
| G-14 | §4.6 coup logit | At spec values, State Apparatus (κ ≈ 0.1) coups as often as the army, democracies run 1–2%/yr, and autocracies 20–50%/yr. | **c0 −10.0, cK 6.0, cX 4.0, coup_civil 0.8, r0 −9.2** [D] tuned M2(c). Result: coup attempts in band for 10 of 10 presets at each of seeds 1, 101 and 202; pooled success 0.53 (RESULTS S1). |
| G-19 | §4.7 vetoes | τ = 0.02 never binds: reform and budget ΔU are 0.005–0.03, so 0–3 vetoing institutions gave identical outcomes. | **τ_i = 0.005** [D] tuned M2(c). |
| G-17 | §4.9 ΔU^ref | 0.1·ln(c_new/c) explodes for factions with c = 0 (ΔU ≈ +1 from ln(c_new/10⁻⁶)). | **0.1·ln((c_new + 0.01)/(c + 0.01))**. |
| G-18 | §4.12 macro | One macro hazard formula (Λ := Σ, κ := military share) can't reproduce high-fidelity rates (junta 290%/yr, democracies ≈ 0). | **Per-preset macro intercepts (coup logit, revolution logit, coup success) fitted to the high-fidelity S1 batch** and shipped as content (`macro_offsets`, P-7); GOV-092 validated on a different seed. |

## C. Spec claims and acceptance criteria the prototype contradicts

| ID | Spec location | Finding | Proposed edit |
|---|---|---|---|
| G-13 | §7.2 duration bands | Under a neutral policy, regime duration ≈ 1/(coup attempts × success + successful revolutions), to within 2% for every preset. A junta lasting 5–15 years needs 13–40% attempts/yr at 50% success, outside its own 4–12% coup band. The duration bands assume negotiated exits (Geddes's data include them), which the neutral script never takes. | Either (a) **restate the duration bands for irregular exits only, derived from the coup and revolution bands by the identity** (success 0.5): democracy > 500 yr, party 55–330, elite 35–170, junta 15–45; or (b) add an AI/neutral **"return to barracks" extrication hazard** for juntas (WS-06 AI behavior). Recommend (a) for the MVP. |
| G-15 | §4.4 selectorate paragraph, GOV-035 | The analytic ratio (1 − ρ)/(β·ρ·S_share) is off by 2–4 orders of magnitude. It omits (i) leakage: rents come from public spending (WS-03 rule), so each unit of rents costs ≈ 0.5 units of public-goods value; (ii) the Government-axis ideology of Spoils; (iii) saturation; (iv) unequal incomes. S3: rents beat public goods only in a band of W ≈ 0.03–0.5% of the population. Above it rents are spread too thin; below it the coalition is sated. Absolute monarchy and oligarchy don't favor rents (their coalitions include poor or very rich members). | Replace the paragraph's claim with the S3 band result. Revise GOV-035 to: "at K = 0.05, rents beat public goods for `single_party`, `personalist`, `military_junta`; public goods win for the democracies; S3 shows a W band where rents win" (test `gov_035_selectorate_tradeoff_small_W`). |
| G-16 | §4.9 reform | With θ_r = 0.6, voluntary democratization of the oligarchy always stalls: support 0.48–0.50 (S4 "natural"). That's arguably right (elites don't give up power for free), but it makes peaceful reform unreachable for AI polities. | Design question for Sean: add an **Acemoglu–Robinson concession term** (ΔU^ref += k·p_rev,12m for factions losing clout, i.e., reform to avoid revolution), or leave reform to player action and decree. |
| G-20 | GOV-076 | "Success non-increasing in D" fails across reform types: universal franchise (D = 0.9) succeeds more often than an oligarch-weight cut (D = 0.3), because content (who loses power) matters more than distance. It holds along one direction (franchise extension) and in veto count. | Reword GOV-076: "non-increasing in reform-veto count; non-increasing in D along one reform direction". |
| G-21 | PLAN S2 | "Democracy turnover > oligarchy for every arm (> 3 SE)" holds for arm (c) (3.1 SE) but not for (a) (1.7 SE) or (b) (a tie). Arm (b) taxes the oligarchy's own electorate, so it loses as many elections as the democracy, and its legislature and oligarchs block 98% of those budgets. The irregular-exit criterion holds for every arm (4.3, 4.2 and 3.4 SE). | Keep the irregular-exit criterion as the S2 pass test; report turnover as expected-direction only. |
| G-24 | GOV-013, S5 | With a wealth-only stub, raising the top-decile wealth share 0.30 → 0.55 moves top-faction clout by +0.002: oligarch control is a share among the same top-bin factions however rich they are. Scaling the oligarchs' weight by wealth concentration adds only +0.007. Inequality's political bite has to come from income incidence (WS-03), which the stub doesn't model. | Leave GOV-013 as written. Rerun S5 coupled to M2(a). Hold the candidate (`oli_scale`: W_oli × top-10% wealth share / 0.5) until then. |

## D. Small items

- G-22: PLAN.md used v0.1 IDs (GOV-056 for bands → GOV-057; `one_party_state` → `single_party`). Fixed in the plan.
- G-2 (praetorian coup term for coercive coalition members) wasn't needed once G-14 was tuned. Not proposed.
- Open after tuning, not fixed (seeds 1/101/202):
  - **Revolutions:** single party 0.76–0.92%/yr (band 0.1–0.5%); junta 0.18–0.24%/yr (band 0.3–1.5%); presidential 0.13%/yr on one seed (band < 0.1%).
  - **Coup success:** 0.67–0.73 for absolute monarchy, single party, oligarchy and theocracy (band 0.35–0.65); pooled success 0.53 is on target.
  - Each miss is within a factor 2 of its band. A likely content cause for single-party revolutions: its coalition excludes the mass organizations (Labor, Rural) a real single party co-opts.
- G-25 (S9 observation, no edit): raising the junta's security weight from 0.25 to 0.45 raises coup attempts (9.7 → 11.2%/yr) but not the coup share of irregular exits (0.91 → 0.88), because κ shares are normalized among coercive factions. The weight changes how much clout security confers, not who can coup. The PLAN expectation was wrong.
- Not covered by the prototype: lobbies (§4.11), the discretion band (GOV-066), ethics-box gating (GOV-061), Navy/Aerospace activation thresholds (stub personnel shares are fixed above 15%).
