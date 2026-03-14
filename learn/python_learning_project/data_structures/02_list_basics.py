"""
文件名: 02_list_basics.py
主题: 列表（增删改查/排序/切片/列表推导式）与 tuple 对比

学习目标:
1. 掌握 list 的常用操作：append/extend/insert/pop/remove/del
2. 理解排序 sort vs sorted、key 的使用与稳定性
3. 理解 list 与 tuple 的核心差异：可变性与使用场景

核心概念:
- list 可变：适合构建/累加/原地修改
- tuple 不可变：适合作为“记录/配置/字典键”（在元素都可哈希时）
- sort() 原地排序，sorted() 返回新列表

使用场景:
- 数据收集与批处理：把数据 accumulate 到 list 再统一处理
- 排序：按字段排序（key=...）是非常常见的业务需求
"""

from __future__ import annotations

from dataclasses import dataclass


def demo_crud() -> None:
    print("=== 1) 增删改查 ===")
    items: list[str] = ["apple", "banana"]
    print("init =", items)

    # [概念] list mutability（list 可变性）
    # 定义：list 是 mutable object，append/extend/insert/赋值等操作会原地修改同一个列表对象。
    # 在此处作用：通过一系列 CRUD 操作展示“原地修改”如何逐步改变 items 的内容与顺序。
    # 关联：
    # - tuple：tuple 不可变，更适合表达固定记录；list 更适合构建/累加/编辑。
    # - alias：若有多个变量引用同一 list，原地修改会影响所有引用方。
    # 数据流：items 绑定到 list 对象 -> 方法调用修改内部动态数组 -> print 读取同一对象当前状态输出。
    items.append("orange")  # 追加单个元素
    items.extend(["grape", "pear"])  # 追加多个元素
    items.insert(1, "kiwi")  # 在指定位置插入
    print("after add =", items)

    print("items[0] =", items[0])
    items[0] = "APPLE"  # 原地修改
    print("after update =", items)

    popped = items.pop()  # 默认弹出最后一个
    print("pop =>", popped, "remain =", items)

    items.remove("banana")  # 按值删除（只删第一个匹配）
    print("after remove banana =", items)

    del items[0]  # 按索引删除
    print("after del index0 =", items)


@dataclass(frozen=True)
class User:
    name: str
    age: int


def demo_sorting() -> None:
    print("\n=== 2) 排序：sort vs sorted，key 的真实用法 ===")

    users = [User("alice", 30), User("bob", 18), User("carol", 30)]

    # [概念] sorted(...) vs list.sort(...)
    # 定义：sorted(iterable, key=..., reverse=...) 返回新列表；list.sort(...) 原地排序并返回 None。
    # 在此处作用：by_age 用 sorted 保留原 users；随后用 users.sort 明确表达“我就是要修改原列表”的意图。
    # 关联：
    # - immutability mindset：倾向返回新值的写法更利于减少副作用；但原地排序在性能与内存上更省。
    # - stability：Python 排序稳定，多个排序规则可通过 key 元组或多次排序实现。
    # 数据流：sorted 读取 users 逐项计算 key -> 生成新列表并排序 -> 返回；sort 在原列表内部重排元素引用。
    #
    # sorted 返回新列表，不改原数据：更“函数式”，也更安全
    by_age = sorted(users, key=lambda u: u.age)
    print("by_age =", by_age)
    print("users（原列表未变）=", users)

    # [概念] key function（排序键函数）
    # 定义：key 接收每个元素并返回可比较的排序键；排序只比较键而不是原对象本身。
    # 在此处作用：lambda u: (u.age, u.name) 构造“复合键”，先按 age，再按 name 排序，避免手写比较器。
    # 关联：
    # - tuple ordering：tuple 按字典序比较，因此天然适合表达多字段排序优先级。
    # 数据流：对每个 User 计算键 (age, name) -> 排序算法根据键比较重排 users -> 输出排序结果。
    #
    # sort 原地排序：适合确定要修改原列表的场景
    users.sort(key=lambda u: (u.age, u.name))
    print("users sort by (age,name) =", users)

    # [概念] stable sort（稳定排序）
    # 定义：稳定排序保证当两个元素 key 相等时，它们在排序后的相对顺序与排序前一致。
    # 在此处作用：当 age 相同（alice 与 carol 都是 30）时，可通过额外排序规则或依赖稳定性做“先排序字段 B，再排序字段 A”的策略。
    # 关联：现实中更常用 key=(A,B) 一次完成，多次排序适合教学理解或动态组合规则。
    # 数据流：排序过程中对相等键不交换相对次序 -> 保持输入序列对等键的原始排列。
    # 这使得“多次排序”成为可行策略（但通常用元组 key 更直接）


def demo_slice_and_copy() -> None:
    print("\n=== 3) 切片与拷贝（易踩坑）===")
    nums = [1, 2, 3, 4, 5]
    print("nums[1:4] =", nums[1:4])
    print("nums[::-1] =", nums[::-1])

    # [概念] shallow copy（浅拷贝）
    # 定义：浅拷贝只复制容器本身（list 的壳），容器里的元素引用仍指向原对象。
    # 在此处作用：nums[:] 生成一个新 list 对象 copied，但元素（这里是 int，不可变）仍等价共享；对可变元素时需格外小心。
    # 关联：
    # - deep copy：copy.deepcopy 会递归复制内部对象，但成本更高且不一定适合所有对象。
    # 数据流：切片创建新 list -> 逐个拷贝元素引用到新 list -> copied is nums 为 False（不同对象）。
    copied = nums[:]
    print("copied is nums ?", copied is nums)


def list_vs_tuple() -> None:
    print("\n=== 4) list vs tuple：该用哪个？ ===")

    # 经验法则：
    # - “需要改” => list
    # - “不需要改，表示一条记录/一组固定字段” => tuple 或 dataclass
    coord_tuple = (10, 20)
    coord_list = [10, 20]
    print("tuple =", coord_tuple)
    print("list =", coord_list)

    try:
        coord_tuple[0] = 99  # type: ignore[misc]
    except TypeError as exc:
        print("tuple 不可变，修改会报错 ->", exc)

    coord_list[0] = 99
    print("list 可变，修改后 =", coord_list)


def demo_list_comprehension() -> None:
    print("\n=== 5) 列表推导式：更“表达式化”的构建方式 ===")
    nums = [1, 2, 3, 4, 5]

    # [概念] list comprehension（列表推导式）
    # 定义：用一条表达式把“遍历 + 映射（可选过滤）”组合成新列表的语法糖：[expr for x in iterable if cond]。
    # 在此处作用：squares/ even_squares 把常见的“变换与筛选”逻辑写得更紧凑，结果仍是一个真实 list。
    # 关联：
    # - generator expression：(... for x in ...) 返回 generator，惰性生成，适合流式处理与节省内存。
    # 数据流：遍历 nums -> 对每个 n 计算 n*n -> 条件过滤（可选）-> 结果 append 到新 list -> 返回新 list。
    squares = [n * n for n in nums]
    print("squares =", squares)

    even_squares = [n * n for n in nums if n % 2 == 0]
    print("even_squares =", even_squares)

    # 推导式的价值：把“映射 + 过滤”这种高频模式写得更清晰
    # 但不要把逻辑写得太复杂；复杂时用 for 循环更易读、更易调试


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # [概念] mutating while iterating（遍历时修改容器）
    # 定义：遍历 list 的同时对同一个 list 做 remove/insert，会改变元素索引与长度，导致迭代器跳过元素或产生意外结果。
    # 在此处作用：通过 nums[:] 复制一份“遍历视图”，让删除发生在原列表，但迭代发生在副本上，避免索引错位。
    # 关联：
    # - filter pattern：很多场景可用列表推导式/过滤生成新列表，减少原地删除带来的复杂性。
    # 数据流：nums[:] 创建浅拷贝副本 -> for 遍历副本元素 n -> 对原 nums 执行 remove -> 最终 nums 变为仅含奇数。
    nums = [1, 2, 3, 4, 5, 6]
    for n in nums[:]:  # 用副本遍历更安全
        if n % 2 == 0:
            nums.remove(n)
    print("删除偶数后 nums =", nums)


def main() -> None:
    demo_crud()
    demo_sorting()
    demo_slice_and_copy()
    list_vs_tuple()
    demo_list_comprehension()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- list 适合可变集合；tuple 更适合不可变记录。\n"
        "- 排序首选 key，sort 原地改，sorted 返回新值。\n"
        "- 推导式适合简单的映射/过滤，复杂逻辑用循环更清晰。\n"
    )


if __name__ == "__main__":
    main()
