"""Cross-sport publication tests using the checked-in evidence, without a network."""

import csv
import unittest

from replay import ROOT

DATA = ROOT / "investigation" / "ledger"


def rows(name):
    with (DATA / (name + ".csv")).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


class ScopeTests(unittest.TestCase):
    def test_reader_can_open_the_studies_from_the_front_page(self):
        front = (ROOT / "README.md").read_text(encoding="utf-8")
        for page in (
            "investigation/README.md",
            "investigation/archive.md",
            "investigation/retail.md",
            "investigation/timing.md",
            "investigation/basketball.md",
            "investigation/scores.md",
            "investigation/costs.md",
            "investigation/receipts.md",
            "docs/baseball.md",
        ):
            with self.subTest(page=page):
                self.assertIn("](" + page + ")", front)
                self.assertTrue((ROOT / page).is_file())

    def test_archive_totals_are_traceable_to_distinct_files(self):
        files = rows("files")
        self.assertEqual(len(files), 127)
        self.assertEqual(len({f["sha256"] for f in files}), len(files))
        self.assertEqual(sum(int(f["bytes"]) for f in files), 5_211_476_347)
        self.assertEqual(sum(int(f["rows"]) for f in files), 1_251_154_157)
        self.assertEqual(len({f["dataset"] for f in files}), 6)

    def test_competitions_include_the_zeros(self):
        cells = rows("competitions")
        self.assertEqual(len({(r["period"], r["league"]) for r in cells}), len(cells))
        self.assertEqual(
            {r["league"] for r in cells},
            set("mlb kbo nfl ncaaf nba ncaab wnba nhl worldcup epl laliga ucl".split()),
        )
        self.assertEqual(sum(int(r["games"]) for r in cells), 5893)
        self.assertEqual(sum(int(r["boards"]) for r in cells), 9_368_825)
        self.assertEqual(sum(int(r["buffered"]) for r in cells), 712)
        self.assertEqual(sum(int(r["decisions"]) for r in cells), 78)
        self.assertEqual(sum(int(r["checked"]) for r in cells), 71)
