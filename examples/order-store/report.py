"""A complete SQLite example; synthetic data, in memory, standard library only."""
from pathlib import Path
import argparse
import csv
from datetime import date
import json
import re
import sqlite3
from time import perf_counter_ns

HERE = Path(__file__).parent
CUSTOMER_TOTALS = """
SELECT c.id, c.name, SUM(l.quantity * l.unit_price_cents) AS total_cents
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.id
JOIN order_lines AS l ON l.order_id = o.id
GROUP BY c.id, c.name
ORDER BY c.id
"""


FIELDS = ['order_id', 'customer_id', 'ordered_on', 'product_id', 'quantity', 'unit_price_cents']


def import_orders(db, path):
    """Trim boundary whitespace, validate, then import the WHOLE file atomically.

    Customers/products are separate authoritative reference data, not inferred
    from misspelled names. Duplicate lines and conflicting order facts abort.
    """
    if db.in_transaction:
        raise ValueError('Import requires no active caller transaction')
    count = 0
    with Path(path).open(encoding='utf-8-sig', newline='') as source, db:
        reader = csv.DictReader(source)
        if reader.fieldnames is None or [s.strip() for s in reader.fieldnames] != FIELDS:
            raise ValueError('Expected columns in order: ' + ','.join(FIELDS))
        reader.fieldnames = FIELDS
        for line, row in enumerate(reader, 2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f'Line {line}: wrong number of fields')
            row = {key: value.strip() for key, value in row.items()}
            if not all(row.values()):
                raise ValueError(f'Line {line}: empty field')
            if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', row['ordered_on']):
                raise ValueError(f'Line {line}: date must be YYYY-MM-DD')
            date.fromisoformat(row['ordered_on'])  # Also reject impossible dates.
            values = []
            for key in ['quantity', 'unit_price_cents']:
                if not re.fullmatch(r'[0-9]+', row[key]):
                    raise ValueError(f'Line {line}: {key} must be an integer')
                values.append(int(row[key]))
            quantity, cents = values
            if not 1 <= quantity <= 1000 or not 0 <= cents <= 999999999:
                raise ValueError(f'Line {line}: quantity or price outside teaching bounds')
            previous = db.execute('SELECT customer_id, ordered_on FROM orders WHERE id=?',
                                  (row['order_id'],)).fetchone()
            facts = (row['customer_id'], row['ordered_on'])
            if previous is None:
                db.execute('INSERT INTO orders VALUES (?,?,?)', (row['order_id'], *facts))
            elif previous != facts:
                raise ValueError(f'Line {line}: conflicting facts for one order ID')
            db.execute('INSERT INTO order_lines VALUES (?,?,?,?)',
                       (row['order_id'], row['product_id'], quantity, cents))
            count += 1
    return count


def create_database(csv_path=None):
    db = sqlite3.connect(":memory:")
    db.executescript((HERE / "schema.sql").read_text())
    with db:
        db.executemany("INSERT INTO customers VALUES (?,?)", [("C1", "Ana"), ("C2", "Bo")])
        db.executemany("INSERT INTO products VALUES (?,?,?)", [
            ("P1", "backpack", 4999), ("P2", "notebook", 1200)])
    try:
        import_orders(db, csv_path or HERE/'orders.csv')
    except Exception:
        db.close()
        raise
    return db


def report(db):
    return [{"customer_id": row[0], "name": row[1], "total_cents": row[2]}
            for row in db.execute(CUSTOMER_TOTALS)]


def usd(cents):
    return f"USD {cents // 100}.{cents % 100:02d}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', type=Path, default=HERE/'orders.csv')
    parser.add_argument('--timing', action='store_true')
    args = parser.parse_args()
    db = create_database(args.csv)
    try:
        start = perf_counter_ns()
        rows = report(db)
        elapsed = perf_counter_ns() - start
        for row in rows:
            print(f"{row['name']}: {usd(row['total_cents'])}")
        print("TOTAL: " + usd(sum(row["total_cents"] for row in rows)))
        # Available to an observer, not presented as a portable speed benchmark.
        if args.timing:
            print(json.dumps({"sqlite_version": sqlite3.sqlite_version,
                              "one_query_elapsed_ns": elapsed,
                              "query_plan": list(db.execute('EXPLAIN QUERY PLAN '+CUSTOMER_TOTALS)),
                              "note": "Local observation; tiny synthetic dataset."}))
    finally:
        db.close()


if __name__ == "__main__": main()
