"""
文件名: run.py
主题: 运行入口（按文件路径运行示例）

你会在本文件看到一种“统一的概念注释结构”，并在关键代码处解释：
1) 定义：该概念在工程语境中的明确定义（保留英文术语）
2) 作用：它在当前函数/语句中的具体作用
3) 关联：它与项目中其他概念（安全、路径、模块执行、输入）之间的关系
4) 数据流：运行时数据如何从输入流转到输出（参数 -> 校验 -> 执行）

用法:
- 列出示例：python run.py list
- 运行某个示例：python run.py data_structures_algorithms/01_complexity_analysis.py
"""

from __future__ import annotations

import os
import runpy
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
# 概念：Project Root（项目根目录）
# 定义：Project Root 是“相对路径解析”的基准目录，通常是项目代码的最顶层目录之一。
# 作用：本入口将所有用户输入的相对路径都解析到 ROOT 下，确保“运行目标”稳定可复现。
# 关联：与 Path Traversal（路径穿越）防护直接相关；也与 runpy.run_path 的执行目标绑定。
# 数据流：脚本启动 -> 计算 __file__ 的绝对路径 -> ROOT 固定 -> 后续所有 rel_path 以 ROOT 为锚点解析。


def list_examples() -> None:
    for module_dir in ["data_structures_algorithms", "operating_systems", "computer_networks"]:
        p = ROOT / module_dir
        # 概念：Deterministic Discovery（确定性发现）
        # 定义：确定性发现指“同一输入与同一代码库状态下，总能列出相同的文件集合与顺序”。
        # 作用：通过固定模块目录列表 + sorted 排序，让复习/回归运行时输出稳定。
        # 关联：与可重复运行（reproducibility）相关；也降低对 OS 文件系统枚举顺序差异的敏感性。
        # 数据流：module_dir -> ROOT / module_dir 生成目录路径 -> glob("*.py") 列出 -> sorted 固定顺序 -> 打印相对路径。
        if not p.exists():
            continue
        files = sorted([x for x in p.glob("*.py") if x.name != "__init__.py"])
        print(f"\n[{module_dir}]")
        for f in files:
            rel = f.relative_to(ROOT).as_posix()
            print(" -", rel)


def run_example(rel_path: str) -> None:
    target = (ROOT / rel_path).resolve()
    # 概念：Path Resolution（路径解析）
    # 定义：路径解析是把“用户提供的相对路径/符号路径”转为“规范化绝对路径”的过程（resolve 会消解 .. 与符号链接）。
    # 作用：把 rel_path 映射到实际文件 target，为后续安全校验与执行准备准确输入。
    # 关联：与 Path Traversal（路径穿越）防护绑定；也与文件存在性检查、后续执行 runpy.run_path 的输入一致性相关。
    # 数据流：rel_path -> ROOT / rel_path 拼接 -> resolve 规范化 -> 得到 target 绝对路径。
    if not str(target).startswith(str(ROOT.resolve())):
        # 概念：Path Traversal（路径穿越）防护
        # 定义：Path Traversal 是利用 ../ 等路径片段逃逸到允许目录之外，访问/执行非预期文件的攻击方式。
        # 作用：拒绝 ROOT 之外的目标文件，避免执行用户构造的任意本机 .py 文件。
        # 关联：这是“代码执行入口”的最关键安全边界；与 runpy.run_path 的执行能力组合后，风险会被放大。
        # 数据流：target 规范化后 -> 与 ROOT.resolve() 前缀对比 -> 不匹配则立即抛错并终止执行链路。
        raise ValueError("只允许运行项目目录内的文件")
    if not target.exists():
        raise FileNotFoundError(f"找不到文件: {rel_path}")
    if target.suffix != ".py":
        raise ValueError("只支持运行 .py 文件")
    runpy.run_path(str(target), run_name="__main__")
    # 概念：Module Execution via runpy（通过 runpy 执行模块）
    # 定义：runpy.run_path 会在一个“新的全局命名空间”里执行目标脚本，并把 __name__ 设置为 run_name。
    # 作用：让被执行脚本走到它的 if __name__ == "__main__": main() 分支，从而运行示例。
    # 关联：与脚本的 main 入口约定相关；也与 “统一入口”/“独立运行” 两种运行方式保持一致。
    # 数据流：target 路径 -> 转 str -> runpy 读取文件内容 -> 解释执行 -> 触发目标脚本 main -> 输出到 stdout。


def main() -> None:
    if len(sys.argv) < 2:
        # 概念：Command-line Interface (CLI) Contract（命令行契约）
        # 定义：CLI 契约是指“可执行程序对参数格式、错误码、输出”的约定。
        # 作用：当参数不足时输出用法并返回非 0 退出码，便于脚本化/自动化调用检测失败。
        # 关联：与可观测性相关（错误要可被调用方识别）；也与工程化学习的“可重复运行”相关。
        # 数据流：sys.argv -> 参数校验失败 -> 打印用法 -> sys.exit(2) 终止进程并返回错误码。
        print("用法:")
        print("  python run.py list")
        print("  python run.py <relative_path_to_py>")
        sys.exit(2)

    cmd = sys.argv[1]
    if cmd == "list":
        list_examples()
        return

    # 允许 Windows 复制路径时带反斜杠
    rel = cmd.replace("\\", "/")
    # 概念：Path Normalization（路径规范化）
    # 定义：路径规范化是把不同平台/输入习惯的路径分隔符与表示方式统一为一种内部表示。
    # 作用：把 Windows 常见的反斜杠路径转换为 POSIX 风格，避免后续拼接/relative_to 行为因分隔符差异出错。
    # 关联：与跨平台运行相关；也降低学习者在 Windows 上复制粘贴路径导致的运行失败概率。
    # 数据流：用户输入 cmd -> replace 将 "\" 统一成 "/" -> 作为 rel_path 进入 run_example 执行链。
    run_example(rel)


if __name__ == "__main__":
    os.chdir(str(ROOT))
    # 概念：Working Directory (CWD)（工作目录）
    # 定义：CWD 是进程解析相对路径（如打开文件、导入资源）时所使用的当前目录。
    # 作用：将 CWD 固定到 ROOT，保证示例脚本在引用相对资源路径时结果一致。
    # 关联：与“可重复运行”直接相关；也能避免从任意目录调用 run.py 时，相对路径基准漂移导致的行为差异。
    # 数据流：进程启动时 CWD 可能是任意目录 -> chdir(ROOT) 统一基准 -> 目标脚本中的相对路径解析从 ROOT 出发。
    main()
