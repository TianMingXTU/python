"""
文件名: 01_complexity_analysis.py
主题: 时间复杂度与空间复杂度（架构师视角）

本文件用可运行的“趋势演示”把复杂度落到工程直觉上：
- 复杂度描述增长趋势（数量级），用于容量规划与选型的第一性约束
- 真实系统还受常数因子、缓存局部性、锁竞争、IO/网络 RTT 等影响

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class Measurement:
    n: int
    seconds: float


def linear_search(arr: list[int], target: int) -> int:
    # 顺序查找：最坏需要看完所有元素 => O(n)
    for i, v in enumerate(arr):
        if v == target:
            return i
    return -1
    # 概念：O(n)（线性时间）与 Worst Case（最坏情况）
    # 定义：O(n) 表示随着输入规模 n 增长，操作次数按线性比例增长；最坏情况是达到上界的输入（如目标在末尾或不存在）。
    # 作用：这里用从头到尾扫描体现“每多一个元素就多一次比较”的线性增长。
    # 关联：在高并发系统里，O(n) 往往不是问题本身，问题是它会被放大：请求量 * n 形成尾延迟与超时。
    # 数据流：arr/target -> enumerate 逐个读取元素 v -> 比较 v==target -> 命中则返回索引，否则走完整个数组返回 -1。


def binary_search(sorted_arr: list[int], target: int) -> int:
    # 二分查找：每次把搜索空间减半 => O(log n)
    lo, hi = 0, len(sorted_arr) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        v = sorted_arr[mid]
        if v == target:
            return mid
        if v < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1
    # 概念：O(log n) 与 Loop Invariant（循环不变式）
    # 定义：二分的循环不变式是“若 target 存在，则一定在 [lo, hi] 闭区间内”；每轮缩小区间保证不丢解。
    # 作用：这里通过比较 v 与 target 来移动 lo/hi，把搜索空间减半，从而把查找次数压到对数级。
    # 关联：工程里二分最易错在边界（闭开区间混用）；写对不变式是避免线上 bug 的通用方法（不仅用于二分）。
    # 数据流：初始化 lo/hi -> 每轮计算 mid 取 v -> 分支更新 lo 或 hi -> 区间逐步收敛 -> 命中返回 mid 或收敛失败返回 -1。


def quadratic_pair_count(arr: list[int]) -> int:
    # 二重循环：典型 O(n^2)，在系统里常见于“嵌套扫描/笛卡尔积”
    # 架构意义：n 稍大就会崩溃式变慢，导致尾延迟飙升，触发超时/重试风暴
    cnt = 0
    for i in range(len(arr)):
        for j in range(len(arr)):
            if arr[i] == arr[j]:
                cnt += 1
    return cnt
    # 概念：O(n^2)（二次复杂度）与 Snowball（雪崩触发）
    # 定义：O(n^2) 表示操作次数与 n 的平方成正比；n 翻倍，成本约变 4 倍。
    # 作用：两层循环把“每个元素与每个元素比较”写成显式代码，用于观察增长趋势的陡峭程度。
    # 关联：系统里常见于“嵌套查询/全量 join/重复扫描”，会把 P99 拉爆并触发 timeout->retry 的正反馈。
    # 数据流：arr -> i/j 双循环枚举所有索引对 -> 比较 arr[i] 与 arr[j] -> 满足条件则 cnt++ -> 返回累计结果。


def measure(func, ns: list[int]) -> list[Measurement]:
    results: list[Measurement] = []
    for n in ns:
        arr = list(range(n))
        target = n - 1  # 故意选最坏/接近最坏的情况，便于看出趋势
        # 概念：Workload Model（工作负载模型）
        # 定义：工作负载模型是“用哪类输入/分布代表线上真实请求”；不同分布会让平均/尾部成本差异巨大。
        # 作用：这里固定 target=n-1，用接近最坏的输入让趋势更明显（更容易看到 O(n) 与 O(log n) 的差距）。
        # 关联：容量规划不能只看平均：真实系统更看 P99/最坏；错误的工作负载模型会导致上线后超时与扩容失效。
        # 数据流：n -> 生成 arr=[0..n-1] -> 选择 target -> 调用 func(arr,target) -> 用 perf_counter 记录耗时并汇总为 Measurement。

        start = time.perf_counter()
        if func is binary_search:
            func(arr, target)
        else:
            func(arr, target)
        end = time.perf_counter()

        results.append(Measurement(n=n, seconds=end - start))
    return results


def print_table(title: str, measurements: list[Measurement]) -> None:
    print(f"\n=== {title} ===")
    print(f"{'n':>10} | {'seconds':>12}")
    print("-" * 26)
    for m in measurements:
        print(f"{m.n:>10} | {m.seconds:>12.6f}")


def demo_growth_trend() -> None:
    # 这里不追求严谨的微基准；我们只想看到数量级趋势
    ns = [10_000, 20_000, 40_000, 80_000, 160_000]
    print_table("O(n) 顺序查找（趋势演示）", measure(linear_search, ns))

    ns2 = [10_000, 100_000, 1_000_000, 5_000_000]
    print_table("O(log n) 二分查找（趋势演示）", measure(binary_search, ns2))


def demo_space_tradeoff() -> None:
    # 空间换时间是系统设计中的常见操作：索引/缓存/预计算/反向索引/位图等
    # 这里用一个“计数表”演示：用额外空间把查询从 O(n) 变成 O(1)
    n = 200_000
    arr = [random.randint(0, 50_000) for _ in range(n)]

    start = time.perf_counter()
    # 直接扫描统计某个值出现次数：O(n)
    target = 12345
    cnt_scan = sum(1 for x in arr if x == target)
    t1 = time.perf_counter() - start

    start = time.perf_counter()
    # 构建计数表：一次性 O(n) + 额外空间 O(U)，查询变 O(1)
    counts: dict[int, int] = {}
    for x in arr:
        counts[x] = counts.get(x, 0) + 1
    cnt_table = counts.get(target, 0)
    t2 = time.perf_counter() - start
    # 概念：Space-Time Tradeoff（空间换时间）与 Index（索引）
    # 定义：空间换时间是用额外内存结构（索引/缓存/预计算）减少重复计算与扫描，从而降低查询复杂度。
    # 作用：counts 把“扫描统计”变成“先建表再 O(1) 查询”，模拟工程里建索引/建缓存的基本套路。
    # 关联：在分布式系统中还要考虑一致性与更新成本：写入变慢、缓存失效、分片与重建都需要方案。
    # 数据流：arr -> for 循环累加到 counts -> counts.get(target) O(1) 返回计数 -> 打印时间与 table_size（近似内存占用规模）。

    print("\n=== 空间换时间（趋势演示） ===")
    print(f"扫描统计: cnt={cnt_scan}, time={t1:.6f}s")
    print(f"构建计数表并查询: cnt={cnt_table}, time={t2:.6f}s, table_size={len(counts)}")

    # 架构视角提醒：
    # - 如果查询次数很多（读多写少），建索引/缓存通常赚
    # - 如果数据频繁变化或内存紧张，空间换时间可能得不偿失
    # - 真正的系统里还要考虑缓存失效、更新代价、分布式一致性等


def common_mistakes() -> None:
    print("\n=== 常见误区提醒（架构师高频踩坑） ===")
    print("1) 把 O(1) 当成“绝对快”：哈希表/缓存的常数因子、冲突、扩容、IO 都会让它变慢。")
    print("2) 只看平均复杂度，不看最坏：最坏会放大尾延迟，触发超时/重试/雪崩。")
    print("3) 用复杂度掩盖工程问题：很多时候真正瓶颈是锁竞争、上下文切换、网络 RTT。")
    print("4) 过早微优化：先用可观测性定位瓶颈，再决定是否需要改变复杂度或数据结构。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 复杂度是容量规划与选型的“第一性约束”：n 增长 10 倍，系统会发生什么？")
    print("- 高并发系统更关注尾延迟：任何潜在的 O(n) 或 O(n^2) 都可能在峰值时触发雪崩。")
    print("- 复杂度不是全部：常数因子、内存局部性、锁竞争、IO 路径、网络 RTT 往往更关键。")


def main() -> None:
    demo_growth_trend()
    demo_space_tradeoff()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
