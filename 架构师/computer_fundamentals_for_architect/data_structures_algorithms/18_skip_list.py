"""
文件名: 18_skip_list.py
主题: Skip List（跳表，工程常用的“平衡树替代品”）

跳表用“多层索引”把有序链表的查找降到期望 O(log n)，并用随机化维持期望平衡。
它的工程优势是实现直观、范围查询天然（沿底层链表扫描区间）。

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Optional


MAX_LEVEL = 12
P = 0.5  # 每升一层的概率


@dataclass
class SkipNode:
    key: int
    forwards: list[Optional["SkipNode"]] = field(default_factory=list)


class SkipList:
    def __init__(self) -> None:
        self.level = 1
        self.head = SkipNode(key=-10**18, forwards=[None] * MAX_LEVEL)

    def _random_level(self) -> int:
        lvl = 1
        # 概念：Random Level（随机层高）与期望平衡
        # 定义：每升一层以概率 P 继续，形成几何分布；高层节点更稀疏，相当于对底层做抽样索引。
        # 作用：随机化避免像平衡树那样维护严格旋转规则，但仍能在期望意义上控制高度到 O(log n)。
        # 关联：工程上会设置 MAX_LEVEL 作为保护，避免极端情况导致层数过高；随机化带来可控波动但通常比最坏退化更可接受。
        # 数据流：lvl 从 1 开始 -> 每次随机数 < P 则 lvl++ -> 直到失败或达到 MAX_LEVEL -> 返回最终层高。
        while lvl < MAX_LEVEL and random.random() < P:
            lvl += 1
        return lvl

    def search(self, key: int) -> bool:
        cur = self.head
        # 从最高层往下走：尽量在每层“向右走到刚好不超过 key”
        # 概念：Top-down Search（自顶向下搜索）
        # 定义：从最高层开始，先在当前层尽可能向右跳跃（利用稀疏索引），再下降一层继续。
        # 作用：while cur.forwards[i].key < key 时向右走，保证下降时当前位置已经是该层“最后一个 < key”的节点。
        # 关联：这和数据库索引的“先粗定位再细扫描”类似；底层链表保证有序遍历与范围查询能力。
        # 数据流：cur=head -> i 从 level-1..0 -> 在第 i 层向右跳直到下一个 >=key 或 None -> 下降到下一层 -> 最终到 0 层检查是否命中。
        for i in range(self.level - 1, -1, -1):
            while cur.forwards[i] is not None and cur.forwards[i].key < key:
                cur = cur.forwards[i]
        cur = cur.forwards[0]  # 下到第 0 层看是否命中
        return cur is not None and cur.key == key

    def insert(self, key: int) -> None:
        update: list[SkipNode] = [self.head] * MAX_LEVEL
        cur = self.head
        # 概念：Update Array（前驱数组）
        # 定义：update[i] 记录第 i 层中“应当插入位置的前驱节点”，用于一次性完成多层指针更新。
        # 作用：先做一遍自顶向下搜索，把每层的前驱保存到 update；随后把新节点在 0..lvl-1 层插入到 update[i] 之后。
        # 关联：跳表插入/删除的并发实现难点也在这里：多层指针更新需要一致性与同步（锁/乐观并发/版本号）。
        # 数据流：从 head 开始逐层定位 -> 更新 update[i]=cur -> 计算新节点层高 lvl -> 若提升层数则补齐 update -> 逐层改指针完成插入。
        for i in range(self.level - 1, -1, -1):
            while cur.forwards[i] is not None and cur.forwards[i].key < key:
                cur = cur.forwards[i]
            update[i] = cur

        nxt = cur.forwards[0]
        if nxt is not None and nxt.key == key:
            return  # 忽略重复 key

        lvl = self._random_level()
        if lvl > self.level:
            for i in range(self.level, lvl):
                update[i] = self.head
            self.level = lvl

        node = SkipNode(key=key, forwards=[None] * lvl)
        for i in range(lvl):
            node.forwards[i] = update[i].forwards[i]
            update[i].forwards[i] = node

    def to_list(self, limit: int = 50) -> list[int]:
        out: list[int] = []
        cur = self.head.forwards[0]
        while cur is not None and len(out) < limit:
            out.append(cur.key)
            cur = cur.forwards[0]
        return out


def demo_skip_list() -> None:
    print("\n=== Skip List 可运行示例 ===")
    sl = SkipList()
    data = [7, 1, 9, 3, 5, 2, 8, 6, 4]
    for x in data:
        sl.insert(x)
    print("底层有序序列:", sl.to_list())
    for q in [1, 4, 10]:
        print(f"search({q}) ->", sl.search(q))
    print("当前层数（随机）:", sl.level)

    print("架构联想：跳表支持范围查询（在底层链表上顺序扫描区间），在有序集合场景非常实用。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 把‘随机’当成不可控：工程上通过最大层数/概率参数使期望行为稳定。")
    print("2) 忽略并发：跳表的插入删除需要精细同步，否则会破坏多层指针结构。")
    print("3) 误以为跳表只能做查找：跳表的价值之一就是范围查询与有序遍历。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 跳表用概率近似平衡，提供期望 O(log n) 的查找/插入，是工程里常用的平衡树替代。")
    print("- 适用场景：有序集合、排行榜、范围查询、需要可预测尾延迟的索引结构。")
    print("- 面试常问：跳表为什么是 O(log n)？与红黑树相比优缺点是什么？")


def main() -> None:
    demo_skip_list()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
