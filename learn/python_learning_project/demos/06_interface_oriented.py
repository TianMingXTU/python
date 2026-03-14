"""
文件名: 06_interface_oriented.py
主题: 面向接口的小示例（Protocol + 可替换实现）

学习目标:
1. 理解“面向接口”是降低耦合、提高可测试性的关键
2. 学会用 Protocol 表达结构化接口
3. 用一个真实场景：通知（Email/SMS/Mock）可替换实现

核心概念:
- Protocol：结构化类型（duck typing 的静态化表达）
- 依赖倒置：高层模块依赖抽象，不依赖具体实现

使用场景:
- 抽象外部依赖：发送邮件、发短信、支付、存储
- 测试中替换实现：Mock/Stub
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Notification:
    user_id: int
    message: str


class Notifier(Protocol):
    # [概念] Protocol（结构化接口）
    # 定义：typing.Protocol 用“鸭子类型”的方式声明所需方法签名；任何实现了该签名的对象都被视为符合接口。
    # 在此处作用：抽象出发送通知的能力，高层代码依赖这个抽象而非具体实现（依赖倒置原则）。
    # 数据流：业务层只依赖 Notifier.send -> 运行时注入 Email/SMS/Mock 实例 -> 调用 send 完成发送。
    def send(self, n: Notification) -> None: ...


class EmailNotifier:
    def send(self, n: Notification) -> None:
        print(f"[email] to user={n.user_id}: {n.message}")


class SmsNotifier:
    def send(self, n: Notification) -> None:
        print(f"[sms] to user={n.user_id}: {n.message}")


class MockNotifier:
    def __init__(self) -> None:
        self.sent: list[Notification] = []

    def send(self, n: Notification) -> None:
        self.sent.append(n)
        # [概念] Test Double（测试替身）
        # 定义：Mock/Stub/Fake 等测试替身用于隔离外部副作用并记录交互。
        # 在此处作用：不真正发送，只把通知记录到列表，便于断言与验证。


class NotificationService:
    def __init__(self, notifier: Notifier) -> None:
        # [概念] Dependency Injection（依赖注入）
        # 定义：通过构造函数/参数将依赖的抽象传入，而非在内部 new 具体实现，从而实现可替换与可测试。
        # 在此处作用：持有 Notifier 抽象，运行时可注入 Email/SMS/Mock 任意实现。
        self._notifier = notifier

    def welcome(self, user_id: int) -> None:
        self._notifier.send(Notification(user_id=user_id, message="welcome!"))


def main() -> None:
    print("=== 1) 生产实现：Email/SMS 可替换 ===")
    NotificationService(EmailNotifier()).welcome(1)
    NotificationService(SmsNotifier()).welcome(2)

    print("\n=== 2) 测试实现：Mock ===")
    mock = MockNotifier()
    svc = NotificationService(mock)
    svc.welcome(42)
    print("mock.sent =", mock.sent)

    print(
        "\n=== 总结 ===\n"
        "- 面向接口能让实现可替换，扩展与测试成本更低。\n"
        "- Protocol 把 duck typing 变成可被工具检查的契约。\n"
    )


if __name__ == "__main__":
    main()
