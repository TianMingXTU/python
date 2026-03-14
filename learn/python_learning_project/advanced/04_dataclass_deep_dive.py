"""
文件名: 04_dataclass_deep_dive.py
主题: dataclass 深入（default_factory、post_init、frozen、slots）

学习目标:
1. 掌握 field(default_factory=...) 解决可变默认值问题
2. 理解 __post_init__：在 dataclass 生成 __init__ 后做校验/派生字段
3. 了解 frozen/slots 的价值与边界

核心概念:
- dataclass 让“数据对象”更轻量、更不容易写错
- default_factory：每次创建实例都生成新对象
- __post_init__：集中做校验与派生字段计算
- frozen：不可变（类似只读），更适合当配置/缓存 key
- slots：减少内存占用、限制动态加属性（对大量对象有用）

使用场景:
- 配置对象、DTO、事件消息、领域实体（偏数据）
"""

from __future__ import annotations

import inspect
from dataclasses import dataclass, field


_DATACLASS_HAS_SLOTS = "slots" in inspect.signature(dataclass).parameters


def dataclass_maybe_slots(*, slots: bool = False, **kwargs):
    # [概念] decorator factory（装饰器工厂）
    # 定义：装饰器工厂是“返回装饰器的函数”，常用于把环境差异/配置参数封装起来，再统一应用到多个目标上。
    # 在此处作用：根据当前 Python 版本是否支持 dataclass(slots=...)，返回“带或不带 slots”能力的 dataclass 装饰器。
    # 关联：
    # - dataclass：dataclass 本身是一个 class decorator，会在类定义完成后生成 __init__/__repr__/__eq__ 等方法。
    # - inspect.signature：用反射判断 dataclass 是否接受 slots 参数，避免在 Python 3.9 下直接抛 TypeError。
    # 数据流：模块 import 时先计算 _DATACLASS_HAS_SLOTS -> 调用 dataclass_maybe_slots(...) 返回一个“可用的 dataclass 装饰器” -> 装饰器接收 class 并返回增强后的 class。
    if slots and _DATACLASS_HAS_SLOTS:
        return dataclass(slots=True, **kwargs)
    return dataclass(**kwargs)


@dataclass_maybe_slots(slots=True)
class Basket:
    # default_factory 是解决“可变默认值”的 dataclass 方式
    # [概念] default_factory（可变默认值的正确写法）
    # 定义：default_factory 是一个“零参数工厂函数”，dataclass 在每次创建实例时都会调用它产生新对象作为默认值。
    # 在此处作用：items: list[str] 每次 Basket() 都得到一个全新的 list，避免多个实例共享同一个默认 list（经典坑）。
    # 关联：
    # - mutable default：普通函数参数默认值/类属性默认值若是 list/dict 等可变对象，可能被多个实例共享导致串数据。
    # 数据流：Basket() -> dataclass 生成的 __init__ 检测未传 items -> 调用 default_factory=list -> 得到新 list -> 绑定到 self.items。
    items: list[str] = field(default_factory=list)

    def add(self, item: str) -> None:
        self.items.append(item)


@dataclass_maybe_slots(frozen=True, slots=True)
class AppConfig:
    host: str
    port: int
    debug: bool = False

    def __post_init__(self) -> None:
        # [概念] __post_init__（初始化后钩子）
        # 定义：__post_init__ 会在 dataclass 自动生成的 __init__ 运行结束后被调用，用于做校验、派生字段计算、归一化等。
        # 在此处作用：把 host/port 的合法性校验集中在一个入口，保证 AppConfig 一旦构造成功就处于有效状态。
        # 关联：
        # - frozen dataclass：当 frozen=True 时，实例字段不可变；__post_init__ 若需赋值只能用 object.__setattr__（本例只做校验）。
        # - fail fast：配置错误应尽早暴露，避免服务运行后才因配置错误崩溃。
        # 数据流：AppConfig(host, port, debug) -> __init__ 写入字段 -> 调用 __post_init__ 校验 -> 若不合法 raise ValueError，中断创建流程。
        if not self.host:
            raise ValueError("host 不能为空")
        if not (1 <= self.port <= 65535):
            raise ValueError("port 必须在 1..65535")


@dataclass_maybe_slots(slots=True)
class User:
    email: str
    username: str = field(init=False)

    def __post_init__(self) -> None:
        # 派生字段：username 根据 email 计算，调用方不需要传
        # [概念] field(init=False)（派生字段）
        # 定义：init=False 表示该字段不出现在 __init__ 参数列表中，通常用于“由其他字段计算得到”的派生字段。
        # 在此处作用：username 不允许外部传入，避免出现 email 与 username 不一致；统一在 __post_init__ 内按规则生成。
        # 关联：
        # - 数据一致性：派生字段把“同一事实”的多个表示绑定在一个计算规则里，避免重复来源导致不一致。
        # - normalization：这里把用户名统一 lower()，属于输入归一化的一种常见做法。
        # 数据流：User(email) -> __init__ 只接收 email -> __post_init__ 解析 email -> 计算 username -> 写入 self.username。
        if "@" not in self.email:
            raise ValueError("email 非法")
        self.username = self.email.split("@", maxsplit=1)[0].lower()


def main() -> None:
    print("=== 1) default_factory：每次新建 list ===")
    b1 = Basket()
    b2 = Basket()
    b1.add("apple")
    print("b1.items =", b1.items)
    print("b2.items =", b2.items)

    print("\n=== 2) frozen + __post_init__ 校验 ===")
    cfg = AppConfig(host="127.0.0.1", port=8000, debug=True)
    print("cfg =", cfg)
    try:
        _ = AppConfig(host="", port=99999)
    except ValueError as exc:
        print("预期错误：", exc)

    print("\n=== 3) 派生字段：init=False + __post_init__ ===")
    u = User(email="Alice@example.com")
    print("user.email =", u.email, "user.username =", u.username)

    print(
        "\n=== 总结 ===\n"
        "- dataclass 适合数据对象；default_factory 避免可变默认值陷阱。\n"
        "- __post_init__ 适合校验与派生字段。\n"
        "- frozen/slots 在大量对象或配置对象上很有价值，但会限制灵活性。\n"
    )


if __name__ == "__main__":
    main()
