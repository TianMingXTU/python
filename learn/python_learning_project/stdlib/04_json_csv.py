"""
文件名: 04_json_csv.py
主题: json 与 csv（最常见的数据交换格式）

学习目标:
1. 掌握 json 的 dumps/loads 与文件读写
2. 掌握 csv 的 DictWriter/DictReader
3. 理解编码、换行与数据类型在序列化中的坑

核心概念:
- JSON 只能表达有限类型：dict/list/str/number/bool/null
- Python 的 datetime/Path 等需要自定义序列化策略
- CSV 本质是文本：类型信息需要你自己约定

使用场景:
- 配置文件、接口数据：JSON
- 表格交换、导入导出：CSV
"""

from __future__ import annotations

import csv
import json
from pathlib import Path


def demo_json(tmp_dir: Path) -> None:
    print("=== 1) JSON ===")
    data = {"name": "alice", "age": 30, "tags": ["python", "backend"], "active": True, "note": None}

    # [概念] JSON Serialization（JSON 序列化）
    # 定义：将 Python 对象（dict/list等）转换为 JSON 格式字符串的过程。仅支持基本类型。
    # 在此处作用：将 data 字典转换为格式化（indent=2）且保留中文（ensure_ascii=False）的字符串。
    # 数据流：Python dict -> 递归检查类型 -> 生成 JSON 字符串 -> 写入内存/文件。
    text = json.dumps(data, ensure_ascii=False, indent=2)
    print("json text:\n", text)

    p = tmp_dir / "user.json"
    p.write_text(text, encoding="utf-8")
    loaded = json.loads(p.read_text(encoding="utf-8"))
    print("loaded =", loaded)


def demo_csv(tmp_dir: Path) -> None:
    print("\n=== 2) CSV ===")
    rows = [
        {"name": "alice", "age": "30"},
        {"name": "bob", "age": "18"},
    ]

    p = tmp_dir / "users.csv"
    # [概念] CSV newline=""（CSV 换行控制）
    # 定义：打开文件时指定 newline=""，防止不同 OS 的换行符转换导致 CSV 出现空行（因为 csv 模块自带换行逻辑）。
    # 在此处作用：正确打开文件用于写入 CSV。
    with p.open("w", encoding="utf-8", newline="") as f:
        # [概念] DictWriter（字典写入器）
        # 定义：csv 模块提供的类，允许用字典而非列表来写入行，自动对应表头。
        # 在此处作用：定义列名并写入多行字典数据。
        # 数据流：Python dict -> 按 fieldnames 排序提取值 -> 转义特殊字符 -> 写入文件流。
        writer = csv.DictWriter(f, fieldnames=["name", "age"])
        writer.writeheader()
        writer.writerows(rows)

    with p.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        loaded = list(reader)
    print("loaded csv =", loaded)

    # 注意：CSV 读出来都是字符串
    ages = [int(r["age"]) for r in loaded]
    print("ages (int) =", ages)


def common_mistakes() -> None:
    print("\n=== 常见坑提醒 ===")
    # 1) JSON 默认 ensure_ascii=True，会把中文转成 \uXXXX；展示用 ensure_ascii=False
    # 2) 写 CSV 忘记 newline=""，在 Windows 上可能出现空行
    # 3) 误以为 CSV 会自动保留类型：它不保留，需要你自己转换


def main() -> None:
    tmp_dir = Path(__file__).resolve().parent / "_tmp"
    tmp_dir.mkdir(exist_ok=True)
    demo_json(tmp_dir)
    demo_csv(tmp_dir)
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- JSON 适合结构化数据；CSV 适合表格交换但不保留类型。\n"
        "- Windows 写 CSV 记得 newline=''。\n"
        "- 序列化要注意编码与类型转换策略。\n"
    )


if __name__ == "__main__":
    main()

