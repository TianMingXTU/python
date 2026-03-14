"""
文件名: 03_multithreading_demo.py
主题: Python 多线程：I/O 密集友好与共享内存注意

学习目标:
1. 使用 threading 并发执行 I/O 风格任务（sleep 模拟）
2. 观察线程在 I/O 等待下的吞吐优势
3. 提醒共享内存带来的竞态风险
"""

import threading
import time


def io_task(i: int, delay: float = 0.1):
    time.sleep(delay)
    return i


def thread_worker(i: int, delay: float, results: list):
    t0 = time.perf_counter()
    io_task(i, delay)
    results[i] = (time.perf_counter() - t0) * 1000


if __name__ == "__main__":
    n = 20
    delays = [0.1] * n
    results = [None] * n
    t0 = time.perf_counter()
    threads = [threading.Thread(target=thread_worker, args=(i, delays[i], results)) for i in range(n)]
    for t in threads: t.start()
    for t in threads: t.join()
    dt = (time.perf_counter() - t0) * 1000
    print(f"{n} 个 I/O 风格任务并发完成，总用时 ~ {dt:.1f} ms")
    print("提示：线程适合 I/O 等待型任务；CPU 密集请考虑多进程/扩展到协程模型。")
