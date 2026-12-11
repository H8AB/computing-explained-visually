"""Actual hashes/SQLite constraints plus explicit TLS and tool-policy models."""
from datetime import datetime,timedelta
import hashlib
import sqlite3


def digest(message):return hashlib.sha256(message.encode('ascii')).hexdigest()


def endpoint_allowed(expected_host,san,*,chain_signatures=True,trusted_root=True,
                     validity=True,constraints=True,key_possession=True):
    """Declared predicates, not certificate parsing or a TLS implementation."""
    return (expected_host==san and all([chain_signatures,trusted_root,validity,
                                       constraints,key_possession]))


def snapshot_connection():
    conn=sqlite3.connect(':memory:')
    conn.execute('CREATE TABLE orders(id INTEGER PRIMARY KEY CHECK(id>0))')
    conn.executemany('INSERT INTO orders VALUES(?)',[(i,) for i in range(1,101)])
    conn.commit()
    return conn


def replay(conn,archived_ids):
    expected=conn.execute('SELECT COALESCE(MAX(id),0)+1 FROM orders').fetchone()[0]
    with conn:
        for identifier in archived_ids:
            if type(identifier) is not int or identifier!=expected:
                raise ValueError('The selected archive sequence has a missing or duplicated link')
            conn.execute('INSERT INTO orders VALUES(?)',(identifier,))
            expected+=1
    return conn.execute('SELECT COUNT(*) FROM orders').fetchone()[0]


def recovery_window(recoverable,crash,restored,rpo_target=5,rto_target=30):
    if not recoverable<=crash<=restored:raise ValueError('Times must follow the selected recovery order')
    lost_minutes=(crash-recoverable).total_seconds()/60
    outage_minutes=(restored-crash).total_seconds()/60
    return {'loss_minutes':lost_minutes,'outage_minutes':outage_minutes,
            'rpo_target_met':lost_minutes<=rpo_target,
            'rto_target_met':outage_minutes<=rto_target}


PERMISSIONS={'Alice':{'read_policy':frozenset({'D1'})}}


def authorize(actor,action,record_id):
    """Actor comes from trusted execution context, never retrieved document text."""
    return record_id in PERMISSIONS.get(actor,{}).get(action,frozenset())


def main():
    original,changed='invoice:6000','invoice:6500'
    print('141 SHA256 original:',digest(original))
    print('141 SHA256 changed:',digest(changed))
    print('141 equal:',digest(original)==digest(changed))
    untrusted_claim=digest(changed)
    print('141 attacker changes message and untrusted digest:',digest(changed)==untrusted_claim)
    print('141 changed message matches trusted original digest:',digest(changed)==digest(original))
    print('142 valid endpoint policy:',endpoint_allowed('api.example','api.example'))
    print('142 same chain wrong name:',endpoint_allowed('api.example','other.example'))
    print('142 expired:',endpoint_allowed('api.example','api.example',validity=False))
    print('142 untrusted root:',endpoint_allowed('api.example','api.example',trusted_root=False))
    conn=snapshot_connection()
    try:
        count=replay(conn,range(101,111))
        restored_ids={row[0] for row in conn.execute('SELECT id FROM orders')}
        print('143 restored order count:',count,'lost IDs:',sorted(set(range(1,113))-restored_ids))
        base=datetime(2026,12,11,9,0)
        print('143 synthetic recovery metrics:',recovery_window(base+timedelta(minutes=10),base+timedelta(minutes=12),base+timedelta(minutes=40)))
    finally:conn.close()
    print('144 Alice read policy D1:',authorize('Alice','read_policy','D1'))
    print('144 Alice export invoices to attacker.example:',authorize('Alice','export_invoices','attacker.example'))
    print('144 Alice read Bob order:',authorize('Alice','read_order','Bob-order'))
    print('Scope: no encryption/signature/TLS implementation, AI model, outbound request or real recovery-time measurement')


if __name__=='__main__':main()
