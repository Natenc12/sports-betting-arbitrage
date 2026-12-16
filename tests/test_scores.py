"""Exact payoff cells, small manual examples and a finite brute-force cross-check."""

import unittest
from itertools import combinations

from investigation.scores import (
    MONTREAL,
    INF,
    Ticket,
    away_margin,
    cells,
    pays,
    payoff_floor,
    witness,
)

BASKET = [
    Ticket("margin", ">", 1.5),  # home wins by 2+
    away_margin(">", 1.5),  # away wins by 2+
    Ticket("total", "<", 3.5),  # total 3 or fewer
    Ticket("total", ">", 4.5),  # total 5 or more
]


def vec(tickets, score):
    return tuple(pays(t, *score) for t in tickets)


class TestBasket(unittest.TestCase):
    def test_montreal_case_requires_every_claim(self):
        self.assertEqual(payoff_floor(MONTREAL)[0], 1)
        self.assertIsNone(witness((-1, 1), (8, 8)))
        self.assertEqual(vec(MONTREAL, (4, 4)), (0, 0, 0, 0))
        for sub in combinations(MONTREAL, 3):
            self.assertEqual(payoff_floor(sub)[0], 0)

    def test_hand_trace_of_all_nine_cells(self):
        # margin cells (-inf,-2], [-1,1], [2,inf)  x  total cells (-inf,3], [4,4], [5,inf)
        self.assertEqual(
            [s for _, _, s in cells(BASKET)],
            [(0, 2), (1, 3), (2, 4), (1, 0), None, (3, 2), (2, 0), (3, 1), (4, 2)],
        )
        self.assertEqual(payoff_floor(BASKET), (1, (1, 0)))

    def test_no_proper_subset_is_guaranteed(self):
        for r in (1, 2, 3):
            for sub in combinations(BASKET, r):
                floor, score = payoff_floor(sub)
                self.assertEqual((floor, vec(sub, score)), (0, (0,) * r))

    def test_guarantee_comes_only_from_joint_restrictions(self):
        self.assertIsNone(witness((-1, 1), (4, 4)))  # the all-lose box has no score
        self.assertEqual(
            vec(BASKET, (2, 2)), (0, 0, 0, 0)
        )  # counterexample if ties allowed
        self.assertTrue(
            all((4 + m) % 2 for m in (-1, 1))
        )  # margin +-1, total 4: home = x.5

    def test_moving_one_line_breaks_the_guarantee(self):
        wider_total = BASKET[:3] + [
            Ticket("total", ">", 5.5)
        ]  # totals 4 and 5 both lose
        self.assertEqual(payoff_floor(wider_total), (0, (3, 2)))
        wider_margin = [Ticket("margin", ">", 2.5), away_margin(">", 2.5)] + BASKET[2:]
        self.assertEqual(
            payoff_floor(wider_margin), (0, (3, 1))
        )  # even margin fits total 4

    def test_contrast_pair_guaranteed_by_no_tie_alone(self):
        self.assertEqual(
            payoff_floor([Ticket("margin", ">", 0.5), away_margin(">", 0.5)])[0], 1
        )


class TestCells(unittest.TestCase):
    def test_unbounded_and_empty_cells(self):
        self.assertEqual(witness((2, INF), (5, INF)), (4, 2))
        self.assertEqual(witness((-INF, -2), (-INF, 3)), (0, 2))
        self.assertEqual(witness((-INF, INF), (-INF, INF)), (1, 0))
        self.assertIsNone(witness((7, INF), (-INF, 6)))  # margin cannot exceed total
        self.assertIsNone(
            witness((-INF, INF), (-INF, 0))
        )  # total 0 is only the 0-0 tie
        self.assertIsNone(witness((0, 0), (-INF, INF)))  # tie-only margin cell

    def test_bounded_brute_force_agrees(self):
        grid = [(h, a) for h in range(16) for a in range(16) if h != a]
        for tickets in (
            MONTREAL,
            BASKET,
            BASKET[:3],
            BASKET[1:],
            [Ticket("total", "<", -0.5)],
            [],
        ):
            found = set()
            for (mlo, mhi), (tlo, thi), s in cells(tickets):
                if s is not None:
                    h, a = s
                    self.assertTrue(h >= 0 and a >= 0 and h != a)
                    self.assertTrue(mlo <= h - a <= mhi and tlo <= h + a <= thi)
                    found.add(vec(tickets, s))
            self.assertEqual(found, {vec(tickets, s) for s in grid})
            self.assertEqual(
                payoff_floor(tickets)[0], min(sum(vec(tickets, s)) for s in grid)
            )

    def test_requests_outside_the_model_are_rejected(self):
        for bad in (
            Ticket("total", ">", 3),
            Ticket("margin", "<", 2.25),
            Ticket("home", ">", 1.5),
            Ticket("total", ">=", 2.5),
        ):
            with self.assertRaises(ValueError):
                payoff_floor([bad])


if __name__ == "__main__":
    unittest.main()
