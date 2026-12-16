"""State transitions and rejection scenarios for the historical simulation."""

import math
import unittest
from investigation.sequence import synthetic_market, sequential, example


class SequenceTests(unittest.TestCase):
    def test_retry_needs_a_reply_and_a_pause(self):
        fills, log = example()
        self.assertEqual(
            log,
            [
                ("obtain", 0, 5),
                ("observe", 2, 10),
                ("obtain", 2, 15),
                ("observe", 2, 45),
                ("obtain", 2, 50),
            ],
        )
        self.assertEqual(fills, ((0, 0, 5, 0.42, 0.42), (2, 2, 50, 0.61, 0.61)))

    def test_examples(self):
        inf, caps, leg1 = math.inf, {0: 0.45, 2: 0.50}, (0, 0, 1010, 0.45, 0.44)

        def run(
            book, compatible=(2,), **kw
        ):  # start 1000, lag 10, first id 0 quoted 0.44 unless overridden
            log = []
            out = sequential(
                1000,
                0,
                caps,
                compatible,
                10,
                *synthetic_market({0: [(0, inf, 0.44)], **book}, log),
                retain=kw.pop("retain", True),
                **kw,
            )
            assert isinstance(out, tuple) and all(type(f) is tuple for f in out)
            assert [e[2] for e in log] == sorted(e[2] for e in log), (
                "clock ran backwards"
            )
            return out, log

        # clock: send 1000, evaluate 1010, first look 1020, second evaluated 1030, nothing sampled early
        out, log = run({2: [(0, inf, 0.48)]})
        assert out == (leg1, (1, 2, 1030, 0.50, 0.48))
        assert log == [("obtain", 0, 1010), ("observe", 2, 1020), ("obtain", 2, 1030)]
        assert run({2: [(0, inf, 0.48)]}, retain=False)[0] == (
            leg1,
            (1, 2, 1030, 0.48, 0.48),
        )
        # empty paths: first unfilled, or the opening itself blocked -> no fills and no look at all
        for book, kw in (
            ({0: [(0, inf, 0.46)]}, {}),
            ({2: [(0, inf, 0.48)]}, {"blocked": 0, "lock": 500}),
        ):
            assert run(book, **kw) == ((), [("obtain", 0, 1010)])
        # no offer: looks at 1020, 1045, 1070 (wait 25); a blocked slot that sent nothing denies nothing
        assert run({2: [(1070, inf, 0.48)]}, blocked=1, lock=500)[0] == (
            leg1,
            (3, 2, 1080, 0.50, 0.48),
        )
        out, log = run({}, compatible=(2, 5), tries=3)
        assert out == (leg1,) and [e[2] for e in log[1:]] == [
            1020,
            1020,
            1045,
            1045,
            1070,
            1070,
        ]
        # denial across groups: id 2 denied at 1030 locks group 1 (ids 2, 3) on [1030, 1130); id 3 is still
        # quoted and chosen but refused without reaching obtain; id 4 (group 2) fills inside the window
        book = {2: [(0, 1040, 0.40)], 3: [(0, 1080, 0.41)], 4: [(0, inf, 0.47)]}
        out, log = run(book, compatible=(4, 3, 2), blocked=1, lock=100)
        assert out == (leg1, (3, 4, 1120, 0.50, 0.47))
        assert [e[1:] for e in log if e[0] == "obtain"] == [
            (0, 1010),
            (2, 1030),
            (4, 1120),
        ]
        # lock is half-open [1030, 1030 + lock): a retry arriving at 1075 passes with lock 45, not 46
        for lock, second in (
            (45, (2, 2, 1075, 0.50, 0.48)),
            (46, (3, 2, 1120, 0.50, 0.48)),
        ):
            assert run({2: [(0, inf, 0.48)]}, blocked=1, lock=lock)[0] == (leg1, second)
        # cheaper first: id 4 at 0.40 vanishes before arrival, costing a round trip plus wait; by 1065
        # id 2 has moved to 0.55 and is taken above the original 0.50 cap just to complete the bundle
        book = {2: [(0, 1040, 0.48), (1040, inf, 0.55)], 4: [(0, 1025, 0.40)]}
        greedy, plain = run(book, compatible=(2, 4))[0], run(book)[0]
        assert plain == (leg1, (1, 2, 1030, 0.50, 0.48))
        assert (
            greedy == (leg1, (2, 2, 1075, 0.55, 0.55))
            and greedy[1][4] > caps[2] > plain[1][4]
        )
        assert (
            run({2: [(0, inf, 0.48)], 4: [(0, inf, 0.48)]}, compatible=(4, 2))[0][1][1]
            == 2
        )  # tie: low id
        # validation of arguments and of the obtain contract (a fill may never exceed its limit)
        observe, obtain = synthetic_market({}, [])
        good = dict(
            start=1000,
            first=0,
            limits=caps,
            compatible=(2,),
            lag=10,
            observe=observe,
            obtain=obtain,
        )
        assert sequential(**good) == ()
        for bad in (
            dict(start=1.0),
            dict(first=7),
            dict(lag=-1),
            dict(wait=0),
            dict(tries=0),
            dict(lock=-1),
            dict(blocked=9),
            dict(blocked=True),
            dict(limits={0: 0.45}),
            dict(limits={0: 0.45, 2: inf}),
            dict(compatible=(4,)),
            dict(compatible=(2, 2)),
            dict(compatible=(0, 2)),
            dict(observe=None),
            dict(obtain=lambda rid, t, limit: limit + 1),
        ):
            try:
                sequential(**{**good, **bad})
            except ValueError:
                continue
            raise AssertionError(f"accepted invalid input {bad}")
