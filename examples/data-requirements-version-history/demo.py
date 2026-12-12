"""Actual local SQLite/Git operations; fixed fictional records and amounts."""
import json,sqlite3,subprocess,tempfile
from pathlib import Path

def records():
    db=sqlite3.connect(':memory:')
    db.executescript('CREATE TABLE orders(id TEXT PRIMARY KEY, revision INTEGER, amount_cents INTEGER); CREATE TABLE history(id TEXT, revision INTEGER, amount_cents INTEGER, source TEXT, effective_at TEXT, recorded_at TEXT, PRIMARY KEY(id,revision));')
    with db:
        db.execute('INSERT INTO orders VALUES (?,?,?)',('O42',1,120))
        db.execute('INSERT INTO history VALUES (?,?,?,?,?,?)',('O42',1,120,'receipt-R7','10:00','10:00'))
    def revise(expected,amount,source):
        with db:
            changed=db.execute('UPDATE orders SET revision=revision+1,amount_cents=? WHERE id=? AND revision=?',(amount,'O42',expected)).rowcount
            if changed!=1:raise ValueError('stale revision')
            db.execute('INSERT INTO history VALUES (?,?,?,?,?,?)',('O42',expected+1,amount,source,'10:00','10:05'))
    revise(1,100,'refund-F2')
    try:revise(1,80,'stale-client')
    except ValueError:stale='rejected'
    result={'current_cny_cents':db.execute('SELECT amount_cents FROM orders').fetchone()[0],'retained_amounts_cny_cents':[r[0] for r in db.execute('SELECT amount_cents FROM history ORDER BY revision')],'correction_times':list(db.execute('SELECT effective_at,recorded_at FROM history WHERE revision=2').fetchone()),'stale_write':stale,'sources':[r[0] for r in db.execute('SELECT source FROM history ORDER BY revision')]}
    db.close();return result

def sql_report():
    db=sqlite3.connect(':memory:');db.executescript('CREATE TABLE customers(id INTEGER PRIMARY KEY,name TEXT); CREATE TABLE orders(id TEXT PRIMARY KEY,customer INTEGER,amount INTEGER);')
    db.executemany('INSERT INTO customers VALUES (?,?)',[(1,'Ana'),(2,'Bo'),(3,'Cy')]);db.executemany('INSERT INTO orders VALUES (?,?,?)',[('o1',1,10),('o2',1,None),('o3',2,20)])
    rows=db.execute('SELECT c.name,COUNT(*),COUNT(o.id),COUNT(o.amount),SUM(o.amount),AVG(o.amount) FROM customers c LEFT JOIN orders o ON o.customer=c.id GROUP BY c.id ORDER BY c.id').fetchall()
    where=db.execute('SELECT c.name FROM customers c LEFT JOIN orders o ON o.customer=c.id WHERE o.amount>15 ORDER BY c.id').fetchall()
    on=db.execute('SELECT c.name FROM customers c LEFT JOIN orders o ON o.customer=c.id AND o.amount>15 ORDER BY c.id').fetchall()
    db.close();return {'groups':[list(r) for r in rows],'joined_rows':sum(r[1] for r in rows),'orders':sum(r[2] for r in rows),'where_customers':[r[0] for r in where],'on_customers':[r[0] for r in on]}

def checkout(subtotal_cents):
    """This fixture permits only positive integer subtotals; free carts excluded."""
    if type(subtotal_cents) is not int or subtotal_cents<=0:raise ValueError('positive integer subtotal required')
    return subtotal_cents+(500 if subtotal_cents<5000 else 0)

def acceptance():
    cases=[]
    for value in [4999,5000,0]:
        try:result=checkout(value)
        except ValueError:result='rejected'
        cases.append([value,result])
    return {'subtotal_and_total_cny_cents':cases,'voucher':'outside this frozen specification'}

def git_history():
    with tempfile.TemporaryDirectory(prefix='cev-git-history-') as directory:
        p=Path(directory)
        def git(*args):return subprocess.check_output(['git','-c','init.defaultBranch=main',*args],cwd=p,stderr=subprocess.DEVNULL,text=True).strip()
        git('init','-q');git('config','user.name','Course fixture');git('config','user.email','fixture@example.invalid');git('config','commit.gpgsign','false');git('config','core.hooksPath','/dev/null')
        def commit(label):
            git('add','.');git('commit','-q','-m',label);return git('rev-parse','HEAD')
        (p/'price.txt').write_text('100\n')
        (p/'test_price.sh').write_text('#!/bin/sh\nvalue=$(cat price.txt)\n[ "$value" = "100" ]\n')
        a=commit('A')
        (p/'label.txt').write_text('price\n');b=commit('B')
        (p/'price.txt').write_text('120\n');c=commit('C')
        (p/'notes.txt').write_text('documentation\n');commit('D')
        (p/'label.txt').write_text('unit price\n');e=commit('E')
        git('bisect','start',e,b)
        git('bisect','run','sh','test_price.sh')
        found=git('rev-parse','refs/bisect/bad');git('bisect','reset');git('revert','--no-edit',c)
        result={'first_bad':'C' if found==c else 'unexpected','reverted_price':int((p/'price.txt').read_text()),'history_length':int(git('rev-list','--count','HEAD')),'original_C_retained':git('show',c+':price.txt')=='120','F_is_new_commit':git('rev-parse','HEAD') not in [a,b,c,e]}
        return result

def run():return {'181':records(),'182':sql_report(),'183':acceptance(),'184':git_history()}
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,indent=2))
