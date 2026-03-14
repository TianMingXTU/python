"""
文件名: 05_hash_table_set.py
主题: 哈希表 / 集合（平均 O(1) 的真实含义、冲突、扩容、工程误区）

本文件用两个小实验解释“平均 O(1)”的边界条件：
- 冲突（collision）会让哈希表退化，最坏接近 O(n)
- 扩容（rehash）会带来偶发抖动，体现在 P99/P999

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import time
from dataclasses import dataclass


@dataclass(frozen=True)
class BadHashKey:
    # 故意让所有 key 的 hash 一样，制造极端冲突
    k: int

    def __hash__(self) -> int:  # noqa: D401
        return 42
        # 概念：Hash Collision（哈希冲突）
        # 定义：哈希冲突是不同 key 被映射到同一个 hash 值（或同一个 bucket），导致桶内需要进一步比较以区分元素。
        # 作用：这里强制所有 key 的 __hash__ 恒定为 42，用于制造“极端冲突”，让 dict 的性能退化现象更明显。
        # 关联：真实系统要防御哈希碰撞攻击（DoS）：外部输入可被构造为同桶；许多语言会引入随机化/树化桶等策略缓解。
        # 数据流：dict 插入/查找 key -> 调用 key.__hash__ 得到 42 -> 落到同一个 bucket -> 触发桶内多次相等比较 -> 操作变慢。


def demo_dict_set_basics() -> None:
    print("\n=== dict / set 基础示例 ===")
    counts: dict[str, int] = {}
    for w in ["a", "b", "a", "c", "b", "a"]:
        counts[w] = counts.get(w, 0) + 1
        # 概念：Hash Table Update（哈希表更新）与默认值
        # 定义：哈希表更新是“用 key 定位桶 -> 找到条目 -> 读/改/写值”；counts.get(k,0) 是常见的缺省值模式。
        # 作用：这里把字符串作为 key，实现计数聚合（典型的 map-reduce 局部聚合形态）。
        # 关联：在分布式系统里，计数/聚合常用于指标、日志统计、去重；但需要关注内存占用与 key 基数（cardinality）。
        # 数据流：遍历 w -> dict 根据 hash(w) 定位 -> 读取旧值或 0 -> +1 -> 写回 dict。
    print("计数表:", counts)

    uniq = set(["id1", "id2", "id1"])
    print("去重集合:", uniq)

    print("架构联想：去重、计数、索引、缓存命中表、分片路由表，几乎都离不开哈希表/集合。")


def demo_collision_degradation() -> None:
    print("\n=== 冲突退化演示：平均 O(1) 不是无条件成立 ===")
    n = 200_000

    # 1) 正常 key（hash 分布较好）
    normal_keys = list(range(n))
    normal_map: dict[int, int] = {}
    start = time.perf_counter()
    for x in normal_keys:
        normal_map[x] = x
    t_build_normal = time.perf_counter() - start

    start = time.perf_counter()
    s = 0
    for x in normal_keys:
        s += normal_map[x]
    t_read_normal = time.perf_counter() - start

    # 2) 坏哈希 key（所有元素冲突）
    bad_keys = [BadHashKey(i) for i in range(n)]
    bad_map: dict[BadHashKey, int] = {}
    start = time.perf_counter()
    for x in bad_keys:
        bad_map[x] = x.k
    t_build_bad = time.perf_counter() - start

    start = time.perf_counter()
    s2 = 0
    for x in bad_keys:
        s2 += bad_map[x]
    # 概念：Average-case vs Worst-case（平均复杂度与最坏复杂度）
    # 定义：平均 O(1) 依赖“哈希分布均匀 + 装载因子受控”；当大量冲突发生时，桶内查找可能退化到线性扫描，接近 O(n)。
    # 作用：这里对比 normal_keys 与 bad_keys 的 build/read 耗时，直观看到冲突对吞吐与尾延迟的影响。
    # 关联：系统里 hash 用于路由/分片/缓存索引，一旦分布不均或被攻击，会造成热点与级联超时；治理手段包括更好的 hash、分片、限流与隔离。
    # 数据流：构造 keys -> 循环插入 dict（hash 定位桶）-> 循环读取 dict（hash+比较）-> 统计耗时并输出对比。
    t_read_bad = time.perf_counter() - start

    print(f"正常 hash：build={t_build_normal:.6f}s, read={t_read_normal:.6f}s, checksum={s}")
    print(f"坏 hash：  build={t_build_bad:.6f}s, read={t_read_bad:.6f}s, checksum={s2}")
    print("解释：冲突越多，桶内查找越慢，最坏可以接近 O(n)。真实系统里这会放大尾延迟。")

    # 架构师应对策略（原则性说明）：
    # - 选择稳定且分布良好的哈希（或使用成熟实现）
    # - 控制装载因子（扩容/分片）
    # - 对外部输入做防御（避免哈希碰撞攻击导致 DoS）


def demo_expansion_jitter_intuition() -> None:
    print("\n=== 扩容抖动直觉：偶发的大成本 ===")
    # Python dict 的扩容细节不暴露，但我们可以观察到“偶发变慢”的现象
    # 这里用粗糙实验：不断插入，记录每一段插入耗时，观察波动
    m: dict[int, int] = {}
    batch = 50_000
    batches = 8
    times: list[float] = []
    for b in range(batches):
        start = time.perf_counter()
        base = b * batch
        for i in range(base, base + batch):
            m[i] = i
        times.append(time.perf_counter() - start)
        # 概念：Rehash / Resize Jitter（扩容抖动）
        # 定义：扩容需要分配更大的 buckets 并把已有元素迁移（rehash），导致某些插入批次显著变慢。
        # 作用：这里把插入切成 batches，观测每一批的耗时波动，从现象上理解“偶发大成本”。
        # 关联：在高并发服务中，这类抖动会体现在 P99/P999，并与 GC、锁竞争叠加；工程上常用预估容量、预热、分段扩容与写路径隔离。
        # 数据流：第 b 批插入 [base,base+batch) -> dict 内部可能触发 resize -> 该批耗时变大 -> times 记录并最终打印。

    for i, t in enumerate(times, 1):
        print(f"batch {i}: insert {batch} items -> {t:.6f}s")

    print("提醒：扩容带来的抖动在高并发系统里会体现在 P99/P999。")
    print("工程上常用手段：预估容量、预热、分段扩容、隔离写路径、削峰填谷。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 把 dict/set 当成永远 O(1)：冲突、扩容、GC、锁竞争会让它出现抖动。")
    print("2) 用哈希表解决一切：当 key 有序/范围小/查询模式固定时，位图/数组/树可能更合适。")
    print("3) 忘了内存成本：哈希结构指针与桶开销很大，内存占用可能远超原始数据。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 哈希表是系统的“基础设施”：缓存索引、路由、去重、聚合都依赖它。")
    print("- 但它不是免费午餐：冲突与扩容抖动会放大尾延迟，必须通过容量与分布控制来治理。")
    print("- 面试常问：哈希冲突怎么处理？装载因子是什么？扩容为什么慢？")


def main() -> None:
    demo_dict_set_basics()
    demo_collision_degradation()
    demo_expansion_jitter_intuition()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
