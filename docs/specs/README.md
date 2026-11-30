# Workstream specs

One file per workstream: `WS-NN-short-name.md`. Each spec traces up to the ConOps (`SYS-` IDs, principles `P-n`) and down to tests.

## Requirement ID prefixes
`SYS` system (ConOps) · `ARC` architecture · `ECO` economy · `GOV` governance · `RND` R&D/design/defense industry · `DIP` diplomacy/intel/AI · `CBT` combat · `FRC` forces · `WLD` world/space/setting/resources · `UI` interface · `VV` verification

## Tiering (ConOps P-11)

Every requirement row carries a tier.

| Tier | Meaning | Wording |
|---|---|---|
| **Core** | The M8 vertical slice (one nation-state, 1955–2060, SYS-001) or a `SYS-` acceptance, including the SYS-010 gate bands, fails without it | **SHALL** |
| **Full** | Everything else; ported after M8 | **SHOULD** (or **MAY** for options) |

Rules:
1. **Core test.** Ask: does the slice, a `SYS-` acceptance or a G1/G2 band fail without this row? If yes, Core. If a cheaper surrogate passes the same check, the surrogate is Core and the row is Full.
2. **Interfaces stay whole.** A type, field, enum variant or contract that a Core row uses is Core *as a shape*. The behavior behind it may be Full, with a documented default or stub (e.g. a field fixed at its default, an enum variant that is never produced). Porting the Full behavior later must need no interface revision.
3. **Dependence follows behavior, not shape.** A Core row that only reads a field does not make the row that computes it Core; the default in rule 2 suffices unless the Core row's acceptance needs the computed value.
4. **New rows default to Full** unless the M8 slice needs them.
5. **Content is tiered too.** Content tranches state which entries are Core; the rest are Full content.
6. **Prune or merge** rows that duplicate another row or over-specify (an acceptance criterion that restates a parameter value, two rows testing one behavior). Record merges in the spec's change notes so IDs aren't reused.
7. **Wording.** Core requirement text uses SHALL; Full uses SHOULD or MAY. Acceptance criteria stay testable either way.

**Spec header line** (below the Status line): `Tiering: Core n SHALL · Full m SHOULD · annex: <path or none>`.

**Requirement table** gains a `Tier` column:

| ID | Requirement | Acceptance criterion (testable) | Trace | Tier |
|---|---|---|---|---|

**Full annex (optional).** A spec may move Full behavior text (model detail, parameter tables, extended verification) to `docs/specs/full/WS-NN-full.md`. The main file keeps every requirement row (Core and Full), §1 scope, §3 interfaces in full shape, the Core model, and one line per moved section pointing to the annex. The annex has the same owner and is excluded from the Project sync, so Project chats read only the main file. Claude Code sessions porting Full behavior read the annex.

**First pass:** `docs/tiering.md` lists every row with a suggested tier and prune/merge notes. Owners confirm or change it in their next revision; the spec, not `tiering.md`, is the source of truth once confirmed.

## Proposals

Changes to another workstream's spec are numbered proposals (`P-<target>-<letter><n>`, e.g. `P-02-R3`), logged in `docs/proposals.md` with status proposed → accepted → applied (or rejected / superseded). Only the target spec's owner applies a proposal and updates its ledger row.

## Template

```markdown
# WS-NN — <Name>
Status: Draft | Approved vX.Y · Parent: ConOps §<n>, SYS-<ids> · Last updated: YYYY-MM-DD
Tiering: Core n SHALL · Full m SHOULD · annex: none

## 1. Purpose & scope
What this subsystem does in the MVP (Core and Full), and what it explicitly does not.

## 2. Decisions
Options considered and the choice, with rationale.

## 3. Interfaces
Inputs consumed from, and outputs exposed to, other subsystems (state variables, orders, notifications, API). Full shape, including fields whose behavior is Full.

## 4. Model
Equations, state variables, parameters (with default values and sources), stochastic elements, and their distributions. Tag values [V] verified (with source), [R] recalled or [D] design choice.

## 5. Requirements
| ID | Requirement | Acceptance criterion (testable) | Trace | Tier |
|---|---|---|---|---|
| ECO-001 | The economy SHALL ... | Given X, when Y, then Z within tolerance T | SYS-004, P-3 | Core |

## 6. Content/data
The data files this subsystem reads, with their schemas; which entries are Core content.

## 7. Verification
Unit tests, batch Monte Carlo checks (N in polity-runs, live subsystems, runtime), and stability bounds.

## 8. Proposals to other specs
| ID | To | Summary | Status |
|---|---|---|---|

## 9. Open questions
```

Existing specs keep their current section numbers until their owner's next revision; §3 is Interfaces in every current spec.
