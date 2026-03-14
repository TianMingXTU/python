"""
文件名: 10_load_balancer_reverse_proxy_sim.py
主题: 反向代理与负载均衡基础（简化模拟：RR/最少连接/健康检查）

本文件用“概念模拟”把几个核心点写成可运行代码：
- 负载均衡算法（Round-Robin / Least-Conn）如何选择 backend
- 健康检查/摘除/恢复如何影响故障收敛
- 长连接语境下“连接均衡”与“请求均衡”为什么可能不一致（用 inflight 作为近似）

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass, field


@dataclass
class Backend:
    name: str
    base_latency_ms: int
    jitter_ms: int
    fail_rate: float
    healthy: bool = True
    inflight: int = 0
    recent_failures: int = 0

    def handle(self, request_id: int) -> bool:
        # 模拟处理时间与失败
        self.inflight += 1
        # 概念：In-flight（在途请求/连接）
        # 定义：in-flight 表示该 backend 当前正在处理的请求数量（或连接占用的近似指标）。
        # 作用：Least-Conn 算法用 inflight 作为“忙碌度”度量，优先把新请求分配给更空闲的实例。
        # 关联：真实系统里需要区分 connection 与 request：长连接上可以有多个请求（HTTP/2 多路复用），因此 inflight 的定义要与协议一致。
        # 数据流：请求被 LB 选择到该 backend -> handle 开始 inflight+1 -> sleep 模拟处理 -> 返回 success/fail -> finally inflight-1 释放占用。
        try:
            latency = (self.base_latency_ms + random.randint(0, self.jitter_ms)) / 1000.0
            time.sleep(latency)
            if not self.healthy:
                return False
            if random.random() < self.fail_rate:
                return False
            return True
        finally:
            self.inflight -= 1


class LoadBalancer:
    def __init__(self, backends: list[Backend]) -> None:
        self.backends = backends
        self._rr_idx = 0

    def _available_backends(self) -> list[Backend]:
        return [b for b in self.backends if b.healthy]

    def pick_round_robin(self) -> Backend | None:
        av = self._available_backends()
        if not av:
            return None
        b = av[self._rr_idx % len(av)]
        self._rr_idx += 1
        return b
        # 概念：Round-Robin (RR)（轮询）
        # 定义：RR 以固定顺序循环选择后端实例，不考虑实例当前负载。
        # 作用：实现简单、开销低，适用于实例同质且请求成本相近的场景。
        # 关联：当请求耗时差异大或实例异构时，RR 容易造成倾斜；需要权重、最少连接或基于延迟的选择策略。
        # 数据流：available backends -> 用 _rr_idx 取模选中 -> _rr_idx 自增 -> 返回给 simulate 作为本次请求的目标实例。

    def pick_least_conn(self) -> Backend | None:
        av = self._available_backends()
        if not av:
            return None
        return min(av, key=lambda x: x.inflight)
        # 概念：Least-Conn（最少连接/最少在途）
        # 定义：选择 inflight 最小的实例，把新流量倾向分配给更空闲的后端。
        # 作用：在请求处理时延差异较大时，通常比 RR 更能降低尾延迟。
        # 关联：需要有“可观测的忙碌度指标”（这里用 inflight）；真实系统可能用连接数、队列长度、EWMA 延迟等。
        # 数据流：available backends -> 读取每个 backend.inflight -> min 选出最小者 -> 返回作为路由结果。

    def health_check(self) -> None:
        # 教学简化：根据 recent_failures 触发摘除
        for b in self.backends:
            if b.recent_failures >= 3:
                b.healthy = False
                # 概念：Health Check（健康检查）与摘除
                # 定义：健康检查用于判断实例是否可提供服务；摘除是把不健康实例从路由集合中移除。
                # 作用：当 recent_failures 连续累积到阈值时，将 b.healthy 置为 False，避免继续把请求发给坏节点。
                # 关联：与熔断(circuit breaker)类似：都是“快速失败+隔离”；区别在于健康检查更偏路由层，熔断更偏调用链/客户端侧。
                # 数据流：每次请求前 health_check 扫描实例 -> 命中阈值则标记 unhealthy -> _available_backends 过滤掉该实例 -> 后续 pick 不再选择它。

    def recover_some(self, p: float = 0.1) -> None:
        # 教学简化：以概率恢复
        for b in self.backends:
            if not b.healthy and random.random() < p:
                b.healthy = True
                b.recent_failures = 0


@dataclass
class SimReport:
    total: int
    ok: int
    failed: int
    dist: dict[str, int] = field(default_factory=dict)


def simulate(algo: str) -> SimReport:
    random.seed(2)
    backends = [
        Backend("b1", base_latency_ms=10, jitter_ms=10, fail_rate=0.02),
        Backend("b2", base_latency_ms=12, jitter_ms=8, fail_rate=0.01),
        Backend("b3", base_latency_ms=20, jitter_ms=25, fail_rate=0.03),
    ]
    lb = LoadBalancer(backends)

    total = 60
    ok = 0
    failed = 0
    dist: dict[str, int] = {b.name: 0 for b in backends}

    # 在中途模拟一个节点突然不健康
    bad_at = 25

    for rid in range(total):
        if rid == bad_at:
            backends[2].healthy = False  # b3 故障
            # 概念：Failure Injection（故障注入）
            # 定义：故障注入是在受控环境中人为制造故障，用于验证系统在异常情况下的收敛与隔离能力。
            # 作用：这里用 rid==bad_at 时把 b3 标记为不健康，观察不同算法与健康检查对 dist/failed 的影响。
            # 关联：与混沌工程(Chaos Engineering)思路一致；真实系统也会通过演练验证摘除、降级与告警链路。
            # 数据流：请求循环到 bad_at -> b3 变为 unhealthy -> _available_backends 过滤 -> 后续请求不再路由到 b3（除非 recover_some 恢复）。

        lb.health_check()
        lb.recover_some(p=0.05)

        if algo == "rr":
            b = lb.pick_round_robin()
        elif algo == "lc":
            b = lb.pick_least_conn()
        else:
            raise ValueError("unknown algo")

        if b is None:
            failed += 1
            continue

        dist[b.name] += 1
        success = b.handle(rid)
        if success:
            ok += 1
            b.recent_failures = max(0, b.recent_failures - 1)
        else:
            failed += 1
            b.recent_failures += 1

    return SimReport(total=total, ok=ok, failed=failed, dist=dist)


def demo_lb_algorithms() -> None:
    print("\n=== 负载均衡算法对比（概念模拟） ===")
    for algo in ["rr", "lc"]:
        rep = simulate(algo)
        name = "Round-Robin" if algo == "rr" else "Least-Conn"
        print(f"{name:<12} -> ok={rep.ok}/{rep.total}, failed={rep.failed}, dist={rep.dist}")

    print("解释：")
    print("- RR 简单，适合实例相近且请求成本相近的场景。")
    print("- 最少连接更适合请求耗时差异大的场景（让忙的实例少接）。")
    print("- 健康检查决定故障收敛速度：摘除慢会把大量流量送到坏节点。")


def reverse_proxy_concepts() -> None:
    print("\n=== 反向代理常见能力（要点） ===")
    print("入口治理：鉴权、限流、WAF、黑白名单、TLS 终止")
    print("转发：路由、重写、连接池、超时传播、重试治理")
    print("稳定性：熔断、隔离、降级、灰度、健康检查")
    print("可观测：访问日志、指标、追踪、采样、关联 ID")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 只做 RR：后端异构（性能不同）时容易倾斜，需要权重/最少连接/一致性。")
    print("2) 健康检查太慢：故障时大量请求仍被转发到坏节点，形成雪崩。")
    print("3) 代理层重试无节制：会放大下游压力，必须与幂等、退避、限流配套。")
    print("4) 忽略长连接黏连：连接建立后请求可能持续落在同一后端，需要考虑热度与扩缩容。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 负载均衡的核心不只是分摊流量，更是故障隔离与快速收敛。")
    print("- 反向代理是系统的‘入口层操作系统’：稳定性治理与可观测多在这里落地。")
    print("- 面试常问：RR/最少连接差异？健康检查怎么做？长连接对 LB 有什么影响？")


def main() -> None:
    demo_lb_algorithms()
    reverse_proxy_concepts()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
