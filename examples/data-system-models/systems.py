"""Synthetic cache/replica models plus actual in-memory SQLite queries."""
import sqlite3
import argparse
import json


class DNSCache:
    def __init__(self, authoritative, ttl=60):
        self.authoritative, self.ttl, self.entries = authoritative, ttl, {}

    def resolve(self, name, record_type, now):
        key = (name, record_type)
        entry = self.entries.get(key)
        if entry is not None and now < entry['expires']:
            return dict(answer=entry['answer'], cached=True, remaining=entry['expires']-now)
        answer = self.authoritative(name, record_type, now)
        self.entries[key] = dict(answer=answer, expires=now+self.ttl)
        return dict(answer=answer, cached=False, remaining=self.ttl)


class PublicHTTPCache:
    """One public resource, max-age=60, Date=now, initial Age=0; not full HTTP."""
    def __init__(self):
        self.entry = None

    def get(self, now):
        if self.entry and now < self.entry['expires']:
            return dict(source='fresh cache', status=None, wire_body=None, body=self.entry['body'])
        origin_version = 1 if now < 90 else 2
        etag, body = f'"v{origin_version}"', f'catalog-v{origin_version}'
        if self.entry and self.entry['etag'] == etag:
            self.entry['expires'] = now+60
            return dict(source='origin validation', status=304, wire_body=None, body=self.entry['body'])
        self.entry = dict(body=body, etag=etag, expires=now+60)
        return dict(source='origin representation', status=200, wire_body=body, body=body)


def replica_write(replicas, targets, version, value, required=2):
    """Apply to reachable targets, then report ack threshold; failure does not undo writes."""
    if not set(targets) <= set(replicas):
        raise ValueError('Unknown replica')
    for replica in set(targets):
        replicas[replica] = (version, value)
    return len(set(targets)) >= required


def replica_read(replicas, targets, required=2):
    if len(set(targets)) < required:
        raise TimeoutError('Read quorum unavailable')
    return max((replicas[target] for target in set(targets)), key=lambda value:value[0])


def relational_example():
    connection = sqlite3.connect(':memory:')
    connection.execute('PRAGMA foreign_keys=ON')
    connection.executescript('''
        CREATE TABLE customers(id INTEGER PRIMARY KEY, name TEXT NOT NULL);
        CREATE TABLE orders(id INTEGER PRIMARY KEY,
          customer_id INTEGER REFERENCES customers(id), amount INTEGER);
    ''')
    connection.executemany('INSERT INTO customers VALUES (?,?)', [(1,'Ada'),(2,'Bo'),(3,'Cy')])
    connection.executemany('INSERT INTO orders VALUES (?,?,?)', [(10,1,20),(11,1,None),(12,2,0),(13,None,7)])
    return connection


LEFT_JOIN = '''SELECT c.id,c.name,o.id,o.amount FROM customers c
    LEFT JOIN orders o ON o.customer_id=c.id ORDER BY c.id,o.id'''
GROUPS = '''SELECT c.name,COUNT(*),COUNT(o.id),COUNT(o.amount),SUM(o.amount)
    FROM customers c LEFT JOIN orders o ON o.customer_id=c.id
    GROUP BY c.id,c.name ORDER BY c.id'''

INDEX_ROWS=[(1,'alice','paid',100,2000),(2,'alice','pending',200,1500),
 (3,'bob','paid',300,900),(4,'alice','paid',200,3000),(5,'alice','paid',200,2500),
 (6,'alice','paid',300,4000),(7,'alice','cancelled',400,1000),(8,'bob','paid',500,800),
 (9,'alice','paid',50,700),(10,'alice','paid',400,6000)]
INDEX_QUERY='''SELECT id,total_minor FROM orders WHERE user_id=? AND status=?
 ORDER BY created_s DESC,id DESC LIMIT 3'''

EVENTS=[dict(id='a',event_s=2,processing_s=2,value=4),
 dict(id='b',event_s=8,processing_s=9,value=6),dict(id='c',event_s=12,processing_s=12,value=5),
 dict(id='b',event_s=8,processing_s=13,value=6),dict(id='d',event_s=6,processing_s=14,value=3),
 dict(id='e',event_s=15,processing_s=15,value=1),dict(id='f',event_s=7,processing_s=16,value=2)]


class EventWindows:
    """10-second event windows; close at exclusive end <= watermark, no correction."""
    def __init__(self):
        self.seen={};self.open={};self.closed={};self.late=[];self.duplicates=0
        self.max_event=float('-inf');self.watermark=float('-inf');self.last_processing=-1

    def ingest(self,event):
        event_id=event['id'];time=event['event_s'];processing=event['processing_s'];value=event['value']
        if not isinstance(event_id,str) or not event_id or any(not isinstance(x,int) or isinstance(x,bool) or x<0 for x in [time,processing,value]):
            raise ValueError('Synthetic events require a nonempty ID and nonnegative integer fields')
        if processing<self.last_processing:raise ValueError('Arrivals must be in processing-time order')
        payload=(time,value)  # Arrival time is metadata; retry arrival time can differ.
        if event_id in self.seen:
            if self.seen[event_id]!=payload:raise ValueError('Same event ID with changed payload')
            self.last_processing=processing;self.duplicates+=1
            return 'duplicate'
        self.last_processing=processing;self.seen[event_id]=payload
        start=time//10*10;end=start+10
        if end<=self.watermark:
            self.late.append(event_id)
            return 'late side output'
        self.open[start]=self.open.get(start,0)+value
        self.max_event=max(self.max_event,time)
        self.watermark=max(self.watermark,self.max_event-3)
        for window in sorted(list(self.open)):
            if window+10<=self.watermark:self.closed[window]=self.open.pop(window)
        return 'accepted'


def indexed_order_example(rows=INDEX_ROWS):
    connection=sqlite3.connect(':memory:')
    try:
        connection.execute('''CREATE TABLE orders(id INTEGER PRIMARY KEY,user_id TEXT NOT NULL,
          status TEXT NOT NULL,created_s INTEGER NOT NULL,total_minor INTEGER NOT NULL)''')
        connection.executemany('INSERT INTO orders VALUES (?,?,?,?,?)',rows)
        before=connection.execute(INDEX_QUERY,('alice','paid')).fetchall()
        before_plan=connection.execute('EXPLAIN QUERY PLAN '+INDEX_QUERY,('alice','paid')).fetchall()
        connection.execute('''CREATE INDEX idx_order_lookup
          ON orders(user_id,status,created_s DESC,id DESC,total_minor)''')
        after=connection.execute(INDEX_QUERY,('alice','paid')).fetchall()
        after_plan=connection.execute('EXPLAIN QUERY PLAN '+INDEX_QUERY,('alice','paid')).fetchall()
        return dict(rows_before=before,rows_after=after,same_rows=before==after,
          chosen_named_index=any('idx_order_lookup' in row[3] for row in after_plan),
          sqlite_version=sqlite3.sqlite_version,before_plan=before_plan,after_plan=after_plan)
    finally:connection.close()


def main(inspect=False):
    dns = DNSCache(lambda name,kind,now: '203.0.113.10' if now < 20 else '203.0.113.20')
    for now in [0,30,60,61]:
        print('DNS', now, dns.resolve('api.example.com','A',now))
    http = PublicHTTPCache()
    for now in [0,30,60,100,120]:
        print('HTTP', now, http.get(now))
    replicas = {key:(0,0) for key in ['A','B','C']}
    print('write v1:10 acknowledged:', replica_write(replicas,['A','B'],1,10))
    print('stale read C:', replicas['C'], 'read B,C:', replica_read(replicas,['B','C']))
    print('partial v2:20 acknowledged:', replica_write(replicas,['C'],2,20))
    print('read B,C then A,B:', replica_read(replicas,['B','C']), replica_read(replicas,['A','B']))
    connection = relational_example()
    try:
        print('LEFT JOIN:', connection.execute(LEFT_JOIN).fetchall())
        print('groups name/count*/count-id/count-amount/sum:', connection.execute(GROUPS).fetchall())
        print('INNER JOIN rows:', connection.execute('SELECT COUNT(*) FROM customers c JOIN orders o ON o.customer_id=c.id').fetchone()[0])
        print('positive WHERE:', connection.execute('''SELECT c.name,o.id FROM customers c
            LEFT JOIN orders o ON o.customer_id=c.id WHERE o.amount>0 ORDER BY c.id''').fetchall())
        print('positive ON:', connection.execute('''SELECT c.name,o.id FROM customers c
            LEFT JOIN orders o ON o.customer_id=c.id AND o.amount>0 ORDER BY c.id''').fetchall())
    finally:
        connection.close()
    indexed=indexed_order_example()
    print('index query result, minor units:',indexed['rows_after'])
    print('index same rows:',indexed['same_rows'],'chosen named index:',indexed['chosen_named_index'])
    windows=EventWindows()
    for event in EVENTS:
        decision=windows.ingest(event)
        print('event id/event_s/processing_s:',event['id'],event['event_s'],event['processing_s'],decision,'watermark:',windows.watermark)
    print('closed [0,10) count:',windows.closed[0],'open [10,20) count:',windows.open[10])
    print('duplicate records:',windows.duplicates,'late side IDs:',windows.late)
    if inspect:print('Actual SQLite inspection:',json.dumps(indexed))


if __name__ == '__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--inspect',action='store_true')
    main(parser.parse_args().inspect)
