"""
文件名: 02_thread_pool_demo.py
主题: 线程池处理 I/O 等待型任务

学习目标:
1. 使用 ThreadPoolExecutor 统一调度大量 I/O 任务
2. 观察线程池在 I/O 等待型负载下的吞吐优势
3. 讨论池大小与背压的工程权衡
"""

from concurrent.futures import ThreadPoolExecutor, as_completed
import time


def io_task(i: int, delay=0.05):
    time.sleep(delay)
    return i


if __name__ == "__main__":
    n_tasks = 100
    pool_size = 10
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=pool_size) as ex:
        futs = [ex.submit(io_task, i) for i in range(n_tasks)]
        done = [f.result() for f in as_completed(futs)]
    dt = (time.perf_counter() - t0) * 1000
    print(f"{n_tasks} 个 I/O 任务，线程池({pool_size}) 总耗时 ~ {dt:.1f} ms，完成 {len(done)}")
