"""Deterministic scheduling model plus a real, bounded Queue handoff."""
from collections import deque
from fractions import Fraction
import argparse
import queue
import threading
import time


JOBS = (('A', 5), ('B', 3), ('C', 1))


def validate(jobs):
    jobs = tuple(jobs)
    if len({name for name, _ in jobs}) != len(jobs):
        raise ValueError('job names must be unique')
    if any(not isinstance(name, str) or not name or type(burst) is not int or burst < 1
           for name, burst in jobs):
        raise ValueError('jobs need names and positive integer CPU bursts')
    return jobs


def schedule(jobs=JOBS, quantum=None):
    """All arrivals=0, one CPU, no I/O or switching cost; ties use input order.

    quantum=None is FCFS, a positive integer is round robin.
    Return half-open time intervals and per-job finish/wait/response metrics.
    """
    jobs = validate(jobs)
    if quantum is not None and (type(quantum) is not int or quantum < 1):
        raise ValueError('quantum must be a positive integer')
    ready = deque(jobs)
    first = {}
    finish = {}
    timeline = []
    now = 0
    while ready:
        name, remaining = ready.popleft()
        duration = remaining if quantum is None else min(quantum, remaining)
        first.setdefault(name, now)
        timeline.append((name, now, now + duration))
        now += duration
        remaining -= duration
        if remaining:
            ready.append((name, remaining))
        else:
            finish[name] = now
    metrics = {name: {'finish': finish[name], 'wait': finish[name] - burst,
                      'response': first[name]} for name, burst in jobs}
    return timeline, metrics


def producer_consumer():
    """One worker, five integers, one sentinel. No sleep-based race assumptions.

    Queue protects its own state. Only the worker writes results; main reads after
    joining it. task_done includes the sentinel. Not a durable work queue.
    """
    channel = queue.Queue(maxsize=2)
    sentinel = object()
    results = []

    def consume():
        while True:
            value = channel.get()
            try:
                if value is sentinel:
                    return
                results.append(value * value)
            finally:
                channel.task_done()

    worker = threading.Thread(target=consume, name='square-consumer')
    worker.start()
    for value in range(5):
        channel.put(value)
    channel.put(sentinel)
    channel.join()  # every put, including sentinel, has a matching task_done
    worker.join()   # result ownership transfers after the worker has exited
    return results, worker.is_alive()


def observation():
    """Resource observations only: no speed rating or utilization percentage."""
    before_wall = time.perf_counter()
    before_cpu = time.process_time()
    results, alive = producer_consumer()
    return {'wall_seconds': time.perf_counter() - before_wall,
            'process_cpu_seconds': time.process_time() - before_cpu,
            'active_python_threads_after': threading.active_count(),
            'worker_alive_after_join': alive, 'results': results}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--observe', action='store_true', help='print variable resource observations')
    args = parser.parse_args()
    print('MODEL: all arrive at 0; one CPU; A=5 B=3 C=1; no I/O or context-switch cost')
    for label, quantum in [('FCFS', None), ('RR quantum=2', 2)]:
        timeline, metrics = schedule(quantum=quantum)
        print(label + ': ' + ' '.join(f'{name}[{start},{end})' for name, start, end in timeline))
        for name, values in metrics.items():
            print(f'  {name}: finish={values["finish"]} wait={values["wait"]} response={values["response"]}')
        wait = Fraction(sum(m['wait'] for m in metrics.values()), len(metrics))
        response = Fraction(sum(m['response'] for m in metrics.values()), len(metrics))
        print(f'  mean wait={wait}; mean response={response}')
    results, alive = producer_consumer()
    print(f'QUEUE: maxsize=2; input=0,1,2,3,4 + sentinel; squares={results}; worker_alive={alive}')
    print('Queue handoff order is FIFO; thread interleaving is not fixed; this is not a durability guarantee')
    if args.observe:
        for name, value in observation().items():
            print(f'OBSERVED {name}={value}')
        print('Elapsed and process CPU seconds differ; counts are Python threads, not OS runnable tasks or machine capacity')


if __name__ == '__main__':
    main()
