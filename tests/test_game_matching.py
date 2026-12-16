"""Challenge audit/rebuild.py matching: select() on hand-built boxes, box_starts()
on an in-memory three-table archive, and QUERY on DuckDB when installed."""
import csv
import io
import unittest
import zipfile
from datetime import date, datetime, timezone

from audit import rebuild as rb
from audit.score import groups, normalize, pairs

try:
    import duckdb
except ModuleNotFoundError:
    duckdb = None
try:
    ZONES = bool(rb.ZoneInfo("America/Phoenix"))
except Exception:
    ZONES = False

UTC = timezone.utc
NIGHT, DAY, LATE = datetime(2026, 4, 8, 0, 5), datetime(2026, 4, 8, 18, 35), datetime(2026, 4, 11, 1, 40)


def box(gid, pid, team, clubs, start, hits):
    day = datetime.strptime(gid[3:11], "%Y%m%d").date()
    return rb.Box(gid, pid, team, clubs, day, start.replace(tzinfo=UTC), hits)


TX, HOU = ("SEA", "TEX"), ("DET", "HOU")
LOOKUP = {(normalize(name), start): box(g, p, t, c, start, h) for name, g, p, t, c, start, h in (
    ("Sam Lee", "TEX202604070", "alpha001", "TEX", TX, NIGHT, 0),
    ("Ken Ito", "TEX202604070", "kenit001", "SEA", TX, NIGHT, 1),
    ("José Núñez", "TEX202604070", "nunej001", "TEX", TX, NIGHT, 1),
    ("Sam Lee", "TEX202604080", "alpha001", "TEX", TX, DAY, 2),
    ("Ken Ito", "TEX202604080", "kenit001", "SEA", TX, DAY, 1),
    ("Al Diaz", "HOU202604070", "diaza001", "HOU", HOU, NIGHT, 1),  # same UTC start
    ("Bo Park", "HOU202604070", "parkb001", "DET", HOU, NIGHT, 0))}


def row(name, start, hits, game="m~1"):
    return (game, name, start, hits, hits, hits >= 1, hits >= 1)


def keys(hits):
    return [(h.local_date.isoformat(), h.box_id, h.player_id) for h in hits]


TEXAS = [row("Sam Lee", NIGHT, 0), row("Ken Ito", NIGHT, 1), row("Sam Lee", DAY, 0), row("Ken Ito", DAY, 1)]
FIRST = [("2026-04-07", "TEX202604070", "alpha001"), ("2026-04-07", "TEX202604070", "kenit001")]
SECOND = [("2026-04-08", "TEX202604080", "alpha001"), ("2026-04-08", "TEX202604080", "kenit001")]


class SelectTests(unittest.TestCase):
    def test_one_archive_id_spans_two_local_dates_and_keeps_its_own_grade(self):
        noise = [row("Sam Lee", NIGHT.replace(minute=6), 3, "m~9"), row("Nobody", DAY, 1)]
        hits = rb.select(TEXAS[::-1] + noise, LOOKUP)
        self.assertEqual(keys(hits), FIRST + SECOND)  # night game: UTC 04-08, local 04-07
        stale = hits[2]
        self.assertEqual((stale.game_id, stale.start_utc, stale.opponent, stale.archive_hits,
                          stale.archive_won, stale.box_hits), ("m~1", DAY.replace(tzinfo=UTC), "SEA", 0, 0, 2))
        found = groups(pairs(hits))
        self.assertEqual((len(found["Same ID"]), len(found["Different IDs"])), (2, 0))

    def test_nearby_compares_exact_counts_on_local_dates_only_for_disagreements(self):
        rows = rb.select(TEXAS, LOOKUP)
        # Change two of the night game's flags. The day game's zero also disagrees.
        rows[0] = rows[0]._replace(archive_hits=1, archive_won=1)
        rows[1] = rows[1]._replace(archive_hits=0, archive_won=0)
        adjacent = {
            ("alpha001", date(2026, 4, 6)): (1, 4),
            ("alpha001", date(2026, 4, 7)): (0, 4),
            ("alpha001", date(2026, 4, 8)): (2, 3),  # differs from one, even though both are hits
            ("kenit001", date(2026, 4, 8)): (0, 0),
        }
        rows_csv = rb.nearby_csv(rows, {"m~1"}, adjacent)
        self.assertEqual(list(csv.reader(rows_csv.decode().splitlines()))[1:], [
            "1,0,1,1,1,1,0,0,0,0,0,1,1,0,0".split(","),
            "1,1,2,1,1,1,2,1,1,1,0,1,1,1,0".split(","),
        ])

    def test_both_clubs_must_match_within_each_archive_game_and_box(self):
        self.assertEqual(rb.select([TEXAS[0], TEXAS[2]], LOOKUP), [])
        self.assertEqual(keys(rb.select(TEXAS[:3], LOOKUP)), FIRST)

    def test_ambiguity_drops_only_the_rows_it_touches(self):
        nunez = ("2026-04-07", "TEX202604070", "nunej001")
        for label, extra, expected in (
            ("archive start reaches two boxes", [row("Al Diaz", NIGHT, 1), row("Bo Park", NIGHT, 0)], SECOND),
            ("box reached by two archive IDs", [row("Ken Ito", NIGHT, 1, "m~2")], SECOND),
            ("two spellings reach one hitter", [row("Jose Nunez", NIGHT, 1), row("JOSÉ NÚÑEZ", NIGHT, 1)],
             FIRST + SECOND),
            ("one unaccented spelling matches", [row("jose  nunez", NIGHT, 1)], FIRST + [nunez] + SECOND),
        ):
            with self.subTest(label):
                self.assertEqual(keys(rb.select(TEXAS + extra, LOOKUP)), expected)

    def test_contradictory_or_malformed_grades_stop_the_run_even_unmatched(self):
        for bad in (("Nobody", DAY, 0, 1, False, True), ("Nobody", DAY, 1, 1, False, True),
                    ("Nobody", DAY, 0, 0, True, True), ("Nobody", DAY, 2, 2, False, False),
                    ("Sam Lee", DAY, 1.5, 1.5, True, True), ("Sam Lee", DAY, -1, -1, False, False),
                    ("Sam Lee", DAY.replace(tzinfo=UTC), 1, 1, True, True)):
            with self.subTest(bad), self.assertRaises(rb.RebuildError):
                rb.select([("m~1", *bad), row("Ken Ito", DAY, 1)], LOOKUP)

    @unittest.skipUnless(duckdb, "QUERY test needs DuckDB")
    def test_query_takes_exact_graded_quotes_and_leaves_ungraded_groups_null(self):
        quotes = (("alice", 4, 0.5, "over", "player hits", 1, "true"),
                  ("alice", 4, 0.5, "over", "player hits", "NULL", "NULL"),
                  ("alice", 4, 0.5, "over", "player hits", 0, "NULL"),  # result without flag
                  ("alice", 3, 0.5, "over", "player hits", 0, "false"),  # two minutes before
                  ("alice", 4, 1.5, "over", "player hits", 0, "false"),
                  ("alice", 4, 0.5, "under", "player hits", 0, "false"),
                  ("alice", 4, 0.5, "over", "total bases", 0, "false"),
                  ("bob", 4, 0.5, "over", "player hits", 2, "NULL"),
                  ("bob", 4, 0.5, "over", "player hits", "NULL", "true"))
        values = ",".join(f"('g1','{p}',TIMESTAMP '2026-04-08 00:0{m}',{l},'{s}','{k}',{r}::DOUBLE,"
                          f"{w}::BOOLEAN)" for p, m, l, s, k, r, w in quotes)
        with duckdb.connect() as db:
            db.execute(f"CREATE TABLE props AS SELECT *, TIMESTAMP '2026-04-08 00:05' AS start_time FROM"
                       f" (VALUES {values}) t(game_id, player, ts, line, side, market, result, won)")
            self.assertEqual(db.execute(rb.QUERY, [1]).fetchall(), [
                ("g1", "alice", NIGHT, 1, 1, True, True), ("g1", "bob", NIGHT, None, None, None, None)])
            self.assertEqual(db.execute(rb.QUERY, [2]).fetchall(), [("g1", "alice", NIGHT, 0, 0, False, False)])


GAMES = """gid,gametype,date,starttime,site,hometeam,visteam,number,suspend
TEX202604070,regular,20260407,7:05PM,ARL03,TEX,SEA,0,
TEX202604080,regular,20260408,1:35PM,ARL03,TEX,SEA,0,
ARI202604100,regular,20260410,6:40PM,PHO01,ARI,COL,0,
BOS202604250,regular,20260425,1:10PM,BOS07,BOS,NYA,0,
BOS202604252,regular,20260425,7:10PM,BOS07,BOS,NYA,2,
KCA202604120,regular,20260412,1:10PM,KAN06,KCA,MIN,0,1
KCA202606250,regular,20260625,1:10PM,KAN06,KCA,MIN,0,
"""
PLAYERS = ("id,first,last\nalpha001,Sam,Lee\nalpha001,Sam,Lee\nkenit001,Ken,Ito\nnunej001,José,Núñez\n"
           "phx00001,Pat,Hu\nyoung001,Chris,Young\nyoung002,Chris,Young\nsubst001,Sub,Way\n"
           "dbl00001,Dee,Bell\nsusp0001,Sue,Pak\n")
BATTING = "gid,id,team,stattype,b_seq,b_pa,b_h\n" + "".join(f"{line}\n" for line in (
    "TEX202604070,alpha001,TEX,value,1,4,0", "TEX202604070,alpha001,TEX,other,1,4,0",
    "TEX202604070,kenit001,SEA,value,1,4,1", "TEX202604080,alpha001,TEX,value,1,4,2",
    "TEX202604080,kenit001,SEA,value,1,0,0", "TEX202604080,young001,SEA,value,1,3,1",
    "ARI202604100,phx00001,ARI,value,1,4,1", "ARI202604100,nunej001,COL,value,1,4,2",
    "ARI202604100,subst001,ARI,value,2,1,1", "BOS202604250,dbl00001,BOS,value,1,4,1",
    "KCA202604120,susp0001,KCA,value,1,4,1", "KCA202606250,susp0001,KCA,value,1,4,1"))


def archive(games=GAMES):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as z:
        for table, text in (("allplayers", PLAYERS), ("gameinfo", games), ("batting", BATTING)):
            z.writestr(f"2026{table}.csv", text)
    return buffer


@unittest.skipUnless(ZONES, "box_starts needs IANA time zone data")
class BoxStartTests(unittest.TestCase):
    def test_tiny_archive_keeps_only_unambiguous_single_game_starters(self):
        self.assertEqual(rb.box_starts(archive()), {
            ("samlee", NIGHT): box("TEX202604070", "alpha001", "TEX", TX, NIGHT, 0),
            ("kenito", NIGHT): box("TEX202604070", "kenit001", "SEA", TX, NIGHT, 1),
            ("samlee", DAY): box("TEX202604080", "alpha001", "TEX", TX, DAY, 2),
            ("pathu", LATE): box("ARI202604100", "phx00001", "ARI", ("ARI", "COL"), LATE, 1),
            ("josenunez", LATE): box("ARI202604100", "nunej001", "COL", ("ARI", "COL"), LATE, 2)})

    def test_adjacent_dates_include_bench_and_no_pa_without_changing_starters(self):
        adjacent = {}
        starters = rb.box_starts(archive(), adjacent=adjacent)
        self.assertEqual(starters, rb.box_starts(archive()))
        self.assertEqual(adjacent["kenit001", date(2026, 4, 8)], (0, 0))
        self.assertEqual(adjacent["subst001", date(2026, 4, 10)], (1, 1))
        self.assertEqual(len(adjacent), 7)

    def test_a_park_without_a_time_zone_stops_the_run(self):
        with self.assertRaises(rb.RebuildError):
            rb.box_starts(archive(GAMES.replace("PHO01", "XYZ01")))


if __name__ == "__main__":
    unittest.main()
