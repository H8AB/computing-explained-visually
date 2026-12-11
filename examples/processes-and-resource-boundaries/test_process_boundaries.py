from collections import Counter
import unittest
from demo import io_schedule,run_child,environment_snapshot,priority_schedule,quota_equivalent,memory_admit


class ProcessBoundaryChecks(unittest.TestCase):
    def test_io_blocking_differs_from_ready_wait(self):
        x=io_schedule();self.assertEqual(x['segments'],[(0,1,'A'),(1,3,'B'),(3,5,'A')]);self.assertEqual(x['completion'],{'B':3,'A':5});self.assertEqual(x['ready_wait'],{'A':0,'B':1});self.assertEqual(x['total_cpu'],x['makespan'])
        self.assertEqual(sum(end-start for start,end,name in x['segments'] if name=='A'),3)

    def test_real_child_reads_to_eof_and_reports_exact_result(self):
        self.assertEqual(run_child('invoice 7\ninvoice 5\n'),dict(stdout='12\n',stderr='',exit_code=0))
        self.assertEqual(run_child(''),dict(stdout='0\n',stderr='',exit_code=0))
        self.assertEqual(run_child('invoice 7\ninvoice 5'),dict(stdout='12\n',stderr='',exit_code=0))

    def test_invalid_child_input_has_distinct_exit_and_no_success_output(self):
        for data in ['bad\n','invoice -1\n','invoice 1000000\n']:
            result=run_child(data);self.assertEqual(result,dict(stdout='',stderr='invalid invoice record\n',exit_code=2))

    def test_child_environment_change_does_not_mutate_parent_configuration(self):
        self.assertEqual(environment_snapshot(),dict(child_values=['before','changed'],parent_value='before'))

    def test_priority_inheritance_changes_inversion_not_total_cpu_work(self):
        no,yes=priority_schedule(False),priority_schedule(True)
        self.assertEqual(no,dict(segments=[(0,2,'L'),(2,6,'M'),(6,7,'L'),(7,8,'H')],completion={'M':6,'L':7,'H':8},H_lock_wait=6))
        self.assertEqual(yes,dict(segments=[(0,3,'L'),(3,4,'H'),(4,8,'M')],completion={'L':3,'H':4,'M':8},H_lock_wait=2))
        for model in [no,yes]:
            work=Counter()
            for start,end,name in model['segments']:work[name]+=end-start
            self.assertEqual(work,dict(L=3,M=4,H=1))

    def test_quota_units_and_memory_limit_boundaries(self):
        self.assertEqual(quota_equivalent(),2);self.assertEqual(quota_equivalent(50000,100000),.5)
        self.assertEqual(memory_admit(),dict(proposed_mib=544,admitted=False,charged_after_mib=480))
        self.assertEqual(memory_admit(480,32),dict(proposed_mib=512,admitted=True,charged_after_mib=512))
        self.assertFalse(memory_admit(480,33)['admitted'])


if __name__=='__main__':unittest.main()
