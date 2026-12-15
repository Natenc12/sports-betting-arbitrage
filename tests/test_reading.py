"""Exercise the reading path using only files GitHub displays inline."""

import re
import unittest
from pathlib import Path

from replay import ROOT, read


def links(page):
    return re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8"))


class ReadingTests(unittest.TestCase):
    def test_native_study(self):
        home = ROOT / "README.md"
        destinations = links(home)
        self.assertIn("cases/README.md", destinations)
        self.assertTrue(any(p.endswith(".svg") for p in destinations))
        self.assertFalse(any(".html" in p for p in destinations))
        self.assertFalse((ROOT / "index.html").exists())

    def test_every_selected_game_is_readable_and_links_back_to_the_evidence(self):
        casebook = ROOT / "cases" / "README.md"
        self.assertTrue(casebook.is_file(), "Missing native case index")
        expected = {r["game"] for r in read("five_seconds.csv") if r["rule"] == "primary"}
        pages = {
            casebook.parent / name
            for name in links(casebook)
            if Path(name).parent == Path(".") and name.endswith(".md")
        }
        self.assertEqual(len(pages), len(expected))
        found = []
        for page in sorted(pages):
            case = page.read_text(encoding="utf-8")
            (game,) = set(re.findall(r"m~[0-9a-f]{8}", case))
            found.append(game)
            self.assertIn("README.md", links(page))
            self.assertIn("../evidence/paths.csv", links(page))
            self.assertIn("../evidence/intervals.csv", links(page))
            self.assertFalse(any(".html" in p for p in links(page)))
        self.assertCountEqual(found, expected)
