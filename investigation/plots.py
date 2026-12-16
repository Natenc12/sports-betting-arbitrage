"""Generate the GitHub figures from the same CSV tables used by the audit."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from study.charts import (
    GRID,
    INK,
    MUTED,
    PALE,
    PAPER,
    RUST,
    TEAL,
    label,
    layouts,
    path,
    rect,
    svg,
)

from .archive import MANIFEST, audit
from .costs import selected
from .scores import MONTREAL, cells, pays
from .tables import read, require, total

FIGURES = Path(__file__).parent / "figures"
SAGE = "#90b7ab"
MINT = "#d9e9df"
GOLD = "#cc8b38"
DARK = "#14393c"
BLUE = "#40577c"


def dot(x, y, r, color):
    return f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r}" fill="{color}"/>'


def right(x, y, s, size=18, **opts):
    return label(x, y, s, size, anchor="end", **opts)


def center(x, y, s, size=18, **opts):
    return label(x, y, s, size, anchor="middle", **opts)


def dollars(amount):
    sign = "+" if amount > 0 else "−" if amount < 0 else ""
    return f"{sign}${abs(amount):,.2f}"


def study_size():
    sources = read("files")
    tapes = read("recordings")
    boards = int(total(read("competitions"), "boards"))
    checks = int(total(read("benchmark", iteration=1), "checks"))
    content = [rect(0, 0, 860, 5, TEAL), rect(431, 30, 1, 191, GRID)]
    wide = []
    narrow = []
    detail = []
    for x, number, name, description, label_short, color in (
        (
            30,
            total(sources, "rows"),
            "SmartStake",
            f"Six datasets   ·   {len(sources)} files",
            f"{len(sources)} files",
            TEAL,
        ),
        (
            460,
            total(tapes, "source_rows"),
            "Exchange recordings",
            f"{len(tapes)} full hours   ·   All markets",
            f"{len(tapes)} full hours",
            BLUE,
        ),
    ):
        wide += [
            label(x, 51, name.upper(), 19, bold=True, color=color),
            label(x, 117, f"{number:,}", 52, bold=True, serif=True),
            label(x, 151, "rows before filtering", 21, color=MUTED),
            label(x, 200, description, 19, color=INK),
        ]
        narrow += [
            label(x, 53, name if x == 30 else "Exchange", 33, bold=True, color=color),
            label(x, 115, f"{number:,}", 47, bold=True, serif=True),
            label(x, 156, "source rows", 29, color=MUTED),
            label(x, 206, label_short, 27, color=INK),
        ]
        detail.append(f"{name}: {number:,} rows before filtering.")
    content += [rect(0, 239, 860, 159, DARK), rect(431, 265, 1, 107, "#638583")]
    for x, number, unit, sub, short, mobile in (
        (
            30,
            boards,
            "price comparisons",
            "Sportsbooks   ·   12 competitions",
            "comparisons",
            "12 competitions",
        ),
        (
            460,
            checks,
            "candidate pair checks",
            "NBA   ·   One benchmark pass",
            "pair checks",
            "One NBA pass",
        ),
    ):
        wide += [
            label(x, 298, f"{number:,}", 44, bold=True, serif=True, color=PAPER),
            label(x, 335, unit, 23, color=PAPER),
            label(x, 370, sub, 18, color="#c6ded5"),
        ]
        narrow += [
            label(x, 296, f"{number:,}", 47, bold=True, serif=True, color=PAPER),
            label(x, 337, short, 29, color=PAPER),
            label(x, 374, mobile, 27, color="#c6ded5"),
        ]
        detail.append(f"{sub}: {number:,} {unit}.")
    content.append(layouts(wide, narrow))
    return svg(398, "Source files and separate workloads", " ".join(detail), content)


def footprint():
    counts, errors = audit(MANIFEST)
    require(not errors, str(errors))
    values = {k: v["rows"] for k, v in counts.items()}
    total_rows = sum(values.values())
    groups = [
        ("MLB player markets", "MLB players", values["mlb-player-props"], TEAL),
        (
            "Game lines in three leagues",
            "Game lines",
            sum(v for k, v in values.items() if k.endswith("-mainlines")),
            BLUE,
        ),
        (
            "NFL records on three dates",
            "NFL ticks",
            values["nfl-odds-ticks-2026"],
            GOLD,
        ),
        ("MLB lineup windows", "MLB lineups", values["mlb-lineup-reactions"], SAGE),
    ]
    files = sum(x["files"] for x in counts.values())
    comparisons = total(read("competitions"), "boards")
    checks = total(read("benchmark", iteration=1), "checks")
    parts = [rect(0, 0, 860, 5, TEAL)]
    standard = [
        label(32, 43, "SMARTSTAKE   /   SIX ARCHIVES", 15, bold=True, color=TEAL),
        right(828, 43, f"{files} Parquet files   ·   2026", 17, color=MUTED),
        label(30, 112, f"{total_rows:,}", 66, serif=True, bold=True),
        right(828, 106, "source rows before filtering", 22, color=MUTED),
    ]
    compact = [
        label(30, 51, f"SmartStake   ·   {files} files", 33, bold=True, color=TEAL),
        label(27, 117, f"{total_rows:,} rows", 66, serif=True, bold=True),
    ]
    x = 32
    for i, (name, short, value, color) in enumerate(groups):
        w = 796 * value / total_rows
        parts.append(rect(x, 141, w - 2, 33, color))
        x += w
        col = i // 2
        row = i % 2
        left = 32 + col * 416
        y = 209 + row * 35
        parts.append(rect(left, y - 13, 14, 14, color))
        standard.extend(
            [
                label(left + 24, y, name, 17),
                right(left + 377, y, f"{value:,}", 18, bold=True),
            ]
        )
        compact.extend(
            [
                label(left + 25, y, short, 29),
                right(left + 377, y, f"{value / 1e6:.1f}M", 29, bold=True),
            ]
        )
    parts.extend([rect(0, 271, 860, 145, DARK), rect(428, 295, 1, 97, "#688885")])
    for col, (n, stat, context, mobile, unit) in enumerate(
        (
            (
                comparisons,
                "price comparisons",
                "12 competitions in periodic scans",
                "Retail scans",
                "comparisons",
            ),
            (
                checks,
                "pair checks",
                "One NBA benchmark pass",
                "NBA benchmark",
                "pair checks",
            ),
        )
    ):
        x = 33 + col * 414
        standard.extend(
            [
                label(x, 325, f"{n:,}", 39, serif=True, bold=True, color=PAPER),
                label(x, 357, stat, 21, color=PAPER),
                label(x, 387, context, 17, color="#c6ded5"),
            ]
        )
        compact.extend(
            [
                label(x, 314, mobile, 29, bold=True, color="#c6ded5"),
                label(x, 360, f"{n:,}", 44, serif=True, bold=True, color=PAPER),
                label(x, 393, unit, 29, color=PAPER),
            ]
        )
    parts.append(layouts(standard, compact))
    return svg(
        416,
        "The scope of the investigation",
        "Source rows, periodic price comparisons and benchmark work are different units. "
        + ". ".join(f"{name} {value:,}" for name, _, value, _ in groups),
        parts,
    )


def coverage():
    names = {
        "ncaab": "Men’s college basketball",
        "ncaaf": "College football",
        "worldcup": "World Cup",
        "epl": "Premier League",
        "laliga": "La Liga",
        "ucl": "Champions League",
    }
    books = read("competitions")
    by_league = {}
    for r in books:
        counts = by_league.setdefault(r["league"], Counter())
        counts.update(
            {c: int(r[c]) for c in ("games", "boards", "buffered", "checked")}
        )
    ranked = sorted(by_league.items(), key=lambda r: -r[1]["games"])
    parts = []
    title = "Where the periodic screen found a gap"
    standard = [
        label(28, 46, title, 33, serif=True),
        label(
            29,
            79,
            "One ID per event in the provider’s records. A game can have many comparisons.",
            18,
            color=MUTED,
        ),
    ]
    compact = [
        label(28, 53, "12 competitions", 46, serif=True),
        label(28, 95, "Game IDs, gaps and checked decisions", 30, color=MUTED),
    ]
    headings = [
        (28, "Competition", "League"),
        (548, "Game IDs", "IDs"),
        (688, "With a gap", "Gap"),
        (830, "Checked", "Kept"),
    ]
    for x, a, b in headings:
        draw = label if x == 28 else right
        standard.append(draw(x, 128, a, 17, color=MUTED, bold=True))
        compact.append(draw(x, 138, b, 29, color=MUTED, bold=True))
    desc = []
    for i, (league, q) in enumerate(ranked):
        y = 177 + 43 * i
        name = names.get(league, league.upper())
        parts.append(path(f"M28 {y - 29}H832", GRID))
        for target, abbr, left, size in (
            (standard, name, 255, 18),
            (compact, league.upper(), 240, 29),
        ):
            target.append(label(28, y, abbr, size, bold=True))
            target.append(
                rect(
                    left,
                    y - size * 0.77,
                    (467 - left) * q["games"] / ranked[0][1]["games"],
                    size * 0.73,
                    TEAL,
                )
            )
            target.append(right(548, y, f"{q['games']:,}", size))
            target.append(
                right(
                    688,
                    y,
                    str(q["buffered"]),
                    size,
                    color=INK if q["buffered"] else MUTED,
                )
            )
            target.append(
                right(
                    830,
                    y,
                    str(q["checked"]),
                    size,
                    bold=True,
                    color=TEAL if q["checked"] else MUTED,
                )
            )
        desc.append(
            f"{name} {q['games']} game IDs, {q['buffered']} buffered, {q['checked']} checked."
        )
    parts.extend(
        [
            rect(0, 682, 860, 64, MINT),
            label(28, 724, "Total", 28, bold=True),
            right(548, 724, f"{total(books, 'games'):,}", 28, bold=True),
            right(688, 724, str(total(books, "buffered")), 28, bold=True),
            right(830, 724, str(total(books, "checked")), 28, bold=True),
            layouts(standard, compact),
        ]
    )
    return svg(746, title, " ".join(desc), parts)


def margin():
    m = selected()
    # The selection stays fixed along this slope.
    title = "How much extra cost erased the best month?"

    def x(b):
        return 112 + 6.35 * b

    def y(v):
        return 307 - float(v) * 4.25

    parts = [
        layouts(
            [
                label(30, 45, title, 32, serif=True),
                label(
                    31,
                    80,
                    f"Fixed {m.games} games after a ${m.fee} bill. Costs vary per dollar of payout.",
                    18,
                    color=MUTED,
                ),
            ],
            [
                label(27, 49, "The best month after data", 41, serif=True),
                label(28, 91, "Same games at different costs", 29, color=MUTED),
            ],
        )
    ]
    for value in (-20, 0, 20, 40):
        parts.extend(
            [
                path(
                    f"M105 {y(value)}H827",
                    INK if value == 0 else GRID,
                    1.6,
                    dash=value != 0,
                ),
                right(
                    94,
                    y(value) + 8,
                    f"{'−' if value < 0 else ''}${abs(value)}",
                    24,
                    color=MUTED,
                ),
            ]
        )
    for b in (0, 25, 50, 75, 100):
        parts.append(center(x(b), 447, f"{b / 100:g}¢", 25, color=MUTED))
    parts.append(center(430, 493, "Cost per dollar of payout", 25, bold=True))
    cutoff = float(m.break_even)
    for low, high, col in ((0, cutoff, TEAL), (cutoff, 100, RUST)):
        parts.append(
            path(
                f"M{x(low)} {y(m.net(str(low)))}L{x(high)} {y(m.net(str(high)))}",
                col,
                5,
            )
        )
    for b, h, v, where in (
        (0, 16, -14, "start"),
        (50, -4, -26, "middle"),
        (100, -22, 16, "end"),
    ):
        value = m.net(b)
        col = TEAL if value > 0 else RUST
        parts.extend(
            [
                dot(x(b), y(value), 8, col),
                label(
                    x(b) + h,
                    y(value) + v,
                    dollars(value),
                    29,
                    anchor=where,
                    bold=True,
                    color=col,
                ),
            ]
        )
    cx = x(cutoff)
    parts.extend(
        [
            dot(cx, 307, 9, INK),
            path(f"M{cx} 294V213", MUTED, 2, dash=True),
            center(cx, 196, f"Break-even at {cutoff / 100:.2f}¢", 25, bold=True),
        ]
    )
    return svg(
        516,
        title,
        "Half a cent per dollar leaves $12.05. A full cent leaves a loss of $15.36.",
        parts,
    )


def clocks():
    title = "Two clocks, two answers"
    parts = [
        label(28, 51, title, 39, serif=True),
        layouts(
            [
                label(
                    29,
                    88,
                    "Original NBA pairs still offered in the required size, out of 35 first alerts",
                    20,
                    color=MUTED,
                )
            ],
            [
                label(
                    29, 94, "Pairs still visible out of 35 NBA alerts", 30, color=MUTED
                )
            ],
        ),
    ]
    parts.extend(
        [
            dot(41, 138, 10, TEAL),
            label(63, 147, "Venue time", 26, bold=True, color=TEAL),
            rect(316, 128, 20, 20, BLUE),
            label(349, 147, "Recorder time", 26, color=BLUE, bold=True),
        ]
    )

    def x(v):
        return 171 + 16.4 * v

    for tick in range(0, 36, 5):
        parts.extend(
            [
                path(f"M{x(tick)} 173V506", GRID, 1),
                center(x(tick), 540, str(tick), 24, color=MUTED),
            ]
        )
    desc = []
    for i, ms in enumerate((0, 5, 10, 15, 25, 50, 100)):
        y = 197 + i * 48
        parts.append(right(137, y + 9, f"{ms} ms", 26, color=MUTED))
        a, b = [
            int(read("lifetimes", clock=k, ms=ms)[0]["both"])
            for k in ("market", "recv")
        ]
        desc.append(f"At {ms} ms, venue {a} and recorder {b}.")
        parts.extend(
            [
                path(f"M{x(a)} {y}H{x(b)}", SAGE, 5),
                dot(x(a), y, 10, TEAL),
                right(x(a) - 19, y + 9, str(a), 26, bold=True, color=TEAL),
                rect(x(b) - 9, y - 9, 18, 18, BLUE),
                label(x(b) + 18, y + 9, b, 26, bold=True, color=BLUE),
            ]
        )
    return svg(566, title, " ".join(desc), parts)


def pattern():
    title = "When the total is eight"
    parts = [
        label(28, 50, title, 40, serif=True),
        layouts(
            [
                label(
                    29,
                    88,
                    "Vegas at Montreal   ·   Example final scores, shown as Montreal–Vegas",
                    20,
                    color=MUTED,
                )
            ],
            [label(29, 93, "Score order is Montreal–Vegas", 30, color=MUTED)],
        ),
    ]
    outcomes = ["Vegas by 2+", "Montreal by 2+", "Under 7½", "Over 8½"]
    for col, text in enumerate(("≤ 7 goals", "8 goals", "≥ 9 goals")):
        parts.append(center(316 + 214 * col, 144, text, 25, bold=True))
    desc = []
    for n, (_, _, score) in enumerate(cells(MONTREAL)):
        i, j = divmod(n, 3)
        x, y = 212 + 214 * j, 164 + 123 * i
        if j == 0:
            for offset, text in enumerate(
                (("Vegas", "by 2+"), ("Either side", "by one"), ("Montreal", "by 2+"))[
                    i
                ]
            ):
                parts.append(label(28, y + 52 + offset * 32, text, 25, bold=True))
        if score is None:
            parts.extend(
                [
                    rect(x, y, 208, 117, PALE),
                    center(x + 104, y + 54, "Impossible", 28, bold=True, color=RUST),
                    center(x + 104, y + 89, "Even margin", 24, color=RUST),
                ]
            )
            continue
        winners = [k for k, t in enumerate(MONTREAL) if pays(t, *score)]
        points = f"{score[0]}–{score[1]}"
        double = len(winners) > 1
        parts.extend(
            [
                rect(x, y, 208, 117, MINT if double else TEAL),
                center(
                    x + 104,
                    y + 51,
                    points,
                    38,
                    serif=True,
                    bold=True,
                    color=INK if double else PAPER,
                ),
                center(
                    x + 104,
                    y + 89,
                    "Two pay" if double else outcomes[winners[0]],
                    23,
                    color=INK if double else PAPER,
                ),
            ]
        )
        desc.append(f"{points} pays {len(winners)}.")
    return svg(
        554, title, "All valid scores pay one or two claims. " + " ".join(desc), parts
    )


def decisions():
    """Show the distribution of outcomes, including the 3 unfilled first attempts."""
    title = "Every opening was covered"
    sub = read("retries", lag=5)
    first = [r for r in sub if r["slot"] == "1"]
    again = [r for r in sub if int(r["slot"]) > 1]
    passed = int(total(first, "alerts"))
    late = int(total(again, "alerts"))
    missed = int(total(sub, "alerts")) - passed - late
    positive = total(first, "half_cent")
    negative = total(again, "half_cent")
    net = positive + negative
    parts = [
        label(28, 51, title, 39, serif=True),
        layouts(
            [
                label(
                    29,
                    90,
                    "62 separate NBA games   ·   22 signals   ·   Assumed delay of 5 ms each way",
                    20,
                    color=MUTED,
                )
            ],
            [label(29, 94, "22 signals in 62 separate NBA games", 29, color=MUTED)],
        ),
    ]
    for i, (n, word, gain, c) in enumerate(
        (
            (missed, "No purchase", 0, MUTED),
            (passed, "First try", positive, TEAL),
            (late, "After a retry", negative, RUST),
        )
    ):
        y = 150 + 57 * i
        parts.append(label(28, y, f"{n}   {word}", 26, bold=True))
        for j in range(n):
            if i == 0:
                parts.append(path(f"M{281 + 31 * j} {y - 18}h19v19h-19Z", MUTED, 2))
            else:
                parts.append(rect(280 + 31 * j, y - 19, 21, 21, c))
        parts.append(right(828, y, dollars(gain), 31, color=c, bold=True))
    parts.extend(
        [
            rect(0, 302, 860, 81, DARK),
            label(
                28,
                353,
                f"{passed + late} positions covered",
                28,
                color=PAPER,
                bold=True,
            ),
            right(828, 356, dollars(net), 40, color=PAPER, serif=True, bold=True),
        ]
    )
    return svg(
        383,
        title,
        "The 12 first-try covers earned $1.11. Seven positions needing retries lost $3.15. "
        "Combined net on unrounded values was negative $2.03.",
        parts,
    )


def heat():
    title = "The original pair and the fallback"
    parts = [
        label(26, 48, title, 38, serif=True),
        layouts(
            [
                label(
                    28,
                    86,
                    "At each checkpoint, how many of 21 games still had a usable price?",
                    20,
                    color=MUTED,
                )
            ],
            [label(28, 91, "21 games across three leagues", 30, color=MUTED)],
        ),
    ]
    times = [
        (0, "Alert"),
        (5000, "5 s"),
        (15000, "15 s"),
        (30000, "30 s"),
        (60000, "60 s"),
        (120000, "2 min"),
        (300000, "5 min"),
    ]
    for i, (_, text) in enumerate(times):
        parts.append(center(305 + 81 * i, 140, text, 23, bold=True))
    detail = []
    for row, (field, name) in enumerate(
        [
            ("held", "Both at limits"),
            ("uninterrupted", "Never worse"),
            ("both_fresh", "Both current"),
            ("fresh_pair", "Both reported¹"),
            ("known", "Any cover"),
        ]
    ):
        y = 158 + row * 68 + (15 if row == 4 else 0)
        parts.append(label(28, y + 39, name, 25, bold=True))
        values = []
        for col, (delay, _) in enumerate(times):
            bunch = read("checkpoints", ms=delay)
            n = sum(r[field] == "True" for r in bunch)
            values.append(str(n))
            fg = PAPER if n >= 13 else INK
            bg = (
                TEAL
                if n >= 19
                else "#386a66"
                if n >= 13
                else SAGE
                if n >= 6
                else MINT
                if n
                else "#e3e6df"
            )
            x = 267 + 81 * col
            parts.extend(
                [
                    rect(x, y, 76, 62, bg),
                    center(x + 38, y + 41, n, 29, bold=True, color=fg),
                ]
            )
        detail.append(name + " " + ", ".join(values))
    parts.extend(
        [
            path("M28 435 H830", GRID, 2),
            label(
                28,
                552,
                "¹ Both current with new reports since the alert.",
                23,
                color=MUTED,
            ),
        ]
    )
    return svg(579, title, ". ".join(detail), parts)


def offsets():
    rows = read("grade_dates")
    title = "Which date fits the disputed grades?"
    parts = [rect(0, 0, 860, 5, TEAL), label(29, 53, title, 34, bold=True, serif=True)]
    parts.append(
        layouts(
            [
                label(
                    30,
                    87,
                    "Share matching the same player and statistic on a nearby baseball date",
                    20,
                    color=MUTED,
                )
            ],
            [label(30, 94, "Share matching a nearby date", 29, color=MUTED)],
        )
    )
    desc = []
    for i, r in enumerate(rows):
        day = int(r["days"])
        n = int(r["compared"])
        hit = int(r["matches"])
        share = hit / n
        name = f"{day:+} day" + ("s" if abs(day) > 1 else "")
        y = 145 + i * 59
        color = TEAL if day == 1 else BLUE
        parts.extend(
            [
                label(29, y + 8, name, 26, bold=True),
                rect(160, y - 15, 420, 30, "#e1e7de"),
                rect(160, y - 15, 420 * share, 30, color),
                right(824, y + 8, f"{share:.1%}", 28, bold=True, color=color),
            ]
        )
        parts.append(
            layouts([right(714, y + 7, f"{hit:,}/{n:,}", 19, color=MUTED)], [])
        )
        desc.append(f"{name}: {hit:,} matches in {n:,} available comparisons.")
    parts.append(
        layouts(
            [
                label(
                    30,
                    446,
                    "Day 0 is the disputed game. Denominators vary with the available box scores.",
                    18,
                    color=MUTED,
                )
            ],
            [label(30, 448, "Day 0 is the disputed game.", 26, color=MUTED)],
        )
    )
    return svg(476, title, " ".join(desc), parts)


def render():
    return {
        "scale": study_size(),
        "dates": offsets(),
        "scope": footprint(),
        "competitions": coverage(),
        "cost": margin(),
        "clocks": clocks(),
        "montreal": pattern(),
        "retries": decisions(),
        "cover": heat(),
    }


def verify():
    expected = render()
    require(
        {p.stem for p in FIGURES.glob("*.svg")} == set(expected),
        "Figure inventory differs",
    )
    for k, s in expected.items():
        require(
            (FIGURES / (k + ".svg")).read_bytes() == s.encode("utf-8"),
            f"Stale figure {k}",
        )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--write", action="store_true", help="Regenerate the checked-in figures"
    )
    if ap.parse_args().write:
        FIGURES.mkdir(exist_ok=True)
        for file, body in render().items():
            (FIGURES / (file + ".svg")).write_text(body, encoding="utf-8")
    verify()
    print("Verified the cross-sport figures against the published tables.")
