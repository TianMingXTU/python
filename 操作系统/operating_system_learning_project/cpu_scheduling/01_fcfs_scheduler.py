"""
文件名: 01_fcfs_scheduler.py
主题: 简单调度器模拟（FCFS 先来先服务）

学习目标:
1. 理解为何需要调度与“时间片/等待/周转”的基本指标
2. 用 FCFS 模拟任务调度，观察执行顺序与等待时间
3. 建立对交互式/批处理程序关注点的直觉

核心概念详解:
- 调度目的: 在多任务竞争 CPU 时，决定下一个运行的任务，平衡响应时间/吞吐/公平性
- 任务参数: 到达时间(ready)、运行时间(burst/CPU time)
- 指标: 等待时间(开始前等待多久)、周转时间(完成-到达)、响应时间(首次响应-到达)

相关概念:
- FCFS: 按到达先后排队，简单但可能导致“车队效应”
- RR(时间片轮转): 面向交互更友好，响应时间更可控
- 优先级: 突出重要任务，但需要防饥饿（可配合老化/动态优先级）

工程意义:
- 批处理偏吞吐；交互式偏响应时间；服务端需在两者间权衡
- 线程池/队列处理模型常隐含调度策略与背后的取舍

架构关联:
- Web/微服务倾向于时间片+事件驱动；离线任务可采用批量吞吐优先

注意:
- 本文件为教学模拟：不涉及真实上下文切换开销与内核细节
"""

from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class Job:
    name: str
    arrive: int  # 到达时间
    burst: int   # 运行时间


def fcfs_schedule(jobs: List[Job]) -> Tuple[List[str], float, float]:
    """
    FCFS 调度：按到达时间排序，逐个执行
    返回：执行顺序、平均等待时间、平均周转时间
    """
    # 关键点：按 arrive 排序，而不是 burst
    queue = sorted(jobs, key=lambda j: j.arrive)
    t = 0
    order = []
    waits = []
    turns = []
    for j in queue:
        if t < j.arrive:
            t = j.arrive  # CPU 空闲等待任务到达
        wait = t - j.arrive
        t += j.burst
        turn = t - j.arrive
        order.append(j.name)
        waits.append(wait)
        turns.append(turn)
        print(f"运行 {j.name}: 到达={j.arrive}, 运行={j.burst}, 等待={wait}, 周转={turn}, 完成时刻={t}")
    avg_wait = sum(waits) / len(waits)
    avg_turn = sum(turns) / len(turns)
    print(f"\nFCFS 平均等待时间={avg_wait:.2f}, 平均周转时间={avg_turn:.2f}")
    return order, avg_wait, avg_turn


def error_example_sort_by_burst(jobs: List[Job]) -> None:
    """
    错误示例：误把 FCFS 实现成“按运行时间排序”
    初学者常把“先来先服务”理解为“谁短先跑”，实际那是 SJF 的思想。
    """
    print("\n=== 错误示例：按 burst 排序（并非 FCFS）===")
    for j in sorted(jobs, key=lambda j: j.burst):
        print(f"错误执行顺序包含: {j.name} (burst={j.burst})")
    print("解释：FCFS 依据到达时间，而非运行时间。错误实现会改变公平性与等待时间分布。")


if __name__ == "__main__":
    demo_jobs = [
        Job("A", arrive=0, burst=5),
        Job("B", arrive=2, burst=3),
        Job("C", arrive=4, burst=1),
    ]
    print("=== FCFS 调度模拟 ===")
    fcfs_schedule(demo_jobs)
    error_example_sort_by_burst(demo_jobs)
    print("\n思考：FCFS 简单，但可能出现“车队效应”；交互式程序更偏好 RR。")
