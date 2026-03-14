"""
文件名: 06_type_hints_typing.py
主题: 类型注解与 typing 基础使用

学习目标:
1. 理解类型注解的定位：给人和工具看的“契约”，不改变运行时语义
2. 掌握常用类型：list/dict/tuple/Optional/Union/Callable/Protocol
3. 学会写更清晰的函数签名，并把类型信息用于设计 API

核心概念:
- 类型注解是“静态信息”：运行时不会自动校验
- Python 3.10+ 支持 | 表达 Union：str | None
- Protocol（结构化类型）：面向接口编程的关键工具之一

使用场景:
- 大型项目：减少“传错类型”的隐性 bug
- 团队协作：让 API 意图更明确，IDE 自动补全更准确
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterable, Protocol


class SupportsClose(Protocol):
    # Protocol 是“结构化类型”：只要对象有 close() 方法就算匹配
    # [概念] Protocol（结构化类型，structural subtyping）
    # 定义：Protocol 用“是否具备某些属性/方法”来判断类型兼容性，而不要求显式继承某个基类（duck typing 的静态化表达）。
    # 在此处作用：SupportsClose 约束“需要 close()”这一能力；任何实现 close(self)->None 的对象都可作为 SupportsClose 传入 use_resource。
    # 关联：
    # - duck typing：运行时 Python 本就常按能力使用对象；Protocol 让这种模式在静态类型检查中可表达。
    # - ABC：抽象基类是名义类型（nominal typing），通常要求继承；Protocol 不要求。
    # 数据流：类型检查器在分析时只关心对象是否有 close 方法；运行时仍按正常 attribute lookup 调用 resource.close()。
    def close(self) -> None: ...


def use_resource(resource: SupportsClose, fn: Callable[[], str]) -> str:
    # [概念] type hints（类型注解）是静态契约
    # 定义：类型注解主要服务阅读、IDE 与静态检查器（mypy/pyright）；运行时不会自动做类型校验。
    # 在此处作用：use_resource 明确要求 resource 具备 close()，fn 是一个零参数返回 str 的可调用对象；帮助调用方正确传参并获得补全提示。
    # 关联：
    # - Callable：表达“可调用对象”的签名约束，常用于回调、策略函数、依赖注入。
    # - context manager：此函数手写了 try/finally 资源释放；with/上下文管理器是更通用的语言级抽象（见 advanced/02_context_manager.py）。
    # 数据流：调用方传入 resource 与 fn -> try 执行 fn 得到结果 -> finally 无论是否异常都调用 resource.close() -> 返回结果或继续抛异常。
    #
    # 类型注解表达的是“期望你传什么进来”
    try:
        return fn()
    finally:
        resource.close()


def average(nums: Iterable[float]) -> float:
    # [概念] Iterable（可迭代对象）
    # 定义：Iterable 是能被 iter(...) 获取迭代器的对象；它不要求可重复迭代（例如 generator 也满足 Iterable）。
    # 在此处作用：average 接受 Iterable[float] 而不是 list[float]，让函数可处理 list/tuple/generator 等多种输入，提高复用性。
    # 关联：
    # - iterator protocol：for n in nums 会把 nums 转为迭代器并逐个消费；若 nums 是一次性迭代器，消费后不能重复遍历。
    # 数据流：nums -> for 循环逐个读取 n 累加 total/count -> count==0 时 raise -> 否则 total/count 返回平均值。
    total = 0.0
    count = 0
    for n in nums:
        total += n
        count += 1
    if count == 0:
        raise ValueError("nums 不能为空")
    return total / count


@dataclass(frozen=True)
class FakeResource:
    name: str
    closed: bool = False

    def close(self) -> None:
        # dataclass frozen=True 不允许直接赋值，这里只做演示输出
        # [概念] frozen dataclass（冻结数据类）
        # 定义：frozen=True 会让 dataclass 生成的实例字段不可变（阻止常规赋值），更适合表示配置/值对象。
        # 在此处作用：FakeResource 用于演示“满足 SupportsClose 即可使用”；close 只打印，不修改状态，避免触发 frozen 限制。
        # 关联：若在 frozen 对象中必须改字段，只能用 object.__setattr__，但通常代表你可能不该用 frozen。
        # 数据流：use_resource 的 finally 调用 r.close() -> 这里执行 print 输出“资源已关闭”的信息。
        print(f"resource {self.name} closed")


def common_mistakes() -> None:
    print("\n=== 常见误区 ===")

    # 1) 以为类型注解能阻止错误：
    # 运行时仍然可以传错类型，错误会在运行时报出来（或更隐蔽地变成逻辑 bug）
    # 静态检查需要 mypy/pyright 等工具；本项目重点在“理解与正确使用”

    # 2) 写过于复杂的类型让代码难读：
    # 类型注解应该服务可读性与正确性，不是炫技


def main() -> None:
    print("=== 1) Iterable 类型：函数更通用 ===")
    print("average([1,2,3]) =", average([1.0, 2.0, 3.0]))
    print("average((1,2,3)) =", average((1.0, 2.0, 3.0)))

    print("\n=== 2) Protocol：面向接口而非具体类型 ===")
    r = FakeResource("demo")
    result = use_resource(r, lambda: "work done")
    print("result =", result)

    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 类型注解是契约：帮助阅读、IDE、静态检查，不会自动做运行时校验。\n"
        "- 用 Iterable/Protocol 等抽象类型，能让函数更通用、更易复用。\n"
        "- 类型要写得“够用且可读”，避免过度复杂。\n"
    )


if __name__ == "__main__":
    main()
