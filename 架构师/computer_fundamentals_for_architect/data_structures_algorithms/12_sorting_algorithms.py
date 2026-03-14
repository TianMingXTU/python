"""
文件名: 12_sorting_algorithms.py
主题: 排序算法（工程取舍：稳定性、原地、外部排序、尾延迟）

本文件用教学实现展示“排序的工程取舍”：
- quick sort：常数小且原地，但最坏 O(n^2) 可能放大尾延迟（工程上常做随机化/取中）
- merge sort：稳定且适合外部/流式归并，但需要额外空间
- O(n^2) 排序：小数据或近乎有序时可能够用（插入排序常作小数组优化）

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass
class SortStats:
    comparisons: int = 0
    swaps: int = 0


def bubble_sort(a: list[int]) -> SortStats:
    stats = SortStats()
    n = len(a)
    for i in range(n):
        swapped = False
        for j in range(0, n - 1 - i):
            stats.comparisons += 1
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                stats.swaps += 1
                swapped = True
        if not swapped:
            break
    return stats


def insertion_sort(a: list[int]) -> SortStats:
    stats = SortStats()
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0:
            stats.comparisons += 1
            if a[j] <= key:
                break
            a[j + 1] = a[j]
            stats.swaps += 1  # 把“移动”也当作交换成本的粗略替代
            j -= 1
        a[j + 1] = key
    return stats


def selection_sort(a: list[int]) -> SortStats:
    stats = SortStats()
    n = len(a)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            stats.comparisons += 1
            if a[j] < a[min_idx]:
                min_idx = j
        if min_idx != i:
            a[i], a[min_idx] = a[min_idx], a[i]
            stats.swaps += 1
    return stats


def quick_sort(a: list[int]) -> SortStats:
    stats = SortStats()

    def partition(lo: int, hi: int) -> int:
        pivot = a[hi]
        # 概念：Partition（分区）与 Pivot（枢轴）
        # 定义：partition 把数组划分为两部分：<=pivot 的元素放左侧，>pivot 的元素放右侧；pivot 的最终位置 p 满足左<=pivot<=右。
        # 作用：这里选择 a[hi] 作为 pivot，并通过 i/j 双指针原地交换完成分区。
        # 关联：pivot 选择决定最坏情况概率：若总选到极端值（如已排序输入），递归深度接近 n，尾延迟会飙升；工程实现常用随机化/三数取中降低风险。
        # 数据流：输入区间 [lo,hi] -> 读 pivot=a[hi] -> j 扫描把 <=pivot 的元素交换到前部并移动 i -> 最后把 pivot 交换到 i -> 返回 pivot 索引 i。
        i = lo
        for j in range(lo, hi):
            stats.comparisons += 1
            if a[j] <= pivot:
                a[i], a[j] = a[j], a[i]
                stats.swaps += 1
                i += 1
        a[i], a[hi] = a[hi], a[i]
        stats.swaps += 1
        return i

    def sort(lo: int, hi: int) -> None:
        if lo >= hi:
            return
        p = partition(lo, hi)
        sort(lo, p - 1)
        sort(p + 1, hi)

    sort(0, len(a) - 1)
    return stats


def merge_sort(a: list[int]) -> SortStats:
    stats = SortStats()

    def sort(arr: list[int]) -> list[int]:
        if len(arr) <= 1:
            return arr
        mid = len(arr) // 2
        left = sort(arr[:mid])
        right = sort(arr[mid:])
        return merge(left, right)

    def merge(l: list[int], r: list[int]) -> list[int]:
        # 概念：Stable Merge（稳定归并）
        # 定义：归并是把两个已排序序列合成一个有序序列；稳定性指相等元素的相对顺序保持不变。
        # 作用：这里用 l[i] <= r[j] 时优先取左侧，保证相等时先输出左侧元素，从而保持稳定性。
        # 关联：数据库/搜索引擎的段合并、外部排序、LSM compaction 都是归并思想的工程化；它的 IO 友好性来自顺序读写与批量处理。
        # 数据流：输入已排序 l/r -> 双指针比较 -> 选择较小者追加到 out 并移动对应指针 -> 一侧耗尽后把另一侧剩余顺序追加 -> 返回 out。
        out: list[int] = []
        i = j = 0
        while i < len(l) and j < len(r):
            stats.comparisons += 1
            if l[i] <= r[j]:
                out.append(l[i])
                i += 1
            else:
                out.append(r[j])
                j += 1
        out.extend(l[i:])
        out.extend(r[j:])
        return out

    res = sort(a)
    a[:] = res
    return stats


def heap_sort(a: list[int]) -> SortStats:
    stats = SortStats()

    # 为了教学简单，用“手写最大堆”而不是 heapq（heapq 是最小堆）
    def sift_down(i: int, n: int) -> None:
        while True:
            largest = i
            l = 2 * i + 1
            r = 2 * i + 2
            if l < n:
                stats.comparisons += 1
                if a[l] > a[largest]:
                    largest = l
            if r < n:
                stats.comparisons += 1
                if a[r] > a[largest]:
                    largest = r
            if largest == i:
                return
            a[i], a[largest] = a[largest], a[i]
            stats.swaps += 1
            i = largest

    n = len(a)
    # 建堆
    for i in range(n // 2 - 1, -1, -1):
        sift_down(i, n)
    # 依次把堆顶（最大）放到末尾
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]
        stats.swaps += 1
        sift_down(0, end)
    return stats


def run_and_print(name: str, sorter: Callable[[list[int]], SortStats], data: list[int]) -> None:
    arr = data[:]  # 不要原地污染输入，便于对比
    stats = sorter(arr)
    print(f"{name:<12} -> sorted={arr}, comparisons={stats.comparisons}, swaps={stats.swaps}")


def demo_sorts() -> None:
    print("\n=== 多种排序算法对比（可运行示例） ===")
    data = [5, 2, 4, 6, 1, 3]
    print("原始:", data)
    run_and_print("bubble", bubble_sort, data)
    run_and_print("insertion", insertion_sort, data)
    run_and_print("selection", selection_sort, data)
    run_and_print("quick", quick_sort, data)
    run_and_print("merge", merge_sort, data)
    run_and_print("heap", heap_sort, data)

    print("\n工程提醒：生产系统通常直接使用语言/库的排序实现，它们做了大量边界与优化。")
    print("学习排序算法的价值在于理解‘为什么这样快/慢’，以及‘归并/分治’等思想如何迁移到系统。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 只背复杂度不看数据分布：插入排序在近乎有序时非常快。")
    print("2) 忽略稳定性：很多业务排序需要稳定（相等 key 保持原相对顺序）。")
    print("3) 全局排序泛滥：分布式系统里全局排序往往是最昂贵的操作之一。")
    print("4) 忽略最坏情况：快排最坏 O(n^2)，工程上要随机化/三数取中等保护。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 排序思想在系统里无处不在：归并、分治、TopK、索引构建、段合并。")
    print("- 架构设计要关注：排序是否能下推、能否用索引、能否流式归并、能否分桶减少全局排序。")
    print("- 面试常问：快排/归并的差异？稳定性是什么？外部排序怎么做？")


def main() -> None:
    demo_sorts()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
