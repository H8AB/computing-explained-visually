"""Ideal request queues, digital logic, equal-capacity cache traces and supplied yield ratios."""
from fractions import Fraction as F
import heapq


def requests(workers,number=4,service_ms=50):
    if workers<1 or number<1 or service_ms<=0:raise ValueError('Positive selected workload required')
    queue=[(0,i) for i in range(workers)];heapq.heapify(queue);starts=[];finishes=[]
    for _ in range(number):
        start,worker=heapq.heappop(queue);finish=start+service_ms;starts.append(start);finishes.append(finish);heapq.heappush(queue,(finish,worker))
    return dict(completions_ms=finishes,waits_ms=starts,batch_requests_per_second=F(number*1000,max(finishes)),mean_latency_ms=F(sum(finishes),number))


def mux(s,a,b):
    if any(x not in (0,1) for x in [s,a,b]):raise ValueError('Bits required')
    return int(((not s) and a) or (s and b))


def register_trace():
    q=0;trace=[]
    for label,s,a,b,edge in [('stable input',1,0,1,False),('clock edge',1,0,1,True),('input change',0,0,1,False),('next edge',0,0,1,True)]:
        comb=mux(s,a,b)
        if edge:q=comb
        trace.append(dict(event=label,combinational=comb,stored=q))
    return trace


def cache_trace(ways,addresses=(0,64,0,64),capacity_lines=4,line_bytes=16):
    if ways<1 or capacity_lines%ways:raise ValueError('Integral positive set count required')
    sets=capacity_lines//ways;store=[[] for _ in range(sets)];trace=[]
    for address in addresses:
        if type(address) is not int or address<0:raise ValueError('Nonnegative byte address required')
        block=address//line_bytes;index=block%sets;tag=block//sets;offset=address%line_bytes;lines=store[index]
        hit=block in lines;evicted=None
        if hit:lines.remove(block)
        elif len(lines)==ways:evicted=lines.pop(0)
        lines.append(block)
        trace.append(dict(address=address,block=block,set=index,tag=tag,offset=offset,hit=hit,evicted=evicted,set_lru_to_mru=list(lines)))
    return trace


def yield_model(assembly_capacity=None):
    wafers=20;dies_per_wafer=200;die_yield=F(4,5);die_count=wafers*dies_per_wafer*die_yield
    attempts=die_count/4
    if assembly_capacity is not None:attempts=min(attempts,F(assembly_capacity))
    good=attempts*F(9,10)
    # Cost comparison is defined for the complete unconstrained cohort only.
    result=dict(good_dies=die_count,package_attempts=attempts,expected_good_packages=good)
    if assembly_capacity is None:
        cost=wafers*10000+attempts*50;result.update(total_usd=cost,expected_usd_per_good=cost/good)
    return result


def main():
    for workers in [1,2]:
        x=requests(workers);print('169 workers',workers,'completions ms',x['completions_ms'],'batch req/s',int(x['batch_requests_per_second']),'mean latency ms',int(x['mean_latency_ms']))
    print('170 mux truth rows s,a,b,y:',[(s,a,b,mux(s,a,b)) for s in [0,1] for a in [0,1] for b in [0,1]])
    print('170 register events:',register_trace())
    for ways in [1,2]:
        trace=cache_trace(ways);print('171 ways',ways,'equal total lines4, line bytes16:',trace,'misses',sum(not x['hit'] for x in trace))
    x=yield_model();print('172 supplied cohort good dies',int(x['good_dies']),'attempts',int(x['package_attempts']),'expected good',int(x['expected_good_packages']),'USD total',int(x['total_usd']),'expected USD/good',f'{float(x["expected_usd_per_good"]):.6f}')
    print('172 separate capacity500 attempts: expected good',int(yield_model(500)['expected_good_packages']))
    print('Scope: ideal independent jobs, stable digital inputs, cold read-only cache models and fictional yield/cost ratios; no device, foundry, vendor price or production performance measurements')


if __name__=='__main__':main()
