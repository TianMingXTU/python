"""
文件名: 04_user_kernel_context_switch_scheduling.py
主题: 用户态与内核态、上下文切换、调度与时间片（概念模拟）

本文件用“时间片轮转”模拟切换成本与响应权衡，并强调用户态/内核态边界。
注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Task:
    name: str
    work_units: int


@dataclass
class SimResult:
    ticks: int
    context_switches: int
    finished: int


def round_robin_sim(tasks: list[Task], time_slice: int, switch_cost: int) -> SimResult:
    # 极简“时间片轮转”模拟：
    # - 每 tick 执行一个 work unit
    # - 每个任务最多连续执行 time_slice 个 unit
    # - 任务切换有 switch_cost 的额外 tick（模拟上下文切换开销）
    # 概念：Time Slice & Context Switch（时间片与上下文切换）
    # 定义：时间片是抢占式调度单位；上下文切换保存/恢复寄存器、切线程/进程，影响缓存/TLB。
    # 作用：通过 switch_cost 把切换的代价显式计入 ticks，观察时间片大小对总成本的影响。
    # 关联：时间片太小 -> 切换频繁；太大 -> 响应慢。工程上根据延迟目标/吞吐目标权衡。
    # 数据流：从队列取任务 -> 执行至 time_slice 或任务完成 -> 若未完成入队尾 -> 有剩余任务则累加一次切换开销。
    queue = [Task(t.name, t.work_units) for t in tasks]
    ticks = 0
    switches = 0
    finished = 0

    while queue:
        cur = queue.pop(0)
        slice_left = time_slice
        while slice_left > 0 and cur.work_units > 0:
            cur.work_units -= 1
            slice_left -= 1
            ticks += 1
        if cur.work_units == 0:
            finished += 1
        else:
            queue.append(cur)

        # 切换到下一个任务（如果还有）
        if queue:
            switches += 1
            ticks += switch_cost

    return SimResult(ticks=ticks, context_switches=switches, finished=finished)


def demo_time_slice_tradeoff() -> None:
    print("\n=== 时间片与上下文切换：吞吐 vs 响应（概念模拟） ===")
    tasks = [Task("A", 200), Task("B", 200), Task("C", 200)]
    switch_cost = 3  # 模拟一次切换的额外成本

    for ts in [1, 2, 5, 20, 100]:
        res = round_robin_sim(tasks, time_slice=ts, switch_cost=switch_cost)
        print(f"time_slice={ts:>3} -> ticks={res.ticks}, switches={res.context_switches}")

    print("解释：时间片越小，切换越频繁，切换成本越高；但交互响应更及时。")
    print("架构联想：线程过多、锁争用导致频繁阻塞/唤醒，会让系统‘忙于切换’而非‘做事’。")


def demo_user_kernel_boundary() -> None:
    print("\n=== 用户态/内核态边界：为什么要分层 ===")
    print("用户态无法直接做：")
    print("- 直接访问硬件寄存器/页表/中断控制")
    print("- 任意读写其它进程内存")
    print("必须通过系统调用让内核代为执行。")
    print("架构联想：安全与隔离来自这种边界；性能代价也来自这种边界（syscall、copy、上下文切换）。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 看到 CPU 高就盲目加线程：线程更多不一定更快，可能导致切换爆炸。")
    print("2) 忽略 sys 占比：用户态 CPU vs 内核态 CPU 的占比变化往往能指向根因。")
    print("3) 只看平均延迟：切换与抖动主要影响 P99/P999。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 用户态/内核态边界提供隔离与安全，但任何跨越都有成本。")
    print("- 调度与切换成本是高并发系统的硬约束：线程池、协程、批处理、本地缓存都是在减少这些成本。")
    print("- 面试常问：上下文切换是什么？为什么贵？时间片越小越好吗？")


def main() -> None:
    demo_user_kernel_boundary()
    demo_time_slice_tradeoff()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
