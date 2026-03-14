"""
文件名: 01_class_and_object.py
主题: 面向对象基础（class/对象/__init__/属性/方法/类属性）

学习目标:
1. 理解 class 的作用：把数据与行为组织在一起
2. 掌握实例属性/类属性/实例方法/类方法/静态方法的差异
3. 学会在真实场景中选择“函数”还是“类”

核心概念:
- 类（class）：对象的“蓝图”
- 对象（object）：类的实例，拥有状态（属性）与行为（方法）
- __init__：初始化实例状态
- 类属性：所有实例共享；实例属性：每个实例独有
- @classmethod / @staticmethod：不同的绑定方式

使用场景:
- 领域建模：User/Order/Task 等
- 管理状态：连接池、缓存、限流器（带状态的对象更自然）
"""

from __future__ import annotations

from dataclasses import dataclass


class User:
    # 类属性：所有实例共享
    # [概念] class attribute（类属性）
    # 定义：定义在类体中的属性属于类对象本身；所有实例默认共享同一份值（除非实例上覆盖同名属性）。
    # 在此处作用：platform 表示“默认平台”，作为全局默认配置；通过 User.platform 修改会影响未被实例遮蔽的所有实例读取结果。
    # 关联：
    # - instance attribute：self.xxx 写入的是实例字典/槽位，属于每个对象独立状态。
    # 数据流：访问 u.platform -> 先查实例属性 -> 若无则回退到类属性 User.platform -> 取值返回。
    platform: str = "web"

    def __init__(self, username: str, age: int) -> None:
        # 实例属性：每个实例自己的状态
        # [概念] __init__（实例初始化）
        # 定义：__init__ 在实例创建后被调用，用于把外部输入写入实例状态；它不负责创建实例（创建由 __new__ 完成）。
        # 在此处作用：把 username/age 绑定为实例属性，并在入口处做 strip/lower 规范化，保证对象内部状态一致。
        # 关联：
        # - data validation：真实项目里通常还会校验 age 的范围，避免脏数据进入对象。
        # 数据流：调用 User("Alice",20) -> 创建实例 -> 执行 __init__ -> 写入 self.username/self.age -> 返回后实例可被方法使用。
        self.username = username.strip().lower()
        self.age = age

    def is_adult(self) -> bool:
        return self.age >= 18

    @classmethod
    def from_email(cls, email: str, age: int) -> "User":
        # 类方法通常用于“替代构造器”：从另一种输入构造实例
        # [概念] @classmethod（类方法）与 alternative constructor（替代构造器）
        # 定义：类方法的第一个参数是 cls（类对象），可用于创建并返回 cls 的实例；子类调用时 cls 会指向子类。
        # 在此处作用：从 email 推导 username，再用 cls(...) 构造对象，让“构造规则”集中在类内部。
        # 关联：
        # - factory method：类方法常用于实现工厂/多种输入形式构造，减少外部散落的解析逻辑。
        # 数据流：传入 email/age -> split 提取 username -> 调用 cls(username=..., age=...) -> 返回新实例。
        username = email.split("@", maxsplit=1)[0]
        return cls(username=username, age=age)

    @staticmethod
    def normalize_username(text: str) -> str:
        # 静态方法不依赖 cls/self，只是“和类放在一起更合理”的工具函数
        # [概念] @staticmethod（静态方法）
        # 定义：静态方法不会自动接收 self/cls，本质上只是挂在类命名空间里的普通函数。
        # 在此处作用：把“用户名规范化”与 User 领域放在一起，便于发现与复用；但它不需要访问实例/类状态。
        # 关联：若方法需要访问类属性或构造实例，应使用 @classmethod；需要访问实例状态则用普通实例方法。
        # 数据流：调用 User.normalize_username("  Hello  ") -> 直接执行函数体 -> 返回规范化字符串。
        return text.strip().lower()


@dataclass
class Product:
    # dataclass 是“常见工程化写法”：适合数据对象
    # - 自动生成 __init__/__repr__/__eq__
    # - 更少模板代码、更不容易写错
    # [概念] dataclass（数据类）
    # 定义：dataclasses.dataclass 会根据字段声明自动生成初始化、比较、展示等样板代码，适合“主要承载数据”的对象。
    # 在此处作用：Product 只描述 sku/price 两个字段，不需要手写 __init__/__repr__，减少重复代码与出错点。
    # 关联：
    # - frozen：可选将对象设为不可变值对象；与业务需求匹配时能减少状态被意外修改。
    # 数据流：调用 Product(sku="...", price=...) -> dataclass 生成的 __init__ 绑定字段 -> print 时使用生成的 __repr__ 输出。
    sku: str
    price: float


def demo_instance_and_class_attrs() -> None:
    print("=== 1) 实例属性 vs 类属性 ===")
    u1 = User("Alice", 20)
    u2 = User("Bob", 17)

    print("u1.platform =", u1.platform)
    print("u2.platform =", u2.platform)

    # 修改类属性会影响所有实例（除非某个实例上覆盖了同名属性）
    User.platform = "mobile"
    print("User.platform changed to mobile")
    print("u1.platform =", u1.platform)
    print("u2.platform =", u2.platform)

    # 在实例上设置同名属性会“遮蔽”类属性（容易造成困惑）
    u1.platform = "desktop"
    print("u1.platform（实例遮蔽）=", u1.platform)
    print("u2.platform（仍是类属性）=", u2.platform)


def demo_methods() -> None:
    print("\n=== 2) 实例方法/类方法/静态方法 ===")
    u = User.from_email("carol@example.com", age=30)
    print("from_email =>", u.username, u.age, "is_adult =", u.is_adult())
    print("normalize_username =>", User.normalize_username("  Hello  "))


def demo_dataclass() -> None:
    print("\n=== 3) dataclass 作为数据对象 ===")
    p = Product(sku="SKU-001", price=19.9)
    print("product =", p)


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) 把“类属性当成实例状态”使用
    # 如果你想每个实例一个独立值，不要放在类属性上

    # 2) __init__ 忘记 self：这是 Python 绑定方法的语法要求
    # def __init__(username: str): ...  # 少了 self 会导致调用错误


def main() -> None:
    demo_instance_and_class_attrs()
    demo_methods()
    demo_dataclass()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 类用来组织“数据+行为”；数据对象常用 dataclass。\n"
        "- 类属性共享，实例属性独立；同名会发生遮蔽。\n"
        "- 类方法常作替代构造器；静态方法是与类相关的工具函数。\n"
    )


if __name__ == "__main__":
    main()
