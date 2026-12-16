"""Verify the claims that connect multiple published tables and chapters."""

import contextlib
import importlib.util
import io
import re
import shutil
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

from investigation import audit, costs, demo, menus, plots, resample
from investigation.archive import MANIFEST
from investigation.archive import audit as audit_manifest
from investigation.tables import LEDGER, read, total

ROOT = LEDGER.parents[1]
HAS_NUMPY = importlib.util.find_spec("numpy") is not None


class PublishedChecks(unittest.TestCase):
    def test_all_csv_tables_have_descriptions_and_counts(self):
        index = (LEDGER / "README.md").read_text(encoding="utf-8")
        found = re.findall(
            r"^\| \[[^\]]+\]\(([a-z_]+)\.csv\) \| ([\d,]+) \|", index, re.MULTILINE
        )
        self.assertCountEqual(
            [n for n, _ in found], [p.stem for p in LEDGER.glob("*.csv")]
        )
        self.assertEqual(len(found), 75)
        for name, n in found:
            rows = read(name)
            self.assertEqual(f"{len(rows):,}", n, name)
            self.assertFalse(any(None in r or None in r.values() for r in rows), name)
        self.assertEqual(sum(int(v.replace(",", "")) for _, v in found), 8077)

    def test_designs_cover_every_number_once(self):
        source = (LEDGER.parent / "protocols" / "README.md").read_text(encoding="utf-8")
        plans = re.findall(r"^- \[(\d+)\. ", source, re.MULTILINE)
        self.assertEqual(sorted(int(x) for x in plans), list(range(1, 67)))

    def test_distinct_archives_and_distinct_workloads(self):
        summaries, errors = audit_manifest(MANIFEST)
        self.assertEqual(errors, [])
        self.assertEqual(audit.recordings(), (22, 2368166294, 72530789, 1561119))
        self.assertEqual(audit.retail(), (9368825, 5893, 712, 78, 71))
        self.assertEqual(audit.mainlines(summaries), (972, 210, 21, 19, 0))
        self.assertEqual(len({(r["sport"], r["game"]) for r in read("alerts")}), 331)
        self.assertEqual(
            audit.compute(), (324975834, 4931317180, Decimal("23.77210565"))
        )
        self.assertEqual(audit.completion(), (175, 459, 4584, 5375, 108, 121229583))
        self.assertEqual(len({r["sha256"] for r in read("versions")}), 164)
        self.assertEqual(total(read("versions"), "rows"), 9920956)
        self.assertEqual(total(read("binary_scope"), "records"), 497187)
        self.assertEqual(len(read("binary_scope")), 15)

    def test_no_recording_can_contribute_twice_under_a_new_hour(self):
        records = read("recordings")
        records[-1]["sha256"] = records[0]["sha256"]
        with (
            patch.object(
                audit,
                "read",
                side_effect=lambda name, **kw: (
                    records if name == "recordings" else read(name, **kw)
                ),
            ),
            self.assertRaisesRegex(ValueError, "Duplicate key"),
        ):
            audit.recordings()

    def test_exchanges(self):
        self.assertEqual(audit.exchange(), (22375273, Decimal("-2.0339283")))
        self.assertEqual(
            audit.receipts(),
            (Decimal("-42.475425"), Decimal("-41.994655"), Decimal("-16.238107")),
        )
        matches = read("quantities")
        self.assertEqual(total(matches, "pairs"), 47)
        self.assertEqual(total(matches, "positive"), 43)
        self.assertEqual(round(total(matches, "balanced"), 2), Decimal("18.48"))
        self.assertEqual(
            total(read("states"), "states") - total(read("states"), "observed_states"),
            941,
        )
        retry = [r for r in read("retries", lag=5) if int(r["slot"]) > 1]
        self.assertEqual(
            [
                total(retry, k)
                for k in ("opened", "negative_before_reserve", "negative_after_reserve")
            ],
            [7, 6, 7],
        )
        result = read("nba_scores", lag=5)[0]
        self.assertEqual(
            [
                int(result[k])
                for k in (
                    "signals",
                    "openings",
                    "joint_payout",
                    "max_payout",
                    "graded_payout",
                    "possible_double",
                    "graded_double",
                )
            ],
            [22, 19, 133, 232, 133, 15, 0],
        )
        self.assertEqual(
            audit.soccer(),
            (
                167,
                Decimal("29.53"),
                Decimal("-54.46"),
                Decimal("-124.46"),
                Decimal("25.54"),
            ),
        )

    def test_rerun_the_paid_months_and_low_usage_exceptions(self):
        fixed = costs.check()
        self.assertEqual(fixed.games, 54)
        self.assertEqual(round(fixed.net(50), 2), Decimal("12.05"))
        self.assertEqual(round(fixed.net(100), 2), Decimal("-15.36"))
        free = menus.verify()
        self.assertEqual(len(free), 3)
        positive = [x for _, _, _, x in free if x.one_cent > 0]
        self.assertEqual(
            [(x.credits, x.games, x.requests) for x in positive],
            [(294, 1, "nhl=spread")],
        )

    def test_all_figure_sources(self):
        plots.verify()
        for p in plots.FIGURES.glob("*.svg"):
            root = ElementTree.parse(p).getroot()
            for tag in ("title", "desc"):
                self.assertTrue(root.find("{*}" + tag).text.strip(), p)
            for rect in root.iter("{*}rect"):
                self.assertGreaterEqual(float(rect.attrib["width"]), 0, p)
                self.assertGreaterEqual(float(rect.attrib["height"]), 0, p)

    def test_audit_is_readable_and_shows_what_the_numbers_mean(self):
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            audit.report()
        for num in (
            "1,251,154,157",
            "2,368,166,294",
            "72,530,789",
            "9,368,825",
            "4,931,317,180",
            "+6.97",
            "-2.03",
            "42,655",
            "2,291",
            "167",
        ):
            self.assertIn(num, buf.getvalue())

    @unittest.skipUnless(HAS_NUMPY, "NumPy is optional")
    def test_draw_whole_dates(self):
        self.assertEqual([n for _, n, _ in resample.repeat()], [1383, 1373])
        _, mean, lo, hi = list(resample.baseball())[-1]
        self.assertEqual([round(x, 2) for x in (mean, lo, hi)], [-7.15, -15.13, 0.81])

    @unittest.skipUnless(shutil.which("c++"), "A C++17 compiler is optional")
    def test_both_native_instruments(self):
        with tempfile.TemporaryDirectory() as folder:
            demo.run(Path(folder))
