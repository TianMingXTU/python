"""
文件名: 01_program_vs_process_vs_thread.py
主题: 程序、进程、线程的区别与关系（共享与隔离）

学习目标:
1. 分清程序/进程/线程的基本概念与资源边界
2. 用实验验证：进程隔离 vs 线程共享
3. 理解上下文切换与工程上的取舍

核心概念详解:
- 程序(Program): 存储在磁盘上的代码与数据的静态集合
- 进程(Process): 正在运行中的程序实例，拥有独立的地址空间与资源
- 线程(Thread): 进程内的执行流，线程共享进程的地址空间与大部分资源
- 上下文切换: 切换 CPU 执行主体需要保存/恢复状态，进程切换通常成本更高

相关概念:
- 共享与隔离: 线程共享内存，容易产生竞态；进程相互隔离，更安全但通信更贵
- GIL 与并行: CPython 存在全局解释器锁，对 CPU 密集型线程带来限制（I/O 密集影响较小）
- 多进程 vs 多线程: 前者更隔离更稳定，后者更轻量更便捷

工程意义:
- CPU 密集场景：多进程往往更合适；I/O 密集：线程/协程更划算
- 隔离与稳定性：服务拆分子进程可防止单点崩溃影响全局

架构关联:
- 高并发服务多采用多进程+事件循环/线程池组合，平衡隔离/吞吐/延迟

注意:
- 本示例为教学模拟：真实调度由 OS 决定
- 在 Windows 上多进程需要 if __name__ == "__main__" 保护
"""

import time
import threading
import multiprocessing as mp

GLOBAL_COUNTER = 0  # 用于线程共享的全局变量演示


def thread_worker(n):
    """
    线程函数：在共享的全局变量上累加，模拟“共享内存”的效果
    """
    global GLOBAL_COUNTER
    for _ in range(n):
        GLOBAL_COUNTER += 1


def process_worker(n, shared_counter):
    """
    进程函数：尝试累加“本进程”中的全局变量（不会影响父进程的全局变量）
    同时在受控的共享变量上累加（通过 Manager/Value 等实现）
    """
    global GLOBAL_COUNTER
    # 在子进程中修改全局变量，不会反映到父进程（地址空间隔离）
    for _ in range(n):
        GLOBAL_COUNTER += 1
        shared_counter.value += 1


def demo_threads():
    """
    实验：两个线程同时对全局变量累加，体现“共享内存”
    注意：此处未加锁，存在竞态风险，但由于 Python 字节码与 GIL 的影响，
    结果未必每次都错误；教学上强调“共享会带来并发问题，需要同步原语”。
    """
    global GLOBAL_COUNTER
    GLOBAL_COUNTER = 0
    n = 100_000
    t1 = threading.Thread(target=thread_worker, args=(n,))
    t2 = threading.Thread(target=thread_worker, args=(n,))
    t0 = time.perf_counter()
    t1.start(); t2.start()
    t1.join(); t2.join()
    dt = (time.perf_counter() - t0) * 1000
    print(f"[线程] 目标增量: {2*n}, 实际 GLOBAL_COUNTER: {GLOBAL_COUNTER}, 耗时约 {dt:.1f} ms")
    print("观察：线程共享同一份全局变量，可能发生竞态，需要加锁保护临界区。")


def demo_processes():
    """
    实验：两个进程同时工作：
    - 修改各自进程中的 GLOBAL_COUNTER（互不影响）
    - 通过 Manager.Value 提供一份“受控共享变量”用于跨进程累加
    """
    global GLOBAL_COUNTER
    GLOBAL_COUNTER = 0
    n = 50_000
    with mp.Manager() as mgr:
        shared_counter = mgr.Value("i", 0)
        p1 = mp.Process(target=process_worker, args=(n, shared_counter))
        p2 = mp.Process(target=process_worker, args=(n, shared_counter))
        t0 = time.perf_counter()
        p1.start(); p2.start()
        p1.join(); p2.join()
        dt = (time.perf_counter() - t0) * 1000
        print(f"[进程] 父进程 GLOBAL_COUNTER: {GLOBAL_COUNTER}（未变，地址空间隔离）")
        print(f"[进程] 受控共享计数器: {shared_counter.value}（期望 {2*n}），耗时约 {dt:.1f} ms")
        print("观察：进程彼此隔离，需借助 IPC（如 Manager/Queue/Pipe/共享内存）实现数据交换。")


def error_example_process_sharing():
    """
    错误示例：误以为进程共享全局变量
    许多初学者将“全局变量在多进程中可见”等同于“线程共享”，这是错误的。
    """
    global GLOBAL_COUNTER
    GLOBAL_COUNTER = 0

    def wrong_worker():
        # 子进程里修改 GLOBAL_COUNTER，不会影响父进程
        for _ in range(10_000):
            # 这里的自增只发生在子进程的地址空间
            # 教学点：进程隔离 -> 全局变量不共享
            globals()["GLOBAL_COUNTER"] += 1

    p = mp.Process(target=wrong_worker)
    p.start(); p.join()
    print("[错误示例] 期望父进程 GLOBAL_COUNTER 增加，但实际为:", GLOBAL_COUNTER)
    print("解释：多进程拥有独立地址空间，不能直接共享内存中的全局变量。")


if __name__ == "__main__":
    print("程序/进程/线程基础实验：")
    demo_threads()
    demo_processes()
    error_example_process_sharing()
    print("\n建议观察：线程实验中 GLOBAL_COUNTER 是否总是等于目标值？思考竞态与同步。")
