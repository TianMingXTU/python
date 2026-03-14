"""
文件名: 04_comprehensions.py
主题: 推导式（list/dict/set comprehension）与可读性边界

学习目标:
1. 掌握三类推导式的语法与典型模式（映射/过滤）
2. 学会选择推导式 vs 显式循环：可读性优先
3. 理解推导式的作用域与常见坑

核心概念:
- 推导式把“构建新集合”写成表达式，通常更简洁
- 复杂逻辑不适合推导式：可调试性与可读性会下降
- 生成器表达式与推导式不同：前者惰性，后者立即生成

使用场景:
- 数据清洗：过滤空值、转换字段
- 构建索引：把列表转换为 dict 映射
"""

from __future__ import annotations


def list_comp_demo() -> None:
    print("=== 1) list comprehension ===")
    raw = [" 1 ", " 2 ", "", " 3 "]
    # [概念] comprehension（推导式）
    # 定义：推导式是把“遍历 + 映射 + 可选过滤”写成表达式的语法糖，会立即构建并返回一个新集合。
    # 在此处作用：把 raw 中的非空字符串先 strip 判断，再 int 转换，直接生成 nums(list[int])，减少显式循环样板。
    # 关联：
    # - generator expression：(... for ...) 是惰性的，按需产生元素；推导式是立即生成整个集合。
    # - input normalization：x.strip() 用于去掉空白并做“是否为空”的判断，避免 int("") 抛异常。
    # 数据流：遍历 raw -> 对每个 x 先计算 x.strip() 作为过滤条件 -> 条件为真则计算 int(x) -> 追加到新 list -> 返回 nums。
    nums = [int(x) for x in raw if x.strip()]
    print("nums =", nums)


def dict_comp_demo() -> None:
    print("\n=== 2) dict comprehension ===")
    users = [("alice", 30), ("bob", 18), ("carol", 25)]
    # [概念] dict comprehension（字典推导式）
    # 定义：{k: v for ...} 生成新 dict，常用于把成对数据转换为映射结构。
    # 在此处作用：把 (name, age) 列表转换为 name->age 的查表结构，后续可 O(1) 查 age。
    # 关联：当 key 重复时，后写入的值会覆盖先前值；若需要聚合请用 defaultdict 或 setdefault。
    # 数据流：遍历 users -> 解包得到 name/age -> 写入新 dict -> 返回 user_map。
    user_map = {name: age for name, age in users}
    print("user_map =", user_map)


def set_comp_demo() -> None:
    print("\n=== 3) set comprehension ===")
    names = ["Alice", "alice", "BOB", "bob"]
    # [概念] set comprehension（集合推导式）
    # 定义：{expr for x in iterable} 生成新 set，并自动去重（基于 hash+eq）。
    # 在此处作用：把名字统一 lower() 做 normalization，并利用 set 去重，得到“大小写不敏感”的唯一集合。
    # 关联：若需要保序去重，可用 dict.fromkeys 再转 list（见 set_basics.py）。
    # 数据流：遍历 names -> lower 得到标准形态 -> 插入 set（自动去重）-> 返回 normalized。
    normalized = {n.lower() for n in names}
    print("normalized =", normalized)


def readability_boundary() -> None:
    print("\n=== 4) 可读性边界：不要把推导式写成迷宫 ===")

    # 推导式适合“简单映射/过滤”
    # 如果你发现自己想写多层嵌套 if/for 或者调用很多函数，建议改回显式循环：
    data = ["1", "x", "2", "3"]
    result: list[int] = []
    for item in data:
        if not item.isdigit():
            continue
        value = int(item)
        if value % 2 == 0:
            result.append(value)
    print("result =", result)


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) 用推导式只为了“副作用”
    # bad: [print(x) for x in xs]
    # 推导式应该用于“构建新集合”，副作用请用 for 循环。


def main() -> None:
    list_comp_demo()
    dict_comp_demo()
    set_comp_demo()
    readability_boundary()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 推导式适合构建新集合的映射/过滤。\n"
        "- 复杂逻辑用显式循环更易读、更易调试。\n"
    )


if __name__ == "__main__":
    main()
