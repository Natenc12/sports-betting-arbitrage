"""Draw the README slopegraph for player pairs whose two games share one archive ID.

python3 -m audit.figure writes reversal.svg beside this file.
python3 -m audit.figure --check exits with status 1 if that file is stale.
"""

import argparse
import sys
from html import escape
from pathlib import Path
from xml.etree import ElementTree

from . import score

OUT = Path(__file__).with_name("reversal.svg")
WIDTH, HEIGHT = 860, 412
LEFT, RIGHT = 253, 607
TOP, BOTTOM = 92, 344
LIGHT = {"bg": "#f7f7f0", "ink": "#123837", "muted": "#425f5d", "grid": "#c7d4cd",
         "teal": "#00665f", "rust": "#a63d1d"}
DARK = {"bg": "#0d1117", "ink": "#e6edf3", "muted": "#9db0ad", "grid": "#2e3b3a",
        "teal": "#4cc2b3", "rust": "#f0916c"}
STYLE = (
    "@media (max-width: 580px){.standard{display:none}.compact{display:inline}}"
    "@media (prefers-color-scheme: dark){"
    + "".join(f".f-{k}{{fill:{v}}}.s-{k}{{stroke:{v}}}" for k, v in DARK.items())
    + "}"
)


def text(x, y, value, size, color="ink", anchor="start", *, bold=False, serif=False,
         spacing=0, halo=False):
    font = "Georgia,serif" if serif else "Arial,sans-serif"
    extra = f' letter-spacing="{spacing}"' if spacing else ""
    cls = f"f-{color}"
    if halo:
        cls += " s-bg"
        extra += (f' stroke="{LIGHT["bg"]}" stroke-width="6" stroke-linejoin="round"'
                  ' paint-order="stroke"')
    return (f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" font-size="{size}" '
            f'fill="{LIGHT[color]}" font-family="{font}" '
            f'font-weight="{"bold" if bold else "normal"}" text-anchor="{anchor}"{extra}>'
            f"{escape(str(value))}</text>")


def line(d, color, width=1.0):
    return (f'<path class="s-{color}" d="{d}" stroke="{LIGHT[color]}" stroke-width="{width}" '
            'fill="none" stroke-linecap="round"/>')


def layouts(standard, compact):
    """Share the plot geometry and swap in fewer, larger words below 580 pixels."""
    return "\n".join(['<g class="standard">', *standard, "</g>",
                      '<g class="compact" display="none">', *compact, "</g>"])


def render(rows=None):
    rows = score.read() if rows is None else rows
    same = [(a, b) for a, b in score.pairs(rows) if a.game_id == b.game_id]
    s = score.summarize(same)
    if not s.n:
        raise ValueError("No player pairs share an archive game ID")
    games = len({(a.box_id, b.box_id) for a, b in same})
    players = len({b.player_id for _, b in same})

    def y(pct):
        if not 50 <= pct <= 80:
            raise ValueError("Check the plot range before drawing a different sample")
        return BOTTOM - (pct - 50) * (BOTTOM - TOP) / 30

    title = "How often did the same two predictions get credit?"
    desc = [f"{s.n:,} hitter comparisons across {games} pairs of games with reused IDs.",
            "The vertical scale runs from 50% to 80% correct."]
    parts = [
        f'<rect class="f-bg" width="{WIDTH}" height="{HEIGHT}" fill="{LIGHT["bg"]}"/>',
        line(f"M0 2H{WIDTH}", "teal", 4),
    ]
    desktop, mobile = [], []
    for x, heading, source in ((LEFT, "Archive grades", "SmartStake"),
                               (RIGHT, "Box scores", "Retrosheet")):
        desktop.extend([text(x, 42, heading, 25, anchor="middle", bold=True),
                        text(x, 67, source, 17, "muted", "middle")])
        mobile.append(text(x, 56, heading, 34, anchor="middle", bold=True))
    for pct in range(50, 81, 10):
        parts.append(line(f"M{LEFT} {y(pct)} H{RIGHT}", "grid"))
        desktop.append(text(LEFT + 12, y(pct) - 6, f"{pct}%", 14, "muted", halo=True))
    for x in (LEFT, RIGHT):
        parts.append(line(f"M{x} {TOP} V{BOTTOM}", "grid", 2))
    for label, short, color, a, b in (
        ("Repeat yesterday", "Repeat", "rust", s.repeat_archive, s.repeat_box),
        ("Always predict a hit", "Always hit", "teal", s.yes_archive, s.yes_box),
    ):
        p, q = 100 * a / s.n, 100 * b / s.n
        desc.append(f"{label} scores {p:.1f}% with SmartStake and {q:.1f}% with Retrosheet.")
        parts.append(line(f"M{LEFT} {y(p):.2f}L{RIGHT} {y(q):.2f}", color, 5))
        for x, pct, side, dx in ((LEFT, p, "end", -22), (RIGHT, q, "start", 22)):
            cy = y(pct)
            parts.append(f'<circle class="f-{color} s-bg" cx="{x}" cy="{cy:.2f}" r="9" '
                         f'fill="{LIGHT[color]}" stroke="{LIGHT["bg"]}" stroke-width="3"/>')
            desktop.extend([text(x + dx, cy, f"{pct:.1f}%", 33, color, side, bold=True),
                            text(x + dx, cy + 24, label, 19, color, side, bold=True)])
            mobile.extend([text(x + dx, cy, f"{pct:.1f}%", 45, color, side, bold=True),
                           text(x + dx, cy + 34, short, 29, color, side, bold=True)])
    desktop.append(text(430, 386, f"{s.n:,} comparisons with reused IDs   ·   {games} pairs of games   ·   {players} hitters",
                        18, "muted", "middle"))
    mobile.append(text(430, 389, f"{s.n:,} comparisons with reused game IDs", 28, "muted", "middle"))
    parts.append(layouts(desktop, mobile))
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title>',
        f'<desc id="desc">{escape(" ".join(desc))}</desc>',
        f"<style>{STYLE}</style>",
        *parts, "</svg>", "",
    ])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true",
                        help="compare a fresh render with reversal.svg without writing")
    args = parser.parse_args(argv)
    drawing = render()
    ElementTree.fromstring(drawing)
    data = drawing.encode("utf-8")
    if args.check:
        if not OUT.is_file() or OUT.read_bytes() != data:
            print("reversal.svg is missing or stale. Run python3 -m audit.figure", file=sys.stderr)
            return 1
        print("reversal.svg matches the data")
        return 0
    OUT.write_bytes(data)
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
