import tempfile
import sqlite3
import threading
import unittest
from pathlib import Path
from shop import Provider, Shop, monthly_cost


class ShopTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.provider = Provider(self.root / 'provider')
        self.shop = Shop(self.root / 'shop', self.provider)

    def tearDown(self):
        self.shop.close()
        self.provider.close()
        self.tmp.cleanup()

    def test_last_stock_has_one_buyer_across_connections(self):
        other = Shop(self.root / 'shop', self.provider)
        try:
            self.shop.reserve('o1')
            with self.assertRaises(ValueError):
                other.reserve('o2')
            self.assertEqual(self.shop.db.execute('SELECT qty FROM stock').fetchone()[0], 0)
            self.assertEqual(other.db.execute('SELECT COUNT(*) FROM orders').fetchone()[0], 1)
        finally:
            other.close()

    def test_payment_timeout_reconciled_after_restart(self):
        self.shop.reserve('o1')
        with self.assertRaises(TimeoutError):
            self.shop.pay('o1', 'p1', lose_response=True)
        self.assertEqual(self.shop.db.execute('SELECT state FROM orders').fetchone()[0], 'reserved')
        self.shop.close()
        self.shop = Shop(self.root / 'shop', self.provider)
        self.assertEqual(self.shop.reconcile('o1'), (2000, 0))
        self.shop.pay('o1', 'p1')
        self.assertEqual(self.provider.db.execute('SELECT COUNT(*) FROM ledger').fetchone()[0], 1)

    def test_simultaneous_buyers_cannot_oversell(self):
        start = threading.Barrier(2)
        outcomes = []
        failures = []
        def buyer(order):
            local = Shop(self.root / 'shop', None)
            try:
                start.wait(timeout=5)
                try:
                    local.reserve(order)
                    outcomes.append('bought')
                except ValueError as error:
                    self.assertEqual(str(error), 'out of stock')
                    outcomes.append('rejected')
            except BaseException as error:
                failures.append(error)
            finally:
                local.close()
        threads = [threading.Thread(target=buyer, args=(order,)) for order in ['o1','o2']]
        for thread in threads: thread.start()
        for thread in threads: thread.join(timeout=10)
        self.assertTrue(all(not thread.is_alive() for thread in threads))
        self.assertFalse(failures, failures)
        self.assertEqual(sorted(outcomes), ['bought', 'rejected'])
        self.assertEqual(self.shop.db.execute('SELECT qty FROM stock').fetchone()[0], 0)

    def test_order_insert_failure_rolls_back_reservation(self):
        self.shop.db.execute("CREATE TRIGGER fail_order BEFORE INSERT ON orders BEGIN SELECT RAISE(ABORT,'simulated failure'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.shop.reserve('o1')
        self.assertEqual(self.shop.db.execute('SELECT qty FROM stock').fetchone()[0], 1)
        self.assertEqual(self.shop.db.execute('SELECT COUNT(*) FROM orders').fetchone()[0], 0)

    def test_refund_needs_confirmation_budget_and_same_payload(self):
        self.shop.reserve('o1')
        self.shop.pay('o1', 'p1')
        with self.assertRaises(PermissionError):
            self.shop.refund('o1', 'r1', 300)
        with self.assertRaises(PermissionError):
            self.shop.refund('o1', 'large', 600, True)
        self.assertTrue(self.shop.refund('o1', 'r1', 300, True))
        self.assertFalse(self.shop.refund('o1', 'r1', 300, True))
        with self.assertRaises(ValueError):
            self.shop.refund('o1', 'r1', 200, True)
        with self.assertRaises(PermissionError):
            self.shop.refund('o1', 'r2', 201, True)
        self.assertEqual(self.shop.reconcile('o1'), (2000, 300))

    def test_bad_amount_rejected_before_reservation(self):
        for amount in [True, -1, 0, 1.5, '20']:
            with self.assertRaises(ValueError):
                self.shop.reserve('o1', amount)
        self.assertEqual(self.shop.db.execute('SELECT qty FROM stock').fetchone()[0], 1)

    def test_synthetic_cost_includes_manual_work(self):
        self.assertEqual(monthly_cost(), 1000)

    def test_confirmation_requires_boolean_true(self):
        self.shop.reserve('o1')
        self.shop.pay('o1', 'p1')
        for flag in ['false', 'yes', 1, [True], False, None]:
            with self.assertRaises(PermissionError):
                self.shop.refund('o1', 'r1', 300, flag)
        self.assertEqual(self.shop.reconcile('o1'), (2000, 0))


if __name__ == '__main__':
    unittest.main()
