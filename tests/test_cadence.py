"""Five-second baseline: boundaries, failed and silent updates, lookahead and the paired totals."""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import replay
from study import cadence
from study.cadence import (
    EXPECTED,
    GAP_MS,
    LOOKBACK_MS,
    Window,
    alert_window,
    analyse,
    compare,
    game_row,
    scan,
    verify,
    windows_before,
)
from study.diagnostics import new_reports
from study.engine import PRIMARY, Contract, Event, discover, trace

FIRST, SECOND = 0, 3  # book 0 home side and book 1 away side
OTHER = 4  # a third book that never enters the selected boards


def tick(at, k, cost):
    return Event(at, k, 1 / cost if cost else 0, None)


def boards(t, first=0.50, second=0.50):
    """Both selected books with consistent two-sided boards at time t."""
    return [tick(t, 0, first), tick(t, 1, 0.55), tick(t, 2, 0.55), tick(t, 3, second)]


def one(events, at=0):
    (window,) = scan(events, FIRST, SECOND, at, at)
    return window


class BoundaryTests(unittest.TestCase):
    def test_window_includes_its_end_and_excludes_its_start(self):
        self.assertFalse(one(boards(0)).first_new)
        self.assertTrue(one(boards(0) + [tick(5000, FIRST, 0.50)]).first_new)
        self.assertFalse(one(boards(0) + [tick(5001, FIRST, 0.50)]).first_new)

    def test_still_good_follows_the_inclusive_age_limit(self):
        # Boards last reported at 0. The window starting at t ends when they are t + 5 s old.
        for start, good in ((54999, True), (55000, True), (55001, False)):
            events = boards(0) + [tick(start, OTHER, 0.5)]
            window = one(events, start)
            self.assertEqual(
                (window.first_good, window.second_good), (good, good), start
            )
            self.assertFalse(window.both_new)

    def test_stale_board_or_companion_is_ineligible(self):
        self.assertEqual(
            scan(boards(0) + [tick(60001, OTHER, 0.5)], 0, 3, 60001, 60001), []
        )
        refreshed = [tick(61000, k, c) for k, c in ((0, 0.50), (2, 0.55), (3, 0.50))]
        # The companion of the first selection is still from time 0.
        self.assertEqual(scan(boards(0) + refreshed, FIRST, SECOND, 61000, 61000), [])

    def test_windows_do_not_overlap(self):
        clocks = (1000, 4999, 5000, 7000, 9999, 10000, 14000)
        events = boards(0) + [tick(t, OTHER, 0.5) for t in clocks]
        found = scan(events, FIRST, SECOND, 0, 20000)
        self.assertEqual([w.anchor for w in found], [0, 5000, 10000])

    def test_lookback_and_gap_bounds(self):
        alert = 10_000_000
        cases = (
            (alert - LOOKBACK_MS - 1, []),
            (alert - LOOKBACK_MS, [alert - LOOKBACK_MS]),
            (alert - GAP_MS, [alert - GAP_MS]),
            (alert - GAP_MS + 1, []),
        )
        for t, expected in cases:
            found = windows_before(boards(t), FIRST, SECOND, alert)
            self.assertEqual([w.anchor for w in found], expected, t)


class UpdateTests(unittest.TestCase):
    def test_failed_updates_are_neither_reports_nor_good_prices(self):
        for failed in ([tick(3000, FIRST, None)], [tick(3000, FIRST, 0.50)] * 2):
            window = one(boards(0) + failed)
            self.assertFalse(window.first_new)
            self.assertFalse(window.first_good)
            recovered = one(boards(0) + failed + [tick(4000, FIRST, 0.50)])
            self.assertTrue(recovered.first_new and recovered.first_good)

    def test_direction_of_a_new_report(self):
        for cost, good in ((0.48, True), (0.50, True), (0.52, False)):
            window = one(boards(0) + [tick(2000, FIRST, cost)])
            self.assertTrue(window.first_new)
            self.assertEqual(window.first_good, good, cost)

    def test_confirmed_needs_both_reports_and_both_prices(self):
        both = [tick(1000, FIRST, 0.50), tick(2000, SECOND, 0.50)]
        self.assertTrue(one(boards(0) + both).confirmed)
        self.assertFalse(one(boards(0) + both[:1]).confirmed)
        worse = one(boards(0) + both + [tick(4000, SECOND, 0.51)])
        self.assertTrue(worse.both_new)
        self.assertFalse(worse.confirmed)

    def test_reporting_pattern_filter(self):
        events = boards(0)
        for t, keys in (
            (10000, (FIRST,)),
            (20000, (SECOND,)),
            (30000, (FIRST, SECOND)),
        ):
            events += [tick(t, k, 0.50) for k in keys]
        found = scan(events, FIRST, SECOND, 10000, 30000, pattern=(True, False))
        self.assertEqual([w.anchor for w in found], [10000])
        self.assertEqual(one(events, 30000).pattern, (True, True))


class LookaheadTests(unittest.TestCase):
    def test_records_after_a_window_never_change_it(self):
        base = []
        for t in range(0, 200000, 20000):
            base += boards(t) + [
                tick(t + 3000, FIRST, 0.49),
                tick(t + 9000, OTHER, 0.5),
            ]
        cut = 100000
        original = [
            w for w in scan(base, FIRST, SECOND, 0, 200000) if w.anchor + 5000 < cut
        ]
        self.assertTrue(original)
        later = [e for e in base if e.ms < cut] + [
            tick(cut, FIRST, None),
            tick(cut + 1, SECOND, 0.40),
            tick(cut + 2, FIRST, 0.40),
            tick(cut + 2, FIRST, 0.41),
        ]
        changed = [
            w for w in scan(later, FIRST, SECOND, 0, 200000) if w.anchor + 5000 < cut
        ]
        self.assertEqual(changed, original)


class AlertTests(unittest.TestCase):
    LINE = Contract("example", 10_000_000, 0, -3)
    OPENING = tuple(
        tick(0, k, c) for k, c in enumerate((0.48, 0.53, 0.54, 0.50, 0.53, 0.505))
    )

    def test_alert_window_matches_the_replay(self):
        entry = discover(self.LINE, self.OPENING)[PRIMARY]
        scenarios = (
            [],
            [tick(2000, entry.first, 0.48)],
            [tick(1000, entry.first, 0.48), tick(4000, entry.second, 0.50)],
            [tick(1000, entry.first, 0.48), tick(4000, entry.second, 0.51)],
            [tick(1000, entry.second, None), tick(3000, entry.first, 0.47)],
        )
        for later in scenarios:
            events = [*self.OPENING, *later]
            window = alert_window(entry, events)
            (path,) = trace(entry, events, (5000,))
            self.assertEqual(window.pair_good, path["current"])
            self.assertEqual(window.confirmed, path["refreshed"])
            self.assertEqual(
                window.first_new + window.second_new,
                new_reports(entry, events, entry.ms),
            )


class SummaryTests(unittest.TestCase):
    def test_paired_totals_by_game(self):
        def w(first_new, second_new, good):
            return Window(
                0, 0.5, 0.5, False, False, first_new, second_new, good, good, True
            )

        quiet = Window(0, 0.5, 0.5, True, False)
        windows = [
            w(True, False, True),
            w(True, True, True),
            w(False, True, False),
            w(False, False, True),
        ]
        rows = [
            game_row("a", 10000, quiet, windows),
            game_row(
                "b",
                10000,
                Window(0, 0.5, 0.5, True, False, True, False, True, True),
                [],
            ),
        ]
        self.assertEqual(rows[0]["earliest_s"], 10.0)
        result = compare(rows)
        self.assertEqual(
            (result["used"], result["missing"], result["windows"]), (1, ["b"], 4)
        )
        prices, both, good, confirmed = result["outcomes"]
        self.assertEqual((prices["units"], prices["observed"]), (2, 0))
        self.assertAlmostEqual(prices["expected"], 1.0)
        self.assertAlmostEqual(prices["mean"], 0.5)
        self.assertAlmostEqual(both["expected"], 0.25)
        self.assertAlmostEqual(good["expected"], 0.75)
        self.assertAlmostEqual(confirmed["expected"], 0.25)
        self.assertAlmostEqual(confirmed["difference"], -0.25)

    def test_no_baseline_anywhere(self):
        result = compare([game_row("a", 0, Window(0, 0.5, 0.5, False, False), [])])
        self.assertEqual(result["used"], 0)
        self.assertIsNone(result["outcomes"][0]["mean"])
        self.assertIsNone(result["outcomes"][0]["pooled"])


class ExtractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.computed = replay.compute()
        _, cls.entries, cls.tables, cls.observed, cls.tapes = cls.computed
        cls.alerts, cls.windows, cls.rows = analyse(cls.entries, cls.tapes)

    def test_alerts_reproduce_the_original_controls(self):
        self.assertEqual(
            verify(self.entries, self.tables, self.observed, self.alerts), EXPECTED
        )

    def test_windows_respect_bounds_spacing_and_pattern(self):
        for entry in self.entries:
            game = entry.contract.game
            for name in ("broad", "pattern"):
                found = self.windows[name, game]
                anchors = [w.anchor for w in found]
                self.assertTrue(all(w.closed for w in found))
                self.assertTrue(
                    all(
                        entry.ms - LOOKBACK_MS <= t <= entry.ms - GAP_MS
                        for t in anchors
                    )
                )
                for i, start in enumerate(anchors[1:]):
                    self.assertGreaterEqual(start - anchors[i], 5000)
            pattern = self.alerts[game].pattern
            self.assertTrue(
                all(w.pattern == pattern for w in self.windows["pattern", game])
            )

    def test_published_baseline_by_game_and_in_total(self):
        # Broad windows, first new, second new, both new, still good, pattern windows,
        # alert prices reporting. Values are the tables in docs/cadence.md.
        published = {
            "m~39852b0b": (1, 0, 0, 0, 1, 1, 0),
            "m~f7aecf96": (0, 0, 0, 0, 0, 0, 0),
            "m~0a323381": (5, 0, 3, 0, 5, 0, 0),
            "m~abfcf07a": (23, 0, 9, 0, 21, 9, 0),
            "m~6476d5be": (0, 0, 0, 0, 0, 0, 1),
            "m~d036cc01": (0, 0, 0, 0, 0, 0, 0),
            "m~7d21e2ff": (39, 18, 2, 0, 34, 17, 0),
            "m~9da8e750": (0, 0, 0, 0, 0, 0, 0),
            "m~9485478d": (0, 0, 0, 0, 0, 0, 1),
            "m~53ff20db": (5, 0, 0, 0, 5, 1, 0),
            "m~194f0e5b": (2, 0, 0, 0, 1, 0, 0),
            "m~7bb3b8e8": (0, 0, 0, 0, 0, 0, 0),
        }
        broad = {r["game"]: r for r in self.rows["broad"]}
        pattern = {r["game"]: r for r in self.rows["pattern"]}
        self.assertEqual(set(broad), set(published))
        for game, counts in published.items():
            r = broad[game]
            found = (
                r["windows"],
                r["first_new_count"],
                r["second_new_count"],
                r["both_new_count"],
                r["pair_good_count"],
                pattern[game]["windows"],
                r["alert_first_new"] + r["alert_second_new"],
            )
            self.assertEqual(found, counts, game)
        padres = pattern["m~7d21e2ff"]
        self.assertEqual(
            (padres["first_new_count"], padres["second_new_count"]), (15, 0)
        )

        b, p = compare(self.rows["broad"]), compare(self.rows["pattern"])
        self.assertEqual(
            (b["used"], b["windows"], p["used"], p["windows"]), (6, 75, 4, 28)
        )
        self.assertEqual(
            set(b["missing"]), {g for g, c in published.items() if not c[0]}
        )
        units = [(o["observed"], o["units"]) for o in b["outcomes"]]
        self.assertEqual(units, [(0, 12), (0, 6), (6, 6), (0, 6)])
        units = [(o["observed"], o["units"]) for o in p["outcomes"]]
        self.assertEqual(units, [(0, 8), (0, 4), (4, 4), (0, 4)])

        prices, both, good, confirmed = b["outcomes"]
        self.assertAlmostEqual(prices["expected"], 20 / 39 + 9 / 23 + 3 / 5)
        self.assertAlmostEqual(prices["mean"], (20 / 39 + 9 / 23 + 3 / 5) / 12)
        self.assertAlmostEqual(prices["median"], 9 / 92)
        self.assertEqual(prices["low"], 0)
        self.assertAlmostEqual(prices["high"], 3 / 10)
        self.assertAlmostEqual(prices["pooled"], 32 / 150)
        self.assertAlmostEqual(good["expected"], 34 / 39 + 21 / 23 + 1 + 1 + 1 / 2 + 1)
        self.assertEqual((both["expected"], confirmed["expected"]), (0, 0))
        rounded = [round(o["expected"], 3) for o in p["outcomes"]]
        self.assertEqual(rounded, [1.216, 0, 3.66, 0])

    def test_command_prints_verified_counts_and_both_baselines(self):
        buffer = io.StringIO()
        with (
            patch.object(replay, "compute", return_value=self.computed),
            redirect_stdout(buffer),
        ):
            cadence.main(["--game", "M~6476D5BE"])
        text = buffer.getvalue()
        self.assertIn("Verified 810,060 messages in 22 games, 12 primary alerts", text)
        self.assertIn("2 of 24 prices had a new report", text)
        self.assertEqual(text.count("| Independently confirmed pairs | 0 of "), 2)
        self.assertIn("Game m~6476d5be.", text)


if __name__ == "__main__":
    unittest.main()
