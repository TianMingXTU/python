"""
文件名: 01_program_how_it_runs.py
主题: 程序如何运行（从“源代码 -> 进程 -> 指令执行”的架构师视角）

本文件用可运行示例串联“程序 -> 进程/线程 -> 调用栈/堆 -> 系统调用”的端到端心智模型。
注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import os
import sys
import time
import tracemalloc


def demo_process_identity() -> None:
    print("\n=== 进程身份：PID/PPID ===")
    print("PID :", os.getpid())
    # 概念：Process Identifier（进程标识）
    # 定义：PID 是 OS 为进程分配的唯一标识，参与资源/权限/调度管理。
    # 作用：通过 os.getpid() 观察当前 Python 进程的 PID，便于与系统工具关联（ps/top）。
    # 关联：调试/监控/限流常基于 PID 维度；子进程的 PPID 体现父子关系。
    # 数据流：用户态调用 os.getpid() -> 进入运行时/系统调用层 -> OS 返回当前进程 PID -> 打印到 stdout。
    print("PPID:", os.getppid())
    print("解释：进程是 OS 资源分配与隔离的基本单位。")


def foo(x: int) -> int:
    y = x + 1
    return bar(y)


def bar(x: int) -> int:
    z = x * 2
    return baz(z)


def baz(x: int) -> int:
    return x - 3


def demo_call_stack_intuition() -> None:
    print("\n=== 调用栈直觉：调用链如何被保存 ===")
    # Python 允许访问当前栈帧（仅用于教学观察）
    # 注意：这不是推荐的生产写法，生产更依赖观测系统（profiling/trace）
    res = foo(10)
    print("foo(10) ->", res)

    frame = sys._getframe()  # 当前 frame
    # 概念：Call Stack Frame（调用栈帧）
    # 定义：栈帧保存函数的返回地址、局部变量、参数等运行现场。
    # 作用：通过 sys._getframe() 向上遍历 f_back，直观看到调用链。
    # 关联：深调用链会扩大栈内存与调试难度；递归/协程/异常都会影响栈形态。
    # 数据流：_getframe() 返回当前帧 -> 循环读取 f_code/f_back 打印函数名与源位置 -> 形成从当前到入口的栈轨迹。
    depth = 0
    while frame is not None and depth < 6:
        print(f"frame depth={depth}: function={frame.f_code.co_name}, line={frame.f_lineno}")
        frame = frame.f_back
        depth += 1

    print("解释：每次函数调用都会创建新的栈帧并压栈，返回时出栈。")
    print("架构联想：深递归/深调用链会增加栈内存与调试难度，也会增加尾延迟抖动风险。")


def demo_heap_allocation_intuition() -> None:
    print("\n=== 堆分配直觉：动态对象与内存增长 ===")
    tracemalloc.start()
    # 概念：Heap Allocation（堆分配）与内存追踪
    # 定义：堆用于存放动态分配的对象/缓冲区，生命周期不由调用栈自动管理。
    # 作用：tracemalloc 跟踪 Python 对象分配，帮助观察堆增长与峰值。
    # 关联：GC/缺页/缓存失效与堆增长密切相关；内存峰值常决定尾延迟与稳定性。
    # 数据流：start 追踪 -> 批量分配数据 -> get_traced_memory 读取 current/peak -> stop 停止追踪。

    # 动态分配大量对象（在 Python 里体现为堆上对象增多）
    data: list[bytes] = []
    for _ in range(50_000):
        data.append(os.urandom(64))

    current, peak = tracemalloc.get_traced_memory()
    print(f"tracemalloc current={current/1024:.1f} KiB, peak={peak/1024:.1f} KiB")
    tracemalloc.stop()

    # 架构提醒：
    # - 堆增长会带来 GC/内存碎片/缓存失效/缺页风险
    # - 内存问题往往表现为“延迟抖动”，不是简单的“慢一点”


def demo_syscall_boundary_intuition() -> None:
    print("\n=== 系统调用边界直觉：用户态代码请求内核服务 ===")
    # Python 不直接暴露 syscall，但文件 IO/网络 IO 底层必然进入内核
    # 这里用一个小文件写入模拟“进入内核的 IO 路径”
    path = os.path.join(os.path.dirname(__file__), "._tmp_syscall_demo.txt")

    start = time.perf_counter()
    with open(path, "wb") as f:
        f.write(b"a" * 1024 * 128)
        f.flush()
        os.fsync(f.fileno())  # 强制刷盘，更接近真实 IO 代价（可能比较慢）
        # 概念：Syscall Boundary（系统调用边界）
        # 定义：从用户态进入内核态执行内核服务的调用接口（如 write/fsync）。
        # 作用：fsync 要求把页缓存中的数据刷到介质，体现真实 IO 成本，受设备/队列/调度影响。
        # 关联：应用层延迟上限常由内核路径决定；理解 syscall 有助于定位 CPU-bound vs IO-bound。
        # 数据流：write 缓存到页缓存 -> flush 触发用户态缓冲刷新 -> fsync 通过系统调用请求内核落盘 -> 返回后计时得出耗时。
    cost = time.perf_counter() - start

    try:
        os.remove(path)
    except OSError:
        pass

    print(f"一次文件写入+fsync 耗时（受磁盘/缓存影响很大）: {cost:.6f}s")
    print("解释：应用代码的性能上限经常被 syscalls 与内核路径决定。")
    print("边界提醒：本示例只展示‘会进入内核’，并不解析内核具体路径。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 程序运行可抽象为：进程/线程在用户态执行，遇到 IO/资源管理通过系统调用进入内核。")
    print("- 调用栈影响故障模式（栈溢出）与可观测性；堆影响内存与抖动。")
    print("- 很多性能问题表面在应用，根因在 OS/内核路径：必须建立端到端心智模型。")


def main() -> None:
    demo_process_identity()
    demo_call_stack_intuition()
    demo_heap_allocation_intuition()
    demo_syscall_boundary_intuition()
    architect_summary()


if __name__ == "__main__":
    main()
