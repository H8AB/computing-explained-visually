"""Ideal two-amplitude math, trusted fixed source, short-circuiting and aware times."""
import ast,contextlib,io,math
from datetime import datetime,timezone
from zoneinfo import ZoneInfo


H=((1/math.sqrt(2),1/math.sqrt(2)),(1/math.sqrt(2),-1/math.sqrt(2)))
Z=((1,0),(0,-1))
def gate(matrix,state):return tuple(sum(row[j]*state[j] for j in range(2)) for row in matrix)
def probabilities(state):return tuple(abs(a)**2 for a in state)
def observed_then_H():
    first=probabilities(gate(H,(1,0)))
    return tuple(sum(first[j]*probabilities(gate(H,tuple(int(i==j) for i in range(2))))[k] for j in range(2)) for k in range(2))


FIXED_SOURCE='a=7\nb=5\nprint(a+b)\n'
def execute_fixed_source():
    tree=ast.parse(FIXED_SOURCE);compiled=compile(tree,'<fixed-teaching-source>','exec');out=io.StringIO();space={'__builtins__':{'print':print}}
    with contextlib.redirect_stdout(out):exec(compiled,space)
    add=tree.body[2].value.args[0]
    return dict(expression_type=type(add).__name__,operator_type=type(add.op).__name__,stdout=out.getvalue(),values=(space['a'],space['b']))


ORDERS=[('A',0,0),('B',2,1200),('C',3,1200)]
def select_orders(rows):
    selected=[];trace=[]
    for name,count,total in rows:
        if type(count) is not int or type(total) is not int or count<0 or total<0:raise ValueError('Nonnegative integer teaching fields required')
        positive=count>0;average=total//count if positive else None
        qualifies=positive and average>=500
        if qualifies:selected.append(name)
        trace.append(dict(id=name,count=count,total_cents=total,average_cents=average,qualifies=qualifies))
    return selected,trace


def timezone_cases():
    shanghai=ZoneInfo('Asia/Shanghai');new_york=ZoneInfo('America/New_York')
    late=datetime(2026,12,11,23,30,tzinfo=timezone.utc)
    before=datetime(2026,11,1,5,30,tzinfo=timezone.utc);after=datetime(2026,11,1,6,30,tzinfo=timezone.utc)
    a,b=before.astimezone(new_york),after.astimezone(new_york)
    return dict(shanghai=late.astimezone(shanghai).isoformat(),new_york=[a.isoformat(),b.isoformat()],folds=[a.fold,b.fold],utc_elapsed_seconds=int((after-before).total_seconds()),same_wall_label=a.strftime('%Y-%m-%d %H:%M')==b.strftime('%Y-%m-%d %H:%M'))


def main():
    zero=(1,0);plus=gate(H,zero)
    print('161 H then H probabilities:',[round(x,6) for x in probabilities(gate(H,plus))])
    print('161 H then Z then H probabilities:',[round(x,6) for x in probabilities(gate(H,gate(Z,plus)))])
    print('161 measure after first H then H: exact mixture probabilities',[round(x,6) for x in observed_then_H()])
    print('162 actual fixed Python run:',execute_fixed_source())
    selected,trace=select_orders(ORDERS);print('163 trace:',trace,'selected:',selected)
    try:
        count,total=0,0
        result=total//count>=500 and count>0
    except ZeroDivisionError:print('163 reversed guard: ZeroDivisionError')
    print('164 aware time cases:',timezone_cases())
    print('Scope: ideal numerical state vectors and fixed trusted source; supplied orders; host IANA time-zone data. No quantum device, AI, arbitrary-code sandbox or performance benchmark')


if __name__=='__main__':main()
