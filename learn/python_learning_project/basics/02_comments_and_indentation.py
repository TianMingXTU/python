"""
文件名: 02_comments_and_indentation.py
主题: 注释与缩进（Python 的“语法骨架”）

学习目标:
1. 理解 Python 用缩进表示代码块的原因与影响
2. 掌握单行/多行注释与文档字符串（docstring）的区别
3. 学会用注释解释“为什么”，而不是重复“是什么”

核心概念:
- 缩进即语法：同一代码块必须保持一致缩进（通常 4 个空格）
- 注释（#）：给人看的，不影响运行
- 文档字符串（docstring）：可被工具读取（help/IDE/文档生成）

使用场景:
- 团队协作：统一缩进与注释风格减少维护成本
- 编写库/接口：用 docstring 让调用方快速理解用法
"""

from __future__ import annotations


def greet(name: str) -> str:
    """
    返回问候语。

    典型场景:
    - 作为一个库函数被其他模块调用

    常见坑:
    - 把“复杂逻辑”写在注释里而不是代码里：注释会过期，代码不会
    """

    # [概念] comment（注释）
    # 定义：以 # 开头的文本，解释器在词法分析阶段会忽略，不会进入运行时语义。
    # 在此处作用：解释“为什么要 strip”，把意图与约束写给读代码的人看，而不是重复代码字面含义。
    # 关联：
    # - docstring：docstring 是字符串常量，会成为对象的 __doc__，可被 help/IDE/文档工具读取；注释不会进入运行时。
    # - maintainability：注释应解释动机/边界/取舍；否则容易过期并误导。
    # 数据流：源码 -> tokenizer 丢弃注释 -> 运行时只执行 normalized = name.strip()，注释仅服务阅读与教学。
    #
    # 好注释的重点是“为什么这样做”
    # 例如：这里做 strip 是因为用户输入可能带空格，提前规范化能减少后续分支判断
    normalized = name.strip()
    return f"Hello, {normalized}!"


def indentation_demo(score: int) -> str:
    # [概念] indentation（缩进作为语法）
    # 定义：Python 用缩进来划分代码块（block），同一 block 的语句必须有一致的缩进层级。
    # 在此处作用：if/elif/else 的分支范围完全由缩进决定；缩进不一致会导致语法错误或逻辑块划分错误。
    # 关联：
    # - block structure：其他语言用 {}，Python 用缩进达到同样效果，并强制风格一致性。
    # - IndentationError/TabError：Tab/空格混用或层级不一致会在解析阶段直接报错。
    # 数据流：源码解析阶段先根据缩进生成 INDENT/DEDENT token -> parser 构建语法树 -> 运行时按块结构执行分支。
    #
    # Python 不用大括号，而是用缩进表达层级：
    # 这样做的好处：强制统一代码块结构，减少“括号不匹配”的噪音
    # 代价：缩进不一致会直接报错，尤其是 Tab 和空格混用
    if score >= 90:
        level = "A"
    elif score >= 75:
        level = "B"
    else:
        level = "C"
    return level


def common_mistakes() -> None:
    print("\n=== 常见错误示例（已注释）===")

    # 1) Tab 与空格混用：肉眼看起来对齐，但解释器视角不同，会触发 IndentationError
    # 下面示例不要取消注释运行：
    #
    # if True:
    # \tprint("tab indent")  # 这里用 Tab（\t），上面用空格，容易出错

    # [概念] docstring vs “裸字符串常量”
    # 定义：位于模块/类/函数的第一个语句位置的字符串字面量会成为 docstring（存到 __doc__）；其他位置的字符串字面量只是一个表达式常量。
    # 在此处作用：解释为什么“三引号多行字符串”不能当作真正的注释——它仍可能生成一个字符串对象并参与语义（尤其是作为 docstring 时）。
    # 关联：
    # - __doc__：help() 与 IDE 通过 __doc__ 展示说明；这也是为什么公共 API 要写 docstring。
    # - bytecode：非 docstring 的“裸字符串表达式”通常会被编译成常量加载再丢弃（不同优化级别下表现可能不同），但语义上不是注释。
    # 数据流：源码解析 -> 若字符串在声明位置则赋给 __doc__；否则作为表达式语句执行（加载常量）后被丢弃。
    #
    # 2) 把多行字符串当成“多行注释”
    # 三引号字符串如果没有被赋值/使用，确实“看起来像注释”，但它仍然是一个对象常量：
    # - 在函数/模块顶部，它通常作为 docstring（被 __doc__ 收集）
    # - 在其他位置，它只是创建一个字符串对象（虽然会被优化/回收，但语义上不是注释）
    # 正确做法：真正想注释掉多行代码，建议用编辑器块注释或删除无用代码。


def main() -> None:
    print("=== 1) 注释与 docstring ===")
    print(greet("  Alice  "))
    print("greet.__doc__ 是否存在？", greet.__doc__ is not None)

    print("\n=== 2) 缩进示例 ===")
    for s in (95, 80, 60):
        print(f"score={s} => level={indentation_demo(s)}")

    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 缩进是 Python 语法的一部分，统一用 4 空格。\n"
        "- 注释写“为什么/意图/约束”，避免重复代码字面含义。\n"
        "- docstring 是可被工具读取的说明，适合对外 API。\n"
    )


if __name__ == "__main__":
    main()
