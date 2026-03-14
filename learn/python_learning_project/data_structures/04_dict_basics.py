"""
文件名: 04_dict_basics.py
主题: 字典（dict）常用方法与字典推导式

学习目标:
1. 掌握 dict 的增删改查与常用方法（get/setdefault/update）
2. 理解 dict 的“键必须可哈希”以及它带来的约束
3. 学会用字典推导式做映射转换与过滤

核心概念:
- dict：哈希表，平均 O(1) 查找
- key 可哈希：str/int/tuple(内部可哈希) 通常可用
- get vs []：get 可设置默认值，[] 找不到会 KeyError

使用场景:
- 配置与参数：key-value
- 去重与统计：结合 set / Counter
- 映射转换：把一个集合映射为另一个集合
"""

from __future__ import annotations


def demo_crud_and_methods() -> None:
    print("=== 1) 增删改查与方法 ===")

    user = {"name": "alice", "age": 30}
    print("init =", user)

    # [概念] dict as hash table（dict 作为哈希表）
    # 定义：dict 基于哈希表实现，平均查找/插入/删除为 O(1)；键通过 hash 定位桶位，再用 eq 确认命中。
    # 在此处作用：user["name"] 与 user.get("role") 都是在 dict 中按 key 查值，但缺失 key 的处理策略不同。
    # 关联：
    # - key hashable：key 必须可哈希（hash 值稳定），否则无法用于哈希表定位。
    # 数据流：读取 key -> 计算 hash -> 查桶 -> 相等比较 -> 返回 value 或触发缺失分支。
    #
    # 查：[] 会抛 KeyError，get 会返回默认值（更适合“可选字段”）
    print("user['name'] =", user["name"])
    print("user.get('role') =", user.get("role"))
    print("user.get('role','guest') =", user.get("role", "guest"))

    # 改
    user["age"] = 31
    user.update({"role": "admin"})
    print("after update =", user)

    # [概念] setdefault（缺失即创建）
    # 定义：d.setdefault(k, default) 当 k 不存在时写入 default 并返回它；当 k 已存在时返回已有值且不覆盖。
    # 在此处作用：把“判断 key 是否存在 + 初始化空列表 + append”的样板代码合并成一行，减少遗漏分支的 bug。
    # 关联：
    # - defaultdict：defaultdict(list) 是更专门的“缺失即创建容器”工具；两者都用于聚合分组。
    # 数据流：遍历 (name, city) -> groups.setdefault(city, []) 返回列表引用 -> append(name) 原地修改该列表 -> 最终 groups 中每个 city 对应名字列表。
    groups: dict[str, list[str]] = {}
    for name, city in [("alice", "beijing"), ("bob", "shanghai"), ("carol", "beijing")]:
        groups.setdefault(city, []).append(name)
    print("groups =", groups)

    # 删
    removed = user.pop("role")
    print("pop role =>", removed, "remain =", user)


def demo_dict_comprehension() -> None:
    print("\n=== 2) 字典推导式 ===")
    scores = {"alice": 95, "bob": 60, "carol": 88}

    # [概念] dict comprehension（字典推导式）
    # 定义：{k_expr: v_expr for k, v in iterable if cond} 用表达式生成新 dict，适合简单映射/过滤。
    # 在此处作用：passed 过滤出分数>=80 的条目；level 把分数映射为等级字符串。
    # 关联：
    # - readability：推导式适合短逻辑；复杂分支建议改 for 循环，便于调试与错误定位。
    # 数据流：scores.items() 迭代产生 (name, score) -> 条件过滤 -> 计算 value -> 写入新 dict 并返回。
    passed = {name: score for name, score in scores.items() if score >= 80}
    print("passed =", passed)

    # 映射转换：把值变换成等级
    level = {name: ("A" if score >= 90 else "B" if score >= 80 else "C") for name, score in scores.items()}
    print("level =", level)


def demo_hashable_key() -> None:
    print("\n=== 3) key 必须可哈希 ===")

    # list 是可变对象，不可哈希
    # [概念] hashability constraint（可哈希约束）
    # 定义：dict/set 依赖 hash 定位；可变对象若内容变化会导致 hash 变化，从而破坏哈希表不变量，因此通常不可哈希。
    # 在此处作用：展示 list 作为 key 会抛 TypeError；而 tuple 在其元素可哈希时可作为复合 key。
    # 关联：
    # - tuple key：常用于缓存与多字段索引（例如 (user_id, page)）。
    # 数据流：构造 dict 时尝试 hash(key) -> list 无 __hash__ -> 抛 TypeError；tuple key 则可 hash 并成功入表。
    try:
        _ = {[1, 2]: "boom"}  # type: ignore[unhashable-type]
    except TypeError as exc:
        print("错误：list 不能作为 dict key ->", exc)

    # tuple 常用于组合 key（只要内部都是可哈希的）
    d: dict[tuple[str, int], str] = {("alice", 1): "ok"}
    print("tuple key dict =", d)


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) 直接 user['missing'] 导致 KeyError
    user = {"name": "alice"}
    try:
        _ = user["age"]
    except KeyError as exc:
        print("KeyError：字段不存在 ->", exc)

    # 2) 误用 setdefault 覆盖已有值（它不会覆盖）
    m = {"k": 1}
    m.setdefault("k", 999)
    print("setdefault 不会覆盖已有值 =>", m)


def main() -> None:
    demo_crud_and_methods()
    demo_dict_comprehension()
    demo_hashable_key()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- dict 查找平均 O(1)，但 key 必须可哈希。\n"
        "- 可选字段用 get；必须字段用 [] 并在上层保证存在。\n"
        "- setdefault 适合聚合分组；字典推导式适合简单映射/过滤。\n"
    )


if __name__ == "__main__":
    main()
