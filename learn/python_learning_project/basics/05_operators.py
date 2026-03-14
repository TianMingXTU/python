"""
文件名: 05_operators.py
主题: 运算符（算术/比较/逻辑/赋值/位/成员/身份）

学习目标:
1. 掌握常见运算符的行为与优先级直觉
2. 分清 == 和 is 的语义差异（非常高频的面试点与坑点）
3. 理解短路逻辑与位运算的典型用法

核心概念:
- 算术：+ - * / // % **
- 比较：== != < <= > >=
- 逻辑：and / or / not（短路）
- 赋值：= += -= ... 以及“海象运算符” :=
- 位运算：& | ^ ~ << >>
- 成员：in / not in
- 身份：is / is not（比较是否同一对象）

使用场景:
- 参数默认值：x is None
- 解析标志位：位运算（权限、状态组合）
- 逻辑短路：在保证安全前提下减少分支
"""

from __future__ import annotations


def arithmetic_and_comparison() -> None:
    print("=== 1) 算术与比较 ===")
    # [概念] division operators（除法运算）
    # 定义：/ 是 true division，总返回 float；// 是 floor division，返回向下取整的结果（对负数也会向下）。
    # 在此处作用：建立数值计算直觉，避免把 / 当作“整数除法”导致类型/精度问题。
    # 关联：
    # - %：取余常与 // 配合（商与余数）；对负数同样遵守“向下取整”的数学定义。
    # 数据流：表达式求值生成临时数值对象 -> print 输出；/ 的结果总是 float 对象。
    print("7 / 2 =", 7 / 2, "（/ 总是返回 float）")
    print("7 // 2 =", 7 // 2, "（向下取整的整数除法）")
    print("7 % 2 =", 7 % 2, "（取余）")
    print("2 ** 3 =", 2**3, "（幂）")
    print("1 < 2 <= 2 <", 5, "（链式比较：读起来像数学）")


def logical_short_circuit() -> None:
    print("\n=== 2) 逻辑运算与短路 ===")

    # [概念] short-circuit evaluation（短路求值）
    # 定义：and/or 会从左到右求值；当左侧已经足以决定结果时，右侧不会被求值。
    # 在此处作用：用短路避免不安全访问（如 user 为 None 时不访问属性），并可用于设置默认值。
    # 关联：
    # - truthiness：短路依赖对象的真值规则（空字符串/空容器为 False）。
    # - side effects：短路会跳过右侧表达式，因此右侧的函数调用/副作用可能不会发生。
    # 数据流：'' 的真值为 False -> '' or 'fallback' 返回右侧操作数本身；user 为 None（False）-> user and ... 返回 None，不执行 getattr。
    #
    # and/or 返回的不是 bool，而是“最后一个被计算到的操作数”
    # 这是 Python 的设计取舍：让表达式能用于“取默认值”
    value = "" or "fallback"
    print("'' or 'fallback' =>", value)

    # 短路：左边足够决定结果时，右边不会执行
    # 场景：先判空再取属性，避免 AttributeError
    user = None
    safe_name = user and getattr(user, "name", None)
    print("user and user.name =>", safe_name)


def identity_vs_equality() -> None:
    print("\n=== 3) == vs is（高频坑点）===")
    a = [1, 2]
    b = [1, 2]

    # [概念] equality vs identity（相等 vs 同一性）
    # 定义：== 调用 __eq__ 比较“值是否相等”；is 比较对象身份（是否同一块内存/同一对象引用）。
    # 在此处作用：a 与 b 内容相同所以 a==b 为 True，但它们是两个不同 list 对象所以 a is b 为 False。
    # 关联：
    # - None：判断是否为 None 必须用 is（语义正确且不受 __eq__ 重载影响）。
    # - caching/interning：某些小整数/短字符串可能被缓存，导致 is 的结果“看起来偶尔为 True”，但这不是比较值的正确方式。
    # 数据流：a==b -> 调用 list.__eq__ 逐元素比较；a is b -> 指针身份比较，常量时间。
    print("a == b ?", a == b)
    print("a is b ?", a is b)

    # None 的判断必须用 is：语义明确且速度更快
    x = None
    print("x is None ?", x is None)


def bitwise_flags() -> None:
    print("\n=== 4) 位运算：用“标志位”组合状态 ===")

    # [概念] bitwise flags（位标志）
    # 定义：用二进制位表示开关状态，每一位对应一种权限/状态；通过 | 组合，通过 & 检测是否包含某位。
    # 在此处作用：READ/WRITE/EXECUTE 各占一位，user_perm 用 | 合并；检测权限用 user_perm & READ 是否非 0。
    # 关联：
    # - Enum/IntFlag：真实工程更推荐用 enum.IntFlag 增强可读性，但底层仍是位运算模型。
    # - logical operators：and/or 用于布尔逻辑；&/| 用于位级运算，两者不能混用。
    # 数据流：1<<k 生成仅第 k 位为 1 的整数 -> | 生成组合掩码 -> & 计算交集位 -> bool(...) 转为 True/False 输出。
    # 一个真实开发场景：权限/状态组合（可读性与性能兼顾）
    READ = 1 << 0  # 0b001
    WRITE = 1 << 1  # 0b010
    EXECUTE = 1 << 2  # 0b100

    user_perm = READ | WRITE
    print("user_perm =", bin(user_perm))
    print("has READ ?", bool(user_perm & READ))
    print("has EXECUTE ?", bool(user_perm & EXECUTE))

    # 常见坑：逻辑与 and 与 位与 & 混用
    # - 条件判断用 and/or
    # - 位标志判断用 & | ^


def membership_operator() -> None:
    print("\n=== 5) 成员运算 in ===")
    allowed = {"alice", "bob"}
    username = "alice"
    print("username in allowed ?", username in allowed)

    # in 的性能取决于容器：
    # - list/tuple：线性查找 O(n)
    # - set/dict：哈希查找，平均 O(1)


def walrus_operator() -> None:
    print("\n=== 6) 海象运算符 :=（把赋值写进表达式）===")
    # [概念] assignment expression（赋值表达式，:=）
    # 定义：:= 允许在表达式内部完成赋值，并返回被赋的值，用于减少重复计算或重复调用。
    # 在此处作用：text.strip() 的结果同时用于 if 判断与打印，避免写两次 strip 或引入额外行变量。
    # 关联：
    # - readability：适合“短且清晰”的场景；复杂表达式使用 := 可能降低可读性，应谨慎。
    # 数据流：计算 text.strip() -> 赋给 normalized -> if 判断 normalized 的真值 -> 为真则进入分支打印。
    #
    # 适用场景：避免重复计算/调用（同时保持可读性）
    text = "  123  "
    if (normalized := text.strip()):
        print("normalized =", normalized)


def main() -> None:
    arithmetic_and_comparison()
    logical_short_circuit()
    identity_vs_equality()
    bitwise_flags()
    membership_operator()
    walrus_operator()

    print(
        "\n=== 总结 ===\n"
        "- == 比值，is 比身份；判断 None 用 is。\n"
        "- and/or 有短路且返回操作数本身，常用于默认值。\n"
        "- 位运算适合“状态组合”，不要和 and/or 混用。\n"
    )


if __name__ == "__main__":
    main()
