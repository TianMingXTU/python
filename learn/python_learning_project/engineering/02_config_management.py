"""
文件名: 02_config_management.py
主题: 配置管理（环境变量 + 默认值 + 强类型）

学习目标:
1. 理解配置来源：环境变量/配置文件/命令行参数
2. 学会把“字符串配置”转换成强类型对象
3. 学会在入口处集中校验配置，避免业务代码到处 if/try

核心概念:
- 入口处校验（fail fast）：错误早暴露、信息更清晰
- 配置对象：用 dataclass 表达，字段带类型与默认值

使用场景:
- Web 服务：PORT/DEBUG/DB_URL
- 脚本：输入目录/输出目录/并发数
"""

from __future__ import annotations

import os
from dataclasses import dataclass


def parse_bool(text: str) -> bool:
    normalized = text.strip().lower()
    # [概念] 布尔配置解析（字符串 -> 强类型）
    # 定义：统一把环境变量中的布尔字符串映射为 True/False，避免在业务处 scattered 的 if/else。
    # 在此处作用：对 "1/true/yes/on" 等常见表达做归一化解析；遇到未知值立即报错（fail fast）。
    # 数据流：原始字符串 -> strip/lower 归一化 -> 在映射表查找 -> 返回布尔值或抛出异常。
    mapping = {"1": True, "true": True, "yes": True, "on": True, "0": False, "false": False, "no": False, "off": False}
    if normalized not in mapping:
        raise ValueError(f"无法把 {text!r} 解析为布尔值")
    return mapping[normalized]


@dataclass(frozen=True)
class Config:
    # [概念] 配置对象（dataclass 强类型）
    # 定义：用 dataclass 表达配置 schema，字段具备类型与默认值，让 IDE/类型检查更友好。
    # 在此处作用：把零散的字符串配置集中到强类型对象，便于传递与测试；frozen=True 可避免运行时被随意修改。
    port: int
    debug: bool
    app_name: str = "python_learning_project"


def load_config() -> Config:
    port_text = os.environ.get("PORT", "8000")
    debug_text = os.environ.get("DEBUG", "false")
    # [概念] 环境变量 -> 强类型（入口集中校验）
    # 定义：在应用入口处将字符串配置转换为目标类型，解析失败立刻抛错（fail fast），减少后续分支与隐藏 bug。
    # 在此处作用：将 PORT 转为 int，将 DEBUG 解析为 bool，并构造 Config。
    # 数据流：os.environ -> 读取字符串 -> int()/parse_bool() -> 构造 Config -> 被 main/应用各处使用。
    port = int(port_text)
    debug = parse_bool(debug_text)
    return Config(port=port, debug=debug)


def main() -> None:
    print("=== 配置管理示例 ===")
    print("你可以设置环境变量后再运行：")
    print("  PowerShell: $env:PORT='9000'; $env:DEBUG='true'")
    try:
        cfg = load_config()
        print("config =", cfg)
    except Exception as exc:
        print("配置错误：", exc)

    print(
        "\n=== 总结 ===\n"
        "- 配置通常来自环境变量/文件/命令行，入口处集中解析与校验。\n"
        "- 把配置转换成强类型对象能显著减少后续分支与错误。\n"
    )


if __name__ == "__main__":
    main()
