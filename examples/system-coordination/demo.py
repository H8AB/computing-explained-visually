"""Actual local descriptors/threads plus explicit queue and persistence models."""
from collections import deque
import os
from pathlib import Path
import tempfile
import threading


def descriptor_trace():
    with tempfile.TemporaryDirectory() as directory:
        path=Path(directory)/'letters.bin';path.write_bytes(b'abcdef')
        original=os.open(path,os.O_RDONLY)
        duplicate=independent=None
        try:
            duplicate=os.dup(original);independent=os.open(path,os.O_RDONLY)
            result=[os.read(original,2).decode(),os.read(duplicate,2).decode(),
                    os.read(independent,2).decode()]
            os.close(original);original=None
            result.append(os.read(duplicate,2).decode())
            return result
        finally:
            for descriptor in [original,duplicate,independent]:
                if descriptor is not None:os.close(descriptor)


def controlled_lost_update():
    counter=[0];barrier=threading.Barrier(2,timeout=3);errors=[]
    def worker():
        try:
            previous=counter[0]
            barrier.wait()
            counter[0]=previous+1
        except BaseException as error:errors.append(error)
    threads=[threading.Thread(target=worker) for _ in range(2)]
    for thread in threads:thread.start()
    for thread in threads:thread.join(timeout=5)
    if any(t.is_alive() for t in threads) or errors:raise RuntimeError('Controlled interleaving failed')
    return counter[0]


def locked_update():
    counter=[0];lock=threading.Lock()
    def worker():
        with lock:counter[0]=counter[0]+1
    threads=[threading.Thread(target=worker) for _ in range(2)]
    for thread in threads:thread.start()
    for thread in threads:thread.join()
    return counter[0]


def has_wait_cycle(graph):
    active,finished=set(),set()
    def visit(vertex):
        if vertex in active:return True
        if vertex in finished:return False
        active.add(vertex)
        if any(visit(nxt) for nxt in graph.get(vertex,())):return True
        active.remove(vertex);finished.add(vertex)
        return False
    return any(visit(vertex) for vertex in graph if vertex not in finished)


class BoundedQueue:
    """Mutex/condition queue; full signals backpressure without dropping items."""
    def __init__(self,capacity):
        if capacity<1:raise ValueError('Positive capacity required')
        self.capacity=capacity;self.items=deque();self.closed=False
        self.condition=threading.Condition()
    def put(self,item,block=True):
        with self.condition:
            while len(self.items)>=self.capacity and not self.closed:
                if not block:return False
                self.condition.wait()
            if self.closed:raise ValueError('Queue closed')
            self.items.append(item)
            self.condition.notify_all()
            return True
    def offer(self,item):return self.put(item,block=False)
    def take(self,block=False):
        with self.condition:
            while not self.items and not self.closed:
                if not block:return None
                self.condition.wait()
            if not self.items:return None
            result=self.items.popleft()
            self.condition.notify_all()
            return result
    def close(self):
        with self.condition:
            self.closed=True
            self.condition.notify_all()


class PersistenceModel:
    """A declared teaching model, not a portable filesystem specification.

    File sync preserves the selected complete content; directory sync preserves
    names. Before directory sync, this model permits either old or new namespace
    to survive. It assumes valid atomic rename and storage honoring sync requests.
    """
    def __init__(self):
        self.files={'old':b'v1'};self.stable_files=dict(self.files)
        self.names={'report':'old'};self.stable_names=dict(self.names)
    def write_candidate(self):self.files['new']=b'v2'
    def sync_candidate(self):self.stable_files['new']=self.files['new']
    def replace(self):self.names['report']='new'
    def sync_directory(self):self.stable_names=dict(self.names)
    def crash_outcomes(self):
        names=[self.stable_names,self.names]
        return {self.stable_files.get(mapping['report'],b'<unavailable>') for mapping in names}


def main():
    print('125 real descriptor reads original,duplicate,independent,duplicate-after-close:',descriptor_trace())
    print('126 actual controlled thread increments:',controlled_lost_update(),'with lock:',locked_update())
    print('126 wait P->Q->P:',has_wait_cycle({'P':['Q'],'Q':['P']}))
    queue=BoundedQueue(2)
    for value in ['A','B','C']:
        accepted=queue.offer(value);print('127 offer',value,accepted,list(queue.items))
    print('127 take:',queue.take());print('127 retry C:',queue.offer('C'),list(queue.items))
    print('127 drain:',queue.take(),queue.take());queue.close()
    try:queue.offer('D')
    except ValueError:print('127 closed queue rejects D')
    fs=PersistenceModel();fs.write_candidate();fs.sync_candidate()
    print('128 before replacement:',sorted(x.decode() for x in fs.crash_outcomes()))
    old_handle=fs.names['report'];fs.replace()
    print('128 live path / already-open object:',fs.files[fs.names['report']].decode(),fs.files[old_handle].decode())
    print('128 before directory sync:',sorted(x.decode() for x in fs.crash_outcomes()))
    fs.sync_directory();print('128 after directory sync:',sorted(x.decode() for x in fs.crash_outcomes()))
    print('Scope: descriptor/thread behavior is local; crash outcomes are a declared model, not power-cut tests')


if __name__=='__main__':main()
