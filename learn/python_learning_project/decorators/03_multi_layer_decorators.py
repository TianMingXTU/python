"""
文件名: 03_multi_layer_decorators.py
主题: 多层装饰器（叠加顺序与可维护性）

学习目标:
1. 理解多个装饰器叠加时的执行顺序
2. 学会用“可读”的方式组织多个横切逻辑
3. 认识装饰器过多时的风险与替代方案（组合/中间件）

核心概念:
- 叠加顺序：
  @A
  @B
  def f(): ...
  等价于 f = A(B(f))
- 调用时顺序：A.wrapper -> B.wrapper -> f

使用场景:
- Web 请求链路：鉴权 -> 限流 -> 记录日志 -> 业务处理
"""

from __future__ import annotations

from functools import wraps
from typing import Callable, TypeVar


T = TypeVar("T")


def tag(name: str) -> Callable[[Callable[..., T]], Callable[..., T]]:
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        def wrapper(*args, **kwargs):  # type: ignore[no-untyped-def]
            # [概念] decorator stacking（装饰器叠加顺序）
            # 定义：@A @B def f 等价于 f = A(B(f))；调用时执行顺序为 A.wrapper -> B.wrapper -> f。
            # 在此处作用：通过打印 enter/exit，直观看到嵌套进入/退出的顺序。
            # 数据流：调用 work() -> 进入 A.wrapper 打印 enter A -> 进入 B.wrapper 打印 enter B -> 调用 f -> 退出 B.wrapper 打印 exit B -> 退出 A.wrapper 打印 exit A。
            print(f"[enter {name}]")
            try:
                return func(*args, **kwargs)
            finally:
                print(f"[exit {name}]")

        return wrapper

    return decorator


@tag("A")
@tag("B")
def work() -> str:
    print("doing work...")
    return "done"


def main() -> None:
    print("=== 多层装饰器顺序 ===")
    result = work()
    print("result =", result)

    print(
        "\n=== 总结 ===\n"
        "- 装饰器叠加等价于从下到上嵌套：A(B(f))。\n"
        "- 横切逻辑过多会让调试困难：可以考虑把逻辑收敛成中间件/管道。\n"
    )


if __name__ == "__main__":
    main()
