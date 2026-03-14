"""
文件名: 06_performance_basics.py
主题: 性能优化基础思路（先测量，再优化）

学习目标:
1. 建立性能优化方法论：测量 -> 定位 -> 改动 -> 回归验证
2. 学会用 timeit 做微基准（micro-benchmark）
3. 认识常见优化手段：算法、减少分配、用内置/库、并发模型选择

核心概念:
- timeit：更可靠的计时（避免一次运行的噪音）
- 性能瓶颈常在 IO/算法/序列化/锁竞争，而不是语法细节

使用场景:
- 处理大数据/批处理脚本、服务性能调优
"""

from __future__ import annotations

import timeit


def concat_plus(n: int) -> str:
    # [概念] string concatenation in loop（循环内字符串拼接）
    # 定义：Python 的 str 是 immutable object（不可变对象）；每次 `s += ...` 都会产生一个新 str，并把旧内容复制过去。
    # 在此处作用：concat_plus 故意用“低效但常见的写法”作为对照组，便于观察性能差异。
    # 关联：
    # - algorithmic complexity：在循环里不断增长字符串会导致重复拷贝，整体开销接近 O(n^2)（取决于实现与增长模式）。
    # - memory allocation：频繁分配新对象会增加 GC 压力与 CPU 开销。
    # 数据流：每次迭代 i -> str(i) -> 创建新字符串对象 new_s = old_s + piece -> s 指向 new_s（old_s 失去引用等待回收）。
    s = ""
    for i in range(n):
        s += str(i)
    return s


def concat_join(n: int) -> str:
    # [概念] list buffer + ''.join（缓冲区拼接）
    # 定义：先把片段收集到 list（可变容器），最后用 ''.join 一次性分配目标字符串并拷贝所有片段。
    # 在此处作用：concat_join 用“收集再合并”的方式避免每轮循环都复制前缀内容，是构建大字符串的推荐写法。
    # 关联：
    # - list append：append 平均摊销 O(1)，适合累加大量片段。
    # - join：在 CPython 中对字符串拼接有专门优化路径，通常显著快于循环 +=。
    # 数据流：循环生成 piece -> parts.append(piece) -> 循环结束 -> ''.join(parts) 一次性生成结果字符串。
    parts = []
    for i in range(n):
        parts.append(str(i))
    return "".join(parts)


def main() -> None:
    n = 2000
    # [概念] timeit（微基准测试工具）
    # 定义：timeit 用多次重复运行来降低偶然噪声（调度/缓存/抖动），更适合比较“同一任务的两种实现”。
    # 在此处作用：用相同 number 次数分别测 concat_plus 与 concat_join，总时长越短说明实现越快（在当前机器/解释器/负载下）。
    # 关联：
    # - profiler：timeit 适合“局部片段”对比；真实系统瓶颈定位更需要 cProfile/py-spy 等 profile 工具与线上指标。
    # - warmup：第一次执行可能触发缓存/导入等开销；timeit 多次运行能弱化这个影响。
    # 数据流：timeit.timeit(callable, number=N) -> 循环调用 callable N 次并计时 -> 返回总秒数 -> 打印对比结果。
    t_plus = timeit.timeit(lambda: concat_plus(n), number=200)
    t_join = timeit.timeit(lambda: concat_join(n), number=200)
    print(f"concat_plus  total={t_plus:.4f}s")
    print(f"concat_join  total={t_join:.4f}s")

    print(
        "\n=== 优化思路总结 ===\n"
        "1) 先确认瓶颈：用 profile/日志/指标，而不是靠感觉。\n"
        "2) 优先算法/数据结构：复杂度的收益最大。\n"
        "3) 用内置与成熟库：例如 sum/join/sorted/numpy，很多都在 C 层优化。\n"
        "4) IO 密集用线程/协程；CPU 密集用多进程或底层库。\n"
        "5) 每次优化都要有回归验证：确保结果正确且真变快。\n"
    )


if __name__ == "__main__":
    main()
