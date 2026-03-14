"""
文件名: 01_what_is_os.py
主题: 操作系统是什么与为何存在（资源管理者视角）

学习目标:
1. 理解操作系统是“资源管理者”，负责抽象与隔离
2. 理解用户态/内核态与系统调用的基本关系
3. 通过可运行小实验观察 OS 对程序行为的影响

核心概念详解:
- 操作系统职责: 管理 CPU、内存、文件系统、设备与进程/线程，提供抽象与保护
- 用户态与内核态: 程序运行在用户态，需通过系统调用陷入内核态访问受保护资源
- 系统调用: 受控入口，如文件读写、创建进程、时间获取、网络 I/O 等
- 程序执行: 从启动加载代码与数据、建立地址空间、进入主函数、进行 I/O 与计算

相关概念:
- 抽象: 文件、进程、线程、虚拟内存、套接字都是 OS 对硬件与资源的抽象
- 隔离与保护: 地址空间隔离、防止进程彼此破坏；权限与访问控制
- 性能与开销: 抽象带来便利也带来开销，如系统调用与上下文切换成本

工程意义:
- 正确性: 没有 OS 的保护与抽象，程序会难以编写且极易破坏系统
- 可移植性: 针对抽象编程，降低对硬件细节的依赖
- 性能与稳定: 理解系统调用、调度与内存管理，指导性能优化与容量规划

架构关联:
- 服务端程序常被 I/O、调度与内存管理影响延迟与吞吐
- 高并发系统必须选择合适的 I/O 与并发模型，避免扩展性陷阱

注意:
- 本文件为教学模拟：通过 Python 调用标准库触发系统调用，但非内核级实现
- Python 与真实 OS 的差异：解释器与运行时参与了调度与资源管理细节
"""

import os
import time
import platform
from pathlib import Path


def demo_basic_syscalls():
    """
    演示若干“系统调用风格”的操作：
    - 获取进程号（由 OS 分配与跟踪）
    - 读取文件元数据（需要通过内核访问文件系统）
    - 休眠（让出 CPU，触发调度）
    """
    print("=== 基础系统信息 ===")
    print("操作系统平台:", platform.platform())
    print("当前进程 PID:", os.getpid())

    # 创建一个临时文件并查询其元数据（os.stat -> 系统调用进入内核）
    tmp = Path("tmp_os_demo.txt")
    tmp.write_text("hello os\n", encoding="utf-8")
    st = os.stat(tmp)
    print("文件大小(字节):", st.st_size)
    print("最近修改时间:", time.ctime(st.st_mtime))

    # 休眠 0.5 秒：让出 CPU，内核调度其他可运行任务
    print("休眠 0.5 秒，观察调度与时间流逝...")
    t0 = time.perf_counter()
    time.sleep(0.5)
    dt = (time.perf_counter() - t0) * 1000
    print(f"实际睡眠耗时约 {dt:.1f} ms")

    # 清理
    try:
        tmp.unlink()
    except FileNotFoundError:
        pass


def error_example_busy_wait():
    """
    错误示例：忙等（busy wait）
    - 初学者常写死循环忙等，导致不必要的 CPU 占用
    - 正确做法是使用 sleep 或同步原语，让出 CPU
    """
    print("\n=== 错误示例：忙等 ===")
    t0 = time.perf_counter()
    # 通过忙等等待 ~100ms（此处使用较短时间，避免占用过久）
    while (time.perf_counter() - t0) < 0.1:
        # 不做任何有意义的工作，占用 CPU
        pass
    dt = (time.perf_counter() - t0) * 1000
    print(f"忙等耗时约 {dt:.1f} ms（期间持续占用 CPU）")

    print("改进：sleep(0.1) 让出 CPU，减少不必要的抢占")
    t0 = time.perf_counter()
    time.sleep(0.1)
    dt = (time.perf_counter() - t0) * 1000
    print(f"sleep 耗时约 {dt:.1f} ms（期间可调度其他任务）")


def summary_and_interview():
    """
    总结、面试与延伸：
    - 总结：OS 通过抽象与保护统一管理资源，程序通过系统调用安全地访问资源
    - 面试问法：
      * 用户态与内核态的区别？为什么需要系统调用？
      * 为什么说操作系统是资源管理者？举例说明
    - 延伸学习：
      * 阅读一次系统调用的完整路径（用户态 -> 内核陷入 -> 返回）
      * 探索文件系统与 I/O 模型对性能的影响
    """
    pass


if __name__ == "__main__":
    print("本示例通过若干系统调用相关操作，直观理解 OS 的存在与作用。")
    demo_basic_syscalls()
    error_example_busy_wait()
    print("\n请结合输出，思考：为何需要系统调用？为何忙等会浪费 CPU？")
