"""
文件名: 02_multiprocessing.py
主题: multiprocessing（多进程）——适合 CPU 密集型任务

学习目标:
1. 理解多进程为什么能绕过 GIL：每个进程有独立解释器与 GIL
2. 学会使用 multiprocessing.Pool 做最小并行计算
3. 认识多进程的成本：进程启动/序列化/跨进程通信

核心概念:
- CPU 密集任务用多进程更可能获得加速
- 进程之间不共享内存（默认）：需要通过队列/管道/共享内存通信
- Windows 上必须使用 if __name__ == "__main__" 保护

使用场景:
- 图像处理、批量压缩、纯计算批处理
"""

from __future__ import annotations

import multiprocessing as mp
import time


def cpu_bound(n: int) -> int:
    s = 0
    for i in range(n):
        s += i * i
    return s


def run_sequential(work: list[int]) -> float:
    start = time.perf_counter()
    _ = [cpu_bound(n) for n in work]
    return time.perf_counter() - start


def run_multiprocess(work: list[int]) -> float:
    start = time.perf_counter()
    with mp.Pool(processes=min(4, mp.cpu_count())) as pool:
        # [概念] process pool（进程池）与 GIL
        # 定义：进程池维护一组工作进程，把任务分发给子进程并收集结果；每个进程有独立解释器与 GIL，能并行执行 CPU 计算。
        # 在此处作用：把 cpu_bound 分发到多个进程运行，绕开线程在 CPU 密集下受 GIL 限制的问题。
        # 关联：
        # - serialization：参数与返回值需通过 pickle 序列化；过大对象/复杂类型会成为瓶颈。
        # 数据流：pool.map(cpu_bound, work) 序列化每个 n -> 子进程反序列化并计算 -> 返回结果序列化 -> 主进程收集并丢弃。
        _ = pool.map(cpu_bound, work)
    return time.perf_counter() - start


def main() -> None:
    work = [2_000_00, 2_000_00, 2_000_00, 2_000_00]
    # [概念] if __name__ == "__main__"（入口保护，Windows 尤其重要）
    # 定义：Windows 的多进程启动方式是 spawn，会重新导入模块；若没有入口保护，会在导入阶段再次创建进程，造成递归创建。
    # 在此处作用：文件底部已用入口保护；这里提醒为何需要它以避免陷阱。
    t1 = run_sequential(work)
    t2 = run_multiprocess(work)
    print(f"sequential={t1:.3f}s, multiprocessing={t2:.3f}s")

    print(
        "\n=== 总结 ===\n"
        "- 多进程适合 CPU 密集任务，但有启动与序列化成本。\n"
        "- Windows 必须用入口保护，否则会递归创建子进程。\n"
        "- 性能优化要测量：任务太小可能并行更慢。\n"
    )


if __name__ == "__main__":
    main()
