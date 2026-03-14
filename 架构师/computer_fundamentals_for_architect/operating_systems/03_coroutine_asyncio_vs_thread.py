"""
文件名: 03_coroutine_asyncio_vs_thread.py
主题: 协程（作为对比）+ asyncio 与线程的差异（调度位置、成本模型）

本文件对比“用户态协程调度”与“内核态线程调度”的成本与适用场景。
注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import asyncio
import threading
import time


async def io_task(task_id: int, delay: float) -> int:
    # 用 sleep 模拟等待 IO：真实 IO 的本质也是“等内核/网卡/磁盘”
    # 概念：Await（协作式让出）
    # 定义：协程通过 await 告诉事件循环“我现在等待 IO，可切走执行其它协程”，属于用户态调度。
    # 作用：大量连接场景下，协程在等待时不消耗线程栈与内核切换成本。
    # 关联：事件循环通常配合 IO 多路复用（select/epoll）；相比线程能更好控制并发度与资源。
    # 数据流：遇到 await asyncio.sleep -> loop 挂起当前任务 -> 定时器到期后任务入就绪队列 -> 被调度恢复执行。
    await asyncio.sleep(delay)
    return task_id


def thread_io_task(task_id: int, delay: float, out: list[int]) -> None:
    time.sleep(delay)
    # 概念：Blocking Sleep（阻塞式睡眠）
    # 定义：线程调用 sleep 会阻塞当前 OS 线程，直到定时器超时唤醒。
    # 作用：每个线程都占用栈与内核调度资源；线程数大时切换/内存显著。
    # 关联：与 await 的协作式不同，这里是 OS 级别的阻塞与唤醒。
    # 数据流：线程进入 sleep -> 内核定时器管理 -> 超时后调度器唤醒线程 -> 继续追加结果。
    out.append(task_id)


def demo_asyncio_many_connections() -> None:
    print("\n=== asyncio：大量并发 IO 等待（可运行示例） ===")
    n = 2000
    delay = 0.01

    async def run() -> None:
        start = time.perf_counter()
        tasks = [asyncio.create_task(io_task(i, delay)) for i in range(n)]
        done = await asyncio.gather(*tasks)
        cost = time.perf_counter() - start
        print(f"asyncio tasks={n}, delay={delay}s -> time={cost:.6f}s, done_sample={done[:5]}")

    asyncio.run(run())

    print("解释：协程的切换主要在用户态，适合大量 IO 等待的并发连接。")


def demo_threads_for_same_work() -> None:
    print("\n=== threads：同样的 IO 等待（对比示意） ===")
    n = 2000
    delay = 0.01
    out: list[int] = []

    start = time.perf_counter()
    threads: list[threading.Thread] = []
    for i in range(n):
        t = threading.Thread(target=thread_io_task, args=(i, delay, out))
        threads.append(t)
        t.start()
    for t in threads:
        t.join()
    cost = time.perf_counter() - start
    print(f"threads={n}, delay={delay}s -> time={cost:.6f}s, out_sample={out[:5]}")

    print("解释：线程数量太大时，调度与内存开销会变重；协程通常更可控。")


def demo_cpu_bound_warning() -> None:
    print("\n=== CPU 密集型警告：协程会卡住事件循环 ===")
    print("概念说明：如果在协程里做长时间 CPU 计算而不 await，事件循环无法调度其它任务。")
    print("工程实践：CPU-bound 任务应放到多进程或线程池执行，并用队列/回调把结果送回。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 协程适合 IO 并发：连接数大、等待多、工作小。线程适合并行与阻塞库兼容，但数量要受控。")
    print("- 高并发系统必须理解调度位置：内核态切换更贵；用户态切换更轻但需要协作式设计。")
    print("- 面试常问：协程与线程差异？协程为什么省资源？协程如何处理 CPU 重任务？")


def main() -> None:
    demo_asyncio_many_connections()
    demo_threads_for_same_work()
    demo_cpu_bound_warning()
    architect_summary()


if __name__ == "__main__":
    main()
