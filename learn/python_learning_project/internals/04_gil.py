"""
文件名: 04_gil.py
主题: GIL（全局解释器锁）与并发直觉

学习目标:
1. 理解什么是 GIL，以及它解决了什么问题
2. 认识 GIL 带来的限制：CPU 密集型线程无法线性加速
3. 学会选择正确并发模型：IO 用线程/协程，CPU 用多进程/原生扩展

核心概念:
- GIL 是 CPython 的实现选择：保证解释器内部对象模型的线程安全（简化实现）
- 线程在执行 Python 字节码时需要持有 GIL：CPU 密集型线程会互相抢锁
- IO 阻塞时会释放 GIL：线程/协程对 IO 密集型很有效

使用场景:
- IO 密集：网络/磁盘/数据库 -> threading / asyncio
- CPU 密集：压缩/加密/大计算 -> multiprocessing / C 扩展 / numpy
"""

from __future__ import annotations

import time


def cpu_bound(n: int) -> int:
    # 一个故意的 CPU 消耗函数（纯 Python）
    s = 0
    for i in range(n):
        s += i * i
    return s


def main() -> None:
    print("=== GIL 说明（本文件不做并发跑分，只做直觉演示）===")
    start = time.perf_counter()
    cpu_bound(2_000_00)
    elapsed = (time.perf_counter() - start) * 1000
    print("single cpu_bound elapsed(ms) =", f"{elapsed:.2f}")

    print(
        "\n=== 总结 ===\n"
        "- GIL 是 CPython 的实现选择：让内存管理更简单，但限制了纯 Python 线程的 CPU 并行。\n"
        "- IO 密集场景线程/协程通常很好用；CPU 密集场景优先多进程或使用底层库。\n"
        "- 面试常问：为什么多线程在 Python 不快？回答要区分 CPU vs IO。\n"
    )


if __name__ == "__main__":
    main()

