"""A basket across buyers in the same game has only one final score."""

import unittest
from fractions import Fraction

from investigation.matched_core import decomposition, selftest
from investigation.positions import lot_floor
from investigation.scores import Ticket


class PositionTests(unittest.TestCase):
    def test_the_worst_scores_for_two_buyers_can_disagree(self):
        h = Ticket("margin", ">", 0.5)
        a = Ticket("margin", "<", 0.5)
        first = [(h, 100, 4800), (a, 60, 2940)]
        other = [(h, 50, 2400), (a, 90, 4410)]
        self.assertEqual(lot_floor(first, 100), -1740)
        self.assertEqual(lot_floor(other, 100), -1810)
        self.assertEqual(lot_floor(first + other, 100), 450)
        cents = decomposition([(10_000, 4800)], [(6000, 2940)])
        self.assertEqual(cents["floor"], -1740)
        self.assertEqual(cents["balanced"], 180)
        self.assertEqual(cents["optimum"], Fraction(180))

    def test_validation(self):
        for bad in (
            [],
            [(Ticket("margin", ">", 0.5), -1, 1)],
            [(Ticket("total", "<", 0.5), 2, -1)],
        ):
            with self.assertRaises(ValueError):
                lot_floor(bad, 100)

    def test_fractional_upper_bound(self):
        self.assertTrue(selftest())
