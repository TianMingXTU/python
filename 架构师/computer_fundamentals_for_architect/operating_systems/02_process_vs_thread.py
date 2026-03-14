"""
文件名: 02_process_vs_thread.py
主题: 进程 vs 线程（隔离、共享、崩溃域、调度与成本）

本文件以“身份/隔离/切换成本”为主线对比进程与线程。
注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import os
import threading
import time
from multiprocessing import Process, Queue


def worker_process(q: Queue) -> None:
    # 子进程：有自己的 PID 与独立地址空间
    # 概念：Process Isolation（进程隔离）
    # 定义：每个进程有独立地址空间，彼此内存不共享；通信需 IPC。
    # 作用：通过 Queue 把结果从子进程传回父进程，演示“跨进程通信”。
    # 关联：隔离提升可靠性与安全，但进程切换/IPC 成本高；适合强隔离的服务/插件。
    # 数据流：子进程启动 -> 计算 -> q.put 发送 PID 与计算结果 -> 父进程从队列读取。
    pid = os.getpid()
    q.put(("process_pid", pid))
    x = 0
    for _ in range(200_000):
        x += 1
    q.put(("process_result", x))


def worker_thread(out: dict[str, int]) -> None:
    # 线程：共享同一 PID（同一进程），共享地址空间
    # 概念：Thread Sharing（线程共享）
    # 定义：线程共享进程的地址空间；同 PID 下不同线程可直接读写共享对象。
    # 作用：在 out 这个共享 dict 里写入结果，展示无需 IPC 的共享。
    # 关联：共享带来同步问题：需要锁/原子性避免竞态；GIL 对 CPU 任务有影响。
    # 数据流：主线程创建 Thread 并传入 out -> 线程写入 out -> join 后主线程读取。
    out["thread_pid"] = os.getpid()
    x = 0
    for _ in range(200_000):
        x += 1
    out["thread_result"] = x


def demo_identity_and_isolation() -> None:
    print("\n=== 进程与线程的身份与隔离（可运行示例） ===")
    print("parent pid:", os.getpid())

    q: Queue = Queue()
    p = Process(target=worker_process, args=(q,))
    p.start()
    p.join()
    items = []
    while not q.empty():
        items.append(q.get())
    print("child process reports:", items)

    out: dict[str, int] = {}
    t = threading.Thread(target=worker_thread, args=(out,))
    t.start()
    t.join()
    print("thread reports:", out)

    print("解释：子进程 PID 不同；线程与主线程同 PID（同进程），但调度上是不同执行流。")


def demo_crash_domain() -> None:
    print("\n=== 崩溃域直觉：隔离的价值 ===")
    print("概念说明：")
    print("- 线程崩溃往往会带崩整个进程（同一地址空间）。")
    print("- 子进程崩溃通常只影响子进程；父进程可以拉起新的子进程恢复服务。")
    print("架构联想：很多高可靠系统用进程隔离关键模块，减少故障扩散。")


def demo_context_switch_cost_intuition() -> None:
    print("\n=== 上下文切换成本直觉（粗略演示） ===")
    # 这里用大量线程做 sleep，让调度器频繁切换，观察整体耗时
    # 注意：这不是严格 benchmark，只用于建立“线程不是免费”的直觉
    threads: list[threading.Thread] = []

    def sleeper() -> None:
        for _ in range(200):
            time.sleep(0)  # 让出执行权，促发调度切换
            # 概念：Yield（让出 CPU）
            # 定义：sleep(0) 等价于告诉调度器“我可以让出执行权”，促使线程切换。
            # 作用：放大“切换成本”的可观察性，帮助理解线程数与切换次数的关系。
            # 关联：线程过多会导致频繁切换与缓存失效；协程/事件驱动可减少 OS 级切换。
            # 数据流：线程执行到 sleep(0) -> 进入等待 -> 调度器选择其他就绪线程运行 -> 醒来后继续循环。

    start = time.perf_counter()
    for _ in range(100):
        th = threading.Thread(target=sleeper)
        threads.append(th)
        th.start()
    for th in threads:
        th.join()
    cost = time.perf_counter() - start
    print(f"100 threads * 200 yields -> time={cost:.6f}s")
    print("提醒：线程越多，调度与切换开销越明显；架构上要避免‘线程爆炸’。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 进程给隔离与容错，线程给共享与轻量并发；二者是架构可用性的基础取舍。")
    print("- 高并发系统必须理解切换与同步成本：很多性能问题本质上是调度与锁竞争问题。")
    print("- 面试常问：进程线程差异？为什么多进程更隔离？线程为什么会带来同步复杂性？")


def main() -> None:
    demo_identity_and_isolation()
    demo_crash_domain()
    demo_context_switch_cost_intuition()
    architect_summary()


if __name__ == "__main__":
    main()
