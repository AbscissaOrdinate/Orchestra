"""PT-0.1 H-17: help, units, line and figure documentation, glossary. Plain text; a new player should not need an outside chat.
Tags in README: what each line does is [V] where it names the economy's formula, [D] where it is a harness reading."""
import difflib

COMMANDS = {
    "status": ("status", "One screen: economy, public finances, polity, forces, R&D. Every other command also ends with a short headline strip."),
    "levers": ("levers [all]", "Every lever: value, unit, default, money per year, enacted or pending, and its pending effect on the deficit. `all` adds the institutional lines."),
    "budget": ("budget", "The public accounts: revenue by source, spending by line, balances, financing. Enacted and pending columns, and the date the pending budget takes effect."),
    "tax": ("tax | tax corp|vat|payroll <rate> | tax bracket <i> rate|threshold <value>",
            "Show the income-tax schedule and the other taxes (`tax`), or change one. A change is pending until the next budget; it prints its revenue estimate and who pays."),
    "set": ("set <line> <value>", "Change a spending line or a law. Value: 5% or 0.05. Budget lines and taxes are pending until the next budget; laws and regulation apply next month. "
            "Prints the gate preview first (political-capital cost, each institution's margin, each faction's approval change)."),
    "supplemental": ("supplemental <line> <value>", "Change a spending line now, for the rest of this fiscal year only (it reverts at the next budget). Costs 5 political capital per 1% of GDP of change, times (1 + 0.25 per vetoing institution)."),
    "confirm": ("confirm", "Apply the order you were just asked to confirm (blocked orders cannot be confirmed; they stay blocked)."),
    "revert": ("revert <line|corp|vat|payroll|bracket|all>", "Drop pending changes (the enacted budget is unchanged)."),
    "pending": ("pending", "Everything pending, with the static 12-month estimate of its effect on revenue, spending and the deficit, and the gate preview of the whole budget."),
    "split": ("split <proc> <O&S> <R&D>", "Split the defense line between procurement, operations and support, and defense R&D (any positive numbers; normalised)."),
    "auto": ("auto <line|split>", "Hold a line at its preset default from now on (delegation, logged)."),
    "society": ("society", "Distribution and development: Gini before and after tax, income and wealth shares, disposable income and tax burden by income group and by wealth group."),
    "factions": ("factions [name]", "The 15 factions: clout, approval, coalition or opposition bloc, stance, demand. With a name: the terms behind its approval and what each budget line does to it."),
    "institutions": ("institutions", "The institutions: who controls them, veto power, autonomy, morale, the budget line each owns."),
    "rnd": ("rnd list | rnd info <tech> | rnd start <tech> | rnd cancel <tech>", "R&D projects. `list` shows startable and running techs with P50/P80 cost ($bn) and months and what proving them does."),
    "why": ("why <figure>", "The terms behind a figure, summing to it. Figures: growth, inflation, unemployment, revenue, spending, deficit, debt, spread, support, legitimacy, unrest, coup, deterrence, or a tech id."),
    "next": ("next [n] [all]", "Advance n turns of 3 months (default 1). Stops early at an interrupt (a warning, crisis, election, regime attempt or R&D event); `all` ignores them."),
    "note": ("note <text>", "Free-text evidence. Prefix with Q1..Q8 if it belongs to one."),
    "end": ("end", "Final survey, then the session closes."),
    "help": ("help [command|line|figure|glossary]", "This text, or the documentation of one thing."),
}
GLOSSARY = {
    "Σ": "Net support: the sum over factions of clout x approval, in [-1, +1]. Positive: the factions that matter like the government.",
    "L": "Legitimacy, in [0, 1]: how much the population accepts the regime (elections, performance, tradition, ideology fit).",
    "θ": "The coalition threshold: the share of political clout the governing coalition must hold (0.5 for a majority).",
    "PC": "Political capital, 0 to 100. Spent on laws (10 per step) and supplementals (5 per 1% of GDP); refills monthly with coalition support and legitimacy.",
    "Q_C": "Coalition cohesion in [0, 1]: how alike the members' ideals are. Below 0.35 the coalition is fragile.",
    "P50/P80": "Median and 80th-percentile estimate of a project's cost or duration. Half of projects should cost no more than P50; 4 in 5 no more than P80.",
    "EAC": "Estimate at completion: what the project is now expected to cost in total. BAC is the budget at completion: the original baseline. EAC above BAC is an overrun.",
    "BAC": "Budget at completion: the project's original cost baseline (see EAC).",
    "spread": "The extra interest the debt market charges because of high debt, over the policy-based rate. Above 3% the harness calls it a debt crisis; above 5% the spec's eco.debt_critical.",
    "M": "Opposition mobilisation, scaled so its mean over normal play is 1 (WS-04 §4.14). The mobilisation warning needs M > 1.2 and cannot fire in this prototype (G-42).",
    "α": "Institutional autonomy: how far an institution follows its own interest rather than its controllers' (WS-04 §4.15).",
    "deficit": "Spending (including interest) minus revenue, as a share of GDP. Positive = borrowing.",
    "primary balance": "Revenue minus spending before interest.",
    "static estimate": "A first-order arithmetic estimate at today's GDP, with no response of growth, tax avoidance (the shadow economy) or incomes. The real outcome will differ.",
    "enacted / pending": "Enacted lines are in force. Pending lines, taxes and brackets take effect together at the next budget (the fiscal-year rollover), if the institutions let the budget through.",
}
FIGURES = {
    "growth": "Real GDP growth over the last 12 months. `why growth` splits it into technology, capital, labor, public capital, sector mix and the demand gap.",
    "inflation": "Annualised price growth this month. `why inflation`: expected inflation, the output gap, cost push and money financing.",
    "unemployment": "Unemployment rate: the natural rate minus the output gap divided by the Okun coefficient. `why unemployment`.",
    "revenue": "Government revenue as % of GDP and $bn (1955 prices). `why revenue` lists every source; `tax` the rates.",
    "spending": "Government spending including interest. `why spending` lists every line; `budget` shows enacted and pending.",
    "deficit": "Overall deficit (spending including interest minus revenue). Positive = borrowing. `why deficit`.",
    "debt": "Public debt as % of GDP. `why debt` splits its 12-month change into deficits, interest, growth, inflation and money.",
    "spread": "Interest the market charges above the policy rate because of debt and deficits. `why spread` adds up the whole bond yield.",
    "support": "Σ, net support. `why support` lists each faction's clout, approval and the terms behind the approval.",
    "legitimacy": "L. `why legitimacy`.",
    "unrest": "R, the level of street unrest. `why unrest` lists the factions' grievances behind it and how security spending damps it.",
    "coup": "Annual probability that some coercive faction attempts a coup. `why coup` lists each faction's terms.",
    "deterrence": "Odds that your forces deter a rival (a harness stub, WS-11 §4.13). `why deterrence`.",
}
LINE_DOC = {   # line -> (what it is, what it affects, when it is enacted)
    "defense": ("Defense spending: procurement, operations and support, and defense R&D (see `split`).", "Force stock V and readiness r (deterrence), defense R&D, the Army/Navy/Aerospace factions, the deficit.", "Next budget (or `supplemental`)."),
    "strategic": ("Share of the defense line spent on strategic (nuclear) forces.", "Only the governance model: the Nuclear axis and the Disarmament faction. The forces stub does not model it (political only).", "Next budget."),
    "space": ("Space program spending.", "The economy's space sector demand; the Space axis (Technocrats, Aerospace).", "Next budget (or `supplemental`)."),
    "civil_rnd": ("Civil R&D: the civil half of the R&D pool.", "The R&D pool and the number of project slots; the Knowledge axis.", "Next budget (or `supplemental`)."),
    "education": ("Education spending.", "Public capital and the Knowledge and Welfare axes (Professionals, Technocrats, Urban Masses).", "Next budget (or `supplemental`)."),
    "health": ("Health spending.", "Public welfare and life expectancy in the economy; the Welfare axis.", "Next budget (or `supplemental`)."),
    "transfers": ("Pensions and unemployment benefits. The line is an index: cover = line / 6% of GDP (the 1955 reference).", "Pensions and benefits paid (the money shown is the actual outlay), household incomes of retirees and the unemployed, Dependents and Labor.", "Next budget (or `supplemental`)."),
    "infrastructure": ("Infrastructure investment.", "Public capital, which raises output.", "Next budget (or `supplemental`)."),
    "admin": ("Civil administration.", "State capacity: lowers corruption's floor; the Government axis.", "Next budget (or `supplemental`)."),
    "int_security": ("Internal security (police, intelligence).", "Damps unrest (R) and raises repression; the Oppression axis.", "Next budget (or `supplemental`)."),
    "subsidies": ("Economic subsidies.", "Industry demand; the Economy axis (Industrialists, Rural Masses).", "Next budget (or `supplemental`)."),
    "top_rate": ("Derived: the statutory rate of the top income bracket. Edit it with `tax bracket 4 rate <r>`.", "Revenue, high incomes, the Welfare axis.", "Next budget."),
    "vat": ("Derived: the VAT rate. Edit it with `tax vat <r>`.", "Revenue; households' consumption (poor households pay more of their income).", "Next budget."),
    "regulation": ("Regulation level, 0 to 1.", "Economy: raises the shadow economy and so lowers revenue (WS-03 §3.5). Politics: the Economy axis. No growth effect in the prototype.", "Next month."),
    "spoils": ("Share of public money handed to the coalition as spoils.", "Corruption stock K, rents to the coalition, the Government axis. Costs no political capital.", "Next month."),
    "judicial": ("Judicial independence (0 or 1).", "Court autonomy; vetoes; corruption capacity.", "Next month; costs political capital (law change)."),
    "press": ("Press freedom: 0 free, 1 restricted, 2 censored.", "Media institution; unrest; legitimacy.", "Next month; costs political capital."),
    "assembly": ("Freedom of assembly: 0 free, 1 restricted, 2 banned.", "Unrest and the Oppression axis.", "Next month; costs political capital."),
    "intsec_law": ("Internal security law: 0 civilian police, 1 gendarmerie, 2 secret police.", "Repression effectiveness.", "Next month; costs political capital."),
    "civmil": ("Civil-military relations: 0 civilian control, 1 autonomous, 2 praetorian.", "Coup odds.", "Next month; costs political capital."),
    "religion": ("State religion law.", "The Knowledge axis; Traditionalists.", "Next month; costs political capital."),
    "conscription": ("Conscription law.", "The Military axis; the draft.", "Next month; costs political capital."),
    "nuclear_law": ("Nuclear weapons law.", "The Nuclear axis.", "Next month; costs political capital."),
    "women": ("Women's status law.", "The Knowledge axis; participation.", "Next month; costs political capital."),
    "franchise": ("Voting franchise.", "No effect: the regime preset overwrites it (gap 5).", "-"),
    "fairness": ("Election fairness.", "No effect: the regime preset overwrites it (gap 5).", "-"),
}
UNITS = ("Units: spending lines are % of GDP (and $bn per year at 1955 prices; `now` adds current prices). Tax rates are statutory: "
         "income tax by bracket on wages and pensions above the threshold, payroll on wages, corporate on profits, VAT on consumption. "
         "Thresholds are multiples of the mean labor income of an adult (and $ per year at 1955 prices). "
         "Money is scaled by GDP_1955_BN (an assumption, about a US-size polity).")


def help_text(topic=None):
    if not topic:
        rows = "\n".join(f"  {u}\n      {d.split('. ')[0].rstrip('.')}." for u, d in COMMANDS.values())
        return ("Commands (`help <command>` for details):\n" + rows + "\n"
                "Lines: `levers`. Figures: `help <figure>` (growth, inflation, unemployment, revenue, spending, deficit, debt, spread, support, legitimacy, unrest, coup, deterrence). "
                "`help glossary` explains Σ, L, θ, PC, Q_C, P50/P80, EAC, BAC, spread.\n"
                "How a turn works: 3 months. Budget lines and taxes you set are pending and take effect together at the next budget "
                "(`status` shows the date); `supplemental` is the exception. " + UNITS)
    t = topic.lower() if topic.lower() in COMMANDS or topic.lower() in FIGURES or topic.lower() in LINE_DOC else topic
    if t in COMMANDS:
        u, d = COMMANDS[t]
        return f"{u}\n{d}"
    if t in LINE_DOC:
        what, affects, when = LINE_DOC[t]
        return f"{t}: {what}\n  Affects: {affects}\n  Enacted: {when}\n  {UNITS}"
    if t in FIGURES:
        return f"{t}: {FIGURES[t]}"
    if t.lower() in ("glossary", "terms"):
        return "\n".join(f"  {k}: {v}" for k, v in GLOSSARY.items())
    for k in GLOSSARY:
        if k.lower() == t.lower():
            return f"{k}: {GLOSSARY[k]}"
    near = nearest(t, list(COMMANDS) + list(LINE_DOC) + list(FIGURES) + [k.lower() for k in GLOSSARY])
    return f"no help on '{topic}'" + (f"; did you mean '{near}'?" if near else "") + " (try `help`)"


def nearest(word, names, n=1):
    m = difflib.get_close_matches(word.lower(), [x.lower() for x in names], n=n, cutoff=0.5)
    return m[0] if m else None
