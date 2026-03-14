"""
文件名: 05_bytecode_dis.py
主题: 字节码基础概念（dis）——理解“解释执行”的一层

学习目标:
1. 理解 Python 源码会被编译成字节码（bytecode）
2. 学会用 dis 查看函数的字节码（基础）
3. 建立性能直觉：为什么某些写法更快/更慢

核心概念:
- CPython：源码 -> AST -> 字节码 -> 虚拟机执行
- dis：标准库反汇编工具，用于观察字节码

使用场景:
- 性能分析与“验证直觉”：某个写法到底快不快
- 理解语言特性：例如闭包、推导式的执行方式
"""

from __future__ import annotations

import dis


def sum_with_loop(nums: list[int]) -> int:
    total = 0
    for n in nums:
        total += n
    return total


def sum_with_builtin(nums: list[int]) -> int:
    return sum(nums)


def main() -> None:
    nums = [1, 2, 3]
    print("sum_with_loop =", sum_with_loop(nums))
    print("sum_with_builtin =", sum_with_builtin(nums))

    print("\n=== dis：查看字节码 ===")
    print("---- sum_with_loop ----")
    dis.dis(sum_with_loop)
    print("\n---- sum_with_builtin ----")
    dis.dis(sum_with_builtin)

    print(
        "\n=== 总结 ===\n"
        "- dis 能帮助你理解函数执行的低层步骤。\n"
        "- 内置函数常用 C 实现，通常比纯 Python 循环更快。\n"
        "- 性能优化要先测量：不要靠感觉。\n"
    )


if __name__ == "__main__":
    main()

