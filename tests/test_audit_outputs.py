"""Check that the prominent audit/ evidence follows from the shipped rows and code.

Offline and standard library only. The audit/starts.sql check runs only when DuckDB
is installed. Pairing and scoring of hits.csv are covered in test_hit_scores.py.
"""
import csv
import importlib.util
import tempfile
import unittest
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree

from audit import figure, index, score
from investigation import nba

AUDIT = Path(__file__).resolve().parents[1] / "audit"
SIX = timedelta(hours=6)
SVG = "{http://www.w3.org/2000/svg}"


def table(name):
    with (AUDIT / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


class AuditOutputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = score.read()
        cls.paired = score.pairs(cls.rows)

    def test_figure_is_regenerated_from_the_rows_and_well_formed(self):
        drawing = figure.render(self.rows)
        self.assertEqual(drawing, figure.render(self.rows))
        self.assertEqual((AUDIT / "reversal.svg").read_bytes(), drawing.encode("utf-8"))
        root = ElementTree.fromstring(drawing)
        self.assertEqual((root.tag, root.get("viewBox")), (SVG + "svg", "0 0 860 412"))
        self.assertTrue(root.findtext(SVG + "title") and root.findtext(SVG + "desc"))
        self.assertEqual(len(root.findall(f".//{SVG}circle")), 4)
        # One changed second-game box score in the reused-ID group must change the drawing.
        _, today = next(p for p in self.paired if p[0].game_id == p[1].game_id)
        changed = [r._replace(box_hits=int(not r.box_hits)) if r == today else r for r in self.rows]
        self.assertNotEqual(figure.render(changed), drawing)

    def test_games_csv_rows_and_totals(self):
        self.assertEqual((AUDIT / "games.csv").read_bytes(), index.games_csv(self.paired))
        games = table("games.csv")
        sums = [sum(int(g[c]) for g in games) for c in index.GAME_COLUMNS[4:]]
        self.assertEqual([len(games), *sums], [55, 441, 292, 198])

    def test_starts_threshold_and_join_counts(self):
        starts, flags = table("starts.csv"), {}
        for s in starts:
            first, last = (datetime.strptime(s[k], index.STAMP) for k in ("earliest_utc", "latest_utc"))
            self.assertEqual(s["review"], str(int(last - first > SIX)), s["game_id"])
            self.assertEqual(s["starts"] == "1", first == last, s["game_id"])
            flags[s["game_id"]] = s["review"] == "1"
        several = sum(int(s["starts"]) > 1 for s in starts)
        self.assertEqual((len(starts), len(flags), several, sum(flags.values())), (1168, 1168, 977, 165))
        wrong = [r for r in self.rows if (r.box_hits > 0) != r.archive_won]
        hit_flags = sum(flags[r.game_id] for r in self.rows)
        missed = sum(not flags[r.game_id] for r in wrong)
        self.assertEqual((len(self.rows), hit_flags, len(wrong), missed), (10407, 2362, 465, 134))
        same = {(a.box_id, b.box_id): a.game_id for a, b in self.paired if a.game_id == b.game_id}
        self.assertEqual((len(same), sum(flags[g] for g in same.values())), (55, 55))
        g = index.guardrail(index.read_starts(), self.rows, self.paired)
        self.assertEqual(tuple(g), (1168, 977, 165, 10407, 2362, 465, 331, 55, 55, ()))

    def test_nearby_table_covers_each_disagreement_in_its_time_group(self):
        flags = {s.game_id: int(s.review) for s in index.read_starts()}
        wrong = [r for r in self.rows if r.archive_won != (r.box_hits > 0)]
        nearby = [{k: int(v) for k, v in row.items()} for row in table("nearby.csv")]
        self.assertEqual([(d["review"], d["utc_day_later"]) for d in nearby],
                         [(0, 0), (0, 1), (1, 0), (1, 1)])
        for d in nearby:
            cases = [r for r in wrong if flags[r.game_id] == d["review"]
                     and (r.start_utc.date() > r.local_date) == d["utc_day_later"]]
            self.assertEqual((d["disagreements"], d["games"]),
                             (len(cases), len({r.box_id for r in cases})))
        fields = ("next_available", "next_equal", "both_available", "both_prev_equal",
                  "both_next_equal", "next_with_pa", "next_with_pa_equal")
        missed = [sum(d[key] for d in nearby if d["review"] == 0) for key in fields]
        self.assertEqual(missed, [134, 134, 98, 35, 98, 131, 131])

    def test_missing_mapping_and_flag_drift_are_rejected(self):
        kept = [s for s in index.read_starts() if s.game_id != self.rows[0].game_id]
        with self.assertRaisesRegex(ValueError, "lacks 1 "):
            index.guardrail(kept, self.rows, self.paired)
        lines = (AUDIT / "starts.csv").read_bytes().split(b"\n")
        lines[1] = lines[1][:-1] + (b"0" if lines[1].endswith(b"1") else b"1")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "starts.csv"
            path.write_bytes(b"\n".join(lines))
            with self.assertRaisesRegex(ValueError, "review flag"):
                index.read_starts(path)

    def test_six_hour_boundary_is_strict_in_python(self):
        t, second = datetime(2026, 4, 8, 0, 5), timedelta(seconds=1)
        index.starts_csv([("a", t, t + SIX, 2, False), ("b", t, t + SIX + second, 2, True)])
        for bad in (("a", t, t + SIX, 2, True), ("b", t, t + SIX + second, 2, False)):
            with self.assertRaisesRegex(ValueError, "six-hour"):
                index.starts_csv([bad])

    @unittest.skipUnless(importlib.util.find_spec("duckdb"), "DuckDB is not installed")
    def test_six_hour_boundary_is_strict_in_starts_sql(self):
        import duckdb
        t, minute = datetime(2026, 4, 8, 0, 5), timedelta(minutes=1)
        props = [("a", t), ("a", t + SIX), ("b", t), ("b", t + SIX + minute),
                 ("b", t + SIX + minute), ("c", t)]
        with duckdb.connect() as db:
            db.execute("CREATE TABLE props (game_id VARCHAR, start_time TIMESTAMP)")
            db.executemany("INSERT INTO props VALUES (?, ?)", props)
            found = db.execute((AUDIT / "starts.sql").read_text(encoding="utf-8")).fetchall()
        self.assertEqual([(g, n, bool(r)) for g, _, _, n, r in found],
                         [("a", 2, False), ("b", 2, True), ("c", 1, False)])
        index.starts_csv(found)  # the SQL output satisfies the Python rule as well


class OpenedAtQuote(unittest.TestCase):
    def test_nineteen_openings_at_alert_prices_against_order_by_order(self):
        opened = [s for s in nba.replay() if s.opened]
        retried = [s for s in opened if s.slot > 1]
        self.assertEqual((len(opened), sum(s.covered for s in opened), len(retried)), (19, 19, 7))
        at_alert, net = sum(s.margin for s in opened), sum(s.net for s in opened)
        found = [v.quantize(Decimal("0.01"))
                 for v in (at_alert, sum(s.margin for s in retried), net, at_alert - net)]
        self.assertEqual(found, [Decimal(x) for x in ("2.29", "1.18", "-2.03", "4.33")])


if __name__ == "__main__":
    unittest.main()
