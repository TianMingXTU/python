"""
文件名: 04_process_vs_thread_compare.py
主题: 多进程 vs 多线程（CPU 密集 vs I/O 密集）的简易对比

学习目标:
1. 对比 CPU 密集任务：多进程可能更优（绕过 GIL）
2. 对比 I/O 等待任务：多线程足够高效
3. 通过可运行实验形成工程直觉
"""

import math
import time
import threading
import multiprocessing as mp


def cpu_task(n: int) -> int:
    s = 0
    for i in range(n):
        s += int(math.sqrt(i))
    return s


def cpu_thread_worker(n: int, out: list, idx: int):
    out[idx] = cpu_task(n)


def cpu_process_worker(n: int, q: mp.Queue):
    q.put(cpu_task(n))


def compare_cpu(n=2_000_00, workers=4):
    # 线程版
    out = [None] * workers
    t0 = time.perf_counter()
    ts = [threading.Thread(target=cpu_thread_worker, args=(n, out, i)) for i in range(workers)]
    for t in ts: t.start()
    for t in ts: t.join()
    t_thread = (time.perf_counter() - t0) * 1000

    # 进程版
    q = mp.Queue()
    procs = [mp.Process(target=cpu_process_worker, args=(n, q)) for _ in range(workers)]
    t0 = time.perf_counter()
    for p in procs: p.start()
    for p in procs: p.join()
    res = [q.get() for _ in procs]
    t_proc = (time.perf_counter() - t0) * 1000
    print(f"CPU 密集：线程 ~ {t_thread:.1f} ms, 进程 ~ {t_proc:.1f} ms（环境不同结果不同）")


def io_task(delay: float = 0.1):
    time.sleep(delay)


def compare_io(n_tasks=40, delay=0.05):
    # 串行
    t0 = time.perf_counter()
    for _ in range(n_tasks):
        io_task(delay)
    t_serial = (time.perf_counter() - t0) * 1000

    # 线程并发
    t0 = time.perf_counter()
    ts = [threading.Thread(target=io_task, args=(delay,)) for _ in range(n_tasks)]
    for t in ts: t.start()
    for t in ts: t.join()
    t_threads = (time.perf_counter() - t0) * 1000
    print(f"I/O 等待：串行 ~ {t_serial:.1f} ms, 线程并发 ~ {t_threads:.1f} ms")


if __name__ == "__main__":
    compare_cpu()
    compare_io()
