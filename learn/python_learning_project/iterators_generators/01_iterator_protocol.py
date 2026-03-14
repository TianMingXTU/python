"""
文件名: 01_iterator_protocol.py
主题: 迭代器协议（iter/next）与自定义迭代器

学习目标:
1. 理解可迭代对象（iterable）与迭代器（iterator）的区别
2. 掌握 iter(x) / next(it) 的基本用法
3. 能写一个自定义迭代器，理解 StopIteration 的语义

核心概念:
- iterable：实现 __iter__，能返回迭代器（例如 list、dict、file）
- iterator：实现 __iter__ + __next__，能被 next() 推进
- StopIteration：迭代结束信号（不是错误）

使用场景:
- 流式处理大数据：避免一次性把所有数据装进内存
- 自定义遍历规则：分页、滑动窗口、生成组合
"""

from __future__ import annotations


class RangeLike:
    # 一个简化版 range：从 start 到 stop-1
    def __init__(self, start: int, stop: int) -> None:
        if start > stop:
            raise ValueError("start 不能大于 stop")
        self._start = start
        self._stop = stop

    def __iter__(self) -> "RangeLikeIterator":
        # [概念] iterable（可迭代对象）
        # 定义：实现 __iter__ 方法并返回一个迭代器对象的对象称为可迭代对象。
        # 在此处作用：每次 for 循环都会调用 __iter__ 获取一个新的迭代器实例，确保可重复遍历。
        # 数据流：for n in RangeLike(1,4) -> 调用 __iter__ -> 返回 RangeLikeIterator(current=1, stop=4) -> 交给循环消费。
        return RangeLikeIterator(self._start, self._stop)


class RangeLikeIterator:
    def __init__(self, current: int, stop: int) -> None:
        self._current = current
        self._stop = stop

    def __iter__(self) -> "RangeLikeIterator":
        # [概念] iterator（迭代器）
        # 定义：实现了 __iter__（返回自身）与 __next__（产生下一个元素）的对象是迭代器。
        # 在此处作用：自返回自身，满足 for/iter(next) 的协议。
        # 数据流：iter(it) -> 调用 it.__iter__() -> 返回 it 自身。
        return self

    def __next__(self) -> int:
        if self._current >= self._stop:
            # [概念] StopIteration（正常结束信号）
            # 定义：当没有更多元素时 __next__ 必须抛出 StopIteration；for 会捕获它并结束循环。
            # 在此处作用：当 current 达到上界 stop 时结束迭代。
            raise StopIteration
        value = self._current
        self._current += 1
        return value


def demo_iter_next() -> None:
    print("=== 1) iter/next ===")
    data = [10, 20, 30]
    it = iter(data)
    # [概念] iter/next（底层接口）
    # 定义：iter(x) 获取可迭代对象 x 的迭代器；next(it) 拉取下一个元素。
    # 在此处作用：演示手工推进迭代器的过程和 StopIteration 的抛出时机。
    # 数据流：iter(list) 返回列表迭代器 -> 多次 next 依次返回元素 -> 再次 next 抛 StopIteration，被 except 捕获。
    print("next =", next(it))
    print("next =", next(it))
    print("next =", next(it))
    try:
        next(it)
    except StopIteration:
        print("StopIteration：迭代结束")


def demo_custom_iterator() -> None:
    print("\n=== 2) 自定义迭代器 ===")
    for n in RangeLike(1, 4):
        print("n =", n)


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) 把 iterator 当成可重复遍历的容器：迭代器是“一次性”的
    it = iter([1, 2, 3])
    print("first =", list(it))
    print("second =", list(it), "（空，因为已耗尽）")


def main() -> None:
    demo_iter_next()
    demo_custom_iterator()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- iterable 能提供迭代器；iterator 能被 next 推进。\n"
        "- StopIteration 是正常终止信号。\n"
        "- 迭代器通常只能消费一次；需要重复遍历请保留原容器或重新创建迭代器。\n"
    )


if __name__ == "__main__":
    main()
