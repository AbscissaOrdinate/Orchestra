# WS-06 Full annex — Diplomacy, Intelligence & AI
Owner: WS-06 · Main spec: `docs/specs/WS-06-diplomacy-ai.md` v0.3 · Last updated: 2026-11-30

Full behavior only (ConOps P-11, D-14). Every requirement row, the interfaces (§3) and the Core model stay in the main spec; this file holds the text a post-M8 session ports. Excluded from the Project sync. Tags as in the main spec.

## A1. Nuclear ladder step 3: AI-initiated counterforce (DIP-085; main §4.8)

| Step | Condition | Order |
|---|---|---|
| Counterforce (3) | still existential (capital controlled by an enemy, or occ ≥ 0.3) 3 ticks after the polity's own demonstration, with no peace offer received | `NuclearRelease { Counterforce, min(5, warheads) }` on enemy units in the polity's occupied core regions |

- The escalation field (0–4) and every `NuclearRelease` kind exist in Core (shape); Core AI never takes step 3 and stays at level 2 after a demonstration. The player may order any release kind in Core through WS-11.
- Porting step 3 changes the nuclear-use band (§7.2): countervalue (step 4) becomes reachable as retaliation for AI counterforce, so re-check "countervalue ≤ 2% of runs" in M2(g) before enabling it.
- Reactions are the Core §4.8 reactions (`NuclearUse`: M impulses, B += 2, casus foederis anew, refresh, taboo halving). Nothing else changes.

## A2. Macro treaty initiative and `Align` aims (DIP-086; main §4.10.1)

- **Joining.** Every 3 ticks (staggered), a macro polity evaluates joining each existing `Alliance` treaty whose leader is within its ≤ 5 dyads or is its sphere anchor: join if U > 0.05 scored on Security and Ideology only (§4.9.3 Δ terms, archetype weights renormalized over the two goals) [D].
- **Leaving.** `WithdrawTreaty` when aff with the alliance leader < −0.2 for 24 consecutive months [D]; notice months as §4.3.3.
- **`Align` aims.** Macro challengers may enumerate `Align(Neutralize | Bloc | Puppet)` toward their ≤ 5 dyads, valued by the §4.6.1 table with `macro_est` in place of beliefs (threat_xy from §4.1.3 on `macro_est`); the §4.6.4 protocol applies unchanged (the ladder is divisible: a lower rung is a counter-offer).
- **Core default** (main §4.10.1): macro polities keep every treaty until it lapses or a peace or alignment bundle changes it, answer proposals made to them, and use only `Regions` and unification `Annex` aims.
- **Risk.** DIP-102 ("stable but not frozen") is Core and now relies on high-fidelity polities and peace bundles for alliance change. If the M2(g) A2 baseline or the G2 batch misses its band, move the joining/leaving rule back to Core.
