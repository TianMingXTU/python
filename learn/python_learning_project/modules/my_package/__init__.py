"""
文件名: __init__.py
主题: 自定义包（package）与 __init__.py 的作用

学习目标:
1. 理解包的概念：一个目录 + __init__.py
2. 学会在 __init__.py 中组织对外 API（可选）
3. 认识“包导入副作用”：__init__.py 会在导入包时执行

核心概念:
- 包：用于组织模块，形成层级命名空间（my_package.xxx）
- __init__.py：包初始化文件，可用于定义 __all__、暴露公共接口

使用场景:
- 把同一领域功能聚合成包：例如 my_package/io、my_package/math
- 对外只暴露稳定 API，内部模块可调整而不影响调用方
"""

from __future__ import annotations

# [概念] __init__.py（包初始化）与 API surface（对外 API 面）
# 定义：导入包时会执行 __init__.py；它常用于组织对外 API（把内部模块的实现细节“收口”在包内）。
# 在此处作用：统一从 math_utils/text_utils 导入 average/clamp/slugify，再由包层对外提供稳定入口，调用方无需知道内部文件名。
# 关联：
# - refactor-friendly：内部模块拆分/重命名时，只要保持 __init__.py 的对外符号不变，调用方代码无需修改。
# - import cost：__init__.py 顶层执行应保持轻量，避免导入包就触发重计算/IO。
# 数据流：from modules.my_package import average -> 触发执行 __init__.py -> 执行相对导入加载子模块 -> 在包命名空间绑定 average 名字 -> 调用方获得引用。
from .math_utils import average, clamp
from .text_utils import slugify

# [概念] __all__（控制 star import）
# 定义：当调用方使用 from pkg import * 时，解释器会参考 __all__ 决定导入哪些名字；不设置时会导出所有“不以下划线开头”的名字。
# 在此处作用：显式声明包的“公共符号列表”，让对外接口清晰可读；同时也能避免星号导入时泄露内部实现名称。
# 关联：生产代码一般不建议使用 import *，但 __all__ 仍是表达公共 API 的一种方式。
# 数据流：from modules.my_package import * -> 读取 __all__ 列表 -> 逐个绑定 average/clamp/slugify 到调用方命名空间。
__all__ = ["average", "clamp", "slugify"]
