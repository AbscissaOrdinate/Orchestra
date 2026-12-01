# WS-09 — UI/UX direction (input to Draft v0.1)

Status: Agreed direction, 2026-12-01 (Sean, WS-09 pre-kickoff chat) · Feeds: `docs/specs/WS-09-ui.md` Draft v0.1 (#131) · Parent: ConOps §2, §3 UI row, P-2, P-3, R-1, R-8

Tags: **[V]** verified (source given) · **[R]** recalled, not checked · **[D]** design choice.

This file records the look, tone and interaction model agreed before the WS-09 spec is written. The spec turns it into UI- requirements; where they differ, the spec wins once approved. Mockups: the Design canvas "Orchestra UI concept mockups" (`https://claude.ai/artifact/9bHhv2cZQ9coAchVoW7wNH`, private to Sean until shared), boards 1–5 in §9.

---

## 1. Concept

**The UI is the state's own paperwork [D].** The player is the head of government. Every screen is a product of an institution: a cable, a memorandum, a bulletin, a register, a situation report, a recognition plate, an estimate. Each carries its issuing office, a date and, where it reports a belief, a confidence.

What separates Orchestra from other grand strategy games visually:

| Typical GSG | Orchestra |
|---|---|
| Leader portraits, painted terrain, event art | Seals, letterheads, tables, schematics; no portraits (ConOps: institutions over individuals) |
| Numbers presented as facts | Every number labeled observed, official or estimated; unknowns redacted (P-2) |
| Tooltips as the explanation layer | Footnotes and annexes, each leading to the breakdown (P-3, SYS-004) |
| Popup events | Monthly cable traffic by precedence (SYS-012) |
| Order buttons scattered on screens | One monthly directive the player signs (P-12, SYS-011) |

## 2. Visual language

| Element | Decision | Tier |
|---|---|---|
| Frame | Dark terminal strip and department rail (`#1E2320`, text `#C9D6A3`); pixel font (VT323) only in the top strip [D] | Core |
| Paper | Manila (`#EADFC0`) for internal documents; off-white (`#F1ECDD`) for official publications (white/yellow-paper style); desk ground `#C9BC95` [D] | Core |
| Ink and accents | Ink `#22201B`, muted `#5A5244`; deep muted accents: oxblood `#7A231B`, navy `#1F3F6B`, forest `#2F5D46`, ochre `#7A5A10`. APP-6 affiliation colors are exempt (§8) [D] | Core |
| Type: official | Times New Roman (letterheads, official publications, treaties) | Core |
| Type: internal | Courier (memos, annexes, directives, situation reports); IBM Plex Mono for dense tables and figures | Core |
| Pixelation | Pixel font in the frame strip plus 1 px rules and block-character glyphs (▁▅█, ░▒▓█). No dithered textures or pixel-art icons | Core (textures Full) |
| Structure | Government white papers and intelligence products: numbered paragraphs, bottom line first, classification banners, footnotes, annexes, tables and figures with numbered captions [D] | Core |
| Tone | Terse and formal. Numbered paragraphs, no rhetorical questions, no reassurance, no second person in documents, no explanatory asides about the game. Units and dates in every figure | Core |
| Polity and era skins | Visual variants by polity archetype and tech era (teleprinter → CRT → modern) through theme variables | Full |

**Fonts and licensing [R].** Times New Roman and Courier New are Monotype fonts licensed with the OS; a GPL repo can't bundle them. Use the system font when present and bundle metric-compatible open fallbacks: Tinos or Liberation Serif for Times, Courier Prime or Cousine for Courier. Verify each fallback's license ([V]) in Draft v0.1. The choice of serif may change (Sean).

**Document genres [D].**

| Genre | Use | Paper · type |
|---|---|---|
| Cable | Notification in the inbox: precedence, date-time group, originator, subject | Inbox list · mono |
| Memorandum | Staff report with a recommendation (Advisor mode); Concur / Non-concur / See me | Manila · Courier, Times letterhead |
| Bulletin / white paper | Treasury and statistics publications; numbered tables and charts | Off-white · Times |
| Register | Tabular catalogues: technologies, designs, treaties | Manila · mono table |
| Situation report | Government, intelligence, war status | Manila · Courier |
| Annex | Breakdown and belief detail, opened from a footnote; drawer, stacks two deep | Manila · Courier |
| Directive | The month's orders; validated, then signed at end of turn | Manila · Courier |
| Recognition plate | Craft design profile with callouts (§7) | Dark plate inside manila |
| Estimate | Intelligence judgment with estimative language (§5) | Manila · Courier |

## 3. Office names (diegetic, deterministic)

- **Rule [D]:** `office_name = adjective + family_term(role, preset)`. `adjective` already exists on every polity [V: WS-08a §3.3 `Polity { adjective }`; e.g. "Atlantican", "Donovian"]. The preset comes from WS-04 §6.1. No RNG; same inputs, same name.
- **Families [D]** (content table `content/core/ui/offices.ron`, owned by WS-09):

| Family (WS-04 presets) | Bodies · head | Head of government |
|---|---|---|
| Presidential (`presidential_republic`, `hegemonic_party`) | Department · Secretary | President |
| Parliamentary (`parliamentary_republic`, `constitutional_monarchy`, `semi_presidential`) | Ministry · Minister | Prime Minister |
| Single-party (`single_party`) | Ministry · Minister; party Central Committee departments | Premier / General Secretary |
| Junta (`military_junta`) | Directorate · Director | Chairman of the Council |
| Personalist (`personalist`) | Secretariat · Secretary | President (title from content) |
| Monarchy (`absolute_monarchy`) | Royal Office · Minister of the Crown | His/Her Majesty |
| Theocracy (`theocracy`) | Council · Guardian | Supreme Leader |
| Oligarchic (`oligarchic_republic`) | Department · Secretary | Chancellor |
| Colonial (`colonial_administration`) | Office of the Governor · Commissioner | Governor |

- **Roles:** treasury, statistics, interior, foreign affairs, defense, research and engineering, space, intelligence, chief of staff, central bank (if independent). A reform or regime change renames offices and sends a ROUTINE cable announcing it.
- **Overrides:** per-polity curated names in an optional setting file (`content/settings/<s>/offices.ron`), Full (P-08a-U1(c)).

## 4. Seals and flags

- **Seals [D], Core:** generated SVG: an outer ring with the office name and polity, an inner ring, a center emblem chosen by role from a small generic heraldic set (scales, key, shield, star, wheel, laurel), in the polity's identity color. No real-world seals or emblems.
- **Curated seals** for the 9 high-fidelity candidates: Full.
- **Flags, Core:** DATE flags for every DATE polity and the expanded/Robin Sage polities that have one (Sean: these exist for all DATE polities). Provenance per ADR-0003; collect with source and distribution statement (#154). Polities without a published flag get a generated tricolor/field-and-emblem flag. Needs an optional `Polity.flag` asset path (P-08a-U1(b)).

## 5. Belief and uncertainty grammar (P-2)

| Kind | Shown as | Example |
|---|---|---|
| Observed | Plain figure, footnote "Observed" | 10-yr yield 4.85% |
| Official statistic | Plain figure, footnote "Official"; the statistical discrepancy is a breakdown term (ECO-103) | Debt/GDP 61.2% |
| Estimate | Point ± or 80% interval, footnote "Estimate" | Deficit 3.1% ± 0.8 |
| Multimodal | Block histogram of the mixture | ▁▂▅█▆▃▁ ▁▂▃▂▁ |
| Probability | Estimative word with its band | LIKELY (55–80%) |
| Unknown | Redaction bar ███████ | Undiscovered tech |

**Estimative words [R: ICD 203 table, verify in v0.1]:** almost no chance 1–5% · very unlikely 5–20% · unlikely 20–45% · roughly even chance 45–55% · likely 55–80% · very likely 80–95% · almost certain 95–99%. Every word maps to exactly one band.

**Disclosure depth [D]:** L0 word or figure in the document → L1 footnote (basis, band) → L2 annex (breakdown, change since last month, evidence on file) → L3 statistical basis (prior, mixture components, σ, likelihood ratios, posterior; "Annex C-1"). L3 is Core for R&D and intelligence beliefs.

## 6. Color coding

- **Reserved:** APP-6 affiliation colors (friendly, hostile, neutral, unknown) on the map and unit symbols.
- **Polities:** a muted identity color, used for map fills and seals.
- **Alliances:** border hatching and a legend, never a fill, so they don't fight polity colors.
- **Factions:** a 9-color deep palette, each paired with a one-letter glyph so colorblind players and polities with up to 12 factions stay readable. Shown only in governance views. Colors and glyphs are faction content fields (P-04-U1).
- **Contrast:** text ≥ 4.5:1 on its paper; meaning never by hue alone (letters, patterns, position).

## 7. Interaction and navigation

- **Target:** 1920×1080; 1366×768 usable.
- **Nesting (three levels plus annexes):** department (left rail, F1–F8) → desk (tabs) → document; annexes open in a right drawer, stack two deep with a breadcrumb, Esc closes.
- **Keyboard and console:** every action has a key; `/` opens a command console (search, jump, add order).
- **Turn flow:** the Desk shows the month's cable traffic by precedence. FLASH and IMMEDIATE always show; ROUTINE is bundled; thresholds and interrupts are player settings (SYS-011, SYS-012). Precedence maps from the notification contract's severity (mapping set in v0.1).
- **Orders:** concurred recommendations and screen actions add orders to one draft directive; "+ Add order" opens a per-department menu of order kinds, with unavailable ones shown greyed with the reason (e.g. "central bank independent"). Validate, then sign and end the month (ARC-022, P-12).
- **Delegation:** Advisor mode appears as staff memoranda with Concur / Non-concur; Auto mode as an office's monthly report of orders it issued.
- **Classification banners:** flavor, except intelligence products and anything derived from them, where the marking states the source's reliability.

## 8. Symbology, map and craft

- **Symbols:** APP-6 through `milsymbol` (MIT; supports APP-6 B/D/E and 2525 C/D/E [V: m1-findings §5]). ConOps names MIL-STD-2525; P-CON-U1 changes it to APP-6. Believed-but-unconfirmed contacts use the anticipated/suspect forms [R].
- **Map:** a stylized region map in the manner of Web Diplomacy: flat region fills, bold borders, supply-style markers, unit symbols on region centers. Higher fidelity than `map-1955.svg`. Geometry from Natural Earth admin-1, merged to the WS-08a regions; Natural Earth is public domain [V: [Natural Earth terms of use](https://www.naturalearthdata.com/about/terms-of-use/)]. Owned by WS-08a (P-08a-U1(a)).
- **Craft:** recognition-manual plates, pixel-rendered (1-bit-style outline on a dark plate, crisp edges), living in the Design bureau; Procurement and the order of battle show small pixel thumbnails. A left-side profile per hull-class preset with high-contrast outlines, callouts for key components drawn from the design's slot fills (gun, powerplant, armor, sensors), and a stats block. Own designs show achieved values; foreign designs show believed values with intervals. Placement is cosmetic only (OQ-3). Style reference: recognition-sheet fan art of tank profiles (Sean's TNO example); Orchestra draws its own.

## 9. Mockups (canvas boards, v1)

| Board | Shows |
|---|---|
| 1 · The Desk | Frame, headline strip, glyph rail; cable traffic by precedence; Treasury memo with seal and Times letterhead; footnotes to annexes; Concur / Non-concur |
| 2 · R&D Register | Domain × generation register; classes from belief; redacted unknowns; Annex C (viability band, mixture histogram, change since last month, evidence, statistical basis) |
| 3 · Treasury | Bulletin with totals in currency and % GDP, 36-month small multiples, warning bands, income and wealth by vigintile; budget order open for editing with sliders and number fields (interactive); directive tray |
| 4 · Government | Coalition donut (clout, coalition pulled out); factions by clout with approval bars; institutions by weight with veto scopes, effects, control bars and verdicts on pending orders; policy axes |
| 5 · Forces | Order of battle with APP-6 symbols; brigade card; equipment in role with pixel thumbnails |
| 6 · Design bureau | Pixel recognition plate with callouts; slots with assessed component performance; derived characteristics with intervals; development estimate P50/P80 |
| 7 · Procurement | Deliveries in progress; catalogue by domain and hull class with thumbnails, assessed stats, price, lead time, dependency, purchase paths (War Footing reference) |
| 8 · Foreign affairs | Bloc and relations table; country study with interval boxes; treaty clauses with compliance judgments |
| 9 · Intelligence | Estimate with key judgments, estimative words and confidence, collection reliability, statistical basis annex |
| 10 · Map | Stylized region map (Natural Earth style study), APP-6 units, bases, chokepoints, layers; collapsed rail |

Structure and interaction patterns: `WS-09-ui-structure.md`.

## 10. Core / Full summary

| Core | Full |
|---|---|
| Paper documents, genres, frame; one theme built on variables | Polity-archetype and era skins |
| Office names by family; generated seals; DATE flags plus generated flags | Curated office names and seals for the 9 HF candidates |
| Belief grammar L0–L3 | Dithered textures, pixel icons |
| APP-6 symbols; stylized region map from Natural Earth | Map art beyond flat fills |
| Recognition plates per hull-class preset | Per-design profile variation |
| Keyboard, console, directive and order menu | — |

## 11. Proposals raised (logged in `docs/proposals.md`)

| ID | To | Summary |
|---|---|---|
| P-CON-U1 | ConOps §3, §6, §7 | Symbology is APP-6 via milsymbol (was MIL-STD-2525) |
| P-04-U1 | WS-04 §6 | Factions gain display fields `color` (hex) and `glyph` (one letter), unique per polity, validated |
| P-08a-U1 | WS-08a | (a) display geometry from Natural Earth admin-1 merged to regions; (b) optional `Polity.flag` asset path, DATE flags as content; (c) optional `offices.ron` curated names (Full) |

## 12. Open for Draft v0.1

1. Severity → precedence mapping and default interrupt thresholds against the WS-02 notification contract.
2. Verify the ICD 203 band table and the font fallback licenses ([V]).
3. Diplomacy and intelligence screens; map wireframe.
4. Orchestra design system artifact (tokens, fonts, genres) after v0.1 (#158).
