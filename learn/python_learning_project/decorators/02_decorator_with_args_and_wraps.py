"""
文件名: 02_decorator_with_args_and_wraps.py
主题: 带参数装饰器 + functools.wraps（保留函数元信息）

学习目标:
1. 理解“装饰器工厂”：外层接收配置，内层接收函数
2. 学会使用 functools.wraps 保留 __name__/__doc__/签名等元信息
3. 用一个真实场景：重试（retry）演示带参数装饰器

核心概念:
- 带参数装饰器结构：decorator_factory(...) -> decorator(func) -> wrapper(*args, **kwargs)
- wraps：让 wrapper 看起来更像原函数（对调试、日志、工具链很重要）

使用场景:
- 重试：网络请求、临时失败的外部依赖
- 缓存/限流：统一策略应用到多个函数
"""

from __future__ import annotations

import time
from functools import wraps
from typing import Callable, TypeVar


T = TypeVar("T")


def retry(*, max_attempts: int = 3, delay_sec: float = 0.1) -> Callable[[Callable[..., T]], Callable[..., T]]:
    # [概念] decorator factory（装饰器工厂）
    # 定义：带参数装饰器需要“外层先接收配置”，返回真正的装饰器；结构是 factory(...) -> decorator(func) -> wrapper(*args, **kwargs)。
    # 在此处作用：retry 的重试次数与延迟由调用点配置；返回的 decorator 再包裹目标函数。
    # 数据流：@retry(max_attempts=3) 先调用外层，得到 decorator；函数定义阶段执行 f = decorator(f)；运行时调用 wrapper 进行重试控制。
    if max_attempts <= 0:
        raise ValueError("max_attempts 必须为正数")
    if delay_sec < 0:
        raise ValueError("delay_sec 不能为负数")

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        # [概念] functools.wraps（保留元信息）
        # 定义：@wraps 会把原函数的 __name__/__doc__/__module__ 等元信息复制到 wrapper，并设置 __wrapped__ 指向原函数。
        # 在此处作用：日志/调试/文档工具看到的仍是原函数名与注释，避免“全是 wrapper”导致定位困难。
        # 数据流：定义 wrapper -> wraps 修改其属性 -> 返回 wrapper 取代原函数绑定到名字上。
        def wrapper(*args, **kwargs):  # type: ignore[no-untyped-def]
            last_exc: Exception | None = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_exc = exc
                    print(f"[retry] attempt {attempt} failed: {exc}")
                    if attempt < max_attempts:
                        time.sleep(delay_sec)
            assert last_exc is not None
            raise last_exc

        return wrapper

    return decorator


def make_flaky() -> Callable[[], str]:
    state = {"count": 0}

    @retry(max_attempts=3, delay_sec=0.05)
    def flaky() -> str:
        # [概念] transient failure（瞬时失败）重试
        # 定义：对可能短暂失败的操作（如网络抖动）进行有限次重试，常与延时/退避(backoff)结合。
        # 在此处作用：前两次抛 RuntimeError，第三次成功，验证重试机制。
        # 数据流：state['count'] 自增 -> count<3 抛异常 -> wrapper 捕获并 sleep -> 再次调用 func -> 成功后返回 "OK"。
        state["count"] += 1
        if state["count"] < 3:
            raise RuntimeError("temporary failure")
        return "OK"

    return flaky


def main() -> None:
    f = make_flaky()
    print("result =", f())

    print("\n=== wraps 的效果 ===")
    print("f.__name__ =", f.__name__)
    print("f.__doc__ exists?", f.__doc__ is not None)

    print(
        "\n=== 总结 ===\n"
        "- 带参数装饰器需要“装饰器工厂”的三层结构。\n"
        "- wraps 很重要：否则日志/调试/文档会看到 wrapper 而不是原函数。\n"
        "- 重试要谨慎：只对你确定是“临时失败”的异常重试，避免放大问题。\n"
    )


if __name__ == "__main__":
    main()
