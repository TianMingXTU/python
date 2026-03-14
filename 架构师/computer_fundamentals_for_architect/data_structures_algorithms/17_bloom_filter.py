"""
文件名: 17_bloom_filter.py
主题: Bloom Filter（概率型数据结构：用少量内存做“可能存在/一定不存在”判定）

Bloom Filter 的语义很关键：
- might_contain=True：可能存在（允许 false positive）
- might_contain=False：一定不存在（不允许 false negative，前提是实现正确且不支持删除）

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import math
import random


class BloomFilter:
    def __init__(self, bits: int, hashes: int) -> None:
        if bits <= 0 or hashes <= 0:
            raise ValueError("bits/hashes 必须为正数")
        self.bits = bits
        self.hashes = hashes
        self._arr = bytearray((bits + 7) // 8)
        # 概念：Bitset（位数组）与内存压缩
        # 定义：bitset 用“位”而不是“对象”表示状态，1 bit 表示一个位置是否被置位；bytearray 是按字节存储的连续内存。
        # 作用：这里用 bits 指定总位数，把它换算成需要的字节数 (bits+7)//8 来分配底层数组。
        # 关联：Bloom 的工程价值来自“极低内存 + 高吞吐”；代价是概率性误报，需要在架构上配合真实存储二次确认。
        # 数据流：初始化参数 bits/hashes -> 分配 bytearray -> 后续 add/might_contain 通过计算 bit 位置读写 _arr。

    def _positions(self, item: str) -> list[int]:
        # 教学简化：用不同盐生成多个 hash
        # 工程实现会更严谨（例如双重哈希减少计算成本）
        # 概念：k Hash Functions（多个哈希）与位置映射
        # 定义：Bloom 用 k 个哈希函数把同一个 item 映射到 k 个 bit 位置；查询时检查这 k 位是否都为 1。
        # 作用：这里用 (item,i) 作为“盐”生成 k 个不同 hash，再对 bits 取模得到位置。
        # 关联：工程实现常用 double hashing 生成多个位置以减少计算成本；需要稳定 hash（跨进程一致）时应选 murmur/crc32 等。
        # 数据流：输入 item -> i 从 0..k-1 -> 计算 hash(item,i) -> 取正并对 bits 取模 -> 输出位置列表。
        out: list[int] = []
        for i in range(self.hashes):
            h = hash((item, i))
            out.append((h & 0x7FFFFFFF) % self.bits)
        return out

    def add(self, item: str) -> None:
        for p in self._positions(item):
            byte_i = p // 8
            bit_i = p % 8
            self._arr[byte_i] |= 1 << bit_i
        # 概念：Insert（置位）= OR Set Bits
        # 定义：插入操作把 item 对应的 k 个 bit 全部置为 1；不会清零，因此标准 Bloom 不支持删除。
        # 作用：这里通过 (byte_i,bit_i) 定位具体 bit，然后用按位或把该 bit 置 1。
        # 关联：删除需要 Counting Bloom（每个位置是计数器而不是 bit）；否则清零会误伤其他元素导致 false negative。
        # 数据流：item -> 计算 positions -> 对每个 p 计算所在字节与位偏移 -> 修改 bytearray 把对应 bit 置 1。

    def might_contain(self, item: str) -> bool:
        # 概念：No False Negative（无漏报）的来源
        # 定义：只要 insert 从不清零，且查询检查的是同一组位置，那么已插入元素的这些位必为 1，因此不会出现 false negative。
        # 作用：这里遇到任何一位为 0 就能立刻断定“一定不存在”，快速返回 False；全部为 1 只能说明“可能存在”。
        # 关联：Bloom 的正确用法是：True -> 去真实存储确认；False -> 直接拒绝/短路，保护下游免受穿透。
        # 数据流：item -> positions -> 逐位读取 _arr -> 任一为 0 立即返回 False -> 全部为 1 返回 True（可能误报）。
        for p in self._positions(item):
            byte_i = p // 8
            bit_i = p % 8
            if (self._arr[byte_i] >> bit_i) & 1 == 0:
                return False
        return True


def estimate_false_positive_rate(m_bits: int, k: int, n: int) -> float:
    # 理论近似：p ~= (1 - e^(-kn/m))^k
    # 概念：False Positive Rate（误报率）与容量规划
    # 定义：误报率近似由 m(位数)、k(哈希数)、n(插入量) 决定；n 增大时误报率上升。
    # 作用：这里给出常用近似公式用于容量估算，帮助在工程中选 bits 与 hashes。
    # 关联：当误报率升高到不可接受时，需要重建/扩容（或使用 scalable bloom）；否则会把大量“其实不存在”的请求放行到下游。
    # 数据流：输入 m_bits,k,n -> 计算 e^(-kn/m) -> 推出 p -> 返回估算误报率。
    return (1 - math.exp(-(k * n) / m_bits)) ** k


def demo_bloom_filter() -> None:
    print("\n=== Bloom Filter 可运行示例：误报但不漏报 ===")
    n_insert = 50_000
    m_bits = 1_000_000
    k = 7
    bf = BloomFilter(bits=m_bits, hashes=k)

    inserted: set[str] = set()
    for i in range(n_insert):
        s = f"user:{i}"
        inserted.add(s)
        bf.add(s)

    # 1) 验证“无漏报”：插入过的一定返回 True（这里极大概率成立）
    misses = 0
    for i in range(0, n_insert, 1000):
        if not bf.might_contain(f"user:{i}"):
            misses += 1
    print("插入元素抽查漏报次数（应为 0）:", misses)

    # 2) 观察误报：没插入的也可能返回 True
    trials = 10_000
    false_pos = 0
    for _ in range(trials):
        x = random.randint(n_insert + 1, n_insert + 10_000_000)
        key = f"user:{x}"
        if key in inserted:
            continue
        if bf.might_contain(key):
            false_pos += 1

    empirical = false_pos / trials
    theoretical = estimate_false_positive_rate(m_bits, k, n_insert)
    print(f"经验误报率: {empirical:.4%} (false_pos={false_pos}/{trials})")
    print(f"理论近似误报率: {theoretical:.4%}")

    print("架构联想：Bloom 只能做前置过滤，返回 True 必须再去真实存储确认。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 把 Bloom 当成精确集合：Bloom 有误报，不能直接做‘存在即正确’的业务判断。")
    print("2) 忘了容量规划：n 增长后误报率会升高，需要重建或扩容（或用可扩展 Bloom）。")
    print("3) 误用删除：标准 Bloom 不支持删除（会误清其它元素的位），需要 Counting Bloom 才能删。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- Bloom 用极低内存把大量‘一定不存在’的请求挡在入口，常用于抗穿透与降 DB 压力。")
    print("- 它的正确使用方式是：Bloom 说‘可能有’ -> 去真实存储确认；Bloom 说‘没有’ -> 直接拒绝。")
    print("- 面试常问：Bloom 为什么不会漏报？误报率怎么算？如何支持删除？")


def main() -> None:
    demo_bloom_filter()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
