"""The readable NBA decision table and its per-row cross-checks."""

import tempfile
import unittest
from pathlib import Path

from investigation.decisions import table

ROOT = Path(__file__).resolve().parents[1]

# Three synthetic signals: a first-try cover, a retry onto a substitute and a failed opening.
FILES = {
    "signals": """signal,game,day,panel,axis,quantity,rate,a,a_line,a_limit,b,b_line,b_limit,home,away
S01,nba-lal-sas-2026-11-27,2026-11-27,east,total,5,0.02,1,220.5,0.45,2,221.5,0.52,110,111
S02,nba-bos-nyk-2026-11-28,2026-11-28,late,margin,5,0,4,-3.5,0.40,5,0,0.59,101,99
S03,nba-den-phx-2026-11-29,2026-11-29,late,total,5,0,7,230.5,0.30,8,231.5,0.30,120,115
""",
    "offers": """signal,decision_ms,contract,line,price
S01,10,2,221.5,0.52
S01,10,3,222.5,0.60
S02,10,5,0,0.62
S02,70,5,0,0.889
S02,70,6,2.5,0.70
""",
    "attempts": """signal,slot,contract,decision_ms,arrival_ms,limit,book,ask,depth
S01,0,1,0,5,0.45,valid,0.45,5
S01,1,2,10,15,0.52,valid,0.51,5
S02,0,4,0,5,0.40,valid,0.40,5
S02,1,5,10,15,0.62,valid,0.62,4
S02,3,6,70,75,0.70,valid,0.70,5
S03,0,7,0,5,0.30,valid,0.31,2
""",
    "results": """signal,opened,covered,slot,alternate,spent,net
S01,1,1,1,0,4.8997100000,0.0752900000
S02,1,1,3,1,5.5000000000,-0.5250000000
S03,0,0,0,0,0.0000000000,0.0000000000
""",
}

EXPECTED = """| Signal | Game | Axis × shares | Path | Cover | Net ($) |
| --- | --- | --- | --- | --- | ---: |
| S01 | 2026-11-27 LAL @ SAS | total × 5 | First try | Try 1, original at 0.52 | +0.07529 |
| S02 | 2026-11-28 BOS @ NYK | margin × 5 | Retry after size, no offer | Try 3, substitute at 0.70 | −0.525 |
| S03 | 2026-11-29 DEN @ PHX | total × 5 | Opening missed: price + size | — | 0 |"""

REAL = {
    name: (ROOT / "investigation" / "orders" / f"{name}.csv").read_text(
        encoding="utf-8"
    )
    for name in FILES
}


def build(directory, files=FILES, **changes):
    orders = Path(directory) / "investigation" / "orders"
    orders.mkdir(parents=True)
    for name, text in files.items():
        for old, new in changes.get(name, ()):
            text = text.replace(old, new)
        with (orders / f"{name}.csv").open("w", encoding="utf-8", newline="\n") as file:
            file.write(text)
    return Path(directory)


class DecisionTableTests(unittest.TestCase):
    def test_synthetic_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(table(build(directory)), EXPECTED)

    def assertFailsOn(self, cases, files=FILES):
        for signal, changes in cases.items():
            error = self.assertRaisesRegex(ValueError, f"^{signal}:")
            with (
                self.subTest(signal),
                tempfile.TemporaryDirectory() as directory,
                error,
            ):
                table(build(directory, files, **changes))

    def test_one_changed_input_fails_on_that_signal(self):
        self.assertFailsOn(
            {
                # The opening limit no longer matches the cheaper alert price.
                "S01": {"signals": [("220.5,0.45", "220.5,0.44")]},
                "S02": {"results": [("S02,1,1,3,1", "S02,1,1,3,0")]},
                "S03": {
                    "results": [
                        (
                            "S03,0,0,0,0,0.0000000000,0.0000000000",
                            "S03,0,0,0,0,0.0000000000,0.0100000000",
                        )
                    ]
                },
            }
        )

    def test_invalid_trigger_fails(self):
        cases = {
            "S01": [("total,5,0.02", "total,7,0.02")],  # 7 is not the smallest size
            "S02": [("0,0.59,101", "0,0.62,101")],  # no margin after the reserve
            "S03": [("total,5,0,7", "total,3,0,7")],  # under the 5-share minimum
        }
        for signal, changes in cases.items():
            error = self.assertRaisesRegex(ValueError, rf"\({signal}\): ")
            with (
                self.subTest(signal),
                tempfile.TemporaryDirectory() as directory,
                error,
            ):
                table(build(directory, signals=changes))

    def test_offsetting_spend_and_net_fails(self):
        # Net still equals payout minus spent minus reserve, but the charges are wrong.
        self.assertFailsOn(
            {
                "S01": {
                    "results": [
                        (
                            "S01,1,1,1,0,4.9628750000,0.0121250000",
                            "S01,1,1,1,0,4.9728750000,0.0021250000",
                        )
                    ]
                }
            },
            REAL,
        )

    def test_order_and_offers_shifted_one_ms_fail(self):
        # Decision and arrival stay 5 ms apart, but no look happens at 46 ms.
        self.assertFailsOn(
            {
                "S16": {
                    "attempts": [("S16,2,215,45,50,", "S16,2,215,46,51,")],
                    "offers": [("S16,45,", "S16,46,")],
                }
            },
            REAL,
        )

    def test_only_one_score_can_apply_to_all_orders_in_a_game(self):
        from investigation import nba

        signals = nba.replay()
        memphis = [s for s in signals if s.key in {"S04", "S05", "S06"}]
        utah = [s for s in signals if s.key in {"S18", "S19"}]
        # The two Utah totals cannot both win twice at a single score.
        # Memphis cannot both win by one and have the game total an even 230.
        self.assertEqual(nba._game_bounds(utah), (21, 36))
        self.assertEqual(nba._game_bounds(memphis), (22, 34))
        self.assertEqual(nba._game_bounds(signals), (133, 232))
        self.assertEqual(sum(s.payout * (1 + s.double) for s in signals), 243)

    def test_published_table_is_in_orders_readme(self):
        readme = (ROOT / "investigation" / "orders" / "README.md").read_text(
            encoding="utf-8"
        )
        self.assertIn(table(ROOT), readme)


if __name__ == "__main__":
    unittest.main()
