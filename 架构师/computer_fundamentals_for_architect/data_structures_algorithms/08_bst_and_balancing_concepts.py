"""
文件名: 08_bst_and_balancing_concepts.py
主题: 二叉搜索树（BST）与平衡树概念（为什么要平衡、代价是什么）

本文件用一个可运行 BST + 一个旋转示意解释“稳定性优先”的工程选择：
- BST 的平均性能依赖输入分布；最坏会退化成链表
- 平衡树用旋转等操作控制高度，让最坏情况更稳定，但写路径会增加维护成本

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Node:
    key: int
    left: Optional["Node"] = None
    right: Optional["Node"] = None


class BST:
    def __init__(self) -> None:
        self.root: Optional[Node] = None

    def insert(self, key: int) -> None:
        if self.root is None:
            self.root = Node(key)
            return
        cur = self.root
        while True:
            if key < cur.key:
                if cur.left is None:
                    cur.left = Node(key)
                    return
                cur = cur.left
            elif key > cur.key:
                if cur.right is None:
                    cur.right = Node(key)
                    return
                cur = cur.right
            else:
                # key 已存在，这里选择忽略（工程里也常见：索引去重）
                return
        # 概念：BST Ordering（BST 有序性）与查找路径
        # 定义：BST 满足 left.key < node.key < right.key；插入/查找沿着比较结果选择左或右子树，形成一条从根到叶的路径。
        # 作用：这里用 while 循环沿路径向下走，直到找到空子指针插入新节点。
        # 关联：性能取决于树高（height）：树越高，路径越长；当输入有序时高度接近 n，导致插入/查找退化为 O(n)。
        # 数据流：insert(key) -> 从 root 开始比较 key 与 cur.key -> 小则走 cur.left，大则走 cur.right -> 直到遇到 None -> 写入新 Node 并返回。

    def contains(self, key: int) -> bool:
        cur = self.root
        while cur is not None:
            if key == cur.key:
                return True
            cur = cur.left if key < cur.key else cur.right
        return False
        # 概念：Search Path Length（搜索路径长度）与 height
        # 定义：contains 的比较次数约等于从根到命中节点（或空指针）的路径长度，也就是树高的量级。
        # 作用：这里复用了 BST 有序性：每次比较后只需要走一个方向，避免全树扫描。
        # 关联：当树被平衡约束在 O(log n) 高度时，contains 才能稳定在 O(log n)；否则尾延迟会被坏分布拉爆。
        # 数据流：cur=root -> 循环比较 -> 命中返回 True；否则按大小选择左右子树 -> 走到 None 返回 False。

    def height(self) -> int:
        def h(node: Optional[Node]) -> int:
            if node is None:
                return 0
            return 1 + max(h(node.left), h(node.right))

        return h(self.root)


def rotate_right(y: Node) -> Node:
    # 右旋示意（用于理解平衡树如何“调整形状”）
    #
    #       y                x
    #      / \              / \
    #     x   T3   ->      T1  y
    #    / \                  / \
    #   T1  T2               T2  T3
    x = y.left
    if x is None:
        return y
    t2 = x.right
    x.right = y
    y.left = t2
    return x
    # 概念：Rotation（旋转）与局部重构
    # 定义：旋转是在不破坏 BST 有序性的前提下，通过局部指针调整改变树形状，从而控制高度。
    # 作用：右旋把 y 的左孩子 x 提升为新的子树根，y 下沉为 x 的右孩子，同时把 T2 挂回 y.left。
    # 关联：AVL/Red-Black Tree 等平衡树在插入/删除后按规则触发旋转，交换“写路径常数成本”换取“读路径最坏稳定”。
    # 数据流：输入 y -> 取 x=y.left 与 t2=x.right -> 设 x.right=y、y.left=t2 -> 返回 x 作为新的子树根。


def demo_bst_degenerate_case() -> None:
    print("\n=== BST 退化示例：有序插入导致高度变大 ===")
    bst = BST()
    for k in range(1, 11):
        bst.insert(k)  # 有序插入
    print("插入 1..10 后高度:", bst.height())
    print("解释：此时 BST 形状接近链表，查找最坏接近 O(n)。")


def demo_bst_average_case() -> None:
    print("\n=== BST 较均衡示例：更接近 O(log n) ===")
    bst = BST()
    for k in [5, 2, 8, 1, 3, 7, 9, 6, 4]:
        bst.insert(k)
    print("插入 [5,2,8,1,3,7,9,6,4] 后高度:", bst.height())
    print("contains(7):", bst.contains(7))
    print("contains(10):", bst.contains(10))


def demo_rotation_intuition() -> None:
    print("\n=== 旋转直觉：用局部调整控制高度（概念演示） ===")
    # 构造一个“左重”的小树：3 <- 2 <- 1
    y = Node(3, left=Node(2, left=Node(1)))
    print("旋转前: root=", y.key, "height~3（直觉）")
    x = rotate_right(y)
    print("右旋后: root=", x.key, "（把更小的 key 提升为根，减少高度）")

    print("提醒：完整平衡树（AVL/红黑树）会在每次插入/删除后按规则旋转与着色/平衡。")
    print("工程权衡：写路径多了额外维护成本，但换来最坏情况与尾延迟更稳定。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 把 BST 当成总是 O(log n)：不平衡时会退化。")
    print("2) 忽略“维护平衡”的写入成本：平衡不是免费的。")
    print("3) 误以为数据库索引用 BST：数据库通常用 B+Tree（更适合磁盘/页结构与范围查询）。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 平衡的核心价值是“稳定”：避免某些输入分布导致灾难性退化。")
    print("- 在系统里，稳定比平均更重要：P99/P999 直接影响超时、重试、雪崩。")
    print("- 面试常问：BST 为什么会退化？平衡树怎么保证 O(log n)？旋转是什么？")


def main() -> None:
    demo_bst_degenerate_case()
    demo_bst_average_case()
    demo_rotation_intuition()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
