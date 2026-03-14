"""
文件名: 03_pytest_basics.py
主题: pytest 基础（最小可运行单元测试示例）

学习目标:
1. 理解为什么要写测试：防回归、可重构、提升信心
2. 掌握 pytest 最小写法：assert + 测试函数命名
3. 认识测试组织方式：tests/ 目录、test_*.py 命名

核心概念:
- pytest 自动发现：tests/test_*.py 或 test_*.py
- 断言：直接用 assert 表达期望
- 固定输入输出：纯函数更容易测试

使用场景:
- 工具函数/业务规则：非常适合单元测试
- 重构前先补测试：保护行为不变

运行方式（项目根目录）:
  pip install -r requirements.txt
  pytest -q
"""

from __future__ import annotations


def add(a: int, b: int) -> int:
    # [概念] pure function（纯函数，易测试）
    # 定义：相同输入得到相同输出、无外部副作用（不读写外部状态、不做 IO）。
    # 在此处作用：add 是典型可单元测试的目标；用 pytest 写断言无需准备复杂环境。
    # 数据流：输入 a,b -> 执行确定性计算 -> 返回结果，便于在测试用例中直接 assert add(1,2)==3。
    return a + b


def main() -> None:
    print("本文件主要解释 pytest 的概念；真正的测试文件在 tests/ 目录。")
    print("示例函数 add(1,2) =", add(1, 2))
    # [概念] pytest 自动发现与断言
    # 定义：pytest 通过文件/函数命名约定自动发现测试；直接用 assert 表达期望，由框架收集失败信息与堆栈。
    # 在此处作用：展示被测函数；实际测试应在 tests/test_math.py 之类文件中写：
    #   def test_add():
    #       assert add(1, 2) == 3
    print(
        "\n=== 总结 ===\n"
        "- pytest 用 assert 写测试非常直接。\n"
        "- 把可复用逻辑写成小函数，会让测试更简单。\n"
    )


if __name__ == "__main__":
    main()
