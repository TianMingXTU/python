"""
文件名: 02_user_mode_vs_kernel_mode.py
主题: 用户态与内核态、陷入与返回（概念+可观察行为）

学习目标:
1. 理解用户态/内核态的职责划分与安全隔离动机
2. 用受控的“系统调用式操作”（文件/时间/网络）观察内核参与
3. 认识系统调用开销与工程上的权衡

核心概念详解:
- 用户态: 应用程序运行的普通权限级别，无法直接访问受保护资源
- 内核态: 操作系统内核运行级别，管理硬件与受保护资源
- 陷入与返回: 系统调用是从用户态到内核态的受控入口；完成后返回用户态

相关概念:
- 上下文切换: 用户态 <-> 内核态的切换有开销（保存/恢复寄存器/栈等）
- 批量化与缓冲: 减少系统调用次数可降低开销（例如合并写、批处理 I/O）

工程意义:
- 高 QPS 服务要关注系统调用频率与粒度（如日志批量 flush、Nagle 策略）
- 通过合理缓存/批量/异步化，降低用户态<->内核态切换成本

注意:
- 教学模拟：Python 无法直接切换 CPU 特权级；我们通过标准库触发系统调用，并测量时间。
"""

import os
import time
from pathlib import Path


def many_small_writes(p: Path, n: int = 1000):
    """
    错误示例（或低效示例）：大量小写入导致大量系统调用
    工程改进：聚合写入，减少陷入内核的次数。
    """
    t0 = time.perf_counter()
    with p.open("wb") as f:
        for _ in range(n):
            f.write(b"x")  # 每次 write 都可能触发系统调用
    return (time.perf_counter() - t0) * 1000


def one_big_write(p: Path, n: int = 1000):
    """
    优化示例：合并为一次大写入，减少系统调用次数。
    """
    t0 = time.perf_counter()
    with p.open("wb") as f:
        f.write(b"x" * n)
    return (time.perf_counter() - t0) * 1000


if __name__ == "__main__":
    p1 = Path("syscall_small.bin")
    p2 = Path("syscall_big.bin")
    t_small = many_small_writes(p1, n=5000)
    t_big = one_big_write(p2, n=5000)
    print(f"大量小写入耗时 ~ {t_small:.1f} ms")
    print(f"一次大写入耗时 ~ {t_big:.1f} ms")
    try:
        p1.unlink(); p2.unlink()
    except FileNotFoundError:
        pass
    print("观察：合并写入往往更快；真实系统中还受页缓存/磁盘/文件系统实现影响。")
