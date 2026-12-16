"""Replay checks for the reserved NBA order files.

SyntheticFiles runs on a small example computed by hand. RecordedFiles runs the same
mutation checks on disposable copies of the four required files in investigation/orders.
"""

import contextlib
import csv
import io
import shutil
import tempfile
import unittest
from decimal import Decimal as D
from pathlib import Path

from investigation import nba

TICK = D("0.001")

# S01 fails to open on price. S02 covers on the first try with the alert's other contract.
# S03 fails on depth, finds nothing at 45 ms, meets a stale quote and covers on try 4 with a
# substitute line.
SYNTHETIC = {
    "signals": [
        nba.HEADERS["signals"],
        "S01,nba-tst-one-2026-11-02,2026-11-02,east,total,5,0.05,1,210.5,0.40,2,211.5,0.55,100,105",
        "S02,nba-tst-two-2026-11-02,2026-11-02,east,margin,5,0.05,3,-3.5,0.62,4,2.5,0.35,110,108",
        "S03,nba-tst-six-2026-11-24,2026-11-24,late,total,7,0.05,10,220.5,0.15,11,221.5,0.82,112,110",
    ],
    "offers": [
        nba.HEADERS["offers"],
        "S02,10,3,-3.5,0.62",
        "S02,10,5,-4.5,0.63",
        "S03,10,11,221.5,0.82",
        "S03,10,12,222.5,0.85",
        "S03,70,12,222.5,0.88",
        "S03,70,13,223.5,0.90",
        "S03,105,11,221.5,0.93",
        "S03,105,12,222.5,0.91",
    ],
    "attempts": [
        nba.HEADERS["attempts"],
        "S01,0,1,0,5,0.40,valid,0.41,5",
        "S02,0,4,0,5,0.35,valid,0.35,5",
        "S02,1,3,10,15,0.62,valid,0.61,5",
        "S03,0,10,0,5,0.15,valid,0.15,7",
        "S03,1,11,10,15,0.82,valid,0.82,4",
        "S03,3,12,70,75,0.88,stale,,",
        "S03,4,12,105,110,0.91,valid,0.90,7",
    ],
    "results": [
        nba.HEADERS["results"],
        "S01,0,0,0,0,0.0000000000,0.0000000000",
        "S02,1,1,1,0,4.9657750000,0.0092250000",
        "S03,1,1,4,1,7.4932900000,-0.5282900000",
    ],
}


def load(folder, name):
    with (folder / f"{name}.csv").open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def save(folder, name, rows):
    with (folder / f"{name}.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, nba.HEADERS[name].split(","), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def row_of(rows, **match):
    (row,) = [r for r in rows if all(r[k] == str(v) for k, v in match.items())]
    return row


def by_position(rows):
    rows.sort(key=lambda r: (r["signal"], int(r["decision_ms"]), int(r["contract"])))


class Mutations:
    """Each change goes into a disposable copy and must fail on the signal it touches."""

    source = None
    signals = ()

    def copy(self, **changes):
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder)
        for name in nba.HEADERS:
            shutil.copy(self.source / f"{name}.csv", folder)
        for name, change in changes.items():
            rows = load(folder, name)
            change(rows)
            save(folder, name, rows)
        return folder

    def rejects(self, folder, *fragments):
        with self.assertRaises(ValueError) as caught:
            nba.replay(folder)
        for fragment in fragments:
            self.assertIn(fragment, str(caught.exception))

    def covered(self, fits=lambda s: True):
        return next(s for s in self.signals if s.covered and fits(s))

    def test_unchanged_copy_replays_identically(self):
        self.assertEqual(nba.replay(self.copy()), self.signals)

    def test_thinner_book_flips_a_cover(self):
        s = self.covered()

        def thin(rows):
            row_of(rows, signal=s.key, slot=s.slot)["depth"] = str(s.quantity - 1)

        self.rejects(self.copy(attempts=thin), s.key, "covered")

    def test_lower_limit_flips_a_cover(self):
        s = self.covered(lambda s: s.quantity * (s.cover.ask - TICK) >= 1)
        a, limit = s.cover, str(s.cover.ask - TICK)

        def offer(rows):
            row_of(rows, signal=s.key, decision_ms=a.decision, contract=a.contract)[
                "price"
            ] = limit

        def attempt(rows):
            row_of(rows, signal=s.key, slot=a.slot)["limit"] = limit

        self.rejects(self.copy(offers=offer, attempts=attempt), s.key, "covered")

    def test_better_venue_state_flips_a_failure(self):
        s, a = next((s, a) for s in self.signals for a in s.attempts if a.failures)

        def improve(rows):
            row = row_of(rows, signal=s.key, slot=a.slot)
            row.update(book="valid", ask=str(a.limit), depth=str(s.quantity))

        self.rejects(self.copy(attempts=improve), s.key)

    def test_quantity_change_breaks_the_sizing_rule(self):
        s = self.signals[0]

        def grow(rows):
            row_of(rows, signal=s.key)["quantity"] = str(s.quantity + 1)

        self.rejects(self.copy(signals=grow), s.key, "quantity")

    def test_later_cover_decision(self):
        s = self.covered()
        a = s.cover

        def later(rows):
            row = row_of(rows, signal=s.key, slot=a.slot)
            row.update(decision_ms=str(a.decision + 1), arrival_ms=str(a.arrival + 1))

        self.rejects(self.copy(attempts=later), s.key, f"slot {a.slot}")

    def test_cheaper_eligible_quote(self):
        s = self.covered(lambda s: s.quantity * (s.cover.limit - TICK) >= 1)
        a, game = s.cover, [t for t in self.signals if t.game == s.game]
        used = [k for t in game for k in t.legs]
        used += [c for t in game for _, quotes in t.looks for c, *_ in quotes]
        new = str(max(used) + 1)
        row = {"signal": s.key, "decision_ms": str(a.decision), "contract": new}
        row.update(line=str(a.line), price=str(a.limit - TICK))

        def add(rows):
            rows.append(row)
            by_position(rows)

        self.rejects(self.copy(offers=add), s.key, f"slot {a.slot}", f"contract {new}")

    def test_dropped_failed_order(self):
        s, a = next((s, a) for s in self.signals for a in s.attempts if a.failures)

        def drop(rows):
            rows.remove(row_of(rows, signal=s.key, slot=a.slot))

        self.rejects(
            self.copy(attempts=drop), s.key, f"slot {a.slot}", "does not record"
        )

    def test_quote_after_the_last_look(self):
        s = self.covered()
        a, late = s.cover, s.looks[-1][0] + 2 * nba.LAG + nba.WAIT
        row = {"signal": s.key, "decision_ms": str(late), "contract": str(a.contract)}
        row.update(line=str(a.line), price=str(a.limit))

        def add(rows):
            rows.append(row)
            by_position(rows)

        self.rejects(self.copy(offers=add), s.key, "no look")

    def test_line_that_leaves_a_score_unpaid(self):
        first = load(self.source, "offers")[0]
        s = next(t for t in self.signals if t.key == first["signal"])
        side, line, _ = s.legs[s.first]
        step = D(2) if line else D("1.5")
        bad = line - step if side == "above" else line + step

        def move(rows):
            rows[0]["line"] = str(bad)

        self.rejects(self.copy(offers=move), s.key, "unpaid")

    def test_wrong_expected_net(self):
        s = self.covered()

        def nudge(rows):
            row = row_of(rows, signal=s.key)
            row["net"] = str(D(row["net"]) + D("1E-10"))

        self.rejects(self.copy(results=nudge), s.key, "net")

    def test_wrong_expected_slot(self):
        s = self.covered()

        def shift(rows):
            row_of(rows, signal=s.key)["slot"] = str(s.slot % nba.TRIES + 1)

        self.rejects(self.copy(results=shift), s.key, "slot")

    def test_final_scores_cannot_change_decisions(self):
        def swap(rows):
            for row in rows:
                row["home"], row["away"] = row["away"], row["home"]

        def decisions(signals):
            return [(s.looks, s.attempts, s.net) for s in signals]

        changed = nba.replay(self.copy(signals=swap))
        self.assertEqual(decisions(changed), decisions(self.signals))
        self.assertEqual(
            [s.score[::-1] for s in changed], [s.score for s in self.signals]
        )

    def test_windows_line_endings(self):
        folder = self.copy()
        path = folder / "attempts.csv"
        path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        self.rejects(folder, "LF")


class SyntheticFiles(Mutations, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = Path(tempfile.mkdtemp())
        cls.addClassCleanup(shutil.rmtree, cls.source)
        for name, lines in SYNTHETIC.items():
            (cls.source / f"{name}.csv").write_bytes(("\n".join(lines) + "\n").encode())
        cls.signals = nba.replay(cls.source)

    def test_three_paths_by_hand(self):
        missed, first, retried = self.signals
        self.assertFalse(missed.opened)
        self.assertEqual(missed.attempts[0].failures, ("price",))
        self.assertEqual((missed.net, missed.initial, missed.actual), (0, 5, 0))

        self.assertEqual((first.slot, first.alternate), (1, False))
        self.assertEqual((first.spent, first.net), (D("4.965775"), D("0.009225")))
        self.assertEqual(first.net, first.margin)  # both alert limits filled
        self.assertTrue(first.double)
        self.assertEqual((first.initial, first.actual), (10, 10))

        self.assertEqual([ms for ms, _ in retried.looks], [10, 45, 70, 105])
        self.assertEqual(retried.looks[1][1], ())
        self.assertEqual(
            [(a.slot, a.limit, a.failures) for a in retried.attempts],
            [
                (0, D("0.15"), ()),
                (1, D("0.82"), ("depth",)),
                (3, D("0.88"), ("stale",)),
                (4, D("0.91"), ()),
            ],
        )
        self.assertEqual(
            (retried.slot, retried.alternate, retried.cover.arrival), (4, True, 110)
        )
        self.assertEqual((retried.spent, retried.net), (D("7.49329"), D("-0.52829")))
        self.assertEqual((retried.initial, retried.actual), (7, 14))

    def test_readable_views(self):
        text = nba.summary(self.signals)
        for fragment in (
            "not opened, price",
            "try 4, substitute",
            "Late panel",
            "-0.5190650",
            "depth (1), price (1) and stale (1)",
        ):
            self.assertIn(fragment, text)
        trace = nba.follow(self.signals[2])
        for fragment in (
            "failed on depth",
            "no eligible cover",
            "venue quote stale",
            "Covered on try 4 with a substitute contract",
            "The held position pays $14",
        ):
            self.assertIn(fragment, trace)

    def test_lines_and_scores(self):
        self.assertTrue(
            nba.covers("margin", D(0), D(0))
        )  # outright winners with no draw
        self.assertFalse(
            nba.doubles("margin", D("-0.5"), D("0.5"))
        )  # only a draw pays both
        self.assertTrue(nba.covers("total", D("210.5"), D("210.5")))
        self.assertTrue(nba.doubles("total", D("210.5"), D("211.5")))
        self.assertFalse(
            nba.covers("margin", D("1.5"), D("-0.5"))
        )  # a one-point win pays neither

    def test_scope_is_the_recorded_22(self):
        with self.assertRaisesRegex(ValueError, "expected 22"):
            nba.reconcile(self.signals)


class RecordedFiles(Mutations, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = nba.DEFAULT
        cls.signals = nba.replay(cls.source)

    def test_same_fixture_has_one_date_panel_and_score(self):
        for column, value in (
            ("home", "100"),
            ("day", "2026-11-28"),
            ("panel", "east"),
        ):
            with self.subTest(column=column):

                def inconsistent(rows, column=column, value=value):
                    row_of(rows, signal="S17")[column] = value

                self.rejects(self.copy(signals=inconsistent), "S17", column)

    def test_lakers_trace_preserves_the_full_fee_calculation(self):
        s = next(row for row in self.signals if row.key == "S16")
        trace = nba.follow(s)
        for amount in ("1.1163568500", "6.5260856500", "7.6424425000", "-0.6774425000"):
            self.assertIn(amount, trace)

    def test_headline(self):
        self.assertEqual(str(nba.verify()), "-2.0339283000")

    def test_groups(self):
        s = self.signals
        self.assertEqual([x.key for x in s], [f"S{i:02d}" for i in range(1, 23)])
        first = [x for x in s if x.slot == 1]
        retried = [x for x in s if x.slot > 1]
        self.assertEqual(
            (len(first), len(retried), sum(not x.opened for x in s)), (12, 7, 3)
        )
        self.assertEqual(sum(x.net for x in first), D("1.1126130"))
        self.assertEqual(sum(x.net for x in retried), D("-3.1465413"))
        self.assertEqual((len({x.game for x in s}), len({x.day for x in s})), (13, 10))

    def test_command_line(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            nba.main([])
        for fragment in ("-2.0339283", "+1.1126130", "-3.1465413", "S22"):
            self.assertIn(fragment, out.getvalue())
        with contextlib.redirect_stdout(io.StringIO()) as out:
            nba.main(["--signal", "S01"])
        self.assertIn("decide  buy k", out.getvalue())


if __name__ == "__main__":
    unittest.main()
