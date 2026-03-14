"""
文件名: 01_venv_pip_requirements.py
主题: venv / pip / requirements.txt（工程化开发基础）

学习目标:
1. 理解为什么要用虚拟环境：隔离依赖，避免“我电脑能跑你电脑不能跑”
2. 掌握 venv 创建/激活/退出，以及 pip 安装依赖
3. 理解 requirements.txt 的定位：冻结依赖版本，保证可复现

核心概念:
- venv：标准库自带虚拟环境工具
- pip：包管理工具
- requirements.txt：依赖清单（可选 pin 版本）

使用场景:
- 任何非一次性小脚本的项目都建议使用 venv
- CI/CD：用 requirements.txt 安装依赖，保证环境一致
"""

from __future__ import annotations

import os
import sys
from pathlib import Path


def in_venv() -> bool:
    # 一个简单判断：sys.prefix 与 sys.base_prefix 不同通常代表在 venv 中
    # [概念] virtual environment（虚拟环境）
    # 定义：venv 为项目创建隔离的解释器与 site-packages，避免全局依赖污染与版本冲突。
    # 在此处作用：通过比较 base_prefix 与 prefix 判断是否在隔离的解释器中运行。
    # 数据流：解释器启动 -> venv 修改 sys.prefix 指向虚拟环境路径 -> 本函数比较两个前缀返回布尔值。
    return getattr(sys, "base_prefix", sys.prefix) != sys.prefix


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    req = project_root / "requirements.txt"
    print("项目根目录 =", project_root)
    print("requirements.txt exists?", req.exists())
    print("当前是否在 venv 中？", in_venv())
    print("解释器路径 =", sys.executable)

    print(
        "\n=== 推荐命令（Windows PowerShell）===\n"
        "在项目根目录执行：\n"
        "  python -m venv .venv\n"
        "  .\\.venv\\Scripts\\Activate.ps1\n"
        "  python -m pip install -U pip\n"
        "  pip install -r requirements.txt\n"
        "退出虚拟环境：\n"
        "  deactivate\n"
    )

    # 常见坑提醒
    if os.name == "nt":
        print(
            "\n常见坑：PowerShell 执行策略可能阻止激活脚本。\n"
            "可在管理员 PowerShell 中执行：\n"
            "  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser\n"
        )

    print(
        "\n=== 总结 ===\n"
        "- 用 venv 隔离依赖；用 requirements.txt 固化依赖，保证可复现。\n"
        "- pip 安装依赖前先升级 pip，减少奇怪问题。\n"
    )


if __name__ == "__main__":
    main()
