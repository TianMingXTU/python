"""
文件名: 03_metaclass_intro.py
主题: metaclass（元类）入门：类也是对象，类由元类“创建”

学习目标:
1. 建立元类的直觉：对象由类创建，类由元类创建
2. 理解何时需要元类：统一约束/注册/自动改写类
3. 用一个简单示例：自动注册子类（插件机制）

核心概念:
- type 是默认元类：class Foo: ... 等价于 Foo = type("Foo", bases, attrs)
- 元类可重写 __new__/__init__ 来控制类创建过程

使用场景:
- ORM/序列化框架：扫描字段声明，生成元数据
- 插件系统：自动注册实现类
- 统一约束：禁止某些属性、强制命名规则（谨慎使用）
"""

from __future__ import annotations


class PluginMeta(type):
    registry: dict[str, type] = {}

    def __new__(mcls, name: str, bases: tuple[type, ...], attrs: dict) -> type:
        # [概念] metaclass（元类）
        # 定义：metaclass 是“创建类对象”的类；对象由 class 创建，而 class 本身由 metaclass 创建（默认 metaclass 是 type）。
        # 在此处作用：PluginMeta 通过重写 metaclass.__new__，在“类创建完成的瞬间”执行统一逻辑（这里是自动注册子类）。
        # 关联：
        # - class statement：执行 `class X(...): ...` 时，会收集类体中的名字形成 attrs，再调用 metaclass(name, bases, attrs) 创建类对象。
        # - descriptor/__set_name__：类创建阶段也会触发 descriptor 的绑定回调；这类“框架级编排”通常发生在 metaclass 流程中。
        # - __init_subclass__：很多“注册子类”需求也可用 __init_subclass__ 实现；metaclass 更底层、更强但也更重。
        # 数据流（类创建过程）：
        # 1) 执行类体，得到 attrs（类属性/方法等）
        # 2) 调用 PluginMeta.__new__(mcls, name, bases, attrs) 创建 class 对象 cls
        # 3) cls 创建完成后，本函数把它放入 registry，使后续可以通过字符串 key 找到实现类
        cls = super().__new__(mcls, name, bases, attrs)
        # 跳过基类本身，只注册真正的插件实现
        if name != "BasePlugin":
            # [概念] registry（注册表）
            # 定义：registry 是一个 name -> class 的映射，用来实现“按名称发现实现类”的插件机制。
            # 在此处作用：把每个插件实现类（UpperPlugin/RepeatPlugin）注册到 PluginMeta.registry，main 里可用字符串反查类并实例化。
            # 关联：
            # - factory pattern：registry 常与工厂函数一起使用（name -> class -> instance），把选择逻辑从业务代码中抽离。
            # - dependency injection：上层通过 name 选择实现类，本质是可替换实现的一种形式。
            # 数据流：定义子类时触发 __new__ -> 计算 key -> registry[key] = cls -> 运行时通过 key 找到 cls。
            key = attrs.get("name", name)
            mcls.registry[str(key)] = cls
        return cls


class BasePlugin(metaclass=PluginMeta):
    name: str = "base"

    def run(self, text: str) -> str:
        raise NotImplementedError


class UpperPlugin(BasePlugin):
    name = "upper"

    def run(self, text: str) -> str:
        return text.upper()


class RepeatPlugin(BasePlugin):
    name = "repeat"

    def run(self, text: str) -> str:
        return text + text


def main() -> None:
    print("=== 1) 元类注册表 ===")
    print("registry keys =", sorted(PluginMeta.registry))

    print("\n=== 2) 通过名字创建并运行插件 ===")
    plugin_name = "upper"
    plugin_cls = PluginMeta.registry[plugin_name]
    plugin = plugin_cls()
    print(plugin_name, "=>", plugin.run("hello"))

    print(
        "\n=== 总结 ===\n"
        "- 元类控制“类的创建过程”，适合框架级能力。\n"
        "- 绝大多数业务代码不需要元类：优先用装饰器/工厂函数/注册表。\n"
        "- 面试常问：type 是什么？答：默认元类，也是所有新式类的基元。\n"
    )


if __name__ == "__main__":
    main()
