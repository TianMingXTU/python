"""
文件名: 03_process_pool_demo.py
主题: 进程池处理 CPU 密集型任务

学习目标:
1. 使用 ProcessPoolExecutor 并行计算 CPU 密集任务
2. 对比串行/线程池/进程池在 CPU 负载下的表现（概念）
3. 形成“CPU 用进程、I/O 用线程/协程”的工程直觉
"""

from concurrent.futures import ProcessPoolExecutor, as_completed
import math
import time


def cpu_task(n: int) -> int:
    s = 0
    for i in range(n):
        s += int(math.sqrt(i))
    return s


if __name__ == "__main__":
    n_tasks = 8
    N = 400_000
    workers = 4
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(cpu_task, N) for _ in range(n_tasks)]
        res = [f.result() for f in as_completed(futs)]
    dt = (time.perf_counter() - t0) * 1000
    print(f"{n_tasks} 个 CPU 任务，进程池({workers}) 总耗时 ~ {dt:.1f} ms，示例结果数 {len(res)}")
