"""Scheduling, censoring and quote-state regression tests on minimal examples."""

import itertools
import unittest

from study.archive import identical_prices
from study.diagnostics import aggregate, match, next_messages
from study.engine import (
    BOOKS,
    CUTOFF,
    PRIMARY,
    Contract,
    Event,
    Rule,
    clocks,
    discover,
    keep_first,
    trace,
)

LINE = Contract("example", 10_000_000, 0, -3)


def tick(at, k, cost):
    return Event(at, k, 1 / cost if cost else 0, None)


def prices(t=0, values=(0.48, 0.53, 0.54, 0.50, 0.53, 0.505)):
    return [tick(t, k, cost) for k, cost in enumerate(values)]


class ClockTests(unittest.TestCase):
    def test_identical_reports_preserve_change_clock(self):
        events = (
            prices()[:-1]
            + [tick(59000, k, c) for k, c in enumerate((0.48, 0.53, 0.54, 0.50, 0.53))]
            + [tick(61000, 5, 0.505)]
        )
        found = discover(LINE, events, comparisons=True)
        self.assertEqual(found[PRIMARY].ms, 61000)
        self.assertNotIn(Rule(since_change=True), found)

    def test_collision_or_withdrawal_ends_a_price_run(self):
        for lost in ([tick(1, 0, None)], [tick(1, 0, 0.48)] * 2, [tick(1, 0, 0.47)]):
            events = prices() + lost + [tick(2, 0, 0.48), tick(3, 0, 0.48)]
            last = list(clocks(events))[-1]
            self.assertEqual(last.stamp[0], 3)
            self.assertEqual(last.changed[0], 2)

    def test_age_rule_at_the_cover_clock(self):
        events = prices() + [tick(59000, 3, 0.50), tick(59000, 2, 0.54)]
        entry = discover(LINE, events)[PRIMARY]
        (regular,) = trace(entry, events, (60001,))
        (change,) = trace(entry, events, (60001,), since_change=True)
        self.assertIsNotNone(regular["net"])
        self.assertIsNone(change["net"])

    def test_batch_cannot_expose_a_transient_pair(self):
        opening = prices(values=(0.48, 0.53, 0.54, 0.53, 0.53, 0.505))
        for batch in itertools.permutations([tick(1, 3, 0.50), tick(1, 0, 0.52)]):
            self.assertFalse(discover(LINE, opening + list(batch)))

    def test_identical_and_conflicting_collisions_block_a_channel(self):
        for cost in (0.48, 0.51, None):
            rows = [tick(0, 0, cost)] + prices()
            self.assertFalse(discover(LINE, rows))
            self.assertEqual(discover(LINE, rows + [tick(1, 0, 0.48)])[PRIMARY].ms, 1)
            alternative = discover(LINE, identical_prices(rows))
            self.assertEqual(PRIMARY in alternative, cost == 0.48)

    def test_ingest_anomalies(self):
        for value in (float("nan"), float("inf"), -1, 0, 1.02):
            self.assertFalse(discover(LINE, [Event(0, 0, value, None)] + prices()[1:]))
        with self.assertRaises(ValueError):
            list(clocks([tick(5, 1, 0.50), tick(3, 2, 0.51)]))

    def test_age_and_cutoff_boundaries(self):
        for gap, eligible in ((59999, True), (60000, True), (60001, False)):
            self.assertEqual(
                PRIMARY in discover(LINE, prices()[:-1] + [tick(gap, 5, 0.505)]), eligible
            )
        self.assertTrue(discover(LINE, prices(LINE.start - CUTOFF)))
        self.assertFalse(discover(LINE, prices(LINE.start - CUTOFF + 1)))

    def test_unknown_update_remains_invalid(self):
        for value in (0, 1.01, float("nan")):
            rows = prices()[:-1] + [Event(1, 0, value, None), tick(2, 5, 0.505)]
            self.assertFalse(discover(LINE, rows))
            self.assertTrue(discover(LINE, rows + [tick(3, 0, 0.48)]))

    def test_omit_removes_event_clocks_as_well_as_prices(self):
        # A too-good fourth book ages out at 60,001. Only a fifth book ticks then.
        events = [tick(0, 6, 0.40), tick(0, 7, 0.61)] + prices(1) + [tick(60001, 8, 0.55)]
        choices = discover(LINE, events, comparisons=True)
        self.assertEqual(choices[PRIMARY].ms, 60001)
        self.assertNotIn(Rule(omit=BOOKS[4]), choices)
        self.assertEqual(choices[Rule(omit=BOOKS[3])].ms, 1)

    def test_alert_is_a_prefix_property(self):
        prefix = prices()
        with_future = prefix + [tick(1, 3, 0.60), tick(2, 0, None)]
        self.assertEqual(discover(LINE, prefix), discover(LINE, with_future))
        before = discover(LINE, prefix)[PRIMARY]
        self.assertEqual(trace(before, prefix, (0,)), trace(before, with_future, (0,)))

    def test_game_selection_independent_of_contract_order(self):
        options = [
            (LINE, 3),
            (LINE._replace(twice_line=3), 3),
            (LINE._replace(market=2, twice_line=0), 3),
            (LINE._replace(twice_line=-5), 4),
        ]
        for order in itertools.permutations(options):
            selected = {}
            for line, t in order:
                keep_first(selected, discover(line, prices(t)))
            self.assertEqual(selected[PRIMARY, LINE.game].contract, LINE)

    def test_stale_companion_invalidates_board(self):
        # A current selection does not make the opposite stale quote on its board current.
        rows = prices() + [tick(60000, 0, 0.48), tick(60000, 3, 0.50)]
        e = discover(LINE, rows)[PRIMARY]
        point = trace(e, rows, (60001,))[0]
        self.assertTrue(point["held"])
        self.assertFalse(point["current"])
        self.assertIsNone(point["cover"])

    def test_recovery_and_exact_checkpoint(self):
        rows = prices() + [tick(273, 3, 0.51), tick(674, 3, 0.50)]
        entry = discover(LINE, rows)[PRIMARY]
        a, b, c = trace(entry, rows, (272, 273, 674))
        self.assertEqual((a["held"], b["held"], c["held"]), (True, False, True))
        self.assertFalse(c["uninterrupted"])
        self.assertEqual(c["second_break_ms"], 273)
        self.assertEqual(b["cover"], BOOKS[2])
        self.assertEqual(a["net"], c["net"])
        self.assertFalse(c["refreshed"])

    def test_worse_cover_is_a_loss_not_missing(self):
        rows = prices() + [tick(1, 3, 0.59), tick(1, 5, 0.61)]
        entry = discover(LINE, rows)[PRIMARY]
        r = trace(entry, rows, (1,))[0]
        self.assertLess(r["net"], 0)
        self.assertEqual(r["exposed"], 0)
        self.assertTrue(r["cover_updated"])

    def test_no_cover_never_becomes_zero_profit(self):
        rows = prices() + [tick(2, 3, None), tick(2, 5, None)]
        entry = discover(LINE, rows)[PRIMARY]
        raw = trace(entry, rows, (2,))
        self.assertIsNone(raw[0]["net"])
        total = aggregate(raw)[0]
        self.assertIsNone(total["priced"])
        self.assertAlmostEqual(total["downside"], -100 * 0.48 / 0.98)

    def test_repeat_and_collision_are_distinct(self):
        rows = prices() + [tick(5, 3, 0.5), tick(10, 0, 0.48), tick(10, 0, 0.48)]
        e = discover(LINE, rows)[PRIMARY]
        a, b = next_messages(e, rows)
        self.assertEqual(a["status"], "ambiguous")
        self.assertEqual(b["status"], "same")
        self.assertFalse(trace(e, rows, (11,))[0]["refreshed"])

    def test_two_identical_resends_reset_clock(self):
        events = prices() + [tick(1, 0, 0.48), tick(2, 3, 0.50)]
        e = discover(LINE, events)[PRIMARY]
        a, b = trace(e, events, (1, 2))
        self.assertFalse(a["refreshed"])
        self.assertTrue(b["refreshed"])

    def test_match_uses_no_followup_for_selection(self):
        base = prices(values=(0.51, 0.53, 0.54, 0.50, 0.53, 0.505))
        events = base + prices(100_000)
        e = discover(LINE, events)[PRIMARY]
        extra = base + [tick(1, 0, 0.51), tick(2, 3, 0.50)] + prices(100_000)
        self.assertEqual(match(e, events)["control_ms"], 0)
        self.assertEqual(match(e, extra)["control_ms"], 0)
        self.assertEqual(match(e, extra)["control_new"], 2)
        self.assertIsNone(match(e, prices(100_000))["control_ms"])
