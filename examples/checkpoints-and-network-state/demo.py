"""Exact checkpoint state, fixed packet arithmetic, real in-memory SQL dedup and region policy."""
from fractions import Fraction as F
from contextlib import closing
import sqlite3


def train(gradients,w=F(1),v=F(0),start_step=0):
    trace=[]
    for step,g in enumerate(gradients,start_step):
        v=F(9,10)*v+F(g);w=w-F(1,10)*v;trace.append(dict(next_step=step+1,w=w,v=v))
    return trace


def segments(stream_bytes=2000,start_sequence=1000,mtu=1500):
    # Only the declared IPv4/TCP no-options, no-wrap model; no TLS record overhead.
    capacity=mtu-20-20
    if stream_bytes<0 or capacity<=0:raise ValueError('Nonnegative stream and space for selected headers required')
    result=[];offset=0
    while offset<stream_bytes:
        amount=min(capacity,stream_bytes-offset);result.append(dict(sequence=start_sequence+offset,payload_bytes=amount,ip_packet_bytes=amount+40));offset+=amount
    return result,start_sequence+offset


def forward_path(ttl=64,destination='198.51.100.20'):
    trace=[dict(link='source→R1',destination_ip=destination,next_hop='R1',ttl=ttl)]
    for router,next_hop in [('R1','R2'),('R2','destination')]:
        ttl-=1
        if ttl<=0:return trace,dict(dropped_at=router,reason='hop budget exhausted')
        trace.append(dict(link=router+'→'+next_hop,destination_ip=destination,next_hop=next_hop,ttl=ttl))
    return trace,None


class Ledger:
    def __init__(self):
        self.db=sqlite3.connect(':memory:');self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript('''CREATE TABLE issued(actor TEXT,key TEXT,expires INTEGER,PRIMARY KEY(actor,key));
        CREATE TABLE orders(id INTEGER PRIMARY KEY,actor TEXT,amount INTEGER CHECK(amount>0));
        CREATE TABLE dedup(actor TEXT,key TEXT,amount INTEGER,order_id INTEGER REFERENCES orders(id),PRIMARY KEY(actor,key),FOREIGN KEY(actor,key) REFERENCES issued(actor,key));''')
        with self.db:self.db.executemany('INSERT INTO issued VALUES(?,?,?)',[('Alice','K',30),('Bob','K',30)])

    def call(self,actor,key,amount,now,fail_after_order=False):
        if type(amount) is not int or amount<=0 or type(now) is not int or now<0:raise ValueError('Positive integer cents and nonnegative server minutes required')
        issued=self.db.execute('SELECT expires FROM issued WHERE actor=? AND key=?',(actor,key)).fetchone()
        if issued is None or now>=issued[0]:raise PermissionError('Unknown or expired server-issued key')
        old=self.db.execute('SELECT amount,order_id FROM dedup WHERE actor=? AND key=?',(actor,key)).fetchone()
        if old:
            if old[0]!=amount:raise ValueError('Same operation key has different request data')
            return old[1],False
        with self.db:
            order_id=self.db.execute('INSERT INTO orders(actor,amount) VALUES(?,?)',(actor,amount)).lastrowid
            if fail_after_order:raise RuntimeError('Injected before dedup marker')
            self.db.execute('INSERT INTO dedup VALUES(?,?,?,?)',(actor,key,amount,order_id))
        return order_id,True

    def unsafe_prune_and_reissue_same_key(self,actor,key,now):
        """Explicitly different unsafe protocol, for the fixed counterexample only."""
        with self.db:
            self.db.execute('DELETE FROM dedup WHERE actor=? AND key=?',(actor,key))
            self.db.execute('DELETE FROM issued WHERE actor=? AND key=?',(actor,key))
            self.db.execute('INSERT INTO issued VALUES(?,?,?)',(actor,key,now+30))

    def count(self):return self.db.execute('SELECT COUNT(*) FROM orders').fetchone()[0]
    def close(self):self.db.close()


REGIONS={'R1':dict(healthy=True,version=8,latency_ms=40),'R2':dict(healthy=True,version=8,latency_ms=70),'R3':dict(healthy=True,version=8,latency_ms=20)}
def choose_region(regions,allowed=('R1','R2'),required_version=8):
    eligible=[name for name,row in regions.items() if name in allowed and row['healthy'] and row['version']>=required_version]
    return min(eligible,key=lambda name:(regions[name]['latency_ms'],name)) if eligible else None


def main():
    whole=train([2,-1]);checkpoint=train([2])[-1]
    restored=train([-1],w=checkpoint['w'],v=checkpoint['v'],start_step=checkpoint['next_step'])[-1]
    weights_only=train([-1],w=checkpoint['w'],v=F(0),start_step=1)[-1]
    print('177 full-run states:',[{k:float(v) if k in ['w','v'] else v for k,v in row.items()} for row in whole])
    print('177 full checkpoint resumed w:',float(restored['w']),'weight-only resumed w:',float(weights_only['w']))
    packets,next_sequence=segments();print('178 TCP supplied-stream segments:',packets,'next sequence:',next_sequence)
    print('178 IPv4 forwarding:',forward_path())
    with closing(Ledger()) as ledger:
        print('179 Alice first:',ledger.call('Alice','K',1200,0));print('179 Alice retry:',ledger.call('Alice','K',1200,5))
        try:ledger.call('Alice','K',1300,6)
        except ValueError:print('179 changed payload: rejected')
        print('179 Bob separate actor:',ledger.call('Bob','K',1200,6))
        try:ledger.call('Alice','K',1200,31)
        except PermissionError:print('179 known expired key: rejected; order count:',ledger.count())
    with closing(Ledger()) as unsafe:
        unsafe.call('Alice','K',1200,0);unsafe.unsafe_prune_and_reissue_same_key('Alice','K',31);unsafe.call('Alice','K',1200,31)
        print('179 separate unsafe prune/reaccept contract: order count',unsafe.count())
    regions={k:dict(v) for k,v in REGIONS.items()};print('180 allowed/current healthy route:',choose_region(regions));regions['R1']['healthy']=False;print('180 R1 failure route:',choose_region(regions));regions['R2']['version']=7;print('180 stale remaining allowed region:',choose_region(regions),'(fail closed)')
    print('Scope: predetermined gradients, packet arithmetic, sequential in-memory SQL and ordered policy snapshots; no AI training, actual payment, packet capture, network timing or residency-law certification')


if __name__=='__main__':main()
