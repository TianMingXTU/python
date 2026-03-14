"""
文件名: 06_producer_consumer.py
主题: 生产者-消费者模型（线程池/消息队列/反压的核心抽象）

本文件用“有界队列 + 生产者/消费者线程”演示反压如何抑制无限积压。
注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import queue
import threading
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class Job:
    job_id: int
    cost_ms: int


def demo_bounded_queue_backpressure() -> None:
    print("\n=== 有界队列反压：防止无限积压 ===")
    q: queue.Queue[Job] = queue.Queue(maxsize=10)
    stop = threading.Event()
    produced = 0
    consumed = 0

    def producer() -> None:
        nonlocal produced
        job_id = 0
        while not stop.is_set():
            job = Job(job_id=job_id, cost_ms=10)
            try:
                # 队列满时会阻塞：这就是反压的一种形式
                # 概念：Backpressure（反压）
                # 定义：当下游处理不过来时，把压力“顶回”上游，避免排队无限增长。
                # 作用：有界队列在满时阻塞 put，抑制生产速度，保护系统免受 OOM。
                # 关联：与限流/丢弃/降级并列为稳定性手段；线程池/消息队列普遍采用。
                # 数据流：producer 调用 q.put -> 如果队列未满立即入队 -> 若队列满则阻塞/超时抛 queue.Full -> 生产者暂停或降速。
                q.put(job, timeout=0.01)
                produced += 1
                job_id += 1
            except queue.Full:
                # 生产者被反压，无法继续“无限制造”
                pass

    def consumer() -> None:
        nonlocal consumed
        while not stop.is_set() or not q.empty():
            try:
                job = q.get(timeout=0.02)
            except queue.Empty:
                continue
            time.sleep(job.cost_ms / 1000.0)
            consumed += 1
            q.task_done()

    tp = threading.Thread(target=producer)
    tc = threading.Thread(target=consumer)
    tp.start()
    tc.start()

    start = time.perf_counter()
    while time.perf_counter() - start < 0.3:
        time.sleep(0.05)
        print(f"queue_size={q.qsize():>2}, produced={produced}, consumed={consumed}")

    stop.set()
    tp.join()
    tc.join()
    print(f"最终: queue_size={q.qsize()}, produced={produced}, consumed={consumed}")

    print("解释：有界队列把系统压力‘顶回去’，避免积压无限增长导致内存崩溃。")
    print("架构联想：分布式系统里反压可能通过：限流、拒绝服务、滑动窗口、信号量、令牌桶等实现。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 无界队列默认安全：无界队列在过载时会把内存吃光，是典型雪崩触发器。")
    print("2) 只加消费者数量不做限流：上游继续放大流量，最终还是会在别处崩。")
    print("3) 忘了幂等与重试：消费者失败重试会放大流量，需要幂等保证与重试策略。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 生产者-消费者是系统解耦的基础模式：队列是削峰填谷的工具，也是风险源（积压）。")
    print("- 有界队列 + 反压是稳定性关键：宁可慢/拒绝，也不要无限积压。")
    print("- 面试常问：为什么需要有界队列？如何做反压？队列满了怎么办（丢弃/阻塞/降级）？")


def main() -> None:
    demo_bounded_queue_backpressure()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
