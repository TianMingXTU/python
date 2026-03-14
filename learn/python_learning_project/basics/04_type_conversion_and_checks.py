"""
文件名: 04_type_conversion_and_checks.py
主题: 类型转换、type 与 isinstance 的实践

学习目标:
1. 掌握常见显式类型转换（int/float/str/bool）
2. 理解“转换失败”为什么会抛异常，而不是返回特殊值
3. 学会在真实场景中做输入校验与错误处理

核心概念:
- 显式转换：int("12")、float("3.14")、str(123)、bool(x)
- 失败即异常：ValueError / TypeError
- 校验策略：尽早失败（fail fast），把错误信息变得可读

使用场景:
- 读取环境变量/配置文件（通常是字符串），需要转换为正确类型
- 处理用户输入或外部接口返回数据，必须做鲁棒校验
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


def parse_int(text: str) -> int:
    # [概念] explicit conversion（显式类型转换）
    # 定义：通过 int/float/str 等构造器把输入转换为目标类型；转换失败会抛 ValueError/TypeError，而不是返回特殊值。
    # 在此处作用：parse_int 把“底层转换异常”包装成更贴近业务语境的错误信息，调用方能更快定位问题输入。
    # 关联：
    # - exception chaining（异常链）："raise ... from exc" 保留原始堆栈，既可读又可追踪根因。
    # - fail fast：在入口处立刻抛出可读错误，避免错误值继续流入后续计算。
    # 数据流：外部字符串 text -> int(text) 尝试解析 -> 成功返回 int；失败捕获 ValueError -> 重新 raise 带上下文的新 ValueError 并附带原异常。
    try:
        return int(text)
    except ValueError as exc:
        raise ValueError(f"无法把 {text!r} 转换为整数") from exc


def parse_bool(text: str) -> bool:
    # [概念] truthiness vs parsing（真值规则 vs 语义解析）
    # 定义：bool(x) 做的是“真值判断”（非空字符串为 True），不是把 "true"/"false" 解析为布尔语义。
    # 在此处作用：parse_bool 用 mapping 把有限集合的字符串映射为 True/False，避免 bool("False")==True 这种语义错误。
    # 关联：
    # - normalization：先 strip+lower 归一化输入，减少分支与兼容不同写法（"YES"/" yes "）。
    # - input validation：遇到不支持的值直接 raise，避免默认成 True/False 造成隐性错误。
    # 数据流：text -> normalized -> 查 mapping -> 命中则返回 bool；未命中则抛 ValueError 并列出可接受值。
    normalized = text.strip().lower()
    mapping = {
        "1": True,
        "true": True,
        "yes": True,
        "y": True,
        "on": True,
        "0": False,
        "false": False,
        "no": False,
        "n": False,
        "off": False,
    }
    if normalized not in mapping:
        raise ValueError(f"无法把 {text!r} 解析为布尔值，可选值：{sorted(mapping)}")
    return mapping[normalized]


@dataclass(frozen=True)
class AppConfig:
    # 一个非常常见的真实场景：配置来自环境变量/文件（字符串），最终需要强类型字段
    # [概念] dataclass（数据类）
    # 定义：dataclass 是标准库提供的 class decorator，用于快速生成数据对象的 __init__/__repr__/__eq__ 等样板代码。
    # 在此处作用：用强类型字段表达配置契约（port: int, debug: bool），让后续业务代码基于明确类型工作。
    # 关联：
    # - frozen：冻结对象，禁止运行时修改字段，适合配置/常量；避免“程序跑着跑着配置被改了”的隐性问题。
    # 数据流：build_config 解析字符串 -> 生成 AppConfig 实例 -> 业务代码读取 cfg.port/cfg.debug 做分支与绑定。
    port: int
    debug: bool


def build_config(raw: dict[str, Any]) -> AppConfig:
    # [概念] fail fast at boundary（边界处尽早失败）
    # 定义：把外部输入（用户/环境/网络）在系统边界处转换成内部强类型结构，并在这里集中校验；失败立即抛出清晰异常。
    # 在此处作用：build_config 把 raw 中的字符串配置解析为 AppConfig，确保进入业务逻辑前类型与约束已满足。
    # 关联：
    # - boundary layer：入口（CLI/HTTP handler/worker）通常负责解析与校验；核心逻辑尽量假设输入已合法。
    # - error message：把错误信息写得可读，比在业务深处抛出 TypeError 更易定位。
    # 数据流：raw(dict) -> 取出 PORT/DEBUG（默认值兜底）-> 类型断言（模拟环境变量的 str）-> parse_int/parse_bool -> AppConfig 返回。
    #
    # 这里展示一种“在入口处统一校验”的方式：
    # - 不要把类型转换散落在业务逻辑中
    # - 先把输入规范化为强类型结构，再写业务代码会更简单
    port_raw = raw.get("PORT", "8000")
    debug_raw = raw.get("DEBUG", "false")

    if not isinstance(port_raw, str):
        raise TypeError("PORT 必须是字符串（模拟从环境变量读取的情况）")
    if not isinstance(debug_raw, str):
        raise TypeError("DEBUG 必须是字符串（模拟从环境变量读取的情况）")

    return AppConfig(port=parse_int(port_raw), debug=parse_bool(debug_raw))


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) bool("False") 为 True
    print('bool("False") =', bool("False"), "（非空字符串都是真）")

    # 2) 用 type(x) == int 判断“是不是整数”，会遗漏子类（例如 bool）
    # 更常见的坑：你以为 bool 不是 int，但 isinstance(True, int) 为 True
    print("isinstance(True, int) =", isinstance(True, int))


def main() -> None:
    print("=== 1) 显式转换 ===")
    print("int('12') =", int("12"))
    print("float('3.14') =", float("3.14"))
    print("str(123) =", str(123))

    print("\n=== 2) 布尔解析（正确做法）===")
    for text in ("true", "False", "1", "0", "yes", "off"):
        print(text, "=>", parse_bool(text))

    print("\n=== 3) 配置构建示例 ===")
    config = build_config({"PORT": "9000", "DEBUG": "on"})
    print("config =", config)

    print("\n=== 4) 转换失败演示 ===")
    try:
        parse_int("12.3")
    except ValueError as exc:
        print("预期错误：", exc)

    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 类型转换失败应抛异常：能保留错误上下文，便于定位。\n"
        "- bool() 不是“解析字符串布尔值”的工具，解析要用映射。\n"
        "- 在入口处把外部输入转换为强类型结构，业务逻辑会更干净。\n"
    )


if __name__ == "__main__":
    main()
