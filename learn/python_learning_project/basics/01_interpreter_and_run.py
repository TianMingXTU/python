"""
文件名: 01_interpreter_and_run.py
主题: Python 解释器与运行方式

学习目标:
1. 理解“解释器”是什么，以及 Python 代码如何被执行
2. 掌握常见运行方式：交互式、脚本运行、模块运行（-m）
3. 认识 __name__ == "__main__" 的意义

核心概念:
- 解释器（Interpreter）：读取源码，编译为字节码，再由虚拟机执行
- 运行方式：REPL / 运行脚本 / 运行模块
- 入口保护：__name__ == "__main__"

使用场景:
- 写一次性脚本：直接 python file.py
- 写可复用模块：python -m package.module（便于相对导入）
- 写库与命令行工具：用入口保护避免“被 import 就执行”
"""

from __future__ import annotations

import sys
from pathlib import Path


def show_runtime_info() -> None:
    # [概念] Interpreter（解释器进程）
    # 定义：运行 Python 程序时，本质是启动一个 Python 解释器进程；它负责把源码编译成 bytecode 并在虚拟机里执行。
    # 在此处作用：通过 sys.executable/sys.version/sys.argv 等信息，确认“到底是哪一个解释器、以什么参数、在什么环境里”在跑代码。
    # 关联：
    # - virtual environment（venv）：不同解释器路径意味着不同的 site-packages 与依赖集合。
    # - module execution（-m）：以模块方式启动会影响 sys.path 与相对导入行为。
    # 数据流：命令行启动解释器 -> 解释器解析参数生成 sys.argv -> 初始化运行环境 -> 执行目标脚本/模块。
    #
    # [概念] sys.executable
    # 定义：当前解释器可执行文件路径。
    # 在此处作用：排查“装了依赖但 import 失败”的首选信息（通常是用错了解释器/虚拟环境）。
    print("解释器路径 sys.executable =", sys.executable)
    print("Python 版本 sys.version =", sys.version.split()[0])
    # [概念] sys.argv
    # 定义：启动解释器时的命令行参数列表；argv[0] 通常是脚本路径或模块入口。
    # 在此处作用：脚本/CLI 读取参数的原始入口；argparse 等库就是在此基础上做解析与校验。
    # 数据流：shell 命令 -> 参数分词 -> 解释器填充 sys.argv -> 程序读取 sys.argv/argparse 生成结构化配置。
    print("脚本参数 sys.argv =", sys.argv)

    # [概念] __file__
    # 定义：模块文件在磁盘上的路径（运行脚本/导入模块时由解释器设置）；交互式 REPL 或某些打包环境可能没有。
    # 在此处作用：把“相对当前文件定位资源”的逻辑锚定到绝对路径，避免受 cwd 变化影响。
    # 关联：
    # - cwd（当前工作目录）：相对路径默认基于 cwd；如果 cwd 变化，直接用相对路径容易读错文件。
    # 数据流：解释器加载模块 -> 记录模块源文件路径 -> 注入到模块全局变量 __file__。
    current_file = Path(__file__).resolve()
    print("当前文件 __file__ =", str(current_file))
    print("当前工作目录 cwd =", str(Path.cwd()))


def demo_name_main_guard() -> None:
    # [概念] __name__ 与入口保护（main guard）
    # 定义：解释器为每个模块设置 __name__；当模块作为“程序入口”执行时，__name__ 取 "__main__"。
    # 在此处作用：用 if __name__ == "__main__": main() 把“可复用定义”和“可执行入口”分离，避免 import 时产生副作用。
    # 关联：
    # - import：导入模块会执行模块顶层代码一次；如果顶层包含 IO/网络请求/写文件，就会在 import 时意外触发。
    # - testability：把逻辑放进函数并由 main 触发，测试可以 import 并直接调用函数，而不必跑整段脚本流程。
    # 数据流：直接运行脚本 -> 入口模块 __name__="__main__" -> 执行 main()；被 import -> __name__="basics.01_interpreter_and_run" -> 不执行 main。
    print("本模块 __name__ =", __name__)


def main() -> None:
    print("=== 1) 运行时信息 ===")
    show_runtime_info()

    print("\n=== 2) __name__ 与入口保护 ===")
    demo_name_main_guard()

    print(
        "\n=== 3) 运行方式提示（手动尝试）===\n"
        "在命令行中进入项目根目录后，试试：\n"
        "  python basics/01_interpreter_and_run.py\n"
        "  python -c \"print('hello from -c')\"\n"
        "  python -m basics.01_interpreter_and_run\n\n"
        "为什么推荐 -m？\n"
        "- 当你的代码变成“包/模块”结构时，-m 更接近真实项目的启动方式\n"
        "- 相对导入在 -m 下更稳定（避免把包当成普通脚本执行导致导入混乱）\n"
    )


if __name__ == "__main__":
    # 常见坑：
    # 1) 把可复用代码写在顶层，导致 import 时就执行（例如发请求、写文件）
    # 2) 在模块顶层读取 sys.argv 并执行业务逻辑，导致测试和复用困难
    # 正确做法：把逻辑放进 main()，并用入口保护控制“何时执行”
    main()
