# WS-04 factions and institutions revision (P-04-R2–R10)

Opus @ high · on PR #85 (branch `ws04/v0.7`; bump to v0.8 if #240 is approved first) · POAM #290, #291 · letter G

```
You are the WS-04 owner (governance and factions). Revise docs/specs/WS-04-governance.md
v0.7 → v0.8 on PR #85 (branch ws04/v0.7: pull it, keep its v0.7 changes, add a v0.8 header
block). Procedure: prompts/project-setup.md §5 (R0–R9), except R0: stay on ws04/v0.7 and
run `git fetch origin main && git merge origin/main` first (brings in PR #86).
POAM IDs: #290 (this revision), #291 (M2(c) follow-up); new next actions use 241–249.
Letter G for any outbound proposal.

Reads: docs/proposals/P-04-R2-R10_factions_institutions.md in full (the proposal, with Sean's
binding decisions at the top); ledger rows P-04-R2 to P-04-R10; POAM #112 #164 #240 #290 #291;
WS-04 header, §2, §4.2, §4.4–4.9, §4.12–4.13, §5, §6.1–6.2, §6.4, §7.2, §8, §9;
prototypes/governance/presets.py (affinity, MOBIL); WS-03 §3.8 by grep for warning bands.

Sean's decisions (2026-12-04; don't reopen): economic interest blocs only; three new blocs
(transfer recipients, urban masses, financiers); faction and institutional agency from bloc
size and cohesion; several opposition blocs by cohesion; multi-axis salience; Overton drift
that reacts to the economy; no per-setting or per-era factions; no Economy axis split;
Environment and Sovereignty axes Full; OQ-G13 closed until after the MVP.
Sean 2026-12-05: concurs with every recommendation below, incl. R7 option (c) and the partial
OQ-G14 (b) (10-year gap for drift only): record OQ-G14 as amended, not open. Independence may use
the State Apparatus at your discretion; inquisitorial judiciaries are partly civil service.

Inbound (recommended answer in brackets; constants are placeholders for M2(c)):
1. P-04-R2 Dependents, Urban Masses, Financiers (+ sound-money term, mat_scale) [accept; new
   Core row: unrepresented share ≤ 15% every tick of the stub run]
2. P-04-R3 salience on 2–8 axes (amends GOV-016, v0.6 reproduced at s = 1) and the Overton
   window with climate g_f (12-month material, 10-year income gap, crisis persistence Z) [accept;
   the 10-year gap applies to drift only (Sean: adopted)]
3. P-04-R4 faction agency: cohesion, departure threshold, mobilization, campaign, demands,
   responsiveness in gov::ai_orders [accept; no new RNG purpose]
4. P-04-R5 auto-labels [accept as Full; note MVP-eligible]
5. P-04-R6 Environment and Sovereignty axes [accept as Full, content only]
6. P-04-R7 institutional autonomy α_i and corporate stake ΔV_i in the veto; autonomous share
   leaves the clout pool; institutional morale; corporate coup motive [accept option (c),
   decided by Sean. α ≡ 0 must reproduce v0.7 exactly]
7. P-04-R8 career judiciary share ι per preset (inquisitorial vs. adversarial) [accept;
   per-polity values through the existing gov_start preset fields]
8. P-04-R9 opposition blocs: deterministic partition, negative majority, constructive
   no-confidence, floor-crossing, N_eff [accept; hardliner/softliner split as Full]
9. P-04-R10 batches S12–S16 with §7.2 bands [accept; orderings are Core pass criteria,
   magnitudes [D]]
10. P-04-R11 media exposure: rents × media autonomy lower L*, cost non-coalition approval, add
   corruption capacity [accept, decided by Sean]
Also apply proposal §6 party-state subordination (α_eff = α·(1 − λ_C·s̄_C)), the φ-scaled
legislature and regions autonomy, and §6a regions; rerun S11 (G-28) with the new blocs.

Keep each new mechanic one labeled breakdown term per SYS-004 and add its GOV row with an
analytic fixture. Register new gov.* kinds in §3.7 (outbound to WS-02 as one P-02-G row).
Check the R5 cost estimate (15 factions, clustering ≤ 15² distances) stays ≪ 1 ms.

Exit: v0.8 on PR #85; ledger rows P-04-R2–R11 answered; P-03-R1 noted for WS-03; P-02-G row for
the new kinds; POAM #290 done and #291 (prototype: R2–R4, R7–R9 in prototypes/governance, rerun
S1–S4 with #112, run S12–S16, report effect sizes before approval) open; tiering.md updated;
#240 re-approval scope extended to the new rows.
```
