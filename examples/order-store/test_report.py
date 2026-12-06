import sqlite3
import unittest
import tempfile
from pathlib import Path
from report import create_database, import_orders, report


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

    def import_text(self, text):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'input.csv'
            path.write_text('order_id,customer_id,ordered_on,product_id,quantity,unit_price_cents\n'+text)
            return import_orders(self.db, path)

    def test_whitespace_cleaning_and_multiple_order_lines(self):
        self.assertEqual(self.import_text(' O104 , C1 ,2026-12-04,P1,1,100\nO104,C1,2026-12-04,P2,2,200\n'),2)
        self.assertEqual(report(self.db)[0]['total_cents'],6000)

    def test_invalid_second_row_rolls_back_entire_file(self):
        for invalid in ['O105,C1,2026-02-30,P1,1,100',
                        'O105,C1,2026-12-04,P1,1.5,100',
                        'O105,missing,2026-12-04,P1,1,100']:
            with self.subTest(row=invalid), self.assertRaises((ValueError,sqlite3.IntegrityError)):
                self.import_text('O104,C1,2026-12-04,P1,1,100\n'+invalid+'\n')
            self.assertEqual(self.db.execute("SELECT COUNT(*) FROM orders WHERE id='O104'").fetchone()[0],0)

    def test_conflicts_duplicates_and_bad_columns_are_not_silently_cleaned(self):
        for text in ['O104,C1,2026-12-04,P1,1,100\nO104,C2,2026-12-04,P2,1,100\n',
                     'O104,C1,2026-12-04,P1,1,100\nO104,C1,2026-12-04,P1,1,100\n',
                     'O104,C1,2026-12-04,P1,1,100,unexpected\n']:
            with self.assertRaises((ValueError,sqlite3.IntegrityError)):
                self.import_text(text)
            self.assertEqual(self.db.execute("SELECT COUNT(*) FROM orders WHERE id='O104'").fetchone()[0],0)

    def test_import_does_not_commit_or_rollback_caller_transaction(self):
        self.db.execute("UPDATE customers SET name='Pending' WHERE id='C1'")
        with self.assertRaises(ValueError):
            self.import_text('O104,C1,2026-12-04,P1,1,100\n')
        self.assertTrue(self.db.in_transaction)
        self.assertEqual(self.db.execute("SELECT name FROM customers WHERE id='C1'").fetchone()[0],'Pending')
        self.db.rollback()
        self.assertEqual(self.db.execute("SELECT name FROM customers WHERE id='C1'").fetchone()[0],'Ana')


if __name__ == "__main__": unittest.main()
