"""
文件名: 01_if_elif_else.py
主题: 条件分支（if / elif / else）与“可读性优先”的写法

学习目标:
1. 掌握 if/elif/else 的基本语法与分支结构
2. 学会把“业务规则”写得可读、可维护
3. 理解条件表达式（三元表达式）适用边界

核心概念:
- 分支结构：把不同条件下的不同路径表达清楚
- 提前返回（guard clause）：减少嵌套，提高可读性
- 条件表达式：x if cond else y（适合简单选择，不适合复杂逻辑）

使用场景:
- 参数校验、权限判断、状态机分支
- 业务规则映射（例如评分/等级/折扣）
"""

from __future__ import annotations


def calc_discount(total: float, is_vip: bool) -> float:
    # [概念] guard clause（提前返回/前置校验）
    # 定义：在函数开头用 if + raise/return 处理异常或边界情况，避免把主逻辑包进多层嵌套。
    # 在此处作用：先把 total<=0 的非法输入拒绝掉，再按 VIP/金额阈值分支计算折扣，让规则路径清晰直线化。
    # 关联：
    # - fail fast：输入不合法立即抛出清晰异常，避免后续计算产生更隐蔽的错误。
    # - readability：减少嵌套层级，后续新增规则更容易插入与维护。
    # 数据流：外部传入 total/is_vip -> 先校验 total -> 依据分支返回折扣结果 -> 调用方打印或继续计算。
    #
    # 这里展示“提前返回”：比多层嵌套更清晰
    if total <= 0:
        raise ValueError("total 必须为正数")

    if is_vip:
        return total * 0.9

    if total >= 1000:
        return total * 0.95

    return total


def score_level(score: int) -> str:
    # [概念] chained comparison（链式比较）
    # 定义：Python 支持 0 <= score <= 100 这种链式比较，等价于 (0 <= score) and (score <= 100) 且 score 只求值一次。
    # 在此处作用：用一行表达区间校验，减少重复写 score 的噪音，让“边界条件”更直观。
    # 关联：
    # - validation boundary：把输入范围校验放在函数入口，后面的分支就可以假设 score 合法。
    # 数据流：先执行区间判断 -> 不合法则 raise -> 合法再进入等级分支并 return。
    if not 0 <= score <= 100:
        raise ValueError("score 必须在 0-100 之间")

    if score >= 90:
        return "A"
    elif score >= 75:
        return "B"
    else:
        return "C"


def ternary_demo(age: int) -> str:
    # [概念] conditional expression（三元表达式）
    # 定义：x if cond else y 是表达式级别的二选一，会先计算 cond，再计算并返回对应分支的值。
    # 在此处作用：把“adult/minor”这种简单映射写成一行，避免写一个完整 if/else 块。
    # 关联：
    # - readability：只在分支都很短且语义明确时使用；复杂逻辑改用 if/elif/else 更可读也更易断点调试。
    # 数据流：计算 age>=18 -> 选择返回 "adult" 或 "minor" -> 调用方打印。
    #
    # 条件表达式适合“简单二选一”，不要塞复杂逻辑
    return "adult" if age >= 18 else "minor"


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) 条件写得过长：建议拆变量/拆函数，让含义更明确
    # bad: if (a and b and c and d) or (e and f) ...

    # 2) 忘记边界：score >= 75 与 score > 75 的差异要和业务一致


def main() -> None:
    print("=== 1) 折扣示例 ===")
    for total, vip in [(100, False), (1500, False), (200, True)]:
        print("total=", total, "vip=", vip, "=>", calc_discount(total, vip))

    print("\n=== 2) 评分等级 ===")
    for s in (95, 80, 60):
        print("score=", s, "=>", score_level(s))

    print("\n=== 3) 三元表达式 ===")
    for a in (10, 18, 30):
        print("age=", a, "=>", ternary_demo(a))

    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- if/elif/else 的关键是“把业务规则写清楚”。\n"
        "- 提前返回能减少嵌套，提高可读性。\n"
        "- 三元表达式适合简单二选一，不要为了炫技牺牲可读性。\n"
    )


if __name__ == "__main__":
    main()
