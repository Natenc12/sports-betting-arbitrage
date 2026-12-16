"""Stress the archive accounting on tiny local Parquet files."""

import csv
import hashlib
import io
import shutil
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

from investigation import archive as aa

try:
    import duckdb
except ImportError:
    duckdb = None
H = "{:064x}".format  # well-formed fake digests for manifest-only cases


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.root = self.tmp / "archive"

    def manifest(self, rows):
        path = self.tmp / "manifest.csv"
        with path.open("w", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerows([aa.FIELDS, *rows])
        return path

    def parquet(
        self, rel, n
    ):  # write n rows, return the manifest fields after "dataset"
        target = self.root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        with duckdb.connect() as db:
            db.execute(
                f"COPY (SELECT * FROM range({n})) TO ? (FORMAT parquet)", [str(target)]
            )
        data = target.read_bytes()
        return [rel, hashlib.sha256(data).hexdigest(), len(data), n]


class ManifestOnlyTests(Case):
    def test_counts_and_selection(self):
        m = self.manifest(
            [
                ["wave1", "wave1/a.parquet", H(1), 10, 3],
                ["wave1", "wave1/b.parquet", H(2), 20, 5],
                ["wave2", "wave2/a.parquet", H(3), 30, 7],
            ]
        )
        counts, errors = aa.audit(m)
        self.assertEqual(errors, [])
        self.assertEqual(dict(counts["wave1"]), {"files": 2, "bytes": 30, "rows": 8})
        self.assertEqual(list(aa.audit(m, datasets=["wave2"])[0]), ["wave2"])
        for bad in ([], [""], ["Wave1"], ["wave1", "wave3"]):
            with self.assertRaises(ValueError):
                aa.audit(m, datasets=bad)
        with redirect_stderr(io.StringIO()):
            self.assertEqual(aa.main([str(m), "--dataset", "wave"]), 2)

    def test_unsafe_duplicate_and_malformed_rows(self):
        rows = [
            ["w", "../escape.parquet", H(1), 1, 1],
            ["w", "/etc/abs.parquet", H(2), 1, 1],
            ["w", "a\\b.parquet", H(3), 1, 1],
            ["w", "w/./a.parquet", H(4), 1, 1],
            ["w", "w/x.parquet", H(5), 1, 1],  # line 6: the only clean row
            ["w", "W/X.parquet", H(6), 1, 1],  # same file on macOS/Windows
            ["v", "v/copy.parquet", H(5), 1, 1],  # checksum already used on line 6
            ["v", "v/n.parquet", H(7), "1e3", -1],
            ["v", "v/short.parquet", H(8), 1],
        ]
        counts, errors = aa.audit(self.manifest(rows))
        self.assertEqual(counts, {})
        self.assertEqual(
            {int(e.split()[2].rstrip(":")) for e in errors}, {2, 3, 4, 5, 7, 8, 9, 10}
        )


@unittest.skipIf(
    duckdb is None, "duckdb is needed to write and read the Parquet fixtures"
)
class RootTests(Case):
    def setUp(self):
        super().setUp()
        self.files = [
            ["wave1", *self.parquet("wave1/a.parquet", 3)],
            ["wave1", *self.parquet("wave1/b.parquet", 5)],
            ["wave2", *self.parquet("wave2/c.parquet", 7)],
        ]

    def kinds(self, errors):
        return {tuple(e.split()[:2]) for e in errors}

    def test_clean_archive_passes(self):
        counts, errors = aa.audit(self.manifest(self.files), self.root)
        self.assertEqual(errors, [])
        self.assertEqual(sum(c["rows"] for c in counts.values()), 15)

    def test_swapped_contents_keep_grand_totals_but_fail_per_file(self):
        a, c, spare = (
            self.root / "wave1/a.parquet",
            self.root / "wave2/c.parquet",
            self.tmp / "spare",
        )
        a.rename(spare)
        c.rename(a)
        spare.rename(c)
        counts, errors = aa.audit(self.manifest(self.files), self.root)
        on_disk = sum(p.stat().st_size for p in self.root.rglob("*.parquet"))
        self.assertEqual(
            on_disk, sum(c["bytes"] for c in counts.values())
        )  # totals cannot see the swap
        self.assertLessEqual(
            {
                (f"{rel}:", what)
                for rel in ("wave1/a.parquet", "wave2/c.parquet")
                for what in ("sha256", "rows")
            },
            self.kinds(errors),
        )

    def test_swapped_manifest_rows_are_caught_only_by_parquet_footers(self):
        rows = [list(r) for r in self.files]
        rows[0][4], rows[1][4] = (
            5,
            3,
        )  # same grand total; hashes and sizes still correct
        _, errors = aa.audit(self.manifest(rows), self.root)
        self.assertEqual(
            self.kinds(errors),
            {("wave1/a.parquet:", "rows"), ("wave1/b.parquet:", "rows")},
        )

    def test_truncated_missing_and_stray_files(self):
        m = self.manifest(self.files)
        b = self.root / "wave1/b.parquet"
        b.write_bytes(b.read_bytes()[:-8])  # interrupted copy: footer gone
        shutil.copy(self.root / "wave1/a.parquet", self.root / "wave1/a (1).parquet")
        (self.root / "wave2/c.parquet").unlink()
        _, errors = aa.audit(m, self.root)
        self.assertLessEqual(
            {("wave1/b.parquet:", w) for w in ("sha256", "bytes", "rows")},
            self.kinds(errors),
        )
        self.assertTrue(any(e.startswith("wave2/c.parquet: missing") for e in errors))
        self.assertTrue(
            any(
                e.startswith("wave1/a (1).parquet: Parquet file is not in")
                for e in errors
            )
        )
        self.assertFalse(
            any("wave2/c" in e for e in aa.audit(m, self.root, ["wave1"])[1])
        )  # unselected


if __name__ == "__main__":
    unittest.main()
