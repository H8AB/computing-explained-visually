import sqlite3
import unittest
from fractions import Fraction
from demo import (constraint_trace,setup_stock,place_order,transaction_trace,autocommit_counterexample,
                  DOCUMENTS,ranked,cached_result_allowed,confusion,brier)


class DatabasePolicyChecks(unittest.TestCase):
    def test_integrity_and_sql_null_rules_on_actual_engine(self):
        outcomes,count,total,weak,nulls,coercion=constraint_trace()
        self.assertEqual(set(outcomes.values()),{'rejected'})
        self.assertEqual((count,total),(1,1200));self.assertTrue(weak)
        self.assertEqual(nulls,2);self.assertEqual(coercion,(12,'integer'))

    def test_transaction_guard_prevents_third_order_after_two_units(self):
        conn=sqlite3.connect(':memory:',isolation_level=None);setup_stock(conn)
        try:
            self.assertEqual(place_order(conn),(1,1))
            self.assertEqual(place_order(conn),(0,2))
            with self.assertRaises(ValueError):place_order(conn)
            self.assertEqual(conn.execute('SELECT qty FROM stock').fetchone()[0],0)
            self.assertEqual(conn.execute('SELECT COUNT(*) FROM orders').fetchone()[0],2)
        finally:conn.close()

    def test_statement_abort_does_not_undo_prior_statement(self):
        self.assertEqual(autocommit_counterexample(),(1,0))
        conn=sqlite3.connect(':memory:',isolation_level=None);setup_stock(conn)
        try:
            conn.execute('BEGIN');conn.execute('UPDATE stock SET qty=qty-1')
            with self.assertRaises(sqlite3.IntegrityError):conn.execute('INSERT INTO orders VALUES(0)')
            self.assertEqual(conn.execute('SELECT qty FROM stock').fetchone()[0],1)
            conn.execute('ROLLBACK')
            self.assertEqual(conn.execute('SELECT qty FROM stock').fetchone()[0],2)
        finally:conn.close()

    def test_wal_snapshot_and_explicit_rollback_results(self):
        self.assertEqual(transaction_trace(),((2,0),(1,1),(2,2,1)))

    def test_permissions_apply_before_ranking_and_before_cache_reuse(self):
        self.assertEqual(ranked(DOCUMENTS),['A2'])
        self.assertEqual(ranked(DOCUMENTS,filter_first=False),[])
        self.assertTrue(cached_result_allowed(7,7,DOCUMENTS[0]))
        self.assertFalse(cached_result_allowed(7,8,DOCUMENTS[0]))
        deleted=[dict(d,active=False) if d['id']=='A2' else dict(d) for d in DOCUMENTS]
        self.assertEqual(ranked(deleted),[])
        self.assertEqual(DOCUMENTS[0]['active'],True)

    def test_base_rate_counts_and_separate_bin_oracles(self):
        rare,precision=confusion(10000,100)
        common,other=confusion(10000,1000)
        self.assertEqual(rare,{'TP':90,'FN':10,'FP':495,'TN':9405})
        self.assertEqual((precision,other),(Fraction(2,13),Fraction(2,3)))
        self.assertEqual(sum(rare.values()),10000);self.assertEqual(sum(common.values()),10000)
        self.assertEqual(brier([Fraction(4,5)]*10,[1]*8+[0]*2),Fraction(4,25))
        self.assertEqual(brier([1,0],[1,0]),0)


if __name__=='__main__':unittest.main()
