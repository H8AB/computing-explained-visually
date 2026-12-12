import unittest
import demo
class DataVersionChecks(unittest.TestCase):
    def test_current_and_history_are_distinct(self):
        r=demo.records();self.assertEqual(r['current_cny_cents'],100);self.assertEqual(r['retained_amounts_cny_cents'],[120,100]);self.assertEqual(r['sources'],['receipt-R7','refund-F2'])
    def test_stale_edit_cannot_overwrite_correction(self):
        r=demo.records();self.assertEqual(r['stale_write'],'rejected');self.assertEqual(r['correction_times'],['10:00','10:05'])
    def test_outer_join_null_aggregate(self):
        r=demo.sql_report();self.assertEqual(r['groups'],[['Ana',2,2,1,10,10.0],['Bo',1,1,1,20,20.0],['Cy',1,0,0,None,None]])
    def test_where_and_on_have_different_membership(self):
        r=demo.sql_report();self.assertEqual(r['where_customers'],['Bo']);self.assertEqual(r['on_customers'],['Ana','Bo','Cy']);self.assertEqual((r['joined_rows'],r['orders']),(4,3))
    def test_acceptance_boundary(self):
        self.assertEqual(demo.checkout(4999),5499);self.assertEqual(demo.checkout(5000),5000);self.assertEqual(demo.checkout(5001),5001)
    def test_invalid_subtotals(self):
        for x in [0,-1,True,1.5,'5000']:
            with self.assertRaises(ValueError):demo.checkout(x)
    def test_real_git_bisect_and_revert_preserve_history(self):
        r=demo.git_history();self.assertEqual(r,{'first_bad':'C','reverted_price':100,'history_length':6,'original_C_retained':True,'F_is_new_commit':True})
