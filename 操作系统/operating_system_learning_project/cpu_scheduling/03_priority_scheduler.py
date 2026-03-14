"""
文件名: 03_priority_scheduler.py
主题: 优先级调度（非抢占式）的简化模拟

学习目标:
1. 理解优先级调度思想与饥饿问题
2. 用非抢占式优先级调度比较等待/周转指标
3. 讨论工程中的老化(aging)与动态优先级

核心概念详解:
- 优先级: 为任务赋予不同重要性，调度时优先执行高优先级（数值越小越高）
- 非抢占式: 当前运行的任务不会被打断，直到完成
- 饥饿: 低优先级任务可能长期得不到 CPU

注意:
- 教学模拟：忽略上下文切换与系统负载的复杂性
"""

from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class Job:
    name: str
    arrive: int
    burst: int
    priority: int  # 数字越小优先级越高


def priority_non_preemptive(jobs: List[Job]) -> Tuple[List[str], float, float]:
    """
    非抢占式优先级调度：在时刻 t，从“已到达但未完成”的任务中选优先级最高者运行至完成。
    返回：执行顺序、平均等待、平均周转。
    """
    t = 0
    done = set()
    order = []
    waits = []
    turns = []
    n = len(jobs)
    while len(done) < n:
        # 筛选已到达且未完成的任务
        candidates = [j for j in jobs if j.arrive <= t and j.name not in done]
        if not candidates:
            # 跳到下一个到达的时刻
            t = min(j.arrive for j in jobs if j.name not in done)
            continue
        # 选择优先级最高（数值最小），若相同按到达时间/名称稳定排序
        candidates.sort(key=lambda j: (j.priority, j.arrive, j.name))
        j = candidates[0]
        wait = t - j.arrive
        t += j.burst
        turn = t - j.arrive
        order.append(j.name)
        waits.append(wait)
        turns.append(turn)
        done.add(j.name)
        print(f"运行 {j.name}: prio={j.priority}, 等待={wait}, 周转={turn}, 完成时刻={t}")
    avg_wait = sum(waits) / n
    avg_turn = sum(turns) / n
    print(f"\n优先级(非抢占) 平均等待={avg_wait:.2f}, 平均周转={avg_turn:.2f}")
    return order, avg_wait, avg_turn


def discussion_aging():
    print("\n[讨论] 饥饿与老化：长期等待的低优先级任务可随等待时间动态提高优先级，避免饥饿。")


if __name__ == "__main__":
    demo = [
        Job("A", arrive=0, burst=5, priority=2),
        Job("B", arrive=1, burst=2, priority=1),
        Job("C", arrive=2, burst=3, priority=3),
    ]
    print("=== 优先级(非抢占) 调度模拟 ===")
    priority_non_preemptive(demo)
    discussion_aging()
