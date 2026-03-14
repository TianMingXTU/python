"""
文件名: 08_timeout_retry_idempotency.py
主题: 超时与重试（以及幂等）：为什么网络模型会决定架构设计

本文件用可运行的“概念模拟”解释一条常见链路：
timeout 把等待变成可控失败；retry 试图恢复成功率，但会放大流量；idempotency 用 request_id 去重，兜住重试的重复副作用。

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass


@dataclass
class Server:
    # 简化的“下游服务”
    # - fail_rate: 失败概率
    # - slow_rate: 变慢概率（超过客户端超时）
    fail_rate: float
    slow_rate: float
    slow_latency: float
    normal_latency: float
    processed_ids: set[str]
    balance: int = 0
    # 概念：Idempotency Key（幂等键）与去重集合
    # 定义：幂等键是客户端为一次业务意图分配的唯一 request_id；服务端用它识别重复请求并避免重复副作用。
    # 作用：processed_ids 记录已处理过的 request_id；balance 模拟“扣款/加钱”等有副作用的状态变更。
    # 关联：与 retry 必然绑定：只要允许重试，就必须假设“请求可能重复到达”；与 at-least-once 交付语义一致。
    # 数据流：handle_charge(request_id) 首次成功 -> processed_ids.add(request_id) 并修改 balance；后续同 id 再到达 -> 直接返回 OK_DUPLICATE_IGNORED。

    def handle_charge(self, request_id: str, amount: int, idempotent: bool) -> str:
        # 模拟网络/处理延迟
        if random.random() < self.slow_rate:
            time.sleep(self.slow_latency)
        else:
            time.sleep(self.normal_latency)
        # 概念：Latency（延迟）与 Timeout 的触发条件
        # 定义：延迟是一次调用从发起到完成的耗时；当延迟超过客户端 timeout，就会被客户端判为失败（即使服务端可能最终成功）。
        # 作用：这里用 slow_rate/slow_latency 随机制造“偶发慢请求”，用于观察超时与重试的副作用。
        # 关联：真实系统慢请求可能来自 GC、IO 排队、锁竞争、队列积压、网络抖动；它们都会把系统推向重试风暴。
        # 数据流：handle_charge 开始 -> sleep 模拟处理/网络耗时 -> 返回/异常；客户端用 call_with_timeout 测量耗时决定是否超时。

        if random.random() < self.fail_rate:
            raise TimeoutError("downstream failure (simulated)")
        # 概念：Partial Failure（部分失败）
        # 定义：分布式系统中常见“部分失败”：调用方看到失败（超时/断链），但被调用方可能已经执行成功或执行到一半。
        # 作用：这里用 fail_rate 模拟“下游失败”，让 retry 逻辑进入异常分支。
        # 关联：部分失败是幂等与事务语义的根源问题；没有幂等的重试会把部分失败变成重复副作用。
        # 数据流：随机命中 fail_rate -> 抛异常 -> retry 捕获 -> 退避后重试 -> 可能再次执行 handle_charge。

        # 幂等处理：同一个 request_id 只生效一次
        if idempotent and request_id in self.processed_ids:
            return "OK_DUPLICATE_IGNORED"

        self.balance += amount
        self.processed_ids.add(request_id)
        return "OK"


def call_with_timeout(fn, timeout: float):  # noqa: ANN001
    # 教学简化：用“测量耗时”模拟超时（真实网络超时由 socket/库提供）
    start = time.perf_counter()
    result = fn()
    cost = time.perf_counter() - start
    if cost > timeout:
        raise TimeoutError("client timeout")
    return result
    # 概念：Timeout Boundary（超时边界）
    # 定义：超时边界是调用方对一次操作允许等待的最大时间；超过边界就必须返回失败，释放资源并继续执行后续逻辑。
    # 作用：这里用测量 cost 的方式近似模拟“读超时/总超时”的效果：慢请求在调用方视角会变成 TimeoutError。
    # 关联：真实网络库会在 socket 层打断阻塞等待；但语义相同：超时不等于对端未执行，只表示“我不再等了”。
    # 数据流：调用 fn -> 统计耗时 -> 超过 timeout 则抛 TimeoutError -> 上层 retry 决定是否重试或失败返回。


def retry(
    op,  # noqa: ANN001
    retries: int,
    base_backoff: float,
    timeout: float,
) -> tuple[bool, str]:
    last_err = ""
    for i in range(retries + 1):
        try:
            res = call_with_timeout(op, timeout=timeout)
            return True, res
        except Exception as e:  # noqa: BLE001
            last_err = str(e)
            if i == retries:
                break
            # 退避 + 抖动：避免所有客户端同时重试导致同步风暴
            backoff = base_backoff * (2**i)
            jitter = random.random() * backoff * 0.2
            time.sleep(backoff + jitter)
    return False, last_err
    # 概念：Exponential Backoff + Jitter（指数退避与抖动）
    # 定义：指数退避把连续失败的重试间隔按 2^i 增长；抖动在间隔上加入随机扰动，打散同步重试。
    # 作用：当下游变慢/故障时，减少瞬时重试并避免“全体客户端同时重试”的流量尖峰。
    # 关联：与重试风暴直接相关；必须与最大重试次数、总超时预算、以及幂等语义配套。
    # 数据流：第 i 次失败 -> 计算 backoff -> 加 jitter -> sleep -> 下一次调用 op -> 成功则返回，否则继续直到耗尽 retries。


def demo_retry_without_idempotency() -> None:
    print("\n=== 重试但不幂等：可能产生重复副作用 ===")
    random.seed(1)
    server = Server(
        fail_rate=0.0,
        slow_rate=0.4,
        slow_latency=0.06,
        normal_latency=0.005,
        processed_ids=set(),
        balance=0,
    )

    # 客户端超时较短，容易触发超时重试
    timeout = 0.03
    ok = 0
    for i in range(20):
        rid = f"req-{i}"
        success, _ = retry(
            op=lambda rid=rid: server.handle_charge(rid, amount=1, idempotent=False),
            retries=2,
            base_backoff=0.01,
            timeout=timeout,
        )
        if success:
            ok += 1

    print("请求成功数:", ok)
    print("服务端 balance（可能 > 成功数，因为部分超时后又成功重试了）:", server.balance)
    print("解释：客户端超时并不代表服务端没执行；重试会导致重复扣款/重复下单等灾难。")


def demo_retry_with_idempotency_key() -> None:
    print("\n=== 幂等键：让重试可安全重放 ===")
    random.seed(1)
    server = Server(
        fail_rate=0.0,
        slow_rate=0.4,
        slow_latency=0.06,
        normal_latency=0.005,
        processed_ids=set(),
        balance=0,
    )
    timeout = 0.03
    ok = 0
    for i in range(20):
        rid = f"req-{i}"
        success, res = retry(
            op=lambda rid=rid: server.handle_charge(rid, amount=1, idempotent=True),
            retries=2,
            base_backoff=0.01,
            timeout=timeout,
        )
        if success:
            ok += 1
        if res == "OK_DUPLICATE_IGNORED":
            pass

    print("请求成功数:", ok)
    print("服务端 balance（应接近成功数，不会被重复加多次）:", server.balance)
    print("解释：幂等让客户端敢重试；但仍要控制重试次数与退避，否则会造成风暴。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 没有总超时：多次重试叠加，用户等待时间无限变长。")
    print("2) 立刻重试且无抖动：大量客户端同步重试，雪崩放大。")
    print("3) 对非幂等写操作无脑重试：会重复扣款/重复创建资源。")
    print("4) 超时设置不分层：连接超时/读超时/总超时混在一起，难以定位问题。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 超时让失败可控；重试让系统更鲁棒，但也可能成为灾难放大器。")
    print("- 幂等是重试的前提；退避与抖动是避免重试风暴的基本手段。")
    print("- 面试常问：为什么超时后不能直接重试？如何保证幂等？如何设计重试策略？")


def main() -> None:
    demo_retry_without_idempotency()
    demo_retry_with_idempotency_key()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
