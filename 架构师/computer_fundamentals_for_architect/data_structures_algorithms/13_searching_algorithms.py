"""
文件名: 13_searching_algorithms.py
主题: 查找算法（顺序查找、二分查找）与工程前提

本文件用三段最常用的查找代码建立“工程前提”：
- linear_search：无前提但 O(n)
- binary_search：要求有序，关键在边界与循环不变式
- lower_bound：工程里最常用的二分变体（区间/插入点）

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations


def linear_search(arr: list[int], target: int) -> int:
    for i, v in enumerate(arr):
        if v == target:
            return i
    return -1


def binary_search(arr: list[int], target: int) -> int:
    # 循环不变式：
    # - 目标若存在，一定在 [lo, hi] 闭区间内
    # 概念：Loop Invariant（循环不变式）与边界收敛
    # 定义：循环不变式是“每轮循环前都成立的事实”；这里是不变式：若 target 存在，则必在 [lo, hi] 闭区间内。
    # 作用：每次比较 v 与 target 后，安全地丢弃一半区间并更新 lo/hi，保证不丢解且一定收敛（lo 递增或 hi 递减）。
    # 关联：工程里二分最常见 bug 是闭开区间混用与更新方向写反；写对不变式是减少线上边界 bug 的通用方法。
    # 数据流：初始化 lo/hi -> 循环计算 mid -> 读取 arr[mid] -> 分支更新 lo 或 hi -> 命中返回 -> 收敛失败返回 -1。
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        v = arr[mid]
        if v == target:
            return mid
        if v < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def lower_bound(arr: list[int], target: int) -> int:
    # 找到第一个 >= target 的位置（经典二分变体）
    lo, hi = 0, len(arr)  # 注意：hi 是开区间上界
    # 概念：Half-open Interval（半开区间）[lo, hi)
    # 定义：半开区间包含 lo 不包含 hi；用 [lo, hi) 可以让“空区间”自然表示为 lo==hi，边界更统一。
    # 作用：lower_bound 通过维护 [lo, hi) 的不变式，把“插入点”收敛到 lo。
    # 关联：区间二分在路由表、分桶、时间窗口等系统结构里非常常见；统一采用半开区间能显著减少 off-by-one 错误。
    # 数据流：初始化 lo=0, hi=n -> 每轮 mid -> 若 arr[mid]<target 则 lo=mid+1 否则 hi=mid -> 直到 lo==hi 返回插入位置。
    while lo < hi:
        mid = (lo + hi) // 2
        if arr[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo


def demo_basic() -> None:
    print("\n=== 顺序查找 vs 二分查找（可运行示例） ===")
    arr = [1, 3, 4, 6, 8, 10]
    print("数组:", arr)
    print("linear_search 6 ->", linear_search(arr, 6))
    print("binary_search 6 ->", binary_search(arr, 6))
    print("binary_search 7 ->", binary_search(arr, 7))

    print("\n=== lower_bound（工程里非常常用） ===")
    for t in [0, 1, 2, 6, 7, 10, 11]:
        idx = lower_bound(arr, t)
        print(f"lower_bound({t:>2}) -> idx={idx}, 插入后仍有序")

    print("架构联想：分桶/分片/路由表经常需要 lower_bound 找到区间/节点。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒（几乎每个团队都踩过） ===")
    print("1) 忘了前提：二分查找需要有序；排序成本可能比查找本身更大。")
    print("2) 边界写错：lo/hi 的闭开区间混用，导致死循环或漏查。")
    print("3) 溢出问题：在某些语言里 (lo+hi) 可能溢出，需用 lo+(hi-lo)/2。")
    print("4) 只会找等于：工程里更多是 lower_bound/upper_bound/区间查找。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 查找算法的价值在于‘缩小范围’：把不确定性从 n 降到 log n 或常数。")
    print("- 系统里的查找通常是分层的：缓存 -> 索引 -> 存储，任何一层都在做范围缩减。")
    print("- 面试常问：二分查找的边界怎么写？lower_bound 怎么写？为什么容易错？")


def main() -> None:
    demo_basic()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
