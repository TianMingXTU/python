"""
文件名: 03_magic_methods.py
主题: 常见魔法方法（__str__/__repr__/__len__/__iter__/__next__/__call__）

学习目标:
1. 理解“魔法方法”是 Python 数据模型的一部分：让对象融入语言特性
2. 掌握常用魔法方法的语义与使用场景
3. 学会在真实类设计中恰当地实现这些方法

核心概念:
- __repr__：面向开发者的表达，尽量可用于重建对象（或至少可调试）
- __str__：面向用户的可读字符串
- __len__：让对象支持 len(x)
- __iter__/__next__：迭代协议，让对象可用于 for
- __call__：让实例像函数一样被调用（策略对象、可配置处理器）

使用场景:
- 自定义容器：实现 len/iter
- 可调用对象：封装带状态的处理逻辑（比闭包更可扩展）
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Point:
    x: int
    y: int

    def __repr__(self) -> str:
        # repr 推荐包含类名与关键字段，便于调试
        # [概念] __repr__（开发者向表达）
        # 定义：repr(x) 期望返回“可用于调试”的字符串；理想情况下能重建对象（eval(repr(x))），至少应包含关键字段与类型信息。
        # 在此处作用：Point 的 repr 包含类名与字段，便于在日志/交互式调试中快速识别对象内容。
        # 关联：当你在容器里打印对象列表时，通常展示的是 repr（例如 list 的元素展示）。
        # 数据流：调用 repr(p) -> 解释器转发到 p.__repr__() -> 返回字符串 -> print 输出。
        return f"Point(x={self.x}, y={self.y})"

    def __str__(self) -> str:
        # str 更偏用户可读
        # [概念] __str__（用户向展示）
        # 定义：str(x) 返回面向用户的可读字符串；print(x) 默认调用 str(x)。
        # 在此处作用：Point 的 str 用更简洁的坐标形式展示，适合直接打印给用户看。
        # 关联：若未实现 __str__，Python 会回退使用 __repr__ 的结果。
        # 数据流：print(p) -> 调用 str(p) -> 转发到 p.__str__() -> 输出 "(x, y)"。
        return f"({self.x}, {self.y})"


class Countdown:
    # 一个自定义可迭代对象：从 n 倒数到 1
    def __init__(self, n: int) -> None:
        if n < 0:
            raise ValueError("n 必须是非负")
        self._n = n

    def __len__(self) -> int:
        # [概念] __len__（容器长度协议）
        # 定义：实现 __len__ 让对象支持 len(x)；通常用于“容器/集合”语义。
        # 在此处作用：Countdown 把当前剩余计数作为长度返回，演示对象如何融入内置函数 len。
        # 关联：某些场景会用 if obj 判断真值，默认会尝试调用 __len__（len==0 为 False）。
        # 数据流：len(c) -> 解释器调用 c.__len__() -> 返回 int 并打印。
        return self._n

    def __iter__(self) -> "Countdown":
        # 迭代器通常返回自己
        # [概念] iterator protocol（迭代器协议）
        # 定义：可迭代对象需实现 __iter__ 返回迭代器；迭代器需实现 __next__ 逐个产生元素并在结束时抛 StopIteration。
        # 在此处作用：Countdown 自身既是 iterable 也是 iterator，因此 __iter__ 返回 self，让 for 循环可直接消费。
        # 关联：若对象可重复迭代，通常 __iter__ 返回一个新的独立迭代器；像这里这种“可消耗迭代器”遍历一次后状态会改变。
        # 数据流：for x in Countdown(3) -> 调用 __iter__ 得到迭代器 -> 循环内部不断调用 __next__ 取值直到 StopIteration。
        return self

    def __next__(self) -> int:
        if self._n <= 0:
            raise StopIteration
        # [概念] StopIteration（迭代结束信号）
        # 定义：__next__ 在没有更多元素时必须抛 StopIteration；for 循环会捕获它并正常结束循环。
        # 在此处作用：当 _n 递减到 0 时终止迭代，避免无限循环。
        # 关联：这正是 for 循环“自动结束”的底层机制（而不是靠返回 None 之类的约定）。
        # 数据流：每次 __next__ 返回当前 value 并 _n -= 1；当 _n<=0 抛 StopIteration -> for 退出。
        value = self._n
        self._n -= 1
        return value


class Multiply:
    # 可调用对象：让实例像函数一样使用
    def __init__(self, factor: int) -> None:
        self._factor = factor

    def __call__(self, x: int) -> int:
        # [概念] __call__（可调用对象）
        # 定义：实现 __call__ 后，实例可以像函数一样被调用 instance(args...)；适合封装“带状态的计算/策略”。
        # 在此处作用：factor 被保存为实例状态 _factor；每次调用 times3(x) 都使用同一配置，避免每次传 factor。
        # 关联：
        # - closure：闭包也能捕获 factor；类的优势是更易扩展（更多方法/更多状态/更清晰的类型）。
        # 数据流：构造 Multiply(3) 保存 _factor=3 -> 调用 times3(10) 触发 __call__ -> 计算 10*3 -> 返回结果。
        return x * self._factor


def main() -> None:
    print("=== 1) __repr__ vs __str__ ===")
    p = Point(1, 2)
    print("repr(p) =", repr(p))
    print("str(p) =", str(p))
    print("print(p) =>", p)

    print("\n=== 2) __len__ ===")
    c = Countdown(3)
    print("len(c) =", len(c))

    print("\n=== 3) __iter__/__next__：让对象支持 for ===")
    for n in Countdown(3):
        print("countdown =>", n)

    print("\n=== 4) __call__：让实例像函数一样调用 ===")
    times3 = Multiply(3)
    print("times3(10) =", times3(10))

    print(
        "\n=== 总结 ===\n"
        "- 魔法方法让对象融入语言特性：len/for/print/调用等。\n"
        "- __repr__ 面向调试，__str__ 面向展示。\n"
        "- 实现迭代协议时，StopIteration 是正常终止信号。\n"
    )


if __name__ == "__main__":
    main()
