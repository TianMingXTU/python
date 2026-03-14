"""
文件名: 06_heap_and_priority_queue.py
主题: 堆 / 优先队列（调度、超时、TopK、延迟队列）

本文件用 heapq 把“堆=优先队列”的工程用途写成可运行示例：
- TopK（流式选择）为何用 O(n log k) 而不是全量排序
- delay queue（延迟队列/定时任务）如何用堆顶驱动“下一次触发”
- priority（优先级）如何引入 fairness/饥饿问题

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import heapq
import time
from dataclasses import dataclass, field


@dataclass(order=True)
class ScheduledTask:
    # order=True 让 dataclass 自动生成比较逻辑，按字段顺序排序
    run_at: float
    name: str = field(compare=False)
    # 概念：Priority Key（优先级键）与比较规则
    # 定义：堆/优先队列需要一个可比较的 key；这里用 run_at 作为 key，run_at 越小越先执行（最小堆）。
    # 作用：order=True 让 ScheduledTask 可直接被 heapq 比较；name 设 compare=False 防止同一 run_at 时按名字比较导致非预期排序。
    # 关联：真实系统常把 key 设计为 (deadline, priority, seq) 等多字段，以同时满足时序、公平与稳定性。
    # 数据流：ScheduledTask 入堆 -> heapq 在维护堆性质时比较 run_at -> 堆顶始终是最早到期任务。


def demo_heap_basics() -> None:
    print("\n=== 最小堆基础示例 ===")
    data = [5, 1, 4, 2, 3]
    heapq.heapify(data)
    print("heapify 后（堆结构的数组表示）:", data)
    # 概念：Heapify（建堆）与堆数组表示
    # 定义：heapify 把一个无序数组原地调整成堆，使得 data[0] 始终是最小元素（对最小堆而言）。
    # 作用：这里把 [5,1,4,2,3] 变成堆结构的数组表示，强调“堆不是排序结果”。
    # 关联：建堆是很多系统算法的起点（TopK、调度）；堆数组依赖父子索引关系（i 的子为 2i+1/2i+2）。
    # 数据流：输入 list -> heapify 调整元素位置 -> 输出仍是 list，但满足堆性质 -> 后续 heappush/heappop 在此基础上维护。

    heapq.heappush(data, 0)
    print("push 0 后:", data)

    while data:
        print("pop ->", heapq.heappop(data), "剩余:", data)

    print("解释：堆不是“完全排序”，它只保证堆顶最小。")


def demo_topk() -> None:
    print("\n=== TopK：流式场景常用 ===")
    # TopK 在监控/日志/推荐/排行榜很常见
    arr = [9, 1, 8, 2, 7, 3, 6, 4, 5]
    k = 3
    topk = heapq.nlargest(k, arr)
    print(f"数组: {arr}")
    print(f"Top{k}: {topk}")

    # 架构视角：当数据量很大时，全量排序 O(n log n) 可能不划算
    # 用大小为 k 的最小堆可以做到 O(n log k)


def demo_delay_queue() -> None:
    print("\n=== 延迟队列：用堆管理定时任务（概念可运行示例） ===")
    now = time.time()
    tasks = [
        ScheduledTask(run_at=now + 0.2, name="task_A"),
        ScheduledTask(run_at=now + 0.1, name="task_B"),
        ScheduledTask(run_at=now + 0.3, name="task_C"),
    ]
    heap: list[ScheduledTask] = []
    for t in tasks:
        heapq.heappush(heap, t)

    # 简化事件循环：一直取堆顶，看是否到期
    while heap:
        t = heap[0]
        now2 = time.time()
        if now2 < t.run_at:
            time.sleep(min(0.05, t.run_at - now2))
            continue
        t = heapq.heappop(heap)
        print(f"run {t.name} at {now2:.3f} (scheduled {t.run_at:.3f})")
        # 概念：Delay Queue（延迟队列）与 Peek-Then-Sleep 循环
        # 定义：延迟队列按“到期时间”排序，只有到期任务才能被消费；实现上通常不断 peek 堆顶并 sleep 到下一次到期。
        # 作用：这里用 heap[0]（peek）观察最早到期任务，未到期则 sleep，到期则 heappop 执行，构成最小事件循环。
        # 关联：真实系统还需处理取消/重调度/持久化/时间漂移；大量任务时还要避免忙等与 sleep 精度误差。
        # 数据流：任务入堆 -> while 循环读取堆顶 t -> 比较 now2 与 t.run_at -> 未到期 sleep -> 到期 pop 并执行输出 -> 重复直到堆空。

    print("架构联想：真实系统还要处理任务取消、重复调度、持久化、时钟漂移等问题。")


def demo_priority_starvation() -> None:
    print("\n=== 常见问题：优先级导致饥饿（概念演示） ===")
    # 如果一直有高优任务到来，低优任务可能长期得不到执行
    # 这里用最小堆模拟 (priority, arrival_seq, task)
    heap: list[tuple[int, int, str]] = []
    seq = 0

    def push(priority: int, name: str) -> None:
        nonlocal seq
        heapq.heappush(heap, (priority, seq, name))
        seq += 1
        # 概念：Tie-breaker（打破平局）与稳定性
        # 定义：当 priority 相同时，需要第二关键字决定出队顺序；seq 作为递增序列可保证 FIFO 稳定性。
        # 作用：这里把 (priority, seq, name) 入堆，保证“同优先级按到达顺序执行”，避免因 name 比较导致不稳定。
        # 关联：调度系统常用多级 key：priority 决定紧急程度，seq/时间戳保证公平；还会引入 aging 防止低优任务长期饥饿。
        # 数据流：push(priority,name) -> 生成元组 (priority,seq,name) -> heappush 维护最小堆 -> seq++ 用于下一次入队。

    # 先放一个低优任务
    push(10, "low_1")
    # 连续到来高优任务
    for i in range(5):
        push(1, f"high_{i}")

    executed: list[str] = []
    while heap:
        _, _, name = heapq.heappop(heap)
        executed.append(name)

    print("执行顺序:", executed)
    print("提醒：真实调度器常用“老化(aging)”或多级队列，避免低优任务饿死。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 堆提供了可预测的 O(log n) 插入/取最值，是调度、超时、TopK 的工程基石。")
    print("- 优先级是双刃剑：能提升关键任务延迟，但也可能引入饥饿与不公平。")
    print("- 面试常问：堆与排序的区别？TopK 为什么用堆？延迟队列怎么实现？")


def main() -> None:
    demo_heap_basics()
    demo_topk()
    demo_delay_queue()
    demo_priority_starvation()
    architect_summary()


if __name__ == "__main__":
    main()
