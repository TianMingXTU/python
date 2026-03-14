"""
文件名: 05_recursion.py
主题: 递归（recursion）——把问题分解成更小的同类问题

学习目标:
1. 理解递归的两个关键：终止条件 + 递归推进
2. 能写出简单递归，并知道何时不该用递归
3. 了解 Python 的递归深度限制与替代方案（迭代）

核心概念:
- 递归：函数调用自身
- 终止条件：避免无限递归
- 栈深限制：Python 默认递归深度有限（防止栈溢出）

使用场景:
- 树结构遍历：AST、目录树、JSON 嵌套结构
- 分治算法：快速排序（教学常见，但生产环境要考虑边界）
"""

from __future__ import annotations

from pathlib import Path


def factorial(n: int) -> int:
    # [概念] recursion（递归）
    # 定义：递归是函数直接或间接调用自身来解决问题的方式，通常由“终止条件 + 递归推进（向终止靠近）”组成。
    # 在此处作用：factorial 用 n * factorial(n-1) 把大问题拆成更小同类问题，直到 n==0/1 触发终止返回 1。
    # 关联：
    # - call stack：每次递归调用都会创建新的栈帧；深度过大可能触发 RecursionError。
    # - iteration alternative：很多递归都能用循环+显式栈改写，以避免深度限制。
    # 数据流：输入 n -> 校验 n>=0 -> 若 n 为 0/1 返回 1 -> 否则计算 n-1 的阶乘 -> 与 n 相乘返回。
    if n < 0:
        raise ValueError("n 必须是非负整数")
    if n in (0, 1):
        return 1
    return n * factorial(n - 1)


def walk_dir_recursive(path: Path) -> list[Path]:
    # 一个真实场景：递归遍历目录（教学用）
    # 生产环境通常用 os.walk/pathlib.rglob（更成熟也更高效）
    # [概念] DFS traversal（深度优先遍历）
    # 定义：DFS 会沿着一条路径尽可能深入，直到到达叶子，再回溯继续探索其他分支；递归是 DFS 的自然表达方式。
    # 在此处作用：对每个目录 entry：先记录 entry；若 entry 是目录则递归进入并把子结果 extend 到 results。
    # 关联：
    # - os.walk/pathlib.rglob：标准库提供的遍历工具更成熟，能处理更多边界（权限、符号链接、性能）。
    # - explicit stack：可用 list/deque 作为显式栈迭代实现 DFS，避免递归深度问题。
    # 数据流：path.iterdir() 产生目录项 -> 追加到 results -> 遇到子目录则递归得到子列表 -> extend 合并 -> 返回完整扁平列表。
    results: list[Path] = []
    for entry in path.iterdir():
        results.append(entry)
        if entry.is_dir():
            results.extend(walk_dir_recursive(entry))
    return results


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) 忘了终止条件 => 无限递归
    # def bad(n: int) -> int:
    #     return bad(n + 1)

    # 2) 深度过深：例如递归遍历超深目录、或链表很长
    # 替代：用显式栈（list/deque）迭代实现


def main() -> None:
    print("=== 1) 阶乘 ===")
    for n in (0, 1, 5):
        print(f"{n}! =", factorial(n))

    print("\n=== 2) 递归遍历目录（只演示当前项目目录一层以内也可修改）===")
    root = Path(__file__).resolve().parents[1]
    all_entries = walk_dir_recursive(root)
    print("扫描到的条目数量 =", len(all_entries))
    print("前 10 个条目：")
    for p in all_entries[:10]:
        print(" -", p.relative_to(root))

    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 递归要同时具备：终止条件 + 递归推进。\n"
        "- 深度不确定或可能很深时，优先用迭代实现（显式栈）。\n"
        "- 目录遍历生产环境更推荐 os.walk/pathlib.rglob。\n"
    )


if __name__ == "__main__":
    main()
