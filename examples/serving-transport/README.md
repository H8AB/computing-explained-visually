# Serving and transport / 推理服务与传输机制

Complete deterministic models for articles 129–132. Python 3.9+ standard library;
no AI API, GPU, network connection, account or third-party package is used.

```sh
python3 demo.py
python3 -m unittest discover -s . -v
```

Continuous admission fills a free slot at each step boundary. With two slots,
A(0,3), B(0,1), C(1,2) finish in three steps; a static batch waits for A before
admitting C and finishes in five. Each active request emits one token per step.
Prefill, varying token duration, KV capacity, transfer and real scheduling are
excluded. This is not a measured speedup or a production serving implementation.

The selected reassembly model holds TCP chunk B(offset 100) until A(offset 0)
arrives. QUIC streams have separate ordering state, so B at offset 0 on stream 2
can be delivered while stream 1 waits. B at a later offset on the same stream
still waits. Real QUIC/TCP also require retransmission, congestion control,
connection/stream flow control, packet protection and many unimplemented details.
Independent stream ordering does not promise independent throughput.

The synthetic retry clock uses a 300 ms deadline, 100 ms attempt limit, at most two
extra retries and selected jitter 40/80 ms within caps 100/200 ms. Attempts span
0–100 and 140–240; the next planned start 320 exceeds the deadline, so no third
attempt starts and only one extra retry is spent. These are supplied selections,
not random production observations. Mutations require separately designed
idempotency; transport retries do not create it.

The cancellation model checks generation identity, exact next chunk sequence and
terminal state before appending. A,B produce AB; cancellation makes late C ignored.
It assumes ordered application chunks and rejects gaps rather than implementing
a general reordering/recovery protocol. Abort is a request, not proof that server
work stopped or previously committed actions were reversed. A two-chunk buffer
signals full without discarding A/B; the producer retains C and retries after A
is consumed. No actual HTTP stream or browser cancellation is run here.

本例将GPU批处理、传输顺序、重试时钟和取消状态明确建模；步数与毫秒都是教学条件，
不是厂商或硬件实测。不同QUIC流可以分别交付，不表示没有共享拥塞与连接资源。
取消后仍需检查迟到事件，缓冲区满时需要背压，而不是悄悄丢弃已有内容。
