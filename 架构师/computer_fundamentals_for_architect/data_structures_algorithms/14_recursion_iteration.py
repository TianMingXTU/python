"""
文件名: 14_recursion_iteration.py
主题: 递归与迭代（调用栈、栈溢出、用显式栈替代）

本文件用可运行例子说明两件事：
- 递归依赖 call stack 保存现场，表达清晰但深度与内存更难控
- 迭代化通过显式栈/队列把状态暴露出来，便于限流、可观测、暂停/恢复

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

from dataclasses import dataclass


def factorial_recursive(n: int) -> int:
    if n < 0:
        raise ValueError("n 必须非负")
    if n <= 1:
        return 1
    # 概念：Recursion Base Case（递归基）与 call stack
    # 定义：递归基是“停止继续分解”的条件；每次递归调用都会在 call stack 上创建一个栈帧保存参数与返回点。
    # 作用：这里用 n<=1 作为递归基；否则把 factorial(n) 分解为 n * factorial(n-1)。
    # 关联：深度≈n；当 n 很大时，栈帧累积会导致栈溢出或内存压力。工程上对深度未知输入要做限制或改迭代。
    # 数据流：factorial_recursive(n) -> 入栈保存 n -> 调用 factorial_recursive(n-1) 继续入栈 -> 回溯阶段逐层返回并做乘法 -> 最终出栈返回。
    return n * factorial_recursive(n - 1)


def factorial_iterative(n: int) -> int:
    if n < 0:
        raise ValueError("n 必须非负")
    acc = 1
    for i in range(2, n + 1):
        acc *= i
    return acc


@dataclass
class Frame:
    node: int
    state: int


def fibonacci_recursive(n: int) -> int:
    # 经典“递归看似优雅但性能差”的例子：重复子问题导致指数级复杂度
    if n <= 1:
        return n
    # 概念：Overlapping Subproblems（重复子问题）
    # 定义：重复子问题指递归展开时会反复计算同一个状态（例如 fib(8) 会被多个分支重复求值）。
    # 作用：这里直接递归会导致调用树指数爆炸；它不是“递归”的错，而是没有做 memoization/DP。
    # 关联：在系统里对应“重复计算/重复请求”：不做缓存会压垮 CPU/下游；常用缓存、去重、合并请求抑制放大。
    # 数据流：fib(n) -> 分裂为 fib(n-1) 与 fib(n-2) 两棵子树 -> 大量状态重复出现 -> 计算量快速增长。
    return fibonacci_recursive(n - 1) + fibonacci_recursive(n - 2)


def fibonacci_iterative(n: int) -> int:
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def demo_recursion_vs_iteration() -> None:
    print("\n=== 递归 vs 迭代（可运行示例） ===")
    print("factorial_recursive(5) ->", factorial_recursive(5))
    print("factorial_iterative(5) ->", factorial_iterative(5))

    print("fibonacci_recursive(10) ->", fibonacci_recursive(10))
    print("fibonacci_iterative(10) ->", fibonacci_iterative(10))

    print("解释：递归的优势是表达清晰；风险是深度与性能不易控制（尤其是重复子问题）。")


def demo_stack_overflow_risk() -> None:
    print("\n=== 栈溢出风险（概念说明） ===")
    print("在很多语言里，递归深度过大可能触发栈溢出（Stack Overflow）。")
    print("Python 也有递归深度限制；但更重要的是：生产系统不应依赖深递归的偶然安全。")
    print("工程实践：对深度未知的输入结构（例如用户提交的 JSON/AST/表达式）要做防御。")


def demo_explicit_stack_pattern() -> None:
    print("\n=== 显式栈模式：把递归改迭代（示意） ===")
    # 用一个简单的“图/树遍历状态机”来说明：递归其实就是隐式的栈
    # 这里模拟一个有向图的 DFS（用显式栈）
    graph: dict[int, list[int]] = {1: [2, 3], 2: [4], 3: [4], 4: []}
    stack = [1]
    seen: set[int] = set()
    order: list[int] = []
    # 概念：Explicit Stack（显式栈）= Iterative DFS（迭代 DFS）
    # 定义：把“递归调用栈”换成应用层维护的 stack，栈元素代表“待处理的子问题/下一步状态”。
    # 作用：这里用 stack.pop 模拟 DFS 深入；seen 防止图中环导致无限循环。
    # 关联：显式栈让你可以控制内存上限、分批处理、加入超时/中断点；在解析器、调度器、遍历任务中比深递归更工程化。
    # 数据流：stack 初始压入起点 -> 循环 pop 当前节点 -> 若未见则标记并追加到 order -> 把邻居按顺序压栈 -> 直到 stack 为空输出遍历序。
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        order.append(cur)
        # 逆序压栈，让访问顺序更接近递归版本
        for nxt in reversed(graph[cur]):
            if nxt not in seen:
                stack.append(nxt)
    print("DFS order:", order)

    print("架构联想：显式栈让你可以：限制栈大小、分批处理、暂停/恢复、做可观测性与超时控制。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 递归=优雅：优雅不等于可控，深度未知时容易在峰值触发故障。")
    print("2) 递归慢就一刀切禁用：很多问题递归更清晰，关键在于深度与重复子问题。")
    print("3) 忘了记忆化/DP：重复子问题导致指数爆炸，通常应改 DP 或加缓存。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 递归的核心代价是调用栈：它会影响内存、可观测性与故障模式。")
    print("- 迭代化=状态机化：把控制交回应用层，是大规模系统更偏爱的实现风格。")
    print("- 面试常问：递归如何改迭代？递归为什么会栈溢出？斐波那契如何优化？")


def main() -> None:
    demo_recursion_vs_iteration()
    demo_stack_overflow_risk()
    demo_explicit_stack_pattern()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
