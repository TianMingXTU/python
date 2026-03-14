"""
文件名: 02_copy_shallow_deep.py
主题: 浅拷贝 vs 深拷贝（copy.copy / copy.deepcopy）

学习目标:
1. 理解浅拷贝与深拷贝的差异
2. 学会在真实场景中选择：拷贝容器 vs 拷贝全部对象
3. 认识 deepcopy 的成本与风险（性能、递归结构）

核心概念:
- 浅拷贝：只复制“最外层容器”，内部元素仍共享引用
- 深拷贝：递归复制对象图（尽量），内部元素不共享

使用场景:
- 需要修改列表结构但不影响原列表：浅拷贝足够
- 需要完全隔离对象状态（避免联动修改）：深拷贝（谨慎）
"""

from __future__ import annotations

import copy


def demo_shallow_copy() -> None:
    print("=== 1) 浅拷贝 ===")
    a = [[1, 2], [3, 4]]
    b = copy.copy(a)
    print("a is b ?", a is b)
    print("a[0] is b[0] ?", a[0] is b[0], "（内部仍共享）")

    b.append([5])
    b[0].append(99)
    print("a =", a)
    print("b =", b)


def demo_deep_copy() -> None:
    print("\n=== 2) 深拷贝 ===")
    a = [[1, 2], [3, 4]]
    b = copy.deepcopy(a)
    print("a[0] is b[0] ?", a[0] is b[0], "（内部不共享）")
    b[0].append(99)
    print("a =", a)
    print("b =", b)


def common_mistakes() -> None:
    print("\n=== 常见坑提醒 ===")
    # 1) 以为 a[:] 是深拷贝：它也是浅拷贝
    a = [[1], [2]]
    b = a[:]
    b[0].append(9)
    print("a =", a, "b =", b, "（切片浅拷贝导致内部联动）")

    # 2) deepcopy 成本高：对象图大时会很慢，且可能复制不必要的数据
    # 工程建议：优先用“不可变数据结构”或“显式构造新对象”替代盲目 deepcopy


def main() -> None:
    demo_shallow_copy()
    demo_deep_copy()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 浅拷贝复制容器，不复制内部对象；深拷贝递归复制对象图。\n"
        "- 需要隔离内部状态才考虑 deepcopy；很多情况下显式构造更清晰。\n"
    )


if __name__ == "__main__":
    main()

