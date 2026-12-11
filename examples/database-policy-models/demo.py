"""Actual SQLite constraints/snapshots plus fixed authorization/statistics models."""
from fractions import Fraction
from pathlib import Path
import sqlite3
import tempfile


def constraint_trace():
    if sqlite3.sqlite_version_info<(3,37,0):raise RuntimeError('This example requires SQLite 3.37+ for STRICT tables')
    conn=sqlite3.connect(':memory:')
    try:
        conn.execute('PRAGMA foreign_keys=ON')
        conn.executescript('''CREATE TABLE customers(id INTEGER PRIMARY KEY);
        INSERT INTO customers VALUES(1);
        CREATE TABLE orders(id INTEGER PRIMARY KEY,customer_id INTEGER NOT NULL REFERENCES customers(id),
        amount_cents INTEGER NOT NULL CHECK(amount_cents>=0),external_ref TEXT NOT NULL UNIQUE) STRICT;
        INSERT INTO orders VALUES(10,1,1200,'A');''')
        outcomes={}
        for name,row in [('null',(11,1,None,'B')),('negative',(12,1,-1,'C')),
                         ('foreign key',(13,9,100,'D')),('duplicate ref',(14,1,100,'A')),
                         ('fractional',(15,1,12.5,'E'))]:
            try:conn.execute('INSERT INTO orders VALUES(?,?,?,?)',row)
            except sqlite3.IntegrityError:outcomes[name]='rejected'
            else:outcomes[name]='accepted'
        count,total=conn.execute('SELECT COUNT(*),SUM(amount_cents) FROM orders').fetchone()
        conn.executescript('CREATE TABLE weak(amount INTEGER CHECK(amount>=0));INSERT INTO weak VALUES(NULL);CREATE TABLE nullable(value TEXT UNIQUE);INSERT INTO nullable VALUES(NULL),(NULL);CREATE TABLE coerce(value INTEGER) STRICT;INSERT INTO coerce VALUES(12.0);')
        weak=conn.execute('SELECT amount IS NULL FROM weak').fetchone()[0]==1
        nulls=conn.execute('SELECT COUNT(*) FROM nullable').fetchone()[0]
        coercion=conn.execute('SELECT value,typeof(value) FROM coerce').fetchone()
        return outcomes,count,total,weak,nulls,coercion
    finally:conn.close()


def setup_stock(conn):
    conn.executescript("CREATE TABLE stock(sku TEXT PRIMARY KEY,qty INTEGER NOT NULL CHECK(qty>=0));INSERT INTO stock VALUES('A',2);CREATE TABLE orders(id INTEGER PRIMARY KEY CHECK(id>0));")


def place_order(conn,fail_after_decrement=False):
    conn.execute('BEGIN IMMEDIATE')
    try:
        cursor=conn.execute("UPDATE stock SET qty=qty-1 WHERE sku='A' AND qty>=1")
        if cursor.rowcount!=1:raise ValueError('No stock available')
        if fail_after_decrement:raise RuntimeError('Injected before order insertion')
        conn.execute('INSERT INTO orders DEFAULT VALUES')
        conn.execute('COMMIT')
    except BaseException:
        conn.execute('ROLLBACK')
        raise
    return conn.execute("SELECT qty FROM stock WHERE sku='A'").fetchone()[0],conn.execute('SELECT COUNT(*) FROM orders').fetchone()[0]


def autocommit_counterexample():
    conn=sqlite3.connect(':memory:',isolation_level=None);setup_stock(conn)
    try:
        conn.execute("UPDATE stock SET qty=qty-1 WHERE sku='A'")
        try:conn.execute('INSERT INTO orders VALUES(0)')
        except sqlite3.IntegrityError:pass
        else:raise AssertionError('Expected selected CHECK failure')
        return conn.execute('SELECT qty FROM stock').fetchone()[0],conn.execute('SELECT COUNT(*) FROM orders').fetchone()[0]
    finally:conn.close()


def transaction_trace():
    conn=sqlite3.connect(':memory:',isolation_level=None);setup_stock(conn)
    try:
        try:place_order(conn,True)
        except RuntimeError:pass
        failed=(conn.execute('SELECT qty FROM stock').fetchone()[0],conn.execute('SELECT COUNT(*) FROM orders').fetchone()[0])
        success=place_order(conn)
    finally:conn.close()
    with tempfile.TemporaryDirectory() as directory:
        path=Path(directory)/'snapshot.sqlite'
        writer=sqlite3.connect(path,isolation_level=None)
        reader=None
        try:
            assert writer.execute('PRAGMA journal_mode=WAL').fetchone()[0]=='wal'
            writer.execute('PRAGMA read_uncommitted=OFF');setup_stock(writer)
            reader=sqlite3.connect(path,isolation_level=None);reader.execute('PRAGMA read_uncommitted=OFF')
            reader.execute('BEGIN');before=reader.execute('SELECT qty FROM stock').fetchone()[0]
            place_order(writer)
            same=reader.execute('SELECT qty FROM stock').fetchone()[0]
            reader.execute('COMMIT');reader.execute('BEGIN')
            fresh=reader.execute('SELECT qty FROM stock').fetchone()[0]
            reader.execute('COMMIT')
        finally:
            if reader is not None:reader.close()
            writer.close()
    return failed,success,(before,same,fresh)


DOCUMENTS=[dict(id='A2',tenant='A',role='support',active=True,version=2,current=2,score=.8),
           dict(id='B5',tenant='B',role='support',active=True,version=5,current=5,score=.99),
           dict(id='A1',tenant='A',role='support',active=False,version=1,current=2,score=.98)]


def permitted(doc,tenant='A',role='support'):
    return doc['tenant']==tenant and doc['role']==role and doc['active'] and doc['version']==doc['current']


def ranked(docs,k=1,filter_first=True):
    source=[d for d in docs if permitted(d)] if filter_first else docs
    result=sorted(source,key=lambda d:d['score'],reverse=True)[:k]
    return [d['id'] for d in result if permitted(d)]


def cached_result_allowed(cached_epoch,current_epoch,doc):
    return cached_epoch==current_epoch and permitted(doc)


def confusion(population,positives,tpr=Fraction(9,10),fpr=Fraction(1,20)):
    negatives=population-positives;tp=positives*tpr;fp=negatives*fpr
    if min(population,positives,negatives)<0 or tp.denominator!=1 or fp.denominator!=1:raise ValueError('Use integral selected count fixtures')
    tp,fp=int(tp),int(fp);fn=positives-tp;tn=negatives-fp
    return {'TP':tp,'FN':fn,'FP':fp,'TN':tn},Fraction(tp,tp+fp) if tp+fp else None


def brier(probabilities,labels):
    if not labels or len(probabilities)!=len(labels):raise ValueError('Paired nonempty predictions and labels required')
    if any(not 0<=p<=1 for p in probabilities) or any(y not in [0,1] for y in labels):raise ValueError('Invalid probability or label')
    return sum((p-y)**2 for p,y in zip(probabilities,labels))/len(labels)


def main():
    outcomes,count,total,weak,nulls,coercion=constraint_trace()
    print('133 constraints:',outcomes,'orders:',count,'sum cents:',total)
    print('133 weak CHECK accepts NULL:',weak,'nullable UNIQUE NULL rows:',nulls)
    print('133 STRICT permits lossless 12.0 coercion:',coercion)
    failed,success,snapshots=transaction_trace()
    print('134 failure rollback stock/orders:',failed,'success:',success)
    print('134 two-autocommit counterexample stock/orders:',autocommit_counterexample())
    print('134 established snapshot, same transaction after commit, new transaction:',snapshots)
    print('135 filter before ranking:',ranked(DOCUMENTS),'global top1 then filter:',ranked(DOCUMENTS,filter_first=False))
    deleted=[dict(d,active=False) if d['id']=='A2' else dict(d) for d in DOCUMENTS]
    print('135 authoritative deletion excludes stale index:',ranked(deleted))
    print('135 epoch7 cache with epoch8 policy:',cached_result_allowed(7,8,DOCUMENTS[0]))
    for positives in [100,1000]:
        counts,precision=confusion(10000,positives)
        print('136 base positives:',positives,'counts:',counts,'precision:',str(precision),f'{float(precision)*100:.2f}%')
    score=brier([Fraction(4,5)]*10,[1]*8+[0]*2)
    print('136 separate p=.8 bin: 8/10 positives; Brier:',float(score))
    print('136 synthetic alert-review time: 585 alerts * 10 seconds = 97.5 minutes')
    print('Scope: real isolated SQL; fixed scores/counts/clocks; no model API or production benchmark')


if __name__=='__main__':main()
