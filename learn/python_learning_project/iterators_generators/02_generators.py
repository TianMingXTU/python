"""
文件名: 02_generators.py
主题: 生成器（yield）——用最小成本写迭代器

学习目标:
1. 理解 yield 的行为：函数变生成器，支持惰性产出
2. 掌握生成器函数与生成器表达式的基本用法
3. 理解生成器在内存与性能上的优势与限制

核心概念:
- 生成器函数：包含 yield，调用后返回生成器对象
- 惰性求值：需要时才计算下一项，适合大数据/流式处理
- 生成器表达式：(...)，类似推导式但返回生成器

使用场景:
- 逐行处理文件、逐条处理日志、分页处理接口数据
- 构建数据流水线：清洗 -> 过滤 -> 转换
"""

from __future__ import annotations

from collections.abc import Iterator


def read_numbers(text: str) -> Iterator[int]:
    # 把多行字符串中的数字逐个产出（模拟逐行读取）
    # [概念] generator function（生成器函数）
    # 定义：函数体内包含 yield 时，调用该函数不会立即执行其主体，而是返回一个生成器对象；每次迭代时恢复执行到下一个 yield。
    # 在此处作用：逐行清洗/过滤后，用 yield 把符合条件的 int 懒加载产出，适合大数据或流式输入。
    # 数据流：text.splitlines -> strip -> 判断空与 isdigit -> 符合则 yield int(line) -> 外部 for/ list(...) 消费时逐个取值。
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if not line.isdigit():
            continue
        yield int(line)


def fibonacci(n: int) -> Iterator[int]:
    # 生成前 n 个斐波那契数
    # [概念] lazy sequence（惰性序列）
    # 定义：生成器按需产生序列中的下一个值，不会一次性把所有值存入内存。
    # 在此处作用：每次迭代产出当前 a，再更新 (a,b)，直到产生 n 个数。
    # 数据流：初始化 a=0,b=1 -> for 迭代 n 次：yield a -> 更新 a,b -> 外部消费者逐步取到 0..。
    if n < 0:
        raise ValueError("n 必须为非负")
    a, b = 0, 1
    for _ in range(n):
        yield a
        a, b = b, a + b


def main() -> None:
    print("=== 1) 生成器函数：逐条产出 ===")
    text = "1\nx\n2\n\n3\n"
    nums = read_numbers(text)
    print("nums is iterator?", hasattr(nums, "__next__"))
    print("consumed =>", list(nums))

    print("\n=== 2) 生成器表达式 ===")
    squares = (n * n for n in range(5))
    # [概念] generator expression（生成器表达式）
    # 定义：语法为 (expr for x in iterable [if cond])，返回一个生成器对象；与推导式不同，它是惰性的。
    # 数据流：创建表达式对象 -> list(...) 消费时逐步计算 n*n 并收集到列表。
    print("squares =>", list(squares))

    print("\n=== 3) 斐波那契 ===")
    print(list(fibonacci(10)))

    print(
        "\n=== 常见坑提醒 ===\n"
        "- 生成器也是迭代器：消费一次就没了。\n"
        "- 需要重复遍历时，重新创建生成器或先收集成 list。\n"
    )

    print(
        "\n=== 总结 ===\n"
        "- yield 把函数变成可迭代的“惰性数据源”。\n"
        "- 生成器适合大数据/流式处理；但不能随机访问、也不适合重复遍历。\n"
    )


if __name__ == "__main__":
    main()
