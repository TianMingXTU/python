"""
文件名: 04_closure.py
主题: 闭包（closure）——函数记住“外部环境”

学习目标:
1. 理解闭包：内部函数引用了外部函数的变量
2. 掌握 nonlocal 的作用与使用边界
3. 学会把闭包用于“可配置函数/轻量状态封装”

核心概念:
- 闭包变量：被内部函数捕获的外部变量
- nonlocal：在内部函数中修改外部（非全局）变量
- 闭包 vs 类：闭包适合轻量状态，类适合更复杂对象建模

使用场景:
- 生成带配置的函数：比如带前缀的日志函数、带阈值的过滤器
- 轻量计数器/缓存：把状态封装在函数里，减少全局变量
"""

from __future__ import annotations


def make_prefix_printer(prefix: str):
    # [概念] closure（闭包）
    # 定义：闭包是“内部函数引用了外部作用域变量”形成的函数对象；即使外层函数已返回，被捕获变量仍可通过闭包继续访问。
    # 在此处作用：printer 捕获 prefix，把“固定前缀配置”封装进返回的函数里；调用方只需传 msg，前缀自动附加。
    # 关联：
    # - first-class function：外层函数返回一个函数对象（printer），体现函数可作为返回值。
    # - decorator：装饰器常用闭包捕获配置/原函数，形成包装函数。
    # 数据流：调用 make_prefix_printer(prefix) -> 创建内部函数 printer 并捕获 prefix -> return printer -> 之后调用 printer(msg) 从闭包读取 prefix 拼接输出。
    def printer(msg: str) -> None:
        print(f"{prefix}{msg}")

    return printer


def make_counter(start: int = 0):
    count = start

    def inc(step: int = 1) -> int:
        # [概念] nonlocal（修改闭包变量）
        # 定义：nonlocal 声明某名字来自外层（非全局）作用域，并允许在内部函数中对该绑定进行重新赋值。
        # 在此处作用：count 是外层局部变量；inc 需要更新它，所以必须 nonlocal count，否则 count += step 会被当作创建新的局部变量并触发 UnboundLocalError。
        # 关联：
        # - global：global 修改的是模块级全局变量；闭包内部通常更推荐 nonlocal，范围更小、副作用更可控。
        # 数据流：第一次创建 counter 时 count=start；每次调用 inc -> 读取 count -> 加 step -> 写回同一闭包变量 count -> 返回更新后的 count。
        nonlocal count
        count += step
        return count

    return inc


def common_mistakes() -> None:
    print("\n=== 常见错误示例：循环变量闭包陷阱 ===")

    funcs = []
    for i in range(3):
        # [概念] late binding（延迟绑定）闭包陷阱
        # 定义：lambda/内部函数捕获的是“变量本身”（对同一个名字的引用），而不是当时的“值拷贝”；值在函数调用时才读取。
        # 在此处作用：循环结束后 i 的最终值是 2；所有 lambda 都在调用时读取同一个 i，于是都返回 2。
        # 关联：
        # - default argument binding：用 lambda i=i: i 把当次循环的 i 作为默认参数，默认参数在定义时求值，从而“冻结当前值”。
        # 数据流：循环中创建 3 个 lambda（都引用同一个 i 名字）-> 循环结束 i=2 -> 调用各 lambda 时读取 i -> 全部得到 2。
        # 这里的 i 是同一个变量，循环结束后 i=2
        funcs.append(lambda: i)
    print([f() for f in funcs], "（都输出 2）")

    # 解决方式：把 i 作为默认参数绑定到函数定义时的值
    funcs_fixed = []
    for i in range(3):
        funcs_fixed.append(lambda i=i: i)
    print([f() for f in funcs_fixed], "（输出 0,1,2）")


def main() -> None:
    print("=== 1) 闭包：带前缀打印 ===")
    info = make_prefix_printer("[INFO] ")
    warn = make_prefix_printer("[WARN] ")
    info("service started")
    warn("disk almost full")

    print("\n=== 2) 闭包：轻量计数器 ===")
    c = make_counter(10)
    print(c(), c(), c(5))

    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 闭包让函数“记住环境变量”，适合生成带配置的函数。\n"
        "- 需要修改外部变量时用 nonlocal；不要滥用全局变量。\n"
        "- 循环变量闭包是高频坑：用默认参数绑定当前值。\n"
    )


if __name__ == "__main__":
    main()
