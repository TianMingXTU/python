"""
文件名: 02_inheritance_and_polymorphism.py
主题: 继承与多态（封装/继承/多态的工程化理解）

学习目标:
1. 理解继承：复用与扩展，但不要滥用
2. 理解多态：同一接口，不同实现（面向接口编程）
3. 学会用组合替代继承（当继承导致耦合过高时）

核心概念:
- 封装：隐藏内部细节，对外提供稳定接口
- 继承：is-a 关系，子类扩展/重写父类行为
- 多态：调用方依赖“接口”，不依赖具体实现

使用场景:
- 统一接口：多种存储（内存/文件/数据库）实现同一 Repository 接口
- 策略模式：不同算法实现同一 Processor 接口
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Message:
    level: str
    text: str


class Sink(Protocol):
    # 结构化接口：只要实现 write(msg) 即可
    # [概念] Protocol interface（面向接口）
    # 定义：Protocol 表达“需要哪些方法/属性”，调用方依赖接口而不是具体类；这使得实现可替换、可扩展。
    # 在此处作用：Logger 只要求 sink 有 write(Message) 能力，因此 ConsoleSink/BufferedSink 都可注入使用。
    # 关联：
    # - dependency injection：把依赖（sink）作为参数注入，而不是在 Logger 内部硬编码创建，便于测试与扩展。
    # 数据流：Logger 持有 sink 引用 -> info/error 构造 Message -> 调用 sink.write(msg) 交给具体实现处理。
    def write(self, msg: Message) -> None: ...


class ConsoleSink:
    def write(self, msg: Message) -> None:
        print(f"[{msg.level}] {msg.text}")


class BufferedSink:
    def __init__(self) -> None:
        self._buffer: list[Message] = []

    def write(self, msg: Message) -> None:
        self._buffer.append(msg)

    def flush(self) -> list[Message]:
        out = self._buffer[:]
        self._buffer.clear()
        return out


class Logger:
    # 组合优于继承：Logger 组合一个 Sink，而不是继承一个“复杂基类”
    # [概念] composition over inheritance（组合优于继承）
    # 定义：通过“持有另一个对象并委托给它”来复用行为，通常比继承更灵活、耦合更低。
    # 在此处作用：Logger 不继承某个 Sink 基类，而是把 Sink 作为成员 _sink；因此更容易替换输出策略（控制台/缓冲/文件/网络）。
    # 关联：
    # - strategy pattern：不同 Sink 实现就是不同策略；Logger 的对外接口不变。
    # 数据流：构造 Logger(sink) 保存 _sink -> 调用 info/error 时创建 Message -> 交给 _sink.write 执行具体输出。
    def __init__(self, sink: Sink) -> None:
        self._sink = sink

    def info(self, text: str) -> None:
        self._sink.write(Message(level="INFO", text=text))

    def error(self, text: str) -> None:
        self._sink.write(Message(level="ERROR", text=text))


class Animal:
    def speak(self) -> str:
        # [概念] abstract method（抽象方法的“清晰失败”）
        # 定义：基类中未实现的方法应显式失败（raise NotImplementedError），提示子类必须重写；避免静默返回错误结果。
        # 在此处作用：Animal.speak 作为接口契约，要求子类提供具体“发声”实现；未实现时立即报错。
        # 关联：在更严格的设计里可用 abc.ABC + @abstractmethod 声明抽象基类。
        # 数据流：若直接调用 Animal().speak() -> 立即抛 NotImplementedError；子类覆盖后则执行子类实现并返回字符串。
        raise NotImplementedError


class Dog(Animal):
    def speak(self) -> str:
        return "woof"


class Cat(Animal):
    def speak(self) -> str:
        return "meow"


def demo_polymorphism() -> None:
    print("=== 1) 多态：同一接口，不同实现 ===")
    # [概念] polymorphism（多态）
    # 定义：调用方依赖共同接口（这里是 speak），实际运行时根据对象的真实类型选择对应实现（动态分派）。
    # 在此处作用：animals 列表里混合 Dog/Cat，但 for 循环统一调用 a.speak()，输出随对象类型变化。
    # 关联：
    # - LSP（里氏替换原则）：子类应可在不破坏语义的前提下替换基类使用。
    # 数据流：for 遍历 animals -> 每次取出 a -> 调用 a.speak() -> Python 根据 a 的真实类型找到 Dog.speak/Cat.speak 执行 -> 返回字符串并打印。
    animals: list[Animal] = [Dog(), Cat()]
    for a in animals:
        print(type(a).__name__, "=>", a.speak())


def demo_interface_oriented() -> None:
    print("\n=== 2) 面向接口编程：Logger + Sink ===")
    logger_console = Logger(ConsoleSink())
    logger_console.info("service started")

    buffered = BufferedSink()
    logger_buffered = Logger(buffered)
    logger_buffered.info("buffered 1")
    logger_buffered.error("buffered 2")
    print("buffer flush =>", buffered.flush())


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) 滥用继承：
    # 当你只是想“复用代码”，优先考虑组合/委托
    # 继承更适合“语义 is-a”而不是“方便复制粘贴”

    # 2) 基类方法不抛异常导致子类忘记实现也不报错
    # 基类默认实现应清晰失败（NotImplementedError），避免静默错误


def main() -> None:
    demo_polymorphism()
    demo_interface_oriented()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 多态是 OOP 的核心收益：调用方依赖接口，扩展实现成本低。\n"
        "- 继承容易引入强耦合；很多时候组合更简单、更可维护。\n"
        "- Protocol 能帮助你写出更“面向接口”的 Python。\n"
    )


if __name__ == "__main__":
    main()
