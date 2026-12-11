"""Fictional pinned dependency closure, assigned counts, exact graph search and toy vectors."""
import hashlib,heapq,itertools,math


DEPENDENCIES={('app','1'):[('teaching_A','1'),('teaching_B','1')],('teaching_A','1'):[('teaching_C','1')],('teaching_B','1'):[('teaching_C','2')],('teaching_B','2'):[('teaching_C','1')],('teaching_B','3'):[('teaching_C','2')],('teaching_C','1'):[],('teaching_C','2'):[]}
def closure(b_version):
    requirements=[('teaching_A','1'),('teaching_B',b_version)];resolved={'app':'1'}
    while requirements:
        name,version=requirements.pop(0)
        if name in resolved:
            if resolved[name]!=version:raise ValueError('One-version environment conflict for '+name)
            continue
        resolved[name]=version;requirements.extend(DEPENDENCIES[(name,version)])
    return dict(sorted(resolved.items()))


def lock_for(b_version='2'):
    selected=closure(b_version)
    return [dict(name=name,version=version,sha256=hashlib.sha256((name+'='+version+'\n').encode('ascii')).hexdigest()) for name,version in selected.items()]


GRAPH={'S':[('A',2),('B',1)],'A':[('G',2)],'B':[('G',5)],'G':[]}
GOOD_H={'S':3,'A':2,'B':4,'G':0};BAD_H={'S':0,'A':100,'B':0,'G':0}
def astar(heuristic):
    order=itertools.count();queue=[(heuristic['S'],next(order),0,'S',('S',))];best={'S':0};expanded=[]
    while queue:
        score,_,cost,node,path=heapq.heappop(queue)
        if cost!=best[node]:continue
        expanded.append(node)
        if node=='G':return dict(path=path,cost=cost,expanded=expanded)
        for target,weight in GRAPH[node]:
            candidate=cost+weight
            if candidate<best.get(target,float('inf')):
                best[target]=candidate;heapq.heappush(queue,(candidate+heuristic[target],next(order),candidate,target,path+(target,)))
    return None


VECTORS={'A':(2,0),'B':(10,10),'C':(1,1)};QUERY=(1,0)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):return math.sqrt(dot(a,a))
def cosine(a,b):
    denominator=norm(a)*norm(b)
    if denominator==0:raise ValueError('Zero vector has no cosine direction in this convention')
    return dot(a,b)/denominator
def squared_l2(a,b):return sum((x-y)**2 for x,y in zip(a,b))
def rankings():
    scores={name:dict(dot=dot(QUERY,v),cosine=cosine(QUERY,v),squared_l2=squared_l2(QUERY,v)) for name,v in VECTORS.items()}
    ranked={kind:sorted(scores,key=lambda name:((-1 if kind!='squared_l2' else 1)*scores[name][kind],name)) for kind in ['dot','cosine','squared_l2']}
    return scores,ranked


def main():
    for b in ['1','2','3']:
        try:print('165 teaching_B'+b,'closure:',closure(b))
        except ValueError as e:print('165 teaching_B'+b,':',str(e))
    print('165 locked fictional artifact records:',lock_for())
    for n in [8,32]:print('166 n',n,'assigned f=2n+40:',2*n+40,'g=nlog2n:',int(n*math.log2(n)))
    checks=list(range(1,9));print('166 uniform successful linear search: counts',checks,'total',sum(checks),'mean',sum(checks)/len(checks),'worst/absent',8)
    for label,h in [('A* consistent',GOOD_H),('Dijkstra',{k:0 for k in GRAPH}),('A* bad h',BAD_H)]:print('167',label,astar(h))
    scores,ranked=rankings();print('168 scores:',{k:{m:round(v,6) for m,v in x.items()} for k,x in scores.items()});print('168 rankings with ID ties:',ranked)
    print('Scope: local fictional artifact bytes, assigned counts, one fixed directed graph and supplied vectors; no package installation, model embedding call, map service or performance benchmark')


if __name__=='__main__':main()
