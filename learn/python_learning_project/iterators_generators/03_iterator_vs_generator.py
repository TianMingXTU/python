"""
文件名: 03_iterator_vs_generator.py
主题: 迭代器 vs 生成器：适用场景对比

学习目标:
1. 对比“手写迭代器类”与“生成器函数”的优缺点
2. 理解什么时候应该选生成器，什么时候应该选类
3. 结合内存与可维护性做工程化选择

核心概念:
- 生成器：写法简单，适合顺序产出、无复杂状态/控制接口
- 迭代器类：可扩展（可暴露 reset/peek/统计等方法），更适合复杂状态机

使用场景:
- 简单流水线：生成器
- 需要额外控制能力：迭代器类（例如可重置、可快进、可持久化状态）
"""

from __future__ import annotations

from collections.abc import Iterator


def even_numbers_generator(n: int) -> Iterator[int]:
    # [概念] generator vs iterator class（生成器 vs 迭代器类）
    # 定义：生成器通过 yield 快速实现迭代协议；迭代器类手写 __iter__/__next__，可暴露更多控制接口。
    # 在此处作用：用简短的生成器实现“产出偶数”的逻辑，作为对照示例。
    # 数据流：range(0..n) -> 遇到偶数 yield -> 外部消费收集偶数序列。
    for x in range(n + 1):
        if x % 2 == 0:
            yield x


class EvenNumbersIterator:
    def __init__(self, n: int) -> None:
        self._n = n
        self._current = 0

    def __iter__(self) -> "EvenNumbersIterator":
        # [概念] repeatable control（可控迭代）
        # 定义：迭代器类可以提供额外方法（如 reset/peek），实现更丰富的状态机。
        # 数据流：iter(it) 返回自身，随后由 __next__ 控制推进。
        return self

    def __next__(self) -> int:
        while self._current <= self._n:
            x = self._current
            self._current += 1
            if x % 2 == 0:
                return x
        raise StopIteration

    def reset(self) -> None:
        # 迭代器类的优势：可以提供额外控制能力
        # [概念] stateful iterator（带状态的迭代器）
        # 定义：通过内部状态控制迭代进度；提供 reset 使其可从头开始重新遍历。
        # 数据流：调用 reset 将 _current 置 0 -> 再次迭代从头开始产出偶数。
        self._current = 0


def main() -> None:
    print("=== 1) 生成器版本 ===")
    print(list(even_numbers_generator(10)))

    print("\n=== 2) 迭代器类版本（可 reset）===")
    it = EvenNumbersIterator(10)
    print("first =", list(it))
    it.reset()
    print("after reset =", list(it))

    print(
        "\n=== 总结 ===\n"
        "- 生成器写法短、心智负担低，优先考虑。\n"
        "- 需要额外能力（reset/peek/统计/复杂状态机）时用迭代器类。\n"
        "- 两者都基于同一迭代协议：__iter__/__next__/StopIteration。\n"
    )


if __name__ == "__main__":
    main()
