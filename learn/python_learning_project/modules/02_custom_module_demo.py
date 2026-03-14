"""
文件名: 02_custom_module_demo.py
主题: 自定义模块/包的使用示例

学习目标:
1. 学会从自定义包导入公共 API
2. 理解“对外 API 收口”的好处（通过 __init__.py 暴露）
3. 体验 python -m 的运行方式（推荐用于包结构项目）

核心概念:
- 包导入：import my_package / from my_package import xxx
- __all__：控制 * 导入（不建议在生产代码里用 * 导入）

使用场景:
- 把工具函数沉淀成内部包，供多个脚本/服务复用
"""

from __future__ import annotations

# 这里导入的是 modules/my_package/__init__.py 暴露的公共接口
# [概念] package import（包导入）与 public API（对外接口收口）
# 定义：包（package）是包含 __init__.py 的目录；导入包时会先执行包的 __init__.py，并在其中决定“对外暴露什么”。
# 在此处作用：from modules.my_package import average, clamp, slugify 只依赖稳定的公共接口；内部实现文件可调整而不影响调用方。
# 关联：
# - relative import：my_package 内部用 from .math_utils import ... 组织实现（见 modules/my_package/__init__.py）。
# - import side effects：__init__.py 顶层代码会在首次导入包时执行一次，因此应保持轻量（不要做重 IO）。
# 数据流：解释器定位到 modules 包 -> 定位 my_package 子包 -> 执行 my_package/__init__.py 完成名字绑定 -> 当前模块获得 average/clamp/slugify 的引用并调用。
from modules.my_package import average, clamp, slugify


def main() -> None:
    print("=== 1) 使用自定义包函数 ===")
    print("average =", average([1.0, 2.0, 3.0]))
    print("clamp(15, 0..10) =", clamp(15, min_value=0, max_value=10))
    print("slugify('Hello, Python!') =", slugify("Hello, Python!"))

    print(
        "\n=== 运行方式建议 ===\n"
        "在项目根目录运行：\n"
        "  python -m modules.02_custom_module_demo\n\n"
        "这样能确保包导入路径更符合真实项目结构。\n"
    )
    # [概念] python -m（以模块方式运行）
    # 定义：python -m pkg.mod 会把当前工作目录视为 import 根，并按包结构加载模块；与直接 python path/to/file.py 相比，包导入更稳定。
    # 在此处作用：避免因为运行入口不同导致的“找不到包/相对导入失败”问题，让示例更贴近真实项目的运行方式。
    # 关联：当你在包内写相对导入（from .x import y）时，更推荐用 python -m 从包外运行入口模块。
    # 数据流：解释器根据 modules.02_custom_module_demo 解析包路径 -> 设置 __package__ -> 正确解析 from modules.my_package import ... 并执行 main。


if __name__ == "__main__":
    main()
