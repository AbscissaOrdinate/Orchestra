# Proposals P-09-R10 and P-02-R8: read-only HTML views for PT-1

**Status:** proposed 2026-12-24, at Sean's request ("basic read-only HTML dashboards based on WS-09's work", because orders and state staying in the terminal made playtests hard to read). Issuer: WS-01 (letter R). Targets: WS-09 owner (P-09-R10) and WS-02 owner (P-02-R8), in their cycle 2026-12-24 wave-2 sessions (`prompts/response/WS-09.md`, `WS-02.md`). No spec is edited here. POAM #711–#714.
**Tags:** [V] verified (repo, spec or log) · [R] recalled · [D] design choice.

## 1. Gap

- PT-1 plays on `orchestra play` (ARC-073, roadmap step 11), a line console. Its `show <screen>` is a raw dump until a WS-09 row maps screens to text [V WS-02 §3.9].
- PT-0's log shows what was hard to read [V `prototypes/playtest/FINDINGS.md`, PR #102]: 39 `why` queries in 36 turns; a recession that could only be read off the series; election losses with no coalition warning in view; order slips such as `civil_rnd 0.05` accepted silently.
- The M7 client (WS-09 §3.3) is a Tauri app. Today `app/` is a hello-world with two commands [V]. It arrives after PT-1 (ConOps §10), so PT-1 would be played without a readable view.

## 2. P-09-R10 → WS-09: the PT-1 HTML views (Core, PT-1 only)

A read-only HTML rendering of the PT-1 screen set, built from a subset of `PlayerSnapshot` (§3.3) and the queries the console already makes. It shows; it never takes an order.

| Tier | Screens | Answers (PT-0 log) |
|---|---|---|
| A | Frame header and headline strip (D3); S-TRS-1 Bulletin with series charts (deficit, debt, revenue, spread, growth); S-GOV-1 Situation report (support, legitimacy, unrest, coalition clout against θ, coup risk, next election); S-DSK-1 Cable traffic and deadlines; S-DSK-2 Pending directive (the tray as a document, each order with its `validate_orders` preview); breakdown annex (every figure with a key opens its `explain_at` breakdown as a table whose terms sum to the headline, SYS-004) | the `why` load, the growth and spread confusion, unseen coalition risk, order slips |
| B | S-TRS-2, S-TRS-3, S-GOV-3, S-RND-1, S-RND-2, S-DSK-4 | budget and bracket edits; R&D events with no view of what became startable |
| C | S-FRC-2, 3, 6, 7 | after M6-lite |

Out: S-MAP-*, S-FOR-*, S-INT-* (not in PT-1). Patterns follow §4.3 (figure with basis, breakdown annex, register) and §4.2's chart vocabulary; skins, seals and flags are not needed [D].

**Acceptance.** (a) Each Tier A screen renders from the snapshot subset with no value computed in the page (§1: "the UI never computes simulation values"). (b) Every figure with a `VarKey` links to its breakdown, and the breakdown's terms sum to the figure. (c) WS-09 signs off the HTML mapping in the same row as the text mapping of roadmap step 11.

## 3. P-02-R8 → WS-02: `play --dash <dir>` and a shared view crate (Core)

- **Command [D]:** `orchestra play ... --dash <dir>` writes `<dir>/index.html` after every console command that changes what the player sees (`advance`, `order`, `drop`, `confirm`, `delegate`, `save`). The page is self-contained: the snapshot subset is embedded as JSON (a browser cannot `fetch` a local file), with plain JS and SVG (ADR-0002) and a `<meta http-equiv="refresh">` so a tab beside the terminal stays current. Opening it needs no server and no build step, on any OS.
- **View crate [D]:** the snapshot builder moves from `app/src-tauri` (WS-09 §3.3) to a new workspace crate `crates/view`, depending only on `sim-core` and `serde`. The cli and, at M7, the app depend on it, so the builder is written once. This amends §3.1's crate layout and ARC-073 (e)'s dependency list (adds `orchestra-view`; no external crate). Rejected alternative: the builder inside the cli, moved at M7 (written twice).
- **Knowledge [D]:** the builder takes `&PolityView` and the player's own blocks only (UI-020). ARC-073 (d) extends to the page: at tick 0, changing only another polity's truth leaves `index.html` byte-identical.
- **Determinism:** the page holds no wall-clock time; it is a pure function of the session state, so ARC-073 (a)'s replay hash is unchanged.

**Acceptance (ARC-073 amendment).** The scripted session run with `--dash` writes a page after each listed command; the page parses as HTML and its embedded JSON parses as the snapshot subset; (d) holds for the page; the cli's direct dependencies are those of (e) plus `orchestra-view`.

## 4. Where it slots in

- ConOps §10 (v0.10): named as proposed beside the console, before PT-1.
- Roadmap §3 step 11a, after the console (POAM #499); the PT1 milestone's exit criteria name the views once accepted.
- Build: Tier A in one Claude Code session after the console, against the stub scenario first so the page exists before M5-lite fills it (#713); Tier B in a second (#714); Tier C with M6-lite. Effort is an estimate [D]: Tier A about the size of the M4h PR.

## 5. Not proposed here

- Orders from the page (that is M7's client).
- A view of the PT-0.1 Python harness log. It could help #466 as a throwaway prototype, if Sean asks for it.
