# WS-09 — UI/UX structure (outline for Draft v0.1)

Status: Outline, 2026-12-01 · Companion to `WS-09-ui-direction.md` (look and tone) · Feeds: `docs/specs/WS-09-ui.md` Draft v0.1 (#131)

Tags: **[V]** verified · **[R]** recalled · **[D]** design choice. Mockups: Design canvas "Orchestra UI concept mockups", boards 1–10.

---

## 1. Screen frame (every screen)

| Region | Content | Behavior |
|---|---|---|
| Header bar | Product mark, breadcrumb (department › desk), date and tick, desk tabs, Advance to interrupt, Sign and end month | Always visible |
| Headline strip | GDP, treasury, debt/GDP, stability, legitimacy, political capital, each with its monthly change; directive count | Always visible. Every figure opens its breakdown. Player may pin up to 2 more figures (Full) |
| Department rail | 8 departments with glyphs and F-keys; desks of the active department listed under it | Expanded 230 px or collapsed 52 px (glyphs only); remembers state |
| Workspace | One to three documents side by side for the active desk | Dense by default (§4) |
| Annex drawer | Breakdown, belief detail, statistical basis | Opens right; stacks two deep with a breadcrumb; Esc closes the top one |
| Directive tray | The month's orders | Opens from the headline strip or `D`; each order can be edited, removed or reordered until signed |
| Console | `/`: jump to any screen, entity or figure; add an order by name; run a query ("why debt") | Overlay; keyboard only |

## 2. Information architecture

Three levels: department → desk → document. Annexes are a fourth, transient layer. Department order is fixed; desk order puts the decision screen first.

| Department (key) | Desks | Main data source |
|---|---|---|
| Desk (F1) | Cable traffic · Pending directive · Staff recommendations · Delegation | WS-02 notification contract (SYS-012), delegation (SYS-011) |
| Treasury (F2) | Bulletin · Budget · Taxes and distribution · Debt and monetary · Regulation and industry · Resources · Incidence (detail) (WS-09 v0.3, D18) | WS-03 §3.16 summary and detail sets, ECO-110 |
| Government (F3) | Situation report · Institutions and laws · Coalition · Reform projects · Unity program | WS-04 §4.1–4.9 tracked values |
| Research and design (F4) | Register · Projects · Science · Design bureau | WS-05 §3.10 query functions, beliefs |
| Forces (F5) | Order of battle · Procurement · Templates · Basing · Munitions · Manpower · Strategic forces | WS-11 views, WS-05 `market_quotes` |
| Map (F6) | Earth (region map) · Sol (node graph) | WS-08a/08b/08c, WS-07 `control` |
| Foreign affairs (F7) | Country studies · Treaties · Blocs · Arms exports | WS-06 |
| Intelligence (F8) | Estimates · Collection · Coverage | WS-06 intel, beliefs (P-2) |
| System | Settings (interrupts, delegation defaults, history ring, accessibility) · Save/load · Credits and disclaimer (WLD-036) | WS-02 |

**Cross-links [D].** The same object has one home and is linked from elsewhere: a design's plate lives in the Design bureau and appears as a thumbnail in Procurement and the order of battle; a country study lives in Foreign affairs and is linked from estimates and the map.

## 3. Shared interaction patterns

1. **Figure.** Value, unit, basis footnote (observed, official, estimate), monthly change. Selecting it (click or `B`) opens its breakdown annex (P-3).
2. **Breakdown annex.** Terms that sum to the value; "change since last month" as a two-column diff (`explain_change`); history from the snapshot ring.
3. **Belief readout.** L0 word or figure → L1 footnote band → L2 annex (interval, histogram, evidence, change) → L3 statistical basis (prior, components, σ, likelihood ratios).
4. **Edit control.** Slider for dragging plus a number field for exact entry, on every continuous order parameter. As values change, the control shows the live projection (amount, % GDP, change against last year) and the gates: veto verdict and margin, political capital cost, ethics check. Nothing applies until the order is saved to the directive.
5. **Order lifecycle.** Draft → saved to directive → validated (ARC-022) → signed at end of month → executed in R1 → reported next month in cable traffic, with a link back to the order.
6. **Register.** Sortable, filterable table with search, a default sort that serves the decision (clout, weight, relation, price), and row selection that fills the document pane.
7. **Recommendation.** Staff memorandum with Concur (adds its orders to the directive), Non-concur, See me (opens the editor prefilled).

## 4. Density and charts

- **Target:** 1920×1080. Two or three panels per screen; no screen scrolls for its first decision.
- **Numbers:** absolute value and share of GDP together for every fiscal figure; units on every figure; tabular numerals; totals shown with their parts.
- **Chart vocabulary [D]:**

| Question | Chart | Not used for |
|---|---|---|
| How did it move? | Small multiples, 36 months, labeled axes | — |
| Who holds what share? | 100% stacked bar (one per institution); donut only for the single top-level split (clout by faction, coalition pulled out) | Pies for comparisons across rows |
| How is it distributed? | Bars by vigintile (income and wealth side by side) | — |
| How sure are we? | Box = 80% interval, tick = point estimate (beliefs, country studies) | Control shares or other exact compositions |
| Where does it sit? | Ruler with markers (policy axes, ideals, limits) | — |
| What adds up to it? | Breakdown table or text waterfall | — |

Box-and-whisker charts are kept for uncertainty. Control shares are exact compositions with no spread, so a box would imply a range that doesn't exist.

## 5. Government: what the player needs to read

Institutions matter in three ways (WS-04 §4.2, §4.7): their **weight** turns control into clout; some hold a **veto** over budget, law or reform orders; and each has an **effect** (political capital income, corruption capacity, legitimacy, coercion). The constitution (ethics box) forbids some instruments outright. The screen therefore shows, per institution and sorted by weight: weight as bar length, veto scope badges, effect, control as a stacked bar with the coalition left of a rule, the coalition's share, and the verdict and margin on any pending order it can veto. Factions are sorted by clout with approval as a diverging bar. The policy axes sit below.

## 6. Turn flow

1. The month opens on the Desk: cable traffic sorted by precedence; FLASH and IMMEDIATE expanded.
2. The player works through departments, concurring with recommendations or editing orders. Each change shows its gates.
3. The directive tray lists every order. Validate shows the blocks and costs together.
4. Sign and end the month, or advance until an interrupt fires (SYS-011).

## 7. Keyboard

`F1`–`F8` departments · `Tab` / `Shift+Tab` desks · `/` console · `D` directive tray · `B` breakdown of the focused figure · `Esc` close the annex · `Ctrl+Enter` sign and end the month · `A` advance to interrupt. Every control is reachable without a mouse.

## 8. M7 slice (order of build)

1. Frame, headline strip, rail, annex drawer, directive tray, console.
2. Desk (cable traffic, recommendations).
3. Treasury bulletin, budget editor, taxes and distribution.
4. Government situation report.
5. R&D register and projects.
6. Map (Earth) with APP-6 units; order of battle.
7. Procurement, Design bureau, Foreign affairs, Intelligence.

Items 1–6 are the ConOps M7 exit set (budget/tax, R&D, factions, map); item 7 completes Core.

## 9. Open for Draft v0.1

1. Which figures the headline strip carries by default, and whether the player may change them (Core or Full).
2. Whether multiple documents may be open side by side in Core, or one document plus the annex.
3. Sol graph layout.
4. Delegation screen: per-subsystem mode switch and the Auto report format.
