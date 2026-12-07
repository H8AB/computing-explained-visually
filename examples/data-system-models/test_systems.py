import itertools
import sqlite3
import unittest
from systems import DNSCache, PublicHTTPCache, EVENTS, EventWindows, GROUPS, INDEX_ROWS, LEFT_JOIN, indexed_order_example, relational_example, replica_read, replica_write


class SystemsTests(unittest.TestCase):
    def test_dns_ttl_and_record_key(self):
        requests = []
        def origin(name, kind, now):
            requests.append((name,kind,now))
            return 'old' if now < 20 else 'new'
        cache = DNSCache(origin)
        self.assertEqual(cache.resolve('api.example.com','A',0)['answer'],'old')
        self.assertEqual(cache.resolve('api.example.com','A',30),dict(answer='old',cached=True,remaining=30))
        self.assertEqual(cache.resolve('api.example.com','A',60)['answer'],'new')
        self.assertEqual(cache.resolve('api.example.com','A',61)['remaining'],59)
        self.assertEqual(len(requests),2)
        cache.resolve('api.example.com','AAAA',61)
        self.assertEqual(len(requests),3)

    def test_http_304_retains_body_and_expired_change_replaces_it(self):
        cache = PublicHTTPCache()
        self.assertEqual(cache.get(0)['status'],200)
        self.assertEqual(cache.get(30)['source'],'fresh cache')
        reply = cache.get(60)
        self.assertEqual((reply['status'],reply['wire_body'],reply['body']),(304,None,'catalog-v1'))
        self.assertEqual(cache.get(100)['body'],'catalog-v1')
        self.assertEqual(cache.get(120)['body'],'catalog-v2')
        self.assertEqual(cache.entry['etag'],'"v2"')

    def test_successful_quorum_intersections_under_stated_conditions(self):
        for writers in itertools.combinations('ABC',2):
            replicas={key:(0,0) for key in 'ABC'}
            self.assertTrue(replica_write(replicas,writers,1,10))
            for readers in itertools.combinations('ABC',2):
                self.assertEqual(replica_read(replicas,readers),(1,10))

    def test_partial_write_counterexample_and_partition(self):
        replicas={'A':(1,10),'B':(1,10),'C':(0,0)}
        self.assertFalse(replica_write(replicas,['C'],2,20))
        self.assertEqual(replica_read(replicas,['B','C']),(2,20))
        self.assertEqual(replica_read(replicas,['A','B']),(1,10))
        with self.assertRaises(TimeoutError):replica_read(replicas,['C'])

    def test_sql_join_cardinality_null_and_aggregation(self):
        connection=relational_example()
        try:
            self.assertEqual(connection.execute(LEFT_JOIN).fetchall(),[(1,'Ada',10,20),(1,'Ada',11,None),(2,'Bo',12,0),(3,'Cy',None,None)])
            self.assertEqual(connection.execute(GROUPS).fetchall(),[('Ada',2,2,1,20),('Bo',1,1,1,0),('Cy',1,0,0,None)])
            self.assertEqual(connection.execute('SELECT NULL=NULL, NULL IS NULL').fetchone(),(None,1))
            with self.assertRaises(sqlite3.IntegrityError):connection.execute('INSERT INTO orders VALUES (14,99,1)')
        finally:connection.close()

    def test_index_preserves_results_and_deterministic_tie_order(self):
        actual=indexed_order_example()
        self.assertEqual(actual['rows_after'],[(10,6000),(6,4000),(5,2500)])
        self.assertTrue(actual['same_rows']);self.assertTrue(actual['chosen_named_index'])
        reordered=indexed_order_example(list(reversed(INDEX_ROWS)))
        self.assertEqual(actual['rows_after'],reordered['rows_after'])
        reduced=[row for row in INDEX_ROWS if row[0]!=10]
        expected=[(row[0],row[4]) for row in sorted((row for row in reduced if row[1]=='alice' and row[2]=='paid'),key=lambda row:(row[3],row[0]),reverse=True)[:3]]
        self.assertEqual(indexed_order_example(reduced)['rows_after'],expected)

    def test_event_watermark_dedup_and_late_window_policy(self):
        windows=EventWindows();decisions=[];watermarks=[]
        for event in EVENTS:
            decisions.append(windows.ingest(event));watermarks.append(windows.watermark)
        self.assertEqual(decisions,['accepted','accepted','accepted','duplicate','accepted','accepted','late side output'])
        self.assertEqual(watermarks,[-1,5,9,9,9,12,12])
        self.assertEqual(windows.closed,{0:13});self.assertEqual(windows.open,{10:6})
        self.assertEqual(windows.late,['f']);self.assertEqual(windows.duplicates,1)
        self.assertEqual(windows.ingest(dict(id='f',event_s=7,processing_s=17,value=2)),'duplicate')
        self.assertEqual(windows.late,['f'])
        with self.assertRaises(ValueError):windows.ingest(dict(id='b',event_s=8,processing_s=18,value=7))
        self.assertEqual((windows.closed,windows.open,windows.watermark),({0:13},{10:6},12))
        skipped=EventWindows();skipped.ingest(dict(id='future',event_s=100,processing_s=1,value=1))
        self.assertEqual(skipped.ingest(dict(id='old',event_s=2,processing_s=2,value=4)),'late side output')


if __name__ == '__main__':
    unittest.main()
