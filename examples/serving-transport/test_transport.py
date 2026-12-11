import unittest
from demo import decode_schedule,OrderedBytes,retry_plan,Generation,ChunkBuffer


class ServingChecks(unittest.TestCase):
    def test_batch_admission_preserves_work_but_removes_idle_slot(self):
        requests=[{'id':'A','arrival':0,'decode_steps':3},{'id':'B','arrival':0,'decode_steps':1},{'id':'C','arrival':1,'decode_steps':2}]
        rows,finish,time=decode_schedule(requests)
        static,_,static_time=decode_schedule(requests,continuous=False)
        self.assertEqual((time,static_time),(3,5))
        self.assertEqual(finish,{'B':1,'A':3,'C':3})
        self.assertEqual(sum(len(row) for _,row in rows),6)
        self.assertEqual(sum(len(row) for _,row in static),6)
        self.assertTrue(all(len(row)<=2 for _,row in rows))
        self.assertNotIn('emitted',requests[0])

    def test_stream_independence_does_not_remove_within_stream_order(self):
        transport=OrderedBytes();self.assertEqual(transport.receive(100,100,'B'),[])
        self.assertEqual(transport.receive(0,100,'A'),['A','B'])
        independent=OrderedBytes();self.assertEqual(independent.receive(0,100,'B'),['B'])
        self.assertEqual(independent.receive(0,100,'duplicate'),[])

    def test_budget_and_deadline_are_independent(self):
        self.assertEqual(retry_plan(),([(0,100),(140,240)],320,1))
        self.assertEqual(retry_plan(max_extra=0)[0],[(0,100)])
        attempts,_,_=retry_plan(deadline=175,max_extra=1,jitter=(40,),caps=(100,))
        self.assertEqual(attempts,[(0,100),(140,175)])
        self.assertTrue(all(end<=175 for _,end in attempts))

    def test_generation_identity_sequence_and_terminal_state(self):
        generation=Generation('g7')
        self.assertFalse(generation.receive('g6',0,'old'))
        self.assertFalse(generation.receive('g7',1,'out-of-order'))
        self.assertTrue(generation.receive('g7',0,'A'))
        self.assertFalse(generation.receive('g7',0,'duplicate'))
        self.assertTrue(generation.receive('g7',1,'B'))
        generation.cancel();self.assertFalse(generation.receive('g7',2,'C'))
        self.assertEqual(generation.text,'AB')

    def test_full_buffer_signals_retry_without_dropping_existing_chunks(self):
        buffer=ChunkBuffer(2)
        self.assertTrue(buffer.offer('A'));self.assertTrue(buffer.offer('B'))
        self.assertFalse(buffer.offer('C'));self.assertEqual(buffer.consume(),'A')
        self.assertTrue(buffer.offer('C'))
        self.assertEqual([buffer.consume(),buffer.consume()],['B','C'])


if __name__=='__main__':unittest.main()
