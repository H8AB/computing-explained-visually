"""SQLite migration plus fixed interface, telemetry and next-token models."""
import json,math,sqlite3

def payment_adapter(payload,version=1):
    field='status' if version==1 else 'state'
    if field not in payload or payload[field]!='paid' or type(payload.get('amount_cents')) is not int:raise ValueError('provider contract mismatch')
    return {'status':'paid','amount_cents':payload['amount_cents']}

def contracts():
    v1={'status':'paid','amount_cents':5000};v2={'state':'paid','amount_cents':5000}
    try:payment_adapter(v2)
    except ValueError:failure='rejected missing status'
    return {'stale_stub_unit_result':payment_adapter(v1),'provider_v2_with_v1_adapter':failure,'translated_v2_result':payment_adapter(v2,2)}

def migration():
    db=sqlite3.connect(':memory:');db.execute('CREATE TABLE users(id INTEGER PRIMARY KEY,name TEXT NOT NULL)');db.executemany('INSERT INTO users VALUES (?,?)',[(1,'Ana'),(2,'Bo')])
    db.execute('ALTER TABLE users ADD COLUMN display_name TEXT')
    fallback_before=[r[0] for r in db.execute('SELECT COALESCE(display_name,name) FROM users ORDER BY id')]
    db.execute('UPDATE users SET display_name=name');db.execute('INSERT INTO users VALUES (?,?,?)',(3,'Cy','Cy'))
    old=[r[0] for r in db.execute('SELECT name FROM users ORDER BY id')];transitional=[r[0] for r in db.execute('SELECT COALESCE(display_name,name) FROM users ORDER BY id')]
    assert db.execute('SELECT COUNT(*) FROM users WHERE display_name IS NULL').fetchone()[0]==0
    # Only after old writers/readers and fallback code retire, use display_name alone.
    db.execute('ALTER TABLE users DROP COLUMN name')
    failures=[]
    for label,query in [('old reader','SELECT name FROM users'),('transitional fallback','SELECT COALESCE(display_name,name) FROM users')]:
        try:db.execute(query).fetchall()
        except sqlite3.OperationalError:failures.append(label)
    final=[r[0] for r in db.execute('SELECT display_name FROM users ORDER BY id')]
    db.execute('SAVEPOINT final_writer_probe')
    try:db.execute('INSERT INTO users(id,name,display_name) VALUES (?,?,?)',(4,'Dee','Dee'))
    except sqlite3.OperationalError:dual_writer='rejected retired name column'
    db.execute('INSERT INTO users(id,display_name) VALUES (?,?)',(4,'Dee'))
    new_write=db.execute('SELECT display_name FROM users WHERE id=4').fetchone()[0]
    db.execute('ROLLBACK TO final_writer_probe');db.execute('RELEASE final_writer_probe')
    remaining=db.execute('SELECT COUNT(*) FROM users').fetchone()[0];db.close()
    return {'fallback_before_backfill':fallback_before,'old_reader_before_drop':old,'transitional_reader_before_drop':transitional,'retired_code_fails_after_drop':failures,'final_reader_after_drop':final,'dual_writer_after_drop':dual_writer,'final_writer_after_drop':new_write,'main_rows_after_rolled_back_probe':remaining}

def summarize(durations,successes):
    if not durations or len(durations)!=len(successes):raise ValueError('paired nonempty observations required')
    ordered=sorted(durations);return {'error_fraction':sum(not x for x in successes)/len(successes),'nearest_rank_p95_ms':ordered[math.ceil(.95*len(ordered))-1]}

def telemetry():
    result=summarize([100,200,300,900,1500],[True,True,False,True,True]);result.update({'trace_id':'r5','root_ms':1500,'sequential_breakdown_ms':{'database':100,'model':1300,'other':100},'error_log_trace_id':'r3','production_measurement':False});return result

def softmax(logits,temperature=1):
    if temperature<=0:raise ValueError('positive temperature required')
    z=[x/temperature for x in logits];peak=max(z);w=[math.exp(x-peak) for x in z];return [x/sum(w) for x in w]

def sample(probabilities,u):
    if not 0<=u<1 or not math.isclose(sum(probabilities),1):raise ValueError('normalized distribution and u in [0,1) required')
    total=0
    for token,p in zip(['A','B','EOS'],probabilities):
        total+=p
        if u<total:return token
    raise ValueError('invalid probabilities')

def generation():
    logits=[math.log(6),math.log(3),0];p=softmax(logits);q=softmax(logits,2)
    return {'T1_probabilities':[round(x,6) for x in p],'T2_probabilities':[round(x,6) for x in q],'greedy_first':'A','sampled_steps':[sample(p,.65),sample([.1,.2,.7],.50)],'visible_output':'B','real_model':False}

def run():return {'185':contracts(),'186':migration(),'187':telemetry(),'188':generation()}
if __name__=='__main__':print(json.dumps(run(),indent=2))
