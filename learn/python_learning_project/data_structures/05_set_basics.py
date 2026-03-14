"""
文件名: 05_set_basics.py
主题: 集合（set）——去重、交并差与性能直觉

学习目标:
1. 掌握 set 的基本操作：add/remove/discard
2. 掌握集合运算：交集/并集/差集/对称差
3. 理解 set 的性能优势与“元素必须可哈希”的约束

核心概念:
- set：无序、不重复的元素集合，基于哈希表实现
- 去重：set 是最常用的去重工具之一
- 运算：& | - ^ 分别对应 交/并/差/对称差

使用场景:
- 大量 membership 判断：x in set 的平均复杂度 O(1)
- 数据清洗：去重、求差集（新增/缺失）
"""

from __future__ import annotations


def demo_deduplicate() -> None:
    print("=== 1) 去重 ===")
    data = [1, 2, 2, 3, 3, 3]
    # [概念] set deduplication（集合去重）
    # 定义：set 存储不重复元素，插入时基于 hash+eq 判断是否已存在；因此把可哈希元素放进 set 会自动去重。
    # 在此处作用：unique = set(data) 把重复数字合并为一个集合，用于快速去重与后续集合运算。
    # 关联：
    # - hashability：元素必须可哈希（如 int/str/tuple），否则无法进入 set。
    # - ordering：set 是无序集合；若你需要保序去重需额外策略。
    # 数据流：遍历 data -> 对每个元素计算 hash -> 若桶中不存在等价元素则插入 -> 最终 set 只保留唯一值。
    unique = set(data)
    print("unique =", unique)

    # 如果你需要“保持原顺序”的去重：从 Python 3.7 起 dict 保序，可用 dict.fromkeys
    # [概念] order-preserving dedup（保序去重）
    # 定义：dict 从 Python 3.7 起保证插入顺序；dict.fromkeys(seq) 会按首次出现顺序生成 key，天然完成保序去重。
    # 在此处作用：把 data 中第一次出现的顺序保留下来，再转回 list 得到稳定序列。
    # 关联：在需要“既要去重又要保持原始顺序”的业务（例如日志去重）中很实用。
    # 数据流：fromkeys 遍历 data -> 首次见到的元素写入 dict key -> dict 保留插入顺序 -> list(...) 输出 key 的顺序列表。
    keep_order = list(dict.fromkeys(data))
    print("keep order dedup =", keep_order)


def demo_set_ops() -> None:
    print("\n=== 2) 交并差 ===")
    a = {"alice", "bob", "carol"}
    b = {"bob", "dave"}
    # [概念] set operations（集合运算）
    # 定义：& 交集（共同元素），| 并集（全部元素），- 差集（只在左侧），^ 对称差（只在其中一个集合）。
    # 在此处作用：用运算符把“集合关系”表达得接近数学语言，减少手写循环与条件判断。
    # 关联：这类运算常用于“权限差异”“新增/缺失项对比”“关注列表变更”等场景。
    # 数据流：运算根据 hash 表快速定位元素集合关系 -> 生成新 set 作为结果返回。
    print("a & b =", a & b, "（交集：共同元素）")
    print("a | b =", a | b, "（并集：全部元素）")
    print("a - b =", a - b, "（差集：只在 a 不在 b）")
    print("a ^ b =", a ^ b, "（对称差：只在其中一个集合）")


def demo_methods() -> None:
    print("\n=== 3) 常用方法 ===")
    s = {"a", "b"}
    s.add("c")
    print("after add =", s)

    # [概念] remove vs discard（删除语义）
    # 定义：remove(x) 在 x 不存在时抛 KeyError；discard(x) 在 x 不存在时静默无事。
    # 在此处作用：remove 适合“必须存在”的数据不变量；discard 适合“尽力删除”的清理逻辑，避免额外分支判断。
    # 关联：
    # - fail fast：当缺失元素代表状态异常时，用 remove 让错误尽早暴露。
    # 数据流：remove/discard 都会计算 x 的 hash 并定位桶位；remove 在未命中时抛异常，discard 则直接返回。
    s.remove("a")
    s.discard("missing")
    print("after remove/discard =", s)


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) set 里放 list：list 不可哈希
    try:
        _ = {[1, 2]}  # type: ignore[unhashable-type]
    except TypeError as exc:
        print("错误：list 不能作为 set 元素 ->", exc)

    # 2) 误以为 set 有顺序：打印顺序不是插入顺序（实现细节变化也会影响）
    print("set 是无序的，不要依赖其输出顺序")


def main() -> None:
    demo_deduplicate()
    demo_set_ops()
    demo_methods()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- set 适合去重与高频 membership 判断。\n"
        "- 交并差用运算符 & | - ^ 可读性很好。\n"
        "- set 元素必须可哈希，不要往里塞 list/dict。\n"
    )


if __name__ == "__main__":
    main()
