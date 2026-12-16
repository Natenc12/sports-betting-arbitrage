"""Check the reported findings against the extract, all intervals and native exhibits."""

import re
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from unittest.mock import patch

import replay
from replay import ROOT, check, compute, formatted, read
from study import render
from study.archive import inventory
from study.engine import BOOKS
from study.schedule_check import summary


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.games, cls.entries, cls.tables, cls.observed, cls.tapes = compute()

    def test_sample_against_reference(self):
        check(self.tables)
        self.assertEqual((sum(self.observed.values()), len(self.observed)), (810060, 22))
        self.assertEqual((len(self.entries), len(self.tables["paths.csv"])), (12, 120))

    def test_cli_accepts_display_case_and_shows_the_uncovered_first_stake(self):
        argv = ["replay.py", "--game", "M~7D21E2FF", "--ms", "60000"]
        computed = (self.games, self.entries, self.tables, self.observed, self.tapes)
        with (
            patch("sys.argv", argv),
            patch.object(replay, "compute", return_value=computed),
            patch("builtins.print") as output,
        ):
            replay.main()
        output.assert_any_call("No qualifying second price. First stake exposed: $51.94.")

    def test_six_streams_by_backward_search(self):
        # Independent of Board.apply: look backward through groups of raw decimal prices.
        channels = self.tables["at_alert.csv"]
        self.assertEqual(len(channels), 72)
        for entry in self.entries:
            for row in [r for r in channels if r["game"] == entry.contract.game]:
                key = 2 * BOOKS.index(row["book"]) + row["side"]
                groups = {}
                for event in self.tapes[entry.contract]:
                    if event.key == key and event.ms <= entry.ms:
                        groups.setdefault(event.ms, []).append(event.decimal)
                last = max(groups)
                self.assertEqual(groups[last], [row["odds"]])
                start = last
                for ms in sorted(groups, reverse=True):
                    if groups[ms] != groups[last]:
                        break
                    start = ms
                self.assertEqual(
                    (row["report_age_ms"], row["run_age_ms"]), (entry.ms - last, entry.ms - start)
                )
        old = [r for r in channels if r["run_age_ms"] > 60000]
        self.assertEqual((len(old), len({r["game"] for r in old})), (17, 8))
        self.assertEqual(sum(r["role"] in ("first", "second") for r in old), 3)
        self.assertEqual(sum(r["role"].startswith("backup") for r in old), 10)
        self.assertEqual(sum(r["book"] == "bet365" for r in old), 14)
        selected = [r for r in channels if r["role"] in ("first", "second")]
        self.assertEqual(sum(r["size"] == 0 for r in selected), 7)
        self.assertEqual(sum(r["size"] is None for r in selected), 17)
        self.assertTrue(all((r["book"] == "betrivers") == (r["size"] == 0) for r in selected))

    def test_cost_setting_keeps_the_same_alerts_and_order(self):
        for reserve, expected in [(0.005, (12, 12)), (0.01, (10, 3))]:
            pairs = sum(e.p + e.q < 1 - reserve - 1e-9 for e in self.entries)
            backups = sum(e.p + e.r <= 1 - reserve + 1e-9 for e in self.entries)
            self.assertEqual((pairs, backups), expected)

    def test_distinct_start_clocks(self):
        data = render.context()
        unprotected = [
            r for r in read("five_seconds.csv") if r["rule"] == "pair" and not r["spare"]
        ]
        self.assertEqual(len(unprotected), 97)
        self.assertEqual(sum(float(r["p"]) > float(r["q"]) for r in unprotected), 17)
        self.assertEqual(sum(r["gap_ms"] > 0 for r in data["cases"]), 7)
        self.assertEqual(
            sum(r["first_ms"] < r["ms"] and r["second_ms"] < r["ms"] for r in data["cases"]), 2
        )
        for variant, expected in zip(
            data["variants"], [(102, 96, 94, 89, 0), (12, 12, 11, 12, 0), (6, 6, 6, 5, 0)]
        ):
            self.assertEqual(
                tuple(variant[k] for k in ("n", "held", "uninterrupted", "current", "refreshed")),
                expected,
            )
        primary = {r["game"]: r for r in read("five_seconds.csv") if r["rule"] == "primary"}
        for point in self.tables["paths.csv"]:
            if point["delay_ms"] == 5000:
                recorded = primary[point["game"]]
                self.assertAlmostEqual(float(recorded["net"]), point["net"], places=9)
                for flag in ("held", "uninterrupted", "current", "refreshed", "cover_updated"):
                    self.assertEqual(point[flag], recorded[flag] == "True")

    def test_archive_denominators(self):
        self.assertEqual(sum(int(r["bytes"]) for r in inventory()), 496464096)
        games = read("games.csv")
        self.assertEqual(len(games), 565)
        self.assertEqual(sum(int(r["raw_rows"]) for r in games), 149734016)
        self.assertEqual(sum(g["start_ms"] != g["latest_ms"] for g in games), 100)
        self.assertEqual(sum(int(g["screened_rows"] or 0) > 0 for g in games), 427)
        books = read("books.csv")
        for row in books:
            self.assertEqual(
                int(row["priced"]), sum(int(row[x]) for x in ["missing", "zero", "positive"])
            )
            self.assertLessEqual(int(row["priced"]), int(row["messages"]))
        self.assertEqual(
            sum(int(g["screened_rows"] or 0) for g in games),
            sum(int(row["messages"]) for row in books),
        )
        quantities = ["messages", "priced", "positive", "missing", "zero", "ambiguous_rows"]
        self.assertEqual(
            [sum(int(r[k]) for r in books) for k in quantities],
            [14307483, 14000343, 0, 13763375, 236968, 1848143],
        )

    def test_endpoint_story(self):
        records = self.tables["checkpoints.csv"]
        at_five = next(r for r in records if r["delay_ms"] == 5000)
        self.assertEqual(
            [at_five[k] for k in ("held", "uninterrupted", "current", "refreshed")], [12, 11, 12, 0]
        )
        self.assertAlmostEqual(at_five["priced"], 15.28, places=2)
        at_minute = next(r for r in records if r["delay_ms"] == 60000)
        self.assertEqual(at_minute["known"], 11)
        self.assertAlmostEqual(at_minute["priced"], 7.36, places=2)
        self.assertAlmostEqual(at_minute["exposed"], 51.94, places=2)
        self.assertAlmostEqual(at_minute["downside"], -44.58, places=2)
        first = self.tables["next.csv"]
        self.assertEqual(sum(r["delay_ms"] is None or r["delay_ms"] > 5000 for r in first), 22)
        self.assertEqual(
            Counter(r["status"] for r in first),
            dict(worse=12, better=3, same=6, silent=2, ambiguous=1),
        )
        self.assertEqual(len({r["game"] for r in first if r["status"] == "worse"}), 10)
        self.assertEqual(sum(r["control_ms"] is not None for r in self.tables["matches.csv"]), 2)

    def test_selected_messages_are_not_counted_as_distinct_prices(self):
        messages = sorted(
            (e.contract.game, r.ms - e.ms, BOOKS[r.key // 2], r.decimal)
            for e in self.entries
            for r in self.tapes[e.contract]
            if r.key in (e.first, e.second) and e.ms < r.ms <= e.ms + 5000
        )
        self.assertEqual(
            messages,
            [
                ("m~6476d5be", 273, "fanduel", 2.46),
                ("m~6476d5be", 674, "fanduel", 2.5),
                ("m~9485478d", 282, "draftkings", 1.6993007),
            ],
        )
        casebook = (ROOT / "cases/README.md").read_text(encoding="utf-8")
        choices = {
            "m~6476d5be": "[Mariners −1.5](reds-mariners.md)",
            "m~9485478d": "[Mets +1.5](braves-mets.md)",
        }
        expected = [
            f"| {ms} ms | {book} · {choices[game]} | {price:.2f} |".lower()
            if book == "fanduel"
            else f"| {ms} ms | {book} · {choices[game]} | {price} |".lower()
            for game, ms, book, price in sorted(messages, key=lambda row: row[1])
        ]
        self.assertEqual(re.findall(r"^\| \d+ ms .+$", casebook.lower(), re.MULTILINE), expected)

    def test_coverage_counts_time_without_double_counting_state_changes(self):
        from study.charts import gaps

        missing = {}
        for e in self.entries:
            game = e.contract.game
            rows = [r for r in self.tables["intervals.csv"] if r["game"] == game]
            absent = gaps(rows)
            expected = sum(
                min(300000, r["stop_ms"]) - r["start_ms"] for r in rows if r["net"] is None
            )
            self.assertEqual(sum(b - a for a, b in absent), expected, game)
            for index, (a, b) in enumerate(absent):
                self.assertLess(a, b)
                if index:
                    self.assertLess(absent[index - 1][1], a)
            if absent:
                missing[game] = absent
        spans = [span for gaps_for_game in missing.values() for span in gaps_for_game]
        self.assertEqual((len(missing), len(spans)), (10, 18))
        self.assertEqual(sum(end == 300000 for start, end in spans), 4)
        self.assertEqual(min(b - a for a, b in spans), 636)
        self.assertEqual(missing["m~6476d5be"], [(298828, 299464)])
        self.assertEqual(missing["m~7d21e2ff"], [(59902, 72922)])
        self.assertEqual(
            next(
                r["start_ms"]
                for r in self.tables["intervals.csv"]
                if r["game"] == "m~9da8e750" and r["net"] is None
            ),
            60001,
        )
        seattle = [
            r
            for r in self.tables["intervals.csv"]
            if r["game"] == "m~6476d5be" and r["start_ms"] < 1000 and not r["held"]
        ]
        self.assertEqual(sum(s["stop_ms"] - s["start_ms"] for s in seattle), 401)

    def test_sensitivity_counts(self):
        choices = render.context()
        self.assertEqual(
            choices["ages"], [[5, 28, 1], [60, 102, 12], [120, 121, 20], [900, 152, 43]]
        )
        self.assertEqual([n for book, n in choices["omissions"]], [6, 9, 5, 10, 8, 11, 7])
        groups = {r["game"] for r in choices["cases"]}
        for row in read("entries.csv"):
            if row["omit"]:
                self.assertIn(row["game"], groups)
                self.assertNotIn(row["omit"], (row["first"], row["second"], row["spare"]))
        self.assertEqual(len(read("combined.csv")), 16)
        self.assertEqual(len(read("earliest.csv")), 16)
        self.assertEqual(formatted(list(summary(None))), read("identity.csv")[:2])

    def test_timeline_matches_every_checkpoint(self):
        for entry in self.entries:
            key = entry.contract.game
            steps = [r for r in self.tables["intervals.csv"] if r["game"] == key]
            self.assertEqual(steps[0]["start_ms"], 0)
            self.assertEqual(steps[-1]["stop_ms"], 300001)
            for i, r in enumerate(steps):
                self.assertLess(r["start_ms"], r["stop_ms"])
                if i:
                    self.assertEqual(r["start_ms"], steps[i - 1]["stop_ms"])
                for column in ("first_offset", "second_offset", "cover_offset"):
                    if r[column] is not None:
                        self.assertLessEqual(r[column], r["start_ms"])
            for point in self.tables["paths.csv"]:
                if point["game"] != key:
                    continue
                ms = point["delay_ms"]
                (active,) = [s for s in steps if s["start_ms"] <= ms < s["stop_ms"]]
                for k in (
                    "held",
                    "uninterrupted",
                    "current",
                    "refreshed",
                    "cover",
                    "net",
                    "net_full",
                    "exposed",
                ):
                    self.assertEqual(active[k], point[k], (key, ms, k))
                for side in ("first", "second", "cover"):
                    offset = active[side + "_offset"]
                    self.assertEqual(
                        point[side + "_age_ms"], None if offset is None else ms - offset
                    )

    def test_figures_regenerate(self):
        for name, body in render.files().items():
            self.assertEqual((ROOT / name).read_text(encoding="utf-8") == body, True, name)
        for path in (ROOT / "docs/figures").glob("*.svg"):
            figure = ET.parse(path)
            for name in ("title", "desc"):
                self.assertTrue(figure.findtext("{http://www.w3.org/2000/svg}" + name), path)
        steps = render.seattle_segments(render.context())
        self.assertEqual(
            [(t, round(p, 2)) for t, p in steps], [(0, 1.92), (86, 0.21), (276, 1.25), (674, 1.92)]
        )

    def test_empty_schedule_cannot_reuse_published_numbers(self):
        data = render.context()
        data["identity"] = [render.converted(r) for r in formatted(summary({}))]
        with patch.object(render, "context", return_value=data):
            page = render.files()["docs/interactive/index.html"]
        paragraph = next(line for line in page.splitlines() if "Fixture identity." in line)
        self.assertIn("0 IDs and 0 alerts", paragraph)
        self.assertNotIn("389 IDs", paragraph)

    def test_local_document_links(self):
        for pattern in ("*.md", "cases/*.md", "docs/**/*.md", "evidence/*.md", "study/*.md", "investigation/**/*.md"):
            for doc in ROOT.glob(pattern):
                self.check_document(doc)

    def check_document(self, doc):
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
            if link.startswith("https://"):
                continue
            path, _, anchor = link.partition("#")
            target = (doc.parent / path).resolve() if path else doc
            self.assertTrue(target.is_relative_to(ROOT) and target.exists(), (doc, link))
            if anchor:
                headings = re.findall(
                    r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.MULTILINE
                )
                self.assertIn(
                    anchor,
                    [re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings],
                )
