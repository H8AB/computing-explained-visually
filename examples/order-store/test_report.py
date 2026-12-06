import sqlite3
import unittest
from report import create_database, report


class OrderStoreChecks(unittest.TestCase):
    def setUp(self): self.db = create_database()
    def tearDown(self): self.db.close()

    def test_historical_prices_and_grouping(self):
        self.assertEqual(report(self.db), [
            {"customer_id": "C1", "name": "Ana", "total_cents": 5500},
            {"customer_id": "C2", "name": "Bo", "total_cents": 1200}])
        with self.db:
            self.db.execute("UPDATE products SET current_price_cents=9999 WHERE id='P1'")
        self.assertEqual(sum(r['total_cents'] for r in report(self.db)), 6700)

    def test_reject_invalid_references_and_quantities(self):
        for sql,params in [
            ("INSERT INTO orders VALUES (?,?,?)", ("bad", "missing", "2026-12-01")),
            ("INSERT INTO order_lines VALUES (?,?,?,?)", ("O101", "P2", 0, 500))]:
            with self.assertRaises(sqlite3.IntegrityError):
                with self.db: self.db.execute(sql,params)

    def test_integer_cents_and_nonnull_identity_are_enforced(self):
        for sql,params in [
            ("INSERT INTO customers VALUES (?,?)", (None,"Unknown")),
            ("INSERT INTO order_lines VALUES (?,?,?,?)", ("O101","P2",1.5,500)),
            ("INSERT INTO order_lines VALUES (?,?,?,?)", ("O101","P2",1,500.5))]:
            with self.assertRaises(sqlite3.IntegrityError):
                with self.db: self.db.execute(sql,params)

    def test_transaction_rolls_back_as_a_unit(self):
        with self.assertRaises(sqlite3.IntegrityError):
            with self.db:
                self.db.execute("INSERT INTO orders VALUES ('O104','C1','2026-12-04')")
                self.db.execute("INSERT INTO order_lines VALUES ('O104','missing',1,500)")
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM orders WHERE id='O104'").fetchone()[0],0)


if __name__ == "__main__": unittest.main()
