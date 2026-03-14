"""
文件名: 11_union_find.py
主题: 并查集（Union-Find / Disjoint Set Union, DSU）

并查集用于动态连通性：支持快速判定“是否同组”与“合并两组”。
它的性能来自两个关键技巧：path compression + union by size/rank，使得 find/union 近似 O(1)（反阿克曼函数级别）。

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations


class UnionFind:
    def __init__(self, n: int) -> None:
        if n <= 0:
            raise ValueError("n 必须为正数")
        self.parent = list(range(n))
        self.size = [1] * n
        self.components = n
        # 概念：Parent Forest（父指针森林）与 Component Count
        # 定义：并查集用 parent 数组表示一片“根树森林”；每棵树的根是该集合的代表；components 表示当前集合数量。
        # 作用：parent[i]=i 表示每个元素初始自成一组；size 记录以某根为代表的集合大小，用于按大小合并。
        # 关联：与连通域统计、分组聚合相关；工程里常把“集合数量变化”作为过程指标（例如合并账号/聚类的收敛过程）。
        # 数据流：初始化 -> parent=[0..n-1] -> union 通过修改某个根的 parent 把两棵树合并 -> components--。

    def find(self, x: int) -> int:
        # 路径压缩：把 x 直接指向根，从而把“未来的 find”变快
        while x != self.parent[x]:
            self.parent[x] = self.parent[self.parent[x]]  # 路径压缩的一种写法（折半压缩）
            x = self.parent[x]
        return x
        # 概念：Path Compression（路径压缩）
        # 定义：路径压缩是在 find 的过程中把访问路径上的节点直接挂到根（或挂到更高层），把树“压扁”以降低后续查找成本。
        # 作用：这里使用折半压缩：parent[x]=parent[parent[x]]，每次把 x 向根方向跳两层，加速收敛并减少树高。
        # 关联：与 union by size/rank 组合后，树高被强力抑制，使得大量操作序列的均摊成本近似 O(1)。
        # 数据流：输入 x -> 循环检查 x 是否为根 -> 若不是则更新 parent[x] 指向祖父 -> x 上移 -> 直到到达根返回代表。

    def union(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        # 按大小合并：小集合挂到大集合上
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.components -= 1
        return True
        # 概念：Union by Size（按大小合并）
        # 定义：合并时把小树的根挂到大树根下面，避免树高快速增长。
        # 作用：这里先用 find 得到两个根 ra/rb，若不同集合则选择 size 更大的作为新根，把另一个根的 parent 指向它。
        # 关联：按大小合并抑制最坏树高；与路径压缩组合是 DSU 高性能的关键。并发场景下需要同步，否则 parent 更新可能交错破坏结构。
        # 数据流：union(a,b) -> ra=find(a), rb=find(b) -> 若同根返回 False -> 交换确保 ra 是大集合 -> parent[rb]=ra 并累加 size -> components-- -> 返回 True。

    def connected(self, a: int, b: int) -> bool:
        return self.find(a) == self.find(b)


def demo_union_find() -> None:
    print("\n=== 并查集可运行示例 ===")
    uf = UnionFind(10)
    edges = [(0, 1), (1, 2), (3, 4), (2, 4), (5, 6)]
    for a, b in edges:
        uf.union(a, b)
        print(f"union({a},{b}) -> components={uf.components}")

    queries = [(0, 4), (0, 6), (5, 6), (7, 8)]
    for a, b in queries:
        print(f"connected({a},{b}) -> {uf.connected(a, b)}")

    print("架构联想：把机器/用户/资源视为节点，合并表示‘同一分组/同一连通域’，非常常见。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 不做路径压缩/按秩合并：最坏会退化到近 O(n)。")
    print("2) 并发不加锁：union/find 会破坏 parent 结构，导致错误或死循环。")
    print("3) 误用到需要‘删除边’的场景：并查集适合合并，不擅长动态删除。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 并查集是处理动态连通性最常用的在线结构，性能极好且实现简单。")
    print("- 常见工程用途：聚类、连通域统计、账号合并、网络分区识别、权限归并。")
    print("- 面试常问：路径压缩为什么快？复杂度为什么近似 O(1)？")


def main() -> None:
    demo_union_find()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
