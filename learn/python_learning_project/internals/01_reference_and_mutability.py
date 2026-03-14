"""
文件名: 01_reference_and_mutability.py
主题: 对象引用机制 + 可变/不可变对象

学习目标:
1. 理解 Python 的“变量绑定”模型：变量指向对象
2. 分清可变与不可变对象，并理解它们对 API 设计的影响
3. 理解 == 与 is 在“引用语义”下为什么容易混淆

核心概念:
- 变量只是名字：赋值是绑定/重绑定
- 不可变：int/float/bool/str/tuple(元素可哈希时常用于 key)
- 可变：list/dict/set
- is 比较身份（同一对象），== 比较值（可自定义）

使用场景:
- 设计函数参数：避免默认参数陷阱（可变默认值）
- 共享引用的副作用：缓存、全局状态、并发安全
"""

from __future__ import annotations


def demo_binding() -> None:
    print("=== 1) 变量绑定 ===")
    a = [1, 2]
    b = a
    b.append(3)
    print("a =", a, "b =", b, "a is b ?", a is b)

    # 重新绑定不会影响原对象
    b = [9]
    print("after rebinding b:", "a =", a, "b =", b, "a is b ?", a is b)


def demo_mutable_vs_immutable() -> None:
    print("\n=== 2) 可变 vs 不可变 ===")
    s = "hello"
    s2 = s.replace("h", "H")
    print("s =", s, "s2 =", s2, "（str 不可变：replace 返回新字符串）")

    nums = [1, 2, 3]
    nums.append(4)
    print("nums =", nums, "（list 可变：append 原地修改）")


def demo_equality_identity() -> None:
    print("\n=== 3) == vs is ===")
    x = [1, 2]
    y = [1, 2]
    print("x == y ?", x == y)
    print("x is y ?", x is y)

    n1 = 256
    n2 = 256
    print("256 is 256 ?", n1 is n2, "（小整数缓存：实现细节，不要依赖）")


def common_mistakes() -> None:
    print("\n=== 常见坑提醒 ===")
    # 1) 用 is 比较字符串/数字是否相等：应使用 ==
    # 2) 把不可变误认为“完全安全”：tuple 内部可放可变对象
    t = ([1, 2], 3)
    t[0].append(99)
    print("tuple 内部 list 仍可变 =>", t)


def main() -> None:
    demo_binding()
    demo_mutable_vs_immutable()
    demo_equality_identity()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- Python 变量是引用；共享引用会带来副作用。\n"
        "- 可变对象适合累加与原地修改；不可变对象更适合作为 key/缓存/并发共享。\n"
        "- is 用于比较身份（尤其是 None）；== 用于值相等。\n"
    )


if __name__ == "__main__":
    main()

