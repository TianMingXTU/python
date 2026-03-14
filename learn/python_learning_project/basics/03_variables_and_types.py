"""
文件名: 03_variables_and_types.py
主题: 变量与基本数据类型（int/float/bool/str/None）

学习目标:
1. 理解“变量是引用”而不是“变量是盒子”
2. 掌握常见基础类型的创建、使用与差异
3. 学会用 type / isinstance 做类型判断，并理解它们的边界

核心概念:
- 变量绑定：name -> object（对象在堆上，变量只是名字/引用）
- 基本类型：int / float / bool / str / NoneType
- 类型判断：type(x) vs isinstance(x, T)

使用场景:
- 数据清洗：把字符串输入转换成数值
- 参数校验：对外 API 判断入参是否为期望类型（更推荐 duck typing + 明确错误）
"""

from __future__ import annotations

from typing import Any


def demo_basic_types() -> None:
    print("=== 1) 基本类型示例 ===")

    age: int = 18
    price: float = 12.5
    is_vip: bool = True
    username: str = "alice"
    missing_value = None  # type: NoneType

    # [概念] basic types（基础类型）
    # 定义：int/float/bool/str/NoneType 是最常用的内置类型，提供数值计算、文本处理与“空值”表达。
    # 在此处作用：演示变量注解（type hints）如何表达“期望类型”，并观察实际运行时 type(...) 的结果。
    # 关联：
    # - type hints：注解主要给人和工具看的，不会自动阻止你把别的类型赋给变量（运行时仍可发生）。
    # - truthiness：bool(x) 的真值规则影响 if/and/or 的数据流。
    # 数据流：赋值语句把名字绑定到对象 -> print 读取对象 -> type/ isinstance 查询对象的运行时类型。
    #
    # [概念] bool is subclass of int（bool 是 int 的子类）
    # 定义：在 CPython 中 bool 继承自 int，因此 True/False 既是布尔值也是整数 1/0 的一种特殊表示。
    # 在此处作用：展示 isinstance(True, int) 为 True 的原因，提醒做“整数校验”时要考虑是否排除 bool。
    # 关联：
    # - input validation：例如年龄/数量字段通常希望是 int 但不接受 bool。
    # 数据流：isinstance(is_vip, int) 走 MRO（方法解析顺序）判断继承关系 -> 返回 True。
    print("age =", age, "type =", type(age))
    print("price =", price, "type =", type(price))
    print("is_vip =", is_vip, "type =", type(is_vip), "isinstance(is_vip, int) =", isinstance(is_vip, int))
    print("username =", username, "type =", type(username))
    print("missing_value =", missing_value, "type =", type(missing_value))


def demo_variable_is_reference() -> None:
    print("\n=== 2) 变量是引用（绑定） ===")

    a = [1, 2, 3]
    # [概念] name binding（名字绑定）与 alias（别名）
    # 定义：Python 的“变量”本质是名字到对象的绑定；`b = a` 不会复制列表，只是让 b 成为同一对象的另一个名字。
    # 在此处作用：说明为什么对 b 的原地修改（append）会反映到 a：因为两者共享同一个 list 对象。
    # 关联：
    # - mutability（可变性）：list 是 mutable object，原地操作会改变对象自身；若是 str/int 等不可变对象，重新赋值会创建新对象并重新绑定名字。
    # - function arguments：函数参数传递传的是对象引用（绑定），对可变对象的修改会在调用方可见。
    # 数据流：创建 list 对象 -> a 指向它 -> b 指向同一对象 -> b.append 修改对象内部数组 -> a 读到同一个对象的最新状态。
    b = a
    b.append(4)

    # 为什么要理解这个？
    # - 真实开发中，函数参数传递、缓存、全局状态都和“引用共享”有关
    print("a =", a)
    print("b =", b)
    print("a is b ?", a is b)


def demo_type_vs_isinstance(value: Any) -> None:
    print("\n=== 3) type 与 isinstance ===")

    # type(x) == T：严格相等（不包含子类）
    # isinstance(x, T)：包含子类（更常用）
    # [概念] type(...) vs isinstance(...)
    # 定义：type(x) 返回对象的“具体类型”；isinstance(x, T) 判断对象是否为 T 或其子类的实例。
    # 在此处作用：展示“严格类型相等”与“包含继承关系”的差异，避免用 type(...) == int 误判 bool 等子类。
    # 关联：
    # - inheritance：isinstance 体现面向对象的替换原则（子类可当父类使用）。
    # - Protocol/duck typing：真实工程更常依赖“是否有某能力/方法”，而不是严格类型。
    # 数据流：type(value) 直接读取对象头部类型指针；isinstance 递归检查类层级（MRO）匹配。
    print("value =", value, "type =", type(value))
    print("type(value) == int ?", type(value) == int)
    print("isinstance(value, int) ?", isinstance(value, int))

    # 易混淆点：bool 是 int 的子类
    # 如果你希望排除 bool，请显式判断：
    if isinstance(value, int) and not isinstance(value, bool):
        print("这是 int（但不是 bool）")
    elif isinstance(value, bool):
        print("这是 bool")


def common_mistakes() -> None:
    print("\n=== 常见错误示例（解释为什么）===")

    # [概念] None singleton（None 单例）与 identity（身份）
    # 定义：None 是全局唯一的单例对象，用来表达“缺失/无值”；is 比较的是对象身份（是否同一对象）。
    # 在此处作用：判断“是否为 None”应使用 `is None`，语义更明确且不受 __eq__ 重载影响。
    # 关联：
    # - equality（==）：调用 __eq__ 比较值；对自定义对象可能被重载，语义不总是“是否缺失”。
    # 数据流：x is None 走指针身份比较 -> 常量时间；x == None 可能触发 __eq__ 逻辑并产生额外副作用/开销。
    x = None
    print("x is None ?", x is None)

    # 2) 把输入当成数字直接运算（实际经常是 str）
    user_input = "12"
    try:
        result = user_input + 3  # type: ignore[operator]
        print(result)  # 这行不会执行
    except TypeError as exc:
        print("错误：字符串不能直接和整数相加 ->", exc)


def main() -> None:
    demo_basic_types()
    demo_variable_is_reference()
    demo_type_vs_isinstance(True)
    demo_type_vs_isinstance(123)
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 变量是名字/引用，赋值是“重新绑定”，不是复制对象。\n"
        "- bool 是 int 的子类，类型判断时注意排除。\n"
        "- 判断 None 用 is/is not；参数校验优先给出清晰异常。\n"
    )


if __name__ == "__main__":
    main()
