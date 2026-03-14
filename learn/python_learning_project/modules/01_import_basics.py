"""
文件名: 01_import_basics.py
主题: import 与 from ... import ...

学习目标:
1. 掌握 import 的基本形式与命名空间含义
2. 理解 from ... import ... 的便利与潜在风险
3. 了解导入时机与“导入副作用”

核心概念:
- import 创建模块对象，并把名字绑定到当前命名空间
- from x import y 把 y 直接绑定到当前命名空间
- 导入副作用：模块顶层代码会在首次 import 时执行一次

使用场景:
- 组织代码：把可复用功能拆到模块
- 控制依赖：避免循环导入，避免顶层做重操作
"""

from __future__ import annotations

import math
from pathlib import Path


def main() -> None:
    print("=== 1) import 模块名 ===")
    # [概念] module object（模块对象）与 namespace（命名空间）
    # 定义：import math 会创建/加载一个模块对象，并把名字 math 绑定到当前模块的全局命名空间。
    # 在此处作用：通过 math.pi、math.sqrt 显式使用模块前缀，避免名称冲突，并让来源一眼可见。
    # 关联：
    # - attribute access：math.pi 是从模块对象上取属性；模块把函数/常量作为属性暴露。
    # - import cache：首次 import 后模块会缓存在 sys.modules，后续 import 复用同一个模块对象（不会重复执行顶层代码）。
    # 数据流：执行 import math -> 解释器在 sys.path 中定位标准库模块 -> 执行 math 的初始化（首次）-> 绑定名字 math -> 访问 math.pi/math.sqrt 返回值并打印。
    print("math.pi =", math.pi)
    print("math.sqrt(9) =", math.sqrt(9))

    print("\n=== 2) from ... import ... ===")
    # from ... import ... 更简洁，但会把名字直接塞进当前命名空间
    # 在大文件里容易和本地变量/函数重名，因此建议：
    # - 只导入少量明确名称
    # - 或者使用模块前缀（math.sqrt）保持清晰
    # [概念] name binding（名字绑定）风险：from x import y
    # 定义：from math import sqrt 会把 sqrt 这个名字直接绑定到当前命名空间，而不是通过 math.sqrt 访问。
    # 在此处作用：演示简洁调用 sqrt(16)，但也提示“名字更容易冲突/被覆盖”，尤其在大文件或多人协作中。
    # 关联：
    # - shadowing：若当前作用域已有同名变量/函数 sqrt，会被新的导入覆盖或反过来被覆盖，导致难排查的问题。
    # 数据流：执行 from math import sqrt -> 当前模块 globals() 新增名字 sqrt 指向 math.sqrt 函数对象 -> 调用 sqrt(16) 实际执行 math.sqrt。
    from math import sqrt

    print("sqrt(16) =", sqrt(16))

    print("\n=== 3) 导入搜索路径（简化说明）===")
    # sys.path 决定 import 去哪里找模块：
    # - 当前工作目录
    # - 标准库路径
    # - site-packages
    # 这里不打印 sys.path 全量，避免输出太长
    # [概念] sys.path（导入搜索路径）
    # 定义：import 会按 sys.path 中的目录顺序查找模块/包；常见包含当前工作目录、标准库、site-packages。
    # 在此处作用：打印项目根目录，帮助你理解“以项目根目录运行”时包导入更稳定（配合 python -m）。
    # 关联：
    # - python -m：以模块方式运行能更符合包结构的导入路径（见 modules/02_custom_module_demo.py）。
    # 数据流：解释器启动时构建 sys.path -> import 根据 sys.path 定位模块 -> Path(...) 只用于展示该项目的位置。
    print("项目根目录 =", Path(__file__).resolve().parents[1])

    print(
        "\n=== 常见坑提醒 ===\n"
        "- 不要在模块顶层做重操作（请求网络/读大文件），否则 import 会很慢且难测试。\n"
        "- 避免循环导入：通常通过重构依赖、延迟导入或抽公共模块解决。\n"
    )


if __name__ == "__main__":
    main()
