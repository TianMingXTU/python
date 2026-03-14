"""
文件名: 05_logging_basics.py
主题: logging（比 print 更适合真实工程）

学习目标:
1. 理解为什么工程中用 logging 而不是 print
2. 掌握基础配置：level/handler/formatter
3. 学会在模块中获取 logger，并输出结构化信息

核心概念:
- 日志级别：DEBUG/INFO/WARNING/ERROR/CRITICAL
- Handler：输出到哪里（控制台/文件/网络）
- Formatter：输出格式
- logger 名称通常用 __name__：可按模块粒度控制日志

使用场景:
- 服务运行日志：启动、请求、错误、性能
- 脚本批处理：记录处理进度与异常数据
"""

from __future__ import annotations

import logging
from pathlib import Path


# [概念] Logger Instance（日志记录器实例）
# 定义：通过 logging.getLogger 获取的单例对象，通常以模块名（__name__）命名，形成父子层级关系（如 a.b 继承自 a）。
# 在此处作用：创建一个模块级 logger，供本模块内所有函数使用。
# 数据流：getLogger() -> 查找/创建 Logger 对象 -> 返回引用。
logger = logging.getLogger(__name__)


def configure_logging(log_file: Path) -> None:
    # 基础配置：同时输出到控制台与文件
    # [概念] Log Level（日志级别）
    # 定义：DEBUG < INFO < WARNING < ERROR < CRITICAL。低于设定级别的日志会被忽略。
    # 在此处作用：设置 logger 自身级别为 DEBUG（最低门槛），以便 handler 可以捕获所有级别。
    logger.setLevel(logging.DEBUG)

    fmt = logging.Formatter(
        fmt="%(asctime)s %(levelname)s %(name)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # [概念] Handler（处理器）
    # 定义：决定日志输出目标的组件（StreamHandler->控制台, FileHandler->文件）。
    # 在此处作用：创建控制台处理器，仅显示 INFO 及以上重要信息。
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(fmt)

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(fmt)

    # 防止重复添加 handler（在交互式环境/重复调用时很常见）
    logger.handlers.clear()
    logger.addHandler(console)
    logger.addHandler(file_handler)


def process_items(items: list[str]) -> None:
    # [概念] Parameterized Logging（参数化日志）
    # 定义：使用 %s 占位符而非 f-string 拼接。
    # 在此处作用：只有当日志真正需要输出时，才进行字符串格式化，提升性能（Lazy evaluation）。
    # 数据流：日志调用 -> 检查级别 -> 若满足则执行格式化 -> 传递给 handlers。
    logger.info("start processing items, count=%d", len(items))
    for item in items:
        if not item.strip():
            logger.warning("skip empty item")
            continue
        logger.debug("processing item=%r", item)
    logger.info("done")


def common_mistakes() -> None:
    print("\n=== 常见坑提醒 ===")
    # 1) 用 f-string 拼日志：logger.info(f"...{x}...") 会提前计算字符串，DEBUG 级别也会浪费开销
    # 推荐使用参数化日志：logger.info("x=%s", x)
    # 2) 到处 basicConfig：会造成重复 handler 与重复输出


def main() -> None:
    log_file = Path(__file__).resolve().parent / "_tmp" / "app.log"
    log_file.parent.mkdir(exist_ok=True)
    configure_logging(log_file)

    process_items(["a", " ", "b"])
    print("log written to:", log_file)

    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- logging 支持级别、格式、输出目标，是工程化必备。\n"
        "- 推荐用参数化日志避免无谓的字符串拼接。\n"
    )


if __name__ == "__main__":
    main()

