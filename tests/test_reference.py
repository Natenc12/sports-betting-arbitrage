"""Cross-check against a stateless integer oracle on seeded synthetic data.

Use millionths of a payout dollar so boundary examples are exact. At each query
time, recompute every stream from its entire visible prefix. This intentionally
shares neither the production board state nor its floating-point comparisons.
"""

from random import Random
from unittest import TestCase

from study.engine import PRIMARY, Contract, Event, discover


def reference(rows):
    for now in sorted({t for t, _, _ in rows}):
        live = {}
        for k in range(8):
            visible = [(t, x) for t, key, x in rows if key == k and t <= now]
            if not visible:
                continue
            stamp = max(t for t, x in visible)
            latest = [x for t, x in visible if t == stamp]
            if len(latest) == 1 and latest[0] and now - stamp <= 60000:
                live[k] = latest[0]
        books = [
            b
            for b in range(4)
            if 2 * b in live
            and 2 * b + 1 in live
            and 1_000_000 <= live[2 * b] + live[2 * b + 1] <= 1_200_000
        ]
        if len(books) < 3:
            continue
        (x, a), (y, b) = (min((live[2 * v + s], 2 * v + s) for v in books) for s in (0, 1))
        if (
            a // 2 == b // 2
            or x + y >= 995000
            or 21 * (x + y) < 20_000_000
            or 100 * min(x, y) < x + y
        ):
            continue
        options = []
        for i, j in ((a, b), (b, a)):
            for v in books:
                if v not in (a // 2, b // 2):
                    k = 2 * v + j % 2
                    options.append((live[i] + live[k], live[i], i % 2, k, i, j))
        combined, _, _, spare, first, second = min(options)
        if combined <= 995000 and 100 * live[spare] >= x + y:
            return now, first, second, spare
    return None


def replay(rows):
    events = [Event(t, k, 1_000_000 / x if x else 0, None) for t, k, x in rows]
    line = Contract("synthetic", 10_000_000, 2, 0)
    hit = discover(line, events).get(PRIMARY)
    return (hit.ms, hit.first, hit.second, hit.spare) if hit else None


def streams(seed=1347, count=500):
    rng = Random(seed)
    costs = (452380, 452381, 480000, 494999, 495000, 500000, 505000, 515000, 540000)
    gaps = (1, 250, 29999, 30001, 59999, 60000, 60001)
    for _ in range(count):
        rows = []
        for v in range(rng.randint(2, 4)):
            x = rng.choice(costs)
            y = 1_000_000 - x + rng.choice((-1, 0, 5000, 20000, 40000))
            rows.extend([(0, 2 * v, x), (0, 2 * v + 1, y)])
        ms = 0
        for _ in range(5):
            ms += rng.choice(gaps)
            for _ in range(rng.randint(1, 3)):
                row = (ms, rng.randrange(8), rng.choice(costs + (None,)))
                rows.extend([row] * (2 if rng.random() < 0.1 else 1))
        yield rows


class ReferenceTests(TestCase):
    def test_price_boundaries(self):
        for first, second, spare, expected in [
            (480000, 514999, 515000, True),
            (480000, 515000, 515000, False),
            (480000, 514999, 515001, False),
            (452381, 500000, 505000, True),
            (452380, 500000, 505000, False),
        ]:
            rows = [(0, k, x) for k, x in enumerate((first, 550000, 540000, second, 530000, spare))]
            self.assertEqual(bool(reference(rows)), expected)
            self.assertEqual(replay(rows), reference(rows))

    def test_seeded_streams(self):
        hits = 0
        for index, rows in enumerate(streams()):
            expected = reference(rows)
            self.assertEqual(replay(rows), expected, f"stream {index}: {rows}")
            hits += expected is not None
        self.assertTrue(0 < hits < 500)
