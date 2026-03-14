"""
文件名: 19_consistent_hashing.py
主题: 一致性哈希（分布式系统的关键路由思想：最小迁移）

一致性哈希的核心收益是扩缩容时的“最小迁移”：避免取模分片在 N 变化时的大规模重映射。
本文件用虚拟节点 + 二分定位实现一个教学版哈希环。

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import bisect
import random
from dataclasses import dataclass


def h32(s: str) -> int:
    # 教学简化：用 Python hash，并取正数；工程实现会用稳定 hash（如 murmur/crc32）
    # 概念：Stable Hash（稳定哈希）与一致性
    # 定义：稳定哈希指同一输入在不同进程/不同机器上得到一致输出；一致性哈希的路由依赖这一点。
    # 作用：这里用 Python hash 做教学简化，但 Python 的 hash 可能跨进程变化，真实系统要换成稳定实现。
    # 关联：不稳定 hash 会导致“同一 key 路由到不同节点”，等价于缓存全失效/数据错分片。
    # 数据流：输入 s -> hash(s) 产生整数 -> 与 0x7FFFFFFF 按位与转为非负 -> 返回 32-bit 范围整数。
    return hash(s) & 0x7FFFFFFF


@dataclass(frozen=True)
class Node:
    name: str


class ConsistentHashRing:
    def __init__(self, replicas: int = 50) -> None:
        if replicas <= 0:
            raise ValueError("replicas 必须为正数")
        self.replicas = replicas
        self._points: list[int] = []
        self._owners: list[Node] = []
        self._nodes: set[str] = set()

    def add_node(self, node: Node) -> None:
        if node.name in self._nodes:
            return
        self._nodes.add(node.name)
        # 概念：Virtual Nodes（虚拟节点）与负载均衡
        # 定义：一个物理节点在环上放多个点（replicas），把“大区间”切成更多小区间，降低负载倾斜概率。
        # 作用：这里为每个 node 生成 replicas 个点 p，并保持 _points 有序；_owners 与 _points 同步记录该点归属的物理节点。
        # 关联：replicas 越大分布越均匀，但内存与维护成本更高；工程里还会引入权重（不同节点不同 replicas）。
        # 数据流：add_node(node) -> 对 i=0..replicas-1 计算 p=h32(name#i) -> 二分找到插入位置 idx -> 插入到 _points 与 _owners -> 形成有序环点集合。
        for i in range(self.replicas):
            p = h32(f"{node.name}#{i}")
            idx = bisect.bisect_left(self._points, p)
            self._points.insert(idx, p)
            self._owners.insert(idx, node)

    def remove_node(self, node: Node) -> None:
        if node.name not in self._nodes:
            return
        self._nodes.remove(node.name)
        new_points: list[int] = []
        new_owners: list[Node] = []
        for p, o in zip(self._points, self._owners):
            if o.name != node.name:
                new_points.append(p)
                new_owners.append(o)
        self._points = new_points
        self._owners = new_owners

    def get_node(self, key: str) -> Node | None:
        if not self._points:
            return None
        p = h32(key)
        # 概念：Clockwise First Node（顺时针第一个节点）与 Wrap-around
        # 定义：把 key 映射到环上位置 p，归属为顺时针方向遇到的第一个节点点位；超过最大点则回绕到 0。
        # 作用：这里用 bisect_right 在有序 _points 中找到第一个 >p 的位置，作为顺时针节点；回绕实现环形。
        # 关联：这是“一致性”的关键：增删一个节点只影响它相邻区间内的 key，其它区间不变，从而迁移比例远小于 100%。
        # 数据流：key -> p=h32(key) -> idx=bisect_right(_points,p) -> 若 idx==len 则回绕 idx=0 -> 返回 _owners[idx] 作为路由节点。
        idx = bisect.bisect_right(self._points, p)
        if idx == len(self._points):
            idx = 0  # 回到环起点
        return self._owners[idx]


def demo_minimal_movement() -> None:
    print("\n=== 一致性哈希：节点增删的最小迁移直觉 ===")
    keys = [f"k{i}" for i in range(10_000)]

    ring = ConsistentHashRing(replicas=100)
    nodes = [Node("n1"), Node("n2"), Node("n3")]
    for n in nodes:
        ring.add_node(n)

    before = {k: ring.get_node(k).name for k in keys}  # type: ignore[union-attr]

    # 增加一个节点
    ring.add_node(Node("n4"))
    after_add = {k: ring.get_node(k).name for k in keys}  # type: ignore[union-attr]

    moved = sum(1 for k in keys if before[k] != after_add[k])
    print(f"加入 n4 后迁移比例: {moved/len(keys):.2%}（应远小于 100%）")

    # 对比：取模分片在 N 变化时会“大规模迁移”
    def mod_shard(key: str, n: int) -> int:
        return h32(key) % n

    before_mod = {k: mod_shard(k, 3) for k in keys}
    after_mod = {k: mod_shard(k, 4) for k in keys}
    moved_mod = sum(1 for k in keys if before_mod[k] != after_mod[k])
    print(f"取模分片 N=3->4 迁移比例: {moved_mod/len(keys):.2%}（通常非常高）")


def demo_load_balance() -> None:
    print("\n=== 虚拟节点：改善负载均衡（可观察示例） ===")
    keys = [f"user:{random.randint(1, 10_000_000)}" for _ in range(50_000)]

    def count_distribution(replicas: int) -> dict[str, int]:
        ring = ConsistentHashRing(replicas=replicas)
        for name in ["n1", "n2", "n3", "n4"]:
            ring.add_node(Node(name))
        counts: dict[str, int] = {name: 0 for name in ["n1", "n2", "n3", "n4"]}
        for k in keys:
            n = ring.get_node(k)
            assert n is not None
            counts[n.name] += 1
        return counts

    for r in [1, 10, 100]:
        c = count_distribution(replicas=r)
        print(f"replicas={r}: {c}")

    print("解释：虚拟节点越多，分布通常越均匀，但维护成本也更高（更多点、更大内存、更多二分）。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 以为一致性哈希天然均匀：不加虚拟节点可能严重倾斜。")
    print("2) 忽略稳定 hash：Python hash 进程间可能变化；生产应使用稳定 hash。")
    print("3) 忘了热点 key：再均匀的分片也扛不住少量 key 的极端热点，需要热点保护与复制。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 一致性哈希的核心收益是‘扩缩容扰动小’：减少迁移成本与缓存击穿。")
    print("- 工程要配套：虚拟节点、健康检查、权重、再均衡、热点隔离。")
    print("- 面试常问：一致性哈希如何减少迁移？为什么要虚拟节点？与取模分片对比？")


def main() -> None:
    demo_minimal_movement()
    demo_load_balance()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
