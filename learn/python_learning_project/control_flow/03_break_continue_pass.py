"""
文件名: 03_break_continue_pass.py
主题: break / continue / pass 与循环控制

学习目标:
1. 理解 break/continue 对循环流程的影响
2. 理解 pass 的语义：占位而非“什么都不做的注释”
3. 了解 for-else / while-else 的用法（容易被忽略但很实用）

核心概念:
- break：提前结束整个循环
- continue：跳过本次迭代，进入下一次迭代
- pass：语法占位（让代码结构先成立）
- 循环 else：循环“未被 break 终止”时执行 else

使用场景:
- 搜索：找到就 break；找不到走 else
- 过滤：遇到不合法数据 continue
- 先搭框架：pass 作为占位，后续再补实现
"""

from __future__ import annotations


def find_first_even(nums: list[int]) -> int | None:
    # [概念] continue（跳过本轮）
    # 定义：continue 会立即结束当前迭代的剩余语句，进入下一轮迭代条件判断/取下一个元素。
    # 在此处作用：把“非偶数”作为快速过滤条件，遇到奇数直接跳过，减少嵌套 if，让主路径（找到偶数返回）更直。
    # 关联：
    # - filter pattern：continue 常用于数据清洗/校验，先排除不合法或不需要的数据，再处理剩余数据。
    # 数据流：for 取出 n -> 若 n 为奇数触发 continue -> 进入下一轮；若为偶数 return n 直接结束函数。
    for n in nums:
        if n % 2 != 0:
            continue
        return n
    return None


def for_else_demo(target: int, nums: list[int]) -> None:
    print("=== 1) for-else：查找场景 ===")
    # [概念] loop-else（循环 else）
    # 定义：for/while 的 else 不是“否则分支”，而是“循环正常结束（未被 break 终止）时执行”的分支。
    # 在此处作用：查找 target：找到就 break 并打印 found；没找到则循环自然耗尽，进入 else 打印 not found。
    # 关联：
    # - break：只有 break 会阻止 else 执行；return/raise 会直接退出函数（也不会执行 else）。
    # 数据流：遍历 nums -> 若命中 target 执行 break 跳出循环并跳过 else；若遍历完都未命中则执行 else 块。
    for n in nums:
        if n == target:
            print("found", target)
            break
    else:
        # 只有循环“没有被 break”时才会进入 else
        print("not found", target)


def pass_demo() -> None:
    print("\n=== 2) pass：占位 ===")

    # 典型场景：先定义接口/分支，后续逐步实现
    def not_implemented_yet(x: int) -> int:
        if x < 0:
            # [概念] pass（语法占位）
            # 定义：pass 是一个空语句，用于让语法结构成立（例如 if/def/class 需要至少一条语句）。
            # 在此处作用：占位“负数策略”分支，让函数结构先可运行；当前版本选择对负数不做特殊处理。
            # 关联：
            # - NotImplementedError：真实工程中若分支必须实现，建议 raise NotImplementedError 显式失败，避免静默产生错误结果。
            # 数据流：x<0 时执行 pass（无动作）-> 仍会继续执行 return x*2；因此目前负数输入会被按同一规则处理。
            pass  # 这里先占位：未来可能补“负数策略”
        return x * 2

    print("not_implemented_yet(3) =", not_implemented_yet(3))


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) continue 放错位置导致关键逻辑永远执行不到
    # 2) 误以为 else 是“否则”：循环 else 的语义是“没有 break”
    # 3) 用 pass 掩盖未实现逻辑：真实项目中建议 raise NotImplementedError


def main() -> None:
    nums = [1, 3, 5, 6, 8]
    print("first even =", find_first_even(nums))

    for_else_demo(3, nums)
    for_else_demo(7, nums)
    pass_demo()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- break 结束循环；continue 跳过本轮；pass 是语法占位。\n"
        "- for/while 的 else 很适合“查找失败”的分支。\n"
    )


if __name__ == "__main__":
    main()
