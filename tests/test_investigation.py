"""Cross-sport publication tests using the checked-in evidence, without a network."""

import csv
import unittest
from decimal import Decimal
from unittest.mock import patch

from investigation import audit
from investigation.tables import read
from replay import ROOT

DATA = ROOT / "investigation" / "ledger"


def rows(name):
    with (DATA / (name + ".csv")).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


class ScopeTests(unittest.TestCase):
    def test_reader_can_open_the_studies_from_the_front_page(self):
        front = (ROOT / "README.md").read_text(encoding="utf-8")
        for page in (
            "audit/README.md",
            "audit/methods.md",
            "audit/hits.csv",
            "audit/games.csv",
            "audit/starts.sql",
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

    def test_retail_margins_add_before_rounding(self):
        totals = audit.retail_margins(read("competitions"))
        self.assertEqual(totals, (Decimal("93.1476832596"), Decimal("56.9959968909")))
        self.assertEqual([f"{x:.2f}" for x in totals], ["93.15", "57.00"])

    def test_retail_catches_an_incorrect_sign_in_each_reserve(self):
        for field in ("half_cent", "one_cent"):
            with self.subTest(field=field):
                cells = read("competitions")
                row = next(
                    r for r in cells if r["league"] == "ncaab" and r["period"] == "six"
                )
                row[field] = str(-Decimal(row[field]))

                def changed(name, *, cells=cells, **filters):
                    return cells if name == "competitions" else read(name, **filters)

                error = self.assertRaisesRegex(ValueError, f"ncaab.*{field}")
                with patch.object(audit, "read", changed), error:
                    audit.retail()

    def test_competitions_include_the_zeros(self):
        cells = rows("competitions")
        self.assertEqual(len({(r["period"], r["league"]) for r in cells}), len(cells))
        self.assertEqual(
            {r["league"] for r in cells},
            {
                "mlb",
                "kbo",
                "nfl",
                "ncaaf",
                "nba",
                "ncaab",
                "wnba",
                "nhl",
                "worldcup",
                "epl",
                "laliga",
                "ucl",
            },
        )
        self.assertEqual(sum(int(r["games"]) for r in cells), 5893)
        self.assertEqual(sum(int(r["boards"]) for r in cells), 9_368_825)
        self.assertEqual(sum(int(r["buffered"]) for r in cells), 712)
        self.assertEqual(sum(int(r["decisions"]) for r in cells), 78)
        self.assertEqual(sum(int(r["checked"]) for r in cells), 71)
