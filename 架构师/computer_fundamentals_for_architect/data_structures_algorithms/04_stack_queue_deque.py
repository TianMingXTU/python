"""
文件名: 04_stack_queue_deque.py
主题: 栈 / 队列 / 双端队列（与调用栈、任务队列、消息队列的关系）

本文件用最少代码把三种基础抽象落到工程直觉：
- stack（LIFO）：控制流与 DFS 的核心结构（调用栈就是栈）
- queue（FIFO）：异步化与解耦的核心结构（队列积压是过载信号）
- deque（双端队列）：滑动窗口/LRU/调度中最常用的“能两头操作”的结构

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass


def demo_stack() -> None:
    print("\n=== 栈（LIFO）示例 ===")
    stack: list[int] = []
    stack.append(1)
    stack.append(2)
    stack.append(3)
    # 概念：LIFO Stack（后进先出栈）
    # 定义：栈是一种只允许在一端 push/pop 的线性结构，最后进入的元素最先被取出（LIFO）。
    # 作用：这里用 list.append 作为 push，用 list.pop 作为 pop，演示栈的基本行为。
    # 关联：与函数调用栈一致：每次函数调用把栈帧压栈，返回时出栈；递归过深会导致栈空间耗尽（stack overflow）。
    # 数据流：append(1/2/3) 把元素压入列表尾部 -> while 循环 pop() 从尾部弹出 -> 观察输出顺序 3,2,1。
    print("入栈 1,2,3 ->", stack)

    while stack:
        v = stack.pop()
        print("出栈 ->", v, "剩余:", stack)

    print("架构联想：函数调用栈就是栈；递归过深会导致栈溢出。")


def demo_queue_with_list_problem() -> None:
    print("\n=== 队列（FIFO）用 list 的常见坑 ===")
    q: list[int] = []
    for i in range(5):
        q.append(i)
    print("入队 0..4 ->", q)

    # list.pop(0) 会导致整体左移 => O(n)，在高吞吐队列里非常致命
    while q:
        v = q.pop(0)
        print("出队 ->", v, "剩余:", q)
    # 概念：Queue Dequeue Cost（出队搬移成本）
    # 定义：FIFO 队列的 dequeue 应该是 O(1)；但 list.pop(0) 需要把后续元素整体左移，时间复杂度是 O(n)。
    # 作用：这里故意用 list 实现队列，展示“看起来能用，但峰值会崩”的性能陷阱。
    # 关联：在系统里这会变成 CPU 飙升与尾延迟恶化，进一步触发超时与重试，导致全链路抖动。
    # 数据流：q=[0..4] -> 每次 pop(0) 返回队头 -> list 内部搬移剩余元素 -> 队列越长，每次搬移越多。

    print("误区：把 list 当队列在小数据量看不出问题，但在峰值会引发 CPU 飙升与尾延迟恶化。")


def demo_deque_as_queue_and_deque() -> None:
    print("\n=== deque 作为队列/双端队列（推荐） ===")
    dq: deque[int] = deque()
    for i in range(5):
        dq.append(i)  # 右侧入队
    print("右入队 0..4 ->", list(dq))

    v = dq.popleft()  # 左侧出队 O(1)
    print("左出队 ->", v, "剩余:", list(dq))
    # 概念：Deque（双端队列）与 O(1) 两端操作
    # 定义：deque 支持在队头/队尾的插入与删除都为均摊 O(1)，适合实现队列与滑动窗口。
    # 作用：这里用 append/popleft 实现 FIFO 队列，避免 list.pop(0) 的 O(n) 搬移。
    # 关联：LRU、滑动窗口限流、超时剔除队列都依赖“两端快速操作”；工程上常选 deque/ring buffer 来保证稳定吞吐。
    # 数据流：append 把元素放到右端 -> popleft 从左端取出 -> appendleft/append 演示双端入队 -> popleft/pop 演示双端出队。

    dq.appendleft(99)  # 左侧入队
    dq.append(100)     # 右侧入队
    print("双端入队（左 99, 右 100）->", list(dq))

    left = dq.popleft()
    right = dq.pop()
    print("双端出队 -> left:", left, ", right:", right, ", 剩余:", list(dq))

    print("架构联想：滑动窗口/超时队列/LRU 列表等，都非常依赖双端操作。")


@dataclass
class Task:
    name: str
    cost_ms: int


def demo_queue_backlog_signal() -> None:
    print("\n=== 队列积压：架构层面的“危险信号”（概念演示） ===")
    # 用一个简化模型模拟：生产速度 > 消费速度 时，队列长度单调上升
    incoming_per_tick = 5
    process_per_tick = 3
    ticks = 10
    backlog = 0

    for t in range(1, ticks + 1):
        backlog += incoming_per_tick
        processed = min(backlog, process_per_tick)
        backlog -= processed
        print(f"tick={t:>2} incoming={incoming_per_tick}, processed={processed}, backlog={backlog}")
        # 概念：Backlog（队列积压）与 Overload（过载）
        # 定义：backlog 是未被处理的请求存量；当到达率 > 处理能力时，backlog 会持续增长，系统进入过载区。
        # 作用：这里用一个最小模型展示“积压不是慢一点，而是进入正反馈区”的起点。
        # 关联：积压会抬升排队时间 -> 触发 timeout/retry -> 放大到达率 -> 积压更大；治理手段是限流、反压、隔离、扩容与降级。
        # 数据流：每 tick backlog+=incoming -> processed=min(backlog,capacity) -> backlog-=processed -> 输出 backlog 观察是否收敛或发散。

    print("解释：队列积压持续增长意味着系统已经过载，需要限流/扩容/降级/反压。")
    print("真实系统要监控：队列长度、排队时间、处理耗时分布、失败率、重试量。")


def main() -> None:
    demo_stack()
    demo_queue_with_list_problem()
    demo_deque_as_queue_and_deque()
    demo_queue_backlog_signal()


if __name__ == "__main__":
    main()
