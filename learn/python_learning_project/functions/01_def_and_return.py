"""
文件名: 01_def_and_return.py
主题: 函数定义（def）与返回值（return）

学习目标:
1. 掌握 def/return 的基本语法
2. 理解“函数是第一等对象”（可赋值、可传参、可返回）
3. 学会把逻辑拆成可测试、可复用的小函数

核心概念:
- 函数签名：输入参数 -> 输出结果
- 早返回：减少嵌套
- 第一等函数：函数可以像变量一样使用

使用场景:
- 抽取重复逻辑：提高可维护性
- 为单元测试创建边界：函数越纯，越容易测试
"""

from __future__ import annotations


def normalize_username(text: str) -> str:
    # [概念] function signature（函数签名）
    # 定义：函数签名由参数列表与返回值契约组成（这里是 text: str -> str），用于描述输入与输出的期望形态。
    # 在此处作用：normalize_username 把“输入规范化 + 校验”封装成一个边界函数，让调用方拿到的用户名始终是干净可用的字符串。
    # 关联：
    # - fail fast：在入口校验并抛异常，比让空用户名进入后续业务逻辑更易定位错误。
    # - pure-ish function：此函数无外部副作用（不改全局状态、不做 IO），因此更易测试与复用。
    # 数据流：外部传入 text -> strip/lower 产生 normalized -> 空值则 raise -> 否则 return normalized 给调用方继续使用。
    #
    # 真实场景：统一用户输入，避免后续逻辑散落各种 strip/lower
    normalized = text.strip().lower()
    if not normalized:
        raise ValueError("用户名不能为空")
    return normalized


def build_display_name(username: str, nickname: str | None) -> str:
    # [概念] guard clause（提前返回）
    # 定义：用早 return 处理简单分支，避免把主逻辑包进 else，从而减少嵌套层级。
    # 在此处作用：当 nickname 缺失或为空时，直接返回 username；否则再构造展示名。
    # 关联：
    # - Optional（可空类型）：nickname: str | None 表达“可能缺失”，代码里用 is None/strip 判断落实到运行时分支。
    # 数据流：nickname 为 None/空白 -> 直接 return username；否则规范化 nickname.strip() -> 拼接字符串返回。
    #
    # 早返回让分支更清晰
    if nickname is None or not nickname.strip():
        return username
    return f"{nickname.strip()}({username})"


def demo_function_as_object() -> None:
    print("=== 1) 函数是对象 ===")
    # [概念] first-class function（第一等函数）
    # 定义：函数在 Python 中是对象：可以赋值给变量、存入容器、作为参数传递、作为返回值返回。
    # 在此处作用：把 normalize_username 赋给 f，再用 f(...) 调用，证明“函数名只是引用”，和普通变量一样可被重新绑定。
    # 关联：
    # - callback：高阶函数会接收函数作为回调参数（例如排序 key、事件处理）。
    # - decorator：装饰器本质是“接收函数并返回新函数”的高阶函数。
    # 数据流：f 指向函数对象 normalize_username -> 调用 f(" Alice ") 实际执行 normalize_username 的函数体 -> 返回规范化结果并打印。
    f = normalize_username
    print("f(' Alice ') =", f(" Alice "))


def main() -> None:
    print("=== 基础示例 ===")
    user = normalize_username("  Alice ")
    print("user =", user)
    print("display =", build_display_name(user, " 小A "))
    print("display (no nickname) =", build_display_name(user, None))

    print("\n=== 进阶示例：函数作为对象 ===")
    demo_function_as_object()

    print("\n=== 常见错误示例 ===")
    try:
        normalize_username("   ")
    except ValueError as exc:
        print("预期错误：", exc)

    print(
        "\n=== 总结 ===\n"
        "- 函数要做一件事，并把输入输出说清楚。\n"
        "- 把规范化/校验放在入口函数，能减少重复与分支。\n"
        "- Python 中函数是对象：这为回调、装饰器、函数式编程打基础。\n"
    )


if __name__ == "__main__":
    main()
