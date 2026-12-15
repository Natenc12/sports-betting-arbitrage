"""Small, self-contained SVG plots in dollars and elapsed milliseconds."""

from html import escape
from itertools import groupby

WIDTH = 860
END = 300_000
INK = "#123837"
MUTED = "#425f5d"
PAPER = "#f7f7f0"
GRID = "#c7d4cd"
TEAL = "#00665f"
RUST = "#a63d1d"
PALE = "#f5dccb"


def label(x, y, value, size=16, *, anchor="start", color=INK, bold=False, serif=False):
    font = "Georgia,serif" if serif else "Arial,sans-serif"
    weight = "bold" if bold else "normal"
    return (
        f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size}" fill="{color}" '
        f'font-family="{font}" font-weight="{weight}" text-anchor="{anchor}">'
        f"{escape(str(value))}</text>"
    )


def rect(x, y, width, height, fill):
    return f'<rect x="{x:.5f}" y="{y}" width="{width:.5f}" height="{height}" fill="{fill}"/>'


def path(commands, stroke, width=1, fill="none", dash=False):
    pattern = ' stroke-dasharray="4 5"' if dash else ""
    return f'<path d="{commands}" stroke="{stroke}" stroke-width="{width}" fill="{fill}"{pattern}/>'


def layouts(standard, compact):
    """Use the same geometry on narrow screens with fewer, larger labels."""
    return "\n".join(
        [
            '<g class="standard">',
            *standard,
            "</g>",
            '<g class="compact" display="none">',
            *compact,
            "</g>",
        ]
    )


def svg(height, title, description, parts):
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
            f'viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title>',
            f'<desc id="desc">{escape(description)}</desc>',
            "<style>@media (max-width: 580px){.standard{display:none}.compact{display:inline}}</style>",
            rect(0, 0, WIDTH, height, PAPER),
            *parts,
            "</svg>",
            "",
        ]
    )


def gaps(states):
    """Merge touching missing states. Clip elapsed duration at the final observation."""
    result = []
    for absent, group in groupby(states, key=lambda r: r["cover"] is None):
        if absent:
            run = list(group)
            result.append((run[0]["start_ms"], min(END, run[-1]["stop_ms"])))
    return result


def time_axis(left, right, start, end):
    for minute in range(6):
        x = left + (right - left) * minute / 5
        yield path(f"M{x} {start}V{end}", GRID, dash=True)
        text = f"{minute} min" if minute else "Alert"
        yield layouts(
            [label(x, end + 25, text, 16, anchor="middle", color=MUTED)],
            [label(x, end + 36, text, 26, anchor="middle", color=MUTED)],
        )


def flag(x, y):
    """Mark a narrow gap independently of its true width."""
    return path(f"M{x - 7:.4f} {y - 10}h14l-7 10z", "none", fill=RUST)


def coverage(cases):
    left, right, top = 222, 686, 111
    scale = (right - left) / END
    bottom = top + 36 * len(cases)
    title = "When was there no second price?"
    parts = [
        label(28, 44, title, 35, serif=True),
        rect(29, 74, 23, 6, TEAL),
        rect(204, 70, 23, 14, RUST),
        flag(397, 82),
        layouts(
            [
                label(61, 83, "Cover priced", 17, color=MUTED),
                label(240, 83, "No cover", 17, color=MUTED),
                label(416, 83, "Brief gap", 17, color=MUTED),
                label(830, 83, "Time missing", 17, bold=True, anchor="end"),
            ],
            [
                label(61, 86, "Priced", 27, color=MUTED),
                label(240, 86, "No cover", 27, color=MUTED),
                label(416, 86, "Brief gap", 27, color=MUTED),
                label(830, 86, "Missing", 27, bold=True, anchor="end"),
            ],
        ),
        *time_axis(left, right, top - 5, bottom),
    ]
    missing = 0
    for i, c in enumerate(cases):
        y = top + 36 * i + 15
        intervals = gaps(c["states"])
        missing += int(bool(intervals))
        seconds = sum(b - a for a, b in intervals) / 1000
        name = f"{c['note']['away']} at {c['note']['home']}"
        amount = f"{seconds:.3f} s" if intervals else "0 s"
        color = RUST if intervals else MUTED
        parts.append(
            layouts(
                [
                    label(28, y + 6, name, 17),
                    label(830, y + 6, amount, 17, color=color, anchor="end", bold=bool(intervals)),
                ],
                [
                    label(28, y + 9, f"at {c['note']['home']}", 27),
                    label(830, y + 9, amount, 26, color=color, anchor="end", bold=bool(intervals)),
                ],
            )
        )
        parts.append(rect(left, y - 3, right - left, 6, TEAL))
        for a, b in intervals:
            x, width = left + a * scale, (b - a) * scale
            parts.append(rect(x, y - 8, width, 16, RUST))
            if width < 6:
                parts.append(flag(x + width / 2, y - 4))
    parts.append(
        layouts(
            [
                label(
                    28,
                    bottom + 65,
                    "SmartStake MLB (2026)   /   Five minutes per alert   /   A cover can imply a loss.",
                    16,
                    color=MUTED,
                )
            ],
            [
                label(
                    28,
                    bottom + 80,
                    "SmartStake MLB (2026)   /   Five minutes per alert",
                    24,
                    color=MUTED,
                )
            ],
        )
    )
    return svg(
        bottom + 101,
        title,
        f"{missing} of {len(cases)} simulated positions had at least one gap. "
        "Triangles identify gaps too narrow to see easily at this scale.",
        parts,
    )


def margin(case):
    """Keep a fixed dollar scale across games and break the line at missing covers."""
    left, right = 92, 815
    scale = (right - left) / END
    zero = 188
    start, end = 68, 268
    title = "Margin after assumed costs"
    parts = [
        layouts(
            [
                label(29, 40, title, 25, serif=True),
                path("M445 34h26", TEAL, 4),
                label(481, 40, "Priced", color=MUTED),
                rect(558, 26, 22, 14, PALE),
                label(590, 40, "No cover", color=MUTED),
                flag(713, 38),
                label(726, 40, "Brief gap", color=MUTED),
            ],
            [
                label(29, 42, "Simulated margin", 35, serif=True),
                rect(448, 22, 28, 20, PALE),
                label(488, 42, "No cover", 27, color=MUTED),
                flag(664, 37),
                label(683, 42, "Brief gap", 27, color=MUTED),
            ],
        )
    ]
    for a, b in gaps(case["states"]):
        x, width = left + a * scale, (b - a) * scale
        parts.append(rect(x, start, width, end - start, PALE))
        if width < 6:
            parts.append(flag(x + width / 2, start - 1))
    parts.extend(time_axis(left, right, start, end))
    for v in (-2, -1, 0, 1, 2, 3):
        y = zero - v * 40
        text = ("−" if v < 0 else "") + f"${abs(v)}"
        parts.append(path(f"M{left} {y}H{right}", GRID if v else MUTED, 1 if v else 1.5))
        parts.append(
            layouts(
                [label(left - 14, y + 5, text, 16, anchor="end", color=MUTED)],
                [label(left - 14, y + 9, text, 27, anchor="end", color=MUTED)],
            )
        )
    line = ""
    previous = None
    for r in case["states"]:
        value = r["net"]
        if value is None:
            previous = None
            continue
        if not -2 <= value <= 3:
            raise ValueError("Margin outside the common chart scale")
        x = left + r["start_ms"] * scale
        stop = left + min(END, r["stop_ms"]) * scale
        y = zero - value * 40
        if previous is None:
            line += f" M{x:.5f} {y:.4f}"
        elif previous != value:
            line += f" V{y:.4f}"
        line += f" H{stop:.5f}"
        previous = value
    parts.append(path(line.strip(), TEAL, 3))
    parts.append(
        layouts(
            [
                label(
                    29,
                    331,
                    "SmartStake MLB (2026)   /   Fixed first stake   /   Initial total outlay of $100",
                    15,
                    color=MUTED,
                ),
            ],
            [label(29, 346, "SmartStake MLB (2026)   /   Fixed first stake", 24, color=MUTED)],
        )
    )
    return svg(
        370,
        title,
        "Conditional margin on the best available cover. Shaded spans "
        "have no qualifying cover. The first purchase is assumed.",
        parts,
    )


def seattle(series):
    """Expand the opening second so each change is legible."""
    left, right = 84, 803
    title = "The same margin one second later"
    parts = [
        layouts(
            [
                label(
                    30,
                    35,
                    "CINCINNATI AT SEATTLE     /     JULY 22, 2026 UTC",
                    15,
                    color=TEAL,
                    bold=True,
                ),
                label(30, 78, title, 34, serif=True),
                label(
                    30, 110, "Simulated margin after costs on a $100 opening pair", 18, color=MUTED
                ),
            ],
            [
                label(30, 43, "One second in Seattle", 39, serif=True),
                label(30, 82, "Simulated margin on $100, in milliseconds", 28, color=MUTED),
            ],
        )
    ]

    def x(t):
        return left + t * (right - left) / 1000

    def y(v):
        return 310 - v * 82

    for v in (0, 1, 2):
        parts.append(path(f"M{left} {y(v)}H{right}", GRID))
        parts.append(
            layouts(
                [label(left - 15, y(v) + 6, f"${v}", 18, anchor="end", color=MUTED)],
                [label(left - 15, y(v) + 9, f"${v}", 29, anchor="end", color=MUTED)],
            )
        )
    for i, (t, value) in enumerate(series):
        stop = series[i + 1][0] if i + 1 < len(series) else 1000
        color, shade = (RUST, PALE) if i == 1 else (TEAL, "#d7e9df")
        parts.append(rect(x(t), y(value), x(stop) - x(t), y(0) - y(value), shade))
        if i:
            parts.append(path(f"M{x(t)} {y(series[i - 1][1])}V{y(value)}", MUTED, 2))
        parts.append(path(f"M{x(t)} {y(value)}H{x(stop)}", color, 4))
        parts.append(path(f"M{x(t)} {y(value)}V{y(0)}", MUTED, dash=True))
        parts.append(f'<circle cx="{x(t)}" cy="{y(value)}" r="5" fill="{color}"/>')
        mid = x((t + stop) / 2)
        amount = f"${value:.2f}"
        parts.append(
            layouts(
                [
                    label(
                        mid,
                        y(value) + (32 if value > 0.6 else -17),
                        amount,
                        19,
                        anchor="middle",
                        bold=True,
                        color=color,
                    ),
                    label(x(t), 338, f"{t} ms", 16, anchor="middle"),
                ],
                [
                    label(
                        mid,
                        y(value) + (-15 if i == 0 else 39 if value > 0.6 else -18),
                        amount,
                        31,
                        anchor="middle",
                        bold=True,
                        color=color,
                    ),
                    label(x(t), 349, t, 27, anchor="middle"),
                ],
            )
        )
    parts.append(
        layouts(
            [
                label(right, 338, "1 s", 16, anchor="middle"),
                label(30, 384, "86 ms", 17, bold=True, color=RUST),
                label(
                    113,
                    384,
                    "The other quote on FanDuel’s board ages out. The replay uses bet365.",
                    17,
                ),
                label(30, 411, "674 ms", 17, bold=True, color=TEAL),
                label(113, 411, "Seattle’s original price returns after a 401 ms dip.", 17),
                label(
                    30,
                    452,
                    "SmartStake MLB (2026)   /   Assumed first purchase   /   No orders observed",
                    15,
                    color=MUTED,
                ),
            ],
            [
                label(right, 349, "1,000", 27, anchor="middle"),
                label(30, 404, "86 ms", 28, bold=True, color=RUST),
                label(155, 404, "The replay switches to the backup.", 28),
                label(30, 446, "674 ms", 28, bold=True, color=TEAL),
                label(155, 446, "Seattle’s original price returns.", 28),
            ],
        )
    )
    desc = ", ".join(f"{t} ms ${v:.2f}" for t, v in series)
    return svg(474, title, desc, parts)
