"""Generate the standalone research note and its static GitHub figure from local CSVs."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from html import escape
from pathlib import Path

from engine import AGES, BOOKS
from replay import DATA, ROOT, read

EXAMPLE = "m~6476d5be"
TEMPLATE = ROOT / "views" / "note.html.in"


def converted(row):
    """Preserve missing cells and distinguish boolean flags from prices."""

    def value(x):
        if x == "":
            return None
        if x in ("True", "False"):
            return x == "True"
        try:
            return float(x) if "." in x or "e-" in x else int(x)
        except ValueError:
            return x

    return {k: value(v) for k, v in row.items()}


def context(folder=DATA):
    def records(name):
        return [converted(r) for r in read(name, folder)]

    games = {r["game"]: r for r in read("games.csv", folder)}
    rules = records("entries.csv")
    primary = [r for r in rules if r["age_s"] == 60 and r["backup"] and not r["omit"]]
    pairs = {
        r["game"]: r["ms"] for r in rules if r["age_s"] == 60 and not r["backup"] and not r["omit"]
    }
    intervals = records("intervals.csv")
    next_rows = records("next.csv")
    snapshot = records("at_alert.csv")
    cases = []
    for row in sorted(primary, key=lambda r: r["ms"]):
        game = row["game"]
        fixture = games[game]
        cases.append(
            dict(
                **row,
                date=fixture["date"],
                home=fixture["home"].title(),
                away=fixture["away"].title(),
                utc=datetime.fromtimestamp(row["ms"] / 1000, timezone.utc)
                .isoformat(timespec="milliseconds")
                .replace("+00:00", "Z"),
                states=[r for r in intervals if r["game"] == game],
                next=[r for r in next_rows if r["game"] == game],
                snapshot=[r for r in snapshot if r["game"] == game],
                gap_ms=row["ms"] - pairs[game],
            )
        )
    counts = Counter((r["age_s"], r["backup"], r["omit"]) for r in rules)
    by_age = [[age, counts[age, 0, None], counts[age, 1, None]] for age in AGES]
    by_book = [[book, counts[60, 1, book]] for book in BOOKS]
    comparisons = records("five_seconds.csv")
    variants = []
    for rule in ("pair", "primary", "since_change"):
        alerts = [r for r in comparisons if r["rule"] == rule]
        variants.append(
            dict(
                rule=rule,
                n=len(alerts),
                **{
                    k: sum(r[k] for r in alerts)
                    for k in ("held", "uninterrupted", "current", "refreshed")
                },
            )
        )
    return dict(
        cases=cases,
        example=EXAMPLE,
        ages=by_age,
        omissions=by_book,
        checks=records("checkpoints.csv"),
        variants=variants,
        identity=records("identity.csv"),
        quiet=sum(r["delay_ms"] is None or r["delay_ms"] > 5000 for r in next_rows),
        messages=sum(r["messages"] for r in records("books.csv")),
    )


def seattle_segments(data):
    """Merge at equal margin for the print figure. The ledger keeps every state."""
    case = next(c for c in data["cases"] if c["game"] == EXAMPLE)
    out = []
    for row in case["states"]:
        if row["start_ms"] > 1000:
            break
        if not out or row["net"] != out[-1][1]:
            out.append((row["start_ms"], row["net"]))
    return out


def figure(data):
    series = seattle_segments(data)

    def x(ms):
        return 126 + 0.772 * ms

    def y(v):
        return 278 - 83 * v

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="389" '
        'viewBox="0 0 960 389" role="img" aria-labelledby="title desc">',
        '<title id="title">One second in Seattle</title>',
        '<desc id="desc">Conditional margin for a $100 opening. '
        + escape(", ".join(f"{t} milliseconds +${v:.2f}" for t, v in series))
        + ".</desc>",
        '<rect width="960" height="389" fill="#f7f7f1"/>',
        '<g font-family="Arial, sans-serif" fill="#183636">',
        '<text x="48" y="39" font-weight="bold" font-size="14" letter-spacing="2.4">'
        "SEATTLE  /  JUL 22, 2026</text>",
        '<text x="48" y="79" font-family="Georgia,serif" font-size="31">'
        "The margin recovered by the one-second snapshot.</text>",
    ]
    for value in (0, 1, 2):
        lines += [
            f'<path d="M126 {y(value)}H898" stroke="#ccd7d3"/>',
            f'<text x="98" y="{y(value) + 6}" font-size="17" text-anchor="end">${value}</text>',
        ]
    path = f"M{x(0)} {y(series[0][1]):.2f}"
    for t, value in series[1:]:
        path += f" H{x(t):.2f} V{y(value):.2f}"
    path += " H898"
    lines += [
        f'<path d="{path} V278 H126Z" fill="#dcebe3"/>',
        f'<path d="{path}" fill="none" stroke="#0d6961" stroke-width="4"/>',
    ]
    for i, (t, value) in enumerate(series):
        stop = series[i + 1][0] if i + 1 < len(series) else 1000
        offset = 28 if value > 0.6 else -18
        lines += [
            f'<path d="M{x(t)} {y(value)} V278" stroke="#638783" stroke-dasharray="3 4"/>',
            f'<circle cx="{x(t)}" cy="{y(value)}" r="5" fill="#0d6961"/>',
            f'<text x="{x(t) + 2}" y="306" font-size="16" text-anchor="middle">{t} ms</text>',
            f'<text x="{x((t + stop) / 2)}" y="{y(value) + offset}" text-anchor="middle" '
            f'font-weight="bold" font-size="18">+${value:.2f}</text>',
        ]
    lines += [
        '<text x="898" y="306" font-size="16" text-anchor="middle">1 s</text>',
        '<text x="48" y="345" font-size="16">A quote aged out at 86 ms. The backup reduced the simulated margin until new reports arrived.</text>',
        '<text x="48" y="371" font-size="14" fill="#49645e">SmartStake MLB Mainline Odds (2026), CC BY 4.0 '
        " ·  Derived simulation on a $100 opening  ·  No fills observed</text>",
        "</g></svg>",
    ]
    return "\n".join(lines) + "\n"


def schedule_result(identity):
    """Render the actual schedule comparison, including a run with no matches."""
    (row,) = [item for item in identity if item["sample"] == "single_final_exact"]
    n, alerts = row["ids"], row["alerts"]
    result = (
        "A stricter comparison with the league schedule kept "
        f"{n} ID{'s' if n != 1 else ''} and {alerts} alert{'s' if alerts != 1 else ''}."
    )
    if alerts:
        result += (
            f" At five seconds, {row['held']} of {alerts} held both price limits, "
            f"{row['uninterrupted']} had no recorded interruption and "
            f"{row['refreshed']} had new qualifying reports on both sides."
        )
    return result


def files(folder=DATA):
    data = context(folder)
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    page = TEMPLATE.read_text(encoding="utf-8")
    if page.count("@@DATA@@") != 1 or page.count("@@STRICT@@") != 1:
        raise ValueError("Expected one slot for each result in the template")
    page = page.replace("@@STRICT@@", escape(schedule_result(data["identity"])))
    return {
        "index.html": page.replace("@@DATA@@", payload.replace("<", "\\u003c")),
        "figures/seattle.svg": figure(data),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Write to a new directory instead of comparing")
    args = parser.parse_args()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
    for name, text in files().items():
        if args.out:
            path = args.out / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text.encode("utf-8"))
        elif (ROOT / name).read_text(encoding="utf-8") != text:
            raise ValueError(f"{name} differs from the template or evidence")
        print(("Wrote " if args.out else "Matched ") + name)


if __name__ == "__main__":
    main()
