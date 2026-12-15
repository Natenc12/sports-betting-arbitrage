"""Build the GitHub game pages from the entry, quote and interval ledgers."""

from __future__ import annotations

import csv
import gzip
from pathlib import Path

from replay import read

from study import charts
from study.engine import BUDGET, NET

LABELS = {
    "bet365": "bet365",
    "betmgm": "BetMGM",
    "betrivers": "BetRivers",
    "caesars": "Caesars",
    "draftkings": "DraftKings",
    "fanatics": "Fanatics",
    "fanduel": "FanDuel",
    None: "None",
}
MARKETS = {"ml": "Winner", "spread": "Run line", "total": "Total runs"}


def annotate(cases):
    """Require one editorial observation per selected game, even on a fresh rebuild."""
    notes = read("observations.csv", Path(__file__).resolve().parent)
    by_id = {n["game"]: n for n in notes}
    if len(notes) != len(by_id) or len({n["slug"] for n in notes}) != len(notes):
        raise ValueError("Duplicate game or filename in the editorial notes")
    if set(by_id) != {c["game"] for c in cases}:
        raise ValueError("Selection changed. Review the game observations before publishing.")
    for c in cases:
        note = by_id[c["game"]]
        for side in ("home", "away"):
            if not c[side].endswith(note[side]):
                raise ValueError(f"Team mismatch in {note['slug']}")
        yield dict(c, note=note)


def money(value):
    if value is None:
        return "—"
    return ("+" if value >= 0 else "−") + f"${abs(value):.2f}"


def odds(price):
    if price is None:
        return "—"
    whole, part = f"{price:.8f}".split(".")
    return whole + "." + part.rstrip("0").ljust(2, "0")


def seconds(ms):
    return f"{ms // 1000}.{ms % 1000:03d}"


def pick(case, side):
    if case["market"] == "total":
        return f"{'Over' if side == 0 else 'Under'} {case['line']:g}"
    team = case["note"]["home" if side == 0 else "away"]
    if case["market"] == "ml":
        return f"{team} win"
    handicap = case["line"] * (-1 if side else 1)
    return f"{team} {handicap:+g}".replace("-", "−")


def named(case):
    return f"{case['note']['away']} at {case['note']['home']}"


def link(case):
    return f"[{named(case)}]({case['note']['slug']}.md)"


def yes(value):
    return "Yes" if value else "No"


def later(row):
    if row["delay_ms"] is None:
        return "No message"
    return f"{seconds(row['delay_ms'])} s"


def details(label, content):
    return f"<details>\n<summary>{label}</summary>\n\n{content}\n\n</details>"


def table(header, rows):
    return "\n".join(
        [
            f"| {header} |",
            "| " + " | ".join("---" for _ in header.split("|")) + " |",
            *("| " + " | ".join(row) + " |" for row in rows),
        ]
    )


def initial(case):
    payout = BUDGET / (case["p"] + case["q"])
    costs = (case["p"], case["q"], case["backup_cost"])
    alt = (NET - case["p"] - case["backup_cost"]) * payout
    rows = []
    for label, book, cost, side in zip(
        ["First", "Second", "Backup"],
        ["first", "second", "spare"],
        costs,
        [case["first_side"], 1 - case["first_side"], 1 - case["first_side"]],
    ):
        rows.append(
            [
                f"**{label}** · {pick(case, side)} at {LABELS[case[book]]}",
                odds(1 / cost),
                f"${cost * payout:.2f}",
            ]
        )
    orders = table("Selection | Decimal odds | Stake", rows)
    return f"""## The prices at the alert

{orders}

The first two stakes split a hypothetical **${BUDGET:.0f}** for a gross payout of **${payout:.2f}** either way. Subtracting **${payout * (1 - NET):.2f}** for assumed costs leaves **{money(case["states"][0]["net"])}**. Using the backup *in place of* the second price at that instant would leave **{money(alt)}**.

The replay assumes the first stake went through. It then looks for the best eligible price on the opposite outcome at a different book. The records contain no accepted orders."""


def reports(case):
    rows = []
    for r in case["next"]:
        price = None if r["next_cost"] is None else 1 / r["next_cost"]
        status = {
            "silent": "No report in 5 min",
            "ambiguous": "Same-time records",
            "same": "Unchanged",
        }.get(r["status"], r["status"].title())
        rows.append([LABELS[r["book"]], later(r), f"{odds(price)} · {status}" if price else status])
    result = table("Book | Next report | New decimal odds", rows)
    lag = case["gap_ms"]
    timing = (
        f"The first two-book alert for this game came **{seconds(lag)} seconds earlier**."
        if lag
        else "The two-book and backup rules first qualified at the same time."
    )
    sources = [r for r in case["snapshot"] if r["report_age_ms"] == 0]
    triggers = " and ".join(pick(case, r["side"]) + " at " + LABELS[r["book"]] for r in sources)
    return f"""## What the feed reported next

{result}

{timing} The clock here starts with the first qualifying backup. Among the six required prices, the feed reported {triggers} at that instant."""


def boards(case):
    rows = [
        [
            LABELS[r["book"]],
            pick(case, r["side"]),
            odds(r["odds"]),
            seconds(r["report_age_ms"]),
            seconds(r["run_age_ms"]),
            "Missing" if r["size"] is None else f"{r['size']:g}",
        ]
        for r in case["snapshot"]
    ]
    data = table("Book | Outcome | Odds | Age (s) | Run (s) | Size", rows)
    return details(
        "Inspect both sides of all three books at entry",
        f"""Each book needs both sides of the line. For each book the selected side comes first. Age starts at the last report. Run starts when the price last changed or reappeared after an invalidation. A repeated price resets only the first clock. The meaning of a recorded zero size is unknown.

{data}""",
    )


def checkpoints(points):
    rows = []
    for p in points:
        level = next((level for level in ("refreshed", "current", "held") if p[level]), None)
        rows.append(
            [
                f"{p['delay_ms'] / 1000:g} s",
                level.title() if level else "Failed",
                LABELS[p["cover"]],
                money(p["net"]),
            ]
        )
    if len({p["first_stake"] for p in points}) != 1:
        raise ValueError("Changing first purchase within a case")
    return f"""## Ten snapshots

{table("Delay | Pair | Cover | Margin", rows)}

The pair column shows the strongest test passed. **Held** means both original prices were at least as good, ignoring age. **Current** also requires eligible boards. **Refreshed** adds a later report on each selected side. **Failed** means a price was worse or invalid at that instant.

Each delay is a separate scenario. A missing cover would leave the **${points[0]["first_stake"]:.2f}** first stake exposed. The margin is unknown in that case."""


def ledger(case):
    rows = [
        [
            seconds(r["start_ms"]),
            yes(r["held"]),
            yes(r["uninterrupted"]),
            yes(r["current"]),
            yes(r["refreshed"]),
            LABELS[r["cover"]],
            money(r["net"]),
        ]
        for r in case["states"]
    ]
    data = table("From (s) | Held | Unbroken | Current | Refreshed | Cover | Margin", rows)
    return details(
        f"Trace all {len(rows)} recorded states through five minutes",
        f"""Each state starts at the time shown and ends just before the next row. The last row includes 300 seconds. Unbroken means neither named price has had a worse or invalid recorded update since the alert. Age expiry can change the simulation without a message. A repeated price can change the last report time without changing the displayed amounts.

{data}""",
    )


def gap_summary(case):
    gaps = charts.gaps(case["states"])
    if not gaps:
        return "A cover qualified throughout this five-minute window."
    start = gaps[0][0]
    total = sum(b - a for a, b in gaps)
    return f"The first gap began at {seconds(start)} s. Time without a qualifying cover totaled {seconds(total)} s."


def case_page(cases, index, points):
    c = cases[index]
    note = c["note"]
    title = f"{c['away']} at {c['home']}"
    nav = ["[Study](../README.md)", "[All games](README.md)"]
    if index:
        nav.append(f"[← Previous]({cases[index - 1]['note']['slug']}.md)")
    if index + 1 < len(cases):
        nav.append(f"[Next →]({cases[index + 1]['note']['slug']}.md)")
    navigation = " · ".join(nav)
    stamp = c["utc"].replace("T", " ").replace("Z", " UTC")
    summary = gap_summary(c)
    example = ""
    if c["game"] == "m~6476d5be":
        example = """![The margin falls at 86 milliseconds and recovers before one second.](../docs/figures/seattle.svg)

[Check the first second by hand](../docs/README.md#seattle-by-hand)

"""
    return f"""{navigation}

# {title}

{MARKETS[c["market"]]} · {stamp} · `{c["game"]}`

**{note["headline"]}.** {note["observation"]}

{example}{initial(c)}

{reports(c)}

{boards(c)}

## Five minutes after the alert

![Simulated margin over time for {title}. {summary}](../docs/figures/{note["slug"]}.svg)

{summary}

{checkpoints(points)}

{ledger(c)}

[Entry prices](../evidence/at_alert.csv) · [Next messages](../evidence/next.csv) · [Checkpoints](../evidence/paths.csv) · [Intervals](../evidence/intervals.csv) · [Source and definitions](../evidence/README.md)

{navigation}
"""


def opening_messages(cases, folder):
    """Keep every recorded update to either selected price, including repeats."""
    by_id = {c["game"]: c for c in cases}
    updates = []
    with gzip.open(folder / "events.csv.gz", "rt", encoding="utf-8", newline="") as tape:
        reader = csv.reader(tape)
        next(reader)
        for game, market, line, ms, book, side, price, _ in reader:
            c = by_id.get(game)
            if c is None or market != c["market"] or float(line) != c["line"]:
                continue
            delay = int(ms) - c["ms"]
            if not 0 < delay <= 5000:
                continue
            key = "first" if int(side) == c["first_side"] else "second"
            if book == c[key]:
                row = [
                    f"{delay} ms",
                    f"{LABELS[book]} · [{pick(c, int(side))}]({c['note']['slug']}.md)",
                    odds(float(price)) if price else "Unavailable",
                ]
                updates.append((delay, row))
    return [row for _, row in sorted(updates)]


def casebook(cases, updates):
    rows, coverage, individual = [], [], []
    for c in cases:
        first, second = c["next"]
        rows.append([link(c) + " · " + c["note"]["headline"], later(first), later(second)])
        intervals = charts.gaps(c["states"])
        for a, b in intervals:
            end = (
                "Still open" if b == charts.END and c["states"][-1]["cover"] is None else seconds(b)
            )
            individual.append([link(c), seconds(a), end, seconds(b - a)])
        coverage.append(
            [
                link(c),
                str(len(intervals)),
                seconds(sum(b - a for a, b in intervals)),
                yes(c["states"][-1]["cover"] is not None),
            ]
        )
    lost = sum(bool(charts.gaps(c["states"])) for c in cases)
    end = sum(c["states"][-1]["cover"] is None for c in cases)
    selections = len({row[1] for row in updates})
    return f"""# All {len(cases)} MLB alerts

[Main study](../README.md) · [When the second price was missing](#when-the-second-price-was-missing) · [Methods](../docs/README.md) · [Evidence](../evidence/README.md)

Each game opens a five-minute history with the prices, stakes, later messages and every change in the simulation. The games are ordered by alert time.

## The first five seconds

Only **{selections} of {len(cases) * 2} prices** received a later message by five seconds. These are all **{len(updates)} messages** on the selected sides, ordered by time since each game’s alert. Seattle fell from 2.50 and recovered. The Mets price repeated unchanged.

{table("Delay | Book and selection | Odds", updates)}

## How long until the next report?

Each time below is the **first later message** on that exact selection. It can repeat the price, change it or give an ambiguous result. “No message” means none in the next five minutes.

{table("Game | First side | Second side", rows)}

[View the first later batch for each selected price](../evidence/next.csv)

## When the second price was missing

The first purchase is assumed. A gap starts when no other book qualifies at **any** price. Even a cover that locks in a loss ends the gap. Of {len(cases)} games, **{lost}** had a gap at some point and **{end}** were still missing a cover at the five-minute checkpoint.

![When covers were missing for each game. Exact elapsed times appear below.](../docs/figures/coverage.svg)

{table("Game | Gaps | Missing (s) | Priced at 5 min", coverage)}

{details(f"Inspect all {len(individual)} gaps, including recoveries", table("Game | Start (s) | End (s) | Gap (s)", individual))}

Durations stop at five minutes even if the last gap is still open. These are intervals under the replay’s age and board rules. A gap does not establish that a sportsbook refused an order. [How intervals are built](../docs/README.md#between-checkpoints) · [Every interval](../evidence/intervals.csv)

[Return to the study](../README.md) · [What changes under other rules?](../docs/sensitivity.md)
"""


def files(data, points, folder):
    cases = list(annotate(data["cases"]))
    results = {
        "cases/README.md": casebook(cases, opening_messages(cases, folder)),
        "docs/figures/coverage.svg": charts.coverage(cases),
    }
    for i, case in enumerate(cases):
        slug = case["note"]["slug"]
        subset = [r for r in points if r["game"] == case["game"]]
        results[f"cases/{slug}.md"] = case_page(cases, i, subset)
        results[f"docs/figures/{slug}.svg"] = charts.margin(case)
    return results
