"""
文件名: 13_latency_loss_retry_queue_sim.py
主题: 网络延迟/丢包/重试的概念模拟 + 请求队列积压（端到端视角）

本文件用离散时间模拟“端到端”链路的一个常见正反馈：
下游能力不足或网络不可靠 -> 队列增长 -> 排队时间增加 -> timeout 增多 -> retry 增多 -> 队列更大。

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass
class SimCfg:
    ticks: int
    base_incoming: int          # 每 tick 新请求数
    worker_capacity: int        # 每 tick 能处理的请求数（下游能力）
    loss_rate: float            # 丢包/失败概率（导致重试）
    base_latency_ticks: int     # 基础处理延迟（抽象为 tick）
    timeout_ticks: int          # 超时阈值（超过则认为失败并可能重试）
    retries: int                # 最大重试次数
    backoff_ticks: int          # 每次重试的退避（简化）


@dataclass
class Req:
    created_at: int
    attempts_left: int
    next_eligible: int


def simulate(cfg: SimCfg) -> dict[str, int]:
    random.seed(4)
    queue: list[Req] = []

    ok = 0
    failed = 0
    timed_out = 0
    retried = 0
    max_queue = 0

    # 用“处理中列表”模拟处理延迟
    in_process: list[tuple[int, Req]] = []  # (finish_tick, req)
    # 概念：Service Time vs Queueing Time（处理时间与排队时间）
    # 定义：处理时间是请求真正被 worker 执行的时间；排队时间是请求等待被执行的时间，两者共同决定端到端延迟。
    # 作用：in_process 表示“已经开始处理但尚未完成”的请求集合；queue 表示“等待处理或等待重试窗口”的请求集合。
    # 关联：当 worker_capacity < base_incoming 时，queue 会持续增长，排队时间成为尾延迟的主要来源。
    # 数据流：新请求进入 queue -> 满足 next_eligible 后被弹出 -> 进入 in_process 并设置 finish_tick -> 到期后从 in_process 完成并计入 ok/failed 或触发重试。

    for t in range(cfg.ticks):
        # 1) 新请求进入
        for _ in range(cfg.base_incoming):
            queue.append(Req(created_at=t, attempts_left=cfg.retries, next_eligible=t))
            # 概念：Arrival Rate（到达率）与系统稳定性
            # 定义：到达率是单位时间进入系统的请求数；当到达率超过处理能力，系统进入过载区，队列会持续增长。
            # 作用：base_incoming 决定每个 tick 进入 queue 的新请求数，作为“上游压力”的抽象。
            # 关联：与限流/反压策略直接相关：只有把到达率压到能力以下，系统才可能恢复稳定。
            # 数据流：每 tick 循环 base_incoming 次 -> 生成 Req(created_at=t) -> 进入 queue 等待调度或超时/重试逻辑。

        # 2) 把到期的处理完成
        still = []
        for finish_tick, req in in_process:
            if t >= finish_tick:
                # 处理完成，判断是否“网络失败/丢包”
                if random.random() < cfg.loss_rate:
                    # 失败：可能触发重试
                    if req.attempts_left > 0:
                        req.attempts_left -= 1
                        req.next_eligible = t + cfg.backoff_ticks
                        queue.append(req)
                        retried += 1
                    else:
                        failed += 1
                else:
                    ok += 1
                # 概念：Loss（丢包/失败）与 Retry Amplification（重试放大）
                # 定义：loss_rate 表示请求在“完成点”被判定失败的概率（可能是网络丢包、超时、连接断开等综合结果）。
                # 作用：失败时把同一个 Req 重新放回 queue，形成 retry；这会把“一个用户请求”放大成“多个下游请求尝试”。
                # 关联：与幂等强绑定：重试意味着请求可能重复执行；同时与 backoff/jitter 绑定：无退避会把失败同步放大成风暴。
                # 数据流：finish_tick 到达 -> 抽样判断是否失败 -> 若失败且 attempts_left>0 则 attempts_left-- 且设置 next_eligible -> 回到 queue 等待下一次尝试。
            else:
                still.append((finish_tick, req))
        in_process = still

        # 3) 从队列取请求进入处理（受限于 worker_capacity）
        started = 0
        i = 0
        while i < len(queue) and started < cfg.worker_capacity:
            req = queue[i]
            if req.next_eligible > t:
                i += 1
                continue
            # 从队列移除（O(n) 简化；真实系统会用更合适的数据结构）
            queue.pop(i)

            # 超时判定：排队太久会超时（模拟“用户等待超时/上游取消”）
            if t - req.created_at > cfg.timeout_ticks:
                timed_out += 1
                if req.attempts_left > 0:
                    req.attempts_left -= 1
                    req.next_eligible = t + cfg.backoff_ticks
                    queue.append(req)
                    retried += 1
                else:
                    failed += 1
                continue
            # 概念：End-to-End Timeout（端到端超时预算）
            # 定义：端到端超时是从请求进入系统开始计时的最大等待预算，包含排队时间与处理时间；超时只是“调用方不再等了”的信号。
            # 作用：这里用 (t - created_at) 模拟用户等待时间；超过 timeout_ticks 就认为本次尝试超时，并按重试策略决定是否再试。
            # 关联：在过载时，排队时间上升会让大量请求触发 timeout，从而触发更多 retry，进一步增加到达率并加剧过载。
            # 数据流：从 queue 取出 req -> 计算等待时间 t-created_at -> 超过阈值则计 timed_out 并可能将 req 以 next_eligible=t+backoff 的形式重新入队。

            finish_tick = t + cfg.base_latency_ticks
            in_process.append((finish_tick, req))
            started += 1

        if len(queue) > max_queue:
            max_queue = len(queue)

    # 把未完成的算失败（模拟关机/超时）
    failed += len(queue) + len(in_process)

    return {
        "ok": ok,
        "failed": failed,
        "timed_out": timed_out,
        "retried": retried,
        "max_queue": max_queue,
    }


def demo_overload_and_retry_storm() -> None:
    print("\n=== 队列积压 + 重试放大（概念模拟） ===")

    # 情况 A：能力 >= 流量，基本稳定
    cfg_a = SimCfg(
        ticks=200,
        base_incoming=5,
        worker_capacity=6,
        loss_rate=0.01,
        base_latency_ticks=2,
        timeout_ticks=20,
        retries=2,
        backoff_ticks=2,
    )
    rep_a = simulate(cfg_a)
    print("情况A(稳定):", rep_a)

    # 情况 B：能力略小于流量，开始积压；重试会进一步放大
    cfg_b = SimCfg(
        ticks=200,
        base_incoming=6,
        worker_capacity=5,
        loss_rate=0.03,
        base_latency_ticks=2,
        timeout_ticks=20,
        retries=2,
        backoff_ticks=2,
    )
    rep_b = simulate(cfg_b)
    print("情况B(过载):", rep_b)

    # 情况 C：更激进的重试（无退避）会更糟
    cfg_c = SimCfg(
        ticks=200,
        base_incoming=6,
        worker_capacity=5,
        loss_rate=0.03,
        base_latency_ticks=2,
        timeout_ticks=20,
        retries=4,
        backoff_ticks=0,
    )
    rep_c = simulate(cfg_c)
    print("情况C(重试风暴):", rep_c)

    print("解释：")
    print("- 过载时，排队时间增长会触发更多超时，进而触发更多重试，形成正反馈。")
    print("- 退避(backoff)与抖动(jitter)是为了打破同步重试；更根本的是限流/反压与隔离。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 超时只是客户端问题：超时是全链路信号，往往代表队列积压或网络抖动。")
    print("2) 重试能提高成功率就无限重试：成功率可能上升，但系统更可能整体崩溃。")
    print("3) 不做反压：没有反压的系统在过载时只会无限堆积，直到 OOM/崩溃。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 网络不可靠 + 队列积压是分布式系统的常态，超时/重试/幂等/反压必须成体系。")
    print("- 观测与治理优先级：先控流（限流/隔离/反压），再谈优化（连接复用/批处理/缓存）。")
    print("- 面试常问：重试风暴怎么产生？怎么避免？为什么队列长度是危险信号？")


def main() -> None:
    demo_overload_and_retry_storm()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
