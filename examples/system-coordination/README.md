# System coordination / 系统资源与协调

Complete examples for articles 125–128. Python 3.9+ standard library, ordinary
local temporary files and threads; no accounts, AI API or external network.

```sh
python3 demo.py
python3 -m unittest discover -s . -v
```

The descriptor run actually opens `abcdef`, duplicates the open descriptor,
reads `ab` then `cd` through the shared open-file offset, independently opens and
reads `ab`, closes the first descriptor and reads `ef` through its duplicate.
The operating system assigns actual descriptor numbers; the article's 3/4/5 are
selected teaching labels, not promised process-wide numbers.

A barrier forces two actual threads to read the old counter before either
writes its increment, so the controlled lost update ends at 1. A mutex-protected
version ends at 2. This is a deliberately selected interleaving, not a measured
probability of races. The wait-for graph is checked for a cycle; no actual
threads are left deadlocked.

The mutex/condition queue has capacity 2 and returns a backpressure signal
without dropping C. The caller retains and retries it after consuming A; drain
order is A,B,C, and closed queues reject D. Blocking calls recheck their condition in a while loop; closure wakes waiters and permits remaining items to drain. The main trace uses nonblocking offers; a maintainer check runs actual waiting producers. This is a teaching queue, not a production scheduler.

The persistence model separates file-content durability from directory-name
durability. Before replacement, recovery sees v1. After candidate file sync and
rename, but before directory sync, the declared model permits v1 or v2. After
both sync boundaries, only v2 remains. Skipping file sync can leave an unavailable
new object even if the directory name persists. These are explicit model rules,
not a general POSIX specification or actual power-cut/crash tests. They assume
valid atomic replacement and storage that honors the selected sync operations;
real filesystems, operating systems and hardware require their own verification.

文件描述符与线程示例实际在本机运行；描述符编号由操作系统分配。线程屏障人为固定
读写交错，不能用本例推算生产竞态概率。有界队列采用条件变量和互斥；持久化是明确条件的教学模型，
没有实际制造死锁或断电，也不承诺所有平台的文件系统恢复行为一致。
