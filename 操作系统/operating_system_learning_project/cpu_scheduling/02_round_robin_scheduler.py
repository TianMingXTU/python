"""
文件名: 02_round_robin_scheduler.py
主题: 时间片轮转（Round Robin, RR）调度模拟

学习目标:
1. 理解为什么需要时间片与抢占：提升交互式响应
2. 通过 RR 模拟观察不同时间片对等待/周转/响应的影响
3. 与 FCFS 的差异：公平性与车队效应的缓解

核心概念详解:
- 时间片: 每个任务最多运行一个固定时长，时间到则被抢占，切换下一个任务
- 抢占: 通过时钟中断打断当前任务，使调度器有机会切换至其他任务
- 指标: 等待时间、周转时间、首次响应时间（交互体验）

相关概念:
- FCFS 与 RR: FCFS 简单但可能长作业阻塞短作业；RR 更公平，交互响应更好
- 上下文切换: RR 带来更多切换开销，时间片过小会降低吞吐

工程意义:
- 服务端系统更关注响应时间与公平性，常采用时间片思想（或其变体）

注意:
- 教学模拟：忽略真实上下文切换成本，只计算理想指标
"""

from dataclasses import dataclass, field
from collections import deque
from typing import List, Tuple


@dataclass
class Job:
    name: str
    arrive: int
    burst: int
    remaining: int = field(init=False)
    first_response_time: int = field(default=None)  # 首次被调度时刻

    def __post_init__(self):
        self.remaining = self.burst


def rr_schedule(jobs: List[Job], quantum: int) -> Tuple[List[str], float, float, float]:
    """
    时间片轮转：到达即入就绪队列；每次取队首运行不超过 quantum 时间。
    返回：执行序列、平均等待时间、平均周转时间、平均首次响应时间
    """
    time = 0
    ready = deque()
    jobs_sorted = sorted(jobs, key=lambda j: j.arrive)
    idx = 0
    order = []
    completion = {}
    start_time = {}  # 首次启动时间
    last_finish = {j.name: 0 for j in jobs}
    waits = {}
    turns = {}
    first_responses = []

    def enqueue_arrivals(t):
        nonlocal idx
        while idx < len(jobs_sorted) and jobs_sorted[idx].arrive <= t:
            ready.append(jobs_sorted[idx])
            idx += 1

    enqueue_arrivals(time)
    if not ready:
        time = jobs_sorted[0].arrive
        enqueue_arrivals(time)

    while ready or idx < len(jobs_sorted):
        if not ready:
            time = jobs_sorted[idx].arrive
            enqueue_arrivals(time)
            continue
        job = ready.popleft()
        if job.first_response_time is None:
            job.first_response_time = time - job.arrive
            first_responses.append(job.first_response_time)
        run = min(quantum, job.remaining)
        # 运行 run 时间
        order.append(f"{job.name}@{time}+{run}")
        time += run
        job.remaining -= run
        enqueue_arrivals(time)
        if job.remaining > 0:
            ready.append(job)
        else:
            completion[job.name] = time

    # 计算等待与周转
    for j in jobs:
        turn = completion[j.name] - j.arrive
        # 等待 = 周转 - burst
        wait = turn - j.burst
        waits[j.name] = wait
        turns[j.name] = turn
        print(f"{j.name}: 等待={wait}, 周转={turn}, 首次响应={j.first_response_time}")

    avg_wait = sum(waits.values()) / len(waits)
    avg_turn = sum(turns.values()) / len(turns)
    avg_resp = sum(first_responses) / len(first_responses)
    print("\n执行序列(片段@开始时刻+运行时长):")
    print(" -> ".join(order))
    print(f"\nRR(quantum={quantum}) 平均等待={avg_wait:.2f}, 平均周转={avg_turn:.2f}, 平均首次响应={avg_resp:.2f}")
    return order, avg_wait, avg_turn, avg_resp


def error_example_too_small_quantum():
    """
    错误/反例讨论：时间片过小导致切换过于频繁，吞吐下降
    模拟中未体现上下文切换开销，但工程上需避免过小时间片。
    """
    print("\n[讨论] 时间片过小会增加切换与调度开销，实际系统吞吐可能下降。")


if __name__ == "__main__":
    demo_jobs = [
        Job("A", arrive=0, burst=5),
        Job("B", arrive=1, burst=3),
        Job("C", arrive=2, burst=7),
    ]
    print("=== RR 调度模拟（quantum=2）===")
    rr_schedule([Job(j.name, j.arrive, j.burst) for j in demo_jobs], quantum=2)
    print("\n=== RR 调度模拟（quantum=4）===")
    rr_schedule([Job(j.name, j.arrive, j.burst) for j in demo_jobs], quantum=4)
    error_example_too_small_quantum()
