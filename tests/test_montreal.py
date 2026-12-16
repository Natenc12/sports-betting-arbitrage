"""The four Vegas at Montreal prices through the exact proof, the ledger and both solvers."""

import io
import unittest
from contextlib import redirect_stdout
from fractions import Fraction as F

from investigation.montreal import (
    CONTROL,
    LABELS,
    OBSERVED,
    PRICES,
    SHARES,
    cost,
    hold,
    main,
    plan,
    published,
    quotes,
    reconstruct,
    solve,
    support,
    verify,
)

try:
    import numpy as np
except ImportError:
    np = None
else:
    from investigation.score_constraints import EPS


class StandardLibrary(unittest.TestCase):
    def test_stakes_fees_and_reserve(self):
        result = verify()
        self.assertEqual(
            [leg.stake for leg in result.legs],
            [F("16.56"), F("1.008"), F("28.08"), F("10.08")],
        )
        self.assertEqual(sum(leg.stake for leg in result.legs), F("55.728"))
        self.assertEqual(sum(leg.fee for leg in result.legs), F("1.9771344"))
        self.assertEqual(result.spend, F("57.7051344"))
        self.assertEqual((result.payout, result.reserve), (72, F("0.36")))
        self.assertEqual(result.net, F("13.9348656"))

    def test_changing_one_price_or_size_breaks_the_match(self):
        with self.assertRaises(ValueError):
            verify((F("0.231"),) + PRICES[1:])
        with self.assertRaises(ValueError):
            verify(shares=73)

    def test_hold_row_is_reconciled_separately(self):
        held = hold()
        self.assertEqual(held.filled, (LABELS[1],))
        self.assertEqual(held.spend, plan().legs[1].cost)
        self.assertEqual(held.net, F("-1.4176944"))
        self.assertEqual((held.repair_filled, held.repair_net), (3, F("-72.8355744")))
        with self.assertRaises(ValueError):
            hold(PRICES[:1] + (F("0.015"),) + PRICES[2:])

    def test_observations_open_at_the_quoted_prices(self):
        opening = quotes(0)
        self.assertEqual(tuple(q.ask for q in opening), PRICES)
        self.assertEqual([q.size for q in opening], [85, 375, 100, 75])
        self.assertEqual(quotes(5), opening)
        self.assertGreaterEqual(SHARES * min(PRICES), 1)
        self.assertLess((SHARES - 1) * min(PRICES), 1)

    def test_hold_and_repair_are_rebuilt_from_observations(self):
        held = reconstruct()
        self.assertEqual(held.filled, (LABELS[1],))
        self.assertEqual(held.spend, F("1.0576944"))
        self.assertEqual(held.net, F("-1.4176944"))
        self.assertEqual(held.repaired, (LABELS[0], LABELS[2]))
        self.assertEqual(held.repair_filled, 3)
        # Vegas filled with the ask at 0.24 but is charged its 0.31 limit.
        self.assertEqual(
            (cost(F("0.31")), cost(F("0.66"))), (F("23.09004"), F("48.32784"))
        )
        self.assertEqual(held.repair_spend, F("72.4755744"))
        self.assertEqual(held.repair_net, F("-72.8355744"))
        self.assertEqual(hold(), held)

    def test_no_fill_means_no_repair_or_reserve(self):
        books = dict(OBSERVED)
        books[1005] = (
            "price 0.31 187",
            "price 0.02 375",
            "price 0.66 85",
            "depth 0.13 50",
        )
        empty = reconstruct(observed=books)
        self.assertEqual(empty.filled, ())
        self.assertEqual(empty.repaired, ())
        self.assertEqual((empty.net, empty.repair_net, empty.repair_spend), (0, 0, 0))

    def test_missing_arrival_cannot_be_treated_as_a_fill(self):
        books = dict(OBSERVED)
        books[1005] = books[1005][:-1]
        with self.assertRaisesRegex(ValueError, "1005"):
            reconstruct(observed=books)

    def test_late_depth_does_not_create_a_repair(self):
        self.assertGreaterEqual(quotes(2015)[3].size, SHARES)
        self.assertNotIn(LABELS[3], reconstruct().repaired)

    def test_mutated_repair_offer_is_rejected_by_the_ledger(self):
        # 72 nine-goal shares at 1010 ms would add a fourth repair.
        books = dict(OBSERVED)
        books[1010] = books[1010][:3] + ("pass 0.13 72",)
        changed = reconstruct(observed=books)
        self.assertEqual(changed.repaired, (LABELS[0], LABELS[2], LABELS[3]))
        self.assertEqual(changed.repair_filled, 4)
        self.assertEqual(changed.repair_net, F("-10.6027344"))
        with self.assertRaises(ValueError):
            hold(observed=books)

    def test_mutated_repair_arrival_is_rejected_by_the_ledger(self):
        # A Vegas ask above the 0.31 repair limit at 2015 ms leaves two claims.
        books = dict(OBSERVED)
        books[2015] = ("pass 0.32 84",) + books[2015][1:]
        self.assertEqual(reconstruct(observed=books).repair_filled, 2)
        with self.assertRaises(ValueError):
            hold(observed=books)

    def test_mutated_ledger_repair_row_is_rejected(self):
        for name, value in (
            ("repair_floor", F("-72.8355743")),
            ("repair_filled", F(4)),
            ("floor", F("-1.4176943")),
        ):
            with self.subTest(name=name):
                row = published(1000)
                row[name] = value
                with self.assertRaises(ValueError):
                    hold(row=row)

    def test_recorded_status_must_recompute(self):
        books = dict(OBSERVED)
        books[1005] = books[1005][:3] + ("pass 0.13 50",)
        with self.assertRaises(ValueError):
            reconstruct(observed=books)

    def test_only_eight_goals_with_a_one_goal_margin_is_unreachable(self):
        self.assertEqual(support(), [[True] * 3, [True, False, True], [True] * 3])

    def test_network_flow_and_control(self):
        self.assertFalse(solve(PRICES).flow_fits)
        self.assertTrue(solve(CONTROL).flow_fits)

    def test_command_output(self):
        out = io.StringIO()
        with redirect_stdout(out):
            main()
        text = out.getvalue()
        for expected in (
            "57.7051344",
            "+13.9348656",
            "-1.4176944",
            "72.4755744",
            "-72.8355744",
        ):
            self.assertIn(expected, text)


@unittest.skipUnless(np is not None, "NumPy is required for the threshold solver")
class Solvers(unittest.TestCase):
    def test_actual_prices_need_all_four_claims(self):
        result = solve(PRICES)
        self.assertFalse(result.flow_fits)
        self.assertAlmostEqual(result.gap, 1 - float(plan().spend) / 72 / 0.995)
        self.assertEqual(result.tickets, LABELS)
        self.assertAlmostEqual(result.net, 13.9348656, places=6)

    def test_control_removes_the_opportunity_in_both_solvers(self):
        result = solve(CONTROL)
        self.assertTrue(result.flow_fits)
        self.assertLessEqual(result.gap, EPS)
        self.assertEqual((result.tickets, result.net), ((), None))

    def test_command_prints_the_control_certificate_it_computed(self):
        out = io.StringIO()
        with redirect_stdout(out):
            main()
        lines = {
            line[:20].strip(): line[20:].split() for line in out.getvalue().splitlines()
        }
        self.assertEqual(lines["Certificate legs"], ["4", "0"])
        self.assertEqual(lines["Certificate net"], ["+13.9348656", "none"])


if __name__ == "__main__":
    unittest.main()
