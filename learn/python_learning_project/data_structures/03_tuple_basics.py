"""
文件名: 03_tuple_basics.py
主题: 元组（tuple）——不可变序列与“记录”建模

学习目标:
1. 理解 tuple 的不可变性与性能/语义价值
2. 掌握解包（unpacking）与 * 的常见用法
3. 了解 tuple 作为 dict key 的条件（元素需可哈希）

核心概念:
- tuple 不可变：适合表达“固定结构的数据”
- 解包：x, y = t；*rest 收集剩余
- 可哈希：tuple 本身可哈希的前提是内部元素也可哈希

使用场景:
- 返回多个值：return a, b
- 表示坐标/范围：point=(x,y)、range=(start,end)
- 字典键：缓存、映射（当 key 由多个字段组成）
"""

from __future__ import annotations


def demo_tuple_create_and_unpack() -> None:
    print("=== 1) 创建与解包 ===")
    point = (10, 20)
    # [概念] unpacking（解包）
    # 定义：把序列按位置拆成多个变量绑定：x, y = (10, 20)；变量数必须与元素数匹配（除非使用 * 收集）。
    # 在此处作用：用 x/y 表达坐标含义，避免 point[0]/point[1] 的“魔法索引”，提升可读性。
    # 关联：
    # - packing：return a, b 实际返回的是一个 tuple（自动打包），调用方可解包。
    # - *rest：用于“头尾固定、中间可变”的结构解析。
    # 数据流：右侧 tuple 迭代产生元素 -> 依次绑定到左侧名字 -> 后续 print 读取这些名字。
    x, y = point
    print("point =", point, "x =", x, "y =", y)

    # 单元素 tuple 必须带逗号，否则只是括号表达式
    # [概念] tuple literal syntax（tuple 字面量语法）
    # 定义：tuple 的关键语法是逗号而不是括号；(1,) 才是单元素 tuple，(1) 只是括号分组表达式。
    # 在此处作用：避免构造 key/参数时误把单元素 tuple 写成普通 int，导致类型与行为不一致。
    # 数据流：解析阶段识别逗号 -> 生成 tuple 常量；无逗号则只计算括号内表达式的值。
    single = (1,)
    not_a_tuple = (1)
    print("single =", single, "type =", type(single))
    print("not_a_tuple =", not_a_tuple, "type =", type(not_a_tuple))

    # * 收集剩余元素：常用于解析“头部固定，尾部可变”的数据
    # [概念] starred expression（带 * 的解包收集）
    # 定义：解包时允许一个变量带 *，用于收集剩余元素为 list，例如 head, *middle, tail = values。
    # 在此处作用：把 values 的中间部分收集到 middle，避免手写切片和边界处理。
    # 关联：
    # - slicing：也能做 head=values[0]; tail=values[-1]，但 * 解包更直接表达“结构模式”。
    # 数据流：迭代 values -> 先绑定 head，再把中间元素聚合为 list 绑定 middle，最后绑定 tail。
    values = (1, 2, 3, 4, 5)
    head, *middle, tail = values
    print("head =", head, "middle =", middle, "tail =", tail)


def demo_tuple_as_key() -> None:
    print("\n=== 2) tuple 作为 dict key ===")
    cache: dict[tuple[str, int], str] = {}
    key = ("alice", 2026)
    # [概念] hashable（可哈希）
    # 定义：对象若实现稳定的 __hash__ 且可用于相等比较（__eq__），即可作为 dict/set 的 key/元素；常见可哈希类型有 str/int/tuple（其元素也需可哈希）。
    # 在此处作用：用 (name, year) 组成复合 key，把多个字段合成一个字典键，避免嵌套 dict 或字符串拼接 key。
    # 关联：
    # - immutability：可哈希对象通常要求不可变（哈希值稳定）；可变对象（list/dict/set）通常不可哈希。
    # 数据流：cache[key]=... 计算 key 的 hash -> 定位桶位 -> 存储映射；cache[key] 通过同样的 hash+eq 查找返回值。
    cache[key] = "cached-value"
    print("cache[key] =", cache[key])

    # 常见坑：tuple 内部如果放可变对象（如 list），则不可哈希
    try:
        bad_key = (["x"], 1)  # type: ignore[list-item]
        _ = {bad_key: "boom"}  # type: ignore[unhashable-type]
    except TypeError as exc:
        print("错误：tuple 内部含 list 会导致不可哈希 ->", exc)


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # [概念] immutability boundary（不可变边界）
    # 定义：tuple 的不可变性指“元素引用不可重新绑定”（不能 t[0]=...），但不保证元素对象本身不可变。
    # 在此处作用：t[0] 是 list，虽然 tuple 结构不变，但 list 仍可 append，从而改变 tuple 内部可见的数据。
    # 关联：
    # - deep immutability：如果你需要真正的深度不可变结构，需保证元素也为不可变类型或使用专门的数据结构。
    # 数据流：t=(list_obj,3) -> 调用 list_obj.append(99) 原地修改 -> 打印 t 时看到内部 list 已变化。
    t = ([1, 2], 3)
    t[0].append(99)
    print("内部 list 被修改后的 tuple =", t)


def main() -> None:
    demo_tuple_create_and_unpack()
    demo_tuple_as_key()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- tuple 的价值不只是“不能改”，更重要是表达稳定的数据结构。\n"
        "- 解包能让代码更贴近业务字段含义。\n"
        "- tuple 做 key 要保证内部元素可哈希；内部可变对象会踩坑。\n"
    )


if __name__ == "__main__":
    main()
