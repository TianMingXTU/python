"""
文件名: 09_mmap_zero_copy_signal_syscall.py
主题: mmap/零拷贝概念、文件系统基础、信号与系统调用概念（演示 + 边界说明）

本文件围绕“页缓存/mmap/零拷贝/信号/系统调用”搭建 IO 性能的关键概念链路。
注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import mmap
import os
import signal
import time


def write_demo_file(path: str, size_bytes: int) -> None:
    with open(path, "wb") as f:
        f.write(b"x" * size_bytes)
        f.flush()
        os.fsync(f.fileno())
        # 概念：Page Cache vs fsync（页缓存与落盘）
        # 定义：写入先进入页缓存；fsync 要求把缓存数据刷到介质，保证持久。
        # 作用：制造一个稳定的测试文件，避免延迟由懒刷影响。
        # 关联：数据库/WAL/日志系统必须权衡 fsync 频率与吞吐。
        # 数据流：write -> 用户态缓冲/页缓存 -> flush 刷用户缓冲 -> fsync 请求内核落盘 -> 返回后文件持久化更有保证。


def demo_mmap_vs_read() -> None:
    print("\n=== mmap vs 常规 read（演示） ===")
    base_dir = os.path.dirname(__file__)
    path = os.path.join(base_dir, "._tmp_mmap_demo.bin")
    size_bytes = 2 * 1024 * 1024
    write_demo_file(path, size_bytes)

    # 1) 常规 read：把文件内容读入用户态 bytes（会发生用户态缓冲拷贝）
    start = time.perf_counter()
    with open(path, "rb") as f:
        data = f.read()
    t_read = time.perf_counter() - start

    # 2) mmap：把文件映射到进程地址空间，访问时按页加载（缺页触发内核调页）
    start = time.perf_counter()
    with open(path, "rb") as f:
        mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        # 访问几个位置，模拟随机读
        sample = mm[0] + mm[len(mm) // 2] + mm[-1]
        mm.close()
        # 概念：mmap（内存映射 IO）
        # 定义：把文件的一段映射到进程虚拟地址空间，通过普通内存访问触发按页加载。
        # 作用：减少一次用户态缓冲拷贝，便于随机访问与跨进程共享。
        # 关联：与页表/缺页/TLB 密切相关；不是“绝对更快”，要匹配访问模式。
        # 数据流：mmap 建立映射 -> 读取某字节触发缺页 -> 内核把对应页调入页缓存并映射 -> 返回字节。
    t_mmap = time.perf_counter() - start

    try:
        os.remove(path)
    except OSError:
        pass

    print(f"read:  size={len(data)} bytes, time={t_read:.6f}s")
    print(f"mmap:  sample_sum={sample}, time={t_mmap:.6f}s")
    print("解释：mmap 不是‘更快的 read’，而是不同的访问模型：按页加载、可随机访问、可共享。")
    print("提醒：性能受 OS 页缓存、缺页、访问模式影响极大；要用真实工作负载评估。")


def demo_file_system_basics() -> None:
    print("\n=== 文件系统基础：页缓存与 fsync 的代价直觉 ===")
    base_dir = os.path.dirname(__file__)
    path = os.path.join(base_dir, "._tmp_fsync_demo.txt")
    payload = b"a" * (256 * 1024)

    start = time.perf_counter()
    with open(path, "wb") as f:
        f.write(payload)
        f.flush()
    t_flush = time.perf_counter() - start

    start = time.perf_counter()
    with open(path, "wb") as f:
        f.write(payload)
        f.flush()
        os.fsync(f.fileno())
    t_fsync = time.perf_counter() - start

    try:
        os.remove(path)
    except OSError:
        pass

    print(f"仅 flush（可能仍在页缓存）: {t_flush:.6f}s")
    print(f"flush + fsync（更接近落盘）: {t_fsync:.6f}s")
    print("解释：页缓存让写入看起来很快，但 fsync 会把代价显性化。")
    print("架构联想：日志系统/数据库 WAL 需要权衡：可靠性（fsync）vs 吞吐（批量刷盘）。")


def demo_signal_concept() -> None:
    print("\n=== 信号概念：异步通知（演示） ===")
    # Windows 支持的信号有限，这里用 SIGINT 做最安全的演示
    got = {"sig": None}

    def handler(signum, frame) -> None:  # noqa: ANN001
        got["sig"] = signum

    old = signal.signal(signal.SIGINT, handler)
    try:
        # raise_signal 会在当前进程触发信号处理
        if hasattr(signal, "raise_signal"):
            signal.raise_signal(signal.SIGINT)
        else:
            os.kill(os.getpid(), signal.SIGINT)
        time.sleep(0.01)
        print("收到信号:", got["sig"], "(SIGINT=", signal.SIGINT, ")")
    finally:
        signal.signal(signal.SIGINT, old)

    print("解释：信号是异步事件通知机制，常用于终止/重载配置/子进程回收等。")
    print("边界：Windows 与 Linux 的信号语义不同；生产系统需按平台与运行环境设计。")
    # 概念：Signal Delivery（信号递送）
    # 定义：内核把信号标记给进程/线程，在安全点调用用户注册的处理函数或默认动作。
    # 作用：提供异步控制手段，但编写处理函数要小心可重入与最小副作用。
    # 关联：与系统调用/调度交织；某些信号会中断阻塞系统调用。
    # 数据流：raise_signal -> 内核标记信号 -> 调度到该进程 -> 在合适位置调用 handler -> 恢复原执行流。


def demo_linux_syscalls_concepts() -> None:
    print("\n=== Linux 常见系统调用概念（说明） ===")
    print("文件/IO：open/read/write/close, fsync, mmap, munmap, pread/pwrite")
    print("网络：socket/connect/accept/send/recv, setsockopt")
    print("进程：fork/execve/waitpid, kill")
    print("时间：nanosleep, clock_gettime")
    print("事件：epoll_create/epoll_ctl/epoll_wait（高并发 IO 多路复用）")
    print("零拷贝相关：sendfile/splice（减少数据在用户态/内核态间来回复制）")
    print("提醒：本项目在 Python/Windows 环境里只能做概念与部分机制演示；深入需在 Linux 上观察与实测。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- IO 性能不仅是‘读写快不快’，更是‘拷贝次数/切换次数/缓存命中率’的组合结果。")
    print("- mmap/零拷贝是架构层面的优化思路：把代价从用户态循环搬运转为内核/页缓存路径。")
    print("- 面试常问：mmap 是什么？优缺点？零拷贝是什么意思？fsync 为什么慢？")


def main() -> None:
    demo_mmap_vs_read()
    demo_file_system_basics()
    demo_signal_concept()
    demo_linux_syscalls_concepts()
    architect_summary()


if __name__ == "__main__":
    main()
