import unittest
import threading
from demo import (descriptor_trace,controlled_lost_update,locked_update,
                  has_wait_cycle,BoundedQueue,PersistenceModel)


class CoordinationChecks(unittest.TestCase):
    def test_duplicate_offset_survives_original_close(self):
        self.assertEqual(descriptor_trace(),['ab','cd','ab','ef'])

    def test_interleaving_distinguishes_read_modify_write_from_lock(self):
        self.assertEqual(controlled_lost_update(),1)
        self.assertEqual(locked_update(),2)
        self.assertTrue(has_wait_cycle({'P':['Q'],'Q':['P']}))
        self.assertFalse(has_wait_cycle({'P':['Q'],'Q':[]}))

    def test_backpressure_retains_exactly_one_pending_item(self):
        queue=BoundedQueue(2);pending=list('ABC');taken=[]
        while pending or queue.items:
            if pending and queue.offer(pending[0]):pending.pop(0)
            if len(queue.items)==2 or not pending:taken.append(queue.take())
            self.assertLessEqual(len(queue.items),2)
        self.assertEqual(taken,list('ABC'))
        queue.close()
        with self.assertRaises(ValueError):queue.offer('D')

    def test_blocked_producer_resumes_and_close_wakes_waiter(self):
        queue=BoundedQueue(1);queue.offer('A');ready=threading.Event();outcome=[]
        def producer():
            ready.set()
            try:outcome.append(queue.put('B'))
            except ValueError:outcome.append('closed')
        worker=threading.Thread(target=producer,daemon=True)
        worker.start();self.assertTrue(ready.wait(2))
        self.assertEqual(queue.take(),'A')
        worker.join(2);self.assertFalse(worker.is_alive())
        self.assertEqual(outcome,[True]);self.assertEqual(queue.take(),'B')
        queue.offer('A');ready.clear();outcome.clear()
        worker=threading.Thread(target=producer,daemon=True)
        worker.start();self.assertTrue(ready.wait(2));queue.close()
        worker.join(2);self.assertFalse(worker.is_alive())
        self.assertEqual(outcome,['closed']);self.assertEqual(queue.take(),'A')
        self.assertIsNone(queue.take(block=True))

    def test_sync_protocol_keeps_complete_content_for_both_namespace_outcomes(self):
        fs=PersistenceModel();fs.write_candidate();fs.sync_candidate();fs.replace()
        self.assertNotIn(b'<unavailable>',fs.crash_outcomes())
        self.assertEqual(fs.crash_outcomes(),{b'v1',b'v2'})
        fs.sync_directory();self.assertEqual(fs.crash_outcomes(),{b'v2'})

    def test_directory_sync_cannot_substitute_for_data_sync_in_model(self):
        fs=PersistenceModel();fs.write_candidate();fs.replace();fs.sync_directory()
        self.assertIn(b'<unavailable>',fs.crash_outcomes())


if __name__=='__main__':unittest.main()
