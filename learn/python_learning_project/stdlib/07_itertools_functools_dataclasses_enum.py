"""
文件名: 07_itertools_functools_dataclasses_enum.py
主题: itertools / functools / dataclasses / enum（写出更“库级”的代码）

学习目标:
1. 认识 itertools：高效迭代工具箱（组合、分组、切片）
2. 熟悉 functools：lru_cache、partial 等高频工具
3. 复习 dataclasses：快速声明数据对象
4. 了解 enum：用枚举提升可读性与约束

核心概念:
- itertools：以迭代器为中心的组合工具
- lru_cache：记忆化缓存（适合纯函数/递归）
- partial：固定部分参数，生成新函数
- Enum：用“命名常量集合”替代散落字符串
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from functools import lru_cache, partial
from itertools import groupby, islice


def demo_itertools() -> None:
    print("=== 1) itertools ===")
    nums = range(10)
    # [概念] Iterator Slicing（迭代器切片）
    # 定义：itertools.islice 可以在不消耗全部元素的情况下，对迭代器进行切片（类似 list[start:stop:step]）。
    # 在此处作用：仅获取 range(10) 的前 5 个元素，避免将大序列全部读入内存。
    first_five = list(islice(nums, 5))
    print("islice first five =", first_five)

    data = [1, 1, 2, 2, 2, 3, 1]
    # [概念] GroupBy（分组迭代）
    # 定义：itertools.groupby 将相邻的重复元素分为一组。重要前提：输入序列必须先按分组键排序，否则只能分出碎片组。
    # 在此处作用：对已排序（或相邻聚集）的 data 进行分组统计。
    # 数据流：读取 data -> 比较当前元素与前一个元素 -> 若相同则归入当前组 -> 若不同则生成新组。
    groups = [(k, list(g)) for k, g in groupby(data)]
    print("groupby（按相邻分组）=", groups)

    # 注意：groupby 只对“相邻相同”分组；如果要按值全局分组，需要先排序或用 dict 聚合


def demo_functools() -> None:
    print("\n=== 2) functools.lru_cache ===")

    # [概念] Memoization（记忆化/缓存）
    # 定义：lru_cache (Least Recently Used Cache) 装饰器，缓存函数的输入参数与返回值。当再次以相同参数调用时，直接返回缓存结果。
    # 在此处作用：将斐波那契数列计算复杂度从指数级 O(2^n) 降低到线性 O(n)。
    # 数据流：调用 fib(n) -> 查表 cache -> 命中则返回 -> 未命中则计算并存入 cache -> 返回。
    @lru_cache(maxsize=None)
    def fib(n: int) -> int:
        if n < 2:
            return n
        return fib(n - 1) + fib(n - 2)

    print("fib(30) =", fib(30))

    print("\n=== 3) functools.partial ===")

    def power(base: int, exp: int) -> int:
        return base**exp

    # [概念] Partial Function Application（偏函数应用）
    # 定义：固定一个函数的部分参数，产生一个新的可调用对象（函数），简化后续调用签名。
    # 在此处作用：固定 power 函数的 exp=2，创建一个专门计算平方的新函数 square(base)。
    square = partial(power, exp=2)
    print("square(5) =", square(5))


@dataclass(frozen=True)
class User:
    # [概念] Dataclass（数据类）
    # 定义：Python 3.7+ 引入，通过装饰器自动生成 __init__, __repr__, __eq__ 等样板代码。frozen=True 使其实例不可变（类似元组）。
    # 在此处作用：快速定义一个只读的用户数据结构。
    name: str
    level: int


class OrderStatus(Enum):
    # [概念] Enumeration（枚举）
    # 定义：一组符号名称（成员）绑定到唯一、常量的值。
    # 在此处作用：定义订单状态集合，避免在代码中散落 "pending", "paid" 等魔法字符串，提供类型安全。
    PENDING = "pending"
    PAID = "paid"
    CANCELLED = "cancelled"


def demo_dataclass_enum() -> None:
    print("\n=== 4) dataclass + enum ===")
    u = User(name="alice", level=1)
    status = OrderStatus.PAID
    print("user =", u)
    print("status =", status, "value =", status.value)


def common_mistakes() -> None:
    print("\n=== 常见坑提醒 ===")
    # 1) groupby 不排序会“按相邻”分组，误以为是全局分组
    # 2) lru_cache 缓存的是参数 -> 结果：参数必须可哈希，且函数应接近纯函数
    # 3) Enum 比字符串更安全，但序列化时要用 .value


def main() -> None:
    demo_itertools()
    demo_functools()
    demo_dataclass_enum()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- itertools/functools 是写出简洁且高性能 Python 的关键工具箱。\n"
        "- dataclass 适合数据对象；Enum 适合状态/常量集合。\n"
    )


if __name__ == "__main__":
    main()

