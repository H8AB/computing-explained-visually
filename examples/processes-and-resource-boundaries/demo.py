"""Fixed scheduler models, actual isolated child I/O and explicit resource policies."""
from collections import deque
from fractions import Fraction as F
import subprocess,sys


def io_schedule():
    # Nonpreemptive CPU bursts, FCFS ready queue, one ideal CPU; I/O overlaps CPU.
    ready=deque([('A',1,0),('B',2,0)]);time=0;blocked=[];segments=[];completion={};wait={'A':0,'B':0}
    while ready or blocked:
        for until,name,cpu in sorted(blocked):
            if until<=time:ready.append((name,cpu,until))
        blocked=[x for x in blocked if x[0]>time]
        if not ready:time=min(x[0] for x in blocked);continue
        name,cpu,ready_at=ready.popleft();wait[name]+=time-ready_at;segments.append((time,time+cpu,name));time+=cpu
        if name=='A' and len([x for x in segments if x[2]=='A'])==1:blocked.append((time+2,'A',2))
        else:completion[name]=time
    return dict(segments=segments,completion=completion,ready_wait=wait,total_cpu=5,makespan=time)


CHILD='''import sys
total=0
for line in sys.stdin:
    parts=line.split()
    if len(parts)!=2 or parts[0]!='invoice' or not parts[1].isascii() or not parts[1].isdigit() or len(parts[1])>6:
        print('invalid invoice record',file=sys.stderr)
        raise SystemExit(2)
    total+=int(parts[1])
print(total)
'''
def run_child(data):
    result=subprocess.run([sys.executable,'-c',CHILD],input=data,text=True,capture_output=True,env={'DEMO_MODE':'before'},timeout=2)
    return dict(stdout=result.stdout,stderr=result.stderr,exit_code=result.returncode)


def environment_snapshot():
    parent={'DEMO_MODE':'before'}
    code="import os; print(os.environ['DEMO_MODE']); os.environ['DEMO_MODE']='changed'; print(os.environ['DEMO_MODE'])"
    child=subprocess.run([sys.executable,'-c',code],text=True,capture_output=True,env=dict(parent),timeout=2,check=True)
    return dict(child_values=child.stdout.splitlines(),parent_value=parent['DEMO_MODE'])


def priority_schedule(inherit):
    remaining={'L':3,'M':4,'H':1};arrivals={'L':0,'H':1,'M':2};priority={'L':1,'M':2,'H':3};slots=[];complete={};time=0
    while any(remaining.values()):
        candidates=[name for name in remaining if remaining[name]>0 and arrivals[name]<=time and (name!='H' or remaining['L']==0)]
        effective=dict(priority)
        if inherit and arrivals['H']<=time and remaining['H'] and remaining['L']:effective['L']=priority['H']
        name=max(candidates,key=lambda n:effective[n]);slots.append(name);remaining[name]-=1;time+=1
        if remaining[name]==0:complete[name]=time
    segments=[]
    for at,name in enumerate(slots):
        if segments and segments[-1][2]==name:segments[-1]=(segments[-1][0],at+1,name)
        else:segments.append((at,at+1,name))
    return dict(segments=segments,completion=complete,H_lock_wait=complete['L']-arrivals['H'])


def quota_equivalent(quota_us=200000,period_us=100000):
    if quota_us<0 or period_us<=0:raise ValueError('Selected positive-period finite quota required')
    return F(quota_us,period_us)


def memory_admit(charged_mib=480,additional_mib=64,limit_mib=512):
    if min(charged_mib,additional_mib,limit_mib)<0:raise ValueError('Nonnegative supplied memory accounting required')
    proposed=charged_mib+additional_mib
    return dict(proposed_mib=proposed,admitted=proposed<=limit_mib,charged_after_mib=proposed if proposed<=limit_mib else charged_mib)


def main():
    print('173 ideal FCFS CPU bursts:',io_schedule())
    print('174 actual valid child:',run_child('invoice 7\ninvoice 5\n'))
    print('174 actual invalid child:',run_child('bad\n'))
    print('174 actual child environment snapshot:',environment_snapshot())
    for inherit in [False,True]:print('175 inheritance',inherit,':',priority_schedule(inherit))
    print('176 nominal quota CPU-equivalent:',int(quota_equivalent()),'not reserved cores; runnable threads:',4)
    print('176 unreclaimable charged memory policy:',memory_admit())
    print('Scope: supplied ideal scheduler timelines and resource policies, plus fixed trusted subprocesses; no kernel scheduling, Docker/cgroup configuration, real-time deadline or complete sandbox validation')


if __name__=='__main__':main()
