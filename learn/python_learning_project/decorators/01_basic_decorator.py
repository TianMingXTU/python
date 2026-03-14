"""
文件名: 01_basic_decorator.py
主题: 装饰器基础（把“横切逻辑”从业务函数中抽离）

学习目标:
1. 理解装饰器本质：函数接收函数，返回新函数
2. 学会写一个最基础的装饰器（无参数）
3. 理解为什么装饰器是 Python 常用能力（日志/鉴权/缓存/重试）

核心概念:
- 装饰器是语法糖：@decorator 等价于 func = decorator(func)
- 横切关注点：日志、计时、权限、缓存等不属于业务核心，但到处都要用

使用场景:
- 统计耗时：性能分析、慢请求排查
- 统一日志：为多个函数自动添加日志
"""

from __future__ import annotations

import time
from typing import Callable, TypeVar


T = TypeVar("T")


def timing(func: Callable[..., T]) -> Callable[..., T]:
    # [概念] decorator（装饰器）的本质形态
    # 定义：装饰器是“接收函数并返回新函数”的高阶函数；@decorator 是语法糖，等价于 func = decorator(func)。
    # 在此处作用：timing 为被装饰函数增加耗时统计的横切逻辑，而不侵入原函数实现。
    # 关联：
    # - 横切关注点：日志/性能/权限/缓存等分散在多个函数中，装饰器可以集中实现并复用。
    # 数据流：定义 timing -> Python 解析 @timing slow_add 时执行 slow_add = timing(slow_add) -> 调用 slow_add(1,2) 实际执行 wrapper 并在其中调用原 func。
    def wrapper(*args, **kwargs):  # type: ignore[no-untyped-def]
        # [概念] *args/**kwargs（通用签名）
        # 定义：为适配不同被装饰函数的参数签名，wrapper 通常接收 *args/**kwargs 并原样转发。
        # 在此处作用：timing 可装饰任意位置/关键字参数组合的函数，不限制签名。
        # 数据流：外部传入的实参 -> 绑定到 wrapper 的 *args/**kwargs -> wrapper 内调用 func(*args, **kwargs) 执行原函数。
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000
            print(f"[timing] {func.__name__} took {elapsed_ms:.2f} ms")

    return wrapper


@timing
def slow_add(a: int, b: int) -> int:
    time.sleep(0.05)
    return a + b


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) wrapper 忘记返回 func 的结果
    # 2) wrapper 不接受 *args/**kwargs，导致只能装饰特定签名函数
    # 3) 不使用 functools.wraps 导致函数元信息丢失（下一节解决）


def main() -> None:
    print("result =", slow_add(1, 2))
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 装饰器用于抽离横切逻辑，避免每个函数里重复写日志/计时等。\n"
        "- 写 wrapper 时通常要支持 *args/**kwargs，保持通用。\n"
    )


if __name__ == "__main__":
    main()
