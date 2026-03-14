"""
文件名: 02_datetime_time.py
主题: datetime 与 time（时间处理的正确姿势）

学习目标:
1. 掌握 datetime 的基本用法：now/strftime/parse（基础）
2. 理解 time 与 datetime 的区别：时间戳 vs 人类时间
3. 认识时区问题：为什么“时间处理很难”

核心概念:
- time.time()：Unix 时间戳（秒），适合存储/比较
- datetime：更适合表达“人类时间”
- naive vs aware：无时区信息 vs 带时区信息

使用场景:
- 日志时间：格式化输出
- 过期时间：比较时间戳/时间差
"""

from __future__ import annotations

import time
from datetime import UTC, datetime, timedelta


def demo_time_timestamp() -> None:
    print("=== 1) time：时间戳 ===")
    # [概念] Unix Timestamp（时间戳）
    # 定义：从 1970-01-01 00:00:00 UTC 开始经过的秒数（float 类型），与时区无关的绝对时间点。
    # 在此处作用：获取当前系统时间戳，常用于计算耗时、生成唯一 ID 或跨系统传输时间。
    # 数据流：系统内核时钟 -> C 库 time() -> Python float 对象。
    ts = time.time()
    print("timestamp =", ts)
    print("as int seconds =", int(ts))


def demo_datetime() -> None:
    print("\n=== 2) datetime：人类时间 ===")
    # [概念] Naive datetime（无时区时间）
    # 定义：不包含 tzinfo 的 datetime 对象，含义取决于使用者的假设（通常假定为本地时间），跨时区比较会出错。
    # 在此处作用：获取当前本地时间用于展示，但不推荐用于存储或跨时区计算。
    now_local = datetime.now()
    print("now_local (naive) =", now_local)
    print("formatted =", now_local.strftime("%Y-%m-%d %H:%M:%S"))

    # [概念] Aware datetime（带时区时间）
    # 定义：包含 tzinfo（如 UTC）的 datetime 对象，能准确表达绝对时间点，支持跨时区转换与比较。
    # 在此处作用：获取当前 UTC 时间，这是后端存储时间的最佳实践（统一存 UTC，展示转本地）。
    # 数据流：系统 UTC 时间 -> 附带 UTC 时区对象 -> 构造 aware datetime。
    now_utc = datetime.now(UTC)
    print("now_utc (aware) =", now_utc)

    # [概念] timedelta（时间差）
    # 定义：表示两个 datetime 之间的时间差（天、秒、微秒），支持加减运算。
    # 在此处作用：计算“明天此时”的时间点。
    # 数据流：datetime 对象 + timedelta 对象 -> 新的 datetime 对象（自动处理进位/跨月/跨年）。
    tomorrow = now_utc + timedelta(days=1)
    print("tomorrow utc =", tomorrow)


def common_mistakes() -> None:
    print("\n=== 常见坑提醒 ===")

    # 1) 混用 naive 与 aware datetime：比较/运算会抛异常或产生错误结果
    # 2) 把本地时间当 UTC 存储：跨时区会产生错乱
    # 工程建议：
    # - 存储统一用 UTC 时间戳或 UTC aware datetime
    # - 展示给用户时再转换成目标时区


def main() -> None:
    demo_time_timestamp()
    demo_datetime()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 时间戳适合存储与比较；datetime 适合展示与业务表达。\n"
        "- 时区处理要谨慎：尽量内部统一 UTC，展示时转换。\n"
    )


if __name__ == "__main__":
    main()

