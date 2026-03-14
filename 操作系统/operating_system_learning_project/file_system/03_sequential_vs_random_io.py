"""
文件名: 03_sequential_vs_random_io.py
主题: 顺序读写 vs 随机读写的简易对比（概念实验）

学习目标:
1. 构造中等大小文件，比较顺序读取与随机跳读的耗时差异
2. 理解访问模式影响缓存/磁盘寻道（概念），影响吞吐与延迟
"""

import os
import random
import time
from pathlib import Path


def prepare_file(path: Path, size_kb=2048):
    data = os.urandom(1024)  # 1KB 块
    with path.open("wb") as f:
        for _ in range(size_kb):
            f.write(data)


def sequential_read(path: Path, block=4096):
    t0 = time.perf_counter()
    with path.open("rb") as f:
        while f.read(block):
            pass
    return (time.perf_counter() - t0) * 1000


def random_read(path: Path, block=4096, samples=256):
    size = path.stat().st_size
    t0 = time.perf_counter()
    with path.open("rb") as f:
        for _ in range(samples):
            pos = random.randrange(0, max(1, size - block))
            f.seek(pos)
            f.read(block)
    return (time.perf_counter() - t0) * 1000


if __name__ == "__main__":
    p = Path("io_compare.bin")
    prepare_file(p)
    t_seq = sequential_read(p)
    t_rand = random_read(p)
    print(f"顺序读取耗时 ~ {t_seq:.1f} ms")
    print(f"随机读取耗时 ~ {t_rand:.1f} ms")
    try:
        p.unlink()
    except FileNotFoundError:
        pass
    print("注意：真实差异受缓存/硬盘类型/文件系统实现影响，此为概念实验。")
