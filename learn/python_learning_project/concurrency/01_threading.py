"""
文件名: 01_threading.py
主题: threading（多线程）——适合 IO 密集型任务

学习目标:
1. 理解线程适合 IO 密集型：等待 IO 时线程可让出执行
2. 学会使用 Thread 与 join，掌握最小可运行写法
3. 认识线程安全问题：共享可变状态需要锁

核心概念:
- IO 密集 vs CPU 密集：
  - IO 密集：网络/磁盘/数据库等待多 -> 线程/协程有效
  - CPU 密集：纯计算多 -> 线程受 GIL 限制，考虑多进程
- 共享状态：数据竞争，需要 Lock

使用场景:
- 并发下载、并发读写文件、并发请求多个服务
"""

from __future__ import annotations

import threading
import time


def fake_io(task_id: int, delay: float, results: list[str], lock: threading.Lock) -> None:
    # 模拟 IO：sleep 代表等待网络/磁盘
    # [概念] IO-bound（IO 密集）
    # 定义：大部分时间在等待外设/网络，CPU 空闲；多线程能在等待期间切换到其他线程推进工作。
    # 在此处作用：sleep(delay) 模拟阻塞 IO，线程会让出 GIL，其他线程可运行。
    time.sleep(delay)
    msg = f"task {task_id} done after {delay}s"
    # 多线程写共享 list 是线程安全的吗？
    # - list.append 在 CPython 中通常是原子操作，但不要依赖实现细节
    # - 工程上建议对共享可变状态加锁，减少不确定性
    with lock:
        # [概念] Lock（互斥锁）
        # 定义：同一时间只有一个线程能持有锁，保护临界区避免并发写导致状态损坏。
        # 在此处作用：串行化对共享 list 的 append，保证结果顺序可控且避免竞态。
        # 数据流：线程进入 with 获取锁 -> append 写入共享列表 -> 退出 with 释放锁 -> 其他线程再进入。
        results.append(msg)


def run_sequential() -> float:
    start = time.perf_counter()
    results: list[str] = []
    lock = threading.Lock()
    for i, d in enumerate([0.2, 0.2, 0.2], start=1):
        fake_io(i, d, results, lock)
    elapsed = time.perf_counter() - start
    print("sequential results =", results)
    return elapsed


def run_threaded() -> float:
    start = time.perf_counter()
    results: list[str] = []
    lock = threading.Lock()
    threads: list[threading.Thread] = []
    for i, d in enumerate([0.2, 0.2, 0.2], start=1):
        # [概念] Thread.start 与 join
        # 定义：start() 启动新线程异步执行目标函数；join() 阻塞等待线程结束。
        # 在此处作用：先启动三个线程并收集对象，再统一 join 确保主线程在打印结果前等待全部完成。
        t = threading.Thread(target=fake_io, args=(i, d, results, lock))
        t.start()
        threads.append(t)
    for t in threads:
        t.join()
    elapsed = time.perf_counter() - start
    print("threaded results =", results)
    return elapsed


def common_mistakes() -> None:
    print("\n=== 常见坑提醒 ===")
    # 1) 忘记 join：主线程提前退出，子线程没跑完
    # 2) 共享可变状态不加锁：数据竞争、偶现 bug
    # 3) 用线程跑 CPU 密集任务想加速：通常不会（受 GIL 影响）


def main() -> None:
    t1 = run_sequential()
    t2 = run_threaded()
    print(f"\nsequential={t1:.3f}s, threaded={t2:.3f}s（IO 场景线程通常更快）")
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 线程适合 IO 密集型并发。\n"
        "- 共享可变状态要用锁/队列等同步原语。\n"
        "- CPU 密集型任务优先考虑 multiprocessing 或使用底层库。\n"
    )


if __name__ == "__main__":
    main()
