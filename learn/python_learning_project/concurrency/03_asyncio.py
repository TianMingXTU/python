"""
文件名: 03_asyncio.py
主题: asyncio（协程）——高并发 IO 的另一种方式

学习目标:
1. 理解 async/await 的基本语义：协作式调度
2. 学会用 asyncio.gather 并发运行多个协程
3. 认识协程的适用边界：它不是让 CPU 计算更快

核心概念:
- 协程是“协作式”：需要 await 才会让出控制权
- 事件循环（event loop）调度协程执行
- 对 IO 密集型任务非常有效（高并发连接）

使用场景:
- 高并发网络请求、WebSocket、异步数据库（需配套异步库）
"""

from __future__ import annotations

import asyncio
import time


async def fake_io(task_id: int, delay: float) -> str:
    await asyncio.sleep(delay)
    # [概念] await（让出控制权）
    # 定义：在协程中使用 await 可挂起当前协程，把控制权交回事件循环，等待可等待对象（如 asyncio.sleep/socket）完成。
    # 在此处作用：sleep 期间事件循环可调度其他协程运行，实现高并发 IO。
    # 数据流：fake_io 被调度 -> 遇到 await sleep 挂起 -> 事件循环切到其他任务 -> 定时器到期后恢复此协程 -> 返回字符串。
    return f"task {task_id} done after {delay}s"


async def main_async() -> None:
    start = time.perf_counter()
    results = await asyncio.gather(
        # [概念] asyncio.gather（并发收集多个协程）
        # 定义：并发调度多个 awaitable，等待全部完成并按顺序返回结果列表；任何一个失败会使 gather 抛异常（除非 return_exceptions=True）。
        # 在此处作用：并发执行三个 fake_io，总耗时接近单个最大 delay。
        fake_io(1, 0.2),
        fake_io(2, 0.2),
        fake_io(3, 0.2),
    )
    elapsed = time.perf_counter() - start
    print("results =", results)
    print(f"elapsed={elapsed:.3f}s（协程并发 IO 通常接近最长单个任务耗时）")


def common_mistakes() -> None:
    print("\n=== 常见坑提醒 ===")
    # 1) 在协程里写阻塞代码（time.sleep/阻塞 IO）：会卡住事件循环
    # 2) 忘记 await：协程不会执行，只会返回 coroutine 对象
    # 3) 以为 asyncio 会让 CPU 计算更快：不会，它主要解决 IO 并发


def main() -> None:
    asyncio.run(main_async())
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- asyncio 用协程提升 IO 并发能力。\n"
        "- 协程需要 await 才会让出控制权；阻塞调用会卡住整个事件循环。\n"
    )


if __name__ == "__main__":
    main()
