"""
文件名: 05_ast_intro.py
主题: AST 基础认知（ast 模块）——代码也是数据

学习目标:
1. 理解 AST：源代码的结构化表示
2. 学会用 ast.parse 把代码解析为语法树
3. 学会遍历 AST，提取信息（函数名、调用等）

核心概念:
- AST 是静态结构：不执行代码也能分析
- 常见用途：代码检查、自动重构、格式化、静态分析

使用场景:
- 写简单的代码扫描工具：找所有函数定义/调用
- 理解 Python 语法结构：if/for/with 在 AST 里长什么样
"""

from __future__ import annotations

import ast


SOURCE = """
def add(a, b):
    return a + b

def greet(name):
    print("hello", name)
"""


class FunctionCollector(ast.NodeVisitor):
    def __init__(self) -> None:
        # [概念] AST（Abstract Syntax Tree）
        # 定义：AST 是把源代码解析成“结构化语法节点”的树形数据结构；它描述的是语法结构，而不是运行时的值。
        # 在此处作用：FunctionCollector 不执行 SOURCE，而是静态遍历 AST 来收集“函数定义名”和“函数调用名”。
        # 关联：
        # - compiler pipeline：source code -> tokenize/parse -> AST -> bytecode；这里停在 AST 阶段做静态分析。
        # - dis：dis 查看的是 bytecode；AST 更接近源码结构，适合做重构/检查。
        # 数据流：ast.parse(SOURCE) 产出 Module 节点 -> visitor.visit(tree) 递归分发到 visit_* 方法 -> collector 内部列表累积结果。
        self.func_names: list[str] = []
        self.calls: list[str] = []

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        # [概念] NodeVisitor dispatch（访问者分发）
        # 定义：NodeVisitor.visit 会根据节点类型自动调用同名方法（例如 FunctionDef -> visit_FunctionDef）；没有对应方法时走 generic_visit。
        # 在此处作用：当遍历到函数定义节点时，把函数名记录下来，再继续遍历函数体，确保能进一步捕获函数内部的 Call 节点。
        # 关联：
        # - generic_visit：递归访问子节点的默认实现；如果你不调用它，遍历会在当前节点“截断”。
        # 数据流：visit(tree) -> 遇到 FunctionDef -> 调用 visit_FunctionDef(node) -> append(node.name) -> generic_visit(node) 深入 body。
        self.func_names.append(node.name)
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        # 只做最基础的函数名提取：复杂情况（属性调用、lambda）需要更完整逻辑
        # [概念] ast.Call（调用表达式节点）
        # 定义：Call 节点描述一次“调用表达式”，node.func 表示被调用对象（可能是 Name/Attribute/Lambda/...），args/keywords 表示实参。
        # 在此处作用：我们仅在 node.func 是 ast.Name 时提取函数名（例如 print(...) -> "print"），避免把 obj.method(...) 误当作简单函数名。
        # 关联：
        # - Name vs Attribute：Name 对应 `foo(...)`；Attribute 对应 `obj.foo(...)`，真实工具需要同时处理。
        # 数据流：遍历到 Call 节点 -> 判断 node.func 类型 -> 若是 Name 则把 id 收集进 calls -> generic_visit 继续深入（嵌套调用等）。
        if isinstance(node.func, ast.Name):
            self.calls.append(node.func.id)
        self.generic_visit(node)


def main() -> None:
    tree = ast.parse(SOURCE)
    # [概念] ast.parse（解析为语法树）
    # 定义：ast.parse 把 Python 源码字符串解析为 AST（通常根节点是 ast.Module），不会执行代码。
    # 在此处作用：把 SOURCE 转成可遍历的数据结构，为后续静态分析提供输入。
    # 关联：
    # - compile：compile 可以把源码编译到 bytecode；ast.parse 只到 AST 阶段，适合分析/重写。
    # 数据流：SOURCE(str) -> parser -> tree(ast.AST) -> 交给 NodeVisitor 遍历。
    print("=== 1) AST 结构（简化打印）===")
    print(ast.dump(tree, indent=2))

    print("\n=== 2) 遍历 AST：收集函数与调用 ===")
    collector = FunctionCollector()
    collector.visit(tree)
    print("functions =", collector.func_names)
    print("calls =", collector.calls)

    print(
        "\n=== 总结 ===\n"
        "- AST 让你在不执行代码的情况下理解与分析代码结构。\n"
        "- NodeVisitor 是遍历 AST 的常用方式。\n"
        "- 真实工程中 AST 能用于 lint、重构、自动生成代码等。\n"
    )


if __name__ == "__main__":
    main()
