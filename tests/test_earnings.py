"""Original NBA earnings must reconcile with the two disjoint fee periods."""

import csv
import shutil
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from investigation import earnings, tables

HEADLINE = {"sample": "original", "order": "cheap", "series": "dense", "lag": "5"}
CHARGED = {"period": "charged", "opening": "cheap", "lag": "5"}
EARLIER = {"period": "earlier", "opening": "cheap", "lag": "5"}


def negate(value):
    return str(-Decimal(value))


def matches(row, where):
    return all(row[k] == v for k, v in where.items())


class PublishedTables(unittest.TestCase):
    def test_headline_is_exact(self):
        value = earnings.original()
        self.assertIsInstance(value, Decimal)
        self.assertEqual(value, Decimal("6.9711544000"))

    def test_every_order_and_delay_reconciles(self):
        self.assertEqual(earnings.check(), 24)

    def test_other_rows_come_from_the_table(self):
        self.assertEqual(earnings.original("dear", 10), Decimal("-9.7976611500"))


class Mutations(unittest.TestCase):
    """Each test alters a private copy of the two tables."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.ledger = Path(folder.name)
        for name in ("basketball", "periods"):
            shutil.copy(tables.LEDGER / (name + ".csv"), self.ledger)
        patcher = patch.object(tables, "LEDGER", self.ledger)
        patcher.start()
        self.addCleanup(patcher.stop)

    def edit(self, name, change):
        path = self.ledger / (name + ".csv")
        with path.open(encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            fields, rows = reader.fieldnames, list(reader)
        rows = change(rows)
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)

    def alter(self, name, where, **changes):
        """Apply a function to named columns of the one row matching `where`."""

        def change(rows):
            hits = [r for r in rows if matches(r, where)]
            self.assertEqual(len(hits), 1, where)
            for column, function in changes.items():
                hits[0][column] = function(hits[0][column])
            return rows

        self.edit(name, change)

    def shift(self, name, where, **amounts):
        self.alter(
            name,
            where,
            **{
                column: (lambda v, d=d: str(Decimal(v) + Decimal(d)))
                for column, d in amounts.items()
            },
        )

    def drop(self, name, where):
        self.edit(name, lambda rows: [r for r in rows if not matches(r, where)])

    def rejects(self):
        with self.assertRaises(ValueError):
            earnings.original()

    def test_unchanged_copy_passes(self):
        self.assertEqual(earnings.original(), Decimal("6.9711544000"))

    def test_consistent_change_moves_the_result(self):
        for name, where in (("basketball", HEADLINE), ("periods", CHARGED)):
            self.shift(
                name, where, paid="-0.01", floor="0.01", stress="0.01", stress10="0.01"
            )
        self.assertEqual(earnings.original(), Decimal("6.9811544000"))

    # Flipped signs

    def test_headline_sign_flip(self):
        self.alter("basketball", HEADLINE, stress=negate)
        self.rejects()

    def test_sign_flip_hidden_inside_a_period(self):
        self.alter("basketball", HEADLINE, stress=negate)
        self.shift("periods", CHARGED, stress="-13.9423088")
        self.rejects()

    def test_period_sign_flip(self):
        self.alter("periods", CHARGED, stress=negate)
        self.rejects()

    def test_sign_flip_on_another_order_and_delay(self):
        self.alter("basketball", dict(HEADLINE, order="dear", lag="10"), stress=negate)
        self.rejects()

    def test_floor_sign_flip(self):
        self.alter("basketball", HEADLINE, floor=negate)
        self.rejects()

    # Missing components

    def test_missing_period(self):
        self.drop("periods", EARLIER)
        self.rejects()

    def test_missing_period_on_another_order_and_delay(self):
        self.drop("periods", dict(CHARGED, opening="thin", lag="100"))
        self.rejects()

    def test_missing_headline(self):
        self.drop("basketball", HEADLINE)
        self.rejects()

    def test_reserve_left_out(self):
        self.alter("basketball", HEADLINE, stress=lambda v: "9.9661544000")
        self.shift("periods", CHARGED, stress="2.995")
        self.rejects()

    # Double counting

    def test_duplicated_period_row(self):
        self.edit(
            "periods", lambda rows: rows + [r for r in rows if matches(r, CHARGED)]
        )
        self.rejects()

    def test_overlapping_period_is_not_additive(self):
        with patch.object(earnings, "PERIODS", ("earlier", "charged", "other")):
            self.rejects()

    def test_same_period_twice(self):
        with patch.object(earnings, "PERIODS", ("earlier", "charged", "charged")):
            self.rejects()

    def test_headline_counts_a_period_twice(self):
        self.shift("basketball", HEADLINE, stress="1.8211544")
        self.rejects()

    def test_game_shared_between_periods(self):
        self.shift("basketball", HEADLINE, games="-1")
        self.rejects()

    # Other money errors

    def test_cent_moved_from_net_to_cost(self):
        for name, where in (("basketball", HEADLINE), ("periods", CHARGED)):
            self.shift(name, where, paid="0.01", floor="-0.01")
        self.rejects()

    def test_rounded_net(self):
        self.alter("basketball", HEADLINE, stress=lambda v: "6.971154")
        self.rejects()

    def test_floor_in_cents(self):
        self.alter("basketball", HEADLINE, floor=lambda v: str(Decimal(v) * 100))
        self.rejects()

    def test_one_cent_reserve_charged_at_half_a_cent(self):
        self.shift("basketball", HEADLINE, stress10="2.995")
        self.shift("periods", CHARGED, stress10="1.745")
        self.shift("periods", EARLIER, stress10="1.25")
        self.rejects()

    def test_open_position_is_not_priced(self):
        for name, where in (("basketball", HEADLINE), ("periods", CHARGED)):
            self.shift(name, where, open="1", opened="1")
        self.rejects()


if __name__ == "__main__":
    unittest.main()
