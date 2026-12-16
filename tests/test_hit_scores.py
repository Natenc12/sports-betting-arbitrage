"""Tests for the consecutive-game hit audit in audit/score.py and audit/hits.csv.

Each synthetic case isolates one way a consecutive-game comparison can go wrong.
The shipped-table checks recount every published figure with the csv module
alone and then require audit.score to reach the same numbers.
"""
import csv
import io
import random
import tempfile
import unittest
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from audit import score

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "audit" / "hits.csv"
UTC = timezone.utc
COLUMNS = (
    "local_date", "start_utc", "game_id", "box_id", "team", "opponent",
    "player_id", "player", "archive_hits", "archive_won", "box_hits",
)
COUNTS = ("archive_hits", "archive_won", "box_hits")
SCORES = ("n", "repeat_archive", "yes_archive", "repeat_box", "yes_box")


def utc(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M").replace(tzinfo=UTC)


def hit(day, team, opponent, player_id, box_hits, archive_hits=None, *,
        home=None, start=None, game_id=None, player=None):
    """One player-game. The archive copies the box score unless told otherwise."""
    local = date.fromisoformat(day)
    box_id = (home or team) + local.strftime("%Y%m%d") + "0"
    archive_hits = box_hits if archive_hits is None else archive_hits
    return score.Hit(
        local,
        start or datetime(local.year, local.month, local.day, 23, 5, tzinfo=UTC),
        game_id or "m~" + box_id.lower(),
        box_id, team, opponent, player_id, player or player_id,
        archive_hits, int(archive_hits > 0), box_hits,
    )


class PairTests(unittest.TestCase):
    def test_pairs_follow_local_dates_whatever_the_utc_dates(self):
        # An evening game that starts after midnight UTC, then a day game.
        night = hit("2026-04-07", "TEX", "SEA", "alpha001", 0, start=utc("2026-04-08T00:05"))
        day = hit("2026-04-08", "TEX", "SEA", "alpha001", 2, 0, start=utc("2026-04-08T18:35"))
        # A day game, then a late West Coast game two UTC dates later.
        early = hit("2026-04-07", "SDN", "LAN", "bravo001", 1, start=utc("2026-04-07T20:10"))
        late = hit("2026-04-08", "SDN", "LAN", "bravo001", 0, start=utc("2026-04-09T02:10"))
        # Local dates two days apart that fall on consecutive UTC dates.
        before = hit("2026-04-06", "SFN", "COL", "charl001", 1, start=utc("2026-04-07T02:15"))
        after = hit("2026-04-08", "SFN", "COL", "charl001", 1, start=utc("2026-04-08T19:45"))
        rows = [night, day, early, late, before, after]
        self.assertEqual(score.pairs(rows), [(early, late), (night, day)])

    def test_pairs_need_the_same_player_club_and_opponent_one_day_apart(self):
        # Each contrast has its own two-game schedule, so no game ID changes opponents.
        rows = [
            hit("2026-05-01", "TEX", "SEA", "alpha001", 1),
            hit("2026-05-02", "TEX", "SEA", "alpha001", 0),
            hit("2026-05-04", "TEX", "SEA", "bravo001", 1),
            hit("2026-05-05", "TEX", "HOU", "bravo001", 1),
            hit("2026-05-07", "TEX", "SEA", "charl001", 1),
            hit("2026-05-08", "SEA", "TEX", "charl001", 1, home="TEX"),
            hit("2026-05-10", "TEX", "SEA", "delta001", 1),
            hit("2026-05-11", "HOU", "SEA", "delta001", 1),
            hit("2026-05-13", "TEX", "SEA", "echoo001", 1, player="sam lee"),
            hit("2026-05-14", "TEX", "SEA", "foxtr001", 1, player="sam lee"),
            hit("2026-05-16", "TEX", "SEA", "golff001", 1),
            hit("2026-05-18", "TEX", "SEA", "golff001", 1),
        ]
        self.assertEqual(score.pairs(rows), [(rows[0], rows[1])])

    def test_one_box_cannot_assign_two_opponents_to_the_same_club(self):
        sea = hit("2026-05-02", "TEX", "SEA", "alpha001", 0)
        hou = hit("2026-05-02", "TEX", "HOU", "bravo001", 1)
        self.assertEqual(sea.box_id, hou.box_id)
        with self.assertRaises(ValueError):
            score.pairs([sea, hou])

    def test_pairs_keep_both_reused_and_distinct_game_ids(self):
        reused = (
            hit("2026-04-07", "TEX", "SEA", "alpha001", 0, game_id="m~019f63ae"),
            hit("2026-04-08", "TEX", "SEA", "alpha001", 2, 0, game_id="m~019f63ae"),
        )
        distinct = (
            hit("2026-04-07", "HOU", "DET", "bravo001", 1, game_id="m~00000001"),
            hit("2026-04-08", "HOU", "DET", "bravo001", 1, game_id="m~00000002"),
        )
        self.assertEqual(score.pairs([*reused, *distinct]), [distinct, reused])

    def test_input_order_is_irrelevant_and_output_follows_the_second_game(self):
        # The expected order differs from sorting by box ID alone, by player ID
        # alone, or by the first game's key.
        first = (hit("2026-04-07", "SDN", "LAN", "zulus001", 1, home="SDN"),
                 hit("2026-04-08", "SDN", "LAN", "zulus001", 0, home="LAN"))
        second = (hit("2026-04-07", "NYN", "MIA", "bravo001", 0, home="MIA"),
                  hit("2026-04-08", "NYN", "MIA", "bravo001", 1, home="NYN"))
        third = (hit("2026-04-08", "ARI", "COL", "alpha001", 2),
                 hit("2026-04-09", "ARI", "COL", "alpha001", 1))
        lone = [hit("2026-04-08", "ARI", "COL", "kilos001", 1),
                hit("2026-04-09", "NYN", "MIA", "limas001", 0)]
        rows = [*first, *second, *third, *lone]
        expected = [first, second, third]
        orders = [rows, rows[::-1]]
        generator = random.Random(2026)
        for _ in range(20):
            orders.append(generator.sample(rows, len(rows)))
        for order in orders:
            with self.subTest(order=[(h.local_date.isoformat(), h.player_id) for h in order]):
                self.assertEqual(score.pairs(order), expected)

    def test_duplicate_rows_never_count_twice(self):
        yesterday = hit("2026-06-01", "KCA", "MIN", "alpha001", 1)
        today = hit("2026-06-02", "KCA", "MIN", "alpha001", 0)
        for extra in (yesterday, today):
            with self.subTest(extra=extra.local_date.isoformat()):
                with self.assertRaises(ValueError):
                    score.pairs([yesterday, today, extra])


class SummaryTests(unittest.TestCase):
    # Yesterday's box hits, yesterday's archive hits, today's box hits, today's
    # archive hits. Every score below differs from what a likely slip would give,
    # such as predicting from the archive, grading against yesterday, swapping
    # the pair, testing for exactly one hit or dropping reused IDs.
    CASES = (
        (2, 0, 1, 1),
        (0, 1, 0, 1),
        (1, 1, 0, 0),
        (0, 0, 3, 0),
        (0, 0, 0, 0),
        (3, 0, 2, 2),
        (1, 1, 1, 0),
        (2, 2, 0, 0),
        (0, 0, 0, 0),
    )

    def pairs(self):
        out = []
        for i, (box1, archive1, box2, archive2) in enumerate(self.CASES):
            player = f"case{i}{i:03d}"
            reused = f"m~shared{i:02d}" if i % 2 else None
            out.append((
                hit("2026-05-10", "BOS", "NYA", player, box1, archive1, game_id=reused),
                hit("2026-05-11", "BOS", "NYA", player, box2, archive2, game_id=reused),
            ))
        return out

    def test_hand_counted_scores(self):
        summary = score.summarize(self.pairs())
        found = {name: getattr(summary, name) for name in SCORES}
        self.assertEqual(found, {
            "n": 9, "repeat_archive": 5, "yes_archive": 3, "repeat_box": 6, "yes_box": 4,
        })
        for name in SCORES:
            self.assertIs(type(found[name]), int, name)

    def test_empty_input_scores_zero(self):
        summary = score.summarize([])
        self.assertEqual([getattr(summary, name) for name in SCORES], [0] * 5)


class ReadTests(unittest.TestCase):
    SAMPLE = (
        ",".join(COLUMNS) + "\n"
        "2026-04-07,2026-04-08T00:05Z,m~019f63ae,TEX202604070,TEX,SEA,alpha001,sam lee,0,0,0\n"
        "2026-04-08,2026-04-08T18:35Z,m~019f63ae,TEX202604080,TEX,SEA,alpha001,sam lee,0,0,2\n"
        "2026-04-08,2026-04-08T23:10Z,m~0a1b2c3d,TOR202604080,CLE,TOR,bravo001,andrés núñez,2,1,3\n"
    )

    def test_hit_fields_follow_the_table_columns(self):
        self.assertEqual(score.Hit._fields, COLUMNS)

    def test_read_parses_each_column_to_its_type(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "hits.csv"
            path.write_bytes(self.SAMPLE.encode("utf-8"))
            rows = score.read(path)
        self.assertEqual(rows, [
            score.Hit(date(2026, 4, 7), utc("2026-04-08T00:05"), "m~019f63ae", "TEX202604070",
                      "TEX", "SEA", "alpha001", "sam lee", 0, 0, 0),
            score.Hit(date(2026, 4, 8), utc("2026-04-08T18:35"), "m~019f63ae", "TEX202604080",
                      "TEX", "SEA", "alpha001", "sam lee", 0, 0, 2),
            score.Hit(date(2026, 4, 8), utc("2026-04-08T23:10"), "m~0a1b2c3d", "TOR202604080",
                      "CLE", "TOR", "bravo001", "andrés núñez", 2, 1, 3),
        ])
        for row in rows:
            self.assertIs(type(row.local_date), date)
            self.assertEqual(row.start_utc.utcoffset(), timedelta(0))
            for name in COLUMNS[2:8]:
                self.assertIs(type(getattr(row, name)), str, name)
            for name in COUNTS:
                self.assertIs(type(getattr(row, name)), int, name)
        self.assertEqual(score.pairs(rows), [(rows[0], rows[1])])


def describe(pairs):
    """Recount the published comparison for a list of (yesterday, today) dicts."""
    def hit_(row):
        return row["box_hits"] > 0

    return {
        "pairs": len(pairs),
        "players": len({t["player_id"] for _, t in pairs}),
        "game pairs": len({(y["box_id"], t["box_id"]) for y, t in pairs}),
        "second dates": len({t["local_date"] for _, t in pairs}),
        "same UTC date": sum(y["start"].date() == t["start"].date() for y, t in pairs),
        "archive counts changed": sum(y["archive_hits"] != t["archive_hits"] for y, t in pairs),
        "box counts changed": sum(y["box_hits"] != t["box_hits"] for y, t in pairs),
        "archive result changed": sum(y["archive_won"] != t["archive_won"] for y, t in pairs),
        "box result changed": sum(hit_(y) != hit_(t) for y, t in pairs),
        "first game disagreements": sum(hit_(y) != y["archive_won"] for y, _ in pairs),
        "second game disagreements": sum(hit_(t) != t["archive_won"] for _, t in pairs),
        "repeat_archive": sum(hit_(y) == t["archive_won"] for y, t in pairs),
        "yes_archive": sum(t["archive_won"] for _, t in pairs),
        "repeat_box": sum(hit_(y) == hit_(t) for y, t in pairs),
        "yes_box": sum(hit_(t) for _, t in pairs),
    }


MEASURES = (
    "pairs", "players", "game pairs", "second dates", "same UTC date",
    "archive counts changed", "box counts changed",
    "archive result changed", "box result changed",
    "first game disagreements", "second game disagreements",
    "repeat_archive", "yes_archive", "repeat_box", "yes_box",
)
PUBLISHED = {
    "same ID": (441, 204, 55, 24, 441, 0, 292, 0, 198, 108, 90, 333, 287, 243, 283),
    "different IDs": (2865, 388, 327, 53, 0, 1890, 1906, 1321, 1321, 72, 92, 1542, 1728, 1544, 1734),
    "all": (3306, 399, 382, 54, 441, 1890, 2198, 1321, 1519, 180, 182, 1875, 2015, 1787, 2017),
}
FORMS = {
    "local_date": r"\d{4}-\d{2}-\d{2}",
    "start_utc": r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}Z",
    "game_id": r"\S+",
    "box_id": r"[A-Z]{3}\d{8}0",
    "team": r"[A-Z]{3}",
    "opponent": r"[A-Z]{3}",
    "player_id": r"[a-z][a-z-]{4}\d{3}",
    "player": r"\S(.*\S)?",
    "archive_hits": r"0|[1-9]\d*",
    "archive_won": r"[01]",
    "box_hits": r"0|[1-9]\d*",
}


class ShippedTableTests(unittest.TestCase):
    """Checks of audit/hits.csv that read it without audit.score."""

    @classmethod
    def setUpClass(cls):
        cls.raw = TABLE.read_bytes()
        text = cls.raw.decode("utf-8")
        table = list(csv.reader(io.StringIO(text, newline="")))
        cls.header, cls.text_rows = table[0], table[1:]
        cls.rows = []
        for fields in cls.text_rows:
            row = dict(zip(COLUMNS, fields))
            row["local_date"] = date.fromisoformat(row["local_date"])
            row["start"] = datetime.strptime(row["start_utc"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC)
            for name in COUNTS:
                row[name] = int(row[name])
            cls.rows.append(row)
        index = {(r["player_id"], r["team"], r["opponent"], r["local_date"]): r for r in cls.rows}
        cls.pairs = []
        for today in cls.rows:
            key = (today["player_id"], today["team"], today["opponent"],
                   today["local_date"] - timedelta(days=1))
            if key in index:
                cls.pairs.append((index[key], today))

    def test_file_is_plain_utf8_with_lf_endings_and_the_agreed_header(self):
        self.assertFalse(self.raw.startswith(b"\xef\xbb\xbf"))
        self.assertNotIn(b"\r", self.raw)
        self.assertTrue(self.raw.endswith(b"\n"))
        self.assertNotIn(b"\n\n", self.raw)
        self.assertEqual(self.raw.split(b"\n", 1)[0].decode(), ",".join(COLUMNS))
        self.assertEqual(tuple(self.header), COLUMNS)

    def test_every_field_has_its_documented_form(self):
        for line, fields in enumerate(self.text_rows, start=2):
            self.assertEqual(len(fields), len(COLUMNS), f"line {line}")
            for name, value in zip(COLUMNS, fields):
                self.assertRegex(value, "^(" + FORMS[name] + ")$", f"line {line} {name}")
        for row in self.rows:
            where = f"{row['box_id']} {row['player_id']}"
            self.assertEqual(row["archive_won"], int(row["archive_hits"] > 0), where)
            self.assertNotEqual(row["team"], row["opponent"], where)
            self.assertIn(row["box_id"][:3], (row["team"], row["opponent"]), where)
            self.assertEqual(row["box_id"][3:11], row["local_date"].strftime("%Y%m%d"), where)
            self.assertTrue(date(2026, 3, 24) <= row["local_date"] <= date(2026, 6, 24), where)
            # Every 2026 park sits four to seven hours behind UTC in this window.
            local_dates = {(row["start"] - timedelta(hours=h)).date() for h in (4, 5, 6, 7)}
            self.assertIn(row["local_date"], local_dates, where)

    def test_rows_are_sorted_and_hold_one_game_per_player_and_date(self):
        keys = [(f[0], f[3], f[6]) for f in self.text_rows]
        self.assertTrue(all(a < b for a, b in zip(keys, keys[1:])), "rows out of order or repeated")
        days = [(r["local_date"], r["player_id"]) for r in self.rows]
        self.assertEqual(len(set(days)), len(days))

    def test_each_box_score_is_one_fixture_with_both_clubs(self):
        fixtures = defaultdict(set)
        clubs = defaultdict(set)
        boxes = defaultdict(set)
        for r in self.rows:
            fixtures[r["box_id"]].add((r["game_id"], r["start_utc"], r["local_date"]))
            clubs[r["box_id"]].add((r["team"], r["opponent"]))
            boxes[r["game_id"], r["start_utc"]].add(r["box_id"])
        for box_id, found in fixtures.items():
            self.assertEqual(len(found), 1, box_id)
            (a, b), *_ = sorted(clubs[box_id])
            self.assertEqual(clubs[box_id], {(a, b), (b, a)}, box_id)
        for key, found in boxes.items():
            self.assertEqual(len(found), 1, key)

    def test_matched_games_and_grade_disagreements(self):
        self.assertEqual(len(self.rows), 10407)
        differ = sum((r["box_hits"] > 0) != r["archive_won"] for r in self.rows)
        self.assertEqual(differ, 465)

    def test_the_two_texas_games_share_one_archive_id(self):
        found = [r for r in self.rows
                 if r["player"] == "brandon nimmo" and r["game_id"] == "m~019f63ae"]
        self.assertEqual(
            [(r["local_date"].isoformat(), r["start_utc"], r["box_id"], r["team"], r["opponent"],
              r["archive_hits"], r["archive_won"], r["box_hits"]) for r in found],
            [("2026-04-07", "2026-04-08T00:05Z", "TEX202604070", "TEX", "SEA", 0, 0, 0),
             ("2026-04-08", "2026-04-08T18:35Z", "TEX202604080", "TEX", "SEA", 0, 0, 2)],
        )
        self.assertEqual(found[0]["player_id"], found[1]["player_id"])
        self.assertIn((found[0], found[1]), self.pairs)

    def groups(self, pairs, game_id):
        same = [p for p in pairs if game_id(p[0]) == game_id(p[1])]
        different = [p for p in pairs if game_id(p[0]) != game_id(p[1])]
        return {"same ID": same, "different IDs": different, "all": pairs}

    def test_recount_matches_every_published_figure(self):
        for name, group in self.groups(self.pairs, lambda r: r["game_id"]).items():
            with self.subTest(group=name):
                self.assertEqual(describe(group), dict(zip(MEASURES, PUBLISHED[name])))

    def test_score_module_reads_pairs_and_scores_the_table_the_same_way(self):
        def as_hit(r):
            return score.Hit(*(r["start"] if c == "start_utc" else r[c] for c in COLUMNS))

        self.assertEqual(score.read(), [as_hit(r) for r in self.rows])
        expected = [(as_hit(y), as_hit(t)) for y, t in self.pairs]
        expected.sort(key=lambda p: (p[1].local_date, p[1].box_id, p[1].player_id))
        found = score.pairs(score.read())
        self.assertEqual(found, expected)
        for name, group in self.groups(found, lambda h: h.game_id).items():
            with self.subTest(group=name):
                summary = score.summarize(group)
                recount = describe([
                    tuple(dict(h._asdict(), start=h.start_utc) for h in pair) for pair in group
                ])
                recount["n"] = recount["pairs"]
                self.assertEqual({s: getattr(summary, s) for s in SCORES},
                                 {s: recount[s] for s in SCORES})
                self.assertEqual(recount["pairs"], PUBLISHED[name][0])


if __name__ == "__main__":
    unittest.main()
