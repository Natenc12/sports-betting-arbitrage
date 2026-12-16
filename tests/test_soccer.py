"""Check the soccer payouts by set direction, and that a wrong count or amount is caught."""

import copy
import re
import unittest
from decimal import Decimal
from unittest.mock import patch

from investigation import audit
from investigation.tables import LEDGER, read, total

CHAPTER = LEDGER.parent / "exchanges.md"
GROUPS = ("first", "retry", "exposed", "none")
LABELS = {
    "Covered on the first try": "first",
    "Covered after retry": "retry",
    "Still exposed, using the scores": "exposed",
    "Bought nothing": "none",
    "Total": "total",
}
SHARES = Decimal(5)


def amount(cell):
    """Read a chapter cell such as **−$1,190** or +$7.81 as a Decimal."""
    text = cell.strip("* ").replace("−", "-").replace("$", "").replace(",", "")
    return Decimal(text)


def chapter_table(text):
    """Return the soccer result table as {group: (matches, yes, no, payout, gain)}."""
    header = "| Result | Matches | YES sets | NO sets | Payout | At submitted limits |"
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(header))
    table = {}
    for line in lines[start + 2 :]:
        if not line.startswith("|"):
            break
        cells = [c.strip() for c in line.strip("|").split("|")]
        label = LABELS[cells[0].strip("*")]
        table[label] = tuple(amount(c) for c in cells[1:6])
    return table


def expected_table(rows):
    """Derive the chapter values from the ledger, including the total row."""
    table = {
        r["outcome"]: (
            Decimal(r["matches"]),
            Decimal(r["yes"]),
            Decimal(r["no"]),
            Decimal(r["payout"]),
            round(Decimal(r["gain"]), 2),
        )
        for r in rows
    }
    table["total"] = (
        *(total(rows, k) for k in ("matches", "yes", "no", "payout")),
        round(total(rows, "gain"), 2),
    )
    return table


def substitute(rows):
    """Serve modified soccer rows to the audit and the real ledger for everything else."""
    return patch.object(
        audit,
        "read",
        side_effect=lambda name, **kw: rows if name == "soccer" else read(name, **kw),
    )


class SoccerLedger(unittest.TestCase):
    def setUp(self):
        self.rows = read("soccer")
        self.by = {r["outcome"]: r for r in self.rows}

    def test_groups_and_totals(self):
        self.assertEqual([r["outcome"] for r in self.rows], list(GROUPS))
        self.assertEqual(
            {g: (int(self.by[g]["yes"]), int(self.by[g]["no"])) for g in GROUPS},
            {"first": (21, 36), "retry": (34, 44), "exposed": (16, 14), "none": (1, 1)},
        )
        self.assertEqual(
            [self.by[g]["payout"] for g in GROUPS],
            ["465.0000000000", "610.0000000000", "115.0000000000", "0.0000000000"],
        )
        self.assertEqual(total(self.rows, "matches"), 167)
        self.assertEqual(total(self.rows, "payout"), 1190)
        self.assertEqual(total(self.rows, "cost"), Decimal("1244.455537"))

    def test_counts_are_whole_and_add_up(self):
        for r in self.rows:
            with self.subTest(group=r["outcome"]):
                for k in ("matches", "yes", "no"):
                    self.assertRegex(r[k], r"^\d+$")
                self.assertEqual(int(r["yes"]) + int(r["no"]), int(r["matches"]))
                self.assertRegex(r["payout"], r"^\d+\.\d{10}$")

    def test_cost_plus_gain_is_the_payout(self):
        for r in self.rows:
            with self.subTest(group=r["outcome"]):
                self.assertEqual(
                    Decimal(r["cost"]) + Decimal(r["gain"]), Decimal(r["payout"])
                )

    def test_covered_sets_pay_five_shares_per_winning_contract(self):
        for g in ("first", "retry"):
            r = self.by[g]
            with self.subTest(group=g):
                self.assertEqual(
                    Decimal(r["payout"]),
                    SHARES * int(r["yes"]) + 2 * SHARES * int(r["no"]),
                )
                self.assertEqual(Decimal(r["low"]), Decimal(r["high"]))
                self.assertEqual(Decimal(r["low"]), Decimal(r["gain"]))

    def test_exposed_payout_is_feasible_without_being_guaranteed(self):
        r = self.by["exposed"]
        cost = Decimal(r["cost"])
        least, paid, most = (
            cost + Decimal(r["low"]),
            Decimal(r["payout"]),
            cost + Decimal(r["high"]),
        )
        full = SHARES * int(r["yes"]) + 2 * SHARES * int(r["no"])
        self.assertEqual((least, paid, most), (45, 115, 195))
        self.assertEqual(most - least, SHARES * int(r["matches"]))
        self.assertTrue(0 <= least <= paid <= most <= full)
        self.assertLess(least, full)

    def test_unfilled_matches_are_nominal_zero(self):
        r = self.by["none"]
        for k in ("cost", "gain", "improved", "low", "high", "payout"):
            self.assertEqual(Decimal(r[k]), 0, k)


class SoccerAudit(unittest.TestCase):
    def mutate(self, change):
        rows = copy.deepcopy(read("soccer"))
        change({r["outcome"]: r for r in rows})
        return rows

    def assertCaught(self, change, message):
        with (
            substitute(self.mutate(change)),
            self.assertRaisesRegex(ValueError, message),
        ):
            audit.soccer()

    def test_unchanged_ledger_passes(self):
        with substitute(self.mutate(lambda by: None)):
            self.assertEqual(audit.soccer()[0], 167)

    def test_a_yes_set_relabeled_as_no(self):
        def change(by):
            by["first"]["yes"], by["first"]["no"] = "20", "37"

        self.assertCaught(change, "A complete set pays")

    def test_a_no_set_relabeled_as_yes_on_retry(self):
        def change(by):
            by["retry"]["yes"], by["retry"]["no"] = "35", "43"

        self.assertCaught(change, "A complete set pays")

    def test_an_extra_yes_set(self):
        def change(by):
            by["exposed"]["yes"] = "17"

        self.assertCaught(change, "YES and NO sets")

    def test_payout_changed_alone(self):
        def change(by):
            by["first"]["payout"] = "470.0000000000"

        self.assertCaught(change, "Cost plus gain")

    def test_cost_changed_alone(self):
        def change(by):
            by["retry"]["cost"] = "665.3286105000"

        self.assertCaught(change, "Cost plus gain")

    def test_consistent_money_with_the_wrong_sets(self):
        def change(by):
            r = by["first"]
            r["payout"] = "470.0000000000"
            for k in ("gain", "low", "high"):
                r[k] = str(Decimal(r[k]) + 5)

        self.assertCaught(change, "A complete set pays")

    def test_covered_position_with_a_range(self):
        def change(by):
            by["retry"]["high"] = "-50.3186105000"

        self.assertCaught(change, "one possible payout")

    def test_partial_contract(self):
        def change(by):
            r = by["exposed"]
            r["payout"] = "117.5000000000"
            r["gain"] = "-4.4513195000"

        self.assertCaught(change, "Whole contracts")

    def test_exposed_payout_beyond_the_held_legs(self):
        def change(by):
            r = by["exposed"]
            r["payout"] = "225.0000000000"
            for k in ("gain", "low", "high"):
                r[k] = str(Decimal(r[k]) + 110)

        self.assertCaught(change, "Exposed payout")

    def test_exposed_range_too_wide(self):
        def change(by):
            by["exposed"]["high"] = "78.0486805000"

        self.assertCaught(change, "Exposed payout")

    def test_unfilled_match_with_a_cost(self):
        def change(by):
            r = by["none"]
            r["cost"], r["gain"], r["low"], r["high"] = "1", "-1", "-1", "-1"

        self.assertCaught(change, "Unfilled matches")

    def test_price_improvement_below_the_gain_at_submitted_limits(self):
        """A better price only lowers the cost of the same fills, so it cannot lower the gain.

        A leg fills only with size at or below its submitted limit, and the fee
        p + 0.05 p (1 - p) rises with p. Retry limits come from prices visible at
        the second deadline, so the same legs fill and pay the same amount.
        """
        step = Decimal("0.0000000001")  # smallest change the ledger records
        for group in ("first", "retry", "exposed"):
            with self.subTest(group=group):

                def change(by, group=group):
                    r = by[group]
                    r["improved"] = str(Decimal(r["gain"]) - step)

                self.assertCaught(
                    change, f"Price improvement cannot lower the gain for {group}"
                )

    def test_price_improvement_equal_to_the_gain_passes(self):
        """No better price available leaves the gain unchanged, which is valid."""

        def change(by):
            for group in ("first", "retry", "exposed"):
                by[group]["improved"] = by[group]["gain"]

        with substitute(self.mutate(change)):
            self.assertEqual(audit.soccer()[0], 167)


class SoccerChapter(unittest.TestCase):
    def setUp(self):
        self.text = CHAPTER.read_text(encoding="utf-8")
        self.rows = read("soccer")

    def test_table_shows_the_ledger(self):
        self.assertEqual(chapter_table(self.text), expected_table(self.rows))

    def test_worked_payout_matches_the_first_group(self):
        r = self.rows[0]
        paid = int(Decimal(r["payout"]))
        self.assertIn(
            f"{r['yes']} YES sets at $5 and {r['no']} NO sets at $10 return ${paid}",
            self.text,
        )
        self.assertIn(
            f"one winning contract per set would give ${SHARES * int(r['matches'])}",
            self.text,
        )

    def test_both_directions_are_described(self):
        self.assertIn("YES on all three pays on one contract", self.text)
        self.assertIn("NO on all three pays on two", self.text)
        self.assertNotRegex(self.text, r"\bOne pays\.")

    def test_a_wrong_count_in_the_chapter_is_detected(self):
        expected = expected_table(self.rows)
        for old, new in (
            ("| 57 | 21 | 36 | $465 |", "| 57 | 20 | 37 | $465 |"),
            ("| 57 | 21 | 36 | $465 |", "| 57 | 21 | 36 | $285 |"),
            ("| **72** | **95** |", "| **73** | **94** |"),
            ("| $115 | −$6.95 |", "| $115 | +$6.95 |"),
        ):
            with self.subTest(change=new):
                self.assertIn(old, self.text)
                changed = self.text.replace(old, new, 1)
                self.assertNotEqual(chapter_table(changed), expected)

    def test_design_points_to_the_decision_standard(self):
        design = (LEDGER.parent / "protocols" / "soccer.md").read_text(encoding="utf-8")
        self.assertNotIn("PLAN.md", design)
        self.assertEqual(
            len(
                re.findall(
                    r"\(scope\.md#15-what-would-make-this-worth-building\)", design
                )
            ),
            2,
        )


if __name__ == "__main__":
    unittest.main()
