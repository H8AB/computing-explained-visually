"""Maintainer checks, not student exercises."""
import csv
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest
from analyze import summarize, write_summary

HERE = Path(__file__).parent


class AnalyzerChecks(unittest.TestCase):
    def test_complete_example(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "summary.csv"
            totals, total = write_summary(HERE / "purchases.csv", out)
            self.assertEqual(total, Decimal("54.89"))
            self.assertEqual(totals["groceries"], Decimal("20.00"))
            with out.open(newline="") as a, (HERE / "expected-summary.csv").open(newline="") as b:
                self.assertEqual(list(csv.reader(a)), list(csv.reader(b)))

    def test_bad_input_does_not_create_output(self):
        for value in ["NaN", "Infinity", "-1.00", "1.234", "", "1e2", "9999999999999999999999999999.99"]:
            with self.subTest(value=value), tempfile.TemporaryDirectory() as folder:
                source, out = Path(folder)/"in.csv", Path(folder)/"out.csv"
                source.write_text("date,category,amount\n2026-11-01,food,"+value+"\n")
                with self.assertRaises(ValueError):
                    write_summary(source, out)
                self.assertFalse(out.exists())

    def test_total_limit_is_enforced_before_output(self):
        with tempfile.TemporaryDirectory() as folder:
            source, out = Path(folder)/"in.csv", Path(folder)/"out.csv"
            source.write_text("date,category,amount\n2026-11-01,a,999999999.99\n2026-11-01,b,0.01\n")
            with self.assertRaises(ValueError): write_summary(source, out)
            self.assertFalse(out.exists())

    def test_invalid_date_or_missing_category(self):
        for row in ["2026-02-30,food,1.00", "2026-11-01,,1.00", "20261101,food,1.00"]:
            with tempfile.TemporaryDirectory() as folder:
                source = Path(folder)/"in.csv"
                source.write_text("date,category,amount\n"+row+"\n")
                with self.assertRaises(ValueError): summarize(source)

    def test_existing_output_is_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)/"out.csv"
            out.write_text("keep me")
            with self.assertRaises(FileExistsError): write_summary(HERE/"purchases.csv", out)
            self.assertEqual(out.read_text(), "keep me")

    def test_input_cannot_be_output(self):
        with self.assertRaises(ValueError):
            write_summary(HERE/"purchases.csv", HERE/"purchases.csv")


if __name__ == "__main__": unittest.main()
