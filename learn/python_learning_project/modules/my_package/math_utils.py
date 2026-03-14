"""
文件名: math_utils.py
主题: 自定义模块示例（数学工具函数）

学习目标:
1. 体验“把可复用逻辑放进模块”的工程化收益
2. 学会写清晰的函数签名与异常信息

核心概念:
- 模块：一个 .py 文件就是一个模块
- 对外 API：函数名、参数、返回值、异常都属于接口的一部分
"""

from __future__ import annotations

from typing import Iterable


def average(nums: Iterable[float]) -> float:
    # [概念] module-level API（模块级 API）
    # 定义：一个 .py 文件就是一个模块；模块对外暴露的函数/常量构成该模块的 API（接口）的一部分。
    # 在此处作用：average 作为可复用工具函数，被 my_package/__init__.py 重新导出，让调用方通过稳定入口使用。
    # 关联：
    # - Iterable：用 Iterable[float] 让输入更通用（list/tuple/generator 都可），代价是一次性迭代器会被消费。
    # - exception contract：ValueError("nums 不能为空") 是 API 契约的一部分，调用方可据此处理空输入。
    # 数据流：nums -> for 迭代累加 total/count -> count==0 时 raise -> 否则 total/count 返回平均值。
    total = 0.0
    count = 0
    for n in nums:
        total += n
        count += 1
    if count == 0:
        raise ValueError("nums 不能为空")
    return total / count


def clamp(value: float, *, min_value: float, max_value: float) -> float:
    # [概念] input validation（输入校验）+ keyword-only parameters
    # 定义：输入校验用于明确拒绝不合法参数；keyword-only 让调用点写清楚 min/max 的含义。
    # 在此处作用：先保证 min_value<=max_value，再把 value 限制在区间内返回，形成稳定可预测的行为。
    # 关联：
    # - guard clause：用提前 raise/return 让控制流更直。
    # 数据流：校验 min/max -> 若 value 小于 min 返回 min -> 若大于 max 返回 max -> 否则原样返回 value。
    if min_value > max_value:
        raise ValueError("min_value 不能大于 max_value")
    if value < min_value:
        return min_value
    if value > max_value:
        return max_value
    return value
