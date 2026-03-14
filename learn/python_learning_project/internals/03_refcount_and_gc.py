"""
文件名: 03_refcount_and_gc.py
主题: 引用计数与垃圾回收（gc）

学习目标:
1. 理解 CPython 的引用计数：对象何时被释放
2. 理解为什么还需要 GC：处理循环引用
3. 学会用 gc 模块观察与触发垃圾回收（基础）

核心概念:
- 引用计数：引用数为 0 时对象立即释放（CPython 行为）
- 循环引用：A 引用 B，B 引用 A，引用计数不会归零
- 分代 GC：定期扫描并回收循环引用

使用场景:
- 排查内存泄漏：循环引用、全局缓存、对象生命周期
- 理解资源释放时机：__del__ 的风险与不确定性
"""

from __future__ import annotations

import gc
import sys


class Node:
    def __init__(self, name: str) -> None:
        # [概念] reference（引用）
        # 定义：引用是“变量/容器/属性”指向对象的绑定关系；在 CPython 中，每新增/删除一个引用通常会增减对象的引用计数。
        # 在此处作用：Node.other 用来制造 object graph（对象图），从而构造循环引用场景，观察 GC 的行为。
        # 关联：
        # - mutable object：对象之间通过属性形成连接，常见于链表/树/图结构。
        # - cycle：当对象图形成环时，单靠引用计数无法让引用数归零。
        # 数据流：创建 Node -> self.other 初始为 None -> 后续把 other 指向另一个 Node，形成边（edge）。
        self.name = name
        self.other: "Node | None" = None

    def __repr__(self) -> str:
        return f"Node({self.name})"


def demo_refcount() -> None:
    print("=== 1) 引用计数（仅 CPython 直觉）===")
    obj = []
    # [概念] reference counting（引用计数，CPython 实现细节）
    # 定义：CPython 为每个对象维护一个计数器，表示当前有多少个引用指向它；当计数归零时对象会立刻释放（立即回收）。
    # 在此处作用：通过 sys.getrefcount 观察同一对象在“新增别名/删除别名”时引用计数如何变化，建立对象生命周期直觉。
    # 关联：
    # - garbage collection（gc）：引用计数无法处理 cycle，所以仍需要 gc 模块负责循环引用回收。
    # - implementation detail：这是 CPython 行为，不是 Python 语言规范保证，PyPy 等实现可能不同。
    # 数据流：
    # - obj = [] 创建 list 对象，obj 引用它（refcount >= 1）
    # - sys.getrefcount(obj) 调用时把 obj 作为参数传入，会临时多出一个引用，因此结果通常比“你手算的引用数”大 1
    print("refcount(list) =", sys.getrefcount(obj))
    alias = obj
    # [概念] alias（别名）
    # 定义：alias 指多个变量名引用同一个对象；这会让对象的引用计数增加，但不会复制对象。
    # 在此处作用：alias = obj 让 list 对象多一个引用来源，便于观察 refcount 增加。
    # 关联：
    # - shallow copy vs deep copy：别名不是拷贝；拷贝会创建新对象，别名不会。
    # 数据流：alias 指向与 obj 相同的 list 对象 -> refcount 增加。
    print("refcount(after alias) =", sys.getrefcount(obj))
    del alias
    # [概念] del（删除绑定）
    # 定义：del 删除的是“名字到对象的绑定”，不是直接删除对象；若因此导致对象 refcount 归零，CPython 才会回收对象。
    # 在此处作用：del alias 移除一个引用来源，观察 refcount 下降。
    # 关联：在容器中删除元素/清空容器也会减少其中对象的引用来源。
    # 数据流：alias 绑定被移除 -> list 的 refcount 减少 -> obj 仍引用它，所以对象仍存活。
    print("refcount(after del alias) =", sys.getrefcount(obj))


def demo_cycle_and_gc() -> None:
    print("\n=== 2) 循环引用与 GC ===")
    a = Node("a")
    b = Node("b")
    a.other = b
    b.other = a

    # 删除外部引用，但 a/b 之间仍互相引用
    # [概念] cycle（循环引用）
    # 定义：cycle 是对象之间形成的环状引用关系（A -> B -> A）；引用计数不会归零，因为环内对象彼此持有引用。
    # 在此处作用：del a, b 只移除了“外部名字”的引用来源，但环内部仍保持 a<->b 的引用边，导致仅靠引用计数无法释放。
    # 关联：
    # - __del__：带 __del__ 的对象参与 cycle 时回收更复杂，可能被 gc 放入 uncollectable（不同版本策略不同）。
    # - memory leak：cycle 本身不一定泄漏，gc 能回收；但若被全局容器引用或有复杂 finalizer，可能导致长期存活。
    # 数据流：a.other=b 且 b.other=a -> del 仅断开名字绑定 -> 对象图仍为一个不可达的环 -> 等待 gc 扫描。
    del a, b

    # 手动触发一次 GC，观察回收数量
    # [概念] gc.collect（手动触发垃圾回收）
    # 定义：gc.collect 会运行一次垃圾回收，主要目标是找出“不可达但仍有环状引用”的对象并释放它们。
    # 在此处作用：通过显式调用 gc.collect，让示例输出更稳定（无需等待解释器在未来某个时刻自动触发 GC）。
    # 关联：
    # - generational GC：CPython 的 gc 是分代的；短命对象更常被扫描，长寿对象扫描频率更低。
    # 数据流：gc 扫描对象图 -> 找到不可达的 a/b cycle -> 断开引用并回收 -> 返回本次回收的对象数量 collected。
    collected = gc.collect()
    print("gc.collect collected =", collected)


def common_mistakes() -> None:
    print("\n=== 常见坑提醒 ===")
    # 1) 依赖 __del__ 做关键资源释放：对象释放时机不稳定（循环引用、解释器退出等）
    # 2) 把 CPython 的引用计数行为当成 Python 语言保证：其他实现（PyPy）不同
    # 工程建议：关键资源（文件/锁/连接）用 with 或显式 close，别赌 GC


def main() -> None:
    # 开启 GC 调试会输出很多信息，这里保持默认
    demo_refcount()
    demo_cycle_and_gc()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- CPython 主要依赖引用计数；循环引用需要 GC 处理。\n"
        "- 关键资源释放不要依赖 GC：用 with/close。\n"
        "- 引用计数是实现细节：理解它能帮助排查问题，但别写依赖它的逻辑。\n"
    )


if __name__ == "__main__":
    main()
