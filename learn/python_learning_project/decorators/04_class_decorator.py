"""
文件名: 04_class_decorator.py
主题: 类装饰器（对类做增强）

学习目标:
1. 理解类装饰器：接收类，返回增强后的类（或修改类）
2. 掌握一种常见增强：为类自动注入 __repr__
3. 理解类装饰器与继承/元类的关系：复杂时可升级到元类

核心概念:
- 类也是对象：可以像函数一样被传入/返回
- 类装饰器适合做“轻量统一增强”

使用场景:
- 给多个数据类统一注入方法（但现代更常用 dataclass）
- 注册插件/组件：装饰器把类注册到全局 registry
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar


T = TypeVar("T", bound=type)


def auto_repr(cls: T) -> T:
    # 轻量示例：给类自动生成 __repr__
    # 真实项目更推荐 dataclasses 或 attrs/pydantic 等成熟方案
    # [概念] class decorator（类装饰器）
    # 定义：接收一个类对象，返回增强后的类（或原类）；属于“类也是对象”的直接应用。
    # 在此处作用：若类未定义 __repr__，在装饰阶段注入一个基于 __dict__ 的通用 __repr__。
    # 关联：
    # - dataclass/metaclass：更复杂/更强的类级增强可用 dataclass 或元类；类装饰器适合轻量改动与注册。
    # 数据流：定义 Task 时应用 @auto_repr -> 解释器执行 Task = auto_repr(Task) -> 若无 __repr__ 则通过 setattr 注入 -> print(Task(...)) 使用注入的方法。
    if "__repr__" in cls.__dict__:
        return cls

    def __repr__(self) -> str:  # type: ignore[no-untyped-def]
        # [概念] instance __dict__（实例字典）
        # 定义：常规类的实例属性存储在 __dict__；遍历它可以获取所有字段名与值。
        # 在此处作用：动态拼接 k=v 形成可读的对象表示。
        # 关联：带 __slots__ 的类可能没有 __dict__；此实现是“轻量示例”，不处理复杂边界。
        fields = ", ".join(f"{k}={v!r}" for k, v in self.__dict__.items())
        return f"{cls.__name__}({fields})"

    setattr(cls, "__repr__", __repr__)
    return cls


@auto_repr
class Task:
    def __init__(self, task_id: int, title: str) -> None:
        self.task_id = task_id
        self.title = title


@dataclass
class BetterTask:
    # 对比：dataclass 更强、更规范
    task_id: int
    title: str


def main() -> None:
    print("=== 1) 类装饰器注入 __repr__ ===")
    t = Task(1, "learn decorators")
    print(t)

    print("\n=== 2) dataclass 对比 ===")
    bt = BetterTask(2, "use dataclass")
    print(bt)

    print(
        "\n=== 总结 ===\n"
        "- 类装饰器适合轻量增强与注册。\n"
        "- 数据对象优先用 dataclass；类装饰器属于“可选技巧”。\n"
    )


if __name__ == "__main__":
    main()
