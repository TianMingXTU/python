"""
文件名: main.py
主题: main 入口写法与“统一启动点”的价值

学习目标:
1. 理解为什么很多工程会提供一个统一入口（main.py 或 cli.py）
2. 掌握 if __name__ == "__main__" 的最佳实践
3. 学会用 argparse 做最小参数解析（不依赖第三方库）

核心概念:
- 入口保护：避免 import 时执行
- 统一入口：把“选择运行哪个示例”的逻辑集中管理
- argparse：标准库命令行参数解析

使用场景:
- 你把多个脚本沉淀成“一个小工具”时，用统一入口更易用
- CI/自动化：统一入口更方便跑批

运行方式:
- 在 python_learning_project/ 上一级目录执行：
  python -m python_learning_project.main --list
  python -m python_learning_project.main --run basics/05_operators.py
"""

from __future__ import annotations

import argparse
import re
import runpy
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent


def list_examples() -> list[Path]:
    results: list[Path] = []
    is_example = re.compile(r"^\d{2}_.+\.py$").match
    for child in sorted(PROJECT_ROOT.iterdir()):
        if not child.is_dir():
            continue
        if child.name in {"__pycache__", "tests"}:
            continue
        for p in sorted(child.glob("*.py")):
            if is_example(p.name):
                results.append(p)
    return results


def run_example(relative_path: str) -> None:
    # runpy.run_path 会在一个“类似脚本执行”的上下文中运行目标文件
    # 好处：你不需要把每个示例都做成可 import 的模块
    target = (PROJECT_ROOT / relative_path).resolve()
    if not target.exists():
        raise FileNotFoundError(f"示例文件不存在：{relative_path}")
    runpy.run_path(str(target), run_name="__main__")


def main() -> None:
    parser = argparse.ArgumentParser(description="Python Learning Project Runner")
    parser.add_argument("--list", action="store_true", help="列出可运行示例")
    parser.add_argument("--run", type=str, help="运行指定示例（相对 python_learning_project/ 的路径）")
    args = parser.parse_args()

    if args.list:
        for p in list_examples():
            print(p.relative_to(PROJECT_ROOT))
        return

    if args.run:
        run_example(args.run)
        return

    parser.print_help()


if __name__ == "__main__":
    main()
