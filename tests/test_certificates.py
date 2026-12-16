import unittest
from fractions import Fraction as F
from itertools import product

from investigation.certificates import (
    verify,
    verify_portfolio,
    verify_witness,
    montreal,
)

I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
BAND = [
    [1, 0],
    [1, 1],
    [0, 1],
]  # claim 0 pays in outcomes 0,1; claim 1 pays in outcomes 1,2
EPS = 1e-9


class Certificates(unittest.TestCase):
    def test_four_claim_ledger(self):
        self.assertEqual(montreal(), F("13.9348656"))

    def test_pair_search_is_insufficient(self):
        c = ["3/10"] * 3
        r = verify_portfolio(I3, c, [1, 1, 1])
        self.assertTrue(r.ok)
        self.assertEqual(r.values, (F(1, 10),) * 3)
        # Every single claim and every pair is arbitrage-free on its own:
        # an outcome that no kept claim pays in is a witness for that sub-market.
        for keep in ([0], [1], [2], [0, 1], [0, 2], [1, 2]):
            sub_A = [[row[j] for j in keep] for row in I3]
            sub_c = [c[j] for j in keep]
            uncovered = next(s for s in range(3) if s not in keep)
            y = [int(s == uncovered) for s in range(3)]
            self.assertTrue(verify_witness(sub_A, sub_c, y).ok, keep)

    def test_no_negative_coefficients(self):
        A = [[1, 1], [1, 0]]  # claim 0 pays in every outcome
        # cost 1: per-share profit is 0 everywhere, not negative, still no arbitrage
        self.assertFalse(verify_portfolio(A, [1, "1/2"], [1, 0]).ok)
        self.assertTrue(verify_witness(A, [1, "1/2"], [0, 1]).ok)
        # cost 9/10: per-share profit is 1/10 everywhere, arbitrage
        self.assertTrue(verify_portfolio(A, ["9/10", "1/2"], [1, 0]).ok)
        self.assertFalse(verify_witness(A, ["9/10", "1/2"], [0, 1]).ok)

    def test_boundary_equalities_block_strict_only(self):
        c = ["1/2", "1/2"]
        r = verify_portfolio(BAND, c, [1, 1])  # never loses, wins in outcome 1
        self.assertFalse(r.ok)
        self.assertEqual(r.values, (0, 1, 0))
        w = verify_witness(BAND, c, ["1/2", 0, "1/2"])  # zero weight allowed
        self.assertTrue(w.ok)
        self.assertEqual(w.values, (0, 0))  # equality in every claim
        self.assertTrue(verify_witness(BAND, c, [1, 0, 1]).ok)  # unnormalised weights

    def test_exactly_one_kind_exists_on_a_small_grid(self):
        markets = [(I3, ["3/10"] * 3), (I3, ["1/3"] * 3), (BAND, ["1/2", "1/2"])]
        for A, c in markets:
            xs = [
                x
                for x in product(range(3), repeat=len(c))
                if verify_portfolio(A, c, x).ok
            ]
            ys = [
                y
                for y in product(range(3), repeat=len(A))
                if verify_witness(A, c, y).ok
            ]
            self.assertTrue(bool(xs) != bool(ys), (A, c))


class EpsPitfalls(unittest.TestCase):
    def test_zero_profit_passes_a_tolerant_check(self):
        r = verify_portfolio(BAND, ["1/2", "1/2"], [1, 1])
        self.assertTrue(min(float(p) for p in r.values) > -EPS)  # tolerant check: yes
        self.assertFalse(r.ok)  # exact answer: no

    def test_tiny_profit_fails_a_threshold_check(self):
        A, c = [[1], [1]], ["0.999999999999"]  # cost 1 - 10**-12
        r = verify_portfolio(A, c, [1])
        self.assertTrue(r.ok)  # exact answer: yes
        self.assertFalse(min(float(p) for p in r.values) > EPS)  # threshold check: no
        self.assertEqual(
            verify_portfolio(A, c, [10**12]).values, (1, 1)
        )  # same trade, scaled

    def test_binary_floats_misjudge_an_exact_boundary(self):
        A = [[1, 0, 1, 0], [0, 1, 1, 0], [0, 0, 0, 1]]
        c = ["0.1", "0.2", "0.3", "0.7"]
        w = verify_witness(A, c, ["0.1", "0.2", "0.7"])
        self.assertTrue(w.ok)
        self.assertEqual(w.values, (0, 0, 0, 0))
        self.assertFalse(0.1 + 0.2 <= 0.3)  # the claim-2 test done in floats fails
        with self.assertRaises(TypeError):
            verify_witness(A, c, [0.1, 0.2, 0.7])


class InvalidInput(unittest.TestCase):
    def test_malformed_input_raises(self):
        ok_A, ok_c = [[1, 0], [0, 1]], ["1/2", "1/2"]
        bad = [
            ([[1, 2], [0, 1]], ok_c, [1, 1]),  # entry not 0/1
            ([[True, 0], [0, 1]], ok_c, [1, 1]),  # bool not accepted
            ([[1, 0], [0]], ok_c, [1, 1]),  # ragged row
            ([], ok_c, [1, 1]),  # no outcomes
            (ok_A, [], [1, 1]),  # no claims
            (ok_A, [0, "1/2"], [1, 1]),  # zero cost
            (ok_A, ["-1/2", "1/2"], [1, 1]),  # negative cost
            (ok_A, ["1/2"], [1, 1]),  # cost length
            (ok_A, ["nan", "1/2"], [1, 1]),  # not a number
            (ok_A, ["1/0", "1/2"], [1, 1]),  # zero denominator
            (ok_A, ok_c, [1]),  # certificate length
            (ok_A, ok_c, [0.5, 0.5]),  # floats
            (ok_A, ok_c, "11"),  # string instead of a list
        ]
        for A, c, v in bad:
            for check in (verify_portfolio, verify_witness):
                with self.subTest(A=A, c=c, v=v, check=check.__name__):
                    with self.assertRaises((TypeError, ValueError)):
                        check(A, c, v)

    def test_wrong_certificates_return_false(self):
        A, c = [[1, 0], [0, 1]], ["1/2", "1/2"]
        self.assertFalse(verify_portfolio(A, c, [-1, 2]).ok)
        self.assertFalse(verify_portfolio(A, c, [0, 0]).ok)
        self.assertFalse(verify_witness(A, c, [0, 0]).ok)
        self.assertFalse(verify_witness(A, c, [2, -1]).ok)
        self.assertFalse(verify_witness(A, c, [1, 0]).ok)
        self.assertTrue(verify_witness(A, c, [1, 1]).ok)
        with self.assertRaises(ValueError):
            verify(A, c, "maybe", [1, 1])


if __name__ == "__main__":
    unittest.main()
