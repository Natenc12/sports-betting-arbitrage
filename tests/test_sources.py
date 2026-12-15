"""Source inventory, projection from raw records and an independent SQL replay."""

import csv
import gzip
import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from replay import DATA, read
from study.archive import fixtures, lines, shards
from study.get_source import fetch
from study.reproduce import compare
from study.schedule_check import subsets


class InputTests(unittest.TestCase):
    def test_existing_file_mismatch_stops_before_network_or_overwrite(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("study.get_source.subprocess.run") as curl,
            patch("builtins.print"),
        ):
            root = Path(tmp)
            sample = root / "example"
            sample.write_bytes(b"local")
            row = dict(path="example", bytes=5, sha256=hashlib.sha256(b"other").hexdigest())
            with self.assertRaisesRegex(ValueError, "Existing file differs"):
                fetch(root, [row])
            curl.assert_not_called()
            self.assertEqual(sample.read_bytes(), b"local")

    def test_input_hash_mismatch_is_fatal_even_with_right_byte_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = folder / "game_date=2026-07-01/part-000.parquet"
            path.parent.mkdir()
            path.write_bytes(b"xyz")
            rows = [dict(path=path.relative_to(folder).as_posix(), bytes=3, sha256="0" * 64)]
            with (
                patch("study.archive.inventory", return_value=rows),
                self.assertRaisesRegex(ValueError, "SHA-256"),
            ):
                shards(folder)

    def test_comparison_rejects_changed_values_and_missing_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            folders = [Path(tmp) / name for name in ("candidate", "reference")]
            for n, folder in enumerate(folders):
                (folder / "docs/figures").mkdir(parents=True)
                (folder / "docs/interactive").mkdir()
                (folder / "evidence").mkdir()
                (folder / "docs/interactive/index.html").write_text("test")
                (folder / "docs/figures/seattle.svg").write_text("test")
                (folder / "evidence/data.csv.gz").write_bytes(
                    gzip.compress(str(n).encode(), mtime=0)
                )
            with self.assertRaisesRegex(ValueError, "differs from reference"):
                compare(*folders)
            (folders[1] / "evidence/another.csv").write_text("test")
            with self.assertRaisesRegex(ValueError, "missing outputs"):
                compare(*folders)

    def test_doubleheaders_and_nonfinal_games(self):
        games = [
            dict(game=game, home=home, away="y", date="day", screened_rows="2", start_ms="1")
            for game, home in [("a", "x"), ("b", "x"), ("c", "z"), ("d", "w")]
        ]
        schedule = {("day", "z", "y"): [(1, "Postponed")], ("day", "w", "y"): [(1, "Final")]}
        groups = dict(subsets(games, schedule))
        self.assertEqual(groups["unique_matchup"], {"c", "d"})
        self.assertEqual(groups["single_final_exact"], {"d"})


try:
    import duckdb
except ModuleNotFoundError:
    duckdb = None


def sql_paths(entries, events):
    sql = Path(__file__).with_name("checkpoints.sql").read_text(encoding="utf-8")
    with duckdb.connect(config={"threads": 2}) as db:
        result = db.execute(sql, {"entries": str(entries), "events": str(events)})
        keys = [field[0] for field in result.description]
        return [dict(zip(keys, row)) for row in result.fetchall()]


@unittest.skipUnless(duckdb, "Independent SQL replay requires DuckDB")
class CheckpointTests(unittest.TestCase):
    def test_nulls_do_not_restore_a_price_and_recovery_does_not_erase_a_break(self):
        # At t=0 Y wins a tie with Z. Duplicate Y prices at 25 invalidate Y.
        # Its recovery at 450 is reported before the second duplicate in the file.
        messages = [
            (0, "X", 0, 0.40),
            (0, "X", 1, 0.61),
            (0, "Y", 0, 0.43),
            (0, "Y", 1, 0.58),
            (0, "Z", 0, 0.45),
            (0, "Z", 1, 0.58),
            (25, "Y", 1, 0.58),
            (450, "Y", 1, 0.58),
            (25, "Y", 1, 0.58),
            (490, "X", 0, 0.40),
            (900, "Z", 1, None),
            (1000, "Y", 1, None),
            (2000, "Y", 1, 0.58),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            entries, events = Path(tmp) / "entries.csv", Path(tmp) / "events.csv"
            entries.write_text(
                "age_s,backup,omit,game,ms,market,line,first_side,first,second,p,q\n"
                "60,1,,g,100000,total,9.5,0,X,Y,0.4,0.58\n",
                encoding="utf-8",
            )
            with events.open("w", newline="", encoding="utf-8") as raw:
                writer = csv.writer(raw)
                writer.writerow(["game", "market", "line", "ms", "book", "side", "odds"])
                for t, book, side, cost in messages:
                    writer.writerow(
                        ["g", "total", 9.5, 100000 + t, book, side, 1 / cost if cost else None]
                    )
            rows = {r["delay_ms"]: r for r in sql_paths(entries, events)}
        self.assertEqual([rows[t]["cover"] for t in [0, 50, 500, 1000]], ["Y", "Z", "Y", None])
        self.assertIsNone(rows[50]["second_cost"])
        self.assertIsNone(rows[1000]["second_cost"])
        self.assertIsNone(rows[1000]["net"])
        self.assertGreater(rows[1000]["exposed"], 0)
        self.assertTrue(rows[500]["refreshed"])
        self.assertFalse(rows[500]["uninterrupted"])
        self.assertEqual(rows[500]["second_break_ms"], 25)
        self.assertTrue(rows[60000]["current"])
        self.assertFalse(rows[120000]["current"])

    def test_every_field_of_every_checkpoint(self):
        paths = sql_paths(DATA / "entries.csv", DATA / "events.csv.gz")
        reference = read("paths.csv")
        self.assertEqual((len(paths), len(reference)), (120, 120))
        for actual, expected in zip(paths, reference):
            self.assertEqual(actual.keys(), expected.keys())
            for column, value in actual.items():
                with self.subTest(game=actual["game"], ms=actual["delay_ms"], column=column):
                    if isinstance(value, float):
                        self.assertAlmostEqual(value, float(expected[column]), delta=1e-9)
                    else:
                        self.assertEqual("" if value is None else str(value), expected[column])


@unittest.skipUnless(duckdb, "Optional raw-file test requires DuckDB")
class ProjectionTests(unittest.TestCase):
    def test_contract_identity_withdrawals_and_scope(self):
        # Two opposite run lines must map to one signed home threshold.
        with tempfile.TemporaryDirectory() as tmp, duckdb.connect() as db:
            path = Path(tmp) / "game_date=2026-07-01" / "part-000.parquet"
            path.parent.mkdir()
            db.execute("""
                CREATE TABLE quotes AS
                SELECT 'game' AS game_id, 'Home' AS home_team, 'Away' AS away_team,
                       TIMESTAMP '2026-07-01 19:00:00' AS start_time,
                       TIMESTAMP '2026-07-01 18:00:00'+t*INTERVAL 1 MILLISECOND AS ts,
                       market, side, line::DOUBLE AS line, odds::DOUBLE AS odds,
                       suspended AS is_suspended, removed AS is_deleted,
                       contract AS contract_id, 'bet365' AS book, NULL::DOUBLE AS max_bet_size
                FROM (VALUES
                    (0,'run line','home',-1.5,1.8,false,false,NULL),
                    (1,'run line','away',1.5,2.0,false,false,NULL),
                    (2,'run line','home',-1.5,2.2,false,true,NULL),
                    (3,'run line','away',1.5,2.3,true,false,NULL),
                    (4,'moneyline','away',NULL,2.5,false,false,NULL),
                    (5,'total runs','over',8.5,1.9,false,false,NULL),
                    (6,'total runs','under',8.5,1.02,false,false,NULL),
                    (7,'total runs','over',8,2.0,false,false,NULL),
                    (8,'moneyline','home',NULL,2.0,false,false,'contract'),
                    (9,'1st half run line','home',-1.5,1.7,false,false,NULL),
                    (3600000,'moneyline','away',NULL,3.5,false,false,NULL)
                ) AS rows(t,market,side,line,odds,suspended,removed,contract)
            """)
            db.table("quotes").to_parquet(str(path))
            games = fixtures(db, [path])
            self.assertTrue(games["game"].stable)
            items = list(lines(db, path, games))
            self.assertEqual(
                [(c.market, c.twice_line) for c, _ in items], [(0, -3), (1, 17), (2, 0)]
            )
            self.assertEqual(
                [(e.key, e.decimal) for e in items[0][1]], [(0, 1.8), (1, 2.0), (0, 0.0), (1, 0.0)]
            )
            self.assertEqual([e.decimal for e in items[1][1]], [1.9, 0.0])
            self.assertEqual([e.decimal for e in items[2][1]], [2.5])
