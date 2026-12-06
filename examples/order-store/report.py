"""A complete SQLite example; synthetic data, in memory, standard library only."""
from pathlib import Path
import json
import sqlite3
import sys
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


def create_database():
    db = sqlite3.connect(":memory:")
    db.executescript((HERE / "schema.sql").read_text())
    with db:
        db.executemany("INSERT INTO customers VALUES (?,?)", [("C1", "Ana"), ("C2", "Bo")])
        db.executemany("INSERT INTO products VALUES (?,?,?)", [
            ("P1", "backpack", 4999), ("P2", "notebook", 1200)])
        db.executemany("INSERT INTO orders VALUES (?,?,?)", [
            ("O101", "C1", "2026-12-01"), ("O102", "C2", "2026-12-02"),
            ("O103", "C1", "2026-12-03")])
        db.executemany("INSERT INTO order_lines VALUES (?,?,?,?)", [
            ("O101", "P1", 2, 2000), ("O102", "P2", 1, 1200),
            ("O103", "P2", 3, 500)])
    return db


def report(db):
    return [{"customer_id": row[0], "name": row[1], "total_cents": row[2]}
            for row in db.execute(CUSTOMER_TOTALS)]


def usd(cents):
    return f"USD {cents // 100}.{cents % 100:02d}"


def main():
    db = create_database()
    try:
        start = perf_counter_ns()
        rows = report(db)
        elapsed = perf_counter_ns() - start
        for row in rows:
            print(f"{row['name']}: {usd(row['total_cents'])}")
        print("TOTAL: " + usd(sum(row["total_cents"] for row in rows)))
        # Available to an observer, not presented as a portable speed benchmark.
        if "--timing" in sys.argv:
            print(json.dumps({"sqlite_version": sqlite3.sqlite_version,
                              "one_query_elapsed_ns": elapsed,
                              "note": "Local observation; tiny synthetic dataset."}))
    finally:
        db.close()


if __name__ == "__main__": main()
