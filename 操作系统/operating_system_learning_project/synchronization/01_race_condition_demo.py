"""
文件名: 01_race_condition_demo.py
主题: 竞态条件与互斥锁（为什么并发会出错）

学习目标:
1. 观察未加锁时共享变量的异常结果（竞态条件）
2. 使用互斥锁修复问题，并比较性能差异
3. 理解临界区、锁的代价与工程取舍

核心概念详解:
- 临界区: 需要原子性/一致性保护的共享数据访问片段
- 竞态条件: 多线程无序交错导致的错误结果（丢更新、读脏数据）
- 互斥锁: 保证同一时刻仅一个线程进入临界区，牺牲并发换取正确性

相关概念:
- 死锁/活锁/饥饿: 锁使用不当的典型问题
- 原子操作与锁: 某些自增可用原子指令/结构减轻锁开销（Python 层仍需谨慎）

工程意义:
- 正确性优先：错误的并发结果不可接受
- 性能折中：锁保护的粒度与持有时间是关键

架构关联:
- 高并发系统倡导“减少共享状态”，通过消息队列/复制/分区来避免锁竞争

注意:
- Python 存在 GIL，但无法自动确保复合操作的原子性；教学上仍需显式锁
"""

import time
import threading

N = 200_000
counter = 0
lock = threading.Lock()


def add_without_lock():
    """
    错误示例：未加锁的自增
    i += 1 不是原子操作，会分解为读-改-写，线程交错会丢失更新。
    """
    global counter
    for _ in range(N):
        counter += 1


def add_with_lock():
    """
    正确示例：用互斥锁保护临界区
    缺点：进入/退出临界区有代价，持锁时间长会降低并发。
    """
    global counter
    for _ in range(N):
        with lock:
            counter += 1


def demo_race_and_lock():
    global counter

    # 未加锁
    counter = 0
    t1 = threading.Thread(target=add_without_lock)
    t2 = threading.Thread(target=add_without_lock)
    t0 = time.perf_counter()
    t1.start(); t2.start()
    t1.join(); t2.join()
    dt = (time.perf_counter() - t0) * 1000
    print(f"[未加锁] 期望={2*N}, 实际={counter}, 耗时约 {dt:.1f} ms")

    # 加锁
    counter = 0
    t1 = threading.Thread(target=add_with_lock)
    t2 = threading.Thread(target=add_with_lock)
    t0 = time.perf_counter()
    t1.start(); t2.start()
    t1.join(); t2.join()
    dt = (time.perf_counter() - t0) * 1000
    print(f"[加互斥锁] 期望={2*N}, 实际={counter}, 耗时约 {dt:.1f} ms")

    print("\n观察：")
    print("- 未加锁容易出现错误结果（竞态条件）")
    print("- 加锁恢复正确性，但有开销；工程上需优化锁粒度/持锁时间，或减少共享状态")


if __name__ == "__main__":
    demo_race_and_lock()
