"""
文件名: 03_lambda_and_hof.py
主题: lambda、map/filter/reduce（高阶函数）

学习目标:
1. 理解 lambda 的定位：小型匿名函数，不是“简写一切”
2. 掌握 map/filter 的行为与返回迭代器的特性
3. 了解 reduce 的用法与在真实代码中的取舍

核心概念:
- 高阶函数：接收函数作为参数或返回函数
- map/filter 返回迭代器：惰性求值，适合流式处理
- reduce 更偏函数式风格：可读性不如显式循环时应避免

使用场景:
- 数据管道：清洗 -> 过滤 -> 转换
- 快速排序 key：lambda u: u.age
"""

from __future__ import annotations

from functools import reduce


def demo_lambda() -> None:
    print("=== 1) lambda ===")
    # [概念] lambda（匿名函数表达式）
    # 定义：lambda 生成一个函数对象，语法为 lambda params: expr；只能写单个表达式并自动返回其值。
    # 在此处作用：add 作为一次性的小函数对象演示，证明“函数可赋值给变量并调用”，但不建议把复杂逻辑塞进 lambda。
    # 关联：
    # - def：def 更适合有名字、可复用、需要文档/调试的函数。
    # - higher-order function：lambda 常用于把小转换/比较逻辑作为参数传入（如 sorted(key=...)）。
    # 数据流：解释器创建函数对象 add -> add(1,2) 执行表达式 a+b -> 返回结果并打印。
    add = lambda a, b: a + b  # noqa: E731
    print("add(1,2) =", add(1, 2))

    # 真实建议：
    # - 如果函数有名字更好读，就用 def
    # - lambda 更适合“只用一次的小转换”，比如 key 函数


def demo_map_filter() -> None:
    print("\n=== 2) map/filter ===")
    raw = [" 1 ", " x ", " 2 ", " 3 "]

    # map：转换
    # [概念] map（映射）与 iterator（迭代器）
    # 定义：map(func, iterable) 会惰性地把 func 应用于 iterable 的每个元素，返回一个迭代器；不会立刻生成列表。
    # 在此处作用：map(str.strip, raw) 把每个字符串 strip，形成一个“待消费”的数据流。
    # 关联：
    # - lazy evaluation：惰性可以减少一次性内存占用，但也意味着迭代器只能消费一次。
    # 数据流：raw -> map 产出迭代器 stripped -> list(stripped) 逐个 next 触发 str.strip 并收集 -> 输出列表。
    stripped = map(str.strip, raw)
    print("map 返回的是迭代器，需要消费：", list(stripped))

    # filter：过滤
    # [概念] filter（过滤管道）
    # 定义：filter(pred, iterable) 返回一个迭代器，只产出 pred(x) 为 True 的元素。
    # 在此处作用：先 strip 再 isdigit 过滤，最终只留下可转换为 int 的字符串，再 map(int, ...) 转为数字列表。
    # 关联：
    # - comprehension：等价写法通常是 [int(x) for x in raw if x.strip().isdigit()]，可读性更好时优先用推导式。
    # 数据流：raw -> map(strip) 产出清洗后的字符串 -> filter(isdigit) 丢弃非数字 -> map(int) 转换 -> list(...) 收集结果。
    digits = filter(str.isdigit, map(str.strip, raw))
    nums = list(map(int, digits))
    print("nums =", nums)


def demo_reduce() -> None:
    print("\n=== 3) reduce ===")
    nums = [1, 2, 3, 4]

    # reduce(f, [a,b,c,d]) => f(f(f(a,b),c),d)
    # [概念] reduce（归约）
    # 定义：functools.reduce(func, iterable, init) 把序列用二元函数逐步合并为一个值：acc=init；对每个 x 执行 acc=func(acc,x)。
    # 在此处作用：用乘法把 nums 归约为 product；init=1 表示乘法单位元，且能处理空列表情况。
    # 关联：
    # - explicit loop：很多团队偏好显式循环，因为更易调试、可插入日志、可处理中途错误。
    # 数据流：acc=1 -> 依次与 1,2,3,4 相乘更新 acc -> 返回最终 acc 作为 product。
    product = reduce(lambda x, y: x * y, nums, 1)
    print("product =", product)

    # 但在真实项目里，很多团队更偏好显式循环：
    total = 1
    for n in nums:
        total *= n
    print("product (loop) =", total)


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) 把复杂逻辑塞进 lambda：调试困难，可读性差
    # [概念] iterator exhaustion（迭代器耗尽）
    # 定义：迭代器是一次性数据源；被遍历到末尾后就“耗尽”，再次遍历不会重新产生元素。
    # 在此处作用：it 被 list(it) 消费一次后就没有元素了，第二次 list(it) 得到空列表。
    # 关联：需要多次遍历时应先收集成 list/tuple，或重新创建迭代器。
    # 数据流：第一次 list(it) 反复 next 直到 StopIteration -> it 状态停在末尾；第二次 list(it) 立即 StopIteration -> []。
    it = map(lambda x: x + 1, [1, 2, 3])
    print("first consume =", list(it))
    print("second consume =", list(it), "（迭代器已耗尽）")


def main() -> None:
    demo_lambda()
    demo_map_filter()
    demo_reduce()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- lambda 适合一次性的小函数；复杂逻辑用 def。\n"
        "- map/filter 是惰性的迭代器；要么 list(...)，要么在流水线中继续传递。\n"
        "- reduce 有时更晦涩；可读性优先时用循环。\n"
    )


if __name__ == "__main__":
    main()
