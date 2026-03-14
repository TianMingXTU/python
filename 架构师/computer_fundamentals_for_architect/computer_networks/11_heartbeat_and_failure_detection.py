"""
文件名: 11_heartbeat_and_failure_detection.py
主题: 心跳机制与故障检测（分布式系统中“谁还活着”的基础问题）

本文件用离散时间模拟 heartbeats 与 failure detection 的核心难题：
你只能基于 timeout 推断节点故障，无法绝对确认；阈值过短会误判，过长会收敛慢。

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass


@dataclass
class Node:
    name: str
    alive: bool = True
    last_heartbeat: float = 0.0
    state: str = "UP"  # UP/SUSPECT/DOWN
    # 概念：Membership State（成员状态）UP/SUSPECT/DOWN
    # 定义：成员状态是集群对节点存活的判断结果；SUSPECT 表示“怀疑故障但未确认”，DOWN 表示“判定故障并摘除”。
    # 作用：本模拟用 state 表达“故障检测输出”，用于统计误判（false suspect / false down）。
    # 关联：与负载均衡/服务发现直接相关：UP 才接流量；SUSPECT 可做降权；DOWN 通常从路由表移除。
    # 数据流：心跳到达更新 last_heartbeat -> 监控侧计算 gap -> 超过 timeout_threshold 则 state 由 UP->SUSPECT->DOWN -> 新心跳到达则恢复 UP（简化）。


def simulate(
    heartbeat_interval: float,
    timeout_threshold: float,
    jitter: float,
    fail_at: float,
    total_time: float,
) -> tuple[int, int]:
    random.seed(3)
    node = Node(name="n1", alive=True, last_heartbeat=0.0, state="UP")
    t = 0.0
    next_hb = 0.0
    false_suspect = 0
    false_down = 0

    while t < total_time:
        # 节点在 fail_at 时刻后故障（不再发送心跳）
        if t >= fail_at:
            node.alive = False
            # 概念：Failure Injection（故障注入）
            # 定义：故障注入是在可控条件下人为制造节点不可用，用于观察故障检测的收敛与误判特性。
            # 作用：从 fail_at 开始节点停止发送心跳，模拟进程崩溃/网络隔离/机器宕机等。
            # 关联：与真实演练/混沌工程一致；故障类型不同会影响症状（完全停止 vs 偶发慢/丢包）。
            # 数据流：t 达到 fail_at -> node.alive=False -> 之后不再更新 last_heartbeat -> gap 持续变大 -> 触发 SUSPECT/DOWN。

        # 发送心跳（带抖动）
        if node.alive and t >= next_hb:
            delay = random.random() * jitter
            node.last_heartbeat = t + delay
            next_hb = t + heartbeat_interval
            # 概念：Heartbeat + Jitter（心跳与抖动）
            # 定义：heartbeat_interval 是发送心跳的周期；jitter 是网络/调度造成的到达时间抖动。
            # 作用：delay 用于把心跳到达时间扰动，制造“网络不稳定时的误判可能性”。
            # 关联：短 heartbeat_interval 降低检测时延但增大系统开销；jitter 增大时必须放宽 timeout_threshold 才能减少误判。
            # 数据流：t 到达 next_hb -> 计算 delay -> last_heartbeat=t+delay（表示心跳延迟到达）-> next_hb 前移 -> 监控侧后续用 last_heartbeat 计算 gap。

        # 监控方基于“最后心跳时间”做超时推断
        gap = t - node.last_heartbeat
        if gap > timeout_threshold and node.state != "DOWN":
            # 先 SUSPECT，再 DOWN（简化：第二次超时就判 DOWN）
            if node.state == "UP":
                node.state = "SUSPECT"
                if node.alive:
                    false_suspect += 1
            else:
                node.state = "DOWN"
                if node.alive:
                    false_down += 1
            # 概念：Timeout-based Failure Detection（基于超时的故障检测）
            # 定义：故障检测以 gap=now-last_heartbeat 是否超过 timeout_threshold 为依据；超过阈值只能推断“可能故障”，并不等于确定故障。
            # 作用：这里用两阶段（UP->SUSPECT->DOWN）减少误判：第一次超时先怀疑，连续超时再判定 DOWN。
            # 关联：与应用层 timeout/retry 同源：都是用时间界定不确定性；误判会触发摘除/重连/重试，从而引入抖动与放大效应。
            # 数据流：每个 tick 计算 gap -> gap 超阈值 -> state 迁移 -> 统计误判（node.alive=True 但被标记 SUSPECT/DOWN）-> 输出汇总指标。

        # 如果收到新的心跳，恢复为 UP（简化）
        if node.alive and t <= node.last_heartbeat:
            pass
        if node.alive and gap <= timeout_threshold and node.state != "UP":
            node.state = "UP"

        t += 0.01

    return false_suspect, false_down


def demo_tradeoff() -> None:
    print("\n=== 心跳与超时阈值：误判 vs 收敛（概念模拟） ===")
    hb = 0.05
    total = 1.0
    fail_at = 0.6
    jitter = 0.03

    for timeout in [0.06, 0.10, 0.18]:
        fs, fd = simulate(
            heartbeat_interval=hb,
            timeout_threshold=timeout,
            jitter=jitter,
            fail_at=fail_at,
            total_time=total,
        )
        print(f"heartbeat={hb:.2f}s, timeout={timeout:.2f}s, jitter={jitter:.2f}s -> false_suspect={fs}, false_down={fd}")

    print("解释：")
    print("- timeout 越短，故障检测越快，但误判概率越高（网络抖动被当成故障）。")
    print("- timeout 越长，误判越少，但故障收敛更慢（坏节点继续接流量更久）。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 把超时当成‘真故障’：超时只是推断，可能是网络抖动、GC、负载、队列积压。")
    print("2) 只调低超时：短超时会导致频繁摘除/恢复，系统抖动更大。")
    print("3) 故障检测不配套熔断与退避：误判 + 重试会放大流量，形成风暴。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 分布式系统只能做‘基于时间的推断’，无法做绝对的存活确认。")
    print("- 设计心跳与超时阈值时，要同时考虑：误判成本、收敛速度、以及下游是否能承受抖动。")
    print("- 面试常问：心跳机制怎么设计？如何避免误判？网络抖动与故障如何区分？")


def main() -> None:
    demo_tradeoff()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
