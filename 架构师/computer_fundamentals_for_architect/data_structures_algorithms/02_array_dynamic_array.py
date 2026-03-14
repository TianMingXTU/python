"""
文件名: 02_array_dynamic_array.py
主题: 数组 / 动态数组思想（摊还分析、内存局部性、缓存友好）

本文件把数组/动态数组的三件事写成可观察实验：
- 为什么随机访问接近 O(1)，中间插入需要搬移
- 为什么 append 的摊还成本是 O(1)，但扩容会造成偶发抖动
- 为什么内存局部性会显著影响吞吐与尾延迟（常数因子）

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import time
from dataclasses import dataclass


@dataclass
class ResizeEvent:
    old_capacity: int
    new_capacity: int
    copied: int


class DynamicArray:
    # 用 Python list 来模拟“底层数组”，但我们自己维护 capacity 和扩容行为
    def __init__(self, init_capacity: int = 4) -> None:
        if init_capacity <= 0:
            raise ValueError("init_capacity 必须为正数")
        self._capacity = init_capacity
        self._size = 0
        self._data: list[int | None] = [None] * self._capacity
        self.resize_events: list[ResizeEvent] = []
        # 概念：Capacity vs Size（容量与长度）
        # 定义：capacity 是底层数组可容纳的槽位数；size 是已经存入的元素数量，满足 0<=size<=capacity。
        # 作用：用显式的 _capacity/_size 来模拟动态数组的扩容行为，而不是直接依赖 Python list 自动扩容。
        # 关联：与摊还分析相关：扩容不是每次发生，但一旦发生会触发复制；与容量规划相关：扩容瞬间会同时存在新旧数组，带来峰值内存。
        # 数据流：初始化 -> 分配 _data 的 capacity 槽位 -> append 写入 _data[size] 并 size++ -> size==capacity 时触发 _grow 迁移到更大的数组。

    def __len__(self) -> int:
        return self._size

    def capacity(self) -> int:
        return self._capacity

    def __getitem__(self, idx: int) -> int:
        if idx < 0 or idx >= self._size:
            raise IndexError("index out of range")
        v = self._data[idx]
        assert v is not None
        return v

    def append(self, value: int) -> None:
        if self._size == self._capacity:
            self._grow()
        self._data[self._size] = value
        self._size += 1
        # 概念：Amortized O(1) Append（摊还 O(1) 追加）
        # 定义：摊还分析关注一段操作序列的平均成本：虽然某次 append 可能触发 O(n) 复制，但在倍增扩容下总体复制次数是 O(n)。
        # 作用：这里先检查是否满，再写入当前尾部槽位，体现“通常是 O(1)，偶发触发 _grow”的行为。
        # 关联：这类偶发大成本会造成尾延迟抖动；在服务端写路径、批处理缓冲区中，需要考虑把扩容抖动从请求路径移走或提前预热容量。
        # 数据流：append(value) -> 若满则 _grow 创建新数组并复制 -> 在 _data[size] 写 value -> size++ -> 返回。

    def _grow(self) -> None:
        # 典型策略：容量翻倍
        old = self._capacity
        new = old * 2
        new_data: list[int | None] = [None] * new

        # “搬家”成本：需要复制 old 个元素，瞬时占用也增加（新旧同时存在）
        for i in range(self._size):
            new_data[i] = self._data[i]

        self._data = new_data
        self._capacity = new
        self.resize_events.append(ResizeEvent(old_capacity=old, new_capacity=new, copied=self._size))
        # 概念：Resize / Reallocation（扩容/重分配）
        # 定义：扩容是分配更大的连续空间并把旧数据复制过去；对使用者是“容量变大”，对系统是一次可能很重的内存与复制操作。
        # 作用：这里用 for 循环显式复制 size 个元素，并记录 ResizeEvent，便于观察扩容发生的边界与复制成本。
        # 关联：真实系统会受到 allocator、GC、NUMA 等影响；扩容造成的峰值内存与复制开销可能触发抖动、OOM 或 GC 压力。
        # 数据流：旧数组满 -> 计算 new=old*2 -> 分配 new_data -> 复制 [0,size) -> 替换 _data 与 _capacity -> 记录扩容事件供 demo 打印。


def demo_amortized_append() -> None:
    print("\n=== 动态数组扩容与摊还成本（可观察实验） ===")
    arr = DynamicArray(init_capacity=2)
    n = 32
    for i in range(n):
        arr.append(i)
        # 打印容量变化，观察扩容发生在 2,4,8,16... 的边界
        print(f"append({i:>2}) -> size={len(arr):>2}, capacity={arr.capacity():>2}")

    print("\n扩容事件：")
    for e in arr.resize_events:
        print(f"capacity {e.old_capacity} -> {e.new_capacity}, copied={e.copied}")

    # 架构直觉：虽然某一次 append 可能很贵（触发复制），但总体复制次数是几何级数求和
    # 例如从 1 扩到 n，总复制次数 < 2n，所以摊还到每次 append 是 O(1)


def demo_insert_cost() -> None:
    print("\n=== 中间插入的搬移成本（概念演示） ===")
    # 对于数组，中间插入需要搬移后续元素 => O(n)
    data = list(range(10))
    insert_at = 3
    value = 999
    print(f"原数组: {data}")
    print(f"在位置 {insert_at} 插入 {value}")
    data.insert(insert_at, value)
    print(f"插入后: {data}")
    print("解释：插入位置之后的元素需要整体右移，这在大规模数据下会造成明显成本。")


def demo_locality_intuition() -> None:
    print("\n=== 内存局部性直觉（趋势演示，不是严格基准） ===")
    # Python 的 list 仍然是“指针数组”，并非 C 的连续 int 数组；但顺序访问仍更友好
    n = 2_000_00
    data = list(range(n))

    start = time.perf_counter()
    s1 = 0
    for x in data:
        s1 += x
    t_seq = time.perf_counter() - start
    # 概念：Spatial Locality（空间局部性）与 Cache Prefetch（预取）
    # 定义：空间局部性指相邻内存地址被连续访问；CPU cache 与硬件预取会让顺序访问更容易命中，从而吞吐更高。
    # 作用：顺序遍历体现“访问模式友好”，即使复杂度同为 O(n)，常数因子也可能更小。
    # 关联：很多架构优化（批处理、列式存储、紧凑数据结构、ring buffer）本质是在改善局部性，降低尾延迟抖动。
    # 数据流：data 顺序迭代 -> 每次读取下一个元素 -> s1 累加 -> 计时得到 t_seq。

    start = time.perf_counter()
    s2 = 0
    # 伪随机访问（打乱索引），更容易破坏 cache / 预取
    step = 9973
    idx = 0
    for _ in range(n):
        s2 += data[idx]
        idx = (idx + step) % n
    t_rand = time.perf_counter() - start
    # 概念：Poor Locality（差局部性）与 Cache Miss（缓存未命中）
    # 定义：差局部性会导致访问跳跃，cache 命中率下降；cache miss 会让 CPU 等待内存，吞吐显著下降并拉高尾延迟。
    # 作用：这里用固定步长 step 生成“跳跃访问”，模拟随机访问破坏预取的效果。
    # 关联：在分布式系统里表现为“同样的 O(n) 扫描，但访问模式不同导致性能差距巨大”；对数据库、缓存、索引结构尤为关键。
    # 数据流：维护 idx -> 每轮读取 data[idx] -> 按步长更新 idx -> 完成 n 次访问 -> 计时得到 t_rand。

    print(f"顺序遍历: sum={s1}, time={t_seq:.6f}s")
    print(f"“跳跃”访问: sum={s2}, time={t_rand:.6f}s")
    print("提醒：真实系统里，局部性差异会直接影响吞吐与尾延迟，常数因子可能远大于复杂度差异。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 只背 O(1)/O(n) 而忽略局部性：同为 O(n) 的遍历，cache 友好与否差异巨大。")
    print("2) 忘了扩容的瞬时峰值：扩容复制时，新旧数组同时存在，内存峰值接近 2 倍。")
    print("3) 把 append 的平均 O(1) 误当成每次都 O(1)：偶发的扩容会造成抖动与尾延迟。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 动态数组用“偶发的大代价”换取“整体的平滑吞吐”，这是摊还分析在工程中的典型落地。")
    print("- 很多系统组件（缓冲区、批处理、网络收包、日志聚合）都在用同一种思路。")
    print("- 做架构设计时，要考虑峰值内存与尾延迟：扩容带来的抖动会影响超时与重试策略。")


def main() -> None:
    demo_amortized_append()
    demo_insert_cost()
    demo_locality_intuition()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
