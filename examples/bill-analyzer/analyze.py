"""A deterministic teaching example. Python 3.9+, standard library only."""
import argparse
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
import re

MAX_TOTAL = Decimal("999999999.99")  # Explicit teaching scope, not arbitrary-size accounting.


def summarize(source):
    totals = {}
    running_total = Decimal("0.00")
    with Path(source).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != ["date", "category", "amount"]:
            raise ValueError("Expected exactly: date,category,amount")
        for number, row in enumerate(reader, start=2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Row {number}: wrong number of columns")
            try:
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["date"]):
                    raise ValueError("date must use YYYY-MM-DD")
                date.fromisoformat(row["date"])
                category = row["category"].strip()
                amount_text = row["amount"].strip()
                if not category:
                    raise ValueError("category is empty")
                if not re.fullmatch(r"\d+(?:\.\d{1,2})?", amount_text):
                    raise ValueError("amount must be nonnegative with at most 2 decimals")
                amount = Decimal(amount_text)
                if not amount.is_finite():
                    raise ValueError("amount must be finite")
                if amount > MAX_TOTAL:
                    raise ValueError("amount exceeds USD 999999999.99 teaching limit")
                running_total += amount
                if running_total > MAX_TOTAL:
                    raise ValueError("total exceeds USD 999999999.99 teaching limit")
            except (ValueError, InvalidOperation) as exc:
                raise ValueError(f"Row {number}: {exc}") from exc
            totals[category] = totals.get(category, Decimal("0.00")) + amount
    return totals


def write_summary(source, destination):
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve():
        raise ValueError("Output must be different from input")
    totals = summarize(source)  # Validate the whole input before creating output.
    grand_total = sum(totals.values(), Decimal("0.00"))
    with destination.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["category", "amount_USD"])
        for category, amount in sorted(totals.items()):
            writer.writerow([category, f"{amount:.2f}"])
        writer.writerow(["TOTAL", f"{grand_total:.2f}"])
    return totals, grand_total


def main():
    parser = argparse.ArgumentParser(description="Summarize synthetic USD purchases.")
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        totals, grand = write_summary(args.source, args.destination)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Error: {exc}\n")
    for category, amount in sorted(totals.items()):
        print(f"{category}: USD {amount:.2f}")
    print(f"TOTAL: USD {grand:.2f}")


if __name__ == "__main__":
    main()
