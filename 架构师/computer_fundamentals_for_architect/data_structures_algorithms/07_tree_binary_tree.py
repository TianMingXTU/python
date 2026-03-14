"""
文件名: 07_tree_binary_tree.py
主题: 树 / 二叉树（层级结构、遍历、与索引/文件系统/组织结构的关系）

本文件把 tree traversal 写成可运行代码，建立三件事的直觉：
- DFS（pre/in/post order）本质是“沿路径深入”的递归/栈
- BFS（level order）本质是“按层推进”的队列
- 遍历策略会影响资源与性能：调用栈深度、队列峰值、以及 IO/缓存访问模式

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Iterator, Optional


@dataclass
class Node:
    value: int
    left: Optional["Node"] = None
    right: Optional["Node"] = None


def preorder(root: Optional[Node]) -> Iterator[int]:
    # 前序：根 -> 左 -> 右
    if root is None:
        return
    yield root.value
    yield from preorder(root.left)
    yield from preorder(root.right)
    # 概念：DFS (Depth-First Search) 与递归展开
    # 定义：DFS 是沿着一条路径尽可能向下探索；递归实现依赖调用栈保存返回点与局部状态。
    # 作用：preorder 用 “先访问 root，再递归 left/right” 的顺序定义遍历输出。
    # 关联：递归深度等于树高；当树退化成链表时深度接近 n，可能触发栈溢出，因此工程上常改为显式栈迭代实现。
    # 数据流：root -> 产出 root.value -> 递归遍历 left 子树产出一串值 -> 再遍历 right 子树 -> 最终生成完整前序序列。


def inorder(root: Optional[Node]) -> Iterator[int]:
    # 中序：左 -> 根 -> 右
    if root is None:
        return
    yield from inorder(root.left)
    yield root.value
    yield from inorder(root.right)


def postorder(root: Optional[Node]) -> Iterator[int]:
    # 后序：左 -> 右 -> 根
    if root is None:
        return
    yield from postorder(root.left)
    yield from postorder(root.right)
    yield root.value


def level_order(root: Optional[Node]) -> list[int]:
    # 层序遍历：用队列做 BFS
    if root is None:
        return []
    q: deque[Node] = deque([root])
    out: list[int] = []
    while q:
        node = q.popleft()
        out.append(node.value)
        if node.left:
            q.append(node.left)
        if node.right:
            q.append(node.right)
    return out
    # 概念：BFS (Breadth-First Search) 与队列
    # 定义：BFS 按层次推进：先访问距离根更近的节点；队列保存“下一批待访问节点”。
    # 作用：这里用 deque 的 popleft/append 形成 FIFO 队列，保证按层输出。
    # 关联：BFS 的空间峰值与树的最大宽度相关；在系统里“按层批处理”常对应更好的局部性与批量 IO，但需要容量控制避免队列爆炸。
    # 数据流：q 初始含 root -> 循环弹出队头 node -> 写入 out -> 把 node 的子节点入队 -> 直到队列为空返回 out。


def build_sample_tree() -> Node:
    # 构造一棵固定的二叉树，便于观察遍历顺序
    #
    #        1
    #      /   \
    #     2     3
    #    / \     \
    #   4   5     6
    return Node(
        1,
        left=Node(2, left=Node(4), right=Node(5)),
        right=Node(3, right=Node(6)),
    )


def demo_traversals() -> None:
    print("\n=== 二叉树遍历（可运行示例） ===")
    root = build_sample_tree()
    print("前序:", list(preorder(root)))
    print("中序:", list(inorder(root)))
    print("后序:", list(postorder(root)))
    print("层序:", level_order(root))

    print("提示：在表达式树/AST 中，不同遍历对应不同的计算/输出方式。")


def demo_recursion_vs_iteration() -> None:
    print("\n=== 递归 vs 迭代：遍历的工程考量 ===")
    root = build_sample_tree()

    # 迭代前序：显式栈，避免深递归导致的栈溢出
    stack: list[Node] = [root]
    out: list[int] = []
    while stack:
        node = stack.pop()
        out.append(node.value)
        # 栈是 LIFO，所以先压右再压左，才能先访问左子树
        if node.right:
            stack.append(node.right)
        if node.left:
            stack.append(node.left)
    print("迭代前序:", out)
    # 概念：显式栈（Explicit Stack）替代调用栈
    # 定义：显式栈是把递归隐式使用的调用栈变成应用可控的数据结构，以避免栈深不可控与更易做限流/观测。
    # 作用：这里用 list 作为栈，pop 出栈顶节点进行访问，并按“先右后左”入栈来保持前序输出顺序。
    # 关联：编译器/解释器的调用栈有固定上限；工程遍历、解析、调度常用显式栈/队列来获得更稳定的行为。
    # 数据流：stack=[root] -> pop 得到当前 node -> 产出 node.value -> push right/left -> 循环直到栈空，得到完整遍历序列 out。

    print("架构联想：当树很深（例如路径型退化）时，递归可能触发栈溢出；工程实现更偏向迭代。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 以为树就一定“快”：如果退化成链表，树相关操作可能退化为 O(n)。")
    print("2) 忽略遍历的空间成本：递归有调用栈开销，BFS 队列可能很大。")
    print("3) 把二叉树与二叉搜索树混为一谈：BST 才有“有序性”与查找性质。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 树是层级结构的通用模型：配置、目录、权限、解析与索引都在用它。")
    print("- 遍历策略会影响资源使用：深度优先更像沿路径深入，广度优先更像按层批处理。")
    print("- 面试常问：三种遍历怎么写？递归与迭代怎么权衡？BFS/DFS 用什么数据结构实现？")


def main() -> None:
    demo_traversals()
    demo_recursion_vs_iteration()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
