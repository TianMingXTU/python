"""
文件名: 02_multiprocessing_demo.py
主题: Python 多进程：隔离与并行（CPU 密集友好）

学习目标:
1. 使用 multiprocessing 创建多个进程并行计算
2. 观察地址空间隔离与受控共享（Manager/Queue）
3. 对比线程在 CPU 密集场景下的局限（GIL）
"""

import math
import time
import multiprocessing as mp


def cpu_task(n: int) -> int:
    """
    简单 CPU 密集任务：统计 <= n 的质数个数
    """
    def is_prime(x: int) -> bool:
        if x < 2: return False
        r = int(math.sqrt(x))
        for i in range(2, r + 1):
            if x % i == 0: return False
        return True
    return sum(1 for i in range(n) if is_prime(i))


def worker(n: int, out: mp.Queue):
    out.put(cpu_task(n))


if __name__ == "__main__":
    N = 20000
    out = mp.Queue()
    procs = [mp.Process(target=worker, args=(N, out)) for _ in range(4)]
    t0 = time.perf_counter()
    for p in procs: p.start()
    for p in procs: p.join()
    results = [out.get() for _ in procs]
    dt = (time.perf_counter() - t0) * 1000
    print("每个子进程计算质数个数:", results)
    print(f"多进程并行总耗时 ~ {dt:.1f} ms（受 CPU 内核与环境影响）")
