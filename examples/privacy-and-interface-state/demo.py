"""Synthetic logs/privacy math; real local dedup ledger; algebraic coordinates."""
import hashlib,json,math,sqlite3

def canonical(record):return json.dumps(record,sort_keys=True,separators=(',',':'),ensure_ascii=False)

def minimize(raw):
    return {'timestamp':raw['timestamp'],'event':'login','actor':{'alice':'u17'}[raw['actor']],'result':raw['result'],'request_id':raw['request_id']}

def chain(records):
    digest='GENESIS'
    for record in records:digest=hashlib.sha256((digest+canonical(record)).encode()).hexdigest()
    return digest

def logging():
    raw={'timestamp':'2026-12-12T09:00:00Z','actor':'alice','result':'denied','request_id':'req-7','password':'fake-password','token':'fake-token','email':'alice@example.invalid','prompt':'private fictional prompt','user_agent':'browser\nforged'}
    safe=minimize(raw);anchor=chain([safe]);tampered=dict(safe,result='allowed')
    return {'allowlisted_record':safe,'trusted_final_digest':anchor,'tampered_matches_trusted_digest':chain([tampered])==anchor,'untrusted_replacement_digest_alone_proves_nothing':True}

def laplace_density(output,count,scale):
    if scale<=0:raise ValueError('positive scale required')
    return math.exp(-abs(output-count)/scale)/(2*scale)

def privacy():
    rows=[('Ada','02139',29,'asthma'),('Ben','02140',41,'diabetes'),('Cy','02139',37,'diabetes'),('Di','02141',29,'none')]
    stripped=[r[1:] for r in rows];c=sum(r[3]=='diabetes' for r in rows);neighbor=c+1
    return {'matches_for_zip02139_age29':sum(r[0]=='02139' and r[1]==29 for r in stripped),'diabetes_counts':[c,neighbor],'add_remove_sensitivity':1,'epsilon':1,'laplace_scale':1,'fixed_illustrative_noisy_outputs':[c+.4,neighbor-.2],'common_output_2_density_ratio':laplace_density(2,c,1)/laplace_density(2,neighbor,1),'two_release_basic_epsilon_bound':2,'implements_private_randomized_release':False}

class OrderLedger:
    def __init__(self):
        self.db=sqlite3.connect(':memory:');self.db.execute('CREATE TABLE orders(id INTEGER PRIMARY KEY,payload TEXT)');self.db.execute('CREATE TABLE operations(op TEXT PRIMARY KEY,payload TEXT,order_id INTEGER)')
    def submit(self,op,payload):
        encoded=canonical(payload);row=self.db.execute('SELECT payload,order_id FROM operations WHERE op=?',(op,)).fetchone()
        if row:
            if row[0]!=encoded:raise ValueError('operation payload conflict')
            return row[1]
        with self.db:
            order_id=self.db.execute('SELECT COALESCE(MAX(id),7)+1 FROM orders').fetchone()[0]
            self.db.execute('INSERT INTO orders VALUES (?,?)',(order_id,encoded))
            self.db.execute('INSERT INTO operations VALUES (?,?,?)',(op,encoded,order_id))
        return order_id
    def count(self):return self.db.execute('SELECT COUNT(*) FROM orders').fetchone()[0]

def interface():
    ledger=OrderLedger();payload={'email':'person@example.invalid','amount_cents':5000};states=['draft','submitting(op42)'];ledger.submit('op42',payload);states+=['timeout_unknown','reconciling(op42)'];order=ledger.submit('op42',payload);states+=['success(order8)']
    try:ledger.submit('op42',dict(payload,amount_cents=5001))
    except ValueError:conflict='rejected'
    result={'states':states,'reconciled_order':order,'created_orders':ledger.count(),'changed_payload_same_operation':conflict,'invalid_email_state':'draft with inline error'};ledger.db.close();return result

def to_display(x,y,scale=2):return (100-scale*y,50+scale*x)

def to_local(sx,sy,scale=2):
    if scale==0:raise ValueError('singular transform')
    return ((sy-50)/scale,(100-sx)/scale)

def hit(sx,sy):
    x,y=to_local(sx,sy);return 0<=x<=40 and 0<=y<=20

def coordinates():
    return {'model_axes':'algebraic y-up; not a CSS rotation convention','local_10_5_to_display':list(to_display(10,5)),'display_90_70_to_local':list(to_local(90,70)),'display_90_70_hits':hit(90,70),'display_50_70_to_local':list(to_local(50,70)),'display_50_70_hits':hit(50,70),'pointer_units':'CSS logical units; no DPR multiplier'}

def run():return {'193':logging(),'194':privacy(),'195':interface(),'196':coordinates()}
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,indent=2))
