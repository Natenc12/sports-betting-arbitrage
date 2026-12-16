"""Cross-check all-basket arithmetic against an independently implemented circulation."""

import unittest

from investigation.score_flow import oracle, tests as flow_tests

try:
    import numpy as np
except ImportError:
    np = None
else:
    from investigation.score_constraints import (
        EPS,
        check,
        obstructions,
        score_cells,
        witness,
    )


class ScoreTests(unittest.TestCase):
    def test_flow(self):
        flow_tests()


@unittest.skipUnless(np is not None, "NumPy is required for the full score search")
class ConstraintTests(unittest.TestCase):
    def test_parity(self):
        e = score_cells([0, 1.5], [9.5, 10.5])
        self.assertFalse(e[1, 1])
        self.assertEqual(e.sum(), 8)
        bounds = [
            np.array(v) for v in ([0.15, 0.80], [0.2, 0.85], [0.2, 0.75], [0.25, 0.8])
        ]
        cuts = list(obstructions(e))
        pair, peak, arg = check(cuts, *(v[:, None] for v in bounds))
        self.assertEqual(pair[0], 0)
        self.assertAlmostEqual(peak[0], 0.10)
        self.assertFalse(oracle(e, *bounds))
        tickets, payment, cost = witness(e, cuts[arg[0]], bounds)
        self.assertEqual((len(tickets), payment), (4, 1))
        self.assertAlmostEqual(cost, 0.9)

    def test_game_states(self):
        for m, t in [
            ([], []),
            ([-3.5, 0, 1.5], [1.5, 2.5, 3.5]),
            ([-2.5, 0, 1.5, 2.5], [3.5, 4.5, 6.5]),
            ([0], [1.5]),
        ]:
            e = score_cells(m, t)
            brute = np.zeros_like(e)
            for home in range(20):
                for away in range(20):
                    if home != away:
                        brute[
                            np.searchsorted(m, home - away),
                            np.searchsorted(t, home + away),
                        ] = True
            self.assertTrue(np.array_equal(brute, e))

    def test_bounds(self):
        # A non-convex support. Both row and column constraints may force
        # non-adjacent sets of cells with incompatible mass.
        rng = np.random.default_rng(9123)
        counts = np.zeros(3, dtype=int)
        for _ in range(65):
            n, m = rng.integers(2, 8, size=2)
            e = rng.random((n, m)) < 0.28
            e[np.arange(n), rng.integers(m, size=n)] = True
            e[rng.integers(n, size=m), np.arange(m)] = True
            cuts = list(obstructions(e))
            b = []
            for k in (n, m):
                a = rng.dirichlet(np.full(k, 0.6), size=60).cumsum(axis=1)[:, :-1].T
                lo = (a - rng.random(a.shape) * 0.1).clip(min=0)
                hi = (a + rng.random(a.shape) * 0.1).clip(max=1)
                lo[:, ::4] = rng.random(lo[:, ::4].shape)
                b.extend((lo, hi))
            pair, peak, arg = check(cuts, *b)
            for k in range(60):
                bounds = [x[:, k] for x in b]
                self.assertEqual(
                    bool(max(pair[k], peak[k]) <= EPS), bool(oracle(e, *bounds))
                )
                if pair[k] > EPS:
                    counts[0] += 1
                elif peak[k] > EPS:
                    counts[1] += 1
                    _, p, c = witness(e, cuts[arg[k]], bounds)
                    self.assertAlmostEqual(p - c, peak[k])
                else:
                    counts[2] += 1
        self.assertTrue(np.all(counts > 100), counts)
