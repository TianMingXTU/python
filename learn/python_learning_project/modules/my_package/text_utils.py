"""
文件名: text_utils.py
主题: 自定义模块示例（文本工具函数）

学习目标:
1. 学会写一个可复用、可测试的小工具函数
2. 理解“规范化输入”的价值：减少后续逻辑分支

核心概念:
- slugify：把文本转换成 URL/文件名友好的形式
"""

from __future__ import annotations

import re


_NON_ALNUM = re.compile(r"[^a-z0-9]+")


def slugify(text: str) -> str:
    # [概念] normalization pipeline（规范化流水线）
    # 定义：把输入依次经过多个小步骤转换（strip/lower/sub/strip），每一步都让数据更接近目标形式。
    # 在此处作用：把任意文本转成 URL/文件名友好的 slug：小写、非字母数字转为连字符、去掉两端连字符。
    # 关联：
    # - regex substitution：用预编译的 Pattern（_NON_ALNUM）提高重复调用时的性能并集中规则。
    # - idempotent-ish：对已经是 slug 的输入再次 slugify 结果通常不变，有利于把它作为“统一入口”使用。
    # 数据流：text -> strip/lower 得到 normalized -> regex 把非 [a-z0-9] 连续段替换为 "-" -> 去掉首尾 "-" -> return。
    normalized = text.strip().lower()
    normalized = _NON_ALNUM.sub("-", normalized)
    normalized = normalized.strip("-")
    return normalized
