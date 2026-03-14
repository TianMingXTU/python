"""
文件名: 01_stack_vs_heap_concept.py
主题: 栈与堆的概念性演示（地址空间与分配思想）

学习目标:
1. 理解进程地址空间的“栈/堆/代码/全局”抽象
2. 用 Python 演示“栈式调用深度”与“堆式对象分配”的概念
3. 明确 Python 与底层内存布局的差异：本文件是“教学示意”

核心概念详解:
- 栈(Stack): 函数调用帧的自动分配/回收，适合生命周期短/固定大小的数据
- 堆(Heap): 动态分配区域，由内存管理器/GC 管理，灵活但管理更复杂
- 碎片(Fragmentation): 动态分配/释放造成的空洞与分割，影响利用率与性能

相关概念:
- 局部变量与调用帧：调用越深，栈越深
- 垃圾回收与引用计数：Python 的对象生命周期由运行时管理

工程意义:
- 数据结构与生命周期设计影响内存使用与性能
- 服务端应关注对象分配/拷贝/缓存/池化策略

架构关联:
- 高并发系统中，频繁小对象分配可能引发 GC 压力；需优化数据布局

注意:
- 教学示意：Python 没有显式的“栈上对象/堆上对象”控制，底层交由解释器与运行时
"""

import sys


def recursive_depth(n):
    """
    概念演示：递归调用模拟“栈深度”增长
    注意：这是逻辑上的调用深度示意，非直接操作底层栈帧。
    """
    if n == 0:
        return 0
    return 1 + recursive_depth(n - 1)


def heap_allocation(n):
    """
    概念演示：构造大量对象（列表/字典），模拟“堆分配压力”
    注意：Python 对象由 GC/引用计数管理，我们观察内存占用趋势而非精确布局。
    """
    data = []
    for i in range(n):
        data.append({"i": i, "payload": "x" * 100})
    return data


def error_example_confuse_stack_heap():
    """
    错误示例：把“可变/不可变”误解为“栈/堆”
    常见误区：认为不可变对象在栈、可变对象在堆 —— 在 Python 环境下不成立。
    """
    print("\n=== 错误示例：将可变性等同栈/堆 ===")
    a = 1      # 不可变 int
    b = [1, 2] # 可变 list
    print("解释：Python 的对象分配由实现决定，谈论栈/堆需结合语言与运行时。")


if __name__ == "__main__":
    # 递归深度演示（请避免过大以免 RecursionError）
    print("=== 栈式调用深度（逻辑示意）===")
    try:
        depth = recursive_depth(10)
        print("逻辑调用深度:", depth)
    except RecursionError:
        print("触发 RecursionError：递归过深体现了栈空间的限制（概念）")

    # 堆式分配演示（注意内存占用）
    print("\n=== 堆式对象分配（示意）===")
    objs = heap_allocation(1000)
    print("构造对象数量:", len(objs))
    print("当前对象大致内存占用（粗略估计）:", sys.getsizeof(objs), "bytes（仅容器开销，不含内部元素）")

    error_example_confuse_stack_heap()
    print("\n思考：为何动态分配灵活但更复杂？服务端如何降低 GC 压力与碎片影响？")
