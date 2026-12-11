"""Synthetic clocks, queues and stream identities; no inference or network runs."""
from collections import deque


def decode_schedule(requests,slots=2,continuous=True):
    if slots<1 or len({r['id'] for r in requests})!=len(requests):raise ValueError('Positive capacity and unique IDs required')
    if any(r['arrival']<0 or r['decode_steps']<1 for r in requests):raise ValueError('Nonnegative arrivals and positive work required')
    waiting=deque();future=deque(sorted(enumerate(requests),key=lambda pair:(pair[1]['arrival'],pair[0])))
    active=[];time=0;rows=[];finished={}
    while future or waiting or active:
        while future and future[0][1]['arrival']<=time:
            _,r=future.popleft();waiting.append(dict(r,emitted=0))
        if continuous or not active:
            while waiting and len(active)<slots:active.append(waiting.popleft())
        if not active:
            if future:time=future[0][1]['arrival'];continue
            break
        time+=1;row=[];remaining=[]
        for request in active:
            request['emitted']+=1
            done=request['emitted']==request['decode_steps']
            row.append(request['id']+str(request['emitted'])+(' done' if done else ''))
            if done:finished[request['id']]=time
            else:remaining.append(request)
        rows.append((time,row));active=remaining
    return rows,finished,time


class OrderedBytes:
    """An illustrative reassembly model for selected nonoverlapping chunks."""
    def __init__(self):self.expected=0;self.pending={}
    def receive(self,offset,size,label):
        if offset<self.expected or size<=0:return []
        self.pending[offset]=(size,label);delivered=[]
        while self.expected in self.pending:
            size,label=self.pending.pop(self.expected)
            self.expected+=size;delivered.append(label)
        return delivered


def retry_plan(deadline=300,timeout=100,max_extra=2,jitter=(40,80),caps=(100,200)):
    if deadline<=0 or timeout<=0 or max_extra<0:raise ValueError('Invalid retry contract')
    attempts=[];start=0;next_planned=None
    for index in range(max_extra+1):
        if start>=deadline:break
        end=min(start+timeout,deadline);attempts.append((start,end))
        if index==max_extra or end>=deadline:break
        delay=jitter[index]
        if not 0<=delay<=caps[index]:raise ValueError('Selected jitter outside its cap')
        next_planned=end+delay
        if next_planned>=deadline:break
        start=next_planned
    return attempts,next_planned,len(attempts)-1


class Generation:
    def __init__(self,identifier):
        self.identifier=identifier;self.state='streaming';self.next_sequence=0;self.text=''
    def receive(self,identifier,sequence,text):
        if self.state!='streaming' or identifier!=self.identifier or sequence!=self.next_sequence:return False
        self.text+=text;self.next_sequence+=1;return True
    def cancel(self):
        if self.state=='streaming':self.state='cancelled'


class ChunkBuffer:
    def __init__(self,capacity=2):self.capacity=capacity;self.items=deque()
    def offer(self,text):
        if len(self.items)>=self.capacity:return False
        self.items.append(text);return True
    def consume(self):return self.items.popleft()


def main():
    requests=[{'id':'A','arrival':0,'decode_steps':3},{'id':'B','arrival':0,'decode_steps':1},{'id':'C','arrival':1,'decode_steps':2}]
    for continuous in [True,False]:
        rows,finished,time=decode_schedule(requests,continuous=continuous)
        label='continuous' if continuous else 'static'
        print('129',label,'steps:',rows,'finish:',finished,'makespan:',time)
    tcp=OrderedBytes()
    print('130 TCP B before A:',tcp.receive(100,100,'B'))
    print('130 TCP after A:',tcp.receive(0,100,'A'))
    first,second=OrderedBytes(),OrderedBytes()
    print('130 QUIC B on separate stream:',second.receive(0,100,'B'))
    print('130 QUIC later offset on same stream:',first.receive(100,100,'B'))
    print('131 attempts, next planned start, extra retries spent:',retry_plan())
    print('131 zero retry budget:',retry_plan(max_extra=0))
    generation=Generation('g7');generation.receive('g7',0,'A');generation.receive('g7',1,'B');generation.cancel()
    accepted=generation.receive('g7',2,'C')
    print('132 cancelled text/state/late chunk accepted:',generation.text,generation.state,accepted)
    buffer=ChunkBuffer();states=[]
    for text in ['A','B','C']:buffer.offer(text);states.append(list(buffer.items))
    buffer.consume();states.append(list(buffer.items));buffer.offer('C');states.append(list(buffer.items))
    print('132 bounded buffer states:',states)
    print('Scope: declared steps, synthetic milliseconds and reassembly models; no provider speed or real traffic measurement')


if __name__=='__main__':main()
